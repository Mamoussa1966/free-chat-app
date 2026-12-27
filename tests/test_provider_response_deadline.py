import threading
import time

import pytest

import providers
from providers import ProviderError


def test_absolute_deadline_bounds_blocked_streamed_response_body(monkeypatch):
    """A body read that ignores Response.close must not pin the request thread."""
    read_started = threading.Event()
    release_body = threading.Event()
    read_finished = threading.Event()
    response_closed = threading.Event()
    request_calls = []

    class BlockingBodyResponse:
        status_code = 200
        headers = {}

        def iter_content(self, chunk_size=4096):
            read_started.set()
            # Simulate a socket read that remains blocked even when close() is
            # called from the deadline timer. The caller must still time out.
            release_body.wait(timeout=2.0)
            read_finished.set()
            yield b'{"ok": true}'

        def close(self):
            response_closed.set()

        def json(self):
            return {"ok": True}

    response = BlockingBodyResponse()

    def fake_post(*args, **kwargs):
        request_calls.append(kwargs)
        return response

    monkeypatch.setattr(providers.requests, "post", fake_post)
    started = time.monotonic()
    try:
        with pytest.raises(ProviderError) as exc:
            providers._post(
                "https://example.invalid/v1/chat/completions",
                {"Content-Type": "application/json"},
                {"model": "approved-free-model"},
                timeout=1.0,
                deadline=started + 0.25,
                retries=0,
                enforce_total_deadline=True,
            )

        elapsed = time.monotonic() - started
        assert exc.value.error_class == "deadline_exceeded"
        assert read_started.is_set()
        assert response_closed.is_set()
        assert elapsed < 0.8
        assert len(request_calls) == 1
        assert request_calls[0].get("stream") is True
    finally:
        # Release the intentionally blocked daemon reader so the test leaves no
        # lingering worker behind after proving the caller-side deadline.
        release_body.set()

    assert read_finished.wait(timeout=1.0)


def test_absolute_deadline_returns_only_after_complete_response_body(monkeypatch):
    """The worker buffers the whole body before the adapter parses JSON."""
    response_closed = threading.Event()
    request_calls = []

    class CompleteBodyResponse:
        status_code = 200
        headers = {}

        def iter_content(self, chunk_size=4096):
            yield b'{"ok":'
            yield b' true}'

        def close(self):
            response_closed.set()

        def json(self):
            return {"ok": True}

    response = CompleteBodyResponse()

    def fake_post(*args, **kwargs):
        request_calls.append(kwargs)
        return response

    monkeypatch.setattr(providers.requests, "post", fake_post)
    result = providers._post(
        "https://example.invalid/v1/chat/completions",
        {"Content-Type": "application/json"},
        {"model": "approved-free-model"},
        timeout=1.0,
        deadline=time.monotonic() + 1.0,
        retries=0,
        enforce_total_deadline=True,
    )

    assert result == {"ok": True}
    assert response_closed.is_set()
    assert len(request_calls) == 1
    assert request_calls[0].get("stream") is True
