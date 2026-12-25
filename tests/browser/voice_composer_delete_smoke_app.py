"""Isolated browser harness for the production voice-transcript deletion state transition.

This harness uses the same pure helpers as main.py but has no providers, credentials,
persistence, or Request/Message/Round dispatch.
"""
import streamlit as st

import main


st.set_page_config(page_title="اختبار حذف تفريغات الصوت", layout="centered")
st.title("اختبار حذف تفريغات الصوت")
st.caption("اختبار محلي معزول؛ لا يستخدم Gemini ولا يرسل أي رسالة.")

if "delete_test_state" not in st.session_state:
    st.session_state["delete_test_state"] = {
        "voice_transcript_segments": {
            "delete-chat": [
                {"fingerprint": "voice-one", "text": "voice transcript one"},
                {"fingerprint": "voice-two", "text": "voice transcript two"},
            ],
        },
        "pending_voice_recording": {
            "chat_id": "delete-chat",
            "audio_bytes": b"synthetic-audio",
            "transcript_text": "voice transcript two",
        },
        "last_voice_transcription": {
            "chat_id": "delete-chat",
            "text": "voice transcript two",
        },
        "voice_nonce": 0,
    }
    st.session_state["delete_test_composer_text"] = (
        "manual opening\n\nvoice transcript one\n\n"
        "voice transcript two\n\nmanual closing"
    )

pending_removal = st.session_state.pop("delete_test_pending_removal", None)
if isinstance(pending_removal, list):
    st.session_state["delete_test_composer_text"] = (
        main._remove_voice_transcripts_from_prompt(
            st.session_state.get("delete_test_composer_text", ""),
            pending_removal,
        )
    )

state = st.session_state["delete_test_state"]
st.text_area(
    "اختبار نص الرسالة",
    key="delete_test_composer_text",
    height=150,
    max_chars=20000,
)

delete_enabled = bool(
    state.get("voice_transcript_segments", {}).get("delete-chat")
    or (
        isinstance(state.get("pending_voice_recording"), dict)
        and state["pending_voice_recording"].get("audio_bytes")
    )
)
if st.button(
    "🗑️ حذف التسجيلات والتفريغات",
    key="delete_test_button",
    disabled=not delete_enabled,
):
    st.session_state["delete_test_pending_removal"] = (
        main._stage_voice_transcript_removal(state, "delete-chat")
    )
    st.rerun()

st.caption("لم يتم إرسال أي رسالة إلى المجلس.")
st.caption(
    "DELETE_TEST_PENDING="
    + ("true" if st.session_state.get("delete_test_pending_removal") is not None else "false")
)
