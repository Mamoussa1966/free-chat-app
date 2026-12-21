from __future__ import annotations

import json
import time
from pathlib import Path
from types import SimpleNamespace

import main
import supabase_streamlit_auth


ROOT = Path(__file__).resolve().parents[1]


def test_startup_phase_snapshot_aggregates_only_allowlisted_metrics():
    session_state = {
        "access_token": "DO_NOT_EXPORT_ACCESS_TOKEN",
        "refresh_token": "DO_NOT_EXPORT_REFRESH_TOKEN",
        "email": "private@example.invalid",
        "chat_prompt": "DO_NOT_EXPORT_PROMPT",
    }

    run_started = main._startup_phase_begin_run(
        session_state, "2026-12-21T16:00:00.000Z"
    )
    first_started = time.perf_counter()
    main._startup_phase_record(
        session_state,
        "supabase_auth_gate",
        first_started,
        status="ALLOWED",
        origin_monotonic=run_started,
    )
    second_started = time.perf_counter()
    main._startup_phase_record(
        session_state,
        "supabase_auth_gate",
        second_started,
        status="BLOCKED",
    )

    snapshot = main._startup_phase_snapshot(session_state)
    phase = snapshot["phases"]["supabase_auth_gate"]

    assert snapshot["schema"] == "ai-council-startup-phase-telemetry/v1"
    assert snapshot["script_run_count"] == 1
    assert phase["attempts"] == 2
    assert phase["total_duration_seconds"] >= 0
    assert phase["max_duration_seconds"] >= 0
    assert phase["last_status"] == "BLOCKED"
    assert phase["last_elapsed_from_script_entry_seconds"] >= 0

    serialized = json.dumps(snapshot, sort_keys=True)
    for sensitive_value in (
        "DO_NOT_EXPORT_ACCESS_TOKEN",
        "DO_NOT_EXPORT_REFRESH_TOKEN",
        "private@example.invalid",
        "DO_NOT_EXPORT_PROMPT",
    ):
        assert sensitive_value not in serialized


def test_startup_telemetry_rejects_unrecognized_phase_and_sanitizes_status():
    session_state = {}
    started = time.perf_counter()

    main._startup_phase_record(
        session_state,
        "user_supplied_secret_field",
        started,
        status="NOT_A_SAFE_STATUS",
    )
    main._startup_phase_record(
        session_state,
        "supabase_auth_gate",
        started,
        status="NOT_A_SAFE_STATUS",
    )

    snapshot = main._startup_phase_snapshot(session_state)
    assert "user_supplied_secret_field" not in snapshot["phases"]
    assert snapshot["phases"]["supabase_auth_gate"]["last_status"] == "ERROR"


def test_auth_subphases_write_to_same_redacted_startup_report():
    fake_streamlit = SimpleNamespace(session_state={})
    started = time.perf_counter()

    supabase_streamlit_auth._record_startup_phase(
        fake_streamlit,
        "supabase_recovery_listener",
        started,
        "WAITING",
    )

    snapshot = main._startup_phase_snapshot(fake_streamlit.session_state)
    assert snapshot["schema"] == "ai-council-startup-phase-telemetry/v1"
    assert snapshot["phases"]["supabase_recovery_listener"]["attempts"] == 1
    assert snapshot["phases"]["supabase_recovery_listener"]["last_status"] == "WAITING"


def test_security_and_session_gates_remain_fail_closed_and_in_order():
    main_source = (ROOT / "main.py").read_text(encoding="utf-8")
    auth_source = (ROOT / "supabase_streamlit_auth.py").read_text(encoding="utf-8")
    run_app = main_source[main_source.index("def run_app() -> None:"):]

    assert run_app.index("auth_gate = ensure_supabase_auth(st)") < run_app.index("_init_state()")
    assert run_app.index("_init_state()") < run_app.index("_supabase_load_saved_chats()")
    assert run_app.index("_supabase_load_saved_chats()") < run_app.index("assert_deployed_release_identity()")
    assert run_app.index("assert_deployed_release_identity()") < run_app.index('_render_main_room_shell()')

    assert "if not recovery_component_ok:\n        return False" in auth_source
    assert "if not recovery_checked:\n        st.info(" in auth_source
    assert "client.restore_or_refresh(stored)" in auth_source
    assert "if captcha_enabled and not captcha_token:" in auth_source
    assert "window.turnstile.render(root" in auth_source


def test_startup_phase_telemetry_is_included_in_runtime_copy_report():
    source = (ROOT / "main.py").read_text(encoding="utf-8")
    assert 'runtime_attestation_for_report["startup_phase_metrics"] = _startup_phase_snapshot(st.session_state)' in source
    assert '"startup_phase_metrics": (' in source
    assert '"normal_room_script_completion"' in source
    assert '"ai-council-startup-phase-telemetry/v1"' in source
