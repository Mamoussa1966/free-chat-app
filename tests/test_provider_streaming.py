from __future__ import annotations

import json
from dataclasses import replace

import providers


def _fake_sse(monkeypatch, events, captured=None):
    def fake(url, headers, payload, timeout, deadline, on_event=None):
        if captured is not None:
            captured.update({"url": url, "headers": headers, "payload": dict(payload)})
        for event in events:
            on_event(event)
        return events
    monkeypatch.setattr(providers, "_post_sse_events", fake)


def test_openai_compatible_stream_assembles_exact_answer_and_metadata(monkeypatch):
    events = [
        {"id": "chat-1", "model": "free-model", "choices": [{"delta": {"content": "Hello"}, "finish_reason": None}]},
        {"id": "chat-1", "model": "free-model", "choices": [{"delta": {"content": " world"}, "finish_reason": None}]},
        {"id": "chat-1", "model": "free-model", "choices": [{"delta": {}, "finish_reason": "stop"}], "usage": {"total_tokens": 7}},
    ]
    _fake_sse(monkeypatch, events)
    chunks = []
    result = providers._post_chat_completion_stream(
        "https://example.invalid", {}, {"model": "free-model"}, 5, None, chunks.append
    )
    assert result["choices"][0]["message"]["content"] == "".join(chunks) == "Hello world"
    assert result["choices"][0]["finish_reason"] == "stop"
    assert result["id"] == "chat-1"
    assert result["usage"] == {"total_tokens": 7}
    assert chunks == ["Hello", " world"]


def test_numeric_workers_ai_delta_is_preserved_as_text(monkeypatch):
    _fake_sse(monkeypatch, [{"model": "@cf/test", "choices": [{"delta": {"content": 6}, "finish_reason": None}]}])
    chunks = []
    result = providers._post_chat_completion_stream("https://example.invalid", {}, {}, 5, None, chunks.append)
    assert result["choices"][0]["message"]["content"] == "6"
    assert chunks == ["6"]


def test_deepseek_registered_chat_adapter_streams_final_text_without_reasoning(monkeypatch):
    seat = replace(next(item for item in providers.BUILTIN_SEATS if item.key == "deepseek"), supports_streaming=True)
    captured = {}
    events = [
        {"id": "ds-1", "model": "deepseek-flash", "choices": [{"delta": {"reasoning_content": "private reasoning"}, "finish_reason": None}]},
        {"id": "ds-1", "model": "deepseek-flash", "choices": [{"delta": {"content": "DeepSeek answer"}, "finish_reason": None}]},
        {"id": "ds-1", "model": "deepseek-flash", "choices": [{"delta": {}, "finish_reason": "stop"}], "usage": {"prompt_tokens": 3, "completion_tokens": 4, "total_tokens": 7}},
    ]
    _fake_sse(monkeypatch, events, captured)
    chunks = []
    result = providers.call_official(
        seat, "Question", "deepseek-flash", "test-key", on_delta=chunks.append
    )
    assert captured["payload"]["stream"] is True
    assert captured["payload"]["thinking"] == {"type": providers.DEEPSEEK_THINKING_MODE}
    assert result["text"] == "".join(chunks) == "DeepSeek answer"
    assert "private reasoning" not in "".join(chunks)
    assert result["provider_reported_model"] == "deepseek-flash"
    assert result["provider_finish_reason"] == "stop"
    assert result["provider_response_id"] == "ds-1"
    assert result["provider_usage_metadata"] == {"prompt_tokens": 3, "completion_tokens": 4, "total_tokens": 7}


def test_deepseek_registered_chat_adapter_defaults_to_original_single_response_path(monkeypatch):
    seat = next(item for item in providers.BUILTIN_SEATS if item.key == "deepseek")
    captured = {}

    def fake_post(url, headers, payload, timeout, deadline, retries, **kwargs):
        captured.update({"url": url, "payload": dict(payload)})
        return {
            "model": "deepseek-flash",
            "choices": [{"message": {"content": "DeepSeek synchronous answer"}, "finish_reason": "stop"}],
        }

    monkeypatch.setattr(providers, "_post", fake_post)

    def forbidden_stream(*args, **kwargs):
        raise AssertionError("Auditor callback alone must not switch a participant to SSE")

    monkeypatch.setattr(providers, "_post_chat_completion_stream", forbidden_stream)
    chunks = []
    result = providers.call_official(
        seat, "Question", "deepseek-flash", "test-key", on_delta=chunks.append
    )
    assert captured["url"] == seat.endpoint
    assert captured["payload"]["stream"] is False
    assert captured["payload"]["thinking"] == {"type": providers.DEEPSEEK_THINKING_MODE}
    assert result["text"] == "DeepSeek synchronous answer"
    assert chunks == []
    assert providers._stream_protocol_for_seat(providers.GROQ_CLOUD_SEAT) == ""


