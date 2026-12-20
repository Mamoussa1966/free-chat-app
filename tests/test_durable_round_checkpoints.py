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

    monkeypatch.setattr(main, "_supabase_persist_completed_chat", save_checkpoint)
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
    assert len(snapshots) == 2
    completed_round = snapshots[1]
    assert completed_round["requests"][0]["state"] == "RUNNING"
    assert completed_round["requests"][0]["rounds_executed"] == 1
    assert len(completed_round["requests"][0]["results"]) == 1
    assert completed_round["rounds"][0]["status"] == "COMPLETED"
    assert completed_round["rounds"][0]["result_count"] == 1
    assert completed_round["rounds"][0]["finished_at"]
    assert chat["conversation_record"]["requests"][0]["state"] == "COMPLETED"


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
    main, _, snapshots = _install_durable_storage_stub(monkeypatch, save_result=True)
    chat = _chat()
    seat = next(item for item in main.get_seats() if item.key == "gemini")
    calls = []

    def save_first_only(chat_state):
        snapshots.append(copy.deepcopy(chat_state["conversation_record"]))
        # The pre-dispatch checkpoint succeeds; the post-round checkpoint fails.
        return len(snapshots) == 1

    monkeypatch.setattr(main, "_supabase_persist_completed_chat", save_first_only)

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


def test_chairman_request_runs_independent_stage_then_peer_review_then_chairman(monkeypatch):
    from types import SimpleNamespace

    main, _, snapshots = _install_durable_storage_stub(monkeypatch, save_result=True)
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

    round_calls = []
    chairman_inputs = []

    def fake_round(user_prompt, chat_state, round_no, *args, **kwargs):
        round_calls.append({
            "round": round_no,
            "prompt": user_prompt,
            "independent": kwargs.get("independent_provider_context"),
            "peer_contexts": kwargs.get("peer_review_context_by_seat") or {},
            "selected": args[5] if len(args) > 5 else None,
        })
        if round_no == 1:
            assert kwargs.get("independent_provider_context") is True
            assert not kwargs.get("peer_review_context_by_seat")
            return [
                _fake_result(seat, f"{seat.key}-free-model", "request-1", round_no)
                | {"content": f"independent answer from {seat.key}"}
                for seat in seats
            ]

        contexts = kwargs.get("peer_review_context_by_seat") or {}
        assert set(contexts) == {"cloudflare_workers_ai", "groq_cloud"}
        assert "COUNCIL STAGE B" in user_prompt
        assert kwargs.get("independent_provider_context") is True
        assert "independent answer from groq_cloud" in contexts["cloudflare_workers_ai"]["prompt"]
        assert "independent answer from cloudflare_workers_ai" in contexts["groq_cloud"]["prompt"]
        revised = []
        for seat in seats:
            receipt = dict(contexts[seat.key]["receipt"])
            receipt["packet_in_prepared_payload"] = "YES"
            receipt["target_prepared_payload_verified"] = True
            revised.append(
                _fake_result(seat, f"{seat.key}-free-model", "request-1", round_no)
                | {
                    "content": f"peer-reviewed revision from {seat.key}",
                    "peer_review_receipt": receipt,
                }
            )
        return revised

    def fake_chairman(user_prompt, all_results, *args, **kwargs):
        chairman_inputs.extend(copy.deepcopy(all_results))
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
        "two-stage peer-review integration task",
        chat,
        1,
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

    assert [row["round"] for row in round_calls] == [1, 2]
    assert all(row["independent"] is True for row in round_calls)
    assert len(results) == 4
    assert [row["participant_stage"] for row in results] == [
        "INDEPENDENT_FIRST_PASS",
        "INDEPENDENT_FIRST_PASS",
        "PEER_REVIEW_REVISION",
        "PEER_REVIEW_REVISION",
    ]
    assert len(chairman_inputs) == 4
    request_record = next(
        row for row in chat["request_records"] if row["request_id"] == "request-1"
    )
    assert request_record["council_collaboration_mode"] == "INDEPENDENT_THEN_PEER_REVIEW"
    assert request_record["council_peer_review_status"] == "COMPLETED"
    assert request_record["council_peer_review_completed_seat_keys"] == [
        "cloudflare_workers_ai",
        "groq_cloud",
    ]
    assert len(snapshots) == 4  # Durable STARTED and COMPLETED checkpoints for both stages

    # Stage B is a new canonical Round in the same Request. It must not reopen
    # Stage A's terminal Round; Supabase's append-only lifecycle trigger rejects
    # a COMPLETED -> STARTED transition for an existing round_id.
    stage_a_started, stage_a_completed, stage_b_started, stage_b_completed = snapshots
    assert len(stage_a_started["rounds"]) == 1
    stage_a_round_id = stage_a_started["rounds"][0]["round_id"]
    assert stage_a_round_id.endswith(":r1")
    assert stage_a_started["rounds"][0]["status"] == "STARTED"

    assert len(stage_a_completed["rounds"]) == 1
    assert stage_a_completed["rounds"][0]["round_id"] == stage_a_round_id
    assert stage_a_completed["rounds"][0]["status"] == "COMPLETED"

    assert len(stage_b_started["rounds"]) == 2
    assert stage_b_started["rounds"][0]["round_id"] == stage_a_round_id
    assert stage_b_started["rounds"][0]["status"] == "COMPLETED"
    stage_b_round_id = stage_b_started["rounds"][1]["round_id"]
    assert stage_b_round_id.endswith(":r2")
    assert stage_b_round_id != stage_a_round_id
    assert stage_b_started["rounds"][1]["status"] == "STARTED"

    assert len(stage_b_completed["rounds"]) == 2
    assert stage_b_completed["rounds"][0]["status"] == "COMPLETED"
    assert stage_b_completed["rounds"][1]["round_id"] == stage_b_round_id
    assert stage_b_completed["rounds"][1]["status"] == "COMPLETED"

    # The next Request must start after both canonical Rounds of this Request,
    # not after its first-round base only.
    assert main._authoritative_round_base(chat) == 3

