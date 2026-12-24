import json

import main
import providers


def _long_groq_error_response():
    payload = {
        "error": {
            "message": "private provider detail " * 45,
            "type": "invalid_request_error",
            "code": "invalid_json_schema",
            "param": "response_format",
        }
    }
    return payload, json.dumps(payload, separators=(",", ":"))


def test_post_projects_groq_error_identifiers_before_diagnostic_truncation(monkeypatch):
    payload, body = _long_groq_error_response()
    assert len(body) > providers.MAX_ERROR_CHARS
    response = type("Response", (), {
        "status_code": 400,
        "text": body,
        "headers": {},
        "json": lambda self: payload,
    })()
    monkeypatch.setattr(providers.requests, "post", lambda *args, **kwargs: response)

    try:
        providers._post(
            "https://api.groq.com/openai/v1/chat/completions",
            {"Content-Type": "application/json"},
            {"model": "openai/gpt-oss-20b"},
            timeout=5,
            retries=0,
        )
    except providers.ProviderError as exc:
        assert exc.status_code == 400
        assert exc.provider_error_fields == {
            "provider_error_code": "invalid_json_schema",
            "provider_error_type": "invalid_request_error",
            "provider_error_param": "response_format",
        }
        # The provider message is not copied into the projected metadata.
        assert "private provider detail" not in json.dumps(exc.provider_error_fields)
    else:
        raise AssertionError("HTTP 400 must remain a provider failure")



def test_groq_failed_generation_is_reduced_to_safe_length_hash_and_request_id(monkeypatch):
    import hashlib

    generated = '{"not_the_expected_shape":"private text"}'
    payload = {
        "error": {
            "message": "schema validation failed",
            "type": "invalid_request_error",
            "code": "json_validate_failed",
            "param": "response_format",
            "failed_generation": generated,
        }
    }
    response = type("Response", (), {
        "status_code": 400,
        "text": json.dumps(payload),
        "headers": {"x-request-id": "req_20261218_abcdef12"},
        "json": lambda self: payload,
    })()
    monkeypatch.setattr(providers.requests, "post", lambda *args, **kwargs: response)

    try:
        providers._post(
            "https://api.groq.com/openai/v1/chat/completions",
            {"Content-Type": "application/json"},
            {
                "model": "openai/gpt-oss-20b",
                "response_format": {"type": "json_schema", "json_schema": {"strict": True, "schema": {"type": "object"}}},
            },
            timeout=5,
            retries=0,
        )
    except providers.ProviderError as exc:
        fields = exc.provider_error_fields
        assert fields["provider_error_code"] == "json_validate_failed"
        assert fields["provider_error_request_id"] == "req_20261218_abcdef12"
        assert fields["provider_error_failed_generation_present"] == "true"
        assert fields["provider_error_failed_generation_chars"] == str(len(generated))
        assert fields["provider_error_failed_generation_sha256"] == hashlib.sha256(generated.encode()).hexdigest()
        assert generated not in json.dumps(fields)
        assert "schema validation failed" not in json.dumps(fields)
        assert generated not in str(exc)
        assert "failed_generation" not in str(exc)
    else:
        raise AssertionError("HTTP 400 must remain a provider failure")


