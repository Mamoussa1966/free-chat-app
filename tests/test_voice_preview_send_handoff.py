"""Regression tests for handing a captured voice preview into the council request path."""
from pathlib import Path

from main import _pending_voice_recording_for_send


ROOT = Path(__file__).resolve().parents[1]


def test_pending_voice_is_not_submitted_without_explicit_send():
    pending = {
        "chat_id": "chat-a",
        "audio_bytes": b"real-audio-bytes",
        "mime": "audio/webm",
        "fingerprint": "fingerprint-a",
    }

    assert _pending_voice_recording_for_send(pending, "chat-a", False) is None
    assert _pending_voice_recording_for_send(pending, "chat-b", True) is None
    assert _pending_voice_recording_for_send({}, "chat-a", True) is None


def test_pending_voice_for_active_chat_preserves_audio_and_identity():
    pending = {
        "chat_id": "chat-a",
        "audio_bytes": bytearray(b"captured-audio"),
        "mime": "audio/webm;codecs=opus",
        "fingerprint": "fingerprint-a",
    }

    result = _pending_voice_recording_for_send(pending, "chat-a", True)

    assert result == {
        "chat_id": "chat-a",
        "audio_bytes": b"captured-audio",
        "mime": "audio/webm;codecs=opus",
        "fingerprint": "fingerprint-a",
    }


def test_pending_voice_resolver_rejects_invalid_audio_and_generates_missing_fingerprint():
    assert _pending_voice_recording_for_send(
        {"chat_id": "chat-a", "audio_bytes": "not-bytes"}, "chat-a", True
    ) is None
    assert _pending_voice_recording_for_send(
        {"chat_id": "chat-a", "audio_bytes": b""}, "chat-a", True
    ) is None

    result = _pending_voice_recording_for_send(
        {"chat_id": "chat-a", "audio_bytes": b"captured-audio", "mime": ""},
        "chat-a",
        True,
    )
    assert result is not None
    assert result["audio_bytes"] == b"captured-audio"
    assert result["mime"] == "audio/wav"
    assert result["fingerprint"]


def test_production_preview_and_global_send_are_connected_to_request_path():
    source = (ROOT / "main.py").read_text(encoding="utf-8")
    preview_start = source.index("def _render_user_room(")
    audio_input = source.index('st.audio_input("🎙️ تسجيل رسالة صوتية"', preview_start)
    cache = source.index('st.session_state["pending_voice_recording"] = {', audio_input)
    preview = source.index("st.audio(audio_bytes, format=mime)", cache)
    discard = source.index('"🗑️ حذف التسجيل قبل الإرسال"', preview)
    room_send = source.index('st.button("🎤 إرسال الصوت للمجلس"', discard)

    resolver_start = source.index("def _pending_voice_recording_for_send(")
    form_start = source.index("with st.form(", resolver_start)
    composer_start = source.index('typed_prompt = st.text_area(', form_start)
    global_send = source.index("send_clicked = st.form_submit_button(", form_start)
    send_end = source.index("\n\n    prompt = ", global_send)
    handoff = source.index("pending_voice = _pending_voice_recording_for_send(", send_end)
    transcription = source.index("transcription = transcribe_audio_gemini(", handoff)
    voice_submission = source.index("voice_submission = (transcript_text, audio_bytes, mime, fingerprint)", transcription)
    request_gate = source.index("if prompt or attachments:", voice_submission)
    request_dispatch = source.index(
        "selected_seat_keys=selected_provider_keys",
        request_gate,
    )

    assert audio_input < cache < preview < discard < room_send
    assert global_send < send_end < handoff < transcription < voice_submission < request_gate < request_dispatch
    assert '"📨 إرسال إلى المجلس"' in source[global_send:send_end]
    send_block = source[global_send:send_end]
    assert "disabled=(" in send_block
    assert 'not composer_state["can_submit"]' in send_block
    assert "(not selected_provider_keys and not save_without_ai)" in send_block
    assert "(require_two_provider_test and len(selected_provider_keys) < 2)" in send_block
    assert "enter_to_submit=False" in source[form_start:global_send]
    assert 'st.session_state["pending_voice_recording"] = {}' in source
    assert 'st.session_state["pending_voice_recording"] = {}' in source[source.index('def _cleanup_voice_media_after_chat_delete'):]
