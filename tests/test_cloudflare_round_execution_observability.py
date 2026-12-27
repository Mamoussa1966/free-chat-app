from types import SimpleNamespace

import main

class _UnexpectedRoundTelemetryRender(BaseException):
    """A Streamlit render inside provider execution is forbidden."""


def _forbid_round_telemetry(_result):
    raise _UnexpectedRoundTelemetryRender()




def _seats():
    return [
        SimpleNamespace(
            key="deepseek", name="DeepSeek", label="DeepSeek",
            room_slot=7, kind="deepseek_chat",
        ),
        SimpleNamespace(
            key="cloudflare_workers_ai",
            name="Cloudflare Workers AI",
            label="Cloudflare Workers AI",
            room_slot=8,
            kind="cloudflare_workers_ai",
        ),
        SimpleNamespace(
            key="gemini", name="Gemini", label="Gemini",
            room_slot=2, kind="gemini",
        ),
    ]


def _fake_success(seat, round_no, request_id, model):
    return {
        "seat": seat.key,
        "name": seat.name,
        "label": seat.label,
        "status": "SUCCESS",
        "mode": "official",
        "model": model,
        "executed_model": model,
        "provider_reported_model": model,
        "content": "TEST_PROVIDER_OK",
        "error": None,
        "latency": 0.01,
        "successful_attempt_latency": 0.01,
        "attempted_models": [model],
        "attempt_diagnostics": [],
        "attempt_summaries": [],
        "attempt_telemetry": [
            {
                "provider": seat.name,
                "attempt": 1,
                "model": model,
                "status_code": 200,
                "classification": "SUCCESS",
                "retryable": False,
                "execution_time": 0.01,
                "request_id": request_id,
                "attempt_id": f"{request_id}:r{round_no}:a1",
                "round": round_no,
                "final_result": "SUCCESS",
                "cascade_action": "SUCCESS",
                "cascade_reason": "",
            }
        ],
        "runtime_execution_events": [
            {
                "provider": seat.key,
                "attempt": 1,
                "model": model,
                "status": "SUCCESS",
                "execution_started": True,
                "execution_time": 0.01,
                "status_code": 200,
                "request_id": request_id,
                "round": round_no,
                "attempt_id": f"{request_id}:r{round_no}:a1",
            }
        ],
        "official_authenticated": True,
        "request_id": request_id,
        "round": round_no,
    }


def _run_test_round(
    monkeypatch, fake_call, on_seat_result=None, on_seat_stage=None, *, seats=None,
    deadline=None, selected_seat_keys=None, enforce_zero_cost_model_policy=False,
):
    seats = list(seats) if seats is not None else _seats()
    monkeypatch.setattr(main, "get_seats", lambda: seats)
    monkeypatch.setattr(main, "_render_live_cascade_telemetry", _forbid_round_telemetry)
    credentials = {seat.key: "TEST_CREDENTIAL" for seat in seats}
    candidates = {
        "deepseek": ("deepseek-test-model",),
        "cloudflare_workers_ai": ("@cf/zai-org/glm-4.7-flash",),
        "gemini": ("gemini-test-model",),
        "groq_cloud": ("openai/gpt-oss-120b",),
    }
    chat = {"messages": []}
    monkeypatch.setattr(main, "call_seat", fake_call)
    results = main._run_round(
        "normal Council round",
        chat,
        12,
        credentials,
        [],
        candidates,
        "message-test-12",
        deadline,
        "request-test-12",
        selected_seat_keys=selected_seat_keys,
        enforce_zero_cost_model_policy=enforce_zero_cost_model_policy,
        on_seat_result=on_seat_result,
        on_seat_stage=on_seat_stage,
    )
    return results


def test_normal_round_dispatches_cloudflare_before_gemini_and_binds_round_identity(monkeypatch):
    calls = []

    def fake_call(
        seat, user_prompt, shared_context, round_no, local_fallback,
        credential, attachments=None, model_candidates=None, deadline=None, request_id="",
    ):
        calls.append(seat.key)
        model = (model_candidates or ("test-model",))[0]
        return _fake_success(seat, round_no, request_id, model)

    results = _run_test_round(monkeypatch, fake_call)

    assert calls == ["deepseek", "cloudflare_workers_ai", "gemini"]
    cloudflare = next(row for row in results if row["seat"] == "cloudflare_workers_ai")
    assert cloudflare["status"] == "SUCCESS"
    assert cloudflare["executed_model"] == "@cf/zai-org/glm-4.7-flash"
    assert cloudflare["attempted_models"] == ["@cf/zai-org/glm-4.7-flash"]
    assert cloudflare["request_id"] == "request-test-12"
    assert cloudflare["round"] == 12
    assert cloudflare["runtime_execution_events"][0]["status_code"] == 200



