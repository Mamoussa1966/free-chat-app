from __future__ import annotations

import copy

from council_auditor_seat import AuditorSeat
import main


def test_auditor_observes_live_preview_and_completed_answer_without_mutation():
    source = {
        "request_id": "live-auditor-req", "round": 1, "seat": "groq_cloud",
        "name": "Groq Cloud", "executed_model": "free-model", "status": "SUCCESS",
        "content": "The answer is 42.", "provider_finish_reason": "stop",
        "generation_termination_status": "COMPLETED",
    }
    original = copy.deepcopy(source)
    auditor = AuditorSeat("live-auditor-req", 1, "What is the answer?", [{"seat_key": "groq_cloud", "provider": "Groq Cloud"}])
    auditor.observe_stream("groq_cloud", "The answer", model="free-model", round_no=1)
    live = auditor.snapshot()
    assert live["participants"][0]["status"] == "STREAMING"
    assert live["participants"][0]["content"] == "The answer"
    auditor.observe_stream("groq_cloud", "The answer is 42.", model="free-model", round_no=1)
    auditor.observe_result(source)
    final = auditor.snapshot()
    assert source == original
    assert final["status"] == "COMPLETED"
    assert final["participants"][0]["content"] == source["content"]
    assert final["additional_model_calls"] == 0
    assert final["network_requests"] == 0
    assert final["participant_outputs_modified"] is False
    assert final["chairman_coupled"] is False
    assert "The answer is 42." in final["summary"]


def test_auditor_preserves_failed_stream_as_unconfirmed_preview():
    auditor = AuditorSeat("live-auditor-fail", 1, "Explain.", [{"seat_key": "cloudflare_workers_ai", "provider": "Cloudflare"}])
    auditor.observe_stream("cloudflare_workers_ai", "partial text", model="@cf/free-model")
    auditor.observe_result({
        "request_id": "live-auditor-fail", "round": 1, "seat": "cloudflare_workers_ai",
        "name": "Cloudflare", "status": "FAILED", "content": "",
    })
    row = auditor.snapshot()["participants"][0]
    assert row["content"] == "partial text"
    assert row["partial_unconfirmed"] is True


def test_auditor_starts_with_only_the_reserved_round_and_adds_later_rounds_on_real_events():
    auditor = AuditorSeat(
        "single-request", 3, "Explain.",
        [{"seat_key": "gemini", "provider": "Gemini"}, {"seat_key": "groq_cloud", "provider": "Groq"}],
    )
    initial = auditor.snapshot()
    assert initial["participant_count"] == 2
    assert initial["round_count"] == 1
    assert initial["observed_rounds"] == [3]
    assert {row["round"] for row in initial["participants"]} == {3}

    # A later Round appears only when the council actually emits an event for it.
    auditor.observe_stream("gemini", "Round four answer.", round_no=4)
    snapshot = auditor.snapshot()
    assert snapshot["participant_count"] == 3
    assert snapshot["round_count"] == 2
    assert snapshot["observed_rounds"] == [3, 4]
    assert [row for row in snapshot["participants"] if row["round"] == 4][0]["status"] == "STREAMING"
    assert "Round four answer." in snapshot["summary"]
    assert not any(row["round"] == 4 and row["seat_key"] == "groq_cloud" for row in snapshot["participants"])


def test_saved_auditor_is_rebuilt_from_canonical_request_results_after_session_reset():
    request = {
        "request_id": "restored-auditor-request",
        "canonical_round_base": 4,
        "selected_seat_keys": ["deepseek", "custom_agent"],
        "state": "COMPLETED",
        "results": [
            {
                "request_id": "restored-auditor-request", "round": 4,
                "seat": "deepseek", "name": "DeepSeek", "status": "API_ERROR",
                "executed_model": "deepseek-flash", "content": "",
            },
            {
                "request_id": "restored-auditor-request", "round": 4,
                "seat": "custom_agent", "name": "Custom Agent", "status": "SUCCESS",
                "executed_model": "custom-model", "content": "Persisted final answer.",
            },
        ],
    }
    chat = {"conversation_id": "conversation-1", "session_id": "session-2"}
    report = main._auditor_report_from_request_record(request, chat)
    assert report["request_id"] == "restored-auditor-request"
    assert report["round"] == 4
    assert report["restored_from_persisted_request"] is True
    assert report["conversation_id"] == "conversation-1"
    assert report["session_id"] == "session-2"
    assert report["participant_count"] == 2
    assert report["completed_count"] == 2
    rows = {row["seat_key"]: row for row in report["participants"]}
    assert rows["deepseek"]["status"] == "API_ERROR"
    assert rows["custom_agent"]["status"] == "SUCCESS"
    assert rows["custom_agent"]["content"] == "Persisted final answer."
    assert report["additional_model_calls"] == 0
    assert report["network_requests"] == 0


