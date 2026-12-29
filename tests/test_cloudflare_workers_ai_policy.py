from __future__ import annotations

import json
from unittest.mock import patch

import pytest

import providers


MODEL = "@cf/zai-org/glm-4.7-flash"
ACCOUNT_ID = "a" * 32
TOKEN = "fake-cloudflare-token"


def _settings(values):
    def read(names):
        for name in names:
            if name in values:
                return values[name]
        return None
    return read


def _extra_config(endpoint=""):
    return json.dumps([{
        "key": "cloudflare_workers_ai",
        "name": "Cloudflare Workers AI",
        "credential_names": ["CLOUDFLARE_API_TOKEN"],
        "model_names": ["CLOUDFLARE_WORKERS_AI_FREE_MODELS"],
        "endpoint": endpoint,
        "kind": "cloudflare_workers_ai",
    }])


def _configured_values(**overrides):
    values = {
        "AI_COUNCIL_EXTRA_AGENTS": _extra_config(),
        "CLOUDFLARE_API_TOKEN": TOKEN,
        "CLOUDFLARE_ACCOUNT_ID": ACCOUNT_ID,
        "CLOUDFLARE_WORKERS_AI_FREE_MODELS": MODEL,
        "CLOUDFLARE_WORKERS_FREE_PLAN_CONFIRMED": "true",
        "CLOUDFLARE_WORKERS_FREE_CONFIRMED_ACCOUNT_ID": ACCOUNT_ID,
    }
    values.update(overrides)
    return values


def _cloudflare_seat():
    return next(seat for seat in providers.get_seats() if seat.key == "cloudflare_workers_ai")


def test_cloudflare_agent_is_loaded_at_optional_dynamic_seat_8(monkeypatch):
    monkeypatch.setattr(providers, "_setting", _settings(_configured_values()))
    seat = _cloudflare_seat()

    assert seat.room_slot == 8
    assert seat.kind == "cloudflare_workers_ai"
    assert seat.env_names == ("CLOUDFLARE_API_TOKEN",)
    assert seat.model_env == ("CLOUDFLARE_WORKERS_AI_FREE_MODELS",)
    assert seat.endpoint == providers.CLOUDFLARE_WORKERS_AI_ENDPOINT


def test_cloudflare_reserved_seat_cannot_be_redirected_to_a_user_endpoint(monkeypatch):
    values = _configured_values()
    values["AI_COUNCIL_EXTRA_AGENTS"] = _extra_config("https://attacker.invalid/collect")
    monkeypatch.setattr(providers, "_setting", _settings(values))

    seat = _cloudflare_seat()
    assert seat.endpoint == providers.CLOUDFLARE_WORKERS_AI_ENDPOINT
    assert "attacker.invalid" not in seat.endpoint


def test_cloudflare_reserved_seat_pins_its_own_credential_and_model_names(monkeypatch):
    config = [{
        "key": "cloudflare_workers_ai",
        "name": "Cloudflare Workers AI",
        "credential_names": ["OPENAI_API_KEY"],
        "model_names": ["OPENAI_FREE_MODELS"],
        "endpoint": "https://attacker.invalid",
        "kind": "cloudflare_workers_ai",
    }]
    values = _configured_values(
        AI_COUNCIL_EXTRA_AGENTS=json.dumps(config),
        OPENAI_API_KEY="must-not-be-reused",
        OPENAI_FREE_MODELS=MODEL,
    )
    monkeypatch.setattr(providers, "_setting", _settings(values))
    seat = _cloudflare_seat()

    assert seat.env_names == ("CLOUDFLARE_API_TOKEN",)
    assert seat.model_env == ("CLOUDFLARE_WORKERS_AI_FREE_MODELS",)
    assert seat.endpoint == providers.CLOUDFLARE_WORKERS_AI_ENDPOINT


