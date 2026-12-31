from __future__ import annotations

import hashlib
import json
from unittest.mock import patch

import providers


MODEL = "openai/gpt-oss-20b"
API_KEY = "gsk_test_only_not_a_real_key"


def _settings(values):
    def read(names):
        for name in names:
            if name in values:
                return values[name]
        return None
    return read


def _confirmed_values(**overrides):
    values = {
        "GROQ_API_KEY": API_KEY,
        "GROQ_FREE_MODELS": MODEL,
        "GROQ_API_ZERO_COST_CONFIRMED": "true",
        "GROQ_API_ZERO_COST_CONFIRMED_KEY_SHA256": hashlib.sha256(
            API_KEY.encode("utf-8")
        ).hexdigest(),
        "GROQ_API_ZERO_COST_CONFIRMED_BILLING_TIER": "FREE",
        "GROQ_API_ZERO_COST_CONFIRMED_NO_PAID_BILLING": "true",
    }
    values.update(overrides)
    return values


def _seat():
    return next(seat for seat in providers.get_seats() if seat.key == "groq_cloud")


def test_groq_cloud_is_a_dedicated_official_seat_eight(monkeypatch):
    monkeypatch.setattr(providers, "_setting", _settings(_confirmed_values()))
    seat = _seat()
    assert seat.room_slot == 8
    assert seat.name == "Groq Cloud"
    assert seat.kind == "chat_completions"
    assert seat.endpoint == "https://api.groq.com/openai/v1/chat/completions"
    assert seat.env_names == ("GROQ_API_KEY",)
    assert seat.model_env == ("GROQ_FREE_MODELS",)


def test_groq_seat_is_added_only_when_configured_and_precedes_dynamic_agents(monkeypatch):
    config = [{
        "key": "extra_agent",
        "name": "Extra Agent",
        "credential_names": ["EXTRA_AGENT_API_KEY"],
        "model_names": ["EXTRA_AGENT_FREE_MODELS"],
        "endpoint": "https://example.invalid/v1/chat/completions",
        "kind": "chat_completions",
    }]
    monkeypatch.setattr(
        providers, "_setting",
        _settings(_confirmed_values(AI_COUNCIL_EXTRA_AGENTS=json.dumps(config))),
    )
    seats = providers.get_seats()
    groq = next(seat for seat in seats if seat.key == "groq_cloud")
    extra = next(seat for seat in seats if seat.key == "extra_agent")
    assert groq.room_slot == 8
    assert extra.room_slot == 9


def test_groq_cloud_fails_closed_without_all_free_tier_attestations(monkeypatch):
    cases = (
        {"GROQ_API_ZERO_COST_CONFIRMED": "false"},
        {"GROQ_API_ZERO_COST_CONFIRMED_BILLING_TIER": "DEVELOPER"},
        {"GROQ_API_ZERO_COST_CONFIRMED_NO_PAID_BILLING": "false"},
        {"GROQ_API_ZERO_COST_CONFIRMED_KEY_SHA256": "0" * 64},
    )
    for override in cases:
        monkeypatch.setattr(
            providers, "_setting", _settings(_confirmed_values(**override))
        )
        seat = _seat()
        assert providers.groq_free_tier_is_confirmed() is False
        assert providers.get_model_candidates_for_dispatch(seat) == ()
        assert providers.provider_zero_cost_policy_block_reason(seat)


def test_groq_seat_is_absent_until_an_api_key_is_configured(monkeypatch):
    monkeypatch.setattr(
        providers, "_setting", _settings(_confirmed_values(GROQ_API_KEY=""))
    )
    assert not any(seat.key == "groq_cloud" for seat in providers.get_seats())


def test_groq_key_attestation_is_bound_to_the_exact_active_key(monkeypatch):
    values = _confirmed_values()
    monkeypatch.setattr(providers, "_setting", _settings(values))
    assert providers.groq_free_tier_is_confirmed(API_KEY) is True
    assert providers.groq_free_tier_is_confirmed("gsk_different_key") is False


