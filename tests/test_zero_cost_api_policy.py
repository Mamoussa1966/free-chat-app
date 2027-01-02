from __future__ import annotations

import hashlib
from unittest.mock import patch

import providers


SEATS = {seat.key: seat for seat in providers.BUILTIN_SEATS}


def _setting(values):
    def read(names):
        for name in names:
            if name in values:
                return values[name]
        return None
    return read


def _confirmed_gemini_settings(api_key, project_id="ai-council-test-1"):
    return {
        "GEMINI_API_ZERO_COST_CONFIRMED": "true",
        "GEMINI_PROJECT_ID": project_id,
        "GEMINI_API_ZERO_COST_CONFIRMED_PROJECT_ID": project_id,
        "GEMINI_API_ZERO_COST_CONFIRMED_KEY_SHA256": hashlib.sha256(
            api_key.encode("utf-8")
        ).hexdigest(),
        "GEMINI_API_ZERO_COST_CONFIRMED_BILLING_TIER": "FREE",
        "GEMINI_API_ZERO_COST_CONFIRMED_KEY_TYPE": "AUTH",
    }


def test_gemini_dispatch_requires_explicit_free_tier_confirmation(monkeypatch):
    values = {
        "GEMINI_API_KEY": "fake-gemini-key",
        "GEMINI_FREE_MODELS": "gemini-3.8-flash,gemini-3.6-flash",
    }
    monkeypatch.setattr(providers, "_setting", _setting(values))

    assert providers.get_model_candidates_for_dispatch(SEATS["gemini"]) == ()
    assert "Free Tier" in providers.provider_zero_cost_policy_block_reason(SEATS["gemini"])


def test_gemini_dispatch_preserves_secret_and_enables_all_current_free_models(monkeypatch):
    configured_models = (
        "gemini-3.8-flash,gemini-3.7-flash,gemini-3.6-flash,"
        "gemini-3.5-flash,gemini-3.5-flash-lite,gemini-3-flash,"
        "gemini-3.1-flash-lite,gemini-2.5-flash,gemini-2.5-flash-lite,"
        "gemini-2.0-flash"
    )
    values = {
        "GEMINI_API_KEY": "fake-gemini-key",
        "GEMINI_FREE_MODELS": configured_models,
        **_confirmed_gemini_settings("fake-gemini-key"),
    }
    monkeypatch.setattr(providers, "_setting", _setting(values))

    # The owner Secret is read unchanged; only live dispatch normalizes aliases.
    assert providers.get_model_candidates(SEATS["gemini"]) == tuple(configured_models.split(","))
    assert providers.get_model_candidates_for_dispatch(SEATS["gemini"]) == (
        "gemini-3.8-flash",
        "gemini-3.7-flash",
        "gemini-3.6-flash",
        "gemini-3.5-flash-lite",
        "gemini-3-flash-preview",
        "gemini-3.1-flash-lite",
    )
    assert providers.provider_zero_cost_policy_block_reason(SEATS["gemini"]) == ""


def test_gemini_dispatch_excludes_unknown_and_paid_models(monkeypatch):
    values = {
        "GEMINI_API_KEY": "fake-gemini-key",
        "GEMINI_FREE_MODELS": "gemini-3.8-flash,gemini-4-argon,unknown-model",
        **_confirmed_gemini_settings("fake-gemini-key"),
    }
    monkeypatch.setattr(providers, "_setting", _setting(values))
    assert providers.get_model_candidates_for_dispatch(SEATS["gemini"]) == ("gemini-3.8-flash",)


def test_gemini_37_remains_a_distinct_free_tier_candidate(monkeypatch):
    values = {
        "GEMINI_API_KEY": "fake-gemini-key",
        "GEMINI_FREE_MODELS": "gemini-3.8-flash,gemini-3.7-flash",
        **_confirmed_gemini_settings("fake-gemini-key"),
    }
    monkeypatch.setattr(providers, "_setting", _setting(values))

    assert providers.get_model_candidates_for_dispatch(SEATS["gemini"]) == (
        "gemini-3.8-flash",
        "gemini-3.7-flash",
    )


def test_gemini_dispatch_remaps_legacy_ids_without_sending_them(monkeypatch):
    values = {
        "GEMINI_API_KEY": "fake-gemini-key",
        "GEMINI_FREE_MODELS": (
            "gemini-3.5-flash,gemini-3-flash,"
            "gemini-2.5-flash,gemini-2.5-flash-lite,gemini-2.0-flash"
        ),
        **_confirmed_gemini_settings("fake-gemini-key"),
    }
    monkeypatch.setattr(providers, "_setting", _setting(values))
    assert providers.get_model_candidates_for_dispatch(SEATS["gemini"]) == (
        "gemini-3.6-flash",
        "gemini-3-flash-preview",
        "gemini-3.5-flash-lite",
        "gemini-3.1-flash-lite",
    )


