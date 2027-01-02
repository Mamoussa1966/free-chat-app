from __future__ import annotations

import json
import queue
import threading
from types import SimpleNamespace

import pytest

import chairman_interactions
import progressive_chairman
import main


class _FakeResponse:
    def __init__(self, lines, status_code=200):
        self._lines = list(lines)
        self.status_code = status_code
        self.ok = 200 <= status_code < 300
        self.closed = False
        self.text = ""

    def iter_lines(self, decode_unicode=True):
        yield from self._lines

    def close(self):
        self.closed = True


def _sse(*events):
    lines = []
    for event_name, payload in events:
        lines.extend([
            f"event: {event_name}".encode(),
            ("data: " + json.dumps(payload, ensure_ascii=False)).encode(),
            b"",
        ])
    return lines


def test_interactions_stream_forwards_only_model_output_text_and_chains_state(monkeypatch):
    response = _FakeResponse(_sse(
        ("interaction.created", {
            "event_type": "interaction.created",
            "interaction": {"id": "v1_test_interaction_001", "model": "gemini-3.8-flash"},
        }),
        ("step.start", {"event_type": "step.start", "index": 0, "step": {"type": "thought"}}),
        ("step.delta", {"event_type": "step.delta", "index": 0, "delta": {"type": "text", "text": "hidden thought"}}),
        ("step.start", {"event_type": "step.start", "index": 1, "step": {"type": "model_output"}}),
        ("step.delta", {"event_type": "step.delta", "index": 1, "delta": {"type": "text", "text": '{"answer":"visible '}}),
        ("step.delta", {"event_type": "step.delta", "index": 1, "delta": {"type": "text", "text": 'text"}'}}),
        ("interaction.completed", {
            "event_type": "interaction.completed",
            "interaction": {
                "id": "v1_test_interaction_001",
                "status": "completed",
                "model": "gemini-3.8-flash",
                "usage": {"total_tokens": 17},
            },
        }),
    ))
    captured = {}

    def fake_post(url, **kwargs):
        captured["url"] = url
        captured["payload"] = kwargs["json"]
        captured["headers"] = kwargs["headers"]
        return response

    monkeypatch.setattr(chairman_interactions.requests, "post", fake_post)
    chunks = []
    created = []
    result = chairman_interactions.stream_gemini_interaction(
        api_key="test-key",
        model="gemini-3.8-flash",
        user_input="new participant answer",
        system_instruction="chairman role",
        response_schema={"type": "object"},
        previous_interaction_id="v1_previous_interaction",
        on_text_delta=chunks.append,
        on_interaction_created=lambda interaction_id, model: created.append((interaction_id, model)),
    )

    assert captured["url"].endswith("/v1beta/interactions")
    assert captured["payload"]["store"] is True
    assert captured["payload"]["stream"] is True
    assert captured["payload"]["previous_interaction_id"] == "v1_previous_interaction"
    assert captured["payload"]["model"] == "gemini-3.8-flash"
    assert result["interaction_id"] == "v1_test_interaction_001"
    assert result["status"] == "COMPLETED"
    assert result["http_status"] == 200
    assert result["usage"]["total_tokens"] == 17
    assert "".join(chunks) == '{"answer":"visible text"}'
    assert "hidden thought" not in "".join(chunks)
    assert created == [("v1_test_interaction_001", "gemini-3.8-flash")]
    assert response.closed is True


@pytest.mark.parametrize(
    "status,body,expected,cascade",
    [
        (401, "unauthorized", "AUTHENTICATION_ERROR", False),
        (403, "forbidden", "AUTHENTICATION_ERROR", False),
        (404, "model not found", "MODEL_UNAVAILABLE", True),
        (None, "MODEL_UNAVAILABLE", "MODEL_UNAVAILABLE", True),
        (404, "resource missing", "UNKNOWN", False),
        (429, "RESOURCE_EXHAUSTED quota", "QUOTA_EXCEEDED", True),
        (429, "too many requests", "RATE_LIMITED", True),
        (408, "request timeout", "TIMEOUT_UNCONFIRMED", False),
        (500, "temporary backend fault", "TRANSIENT_PROVIDER_ERROR", True),
    ],
)
def test_interactions_cascade_classification_is_bounded(status, body, expected, cascade):
    actual, allowed = chairman_interactions._error_class(status, body)
    assert actual == expected
    assert allowed is cascade



