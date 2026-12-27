from pathlib import Path
import main


def test_hotfix123_version_and_card_uses_runtime_request_id():
    assert Path("VERSION.txt").read_text(encoding="utf-8").strip() == "V22.1-HOTFIX123.2-SINGLE-REQUEST-DETERMINISM-LIVE-CASCADE"
    source = Path("main.py").read_text(encoding="utf-8")
    assert 'prefix = f"Request ID = `{request_id}` · " if request_id else ""' in source
    assert 'prefix = f"Request {request_no} · "' not in source


def test_hotfix123_authoritative_metrics_from_request_audit_not_prose():
    results = [
        {
            "name": "DeepSeek", "seat": "deepseek", "round": 1, "status": "SUCCESS",
            "request_id": "REQ-1",
            "attempt_diagnostics": [{"attempt": 1, "request_id": "REQ-1", "model": "deepseek-flash"}],
            "bridge_transaction_audit": {"BRIDGE_ID": "BR-1"},
        },
        {
            "name": "Gemini", "seat": "gemini", "round": 1, "status": "SUCCESS",
            "request_id": "REQ-1",
            "attempt_diagnostics": [
                {"attempt": 1, "request_id": "REQ-1", "model": "gemini-a"},
                {"attempt": 2, "request_id": "REQ-1", "model": "gemini-b"},
            ],
            "bridge_transaction_audit": {"BRIDGE_ID": "BR-1"},
        },
    ]
    events = [
        {"request_id": "REQ-1", "round_id": 1, "event_type": "PROVIDER_RESULT", "provider": "DeepSeek"},
        {"request_id": "REQ-1", "round_id": 1, "event_type": "PROVIDER_RESULT", "provider": "Gemini"},
    ]
    metrics = main._authoritative_request_metrics("REQ-1", results, events)
    assert metrics["unique_request_ids"] == 1
    assert metrics["unique_bridge_ids"] == 1
    assert metrics["total_cascade_attempts"] == 3
    assert metrics["deepseek_round1_executions"] == 1
    assert metrics["rounds"] == [1]



def test_request_fingerprint_dedupes_against_canonical_records_after_projection_drift():
    fingerprint = "sha256:logical-message-fingerprint"
    canonical_only = {
        "request_ids": [],
        "request_records": [],
        "conversation_record": {
            "requests": [
                {"request_id": "accepted-request", "fingerprint": fingerprint, "state": "RUNNING"},
            ],
        },
    }
    compatibility_only = {
        "request_ids": [],
        "request_records": [
            {"request_id": "accepted-compat-request", "fingerprint": fingerprint, "state": "RUNNING"},
        ],
        "conversation_record": {"requests": []},
    }

    assert main._request_fingerprint_seen(canonical_only, fingerprint) is True
    assert main._request_fingerprint_seen(compatibility_only, fingerprint) is True
    assert main._request_fingerprint_seen(
        {"request_ids": [fingerprint], "request_records": []},
        fingerprint,
    ) is True
    assert main._request_fingerprint_seen(canonical_only, "sha256:different-message") is False


def test_request_fingerprint_gate_uses_canonical_record_fallback():
    source = Path("main.py").read_text(encoding="utf-8")
    run_app = source[source.index("def run_app() -> None:"):]
    fingerprint_gate = run_app.index("if _request_fingerprint_seen(chat, fingerprint):")
    request_allocation = run_app.index("request_id = uuid.uuid4().hex", fingerprint_gate)
    assert fingerprint_gate < request_allocation


def test_orchestrator_cleanup_covers_streamlit_rerun_control_exceptions():
    source = Path("main.py").read_text(encoding="utf-8")
    start = source.index("def _run_council(")
    end = source.index("\ndef _run_hotfix141_abc_harness(", start)
    orchestrator = source[start:end]
    cleanup = orchestrator.index("except BaseException as exc:")
    failure_handler = orchestrator[cleanup:]
    assert 'failed_record["state"] = "FAILED"' in failure_handler
    assert "_ACTIVE_ORCHESTRATOR_REQUESTS.discard(request_id)" in failure_handler
    assert 'failed_record["interruption_exception_class"] = type(exc).__name__[:80]' in failure_handler
    assert 'failed_record["interruption_last_confirmed_phase"]' in failure_handler
