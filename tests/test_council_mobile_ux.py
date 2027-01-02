from __future__ import annotations

import json
from pathlib import Path

import main


def test_composer_placeholder_is_three_arabic_lines_and_send_label_is_prominent():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    composer_start = source.index('typed_prompt = st.text_area(')
    composer_end = source.index('active_voice_chat_id =', composer_start)
    composer = source[composer_start:composer_end]
    expected_placeholder = (
        'placeholder="اكتب رسالتك هنا…\\n'
        'لإضافة سطر جديد، تابع الكتابة «Enter»\\n'
        'ثم اضغط «إرسال إلى المجلس»."'
    )
    assert expected_placeholder in composer
    assert "تابع الكتابة «Enter»" in composer

    textarea_start = source.index(".st-key-council-composer-panel textarea {")
    textarea_end = source.index("/* Keep the delete action inside the textarea footer", textarea_start)
    textarea_css = source[textarea_start:textarea_end]
    assert "direction: rtl !important;" in textarea_css
    assert "text-align: right !important;" in textarea_css
    assert "font-size: 1rem !important;" in textarea_css
    assert "font-size: 0.94rem !important;" in textarea_css
    assert "line-height: 1.5 !important;" in textarea_css
    assert "min-height: 7rem !important;" in textarea_css
    assert "max-height: 24rem !important;" in textarea_css
    assert "resize: none !important;" in textarea_css
    assert "touch-action: none !important;" in source
    frame_start = source.index(".st-key-council-composer-panel {")
    frame_end = source.index("}", frame_start)
    frame_css = source[frame_start:frame_end]
    assert "padding: 0.35rem 0.65rem;" in frame_css
    assert "border-radius: 22px;" in frame_css
    assert "border: 1px solid rgba(13, 148, 136, 0.46);" in frame_css

    send_start = source.index(".st-key-council-composer-actions [data-testid=\"stButton\"] button {")
    send_end = source.index("/* Compact, colorful outer recorder tile.", send_start)
    send_css = source[send_start:send_end]
    assert "font-size: clamp(1.02rem, 4.2vw, 1.08rem) !important;" in send_css
    assert "font-weight: 900 !important;" in send_css


def test_mobile_layout_restores_original_spacing_and_preserves_owner_approved_button_height():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    shell_start = source.index("def _render_main_room_shell()")
    shell_end = source.index("def _active_chat_without_initialization()", shell_start)
    shell = source[shell_start:shell_end]
    assert "--council-brand-height: 66.6667vw;" in shell
    assert "object-fit: contain;" in shell
    assert ".st-key-council-room-intro {" in shell
    assert "margin: 0 0 0.35rem;" in shell
    assert "margin: 0 0 0.18rem;" in shell
    assert "padding: 0.48rem 0.8rem;" in shell
    assert "margin: 0.35rem 0 0.65rem;" in shell
    assert "padding: 0.55rem;" in shell
    assert "height: 4.9rem !important;" not in shell
    assert 'with st.container(key="council-composer-actions"):' in source
    assert source.index('with st.container(key="council-composer-panel"):') < source.index('with st.container(key="council-composer-actions"):')
    assert "host.__aiCouncilComposerResizeInstalled = true;" in source
    assert "host[heightKey] = nextHeight;" in source
    assert 'doc.addEventListener("pointerdown", startResize, true)' in source
    assert 'doc.addEventListener("pointermove", moveResize, true)' in source
    assert 'doc.addEventListener("pointerup", finishResize, true)' in source
    assert "const withinGrip =" in source
    assert "event.stopPropagation();" in source
    assert 'handle.setAttribute("data-resize-active", "true")' in source
    assert "width: 3.5rem !important;" in source
    assert "height: 2.75rem !important;" in source
    assert "setTextareaHeight(currentHeight + 24)" in source
    assert 'aria-label", "اسحب لزيادة أو تقليل ارتفاع مربع الكتابة"' in source
    brand_start = shell.index(".st-key-council-brand {")
    brand_end = shell.index("/* Streamlit wraps st.image", brand_start)
    brand_css = shell[brand_start:brand_end]
    assert "font-size: 1.2rem !important;" not in brand_css
    assert "min-height: 2.1rem !important;" not in shell
    assert "min-height: 3.4rem !important;" in shell
    assert "height: 3.4rem !important;" in shell
    assert "top: 0 !important;" in shell
    assert "top: -0.25rem !important;" not in shell
    assert "overflow-y: hidden" not in shell


def test_mobile_composer_hint_keeps_enter_after_typed_phrase_on_same_line():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    composer = source[source.index("typed_prompt = st.text_area("):source.index("active_voice_chat_id =", source.index("typed_prompt = st.text_area("))]
    assert 'تابع الكتابة «Enter»\\nثم اضغط' in composer

def test_empty_mobile_composer_is_not_submittable():
    state = main._composer_submission_state("")
    assert state["can_submit"] is False
    assert state["character_count"] == 0
    assert state["remaining_characters"] == main.MAX_PROMPT_CHARS
    assert state["over_limit"] is False


def test_mobile_composer_accepts_text_or_attachments():
    assert main._composer_submission_state("  hello  ")["can_submit"] is True
    assert main._composer_submission_state("", direct_files=[object()])["can_submit"] is True
    assert main._composer_submission_state("", folder_files=[object()])["can_submit"] is True


def test_mobile_composer_accepts_a_voice_submission_from_the_active_room():
    state = main._composer_submission_state(
        "",
        voice_submission=("transcript", b"audio", "audio/wav", "fingerprint"),
        active_chat_id="chat-1",
    )
    assert state["can_submit"] is True


def test_pending_voice_is_available_only_to_its_own_active_conversation():
    pending = {"chat_id": "chat-1", "audio_bytes": b"audio"}

    active = main._composer_submission_state(
        "", pending_voice=pending, active_chat_id="chat-1"
    )
    other = main._composer_submission_state(
        "", pending_voice=pending, active_chat_id="chat-2"
    )

    assert active["can_submit"] is True
    assert active["pending_voice_ready"] is True
    assert other["can_submit"] is False
    assert other["pending_voice_ready"] is False


def test_mobile_composer_disables_over_limit_text():
    state = main._composer_submission_state("x" * (main.MAX_PROMPT_CHARS + 1))
    assert state["can_submit"] is False
    assert state["over_limit"] is True
    assert state["remaining_characters"] == 0


def test_mobile_composer_allows_exact_maximum_character_count():
    state = main._composer_submission_state("x" * main.MAX_PROMPT_CHARS)
    assert state["can_submit"] is True
    assert state["over_limit"] is False
    assert state["remaining_characters"] == 0


def test_production_composer_exposes_count_and_uses_direct_single_click_send():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    assert "_composer_submission_state(" in source
    run_app_start = source.index("def run_app() -> None:")
    composer_start = source.index('typed_prompt = st.text_area(', run_app_start)
    action_row = source.index('with st.container(key="council-composer-actions"):', composer_start)
    send_column = source.index("with send_button_col:", action_row)
    send_start = source.index("send_clicked = st.button(", send_column)
    assert "live_chairman_test_clicked" not in source
    assert "🧪 اختبار حي فعلي لرئيس المجلس" not in source
    send_end = source.index('        active_submission = st.session_state.get("_council_submission_in_progress")', send_start)
    send_block = source[send_start:send_end]
    assert 'st.text_area(' in source[composer_start:action_row]
    assert 'st.file_uploader(' in source[composer_start:action_row]
    assert "with st.form(" not in source[action_row:send_end]
    assert 'key=f"send_message_{st.session_state.input_nonce}"' in send_block

    disabled_start = send_block.index("disabled=(")
    disabled_end = send_block.index("),", disabled_start)
    disabled_expression = send_block[disabled_start:disabled_end]
    # The Send button's enabled state depends only on selected dispatch policy.
    assert 'composer_state["can_submit"]' not in disabled_expression
    assert "(not selected_provider_keys and not save_without_ai)" in disabled_expression
    assert "(require_two_provider_test and len(selected_provider_keys) < 2)" in disabled_expression

    # Content validation remains server-side after this explicit Send event.
    assert 'if send_clicked and not composer_state["can_submit"]:' in send_block
    assert 'st.session_state["_council_composer_notice"] = notice' in send_block
    assert "st.session_state.input_nonce += 1" in send_block
    assert "st.rerun()" in send_block
    assert "اكتب رسالة أو أرفق ملفًا أو سجّل رسالة صوتية قبل الإرسال" in send_block
    assert "live_chairman_test_clicked" not in send_block
    assert "not chairman_test_storage_ready" not in source
    assert send_start < send_end
    assert "max_chars=MAX_PROMPT_CHARS" in source
    assert "if len(prompt) > MAX_PROMPT_CHARS:" in source
    assert "الرسالة تتجاوز الحد المسموح 20,000 حرف." in source


def test_rejected_duplicate_send_rotates_form_key_without_creating_another_request():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    run_app_start = source.index("def run_app() -> None:")
    duplicate = source.index("if _request_fingerprint_seen(chat, fingerprint):", run_app_start)
    active = source.index("if fingerprint in _ACTIVE_REQUEST_FINGERPRINTS:", duplicate)
    reserve = source.index("_ACTIVE_REQUEST_FINGERPRINTS.add(fingerprint)", active)
    duplicate_block = source[duplicate:active]
    active_block = source[active:reserve]

    for block in (duplicate_block, active_block):
        assert 'st.session_state["_council_composer_notice"]' in block
        assert "st.session_state.input_nonce += 1" in block
        assert "st.rerun()" in block
        assert "request_id = uuid.uuid4().hex" not in block

    composer = source[source.index('with st.container(key="council-composer-panel"):', run_app_start):]
    assert 'st.session_state.pop("_council_composer_notice", "")' in composer
    assert "if composer_notice:" in composer
