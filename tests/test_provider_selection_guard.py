"""Regression tests for explicit per-message provider selection and fail-closed dispatch."""

from pathlib import Path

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



def test_ui_requires_explicit_participant_selection_and_chairman_opt_in():
    source = Path(main.__file__).read_text(encoding="utf-8")

    participant_start = source.index("selected_provider_keys = tuple(st.multiselect(")
    participant_end = source.index("\n                ))", participant_start)
    participant_widget = source[participant_start:participant_end]

    assert "default=()" in participant_widget
    assert 'key=f"council_selected_providers_v3_{selection_nonce}"' in participant_widget
    assert "default_participant_keys" not in source

    chairman_start = source.index("enable_council_chairman = bool(st.checkbox(")
    # Chairman's checkbox is nested in the label/help column row.
    # End at the following row-level renderer, not at a nesting-dependent indent.
    chairman_end = source.index('\n            _render_council_timed_help_message(', chairman_start)
    chairman_widget = source[chairman_start:chairman_end]

    assert "value=False" in chairman_widget
    assert 'key=f"council_chairman_enabled_v4_{selection_nonce}"' in chairman_widget
    assert 'key=f"council_chairman_provider_v4_{selection_nonce}_{options_key}"' in source


def test_request_participant_projection_excludes_every_unselected_seat():
    seats = [
        type("Seat", (), {
            "key": "cloudflare_workers_ai",
            "name": "Cloudflare Workers AI",
            "label": "🔑 Cloudflare Workers AI",
        })(),
        type("Seat", (), {
            "key": "groq_cloud",
            "name": "Groq Cloud",
            "label": "🔑 Groq Cloud",
        })(),
    ]

    record = {
        "request_id": "request-explicit-selection",
        "selected_seat_keys": ["cloudflare_workers_ai"],
        "results": [
            {
                "request_id": "request-explicit-selection",
                "seat": "cloudflare_workers_ai",
                "status": "SUCCESS",
            },
            {
                "request_id": "request-explicit-selection",
                "seat": "groq_cloud",
                "status": "NOT_SELECTED",
                "dispatch_reason": "OPERATOR_DID_NOT_SELECT_PROVIDER",
            },
        ],
    }

    projected = main._request_room_participant_keys(
        {"messages": []},
        record,
        seats,
    )

    assert projected == ("cloudflare_workers_ai",)
    assert "groq_cloud" not in projected


def test_not_selected_result_never_renders_as_a_participant_failure_card(monkeypatch):
    def unexpected_card(*args, **kwargs):
        raise AssertionError("NOT_SELECTED must not render as a participant card")

    monkeypatch.setattr(main.st, "expander", unexpected_card)

    main._render_result_line({
        "seat": "groq_cloud",
        "name": "Groq Cloud",
        "label": "Groq Cloud",
        "status": "NOT_SELECTED",
        "classification": "NOT_SELECTED",
        "dispatch_reason": "OPERATOR_DID_NOT_SELECT_PROVIDER",
        "attempt_telemetry": [],
        "attempt_summaries": [],
    })


def test_not_selected_result_never_renders_live_attempt_telemetry(monkeypatch):
    def unexpected_caption(*args, **kwargs):
        raise AssertionError("NOT_SELECTED must not render provider-attempt telemetry")

    monkeypatch.setattr(main.st, "caption", unexpected_caption)

    main._render_live_cascade_telemetry({
        "seat": "groq_cloud",
        "name": "Groq Cloud",
        "status": "NOT_SELECTED",
        "attempt_telemetry": [{
            "attempt": 1,
            "model": "must-not-be-visible",
            "classification": "NOT_SELECTED",
        }],
    })



def test_public_result_preserves_not_selected_instead_of_converting_to_failure():
    projected = main._public_result({
        "seat": "groq_cloud",
        "name": "Groq Cloud",
        "label": "Groq Cloud",
        "status": "NOT_SELECTED",
        "classification": "NOT_SELECTED",
        "dispatch_reason": "OPERATOR_DID_NOT_SELECT_PROVIDER",
        "attempted_models": [],
        "attempt_telemetry": [],
        "attempt_summaries": [],
    })

    assert projected["status"] == "NOT_SELECTED"
    assert projected["classification"] == "NOT_SELECTED"
    assert projected["attempted_models"] == []
