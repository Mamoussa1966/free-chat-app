from __future__ import annotations

import queue
from types import SimpleNamespace

import live_auditor


def _configure_free_gemini(monkeypatch):
    seat = SimpleNamespace(
        key="gemini",
        endpoint="https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
    )
    monkeypatch.setattr(live_auditor, "get_seats", lambda: [seat])
    monkeypatch.setattr(
        live_auditor, "gemini_free_tier_is_confirmed", lambda *, api_key: True
    )
    monkeypatch.setattr(
        live_auditor,
        "get_model_candidates_for_dispatch",
        lambda _seat: ("gemini-3.8-flash", "gemini-3.5-flash-lite"),
    )
    return seat


def _participant(request_id, seat, name, answer, *, round_no=1, status="SUCCESS"):
    return {
        "request_id": request_id,
        "round": round_no,
        "seat": seat,
        "name": name,
        "status": status,
        "model": "model-for-" + seat,
        "executed_model": "model-for-" + seat,
        "content": answer,
    }


def _event(request_id, row, completed, selected):
    return {
        "type": "PARTICIPANT_RESULT",
        "request_id": request_id,
        "round": 1,
        "result": row,
        "completed_count": completed,
        "selected_count": selected,
    }


def _response(text, model="gemini-3.8-flash-001"):
    return {
        "modelVersion": model,
        "candidates": [{"content": {"parts": [{"text": text}]}}],
    }


def test_auditor_updates_cumulative_summary_once_per_saved_participant(monkeypatch):
    _configure_free_gemini(monkeypatch)
    request_id = "auditor-request-1"
    events = queue.Queue()
    rows = [
        _participant(request_id, "groq_cloud", "Groq", "الحساب 20 أمبير·ساعة."),
        _participant(request_id, "cloudflare_workers_ai", "Cloudflare", "الشحنة 20 Ah."),
        _participant(request_id, "gemini", "Gemini", "القيمة الصحيحة 20 Ah."),
    ]
    for index, row in enumerate(rows, 1):
        events.put(_event(request_id, row, index, len(rows)))

    calls = []
    progress = []

    def fake_post(url, headers, payload, timeout=None, deadline=None, retries=0, **kwargs):
        calls.append((url, headers, payload, timeout, retries, kwargs))
        prompt = payload["contents"][0]["parts"][0]["text"]
        return _response(f"ملخص تراكمي رقم {len(calls)}")

    monkeypatch.setattr(live_auditor, "_post", fake_post)
    result = live_auditor.run_live_auditor(
        events=events,
        task="راجع حساب الشحنة.",
        request_id=request_id,
        credentials={"gemini": "synthetic-key"},
        expected_participants=3,
        on_progress=progress.append,
    )

    assert result["status"] == "FINAL_READY"
    assert result["final_snapshot_received"] is True
    assert result["source_count"] == 3
    assert result["update_count"] == 3
    assert result["model_calls"] == 3
    assert result["summary"] == "ملخص تراكمي رقم 3"
    assert [call[2]["contents"][0]["parts"][0]["text"].count("--- المشارك") for call in calls] == [1, 2, 3]
    assert all(call[0].endswith("/gemini-3.8-flash:generateContent") for call in calls)
    assert all(call[3] == 120.0 and call[4] == 0 for call in calls)
    assert all("generationConfig" not in call[2] for call in calls)
    assert all("responseJsonSchema" not in str(call[2]) for call in calls)
    assert all(
        "independent observer seat" in call[2]["systemInstruction"]["parts"][0]["text"]
        for call in calls
    )
    assert progress[-1]["status"] == "FINAL_READY"
    assert result["architecture"] == "INDEPENDENT_STATELESS_GENERATE_CONTENT"


def test_auditor_is_not_coupled_to_chairman_interactions_or_chairman_schema():
    from pathlib import Path

    source = Path(live_auditor.__file__).read_text(encoding="utf-8")
    assert "chairman_interactions" not in source
    assert "previous_interaction_id" not in source
    assert "response_schema" not in source
    assert "store=True" not in source
    assert "run_progressive_chairman_session" not in source
    assert "generateContent" in source
    assert "ordinary prose" in source


