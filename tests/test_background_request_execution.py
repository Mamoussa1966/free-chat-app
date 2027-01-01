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


def test_live_auditor_is_independent_and_receives_only_confirmed_saved_participant_results():
    from pathlib import Path

    source = Path(main.__file__).read_text(encoding="utf-8")
    worker_start = source.index("def _execute_background_council_request(")
    worker_end = source.index("def _start_background_council_request(", worker_start)
    worker = source[worker_start:worker_end]
    assert "_LIVE_AUDITOR_EXECUTOR.submit(" in worker
    assert "run_live_auditor," in worker
    assert "auditor_eligible = bool(" in worker
    auditor_gate = worker[
        worker.index("auditor_eligible = bool("):
        worker.index("if auditor_eligible:")
    ]
    assert "enable_council_chairman" not in auditor_gate
    assert "progressive_queue" not in auditor_gate
    assert "auditor_queue.put_nowait({\"type\": \"STOP\"})" in worker
    assert "auditor_future.result(" not in worker

    orchestrator_start = source.index("def _run_council(")
    auditor_stop = source.index('live_auditor_queue.put_nowait({"type": "STOP"})', orchestrator_start)
    chairman_dispatch = source.index('execution_phase = "CHAIRMAN_DISPATCH"', orchestrator_start)
    assert auditor_stop < chairman_dispatch

    callback_start = source.index("def checkpoint_participant_result")
    callback_end = source.index("def checkpoint_participant_stage", callback_start)
    callback = source[callback_start:callback_end]
    durable_at = callback.index("if not _durable_round_checkpoint(")
    enqueue_at = callback.index('auditor_queue.put_nowait({')
    assert durable_at < enqueue_at
    assert "PARTICIPANT_RESULT_SAVED" in callback
    assert "copy.deepcopy(public_result)" in callback

    fragment_start = source.index("def _render_active_background_request_fragment")
    fragment_end = source.index("def _render_public_runtime_identity_probe", fragment_start)
    fragment = source[fragment_start:fragment_end]
    assert "_render_live_auditor_preview(job)" in fragment
    assert "_render_latest_live_auditor_fragment(" in source[source.index("def run_app() -> None:"):]
