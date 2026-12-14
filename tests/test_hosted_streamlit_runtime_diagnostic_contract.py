from pathlib import Path
import ast


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / ".github" / "scripts" / "verify_hosted_streamlit_runtime_sha.py"
SOURCE = SCRIPT.read_text(encoding="utf-8")


def test_runtime_probe_runs_after_anonymous_streamlit_root_handshake():
    tree = ast.parse(SOURCE)
    function = next(
        node for node in tree.body
        if isinstance(node, ast.FunctionDef) and node.name == "read_page_diagnostics"
    )
    calls = [
        node for node in ast.walk(function)
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
        and node.func.attr == "goto"
    ]
    # Source order matters: establish the public Streamlit host session before
    # requesting the query-gated runtime probe, using the same anonymous page.
    call_lines = sorted(node.lineno for node in calls)
    assert len(call_lines) == 2
    assert call_lines[0] < call_lines[1]
    assert 'page.goto(APP_URL, wait_until="domcontentloaded", timeout=45_000)' in SOURCE
    assert 'page.goto(PROBE_URL, wait_until="domcontentloaded", timeout=45_000)' in SOURCE
    assert "runtime_probe_query_preserved_after_redirect" in SOURCE
    assert "searchParams.get('runtime_probe') === '1'" in SOURCE


def test_runtime_page_diagnostic_contains_only_allowlisted_status_and_boolean_fields():
    tree = ast.parse(SOURCE)
    function = next(
        node for node in tree.body
        if isinstance(node, ast.FunctionDef) and node.name == "read_page_diagnostics"
    )
    returned_diagnostic = next(
        node for node in ast.walk(function)
        if isinstance(node, ast.Dict)
        and any(
            isinstance(key, ast.Constant)
            and key.value == "streamlit_root_preflight_status"
            for key in node.keys
        )
    )
    keys = [key.value for key in returned_diagnostic.keys if isinstance(key, ast.Constant)]
    expected = {
        "streamlit_root_preflight_status",
        "streamlit_root_preflight_path",
        "main_document_status",
        "probe_final_path",
        "runtime_probe_query_preserved_after_redirect",
        "page_title",
        "page_root_present",
        "streamlit_app_present",
        "runtime_probe_marker_present",
        "page_text_sha256",
        "page_state",
        "stylesheet_responses",
        "failed_stylesheets",
        "page_error_count",
        "console_error_count",
    }
    assert set(keys) == expected
    assert not any("cookie" in key.lower() or "secret" in key.lower() for key in keys)
    assert "body_text" not in keys
    assert "raw_page_text" not in keys


def test_report_does_not_export_raw_page_text_or_browser_state():
    assert '"page_text_sha256"' in SOURCE
    assert '"last_page_diagnostic"' in SOURCE
    assert "browser storage" in SOURCE.lower()
    assert "cookies" in SOURCE.lower()
    assert "response bodies" in SOURCE.lower()
    assert "page.locator(\"body\").inner_text" in SOURCE
    assert "body_text" not in SOURCE[SOURCE.index("def main()"):]
