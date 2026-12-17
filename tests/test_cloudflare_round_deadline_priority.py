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


def test_zero_cost_providers_do_not_inherit_council_deadline():
    deadline = 12345.0

    # Cloudflare runs first in normal rounds. Gemini must retain enough budget
    # to complete its own Free cascade even when Cloudflare uses the shared
    # request budget; both adapters still enforce explicit per-attempt timeouts.
    assert main._provider_execution_deadline(
        _seat("cloudflare_workers_ai"), deadline
    ) is None
    assert main._provider_execution_deadline(_seat("gemini"), deadline) is None
    # Groq runs after Gemini; it must not inherit a request deadline that a
    # slow Gemini Free cascade may already have consumed.
    assert main._provider_execution_deadline(_seat("groq_cloud"), deadline) is None
    assert main._provider_execution_deadline(_seat("deepseek"), deadline) == deadline
    assert main._provider_execution_deadline(_seat("chatgpt"), deadline) == deadline
    assert main._provider_execution_deadline(_seat("cloudflare_workers_ai"), None) is None
    assert main._provider_execution_deadline(_seat("gemini"), None) is None
    assert main._provider_execution_deadline(_seat("groq_cloud"), None) is None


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