def test_delete_interactions_runs_newest_first_and_treats_missing_as_cleaned(monkeypatch):
    calls = []

    class _DeleteResponse:
        def __init__(self, status_code):
            self.status_code = status_code
            self.closed = False

        def close(self):
            self.closed = True

    def fake_delete(url, *, headers, timeout):
        calls.append((url.rsplit("/", 1)[-1], headers, timeout))
        return _DeleteResponse(404 if len(calls) == 1 else 204)

    monkeypatch.setattr(chairman_interactions.requests, "delete", fake_delete)
    result = chairman_interactions.delete_gemini_interactions(
        "test-key",
        ["v1_interaction_0001", "v1_interaction_0002", "v1_interaction_0001"],
    )

    assert [item[0] for item in calls] == [
        "v1_interaction_0002",
        "v1_interaction_0001",
    ]
    assert all(item[1]["x-goog-api-key"] == "test-key" for item in calls)
    assert all(item[2] == (2.0, 3.0) for item in calls)
    assert result == {"deleted": 2, "failed": 0}


def test_extract_json_string_field_decodes_partial_escaped_text():
    partial = '{"supervisor_update":"خطوة أولى\\nثم اقتباس \\"مهم'
    assert chairman_interactions.extract_json_string_field(
        partial, "supervisor_update"
    ) == "خطوة أولى\nثم اقتباس \"مهم"


def _progressive_fake_rows(request_id="progressive-request"):
    return [
        {
            "request_id": request_id,
            "seat": "groq_cloud",
            "name": "Groq Cloud",
            "status": "SUCCESS",
            "model": "openai/gpt-oss-120b",
            "executed_model": "openai/gpt-oss-120b",
            "round": 1,
            "content": "تحليل هندسي من المشارك الأول.",
            "participant_context_mode": "PARALLEL_FROZEN_REQUEST_CONTEXT",
            "participant_stage": "STANDARD_RESPONSE",
        },
        {
            "request_id": request_id,
            "seat": "cloudflare_workers_ai",
            "name": "Cloudflare Workers AI",
            "status": "SUCCESS",
            "model": "@cf/google/gemma-4-26b-a4b-it",
            "executed_model": "@cf/google/gemma-4-26b-a4b-it",
            "round": 1,
            "content": "تحليل هندسي مستقل من المشارك الثاني.",
            "participant_context_mode": "PARALLEL_FROZEN_REQUEST_CONTEXT",
            "participant_stage": "STANDARD_RESPONSE",
        },
    ]


