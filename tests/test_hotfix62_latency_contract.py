from unittest.mock import patch

import providers


def test_builtin_cascade_attempts_use_finite_transport_timeouts():
    seats = [s for s in providers.get_seats() if s.key != "deepseek"]
    seen = []

    def fake_call(*args, **kwargs):
        seen.append((seat.key, args[4]))
        return "OK"

    with patch("providers.call_official", side_effect=fake_call):
        for seat in seats:
            result = providers.call_seat(
                seat, "hello", "", 1, False, "key", [], ("model-1",)
            )
            assert result["status"] == "SUCCESS", (seat.key, result)

    assert seen
    assert all(value == (180.0 if key == "cloudflare_workers_ai" else 50.0) for key, value in seen)


def test_hidden_http_retries_remain_disabled():
    assert providers.GEMINI_RETRIES == 0
    assert providers.RETRIES == 1  # compatibility constant; adapters pass retries=0
    assert providers.CASCADE_MODEL_TIMEOUT_SECONDS == 50.0
    assert providers.REQUEST_TIMEOUT == 50.0
    assert providers.PROVIDER_SEAT_BUDGET_SECONDS == 600.0
