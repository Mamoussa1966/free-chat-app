from __future__ import annotations

import json
import re
import time
from pathlib import Path
from types import SimpleNamespace

import pytest

import main
import conversation_store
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

    assert snapshot["schema"] == "ai-council-startup-phase-telemetry/v2"
    assert snapshot["script_run_count"] == 1
    assert snapshot["first_script_entry_at_utc"] == "2026-12-21T16:00:00.000Z"
    assert isinstance(snapshot["first_module_ready_to_app_seconds"], (int, float)) or snapshot["first_module_ready_to_app_seconds"] is None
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


def test_restore_failure_category_is_fixed_allowlisted_and_message_free():
    secret_message = "PRIVATE_EXCEPTION_TEXT access_token=NEVER_EXPORT"
    cause = TimeoutError(secret_message)
    wrapped = main.ConversationRepositoryError(secret_message)
    wrapped.__cause__ = cause

    category = main._safe_restore_failure_category(wrapped)
    assert category == "TRANSPORT_TIMEOUT"

    state = {
        "access_token": "NEVER_EXPORT_ACCESS_TOKEN",
        "chat_prompt": "NEVER_EXPORT_PROMPT",
    }
    started = main._startup_phase_begin_run(state, "2027-01-01T03:00:00.000Z")
    main._startup_phase_record(
        state,
        "latest_saved_conversation_restore",
        started,
        status="FAILED",
        failure_category=category,
    )
    # An arbitrary string is not a permitted telemetry value.
    main._startup_phase_record(
        state,
        "supabase_auth_gate",
        started,
        status="BLOCKED",
        failure_category=secret_message,
    )

    snapshot = main._startup_phase_snapshot(state)
    phase = snapshot["phases"]["latest_saved_conversation_restore"]
    assert phase["last_failure_category"] == "TRANSPORT_TIMEOUT"
    restore_event = next(
        event for event in snapshot["runs"][-1]["phase_events"]
        if event["phase"] == "latest_saved_conversation_restore"
    )
    assert restore_event["failure_category"] == "TRANSPORT_TIMEOUT"
    serialized = json.dumps(snapshot, sort_keys=True)
    for forbidden in (
        secret_message,
        "NEVER_EXPORT_ACCESS_TOKEN",
        "NEVER_EXPORT_PROMPT",
        "access_token",
    ):
        assert forbidden not in serialized

    # A later non-failure attempt clears only the current aggregate category;
    # the historical failed event retains its safe diagnosis.
    main._startup_phase_record(
        state,
        "latest_saved_conversation_restore",
        started,
        status="SKIPPED",
    )
    after_skip = main._startup_phase_snapshot(state)
    assert "last_failure_category" not in after_skip["phases"]["latest_saved_conversation_restore"]
    restore_events = [
        event for event in after_skip["runs"][-1]["phase_events"]
        if event["phase"] == "latest_saved_conversation_restore"
    ]
    assert restore_events[0]["failure_category"] == "TRANSPORT_TIMEOUT"
    assert "failure_category" not in restore_events[-1]


def test_restore_diagnostic_wrapper_returns_allowlisted_category_without_session_state(monkeypatch):
    state = {"sentinel": "preserve"}
    monkeypatch.setattr(main, "st", SimpleNamespace(session_state=state))

    def fake_restore(*, failure_diagnostics):
        failure_diagnostics["category"] = "TRANSPORT_TIMEOUT"
        return "FAILED"

    monkeypatch.setattr(
        main,
        "_restore_latest_saved_conversation_on_new_session",
        fake_restore,
    )
    status, category = main._restore_latest_saved_conversation_with_diagnostics()

    assert status == "FAILED"
    assert category == "TRANSPORT_TIMEOUT"
    assert state == {"sentinel": "preserve"}


def test_per_run_lifecycle_correlates_main_and_auth_phases_without_sensitive_state():
    state = {
        "access_token": "NEVER_EXPORT_ACCESS_TOKEN",
        "refresh_token": "NEVER_EXPORT_REFRESH_TOKEN",
        "email": "private@example.invalid",
        "chat_prompt": "NEVER_EXPORT_PROMPT",
    }
    main._startup_phase_begin_run(state, "2026-12-22T03:00:00.000Z")
    main._startup_phase_record(
        state, "global_shell_policy", time.perf_counter(), status="COMPLETED"
    )
    supabase_streamlit_auth._record_startup_phase(
        SimpleNamespace(session_state=state),
        "supabase_recovery_listener",
        time.perf_counter(),
        "WAITING",
    )

    main._startup_phase_begin_run(state, "2026-12-22T03:00:00.250Z")
    main._startup_phase_record(
        state, "supabase_auth_gate", time.perf_counter(), status="ALLOWED"
    )
    completion_started = time.perf_counter()
    main._startup_phase_record(
        state, "normal_room_script_completion", completion_started,
        status="SCRIPT_COMPLETED",
    )

    snapshot = main._startup_phase_snapshot(state)
    assert snapshot["schema"] == "ai-council-startup-phase-telemetry/v2"
    assert snapshot["script_run_count"] == 2
    assert [run["run_id"] for run in snapshot["runs"]] == [1, 2]
    first_run, second_run = snapshot["runs"]
    assert first_run["status"] == "RERUN_OR_ABORT_UNCLASSIFIED"
    assert first_run["ended_by_run_id"] == 2
    assert [event["phase"] for event in first_run["phase_events"]] == [
        "global_shell_policy",
        "supabase_recovery_listener",
    ]
    assert first_run["phase_events"][1]["status"] == "WAITING"
    assert second_run["status"] == "ROOM_COMPLETED"
    assert [event["phase"] for event in second_run["phase_events"]] == [
        "supabase_auth_gate",
        "normal_room_script_completion",
    ]
    serialized = json.dumps(snapshot, sort_keys=True)
    for forbidden in (
        "NEVER_EXPORT_ACCESS_TOKEN",
        "NEVER_EXPORT_REFRESH_TOKEN",
        "private@example.invalid",
        "NEVER_EXPORT_PROMPT",
        "started_monotonic",
        "current_run_started_monotonic",
    ):
        assert forbidden not in serialized
    assert len(snapshot["runs"]) <= main._STARTUP_PHASE_MAX_RUNS


def test_browser_session_skip_status_survives_redacted_startup_snapshot():
    state = {}
    main._startup_phase_begin_run(state, "2026-12-22T03:30:00.000Z")
    supabase_streamlit_auth._record_startup_phase(
        SimpleNamespace(session_state=state),
        "supabase_browser_session_bridge",
        time.perf_counter(),
        "SKIPPED",
    )
    snapshot = main._startup_phase_snapshot(state)
    assert snapshot["phases"]["supabase_browser_session_bridge"]["last_status"] == "SKIPPED"
    assert snapshot["runs"][-1]["phase_events"][-1]["status"] == "SKIPPED"


def test_per_run_history_is_bounded_to_the_latest_twelve_runs():
    state = {}
    for run_number in range(15):
        started = main._startup_phase_begin_run(
            state, f"2026-12-22T03:01:{run_number:02d}.000Z"
        )
        main._startup_phase_record(
            state, "global_shell_policy", started, status="COMPLETED"
        )
    snapshot = main._startup_phase_snapshot(state)
    assert snapshot["script_run_count"] == 15
    assert len(snapshot["runs"]) == 12
    assert [run["run_id"] for run in snapshot["runs"]] == list(range(4, 16))