def test_registered_responses_protocol_requires_completion_and_preserves_text(monkeypatch):
    captured = {}
    events = [
        {"type": "response.created", "response": {"id": "resp-1", "model": "response-model"}},
        {"type": "response.output_text.delta", "delta": "Final "},
        {"type": "response.output_text.delta", "delta": "answer"},
        {"type": "response.completed", "response": {"id": "resp-1", "model": "response-model", "output_text": "Final answer"}},
    ]
    _fake_sse(monkeypatch, events, captured)
    chunks = []
    result = providers._post_responses_stream(
        "https://example.invalid", {}, {"model": "response-model"}, 5, None, chunks.append
    )
    assert captured["payload"]["stream"] is True
    assert result["output_text"] == "".join(chunks) == "Final answer"
    assert result["id"] == "resp-1"
    assert result["model"] == "response-model"


def test_anthropic_stream_collects_only_text_and_waits_for_message_stop(monkeypatch):
    captured = {}
    events = [
        {"type": "message_start", "message": {"id": "msg-1", "model": "claude-test", "usage": {"input_tokens": 5}}},
        {"type": "content_block_delta", "delta": {"type": "text_delta", "text": "Chemistry "}},
        {"type": "content_block_delta", "delta": {"type": "text_delta", "text": "answer"}},
        {"type": "message_delta", "delta": {"stop_reason": "end_turn"}, "usage": {"output_tokens": 9}},
        {"type": "message_stop"},
    ]
    _fake_sse(monkeypatch, events, captured)
    chunks = []
    result = providers._post_anthropic_stream(
        "https://example.invalid", {}, {"model": "claude-test"}, 5, None, chunks.append
    )
    assert captured["payload"]["stream"] is True
    assert result["id"] == "msg-1"
    assert result["model"] == "claude-test"
    assert result["content"][0]["text"] == "".join(chunks) == "Chemistry answer"
    assert result["stop_reason"] == "end_turn"
    assert result["usage"] == {"input_tokens": 5, "output_tokens": 9}


def test_dynamic_agent_registry_can_opt_into_streaming_without_name_special_cases(monkeypatch):
    config = [{
        "key": "custom_agent",
        "name": "Custom Agent",
        "credential_names": ["CUSTOM_AGENT_API_KEY"],
        "model_names": ["CUSTOM_AGENT_MODELS"],
        "endpoint": "https://example.invalid/v1/chat/completions",
        "kind": "chat_completions",
        "supports_streaming": True,
    }]
    monkeypatch.setattr(
        providers, "_setting",
        lambda names: json.dumps(config) if "AI_COUNCIL_EXTRA_AGENTS" in names else None,
    )
    seats = providers._load_extra_seats()
    seat = next(item for item in seats if item.key == "custom_agent")
    assert seat.supports_streaming is True
    assert providers._stream_protocol_for_seat(seat) == "chat_completions"


