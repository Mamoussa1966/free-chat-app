from pathlib import Path
import ast


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / ".github" / "scripts" / "verify_hosted_streamlit_runtime_sha.py"
SOURCE = SCRIPT.read_text(encoding="utf-8")


def _diagnostic_dict():
    tree = ast.parse(SOURCE)
    function = next(
        node for node in tree.body
        if isinstance(node, ast.FunctionDef) and node.name == "read_page_diagnostics"
    )
    return next(
        node for node in ast.walk(function)
        if isinstance(node, ast.Dict)
        and any(
            isinstance(key, ast.Constant)
            and key.value == "streamlit_root_preflight_status"
            for key in node.keys
        )
    )


def test_runtime_probe_runs_after_anonymous_streamlit_root_handshake():
    tree = ast.parse(SOURCE)
    function = next(
        node for node in tree.body
        if isinstance(node, ast.FunctionDef) and node.name == "read_page_diagnostics"
    )
    calls = [
        node for node in ast.walk(function)
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and node.func.attr == "goto"
    ]
    call_lines = sorted(node.lineno for node in calls)
    assert len(call_lines) == 2
    assert call_lines[0] < call_lines[1]
    assert 'page.goto(APP_URL, wait_until="domcontentloaded", timeout=45_000)' in SOURCE
    assert 'page.goto(PROBE_URL, wait_until="domcontentloaded", timeout=45_000)' in SOURCE
    assert "runtime_probe_query_preserved_after_redirect" in SOURCE
    assert "searchParams.get('runtime_probe') === '1'" in SOURCE


def test_runtime_diagnostic_reports_app_specific_and_transport_markers():
    keys = [key.value for key in _diagnostic_dict().keys if isinstance(key, ast.Constant)]
    required = {
        "streamlit_root_preflight_status", "streamlit_root_preflight_path",
        "main_document_status", "probe_final_path",
        "runtime_probe_query_preserved_after_redirect", "page_title",
        "page_root_present", "streamlit_app_present", "streamlit_sidebar_present",
        "council_brand_present", "council_composer_present", "pre_element_count",
        "iframe_count", "iframe_locations", "websocket_count",
        "websocket_closed_count", "websocket_error_count", "websocket_paths",
        "runtime_probe_marker_present", "page_text_sha256", "page_state",
        "stylesheet_responses", "failed_stylesheets", "page_error_count",
        "console_error_count",
    }
    assert set(keys) == required


def test_runtime_diagnostic_uses_only_sanitized_iframe_and_websocket_identifiers():
    assert 'urlsplit(websocket.url).path' in SOURCE
    assert 'urlsplit(frame.url).hostname' in SOURCE
    assert 'urlsplit(frame.url).path' in SOURCE
    assert 'websocket.on("socketerror"' in SOURCE
    assert "iframe_locations" in SOURCE
    assert "runtime_probe_query_preserved_after_redirect" in SOURCE
    assert '"page_text_sha256"' in SOURCE
    assert "never page text" in SOURCE.lower()
    assert "cookies" in SOURCE.lower()
    assert "response bodies" in SOURCE.lower()