def test_groq_dispatch_allows_only_explicit_free_models(monkeypatch):
    extra_models = ("openai/gpt-oss-120b", "qwen/qwen3.8-27b", "openai/gpt-oss-safeguard-20b")
    values = _confirmed_values(
        GROQ_FREE_MODELS=",".join((MODEL, *extra_models, "unknown/paid-model"))
    )
    monkeypatch.setattr(providers, "_setting", _settings(values))
    assert providers.get_model_candidates_for_dispatch(_seat()) == (MODEL, *extra_models)
    assert providers.GROQ_CLOUD_MODEL_ALLOWLIST == frozenset((MODEL, *extra_models))


def test_groq_direct_call_cannot_bypass_model_allowlist(monkeypatch):
    monkeypatch.setattr(providers, "_setting", _settings(_confirmed_values()))
    with patch(
        "providers.call_official",
        side_effect=AssertionError("unapproved model must never reach transport"),
    ) as call:
        result = providers.call_seat(
            _seat(), "safe local test", "", 1, False, API_KEY,
            model_candidates=("unknown/paid-model",),
        )
    assert call.call_count == 0
    assert result["status"] == "NO_FREE_MODEL_CONFIGURED"
    assert result["attempted_models"] == []

def test_groq_direct_call_rejects_a_credential_different_from_the_attested_key(monkeypatch):
    monkeypatch.setattr(providers, "_setting", _settings(_confirmed_values()))
    with patch(
        "providers.call_official",
        side_effect=AssertionError("mismatched credential must never reach transport"),
    ) as call:
        result = providers.call_seat(
            _seat(), "safe local test", "", 1, False, "gsk_unattested_key",
            model_candidates=(MODEL,),
        )
    assert call.call_count == 0
    assert result["status"] == "NO_FREE_MODEL_CONFIGURED"
    assert result["attempted_models"] == []


def test_groq_adapter_uses_only_the_pinned_official_endpoint(monkeypatch):
    monkeypatch.setattr(providers, "_setting", _settings(_confirmed_values()))
    response = {
        "model": MODEL,
        "choices": [{"message": {"content": "GROQ_LOCAL_ADAPTER_OK"}}],
    }
    seat = _seat()
    with patch("providers._post", return_value=response) as post:
        result = providers.call_official(seat, "safe local test", MODEL, API_KEY)
    assert result["text"] == "GROQ_LOCAL_ADAPTER_OK"
    assert result["provider_reported_model"] == MODEL
    args, kwargs = post.call_args
    assert args[0] == providers.GROQ_CLOUD_ENDPOINT
    assert args[1]["Authorization"] == "Bearer " + API_KEY
    assert args[2]["model"] == MODEL
    assert args[-1] == 0


def test_groq_rate_limit_stops_without_retry_or_model_fallback(monkeypatch):
    monkeypatch.setattr(providers, "_setting", _settings(_confirmed_values()))
    seat = _seat()
    with patch(
        "providers.call_official",
        side_effect=providers.ProviderError(
            "HTTP 429: too many requests", 429, "http_429_rate_limit_or_quota"
        ),
    ) as call:
        result = providers.call_seat(
            seat, "safe local test", "", 1, False, API_KEY,
            model_candidates=(MODEL, "openai/gpt-oss-120b", "qwen/qwen3.8-27b"),
        )
    assert call.call_count == 1
    assert result["status"] == "FAILED"
    assert result["attempted_models"] == [MODEL]
    assert result["attempt_diagnostics"][0]["cascade_action"] == "CASCADE_STOP"


def test_groq_api_key_is_redacted_from_diagnostics():
    safe = providers._sanitize("authorization: Bearer " + API_KEY, (API_KEY,))
    assert API_KEY not in safe
    assert "REDACTED" in safe