def test_auditor_fails_closed_when_gemini_free_tier_is_not_confirmed(monkeypatch):
    seat = _configure_free_gemini(monkeypatch)
    monkeypatch.setattr(
        live_auditor, "gemini_free_tier_is_confirmed", lambda *, api_key: False
    )
    calls = []
    monkeypatch.setattr(
        live_auditor,
        "_post",
        lambda *args, **kwargs: calls.append((args, kwargs)),
    )
    progress = []
    result = live_auditor.run_live_auditor(
        events=queue.Queue(),
        task="task",
        request_id="auditor-request-2",
        credentials={"gemini": "synthetic-key"},
        expected_participants=1,
        on_progress=progress.append,
    )
    assert result["status"] == "BLOCKED_ZERO_COST_POLICY"
    assert result["last_error_class"] == "GEMINI_FREE_TIER_NOT_CONFIRMED"
    assert calls == []
    assert progress[-1]["status"] == "BLOCKED_ZERO_COST_POLICY"


def test_auditor_preserves_last_good_summary_and_continues_after_one_failed_update(monkeypatch):
    _configure_free_gemini(monkeypatch)
    request_id = "auditor-request-3"
    events = queue.Queue()
    rows = [
        _participant(request_id, "groq_cloud", "Groq", "إجابة أولى."),
        _participant(request_id, "cloudflare_workers_ai", "Cloudflare", "إجابة ثانية."),
        _participant(request_id, "gemini", "Gemini", "إجابة ثالثة."),
    ]
    for index, row in enumerate(rows, 1):
        events.put(_event(request_id, row, index, 3))

    calls = []

    def fake_post(url, headers, payload, timeout=None, deadline=None, retries=0, **kwargs):
        calls.append(payload)
        if len(calls) == 2:
            raise live_auditor.ProviderError("synthetic failure", error_class="synthetic_failure")
        return _response(f"ملخص صالح {len(calls)}")

    monkeypatch.setattr(live_auditor, "_post", fake_post)
    result = live_auditor.run_live_auditor(
        events=events,
        task="قارن الإجابات.",
        request_id=request_id,
        credentials={"gemini": "synthetic-key"},
        expected_participants=3,
    )

    assert len(calls) == 3
    assert result["model_calls"] == 3
    assert result["update_count"] == 2
    assert result["summary"] == "ملخص صالح 3"
    assert result["status"] == "FINAL_READY"


def test_auditor_does_not_replay_failed_last_update_or_fallback_to_another_model(monkeypatch):
    _configure_free_gemini(monkeypatch)
    request_id = "auditor-request-4"
    events = queue.Queue()
    events.put(_event(
        request_id,
        _participant(request_id, "groq_cloud", "Groq", "إجابة واحدة."),
        1,
        1,
    ))
    calls = []

    def fail(*args, **kwargs):
        calls.append((args, kwargs))
        raise live_auditor.ProviderError("synthetic failure", error_class="synthetic_failure")

    monkeypatch.setattr(live_auditor, "_post", fail)
    result = live_auditor.run_live_auditor(
        events=events,
        task="لخص.",
        request_id=request_id,
        credentials={"gemini": "synthetic-key"},
        expected_participants=1,
    )

    assert len(calls) == 1
    assert result["model_calls"] == 1
    assert result["status"] == "NO_SUMMARY"
    assert result["last_error_class"] == "synthetic_failure"
    assert result["summary"] == ""


def test_auditor_marks_partial_if_request_stops_before_all_participants(monkeypatch):
    _configure_free_gemini(monkeypatch)
    request_id = "auditor-request-5"
    events = queue.Queue()
    events.put(_event(
        request_id,
        _participant(request_id, "groq_cloud", "Groq", "إجابة واحدة."),
        1,
        2,
    ))
    events.put({"type": "STOP"})
    monkeypatch.setattr(
        live_auditor,
        "_post",
        lambda *args, **kwargs: _response("ملخص جزئي"),
    )
    result = live_auditor.run_live_auditor(
        events=events,
        task="لخص.",
        request_id=request_id,
        credentials={"gemini": "synthetic-key"},
        expected_participants=2,
    )
    assert result["status"] == "PARTIAL"
    assert result["summary"] == "ملخص جزئي"
    assert result["final_snapshot_received"] is False