def test_first_run_entry_clock_is_preserved_across_streamlit_reruns():
    session_state = {}
    module_ready = time.perf_counter()
    first_entry = module_ready + 0.125
    second_entry = module_ready + 79.0

    main._startup_phase_begin_run(
        session_state,
        "2026-12-21T18:00:00.125Z",
        module_ready_monotonic=module_ready,
        run_entry_monotonic=first_entry,
    )
    main._startup_phase_begin_run(
        session_state,
        "2026-12-21T18:01:19.000Z",
        module_ready_monotonic=module_ready,
        run_entry_monotonic=second_entry,
    )

    snapshot = main._startup_phase_snapshot(session_state)
    assert snapshot["script_run_count"] == 2
    assert snapshot["first_script_entry_at_utc"] == "2026-12-21T18:00:00.125Z"
    assert snapshot["last_script_entry_at_utc"] == "2026-12-21T18:01:19.000Z"
    assert snapshot["first_module_ready_to_app_seconds"] == 0.125


def test_first_app_entry_fallback_requires_exactly_one_confirmed_run():
    app_started = "2026-12-21T22:59:23.186Z"

    # A zero count is missing evidence, not proof of a single script run.
    assert main._first_script_entry_for_runtime_report(
        {"script_run_count": 0, "first_script_entry_at_utc": ""},
        app_started,
    ) == ""
    assert main._first_script_entry_for_runtime_report(
        {"script_run_count": 0, "first_script_entry_at_utc": "2026-12-21T22:58:00.000Z"},
        app_started,
    ) == ""
    assert main._first_script_entry_for_runtime_report(
        {"script_run_count": "1", "first_script_entry_at_utc": ""},
        app_started,
    ) == ""
    assert main._first_script_entry_for_runtime_report(
        {"script_run_count": 1.0, "first_script_entry_at_utc": ""},
        app_started,
    ) == ""
    assert main._first_script_entry_for_runtime_report(
        {"script_run_count": 1, "first_script_entry_at_utc": ""},
        app_started,
    ) == app_started
    assert main._first_script_entry_for_runtime_report(
        {"script_run_count": 2, "first_script_entry_at_utc": ""},
        app_started,
    ) == ""
    assert main._first_script_entry_for_runtime_report(
        {"script_run_count": 2, "first_script_entry_at_utc": "2026-12-21T22:58:00.000Z"},
        app_started,
    ) == "2026-12-21T22:58:00.000Z"
    assert main._first_script_entry_for_runtime_report(
        {"script_run_count": True, "first_script_entry_at_utc": ""},
        app_started,
    ) == ""


def test_legacy_multi_run_metrics_do_not_invent_a_first_entry():
    session_state = {
        main._STARTUP_PHASE_METRICS_KEY: {
            "schema": "ai-council-startup-phase-telemetry/v2",
            "script_run_count": 2,
            "phases": {},
        }
    }
    main._startup_phase_begin_run(
        session_state,
        "2026-12-21T18:02:00Z",
        module_ready_monotonic=10.0,
        run_entry_monotonic=89.0,
    )
    snapshot = main._startup_phase_snapshot(session_state)
    assert snapshot["script_run_count"] == 3
    assert snapshot["first_script_entry_at_utc"] == ""
    assert snapshot["first_module_ready_to_app_seconds"] is None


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
    assert snapshot["schema"] == "ai-council-startup-phase-telemetry/v2"
    assert snapshot["phases"]["supabase_recovery_listener"]["attempts"] == 1
    assert snapshot["phases"]["supabase_recovery_listener"]["last_status"] == "WAITING"


def test_account_restore_clears_prior_user_state_but_preserves_startup_telemetry():
    first_entry = "2026-12-22T00:01:02.345Z"
    startup_metrics = {
        "schema": "ai-council-startup-phase-telemetry/v2",
        "script_run_count": 1,
        "process_id": 244,
        "first_script_entry_at_utc": first_entry,
        "last_script_entry_at_utc": first_entry,
        "first_module_ready_to_app_seconds": 0.75,
        "phases": {
            "global_shell_policy": {
                "attempts": 1,
                "total_duration_seconds": 0.001,
                "max_duration_seconds": 0.001,
                "last_duration_seconds": 0.001,
                "last_status": "COMPLETED",
            }
        },
    }
    replacement_auth = {
        "access_token": "NEW_AUTH_TOKEN_MUST_NOT_ENTER_TELEMETRY",
        "user_id": "owner-b",
    }
    state = {
        main._STARTUP_PHASE_METRICS_KEY: startup_metrics,
        supabase_streamlit_auth.AUTH_SESSION_KEY: {"access_token": "OLD_AUTH_TOKEN"},
        supabase_streamlit_auth.ACTIVE_SUBJECT_KEY: "owner-a",
        "chats": [{"title": "PRIOR_ACCOUNT_PRIVATE_CHAT"}],
        "active_chat_id": "prior-account-chat",
        "chat_prompt": "PRIOR_ACCOUNT_PRIVATE_PROMPT",
        "saved_history": [{"conversation_id": "prior-account-conversation"}],
    }

    supabase_streamlit_auth._clear_session_data(
        state,
        keep_auth=replacement_auth,
        subject="owner-b",
    )

    assert set(state) == {
        main._STARTUP_PHASE_METRICS_KEY,
        supabase_streamlit_auth.AUTH_SESSION_KEY,
        supabase_streamlit_auth.ACTIVE_SUBJECT_KEY,
    }
    assert state[main._STARTUP_PHASE_METRICS_KEY] is startup_metrics
    assert state[supabase_streamlit_auth.AUTH_SESSION_KEY] == replacement_auth
    assert state[supabase_streamlit_auth.ACTIVE_SUBJECT_KEY] == "owner-b"
    for forbidden in (
        "OLD_AUTH_TOKEN",
        "NEW_AUTH_TOKEN_MUST_NOT_ENTER_TELEMETRY",
        "PRIOR_ACCOUNT_PRIVATE_CHAT",
        "PRIOR_ACCOUNT_PRIVATE_PROMPT",
        "prior-account-conversation",
    ):
        assert forbidden not in json.dumps(main._startup_phase_snapshot(state))

    # Auth's own phase writer must continue updating the preserved shared record.
    started = time.perf_counter()
    supabase_streamlit_auth._record_startup_phase(
        SimpleNamespace(session_state=state),
        "supabase_recovery_listener",
        started,
        "READY",
    )
    snapshot = main._startup_phase_snapshot(state)
    assert snapshot["script_run_count"] == 1
    assert snapshot["first_script_entry_at_utc"] == first_entry
    assert snapshot["first_module_ready_to_app_seconds"] == 0.75
    assert snapshot["phases"]["supabase_recovery_listener"]["last_status"] == "READY"

    # Sign-out clears account state but keeps only the non-user startup aggregate.
    supabase_streamlit_auth._clear_session_data(state)
    assert set(state) == {main._STARTUP_PHASE_METRICS_KEY}
    assert main._startup_phase_snapshot(state)["first_script_entry_at_utc"] == first_entry


