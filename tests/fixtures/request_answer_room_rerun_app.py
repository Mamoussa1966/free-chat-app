"""Offline Streamlit harness for the exact Send -> full rerun -> answer-room path.

The "completed" Request is synthetic and created locally. This fixture never
calls _run_council, a provider, Supabase, or any external service.
"""
from __future__ import annotations

import streamlit as st
from types import SimpleNamespace
import main


CONVERSATION_ID = "conversation-answer-room-rerun"
REQUEST_ID = "request-answer-room-rerun"
MESSAGE_ID = "message-answer-room-rerun"


def _stale_chat() -> dict:
    return {
        "id": CONVERSATION_ID,
        "conversation_id": CONVERSATION_ID,
        "session_id": "session-answer-room-rerun",
        "messages": [
            {
                "id": MESSAGE_ID,
                "role": "user",
                "request_id": REQUEST_ID,
                "content": "Synthetic user prompt",
            }
        ],
        "request_records": [
            {
                "request_id": REQUEST_ID,
                "message_id": MESSAGE_ID,
                "conversation_id": CONVERSATION_ID,
                "session_id": "session-answer-room-rerun",
                "state": "RUNNING",
                "selected_seat_keys": [],
                "results": [],
            }
        ],
    }


def _completed_chat() -> dict:
    result = {
        "seat": "groq_cloud",
        "name": "Groq Cloud",
        "label": "Groq Cloud",
        "status": "SUCCESS",
        "classification": "SUCCESS",
        "content": "SYNTHETIC GROQ ANSWER — should appear after Send rerun.",
        "request_id": REQUEST_ID,
        "round": 1,
        "model": "synthetic-free-model",
        "executed_model": "synthetic-free-model",
        "attempted_models": ["synthetic-free-model"],
        "provider_finish_reason": "stop",
        "generation_termination_status": "COMPLETED",
        "result_key": f"{REQUEST_ID}:1:groq_cloud",
    }
    return {
        "id": CONVERSATION_ID,
        "conversation_id": CONVERSATION_ID,
        "session_id": "session-answer-room-rerun",
        "messages": [
            {
                "id": MESSAGE_ID,
                "role": "user",
                "request_id": REQUEST_ID,
                "content": "Synthetic user prompt",
            },
            {
                "id": "assistant-answer-room-rerun",
                "role": "assistant",
                "request_id": REQUEST_ID,
                "seat": "Groq Cloud",
                "seat_key": "groq_cloud",
                "content": result["content"],
                "round": 1,
                "model": "synthetic-free-model",
                "executed_model": "synthetic-free-model",
            },
        ],
        "request_records": [
            {
                "request_id": REQUEST_ID,
                "message_id": MESSAGE_ID,
                "conversation_id": CONVERSATION_ID,
                "session_id": "session-answer-room-rerun",
                "state": "COMPLETED",
                "selected_seat_keys": ["groq_cloud"],
                "results": [result],
                "synthesis": {
                    "status": "READY",
                    "chairman": {
                        "status": "READY",
                        "executive_summary": "SYNTHETIC CHAIRMAN SUMMARY.",
                    },
                },
            }
        ],
    }


if "_answer_room_fixture_chat" not in st.session_state:
    st.session_state["_answer_room_fixture_chat"] = _stale_chat()

with st.form("answer_room_fixture_send_form", clear_on_submit=False, enter_to_submit=False):
    typed_prompt = st.text_area("Synthetic Council message", key="answer_room_fixture_prompt")
    send_clicked = st.form_submit_button("📨 إرسال إلى المجلس")

if send_clicked and str(typed_prompt or "").strip():
    completed = _completed_chat()
    projection = main._capture_request_answer_room_projection(
        completed,
        REQUEST_ID,
        provider_results=completed["request_records"][0]["results"],
        selected_provider_keys=("groq_cloud",),
        synthesis=completed["request_records"][0]["synthesis"],
    )
    st.session_state["_answer_room_fixture_chat"] = _stale_chat()
    st.session_state["_council_pending_answer_room_projection"] = projection
    st.rerun()

display_chat, projection_request_id = main._request_answer_room_display_chat(
    st.session_state["_answer_room_fixture_chat"],
    st.session_state,
)
# Isolate answer-room presentation from live provider configuration.
main.get_seats = lambda: [
    SimpleNamespace(key="groq_cloud", name="Groq Cloud", label="Groq Cloud")
]
main.provider_zero_cost_policy_block_reason = lambda seat: ""
main._render_agent_rooms(
    display_chat,
    {"groq_cloud": ("synthetic-free-model",)},
    {},
    render_user_room=False,
    render_request_rooms=True,
)
if projection_request_id:
    main._clear_request_answer_room_projection(
        st.session_state,
        CONVERSATION_ID,
        projection_request_id,
    )
st.caption("Synthetic request room fixture; no provider execution occurred.")
