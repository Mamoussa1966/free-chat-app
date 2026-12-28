"""Durable Message/Request/Round checkpoint regression tests.

All provider results are synthetic. Storage is replaced with an in-memory
acknowledgement recorder; no Supabase or provider endpoint is contacted.
"""
from __future__ import annotations

import copy

import pytest

from conversation_runtime import ensure_conversation_state


class SS(dict):
    pass


def _fake_result(seat, model: str, request_id: str, round_no: int) -> dict:
    return {
        "status": "SUCCESS",
        "seat": seat.key,
        "name": seat.name,
        "label": seat.label,
        "mode": "official",
        "model": model,
        "executed_model": model,
        "provider_reported_model": model,
        "content": "synthetic result",
        "attempted_models": [model],
        "cascade_position": 1,
        "attempt_diagnostics": [],
        "runtime_execution_events": [
            {
                "execution_started": True,
                "request_id": request_id,
                "round": round_no,
                "attempt": 1,
                "model": model,
                "status": "SUCCESS",
            }
        ],
        "request_id": request_id,
        "round": round_no,
    }


def _install_durable_storage_stub(monkeypatch, *, save_result: bool):
    import main

    session_state = SS()
    monkeypatch.setattr(main.st, "session_state", session_state, raising=False)
    monkeypatch.setattr(
        main,
        "get_supabase_config",
        lambda _st: ("https://example.supabase.co", "sb_publishable_test", True),
    )
    snapshots: list[dict] = []

    def save_checkpoint(chat):
        snapshots.append(copy.deepcopy(chat["conversation_record"]))
        return save_result

    monkeypatch.setattr(
        main,
        "_capture_durable_round_checkpoint_context",
        lambda _session_state=None: {
            "session_state": session_state,
            "storage_enabled": True,
            "persist_chat": save_checkpoint,
        },
    )
    monkeypatch.setattr(main, "_provider_identity_matches", lambda *args, **kwargs: True)
    return main, session_state, snapshots


def _chat():
    chat = {
        "id": "durable-round-checkpoint-chat",
        "messages": [],
        "request_records": [],
        "history_identity_ledger": [],
        "result_keys": [],
        "audit_events": [],
    }
    ensure_conversation_state(chat)
    return chat


