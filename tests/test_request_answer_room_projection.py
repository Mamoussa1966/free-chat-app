"""Regression coverage for the Send -> Streamlit rerun -> active answer-room path."""
from __future__ import annotations

import copy
from pathlib import Path
from types import SimpleNamespace

from streamlit.testing.v1 import AppTest

import main


ROOT = Path(__file__).resolve().parents[1]
HARNESS = ROOT / "tests" / "fixtures" / "request_answer_room_rerun_app.py"


def _completed_chat(conversation_id: str = "conv-display", request_id: str = "req-display") -> dict:
    result = {
        "seat": "groq_cloud",
        "name": "Groq Cloud",
        "status": "SUCCESS",
        "classification": "SUCCESS",
        "content": "SYNTHETIC ANSWER CONTENT",
        "request_id": request_id,
        "round": 1,
        "model": "synthetic-free-model",
        "executed_model": "synthetic-free-model",
        "attempted_models": ["synthetic-free-model"],
        "result_key": f"{request_id}:1:groq_cloud",
    }
    user_message_id = f"message-{request_id}"
    return {
        "conversation_id": conversation_id,
        "session_id": "session-display",
        "messages": [
            {
                "id": user_message_id,
                "role": "user",
                "request_id": request_id,
                "content": "Synthetic question",
            },
            {
                "id": f"assistant-{request_id}",
                "role": "assistant",
                "request_id": request_id,
                "seat": "Groq Cloud",
                "seat_key": "groq_cloud",
                "round": 1,
                "content": "SYNTHETIC ANSWER CONTENT",
            },
        ],
        "request_records": [
            {
                "request_id": request_id,
                "message_id": user_message_id,
                "conversation_id": conversation_id,
                "session_id": "session-display",
                "state": "COMPLETED",
                "selected_seat_keys": ["groq_cloud"],
                "results": [result],
                "synthesis": {
                    "status": "READY",
                    "chairman": {
                        "status": "READY",
                        "executive_summary": "SYNTHETIC CHAIRMAN SUMMARY",
                    },
                },
            }
        ],
    }


def test_running_background_job_never_projects_an_initial_request_as_terminal_no_result():
    chat = _completed_chat()
    request_id = chat["request_records"][0]["request_id"]
    original_record = chat["request_records"][0]
    original_record.pop("state", None)
    original_record["selected_seat_keys"] = ["groq_cloud", "cloudflare_workers_ai"]
    original_record["results"] = []
    chat["messages"] = [
        row for row in chat["messages"]
        if str(row.get("role") or "").lower() != "assistant"
    ]
    original_messages = [dict(row) for row in chat["messages"]]
    seats = (
        SimpleNamespace(key="groq_cloud", name="Groq Cloud", label="Groq Cloud"),
        SimpleNamespace(
            key="cloudflare_workers_ai",
            name="Cloudflare Workers AI",
            label="Cloudflare Workers AI",
        ),
    )

    display_chat = main._background_request_display_chat(
        chat, request_id, "RUNNING"
    )

    assert display_chat is not chat
    display_record = display_chat["request_records"][0]
    assert display_record["state"] == "RUNNING"
    assert main._request_room_participant_keys(
        display_chat, display_record, seats
    ) == ("groq_cloud", "cloudflare_workers_ai")
    assert main._latest_seat_execution_result(
        display_chat, "groq_cloud", request_id=request_id
    ) is None
    assert main._latest_seat_execution_result(
        display_chat, "cloudflare_workers_ai", request_id=request_id
    ) is None

    # The overlay is presentation-only; it cannot mutate the live worker snapshot.
    assert "state" not in original_record
    assert original_record["results"] == []
    assert chat["messages"] == original_messages


