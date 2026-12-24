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

# The isolated fixture tests only the ordinary user Send action; it never dispatches a provider.
prompt = _text_prompt_for_submission(typed_prompt, bool(send_clicked))
if prompt:
    st.session_state["request_cycle_payloads"].append(prompt)
    st.session_state["input_nonce"] += 1
    st.rerun()

st.caption(f"Captured request submissions: {len(st.session_state['request_cycle_payloads'])}")