def test_unapproved_paid_api_providers_are_blocked_before_provider_dispatch(monkeypatch):
    values = {
        "OPENAI_API_KEY": "fake-openai-key",
        "OPENAI_FREE_MODELS": "gpt-example",
        "ANTHROPIC_API_KEY": "fake-claude-key",
        "CLAUDE_FREE_MODELS": "claude-sonnet-example",
        "XAI_API_KEY": "fake-xai-key",
        "GROK_FREE_MODELS": "grok-example",
        "KIMI_API_KEY": "fake-kimi-key",
        "KIMI_FREE_MODELS": "kimi-example",
        "DEEPSEEK_API_KEY": "fake-deepseek-key",
        "DEEPSEEK_FREE_MODELS": "deepseek-example",
        "GEMINI_API_ZERO_COST_CONFIRMED": "true",
    }
    monkeypatch.setattr(providers, "_setting", _setting(values))

    for key in ("openai", "claude", "grok", "kimi"):
        seat = SEATS[key]
        assert providers.get_model_candidates_for_dispatch(seat) == ()
        assert "موقوف احترازيًا" in providers.provider_zero_cost_policy_block_reason(seat)

    # DeepSeek remains visible in the registry but its token-billed API
    # cannot be dispatched under the project's strict zero-cost policy.
    deepseek = SEATS["deepseek"]
    assert deepseek.key == "deepseek"
    assert providers.get_model_candidates_for_dispatch(deepseek) == ()
    assert "سياسة التكلفة الصفرية" in providers.provider_zero_cost_policy_block_reason(deepseek)
    assert "deepseek" not in providers.ZERO_COST_API_PROVIDER_KEYS


def test_non_gemini_diagnostic_does_not_probe_or_call_provider_api(monkeypatch):
    values = {
        "OPENAI_API_KEY": "fake-openai-key",
        "OPENAI_FREE_MODELS": "gpt-example",
    }
    monkeypatch.setattr(providers, "_setting", _setting(values))
    monkeypatch.setattr(
        providers,
        "_openai_models_probe",
        lambda *_args, **_kwargs: (_ for _ in ()).throw(AssertionError("paid API probe must not run")),
    )
    monkeypatch.setattr(
        providers,
        "call_seat",
        lambda *_args, **_kwargs: (_ for _ in ()).throw(AssertionError("provider API call must not run")),
    )

    result = providers.diagnostic_seat(SEATS["openai"], "fake-openai-key", ("gpt-example",))

    assert result["status"] == "NO_FREE_MODEL_CONFIGURED"
    assert result["dispatch_reason"] == "ZERO_COST_API_POLICY_BLOCKED"
    assert result["attempted_models"] == []
    assert result["runtime_execution_events"] == []


def test_voice_transcription_is_blocked_until_free_tier_is_confirmed(monkeypatch):
    values = {"GEMINI_API_KEY": "fake-gemini-key"}
    monkeypatch.setattr(providers, "_setting", _setting(values))
    monkeypatch.setattr(
        providers.requests,
        "post",
        lambda *_args, **_kwargs: (_ for _ in ()).throw(AssertionError("transcription API must not run")),
    )

    result = providers.transcribe_audio_gemini(
        b"audio-bytes",
        "audio/wav",
        "fake-gemini-key",
        ("gemini-3.8-flash",),
    )

    assert result["status"] == "FAILED"
    assert "zero_cost_policy_blocked" in result["error"]
    assert result["attempted_models"] == []


def test_voice_transcription_ignores_unapproved_legacy_override(monkeypatch):
    values = {
        "GEMINI_API_KEY": "fake-gemini-key",
        **_confirmed_gemini_settings("fake-gemini-key"),
        "GEMINI_TRANSCRIBE_MODEL": "gemini-2.0-flash",
    }
    monkeypatch.setattr(providers, "_setting", _setting(values))

    def fixed_primary_response(url, *_args, **_kwargs):
        assert "/models/gemini-3.5-flash-lite:generateContent" in url
        return {
            "modelVersion": "gemini-3.5-flash-lite",
            "candidates": [{"content": {"parts": [{"text": "safe transcript"}]}}],
        }

    monkeypatch.setattr(providers, "_post", fixed_primary_response)
    result = providers.transcribe_audio_gemini(
        b"audio-bytes",
        "audio/wav",
        "fake-gemini-key",
        (),
    )

    assert result["status"] == "SUCCESS"
    assert result["model"] == "gemini-3.5-flash-lite"
    assert result["attempted_models"] == ["gemini-3.5-flash-lite"]