def test_durable_checkpoint_persists_marker_and_refreshes_captured_session_transport(monkeypatch):
    import main as main_module

    session_state = SS()
    monkeypatch.setattr(main_module.st, "session_state", session_state, raising=False)
    chat = _chat()
    seat = next(item for item in main_module.get_seats() if item.key == "groq_cloud")
    request_record = {
        "request_id": "request-transport",
        "message_id": "message-transport",
        "state": "RUNNING",
        "selected_seat_keys": [seat.key],
        "canonical_round_base": 1,
    }
    chat["request_records"].append(request_record)
    main_module.canonical_upsert_request(chat, request_record, None)
    main_module.commit_canonical_record(chat, session_state)

    # Simulate a new Streamlit script holding the pre-checkpoint chat object.
    stale_chat = copy.deepcopy(chat)
    transport_root = session_state["v26_3_canonical_conversation_store"]
    snapshots = []

    def persist_chat(chat_state):
        snapshots.append(copy.deepcopy(chat_state["conversation_record"]))
        return True

    checkpoint_context = {
        "storage_enabled": True,
        "persist_chat": persist_chat,
        "canonical_session_transport": {
            "v26_3_canonical_conversation_store": transport_root,
        },
        "last_checkpoint": None,
    }
    participant = _fake_result(seat, "groq-free-model", "request-transport", 1)
    participant["result_key"] = "request-transport:1:groq_cloud"

    assert main_module._durable_round_checkpoint(
        chat,
        "request-transport",
        phase="PARTICIPANTS_SAVED_BEFORE_CHAIRMAN",
        results=[participant],
        rounds_executed=1,
        checkpoint_context=checkpoint_context,
    )

    persisted_request = snapshots[-1]["requests"][0]
    assert persisted_request["state"] == "RUNNING"
    assert persisted_request["results"][0]["content"] == "synthetic result"
    assert persisted_request["durable_checkpoint_last"]["phase"] == "PARTICIPANTS_SAVED_BEFORE_CHAIRMAN"
    assert persisted_request["durable_checkpoint_last"]["confirmed"] is True

    transported = transport_root[chat["conversation_id"]]["record"]
    transported_request = next(row for row in transported["requests"] if row["request_id"] == "request-transport")
    assert transported_request["results"][0]["content"] == "synthetic result"
    assert transported_request["durable_checkpoint_last"]["phase"] == "PARTICIPANTS_SAVED_BEFORE_CHAIRMAN"

    main_module.hydrate_canonical_record(stale_chat, session_state)
    main_module.rebuild_runtime_indexes_from_canonical(stale_chat, session_state)
    visible = main_module._latest_seat_execution_result(
        stale_chat, "groq_cloud", request_id="request-transport"
    )
    assert visible is not None
    assert visible["content"] == "synthetic result"

    # The Request terminal flag and REQUEST_COMPLETED marker are written in
    # the same durable snapshot, not appended after the repository save.
    current_request = next(row for row in chat["request_records"] if row["request_id"] == "request-transport")
    current_request["state"] = "COMPLETED"
    assert main_module._durable_round_checkpoint(
        chat,
        "request-transport",
        phase="REQUEST_COMPLETED",
        results=[participant],
        rounds_executed=1,
        checkpoint_context=checkpoint_context,
    )
    terminal_request = snapshots[-1]["requests"][0]
    assert terminal_request["state"] == "COMPLETED"
    assert terminal_request["request_finalization_checkpoint_confirmed"] is True
    assert terminal_request["durable_checkpoint_last"]["phase"] == "REQUEST_COMPLETED"


def test_round_started_is_durably_acknowledged_before_provider_dispatch(monkeypatch):
    main, _, snapshots = _install_durable_storage_stub(monkeypatch, save_result=True)
    chat = _chat()
    seat = next(item for item in main.get_seats() if item.key == "gemini")
    provider_call_snapshots = []

    def fake_round(*args, **kwargs):
        provider_call_snapshots.append(True)
        # The durable checkpoint must already contain the exact lifecycle chain.
        assert len(snapshots) == 1
        started = snapshots[0]
        assert started["messages"][0]["message_id"] == "message-1"
        assert started["requests"][0]["request_id"] == "request-1"
        assert started["requests"][0]["state"] == "RUNNING"
        assert started["rounds"][0]["request_id"] == "request-1"
        assert started["rounds"][0]["status"] == "STARTED"
        assert started["rounds"][0]["round"] == 1
        return [_fake_result(seat, "synthetic-free-model", "request-1", args[2])]

    monkeypatch.setattr(main, "_run_round", fake_round)

    results = main._run_council(
        "durable checkpoint test",
        chat,
        1,
        {seat.key: "synthetic-credential"},
        [],
        {seat.key: ("synthetic-free-model",)},
        "message-1",
        "request-1",
    )

    assert len(provider_call_snapshots) == 1
    assert len(results) == 1
    assert len(snapshots) == 3
    completed_round = snapshots[1]
    completed_request = snapshots[2]
    assert completed_round["requests"][0]["state"] == "RUNNING"
    assert completed_round["requests"][0]["rounds_executed"] == 1
    assert len(completed_round["requests"][0]["results"]) == 1
    assert completed_round["rounds"][0]["status"] == "COMPLETED"
    assert completed_round["rounds"][0]["result_count"] == 1
    assert completed_round["rounds"][0]["finished_at"]
    assert completed_request["requests"][0]["state"] == "COMPLETED"
    assert completed_request["requests"][0]["results"][0]["content"] == "synthetic result"
    assert chat["conversation_record"]["requests"][0]["state"] == "COMPLETED"


