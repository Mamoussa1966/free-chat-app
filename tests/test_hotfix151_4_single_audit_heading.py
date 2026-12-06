from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MAIN = ROOT / "main.py"


def _v23_sidebar_source():
    source = MAIN.read_text(encoding="utf-8")
    helper_start = source.index("def _render_technical_audit_sidebar(")
    run_start = source.index("def run_app() -> None:", helper_start)
    helper = source[helper_start:run_start]
    panel_start = helper.index('with st.expander("🔐 V23 Security / Context / Platform Audit", expanded=False):')
    return source, helper, helper[panel_start:]


def test_v23_audit_has_one_visible_heading_and_uses_sidebar_width():
    source, helper, panel = _v23_sidebar_source()
    assert source.count('with st.expander("🔐 V23 Security / Context / Platform Audit", expanded=False)') == 1
    assert source.count('st.subheader("🔐 V23 Security / Context / Platform Audit")') == 0
    assert "with st.sidebar:" in helper
    assert "st.columns([1.15, 1.15, 1.15, 1.15])" not in panel
    assert 'with st.expander("🔐 V23 Security / Context / Platform Audit", expanded=False):' in panel


def test_v23_actions_and_abcs_remain_inside_the_same_sidebar_panel():
    source, helper, panel = _v23_sidebar_source()
    for label in (
        "Run full V23 platform audit",
        "Copy Full V23 Audit Report",
        "Download Full V23 Audit JSON",
        "Print",
        "Run A/B/C Multi-Request Lifecycle Audit",
        "A/B/C — Independent Request Lifecycle Audit",
    ):
        assert label in panel, label
    assert 'if st.button("Run A/B/C Multi-Request Lifecycle Audit", key="v23_multi_request_audit"):' in panel
    assert "A/B/C — Independent Request Lifecycle Audit" not in source[source.index("def run_app() -> None:"):]
