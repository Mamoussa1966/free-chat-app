import streamlit as st

st.set_page_config(
    page_title="AI Council — Free Cascade",
    page_icon="ai_council_brand.png",
    layout="wide",
    initial_sidebar_state="collapsed",
)

from main import run_app

run_app()