def test_request_finalization_failure_persists_failed_request_and_preserves_completed_round(monkeypatch):
    main, _, snapshots = _install_durable_storage_stub(monkeypatch, save_result=True)
    chat = _chat()
    seat = next(item for item in main.get_seats() if item.key == "gemini")

    def fake_round(user_prompt, chat_state, round_no, *args, **kwargs):
        return [_fake_result(seat, "synthetic-free-model", "request-1", round_no)]

    def fail_metrics(*_args, **_kwargs):
        raise RuntimeError("simulated request finalization metrics failure")

    monkeypatch.setattr(main, "_run_round", fake_round)
    monkeypatch.setattr(main, "_authoritative_request_metrics", fail_metrics)

    with pytest.raises(RuntimeError, match="simulated request finalization metrics failure"):
        main._run_council(
            "request finalization failure test",
            chat,
            1,
            {seat.key: "synthetic-credential"},
            [],
            {seat.key: ("synthetic-free-model",)},
            "message-1",
            "request-1",
            selected_seat_keys=(seat.key,),
            enforce_zero_cost_model_policy=True,
        )

    failed = next(row for row in chat["request_records"] if row.get("request_id") == "request-1")
    assert failed["state"] == "FAILED"
    assert failed["interruption_execution_phase"] == "REQUEST_FINALIZATION:REQUEST_METRICS"
    assert failed["interruption_last_confirmed_phase"] == "ROUND_COMPLETED"
    assert failed["results"][0]["content"] == "synthetic result"
    assert failed["request_finalization_checkpoint_confirmed"] is True
    assert snapshots[-1]["requests"][0]["state"] == "FAILED"
    assert snapshots[-1]["requests"][0]["results"][0]["content"] == "synthetic result"
    assert snapshots[-1]["rounds"][0]["status"] == "COMPLETED"


def test_failed_round_start_checkpoint_blocks_provider_execution(monkeypatch):
    main, _, snapshots = _install_durable_storage_stub(monkeypatch, save_result=False)
    chat = _chat()
    seat = next(item for item in main.get_seats() if item.key == "gemini")
    provider_calls = []

    def forbidden_provider_call(*args, **kwargs):
        provider_calls.append(True)
        return [_fake_result(seat, "synthetic-free-model", "request-1", args[2])]

    monkeypatch.setattr(main, "_run_round", forbidden_provider_call)

    with pytest.raises(RuntimeError, match="SUPABASE_ROUND_START_CHECKPOINT_NOT_CONFIRMED"):
        main._run_council(
            "storage failure must block provider dispatch",
            chat,
            1,
            {seat.key: "synthetic-credential"},
            [],
            {seat.key: ("synthetic-free-model",)},
            "message-1",
            "request-1",
        )

    assert provider_calls == []
    assert len(snapshots) == 2  # initial RUNNING checkpoint + best-effort FAILED checkpoint
    assert snapshots[0]["rounds"][0]["status"] == "STARTED"
    assert snapshots[1]["requests"][0]["state"] == "FAILED"
    assert snapshots[1]["rounds"][0]["status"] == "STARTED"
    assert chat["conversation_record"]["requests"][0]["state"] == "FAILED"


