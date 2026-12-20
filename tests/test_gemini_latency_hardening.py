import providers
from unittest.mock import patch


def test_gemini_uses_dedicated_interactive_timeout(monkeypatch):
    seat = next(s for s in providers.get_seats() if s.key == "gemini")
    seen = {}

    def fake_call_official(seat, prompt, model, credential, timeout, attachments=None, deadline=None):
        seen["timeout"] = timeout
        return "FAST_OK"

    monkeypatch.setattr(providers, "call_official", fake_call_official)
    monkeypatch.setattr(providers, "GEMINI_REQUEST_TIMEOUT", 12)
    result = providers.call_seat(seat, "hello", "", 1, False, "KEY", [], ("model-A",), None)
    assert result["status"] == "SUCCESS"
    assert seen["timeout"] == 12


def test_gemini_http_post_disables_extra_adapter_retry(monkeypatch):
    calls = []

    class Response:
        status_code = 500
        text = "temporary"
        headers = {}
        def json(self):
            return {"error": "temporary"}

    def fake_post(*args, **kwargs):
        calls.append(1)
        return Response()

    monkeypatch.setattr(providers.requests, "post", fake_post)
    try:
        providers._post(
            "https://generativelanguage.googleapis.com/v1beta/models/model-A:generateContent",
            {}, {}, 5
        )
    except providers.ProviderError:
        pass
    assert len(calls) == 1


def test_gemini_adapter_preserves_provider_finish_reason(monkeypatch):
    seat = next(s for s in providers.get_seats() if s.key == "gemini")
    response = {
        "modelVersion": "gemini-3.8-flash",
        "responseId": "finishreason123",
        "usageMetadata": {"promptTokenCount": 5, "candidatesTokenCount": 1200, "totalTokenCount": 1205},
        "candidates": [{
            "content": {"parts": [{"text": "partial response"}]},
            "finishReason": "MAX_TOKENS",
        }],
    }

    with patch("providers._post", return_value=response):
        result = providers.call_official(seat, "hello", "gemini-3.8-flash", "KEY")

    assert result["provider_finish_reason"] == "MAX_TOKENS"
    assert result["provider_model_version"] == "gemini-3.8-flash"


def test_gemini_max_tokens_response_advances_only_within_its_free_cascade(monkeypatch):
    seat = next(s for s in providers.get_seats() if s.key == "gemini")
    responses = {
        "gemini-3.8-flash": {
            "text": "incomplete Gemini response",
            "provider_reported_model": "gemini-3.8-flash",
            "provider_model_version": "gemini-3.8-flash",
            "provider_finish_reason": "MAX_TOKENS",
        },
        "gemini-3.7-flash": {
            "text": "complete Gemini response",
            "provider_reported_model": "gemini-3.7-flash",
            "provider_model_version": "gemini-3.7-flash",
            "provider_finish_reason": "STOP",
        },
    }
    calls = []

    def fake_call_official(seat, prompt, model, credential, timeout, attachments=None, deadline=None):
        calls.append(model)
        return responses[model]

    monkeypatch.setattr(providers, "call_official", fake_call_official)
    result = providers.call_seat(
        seat,
        "analyze four themes",
        "",
        1,
        False,
        "KEY",
        model_candidates=("gemini-3.8-flash", "gemini-3.7-flash"),
        request_id="gemini-finish-reason-cascade-test",
    )

    assert result["status"] == "SUCCESS"
    assert result["executed_model"] == "gemini-3.7-flash"
    assert result["content"] == "complete Gemini response"
    assert calls == ["gemini-3.8-flash", "gemini-3.7-flash"]
    assert result["attempt_diagnostics"][0]["failure_code"] == "provider_output_truncated"
    assert result["attempt_diagnostics"][0]["classification"] == "API_ERROR"
    assert result["attempt_diagnostics"][0]["cascade_action"] == "CASCADE_CONTINUE"


def test_normal_participant_output_budget_default_is_doubled_to_4800_tokens():
    assert providers.DEFAULT_MAX_OUTPUT_TOKENS == 4800
    assert providers.MAX_OUTPUT_TOKENS == 4800
