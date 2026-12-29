from __future__ import annotations

import json
from types import SimpleNamespace
from unittest.mock import patch

import main
import providers


MODEL = "@cf/google/gemma-4-26b-a4b-it"
PROMPT = "Compare this same chemistry calculation and explain assumptions."
ACCOUNT_ID = "a" * 32
TOKEN = "fake-cloudflare-token"
EXPECTED_MODELS = (
    "@cf/google/gemma-4-26b-a4b-it",
    "@cf/openai/gpt-oss-120b",
    "@cf/qwen/qwen3.8-27b",
    "@cf/ibm-granite/granite-4.0-h-micro",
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
        # Normal Council model selection remains the existing GLM model.
        "CLOUDFLARE_WORKERS_AI_FREE_MODELS": ",".join((
            "@cf/zai-org/glm-4.7-flash",
            *EXPECTED_MODELS,
        )),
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


def test_comparison_allowlist_is_separate_from_normal_council_dispatch(monkeypatch):
    monkeypatch.setattr(providers, "_setting", _settings())
    seat = _seat()

    assert providers.CLOUDFLARE_WORKERS_AI_COMPARISON_MODELS == EXPECTED_MODELS
    assert providers.CLOUDFLARE_WORKERS_AI_MODEL_ALLOWLIST == frozenset({
        "@cf/zai-org/glm-4.7-flash",
    })
    assert providers.get_model_candidates_for_dispatch(seat) == (
        "@cf/zai-org/glm-4.7-flash",
    )


def test_single_comparison_model_uses_one_bounded_diagnostic_call(monkeypatch):
    monkeypatch.setattr(providers, "_setting", _settings())
    seat = _seat()
    calls = []

    def fake_call_official(*args, **kwargs):
        calls.append((args, kwargs))
        return {
            "text": "The comparison result.",
            "provider_reported_model": EXPECTED_MODELS[0],
            "provider_usage_metadata": {
                "prompt_tokens": 123,
                "completion_tokens": 42,
                "total_tokens": 165,
            },
        }

    monkeypatch.setattr(providers, "call_official", fake_call_official)
    result = providers.diagnostic_cloudflare_comparison_model(
        seat, TOKEN, PROMPT, EXPECTED_MODELS[0]
    )

    assert result["status"] == "SUCCESS"
    assert result["comparison_only"] is True
    assert result["diagnostic_scope"] == "CLOUDFLARE_FOUR_MODEL_COMPARISON/v1"
    assert result["model"] == EXPECTED_MODELS[0]
    assert result["provider_usage_metadata"]["total_tokens"] == 165
    assert result["provider_finish_reason"] == "NOT_REPORTED"
    assert result["generation_termination_status"] == "UNKNOWN"
    assert result["comparison_quality"] == "COMPLETION_UNCONFIRMED"
    assert len(calls) == 1
    args, kwargs = calls[0]
    assert args[:4] == (seat, PROMPT, EXPECTED_MODELS[0], TOKEN)
    assert kwargs["timeout"] == 60.0
    assert kwargs["attachments"] == []
    assert kwargs["max_output_tokens"] == 384
    assert kwargs["cloudflare_comparison"] is True


def test_comparison_fails_closed_without_workers_free_account_confirmation(monkeypatch):
    monkeypatch.setattr(
        providers,
        "_setting",
        _settings(CLOUDFLARE_WORKERS_FREE_PLAN_CONFIRMED="false"),
    )
    seat = _seat()
    monkeypatch.setattr(
        providers,
        "call_official",
        lambda *args, **kwargs: (_ for _ in ()).throw(
            AssertionError("provider call must not occur")
        ),
    )

    result = providers.diagnostic_cloudflare_comparison_model(
        seat, TOKEN, PROMPT, EXPECTED_MODELS[0]
    )

    assert result["status"] == "NO_FREE_MODEL_CONFIGURED"
    assert result["attempted_models"] == []
    assert result["runtime_execution_events"] == []


def test_comparison_rejects_unlisted_models_and_oversized_prompts_before_dispatch(monkeypatch):
    monkeypatch.setattr(providers, "_setting", _settings())
    seat = _seat()
    calls = []
    monkeypatch.setattr(
        providers,
        "call_official",
        lambda *args, **kwargs: calls.append((args, kwargs)),
    )

    invalid_model = providers.diagnostic_cloudflare_comparison_model(
        seat, TOKEN, PROMPT, "@cf/unknown/not-allowlisted"
    )
    oversized = providers.diagnostic_cloudflare_comparison_model(
        seat, TOKEN, "x" * (providers.CLOUDFLARE_WORKERS_AI_COMPARISON_MAX_PROMPT_CHARS + 1),
        EXPECTED_MODELS[0],
    )

    assert invalid_model["status"] == "DISPATCH_REJECTED"
    assert oversized["status"] == "DISPATCH_REJECTED"
    assert calls == []


def test_cloudflare_comparison_adapter_has_fixed_output_limit_and_no_retry(monkeypatch):
    monkeypatch.setattr(providers, "_setting", _settings())
    seat = _seat()
    responses = {
        "model": EXPECTED_MODELS[0],
        "choices": [{"message": {"content": "Same-prompt answer."}, "finish_reason": "stop"}],
        "usage": {"prompt_tokens": 100, "completion_tokens": 50, "total_tokens": 150},
    }

    with patch("providers._post", return_value=responses) as post:
        result = providers.call_official(
            seat,
            PROMPT,
            EXPECTED_MODELS[0],
            TOKEN,
            timeout=60.0,
            attachments=[],
            max_output_tokens=384,
            cloudflare_comparison=True,
        )

    assert result["text"] == "Same-prompt answer."
    assert result["provider_reported_model"] == EXPECTED_MODELS[0]
    assert result["provider_usage_metadata"] == {
        "prompt_tokens": 100,
        "completion_tokens": 50,
        "total_tokens": 150,
    }
    args, _kwargs = post.call_args
    assert args[0] == providers.CLOUDFLARE_WORKERS_AI_ENDPOINT.format(account_id=ACCOUNT_ID)
    assert args[2]["model"] == EXPECTED_MODELS[0]
    assert args[2]["max_completion_tokens"] == 384
    assert args[2]["options"] == {"rejectIfBusy": True}
    assert "chat_template_kwargs" not in args[2]
    assert args[5] == 0


def test_main_comparison_runs_models_in_order_with_same_prompt_without_council_lifecycle(monkeypatch):
    seat = SimpleNamespace(
        key="cloudflare_workers_ai",
        name="Cloudflare Workers AI",
        label="Cloudflare",
        kind="cloudflare_workers_ai",
        endpoint=providers.CLOUDFLARE_WORKERS_AI_ENDPOINT,
    )
    calls = []
    monkeypatch.setattr(main, "get_seats", lambda: [seat])

    def fake_model(current_seat, credential, prompt, model):
        calls.append((current_seat.key, credential, prompt, model))
        return {
            "seat": current_seat.key,
            "status": "SUCCESS",
            "classification": "SUCCESS",
            "model": model,
            "content": f"answer from {model}",
            "request_id": "",
            "round": 0,
            "comparison_only": True,
        }

    monkeypatch.setattr(main, "diagnostic_cloudflare_comparison_model", fake_model)
    monkeypatch.setattr(
        main,
        "_run_council",
        lambda *args, **kwargs: (_ for _ in ()).throw(
            AssertionError("comparison must not enter the Council lifecycle")
        ),
    )

    results = main._run_cloudflare_model_comparison_diagnostic(
        {"cloudflare_workers_ai": TOKEN},
        PROMPT,
    )

    assert [call[3] for call in calls] == list(EXPECTED_MODELS)
    assert all(call[1] == TOKEN and call[2] == PROMPT for call in calls)
    assert [row["model"] for row in results] == list(EXPECTED_MODELS)
    assert all(row["request_id"] == "" and row["round"] == 0 for row in results)
    assert len(calls) == 4


def test_main_comparison_continues_only_after_model_specific_unavailability(monkeypatch):
    seat = SimpleNamespace(
        key="cloudflare_workers_ai",
        name="Cloudflare Workers AI",
        label="Cloudflare",
        kind="cloudflare_workers_ai",
        endpoint=providers.CLOUDFLARE_WORKERS_AI_ENDPOINT,
    )
    calls = []
    monkeypatch.setattr(main, "get_seats", lambda: [seat])

    def fake_model(current_seat, credential, prompt, model):
        calls.append(model)
        if model == EXPECTED_MODELS[0]:
            return {"status": "FAILED", "classification": "MODEL_UNAVAILABLE", "model": model}
        if model == EXPECTED_MODELS[1]:
            return {"status": "FAILED", "classification": "QUOTA_EXCEEDED", "model": model}
        return {"status": "SUCCESS", "classification": "SUCCESS", "model": model}

    monkeypatch.setattr(main, "diagnostic_cloudflare_comparison_model", fake_model)
    results = main._run_cloudflare_model_comparison_diagnostic(
        {"cloudflare_workers_ai": TOKEN}, PROMPT
    )

    assert calls == list(EXPECTED_MODELS[:2])
    assert results[0]["classification"] == "MODEL_UNAVAILABLE"
    assert results[1]["classification"] == "QUOTA_EXCEEDED"
    assert [row["status"] for row in results[2:]] == ["NOT_EXECUTED", "NOT_EXECUTED"]


def test_sidebar_exposes_the_four_model_comparison_prompt_and_button():
    from pathlib import Path

    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    assert "CLOUDFLARE_WORKERS_AI_COMPARISON_MODELS" in source
    assert "سؤال المقارنة نفسه للنماذج الأربعة" in source
    assert 'key="cloudflare_four_model_comparison_diagnostic"' in source
    assert "مقارنة نماذج Cloudflare الأربعة (Workers Free فقط)" in source


def test_comparison_marks_length_finish_reason_as_truncated_without_rewriting_answer(monkeypatch):
    monkeypatch.setattr(providers, "_setting", _settings())
    seat = _seat()
    original_answer = "Original provider answer ending at the token ceiling."

    monkeypatch.setattr(
        providers,
        "call_official",
        lambda *args, **kwargs: {
            "text": original_answer,
            "provider_reported_model": EXPECTED_MODELS[0],
            "provider_finish_reason": "LENGTH",
        },
    )

    result = providers.diagnostic_cloudflare_comparison_model(
        seat, TOKEN, PROMPT, EXPECTED_MODELS[0]
    )

    assert result["status"] == "SUCCESS"
    assert result["content"] == original_answer
    assert result["provider_finish_reason"] == "LENGTH"
    assert result["generation_termination_status"] == "TRUNCATED"
    assert result["comparison_quality"] == "PARTIAL_OUTPUT"


def test_comparison_renderer_shows_original_answers_in_main_room_and_marks_truncation():
    from pathlib import Path

    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    assert "def _render_cloudflare_model_comparison_results" in source
    assert "st.code(content)" in source
    assert "الإجابة مبتورة بسبب بلوغ حد التوليد" in source
    assert "_render_cloudflare_model_comparison_results(" in source