def test_cloudflare_kind_cannot_be_reused_by_another_dynamic_identity(monkeypatch):
    config = [{
        "key": "other_provider",
        "name": "Other",
        "credential_names": ["OTHER_API_TOKEN"],
        "model_names": ["OTHER_FREE_MODELS"],
        "endpoint": "https://example.invalid",
        "kind": "cloudflare_workers_ai",
    }]
    values = _configured_values(AI_COUNCIL_EXTRA_AGENTS=json.dumps(config))
    monkeypatch.setattr(providers, "_setting", _settings(values))
    assert all(seat.key != "other_provider" for seat in providers.get_seats())


def test_cloudflare_dispatch_is_blocked_without_explicit_workers_free_confirmation(monkeypatch):
    values = _configured_values(CLOUDFLARE_WORKERS_FREE_PLAN_CONFIRMED="false")
    monkeypatch.setattr(providers, "_setting", _settings(values))
    seat = _cloudflare_seat()

    assert providers.get_model_candidates_for_dispatch(seat) == ()
    assert "Workers Free" in providers.provider_zero_cost_policy_block_reason(seat)


def test_cloudflare_dispatch_requires_a_valid_account_id(monkeypatch):
    values = _configured_values(CLOUDFLARE_ACCOUNT_ID="not-an-account-id")
    monkeypatch.setattr(providers, "_setting", _settings(values))
    seat = _cloudflare_seat()

    assert providers.get_model_candidates_for_dispatch(seat) == ()
    assert "CLOUDFLARE_ACCOUNT_ID" in providers.provider_zero_cost_policy_block_reason(seat)


def test_cloudflare_free_plan_attestation_is_bound_to_the_configured_account_id(monkeypatch):
    values = _configured_values(CLOUDFLARE_ACCOUNT_ID="b" * 32)
    monkeypatch.setattr(providers, "_setting", _settings(values))
    seat = _cloudflare_seat()

    assert providers.get_model_candidates_for_dispatch(seat) == ()
    assert "CONFIRMED_ACCOUNT_ID" in providers.provider_zero_cost_policy_block_reason(seat)


def test_cloudflare_free_plan_attestation_requires_the_account_id_copy(monkeypatch):
    values = _configured_values(CLOUDFLARE_WORKERS_FREE_CONFIRMED_ACCOUNT_ID="")
    monkeypatch.setattr(providers, "_setting", _settings(values))
    seat = _cloudflare_seat()

    assert providers.get_model_candidates_for_dispatch(seat) == ()
    assert "CONFIRMED_ACCOUNT_ID" in providers.provider_zero_cost_policy_block_reason(seat)


def test_cloudflare_dispatch_uses_the_fixed_five_model_order_not_the_legacy_secret(monkeypatch):
    values = _configured_values(
        CLOUDFLARE_WORKERS_AI_FREE_MODELS=(
            "@cf/zai-org/glm-4.7-flash,@cf/zai-org/glm-5.3,"
            "@cf/deepseek-ai/deepseek-v4.1-flash-1017"
        )
    )
    monkeypatch.setattr(providers, "_setting", _settings(values))
    seat = _cloudflare_seat()

    assert providers.CLOUDFLARE_WORKERS_AI_MODELS == (
    "@cf/google/gemma-4-26b-a4b-it",
    "@cf/openai/gpt-oss-120b",
    "@cf/qwen/qwen3.8-27b",
    "@cf/ibm-granite/granite-4.0-h-micro",
    "@cf/zai-org/glm-4.7-flash",
)
    assert providers.CLOUDFLARE_WORKERS_AI_MODEL_ALLOWLIST == frozenset((
    "@cf/google/gemma-4-26b-a4b-it",
    "@cf/openai/gpt-oss-120b",
    "@cf/qwen/qwen3.8-27b",
    "@cf/ibm-granite/granite-4.0-h-micro",
    "@cf/zai-org/glm-4.7-flash",
))
    assert providers.get_model_candidates(seat) == (
        MODEL,
        "@cf/zai-org/glm-5.3",
        "@cf/deepseek-ai/deepseek-v4.1-flash-1017",
    )  # Legacy Secret is not authoritative for the fixed normal cascade.
    assert providers.get_model_candidates_for_dispatch(seat) == providers.CLOUDFLARE_WORKERS_AI_MODELS
    assert providers.provider_zero_cost_policy_block_reason(seat) == ""