def test_security_and_session_gates_remain_fail_closed_and_in_order():
    main_source = (ROOT / "main.py").read_text(encoding="utf-8")
    auth_source = (ROOT / "supabase_streamlit_auth.py").read_text(encoding="utf-8")
    run_app = main_source[main_source.index("def run_app() -> None:"):]

    assert run_app.index("auth_gate = ensure_supabase_auth(st)") < run_app.index("_init_state()")
    assert run_app.index("_init_state()") < run_app.index("assert_deployed_release_identity()")
    assert run_app.index("assert_deployed_release_identity()") < run_app.index('_render_main_room_shell()')
    assert run_app.index('_render_main_room_shell()') < run_app.index('st.title("غرفة المجلس")')
    assert run_app.index('st.title("غرفة المجلس")') < run_app.index("_render_sidebar(")
    assert run_app.index("_render_sidebar(") < run_app.index("_active_chat()")
    assert "_supabase_load_saved_chats()" not in run_app
    assert '"saved_history_deferred_until_requested"' in run_app

    sidebar = main_source[
        main_source.index("def _render_sidebar_conversation_history() -> None:")
        : main_source.index("def _build_compact_copy_control", main_source.index("def _render_sidebar_conversation_history() -> None:"))
    ]
    assert "saved_history_is_current_for_owner(" in sidebar
    assert "sidebar_supabase_history_load" in sidebar
    assert "_supabase_load_saved_chats()" in sidebar
    assert "ACTIVE_SUBJECT_KEY" in sidebar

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
    assert '"ai-council-startup-phase-telemetry/v2"' in source


def test_runtime_copy_control_uses_fresh_startup_metrics_from_caller(monkeypatch):
    """The copy payload must use this run's snapshot, not a stale cached attestation."""
    expected_metrics = {
        "schema": "ai-council-startup-phase-telemetry/v2",
        "script_run_count": 3,
        "phases": {
            "supabase_auth_gate": {
                "attempts": 1,
                "total_duration_seconds": 0.0412,
                "max_duration_seconds": 0.0412,
                "last_duration_seconds": 0.0412,
                "last_status": "ALLOWED",
            },
            "room_shell_render": {
                "attempts": 1,
                "total_duration_seconds": 0.0187,
                "max_duration_seconds": 0.0187,
                "last_duration_seconds": 0.0187,
                "last_status": "COMPLETED",
            },
        },
    }
    stale_metrics = {
        "schema": "ai-council-startup-phase-telemetry/v2",
        "script_run_count": 0,
        "phases": {},
    }
    commit_sha = "a91f187e8ea1c25e619ae1aa2bbdfb631f4215a6"
    copied_html = []
    builder_inputs = []

    class _FakeContext:
        def __init__(self, open_state=False):
            self.open = open_state

        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc_value, traceback):
            return False

    fake_streamlit = SimpleNamespace(
        sidebar=_FakeContext(),
        session_state={
            "_hotfix16430_runtime_attestation": {
                "process_start_time_status": "PASS",
                "process_started_at_utc": "2026-12-21T17:00:00.000Z",
                "process_id": 248,
                "startup_phase_metrics": stale_metrics,
            }
        },
        expander=lambda *args, **kwargs: _FakeContext(open_state=True),
        markdown=lambda *args, **kwargs: None,
        caption=lambda *args, **kwargs: None,
        json=lambda *args, **kwargs: None,
        code=lambda *args, **kwargs: None,
        warning=lambda *args, **kwargs: None,
        html=lambda html, **kwargs: copied_html.append(html),
    )
    evidence_report = {
        "runtime": {"matches_evidence_baseline": True, "sha": commit_sha},
        "production_ci": {"status": "PASS"},
        "cloudflare_account_evidence": {
            "classification": "PARTIAL_UNVERIFIED",
            "age_hours": 1,
        },
        "owner_decisions": {
            "public_beta": "GO",
            "g9": "CLOSED — PASS WITH RECORDED RESIDUALS",
        },
    }

    def _capture_evidence_inputs(*args):
        builder_inputs.append(args[2])
        return evidence_report

    public_identity = {
        "schema": "ai-council-public-runtime-identity/v1",
        "result": "PASS",
        "source_bundle_complete": True,
        "observed_git_commit_sha": commit_sha,
        "observed_git_commit_source": "git_rev_parse_HEAD",
        "public_runtime_probe_module_sha256": "b" * 64,
        "source_bundle_sha256": "c" * 64,
    }
    fresh_attestation = {
        "observed_git_commit_sha": commit_sha,
        "observed_git_commit_source": "git_rev_parse_HEAD",
        "source_bundle_complete": True,
        "source_bundle_sha256": "a" * 64,
        "process_start_time_status": "PASS",
        "process_started_at_utc": "2026-12-21T17:00:00.000Z",
        "process_id": 248,
        "main_module_import_started_at_utc": "2026-12-21T17:00:06.000Z",
        "main_module_ready_at_utc": "2026-12-21T17:00:07.000Z",
        "app_script_execution_started_at_utc": "2026-12-21T17:00:08.000Z",
        "main_module_import_duration_seconds": 0.3,
        "main_module_definition_duration_seconds": 0.001,
        "startup_phase_metrics": expected_metrics,
    }

    monkeypatch.setattr(main, "st", fake_streamlit)
    monkeypatch.setattr(
        main, "build_operational_evidence_cockpit", _capture_evidence_inputs
    )
    monkeypatch.setattr(
        main, "build_public_runtime_identity", lambda: public_identity
    )

    main._render_operational_evidence_cockpit(
        commit_sha,
        "git_rev_parse_HEAD",
        True,
        fresh_attestation,
        {
            "gate": "PASS",
            "observed": {"provider_core": "V22.1-HOTFIX123.2"},
            "runtime_matches_frozen_identity": True,
        },
    )

    assert builder_inputs == [fresh_attestation]
    copy_html = next(
        html for html in copied_html if "copy-runtime-diagnostics" in html
    )
    payload_match = re.search(
        r"const payload = (.+?);const button", copy_html, flags=re.DOTALL
    )
    assert payload_match is not None
    copied_report = json.loads(payload_match.group(1))
    identity_line = next(
        line
        for line in copied_report.splitlines()
        if line.startswith("Runtime source identity JSON: ")
    )
    copied_identity = json.loads(identity_line.split(": ", 1)[1])

    assert copied_identity["observed_git_commit_sha"] == commit_sha
    assert copied_identity["public_runtime_probe_result"] == "PASS"
    assert copied_identity["startup_phase_metrics"] == expected_metrics
    assert copied_identity["startup_phase_metrics"]["script_run_count"] == 3
    assert stale_metrics != copied_identity["startup_phase_metrics"]
    assert "const getCopyPayload = () => {" in copy_html
    assert "const candidate = window.__aiCouncilStartupTelemetry;" in copy_html
    assert "window.top.__aiCouncilStartupTelemetry" not in copy_html
    assert "<!doctype html>" not in copy_html.lower()
    assert "<html>" not in copy_html.lower()
    assert "Browser startup telemetry JSON: " in copy_html
    for field in (
        "navigation_time_origin_epoch_ms",
        "page_response_start_ms",
        "dom_content_loaded_ms",
        "load_event_end_ms",
        "first_contentful_paint_ms",
        "observer_started_after_navigation_ms",
        "app_shell_marker_status",
        "app_shell_marker_observed_after_navigation_ms",
        "room_title_status",
        "room_title_observed_after_navigation_ms",
    ):
        assert f"{field}:" in copy_html




def test_collapsed_operational_sidebar_panels_do_not_build_reports(monkeypatch):
    class _FakeExpander:
        open = False

        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc_value, traceback):
            return False

    fake_streamlit = SimpleNamespace(
        sidebar=_FakeExpander(),
        expander=lambda *_args, **_kwargs: _FakeExpander(),
    )
    monkeypatch.setattr(main, "st", fake_streamlit)

    def unexpected_builder(*_args, **_kwargs):
        pytest.fail("Collapsed operational panels must not build hidden reports.")

    monkeypatch.setattr(main, "build_operational_evidence_cockpit", unexpected_builder)
    monkeypatch.setattr(main, "build_public_runtime_identity", unexpected_builder)
    monkeypatch.setattr(main, "_build_runtime_diagnostics_payload", unexpected_builder)

    main._render_operational_evidence_cockpit(
        "a" * 40,
        "git_rev_parse_HEAD",
        True,
        {"source_bundle_complete": True},
        {"gate": "PASS", "runtime_matches_frozen_identity": True, "observed": {}},
    )


