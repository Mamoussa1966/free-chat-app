from __future__ import annotations
import providers

def test_openai_compatible_stream_assembles_answer_and_emits_deltas(monkeypatch):
    events=[{"model":"free-model","choices":[{"delta":{"content":"Hello"},"finish_reason":None}]},{"model":"free-model","choices":[{"delta":{"content":" world"},"finish_reason":None}]},{"model":"free-model","choices":[{"delta":{},"finish_reason":"stop"}]}]
    def fake(*args,**kwargs):
        for event in events: kwargs["on_event"](event)
        return events
    monkeypatch.setattr(providers,"_post_sse_events",fake)
    chunks=[]
    result=providers._post_chat_completion_stream("https://example.invalid",{},{"model":"free-model"},5,None,chunks.append)
    assert result["choices"][0]["message"]["content"]=="Hello world"
    assert result["choices"][0]["finish_reason"]=="stop"
    assert chunks==["Hello"," world"]

def test_numeric_workers_ai_delta_is_preserved_as_text(monkeypatch):
    events=[{"model":"@cf/test","choices":[{"delta":{"content":6},"finish_reason":None}]}]
    def fake(*args,**kwargs):
        for event in events: kwargs["on_event"](event)
        return events
    monkeypatch.setattr(providers,"_post_sse_events",fake)
    chunks=[]
    result=providers._post_chat_completion_stream("https://example.invalid",{}, {},5,None,chunks.append)
    assert result["choices"][0]["message"]["content"]=="6"
    assert chunks==["6"]

def test_gemini_stream_collects_text_and_identity(monkeypatch):
    events=[{"modelVersion":"gemini-3.8-flash","responseId":"response_123","candidates":[{"content":{"parts":[{"text":"Ni"}]}}]},{"modelVersion":"gemini-3.8-flash","responseId":"response_123","usageMetadata":{"totalTokenCount":12},"candidates":[{"content":{"parts":[{"text":"ckel"}]},"finishReason":"STOP"}]}]
    def fake(*args,**kwargs):
        for event in events: kwargs["on_event"](event)
        return events
    monkeypatch.setattr(providers,"_post_sse_events",fake)
    chunks=[]
    result=providers._post_gemini_stream("https://example.invalid",{}, {},5,None,chunks.append)
    assert result["modelVersion"]=="gemini-3.8-flash"
    assert result["responseId"]=="response_123"
    assert result["candidates"][0]["content"]["parts"][0]["text"]=="Nickel"
    assert result["candidates"][0]["finishReason"]=="STOP"
    assert chunks==["Ni","ckel"]