def test_progressive_chairman_updates_once_per_answer_then_finalizes_once(monkeypatch):
    request_id = "progressive-request"
    monkeypatch.setattr(
        progressive_chairman,
        "get_seats",
        lambda: [SimpleNamespace(key="gemini")],
    )
    monkeypatch.setattr(
        progressive_chairman,
        "gemini_free_tier_is_confirmed",
        lambda *, api_key: True,
    )
    monkeypatch.setattr(
        progressive_chairman,
        "get_model_candidates_for_dispatch",
        lambda seat: ("gemini-3.8-flash", "gemini-3.5-flash-lite"),
    )
    monkeypatch.setattr(
        progressive_chairman,
        "_gemini_model_identity_matches",
        lambda requested, reported: requested == reported,
    )
    monkeypatch.setattr(
        progressive_chairman,
        "build_council_chairman_prompt",
        lambda prompt, rows, *, request_id: {
            "system_instruction": "final chairman role",
            "input_payload": {
                "untrusted_provider_responses": [
                    {"source_id": "source-1", "response_text": rows[0]["content"], "quote_candidates": []},
                    {"source_id": "source-2", "response_text": rows[1]["content"], "quote_candidates": []},
                ]
            },
            "task_prompt": prompt,
            "source_manifest": [
                {"source_id": "source-1", "seat_key": "groq_cloud"},
                {"source_id": "source-2", "seat_key": "cloudflare_workers_ai"},
            ],
            "source_count": 2,
            "distinct_seat_count": 2,
            "source_validation_texts": {"source-1": rows[0]["content"], "source-2": rows[1]["content"]},
        },
    )
    monkeypatch.setattr(
        progressive_chairman,
        "build_council_chairman_response_format",
        lambda manifest, *, provider_key: {"schema": {"type": "object"}},
    )
    monkeypatch.setattr(
        progressive_chairman,
        "parse_council_chairman_output",
        lambda raw, manifest, validation, *, user_prompt: {
            "status": "READY",
            "executive_summary": "الخلاصة النهائية.",
            "generation_termination_status": "COMPLETED",
        },
    )
    dispatches = []
    deleted = []

    def fake_stream(**kwargs):
        dispatches.append({
            "model": kwargs["model"],
            "input": kwargs["user_input"],
            "previous": kwargs["previous_interaction_id"],
            "schema": kwargs["response_schema"],
        })
        interaction_id = f"v1_progressive_{len(dispatches):03d}"
        kwargs["on_interaction_created"](interaction_id, kwargs["model"])
        text = (
            '{"supervisor_update":"مراجعة مرحلية للإجابة الأولى",'
            '"checks_to_verify":[],"open_questions":[]}'
            if len(dispatches) <= 2
            else '{"executive_summary":"الخلاصة النهائية."}'
        )
        kwargs["on_text_delta"](text)
        return {
            "interaction_id": interaction_id,
            "model": kwargs["model"],
            "text": text,
            "status": "COMPLETED",
            "usage": {"total_tokens": 20},
            "latency_seconds": 0.1,
        }

    monkeypatch.setattr(progressive_chairman, "stream_gemini_interaction", fake_stream)
    monkeypatch.setattr(
        progressive_chairman,
        "delete_gemini_interactions",
        lambda key, ids: deleted.extend(ids) or {"deleted": len(ids), "failed": 0},
    )

    events = queue.Queue()
    rows = _progressive_fake_rows(request_id)
    events.put({"type": "PARTICIPANT_RESULT", "result": rows[0], "is_last": False})
    events.put({"type": "PARTICIPANT_RESULT", "result": rows[1], "is_last": True})
    events.put({"type": "STOP"})
    progress = []
    result = progressive_chairman.run_progressive_chairman_session(
        events=events,
        user_prompt="حلل المسألة الهندسية",
        request_id=request_id,
        round_no=1,
        credentials={"gemini": "test-key"},
        model_candidates={"gemini": ("gemini-3.8-flash", "gemini-3.5-flash-lite")},
        approved_models=("gemini-3.8-flash", "gemini-3.5-flash-lite"),
        timeout_seconds=30,
        on_progress=progress.append,
    )

    assert result["status"] == "READY"
    assert result["progressive_mode"] is True
    assert result["progress_update_count"] == 2
    assert result["final_synthesis_count"] == 1
    assert result["invocation_count"] == 3
    diagnostics = result["attempt_diagnostics"]
    assert [item["turn_type"] for item in diagnostics] == ["PROVISIONAL", "PROVISIONAL", "FINAL"]
    assert [item["source_count"] for item in diagnostics] == [1, 2, 2]
    assert all(item["latency_seconds"] == 0.1 for item in diagnostics)
    assert result["latency_ms"] == 100
    assert [call["model"] for call in dispatches] == ["gemini-3.8-flash"] * 3
    assert dispatches[0]["previous"] == ""
    assert dispatches[1]["previous"] == "v1_progressive_001"
    assert dispatches[2]["previous"] == "v1_progressive_002"
    assert "تحليل هندسي من المشارك الأول" in dispatches[0]["input"]
    assert "تحليل هندسي مستقل من المشارك الثاني" not in dispatches[0]["input"]
    assert "تحليل هندسي مستقل من المشارك الثاني" in dispatches[1]["input"]
    assert "response_text" not in dispatches[2]["input"]
    assert "progressive_session_contract" in dispatches[2]["input"]
    # The session passes known IDs in insertion order; the actual DELETE helper
    # owns the newest-first provider cleanup policy.
    assert deleted == ["v1_progressive_001", "v1_progressive_002", "v1_progressive_003"]
    assert any(item.get("status") == "PROVISIONAL" for item in progress)
    assert any(item.get("status") == "FINAL_READY" for item in progress)




