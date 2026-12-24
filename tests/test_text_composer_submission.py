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
    assert len(app.form_submit_button) == 2
    assert app.form_submit_button[0].label == "📨 إرسال إلى المجلس"
    assert app.form_submit_button[1].label == "🧪 اختبار حي فعلي لرئيس المجلس"
    assert app.session_state["request_cycle_payloads"] == []

    # An edit causes a Streamlit rerun, but must not dispatch by itself.
    # Form values stay client-side until the submit click sends them in one batch.
    app.text_area[0].set_value(message)
    assert app.session_state["request_cycle_payloads"] == []

    # Clicking the explicit submit button forwards the exact text in that batch.
    app.form_submit_button[0].click().run()
    assert not app.exception
    assert app.session_state["request_cycle_payloads"] == [message]
    assert len(app.text_area) == 1
    assert app.text_area[0].value == ""

    # A plain subsequent rerun must neither replay the request nor restore text.
    app.run()
    assert not app.exception
    assert app.session_state["request_cycle_payloads"] == [message]
    assert app.text_area[0].value == ""


def test_production_run_app_wires_exact_text_widget_and_send_event_to_request_path():
    source = (ROOT / "main.py").read_text(encoding="utf-8")
    run_app_start = source.index("def run_app() -> None:")
    form_start = source.index("with st.form(", run_app_start)
    composer_start = source.index('typed_prompt = st.text_area(', form_start)
    send_button = source.index("send_clicked = st.form_submit_button(", form_start)
    live_test_button = source.index(
        "live_chairman_test_clicked = st.form_submit_button(",
        send_button,
    )
    send_end = source.index("\n\n    prompt = ", send_button)
    test_prompt_branch = source.index("if live_chairman_test_clicked:", send_end)
    test_prompt_branch_end = source.index("elif voice_submission:", test_prompt_branch)
    resolver = source.index(
        "prompt = _text_prompt_for_submission(typed_prompt, send_clicked)",
        test_prompt_branch_end,
    )
    submission_gate = source.index("if prompt or attachments:", resolver)
    request_dispatch = source.index(
        "selected_seat_keys=selected_provider_keys",
        submission_gate,
    )

    assert run_app_start < form_start < composer_start < send_button < live_test_button < send_end < test_prompt_branch < test_prompt_branch_end < resolver < submission_gate < request_dispatch
    form_block = source[form_start:send_button]
    send_block = source[send_button:send_end]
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
    assert 'if send_clicked and not composer_state["can_submit"]:' in source
    assert 'st.session_state["_council_composer_notice"] = notice' in source
    assert "st.session_state.input_nonce += 1" in source

    # The test button is an alternate submit action in the same form, and its
    # prompt enters the shared request path rather than a direct provider call.
    assert '"🧪 اختبار حي فعلي لرئيس المجلس"' in send_block
    assert "not chairman_test_storage_ready" in send_block
    assert "LIVE_CHAIRMAN_SMOKE_TEST_PROMPT" in source[test_prompt_branch:test_prompt_branch_end]
    assert '"live_chairman_smoke_test": bool(live_chairman_test_clicked)' in source
    assert "results = _run_council(" in source[resolver:]

    # Once the canonical user MessageRecord is committed, rotate the composer
    # widget namespace before provider work. The accepted text must not depend
    # on reaching the far end of slow/fallible provider and audit processing.
    message_commit = source.index(
        'record_message(chat, user_message_id, "user", prompt,',
        send_end,
    )
    rotate_input = source.index("st.session_state.input_nonce += 1", message_commit)
    provider_work = source.index('with st.spinner("المجلس ينفذ Free API Cascade…")', rotate_input)
    assert message_commit < rotate_input < provider_work
    assert source.count("st.session_state.input_nonce += 1") >= 3


def test_live_chairman_smoke_button_submits_once_through_isolated_form_handoff():
    app = AppTest.from_file(str(HARNESS), default_timeout=15).run()
    assert not app.exception
    assert app.session_state["request_cycle_payloads"] == []
    assert app.form_submit_button[1].label == "🧪 اختبار حي فعلي لرئيس المجلس"

    app.form_submit_button[1].click().run()
    assert not app.exception
    assert len(app.session_state["request_cycle_payloads"]) == 1
    assert app.session_state["request_cycle_payloads"][0].startswith(
        "اختبار حي فعلي لرئيس المجلس"
    )
    assert app.session_state["provider_calls"] == []