def test_collapsed_technical_audit_panels_do_not_run_audit_builders(monkeypatch):
    class _FakeExpander:
        open = False

        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc_value, traceback):
            return False

    fake_streamlit = SimpleNamespace(
        sidebar=_FakeExpander(),
        expander=lambda *_args, **_kwargs: _FakeExpander(),
        divider=lambda: None,
        subheader=lambda *_args, **_kwargs: None,
    )
    monkeypatch.setattr(main, "st", fake_streamlit)

    def unexpected_audit(*_args, **_kwargs):
        pytest.fail("Collapsed technical audit panels must not calculate hidden audits.")

    monkeypatch.setattr(main, "authoritative_audit", unexpected_audit)
    monkeypatch.setattr(main, "persistence_audit", unexpected_audit)
    monkeypatch.setattr(main, "conversation_audit", unexpected_audit)

    main._render_technical_audit_sidebar({}, {}, {})


def test_runtime_copy_is_snapshotted_after_timeline_participant_and_composer_metrics():
    source = (ROOT / "main.py").read_text(encoding="utf-8")
    run_start = source.index("def run_app() -> None:")
    run_app = source[run_start:]
    phase_markers = (
        '"participant_controls_render"',
        '"composer_server_render"',
        '"conversation_timeline_render"',
    )
    phase_positions = [run_app.index(marker) for marker in phase_markers]
    cockpit_position = run_app.index("_render_operational_evidence_cockpit(")

    assert phase_positions == sorted(phase_positions)
    assert all(position < cockpit_position for position in phase_positions)
    assert 'runtime_attestation_for_report["startup_phase_metrics"] = _startup_phase_snapshot(st.session_state)' in run_app

def test_browser_startup_telemetry_is_read_only_and_uses_allowlisted_fields():
    source = (ROOT / "main.py").read_text(encoding="utf-8")
    shell_start = source.index("def _render_global_shell_policy() -> None:")
    shell_end = source.index("\n\n_STARTUP_PHASE_METRICS_KEY", shell_start)
    shell = source[shell_start:shell_end]
    telemetry_start = shell.index(
        "// Preserve the first navigation's measurements across Streamlit"
    )
    telemetry = shell[telemetry_start:]

    assert 'schema: "ai-council-browser-startup-telemetry/v5"' in telemetry
    # JS source is assembled from adjacent Python strings; use a block comment so it cannot swallow the following literals.
    runtime_copy_start = source.index("const getCopyPayload = () => {")
    runtime_copy_end = source.index("const copyWithFallback = async () => {", runtime_copy_start)
    runtime_copy_script = source[runtime_copy_start:runtime_copy_end]
    assert '"/* Resource metrics use only initiator types and numeric timing fields; never URLs or names. */"' in runtime_copy_script
    assert '"// Resource metrics use only initiator types and numeric timing fields; never URLs or names."' not in runtime_copy_script
    assert "//" not in runtime_copy_script
    assert 'doc.getElementById("ai-council-main-room-ui-revision")' in telemetry
    assert 'doc.querySelector(".st-key-council-room-intro")' in telemetry
    assert "getClientRects()" in telemetry
    assert "navigation_time_origin_epoch_ms" in telemetry
    assert "page_response_start_ms" in telemetry
    assert "first_contentful_paint_ms" in telemetry
    assert "history_panel_status" in telemetry
    assert "NOT_RENDERED" in telemetry
    assert 'doc.querySelector(".st-key-council-history-panel")' in telemetry
    assert "historyTimeline = historyPanel?.querySelector" in telemetry
    assert "historyTimeline.getClientRects().length > 0" in telemetry
    assert "participant_panel_status" in telemetry
    assert 'doc.querySelector(".st-key-council-participant-panel")' in telemetry
    assert "advanced_panel_status" in telemetry
    assert 'doc.querySelector(".st-key-council-advanced-panel")' in telemetry
    assert "composer_panel_status" in telemetry
    assert "composer_textarea_status" in telemetry
    assert "composer_native_textarea_status" in telemetry
    assert 'composerInputWidget?.querySelector("textarea")' in telemetry
    assert "composerNativeTextarea.disabled" in telemetry
    assert "composer_send_button_status" in telemetry
    assert "composer_visible_status" in telemetry
    assert "composer_visible_after_navigation_ms" in telemetry
    assert "[data-testid='stTextArea']" in telemetry
    assert "getClientRects()" in telemetry
    assert "new host.MutationObserver" in telemetry
    assert "visibilityMilestones.some(" in telemetry
    assert "visibilityMilestones.every(" in telemetry
    assert "host.setTimeout" in telemetry
    assert "st.html(" in shell
    assert "unsafe_allow_javascript=True" in shell
    assert "st.components.v1.html(" not in shell
    assert "const host = window;" in shell
    assert "const doc = window.document;" in shell
    assert "window.top.document" not in shell
    for forbidden in (
        "document.location",
        "localStorage",
        "sessionStorage",
        "document.cookie",
        "fetch(",
        "XMLHttpRequest",
        "access_token",
        "refresh_token",
        ".value",
        "textContent",
        "innerText",
        "window.location",
    ):
        assert forbidden.lower() not in telemetry.lower()

    copy_start = source.index("const getCopyPayload = () => {")
    copy_end = source.index("const copyWithFallback = async () => {", copy_start)
    copy_builder = source[copy_start:copy_end]
    assert "window.__aiCouncilStartupTelemetry" in copy_builder
    assert "window.top.__aiCouncilStartupTelemetry" not in copy_builder
    assert "JSON.stringify(browserTelemetry)" in copy_builder
    assert "JSON.stringify(candidate)" not in copy_builder
    for field in (
        "logo_image_status", "logo_image_natural_width", "logo_image_natural_height",
        "image_resource_count", "image_resource_transfer_bytes", "image_resource_decoded_bytes",
        "image_resource_max_duration_ms", "script_resource_count",
        "script_resource_transfer_bytes", "script_resource_max_duration_ms",
        "stylesheet_resource_count", "stylesheet_resource_transfer_bytes",
        "stylesheet_resource_max_duration_ms",
    ):
        assert f"{field}:" in copy_builder
    assert "getEntriesByType" in copy_builder
    assert "initiatorType" in copy_builder
    assert "currentSrc" not in copy_builder
    assert "logoImageUrl" not in copy_builder
    assert "entry.name" not in copy_builder

def test_main_room_serves_cached_display_sized_jpeg_brand_artwork():
    from io import BytesIO
    from PIL import Image

    source_path = ROOT / "ai_council_brand.png"
    source_size = source_path.stat().st_size
    with Image.open(source_path) as original:
        original_ratio = original.width / original.height

    optimized = main._optimized_council_brand_image(str(source_path))
    assert optimized.startswith(b"\xff\xd8")
    assert len(optimized) < source_size * 0.80

    with Image.open(BytesIO(optimized)) as served:
        assert served.format == "JPEG"
        assert max(served.size) <= 1440
        assert served.width / served.height == pytest.approx(original_ratio, rel=0.002)

    source = (ROOT / "main.py").read_text(encoding="utf-8")
    assert "@st.cache_data(max_entries=1, show_spinner=False)" in source
    assert "st.image(_optimized_council_brand_image(council_logo_path)" in source





