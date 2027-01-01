from pathlib import Path

SOURCE = Path(__file__).resolve().parents[1] / "main.py"
TEXT = SOURCE.read_text(encoding="utf-8")


def test_hotfix156_uses_multiline_mobile_composer_not_chat_input():
    assert "st.text_area(" in TEXT
    assert 'placeholder="اكتب رسالتك هنا…\\nلإضافة سطر جديد، تابع الكتابة «Enter»\\nثم اضغط «إرسال إلى المجلس»."' in TEXT
    composer = TEXT[TEXT.index("typed_prompt = st.text_area("):TEXT.index("active_voice_chat_id =", TEXT.index("typed_prompt = st.text_area("))]
    assert "تابع الكتابة «Enter»" in composer
    # The only legacy mention may be a compatibility comment; no executable chat_input call remains.
    assert "submission = st.chat_input(" not in TEXT


def test_hotfix156_submission_is_explicitly_button_gated_and_disabled_without_provider():
    run_start = TEXT.index("def run_app() -> None:")
    send_start = TEXT.index("send_clicked = st.button(", run_start)
    send_end = TEXT.index("\n\n    prompt = ", send_start)
    send_block = TEXT[send_start:send_end]
    assert '"📨 إرسال إلى المجلس"' in send_block
    assert "disabled=(" in send_block
    disabled_start = send_block.index("disabled=(")
    disabled_end = send_block.index("),", disabled_start)
    disabled_expression = send_block[disabled_start:disabled_end]
    # The button stays enabled according to participant policy only.
    # Empty text and attachment validation remains server-side after the click.
    assert 'composer_state["can_submit"]' not in disabled_expression
    assert "(not selected_provider_keys and not save_without_ai)" in disabled_expression
    assert 'if send_clicked and not composer_state["can_submit"]:' in TEXT
    assert "(require_two_provider_test and len(selected_provider_keys) < 2)" in send_block
    assert "with st.form(" not in TEXT[run_start:send_end]
    assert "elif send_clicked:" in TEXT
    assert "_text_prompt_for_submission(typed_prompt, send_clicked)" in TEXT


def test_hotfix156_section_actions_have_copy_print_download():
    assert "def _render_section_actions(" in TEXT
    assert "📋 نسخ" in TEXT
    assert "🖨️ طباعة" in TEXT
    assert '"⬇️ Download"' in TEXT
    assert TEXT.count("_render_section_actions(") >= 10


def test_hotfix156_v23_actions_are_stacked_in_sidebar_and_complete():
    helper_start = TEXT.index("def _render_technical_audit_sidebar(")
    run_start = TEXT.index("def run_app() -> None:", helper_start)
    helper = TEXT[helper_start:run_start]
    start = helper.index("v23_panel = st.expander(")
    block = helper[start:]
    assert "with st.sidebar:" in helper
    assert 'key="council_lazy_v23_platform_audit"' in block
    assert "if v23_panel.open:" in block
    assert "with v23_panel:" in block
    assert 'if st.button("▶️ Run full V23 platform audit", key="v23_platform_audit_actionbar", use_container_width=True):' in block
    assert "v23_full_audit_print_disabled_156" in block
    assert "v23_full_audit_download_151_3" in block
    assert "Run full V23 platform audit" in block
    assert "Copy Full V23 Audit Report" in block
    assert "Print" in block
    assert "Download Full V23 Audit JSON" in block
    assert "Run A/B/C Multi-Request Lifecycle Audit" in block
    assert "st.columns([1.15, 1.15, 1.15, 1.15])" not in block


def test_hotfix156_preserves_free_only_provider_contract():
    assert "لا Local Engine ولا Paid fallback" in TEXT
    assert "الوكلاء والنماذج التي تجتاز بوابة عدم التكلفة الحالية" in TEXT
    assert "provider_zero_cost_policy_block_reason" in TEXT
    assert "capture_credentials" in TEXT
    assert "capture_model_candidates" in TEXT


def test_hotfix156_idle_composer_does_not_hide_following_sections():
    marker = "elif send_clicked:"
    start = TEXT.index(marker)
    tail = TEXT[start:TEXT.index("if attachments is None:", start)]
    assert "return" not in tail
    assert 'prompt = ""' in tail
    assert "attachments = []" in tail