def test_default_conversation_view_collapses_heavy_technical_audits_in_sidebar():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    helper_start = source.index("def _render_technical_audit_sidebar(")
    run_start = source.index("def run_app() -> None:", helper_start)
    sidebar_helper = source[helper_start:run_start]
    assert "with st.sidebar:" in sidebar_helper
    for key in (
        "council_lazy_hotfix118_audit",
        "council_lazy_runtime_provenance_audit",
        "council_lazy_v23_platform_audit",
    ):
        assert key in sidebar_helper
    for expander in (
        "historical_panel = st.expander(",
        "runtime_panel = st.expander(",
        "v23_panel = st.expander(",
    ):
        assert expander in sidebar_helper
    for opened in (
        "if historical_panel.open:",
        "if runtime_panel.open:",
        "if v23_panel.open:",
    ):
        assert opened in sidebar_helper
    assert 'on_change="rerun"' in sidebar_helper
    assert "authoritative_audit(chat, st.session_state)" in sidebar_helper
    assert "persistence_audit(chat, st.session_state)" in sidebar_helper
    assert "conversation_audit(chat)" in sidebar_helper
    assert "_render_technical_audit_sidebar(chat, credentials, model_candidates)" in source[run_start:]
    assert "_render_technical_audit_sidebar(credentials, model_candidates, runtime_audit, v25_audit)" not in source


def test_main_room_explains_free_model_policy_without_provider_jargon():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    sidebar_start = source.index("def _render_sidebar(")
    sidebar_end = source.index("def run_app()", sidebar_start)
    sidebar = source[sidebar_start:sidebar_end]
    assert "سياسة عدم التكلفة" in sidebar
    assert "لا Local Engine ولا Paid fallback" in sidebar
    assert "لا تحويل إلى خدمات مدفوعة" in sidebar
    assert "cloudflare_block = provider_zero_cost_policy_block_reason(cloudflare_seat)" in sidebar

def test_compact_privacy_notice_keeps_the_essential_user_warning():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    assert "لا ترسل كلمات مرور أو مفاتيح API أو بيانات حساسة" in source
    assert "راجع شروط المزوّد الذي تختاره قبل إرسال محتوى خاص" in source
    assert "قد تُستخدم الرسائل المرسلة إلى Gemini Free Tier لتحسين منتجات Google" not in source

def test_per_message_provider_selection_is_a_hard_dispatch_gate():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    assert 'council_selected_providers_v3_' in source
    assert 'default=()' in source
    assert 'default_participant_keys' not in source
    assert 'council_user_only_mode_' in source
    assert 'allow_user_only=save_without_ai' in source
    assert 'OPERATOR_DID_NOT_SELECT_PROVIDER' in source
    assert 'selected_seat_keys=selected_provider_keys' in source
    assert 'require_two_models=require_two_provider_test' in source
    assert 'if eligible_provider_keys:' in source
    assert 'placeholder="اختر النماذج التي تريدها لهذه الرسالة..."' in source
    assert 'seat.key: str(seat.label or seat.name)' in source
    assert 'value=False,' in source[source.index('enable_council_chairman = bool(st.checkbox('):source.index('if len(selected_provider_keys) < 1:', source.index('enable_council_chairman = bool(st.checkbox('))]
    assert 'key=f"council_chairman_enabled_v4_{selection_nonce}"' in source
    assert 'لا توجد نماذج مؤهلة للإرسال الآن' in source
    assert 'PREFLIGHT CLEAR' not in source
    assert 'No options to select' not in source

    # Optional settings precede the composer; uploads remain inside its atomic form.
    participant_panel = source.index('with st.container(key="council-participant-panel"):')
    normal_picker = source.index(
        'with st.expander("🎛️ اختيار المشاركين في هذه الرسالة", expanded=False):',
        participant_panel,
    )
    advanced_panel = source.index('with st.container(key="council-advanced-panel"):', normal_picker)
    advanced_picker = source.index(
        'with st.expander("⚙️ خيارات إضافية (اختياري)", expanded=False):',
        advanced_panel,
    )
    composer_panel = source.index('with st.container(key="council-composer-panel"):', advanced_picker)
    composer_textarea = source.index("typed_prompt = st.text_area(", composer_panel)
    attachment_picker = source.index(
        'with st.popover("➕", help="إضافة صورة أو ملف أو التقاط صورة بالكاميرا"):', 
        composer_textarea,
    )
    folder_picker = source.index("folder_files = _render_attachment_picker()", attachment_picker)
    action_row = source.index('with st.container(key="council-composer-actions"):', folder_picker)
    send_column = source.index("with send_button_col:", action_row)
    send_button = source.index("send_clicked = st.button(", send_column)
    voice_column = source.index("with voice_button_col:", send_button)
    voice_button = source.index('with st.container(key="council-composer-voice-button")', voice_column)
    audio_input = source.index("composer_voice_audio = st.audio_input(", voice_button)
    composer_state = source.index("composer_state = _composer_submission_state(", audio_input)
    assert 'live_chairman_test_clicked' not in source
    assert "🧪 اختبار حي فعلي لرئيس المجلس" not in source
    composer_record = source.index(
        '_startup_phase_record(st.session_state, "composer_server_render", composer_server_started)',
        send_button,
    )
    voice_rooms = source.index("voice_submission = _render_agent_rooms(", composer_record)
    assert participant_panel < normal_picker < advanced_panel < advanced_picker < composer_panel < composer_textarea < attachment_picker < folder_picker < action_row < send_column < send_button < voice_column < voice_button < audio_input < composer_state < composer_record < voice_rooms
    assert 'اختبار متقدم: مشاركة السياق بين نموذجين' in source
    # Exactly one native recorder remains beside the Send-only form; the former
    # lower-page expander and its separate Send-voice action are deliberately gone.
    assert 'with st.expander("🎙️ تسجيل رسالة صوتية (اختياري)", expanded=False):' not in source
    assert 'st.button("🎤 إرسال الصوت للمجلس"' not in source
    assert source.count("st.audio_input(") == 1
    assert "disabled=False" in source
    assert "Gemini ضمن المشاركين" in source
    assert "has_image_input" in source
    assert 'if has_image_input and not strict_live_bridge:' in source
    user_room = source[source.index("def _render_user_room("):source.index("_SEAT_EXECUTION_STATUS_LABELS")]
    assert "st.audio_input(" not in user_room
    assert "المقعد 6" not in user_room


def test_voice_transcription_uses_per_recording_free_provider_selection_without_participant_side_effects():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    assert "gemini_voice_ready" not in source
    assert "اختر Gemini صراحةً ضمن المشاركين" not in source
    assert "_transcribe_voice_recording_with_selected_provider(" in source
    assert "_council_voice_transcript_to_insert" in source
    assert "_merge_voice_transcript_into_prompt(" in source
    assert "محرك التفريغ" in source
    assert '"whisper-large-v3": "Whisper Large v3"' in source
    assert '"whisper-large-v3-turbo": "Whisper Turbo"' in source
    assert "إعادة التفريغ عبر {retry_provider_label}" in source

    recorder = source.index("composer_voice_audio = st.audio_input(")
    capture = source.index("if composer_voice_audio is not None:", recorder)
    auto_transcribe = source.index("_transcribe_voice_recording_with_selected_provider(", capture)
    transcript_stage = source.index('_council_voice_transcript_to_insert', auto_transcribe)
    send_gate = source.index("if send_clicked and not voice_submission:", transcript_stage)
    request_block = source[send_gate:source.index("if voice_submission:", send_gate)]
    assert recorder < capture < auto_transcribe < transcript_stage < send_gate
    assert "_pending_voice_recording_for_send(" in request_block
    assert "transcribe_audio_gemini(" not in request_block
    assert "voice_fingerprints" in request_block
    voice_style_start = source.index("/* Compact, colorful outer recorder tile.")
    voice_style_end = source.index("/* Main-room typography:", voice_style_start)
    wrapper_style = source[voice_style_start:voice_style_end]
    assert "linear-gradient(135deg," in wrapper_style
    assert "#7c3aed" in wrapper_style and "#2563eb" in wrapper_style and "#0891b2" in wrapper_style
    assert "font-size: 1rem !important" in wrapper_style
    assert "height: 3.15rem !important" in wrapper_style
    assert "min-height: 3.15rem !important" in wrapper_style
    assert "color: #eff6ff !important" in wrapper_style
    assert "font-weight: 900 !important" in wrapper_style
    assert "white-space: nowrap !important" in wrapper_style
    assert "border-radius: 16px" in wrapper_style
    assert "opacity: .94 !important" in source
    assert "background: #5b2b40 !important" in source
    assert 'st.caption("📎 إرفاق ملفات أو صور (اختياري)")' in source
    assert '[data-testid="stAudioInputActionButton"]' not in source
    assert '[data-testid="stAudioInputWaveSurfer"]' not in source


def test_sidebar_technical_sections_are_collapsed_without_changing_diagnostic_actions():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    provider_start = source.index('with st.expander("🧪 تشخيصات المزوّدين", expanded=False):')
    platform_start = source.index('with st.expander("🧰 صحة المنصة والتدقيقات", expanded=False):')
    assert provider_start < platform_start
    provider_section = source[provider_start:platform_start]
    platform_section = source[platform_start:source.index('chat = _active_chat()', platform_start)]
    assert 'st.button("🔍 فحص جميع الوكلاء الآن"' in provider_section
    assert 'key="cloudflare_workers_ai_single_provider_diagnostic"' in provider_section
    assert 'key="gemini_single_provider_diagnostic"' in provider_section
    assert 'st.button("🩺 Platform Health"' in platform_section
    assert 'st.button("🔐 Security Isolation Audit"' in platform_section
    assert 'st.button("🧠 Context Compaction Audit"' in platform_section


