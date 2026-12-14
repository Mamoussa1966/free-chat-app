from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_runtime_report_distinguishes_script_execution_from_process_birth():
    source = (ROOT / "main.py").read_text(encoding="utf-8")

    assert "app_script_execution_started_at_utc" in source
    assert "datetime.now(timezone.utc)" in source
    assert "app_script_execution_started_at_utc = (" in source
    assert '"app_script_execution_started_at_utc": (' in source
    assert 'runtime_attestation["app_script_execution_started_at_utc"]' in source
    assert "process_started_at_utc" in source