def test_call_seat_success_telemetry_separates_attempt_latency_from_cascade_wall_time(monkeypatch):
    import time

    seat = next(seat for seat in providers.BUILTIN_SEATS if seat.key == "gemini")
    models = ("gemini-3.8-flash", "gemini-3.7-flash")
    monkeypatch.setattr(providers, "get_model_candidates_for_dispatch", lambda current: models)
    calls = []

    def controlled_attempt(*args, **kwargs):
        model = args[2]
        calls.append(model)
        if model == models[0]:
            time.sleep(0.02)
            raise providers.ProviderError(
                "temporary service unavailable",
                503,
                "transient_provider_error",
            )
        time.sleep(0.04)
        return {
            "text": '{"result":"ready"}',
            "provider_reported_model": model,
            "provider_model_version": model,
            "provider_finish_reason": "stop",
        }

    monkeypatch.setattr(providers, "call_official", controlled_attempt)
    response = providers.call_seat(
        seat,
        "timing test prompt",
        "",
        1,
        False,
        "test-credential",
        attachments=[],
        model_candidates=models,
        request_id="chairman-cascade-timing",
        response_format={"type": "gemini_json_schema", "schema": {"type": "object"}},
        max_output_tokens=128,
        thinking_level="medium",
    )

    assert response["status"] == "SUCCESS"
    assert calls == list(models)
    assert response["attempted_models"] == list(models)
    assert len(response["attempt_telemetry"]) == 2
    failed_attempt, successful_attempt = response["attempt_telemetry"]
    assert failed_attempt["final_result"] == "FAILED"
    assert successful_attempt["final_result"] == "SUCCESS"
    assert successful_attempt["status_code"] == 200
    assert successful_attempt["transport_attempt_status"] == "HTTP_RESPONSE_RECEIVED"
    assert successful_attempt["transport_http_status_code"] == 200
    assert 0.015 <= failed_attempt["execution_time"] < 0.2
    assert 0.035 <= response["successful_attempt_latency"] < 0.2
    assert abs(
        successful_attempt["execution_time"] - response["successful_attempt_latency"]
    ) < 0.01
    # The result-level latency remains the complete cascade wall time and must
    # include both attempts; the fourth/last attempt entry must not copy it.
    assert response["latency"] >= (
        failed_attempt["execution_time"] + successful_attempt["execution_time"] - 0.01
    )
    assert response["latency"] > successful_attempt["execution_time"]
    projected = main._safe_chairman_provider_attempt_diagnostics(response, models)
    assert [row["attempt"] for row in projected] == [1, 2]
    assert abs(
        projected[1]["execution_time_seconds"] - response["successful_attempt_latency"]
    ) < 0.01
    assert projected[1]["execution_time_seconds"] < response["latency"]
    assert projected[1]["http_status_code"] == 200
    assert projected[1]["transport_attempt_status"] == "HTTP_RESPONSE_RECEIVED"



def test_gemini_attempt_timeout_is_independent_of_aggregate_chairman_cascade_budget(monkeypatch):
    import time

    seat = next(seat for seat in providers.BUILTIN_SEATS if seat.key == "gemini")
    models = ("gemini-3.8-flash", "gemini-3.6-flash")
    attempted = []

    def controlled_attempt(*args, **kwargs):
        model = args[2]
        timeout = args[4]
        deadline = args[6] if len(args) > 6 else None
        attempted.append({
            "model": model,
            "timeout": timeout,
            "deadline": deadline,
        })
        if model == models[0]:
            time.sleep(0.02)
            raise providers.ProviderError(
                "temporary service unavailable",
                503,
                "transient_provider_error",
            )
        time.sleep(0.04)
        return {
            "text": '{"result":"ready"}',
            "provider_reported_model": model,
            "provider_model_version": model,
            "provider_finish_reason": "stop",
        }

    monkeypatch.setattr(providers, "call_official", controlled_attempt)
    response = providers.call_seat(
        seat,
        "chairman timing prompt",
        "",
        1,
        False,
        "test-credential",
        attachments=[],
        model_candidates=models,
        deadline=time.monotonic() + 420.0,
        request_id="gemini-chairman-timeout-split",
        response_format={
            "type": "gemini_json_schema",
            "schema": {"type": "object", "properties": {"result": {"type": "string"}}},
        },
        max_output_tokens=128,
        thinking_level="medium",
        request_timeout_seconds=420.0,
        attempt_timeout_seconds=45.0,
    )

    assert response["status"] == "SUCCESS"
    assert response["attempted_models"] == list(models)
    assert len(attempted) == 2
    assert [row["timeout"] for row in attempted] == [45.0, 45.0]
    assert all(row["deadline"] is not None for row in attempted)
    assert attempted[1]["deadline"] == attempted[0]["deadline"]
    assert response["attempt_telemetry"][0]["timeout_seconds"] == 45.0
    assert response["attempt_telemetry"][-1]["timeout_seconds"] == 45.0
    assert response["attempt_telemetry"][0]["status_code"] == 503
    assert response["attempt_telemetry"][-1]["status_code"] == 200
    projected = main._safe_chairman_provider_attempt_diagnostics(response, models)
    assert [row["attempt"] for row in projected] == [1, 2]
    assert projected[0]["timeout_seconds"] == 45.0
    assert projected[1]["timeout_seconds"] == 45.0
    assert response["latency"] > response["successful_attempt_latency"]
    assert response["latency"] < 0.5


