from types import SimpleNamespace

import main


def _seat(key: str):
    return SimpleNamespace(key=key)


def test_normal_round_always_reserves_cloudflare_before_gemini():
    seats = tuple(
        _seat(key)
        for key in (
            "chatgpt",
            "gemini",
            "claude",
            "grok",
            "kimi",
            "deepseek",
            "cloudflare_workers_ai",
        )
    )

    ordered = main._round_provider_execution_order(seats, strict_live_bridge=False)

    assert [seat.key for seat in ordered] == [
        "deepseek",
        "cloudflare_workers_ai",
        "gemini",
        "chatgpt",
        "claude",
        "grok",
        "kimi",
    ]


def test_normal_round_without_cloudflare_keeps_remaining_seat_order():
    seats = tuple(
        _seat(key)
        for key in ("chatgpt", "gemini", "claude", "grok", "kimi", "deepseek")
    )

    ordered = main._round_provider_execution_order(seats, strict_live_bridge=False)

    assert [seat.key for seat in ordered] == [
        "deepseek",
        "gemini",
        "chatgpt",
        "claude",
        "grok",
        "kimi",
    ]


def test_strict_live_bridge_still_dispatches_only_deepseek_then_gemini():
    seats = tuple(
        _seat(key)
        for key in ("chatgpt", "gemini", "claude", "deepseek", "cloudflare_workers_ai")
    )

    ordered = main._round_provider_execution_order(seats, strict_live_bridge=True)

    assert [seat.key for seat in ordered] == ["deepseek", "gemini"]


def test_all_selected_free_seats_receive_bounded_request_deadlines(monkeypatch):
    now = {"value": 100.0}
    monkeypatch.setattr(main.time, "monotonic", lambda: now["value"])
    deadline = 700.0

    cloudflare = main._provider_execution_deadline(
        _seat("cloudflare_workers_ai"), deadline, remaining_selected_seats=2
    )
    assert cloudflare == 400.0

    # The unused portion is reallocated after the first participant finishes.
    now["value"] = 160.0
    groq = main._provider_execution_deadline(
        _seat("groq_cloud"), deadline, remaining_selected_seats=1
    )
    assert groq == deadline

    # One selected participant can use the whole remaining Request budget,
    # but never more than the existing finite per-seat budget.
    now["value"] = 100.0
    single = main._provider_execution_deadline(
        _seat("gemini"), deadline, remaining_selected_seats=1
    )
    assert single == deadline

    # Direct/legacy callers without a whole-Request deadline retain their
    # existing finite provider-seat budget inside call_seat().
    assert main._provider_execution_deadline(_seat("groq_cloud"), None) is None


def test_per_seat_budget_and_request_deadline_are_both_enforced(monkeypatch):
    now = {"value": 100.0}
    monkeypatch.setattr(main.time, "monotonic", lambda: now["value"])
    deadline = 1300.0

    # Even a single selected seat is capped by the existing finite seat budget.
    result = main._provider_execution_deadline(
        _seat("cloudflare_workers_ai"), deadline, remaining_selected_seats=1
    )
    assert result == now["value"] + main.PROVIDER_SEAT_BUDGET_SECONDS
    assert result <= deadline

    # A nearly exhausted Request never receives a fresh seat budget.
    now["value"] = 1250.0
    near_expiry = main._provider_execution_deadline(
        _seat("groq_cloud"), deadline, remaining_selected_seats=2
    )
    assert near_expiry == deadline


def test_public_no_response_classification_is_not_downgraded_to_unknown():
    result = main._public_result({
        "seat": "groq_cloud",
        "status": "NO_RESPONSE",
        "classification": "NO_RESPONSE",
        "model": "openai/gpt-oss-20b",
        "attempted_models": [],
        "attempt_telemetry": [],
        "model_candidates_configured": True,
    })

    assert result["classification"] == "NO_RESPONSE"
    assert result["status"] == "NOT_EXECUTED"