def test_round_completion_checkpoint_failure_stops_before_a_following_round(monkeypatch):
    main, session_state, snapshots = _install_durable_storage_stub(monkeypatch, save_result=True)
    chat = _chat()
    seat = next(item for item in main.get_seats() if item.key == "gemini")
    calls = []

    def save_first_only(chat_state):
        snapshots.append(copy.deepcopy(chat_state["conversation_record"]))
        # The pre-dispatch checkpoint succeeds; the post-round checkpoint fails.
        return len(snapshots) == 1

    monkeypatch.setattr(
        main,
        "_capture_durable_round_checkpoint_context",
        lambda _session_state=None: {
            "session_state": session_state,
            "storage_enabled": True,
            "persist_chat": save_first_only,
        },
    )

    def fake_round(*args, **kwargs):
        calls.append(args[2])
        return [_fake_result(seat, "synthetic-free-model", "request-1", args[2])]

    monkeypatch.setattr(main, "_run_round", fake_round)

    with pytest.raises(RuntimeError, match="SUPABASE_ROUND_COMPLETION_CHECKPOINT_NOT_CONFIRMED"):
        main._run_council(
            "round completion checkpoint failure",
            chat,
            2,
            {seat.key: "synthetic-credential"},
            [],
            {seat.key: ("synthetic-free-model",)},
            "message-1",
            "request-1",
        )

    assert calls == [1]  # Round 2 is never started without Round 1's durable completion.
    assert len(snapshots) == 3  # start, failed completion save, best-effort FAILED request save
    assert snapshots[0]["rounds"][0]["status"] == "STARTED"
    assert snapshots[1]["rounds"][0]["status"] == "COMPLETED"
    assert snapshots[2]["requests"][0]["state"] == "FAILED"




def test_participant_dispatch_stages_are_durably_saved_before_and_after_provider_call(monkeypatch):
    from types import SimpleNamespace

    main, _, snapshots = _install_durable_storage_stub(monkeypatch, save_result=True)
    chat = _chat()
    seats = (
        SimpleNamespace(key="cloudflare_workers_ai", name="Cloudflare Workers AI", label="Cloudflare", room_slot=9),
        SimpleNamespace(key="groq_cloud", name="Groq Cloud", label="Groq", room_slot=8),
    )
    monkeypatch.setattr(main, "get_seats", lambda: seats)

    def fake_round(*args, **kwargs):
        stage_callback = kwargs.get("on_seat_stage")
        result_callback = kwargs.get("on_seat_result")
        assert callable(stage_callback) and callable(result_callback)
        generated = []
        for seat in seats:
            stage_callback({"seat": seat.key, "stage": "SEAT_CLAIMED"})
            stage_callback({"seat": seat.key, "stage": "PROVIDER_CALL_STARTED"})
            stage_callback({"seat": seat.key, "stage": "PROVIDER_CALL_RETURNED"})
            row = _fake_result(seat, f"{seat.key}-free-model", "request-1", 1)
            generated.append(row)
            result_callback(row)
        return generated

    monkeypatch.setattr(main, "_run_round", fake_round)
    main._run_council(
        "durable participant stage test",
        chat,
        1,
        {"cloudflare_workers_ai": "synthetic-credential", "groq_cloud": "synthetic-credential"},
        [],
        {"cloudflare_workers_ai": ("cf-free-model",), "groq_cloud": ("groq-free-model",)},
        "message-1",
        "request-1",
        selected_seat_keys=("cloudflare_workers_ai", "groq_cloud"),
        enforce_zero_cost_model_policy=True,
    )

    stages = []
    previous_stage_count = 0
    for snapshot in snapshots:
        request_snapshot = snapshot["requests"][0] if snapshot.get("requests") else {}
        stage_count = int(request_snapshot.get("participant_execution_stage_count") or 0)
        stage = request_snapshot.get("participant_execution_stage_last") or {}
        if stage_count > previous_stage_count and stage:
            stages.append(str(stage.get("seat_key")) + ":" + str(stage.get("stage")))
            previous_stage_count = stage_count
    assert stages == [
        "cloudflare_workers_ai:SEAT_CLAIMED",
        "cloudflare_workers_ai:PROVIDER_CALL_STARTED",
        "cloudflare_workers_ai:PROVIDER_CALL_RETURNED",
        "groq_cloud:SEAT_CLAIMED",
        "groq_cloud:PROVIDER_CALL_STARTED",
        "groq_cloud:PROVIDER_CALL_RETURNED",
    ]
    request_record = next(row for row in chat["request_records"] if row["request_id"] == "request-1")
    assert request_record["participant_execution_stage_count"] == 6
    assert len(request_record["results"]) == 2
    assert request_record["state"] == "COMPLETED"