def test_operational_details_remain_in_advanced_sidebar_not_in_the_main_room():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    cockpit_start = source.index("def _render_operational_evidence_cockpit(")
    cockpit_end = source.index("def _render_main_room_shell()", cockpit_start)
    cockpit = source[cockpit_start:cockpit_end]
    assert "with st.sidebar:" in cockpit
    assert 'key="council_lazy_operational_evidence"' in cockpit
    assert 'key="council_lazy_runtime_diagnostics"' in cockpit
    assert "if evidence_expander.open:" in cockpit
    assert "if runtime_expander.open:" in cockpit
    assert "build_operational_evidence_cockpit(" in cockpit
    assert "_build_runtime_diagnostics_payload(" in cockpit
    assert "Runtime checkout commit:" in cockpit
    assert "وقت بدء عملية Streamlit الحالية:" in cockpit
    assert "HOTFIX123 Release Identity Gate:" in cockpit
    assert "V26.3: Authoritative Conversation Persistence" in cockpit

    run_start = source.index("def run_app() -> None:")
    run_app = source[run_start:]
    assert 'runtime_expander = st.expander(' not in run_app
    assert "بوابة الإصدار:" not in run_app
    assert "Runtime checkout commit:" not in run_app
    assert "council-status-frame" not in run_app
    assert "لا Local Engine ولا Paid fallback" not in run_app
    assert "سياسة عدم التكلفة" not in run_app
    assert "لا نستخدم إلا النماذج التي تم التحقق من أن خطتها مجانية" not in run_app
    assert "لا يوجد تحويل تلقائي إلى خدمات مدفوعة" not in run_app
    assert "لا ترسل كلمات مرور أو مفاتيح API أو بيانات حساسة" not in run_app
    assert "قد تُستخدم الرسائل المرسلة إلى Gemini Free Tier لتحسين منتجات Google" not in run_app


def test_pre_send_snapshot_has_a_compact_full_payload_copy_control():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    sidebar_start = source.index("def _render_sidebar(rounds:")
    sidebar_end = source.index("def run_app()", sidebar_start)
    sidebar = source[sidebar_start:sidebar_end]
    assert 'with st.expander("تفاصيل لقطة ما قبل الإرسال", expanded=False):' in sidebar
    assert "preflight_copy_payload = json.dumps(" in sidebar
    assert "_build_compact_copy_control(preflight_copy_payload)" in sidebar
    assert "st.components.v1.html(" in sidebar
    assert "height=34" in sidebar
    assert "st.json(preflight_snapshot)" in sidebar
    helper_start = source.index("def _build_compact_copy_control(")
    helper_end = source.index("def _phase6_pairs_from_dossier(", helper_start)
    helper = source[helper_start:helper_end]
    assert "width:54px" in helper
    assert "height:27px" in helper
    assert "navigator.clipboard.writeText(payload)" in helper
    assert "document.execCommand('copy')" in helper


def test_compact_copy_control_embeds_the_complete_payload_safely():
    payload = '{"snapshot":"لقطة عربية </script> كاملة"}'
    html = main._build_compact_copy_control(payload)
    assert "نسخ لقطة ما قبل الإرسال" in html
    assert "54px" in html and "27px" in html
    assert "navigator.clipboard.writeText(payload)" in html
    assert "document.execCommand('copy')" in html
    encoded_literal = html.split("const payload = ", 1)[1].split(";const button", 1)[0]
    assert "<\\/script>" in encoded_literal
    assert json.loads(encoded_literal) == payload


def test_phase6_sidebar_button_is_visible_and_fail_closed_without_a_valid_pair():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    sidebar = source[source.index("def _render_sidebar(rounds:"):source.index("def run_app()")]
    phase6 = source[
        source.index("def _render_phase6_sidebar("):
        source.index("def _render_sidebar(rounds:")
    ]
    assert "_render_phase6_sidebar(chat)" in sidebar
    assert '**🧪 المرحلة السادسة — فحص محتوى المصدر**' in phase6
    assert 'st.button(\n        "فحص محتوى المصدر المحدد"' in phase6
    assert "disabled=not phase6_ready" in phase6
    assert "_phase6_claims_from_dossier(dossier)" in phase6
    assert "رابط HTTPS الرسمي للمصدر" in phase6
    assert "لا يحدث أي جلب أو اتصال شبكي أثناء الكتابة." in phase6
    assert "verify_source_claim(" in phase6
    assert "build_request_history_index(chat)" in phase6


def test_phase6_pair_selection_requires_a_saved_valid_url_and_matching_claim_reference():
    dossier = {
        "status": "READY",
        "automated_assessment": {
            "claim_classifications": [
                {"claim_reference": "claim-1", "statement_excerpt": "Saved claim text"},
            ]
        },
        "source_traceability": {
            "sources": [
                {
                    "source_reference": "source-1",
                    "status": "HTTPS_URL_SYNTAX_VALID_ONLY",
                    "url": "https://example.org/article",
                    "host": "example.org",
                    "claim_references": ["claim-1"],
                },
                {
                    "source_reference": "source-2",
                    "status": "HTTPS_URL_SYNTAX_VALID_ONLY",
                    "url": "https://example.org/unlinked",
                    "claim_references": ["claim-missing"],
                },
                {
                    "source_reference": "source-3",
                    "status": "HTTP_URL_REJECTED",
                    "url": "http://example.org/rejected",
                    "claim_references": ["claim-1"],
                },
            ]
        },
    }
    pairs = main._phase6_pairs_from_dossier(dossier)
    assert list(pairs) == ["claim-1|source-1"]
    assert pairs["claim-1|source-1"][0]["statement_excerpt"] == "Saved claim text"
    assert pairs["claim-1|source-1"][1]["url"] == "https://example.org/article"
    assert main._phase6_pairs_from_dossier({**dossier, "status": "REQUEST_NOT_FOUND"}) == {}


def test_runtime_diagnostics_copy_control_copies_the_complete_visible_block():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    cockpit_start = source.index("def _render_operational_evidence_cockpit(")
    cockpit_end = source.index("def _render_main_room_shell()", cockpit_start)
    cockpit = source[cockpit_start:cockpit_end]
    runtime_start = cockpit.index("runtime_expander = st.expander(")
    details = cockpit[runtime_start:]

    assert 'key="council_lazy_runtime_diagnostics"' in details
    assert "if runtime_expander.open:" in details
    assert "with runtime_expander:" in details
    assert "st.html(copy_control, unsafe_allow_javascript=True)" in details
    assert "st.components.v1.html(copy_control" not in details
    assert "window.__aiCouncilStartupTelemetry" in details
    assert "window.top.__aiCouncilStartupTelemetry" not in details
    assert "navigator.clipboard.writeText(copyPayload)" in details
    assert "composer_visible_status" in details
    assert "composer_visible_after_navigation_ms" in details
    assert "document.execCommand('copy')" in details
    assert "نسخ تقرير التشغيل كاملًا" in details
    assert "runtime_diagnostic_payload = _build_runtime_diagnostics_payload(" in details
    payload_builder = details[details.index("runtime_diagnostic_payload = _build_runtime_diagnostics_payload("):]
    assert "runtime_attestation," in payload_builder[:700]
    assert "st.code(runtime_commit, language=None)" in details

    run_start = source.index("def run_app() -> None:")
    run_app = source[run_start:]
    timeline_record = run_app.index('"conversation_timeline_render"')
    participants_record = run_app.index('"participant_controls_render"')
    composer_record = run_app.index('"composer_server_render"')
    cockpit_call = run_app.index("_render_operational_evidence_cockpit(")
    round_repair_notice = run_app.index('لم تُعدّل حالات الجولات:', timeline_record)
    assert participants_record < composer_record < timeline_record < round_repair_notice < cockpit_call
    assert 'runtime_attestation_for_report["startup_phase_metrics"] = _startup_phase_snapshot(st.session_state)' in run_app

    assert 'council_logo_path = os.path.join(os.path.dirname(__file__), "ai_council_brand.png")' in source
    assert 'st.image(_optimized_council_brand_image(council_logo_path), width="stretch")' in source
    render_start = source.index("def _render_main_room_shell() -> None:")
    render_end = source.index("\ndef _active_chat_without_initialization", render_start)
    assert 'output_format="JPEG"' not in source[render_start:render_end]

    assert 'st.container(key="council-brand")' in source
    assert "council_logo_svg" not in source


def test_runtime_diagnostics_payload_contains_complete_source_identity():
    payload = main._build_runtime_diagnostics_payload(
        "a" * 40,
        "git_rev_parse_HEAD",
        True,
        "وقت بدء عملية Streamlit الحالية: 2026-12-06 14:28:42 AST (الرياض UTC+03) · 2026-12-06 11:28:42 UTC · PID 292 · المصدر linux_procfs.",
        {
            "gate": "PASS",
            "observed": {"provider_core": "V22.1-HOTFIX123.2-SINGLE-REQUEST-DETERMINISM-LIVE-CASCADE"},
            "runtime_matches_frozen_identity": True,
        },
        {
            "observed_git_commit_sha": "a" * 40,
            "observed_git_commit_source": "git_rev_parse_HEAD",
            "source_bundle_sha256": "b" * 64,
            "source_bundle_complete": True,
            "source_file_sha256": {"private-source-file.py": "c" * 64},
        },
    )
    expected = (
        "Runtime checkout commit: " + "a" * 40,
        "المصدر: git_rev_parse_HEAD · الفرع المرجعي: gitops-v0.4-final.",
        "وقت بدء عملية Streamlit الحالية:",
        "PID 292",
        "HOTFIX123 Release Identity Gate: PASS",
        "Frozen Provider=V22.1-HOTFIX123.2-SINGLE-REQUEST-DETERMINISM-LIVE-CASCADE",
        "Runtime Match=True",
        "V26.3: Authoritative Conversation Persistence",
        "Message→Request→Round Chain",
        "HOTFIX145 Core Preserved",
    )
    for fragment in expected:
        assert fragment in payload
    identity = json.loads(payload.splitlines()[-1].removeprefix("Runtime source identity JSON: "))
    assert identity["observed_git_commit_sha"] == "a" * 40
    assert identity["observed_git_commit_source"] == "git_rev_parse_HEAD"
    assert identity["observed_git_commit_from_git"] is True
    assert identity["runtime_commit_display_matches_attestation"] is True
    assert identity["source_bundle_sha256"] == "b" * 64
    assert identity["source_bundle_complete"] is True
    assert identity["source_bundle_contract"] == "hotfix164.30-deployment-source-attestation/v1"
    assert "source_file_sha256" not in payload
    assert payload.count("\n") == 5