def test_saved_auditor_renderer_does_not_depend_on_streamlit_session_state(monkeypatch):
    request = {
        "request_id": "renderer-restore-request",
        "canonical_round_base": 1,
        "selected_seat_keys": ["deepseek", "custom_agent"],
        "state": "COMPLETED",
        "results": [
            {
                "request_id": "renderer-restore-request", "round": 1,
                "seat": "deepseek", "name": "DeepSeek", "status": "API_ERROR", "content": "",
            },
            {
                "request_id": "renderer-restore-request", "round": 1,
                "seat": "custom_agent", "name": "Custom Agent", "status": "SUCCESS",
                "content": "Persisted after the mobile tab resumed.",
            },
        ],
    }
    rendered = []
    monkeypatch.setattr(main, "_render_auditor_panel", rendered.append)
    chat = {
        "conversation_id": "mobile-conversation",
        "session_id": "mobile-session",
        "request_records": [request],
    }

    # The renderer receives only the restored conversation record; no old
    # st.session_state Auditor object exists or is required.
    main._render_saved_auditor_report(chat)

    assert len(rendered) == 1
    assert rendered[0]["request_id"] == "renderer-restore-request"
    assert rendered[0]["restored_from_persisted_request"] is True
    assert "Persisted after the mobile tab resumed." in rendered[0]["summary"]


def test_saved_auditor_can_restore_running_request_with_pending_selected_seats():
    request = {
        "request_id": "restored-running-request",
        "canonical_round_base": 2,
        "selected_seat_keys": ["groq_cloud", "cloudflare_workers_ai"],
        "state": "RUNNING",
        "results": [
            {
                "request_id": "restored-running-request", "round": 2,
                "seat": "groq_cloud", "name": "Groq Cloud", "status": "SUCCESS",
                "executed_model": "free-model", "content": "Saved partial request result.",
            },
        ],
    }
    report = main._auditor_report_from_request_record(request, {"conversation_id": "c", "session_id": "s"})
    rows = {row["seat_key"]: row for row in report["participants"]}
    assert report["status"] == "OBSERVING"
    assert rows["groq_cloud"]["content"] == "Saved partial request result."
    assert rows["cloudflare_workers_ai"]["status"] == "PENDING"


def test_auditor_observes_deepseek_and_dynamic_registry_seats_without_special_cases():
    selected = [
        {"seat_key": "deepseek", "provider": "DeepSeek"},
        {"seat_key": "custom_agent", "provider": "Custom Agent"},
    ]
    auditor = AuditorSeat("registry-request", 1, "Compare the answers.", selected)
    original_deepseek = {
        "request_id": "registry-request", "round": 1, "seat": "deepseek",
        "name": "DeepSeek", "executed_model": "deepseek-flash",
        "status": "SUCCESS", "content": "DeepSeek final answer.",
    }
    original_custom = {
        "request_id": "registry-request", "round": 1, "seat": "custom_agent",
        "name": "Custom Agent", "executed_model": "custom-model",
        "status": "SUCCESS", "content": "Custom final answer.",
    }
    before = copy.deepcopy([original_deepseek, original_custom])
    auditor.observe_stream("deepseek", "DeepSeek partial", model="deepseek-flash")
    auditor.observe_result(original_deepseek)
    auditor.observe_result(original_custom)
    snapshot = auditor.snapshot()
    assert [row["seat_key"] for row in snapshot["participants"]] == ["deepseek", "custom_agent"]
    assert [row["status"] for row in snapshot["participants"]] == ["SUCCESS", "SUCCESS"]
    assert "DeepSeek final answer." in snapshot["summary"]
    assert "Custom final answer." in snapshot["summary"]
    assert [original_deepseek, original_custom] == before
    assert snapshot["additional_model_calls"] == 0
    assert snapshot["network_requests"] == 0
    assert snapshot["participant_outputs_modified"] is False


def test_auditor_completes_for_one_selected_participant_without_chairman_gate():
    source = {
        "request_id": "single-participant-auditor",
        "round": 1,
        "seat": "groq_cloud",
        "name": "Groq Cloud",
        "executed_model": "openai/gpt-oss-120b",
        "status": "SUCCESS",
        "content": "One participant response is enough for Auditor observation.",
        "generation_termination_status": "COMPLETED",
    }
    original = copy.deepcopy(source)
    auditor = AuditorSeat(
        "single-participant-auditor",
        1,
        "Observe the one selected participant.",
        [{"seat_key": "groq_cloud", "provider": "Groq Cloud"}],
    )

    auditor.observe_result(source)
    snapshot = auditor.snapshot()

    assert snapshot["status"] == "COMPLETED"
    assert snapshot["participant_count"] == 1
    assert snapshot["completed_count"] == 1
    assert snapshot["chairman_coupled"] is False
    assert snapshot["additional_model_calls"] == 0
    assert snapshot["network_requests"] == 0
    assert snapshot["participant_outputs_modified"] is False
    assert source == original