def test_running_background_job_preserves_confirmed_answers_and_marks_only_missing_seats_pending():
    chat = _completed_chat()
    request_id = chat["request_records"][0]["request_id"]
    record = chat["request_records"][0]
    record["state"] = "CREATED"
    record["selected_seat_keys"] = ["groq_cloud", "cloudflare_workers_ai"]
    chat["messages"] = [
        row for row in chat["messages"]
        if str(row.get("role") or "").lower() != "assistant"
    ]
    record["results"] = [{
        "seat": "cloudflare_workers_ai",
        "name": "Cloudflare Workers AI",
        "status": "SUCCESS",
        "classification": "SUCCESS",
        "content": "CONFIRMED CLOUDFLARE CHECKPOINT",
        "request_id": request_id,
        "round": 1,
    }]
    original_record = copy.deepcopy(record)
    seats = (
        SimpleNamespace(key="groq_cloud", name="Groq Cloud", label="Groq Cloud"),
        SimpleNamespace(
            key="cloudflare_workers_ai",
            name="Cloudflare Workers AI",
            label="Cloudflare Workers AI",
        ),
    )

    display_chat = main._background_request_display_chat(
        chat, request_id, "RUNNING"
    )
    display_record = display_chat["request_records"][0]
    cloudflare = main._latest_seat_execution_result(
        display_chat, "cloudflare_workers_ai", request_id=request_id
    )
    groq = main._latest_seat_execution_result(
        display_chat, "groq_cloud", request_id=request_id
    )

    assert display_record["state"] == "RUNNING"
    assert main._request_room_participant_keys(
        display_chat, display_record, seats
    ) == ("groq_cloud", "cloudflare_workers_ai")
    assert cloudflare is not None
    assert cloudflare["status"] == "SUCCESS"
    assert cloudflare["content"] == "CONFIRMED CLOUDFLARE CHECKPOINT"
    assert groq is None
    assert record == original_record

    # Terminal workers do not receive a fabricated RUNNING overlay.
    assert main._background_request_display_chat(
        chat, request_id, "COMPLETED"
    ) is chat


def test_exact_request_projection_restores_results_after_an_identity_only_rerun(monkeypatch):
    seat = SimpleNamespace(key="groq_cloud", name="Groq Cloud", label="Groq Cloud")
    monkeypatch.setattr(main, "get_seats", lambda: [seat])
    completed = _completed_chat()
    request_id = completed["request_records"][0]["request_id"]
    projection = main._capture_request_answer_room_projection(
        completed,
        request_id,
        provider_results=completed["request_records"][0]["results"],
        selected_provider_keys=("groq_cloud",),
        synthesis=completed["request_records"][0]["synthesis"],
    )
    assert projection is not None

    # Model the next script run after canonical identity hydration returned a
    # narrower display projection: same conversation/request identity, no answers.
    stale_chat = {
        "conversation_id": completed["conversation_id"],
        "session_id": completed["session_id"],
        "messages": [completed["messages"][0]],
        "request_records": [
            {
                "request_id": request_id,
                "message_id": completed["request_records"][0]["message_id"],
                "conversation_id": completed["conversation_id"],
                "session_id": completed["session_id"],
                "state": "RUNNING",
                "selected_seat_keys": [],
                "results": [],
            }
        ],
    }
    session_state = {"_council_pending_answer_room_projection": projection}

    display_chat, restored_request_id = main._request_answer_room_display_chat(
        stale_chat, session_state
    )

    assert restored_request_id == request_id
    assert display_chat is not stale_chat
    assert stale_chat["request_records"][0]["results"] == []
    assert stale_chat["messages"] == [completed["messages"][0]]
    assert main._request_room_participant_keys(
        display_chat, display_chat["request_records"][0]
    ) == ("groq_cloud",)
    visible = main._latest_seat_execution_result(
        display_chat, "groq_cloud", request_id=request_id
    )
    assert visible is not None
    assert visible["content"] == "SYNTHETIC ANSWER CONTENT"
    assert any(
        row.get("role") == "assistant"
        and row.get("request_id") == request_id
        and row.get("content") == "SYNTHETIC ANSWER CONTENT"
        for row in display_chat["messages"]
    )
    assert display_chat["request_records"][0]["synthesis"]["chairman"]["executive_summary"] == (
        "SYNTHETIC CHAIRMAN SUMMARY"
    )


def test_request_projection_is_conversation_and_request_scoped():
    completed = _completed_chat()
    request_id = completed["request_records"][0]["request_id"]
    projection = main._capture_request_answer_room_projection(completed, request_id)
    assert projection is not None
    state = {"_council_pending_answer_room_projection": projection}

    # The same conversation ID in another session is not eligible for this
    # request's transient presentation projection.
    other_session = dict(completed)
    other_session["session_id"] = "session-from-another-workspace"
    display_chat, restored_request_id = main._request_answer_room_display_chat(other_session, state)
    assert display_chat is other_session
    assert restored_request_id == ""
    assert "_council_pending_answer_room_projection" not in state

    state = {"_council_pending_answer_room_projection": projection}
    other_chat = {
        "conversation_id": "some-other-conversation",
        "messages": [],
        "request_records": [],
    }
    display_chat, restored_request_id = main._request_answer_room_display_chat(other_chat, state)
    assert display_chat is other_chat
    assert restored_request_id == ""
    assert "_council_pending_answer_room_projection" not in state

    state = {"_council_pending_answer_room_projection": projection}
    main._clear_request_answer_room_projection(
        state, completed["conversation_id"], "another-request"
    )
    assert "_council_pending_answer_room_projection" in state
    main._clear_request_answer_room_projection(state, completed["conversation_id"], request_id)
    assert "_council_pending_answer_room_projection" not in state


