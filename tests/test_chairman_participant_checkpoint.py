from __future__ import annotations

from contextlib import nullcontext
from pathlib import Path
from types import SimpleNamespace

import main
from council_chairman import build_council_chairman_prompt


def _participant_source(seat: str, provider: str, content: str) -> dict:
    return {
        "request_id": "request-language-001",
        "round": 1,
        "seat": seat,
        "name": provider,
        "status": "SUCCESS",
        "participant_context_mode": "SHARED_CONVERSATION_CONTEXT",
        "executed_model": "approved-free-model",
        "content": content,
    }


def test_participant_response_language_follows_arabic_user_task():
    prompt = main._participant_prompt_with_response_language(
        "قارن بين الطلاء بالتيار المستمر والتيار النبضي.",
        "قارن بين الطلاء بالتيار المستمر والتيار النبضي.",
    )
    assert prompt.startswith("قارن بين الطلاء")
    assert "clear professional Arabic" in prompt
    assert "Do not switch to English, Chinese" in prompt
    assert "\\n\\n" not in prompt
    assert "\n\nRESPONSE LANGUAGE" in prompt


def test_participant_response_language_follows_non_arabic_user_task():
    prompt = main._participant_prompt_with_response_language(
        "Compare direct-current and pulse plating.",
        "Compare direct-current and pulse plating.",
    )
    assert "same natural language used by the user's task" in prompt
    assert "Do not switch languages" in prompt


def test_chairman_prompt_and_output_template_follow_arabic_task_language():
    bundle = build_council_chairman_prompt(
        "قارن بين الطلاء الكهربائي بالتيار المستمر والتيار النبضي.",
        [
            _participant_source("groq_cloud", "Groq Cloud", "التيار النبضي قد يحسن توزيع الترسيب."),
            _participant_source("cloudflare_workers_ai", "Cloudflare Workers AI", "التيار المستمر أبسط في التشغيل."),
        ],
        request_id="request-language-001",
    )
    assert "The user task is written in Arabic" in bundle["prompt"]
    assert '"executive_summary":"ملخص موجز لتوليف إجابات المشاركين' in bundle["prompt"]
    assert '"assumptions_and_method":"اشرح منهج المقارنة' in bundle["prompt"]


def test_participant_answers_are_checkpointed_without_streamlit_render_before_chairman():
    source = Path(main.__file__).read_text(encoding="utf-8")
    run_council = source[source.index("def _run_council("):source.index("\ndef _run_hotfix141_abc_harness(")]

    checkpoint = run_council.index('phase="PARTICIPANTS_SAVED_BEFORE_CHAIRMAN"')
    chairman = run_council.index("chairman_result = _run_council_chairman(", checkpoint)
    round_finish = run_council.index("finish_round(chat, runtime_round_id, \"COMPLETED\"", chairman)
    terminal_checkpoint = run_council.index('phase="ROUND_COMPLETED"', round_finish)

    # Streamlit rendering can raise StopException (a BaseException) and must not
    # interrupt the provider orchestration after participant results are saved.
    assert "_render_live_request_participant_checkpoint(" not in run_council
    assert checkpoint < chairman < round_finish < terminal_checkpoint
    assert run_council.count("_run_council_chairman(") == 1
    assert main._single_pass_round_count(4) == 1
    assert 'record["council_chairman_dispatch_claimed"] = True' in run_council
    assert 'record["council_chairman_status"] = "INTERRUPTED_UNCONFIRMED"' in run_council
    assert "SUPABASE_PARTICIPANT_RESULTS_CHECKPOINT_NOT_CONFIRMED" in run_council


def test_post_provider_orchestration_does_not_use_streamlit_session_state():
    source = Path(main.__file__).read_text(encoding="utf-8")
    run_council = source[source.index("def _run_council("):source.index("\ndef _run_hotfix141_abc_harness(")]
    post_participant = run_council[run_council.index('phase="PARTICIPANTS_SAVED_BEFORE_CHAIRMAN"'):]

    assert 'finish_round(chat, runtime_round_id, "COMPLETED", len(round_results), None)' in post_participant
    assert "persist_identity(chat, None, round_row=round_row)" in post_participant
    assert 'canonical_upsert_request(chat, record, None)' in run_council
    assert 'canonical_upsert_request(chat, record, session_state)' not in post_participant
    assert 'session_state["last_synthesis"]' not in run_council
    chairman_saved = post_participant.index('phase="CHAIRMAN_RESULT_SAVED"')
    chairman_call = post_participant.index("chairman_result = _run_council_chairman(")
    round_finish = post_participant.index('finish_round(chat, runtime_round_id, "COMPLETED"')
    assert chairman_call < chairman_saved < round_finish


def test_streamlit_stop_exception_classifier_does_not_swallow_rerun_or_other_exits():
    class StopException(BaseException):
        pass

    class RerunException(BaseException):
        pass

    assert main._is_streamlit_stop_exception(StopException())
    assert not main._is_streamlit_stop_exception(RerunException())
    assert not main._is_streamlit_stop_exception(RuntimeError("ordinary error"))


