"""Fast source-level contract for the single inline voice recorder; no browser required."""
from pathlib import Path


def test_inline_audio_input_is_outside_send_form_and_cached_before_submit():
    root = Path(__file__).resolve().parents[1]
    source = (root / "main.py").read_text(encoding="utf-8")
    composer_start = source.index('with st.container(key="council-composer-panel"):')
    action_start = source.index('    with st.container(key="council-composer-actions"):', composer_start)
    feedback_start = source.index('    with st.container(key="council-composer-feedback"):', action_start)
    composer_end = source.index(
        '_startup_phase_record(st.session_state, "composer_server_render", composer_server_started)',
        feedback_start,
    )
    composer_card = source[composer_start:action_start]
    actions = source[action_start:feedback_start]
    feedback = source[feedback_start:composer_end]

    form_start = actions.index("with st.form(")
    send_button = actions.index("send_clicked = st.form_submit_button(", form_start)
    voice_column = actions.index("with voice_button_col:", send_button)
    audio_input = actions.index("composer_voice_audio = st.audio_input(", voice_column)
    capture = actions.index("if composer_voice_audio is not None:", audio_input)
    cache_assignment = actions.index('st.session_state["pending_voice_recording"] = pending_capture', capture)
    pending_snapshot = feedback.index('pending_voice_hint = st.session_state.get("pending_voice_recording")')
    readiness = feedback.index('composer_state = _composer_submission_state(', pending_snapshot)

    assert composer_start < action_start < feedback_start < composer_end
    assert form_start < send_button < voice_column < audio_input < capture < cache_assignment
    assert pending_snapshot < readiness
    assert 'st.text_area(' in composer_card
    assert 'st.file_uploader(' in composer_card
    assert 'height=112,' in composer_card

    camera_widget = composer_card.index("camera_photo = st.camera_input(")
    camera_append = composer_card.index("direct_files.append(camera_photo)", camera_widget)
    folder_picker = composer_card.index("folder_files = _render_attachment_picker()", camera_widget)
    assert camera_widget < camera_append < folder_picker
    assert '"📷 التصوير باستخدام كاميرا الهاتف"' in composer_card
    assert 'disabled=False' in actions
    assert 'st.session_state["pending_voice_recording"] = pending_capture' in actions
    automatic_transcription = actions.index("_transcribe_voice_recording_with_selected_provider(", capture)
    transcript_stage = actions.index("_council_voice_transcript_to_insert", automatic_transcription)
    assert capture < automatic_transcription < cache_assignment < transcript_stage
    assert "voice_input_key" in source
    assert "voice_chat_scope" in source
    assert "fingerprint" in source

    attachment_actions = composer_card.index('with st.container(key="council-composer-attachment-actions"):')
    plus_control = composer_card.index('with st.popover("➕", help="إضافة صورة أو ملف أو التقاط صورة بالكاميرا"):', attachment_actions)
    delete_shell = composer_card.index('with st.container(key="council-composer-delete-voice-control"):', plus_control)
    delete_button = composer_card.index('clear_composer_clicked = st.button(', delete_shell)
    stage_delete = composer_card.index('_stage_voice_transcript_removal(st.session_state, active_voice_chat_id)', delete_button)
    preview = composer_card.index('with st.container(key="council-composer-attachment-preview"):', stage_delete)
    composer_state_gate = feedback.index('if composer_state["pending_voice_ready"]:', readiness)
    assert attachment_actions < plus_control < delete_shell < delete_button < stage_delete < preview
    assert action_start < feedback_start
    assert 0 <= composer_state_gate < len(feedback)
    assert '"🗑️ مسح النص"' in composer_card
    assert '"🗑️ مسح النص · حذف التسجيلات والتفريغات"' in composer_card
    assert 'if voice_delete_available else "🗑️ مسح النص"' in composer_card
    assert "disabled=False" in composer_card
    assert "textarea contains client-side" in composer_card
    assert "if voice_delete_available:" in composer_card
    assert "_advance_composer_text_nonce(st.session_state)" in composer_card
    assert "_stage_voice_transcript_removal" in composer_card
    assert "background: #800020 !important" not in source
    assert "opacity: .94 !important" in source
    assert "background: #5b2b40 !important" in source
    delete_control_start = source.index(".st-key-council-composer-delete-voice-control button {")
    delete_control_end = source.index("/* One fixed horizontal action row", delete_control_start)
    delete_control_style = source[delete_control_start:delete_control_end]
    assert "linear-gradient(145deg, #f43f5e 0%, #e11d48 58%, #be123c 100%)" in delete_control_style
    assert "height: 2.2rem !important" in delete_control_style
    assert "width: 2.2rem !important" in delete_control_style
    assert "box-shadow: none !important" in delete_control_style
    assert "filter: none !important" in delete_control_style
    assert "transform: none !important" in delete_control_style
    delete_icon_start = delete_control_style.index(".st-key-council-composer-delete-voice-control button::after {")
    delete_icon_style = delete_control_style[delete_icon_start:delete_control_style.index("}", delete_icon_start)]
    assert 'content: "";' in delete_icon_style
    assert 'background-image: url("data:image/svg+xml,' in delete_icon_style
    assert "background-size: 16px 16px;" in delete_icon_style
    assert "position: absolute;" in delete_icon_style
    assert "_council_voice_transcripts_to_remove" in source
    assert "_remove_voice_transcripts_from_prompt(" in source
    assert "voice_transcript_segments" in source
    assert "مسح جميع النصوص في مربع الرسالة" in source
    assert '[data-testid="stAudioInputWaveSurfer"]' not in source
    assert '[data-testid="stAudioInputActionButton"]' not in source
    assert '[data-testid="stAudioInputWaveformTimeCode"]' not in source
    assert '"🎙️ تسجيل صوتي"' in source
    voice_container_start = actions.index('with st.container(key="council-composer-voice-button"):')
    voice_container_end = actions.index("# Stop finalizes native recording.", voice_container_start)
    voice_container_source = actions[voice_container_start:voice_container_end]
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
    assert "grid-template-columns: minmax(0, 1fr) 8rem 2.4rem !important" in source
    assert "width: 2.4rem !important" in source
    assert "min-width: 2.4rem !important" in source
    assert "column-gap: 0 !important" in source
    assert "padding: 0.55rem 0.2rem !important" in source
    assert "width: 8rem !important" in source
    assert "min-width: 8rem !important" in source
    assert "st-key-council-composer-transcriber-select" in source
    assert '[data-testid="stWidgetLabel"]' in source
    assert "GEMINI_VOICE_TRANSCRIPTION_MODELS" in source
    assert "GROQ_VOICE_TRANSCRIPTION_MODELS" in source
    assert 'options=("gemini", *GROQ_VOICE_TRANSCRIPTION_MODELS)' in source
    assert 'with st.popover("⌄", help="فتح قائمة محرك التفريغ")' in actions
    assert 'st.markdown("**محرك التفريغ**")' in actions
    assert 'st.caption("اختر نموذجًا لتفريغ الصوت إلى نص")' in actions
    assert actions.index('st.markdown("**محرك التفريغ**")') < actions.index(
        'st.caption("اختر نموذجًا لتفريغ الصوت إلى نص")'
    ) < actions.index("st.radio(")
    assert 'st.radio(' in actions
    assert 'label_visibility="collapsed"' in actions
    assert '"gemini": "Gemini"' in actions
    assert '"whisper-large-v3": "Whisper Large v3"' in actions
    assert '"whisper-large-v3-turbo": "Whisper Turbo"' in actions
    assert '"whisper-large-v3": "Whisper Large v3"' in source
    assert '"whisper-large-v3-turbo": "Whisper Turbo"' in source

    room_start = source.index("def _render_user_room(")
    room_end = source.index("_SEAT_EXECUTION_STATUS_LABELS", room_start)
    user_room = source[room_start:room_end]
    assert "st.audio_input(" not in user_room
    assert source.count("st.audio_input(") == 1
    assert 'with st.expander("🎙️ تسجيل رسالة صوتية (اختياري)", expanded=False):' not in source
    assert 'st.button("🎤 إرسال الصوت للمجلس"' not in source

    send_time_start = source.index("if send_clicked and not voice_submission:", composer_end)
    send_time_end = source.index("if voice_submission:", send_time_start)
    send_time_transcriber = source[send_time_start:send_time_end]
    assert "_pending_voice_recording_for_send(" in send_time_transcriber
    assert "transcribe_audio_gemini(" not in send_time_transcriber
    native_audio_start = source.index("composer_voice_audio = st.audio_input(", action_start)
    native_audio_end = source.index("if composer_voice_audio is not None:", native_audio_start)
    native_audio_call = source[native_audio_start:native_audio_end]
    assert "width=" not in native_audio_call