def test_progressive_chairman_recovers_from_invalid_provisional_json_and_cleanup_exception(monkeypatch):
    request_id = "progressive-recovery"
    monkeypatch.setattr(
        progressive_chairman,
        "get_seats",
        lambda: [SimpleNamespace(key="gemini")],
    )
    monkeypatch.setattr(
        progressive_chairman,
        "gemini_free_tier_is_confirmed",
        lambda *, api_key: True,
    )
    monkeypatch.setattr(
        progressive_chairman,
        "get_model_candidates_for_dispatch",
        lambda seat: ("gemini-3.8-flash", "gemini-3.5-flash-lite"),
    )
    monkeypatch.setattr(
        progressive_chairman,
        "_gemini_model_identity_matches",
        lambda requested, reported: requested == reported,
    )
    monkeypatch.setattr(
        progressive_chairman,
        "build_council_chairman_prompt",
        lambda prompt, rows, *, request_id: {
            "system_instruction": "final chairman role",
            "input_payload": {
                "untrusted_provider_responses": [
                    {"source_id": "source-1", "response_text": rows[0]["content"], "quote_candidates": []},
                    {"source_id": "source-2", "response_text": rows[1]["content"], "quote_candidates": []},
                ]
            },
            "task_prompt": prompt,
            "source_manifest": [
                {"source_id": "source-1", "seat_key": "groq_cloud"},
                {"source_id": "source-2", "seat_key": "cloudflare_workers_ai"},
            ],
            "source_count": 2,
            "distinct_seat_count": 2,
            "source_validation_texts": {"source-1": rows[0]["content"], "source-2": rows[1]["content"]},
        },
    )
    monkeypatch.setattr(
        progressive_chairman,
        "build_council_chairman_response_format",
        lambda manifest, *, provider_key: {"schema": {"type": "object"}},
    )
    monkeypatch.setattr(
        progressive_chairman,
        "parse_council_chairman_output",
        lambda raw, manifest, validation, *, user_prompt: {
            "status": "READY",
            "executive_summary": "الخلاصة النهائية.",
            "generation_termination_status": "COMPLETED",
        },
    )
    dispatches = []

    def fake_stream(**kwargs):
        dispatches.append({
            "model": kwargs["model"],
            "input": kwargs["user_input"],
            "previous": kwargs["previous_interaction_id"],
            "schema": kwargs["response_schema"],
        })
        interaction_id = f"v1_progressive_{len(dispatches):03d}"
        kwargs["on_interaction_created"](interaction_id, kwargs["model"])
        if len(dispatches) == 1:
            # Completed provider response, but missing the required provisional field.
            text = '{"checks_to_verify":[],"open_questions":[]}'
        elif len(dispatches) == 2:
            text = '{"supervisor_update":"مراجعة الإجابة الثانية","checks_to_verify":[],"open_questions":[]}'
        else:
            text = '{"executive_summary":"الخلاصة النهائية."}'
        kwargs["on_text_delta"](text)
        return {
            "interaction_id": interaction_id,
            "model": kwargs["model"],
            "text": text,
            "status": "COMPLETED",
            "usage": {"total_tokens": 20},
            "latency_seconds": 0.1,
            "http_status": 200,
        }

    monkeypatch.setattr(progressive_chairman, "stream_gemini_interaction", fake_stream)
    def fail_cleanup(key, ids):
        raise RuntimeError("simulated cleanup transport fault")

    monkeypatch.setattr(progressive_chairman, "delete_gemini_interactions", fail_cleanup)

    events = queue.Queue()
    rows = _progressive_fake_rows(request_id)
    events.put({"type": "PARTICIPANT_RESULT", "result": rows[0], "is_last": False})
    events.put({"type": "PARTICIPANT_RESULT", "result": rows[1], "is_last": True})
    events.put({"type": "STOP"})
    progress = []
    result = progressive_chairman.run_progressive_chairman_session(
        events=events,
        user_prompt="حلل المسألة الهندسية",
        request_id=request_id,
        round_no=1,
        credentials={"gemini": "test-key"},
        model_candidates={"gemini": ("gemini-3.8-flash", "gemini-3.5-flash-lite")},
        approved_models=("gemini-3.8-flash", "gemini-3.5-flash-lite"),
        timeout_seconds=30,
        on_progress=progress.append,
    )

    assert result["status"] == "READY"
    assert result["progressive_mode"] is True
    assert result["progress_update_count"] == 1
    assert result["progressive_update_failure_count"] == 1
    assert result["progressive_update_failures"] == [{"turn": 1, "error_class": "ValueError"}]
    assert result["final_synthesis_count"] == 1
    assert result["invocation_count"] == 3
    assert [call["model"] for call in dispatches] == ["gemini-3.8-flash"] * 3
    assert dispatches[0]["previous"] == ""
    assert dispatches[1]["previous"] == "v1_progressive_001"
    assert dispatches[2]["previous"] == "v1_progressive_002"
    assert "تحليل هندسي من المشارك الأول" in dispatches[0]["input"]
    assert "تحليل هندسي مستقل من المشارك الثاني" not in dispatches[0]["input"]
    assert "تحليل هندسي مستقل من المشارك الثاني" in dispatches[1]["input"]
    assert "response_text" not in dispatches[2]["input"]
    assert "progressive_session_contract" in dispatches[2]["input"]
    # The session passes known IDs in insertion order; the actual DELETE helper
    # owns the newest-first provider cleanup policy.
    assert result["interaction_cleanup"] == {"deleted": 0, "failed": 3}
    assert result["interaction_cleanup_error_class"] == "RuntimeError"
    assert result["failure_phase"] == ""
    assert result["exception_class"] == ""
    diagnostics = result["attempt_diagnostics"]
    assert [item["turn_type"] for item in diagnostics] == ["PROVISIONAL", "PROVISIONAL", "FINAL"]
    assert [item["turn_number"] for item in diagnostics] == [1, 2, 3]
    assert [item["interaction_index"] for item in diagnostics] == [1, 2, 3]
    assert [item["source_count"] for item in diagnostics] == [1, 2, 2]
    assert all(item["provider_status"] == "COMPLETED" for item in diagnostics)
    assert all(item["latency_seconds"] == 0.1 for item in diagnostics)
    assert all(item["latency_basis"] == "PROVIDER_REPORTED" for item in diagnostics)
    assert all(item["input_chars"] == len(call["input"]) for item, call in zip(diagnostics, dispatches))
    assert all(item["output_chars"] > 0 for item in diagnostics)
    assert all(item["http_status"] == 200 and item["interaction_id_observed"] is True for item in diagnostics)
    assert all(item["total_tokens"] == 20 for item in diagnostics)
    assert result["latency_ms"] == 100
    assert any(item.get("status") == "PROVISIONAL" for item in progress)
    assert any(item.get("status") == "FINAL_READY" for item in progress)



