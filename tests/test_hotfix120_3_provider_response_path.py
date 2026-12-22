from types import SimpleNamespace

import main
import providers


class _Response:
    status_code = 200
    headers = {}
    text = "{}"

    def json(self):
        return {
            "candidates": [{"content": {"parts": [{"text": "Gemini OK"}]}}],
            "modelVersion": "gemini-3.1-flash-lite",
            "responseId": "google-response-001",
            "usageMetadata": {
                "promptTokenCount": 9,
                "candidatesTokenCount": 18,
                "thoughtsTokenCount": 3,
                "totalTokenCount": 30,
                "serviceTier": "standard",
                "unapprovedField": "must-not-be-persisted",
            },
        }


def test_gemini_official_response_carries_google_attested_identity_and_usage(monkeypatch):
    monkeypatch.setattr(providers.requests, "post", lambda *a, **k: _Response())
    seat = next(s for s in providers.get_seats() if s.key == "gemini")
    result = providers.call_official(seat, "hello", "gemini-3.1-flash-lite", "test-key")
    assert result["text"] == "Gemini OK"
    assert result["provider_reported_model"] == "gemini-3.1-flash-lite"
    assert result["provider_model_version"] == "gemini-3.1-flash-lite"
    assert result["provider_response_id"] == "google-response-001"
    assert result["provider_usage_metadata"] == {
        "prompt_token_count": 9,
        "candidates_token_count": 18,
        "thoughts_token_count": 3,
        "total_token_count": 30,
        "service_tier": "standard",
    }


def test_gemini_missing_model_version_fails_closed(monkeypatch):
    class MissingModelVersion(_Response):
        def json(self):
            return {"candidates": [{"content": {"parts": [{"text": "Gemini OK"}]}}]}

    monkeypatch.setattr(providers.requests, "post", lambda *a, **k: MissingModelVersion())
    seat = next(s for s in providers.get_seats() if s.key == "gemini")
    try:
        providers.call_official(seat, "hello", "gemini-3.1-flash-lite", "test-key")
    except providers.ProviderError as exc:
        assert exc.error_class == "gemini_execution_identity_mismatch"
    else:
        raise AssertionError("response without Google modelVersion must fail closed")


def test_gemini_identity_mismatch_survives_history_and_saved_ui_projection(monkeypatch):
    calls = []

    class MissingModelVersion(_Response):
        def json(self):
            return {"candidates": [{"content": {"parts": [{"text": "Gemini OK"}]}}]}

    monkeypatch.setattr(
        providers.requests,
        "post",
        lambda *args, **kwargs: (calls.append(args[0]) or MissingModelVersion()),
    )
    seat = next(s for s in providers.get_seats() if s.key == "gemini")
    result = providers.call_seat(
        seat, "hello", "", 1, False, "test-key", [],
        ("gemini-3.1-flash-lite", "gemini-3.5-flash-lite"),
        request_id="gemini-identity-projection",
    )

    assert result["status"] == "FAILED"
    assert len(calls) == 1  # identity mismatch remains terminal; no model fallback
    assert result["attempt_diagnostics"][0]["classification"] == "EXECUTION_IDENTITY_MISMATCH"
    assert result["attempt_diagnostics"][0]["retryable"] is False

    public = main._public_result(result)
    assert public["classification"] == "EXECUTION_IDENTITY_MISMATCH"
    assert public["attempt_summaries"][0]["classification"] == "EXECUTION_IDENTITY_MISMATCH"
    assert public["attempt_telemetry"][0]["classification"] == "EXECUTION_IDENTITY_MISMATCH"

    saved_status = main._seat_execution_status(public)
    assert saved_status["attempt_telemetry"][0]["classification"] == "EXECUTION_IDENTITY_MISMATCH"


def test_gemini_model_version_mismatch_is_terminal_without_fallback(monkeypatch):
    class WrongModelVersion(_Response):
        def json(self):
            data = super().json()
            data["modelVersion"] = "gemini-3.5-flash-lite"
            return data

    calls = []
    monkeypatch.setattr(
        providers.requests, "post",
        lambda *a, **k: (calls.append(a[0]) or WrongModelVersion()),
    )
    seat = next(s for s in providers.get_seats() if s.key == "gemini")
    result = providers.call_seat(
        seat, "hello", "", 1, False, "test-key", [],
        ("gemini-3.1-flash-lite", "gemini-3.5-flash-lite"),
        request_id="gemini-identity-mismatch",
    )
    assert result["status"] != "SUCCESS"
    assert result["attempted_models"] == ["gemini-3.1-flash-lite"]
    assert len(calls) == 1
    assert result["attempt_diagnostics"][0]["classification"] == "EXECUTION_IDENTITY_MISMATCH"