def test_hosted_badge_observer_scans_only_initial_and_changed_link_subtrees():
    source = (ROOT / "main.py").read_text(encoding="utf-8")
    shell_start = source.index("def _render_global_shell_policy() -> None:")
    shell_end = source.index("\n\n_STARTUP_PHASE_METRICS_KEY", shell_start)
    shell = source[shell_start:shell_end]
    badge_start = shell.index("const hideHostedLinksIn = (root) => {")
    badge_end = shell.index("// Preserve the first navigation's measurements", badge_start)
    badge_code = shell[badge_start:badge_end]

    assert "root.matches(\"a[href]\")" in badge_code
    assert 'root.querySelectorAll("a[href]")' in badge_code
    assert "mutation.addedNodes" in badge_code
    assert 'mutation.type === "attributes"' in badge_code
    assert 'attributeFilter: ["href"]' in badge_code
    assert "hideHostedLinksIn(doc.documentElement)" in badge_code
    assert "doc.querySelectorAll(\"a[href]\")" not in badge_code
    assert "host.__aiCouncilHostedBadgeObserver" in badge_code
    assert 'host.__aiCouncilHostedBadgeObserverVersion !== "hosted-link-subtree-v2"' in badge_code
    assert "host.__aiCouncilHostedBadgeObserver?.disconnect()" in badge_code


def test_startup_metrics_separate_timeline_participant_and_composer_rendering():
    source = (ROOT / "main.py").read_text(encoding="utf-8")
    assert {
        "conversation_timeline_render",
        "participant_controls_render",
        "composer_server_render",
    }.issubset(main._STARTUP_PHASE_NAMES)
    assert '_startup_phase_record(st.session_state, "conversation_timeline_render"' in source
    assert '_startup_phase_record(st.session_state, "participant_controls_render"' in source
    assert '_startup_phase_record(st.session_state, "composer_server_render"' in source
    assert "room_title_started = time.perf_counter()" in source
    assert '_startup_phase_record(st.session_state, "first_room_shell_to_title", room_title_started' in source

def test_saved_history_is_not_hydrated_until_the_owner_requests_it(monkeypatch):
    """Opening the room does not fetch remote history; the explicit sidebar action does."""
    class _FakeContext:
        open = True

        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc_value, traceback):
            return False

    class _RerunRequested(Exception):
        pass

    button_state = {"clicked": False}
    button_labels = []
    load_calls = []
    phase_calls = []
    fake_state = {
        main.ACTIVE_SUBJECT_KEY: "owner-a",
        "chats": [{"id": "current-session-chat", "messages": []}],
        "active_chat_id": "current-session-chat",
    }
    fake_streamlit = SimpleNamespace(
        session_state=fake_state,
        expander=lambda *_args, **_kwargs: _FakeContext(),
        caption=lambda *_args, **_kwargs: None,
        warning=lambda *_args, **_kwargs: None,
        info=lambda *_args, **_kwargs: None,
        button=lambda label, **_kwargs: (
            button_labels.append(label) or button_state["clicked"]
        ),
        rerun=lambda: (_ for _ in ()).throw(_RerunRequested()),
    )
    monkeypatch.setattr(main, "st", fake_streamlit)
    monkeypatch.setattr(main, "is_supabase_auth_active", lambda _st: True)
    monkeypatch.setattr(main, "saved_history_is_current_for_owner", lambda *_args: False)
    monkeypatch.setattr(main, "saved_conversation_items", lambda _chats: [])
    monkeypatch.setattr(
        main,
        "_supabase_load_saved_chats",
        lambda: load_calls.append(True),
    )
    monkeypatch.setattr(
        main,
        "_startup_phase_record",
        lambda *args, **kwargs: phase_calls.append((args, kwargs)),
    )

    main._render_sidebar_conversation_history()
    assert load_calls == []
    assert button_labels == ["تحميل سجل المحادثات المحفوظة"]

    button_state["clicked"] = True
    with pytest.raises(_RerunRequested):
        main._render_sidebar_conversation_history()

    assert load_calls == [True]
    assert phase_calls[-1][0][1] == "saved_conversation_load"
    assert phase_calls[-1][1]["status"] == "COMPLETED"




def test_saved_history_controls_are_not_rendered_while_history_expander_is_closed(monkeypatch):
    """A collapsed History panel must not create one widget per saved conversation."""
    class _FakeExpander:
        def __init__(self, state):
            self.state = state

        @property
        def open(self):
            return self.state["open"]

        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc_value, traceback):
            return False

    expander_state = {"open": False}
    button_calls = []
    phase_calls = []
    chats = [
        {"id": "saved-one", "title": "محادثة أولى", "created_at": "2026-12-30", "messages": [{"content": "one"}]},
        {"id": "saved-two", "title": "محادثة ثانية", "created_at": "2026-12-31", "messages": [{"content": "two"}]},
    ]
    fake_state = {
        main.ACTIVE_SUBJECT_KEY: "owner-a",
        "_supabase_history_loaded_subject": "owner-a",
        "_supabase_history_loaded_revision": main.SAVED_HISTORY_LOAD_REVISION,
        "chats": chats,
        "active_chat_id": "current-room",
    }
    fake_streamlit = SimpleNamespace(
        session_state=fake_state,
        expander=lambda *_args, **kwargs: (
            button_calls.append(("expander", kwargs)) or _FakeExpander(expander_state)
        ),
        caption=lambda *_args, **_kwargs: None,
        warning=lambda *_args, **_kwargs: None,
        info=lambda *_args, **_kwargs: None,
        button=lambda label, **kwargs: (
            button_calls.append((label, kwargs)) or False
        ),
    )
    monkeypatch.setattr(main, "st", fake_streamlit)
    monkeypatch.setattr(main, "is_supabase_auth_active", lambda _st: True)
    monkeypatch.setattr(main, "saved_history_is_current_for_owner", lambda *_args: True)
    monkeypatch.setattr(
        main,
        "_startup_phase_record",
        lambda *args, **kwargs: phase_calls.append((args, kwargs)),
    )

    main._render_sidebar_conversation_history()
    assert [item for item in button_calls if item[0] != "expander"] == []
    expander_call = button_calls[0][1]
    assert expander_call["on_change"] == "rerun"
    assert expander_call["key"] == "council_lazy_saved_history"

    expander_state["open"] = True
    button_calls.clear()
    main._render_sidebar_conversation_history()
    rendered_keys = {
        kwargs.get("key")
        for label, kwargs in button_calls
        if label != "expander"
    }
    assert "sidebar_supabase_history_reload" in rendered_keys
    assert "sidebar_history_load_saved-one" in rendered_keys
    assert "sidebar_history_load_saved-two" in rendered_keys
    assert phase_calls[-1][0][1] == "saved_history_list_render"
    assert phase_calls[-1][1]["status"] == "COMPLETED"