def test_send_click_displays_synthetic_agent_answer_after_the_full_streamlit_rerun():
    app = AppTest.from_file(str(HARNESS), default_timeout=20).run()
    assert not app.exception
    assert len(app.text_area) == 1
    assert len(app.form_submit_button) == 1

    app.text_area[0].set_value("Synthetic prompt from Send button")
    app.form_submit_button[0].click().run()

    assert not app.exception
    rendered_markdown = "\n".join(element.value for element in app.markdown)
    assert "SYNTHETIC GROQ ANSWER" in rendered_markdown
    assert "Synthetic user prompt" in rendered_markdown
    assert any(
        "إجابات أعضاء المجلس" in element.value for element in app.subheader
    )
    assert "_council_pending_answer_room_projection" not in app.session_state

    # The projection is display-only: the synthetic stale chat remains unchanged
    # and no provider execution marker or additional Request/Round is introduced.
    fixture_chat = app.session_state["_answer_room_fixture_chat"]
    assert fixture_chat["request_records"][0]["results"] == []
    assert len(fixture_chat["request_records"]) == 1
    assert fixture_chat["request_records"][0]["request_id"] == "request-answer-room-rerun"


def test_production_send_captures_and_consumes_the_exact_request_projection():
    source = (ROOT / "main.py").read_text(encoding="utf-8")
    run_app = source[source.index("def run_app() -> None:"):]

    active_chat = run_app.index("chat = _active_chat()")
    display_bridge = run_app.index(
        "answer_room_chat, pending_answer_room_request_id = _request_answer_room_display_chat(",
        active_chat,
    )
    timeline = run_app.index("_render_conversation_timeline(answer_room_chat)", display_bridge)
    room = run_app.index("voice_submission = _render_agent_rooms(", timeline)
    final_save = run_app.index("final_persist_confirmed = _supabase_persist_completed_chat(chat)")
    capture = run_app.index(
        "pending_answer_projection = _capture_request_answer_room_projection(",
        final_save,
    )
    slot_replace = run_app.index("request_rooms_slot.empty()", capture)
    final_rerun = run_app.index("st.rerun()", slot_replace)
    chairman = run_app.index("_render_latest_council_chairman(answer_room_chat)", room)
    clear = run_app.index("_clear_request_answer_room_projection(", chairman)

    assert active_chat < display_bridge < timeline < room
    assert final_save < capture < slot_replace < final_rerun
    assert chairman < clear
    assert "conversation_id" in source[source.index("def _request_answer_room_display_chat("):source.index("def _clear_request_answer_room_projection(")]
    assert "request_id" in source[source.index("def _request_answer_room_display_chat("):source.index("def _clear_request_answer_room_projection(")]

    # The safety boundary remains unchanged: no Streamlit rendering or
    # display-projection helper was inserted inside the synchronous orchestrator.
    orchestrator_start = source.index("def _run_council(")
    orchestrator_end = source.index("def _run_hotfix141_abc_harness(", orchestrator_start)
    orchestrator = source[orchestrator_start:orchestrator_end]
    assert "_render_live_request_participant_checkpoint(" not in orchestrator
    assert "_request_answer_room_display_chat(" not in orchestrator


def test_conversation_timeline_includes_saved_chairman_synthesis_without_mutating_canonical_messages():
    chat = _completed_chat()
    chat["request_records"][0]["synthesis"]["chairman"] = {
        "status": "PARTIAL",
        "provider": "gemini",
        "model": "gemini-free-model",
        "executive_summary": "SYNTHETIC CHAIRMAN EXECUTIVE SUMMARY",
        "assumptions_and_method": "SYNTHETIC CHAIRMAN METHOD",
        "recommendations": ["SYNTHETIC CHAIRMAN RECOMMENDATION"],
    }
    original_messages = [dict(row) for row in chat["messages"]]

    timeline = main._conversation_timeline_messages(chat)

    assert len(timeline) == 3
    chairman = timeline[-1]
    assert chairman["message_kind"] == "chairman_synthesis_projection"
    assert chairman["seat_key"] == "council_chairman"
    assert chairman["chairman_status"] == "PARTIAL"
    assert chairman["request_id"] == chat["request_records"][0]["request_id"]
    assert "SYNTHETIC CHAIRMAN EXECUTIVE SUMMARY" in chairman["content"]
    assert "SYNTHETIC CHAIRMAN METHOD" in chairman["content"]
    assert "SYNTHETIC CHAIRMAN RECOMMENDATION" in chairman["content"]
    assert chat["messages"] == original_messages
    assert len(chat["messages"]) == 2