def test_runtime_diagnostics_payload_fails_closed_for_incomplete_source_bundle():
    payload = main._build_runtime_diagnostics_payload(
        "a" * 40,
        "git_rev_parse_HEAD",
        True,
        "process start: PASS",
        {},
        {
            "observed_git_commit_sha": "a" * 40,
            "observed_git_commit_source": "git_rev_parse_HEAD",
            "source_bundle_sha256": "b" * 64,
            "source_bundle_complete": False,
        },
    )
    identity = json.loads(payload.splitlines()[-1].removeprefix("Runtime source identity JSON: "))
    assert identity["observed_git_commit_sha"] == "a" * 40
    assert identity["source_bundle_complete"] is False
    assert identity["source_bundle_sha256"] == "NOT_PROVEN"

def test_council_brand_artwork_is_fixed_at_zero_outer_spacing_without_cropping():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    wrapper = 'div[data-testid="stLayoutWrapper"]:has(> .st-key-council-brand)'
    assert wrapper in source
    assert "display: block !important;" in source
    assert wrapper + "::before" in source
    assert "--council-header-clearance" not in source
    assert "--council-brand-height: 66.6667vw;" in source
    assert "--council-mobile-brand-height" not in source
    assert "max-width: min(100%, 280px) !important;" not in source
    assert "padding-top: 0 !important;" in source
    assert "height: var(--council-brand-height);" in source
    assert "top: var(--council-brand-height) !important;" in source
    assert "height: calc(100dvh - var(--council-brand-height)) !important;" in source
    brand_start = source.index(".st-key-council-brand {")
    image_start = source.index('.st-key-council-brand [data-testid="stImage"]', brand_start)
    brand_css = source[brand_start:image_start]
    assert "position: fixed !important;" in brand_css
    assert "top: 0 !important;" in brand_css
    assert "left: 0 !important;" in brand_css
    assert "right: 0 !important;" in brand_css
    assert "width: 100vw !important;" in brand_css
    assert "z-index: 1000;" in brand_css
    assert "margin: 0 !important;" in brand_css
    assert "padding: 0 !important;" in brand_css
    assert "height: var(--council-brand-height) !important;" in brand_css
    assert "min-height: var(--council-brand-height) !important;" in brand_css
    assert "max-height: var(--council-brand-height) !important;" in brand_css
    assert "overflow: hidden !important;" in brand_css
    assert "background: transparent !important;" in brand_css
    assert "background: var(--background-color, #fff);" not in brand_css
    image_css_start = source.index('.st-key-council-brand [data-testid="stImage"] img')
    image_css = source[image_css_start:source.index("}", image_css_start)]
    assert "object-fit: contain;" in image_css
    assert 'st.image(_optimized_council_brand_image(council_logo_path), width="stretch")' in source



def test_council_logo_has_zero_gap_and_streamlit_chrome_is_hidden_globally():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    start = source.index("def _render_main_room_shell()")
    end = source.index("def _active_chat_without_initialization()", start)
    css = source[start:end]

    assert "padding-top: 0 !important;" in css
    assert "gap: 0 !important;" in css
    assert "row-gap: 0 !important;" in css
    assert "+ div[data-testid=\"stLayoutWrapper\"] h1" in css
    assert "margin-top: 0 !important;" in css
    assert "st-key-council-brand" in css
    logo_element_spacing = css[css.index('.st-key-council-brand [data-testid="stElementContainer"] {'):css.index('.st-key-council-brand [data-testid="stImage"] {')]
    assert "margin-bottom: 0 !important;" in logo_element_spacing
    assert "padding-bottom: 0 !important;" in logo_element_spacing
    logo_image_spacing = css[css.index('.st-key-council-brand [data-testid="stImage"] {'):css.index('.st-key-council-brand [data-testid="stImage"] img {')]
    assert "margin: 0 !important;" in logo_image_spacing
    assert "padding-bottom: 0 !important;" in logo_image_spacing
    assert "#MainMenu" in css
    assert "stSidebar" in css

    global_start = source.index("def _render_global_shell_policy()")
    global_end = source.index("\ndef run_app()", global_start)
    policy = source[global_start:global_end]
    assert "stToolbarActions" in policy
    assert "stAppDeployButton" in policy
    assert "display:none !important" in policy
    assert "visibility:hidden !important" in policy
    run_app = source[source.index("def run_app()"):]
    assert run_app.index("_render_global_shell_policy()") < run_app.index("ensure_supabase_auth(st)")




def test_version_badge_is_in_the_first_room_frame_top_row_on_the_rtl_right():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    assert ".st-key-council-brand .council-version-badge" not in source
    row_start = source.index(".st-key-council-room-intro .council-room-topline {")
    row_end = source.index("}", row_start)
    row = source[row_start:row_end]
    assert "display: flex;" in row
    assert "justify-content: space-between;" in row
    assert "direction: rtl;" in row
    assert "flex-wrap: nowrap;" in row
    assert "margin: 0 0 0.35rem;" in row
    badge_start = source.index(".st-key-council-room-intro .council-version-badge {")
    badge_end = source.index("}", badge_start)
    badge = source[badge_start:badge_end]
    assert "position: static !important;" in badge
    assert "height: auto;" in badge
    assert "min-height: 0;" in badge
    assert "padding: 0.28rem 0.7rem;" in badge
    assert "border: 1px solid rgba(110, 231, 183, 0.88);" in badge
    assert "border-radius: 999px;" in badge
    assert "linear-gradient(135deg, #064e3b 0%, #047857 100%)" in badge
    assert "color: #ecfdf5 !important;" in badge
    assert "font-size: 0.72rem;" in badge
    assert "white-space: nowrap;" in badge
    mobile_anchor = source.index("/* Keep the title informative but compact")
    mobile_start = source.rfind("@media (max-width: 768px) {", 0, mobile_anchor)
    mobile_end = source.index("}", source.index(".st-key-council-room-intro .council-version-badge {", mobile_start))
    mobile = source[mobile_start:mobile_end]
    assert ".st-key-council-room-intro .council-room-topline" in mobile
    assert "margin: 0 0 0.08rem;" in mobile
    assert "height: auto;" in mobile
    assert "min-height: 0;" in mobile
    assert "padding: 0.12rem 0.5rem;" in mobile
    assert "line-height: 1.5;" in mobile
    assert "font-size: 0.62rem;" in mobile


def test_operational_evidence_and_safe_decision_features_are_wired_without_provider_calls():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    assert "build_council_evidence_matrix(st.session_state.last_results)" in source
    assert "build_operational_evidence_cockpit(" in source
    assert "build_safe_decision_record(chat, str(selected_history_request_id))" in source
    assert "build_dispatch_preflight(preflight_rows)" in source
    assert "firstVisibleContentTop" not in source


def test_user_room_hides_operator_counters_but_keeps_sidebar_evidence():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    run_start = source.index("def run_app() -> None:")
    run_app = source[run_start:]
    assert "council-status-frame" not in run_app
    assert "وكلاء مهيؤون للإرسال المجاني" not in run_app
    assert "رسائل المحادثة:" not in run_app
    assert "نجاح آخر جولة:" not in run_app
    cockpit_start = source.index("def _render_operational_evidence_cockpit(")
    cockpit_end = source.index("def _render_main_room_shell()", cockpit_start)
    cockpit = source[cockpit_start:cockpit_end]
    assert "with st.sidebar:" in cockpit
    assert 'key="council_lazy_operational_evidence"' in cockpit
    assert 'key="council_lazy_runtime_diagnostics"' in cockpit
    assert 'with st.expander("تفاصيل سجل الأدلة (JSON)", expanded=False):' in cockpit


def test_phase2_history_and_cross_round_ui_are_read_only_and_selectable():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    assert "build_cross_round_comparison(selected_history_entry.get(\"results\") or [])" in source
    assert "build_request_history_index(chat)" in source
    assert "st.selectbox(" in source
    assert "selected_history_request_id" in source
    assert "build_safe_decision_record(chat, str(selected_history_request_id))" in source
    assert "council_history_safe_record_" in source


def test_phase3_integrated_evidence_dossier_is_selectable_and_read_only():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    assert "build_request_evidence_dossier(" in source
    assert "chat, str(selected_history_request_id)" in source
    assert "AI_Council_Automated_Evidence_" in source
    assert "evidence_dossier['semantic_assessment']" in source
    assert "evidence_dossier['source_verification']" in source
    assert "automated_assessment" in source
    assert "council_phase4_automated_evidence_" in source
    assert "حالة المراجعة البشرية" not in source
    assert "council_phase4_automated_evidence_" in source


def test_account_cloudflare_and_privacy_details_are_sidebar_only():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    sidebar_start = source.index("def _render_sidebar(")
    sidebar_end = source.index("def run_app()", sidebar_start)
    sidebar = source[sidebar_start:sidebar_end]
    run_app = source[source.index("def run_app()"):]

    assert 'st.caption(f"🔐 الحساب:' in sidebar
    assert 'إرسال Cloudflare Workers AI متوقف:' in sidebar
    assert '🔒 الخصوصية ومعلومات الاستخدام' in sidebar
    assert "🔐 الحساب:" not in run_app
    assert "Cloudflare Workers AI" not in run_app
    assert "Gemini Free Tier" not in run_app

def test_response_cards_keep_provider_diagnostics_collapsed_and_hide_seat_numbers():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    ai_start = source.index("def _render_ai_room(")
    agent_start = source.index("def _render_agent_rooms(", ai_start)
    ai_room = source[ai_start:agent_start]

    assert 'st.subheader(str(seat.label or seat.name))' in ai_room
    assert "seat.room_slot" not in ai_room
    assert 'diagnostics_available = bool(' not in ai_room
    assert 'with st.expander("تفاصيل آخر تنفيذ", expanded=False):' in ai_room
    assert 'with st.expander("تفاصيل النموذج والتنفيذ", expanded=False):' in ai_room
    details_start = ai_room.index('with st.expander("تفاصيل النموذج والتنفيذ", expanded=False):')
    assert "Request ID =" in ai_room[details_start:]
    assert "Google responseId:" in ai_room[details_start:]
    assert "usageMetadata" in ai_room[details_start:]