def test_saved_history_startup_batches_ids_and_never_loads_each_conversation(monkeypatch):
    """The startup hydrator uses bounded owner-scoped batches, not per-ID GETs."""
    owner = main.AccountIdentity(
        "https://council-test.supabase.co/auth/v1",
        "00000000-0000-0000-0000-00000000000a",
    )
    conversation_ids = [f"saved-conversation-{index:02d}" for index in range(51)]
    snapshots = {
        conversation_id: main.OwnedConversationSnapshot(
            owner,
            {
                "conversation_id": conversation_id,
                "canonical_store_contract": "V26_3_CANONICAL_CONVERSATION_STORE",
                "session_id": f"saved-session-{conversation_id}",
                "messages": [],
                "requests": [],
                "rounds": [],
            },
        )
        for conversation_id in conversation_ids
    }

    class _SessionState(dict):
        __getattr__ = dict.__getitem__

        def __setattr__(self, name, value):
            self[name] = value

    class _Repository:
        def __init__(self):
            self.list_ids_calls = 0
            self.batches = []

        def list_ids(self, requested_owner, *, limit):
            assert requested_owner == owner
            assert limit is None
            self.list_ids_calls += 1
            return conversation_ids

        def load_many(self, requested_owner, requested_ids):
            assert requested_owner == owner
            self.batches.append(list(requested_ids))
            return [snapshots[item] for item in requested_ids]

        def load(self, *_args, **_kwargs):
            raise AssertionError("startup must not issue one repository.load() per conversation")

    repository = _Repository()
    fake_streamlit = SimpleNamespace(
        session_state=_SessionState({"chats": [], "active_chat_id": ""})
    )
    monkeypatch.setattr(main, "st", fake_streamlit)
    monkeypatch.setattr(main, "is_supabase_auth_active", lambda _st: True)
    monkeypatch.setattr(main, "_supabase_identity_and_repository", lambda: (owner, repository))
    monkeypatch.setattr(main, "saved_history_is_current_for_owner", lambda *_args: False)
    monkeypatch.setattr(main, "_new_chat", lambda: {"id": "current-session-chat", "session_id": "current-session"})
    monkeypatch.setattr(main, "_ensure_chat_identity_state", lambda _chat: None)
    monkeypatch.setattr(main, "commit_canonical_record", lambda *_args: None)
    hydration_calls = []

    def _record_hydration(chat, _session_state=None):
        hydration_calls.append(str(chat.get("id") or ""))
        return chat

    monkeypatch.setattr(conversation_store, "hydrate_canonical_record", _record_hydration)
    # Exercise the real runtime-index builder: it performs the single required
    # canonical hydration before constructing compatibility projections.
    monkeypatch.setattr(main, "hydrate_chat_identity", lambda *_args: None)
    monkeypatch.setattr(main, "snapshot_chat_identity", lambda *_args: None)

    main._supabase_load_saved_chats()

    assert repository.list_ids_calls == 1
    assert [len(batch) for batch in repository.batches] == [32, 19]
    assert len(hydration_calls) == len(conversation_ids)
    assert hydration_calls == conversation_ids
    metrics = main._startup_phase_snapshot(fake_streamlit.session_state)
    assert metrics["phases"]["saved_history_id_listing"]["attempts"] == 1
    assert metrics["phases"]["saved_history_snapshot_batch_load"]["attempts"] == 2
    assert metrics["phases"]["saved_history_chat_hydration"]["attempts"] == 2
    assert metrics["phases"]["saved_history_session_merge"]["attempts"] == 1
    assert [chat["conversation_id"] for chat in fake_streamlit.session_state["chats"]] == conversation_ids
    assert fake_streamlit.session_state["active_chat_id"] == conversation_ids[0]
    assert fake_streamlit.session_state["_supabase_history_loaded_subject"] == owner.subject


def test_browser_startup_milestone_observer_coalesces_dom_reads_per_animation_frame():
    """The diagnostic observer must not rescan the room for every DOM mutation batch."""
    source = (ROOT / "main.py").read_text(encoding="utf-8")
    observer_start = source.index("const captureComposerDomInsertionMilestones = () => {")
    observer_end = source.index(
        "if (telemetry.first_contentful_paint_ms === null && host.PerformanceObserver)",
        observer_start,
    )
    observer = source[observer_start:observer_end]

    assert "let milestoneCaptureFrame = null;" in observer
    assert "const scheduleVisibleMilestoneCapture = () => {" in observer
    assert "if (milestoneCaptureFrame !== null) return;" in observer
    assert "milestoneCaptureFrame = host.requestAnimationFrame(() => {" in observer
    assert "captureVisibleMilestones(\"OBSERVED_AFTER_OBSERVER\");" in observer
    assert "milestoneObserver = new host.MutationObserver(() => {" in observer
    assert "captureComposerDomInsertionMilestones();" in observer
    assert "scheduleVisibleMilestoneCapture();" in observer
    assert "milestoneObserver.observe(doc.documentElement, {" in observer
    assert "childList: true" in observer
    assert "subtree: true" in observer
    assert "characterData: true" in observer
    assert "host.cancelAnimationFrame(milestoneCaptureFrame);" in observer
    assert "telemetry[field[0]] = \"NOT_OBSERVED\";" in observer
    assert "composer_panel_dom_inserted_after_navigation_ms" in observer
    assert "composer_textarea_widget_dom_inserted_after_navigation_ms" in observer
    assert "composer_native_textarea_dom_inserted_after_navigation_ms" in observer
    assert "composer_send_button_dom_inserted_after_navigation_ms" in observer
    assert "new host.PerformanceObserver((list) => {" in observer
    assert 'longTaskObserver.observe({type: "longtask", buffered: true});' in observer
    assert "if (longTaskEntries.length < 128)" in observer
    assert "long_task_entries_truncated" in observer
    assert "entry.name" not in observer
    assert "entry.attribution" not in observer
    assert "textContent" not in observer
    assert ".value" not in observer



def test_browser_startup_copy_exports_long_task_aggregates_without_raw_entries():
    """Copied diagnostics expose only bounded timing aggregates, never raw entry objects."""
    source = (ROOT / "main.py").read_text(encoding="utf-8")
    copy_start = source.index('"browserTelemetry = {"')
    copy_end = source.index('"return payload + String.fromCharCode(10)', copy_start)
    projection = source[copy_start:copy_end]

    assert '"long_task_observer_status:' in projection
    assert '"long_task_entry_count:' in projection
    assert '"long_task_total_duration_ms:' in projection
    assert '"long_task_max_duration_ms:' in projection
    assert '"composer_wait_long_task_count:' in projection
    assert '"composer_wait_long_task_total_ms:' in projection
    assert '"composer_wait_long_task_max_ms:' in projection
    assert '"long_task_entries:' not in projection
    assert '"start_ms:' not in projection
    assert '"duration_ms:' not in projection
    assert '"attribution' not in projection