def test_each_seat_result_is_published_before_the_next_provider_dispatch(monkeypatch):
    calls = []
    checkpoints = []

    def fake_call(
        seat, user_prompt, shared_context, round_no, local_fallback,
        credential, attachments=None, model_candidates=None, deadline=None, request_id="",
    ):
        calls.append(seat.key)
        model = (model_candidates or ("test-model",))[0]
        return _fake_success(seat, round_no, request_id, model)

    def on_seat_result(result):
        # A checkpoint for seat N must complete before seat N+1 is dispatched.
        assert len(calls) == len(checkpoints) + 1
        assert result["seat"] == calls[-1]
        assert result["request_id"] == "request-test-12"
        assert result["round"] == 12
        checkpoints.append(result["seat"])

    results = _run_test_round(monkeypatch, fake_call, on_seat_result=on_seat_result)

    assert calls == ["deepseek", "cloudflare_workers_ai", "gemini"]
    assert checkpoints == calls
    assert len(results) == 3




def test_provider_dispatch_stages_bracket_each_single_seat_call(monkeypatch):
    calls = []
    events = []

    def fake_call(
        seat, user_prompt, shared_context, round_no, local_fallback,
        credential, attachments=None, model_candidates=None, deadline=None, request_id="",
    ):
        calls.append(seat.key)
        model = (model_candidates or ("test-model",))[0]
        return _fake_success(seat, round_no, request_id, model)

    def on_stage(event):
        seat_key = event["seat"]
        stage = event["stage"]
        assert event["request_id"] == "request-test-12"
        assert event["round"] == 12
        if stage == "PROVIDER_CALL_STARTED":
            assert calls.count(seat_key) == 0
        elif stage == "PROVIDER_CALL_RETURNED":
            assert calls and calls[-1] == seat_key
        events.append((seat_key, stage))

    results = _run_test_round(monkeypatch, fake_call, on_seat_stage=on_stage)

    expected = [
        ("ROUND", "ROUND_EXECUTION_ENTERED"),
    ]
    for seat_key in ("deepseek", "cloudflare_workers_ai", "gemini"):
        expected.extend([
            (seat_key, "SEAT_CLAIMED"),
            (seat_key, "PROVIDER_CALL_STARTED"),
            (seat_key, "PROVIDER_CALL_RETURNED"),
        ])
    assert events == expected
    assert calls == ["deepseek", "cloudflare_workers_ai", "gemini"]
    assert len(results) == 3


def test_zero_cost_gate_is_rechecked_once_after_durable_seat_claim(monkeypatch):
    calls = []
    events = []
    eligibility_checks = []

    def fake_call(
        seat, user_prompt, shared_context, round_no, local_fallback,
        credential, attachments=None, model_candidates=None, deadline=None, request_id="",
    ):
        calls.append(seat.key)
        model = (model_candidates or ("test-model",))[0]
        return _fake_success(seat, round_no, request_id, model)

    def on_stage(event):
        events.append((event["seat"], event["stage"]))

    def approved_candidates(seat):
        # The final zero-cost validation happens only after the seat claim
        # checkpoint has been acknowledged by the observer.
        assert events[-1] == ("cloudflare_workers_ai", "SEAT_CLAIMED")
        eligibility_checks.append(seat.key)
        return ("@cf/zai-org/glm-4.7-flash",)

    monkeypatch.setattr(main, "get_model_candidates_for_dispatch", approved_candidates)
    results = _run_test_round(
        monkeypatch,
        fake_call,
        on_seat_stage=on_stage,
        selected_seat_keys=("cloudflare_workers_ai",),
        enforce_zero_cost_model_policy=True,
    )

    assert events == [
        ("ROUND", "ROUND_EXECUTION_ENTERED"),
        ("cloudflare_workers_ai", "SEAT_CLAIMED"),
        ("cloudflare_workers_ai", "PROVIDER_CALL_STARTED"),
        ("cloudflare_workers_ai", "PROVIDER_CALL_RETURNED"),
    ]
    assert eligibility_checks == ["cloudflare_workers_ai"]
    assert calls == ["cloudflare_workers_ai"]
    cloudflare = next(row for row in results if row["seat"] == "cloudflare_workers_ai")
    assert cloudflare["status"] == "SUCCESS"


