from __future__ import annotations

import threading

import main


def _chat():
    return {
        "conversation_id": "background-conversation",
        "session_id": "background-session",
        "messages": [],
        "request_records": [
            {
                "request_id": "background-request",
                "message_id": "background-message",
                "conversation_id": "background-conversation",
                "session_id": "background-session",
                "state": "RUNNING",
                "selected_seat_keys": ["groq_cloud"],
                "results": [],
            }
        ],
        "conversation_record": {
            "conversation_id": "background-conversation",
            "session_id": "background-session",
            "messages": [],
            "requests": [],
            "rounds": [],
        },
    }


def test_background_request_runs_once_on_detached_worker_and_publishes_saved_result(monkeypatch):
    request_chat = _chat()
    ui_session_state = {"v26_3_canonical_conversation_store": {}}
    context = {
        "storage_enabled": False,
        "canonical_session_transport": {
            "v26_3_canonical_conversation_store": {}
        },
    }
    monkeypatch.setattr(
        main,
        "_capture_durable_round_checkpoint_context",
        lambda supplied_state: context,
    )
    calls = []
    main_thread_id = threading.get_ident()

    def fake_run(
        prompt,
        worker_chat,
        rounds,
        credentials,
        attachments,
        model_candidates,
        message_id,
        request_id,
        bridge_controls,
        **kwargs,
    ):
        assert threading.get_ident() != main_thread_id
        assert kwargs["session_state_override"] is not ui_session_state
        assert isinstance(kwargs["session_state_override"], dict)
        assert kwargs["checkpoint_context_override"] is context
        calls.append(request_id)
        result = {
            "request_id": request_id,
            "seat": "groq_cloud",
            "status": "SUCCESS",
            "content": "SYNTHETIC DURABLY SAVED ANSWER",
            "round": 1,
        }
        worker_chat["request_records"][0]["results"] = [result]
        context["publish_progress"](
            worker_chat,
            request_id,
            "PARTICIPANT_RESULT_SAVED",
        )
        worker_chat["request_records"][0]["state"] = "COMPLETED"
        return [result]

    monkeypatch.setattr(main, "_run_council", fake_run)
    request_id = main._start_background_council_request(
        "synthetic prompt",
        request_chat,
        1,
        {"groq_cloud": "synthetic-credential"},
        [],
        {"groq_cloud": ("synthetic-free-model",)},
        "background-message",
        "background-request",
        None,
        selected_seat_keys=("groq_cloud",),
        enable_council_chairman=False,
        chairman_seat_key="",
        session_state=ui_session_state,
    )

    with main._BACKGROUND_REQUEST_JOBS_LOCK:
        thread = main._BACKGROUND_REQUEST_JOBS[request_id]["thread"]
    thread.join(timeout=3.0)
    assert not thread.is_alive()

    snapshot = main._background_request_job_snapshot(
        request_id,
        "background-conversation",
        "background-session",
    )
    assert calls == ["background-request"]
    assert snapshot["status"] == "COMPLETED"
    assert snapshot["phase"] == "REQUEST_COMPLETED"
    assert snapshot["results"][0]["content"] == "SYNTHETIC DURABLY SAVED ANSWER"
    assert snapshot["snapshot"]["request_records"][0]["state"] == "COMPLETED"


def test_background_progress_is_request_conversation_and_session_scoped():
    main._BACKGROUND_REQUEST_JOBS["scope-request"] = {
        "request_id": "scope-request",
        "conversation_id": "scope-conversation",
        "session_id": "scope-session",
        "status": "RUNNING",
        "phase": "REQUEST_QUEUED",
        "snapshot": {},
        "results": [],
    }
    try:
        incoming = {
            "conversation_id": "scope-conversation",
            "session_id": "scope-session",
            "request_records": [{"request_id": "scope-request", "results": [{"content": "saved"}]}],
        }
        main._publish_background_request_progress(
            "scope-request",
            incoming,
            "PARTICIPANT_RESULT_SAVED",
        )
        exact = main._background_request_job_snapshot(
            "scope-request",
            "scope-conversation",
            "scope-session",
        )
        assert exact["phase"] == "PARTICIPANT_RESULT_SAVED"
        exact["snapshot"]["request_records"][0]["results"][0]["content"] = "mutated copy"
        fresh = main._background_request_job_snapshot(
            "scope-request",
            "scope-conversation",
            "scope-session",
        )
        assert fresh["snapshot"]["request_records"][0]["results"][0]["content"] == "saved"
        assert main._background_request_job_snapshot(
            "scope-request",
            "different-conversation",
            "scope-session",
        ) is None
        assert main._background_request_job_snapshot(
            "scope-request",
            "scope-conversation",
            "different-session",
        ) is None
    finally:
        main._BACKGROUND_REQUEST_JOBS.pop("scope-request", None)