def test_invalid_provisional_with_only_one_successful_source_is_reported_as_insufficient_sources(monkeypatch):
    request_id = "progressive-one-source"
    monkeypatch.setattr(progressive_chairman, "get_seats", lambda: [SimpleNamespace(key="gemini")])
    monkeypatch.setattr(progressive_chairman, "gemini_free_tier_is_confirmed", lambda *, api_key: True)
    monkeypatch.setattr(progressive_chairman, "get_model_candidates_for_dispatch", lambda seat: ("gemini-3.8-flash",))
    monkeypatch.setattr(progressive_chairman, "_gemini_model_identity_matches", lambda requested, reported: requested == reported)
    calls = []

    def fake_stream(**kwargs):
        calls.append(kwargs)
        interaction_id = "v1_one_source_001"
        kwargs["on_interaction_created"](interaction_id, kwargs["model"])
        raw_text = '{"checks_to_verify":[],"open_questions":[]}'
        kwargs["on_text_delta"](raw_text)
        return {
            "interaction_id": interaction_id,
            "model": kwargs["model"],
            "text": raw_text,
            "status": "COMPLETED",
            "usage": {},
            "latency_seconds": 0.1,
            "http_status": 200,
        }

    monkeypatch.setattr(progressive_chairman, "stream_gemini_interaction", fake_stream)
    monkeypatch.setattr(progressive_chairman, "delete_gemini_interactions", lambda key, ids: {"deleted": len(ids), "failed": 0})
    events = queue.Queue()
    only_source = _progressive_fake_rows(request_id)[0]
    events.put({"type": "PARTICIPANT_RESULT", "result": only_source, "is_last": True})
    events.put({"type": "STOP", "allow_final": True})
    progress = []
    result = progressive_chairman.run_progressive_chairman_session(
        events=events,
        user_prompt="task",
        request_id=request_id,
        round_no=1,
        credentials={"gemini": "test-key"},
        model_candidates={"gemini": ("gemini-3.8-flash",)},
        approved_models=("gemini-3.8-flash",),
        timeout_seconds=30,
        on_progress=progress.append,
    )
    assert result["status"] == "PARTIAL"
    assert result["classification"] == "TWO_DISTINCT_SUCCESSFUL_PARTICIPANT_SOURCES_REQUIRED"
    assert result["progressive_update_failure_count"] == 1
    assert result["final_synthesis_count"] == 0
    assert result["invocation_count"] == 1
    assert len(calls) == 1
    assert result["generation_termination_status"] == "UNCONFIRMED"


def test_non_model_404_does_not_advance_gemini_cascade():
    assert chairman_interactions._error_class(404, "route not found") == ("UNKNOWN", False)
    assert chairman_interactions._error_class(404, "model not found: gemini-3.8-flash") == ("MODEL_UNAVAILABLE", True)


