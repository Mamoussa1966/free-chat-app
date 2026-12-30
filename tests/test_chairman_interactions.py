from __future__ import annotations

import json

import chairman_interactions as ci


class _FakeResponse:
    def __init__(self, lines, status_code=200):
        self._lines = lines
        self.status_code = status_code
        self.closed = False

    def iter_lines(self, decode_unicode=True):
        return iter(self._lines)

    def close(self):
        self.closed = True


def _sse(events):
    lines = []
    for name, value in events:
        lines.extend([f"event: {name}", "data: " + json.dumps(value), ""])
    return lines


def test_interaction_stream_sends_stateful_free_model_request_and_streams_text(monkeypatch):
    captured = {}
    response = _FakeResponse(_sse([
        ("interaction.created", {"interaction": {"id": "v1_abcdefgh1234", "model": "gemini-3.8-flash"}}),
        ("step.delta", {"delta": {"type": "text", "text": "ملاحظة "}}),
        ("step.delta", {"delta": {"type": "text", "text": "إشرافية"}}),
        ("interaction.completed", {"interaction": {"usage": {"total_input_tokens": 120, "total_output_tokens": 18}}}),
    ]))

    def fake_post(url, **kwargs):
        captured["url"] = url
        captured["kwargs"] = kwargs
        return response

    monkeypatch.setattr(ci.requests, "post", fake_post)
    chunks = []
    result = ci.stream_gemini_interaction(
        api_key="synthetic-secret",
        input_text="إجابة مشارك تجريبية",
        system_instruction="إشراف موجز",
        previous_interaction_id="v1_previous1234",
        on_text_delta=chunks.append,
    )

    body = json.loads(captured["kwargs"]["data"].decode("utf-8"))
    assert captured["url"] == ci.GEMINI_INTERACTIONS_URL
    assert body["model"] == "gemini-3.8-flash"
    assert body["store"] is True and body["stream"] is True
    assert body["previous_interaction_id"] == "v1_previous1234"
    assert body["generation_config"]["max_output_tokens"] == 160
    assert body["generation_config"]["thinking_level"] == "low"
    assert result["interaction_id"] == "v1_abcdefgh1234"
    assert result["content"] == "ملاحظة إشرافية"
    assert result["usage"]["total_input_tokens"] == 120
    assert chunks == ["ملاحظة ", "إشرافية"]
    assert response.closed is True


def test_interaction_stream_rejects_unapproved_model_identity(monkeypatch):
    response = _FakeResponse(_sse([
        ("interaction.created", {"interaction": {"id": "v1_abcdefgh1234", "model": "gemini-3.7-flash"}}),
        ("step.delta", {"delta": {"type": "text", "text": "not accepted"}}),
        ("interaction.completed", {"interaction": {}}),
    ]))
    monkeypatch.setattr(ci.requests, "post", lambda *args, **kwargs: response)

    try:
        ci.stream_gemini_interaction(
            api_key="synthetic-secret",
            input_text="test",
            system_instruction="test",
        )
    except ci.GeminiInteractionError as exc:
        assert exc.error_class == "INTERACTION_MODEL_IDENTITY_MISMATCH"
    else:
        raise AssertionError("unexpected provider model identity accepted")


def test_interaction_stream_fails_closed_when_stream_never_completes(monkeypatch):
    response = _FakeResponse(_sse([
        ("interaction.created", {"interaction": {"id": "v1_abcdefgh1234", "model": "gemini-3.8-flash"}}),
        ("step.delta", {"delta": {"type": "text", "text": "partial"}}),
    ]))
    monkeypatch.setattr(ci.requests, "post", lambda *args, **kwargs: response)

    try:
        ci.stream_gemini_interaction(
            api_key="synthetic-secret",
            input_text="test",
            system_instruction="test",
        )
    except ci.GeminiInteractionError as exc:
        assert exc.error_class == "INTERACTION_STREAM_INCOMPLETE"
    else:
        raise AssertionError("incomplete stream accepted")


def test_interaction_delete_treats_already_absent_record_as_clean(monkeypatch):
    class Response:
        status_code = 404
        closed = False

        def close(self):
            self.closed = True

    response = Response()
    calls = []
    monkeypatch.setattr(ci.requests, "delete", lambda url, **kwargs: calls.append(url) or response)
    assert ci.delete_gemini_interaction(api_key="synthetic-secret", interaction_id="v1_abcdefgh1234")
    assert calls == [ci.GEMINI_INTERACTIONS_URL + "/v1_abcdefgh1234"]
    assert response.closed is True