def test_live_cascade_telemetry_renderer_exists_and_does_not_execute_requests(monkeypatch):
    rendered = []
    monkeypatch.setattr(main.st, "caption", lambda value: rendered.append(value))
    main._render_live_cascade_telemetry({
        "name": "DeepSeek",
        "request_id": "REQ-1",
        "round": 1,
        "attempt_telemetry": [{
            "attempt": 1, "model": "deepseek-flash",
            "classification": "MODEL_UNAVAILABLE",
            "cascade_action": "CASCADE_CONTINUE",
            "request_id": "REQ-1", "round": 1,
        }]
    })
    assert len(rendered) == 1
    assert "deepseek-flash" in rendered[0]
    assert "MODEL_UNAVAILABLE" in rendered[0]
    assert "CASCADE_CONTINUE" in rendered[0]
    assert "REQ-1" in rendered[0]


def test_gemini_message_persists_provider_attestation_with_canonical_message():
    from conversation_store import canonical_upsert_message, ensure_store

    chat = {"messages": []}
    ensure_store(chat)
    message = {
        "id": "gemini-message-001",
        "role": "assistant",
        "seat_key": "gemini",
        "request_id": "gemini-request-001",
        "round": 1,
        "model": "gemini-3.1-flash-lite",
        "executed_model": "gemini-3.1-flash-lite",
        "provider_reported_model": "gemini-3.1-flash-lite",
        "provider_model_version": "gemini-3.1-flash-lite",
        "provider_response_id": "google-response-001",
        "provider_usage_metadata": {
            "prompt_token_count": 9,
            "candidates_token_count": 18,
            "total_token_count": 27,
        },
        "content": "non-sensitive test response",
    }

    saved = canonical_upsert_message(chat, message)
    assert saved["message_id"] == "gemini-message-001"
    assert saved["provider_model_version"] == "gemini-3.1-flash-lite"
    assert saved["provider_response_id"] == "google-response-001"
    assert saved["provider_usage_metadata"]["total_token_count"] == 27
    assert chat["conversation_record"]["messages"][0]["provider_response_id"] == "google-response-001"


def test_gemini_provider_identity_requires_google_model_version():
    assert main._provider_identity_matches(
        "gemini", "gemini-3.1-flash-lite", "gemini-3.1-flash-lite"
    )
    assert main._provider_identity_matches(
        "gemini", "gemini-3.1-flash-lite", "gemini-3.1-flash-lite-001"
    )
    assert not main._provider_identity_matches(
        "gemini", "gemini-3.1-flash-lite", ""
    )
    assert not main._provider_identity_matches(
        "gemini", "gemini-3.1-flash-lite", "gemini-3.6-flash"
    )



def test_gemini_structured_chairman_request_sends_high_thinking_and_expanded_output_budget(monkeypatch):
    seat = next(s for s in providers.get_seats() if s.key == "gemini")
    schema = {
        "type": "object",
        "properties": {"executive_summary": {"type": "string"}},
        "required": ["executive_summary"],
    }
    captured = {}

    def fake_post(url, headers, payload, timeout, deadline, retries):
        captured["url"] = url
        captured["payload"] = payload
        return {
            "candidates": [{
                "content": {"parts": [{"text": '{"executive_summary":"OK"}'}]},
                "finishReason": "STOP",
            }],
            "modelVersion": "gemini-3.8-flash",
            "responseId": "gemini-chairman-high-reasoning",
            "usageMetadata": {
                "promptTokenCount": 100,
                "candidatesTokenCount": 500,
                "totalTokenCount": 600,
            },
        }

    monkeypatch.setattr(providers, "_post", fake_post)
    monkeypatch.setattr(providers, "gemini_free_tier_is_confirmed", lambda api_key=None: True)

    result = providers.call_official(
        seat,
        "Synthesize the independent Council responses.",
        "gemini-3.8-flash",
        "test-key",
        response_format={"type": "gemini_json_schema", "schema": schema},
        max_output_tokens=16_384,
        thinking_level="HIGH",
    )

    assert result["provider_reported_model"] == "gemini-3.8-flash"
    assert result["provider_finish_reason"] == "STOP"
    assert captured["payload"]["generationConfig"] == {
        "maxOutputTokens": 16_384,
        "thinkingConfig": {"thinkingLevel": "HIGH"},
        "responseMimeType": "application/json",
        "responseJsonSchema": schema,
    }
    assert "tools" not in captured["payload"]
