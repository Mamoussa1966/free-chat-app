"""Fast source-level contract for the single inline voice recorder; no browser required."""
from pathlib import Path


def test_inline_audio_input_is_outside_send_form_and_cached_before_submit():
    root = Path(__file__).resolve().parents[1]
    source = (root / "main.py").read_text(encoding="utf-8")
    composer_start = source.index('with st.container(key="council-composer-panel"):')
    form_start = source.index("with st.form(", composer_start)
    send_button = source.index("send_clicked = st.form_submit_button(", form_start)
    form_end = source.index("            with voice_button_col:", send_button)
    audio_input = source.index("composer_voice_audio = st.audio_input(", form_end)
    cache_assignment = source.index("if composer_voice_audio is not None:", audio_input)
    pending_snapshot = source.index('pending_voice_hint = st.session_state.get("pending_voice_recording")', cache_assignment)
    readiness = source.index('composer_state = _composer_submission_state(', pending_snapshot)
    assert composer_start < form_start < send_button < form_end < audio_input < cache_assignment < pending_snapshot < readiness

    assert 'st.text_area(' in source[composer_start:form_start]
    assert 'st.file_uploader(' in source[composer_start:form_start]
    camera_widget = source.index("camera_photo = st.camera_input(", composer_start)
    camera_append = source.index("direct_files.append(camera_photo)", camera_widget)
    folder_picker = source.index("folder_files = _render_attachment_picker()", camera_widget)
    assert camera_widget < camera_append < folder_picker
    assert '"📷 التصوير باستخدام كاميرا الهاتف"' in source
    assert 'disabled=False' in source[form_end:pending_snapshot]
    assert 'st.session_state["pending_voice_recording"] = pending_capture' in source[cache_assignment:pending_snapshot]
    automatic_transcription = source.index("_transcribe_voice_recording_with_gemini(", cache_assignment)
    transcript_stage = source.index('_council_voice_transcript_to_insert', automatic_transcription)
    assert cache_assignment < automatic_transcription < transcript_stage < pending_snapshot
    assert "voice_input_key" in source
    assert "voice_chat_scope" in source
    assert "fingerprint" in source

    room_start = source.index("def _render_user_room(")
    room_end = source.index("_SEAT_EXECUTION_STATUS_LABELS", room_start)
    user_room = source[room_start:room_end]
    assert "st.audio_input(" not in user_room
    assert source.count("st.audio_input(") == 1
    assert 'with st.expander("🎙️ تسجيل رسالة صوتية (اختياري)", expanded=False):' not in source
    assert 'st.button("🎤 إرسال الصوت للمجلس"' not in source
    attachment_actions = source.index('with st.container(key="council-composer-attachment-actions"):')
    plus_control = source.index('with st.popover("➕", help="إضافة صورة أو ملف أو التقاط صورة بالكاميرا"):', attachment_actions)
    delete_shell = source.index('with st.container(key="council-composer-delete-voice-control"):', plus_control)
    delete_button = source.index('discard_voice_transcripts_clicked = st.button(', delete_shell)
    stage_delete = source.index('_stage_voice_transcript_removal(st.session_state, active_voice_chat_id)', delete_button)
    preview = source.index('with st.container(key="council-composer-attachment-preview"):', stage_delete)
    composer_state_gate = source.index('if composer_state["pending_voice_ready"]:', preview)
    assert attachment_actions < plus_control < delete_shell < delete_button < stage_delete < preview < composer_state_gate
    assert '"🗑️ حذف التسجيلات والتفريغات"' in source
    assert "disabled=not voice_delete_available" in source
    assert "_stage_voice_transcript_removal" in source
    assert "linear-gradient(135deg, #e11d48 0%, #be123c 55%, #9f1239 100%)" in source
    assert "background: #800020 !important" not in source
    assert "opacity: .94 !important" in source
    assert "background: #5b2b40 !important" in source
    assert "height: 2.35rem !important" in source
    assert "width: 2.65rem !important" in source
    assert "font-size: 0 !important" in source
    assert 'content: "🗑"' in source
    delete_icon_style = source[source.index(".st-key-council-composer-delete-voice-control button::after {"):source.index("}", source.index(".st-key-council-composer-delete-voice-control button::after {"))]
    assert "position: absolute;" in delete_icon_style
    assert "_council_voice_transcripts_to_remove" in source
    assert "_remove_voice_transcripts_from_prompt(" in source
    assert "voice_transcript_segments" in source
    assert 'حذف التسجيلات والتفريغات' in source
    # Do not override Streamlit's native recorder, waveform, or action-button DOM.
    assert '[data-testid="stAudioInputWaveSurfer"]' not in source
    assert '[data-testid="stAudioInputActionButton"]' not in source
    assert '[data-testid="stAudioInputWaveformTimeCode"]' not in source
    assert '"🎙️ تسجيل صوتي"' in source
    voice_container_start = source.index('with st.container(key="council-composer-voice-button"):')
    voice_container_end = source.index("                    # Stop finalizes native recording.", voice_container_start)
    voice_container_source = source[voice_container_start:voice_container_end]
    assert "composer_voice_audio = st.audio_input(" in voice_container_source
    voice_style_start = source.index("/* Compact, colorful outer recorder tile.")
    voice_style_end = source.index("/* Main-room typography:", voice_style_start)
    voice_style = source[voice_style_start:voice_style_end]
    assert "padding: .06rem .24rem !important" in voice_style
    assert "height: 3.15rem !important" in voice_style
    assert "min-height: 3.15rem !important" in voice_style
    assert "gap: 0 !important" in voice_style
    assert "font-size: 1rem !important" in voice_style
    assert "height: 1.5rem !important" in voice_style
    assert "line-height: 1.25 !important" in voice_style
    assert '<style>' not in voice_container_source
    assert "font-weight: 900 !important" in voice_style
    assert "white-space: nowrap !important" in voice_style
    assert "color: #eff6ff !important" in voice_style
    assert "text-shadow: 0 0 7px rgba(191, 219, 254, .92), 0 0 15px rgba(129, 140, 248, .72) !important" in voice_style
    assert "#7c3aed" in voice_style and "#2563eb" in voice_style and "#0891b2" in voice_style
    assert "grid-template-columns: minmax(0, 1fr) 8rem !important" in source
    assert "width: 8rem !important" in source
    assert "min-width: 8rem !important" in source
    assert '[data-testid="stWidgetLabel"]' in source
    assert "GEMINI_VOICE_TRANSCRIPTION_MODELS" in source
    composer_end = source.index(
        '_startup_phase_record(st.session_state, "composer_server_render", composer_server_started)',
        readiness,
    )
    send_time_transcriber = source[source.index("if send_clicked and not voice_submission:", composer_end):source.index("if voice_submission:", composer_end)]
    assert "_pending_voice_recording_for_send(" in send_time_transcriber
    assert "transcribe_audio_gemini(" not in send_time_transcriber
    native_audio_call = source[source.index("composer_voice_audio = st.audio_input("):source.index("if composer_voice_audio is not None:")]
    assert "width=" not in native_audio_call