def test_gemini_attempt_timeout_rejects_out_of_range_value(monkeypatch):
    calls = []
    seat = next(seat for seat in providers.BUILTIN_SEATS if seat.key == "gemini")
    monkeypatch.setattr(providers, "call_official", lambda *args, **kwargs: calls.append(args))
    result = providers.call_seat(
        seat,
        "chairman prompt",
        "",
        1,
        False,
        "test-credential",
        model_candidates=("gemini-3.6-flash",),
        response_format={"type": "gemini_json_schema", "schema": {"type": "object", "properties": {"result": {"type": "string"}}}},
        max_output_tokens=128,
        thinking_level="medium",
        request_timeout_seconds=420.0,
        attempt_timeout_seconds=120.1,
    )
    assert result["status"] == "FAILED"
    assert calls == []


def test_call_seat_carries_only_safe_groq_error_identifiers_into_telemetry(monkeypatch):
    seat = providers.GROQ_CLOUD_SEAT
    monkeypatch.setattr(
        providers,
        "get_model_candidates_for_dispatch",
        lambda current: ("openai/gpt-oss-20b",),
    )
    monkeypatch.setattr(
        providers,
        "groq_free_tier_is_confirmed",
        lambda **kwargs: True,
    )

    def reject_structured_request(*args, **kwargs):
        raise providers.ProviderError(
            "HTTP 400: [diagnostic body omitted]",
            400,
            "invalid_request",
            provider_error_fields={
                "provider_error_code": "json_validate_failed",
                "provider_error_type": "invalid_request_error",
                "provider_error_param": "response_format",
                "provider_error_request_id": "req_20261220_abcdef12",
                "provider_error_failed_generation_present": "true",
                "provider_error_failed_generation_chars": "42",
                "provider_error_failed_generation_sha256": "a" * 64,
            },
        )

    monkeypatch.setattr(providers, "call_official", reject_structured_request)
    result = providers.call_seat(
        seat,
        "test-only chairman prompt",
        "",
        1,
        False,
        "test-credential",
        attachments=[],
        model_candidates=("openai/gpt-oss-20b",),
        request_id="chairman-safe-error-projection",
    )

    assert result["status"] == "FAILED"
    assert result["attempted_models"] == ["openai/gpt-oss-20b"]
    assert len(result["attempt_telemetry"]) == 1
    telemetry = result["attempt_telemetry"][0]
    assert telemetry["status_code"] == 400
    assert telemetry["provider_error_code"] == "json_validate_failed"
    assert telemetry["provider_error_type"] == "invalid_request_error"
    assert telemetry["provider_error_param"] == "response_format"
    assert telemetry["provider_error_request_id"] == "req_20261220_abcdef12"
    assert telemetry["provider_error_failed_generation_present"] == "true"
    assert telemetry["provider_error_failed_generation_chars"] == "42"
    assert telemetry["provider_error_failed_generation_sha256"] == "a" * 64
    projected = main._safe_chairman_provider_attempt_diagnostics(result, "openai/gpt-oss-20b")
    assert len(projected) == 1
    assert projected[0]["provider_error_request_id"] == "req_20261220_abcdef12"
    assert projected[0]["provider_error_failed_generation_present"] == "true"
    assert projected[0]["provider_error_failed_generation_chars"] == "42"
    assert projected[0]["provider_error_failed_generation_sha256"] == "a" * 64
    assert "test-credential" not in json.dumps(telemetry)
    assert "test-credential" not in json.dumps(projected)