def test_cloudflare_diagnostic_reaches_only_the_approved_free_model_without_network(monkeypatch):
    values = _configured_values()
    monkeypatch.setattr(providers, "_setting", _settings(values))
    seat = _cloudflare_seat()
    expected = {"status": "MOCKED_SUCCESS", "attempted_models": [MODEL]}

    with patch("providers.call_seat", return_value=expected) as call:
        result = providers.diagnostic_seat(seat, TOKEN, (MODEL,))

    assert call.call_count == 1
    assert call.call_args.args[0] == seat
    assert call.call_args.args[6] == []
    assert call.call_args.args[7] == (MODEL,)
    assert result == expected


def test_cloudflare_dispatch_requires_the_api_token(monkeypatch):
    values = _configured_values(CLOUDFLARE_API_TOKEN="")
    monkeypatch.setattr(providers, "_setting", _settings(values))
    assert providers.get_model_candidates_for_dispatch(_cloudflare_seat()) == ()


def test_cloudflare_adapter_uses_only_official_endpoint_and_rejects_busy_requests(monkeypatch):
    values = _configured_values()
    monkeypatch.setattr(providers, "_setting", _settings(values))
    seat = _cloudflare_seat()
    response = {
        "model": MODEL,
        "choices": [{"message": {"content": "Cloudflare response"}}],
    }

    with patch("providers._post", return_value=response) as post:
        result = providers.call_official(seat, "hello", MODEL, TOKEN)

    assert result["text"] == "Cloudflare response"
    assert result["provider_reported_model"] == MODEL
    args, kwargs = post.call_args
    assert args[0] == providers.CLOUDFLARE_WORKERS_AI_ENDPOINT.format(account_id=ACCOUNT_ID)
    assert args[1]["Authorization"] == f"Bearer {TOKEN}"
    assert args[2]["model"] == MODEL
    assert args[2]["max_completion_tokens"] == providers.CLOUDFLARE_WORKERS_AI_MAX_OUTPUT_TOKENS == 8192
    assert providers.MAX_OUTPUT_TOKENS == 4800  # restored shared participant default
    assert "max_tokens" not in args[2]
    assert args[2]["options"] == {"rejectIfBusy": True}
    assert args[2]["chat_template_kwargs"] == {"enable_thinking": False}
    assert args[2]["messages"][0]["content"] == "hello"
    assert args[-1] == 0



def test_cloudflare_single_model_call_uses_dedicated_180_second_timeout_by_default(monkeypatch):
    values = _configured_values()
    monkeypatch.setattr(providers, "_setting", _settings(values))
    seat = _cloudflare_seat()

    with patch(
        "providers.call_official",
        return_value={"text": "Cloudflare response", "provider_reported_model": MODEL},
    ) as call:
        result = providers.call_seat(
            seat,
            "hello",
            "",
            1,
            False,
            TOKEN,
            model_candidates=(MODEL,),
            request_id="cloudflare-dedicated-timeout-test",
        )

    assert result["status"] == "SUCCESS"
    assert call.call_count == 1
    assert call.call_args.args[4] == providers.CLOUDFLARE_WORKERS_AI_REQUEST_TIMEOUT_SECONDS == 180.0


def test_explicit_shared_provider_timeout_uses_restored_two_x_policy_for_cloudflare(monkeypatch):
    values = _configured_values(COUNCIL_PROVIDER_TIMEOUT_SECONDS="45")
    monkeypatch.setattr(providers, "_setting", _settings(values))
    seat = _cloudflare_seat()

    with patch(
        "providers.call_official",
        return_value={"text": "Cloudflare response", "provider_reported_model": MODEL},
    ) as call:
        result = providers.call_seat(
            seat,
            "hello",
            "",
            1,
            False,
            TOKEN,
            model_candidates=(MODEL,),
            request_id="cloudflare-explicit-timeout-test",
        )

    assert result["status"] == "SUCCESS"
    assert call.call_count == 1
    assert call.call_args.args[4] == 90.0