def test_canonical_request_fallback_allocator_advances_after_all_executed_rounds():
    from conversation_store import canonical_upsert_request

    chat = _chat()
    canonical_upsert_request(
        chat,
        {
            "request_id": "request-1",
            "conversation_id": chat["conversation_id"],
            "session_id": chat["session_id"],
            "message_id": "message-1",
            "canonical_round_base": 1,
            "rounds_executed": 2,
            "state": "COMPLETED",
        },
    )

    second = canonical_upsert_request(
        chat,
        {
            "request_id": "request-2",
            "conversation_id": chat["conversation_id"],
            "session_id": chat["session_id"],
            "message_id": "message-2",
            "state": "RUNNING",
        },
    )

    assert second["canonical_round_base"] == 3

def test_canonical_request_fallback_allocator_uses_legacy_round_rows_without_counter():
    from conversation_store import canonical_upsert_request, canonical_upsert_round

    chat = _chat()
    canonical_upsert_request(
        chat,
        {
            "request_id": "legacy-request",
            "conversation_id": chat["conversation_id"],
            "session_id": chat["session_id"],
            "message_id": "legacy-message",
            "canonical_round_base": 1,
            "state": "COMPLETED",
        },
    )
    for ordinal in (1, 2):
        round_id = f"{chat['conversation_id']}:legacy-request:r{ordinal}"
        canonical_upsert_round(
            chat,
            {
                "round_id": round_id,
                "conversation_id": chat["conversation_id"],
                "session_id": chat["session_id"],
                "message_id": "legacy-message",
                "request_id": "legacy-request",
                "round": ordinal,
                "round_number": ordinal,
                "ordinal": ordinal,
                "status": "COMPLETED",
            },
        )

    next_request = canonical_upsert_request(
        chat,
        {
            "request_id": "new-request",
            "conversation_id": chat["conversation_id"],
            "session_id": chat["session_id"],
            "message_id": "new-message",
            "state": "RUNNING",
        },
    )

    assert next_request["canonical_round_base"] == 3