def test_chairman_projection_prefers_transport_metadata_when_error_text_is_truncated():
    payload, body = _long_groq_error_response()
    truncated_diagnostic = (
        "HTTP 400; class=invalid_request; HTTP 400: "
        + body[: providers.MAX_ERROR_CHARS]
    )
    response = {
        "status": "FAILED",
        "classification": "INVALID_REQUEST",
        "error": truncated_diagnostic,
        "attempt_telemetry": [{
            "attempt": 1,
            "model": "openai/gpt-oss-20b",
            "status_code": 400,
            "transport_http_status_code": 400,
            "transport_attempt_status": "HTTP_ERROR",
            "classification": "INVALID_REQUEST",
            "failure_code": "invalid_request",
            "retryable": False,
            "execution_time": 2.144,
            "provider_error_code": "invalid_json_schema",
            "provider_error_type": "invalid_request_error",
            "provider_error_param": "response_format",
            "provider_error_request_id": "req_20261218_abcdef12",
            "provider_error_failed_generation_present": "true",
            "provider_error_failed_generation_chars": "42",
            "provider_error_failed_generation_sha256": "a" * 64,
        }],
    }

    projected = main._safe_chairman_provider_attempt_diagnostics(
        response,
        "openai/gpt-oss-20b",
    )

    assert len(projected) == 1
    assert projected[0]["http_status_code"] == 400
    assert projected[0]["provider_error_code"] == "invalid_json_schema"
    assert projected[0]["provider_error_type"] == "invalid_request_error"
    assert projected[0]["provider_error_param"] == "response_format"
    assert projected[0]["provider_error_request_id"] == "req_20261218_abcdef12"
    assert projected[0]["provider_error_failed_generation_present"] == "true"
    assert projected[0]["provider_error_failed_generation_chars"] == "42"
    assert projected[0]["provider_error_failed_generation_sha256"] == "a" * 64
    assert "private provider detail" not in json.dumps(projected)


def test_groq_chairman_json_object_mode_sets_hidden_reasoning_and_bounded_completion(monkeypatch):
    captured = {}

    def fake_post(url, headers, payload, timeout, deadline, retries=None):
        captured["url"] = url
        captured["payload"] = dict(payload)
        captured["retries"] = retries
        return {
            "model": "openai/gpt-oss-20b",
            "choices": [{
                "message": {"content": "{}"},
                "finish_reason": "stop",
            }],
            "usage": {"prompt_tokens": 10, "completion_tokens": 5, "total_tokens": 15},
        }

    monkeypatch.setattr(providers, "_post", fake_post)
    result = providers.call_official(
        providers.GROQ_CLOUD_SEAT,
        "Return exactly one valid JSON object.",
        "openai/gpt-oss-20b",
        "test-credential",
        timeout=45,
        response_format={"type": "json_object"},
        max_output_tokens=4096,
        reasoning_effort="medium",
    )

    assert captured["payload"]["response_format"] == {"type": "json_object"}
    assert captured["payload"]["reasoning_format"] == "hidden"
    assert captured["payload"]["max_completion_tokens"] == 4096
    assert captured["payload"]["reasoning_effort"] == "medium"
    assert "json_schema" not in captured["payload"]
    assert captured["retries"] == 0
    assert result["text"] == "{}"
    assert result["provider_reported_model"] == "openai/gpt-oss-20b"
    assert result["provider_finish_reason"] == "stop"


def test_groq_json_object_http_error_keeps_safe_fields_and_never_persists_failed_generation(monkeypatch):
    generated = '{"private":"must not be stored"}'
    payload = {
        "error": {
            "message": "private rejection details",
            "type": "invalid_request_error",
            "code": "json_validate_failed",
            "param": "response_format",
            "failed_generation": generated,
        }
    }
    response = type("Response", (), {
        "status_code": 400,
        "text": json.dumps(payload),
        "headers": {"x-request-id": "req_20261218_abcdef12"},
        "json": lambda self: payload,
    })()
    monkeypatch.setattr(providers.requests, "post", lambda *args, **kwargs: response)

    try:
        providers._post(
            "https://api.groq.com/openai/v1/chat/completions",
            {"Content-Type": "application/json"},
            {
                "model": "openai/gpt-oss-20b",
                "response_format": {"type": "json_object"},
            },
            timeout=5,
            retries=0,
        )
    except providers.ProviderError as exc:
        assert exc.provider_error_fields["provider_error_code"] == "json_validate_failed"
        assert exc.provider_error_fields["provider_error_request_id"] == "req_20261218_abcdef12"
        assert exc.provider_error_fields["provider_error_failed_generation_present"] == "true"
        assert generated not in str(exc)
        assert generated not in json.dumps(exc.provider_error_fields)
    else:
        raise AssertionError("HTTP 400 must remain a provider failure")
