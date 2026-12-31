"""Regression tests for the Streamlit text-composer -> request prompt handoff."""
from pathlib import Path

from streamlit.testing.v1 import AppTest


ROOT = Path(__file__).resolve().parents[1]
HARNESS = ROOT / "tests" / "fixtures" / "text_composer_submission_app.py"


def test_textarea_value_reaches_request_payload_only_after_send_click():
    message = "اختبار إرسال نص QA-20261027: يجب أن يصل هذا النص كما هو إلى دورة الطلب."

    app = AppTest.from_file(str(HARNESS), default_timeout=15).run()
    assert not app.exception
    assert len(app.text_area) == 1
    assert app.text_area[0].label == "💬 رسالة المجلس"
    assert len(app.form_submit_button) == 1
    assert app.form_submit_button[0].label == "📨 إرسال إلى المجلس"
    assert app.session_state["request_cycle_payloads"] == []

    # Form edits remain local until the sole submit button sends the buffered value.
    app.text_area[0].set_value(message)
    assert app.session_state["request_cycle_payloads"] == []

    app.form_submit_button[0].click().run()
    assert not app.exception
    assert app.session_state["request_cycle_payloads"] == [message]
    assert len(app.text_area) == 1
    assert app.text_area[0].value == ""

    # A normal rerun cannot replay a previously accepted message.
    app.run()
    assert not app.exception
    assert app.session_state["request_cycle_payloads"] == [message]
    assert app.text_area[0].value == ""


def test_send_progress_indicator_is_anchored_after_the_two_action_row_for_each_request():
    source = (ROOT / "main.py").read_text(encoding="utf-8")
    run_app_start = source.index("def run_app() -> None:")
    run_app = source[run_app_start:]

    composer_start = run_app.index('with st.container(key="council-composer-panel"):')
    action_row = run_app.index('with st.container(key="council-composer-actions"):', composer_start)
    send_columns = run_app.index("send_button_col, transcriber_choice_col, voice_button_col = st.columns(", action_row)
    send_column = run_app.index("with send_button_col:", send_columns)
    form_start = run_app.index("with st.form(", send_column)
    send_button = run_app.index("send_clicked = st.form_submit_button(", form_start)
    transcriber_column = run_app.index("with transcriber_choice_col:", send_button)
    transcriber_widget = run_app.index('with st.popover("⌄", help="فتح قائمة محرك التفريغ"):', transcriber_column)
    voice_column = run_app.index("with voice_button_col:", transcriber_widget)
    voice_control = run_app.index('with st.container(key="council-composer-voice-button"):', voice_column)
    audio_input = run_app.index("composer_voice_audio = st.audio_input(", voice_control)
    status_slot = run_app.index("send_status_slot = st.empty()", audio_input)
    status_anchor = run_app.index('data-testid="ai-council-send-status-anchor"', status_slot)

    accepted_message = run_app.index('record_message(chat, user_message_id, "user", prompt,')
    spinner_slot = run_app.index("with send_status_slot.container():", accepted_message)
    spinner = run_app.index('with st.spinner("جارٍ"):', spinner_slot)
    request_dispatch = run_app.index("results = _run_council(", spinner)

    assert composer_start < action_row < send_columns < send_column < form_start < send_button < transcriber_column < transcriber_widget < voice_column < voice_control < audio_input < status_slot < status_anchor
    assert accepted_message < spinner_slot < spinner < request_dispatch
    assert 'with st.spinner("المجلس ينفذ Free API Cascade…")' not in source
    assert 'data-testid="ai-council-send-status-anchor"' in source
    # The one-shot browser submit lock remains the duplicate-send protection.
    assert 'data-ai-council-submit-locked' in source
    assert "data-pending=" in source


def test_production_run_app_has_one_send_action_and_routes_it_to_the_request_path():
    source = (ROOT / "main.py").read_text(encoding="utf-8")
    run_app_start = source.index("def run_app() -> None:")
    run_app = source[run_app_start:]
    composer_start = run_app.index('typed_prompt = st.text_area(')
    form_start = run_app.index("with st.form(", composer_start)
    send_button = run_app.index("send_clicked = st.form_submit_button(", form_start)
    send_end = run_app.index('        active_submission = st.session_state.get("_council_submission_in_progress")', send_button)
    resolver = run_app.index(
        "prompt = _text_prompt_for_submission(typed_prompt, send_clicked)",
        send_end,
    )
    submission_gate = run_app.index("if prompt or attachments:", resolver)
    request_dispatch = run_app.index(
        "selected_seat_keys=selected_provider_keys",
        submission_gate,
    )

    assert composer_start < form_start < send_button < send_end < resolver < submission_gate < request_dispatch
    form_block = run_app[form_start:send_button]
    send_block = run_app[send_button:send_end]
    assert 'st.text_area(' in run_app[composer_start:form_start]
    assert 'st.file_uploader(' in run_app[composer_start:form_start]
    assert 'key=f"council_message_form_{st.session_state.input_nonce}"' in form_block
    assert "clear_on_submit=False" in form_block
    assert "enter_to_submit=False" in form_block
    assert '"📨 إرسال إلى المجلس"' in send_block
    assert 'key=f"send_message_{st.session_state.input_nonce}"' in send_block
    assert "disabled=(" in send_block
    disabled_start = send_block.index("disabled=(")
    disabled_end = send_block.index("),", disabled_start)
    disabled_expression = send_block[disabled_start:disabled_end]
    assert 'composer_state["can_submit"]' not in disabled_expression
    assert "(not selected_provider_keys and not save_without_ai)" in disabled_expression
    assert "(require_two_provider_test and len(selected_provider_keys) < 2)" in disabled_expression
    assert 'if send_clicked and not composer_state["can_submit"]:' in run_app
    assert 'st.session_state["_council_composer_notice"] = notice' in run_app
    assert "live_chairman_test_clicked" not in source
    assert "🧪 اختبار حي فعلي لرئيس المجلس" not in source

    # Accepted message identity is committed and the composer key rotated before provider work.
    message_commit = source.index(
        'record_message(chat, user_message_id, "user", prompt,',
        send_end + run_app_start,
    )
    rotate_input = source.index("st.session_state.input_nonce += 1", message_commit)
    provider_work = source.index("with send_status_slot.container():", rotate_input)
    assert message_commit < rotate_input < provider_work
    assert source.count("st.session_state.input_nonce += 1") >= 3



def test_composer_notice_is_rendered_below_the_editable_textarea():
    source = (ROOT / "main.py").read_text(encoding="utf-8")
    run_app_start = source.index("def run_app() -> None:")
    run_app = source[run_app_start:]

    composer_start = run_app.index('with st.container(key="council-composer-panel"):')
    textarea_shell = run_app.index(
        'with st.container(key="council-composer-textarea-shell"):',
        composer_start,
    )
    textarea = run_app.index('typed_prompt = st.text_area(', textarea_shell)
    notice_state = run_app.index('composer_notice = str(', composer_start)
    notice_container = run_app.index(
        'with st.container(key="council-composer-notice"):',
        textarea,
    )
    notice_render = run_app.index('st.warning(composer_notice)', notice_container)
    attachment_actions = run_app.index(
        'with st.container(key="council-composer-attachment-actions"):',
        notice_render,
    )

    assert composer_start < notice_state < textarea_shell < textarea
    assert textarea < notice_container < notice_render < attachment_actions
    assert 'st.session_state.pop("_council_composer_notice", "")' in run_app
