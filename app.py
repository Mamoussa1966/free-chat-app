import streamlit as st

st.set_page_config(
    page_title="AI Council — Free Cascade",
    page_icon="🏛️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Keep the isolated G2 diagnostics reachable before Supabase Auth returns
# from run_app(). Render the link only when both the Test URL and its pinned
# publishable-key fingerprint match; this code performs no network request.
try:
    from g2_captcha_probe import (
        G2CaptchaProbeError,
        validate_test_probe_target,
    )
    from supabase_streamlit_auth import get_supabase_config
except ImportError:
    pass
else:
    try:
        g2_test_url, g2_test_key, g2_test_enabled = get_supabase_config(st)
        if g2_test_enabled:
            validate_test_probe_target(g2_test_url, g2_test_key)
            st.page_link(
                "pages/98_G2_Turnstile_Diagnostics.py",
                label="🧪 G2 — فتح صفحة تشخيص CAPTCHA (Test فقط)",
                help="يظهر هذا الرابط فقط عند تطابق مشروع Supabase Test وبصمة مفتاحه المسموح بها.",
            )
    except (G2CaptchaProbeError, ValueError):
        # Fail closed: do not expose Test diagnostics for any other project.
        pass

from main import run_app

run_app()