def test_streamlit_interruption_uses_captured_storage_context_for_failure_checkpoint(monkeypatch):
    """A rerun-like BaseException must not make checkpoint cleanup re-enter Streamlit."""
    import main as main_module

    original_capture_context = main_module._capture_durable_round_checkpoint_context
    main, session_state, _ = _install_durable_storage_stub(monkeypatch, save_result=True)
    chat = _chat()
    seat = next(item for item in main.get_seats() if item.key == "gemini")
    repository_snapshots = []
    config_reads = []

    class SimulatedStreamlitRerun(BaseException):
        pass

    class CapturedRepository:
        def save(self, snapshot):
            repository_snapshots.append(copy.deepcopy(snapshot.canonical_record))

    owner = main.AccountIdentity(
        "https://example.supabase.co/auth/v1",
        "00000000-0000-0000-0000-00000000000a",
    )
    config = ("https://example.supabase.co", "sb_publishable_test", True)

    def one_config_read(_st):
        config_reads.append(True)
        if len(config_reads) > 1:
            raise AssertionError("Streamlit/Supabase config was re-read during the Request")
        return config

    def captured_repository(*, session_state, supabase_config):
        assert session_state is main.st.session_state
        assert supabase_config == config
        return owner, CapturedRepository()

    monkeypatch.setattr(main, "_capture_durable_round_checkpoint_context", original_capture_context)
    monkeypatch.setattr(main, "get_supabase_config", one_config_read)
    monkeypatch.setattr(main, "_supabase_identity_and_repository", captured_repository)
    monkeypatch.setattr(
        main,
        "_supabase_persist_completed_chat",
        lambda *_args, **_kwargs: (_ for _ in ()).throw(
            AssertionError("legacy Streamlit persistence helper must not be called")
        ),
    )

    def interrupt_after_round_entry(*_args, **kwargs):
        stage_callback = kwargs.get("on_seat_stage")
        assert callable(stage_callback)
        stage_callback({"seat": "ROUND", "stage": "ROUND_EXECUTION_ENTERED"})
        raise SimulatedStreamlitRerun()

    monkeypatch.setattr(main, "_run_round", interrupt_after_round_entry)

    with pytest.raises(SimulatedStreamlitRerun):
        main._run_council(
            "captured checkpoint context interruption test",
            chat,
            1,
            {seat.key: "synthetic-credential"},
            [],
            {seat.key: ("synthetic-free-model",)},
            "message-1",
            "request-1",
        )

    assert len(config_reads) == 1
    assert len(repository_snapshots) == 3  # Round STARTED, round entry, Request FAILED.
    stage_request = repository_snapshots[1]["requests"][0]
    assert stage_request["participant_execution_stage_last"]["stage"] == "ROUND_EXECUTION_ENTERED"
    failed_request = repository_snapshots[2]["requests"][0]
    assert failed_request["state"] == "FAILED"
    assert failed_request["interruption_exception_class"] == "SimulatedStreamlitRerun"
    assert failed_request["interruption_last_confirmed_phase"] == "ROUND_EXECUTION_ENTERED"
    assert repository_snapshots[-1]["requests"][0]["state"] == "FAILED"


