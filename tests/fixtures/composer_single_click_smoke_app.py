"""Offline smoke fixture for a one-touch message send on a phone-sized browser.

This mirrors the production widget topology: the textarea is a live widget
outside the composer action row, and Send is a normal button. It never imports
the Council provider stack, reads secrets, persists data, or calls any API.
"""
import streamlit as st

if "input_nonce" not in st.session_state:
    st.session_state["input_nonce"] = 0
if "accepted_messages" not in st.session_state:
    st.session_state["accepted_messages"] = []

nonce = int(st.session_state["input_nonce"])
with st.container(key="council-composer-panel"):
    typed_prompt = st.text_area(
        "💬 رسالة المجلس",
        key=f"single_click_text_{nonce}",
        height=112,
        max_chars=20000,
    )

with st.container(key="council-composer-actions"):
    send_column, transcriber_column, voice_column = st.columns(
        [1.2, 0.5, 0.8],
        gap="small",
        vertical_alignment="center",
        wrap=False,
    )
    with send_column:
        send_clicked = st.button(
            "📨 إرسال إلى المجلس",
            type="primary",
            use_container_width=True,
            key=f"single_click_send_{nonce}",
        )
    with transcriber_column:
        st.empty()
    with voice_column:
        st.caption("🎙️")

if send_clicked:
    payload = str(typed_prompt or "").strip()
    if payload:
        st.session_state["accepted_messages"].append(payload)
        st.session_state["input_nonce"] = nonce + 1
        st.rerun()

accepted = st.session_state["accepted_messages"]
st.markdown(
    '<div id="single-click-acceptance" '
    f'data-count="{len(accepted)}">ACCEPTED_MESSAGES={len(accepted)}</div>',
    unsafe_allow_html=True,
)
for index, payload in enumerate(accepted, start=1):
    st.text(f"Accepted {index}: {payload}")