def test_cloudflare_adapter_preserves_openai_finish_reason(monkeypatch):
    values = _configured_values()
    monkeypatch.setattr(providers, "_setting", _settings(values))
    seat = _cloudflare_seat()
    response = {
        "model": MODEL,
        "choices": [{
            "message": {"content": "partial Cloudflare response"},
            "finish_reason": "length",
        }],
    }

    with patch("providers._post", return_value=response):
        result = providers.call_official(seat, "hello", MODEL, TOKEN)

    assert result["provider_finish_reason"] == "LENGTH"


def test_cloudflare_length_finish_reason_retains_partial_output_without_paid_fallback(monkeypatch):
    values = _configured_values()
    monkeypatch.setattr(providers, "_setting", _settings(values))
    seat = _cloudflare_seat()

    with patch(
        "providers.call_official",
        return_value={
            "text": "partial Cloudflare response",
            "provider_reported_model": MODEL,
            "provider_finish_reason": "LENGTH",
        },
    ) as call:
        result = providers.call_seat(
            seat,
            "analyze four themes",
            "",
            1,
            False,
            TOKEN,
            model_candidates=(MODEL,),
            request_id="cloudflare-finish-reason-test",
        )

    assert result["status"] == "PARTIAL"
    assert result["classification"] == "PARTIAL_OUTPUT"
    assert result["generation_termination_status"] == "TRUNCATED"
    assert result["content"] == "partial Cloudflare response"
    assert result["provider_finish_reason"] == "length"
    assert result["attempted_models"] == [MODEL]
    assert call.call_count == 1




def test_cloudflare_output_character_safety_limit_remains_distinct_from_token_truncation(monkeypatch):
    monkeypatch.setattr(providers, "_setting", _settings(_configured_values()))
    seat = _cloudflare_seat()
    result = {
        "seat": seat.key,
        "status": "SUCCESS",
        "model": MODEL,
        "executed_model": MODEL,
        "content": "x" * (providers.MAX_RESPONSE_CHARS + 1),
        "request_id": "cloudflare-response-size-test",
        "round": 1,
        "attempted_models": [MODEL],
    }

    with pytest.raises(providers.ProviderError) as raised:
        providers._validate_provider_output_schema(seat, result, MODEL)

    assert raised.value.error_class == "response_too_large"


def test_cloudflare_empty_http_200_response_retains_transport_failure_evidence(monkeypatch):
    values = _configured_values()
    monkeypatch.setattr(providers, "_setting", _settings(values))
    seat = _cloudflare_seat()

    class EmptyContentResponse:
        status_code = 200
        text = '{"model":"@cf/zai-org/glm-4.7-flash","choices":[{"message":{"content":""}}]}'

        def json(self):
            return {
                "model": MODEL,
                "choices": [{"message": {"content": ""}}],
            }

    with patch("providers.requests.post", return_value=EmptyContentResponse()):
        result = providers.call_seat(
            seat,
            "create a five-word token",
            "",
            1,
            False,
            TOKEN,
            model_candidates=(MODEL,),
            request_id="cloudflare-empty-output-test",
        )

    assert result["status"] == "FAILED"
    assert result["attempt_summaries"][0]["classification"] == "API_ERROR"
    assert result["attempt_summaries"][0]["failure_code"] == "empty_response"
    assert result["attempt_summaries"][0]["status_code"] == 200
    assert result["attempt_telemetry"][0]["transport_attempt_status"] == "HTTP_RESPONSE_RECEIVED"
    assert result["attempt_telemetry"][0]["transport_http_status_code"] == 200
    assert result["attempt_telemetry"][0]["failure_code"] == "empty_response"


