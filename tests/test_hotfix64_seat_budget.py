from unittest.mock import patch

import providers


def test_cascade_has_a_finite_seat_budget_that_allows_next_attempt():
    seat = next(s for s in providers.get_seats() if s.key == "gemini")
    calls = []

    def fake_call_official(*args, **kwargs):
        calls.append(args[4])
        if len(calls) == 1:
            raise providers.ProviderError("provider error", error_class="timeout")
        return {"text": "OK", "provider_reported_model": args[2]}

    # Simulate 50 seconds elapsing during the first attempt. The second attempt
    # must receive only the 39 seconds remaining in the finite 90-second seat budget.
    monotonic_values = iter((100.0, 101.0, 102.0, 150.0, 151.0))
    with patch("providers.time.monotonic", side_effect=lambda: next(monotonic_values)):
        with patch("providers.call_official", side_effect=fake_call_official):
            result = providers.call_seat(
                seat, "hello", "", 1, False, "key", [], ("m1", "m2")
            )

    assert result["status"] == "SUCCESS"
    assert len(calls) == 2
    assert calls[0] == 25.0
    assert calls[1] == 39.0


def test_deepseek_and_gemini_use_finite_time_contract():
    slots = {s.key: s.room_slot for s in providers.get_seats()}
    assert slots["gemini"] == 2
    assert slots["deepseek"] == 7
    assert providers.PROVIDER_SEAT_BUDGET_SECONDS == 300.0
    assert providers.CASCADE_MODEL_TIMEOUT_SECONDS == 25.0