def test_latest_request_room_scope_uses_only_explicitly_selected_seats():
    chat = {
        "request_records": [
            {"request_id": "request-old", "selected_seat_keys": ["gemini", "groq_cloud"]},
            {"request_id": "request-latest", "selected_seat_keys": ["cloudflare_workers_ai"]},
        ]
    }
    request_id, selected = main._latest_request_room_scope(chat)
    assert request_id == "request-latest"
    assert selected == {"cloudflare_workers_ai"}

    user_only = {
        "request_records": [
            {"request_id": "request-latest", "selected_seat_keys": []},
        ]
    }
    request_id, selected = main._latest_request_room_scope(user_only)
    assert request_id == "request-latest"
    assert selected == set()

    legacy = {"request_records": [{"request_id": "legacy-request"}]}
    request_id, selected = main._latest_request_room_scope(legacy)
    assert request_id == "legacy-request"
    assert selected is None


def test_latest_seat_result_can_be_filtered_to_one_request():
    chat = {
        "request_records": [
            {
                "request_id": "request-old",
                "results": [{"request_id": "request-old", "seat": "gemini", "status": "SUCCESS", "content": "old"}],
            },
            {
                "request_id": "request-latest",
                "results": [{"request_id": "request-latest", "seat": "cloudflare_workers_ai", "status": "SUCCESS", "content": "latest"}],
            },
        ]
    }
    assert main._latest_seat_execution_result(chat, "gemini", request_id="request-latest") is None
    latest = main._latest_seat_execution_result(chat, "cloudflare_workers_ai", request_id="request-latest")
    assert latest is not None
    assert latest["request_id"] == "request-latest"
    assert latest["content"] == "latest"


def test_request_scoped_room_keeps_history_but_never_shows_unselected_or_stale_answers(monkeypatch):
    from contextlib import nullcontext
    from types import SimpleNamespace

    seats = [
        SimpleNamespace(key="chatgpt", name="ChatGPT", label="ChatGPT"),
        SimpleNamespace(key="gemini", name="Gemini", label="Gemini"),
        SimpleNamespace(key="groq_cloud", name="Groq Cloud", label="Groq Cloud"),
        SimpleNamespace(key="cloudflare_workers_ai", name="Cloudflare Workers AI", label="Cloudflare"),
    ]
    chat = {
        "messages": [
            {"role": "user", "request_id": "request-1", "content": "Old question"},
            {"role": "assistant", "seat": "Gemini", "request_id": "request-1", "content": "old Gemini answer"},
            {"role": "assistant", "seat": "Groq Cloud", "request_id": "request-1", "content": "old Groq answer"},
            {"role": "user", "request_id": "request-2", "content": "Current question"},
        ],
        "request_records": [
            {
                "request_id": "request-1",
                "state": "COMPLETED",
                "selected_seat_keys": ["gemini", "groq_cloud"],
                "results": [
                    {"request_id": "request-1", "round": 1, "seat": "gemini", "status": "SUCCESS", "content": "old Gemini answer"},
                    {"request_id": "request-1", "round": 1, "seat": "groq_cloud", "status": "SUCCESS", "content": "old Groq answer"},
                ],
            },
            {
                "request_id": "request-2",
                "state": "RUNNING",
                "selected_seat_keys": ["cloudflare_workers_ai"],
                "results": [],
            },
            {
                "request_id": "request-3",
                "state": "FAILED",
                "selected_seat_keys": ["chatgpt"],
                "results": [],
            },
        ],
    }
    rendered = []
    messages = []
    monkeypatch.setattr(main, "get_seats", lambda: seats)
    monkeypatch.setattr(main, "_render_user_room", lambda *args, **kwargs: None)
    monkeypatch.setattr(
        main, "_render_ai_room",
        lambda chat, seat, model_candidates, request_id=None: rendered.append((seat.key, request_id)),
    )
    monkeypatch.setattr(main.st, "subheader", lambda *args, **kwargs: None)
    monkeypatch.setattr(main.st, "caption", lambda *args, **kwargs: None)
    monkeypatch.setattr(main.st, "markdown", lambda *args, **kwargs: None)
    monkeypatch.setattr(main.st, "info", lambda value, **kwargs: messages.append(value))
    monkeypatch.setattr(main.st, "warning", lambda value, **kwargs: messages.append(value))
    monkeypatch.setattr(main.st, "expander", lambda *args, **kwargs: nullcontext())
    monkeypatch.setattr(main.st, "container", lambda *args, **kwargs: nullcontext())

    main._render_agent_rooms(chat, {}, {}, selected_provider_keys=("cloudflare_workers_ai",))

    assert rendered == [("gemini", "request-1"), ("groq_cloud", "request-1")]
    assert not any(seat_key == "cloudflare_workers_ai" for seat_key, _ in rendered)
    assert not any(seat_key == "chatgpt" for seat_key, _ in rendered)
    assert any("الطلب قيد التنفيذ؛ لم تُعرض نتيجة هذا المشارك في هذه اللقطة بعد." in value for value in messages)
    assert any("لا تُعد إرسال السؤال." in value for value in messages)
    assert any("لم تُسجّل نتيجة لهذا النموذج ضمن هذا الطلب" in value for value in messages)
    assert any("لن تُعرض إجابات طلب سابق" in value for value in messages)


def test_request_room_participant_inference_never_uses_another_request_or_current_selection():
    from types import SimpleNamespace

    seats = [
        SimpleNamespace(key="gemini", name="Gemini"),
        SimpleNamespace(key="groq_cloud", name="Groq Cloud"),
        SimpleNamespace(key="cloudflare_workers_ai", name="Cloudflare Workers AI"),
    ]
    chat = {
        "messages": [
            {"role": "assistant", "seat": "Gemini", "request_id": "legacy-1"},
            {"role": "assistant", "seat": "Cloudflare Workers AI", "request_id": "legacy-2"},
        ]
    }
    assert main._request_room_participant_keys(
        chat, {"request_id": "legacy-1"}, seats
    ) == ("gemini",)
    assert main._request_room_participant_keys(
        chat, {"request_id": "legacy-2"}, seats
    ) == ("cloudflare_workers_ai",)
    assert main._request_room_participant_keys(
        chat, {"request_id": "user-only", "selected_seat_keys": []}, seats
    ) == ()
    assert main._request_room_participant_keys(
        chat, {"request_id": "explicit", "selected_seat_keys": ["groq_cloud"]}, seats
    ) == ("groq_cloud",)


def test_desktop_brand_is_centered_and_capped_without_changing_mobile_full_width():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    shell = source[source.index("def _render_main_room_shell("):source.index("def _active_chat_without_initialization(")]
    desktop = shell[shell.index("@media (min-width: 769px)"):shell.index("@media (max-width: 768px)")]
    assert "max-width: 520px !important;" in desktop
    assert "margin: 0 !important;" in desktop
    assert "left: calc(50% + 150px) !important;" in desktop
    assert "transform: translateX(-50%) !important;" in desktop
    mobile = shell[shell.index("@media (max-width: 768px)"):]
    assert "top: var(--council-brand-height) !important;" in mobile
    assert "position: fixed !important;" in shell
    assert "top: 0 !important;" in shell
    assert 'header[data-testid="stHeader"]' in shell
    assert "height: 3.75rem !important;" in shell
    assert "stSidebarCollapseButton" in shell
    assert "padding: 0 !important;" in shell
    assert "width: 100vw !important;" in shell


def test_first_use_room_hides_empty_provider_cards_and_avoids_fixed_blank_space():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")

    ai_start = source.index("def _render_ai_room(")
    agent_start = source.index("def _render_agent_rooms(", ai_start)
    result_start = source.index("def _render_result_line(", agent_start)
    ai_room = source[ai_start:agent_start]
    agent = source[agent_start:result_start]

    user_start = source.index("def _render_user_room(")
    user_end = source.index("def _display_safe_agent_content(", user_start)
    user_room = source[user_start:user_end]

    # Every request has its own participant projection; old answers stay in their own group.
    assert "_request_room_participant_keys(chat, record" in agent
    assert "_latest_seat_execution_result(" in agent
    assert "chat, seat.key, request_id=request_id" in agent
    assert "_render_ai_room(chat, seat, model_candidates, request_id=request_id)" in agent
    assert "expanded=(group_index == len(request_groups) - 1)" in agent
    assert "لم تُسجّل نتيجة لهذا النموذج ضمن هذا الطلب" in agent
    assert "لن تُعرض إجابات طلب سابق" in agent
    assert "_latest_seat_execution_result(chat, seat.key) is not None" not in agent

    # Guard before the card is created, and use content height for result-only states.
    assert "if not messages and latest_result is None:" in ai_room
    assert ai_room.index("if not messages and latest_result is None:") < ai_room.index("with st.container(")
    assert 'height=500 if messages else "content"' in ai_room
    assert "height=None" not in ai_room
    assert "height=500, border=True" not in ai_room

    # A new conversation sizes the optional voice/user panel to its actual contents.
    assert 'height=500 if user_messages else "content"' in user_room
    assert "height=None" not in user_room
    assert "height=500, border=True" not in user_room

    # All screen headings wrap instead of clipping; brand image source remains unchanged.
    shell = source[source.index("def _render_main_room_shell("):source.index("def _active_chat_without_initialization(")]
    assert "[data-testid=\"stAppViewContainer\"] h2" in shell
    assert "overflow-wrap: anywhere !important;" in shell
    assert "white-space: normal !important;" in shell
    assert 'st.image(_optimized_council_brand_image(council_logo_path), width="stretch")' in shell

    # The normal text composer is the first-use primary action. Voice capture
    # and request-scoped result rooms render after the only submit action.
    run_start = source.index("def run_app()")
    run_app = source[run_start:]
    participant_panel = run_app.index('with st.container(key="council-participant-panel"):')
    participant_picker = run_app.index(
        'with st.expander("🎛️ اختيار المشاركين في هذه الرسالة", expanded=False):',
        participant_panel,
    )
    advanced_panel = run_app.index('with st.container(key="council-advanced-panel"):', participant_picker)
    advanced_picker = run_app.index(
        'with st.expander("⚙️ خيارات إضافية (اختياري)", expanded=False):',
        advanced_panel,
    )
    composer_panel = run_app.index('with st.container(key="council-composer-panel"):', advanced_picker)
    composer_textarea = run_app.index("typed_prompt = st.text_area(", composer_panel)
    action_row = run_app.index('with st.container(key="council-composer-actions"):', composer_textarea)
    send_button = run_app.index("send_clicked = st.button(", action_row)
    voice_rooms = run_app.index("voice_submission = _render_agent_rooms(", send_button)
    assert participant_panel < participant_picker < advanced_panel < advanced_picker < composer_panel < composer_textarea < action_row < send_button < voice_rooms
    assert "voice_submission = None" in run_app[participant_picker:action_row]



