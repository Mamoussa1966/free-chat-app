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


def test_production_inline_recorder_and_explicit_send_reach_one_request_path():
    source = (ROOT / "main.py").read_text(encoding="utf-8")
    run_start = source.index("def run_app()")
    composer_start = source.index('with st.container(key="council-composer-panel"):', run_start)
    form_start = source.index("with st.form(", composer_start)
    audio_input = source.index("composer_voice_audio = st.audio_input(", form_start)
    send_button = source.index("send_clicked = st.form_submit_button(", audio_input)
    form_end = source.index("        send_status_slot = st.empty()", send_button)

    transcription_start = source.index(
        "if send_clicked and not voice_submission and composer_voice_audio is not None:",
        form_end,
    )
    transcription_end = source.index(
        "    # A Send rerun executes the Request later in this script.",
        transcription_start,
    )
    transcription_gate = source[transcription_start:transcription_end]
    voice_submission = source.index("if voice_submission:", transcription_end)
    request_gate = source.index("if prompt or attachments:", voice_submission)
    request_dispatch = source.index(
        "selected_seat_keys=selected_provider_keys",
        request_gate,
    )

    assert form_start < audio_input < send_button < form_end
    assert transcription_start < transcription_end < voice_submission < request_gate < request_dispatch
    assert 'disabled=False' in source[form_start:send_button]
    cache_assignment = source.index('if composer_voice_audio is not None:', audio_input)
    cache_snapshot = source.index('pending_voice_hint = st.session_state.get("pending_voice_recording")', cache_assignment)
    assert audio_input < cache_assignment < cache_snapshot < send_button
    assert '"gemini" not in set(selected_provider_keys)' in transcription_gate
    assert "_provider_selection_preflight(" in transcription_gate
    assert "MAX_VOICE_BYTES" in transcription_gate
    assert "voice_fingerprints" in transcription_gate
    assert "transcribe_audio_gemini(" in transcription_gate
    assert "voice_submission = (transcript_text, audio_bytes, mime, fingerprint)" in transcription_gate
    assert '"📨 إرسال إلى المجلس"' in source[send_button:form_end]

    # The voice transcript joins the same message and Request envelope. The
    # original user message, audio attachment, and canonical identity are
    # committed by the existing one-pass Request path.
    message_prompt = source.index("if voice_submission:", voice_submission)
    assert "transcript" in source[message_prompt:request_gate]
    assert "voice_audio" in source[message_prompt:request_gate]
    assert "record_message(chat, user_message_id, \"user\", prompt," in source
    assert "attach_request_identity(record0, chat, user_message_id, request_id)" in source
    assert "sync_v26_message_record(chat, user_message_id, request_id, \"user\"," in source
    assert "results = _run_council(" in source[request_gate:]