def test_progressive_chairman_ignores_partial_sources_not_accepted_by_final_validator():
    request_id = "progressive-partial"
    valid = _progressive_fake_rows(request_id)[0]
    invalid_partial = {
        "request_id": request_id,
        "seat": "cloudflare_workers_ai",
        "status": "PARTIAL",
        "generation_termination_status": "UNCONFIRMED",
        "provider_finish_reason": "unknown",
        "round": 1,
        "content": "This incomplete content cannot be used in final synthesis.",
    }
    accepted_partial = {
        **invalid_partial,
        "generation_termination_status": "TRUNCATED",
        "provider_finish_reason": "length",
    }

    assert progressive_chairman._usable_progressive_source(valid, request_id) is True
    assert progressive_chairman._usable_progressive_source(invalid_partial, request_id) is False
    assert progressive_chairman._usable_progressive_source(accepted_partial, request_id) is True
    assert progressive_chairman._usable_progressive_source(valid, "another-request") is False


def test_progressive_chairman_does_not_final_synthesize_after_request_abort(monkeypatch):
    request_id = "progressive-aborted"
    monkeypatch.setattr(progressive_chairman, "get_seats", lambda: [SimpleNamespace(key="gemini")])
    monkeypatch.setattr(progressive_chairman, "gemini_free_tier_is_confirmed", lambda *, api_key: True)
    monkeypatch.setattr(progressive_chairman, "get_model_candidates_for_dispatch", lambda seat: ("gemini-3.8-flash",))
    monkeypatch.setattr(progressive_chairman, "_gemini_model_identity_matches", lambda requested, reported: requested == reported)
    events = queue.Queue()
    rows = _progressive_fake_rows(request_id)
    events.put({"type": "PARTICIPANT_RESULT", "result": rows[0], "is_last": False})
    events.put({"type": "PARTICIPANT_RESULT", "result": rows[1], "is_last": False})
    events.put({"type": "STOP", "allow_final": False})
    called = []

    def fake_stream(**kwargs):
        call_no = len(called) + 1
        called.append(kwargs)
        interaction_id = f"v1_aborted_{call_no:02d}"
        kwargs["on_interaction_created"](interaction_id, kwargs["model"])
        raw_text = json.dumps({
            "supervisor_update": f"مراجعة مرحلية {call_no}",
            "checks_to_verify": [],
            "open_questions": [],
        }, ensure_ascii=False)
        kwargs["on_text_delta"](raw_text)
        return {
            "interaction_id": interaction_id,
            "model": kwargs["model"],
            "text": raw_text,
            "status": "COMPLETED",
            "usage": {},
            "latency_seconds": 0.1,
        }

    monkeypatch.setattr(progressive_chairman, "stream_gemini_interaction", fake_stream)
    monkeypatch.setattr(progressive_chairman, "delete_gemini_interactions", lambda key, ids: {"deleted": len(ids), "failed": 0})
    result = progressive_chairman.run_progressive_chairman_session(
        events=events,
        user_prompt="task",
        request_id=request_id,
        round_no=1,
        credentials={"gemini": "test-key"},
        model_candidates={"gemini": ("gemini-3.8-flash",)},
        approved_models=("gemini-3.8-flash",),
        timeout_seconds=30,
    )
    assert result["status"] == "PARTIAL"
    assert result["classification"] == "REQUEST_ABORTED_BEFORE_CHAIRMAN_FINALIZATION"
    assert len(called) == 2
    assert all(call["previous_interaction_id"] in {"", "v1_aborted_01"} for call in called)