def test_background_request_finalization_can_be_claimed_exactly_once():
    main._BACKGROUND_REQUEST_JOBS["claim-request"] = {
        "request_id": "claim-request",
        "conversation_id": "claim-conversation",
        "session_id": "claim-session",
        "status": "COMPLETED",
        "finalization_claimed": False,
    }
    try:
        assert main._claim_background_request_finalization(
            "claim-request", "claim-conversation", "claim-session"
        )
        assert not main._claim_background_request_finalization(
            "claim-request", "claim-conversation", "claim-session"
        )
        assert not main._claim_background_request_finalization(
            "claim-request", "other-conversation", "claim-session"
        )
    finally:
        main._BACKGROUND_REQUEST_JOBS.pop("claim-request", None)


def test_durable_checkpoint_publishes_progress_only_after_owner_save(monkeypatch):
    chat = _chat()
    events = []
    context = {
        "storage_enabled": True,
        "persist_chat": lambda value: events.append(
            ("save", value["request_records"][0].get("durable_checkpoint_last", {}).get("phase"))
        ) or True,
        "publish_progress": lambda value, request_id, phase: events.append(
            ("publish", request_id, phase)
        ),
    }
    assert main._durable_round_checkpoint(
        chat,
        "background-request",
        phase="PARTICIPANT_RESULT_SAVED",
        checkpoint_context=context,
        results=[
            {
                "request_id": "background-request",
                "seat": "groq_cloud",
                "status": "SUCCESS",
                "content": "saved answer",
                "round": 1,
            }
        ],
    )
    assert events[0] == ("save", "PARTICIPANT_RESULT_SAVED")
    assert events[1] == (
        "publish",
        "background-request",
        "PARTICIPANT_RESULT_SAVED",
    )


def test_send_path_uses_background_worker_and_fragment_instead_of_blocking_normal_request():
    from pathlib import Path

    source = Path(main.__file__).read_text(encoding="utf-8")
    run_app = source[source.index("def run_app() -> None:"):]
    send_start = run_app.index("_start_background_council_request(")
    send_end = run_app.index("st.rerun()", send_start)
    send_handler = run_app[send_start:send_end]
    assert "selected_seat_keys=tuple(selected_provider_keys)" in send_handler
    assert 'st.session_state["_council_active_background_request"]' in send_handler
    assert "st.rerun()" in run_app[send_end:send_end + 100]
    assert "@st.fragment(run_every=1.0)" in source
    assert "_render_active_background_request_fragment(" in run_app
    assert "data-testid=\"ai-council-background-room-anchor\"" in run_app
    assert "@st.fragment(run_every=1.0)" in source
    assert "_render_active_background_request_fragment(" in run_app
    assert "session_state_override if isinstance(session_state_override, dict) else st.session_state" in source
    worker_start = source.index("def _execute_background_council_request(")
    worker_end = source.index("def _start_background_council_request(", worker_start)
    assert "st.session_state" not in source[worker_start:worker_end]



def _register_completed_auditor_job():
    import copy

    chat = _chat()
    record = chat["request_records"][0]
    record["state"] = "COMPLETED"
    record["results"] = [{
        "request_id": "background-request",
        "seat": "groq_cloud",
        "status": "SUCCESS",
        "content": "ORIGINAL PARTICIPANT ANSWER",
        "round": 1,
    }]
    record["synthesis"] = {
        "status": "READY",
        "chairman": {
            "status": "READY",
            "invocation_count": 1,
            "executive_summary": "ORIGINAL CHAIRMAN ANSWER",
        },
    }
    main._BACKGROUND_REQUEST_JOBS["background-request"] = {
        "request_id": "background-request",
        "conversation_id": "background-conversation",
        "session_id": "background-session",
        "status": "COMPLETED",
        "phase": "REQUEST_COMPLETED",
        "snapshot": copy.deepcopy(chat),
        "results": copy.deepcopy(record["results"]),
        "user_prompt": "Synthetic audit task",
        "free_evidence_topic": "",
        "independent_auditor_status": "NOT_SCHEDULED",
        "independent_auditor_report": None,
    }
    return chat