def test_android_native_audio_recorder_retains_scoped_microphone_permission_flow():
    root = Path(__file__).resolve().parents[1]
    activity = root.joinpath(
        "android/app/src/main/java/com/mamoussa/aicouncil/MainActivity.java"
    ).read_text(encoding="utf-8")
    manifest = root.joinpath("android/app/src/main/AndroidManifest.xml").read_text(encoding="utf-8")

    assert 'uses-permission android:name="android.permission.RECORD_AUDIO"' in manifest
    assert 'uses-permission android:name="android.permission.MODIFY_AUDIO_SETTINGS"' in manifest
    assert "public void onPermissionRequest(final PermissionRequest request)" in activity
    assert "handleWebPermissionRequest(request)" in activity
    assert "PermissionRequest.RESOURCE_AUDIO_CAPTURE" in activity
    assert "getAppHost().equalsIgnoreCase(host)" in activity
    assert "Manifest.permission.RECORD_AUDIO" in activity
    assert "request.grant(new String[]{PermissionRequest.RESOURCE_AUDIO_CAPTURE})" in activity
    assert "request.deny()" in activity


def test_android_camera_capture_is_on_demand_and_exact_origin_scoped():
    root = Path(__file__).resolve().parents[1]
    activity = root.joinpath(
        "android/app/src/main/java/com/mamoussa/aicouncil/MainActivity.java"
    ).read_text(encoding="utf-8")
    manifest = root.joinpath("android/app/src/main/AndroidManifest.xml").read_text(encoding="utf-8")

    assert 'uses-permission android:name="android.permission.CAMERA"' in manifest
    assert 'uses-feature android:name="android.hardware.camera" android:required="false"' in manifest
    assert 'uses-feature android:name="android.hardware.camera.any" android:required="false"' in manifest
    assert "private PermissionRequest pendingCameraRequest;" in activity
    assert "CAMERA_PERMISSION_REQUEST" in activity
    assert "Manifest.permission.CAMERA" in activity
    assert "PermissionRequest.RESOURCE_VIDEO_CAPTURE" in activity
    policy = activity.split(
        "private void handleWebPermissionRequest(PermissionRequest request)", 1
    )[1].split("    @Override\n    public void onRequestPermissionsResult", 1)[0]
    assert "origin != null" in policy
    assert '"https".equalsIgnoreCase(origin.getScheme())' in policy
    assert "origin.getUserInfo() == null" in policy
    assert "getAppHost().equalsIgnoreCase(host)" in policy
    assert "(origin.getPort() == -1 || origin.getPort() == 443)" in policy
    assert "resources.length != 1" in policy
    assert "PermissionRequest.RESOURCE_VIDEO_CAPTURE.equals(resource)" in policy
    assert "requestPermissions(" in policy
    assert "new String[]{Manifest.permission.CAMERA}" in policy
    assert "request.grant(new String[]{PermissionRequest.RESOURCE_VIDEO_CAPTURE})" in policy
    assert "request.deny()" in policy


def test_android_safe_refresh_keeps_native_recording_and_audio_preview_safe():
    root = Path(__file__).resolve().parents[1]
    activity = root.joinpath(
        "android/app/src/main/java/com/mamoussa/aicouncil/MainActivity.java"
    ).read_text(encoding="utf-8")
    assert "getAttribute('aria-label')" in activity
    assert "data-testid')==='stAudioInputActionButton'" in activity
    assert "label.indexOf('stop recording')" in activity
    assert "label.indexOf('حذف التسجيلات والتفريغات')" in activity
    assert "label.indexOf('play')" in activity
    assert "label.indexOf('pause')" in activity