def test_dispatch_rejected_seat_releases_its_request_deadline_share(monkeypatch):
    calls = []
    events = []
    eligibility_checks = []
    deadline_allocations = []

    def fake_call(
        seat, user_prompt, shared_context, round_no, local_fallback,
        credential, attachments=None, model_candidates=None, deadline=None, request_id="",
    ):
        calls.append(seat.key)
        model = (model_candidates or ("test-model",))[0]
        return _fake_success(seat, round_no, request_id, model)

    def on_stage(event):
        events.append((event["seat"], event["stage"]))

    def approved_candidates(seat):
        assert events[-1] == (seat.key, "SEAT_CLAIMED")
        eligibility_checks.append(seat.key)
        if seat.key == "cloudflare_workers_ai":
            return ()
        return ("gemini-test-model",)

    def capture_deadline(seat, request_deadline, remaining_selected_seats=None):
        deadline_allocations.append((seat.key, remaining_selected_seats))
        return request_deadline

    monkeypatch.setattr(main, "get_model_candidates_for_dispatch", approved_candidates)
    monkeypatch.setattr(main, "_provider_execution_deadline", capture_deadline)

    results = _run_test_round(
        monkeypatch,
        fake_call,
        on_seat_stage=on_stage,
        selected_seat_keys=("cloudflare_workers_ai", "gemini"),
        deadline=500.0,
        enforce_zero_cost_model_policy=True,
    )

    assert eligibility_checks == ["cloudflare_workers_ai", "gemini"]
    assert calls == ["gemini"]
    assert deadline_allocations == [("gemini", 1)]
    assert events == [
        ("ROUND", "ROUND_EXECUTION_ENTERED"),
        ("cloudflare_workers_ai", "SEAT_CLAIMED"),
        ("gemini", "SEAT_CLAIMED"),
        ("gemini", "PROVIDER_CALL_STARTED"),
        ("gemini", "PROVIDER_CALL_RETURNED"),
    ]
    rejected = next(row for row in results if row["seat"] == "cloudflare_workers_ai")
    assert rejected["status"] == "NOT_CONFIGURED"
    accepted = next(row for row in results if row["seat"] == "gemini")
    assert accepted["status"] == "SUCCESS"


def test_post_provider_handoff_exception_preserves_cloudflare_attempt_evidence(monkeypatch):
    def fake_call(
        seat, user_prompt, shared_context, round_no, local_fallback,
        credential, attachments=None, model_candidates=None, deadline=None, request_id="",
    ):
        model = (model_candidates or ("test-model",))[0]
        return _fake_success(seat, round_no, request_id, model)

    original = main.SharedContextBridge.append_agent_output

    def fail_cloudflare_handoff(self, seat, result):
        if seat.key == "cloudflare_workers_ai":
            raise RuntimeError("synthetic bridge handoff failure")
        return original(self, seat, result)

    monkeypatch.setattr(main.SharedContextBridge, "append_agent_output", fail_cloudflare_handoff)
    results = _run_test_round(monkeypatch, fake_call)

    cloudflare = next(row for row in results if row["seat"] == "cloudflare_workers_ai")
    assert cloudflare["status"] == "PROVIDER_ERROR"
    assert cloudflare["failure_stage"] == "BRIDGE_OUTPUT_HANDOFF"
    assert cloudflare["orchestration_error_type"] == "RuntimeError"
    assert cloudflare["execution_started"] is True
    assert cloudflare["attempted_models"] == ["@cf/zai-org/glm-4.7-flash"]
    assert cloudflare["runtime_execution_events"][0]["status_code"] == 200
    assert cloudflare["request_id"] == "request-test-12"
    assert cloudflare["round"] == 12


def test_provider_call_exception_reports_stage_without_fabricating_attempt(monkeypatch):
    def fake_call(
        seat, user_prompt, shared_context, round_no, local_fallback,
        credential, attachments=None, model_candidates=None, deadline=None, request_id="",
    ):
        if seat.key == "cloudflare_workers_ai":
            raise RuntimeError("synthetic call boundary failure")
        model = (model_candidates or ("test-model",))[0]
        return _fake_success(seat, round_no, request_id, model)

    results = _run_test_round(monkeypatch, fake_call)

    cloudflare = next(row for row in results if row["seat"] == "cloudflare_workers_ai")
    assert cloudflare["failure_stage"] == "PROVIDER_CALL"
    assert cloudflare["orchestration_error_type"] == "RuntimeError"
    assert cloudflare["dispatch_accepted"] is True
    assert cloudflare["execution_started"] is False
    assert cloudflare["attempted_models"] == []
    assert cloudflare["runtime_execution_events"] == []