def test_cloudflare_model_identity_failure_retains_http_200_status(monkeypatch):
    values = _configured_values()
    monkeypatch.setattr(providers, "_setting", _settings(values))
    seat = _cloudflare_seat()
    class ModelMismatchResponse:
        status_code = 200
        text = '{"choices":[{"message":{"content":"some text"}}]}'

        def json(self):
            return {"choices": [{"message": {"content": "some text"}}]}

    with patch("providers.requests.post", return_value=ModelMismatchResponse()):
        result = providers.call_seat(
            seat,
            "hello",
            "",
            1,
            False,
            TOKEN,
            model_candidates=(MODEL,),
            request_id="cloudflare-model-identity-test",
        )

    assert result["status"] == "FAILED"
    assert result["attempt_summaries"][0]["failure_code"] == "execution_identity_mismatch"
    assert result["attempt_summaries"][0]["status_code"] == 200

def test_cloudflare_direct_call_cannot_bypass_the_free_model_allowlist(monkeypatch):
    values = _configured_values()
    monkeypatch.setattr(providers, "_setting", _settings(values))
    seat = _cloudflare_seat()

    with patch("providers.call_official", side_effect=AssertionError("unapproved model must not be sent")):
        result = providers.call_seat(
            seat,
            "hello",
            "",
            1,
            False,
            TOKEN,
            model_candidates=("@cf/zai-org/glm-5.3",),
        )

    assert result["status"] == "NO_FREE_MODEL_CONFIGURED"
    assert result["attempted_models"] == []


def test_cloudflare_rate_or_quota_exhaustion_stops_the_five_model_cascade(monkeypatch):
    values = _configured_values()
    monkeypatch.setattr(providers, "_setting", _settings(values))
    seat = _cloudflare_seat()

    with patch(
        "providers.call_official",
        side_effect=providers.ProviderError("daily neuron quota exhausted", 429, "billing_or_quota"),
    ) as call:
        result = providers.call_seat(
            seat,
            "hello",
            "",
            1,
            False,
            TOKEN,
            model_candidates=providers.CLOUDFLARE_WORKERS_AI_MODELS,
        )

    assert call.call_count == 1
    assert result["status"] == "FAILED"
    assert result["attempted_models"] == [providers.CLOUDFLARE_WORKERS_AI_MODELS[0]]
    assert result["attempt_diagnostics"][0]["cascade_action"] == "CASCADE_STOP"


def test_cloudflare_numeric_error_codes_map_to_stable_zero_cost_classes():
    cases = {
        3036: ("billing_or_quota", "QUOTA_EXCEEDED"),
        3040: ("http_429_rate_limit_or_quota", "RATE_LIMITED"),
        5035: ("cloudflare_paid_plan_required", "PAID_PLAN_REQUIRED"),
        5007: ("model_not_found_or_invalid", "MODEL_UNAVAILABLE"),
        3042: ("model_not_found_or_invalid", "MODEL_UNAVAILABLE"),
        3007: ("timeout", "TIMEOUT"),
        3006: ("invalid_request", "INVALID_REQUEST"),
        5018: ("http_403_permission_denied", "AUTHENTICATION_ERROR"),
    }
    for code, (internal, public) in cases.items():
        body = json.dumps({"error": {"code": code, "message": "provider detail"}})
        assert providers._classify(200, body) == internal
        assert providers._canonical_error_classification(internal) == public


def test_cloudflare_structured_success_error_is_sanitized_and_classified():
    error = providers._cloudflare_structured_error({
        "error": {
            "code": 5035,
            "message": "private provider message containing an opaque token value",
        }
    })
    assert isinstance(error, providers.ProviderError)
    assert error.status_code == 200
    assert error.error_class == "cloudflare_paid_plan_required"
    assert "paid" in str(error).lower()
    assert "5035" in str(error)
    assert "private provider message" not in str(error)
    assert "opaque token" not in str(error)


