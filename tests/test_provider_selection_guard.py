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

def test_gemini_failure_never_falls_through_to_unselected_provider(monkeypatch):
    seats = main.get_seats()
    gemini = next(seat for seat in seats if seat.key == "gemini")
    monkeypatch.setattr(main, "get_seats", lambda: seats)
    monkeypatch.setattr(
        main,
        "get_model_candidates_for_dispatch",
        lambda seat: ("gemini-3.1-flash-lite",) if seat.key == "gemini" else (),
    )
    monkeypatch.setattr(main, "_dispatch_gate", lambda *args, **kwargs: (True, ""))
    dispatches = []

    def fail_gemini(seat, *args, **kwargs):
        dispatches.append(seat.key)
        candidate = "gemini-3.1-flash-lite"
        return {
            "seat": seat.key,
            "name": seat.name,
            "label": seat.label,
            "status": "FAILED",
            "classification": "EXECUTION_IDENTITY_MISMATCH",
            "mode": "official_api",
            "model": candidate,
            "executed_model": candidate,
            "provider_reported_model": "",
            "content": "",
            "attempted_models": [candidate],
            "attempt_diagnostics": [{
                "execution_started": True,
                "model": candidate,
                "classification": "EXECUTION_IDENTITY_MISMATCH",
                "final_result": "FAILED",
                "cascade_action": "CASCADE_STOP",
            }],
            "attempt_summaries": [],
            "attempt_telemetry": [],
            "runtime_execution_events": [{"execution_started": True}],
            "official_authenticated": True,
            "execution_started": True,
            "request_id": str(args[8]),
            "round": 1,
        }

    monkeypatch.setattr(main, "call_seat", fail_gemini)
    chat, credentials, candidates = _round_inputs(seats)
    candidates["gemini"] = ("gemini-3.1-flash-lite",)

    results = main._run_round(
        "a harmless public test prompt",
        chat,
        1,
        credentials,
        [],
        candidates,
        "gemini-only-message",
        None,
        "gemini-only-request",
        selected_seat_keys=("gemini",),
        enforce_zero_cost_model_policy=True,
    )

    by_seat = {row["seat"]: row for row in results}
    assert dispatches == ["gemini"]
    assert by_seat["gemini"]["status"] == "FAILED"
    assert by_seat["gemini"]["attempted_models"] == ["gemini-3.1-flash-lite"]
    assert all(
        row["status"] == "NOT_SELECTED"
        and row["dispatch_decision"] == "DISPATCH_SUPPRESSED"
        for key, row in by_seat.items()
        if key != "gemini"
    )
