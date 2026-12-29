from __future__ import annotations

import json
from pathlib import Path
from unittest.mock import patch

import pytest

import providers


ACCOUNT_ID = "a" * 32
TOKEN = "fake-cloudflare-token"
PROMPT = "Explain the process and state assumptions."
EXPECTED_MODELS = (
    "@cf/google/gemma-4-26b-a4b-it",
    "@cf/openai/gpt-oss-120b",
    "@cf/qwen/qwen3.8-27b",
    "@cf/ibm-granite/granite-4.0-h-micro",
    "@cf/zai-org/glm-4.7-flash",
)


def _settings(**overrides):
    values = {
        "AI_COUNCIL_EXTRA_AGENTS": json.dumps([{
            "key": "cloudflare_workers_ai",
            "name": "Cloudflare Workers AI",
            "credential_names": ["CLOUDFLARE_API_TOKEN"],
            "model_names": ["CLOUDFLARE_WORKERS_AI_FREE_MODELS"],
            "kind": "cloudflare_workers_ai",
        }]),
        "CLOUDFLARE_API_TOKEN": TOKEN,
        "CLOUDFLARE_ACCOUNT_ID": ACCOUNT_ID,
        # Legacy configuration may still list only GLM. The normal cascade is
        # the owner-specified, code-ordered Free model list.
        "CLOUDFLARE_WORKERS_AI_FREE_MODELS": "@cf/zai-org/glm-4.7-flash",
        "CLOUDFLARE_WORKERS_FREE_PLAN_CONFIRMED": "true",
        "CLOUDFLARE_WORKERS_FREE_CONFIRMED_ACCOUNT_ID": ACCOUNT_ID,
    }
    values.update(overrides)

    def read(names):
        for name in names:
            if name in values:
                return values[name]
        return None

    return read


def _seat():
    return next(
        seat for seat in providers.get_seats()
        if seat.key == "cloudflare_workers_ai"
    )


def _call_council(seat, candidates, fake_call):
    with patch("providers.call_official", side_effect=fake_call):
        return providers.call_seat(
            seat,
            PROMPT,
            "",
            1,
            False,
            TOKEN,
            attachments=[],
            model_candidates=candidates,
            request_id="cloudflare-normal-cascade-test",
        )


def test_normal_cloudflare_candidates_are_the_five_models_in_owner_order(monkeypatch):
    monkeypatch.setattr(providers, "_setting", _settings())
    seat = _seat()

    assert providers.CLOUDFLARE_WORKERS_AI_MODELS == EXPECTED_MODELS
    assert providers.CLOUDFLARE_WORKERS_AI_MODEL_ALLOWLIST == frozenset(EXPECTED_MODELS)
    assert providers.get_model_candidates(seat) == ("@cf/zai-org/glm-4.7-flash",)
    assert providers.get_model_candidates_for_dispatch(seat) == EXPECTED_MODELS


def test_normal_council_cascade_advances_only_for_explicit_model_unavailability(monkeypatch):
    monkeypatch.setattr(providers, "_setting", _settings())
    seat = _seat()
    attempted = []

    def fake_call(*args, **kwargs):
        model = args[2]
        attempted.append(model)
        if model == EXPECTED_MODELS[0]:
            raise providers.ProviderError(
                "Cloudflare reports that this model is unavailable",
                404,
                "model_not_found_or_invalid",
            )
        return {
            "text": "Answer from the second model.",
            "provider_reported_model": model,
        }

    result = _call_council(seat, EXPECTED_MODELS, fake_call)

    assert attempted == list(EXPECTED_MODELS[:2])
    assert result["status"] == "SUCCESS"
    assert result["content"] == "Answer from the second model."
    assert result["model"] == EXPECTED_MODELS[1]
    assert result["executed_model"] == EXPECTED_MODELS[1]
    assert result["provider_reported_model"] == EXPECTED_MODELS[1]
    assert result["attempted_models"] == list(EXPECTED_MODELS[:2])
    assert result["cascade_position"] == 2
    assert result["request_id"] == "cloudflare-normal-cascade-test"


@pytest.mark.parametrize(
    "error_class",
    [
        "billing_or_quota",
        "http_429_rate_limit_or_quota",
        "cloudflare_paid_plan_required",
        "http_401_authentication_failed",
        "http_403_permission_denied",
        "timeout",
        "deadline_exceeded",
        "network",
        "api_error",
        "configuration",
        "http_404_resource_not_found",
        "provider",
    ],
)
def test_cloudflare_stops_after_every_non_model_unavailability_error(monkeypatch, error_class):
    monkeypatch.setattr(providers, "_setting", _settings())
    seat = _seat()
    attempted = []

    def fake_call(*args, **kwargs):
        attempted.append(args[2])
        raise providers.ProviderError(
            "simulated terminal provider failure",
            429 if error_class in {"billing_or_quota", "http_429_rate_limit_or_quota"} else None,
            error_class,
        )

    result = _call_council(seat, EXPECTED_MODELS, fake_call)

    assert attempted == [EXPECTED_MODELS[0]]
    assert result["status"] == "FAILED"
    assert result["attempted_models"] == [EXPECTED_MODELS[0]]
    assert result["attempt_diagnostics"][0]["cascade_action"] == "CASCADE_STOP"


@pytest.mark.parametrize(
    ("model", "expects_glm_template"),
    [
        (EXPECTED_MODELS[0], False),
        (EXPECTED_MODELS[-1], True),
    ],
)
def test_cloudflare_normal_adapter_uses_standard_payload_and_only_glm_option(
    monkeypatch, model, expects_glm_template
):
    monkeypatch.setattr(providers, "_setting", _settings())
    seat = _seat()
    response = {
        "model": model,
        "choices": [{
            "message": {"content": "Cloudflare answer."},
            "finish_reason": "stop",
        }],
    }

    with patch("providers._post", return_value=response) as post:
        result = providers.call_official(seat, PROMPT, model, TOKEN)

    assert result["text"] == "Cloudflare answer."
    assert result["provider_reported_model"] == model
    args, _kwargs = post.call_args
    assert args[0] == providers.CLOUDFLARE_WORKERS_AI_ENDPOINT.format(account_id=ACCOUNT_ID)
    assert args[2]["model"] == model
    assert args[2]["max_completion_tokens"] == providers.CLOUDFLARE_WORKERS_AI_MAX_OUTPUT_TOKENS
    assert args[2]["options"] == {"rejectIfBusy": True}
    assert ("chat_template_kwargs" in args[2]) is expects_glm_template
    assert args[5] == 0


def test_separate_comparison_path_and_button_are_absent():
    root = Path(__file__).resolve().parents[1]
    provider_source = (root / "providers.py").read_text(encoding="utf-8")
    main_source = (root / "main.py").read_text(encoding="utf-8")

    assert "diagnostic_cloudflare_comparison_model" not in provider_source
    assert "CLOUDFLARE_WORKERS_AI_COMPARISON" not in provider_source
    assert "_run_cloudflare_model_comparison_diagnostic" not in main_source
    assert "_render_cloudflare_model_comparison_results" not in main_source
    assert "cloudflare_four_model_comparison_diagnostic" not in main_source
    assert "مقارنة نماذج Cloudflare الأربعة" not in main_source