def test_conversation_timeline_does_not_invent_chairman_message_without_saved_content():
    chat = _completed_chat()
    chat["request_records"][0]["synthesis"]["chairman"] = {
        "status": "INTERRUPTED_UNCONFIRMED",
        "executive_summary": "",
    }

    timeline = main._conversation_timeline_messages(chat)

    assert len(timeline) == 2
    assert all(row.get("message_kind") != "chairman_synthesis_projection" for row in timeline)


def test_conversation_timeline_does_not_duplicate_an_existing_chairman_message():
    chat = _completed_chat()
    request_id = chat["request_records"][0]["request_id"]
    chat["request_records"][0]["synthesis"]["chairman"] = {
        "status": "READY",
        "executive_summary": "SYNTHETIC CHAIRMAN SUMMARY",
    }
    chat["messages"].append({
        "role": "assistant",
        "request_id": request_id,
        "seat": "🧠 رئيس المجلس",
        "content": "SYNTHETIC CHAIRMAN SUMMARY",
    })

    timeline = main._conversation_timeline_messages(chat)

    assert len(timeline) == 3
    assert sum(row.get("seat_key") == "council_chairman" for row in timeline) == 0


def test_partial_chairman_timeline_includes_saved_draft_sections_and_unapproved_label():
    chat = _completed_chat()
    chairman = {
        "status": "PARTIAL",
        "model": "gemini-3.6-flash",
        "executive_summary": "PARTIAL EXECUTIVE SUMMARY",
        "chairman_draft": {
            "key_findings": [
                {"finding": "DRAFT FINDING", "source_ids": ["source-1"]},
            ],
            "comparison_matrix": [
                {
                    "aspect": "DRAFT COMPARISON",
                    "classification": "PARTIAL_OVERLAP",
                    "participants": [
                        {
                            "source_id": "source-2",
                            "coverage": "UNCLEAR",
                            "accuracy_assessment": "UNVERIFIED",
                            "note": "DRAFT PARTICIPANT NOTE",
                            "evidence_quotes": ["DRAFT QUOTE"],
                        }
                    ],
                }
            ],
            "source_quality": [
                {"source_id": "source-2", "assessment": "PARTLY_INCOHERENT", "rationale": "DRAFT QUALITY NOTE"},
            ],
            "recommendations": ["DRAFT RECOMMENDATION"],
            "confidence_rationale": "DRAFT CONFIDENCE NOTE",
        },
    }
    chat["request_records"][0]["synthesis"]["chairman"] = chairman

    timeline = main._conversation_timeline_messages(chat)

    content = timeline[-1]["content"]
    assert "مسودة رئيس المجلس — غير معتمدة بالكامل" in content
    assert "PARTIAL EXECUTIVE SUMMARY" in content
    assert "DRAFT FINDING" in content
    assert "DRAFT COMPARISON" in content
    assert "DRAFT PARTICIPANT NOTE" in content
    assert "DRAFT QUOTE" in content
    assert "DRAFT QUALITY NOTE" in content
    assert "DRAFT RECOMMENDATION" in content
    assert "DRAFT CONFIDENCE NOTE" in content


def test_unstructured_chairman_timeline_preserves_raw_saved_response():
    chat = _completed_chat()
    chat["request_records"][0]["synthesis"]["chairman"] = {
        "status": "UNSTRUCTURED",
        "raw_text": "SAVED UNSTRUCTURED CHAIRMAN RESPONSE",
    }

    timeline = main._conversation_timeline_messages(chat)

    assert len(timeline) == 3
    assert "SAVED UNSTRUCTURED CHAIRMAN RESPONSE" in timeline[-1]["content"]


def test_chairman_timeline_skips_saved_result_when_no_matching_request_or_user_message_anchor():
    chat = _completed_chat()
    chat["messages"] = [{"id": "unrelated-user", "role": "user", "content": "Different request"}]
    chat["request_records"][0]["synthesis"]["chairman"] = {
        "status": "READY",
        "executive_summary": "ORPHANED CHAIRMAN RESPONSE",
    }

    assert main._conversation_timeline_messages(chat) == chat["messages"]