def test_groq_whisper_uses_one_selected_free_model_and_supported_audio_upload(monkeypatch):
    monkeypatch.setattr(providers, "_setting", _settings(_confirmed_values()))
    calls = []

    class Response:
        status_code = 200
        headers = {"x-request-id": "unit-test-request"}

        @staticmethod
        def json():
            return {"text": "النص العربي"}

    def fake_post(url, **kwargs):
        calls.append((url, kwargs))
        return Response()

    monkeypatch.setattr(providers.requests, "post", fake_post)
    result = providers.transcribe_audio_groq(
        b"audio-bytes",
        "audio/webm;codecs=opus",
        API_KEY,
        "whisper-large-v3-turbo",
    )

    assert result["status"] == "SUCCESS"
    assert result["text"] == "النص العربي"
    assert result["model"] == "whisper-large-v3-turbo"
    assert result["attempted_models"] == ["whisper-large-v3-turbo"]
    assert result["provider_response_id"] == "unit-test-request"
    assert len(calls) == 1
    url, kwargs = calls[0]
    assert url == providers.GROQ_CLOUD_AUDIO_TRANSCRIPTIONS_ENDPOINT
    assert kwargs["data"]["model"] == "whisper-large-v3-turbo"
    assert kwargs["data"]["response_format"] == "json"
    assert kwargs["files"]["file"] == ("recording.webm", b"audio-bytes", "audio/webm")
    assert kwargs["headers"]["Authorization"] == f"Bearer {API_KEY}"
    assert kwargs["timeout"] == (5.0, providers.GROQ_VOICE_TRANSCRIPTION_TIMEOUT_SECONDS)


def test_groq_whisper_fails_closed_without_exact_free_tier_attestation(monkeypatch):
    monkeypatch.setattr(
        providers,
        "_setting",
        _settings(_confirmed_values(GROQ_API_ZERO_COST_CONFIRMED="false")),
    )
    with patch(
        "providers.requests.post",
        side_effect=AssertionError("unconfirmed Groq tier must not call the network"),
    ) as call:
        result = providers.transcribe_audio_groq(
            b"audio",
            "audio/wav",
            API_KEY,
            "whisper-large-v3",
        )
    assert result["status"] == "FAILED"
    assert "zero_cost_policy_blocked" in result["error"]
    assert call.call_count == 0


def test_groq_whisper_never_retries_or_switches_models_after_rate_limit(monkeypatch):
    monkeypatch.setattr(providers, "_setting", _settings(_confirmed_values()))

    class RateLimited:
        status_code = 429
        headers = {}

    with patch("providers.requests.post", return_value=RateLimited()) as call:
        result = providers.transcribe_audio_groq(
            b"audio",
            "audio/wav",
            API_KEY,
            "whisper-large-v3",
        )
    assert result["status"] == "FAILED"
    assert "rate_limit" in result["error"]
    assert result["attempted_models"] == ["whisper-large-v3"]
    assert call.call_count == 1


def test_groq_whisper_rejects_unlisted_model_and_oversized_audio_before_network(monkeypatch):
    monkeypatch.setattr(providers, "_setting", _settings(_confirmed_values()))
    with patch(
        "providers.requests.post",
        side_effect=AssertionError("invalid model or oversized input must not reach the API"),
    ) as call:
        bad_model = providers.transcribe_audio_groq(
            b"audio", "audio/wav", API_KEY, "whisper-paid-model"
        )
        oversized = providers.transcribe_audio_groq(
            b"x" * (providers.TRANSCRIBE_MAX_BYTES + 1),
            "audio/wav",
            API_KEY,
            "whisper-large-v3",
        )
    assert bad_model["status"] == "FAILED"
    assert "not_allowlisted" in bad_model["error"]
    assert oversized["status"] == "FAILED"
    assert "audio_too_large" in oversized["error"]
    assert call.call_count == 0