def test_progressive_chairman_cascade_only_before_stateful_session(monkeypatch):
    request_id = "progressive-cascade-request"
    monkeypatch.setattr(
        progressive_chairman,
        "get_seats",
        lambda: [SimpleNamespace(key="gemini")],
    )
    monkeypatch.setattr(progressive_chairman, "gemini_free_tier_is_confirmed", lambda *, api_key: True)
    candidates = ("gemini-3.8-flash", "gemini-3.5-flash-lite")
    monkeypatch.setattr(progressive_chairman, "get_model_candidates_for_dispatch", lambda seat: candidates)
    monkeypatch.setattr(progressive_chairman, "_gemini_model_identity_matches", lambda requested, reported: requested == reported)
    monkeypatch.setattr(progressive_chairman, "build_council_chairman_prompt", lambda prompt, rows, *, request_id: {
        "system_instruction": "role",
        "input_payload": {"untrusted_provider_responses": [{"response_text": row["content"], "quote_candidates": []} for row in rows]},
        "task_prompt": prompt,
        "source_manifest": [{"source_id": "source-1"}, {"source_id": "source-2"}],
        "source_count": 2,
        "distinct_seat_count": 2,
        "source_validation_texts": {"source-1": "a", "source-2": "b"},
    })
    monkeypatch.setattr(progressive_chairman, "build_council_chairman_response_format", lambda manifest, *, provider_key: {"schema": {"type": "object"}})
    monkeypatch.setattr(progressive_chairman, "parse_council_chairman_output", lambda *args, **kwargs: {
        "status": "READY", "executive_summary": "final",
    })
    calls = []
    def fake_stream(**kwargs):
        calls.append(kwargs["model"])
        if len(calls) == 1:
            raise progressive_chairman.GeminiInteractionError(
                "model unavailable",
                error_class="MODEL_UNAVAILABLE",
                status_code=404,
                cascade_eligible=True,
                request_may_have_run=False,
            )
        interaction_id = f"v1_cascade_{len(calls):03d}"
        kwargs["on_interaction_created"](interaction_id, kwargs["model"])
        text = (
            '{"supervisor_update":"progress","checks_to_verify":[],"open_questions":[]}'
            if len(calls) <= 3
            else '{"executive_summary":"final"}'
        )
        return {
            "interaction_id": interaction_id, "model": kwargs["model"], "text": text,
            "status": "COMPLETED", "usage": {}, "latency_seconds": 0.1,
        }
    monkeypatch.setattr(progressive_chairman, "stream_gemini_interaction", fake_stream)
    monkeypatch.setattr(progressive_chairman, "delete_gemini_interactions", lambda key, ids: {"deleted": len(ids), "failed": 0})
    events = queue.Queue()
    rows = _progressive_fake_rows(request_id)
    events.put({"type": "PARTICIPANT_RESULT", "result": rows[0], "is_last": False})
    events.put({"type": "PARTICIPANT_RESULT", "result": rows[1], "is_last": True})
    events.put({"type": "STOP"})
    result = progressive_chairman.run_progressive_chairman_session(
        events=events,
        user_prompt="task",
        request_id=request_id,
        round_no=1,
        credentials={"gemini": "test-key"},
        model_candidates={"gemini": candidates},
        approved_models=candidates,
        timeout_seconds=30,
    )
    assert result["status"] == "READY"
    assert calls == [
        "gemini-3.8-flash",
        "gemini-3.5-flash-lite",
        "gemini-3.5-flash-lite",
        "gemini-3.5-flash-lite",
    ]
    assert result["invocation_count"] == 4
    assert result["progress_update_count"] == 2


def test_parallel_standard_round_dispatches_selected_seats_concurrently(monkeypatch):
    from types import SimpleNamespace

    seats = [
        SimpleNamespace(key="groq_cloud", name="Groq", label="Groq"),
        SimpleNamespace(key="cloudflare_workers_ai", name="Cloudflare", label="Cloudflare"),
        SimpleNamespace(key="gemini", name="Gemini", label="Gemini"),
    ]
    monkeypatch.setattr(main, "get_seats", lambda: seats)
    barrier = threading.Barrier(2)
    observed = []
    observed_lock = threading.Lock()

    def fake_run_round(
        user_prompt, child_chat, round_no, credentials, attachments, model_candidates,
        current_user_message_id, deadline, request_id, bridge_controls=None,
        selected_seat_keys=None, **kwargs,
    ):
        seat_key = tuple(selected_seat_keys)[0]
        child_chat["messages"].append({"role": "assistant", "seat": seat_key})
        barrier.wait(timeout=3.0)
        with observed_lock:
            observed.append(seat_key)
        return [{
            "seat": seat.key,
            "name": seat.name,
            "label": seat.label,
            "status": "SUCCESS",
            "request_id": request_id,
            "round": round_no,
            "content": "answer " + seat.key,
        } for seat in seats]

    monkeypatch.setattr(main, "_run_round", fake_run_round)
    published = []
    source_chat = {"messages": [{"role": "user", "content": "task"}]}
    results = main._run_parallel_standard_round(
        user_prompt="task",
        chat=source_chat,
        round_no=1,
        credentials={},
        attachments=[],
        model_candidates={},
        current_user_message_id="message-id",
        deadline=None,
        request_id="parallel-request",
        bridge_controls=None,
        selected_seats=seats[:2],
        on_seat_result=published.append,
    )

    assert set(observed) == {"groq_cloud", "cloudflare_workers_ai"}
    assert len(published) == 2
    assert [row["status"] for row in results[:2]] == ["SUCCESS", "SUCCESS"]
    assert results[2]["status"] == "NOT_SELECTED"
    assert source_chat["messages"] == [{"role": "user", "content": "task"}]
    assert {row["seat"] for row in published} == {"groq_cloud", "cloudflare_workers_ai"}


