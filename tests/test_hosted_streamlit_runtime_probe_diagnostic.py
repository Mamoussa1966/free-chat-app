from __future__ import annotations

import importlib.util
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / ".github" / "scripts" / "diagnose_hosted_streamlit_runtime_once.py"
SPEC = importlib.util.spec_from_file_location("hosted_runtime_probe_diagnostic", SCRIPT)
assert SPEC is not None and SPEC.loader is not None
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


def test_safe_location_reports_probe_flag_without_exposing_query_values():
    result = MODULE.safe_location(
        "https://app.example.test/?runtime_probe=1&access_token=DO_NOT_EXPORT"
    )
    assert result == {
        "host": "app.example.test",
        "path": "/",
        "runtime_probe_parameter_present": True,
    }
    assert "DO_NOT_EXPORT" not in repr(result)


def test_body_summary_exposes_only_boolean_markers_and_length():
    result = MODULE.summarize_body(
        "Sign in to AI Council. private-session-token=DO_NOT_EXPORT"
    )
    assert result["login_text_visible"] is True
    assert result["probe_schema_visible"] is False
    assert result["body_text_length"] > 0
    assert "private-session-token" not in repr(result)
    assert "DO_NOT_EXPORT" not in repr(result)


def test_public_payload_is_strictly_allowlisted():
    payload = {
        "schema": MODULE.PROBE_SCHEMA,
        "observed_git_commit_sha": "a" * 40,
        "source_bundle_sha256": "b" * 64,
        "source_bundle_complete": True,
        "result": "PASS",
        "secret": "DO_NOT_EXPORT",
        "process_id": 123,
    }
    result = MODULE.extract_public_payload([__import__("json").dumps(payload)])
    assert result is not None
    assert "secret" not in result
    assert "process_id" not in result
    assert "DO_NOT_EXPORT" not in repr(result)
