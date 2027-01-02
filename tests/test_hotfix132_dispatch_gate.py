import main
from providers import SEATS


def test_diagnostic_bridge_token_does_not_reject_dispatch_boundary():
    # The user's diagnostic request may name BRIDGE_RESULT; that text must not
    # be mistaken for a provider-layer leak.
    main._assert_provider_boundary(
        "Test BRIDGE_RESULT and bridge controls here",
        "Reply to the diagnostic request without bridge values.",
        [("BRIDGE_RESULT", "DS7k4mQ9zP2xT8")],
    )


def test_dispatch_gate_accepts_configured_explicit_free_model():
    seat = next(s for s in SEATS if s.key == "gemini")
    ok, reason = main._dispatch_gate(
        seat,
        "abc123",
        1,
        "secret",
        ("gemini-3.1-flash-lite",),
        approved_model_candidates=("gemini-3.1-flash-lite",),
    )
    assert ok is True
    assert reason == "READY_FREE_MODEL"


def test_dispatch_gate_rejects_only_invalid_configuration():
    seat = next(s for s in SEATS if s.key == "gemini")
    ok, reason = main._dispatch_gate(seat, "abc123", 1, "", ("gemini-3.1-flash-lite",))
    assert ok is False
    assert reason == "CREDENTIAL_MISSING"



def test_dispatch_gate_rejects_unapproved_or_mixed_model_candidates():
    seat = next(s for s in SEATS if s.key == "gemini")
    approved = ("gemini-3.8-flash", "gemini-3.6-flash")

    ok, reason = main._dispatch_gate(
        seat,
        "abc123",
        1,
        "secret",
        ("gemini-3.5-flash",),
        approved_model_candidates=approved,
    )
    assert ok is False
    assert reason == "FREE_MODEL_NOT_APPROVED"

    ok, reason = main._dispatch_gate(
        seat,
        "abc123",
        1,
        "secret",
        ("gemini-3.1-flash-lite", "gemini-injected-paid-model"),
        approved_model_candidates=approved,
    )
    assert ok is False
    assert reason == "FREE_MODEL_NOT_APPROVED"


def test_production_user_submission_enables_zero_cost_model_revalidation():
    from pathlib import Path

    source = Path(main.__file__).read_text(encoding="utf-8")
    assert "enforce_zero_cost_model_policy=True" in source
    assert "approved_model_candidates=approved_candidates" in source


def _run_round_with_live_allowlist(monkeypatch, approved_candidates, requested_candidates, request_id):
    seat = next(s for s in SEATS if s.key == "gemini")
    monkeypatch.setattr(main, "get_seats", lambda: [seat])
    monkeypatch.setattr(
        main,
        "get_model_candidates_for_dispatch",
        lambda current_seat: approved_candidates,
    )
    provider_calls = []
    monkeypatch.setattr(
        main,
        "call_seat",
        lambda *args, **kwargs: provider_calls.append((args, kwargs)),
    )

    results = main._run_round(
        "local policy regression test",
        {"messages": []},
        1,
        {seat.key: "test-only-credential"},
        [],
        {seat.key: requested_candidates},
        "test-message",
        None,
        request_id,
        selected_seat_keys=(seat.key,),
        enforce_zero_cost_model_policy=True,
    )
    return results, provider_calls


def test_live_dispatch_blocks_when_fresh_zero_cost_allowlist_is_empty(monkeypatch):
    results, provider_calls = _run_round_with_live_allowlist(
        monkeypatch,
        approved_candidates=(),
        requested_candidates=("gemini-test-model",),
        request_id="live-allowlist-empty",
    )

    assert provider_calls == []
    assert len(results) == 1
    assert results[0]["dispatch_reason"] == "FREE_MODEL_LIST_EMPTY"
    assert results[0]["dispatch_decision"] == "DISPATCH_REJECTED"
    assert results[0]["execution_started"] is False
    assert results[0]["attempted_models"] == []


def test_live_dispatch_blocks_candidates_outside_fresh_zero_cost_allowlist(monkeypatch):
    results, provider_calls = _run_round_with_live_allowlist(
        monkeypatch,
        approved_candidates=("gemini-3.8-flash",),
        requested_candidates=("gemini-3.5-flash",),
        request_id="live-allowlist-mismatch",
    )

    assert provider_calls == []
    assert len(results) == 1
    assert results[0]["dispatch_reason"] == "FREE_MODEL_NOT_APPROVED"
    assert results[0]["dispatch_decision"] == "DISPATCH_REJECTED"
    assert results[0]["execution_started"] is False
    assert results[0]["attempted_models"] == []


def test_dispatch_gate_rejects_legacy_gemini_models_with_billable_redirects():
    seat = next(s for s in SEATS if s.key == "gemini")
    approved = ("gemini-3.8-flash",)
    legacy_candidates = ("gemini-4-argon", "gemini-paid-model")

    ok, reason = main._dispatch_gate(
        seat,
        "legacy-redirect-request",
        1,
        "test-only-credential",
        legacy_candidates,
        approved_model_candidates=approved,
    )

    assert ok is False
    assert reason == "FREE_MODEL_NOT_APPROVED"


def test_dispatch_gate_accepts_owner_authorized_deepseek_participant_model():
    seat = next(s for s in SEATS if s.key == "deepseek")
    ok, reason = main._dispatch_gate(
        seat,
        "deepseek-owner-authorized-request",
        1,
        "existing-owner-configured-key",
        ("deepseek-flash", "deepseek-v4-pro"),
        approved_model_candidates=("deepseek-flash", "deepseek-v4-pro"),
    )

    assert ok is True
    assert reason == "READY_OWNER_AUTHORIZED_API_MODEL"


def test_dispatch_gate_keeps_deepseek_model_allowlist_explicit():
    seat = next(s for s in SEATS if s.key == "deepseek")
    ok, reason = main._dispatch_gate(
        seat,
        "deepseek-unapproved-model-request",
        1,
        "existing-owner-configured-key",
        ("deepseek-flash", "unapproved-billable-model"),
        approved_model_candidates=("deepseek-flash", "deepseek-v4-pro"),
    )

    assert ok is False
    assert reason == "MODEL_NOT_APPROVED"