def test_gemini_project_switch_invalidates_previous_confirmation(monkeypatch):
    values = {
        "GEMINI_API_KEY": "fake-gemini-key",
        "GEMINI_FREE_MODELS": "gemini-3.8-flash",
        **_confirmed_gemini_settings("fake-gemini-key"),
    }
    values["GEMINI_PROJECT_ID"] = "different-project-123"
    monkeypatch.setattr(providers, "_setting", _setting(values))

    assert providers.get_model_candidates_for_dispatch(SEATS["gemini"]) == ()
    assert providers.gemini_free_tier_is_confirmed() is False


def test_gemini_key_rotation_invalidates_previous_confirmation(monkeypatch):
    values = {
        "GEMINI_API_KEY": "rotated-fake-key",
        "GEMINI_FREE_MODELS": "gemini-3.8-flash",
        **_confirmed_gemini_settings("fake-gemini-key"),
    }
    monkeypatch.setattr(providers, "_setting", _setting(values))

    assert providers.get_model_candidates_for_dispatch(SEATS["gemini"]) == ()
    assert providers.gemini_free_tier_is_confirmed() is False


def test_gemini_missing_project_binding_fails_closed(monkeypatch):
    values = {
        "GEMINI_API_KEY": "fake-gemini-key",
        "GEMINI_FREE_MODELS": "gemini-3.8-flash",
        "GEMINI_API_ZERO_COST_CONFIRMED": "true",
        "GEMINI_API_ZERO_COST_CONFIRMED_KEY_SHA256": hashlib.sha256(
            b"fake-gemini-key"
        ).hexdigest(),
    }
    monkeypatch.setattr(providers, "_setting", _setting(values))

    assert providers.get_model_candidates_for_dispatch(SEATS["gemini"]) == ()
    assert providers.gemini_free_tier_is_confirmed() is False


def test_voice_transcription_rejects_a_key_that_differs_from_bound_key(monkeypatch):
    values = {
        "GEMINI_API_KEY": "fake-gemini-key",
        **_confirmed_gemini_settings("fake-gemini-key"),
    }
    monkeypatch.setattr(providers, "_setting", _setting(values))
    monkeypatch.setattr(
        providers.requests,
        "post",
        lambda *_args, **_kwargs: (_ for _ in ()).throw(
            AssertionError("unbound voice key must not reach the network")
        ),
    )

    result = providers.transcribe_audio_gemini(
        b"audio-bytes", "audio/wav", "different-fake-key", ("gemini-3.8-flash",)
    )

    assert result["status"] == "FAILED"
    assert "zero_cost_policy_blocked" in result["error"]
    assert result["attempted_models"] == []


def test_boolean_only_legacy_gemini_attestation_is_rejected(monkeypatch):
    values = {
        "GEMINI_API_KEY": "existing-production-key",
        "GEMINI_FREE_MODELS": "gemini-3.1-flash-lite",
        "GEMINI_API_ZERO_COST_CONFIRMED": "true",
    }
    monkeypatch.setattr(providers, "_setting", _setting(values))

    assert providers.gemini_free_tier_is_confirmed() is False
    assert providers.gemini_free_tier_is_confirmed(api_key="existing-production-key") is False
    assert providers.get_model_candidates_for_dispatch(SEATS["gemini"]) == ()


def test_gemini_requires_free_billing_tier_and_auth_key_type(monkeypatch):
    values = {
        "GEMINI_API_KEY": "fake-gemini-key",
        "GEMINI_FREE_MODELS": "gemini-3.1-flash-lite",
        **_confirmed_gemini_settings("fake-gemini-key"),
    }
    monkeypatch.setattr(providers, "_setting", _setting(values))
    assert providers.get_model_candidates_for_dispatch(SEATS["gemini"]) == ("gemini-3.1-flash-lite",)

    for setting, bad_value in (
        ("GEMINI_API_ZERO_COST_CONFIRMED_BILLING_TIER", "PAID"),
        ("GEMINI_API_ZERO_COST_CONFIRMED_BILLING_TIER", ""),
        ("GEMINI_API_ZERO_COST_CONFIRMED_KEY_TYPE", "STANDARD"),
        ("GEMINI_API_ZERO_COST_CONFIRMED_KEY_TYPE", ""),
    ):
        changed = dict(values)
        changed[setting] = bad_value
        monkeypatch.setattr(providers, "_setting", _setting(changed))
        assert providers.gemini_free_tier_is_confirmed() is False
        assert providers.get_model_candidates_for_dispatch(SEATS["gemini"]) == ()


def test_partial_project_key_binding_still_fails_closed(monkeypatch):
    values = {
        "GEMINI_API_KEY": "fake-gemini-key",
        "GEMINI_FREE_MODELS": "gemini-3.8-flash",
        "GEMINI_API_ZERO_COST_CONFIRMED": "true",
        "GEMINI_PROJECT_ID": "ai-council-test-1",
    }
    monkeypatch.setattr(providers, "_setting", _setting(values))

    assert providers.get_model_candidates_for_dispatch(SEATS["gemini"]) == ()
    assert providers.gemini_free_tier_is_confirmed() is False