def test_advanced_result_diagnostics_and_evidence_are_sidebar_only():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    run_app = source[source.index("def run_app() -> None:"):]
    results_start = run_app.index("if st.session_state.last_diagnostics:")
    history_start = run_app.index("# Phase 2: browse only existing Request records.", results_start)
    results_ui = run_app[results_start:history_start]

    for key in (
        "council_lazy_provider_diagnostics",
        "council_lazy_bridge_diagnostics",
        "council_lazy_synthesis_details",
        "council_lazy_evidence_matrix",
    ):
        assert key in results_ui
    for opened in (
        "if diagnostics_panel.open:",
        "if bridge_panel.open:",
        "if synthesis_panel.open:",
        "if evidence_matrix_panel.open:",
    ):
        assert opened in results_ui
    assert 'on_change="rerun"' in results_ui
    assert "_render_bridge_audit(st.session_state.last_results)" in results_ui
    assert "_render_diagnostics(st.session_state.last_results)" in results_ui
    assert "st.json(syn)" in results_ui
    assert "build_council_evidence_matrix(st.session_state.last_results)" in results_ui

    history_ui = run_app[history_start:]
    assert 'key="council_lazy_request_history"' in history_ui
    assert "if history_panel.open:" in history_ui
    assert "request_history = build_request_history_index(chat)" in history_ui
    assert "build_cross_round_comparison(selected_history_entry.get(\"results\") or [])" in history_ui
    assert "build_safe_decision_record(chat, str(selected_history_request_id))" in history_ui
    assert "build_request_evidence_dossier(" in history_ui

    assert 'key="council_lazy_production_core_report"' in history_ui
    assert "if core_panel.open:" in history_ui
    assert "_render_production_core_validation()" in history_ui
    assert "HOTFIX141_ABC_Lifecycle_Audit.json" in history_ui

    assert 'with st.container(key="council-composer-panel")' in run_app
    assert 'send_clicked = st.button(' in run_app
    composer_start = run_app.index('typed_prompt = st.text_area(')
    composer_end = run_app.index('_startup_phase_record(st.session_state, "composer_server_render"', composer_start)
    assert "with st.form(" not in run_app[composer_start:composer_end]
    assert 'key=f"send_message_{st.session_state.input_nonce}"' in run_app
    assert 'if send_clicked and not composer_state["can_submit"]:' in run_app
    assert "require_two_provider_test and len(selected_provider_keys) < 2" in run_app


def test_composer_single_click_guard_rejects_followup_taps_until_request_rerender():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    shell_start = source.index("def _render_global_shell_policy()")
    shell_end = source.index("\n\n_STARTUP_PHASE_METRICS_KEY", shell_start)
    shell = source[shell_start:shell_end]
    run_start = source.index("def run_app() -> None:")
    run_app = source[run_start:]

    assert 'host.__aiCouncilComposerSubmitGuardVersion = "one-shot-v2"' in shell
    assert 'const sendControlSelector = ".st-key-council-composer-actions [data-testid=\'stButton\']"' in shell
    assert 'const control = button.closest(sendControlSelector)' in shell
    assert 'control.setAttribute("data-ai-council-submit-locked", "true")' in shell
    assert "event.stopImmediatePropagation();" in shell
    assert "host.queueMicrotask(() => {" in shell
    assert 'const marker = doc.getElementById("ai-council-submission-cycle")' in shell
    assert 'marker.getAttribute("data-pending") === "true"' in shell
    # Browser guard must not inspect prompt values, file names, or file bytes.
    assert ".value" not in shell
    assert ".files" not in shell
    assert "const textarea" not in shell
    assert "input.files" not in shell
    assert 'control.removeAttribute("data-ai-council-submit-locked")' in shell

    marker = run_app.index("id='ai-council-submission-cycle'")
    pending_state = run_app.index('st.session_state["_council_submission_in_progress"] = {')
    status_slot = run_app.index("send_status_slot = st.empty()")
    background_launch = run_app.index("_start_background_council_request(", pending_state)
    background_rerun = run_app.index("st.rerun()", background_launch)
    assert status_slot < marker < pending_state < background_launch < background_rerun

    finalizer_start = source.index("def _finalize_background_request_ui(")
    finalizer_end = source.index("@st.fragment(run_every=1.0)", finalizer_start)
    finalizer = source[finalizer_start:finalizer_end]
    assert 'st.session_state.pop("_council_submission_in_progress", None)' in finalizer
    assert "@st.fragment(run_every=1.0)" in source
    assert "_render_active_background_request_fragment(" in run_app
    assert "data-pending=" in run_app[marker:marker + 650]


def test_mobile_composer_accepts_inline_audio_input_without_typed_text():
    state = main._composer_submission_state(
        "",
        voice_input=object(),
    )
    assert state["can_submit"] is True
    assert state["voice_input_ready"] is True
    assert state["character_count"] == 0


def test_mobile_composer_still_rejects_empty_message_without_voice_or_attachment():
    state = main._composer_submission_state("")
    assert state["can_submit"] is False
    assert state["voice_input_ready"] is False


def test_inline_voice_recorder_is_outside_send_action_and_adjacent_in_the_three_column_action_row():
    source = Path(__file__).resolve().parents[1].joinpath("main.py").read_text(encoding="utf-8")
    run_app = source[source.index("def run_app()"):]
    composer_start = run_app.index('with st.container(key="council-composer-panel"):')
    action_row = run_app.index('    with st.container(key="council-composer-actions"):', composer_start)
    feedback_start = run_app.index('    with st.container(key="council-composer-feedback"):', action_row)
    composer_end = run_app.index(
        '_startup_phase_record(st.session_state, "composer_server_render", composer_server_started)',
        composer_start,
    )
    composer_card = run_app[composer_start:action_row]
    actions = run_app[action_row:feedback_start]
    feedback = run_app[feedback_start:composer_end]

    assert 'with st.container(key="council-composer-actions")' not in composer_card
    assert 'with st.container(key="council-composer-feedback")' not in composer_card
    assert 'typed_prompt = st.text_area(' in composer_card
    assert 'with st.container(key="council-composer-attachment-actions")' in composer_card
    assert 'with st.container(key="council-composer-attachment-preview")' in composer_card
    assert 'height=112,' in composer_card

    action_columns = actions.index("send_button_col, transcriber_choice_col, voice_button_col = st.columns(")
    send_column = actions.index("with send_button_col:", action_columns)
    send_button = actions.index("send_clicked = st.button(", send_column)
    transcriber_column = actions.index("with transcriber_choice_col:", send_button)
    transcriber_widget = actions.index('with st.popover("⌄", help="فتح قائمة محرك التفريغ"):', transcriber_column)
    voice_column = actions.index("with voice_button_col:", transcriber_widget)
    voice_container = actions.index('with st.container(key="council-composer-voice-button"):', voice_column)
    audio_input = actions.index("composer_voice_audio = st.audio_input(", voice_container)
    capture = actions.index("if composer_voice_audio is not None:", audio_input)
    transcribe = actions.index("_transcribe_voice_recording_with_selected_provider(", capture)
    transcript_stage = actions.index("_council_voice_transcript_to_insert", transcribe)
    cache_snapshot = feedback.index('pending_voice_hint = st.session_state.get("pending_voice_recording")')
    readiness = feedback.index('composer_state = _composer_submission_state(', cache_snapshot)

    assert 0 <= action_columns < send_column < send_button < transcriber_column < transcriber_widget < voice_column < voice_container < audio_input < capture < transcribe < transcript_stage
    assert cache_snapshot < readiness
    assert "with st.form(" not in actions
    assert 'disabled=False' in actions
    assert 'key=voice_input_key' in actions
    assert 'sample_rate=16000' in actions
    selector_block = actions[transcriber_column:voice_column]
    assert 'with st.popover("⌄", help="فتح قائمة محرك التفريغ")' in selector_block
    assert 'st.markdown("**محرك التفريغ**")' in selector_block
    assert 'st.radio(' in selector_block
    assert 'label_visibility="collapsed"' in selector_block
    assert '"whisper-large-v3": "Whisper Large v3"' in selector_block
    assert '"whisper-large-v3-turbo": "Whisper Turbo"' in selector_block
    assert 'options=("gemini", *GROQ_VOICE_TRANSCRIPTION_MODELS)' in selector_block
    native_audio_call = actions[actions.index("composer_voice_audio = st.audio_input("):capture]
    assert "width=" not in native_audio_call

    voice_style_start = source.index("/* Compact, colorful outer recorder tile.")
    voice_style_end = source.index("/* Main-room typography:", voice_style_start)
    wrapper_style = source[voice_style_start:voice_style_end]
    assert "linear-gradient(135deg," in wrapper_style
    assert "#7c3aed" in wrapper_style and "#2563eb" in wrapper_style and "#0891b2" in wrapper_style
    assert "font-size: 1rem !important" in wrapper_style
    assert "height: 3.15rem !important" in wrapper_style
    assert "min-height: 3.15rem !important" in wrapper_style
    assert "color: #eff6ff !important" in wrapper_style
    assert "font-weight: 900 !important" in wrapper_style
    assert "white-space: nowrap !important" in wrapper_style
    assert 'st.session_state["pending_voice_recording"] = pending_capture' in actions

    user_start = source.index("def _render_user_room(")
    user_end = source.index("_SEAT_EXECUTION_STATUS_LABELS", user_start)
    user_room = source[user_start:user_end]
    assert "st.audio_input(" not in user_room
    assert source.count("st.audio_input(") == 1
    assert 'تسجيل رسالة صوتية (اختياري)' not in source
    assert "gemini_voice_ready" not in source
    assert "if send_clicked and not voice_submission and composer_voice_audio is not None:" not in run_app

    send_gate = run_app.index("if send_clicked and not voice_submission:", composer_end)
    send_block = run_app[send_gate:run_app.index("if voice_submission:", send_gate)]
    assert "_pending_voice_recording_for_send(" in send_block
    assert "transcribe_audio_gemini(" not in send_block
    assert "MAX_VOICE_BYTES" not in send_block
    assert "voice_fingerprints" in send_block
    assert "if prompt or attachments:" in run_app[send_gate:]