def test_round_stage_checkpoint_never_reenters_streamlit_session_state(monkeypatch):
    """A rerun-sensitive SessionState must not interrupt the first Round stage checkpoint."""
    import main as main_module

    class SimulatedStreamlitRerun(BaseException):
        pass

    class GuardedSessionState(SS):
        armed = False

        def _guard(self):
            if self.armed:
                raise SimulatedStreamlitRerun()

        def __getitem__(self, key):
            self._guard()
            return super().__getitem__(key)

        def __setitem__(self, key, value):
            self._guard()
            return super().__setitem__(key, value)

        def setdefault(self, key, default=None):
            self._guard()
            return super().setdefault(key, default)

        def pop(self, key, *default):
            self._guard()
            return super().pop(key, *default)

        def get(self, key, default=None):
            self._guard()
            return super().get(key, default)

    session_state = GuardedSessionState()
    monkeypatch.setattr(main_module.st, "session_state", session_state, raising=False)
    main = main_module
    chat = _chat()
    seat = next(item for item in main.get_seats() if item.key == "gemini")
    snapshots = []
    transport_root = {}
    context = {
        "session_state": session_state,
        "storage_enabled": True,
        "persist_chat": None,
        "canonical_session_transport": {
            "v26_3_canonical_conversation_store": transport_root,
        },
    }

    def save_checkpoint(chat_state):
        snapshots.append(copy.deepcopy(chat_state["conversation_record"]))
        if len(snapshots) == 1:
            # Simulate Streamlit invalidating the active script context as soon
            # as the Round STARTED checkpoint has been durably acknowledged.
            session_state.armed = True
        return True

    context["persist_chat"] = save_checkpoint
    monkeypatch.setattr(
        main,
        "_capture_durable_round_checkpoint_context",
        lambda _session_state=None: context,
    )

    def interrupt_after_round_entry(*_args, **kwargs):
        stage_callback = kwargs.get("on_seat_stage")
        assert callable(stage_callback)
        stage_callback({"seat": "ROUND", "stage": "ROUND_EXECUTION_ENTERED"})
        raise SimulatedStreamlitRerun()

    monkeypatch.setattr(main, "_run_round", interrupt_after_round_entry)

    with pytest.raises(SimulatedStreamlitRerun):
        main._run_council(
            "guarded Streamlit stage checkpoint test",
            chat,
            1,
            {seat.key: "synthetic-credential"},
            [],
            {seat.key: ("synthetic-free-model",)},
            "message-1",
            "request-1",
        )

    assert len(snapshots) == 3  # Round STARTED, round entry, Request FAILED.
    stage_request = snapshots[1]["requests"][0]
    assert stage_request["participant_execution_stage_last"]["stage"] == "ROUND_EXECUTION_ENTERED"
    failed_request = snapshots[2]["requests"][0]
    assert failed_request["state"] == "FAILED"
    assert context["last_checkpoint"]["phase"] == "REQUEST_FAILED"
    assert chat["request_records"][0]["durable_checkpoint_last"]["phase"] == "REQUEST_FAILED"
    transported_record = transport_root[chat["conversation_id"]]["record"]
    transported_request = next(row for row in transported_record["requests"] if row["request_id"] == "request-1")
    assert transported_request["state"] == "FAILED"
    assert transported_request["durable_checkpoint_last"]["phase"] == "REQUEST_FAILED"


