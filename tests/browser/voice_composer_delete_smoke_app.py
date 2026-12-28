"""Isolated browser harness for the production composer clear-all transition.

This harness uses the same voice cleanup helper as main.py but has no providers,
credentials, persistence, or Request/Message/Round dispatch.
"""
import streamlit as st

import main


st.set_page_config(page_title="اختبار مسح نص مربع الكتابة", layout="centered")
st.title("اختبار مسح نص مربع الكتابة")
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
    st.session_state["delete_test_text_nonce"] = 0
    st.session_state["delete_test_initial_text"] = (
        "manual opening\\n\\nvoice transcript one\\n\\n"
        "voice transcript two\\n\\nmanual closing"
    )

state = st.session_state["delete_test_state"]
text_nonce = int(st.session_state.get("delete_test_text_nonce") or 0)
typed_text = st.text_area(
    "اختبار نص الرسالة",
    value=st.session_state.pop("delete_test_initial_text", ""),
    key=f"delete_test_composer_text_{text_nonce}",
    height=150,
    max_chars=20000,
)

voice_delete_available = bool(
    state.get("voice_transcript_segments", {}).get("delete-chat")
    or (
        isinstance(state.get("pending_voice_recording"), dict)
        and state["pending_voice_recording"].get("audio_bytes")
    )
)
clear_available = bool(typed_text or voice_delete_available)
clear_label = (
    "🗑️ مسح النص · حذف التسجيلات والتفريغات"
    if voice_delete_available else "🗑️ مسح النص"
)
if st.button(
    clear_label,
    key=f"delete_test_button_{text_nonce}",
    disabled=not clear_available,
):
    if voice_delete_available:
        main._stage_voice_transcript_removal(state, "delete-chat")
    st.session_state["delete_test_text_nonce"] = text_nonce + 1
    st.rerun()

st.caption("لم يتم إرسال أي رسالة إلى المجلس.")
