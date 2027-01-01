from __future__ import annotations

import time

import main


def test_empty_draft_restore_is_recorded_as_success_not_error():
    state = {}
    main._startup_phase_begin_run(state, "2027-01-01T00:00:00.000Z")

    main._startup_phase_record(
        state,
        "latest_saved_conversation_restore",
        time.perf_counter(),
        status="EMPTY_DRAFT_RESTORED",
    )

    snapshot = main._startup_phase_snapshot(state)
    phase = snapshot["phases"]["latest_saved_conversation_restore"]
    event = next(
        event
        for event in snapshot["runs"][-1]["phase_events"]
        if event["phase"] == "latest_saved_conversation_restore"
    )

    assert phase["last_status"] == "EMPTY_DRAFT_RESTORED"
    assert "last_failure_category" not in phase
    assert event["status"] == "EMPTY_DRAFT_RESTORED"
    assert "failure_category" not in event
