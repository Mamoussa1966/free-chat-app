from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MAIN = ROOT / "main.py"


def test_v23_audit_controls_are_stacked_in_the_sidebar():
    source = MAIN.read_text(encoding="utf-8")
    helper_start = source.index("def _render_technical_audit_sidebar(")
    run_start = source.index("def run_app() -> None:", helper_start)
    sidebar_helper = source[helper_start:run_start]
    assert "with st.sidebar:" in sidebar_helper
    assert 'v23_panel = st.expander(' in sidebar_helper
    assert 'key="council_lazy_v23_platform_audit"' in sidebar_helper
    assert "if v23_panel.open:" in sidebar_helper
    assert "with v23_panel:" in sidebar_helper
    assert 'on_change="rerun"' in sidebar_helper
    assert 'if st.button("▶️ Run full V23 platform audit", key="v23_platform_audit_actionbar", use_container_width=True):' in sidebar_helper
    assert 'Copy Full V23 Audit Report' in sidebar_helper
    assert 'v23_full_audit_download_151_3' in sidebar_helper
    assert "st.columns([1.15, 1.15, 1.15, 1.15])" not in sidebar_helper
    assert "st.iframe(copy_html, height=58)" in sidebar_helper
    assert "st.iframe(print_html, height=58)" in sidebar_helper
    assert 'if st.button("Run A/B/C Multi-Request Lifecycle Audit", key="v23_multi_request_audit"):' in sidebar_helper
    assert "A/B/C — Independent Request Lifecycle Audit" in sidebar_helper
    assert 'key="v23_platform_audit")' not in source


def test_copy_serializes_complete_payload_directly_not_visible_report():
    source = MAIN.read_text(encoding="utf-8")
    assert 'copy_payload = json.dumps(audit_export, ensure_ascii=False, indent=2, sort_keys=True, default=str)' in source
    assert 'navigator.clipboard.writeText(payload)' in source
    assert 'ta.value = payload' in source
    assert 'st.code(audit_export_text, language="json")' in source
    # Copy must not be derived from the visible st.code text.
    assert 'copy_payload = json.dumps(audit_export_text' not in source


def test_download_uses_same_exact_export_text():
    source = MAIN.read_text(encoding="utf-8")
    download_start = source.index('"💾 Download Full V23 Audit JSON"')
    block = source[download_start:source.index('st.caption("أزرار التدقيق مرتبة عموديًا', download_start)]
    assert 'data=audit_export_text if report else ""' in block
    assert 'file_name="V23_FULL_PLATFORM_AUDIT.json"' in block
    assert 'mime="application/json"' in block