def test_chairman_request_runs_one_shared_results_round(monkeypatch):
    from types import SimpleNamespace

    main, session_state, snapshots = _install_durable_storage_stub(monkeypatch, save_result=True)
    chat = _chat()
    seats = (
        SimpleNamespace(
            key="cloudflare_workers_ai",
            name="Cloudflare Workers AI",
            label="Cloudflare",
            room_slot=9,
        ),
        SimpleNamespace(
            key="groq_cloud",
            name="Groq Cloud",
            label="Groq",
            room_slot=8,
        ),
    )
    monkeypatch.setattr(main, "get_seats", lambda: seats)

    class SimulatedStreamlitStop(BaseException):
        pass

    def forbidden_mid_request_render(*_args, **_kwargs):
        raise SimulatedStreamlitStop()

    # If orchestration calls the participant checkpoint renderer, Streamlit's
    # control exception would abort Chairman just as it did in production.
    monkeypatch.setattr(
        main,
        "_render_live_request_participant_checkpoint",
        forbidden_mid_request_render,
    )

    round_calls = []
    chairman_inputs = []

    def fake_round(user_prompt, chat_state, round_no, *args, **kwargs):
        round_calls.append({
            "round": round_no,
            "prompt": user_prompt,
            "independent": kwargs.get("independent_provider_context"),
            "peer_contexts": kwargs.get("peer_review_context_by_seat") or {},
        })
        assert round_no == 1
        assert kwargs.get("independent_provider_context") is False
        assert not kwargs.get("peer_review_context_by_seat")
        on_seat_result = kwargs.get("on_seat_result")
        assert callable(on_seat_result)
        generated = []
        for seat in seats:
            row = _fake_result(seat, f"{seat.key}-free-model", "request-1", round_no) | {
                "content": f"shared answer from {seat.key}"
            }
            generated.append(row)
            on_seat_result(row)
        return generated

    def fake_chairman(user_prompt, all_results, *args, **kwargs):
        chairman_inputs.extend(copy.deepcopy(all_results))
        # Simulate a runtime-index replacement while Chairman runs externally.
        # The orchestrator must resolve the immutable Request ID afterward.
        chat["request_records"] = copy.deepcopy(chat["request_records"])
        # Participant results must be durably saved while the same Round remains
        # STARTED, before the synchronous Chairman provider call begins.
        assert len(snapshots) == 4
        first_participant_checkpoint = snapshots[1]
        second_participant_checkpoint = snapshots[2]
        participant_checkpoint = snapshots[3]
        assert first_participant_checkpoint["requests"][0]["state"] == "RUNNING"
        assert len(first_participant_checkpoint["requests"][0]["results"]) == 1
        assert second_participant_checkpoint["requests"][0]["state"] == "RUNNING"
        assert len(second_participant_checkpoint["requests"][0]["results"]) == 2
        assert participant_checkpoint["requests"][0]["state"] == "RUNNING"
        assert len(participant_checkpoint["requests"][0]["results"]) == 2
        assert participant_checkpoint["rounds"][0]["status"] == "STARTED"
        assert participant_checkpoint["requests"][0]["results"]
        return {
            "status": "READY",
            "seat_key": "gemini",
            "provider": "Gemini",
            "invocation_count": 1,
            "model": "gemini-free-model",
            "source_manifest": [],
        }

    monkeypatch.setattr(main, "_run_round", fake_round)
    monkeypatch.setattr(main, "_run_council_chairman", fake_chairman)

    results = main._run_council(
        "single-pass shared-results integration task",
        chat,
        4,  # Legacy UI/session values cannot create additional Council rounds.
        {"cloudflare_workers_ai": "test-token", "groq_cloud": "test-token"},
        [],
        {
            "cloudflare_workers_ai": ("@cf/zai-org/glm-4.7-flash",),
            "groq_cloud": ("openai/gpt-oss-120b",),
        },
        "message-1",
        "request-1",
        selected_seat_keys=("cloudflare_workers_ai", "groq_cloud"),
        enforce_zero_cost_model_policy=True,
        enable_council_chairman=True,
        chairman_seat_key="gemini",
    )

    assert len(round_calls) == 1
    assert round_calls[0]["round"] == 1
    assert len(results) == 2
    assert all(row["round"] == 1 for row in results)
    assert all(row["participant_stage"] == "STANDARD_RESPONSE" for row in results)
    assert {row["seat"] for row in results} == {"cloudflare_workers_ai", "groq_cloud"}
    assert len(chairman_inputs) == 2
    request_record = next(
        row for row in chat["request_records"] if row["request_id"] == "request-1"
    )
    assert request_record["council_collaboration_mode"] == "SHARED_RESULT_ROOM_WITH_CHAIRMAN"
    assert request_record["council_peer_review_requested"] is False
    assert request_record["council_peer_review_status"] == "NOT_REQUESTED_SINGLE_PASS"
    assert request_record["durable_checkpoint_last"]["phase"] == "REQUEST_COMPLETED"
    assert request_record["request_finalization_checkpoint_confirmed"] is True
    assert len(snapshots) == 7  # STARTED, each participant, pre-Chairman, Chairman, Round and Request completion.
    started, first_saved, second_saved, participants_saved, chairman_saved, round_completed, request_completed = snapshots
    assert chairman_saved["requests"][0]["state"] == "RUNNING"
    assert chairman_saved["requests"][0]["synthesis"]["chairman"]["status"] == "READY"
    assert chairman_saved["requests"][0]["council_chairman_checkpoint"]["invocation_count"] == 1
    assert chairman_saved["rounds"][0]["status"] == "STARTED"
    assert len(first_saved["requests"][0]["results"]) == 1
    assert len(second_saved["requests"][0]["results"]) == 2
    assert len(started["rounds"]) == 1
    assert started["rounds"][0]["round_id"].endswith(":r1")
    assert started["rounds"][0]["status"] == "STARTED"
    assert len(participants_saved["rounds"]) == 1
    assert participants_saved["rounds"][0]["round_id"] == started["rounds"][0]["round_id"]
    assert participants_saved["rounds"][0]["status"] == "STARTED"
    assert len(participants_saved["requests"][0]["results"]) == 2
    assert participants_saved["requests"][0]["state"] == "RUNNING"
    assert len(round_completed["rounds"]) == 1
    assert round_completed["rounds"][0]["round_id"] == started["rounds"][0]["round_id"]
    assert round_completed["rounds"][0]["status"] == "COMPLETED"
    assert round_completed["requests"][0]["state"] == "RUNNING"
    assert request_completed["requests"][0]["state"] == "COMPLETED"
    assert request_completed["requests"][0]["synthesis"]["chairman"]["status"] == "READY"
    assert request_completed["requests"][0]["request_metrics"]["council_chairman"]["invocation_count"] == 1
    assert request_completed["rounds"][0]["status"] == "COMPLETED"
    assert request_record["state"] == "COMPLETED"