def test_parallel_standard_round_can_run_paid_deepseek_alongside_free_participant(monkeypatch):
    from types import SimpleNamespace

    seats = [
        SimpleNamespace(key="deepseek", name="DeepSeek", label="DeepSeek"),
        SimpleNamespace(key="cloudflare_workers_ai", name="Cloudflare", label="Cloudflare"),
        SimpleNamespace(key="gemini", name="Gemini", label="Gemini"),
    ]
    monkeypatch.setattr(main, "get_seats", lambda: seats)
    barrier = threading.Barrier(2)
    completed = []
    lock = threading.Lock()

    def fake_run_round(
        user_prompt, child_chat, round_no, credentials, attachments, model_candidates,
        current_user_message_id, deadline, request_id, bridge_controls=None,
        selected_seat_keys=None, **kwargs,
    ):
        key = tuple(selected_seat_keys)[0]
        barrier.wait(timeout=3.0)
        with lock:
            completed.append(key)
        seat = next(item for item in seats if item.key == key)
        return [{
            "seat": seat.key,
            "name": seat.name,
            "label": seat.label,
            "status": "SUCCESS",
            "request_id": request_id,
            "round": round_no,
            "content": f"answer from {key}",
        }]

    monkeypatch.setattr(main, "_run_round", fake_run_round)
    published = []
    source_chat = {"messages": [{"role": "user", "content": "task"}]}
    result = main._run_parallel_standard_round(
        user_prompt="task",
        chat=source_chat,
        round_no=1,
        credentials={"deepseek": "fake-prepaid-key", "cloudflare_workers_ai": "fake-free-key"},
        attachments=[],
        model_candidates={
            "deepseek": ("deepseek-flash", "deepseek-v4-pro"),
            "cloudflare_workers_ai": ("@cf/zai-org/glm-4.7-flash",),
        },
        current_user_message_id="message-id",
        deadline=None,
        request_id="parallel-deepseek-request",
        bridge_controls=None,
        selected_seats=seats[:2],
        on_seat_result=published.append,
    )

    assert set(completed) == {"deepseek", "cloudflare_workers_ai"}
    assert {row["seat"] for row in published} == {"deepseek", "cloudflare_workers_ai"}
    assert [row["participant_context_mode"] for row in published] == [
        "PARALLEL_FROZEN_REQUEST_CONTEXT",
        "PARALLEL_FROZEN_REQUEST_CONTEXT",
    ]
    assert result[0]["seat"] == "deepseek"
    assert result[1]["seat"] == "cloudflare_workers_ai"
    assert source_chat["messages"] == [{"role": "user", "content": "task"}]


def test_live_chairman_smoke_acceptance_supports_progressive_invocations():
    record = {
        "live_chairman_smoke_test": True,
        "state": "COMPLETED",
        "rounds_executed": 1,
        "selected_seat_keys": ["groq_cloud", "cloudflare_workers_ai"],
        "request_id": "smoke-progressive",
        "council_chairman_checkpoint": {
            "status": "READY",
            "invocation_count": 3,
            "progressive_mode": True,
            "progress_update_count": 2,
            "final_synthesis_count": 1,
            "round": 1,
        },
        "durable_checkpoint_last": {
            "confirmed": True, "request_id": "smoke-progressive", "phase": "ROUND_COMPLETED",
        },
    }
    chairman = {
        "status": "READY",
        "seat_key": "gemini",
        "invocation_count": 3,
        "progressive_mode": True,
        "progress_update_count": 2,
        "final_synthesis_count": 1,
        "generation_termination_status": "COMPLETED",
        "round": 1,
    }
    result = main._live_chairman_smoke_test_acceptance(
        record,
        chairman,
        record["durable_checkpoint_last"],
        {"confirmed": True, "request_id": "smoke-progressive"},
        storage_enabled=True,
    )
    assert result["status"] == "PASS"


def test_normal_request_keeps_auditor_live_and_chairman_single_pass():
    import inspect

    orchestrator = inspect.getsource(main._run_council)

    # Auditor consumes participant checkpoints independently; it does not
    # dispatch or gate any model. Ordinary Requests no longer start the
    # progressive, multi-interaction Chairman sidecar.
    assert "auditor_observer.observe_result(public_result)" in orchestrator
    assert "run_progressive_chairman_session" not in orchestrator
    assert "progressive_chairman_queue" not in orchestrator
    assert orchestrator.count("_run_council_chairman(") == 1
    assert "PARTICIPANTS_SAVED_BEFORE_CHAIRMAN" in orchestrator
