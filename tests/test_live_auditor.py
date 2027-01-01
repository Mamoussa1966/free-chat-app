from __future__ import annotations

import json
import queue
from types import SimpleNamespace

import live_auditor


def _rows(request_id="live-auditor-request"):
    return [
        {
            "request_id": request_id,
            "round": 1,
            "seat": "groq_cloud",
            "name": "Groq Cloud",
            "status": "SUCCESS",
            "model": "openai/gpt-oss-120b",
            "executed_model": "openai/gpt-oss-120b",
            "content": "التيار 10 أمبير والزمن 2 ساعة؛ الشحنة 20 أمبير·ساعة.",
        },
        {
            "request_id": request_id,
            "round": 1,
            "seat": "cloudflare_workers_ai",
            "name": "Cloudflare Workers AI",
            "status": "SUCCESS",
            "model": "@cf/google/gemma-4-26b-a4b-it",
            "executed_model": "@cf/google/gemma-4-26b-a4b-it",
            "content": "عند تيار 10 A لمدة ساعتين تكون الشحنة 20 Ah.",
        },
        {
            "request_id": request_id,
            "round": 1,
            "seat": "deepseek",
            "name": "DeepSeek",
            "status": "FAILED",
            "model": "deepseek-flash",
            "executed_model": "",
            "content": "",
            "classification": "NO_RESPONSE",
        },
    ]


def _setup_free_gemini(monkeypatch):
    monkeypatch.setattr(
        live_auditor,
        "get_seats",
        lambda: [SimpleNamespace(key="gemini")],
    )
    monkeypatch.setattr(
        live_auditor,
        "gemini_free_tier_is_confirmed",
        lambda *, api_key: True,
    )
    monkeypatch.setattr(
        live_auditor,
        "get_model_candidates_for_dispatch",
        lambda seat: ("gemini-3.8-flash",),
    )


def test_live_auditor_refreshes_one_stateless_summary_per_saved_participant(monkeypatch):
    _setup_free_gemini(monkeypatch)
    calls = []
    progress = []
    completed = []

    def fake_stream(**kwargs):
        calls.append(kwargs)
        snapshot = json.loads(kwargs["user_input"])
        text = f"تقرير محدث للمصادر: {len(snapshot['participant_responses'])}"
        kwargs["on_text_delta"](text)
        return {
            "interaction_id": "",
            "model": kwargs["model"],
            "text": text,
            "status": "COMPLETED",
            "usage": {"total_tokens": 80},
            "latency_seconds": 0.2,
            "http_status": 200,
        }

    monkeypatch.setattr(live_auditor, "stream_gemini_interaction", fake_stream)
    events = queue.Queue()
    rows = _rows()
    for index, row in enumerate(rows, start=1):
        events.put({
            "type": "PARTICIPANT_RESULT",
            "result": row,
            "completed_count": index,
            "selected_count": len(rows),
            "is_last": index == len(rows),
        })

    result = live_auditor.run_live_auditor_session(
        events=events,
        user_prompt="احسب الشحنة الكهربائية وراجع اختلاف الوحدات.",
        request_id="live-auditor-request",
        round_no=1,
        credentials={"gemini": "synthetic-free-key"},
        on_progress=progress.append,
        on_complete=completed.append,
    )

    assert result["status"] == "FINAL_READY"
    assert result["final_snapshot_received"] is True
    assert result["source_count"] == 3
    assert result["update_count"] == 3
    assert result["model_calls"] == 3
    assert result["model"] == "gemini-3.8-flash"
    assert result["summary"] == "تقرير محدث للمصادر: 3"
    assert [len(json.loads(call["user_input"])["participant_responses"]) for call in calls] == [1, 2, 3]
    assert all(call["store"] is False for call in calls)
    assert all(call["previous_interaction_id"] == "" for call in calls)
    assert all(call["response_schema"] is None for call in calls)
    assert all(call["max_output_tokens"] is None for call in calls)
    assert all(call["thinking_level"] is None for call in calls)
    assert all(call["timeout_seconds"] == 600.0 for call in calls)
    assert all("response_format" not in call for call in calls)
    assert progress[-1]["status"] == "FINAL_READY"
    assert completed[0]["final_snapshot_received"] is True
    # The Auditor sees redacted/safe source copies only; its input does not create
    # new participant records or alter the source rows supplied by the orchestrator.
    assert json.loads(calls[2]["user_input"])["participant_responses"][2]["status"] == "FAILED"


