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


def test_discard_removes_three_voice_transcripts_but_preserves_manual_text():
    text = "manual message"
    text = main._merge_voice_transcript_into_prompt(text, "first recording")
    text = main._merge_voice_transcript_into_prompt(text, "second recording")
    text = main._merge_voice_transcript_into_prompt(text, "third recording")
    assert main._remove_voice_transcripts_from_prompt(
        text, ["first recording", "second recording", "third recording"]
    ) == "manual message"


def test_discard_removes_voice_block_when_manual_text_was_added_after_it():
    text = "manual before\n\nvoice transcript\n\nmanual after"
    assert main._remove_voice_transcripts_from_prompt(text, ["voice transcript"]) == (
        "manual before\n\nmanual after"
    )


def test_discard_stages_all_voice_transcripts_for_active_chat_and_preserves_manual_text():
    state = {
        "voice_transcript_segments": {
            "chat-a": [
                {"fingerprint": "one", "text": "voice one"},
                {"fingerprint": "two", "text": "voice two"},
            ],
            "chat-b": [{"fingerprint": "other", "text": "other chat transcript"}],
        },
        "pending_voice_recording": {
            "chat_id": "chat-a",
            "audio_bytes": b"pending-audio",
            "transcript_text": "voice two",
        },
        "_council_voice_transcript_to_insert": {
            "chat_id": "chat-a",
            "fingerprint": "three",
            "text": "voice three",
        },
        "last_voice_transcription": {"chat_id": "chat-a", "text": "voice three"},
        "voice_nonce": 4,
    }
    transcript_texts = main._stage_voice_transcript_removal(state, "chat-a")
    prompt = "manual opening\n\nvoice one\n\nvoice two\n\nvoice three\n\nmanual closing"

    assert main._remove_voice_transcripts_from_prompt(prompt, transcript_texts) == (
        "manual opening\n\nmanual closing"
    )
    assert state["pending_voice_recording"] == {}
    assert "chat-a" not in state["voice_transcript_segments"]
    assert "chat-b" in state["voice_transcript_segments"]
    assert "_council_voice_transcript_to_insert" not in state
    assert state["last_voice_transcription"] == {}
    assert state["voice_nonce"] == 5


def test_discard_does_not_delete_manual_text_that_only_contains_a_transcript_substring():
    text = "manual sentence mentioning voice transcript as ordinary words"
    assert main._remove_voice_transcripts_from_prompt(text, ["voice transcript"]) == text


def test_discard_removes_repeated_identical_transcripts_as_separate_voice_blocks():
    text = "manual\n\nrepeat this\n\nrepeat this\n\nmanual ending"
    assert main._remove_voice_transcripts_from_prompt(
        text, ["repeat this", "repeat this"]
    ) == "manual\n\nmanual ending"


class _FakeCameraPhoto:
    name = "camera.jpg"
    type = "image/jpeg"

    @staticmethod
    def getvalue():
        return b"\xff\xd8\xffcamera-photo"


def test_phone_camera_photo_uses_existing_validated_attachment_pipeline():
    attached = main._submission_files([_FakeCameraPhoto()], [])
    assert len(attached) == 1
    assert attached[0]["name"] == "camera.jpg"
    assert attached[0]["mime"] == "image/jpeg"
    assert len(attached[0]["sha256"]) == 64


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
    automatic_transcribe = source.index("_transcribe_voice_recording_with_selected_provider(", capture)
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
    assert "إعادة التفريغ عبر {retry_provider_label}" in source
    send_handoff = source[request_pending:request_gate]
    assert "_pending_voice_recording_for_send(" in send_handoff
    assert "transcribe_audio_gemini(" not in send_handoff
    assert 'key=f"send_message_{st.session_state.input_nonce}"' in source
    assert 'type="primary"' in source
    assert source.count("st.audio_input(") == 1
    composer_source = source[composer_start:composer_done]
    assert composer_source.count("st.form_submit_button(") == 1


def test_selected_transcription_provider_routes_only_to_the_chosen_whisper_model(monkeypatch):
    calls = []

    def fake_groq(audio, mime, credentials, model):
        calls.append((audio, mime, credentials, model))
        return {"status": "SUCCESS", "text": "Whisper Arabic text", "model": model, "seconds": 0.4}

    monkeypatch.setattr(main, "_transcribe_voice_recording_with_groq", fake_groq)
    result = main._transcribe_voice_recording_with_selected_provider(
        b"audio",
        "audio/webm",
        "whisper-large-v3-turbo",
        {"groq_cloud": "test-key"},
        {},
    )
    assert result["status"] == "SUCCESS"
    assert result["text"] == "Whisper Arabic text"
    assert calls == [(b"audio", "audio/webm", {"groq_cloud": "test-key"}, "whisper-large-v3-turbo")]


def test_pending_voice_send_retains_the_provider_used_for_this_recording():
    result = main._pending_voice_recording_for_send(
        {
            "chat_id": "chat-a",
            "audio_bytes": b"audio",
            "mime": "audio/webm",
            "fingerprint": "sha-a",
            "transcription_status": "SUCCESS",
            "transcript_text": "recognized words",
            "transcription_provider": "whisper-large-v3",
        },
        "chat-a",
        True,
    )
    assert result["transcription_provider"] == "whisper-large-v3"