def test_inline_voice_button_matches_send_and_action_row_never_wraps():
    source = Path(__file__).resolve().parents[1].joinpath("main.py").read_text(encoding="utf-8")
    assert ".st-key-council-composer-actions [data-testid=\"stHorizontalBlock\"]" in source
    assert "display: grid !important;" in source
    assert "grid-template-columns: minmax(0, 1fr) 8rem 2.4rem !important;" in source
    assert "grid-column: 3 !important;" in source
    assert "grid-column: 2 !important;" in source
    assert "width: 2.4rem !important" in source
    assert "direction: ltr !important;" in source
    assert "overflow: visible !important;" in source
    assert '.st-key-council-composer-actions [data-testid="stColumn"]:last-child' in source
    assert '.st-key-council-composer-actions [data-testid="stColumn"]:first-child' in source
    assert 'min-width: 8rem !important;' in source
    assert 'width: 8rem !important;' in source
    assert "clamp(1.02rem, 4.2vw, 1.08rem)" in source
    send_css_start = source.index('.st-key-council-composer-actions [data-testid="stButton"] button {')
    send_css_end = source.index("/* Compact, colorful outer recorder tile.", send_css_start)
    assert "font-weight: 900 !important;" in source[send_css_start:send_css_end]
    assert ".st-key-council-composer-voice-button" in source
    assert "linear-gradient(112deg, #7c3aed 0%, #2563eb 56%, #0f766e 100%)" not in source
    assert 'aria-label="Record"]::after' not in source
    assert 'aria-label="Stop recording"]::after' not in source
    assert '"🎙️ تسجيل صوتي"' in source
    assert "font-size: 1rem !important" in source
    assert "font-weight: 800 !important" in source
    assert "white-space: nowrap !important" in source
    assert "clear_composer_text_" in source
    assert 'clear_button_label = (' in source
    assert '"🗑️ مسح النص · حذف التسجيلات والتفريغات"' in source
    assert 'if voice_delete_available else "🗑️ مسح النص"' in source
    assert "مسح جميع النصوص في مربع الرسالة" in source
    assert "width: 8rem !important;" in source
    native_audio_call = source[source.index("composer_voice_audio = st.audio_input("):source.index("if composer_voice_audio is not None:")]
    assert "width=" not in native_audio_call
    assert '[data-testid="stAudioInputActionButton"]' not in source
    assert '[data-testid="stAudioInputWaveSurfer"]' not in source
    assert '[data-testid="stAudioInputWaveformTimeCode"]' not in source
    assert "Native record/stop, WaveSurfer" in source
    assert "width: 8rem !important;" in source
    assert "disabled=False" in source

def test_android_safe_refresh_recognizes_native_audio_recording_and_preview_state():
    android_source = (
        Path(__file__).resolve().parents[1]
        .joinpath("android/app/src/main/java/com/mamoussa/aicouncil/MainActivity.java")
        .read_text(encoding="utf-8")
    )
    assert "getAttribute('aria-label')" in android_source
    assert "getAttribute('title')" in android_source
    assert "data-testid')==='stAudioInputActionButton'" in android_source
    assert "label.indexOf('stop recording')" in android_source
    assert "label.indexOf('play')" in android_source
    assert "label.indexOf('pause')" in android_source



def test_composer_round_diagnostics_render_below_the_message_box():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    run_app_start = source.index("def run_app() -> None:")
    composer_end = source.index(
        '_startup_phase_record(st.session_state, "composer_server_render", composer_server_started)',
        run_app_start,
    )
    diagnostics = source.index(
        "# Render round reconciliation diagnostics below the composer, never above it.",
        composer_end,
    )
    assert composer_end < diagnostics
    assert 'لم تُعدّل حالات الجولات:' in source[diagnostics:]


def test_composer_shows_selected_attachment_previews_and_places_delete_beside_plus():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    run_app_start = source.index("def run_app() -> None:")
    composer_start = source.index('with st.container(key="council-composer-panel"):', run_app_start)
    actions = source.index('with st.container(key="council-composer-attachment-actions"):', composer_start)
    plus = source.index('with st.popover("➕", help="إضافة صورة أو ملف أو التقاط صورة بالكاميرا"):', actions)
    new_chat = source.index('with st.container(key="council-composer-new-chat-control"):', plus)
    delete = source.index('with st.container(key="council-composer-delete-voice-control"):', new_chat)
    preview = source.index('with st.container(key="council-composer-attachment-preview"):', delete)
    send_actions = source.index('with st.container(key="council-composer-actions"):', preview)
    assert actions < plus < new_chat < delete < preview < send_actions
    assert 'st.caption(f"📎 المرفقات المحددة ({len(preview_files)}) — ستُرسل مع الرسالة")' in source
    assert 'st.image(attachment, caption=attachment_name, width=150)' in source
    assert 'grid-template-columns: 3.75rem minmax(7.6rem, 1fr) 2.65rem minmax(0, 1fr) !important;' in source
    assert '[data-testid="stPopover"] > div > button' in source
    assert '.st-key-council-composer-attachment-actions [data-testid="stColumn"]:first-child button {' not in source



def test_composer_new_chat_button_duplicates_sidebar_action_and_cancels_restore():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    sidebar_start = source.index("def _render_sidebar(")
    composer_start = source.index('with st.container(key="council-composer-attachment-actions"):')
    sidebar = source[sidebar_start:composer_start]
    composer = source[composer_start:source.index('with st.container(key="council-composer-attachment-preview"):', composer_start)]

    # Preserve the original sidebar action and add a separately keyed composer action.
    assert 'key="create_independent_conversation"' in sidebar
    assert 'key="composer_create_independent_conversation"' in composer
    assert 'key="council-composer-new-chat-control"' in composer
    assert 'if st.button(\n                        "✦ محادثة جديدة"' in composer
    assert "_start_new_chat_session_state(st.session_state)" in composer
    assert "st.rerun()" in composer
    assert "_persist_active_chat_selection(new_chat)" in composer
    assert "حفظ اختيارها المشفّر لهذا الحساب على هذا المتصفح" in composer
    assert "use_container_width=False" in composer
    # The button is deliberately content-sized and centered, not stretched
    # across the whole composer column. Keep the bright gradient identity.
    assert "width: 7.1rem !important;" in source
    assert "height: 2.2rem !important;" in source
    assert "max-width: 100% !important;" in source
    assert "background: linear-gradient(112deg, #047857 0%, #059669 48%, #15803d 100%)" in source
    assert "background: linear-gradient(112deg, #059669 0%, #10b981 48%, #16a34a 100%)" in source
    assert "rgba(5, 150, 105, .30)" in source
    assert "rgba(5, 150, 105, .38)" in source
    assert "outline: 3px solid #6ee7b7 !important;" in source
    assert ".st-key-council-composer-new-chat-control button::before" not in source
    assert "color: #ffffff !important;" in source
    assert ".st-key-council-composer-new-chat-control button:focus-visible" in source
    assert "_render_new_chat_created_toast(chat, st.session_state)" in source
    assert 'duration=5' in source
    assert 'st.success("محادثة جديدة مستقلة وجاهزة.' not in source


def test_new_chat_action_preserves_the_existing_sidebar_button():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    assert 'key="create_independent_conversation"' in source
    assert 'key="composer_create_independent_conversation"' in source
    assert source.count("_start_new_chat_session_state(st.session_state)") == 2




def test_visual_theme_uses_dark_glossy_headings_fresh_surfaces_and_bold_composer():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    shell = source[source.index("def _render_main_room_shell("):source.index("def _active_chat_without_initialization(")]

    assert '[data-testid="stAppViewContainer"] h6' in shell
    assert 'section[data-testid="stSidebar"] h6' in shell
    assert "color: #0b1220 !important;" in shell
    assert "font-weight: 900 !important;" in shell
    assert "text-shadow: 0 1px 0 rgba(255, 255, 255, 0.92)" in shell
    assert "linear-gradient(180deg, #f8fcff 0%, #eff9f7 48%, #f5f8ff 100%)" in shell
    assert "linear-gradient(180deg, #eefbf8 0%, #f1f7ff 100%)" in shell
    assert "linear-gradient(135deg, rgba(204, 251, 241, 0.96)" in shell

    composer_style_start = shell.index(".st-key-council-composer-panel textarea {")
    composer_style_end = shell.index("/* Keep the delete action", composer_style_start)
    composer_style = shell[composer_style_start:composer_style_end]
    assert "font-size: 1rem !important;" in composer_style
    assert "font-size: 0.94rem !important;" in composer_style
    assert "direction: rtl !important;" in composer_style
    assert "text-align: right !important;" in composer_style
    assert "font-weight: 700 !important;" in composer_style
    assert "color: #111827 !important;" in composer_style
    assert "background: rgba(255, 255, 255, 0.98) !important;" in composer_style