def test_live_auditor_is_independent_of_chairman_and_accepts_one_source(monkeypatch):
    _setup_free_gemini(monkeypatch)
    calls = []

    def fake_stream(**kwargs):
        calls.append(kwargs)
        kwargs["on_text_delta"]("ملاحظة تدقيقية أولية.")
        return {
            "interaction_id": "",
            "model": kwargs["model"],
            "text": "ملاحظة تدقيقية أولية.",
            "status": "COMPLETED",
            "usage": {},
            "latency_seconds": 0.1,
        }

    monkeypatch.setattr(live_auditor, "stream_gemini_interaction", fake_stream)
    events = queue.Queue()
    row = _rows()[0]
    events.put({
        "type": "PARTICIPANT_RESULT",
        "result": row,
        "completed_count": 1,
        "selected_count": 1,
        "is_last": True,
    })
    result = live_auditor.run_live_auditor_session(
        events=events,
        user_prompt="راجع الحساب.",
        request_id="live-auditor-request",
        round_no=1,
        credentials={"gemini": "synthetic-free-key"},
    )

    assert result["status"] == "FINAL_READY"
    assert result["source_count"] == 1
    assert result["model_calls"] == 1
    assert len(calls) == 1


def test_live_auditor_fails_closed_when_gemini_free_attestation_is_not_confirmed(monkeypatch):
    monkeypatch.setattr(
        live_auditor,
        "get_seats",
        lambda: [SimpleNamespace(key="gemini")],
    )
    monkeypatch.setattr(
        live_auditor,
        "gemini_free_tier_is_confirmed",
        lambda *, api_key: False,
    )
    calls = []
    monkeypatch.setattr(
        live_auditor,
        "stream_gemini_interaction",
        lambda **kwargs: calls.append(kwargs),
    )
    progress = []
    completed = []
    result = live_auditor.run_live_auditor_session(
        events=queue.Queue(),
        user_prompt="task",
        request_id="live-auditor-request",
        round_no=1,
        credentials={"gemini": "synthetic-key"},
        on_progress=progress.append,
        on_complete=completed.append,
    )

    assert result["status"] == "BLOCKED_ZERO_COST_POLICY"
    assert result["last_error_class"] == "GEMINI_FREE_TIER_ATTESTATION_FAILED"
    assert calls == []
    assert progress[-1]["status"] == "BLOCKED_ZERO_COST_POLICY"
    assert completed[0]["status"] == "BLOCKED_ZERO_COST_POLICY"


def test_live_auditor_never_replays_an_ambiguous_provider_request(monkeypatch):
    _setup_free_gemini(monkeypatch)
    from chairman_interactions import GeminiInteractionError

    calls = []

    def fail_ambiguous(**kwargs):
        calls.append(kwargs)
        raise GeminiInteractionError(
            "synthetic ambiguous transport",
            error_class="NETWORK_ERROR",
            request_may_have_run=True,
        )

    monkeypatch.setattr(live_auditor, "stream_gemini_interaction", fail_ambiguous)
    events = queue.Queue()
    events.put({
        "type": "PARTICIPANT_RESULT",
        "result": _rows()[0],
        "completed_count": 1,
        "selected_count": 1,
        "is_last": True,
    })
    events.put({"type": "STOP"})
    progress = []
    result = live_auditor.run_live_auditor_session(
        events=events,
        user_prompt="task",
        request_id="live-auditor-request",
        round_no=1,
        credentials={"gemini": "synthetic-free-key"},
        on_progress=progress.append,
    )

    assert len(calls) == 1
    assert result["status"] == "FAILED"
    assert result["last_error_class"] == "NETWORK_ERROR"
    assert result["summary"] == ""
    assert progress[-1]["status"] == "FAILED"
