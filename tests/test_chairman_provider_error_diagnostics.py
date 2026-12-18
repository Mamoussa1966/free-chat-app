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
                "provider_error_code": "invalid_json_schema",
                "provider_error_type": "invalid_request_error",
                "provider_error_param": "response_format",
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
    assert telemetry["http_status_code"] if "http_status_code" in telemetry else telemetry["status_code"] == 400
    assert telemetry["provider_error_code"] == "invalid_json_schema"
    assert telemetry["provider_error_type"] == "invalid_request_error"
    assert telemetry["provider_error_param"] == "response_format"
    assert "test-credential" not in json.dumps(telemetry)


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
    assert "private provider detail" not in json.dumps(projected)