def test_slow_auditor_runs_outside_completed_request_and_failure_is_sidecar_only(monkeypatch):
    import copy

    chat = _register_completed_auditor_job()
    original_results = copy.deepcopy(chat["request_records"][0]["results"])
    original_chairman = copy.deepcopy(chat["request_records"][0]["synthesis"]["chairman"])
    entered = threading.Event()
    release = threading.Event()

    def slow_failure(prompt, results, *, request_id, round_no):
        entered.set()
        assert release.wait(timeout=3.0)
        raise RuntimeError("synthetic auditor failure")

    monkeypatch.setattr(main, "build_independent_auditor_report", slow_failure)
    try:
        assert main._start_independent_auditor_sidecar(
            chat, "background-request", original_results, final_persist_confirmed=True
        )
        assert entered.wait(timeout=2.0)

        # The Request is already terminal while the independent Auditor is blocked.
        snapshot = main._background_request_job_snapshot(
            "background-request", "background-conversation", "background-session"
        )
        assert snapshot["status"] == "COMPLETED"
        assert snapshot["phase"] == "REQUEST_COMPLETED"
        assert snapshot["independent_auditor_status"] == "RUNNING"
        saved_request = snapshot["snapshot"]["request_records"][0]
        assert saved_request["state"] == "COMPLETED"
        assert saved_request["results"] == original_results
        assert saved_request["synthesis"]["chairman"] == original_chairman

        release.set()
        future = main._BACKGROUND_REQUEST_JOBS["background-request"]["independent_auditor_future"]
        future.result(timeout=3.0)

        finished = main._background_request_job_snapshot(
            "background-request", "background-conversation", "background-session"
        )
        assert finished["status"] == "COMPLETED"
        assert finished["phase"] == "REQUEST_COMPLETED"
        assert finished["independent_auditor_status"] == "NOT_AVAILABLE"
        assert finished["snapshot"]["request_records"][0]["state"] == "COMPLETED"
        assert finished["snapshot"]["request_records"][0]["results"] == original_results
        assert finished["snapshot"]["request_records"][0]["synthesis"]["chairman"] == original_chairman
        assert chat["request_records"][0]["results"] == original_results
    finally:
        release.set()
        job = main._BACKGROUND_REQUEST_JOBS.pop("background-request", None)
        future = job.get("independent_auditor_future") if isinstance(job, dict) else None
        if future is not None:
            future.result(timeout=3.0)
        with main._INDEPENDENT_AUDITOR_LOCK:
            main._INDEPENDENT_AUDITOR_QUEUED_REQUESTS.discard("background-request")


def test_successful_auditor_report_is_only_a_process_local_additive_artifact(monkeypatch):
    import copy

    chat = _register_completed_auditor_job()
    original = copy.deepcopy(chat["request_records"][0])
    monkeypatch.setattr(
        main,
        "build_independent_auditor_report",
        lambda prompt, results, *, request_id, round_no: {
            "request_id": request_id,
            "round": round_no,
            "status": "COMPLETED_NO_RULE_TRIGGERED",
            "summary": "Synthetic report",
            "participant_count": len(results),
            "findings": [],
            "additional_model_calls": 0,
            "network_requests": 0,
        },
    )
    monkeypatch.setattr(
        main,
        "add_chairman_confidence_review",
        lambda report, chairman: dict(report, chairman_confidence_review={"model_confidence_changed": False}),
    )
    try:
        assert main._start_independent_auditor_sidecar(
            chat, "background-request", original["results"], final_persist_confirmed=True
        )
        future = main._BACKGROUND_REQUEST_JOBS["background-request"]["independent_auditor_future"]
        future.result(timeout=3.0)
        snapshot = main._background_request_job_snapshot(
            "background-request", "background-conversation", "background-session"
        )
        report = snapshot["independent_auditor_report"]
        assert snapshot["status"] == "COMPLETED"
        assert snapshot["independent_auditor_status"] == "COMPLETED_PROCESS_LOCAL"
        assert report["request_id"] == "background-request"
        assert report["execution_mode"] == "POST_REQUEST_BACKGROUND_SIDECAR"
        assert report["persistence_status"] == "PROCESS_LOCAL_ONLY"
        assert report["additional_model_calls"] == 0
        assert report["participant_outputs_modified"] is False
        # Auditor output is held separately; the completed canonical request is untouched.
        assert chat["request_records"][0] == original
        assert snapshot["snapshot"]["request_records"][0] == original
    finally:
        job = main._BACKGROUND_REQUEST_JOBS.pop("background-request", None)
        future = job.get("independent_auditor_future") if isinstance(job, dict) else None
        if future is not None:
            future.result(timeout=3.0)
        with main._INDEPENDENT_AUDITOR_LOCK:
            main._INDEPENDENT_AUDITOR_QUEUED_REQUESTS.discard("background-request")



def test_auditor_is_deferred_when_final_request_save_is_not_confirmed():
    import copy

    chat = _register_completed_auditor_job()
    original = copy.deepcopy(chat["request_records"][0])
    try:
        assert not main._start_independent_auditor_sidecar(
            chat,
            "background-request",
            original["results"],
            final_persist_confirmed=False,
        )
        snapshot = main._background_request_job_snapshot(
            "background-request", "background-conversation", "background-session"
        )
        assert snapshot["status"] == "COMPLETED"
        assert snapshot["phase"] == "REQUEST_COMPLETED"
        assert snapshot["independent_auditor_status"] == "DEFERRED_PERSISTENCE"
        assert snapshot["independent_auditor_report"] is None
        assert "independent_auditor_future" not in main._BACKGROUND_REQUEST_JOBS["background-request"]
        assert chat["request_records"][0] == original
        assert snapshot["snapshot"]["request_records"][0] == original
    finally:
        main._BACKGROUND_REQUEST_JOBS.pop("background-request", None)
