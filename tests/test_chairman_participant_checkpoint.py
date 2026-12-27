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