def test_streamlit_stop_recovery_uses_only_exact_request_saved_results():
    chat = {
        "request_records": [
            {
                "request_id": "older-request",
                "state": "COMPLETED",
                "results": [{"seat": "gemini", "content": "OLD RESULT"}],
                "synthesis": {"chairman": {"status": "READY"}},
            },
            {
                "request_id": "current-request",
                "state": "FAILED",
                "council_chairman_requested": True,
                "council_chairman_status": "INTERRUPTED_UNCONFIRMED",
                "results": [
                    {"seat": "groq_cloud", "status": "SUCCESS", "content": "SAVED GROQ"},
                    {"seat": "cloudflare_workers_ai", "status": "SUCCESS", "content": "SAVED CLOUDFLARE"},
                ],
                "synthesis": {},
                "interruption_execution_phase": "ROUND_FINALIZING",
            },
        ]
    }

    snapshot = main._saved_request_ui_recovery_snapshot(chat, "current-request")

    assert snapshot is not None
    assert snapshot["request_id"] == "current-request"
    assert snapshot["request_state"] == "FAILED"
    assert [row["seat"] for row in snapshot["results"]] == ["groq_cloud", "cloudflare_workers_ai"]
    assert snapshot["chairman_requested"] is True
    assert snapshot["chairman_status"] == "INTERRUPTED_UNCONFIRMED"
    assert snapshot["interruption_phase"] == "ROUND_FINALIZING"
    assert snapshot["synthesis"] == {}
    snapshot["results"][0]["content"] = "MODIFIED COPY"
    assert chat["request_records"][1]["results"][0]["content"] == "SAVED GROQ"
    assert main._saved_request_ui_recovery_snapshot(chat, "missing-request") is None


def test_send_handler_recovers_only_streamlit_stop_and_keeps_other_baseexceptions_visible():
    source = Path(main.__file__).read_text(encoding="utf-8")
    send_start = source.index('        try:\n            with send_status_slot.container():')
    send_end = source.index("        st.session_state.last_results = [_public_result(r) for r in results]", send_start)
    handler = source[send_start:send_end]

    assert "except BaseException as exc:" in handler
    assert "is_streamlit_stop = _is_streamlit_stop_exception(exc)" in handler
    assert "isinstance(exc, Exception)" in handler
    assert "REQUEST_FINALIZATION:" in handler
    assert "raise" in handler
    assert "_saved_request_ui_recovery_snapshot(chat, request_id)" in handler
    assert 'st.session_state["_council_composer_notice"] = notice' in handler


def test_live_participant_checkpoint_renders_only_selected_seats_for_exact_request(monkeypatch):
    seats = [
        SimpleNamespace(key="groq_cloud", name="Groq Cloud"),
        SimpleNamespace(key="cloudflare_workers_ai", name="Cloudflare Workers AI"),
        SimpleNamespace(key="gemini", name="Gemini"),
    ]
    chat = {
        "request_records": [
            {
                "request_id": "request-current",
                "canonical_round_base": 2,
                "selected_seat_keys": ["groq_cloud", "cloudflare_workers_ai"],
                "results": [],
            }
        ]
    }
    rendered = []
    monkeypatch.setattr(main, "get_seats", lambda: seats)
    monkeypatch.setattr(
        main, "_render_ai_room",
        lambda chat, seat, models, request_id=None: rendered.append((seat.key, request_id)),
    )
    monkeypatch.setattr(main.st, "container", lambda *args, **kwargs: nullcontext())
    monkeypatch.setattr(main.st, "subheader", lambda *args, **kwargs: None)
    monkeypatch.setattr(main.st, "caption", lambda *args, **kwargs: None)
    monkeypatch.setattr(main.st, "info", lambda *args, **kwargs: None)

    main._render_live_request_participant_checkpoint(chat, "request-current", {})

    assert rendered == [
        ("groq_cloud", "request-current"),
        ("cloudflare_workers_ai", "request-current"),
    ]
    assert all(seat_key != "gemini" for seat_key, _ in rendered)


def test_chairman_pending_and_interrupted_states_never_claim_success_or_offer_replay(monkeypatch):
    rendered = []
    monkeypatch.setattr(main.st, "container", lambda *args, **kwargs: nullcontext())
    monkeypatch.setattr(main.st, "subheader", lambda value, **kwargs: rendered.append(("subheader", value)))
    monkeypatch.setattr(main.st, "caption", lambda value, **kwargs: rendered.append(("caption", value)))
    monkeypatch.setattr(main.st, "info", lambda value, **kwargs: rendered.append(("info", value)))
    monkeypatch.setattr(main.st, "warning", lambda value, **kwargs: rendered.append(("warning", value)))

    for phase in ("DISPATCH_CLAIMED", "INTERRUPTED_UNCONFIRMED"):
        rendered.clear()
        chat = {
            "request_records": [
                {
                    "request_id": f"request-{phase.lower()}",
                    "state": "RUNNING" if phase == "DISPATCH_CLAIMED" else "FAILED",
                    "council_chairman_requested": True,
                    "council_chairman_status": phase,
                    "council_chairman_seat_key": "gemini",
                    "council_collaboration_mode": "SHARED_RESULT_ROOM_WITH_CHAIRMAN",
                    "council_peer_review_status": "NOT_REQUESTED_SINGLE_PASS",
                    "synthesis": {},
                }
            ]
        }
        main._render_latest_council_chairman(chat)
        messages = [text for _kind, text in rendered]
        assert any("ردود المشاركين" in value for value in messages)
        assert any("لا تعِد إرسال السؤال" in value or "لم نعد إرساله" in value for value in messages)
        assert not any(value.startswith("PASS") or "PASS —" in value for value in messages)
