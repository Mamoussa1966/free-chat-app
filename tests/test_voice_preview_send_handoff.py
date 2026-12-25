"""Tests for automatic Gemini transcription, editable text handoff and explicit Send."""
from pathlib import Path

import main


ROOT = Path(__file__).resolve().parents[1]


def pending(status="SUCCESS", transcript="recognized words"):
    return {
        "chat_id": "chat-a",
        "audio_bytes": b"voice-bytes",
        "mime": "audio/webm",
        "fingerprint": "sha-a",
        "transcription_status": status,
        "transcript_text": transcript,
        "transcription_model": "gemini-3.6-flash",
        "transcription_seconds": 1.25,
    }


def test_voice_can_only_be_attached_after_explicit_send_and_successful_transcription():
    assert main._pending_voice_recording_for_send(pending(), "chat-a", False) is None
    assert main._pending_voice_recording_for_send(pending(), "other-chat", True) is None
    assert main._pending_voice_recording_for_send(pending("FAILED", ""), "chat-a", True) is None
    assert main._pending_voice_recording_for_send(pending(transcript=""), "chat-a", True) is None
    result = main._pending_voice_recording_for_send(pending(), "chat-a", True)
    assert result["transcript_text"] == "recognized words"
    assert result["audio_bytes"] == b"voice-bytes"
    assert result["fingerprint"] == "sha-a"
    assert result["transcription_model"] == "gemini-3.6-flash"


def test_transcript_is_inserted_into_editable_text_without_losing_existing_text():
    assert main._merge_voice_transcript_into_prompt("", " spoken ") == "spoken"
    assert main._merge_voice_transcript_into_prompt("typed", "spoken") == "typed\n\nspoken"
    assert main._merge_voice_transcript_into_prompt("typed", " ") == "typed"


def test_transcription_helper_uses_only_the_gemini_free_transcriber(monkeypatch):
    calls = []

    def fake_gemini(audio, mime, credential, models):
        calls.append((audio, mime, credential, models))
        return {"status": "SUCCESS", "text": "Arabic voice text", "model": "gemini-3.5-flash-lite"}

    monkeypatch.setattr(main, "transcribe_audio_gemini", fake_gemini)
    result = main._transcribe_voice_recording_with_gemini(
        b"audio",
        "audio/webm;codecs=opus",
        {"gemini": "test-key"},
        {"gemini": ("gemini-3.6-flash",)},
    )
    assert result["status"] == "SUCCESS"
    assert result["text"] == "Arabic voice text"
    assert calls == [
        (b"audio", "audio/webm;codecs=opus", "test-key", ("gemini-3.5-flash-lite", "gemini-3.1-flash-lite"))
    ]


def test_audio_over_eight_megabytes_never_calls_gemini(monkeypatch):
    called = False

    def forbidden(*args, **kwargs):
        nonlocal called
        called = True
        raise AssertionError("over-limit audio must be rejected locally")

    monkeypatch.setattr(main, "transcribe_audio_gemini", forbidden)
    result = main._transcribe_voice_recording_with_gemini(
        b"x" * (main.MAX_VOICE_BYTES + 1),
        "audio/wav",
        {"gemini": "key"},
        {"gemini": ("gemini-3.6-flash",)},
    )
    assert result["status"] == "FAILED"
    assert "audio_too_large" in result["error"]
    assert called is False


def test_production_transcription_happens_after_stop_and_before_explicit_send():
    source = (ROOT / "main.py").read_text(encoding="utf-8")
    composer_start = source.index('with st.container(key="council-composer-panel"):')
    textarea = source.index("typed_prompt = st.text_area(", composer_start)
    actions = source.index('with st.container(key="council-composer-actions"):', textarea)
    form_start = source.index("with st.form(", actions)
    send_button = source.index("send_clicked = st.form_submit_button(", form_start)
    voice_column = source.index("with voice_button_col:", send_button)
    recorder = source.index("composer_voice_audio = st.audio_input(", voice_column)
    capture = source.index("if composer_voice_audio is not None:", recorder)
    automatic_transcribe = source.index("_transcribe_voice_recording_with_gemini(", capture)
    stage = source.index('_council_voice_transcript_to_insert', automatic_transcribe)
    composer_done = source.index('_startup_phase_record(st.session_state, "composer_server_render"', stage)
    request_pending = source.index("if send_clicked and not voice_submission:", composer_done)
    request_gate = source.index("if prompt or attachments:", request_pending)
    request_dispatch = source.index("selected_seat_keys=selected_provider_keys", request_gate)

    assert textarea < actions < form_start < send_button < voice_column < recorder < capture
    assert capture < automatic_transcribe < stage < composer_done < request_pending < request_gate < request_dispatch
    assert "gemini_voice_ready" not in source
    assert "اختر Gemini صراحةً ضمن المشاركين" not in source
    assert 'if "gemini" not in set(selected_provider_keys):' not in source
    assert "_merge_voice_transcript_into_prompt(" in source
    assert "إعادة التفريغ باستخدام Gemini" in source
    send_handoff = source[request_pending:request_gate]
    assert "_pending_voice_recording_for_send(" in send_handoff
    assert "transcribe_audio_gemini(" not in send_handoff
    assert 'key=f"send_message_{st.session_state.input_nonce}"' in source
    assert 'type="primary"' in source
    assert source.count("st.audio_input(") == 1
    composer_source = source[composer_start:composer_done]
    assert composer_source.count("st.form_submit_button(") == 1



def test_discard_removes_three_voice_transcripts_and_preserves_manual_text():
    text = "typed by user"
    segments = []
    for transcript in ("first voice message", "second voice message", "third voice message"):
        prefix = text.rstrip()
        text = main._merge_voice_transcript_into_prompt(prefix, transcript)
        segments.append({"text": transcript, "prefix": prefix})
    assert main._remove_voice_transcripts_from_prompt(text, segments) == "typed by user"


def test_discard_removes_voice_segment_when_manual_text_was_added_after_it():
    text = "typed\n\nfirst voice message\n\nmanual addition"
    segment = {"text": "first voice message", "prefix": "typed"}
    assert main._remove_voice_transcripts_from_prompt(text, [segment]) == (
        "typed\n\nmanual addition"
    )


def test_discard_preserves_manual_duplicate_phrase_after_voice_text():
    # The original voice phrase was inserted into an empty box; the owner then
    # typed the same words manually. Discard must remove the first, not the second.
    text = "hello\n\nhello"
    segment = {"text": "hello", "prefix": ""}
    assert main._remove_voice_transcripts_from_prompt(text, [segment]) == "hello"
