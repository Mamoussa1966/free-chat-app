from pathlib import Path
import main
import providers


def test_hotfix70_uses_finite_provider_and_seat_timeouts():
    assert providers.REQUEST_TIMEOUT == 50.0
    assert providers.CASCADE_MODEL_TIMEOUT_SECONDS == 50.0
    assert providers.PROVIDER_SEAT_BUDGET_SECONDS == 600.0
    assert providers.GEMINI_REQUEST_TIMEOUT_SECONDS == 50.0


def test_hotfix70_council_uses_a_bounded_global_execution_deadline(monkeypatch):
    source = Path(__file__).resolve().parents[1].joinpath("main.py").read_text(encoding="utf-8")
    assert "MAX_EXECUTION_SECONDS = DEFAULT_COUNCIL_EXECUTION_TIMEOUT_SECONDS" in source
    assert "deadline = time.monotonic() + configured_execution_timeout" in source
    monkeypatch.setattr(main, "get_secret", lambda _names: None)
    assert main._configured_execution_timeout_seconds() == 600.0


def test_global_execution_timeout_override_is_bounded(monkeypatch):
    monkeypatch.setattr(main, "get_secret", lambda names: "60" if tuple(names) == ("COUNCIL_EXECUTION_TIMEOUT_SECONDS",) else None)
    assert main._configured_execution_timeout_seconds() == 120.0


def test_invalid_global_execution_timeout_falls_back_to_finite_default(monkeypatch):
    monkeypatch.setattr(main, "get_secret", lambda names: "not-a-number" if tuple(names) == ("COUNCIL_EXECUTION_TIMEOUT_SECONDS",) else None)
    assert main._configured_execution_timeout_seconds() == 300.0