def test_runtime_diagnostics_build_telemetry_preserves_identity_and_integrity_checks(monkeypatch):
    """The extra timing line is additive; the original identity projection remains intact."""
    commit_sha = "a91f187e8ea1c25e619ae1aa2bbdfb631f4215a6"
    public_identity = {
        "schema": "ai-council-public-runtime-identity/v1",
        "result": "PASS",
        "source_bundle_complete": True,
        "observed_git_commit_sha": commit_sha,
        "observed_git_commit_source": "git_rev_parse_HEAD",
        "public_runtime_probe_module_sha256": "b" * 64,
        "source_bundle_sha256": "c" * 64,
    }
    attestation = {
        "observed_git_commit_sha": commit_sha,
        "observed_git_commit_source": "git_rev_parse_HEAD",
        "source_bundle_complete": True,
        "source_bundle_sha256": "c" * 64,
        "process_started_at_utc": "2026-12-21T17:00:00.000Z",
        "main_module_import_started_at_utc": "2026-12-21T17:00:06.000Z",
        "main_module_ready_at_utc": "2026-12-21T17:00:07.000Z",
        "app_script_execution_started_at_utc": "2026-12-21T17:00:08.000Z",
        "startup_phase_metrics": {
            "schema": "ai-council-startup-phase-telemetry/v2",
            "script_run_count": 1,
            "phases": {},
        },
    }
    calls = []
    monkeypatch.setattr(
        main,
        "build_public_runtime_identity",
        lambda: calls.append("build") or public_identity,
    )

    payload = main._build_runtime_diagnostics_payload(
        commit_sha,
        "git_rev_parse_HEAD",
        True,
        "process diagnostic",
        {
            "gate": "PASS",
            "observed": {"provider_core": "V22.1-HOTFIX123.2"},
            "runtime_matches_frozen_identity": True,
        },
        attestation,
    )

    lines = payload.splitlines()
    identity_line = lines[-1]
    telemetry_marker = " · Runtime diagnostics build telemetry JSON: "
    telemetry_line = next(line for line in lines if telemetry_marker in line)
    identity = json.loads(identity_line.split(": ", 1)[1])
    telemetry = json.loads(telemetry_line.split(telemetry_marker, 1)[1])

    assert calls == ["build"]
    assert identity["observed_git_commit_sha"] == commit_sha
    assert identity["source_bundle_sha256"] == "c" * 64
    assert identity["public_runtime_probe_result"] == "PASS"
    assert identity["public_runtime_probe_module_sha256"] == "b" * 64
    assert identity["startup_phase_metrics"] == attestation["startup_phase_metrics"]
    assert telemetry["schema"] == "ai-council-runtime-diagnostics-build-telemetry/v1"
    assert telemetry["status"] == "COMPLETED"
    assert telemetry["public_runtime_identity_build_status"] == "COMPLETED"
    assert telemetry["identity_validation_status"] == "PASS"
    assert telemetry["integrity_checks_skipped"] is False
    for field in (
        "total_build_seconds",
        "public_runtime_identity_build_seconds",
        "identity_validation_seconds",
        "payload_assembly_seconds",
    ):
        assert isinstance(telemetry[field], (int, float))
        assert telemetry[field] >= 0
    # Preserve the legacy five-newline report shape and keep identity JSON last.
    assert len(lines) == 6
    assert lines[:4] == [
        f"Runtime checkout commit: {commit_sha}",
        "المصدر: git_rev_parse_HEAD · الفرع المرجعي: gitops-v0.4-final.",
        "process diagnostic",
        "HOTFIX123 Release Identity Gate: PASS • Frozen Provider=V22.1-HOTFIX123.2 • Runtime Match=True",
    ]
    assert lines[4].startswith(
        "V26.3: Authoritative Conversation Persistence · Message→Request→Round Chain · HOTFIX145 Core Preserved"
    )
    assert telemetry_marker in lines[4]
    assert identity_line.startswith("Runtime source identity JSON: ")


def test_runtime_diagnostics_build_failure_remains_fail_closed_and_timed(monkeypatch):
    commit_sha = "a91f187e8ea1c25e619ae1aa2bbdfb631f4215a6"
    monkeypatch.setattr(
        main,
        "build_public_runtime_identity",
        lambda: (_ for _ in ()).throw(OSError("diagnostic read failed")),
    )
    payload = main._build_runtime_diagnostics_payload(
        commit_sha,
        "git_rev_parse_HEAD",
        True,
        "process diagnostic",
        {"gate": "PASS", "observed": {}, "runtime_matches_frozen_identity": True},
        {
            "observed_git_commit_sha": commit_sha,
            "observed_git_commit_source": "git_rev_parse_HEAD",
            "source_bundle_complete": True,
            "source_bundle_sha256": "c" * 64,
        },
    )
    lines = payload.splitlines()
    telemetry_marker = " · Runtime diagnostics build telemetry JSON: "
    telemetry_line = next(line for line in lines if telemetry_marker in line)
    telemetry = json.loads(telemetry_line.split(telemetry_marker, 1)[1])
    identity_line = lines[-1]
    identity = json.loads(identity_line.split(": ", 1)[1])

    assert telemetry["public_runtime_identity_build_status"] == "ERROR"
    assert telemetry["identity_validation_status"] == "NOT_PROVEN"
    assert telemetry["integrity_checks_skipped"] is False
    assert identity["public_runtime_probe_result"] == "NOT_PROVEN"
    assert identity["public_runtime_probe_matches_runtime_attestation"] is False


def test_runtime_diagnostics_browser_timing_is_click_gated_and_exports_only_safe_fields():
    source = (ROOT / "main.py").read_text(encoding="utf-8")
    observer_start = source.index(
        "// Advanced Runtime diagnostics are observed only after an explicit expander click."
    )
    observer_end = source.index(
        "// Preserve the first navigation's measurements across Streamlit",
        observer_start,
    )
    observer = source[observer_start:observer_end]

    assert "doc.addEventListener(\"click\"" in observer
    assert ".st-key-council_lazy_runtime_diagnostics" in observer
    assert "details.open" in observer
    assert "new host.MutationObserver(check)" in observer
    assert 'attributeFilter: ["open", "data-generation"]' in observer
    assert 'host.setTimeout(() => finish("TIMEOUT"), 30000)' in observer
    assert 'finish("CONTROL_VISIBLE")' in observer
    assert "getClientRects().length > 0" in observer
    for forbidden in (
        "document.cookie",
        "localStorage",
        "sessionStorage",
        "fetch(",
        "XMLHttpRequest",
        ".value",
        "textContent",
        "innerText",
        "entry.name",
        "entry.attribution",
    ):
        assert forbidden.lower() not in observer.lower()

    assert "data-generation='{runtime_diagnostics_render_token}'" in source
    copy_start = source.index('"let runtimeDiagnosticsBrowserTelemetry =')
    copy_end = source.index('"let browserTelemetry =', copy_start)
    projection = source[copy_start:copy_end]
    assert "window.__aiCouncilRuntimeDiagnosticsTelemetry" in projection
    assert "JSON.stringify(candidate)" not in projection
    for field in (
        "attempts:",
        "last_status:",
        "last_click_to_expander_open_ms:",
        "last_click_to_copy_control_visible_ms:",
    ):
        assert field in projection
    assert "Runtime diagnostics browser telemetry JSON:" in source


def test_startup_module_handoff_reports_wall_and_same_thread_cpu_separately():
    result = main._startup_module_handoff_diagnostics(
        module_ready_monotonic=10.0,
        module_ready_thread_id=123,
        module_ready_thread_cpu_seconds=5.0,
        module_ready_process_cpu_seconds=20.0,
        run_app_started_monotonic=54.171,
        run_app_thread_id=123,
        run_app_thread_cpu_seconds=5.03,
        run_app_process_cpu_seconds=20.2,
    )

    assert result == {
        "schema": "ai-council-startup-module-handoff/v1",
        "status": "SAME_THREAD_MEASURED",
        "wall_seconds": 44.171,
        "same_thread": True,
        "thread_cpu_seconds": 0.03,
        "process_cpu_seconds": 0.2,
    }


def test_startup_module_handoff_does_not_compare_cpu_clocks_across_threads():
    result = main._startup_module_handoff_diagnostics(
        module_ready_monotonic=10.0,
        module_ready_thread_id=123,
        module_ready_thread_cpu_seconds=5.0,
        module_ready_process_cpu_seconds=20.0,
        run_app_started_monotonic=54.171,
        run_app_thread_id=456,
        run_app_thread_cpu_seconds=0.03,
        run_app_process_cpu_seconds=20.25,
    )

    assert result["status"] == "THREAD_CHANGED"
    assert result["wall_seconds"] == 44.171
    assert result["same_thread"] is False
    assert result["thread_cpu_seconds"] is None
    assert result["process_cpu_seconds"] == 0.25


