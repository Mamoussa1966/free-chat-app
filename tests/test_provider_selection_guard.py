"""Regression tests for explicit per-message provider selection and fail-closed dispatch."""

import main


def _round_inputs(seats):
    credentials = {seat.key: "test-only-credential" for seat in seats}
    candidates = {seat.key: ("test-model",) for seat in seats}
    chat = {
        "messages": [],
        "request_records": [],
        "conversation_record": {"messages": [], "requests": [], "rounds": []},
    }
    return chat, credentials, candidates


def test_shared_context_preflight_requires_two_distinct_selected_seats():
    allowed, reason = main._provider_selection_preflight(
        ("cloudflare_workers_ai",),
        require_two_models=True,
    )
    assert allowed is False
    assert "مقعدين مختلفين" in reason

    allowed, reason = main._provider_selection_preflight(
        ("cloudflare_workers_ai", "gemini"),
        require_two_models=True,
    )
    assert allowed is True
    assert reason == ""


def test_empty_provider_selection_suppresses_every_api_dispatch(monkeypatch):
    seats = main.get_seats()
    assert seats
    monkeypatch.setattr(main, "get_seats", lambda: seats)
    dispatched = []

    def forbidden_call(seat, *args, **kwargs):
        dispatched.append(seat.key)
        raise AssertionError("an unselected provider must never be called")

    monkeypatch.setattr(main, "call_seat", forbidden_call)
    chat, credentials, candidates = _round_inputs(seats)

    results = main._run_round(
        "store this message without calling a provider",
        chat,
        1,
        credentials,
        [],
        candidates,
        "selection-test-message",
        None,
        "selection-test-request",
        selected_seat_keys=(),
    )

    assert dispatched == []
    assert len(results) == len(seats)
    assert {row["status"] for row in results} == {"NOT_SELECTED"}
    assert all(row["dispatch_decision"] == "DISPATCH_SUPPRESSED" for row in results)
    assert all(row["dispatch_reason"] == "OPERATOR_DID_NOT_SELECT_PROVIDER" for row in results)
    assert all(row["runtime_execution_events"] == [] for row in results)


def test_only_selected_seat_reaches_the_dispatch_gate(monkeypatch):
    seats = main.get_seats()
    assert len(seats) >= 2
    monkeypatch.setattr(main, "get_seats", lambda: seats)
    selected = seats[0].key
    gate_calls = []

    def observe_gate(seat, request_id, round_no, credential, model_candidates):
        gate_calls.append(seat.key)
        return False, "FREE_MODEL_LIST_EMPTY"

    monkeypatch.setattr(main, "_dispatch_gate", observe_gate)
    monkeypatch.setattr(
        main,
        "call_seat",
        lambda *args, **kwargs: (_ for _ in ()).throw(
            AssertionError("dispatch gate rejection must stop provider execution")
        ),
    )
    chat, credentials, candidates = _round_inputs(seats)

    results = main._run_round(
        "select one provider only",
        chat,
        1,
        credentials,
        [],
        candidates,
        "selection-one-message",
        None,
        "selection-one-request",
        selected_seat_keys=(selected,),
    )
    by_seat = {row["seat"]: row for row in results}

    assert gate_calls == [selected]
    assert by_seat[selected]["status"] == "NOT_CONFIGURED"
    assert all(
        row["status"] == "NOT_SELECTED"
        for key, row in by_seat.items()
        if key != selected
    )


def test_empty_selection_is_blocked_before_lifecycle_unless_user_only_is_explicit():
    allowed, reason = main._provider_selection_preflight(())
    assert allowed is False
    assert "حفظ الرسالة فقط" in reason
    assert "لم ننشئ Message أو Request أو Round" in reason

    allowed, reason = main._provider_selection_preflight((), allow_user_only=True)
    assert allowed is True
    assert reason == ""


def test_gemini_single_model_selection_narrows_only_the_current_message():
    configured = {
        "gemini": (
            "gemini-3.6-flash",
            "gemini-3.5-flash-lite",
            "gemini-3.1-flash-lite",
        ),
        "other": ("other-approved-model",),
    }

    narrowed = main._apply_gemini_single_model_selection(
        configured,
        "gemini-3.1-flash-lite",
    )

    assert narrowed["gemini"] == ("gemini-3.1-flash-lite",)
    assert narrowed["other"] == ("other-approved-model",)
    assert configured["gemini"] == (
        "gemini-3.6-flash",
        "gemini-3.5-flash-lite",
        "gemini-3.1-flash-lite",
    )


def test_gemini_single_model_selection_cannot_add_an_unconfigured_model():
    configured = {
        "gemini": ("gemini-3.1-flash-lite",),
        "other": ("other-approved-model",),
    }

    narrowed = main._apply_gemini_single_model_selection(
        configured,
        "gemini-paid-model-not-in-the-approved-candidates",
    )

    assert narrowed["gemini"] == ()
    assert narrowed["other"] == ("other-approved-model",)
    assert configured["gemini"] == ("gemini-3.1-flash-lite",)


def test_gemini_single_model_selection_defaults_to_the_existing_full_cascade():
    configured = {
        "gemini": ("gemini-3.6-flash", "gemini-3.1-flash-lite"),
        "other": ("other-approved-model",),
    }

    narrowed = main._apply_gemini_single_model_selection(configured)

    assert narrowed == configured
    assert narrowed is not configured
