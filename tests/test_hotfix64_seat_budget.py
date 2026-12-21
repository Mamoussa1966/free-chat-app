from unittest.mock import patch

import providers


def test_cascade_has_a_finite_seat_budget_that_allows_next_attempt(monkeypatch):
    seat = next(s for s in providers.get_seats() if s.key == "gemini")
    calls = []
    clock = {"now": 100.0}

    def fake_call_official(*args, **kwargs):
        calls.append(args[4])
        if len(calls) == 1:
            # This test pins a 25-second attempt to isolate the remaining-seat calculation.
            clock["now"] = 125.0
            raise providers.ProviderError("provider error", error_class="timeout")
        return {"text": "OK", "provider_reported_model": args[2]}

    monkeypatch.setattr(providers.time, "monotonic", lambda: clock["now"])
    monkeypatch.setattr(providers, "_configured_provider_timeout_seconds", lambda: 25.0)
    monkeypatch.setattr(providers, "PROVIDER_SEAT_BUDGET_SECONDS", 40.0)
    monkeypatch.setattr(providers, "call_official", fake_call_official)
    result = providers.call_seat(
        seat, "hello", "", 1, False, "key", [], ("m1", "m2")
    )

    assert result["status"] == "SUCCESS"
    assert len(calls) == 2
    assert calls[0] == 25.0
    assert calls[1] == 15.0

def test_deepseek_and_gemini_use_finite_time_contract():
    slots = {s.key: s.room_slot for s in providers.get_seats()}
    assert slots["gemini"] == 2
    assert slots["deepseek"] == 7
    assert providers.PROVIDER_SEAT_BUDGET_SECONDS == 600.0
    assert providers.CASCADE_MODEL_TIMEOUT_SECONDS == 50.0