def test_voice_transcriber_selector_state_is_shared_between_both_controls():
    import main

    state = {
        "participant": "whisper-large-v3-turbo",
        "composer": "gemini",
        "canonical": "gemini",
    }
    selected = main._sync_voice_transcriber_selection_state(
        state, "participant", "composer", "canonical"
    )
    assert selected == "whisper-large-v3-turbo"
    assert state["canonical"] == "whisper-large-v3-turbo"
    assert state["composer"] == "whisper-large-v3-turbo"

    state["composer"] = "whisper-large-v3"
    selected = main._sync_voice_transcriber_selection_state(
        state, "composer", "participant", "canonical"
    )
    assert selected == "whisper-large-v3"
    assert state["canonical"] == "whisper-large-v3"
    assert state["participant"] == "whisper-large-v3"

    state["participant"] = "not-allowlisted"
    selected = main._sync_voice_transcriber_selection_state(
        state, "participant", "composer", "canonical"
    )
    assert selected == "gemini"
    assert state["canonical"] == "gemini"
    assert state["composer"] == "gemini"


def test_voice_transcriber_selector_is_available_in_participants_and_right_of_recorder():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    participant_start = source.index('with st.expander("🎛️ اختيار المشاركين في هذه الرسالة"')
    participant_end = source.index('_startup_phase_record(st.session_state, "participant_controls_render"', participant_start)
    participant_panel = source[participant_start:participant_end]
    assert 'st.selectbox(' in participant_panel
    assert '"محرك التفريغ"' in participant_panel
    assert '"gemini": "Gemini"' in participant_panel
    assert '"whisper-large-v3": "Whisper Large v3"' in participant_panel
    assert '"whisper-large-v3-turbo": "Whisper Turbo"' in participant_panel
    assert 'on_change=_voice_transcriber_widget_changed' in participant_panel
    assert "voice_transcriber_participant_key" in participant_panel

    assert 'grid-template-columns: minmax(0, 1fr) 8rem 2.4rem !important' in source
    actions_start = source.index('with st.container(key="council-composer-actions"):')
    actions_end = source.index('with st.container(key="council-composer-feedback"):', actions_start)
    actions = source[actions_start:actions_end]
    assert 'with st.popover("⌄", help="فتح قائمة محرك التفريغ")' in actions
    assert 'st.markdown("**محرك التفريغ**")' in actions
    assert 'st.radio(' in actions
    assert '"whisper-large-v3": "Whisper Large v3"' in actions
    assert '"whisper-large-v3-turbo": "Whisper Turbo"' in actions
    assert 'on_change=_voice_transcriber_widget_changed' in actions
    assert 'label_visibility="collapsed"' in actions
    assert 'voice_transcriber_composer_key' in actions
    assert 'grid-column: 3 !important;' in source
    assert 'grid-column: 2 !important;' in source
    assert 'width: 2.4rem !important' in source
    assert '[data-testid="stTooltipContent"]' in source
    assert '[data-testid="stTooltipContent"] *' in source
    assert 'max-height: min(70dvh, 30rem) !important' in source
    assert 'overflow-y: auto !important' in source
    assert '-webkit-line-clamp: unset !important' in source
    assert 'overflow-wrap: anywhere !important' in source
    assert 'max-width: calc(100vw - 1.5rem) !important' in source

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



def test_composer_clear_button_contract_includes_manual_text_and_voice_transcripts():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    button_start = source.index('clear_composer_clicked = st.button(')
    button_end = source.index('preview_files = [', button_start)
    button = source[button_start:button_end]
    assert "clear_button_label" in button
    assert '"🗑️ مسح النص"' in source
    assert '"🗑️ مسح النص · حذف التسجيلات والتفريغات"' in source
    assert "disabled=False" in button
    assert "مسح جميع النصوص في مربع الرسالة" in button
    assert "لا يحذف المرفقات المختارة" in button
    assert "_advance_composer_text_nonce(st.session_state)" in button
    assert "_stage_voice_transcript_removal(st.session_state, active_voice_chat_id)" in button
