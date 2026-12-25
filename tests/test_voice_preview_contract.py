"""Fast source-level contract for the single inline voice recorder; no browser required."""
from pathlib import Path


def test_inline_audio_input_is_registered_before_the_only_send_action():
    root = Path(__file__).resolve().parents[1]
    source = (root / "main.py").read_text(encoding="utf-8")
    composer_start = source.index('with st.container(key="council-composer-panel"):')
    form_start = source.index("with st.form(", composer_start)
    form_end = source.index("        send_status_slot = st.empty()", form_start)
    form = source[form_start:form_end]

    attachment = form.index(
        'with st.expander("📎 إرفاق ملفات أو صور (اختياري)", expanded=False):'
    )
    voice = form.index("composer_voice_audio = st.audio_input(", attachment)
    send = form.index("send_clicked = st.form_submit_button(", voice)
    readiness = form.index('composer_state = _composer_submission_state(', send)
    assert attachment < voice < send < readiness

    # The former lower-page recorder and its independent send/discard buttons
    # are intentionally removed. History and successful transcript diagnostics
    # remain, but there is only one live audio input in the application.
    room_start = source.index("def _render_user_room(")
    room_end = source.index("_SEAT_EXECUTION_STATUS_LABELS", room_start)
    user_room = source[room_start:room_end]
    assert "st.audio_input(" not in user_room
    assert source.count("st.audio_input(") == 1
    assert 'with st.expander("🎙️ تسجيل رسالة صوتية (اختياري)", expanded=False):' not in source
    assert 'st.button("🎤 إرسال الصوت للمجلس"' not in source
    assert '"🗑️ حذف التسجيل قبل الإرسال"' not in source

    assert "voice_input_key" in form
    assert "voice_chat_scope" in source
    assert "disabled=False" in form
    assert "pending_voice_recording" in form
    assert "fingerprint" in form
    audio_assignment = form.index("composer_voice_audio = st.audio_input(")
    cache_assignment = form.index("if composer_voice_audio is not None:", audio_assignment)
    pending_snapshot = form.index('pending_voice_hint = st.session_state.get("pending_voice_recording")', cache_assignment)
    assert audio_assignment < cache_assignment < pending_snapshot
    assert 'st.session_state["pending_voice_recording"] = {' in form[cache_assignment:pending_snapshot]


def test_android_native_audio_recorder_retains_scoped_microphone_permission_flow():
    root = Path(__file__).resolve().parents[1]
    activity = root.joinpath(
        "android/app/src/main/java/com/mamoussa/aicouncil/MainActivity.java"
    ).read_text(encoding="utf-8")
    manifest = root.joinpath("android/app/src/main/AndroidManifest.xml").read_text(encoding="utf-8")

    assert 'uses-permission android:name="android.permission.RECORD_AUDIO"' in manifest
    assert "public void onPermissionRequest(final PermissionRequest request)" in activity
    assert "handleWebPermissionRequest(request)" in activity
    assert "PermissionRequest.RESOURCE_AUDIO_CAPTURE" in activity
    assert "getAppHost().equalsIgnoreCase(host)" in activity
    assert "Manifest.permission.RECORD_AUDIO" in activity
    assert "request.grant(new String[]{PermissionRequest.RESOURCE_AUDIO_CAPTURE})" in activity
    assert "request.deny()" in activity


def test_android_safe_refresh_keeps_native_recording_and_audio_preview_safe():
    root = Path(__file__).resolve().parents[1]
    activity = root.joinpath(
        "android/app/src/main/java/com/mamoussa/aicouncil/MainActivity.java"
    ).read_text(encoding="utf-8")
    assert "getAttribute('aria-label')" in activity
    assert "data-testid')==='stAudioInputActionButton'" in activity
    assert "label.indexOf('stop recording')" in activity
    assert "label.indexOf('play')" in activity
    assert "label.indexOf('pause')" in activity