def test_real_round_preflight_keeps_shared_context_off_streamlit_session_state(monkeypatch):
    """The real _run_round path must not touch SessionState after Round entry."""
    from types import SimpleNamespace
    import main as main_module

    class SimulatedStreamlitRerun(BaseException):
        pass

    class StopBeforeProviderDispatch(BaseException):
        pass

    class GuardedSessionState(SS):
        def __init__(self):
            super().__init__()
            object.__setattr__(self, "armed", False)

        def __setattr__(self, key, value):
            if key == "armed":
                object.__setattr__(self, key, value)
                return
            if self.armed:
                raise SimulatedStreamlitRerun()
            self[key] = value

    session_state = GuardedSessionState()
    monkeypatch.setattr(main_module.st, "session_state", session_state, raising=False)
    seat = SimpleNamespace(
        key="groq_cloud",
        name="Groq Cloud",
        label="Groq",
        room_slot=8,
    )
    monkeypatch.setattr(main_module, "get_seats", lambda: (seat,))
    chat = _chat()
    observed_stages = []

    def observe_stage(event):
        stage = str(event.get("stage") or "")
        observed_stages.append(stage)
        if stage == "ROUND_EXECUTION_ENTERED":
            # Simulate a rerun-sensitive Streamlit proxy after the first
            # acknowledged Round checkpoint. The actual _run_round must use
            # only captured/plain Python state until the seat claim.
            session_state.armed = True
        elif stage == "SEAT_CLAIMED":
            # Stop immediately before dispatch; this test never calls a provider.
            raise StopBeforeProviderDispatch()

    with pytest.raises(StopBeforeProviderDispatch):
        main_module._run_round(
            "shared context must not re-enter Streamlit during Round preflight",
            chat,
            1,
            {"groq_cloud": "synthetic-credential"},
            [],
            {"groq_cloud": ("synthetic-free-model",)},
            "message-1",
            None,
            "request-shared-context-guard",
            selected_seat_keys=("groq_cloud",),
            on_seat_stage=observe_stage,
        )

    assert observed_stages == ["ROUND_EXECUTION_ENTERED", "SEAT_CLAIMED"]
    assert session_state.armed is True
    assert isinstance(chat.get("platform_context_meta"), dict)
    assert isinstance(chat.get("conversation_context"), dict)
