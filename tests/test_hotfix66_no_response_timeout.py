from pathlib import Path
import main
import providers


def test_provider_and_seat_budgets_are_finite_by_default():
    assert providers.CASCADE_MODEL_TIMEOUT_SECONDS == 25.0
    assert providers.PROVIDER_SEAT_BUDGET_SECONDS == 300.0
    assert providers.REQUEST_TIMEOUT == 25.0


def test_main_does_not_render_timeout_as_terminal_no_response_label():
    source = Path(__file__).resolve().parents[1].joinpath("main.py").read_text(encoding="utf-8")
    assert "NO_RESPONSE_AFTER_CASCADE" in source
    assert 'if display_class == "TIMEOUT":' in source


def test_whole_request_deadline_is_bounded_by_default(monkeypatch):
    monkeypatch.setattr(main, "get_secret", lambda _names: None)
    assert main._configured_execution_timeout_seconds() == 300.0
