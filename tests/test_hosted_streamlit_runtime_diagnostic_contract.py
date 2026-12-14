from pathlib import Path
import ast


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / ".github" / "scripts" / "verify_hosted_streamlit_runtime_sha.py"
SOURCE = SCRIPT.read_text(encoding="utf-8")


def test_runtime_probe_url_diagnostic_records_only_allowlisted_location_fields():
    tree = ast.parse(SOURCE)
    function = next(
        node for node in tree.body
        if isinstance(node, ast.FunctionDef) and node.name == "safe_page_url"
    )
    returned_dict = next(node for node in ast.walk(function) if isinstance(node, ast.Dict))
    keys = [key.value for key in returned_dict.keys if isinstance(key, ast.Constant)]
    assert keys == ["host", "path", "runtime_probe_parameter_present"]
    assert "parsed.query" not in ast.unparse(returned_dict)


def test_redirect_diagnostic_tracks_only_safe_url_metadata_and_status():
    assert "def _record_navigation_response" in SOURCE
    assert '"navigation_chain": []' in SOURCE
    assert '"final_page_url": {}' in SOURCE
    assert '"runtime_probe_flag_survived_to_final_url"' in SOURCE
    assert "response.headers.get(\"location\")" in SOURCE
    assert 'query.get("runtime_probe") == ["1"]' in SOURCE
    assert "urlsplit(response.url).query" not in SOURCE


def test_runtime_diagnostic_never_exports_raw_query_values_or_page_text():
    assert '"runtime_probe_parameter_present": query.get("runtime_probe") == ["1"]' in SOURCE
    assert '"page_text_sha256"' in SOURCE
    assert "never save raw body text" in SOURCE.lower()
    assert "cookies" in SOURCE.lower()