def test_mobile_logo_spacer_adds_small_clearance_without_resizing_artwork():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    start = source.index("def _render_main_room_shell()")
    end = source.index("def _active_chat_without_initialization()", start)
    shell = source[start:end]

    assert "--council-brand-height: 66.6667vw;" in shell
    assert "height: var(--council-brand-height);" in shell
    assert "height: calc(var(--council-brand-height) + 10px);" in shell
    assert ".st-key-council-brand {" in shell
    assert "position: fixed !important;" in shell
    assert "top: 0 !important;" in shell
    brand_start = shell.index(".st-key-council-brand {")
    brand_end = shell.index("/* Streamlit wraps st.image", brand_start)
    brand_css = shell[brand_start:brand_end]
    assert "height: var(--council-brand-height) !important;" in brand_css
    assert "min-height: var(--council-brand-height) !important;" in brand_css
    assert "max-height: var(--council-brand-height) !important;" in brand_css
    assert "overflow: hidden !important;" in brand_css
    assert "background: transparent !important;" in brand_css
    assert "background: var(--background-color, #fff);" not in brand_css
    assert 'st.image(_optimized_council_brand_image(council_logo_path), width="stretch")' in shell


def test_running_request_labels_missing_participant_output_as_pending_not_missing():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    start = source.index("def _render_agent_rooms(")
    end = source.index("def _result_error_classification(", start)
    renderer = source[start:end]

    assert 'if state in {"RUNNING", "STARTED", "IN_PROGRESS"}:' in renderer
    assert "الطلب قيد التنفيذ؛ لم تُعرض نتيجة هذا المشارك في هذه اللقطة بعد." in renderer
    assert "لا تُعد إرسال السؤال." in renderer
    assert 'st.info("لم تُسجّل نتيجة لهذا النموذج ضمن هذا الطلب.")' in renderer
    assert 'if state in {"RUNNING", "STARTED", "IN_PROGRESS"} and not saved_for_request:' in renderer


def test_sidebar_logout_callback_runs_before_the_next_auth_gate(monkeypatch):
    state = {
        "_council_backup_json": "old-backup",
        "_council_backup_count": 3,
        "_council_backup_truncated": True,
        "_council_restore_uploader_nonce": 4,
        "_council_restore_summary": {"old": True},
    }
    fake_st = type("FakeStreamlit", (), {"session_state": state})()
    logout_calls = []
    monkeypatch.setattr(main, "st", fake_st)
    monkeypatch.setattr(main, "logout_supabase_user", lambda supplied_st: logout_calls.append(supplied_st))

    main._logout_supabase_user_from_sidebar()

    assert logout_calls == [fake_st]
    assert "_council_backup_json" not in state
    assert "_council_backup_count" not in state
    assert "_council_backup_truncated" not in state
    assert state["_council_restore_uploader_nonce"] == 5
    assert "_council_restore_summary" not in state

    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    sidebar_start = source.index("def _render_sidebar(rounds:")
    run_app_start = source.index("def run_app() -> None:")
    sidebar = source[sidebar_start:run_app_start]
    run_app = source[run_app_start:]
    callback_start = source.index("def _logout_supabase_user_from_sidebar() -> None:")
    callback = source[callback_start:sidebar_start]

    assert "on_click=_logout_supabase_user_from_sidebar" in sidebar
    assert 'if st.button("تسجيل الخروج من التخزين السحابي"' not in sidebar
    assert "logout_supabase_user(st)" in callback
    assert "st.rerun()" not in callback
    assert run_app.index("auth_gate = ensure_supabase_auth(st)") < run_app.index("_render_sidebar(")


def test_composer_voice_delete_icon_is_compact_and_has_no_glow():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    style_start = source.index(".st-key-council-composer-delete-voice-control button {")
    style_end = source.index("/* One fixed horizontal action row", style_start)
    style = source[style_start:style_end]

    button_css = style[:style.index(".st-key-council-composer-delete-voice-control button::after")]
    icon_css = style[
        style.index(".st-key-council-composer-delete-voice-control button::after"):
        style.index(".st-key-council-composer-delete-voice-control button:hover")
    ]
    assert "height: 2.2rem !important;" in button_css
    assert "width: 2.2rem !important;" in button_css
    assert "border-radius: 10px !important;" in button_css
    assert "box-shadow: none !important;" in button_css
    assert 'content: "";' in icon_css
    assert "background-image: url(\"data:image/svg+xml," in icon_css
    assert "background-size: 16px 16px;" in icon_css
    assert "box-shadow: none !important;" in style
    assert "filter: none !important;" in style
    assert "transform: none !important;" in style
    assert "clear_composer_text_" in source
    assert "_stage_voice_transcript_removal(st.session_state, active_voice_chat_id)" in source



def test_composer_clear_rotates_only_the_textarea_widget_key():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    assert '"composer_text_nonce": 0' in source
    assert 'f"council_message_input_{st.session_state.input_nonce}_"' in source
    assert 'f"{st.session_state.composer_text_nonce}"' in source
    assert 'file_key = f"council_message_files_{st.session_state.input_nonce}"' in source
    assert "def _advance_composer_text_nonce(session_state: Any) -> int:" in source
    assert "clear_composer_clicked = st.button(" in source
    assert "disabled=False" in source
    assert "textarea contains client-side" in source
    assert '_advance_composer_text_nonce(st.session_state)' in source
    assert 'if voice_delete_available:' in source
    assert '_stage_voice_transcript_removal(st.session_state, active_voice_chat_id)' in source


def test_advance_composer_text_nonce_preserves_other_composer_widget_nonces():
    import main

    state = {"input_nonce": 12, "composer_text_nonce": 4, "voice_nonce": 3}
    assert main._advance_composer_text_nonce(state) == 5
    assert state["composer_text_nonce"] == 5
    assert state["input_nonce"] == 12
    assert state["voice_nonce"] == 3

    # The textarea key changes, while attachment, camera and send widget keys
    # remain bound to the unchanged input_nonce.
    old_text_key = f"council_message_input_{state['input_nonce']}_4"
    new_text_key = f"council_message_input_{state['input_nonce']}_{state['composer_text_nonce']}"
    file_key = f"council_message_files_{state['input_nonce']}"
    assert old_text_key != new_text_key
    assert file_key == "council_message_files_12"



def test_send_run_replaces_request_rooms_with_completed_answers_before_optional_telemetry():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    run_app = source[source.index("def run_app() -> None:"):]
    timeline = run_app.index('with st.container(key="council-history-panel"):')
    timeline_complete = run_app.index(
        '_startup_phase_record(st.session_state, "conversation_timeline_render",',
        timeline,
    )
    initial_rooms = run_app.index("voice_submission = _render_agent_rooms(", timeline_complete)
    assert "render_user_room=True" in run_app[initial_rooms:initial_rooms + 500]
    assert "render_request_rooms=False" in run_app[initial_rooms:initial_rooms + 500]
    slot = run_app.index("request_rooms_slot = st.empty()", initial_rooms)
    initial_request_rooms = run_app.index("with request_rooms_slot.container():", slot)
    assert slot < initial_request_rooms

    # The live response surface must sit directly after the user's message
    # timeline, before round diagnostics and the large operational evidence panel.
    round_diagnostics = run_app.index(
        'round_repair = st.session_state.get("_canonical_round_status_repair")',
        initial_request_rooms,
    )
    operational_cockpit = run_app.index("_render_operational_evidence_cockpit(", round_diagnostics)
    assert timeline < timeline_complete < initial_rooms < initial_request_rooms
    assert initial_request_rooms < round_diagnostics < operational_cockpit
    assert run_app.index("_render_operational_evidence_cockpit(") > initial_rooms

    final_save = run_app.index("final_persist_confirmed = _supabase_persist_completed_chat(chat)")
    replace_slot = run_app.index("request_rooms_slot.empty()", final_save)
    immediate_rooms = run_app.index("with request_rooms_slot.container():", replace_slot)
    optional_telemetry = run_app.index("for provider_result in results or []:", immediate_rooms)
    assert final_save < replace_slot < immediate_rooms < optional_telemetry
    assert "render_user_room=False" in run_app[immediate_rooms:optional_telemetry]
    assert "render_request_rooms=True" in run_app[immediate_rooms:optional_telemetry]
    assert "st.rerun()" in run_app[optional_telemetry:]


def test_agent_rooms_can_render_request_cards_without_rerendering_user_history(monkeypatch):
    user_room_calls = []
    monkeypatch.setattr(
        main,
        "_render_user_room",
        lambda *args, **kwargs: user_room_calls.append((args, kwargs)) or None,
    )

    result = main._render_agent_rooms(
        {"messages": [], "request_records": []},
        {},
        {},
        render_user_room=False,
        render_request_rooms=True,
    )

    assert result is None
    assert user_room_calls == []



def test_active_restore_failure_is_visible_and_disables_send_until_retry():
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    run_app = source[source.index("def run_app() -> None:"):]
    assert '"إعادة استعادة المحادثة النشطة"' in run_app
    assert 'active_restore_blocked_id == str(chat.get("conversation_id") or "")' in run_app
    assert "active_restore_blocked" in run_app[run_app.index("key=f\"send_message_"):run_app.index("key=f\"send_message_") + 500]
    assert "if send_clicked and active_restore_blocked:" in run_app
    assert "لم ننشئ Message أو Request أو Round ولم نستدعِ أي نموذج." in run_app



def test_agent_rooms_can_defer_request_cards_without_touching_saved_results(monkeypatch):
    user_room_calls = []
    get_seats_calls = []
    monkeypatch.setattr(
        main,
        "_render_user_room",
        lambda *args, **kwargs: user_room_calls.append(True) or None,
    )
    monkeypatch.setattr(main, "get_seats", lambda: get_seats_calls.append(True) or [])

    result = main._render_agent_rooms(
        {"messages": [], "request_records": [{"request_id": "request-1"}]},
        {},
        {},
        render_user_room=True,
        render_request_rooms=False,
    )

    assert result is None
    assert user_room_calls == [True]
    assert get_seats_calls == []