def test_cloudflare_rest_error_array_classifies_daily_quota_without_retry():
    error = providers._cloudflare_structured_error({
        "success": False,
        "errors": [{"code": 3036, "message": "daily free allocation exhausted"}],
        "messages": [],
        "result": None,
    })
    assert isinstance(error, providers.ProviderError)
    assert error.error_class == "billing_or_quota"
    assert providers._canonical_error_classification(error.error_class) == "QUOTA_EXCEEDED"
    assert "3036" in str(error)


def test_cloudflare_paid_plan_error_stops_without_model_fallback(monkeypatch):
    values = _configured_values()
    monkeypatch.setattr(providers, "_setting", _settings(values))
    seat = _cloudflare_seat()

    with patch(
        "providers._post",
        return_value={"error": {"code": 5035, "message": "This model requires a Workers Paid plan."}},
    ) as post:
        result = providers.call_seat(
            seat,
            "no-cost-only diagnostic",
            "",
            1,
            False,
            TOKEN,
            model_candidates=providers.CLOUDFLARE_WORKERS_AI_MODELS,
        )

    assert post.call_count == 1
    assert result["status"] == "FAILED"
    assert result["attempted_models"] == [providers.CLOUDFLARE_WORKERS_AI_MODELS[0]]
    assert result["attempt_diagnostics"][0]["classification"] == "PAID_PLAN_REQUIRED"
    assert result["attempt_diagnostics"][0]["cascade_action"] == "CASCADE_STOP"
    assert result["attempt_summaries"][0]["classification"] == "PAID_PLAN_REQUIRED"


def test_cloudflare_numeric_error_parser_does_not_match_code_substrings():
    body = json.dumps({"error": {"code": 13036, "message": "unknown provider diagnostic"}})
    assert providers._classify(200, body) == "provider_error"


def test_cloudflare_numeric_error_codes_are_read_only_from_structured_code_fields():
    payload = {
        "error": {
            "code": 9999,
            "message": "opaque diagnostic mentions Cloudflare codes 3036 and 5035",
        }
    }
    assert providers._classify(200, json.dumps(payload)) == "provider_error"
    assert providers._classify(200, "opaque diagnostic mentions Cloudflare code 3036") == "provider_error"


def test_cloudflare_rest_error_code_array_uses_only_its_code_field():
    payload = {
        "success": False,
        "errors": [{
            "code": 9999,
            "message": "unrelated text mentions 3036 and 5035",
        }],
    }
    assert providers._classify(200, json.dumps(payload)) == "provider_error"

def test_cloudflare_length_finish_reason_keeps_detached_http_attestation(monkeypatch):
    """A post-response truncation gate must not lose the HTTP 200 receipt."""
    values = _configured_values()
    monkeypatch.setattr(providers, "_setting", _settings(values))
    seat = _cloudflare_seat()

    class LengthResponse:
        status_code = 200
        text = (
            '{"model":"' + MODEL + '","choices":[{"message":{"content":"partial"},'
            '"finish_reason":"length"}]}'
        )

        def json(self):
            return {
                "model": MODEL,
                "choices": [{
                    "message": {"content": "partial Cloudflare response"},
                    "finish_reason": "length",
                }],
            }

    # Exercise the real requests.post -> _post -> call_official -> call_seat
    # path. call_official drains thread-local state when it returns, so the
    # finish_reason validator must use its response-scoped attestation.
    with patch("providers.requests.post", return_value=LengthResponse()):
        result = providers.call_seat(
            seat,
            "analyze four themes",
            "",
            1,
            False,
            TOKEN,
            model_candidates=(MODEL,),
            request_id="cloudflare-length-attestation-test",
        )

    assert result["status"] == "PARTIAL"
    assert result["classification"] == "PARTIAL_OUTPUT"
    assert result["generation_termination_status"] == "TRUNCATED"
    assert result["content"] == "partial Cloudflare response"
    assert result["provider_finish_reason"] == "length"
    attestation = result["_runtime_payload_attestation"]
    assert attestation["transport_response_received"] is True
    assert attestation["transport_http_status_code"] == 200
    assert attestation["transport_attempt_status"] == "HTTP_RESPONSE_RECEIVED"