def test_cloudflare_round_survives_historical_bridge_result_in_shared_context(monkeypatch):
    seats = _seats()
    monkeypatch.setattr(main, "get_seats", lambda: seats)
    monkeypatch.setattr(main, "_render_live_cascade_telemetry", _forbid_round_telemetry)

    calls = []
    provider_contexts = {}

    def fake_call(
        seat, user_prompt, shared_context, round_no, local_fallback,
        credential, attachments=None, model_candidates=None, deadline=None, request_id="",
    ):
        calls.append(seat.key)
        provider_contexts[seat.key] = shared_context
        model = (model_candidates or ("test-model",))[0]
        return _fake_success(seat, round_no, request_id, model)

    monkeypatch.setattr(main, "call_seat", fake_call)

    # DeepSeek is intentionally disabled by the current zero-cost provider policy.
    # The historical Bridge text must not prevent the next eligible seat (Cloudflare)
    # from reaching its official provider call before Gemini.
    credentials = {
        "deepseek": None,
        "cloudflare_workers_ai": "TEST_CREDENTIAL",
        "gemini": "TEST_CREDENTIAL",
    }
    candidates = {
        "deepseek": ("deepseek-flash",),
        "cloudflare_workers_ai": ("@cf/zai-org/glm-4.7-flash",),
        "gemini": ("gemini-test-model",),
    }
    chat = {
        "messages": [
            {
                "role": "user",
                "content": (
                    "Previous final Bridge closure: TRANSACTIONAL BRIDGE — "
                    "BRIDGE_RESULT must remain application-owned."
                ),
            }
        ]
    }

    results = main._run_round(
        "CF_ROUND_OK",
        chat,
        12,
        credentials,
        [],
        candidates,
        "message-test-12",
        None,
        "request-test-12",
    )

    assert calls == ["cloudflare_workers_ai", "gemini"], {
        "calls": calls,
        "results": [
            {
                "seat": row.get("seat"),
                "status": row.get("status"),
                "failure_stage": row.get("failure_stage"),
                "error": row.get("error"),
                "dispatch_reason": row.get("dispatch_reason"),
            }
            for row in results
        ],
    }
    cloudflare = next(row for row in results if row["seat"] == "cloudflare_workers_ai")
    assert cloudflare["status"] == "SUCCESS"
    assert cloudflare["executed_model"] == "@cf/zai-org/glm-4.7-flash"
    assert cloudflare["attempted_models"] == ["@cf/zai-org/glm-4.7-flash"]
    assert "BRIDGE_RESULT" not in provider_contexts["cloudflare_workers_ai"]
    assert "[REDACTED_BRIDGE_KEY]" in provider_contexts["cloudflare_workers_ai"]
    main._assert_provider_boundary(
        "CF_ROUND_OK", provider_contexts["cloudflare_workers_ai"]
    )


def test_selected_free_seats_share_one_request_deadline_and_reallocate_unused_time(monkeypatch):
    now = {"value": 100.0}
    monkeypatch.setattr(main.time, "monotonic", lambda: now["value"])
    groq = SimpleNamespace(
        key="groq_cloud", name="Groq Cloud", label="Groq Cloud",
        room_slot=8, kind="chat_completions",
    )
    seats = _seats() + [groq]
    captured_deadlines = {}

    def fake_call(
        seat, user_prompt, shared_context, round_no, local_fallback,
        credential, attachments=None, model_candidates=None, deadline=None, request_id="",
    ):
        captured_deadlines[seat.key] = deadline
        # Simulate Cloudflare finishing early. Its unused 240 seconds should
        # remain available to Groq rather than being discarded.
        if seat.key == "cloudflare_workers_ai":
            now["value"] += 60.0
        model = (model_candidates or ("test-model",))[0]
        return _fake_success(seat, round_no, request_id, model)

    results = _run_test_round(
        monkeypatch,
        fake_call,
        seats=seats,
        deadline=700.0,
        selected_seat_keys=("cloudflare_workers_ai", "groq_cloud"),
    )

    assert [row["seat"] for row in results if row["status"] == "SUCCESS"] == [
        "cloudflare_workers_ai", "groq_cloud"
    ]
    assert captured_deadlines["cloudflare_workers_ai"] == 400.0
    assert captured_deadlines["groq_cloud"] == 700.0


def test_live_cascade_telemetry_is_deferred_until_final_persistence():
    source = open(main.__file__, encoding="utf-8").read()
    round_start = source.index("def _run_round(")
    round_end = source.index("\ndef _authoritative_ui_projection(", round_start)
    round_source = source[round_start:round_end]

    assert "_render_live_cascade_telemetry(" not in round_source

    run_app = source[source.index("def run_app() -> None:"):]
    final_persist = run_app.index(
        "final_persist_confirmed = _supabase_persist_completed_chat(chat)"
    )
    telemetry_render = run_app.index(
        "_render_live_cascade_telemetry(provider_result)",
        final_persist,
    )
    assert final_persist < telemetry_render
