"""Isolated Streamlit AppTest harness for the production text-composer handoff.

This exercises real Streamlit widget reruns but never calls a provider API.
"""
import streamlit as st

from main import _text_prompt_for_submission

if "request_cycle_payloads" not in st.session_state:
    st.session_state["request_cycle_payloads"] = []
if "input_nonce" not in st.session_state:
    st.session_state["input_nonce"] = 0
if "provider_calls" not in st.session_state:
    st.session_state["provider_calls"] = []

input_nonce = int(st.session_state["input_nonce"])
with st.form(
    f"council_message_form_{input_nonce}",
    clear_on_submit=False,
    enter_to_submit=False,
):
    typed_prompt = st.text_area(
        "💬 رسالة المجلس",
        placeholder="اكتب رسالتك هنا… اضغط Enter للانتقال إلى سطر جديد، ثم اضغط زر الإرسال.",
        key=f"council_message_input_{input_nonce}",
    )
    send_clicked = st.form_submit_button(
        "📨 إرسال إلى المجلس",
        type="primary",
        key=f"send_message_{input_nonce}",
    )
    live_chairman_test_clicked = st.form_submit_button(
        "🧪 اختبار حي فعلي لرئيس المجلس",
        key=f"live_chairman_smoke_test_{input_nonce}",
    )

# The isolated fixture tests only the UI handoff; it never calls a provider.
live_test_prompt = "اختبار حي فعلي لرئيس المجلس عبر مسار الإرسال المشترك."
prompt = _text_prompt_for_submission(
    live_test_prompt if live_chairman_test_clicked else typed_prompt,
    bool(send_clicked or live_chairman_test_clicked),
)
if prompt:
    # Capture precisely what the real request path receives, without dispatching
    # any network/provider request from an automated regression test.
    st.session_state["request_cycle_payloads"].append(prompt)
    # A submitted message is considered consumed only after it enters the
    # application request path. New widget keys make the next composer empty.
    st.session_state["input_nonce"] += 1
    st.rerun()

st.caption(f"Captured request submissions: {len(st.session_state['request_cycle_payloads'])}")