def test_startup_module_handoff_fails_closed_when_clocks_are_unavailable_or_reversed():
    unavailable = main._startup_module_handoff_diagnostics(
        module_ready_monotonic=10.0,
        module_ready_thread_id=None,
        module_ready_thread_cpu_seconds=None,
        module_ready_process_cpu_seconds=20.0,
        run_app_started_monotonic=54.171,
        run_app_thread_id=456,
        run_app_thread_cpu_seconds=0.03,
        run_app_process_cpu_seconds=20.25,
    )
    reversed_clock = main._startup_module_handoff_diagnostics(
        module_ready_monotonic=54.171,
        module_ready_thread_id=123,
        module_ready_thread_cpu_seconds=5.0,
        module_ready_process_cpu_seconds=20.25,
        run_app_started_monotonic=10.0,
        run_app_thread_id=123,
        run_app_thread_cpu_seconds=5.03,
        run_app_process_cpu_seconds=20.0,
    )

    assert unavailable["status"] == "THREAD_ID_UNAVAILABLE"
    assert unavailable["same_thread"] is None
    assert unavailable["thread_cpu_seconds"] is None
    assert reversed_clock["status"] == "NOT_PROVEN"
    assert reversed_clock["wall_seconds"] is None
    assert reversed_clock["process_cpu_seconds"] is None


def test_first_module_handoff_is_preserved_across_auth_blocked_reruns():
    state = {}
    main._startup_phase_begin_run(
        state,
        "2027-01-01T02:00:00.000Z",
        module_ready_monotonic=10.0,
        run_entry_monotonic=54.171,
    )
    first = {
        "schema": "ai-council-startup-module-handoff/v1",
        "status": "SAME_THREAD_MEASURED",
        "wall_seconds": 44.171,
        "same_thread": True,
        "thread_cpu_seconds": 0.03,
        "process_cpu_seconds": 0.2,
    }
    assert main._startup_phase_first_module_handoff(state, first) == first
    main._startup_phase_finish_run(state, "AUTH_BLOCKED")

    main._startup_phase_begin_run(
        state,
        "2027-01-01T02:00:02.000Z",
        module_ready_monotonic=55.0,
        run_entry_monotonic=55.002,
    )
    later = {
        "schema": "ai-council-startup-module-handoff/v1",
        "status": "SAME_THREAD_MEASURED",
        "wall_seconds": 0.002,
        "same_thread": True,
        "thread_cpu_seconds": 0.001,
        "process_cpu_seconds": 0.001,
    }

    assert main._startup_phase_first_module_handoff(state, later) == first
    assert (
        state[main._STARTUP_PHASE_METRICS_KEY]["first_module_handoff_diagnostics"]
        == first
    )


def test_first_module_handoff_does_not_replace_missing_first_run_evidence():
    state = {}
    main._startup_phase_begin_run(
        state,
        "2027-01-01T02:00:00.000Z",
        module_ready_monotonic=10.0,
        run_entry_monotonic=10.1,
    )
    main._startup_phase_finish_run(state, "AUTH_BLOCKED")
    main._startup_phase_begin_run(
        state,
        "2027-01-01T02:00:02.000Z",
        module_ready_monotonic=55.0,
        run_entry_monotonic=55.002,
    )

    later = {
        "schema": "ai-council-startup-module-handoff/v1",
        "status": "SAME_THREAD_MEASURED",
        "wall_seconds": 0.002,
        "same_thread": True,
        "thread_cpu_seconds": 0.001,
        "process_cpu_seconds": 0.001,
    }
    result = main._startup_phase_first_module_handoff(state, later)

    assert result["status"] == "NOT_PROVEN"
    assert result["wall_seconds"] is None
    assert "first_module_handoff_diagnostics" not in state[main._STARTUP_PHASE_METRICS_KEY]

def test_long_animation_frame_telemetry_is_optional_bounded_and_privacy_safe():
    source = (ROOT / "main.py").read_text(encoding="utf-8")
    shell_start = source.index("def _render_global_shell_policy() -> None:")
    shell_end = source.index("\n\n_STARTUP_PHASE_METRICS_KEY", shell_start)
    shell = source[shell_start:shell_end]

    assert 'schema: "ai-council-browser-startup-telemetry/v5"' in shell
    assert 'schema: "ai-council-long-animation-frame-telemetry/v1"' in shell
    assert 'supportedEntryTypes.includes("long-animation-frame")' in shell
    assert 'observe({type:"long-animation-frame",buffered:true})' in shell
    assert "const maxScriptsPerFrame = 64" in shell
    assert "loafObserver?.disconnect()" in shell
    assert "let loafObserver = null;\n                  try {" in shell
    assert "Object.prototype.hasOwnProperty.call(invokerTypeKeys,rawInvokerType)" in shell
    assert "},15000)" in shell
    assert 'observer_status = "UNSUPPORTED"' in shell
    assert "scriptEntry.invokerType" in shell
    assert "scriptEntry.windowAttribution" in shell
    assert "scriptEntry.forcedStyleAndLayoutDuration" in shell
    assert "script_entries_truncated" in shell

    observer_start = shell.index("// Optional Long Animation Frames diagnostics.")
    observer_end = shell.index("          } catch (_error) {}", observer_start)
    observer = shell[observer_start:observer_end]
    for forbidden in (
        "sourceURL",
        "sourceFunctionName",
        "scriptEntry.invoker;",
        "scriptEntry.window;",
        "scriptEntry.toJSON",
        "localStorage",
        "sessionStorage",
        "navigator",
        "textContent",
        "innerText",
        "host.__aiCouncilStartupLoafEntries",
    ):
        assert forbidden not in observer

    copy_start = source.index("const getCopyPayload = () => {")
    copy_end = source.index("const copyWithFallback = async () => {", copy_start)
    copy_projection = source[copy_start:copy_end]
    assert '"long_animation_frame_telemetry: (() => {"' in copy_projection
    assert "ai-council-long-animation-frame-telemetry/v1" in copy_projection
    assert "sourceURL" not in copy_projection
    assert "sourceFunctionName" not in copy_projection
    assert "JSON.stringify(loaf" not in copy_projection


def test_long_animation_frame_zero_render_start_is_not_counted_as_rendering_time():
    source = (ROOT / "main.py").read_text(encoding="utf-8")
    shell_start = source.index("def _render_global_shell_policy() -> None:")
    shell_end = source.index("\n\n_STARTUP_PHASE_METRICS_KEY", shell_start)
    shell = source[shell_start:shell_end]
    observer_start = shell.index("// Optional Long Animation Frames diagnostics.")
    observer_end = shell.index("          } catch (_error) {}", observer_start)
    observer = shell[observer_start:observer_end]

    phase_start = observer.index("const renderStart = finiteTiming(frameEntry.renderStart);")
    phase_end = observer.index("const scriptEntries = Array.isArray(frameEntry.scripts)", phase_start)
    phase_logic = observer[phase_start:phase_end]
    non_render_branch = phase_logic.split("} else if (", 1)[0]

    # W3C defines renderStart === 0 as a LoAF with no rendering update.
    # It contributes the full frame duration to work, and zero to render time.
    assert "if (renderStart === 0)" in phase_logic
    assert 'addDuration("pre_render_phase_total_ms", frameDuration);' in non_render_branch
    assert 'addDuration("render_phase_total_ms",' not in non_render_branch
    assert "renderStart >= frameStart" in phase_logic
    assert "renderStart <= frameEnd" in phase_logic
    assert 'addDuration("render_phase_total_ms", Math.max(0, frameEnd - renderStart));' in phase_logic