def test_stream_adapter_selection_uses_registered_protocol_not_provider_names():
    dynamic_chat = providers.Seat(
        "custom_agent", "Custom", "🔑 Custom", (), (), "https://example.invalid/v1/chat/completions",
        "chat_completions", 9, True,
    )
    dynamic_responses = providers.Seat(
        "custom_responses", "Custom Responses", "🔑 Custom", (), (), "https://example.invalid/v1/responses",
        "openai_responses", 10, True,
    )
    dynamic_deepseek = providers.Seat(
        "deepseek_custom", "DeepSeek-compatible", "🔑 Custom", (), (), "https://example.invalid/v1/chat/completions",
        "deepseek_chat", 11, True,
    )
    custom_sync = providers.Seat(
        "custom_sync", "Custom Sync", "🔑 Custom", (), (), "https://example.invalid/v1/chat/completions",
        "chat_completions", 12, False,
    )
    cloudflare = providers.Seat(
        "cloudflare_workers_ai", "Cloudflare", "🔑 Cloudflare", (), (), "https://example.invalid/v1/chat/completions",
        "cloudflare_workers_ai", 13, True,
    )
    unsupported = providers.Seat(
        "custom_unknown", "Unknown", "🔑 Unknown", (), (), "https://example.invalid", "unknown_protocol", 14, True,
    )
    assert providers._stream_protocol_for_seat(dynamic_chat) == "chat_completions"
    assert providers._stream_protocol_for_seat(dynamic_responses) == "responses"
    assert providers._stream_protocol_for_seat(dynamic_deepseek) == "chat_completions"
    assert providers._stream_protocol_for_seat(custom_sync) == ""
    # Cloudflare's registered endpoint remains synchronous even if an operator
    # mistakenly opts the seat into streaming.
    assert providers._stream_protocol_for_seat(cloudflare) == ""
    assert providers._stream_protocol_for_seat(unsupported) == ""


def test_deepseek_is_registered_as_owner_authorized_billable_sync_participant(monkeypatch):
    seat = next(item for item in providers.BUILTIN_SEATS if item.key == "deepseek")
    values = {
        "DEEPSEEK_API_KEY": "fake-deepseek-key",
        "DEEPSEEK_MODELS": "deepseek-flash,deepseek-v4-pro",
    }
    monkeypatch.setattr(
        providers,
        "_setting",
        lambda names: next((values[name] for name in names if name in values), None),
    )

    assert seat.supports_streaming is False
    assert providers._stream_protocol_for_seat(seat) == ""
    assert providers.provider_zero_cost_policy_block_reason(seat) == ""
    assert providers.get_model_candidates_for_dispatch(seat) == (
        "deepseek-flash", "deepseek-v4-pro",
    )


def test_gemini_stream_collects_text_and_identity(monkeypatch):
    events = [
        {"modelVersion": "gemini-3.8-flash", "responseId": "response_123", "candidates": [{"content": {"parts": [{"text": "Ni"}]}}]},
        {"modelVersion": "gemini-3.8-flash", "responseId": "response_123", "usageMetadata": {"totalTokenCount": 12}, "candidates": [{"content": {"parts": [{"text": "ckel"}]}, "finishReason": "STOP"}]},
    ]
    _fake_sse(monkeypatch, events)
    chunks = []
    result = providers._post_gemini_stream("https://example.invalid", {}, {}, 5, None, chunks.append)
    assert result["modelVersion"] == "gemini-3.8-flash"
    assert result["responseId"] == "response_123"
    assert result["candidates"][0]["content"]["parts"][0]["text"] == "".join(chunks) == "Nickel"
    assert result["candidates"][0]["finishReason"] == "STOP"


def test_cloudflare_current_openai_compatible_endpoint_stays_synchronous(monkeypatch):
    seat = providers.Seat(
        providers.CLOUDFLARE_WORKERS_AI_KEY, "Cloudflare Workers AI", "🔑 Cloudflare",
        (), (), providers.CLOUDFLARE_WORKERS_AI_ENDPOINT, "cloudflare_workers_ai", 9,
    )
    captured = {}
    def fake_post(url, headers, payload, *args, **kwargs):
        captured.update({"url": url, "payload": dict(payload)})
        return {
            "model": "@cf/google/gemma-4-26b-a4b-it",
            "choices": [{"message": {"content": "Cloudflare final answer"}, "finish_reason": "stop"}],
        }
    monkeypatch.setattr(providers, "_setting", lambda names: "a" * 32)
    monkeypatch.setattr(providers, "get_model_candidates_for_dispatch", lambda _seat: ("@cf/google/gemma-4-26b-a4b-it",))
    monkeypatch.setattr(providers, "_post", fake_post)
    def forbidden_stream(*args, **kwargs):
        raise AssertionError("Cloudflare synchronous Chat Completions must not be forced into SSE")
    monkeypatch.setattr(providers, "_post_chat_completion_stream", forbidden_stream)
    chunks = []
    result = providers.call_official(
        seat, "Question", "@cf/google/gemma-4-26b-a4b-it", "test-token", on_delta=chunks.append
    )
    assert captured["url"].endswith("/v1/chat/completions")
    assert "stream" not in captured["payload"]
    assert result["text"] == "Cloudflare final answer"
    assert chunks == []
