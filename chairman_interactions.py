"""Bounded, zero-paid Gemini Interactions transport for live Chairman supervision.

This module exposes only a text-streaming, stateful interaction path. Callers must
revalidate the existing Gemini Free-tier allowlist/attestation before each turn.
It performs no retries, model discovery, grounding, tools, or paid fallback.
"""
from __future__ import annotations

import hashlib
import json
import re
from typing import Callable, Optional

import requests

GEMINI_INTERACTIONS_URL = "https://generativelanguage.googleapis.com/v1beta/interactions"
GEMINI_INTERACTIONS_MODEL = "gemini-3.8-flash"
GEMINI_INTERACTIONS_API_REVISION = "2026-05-20"
MAX_SUPERVISOR_OUTPUT_TOKENS = 160
MAX_SUPERVISOR_INPUT_CHARS = 80_000


class GeminiInteractionError(RuntimeError):
    """Sanitized transport/API failure; never retains response bodies or credentials."""

    def __init__(self, error_class: str, status_code: Optional[int] = None):
        self.error_class = str(error_class or "INTERACTION_FAILED")[:80]
        self.status_code = (
            int(status_code)
            if isinstance(status_code, int) and 100 <= status_code <= 599
            else None
        )
        super().__init__(self.error_class)


def _safe_interaction_id(value: object) -> str:
    candidate = str(value or "").strip()
    if not re.fullmatch(r"[A-Za-z0-9_-]{8,160}", candidate):
        return ""
    return candidate


def stream_gemini_interaction(
    *,
    api_key: str,
    input_text: str,
    system_instruction: str,
    previous_interaction_id: str = "",
    on_text_delta: Optional[Callable[[str], None]] = None,
    on_interaction_created: Optional[Callable[[str], None]] = None,
    timeout: tuple[float, float] = (4.0, 6.0),
    max_duration_seconds: float = 10.0,
) -> dict:
    """Stream one bounded text turn and return its server-side interaction ID.

    A subsequent turn may chain from that ID. The provider stores state while
    the request is active; the caller must delete every returned ID on closure.
    """
    key = str(api_key or "").strip()
    text = str(input_text or "")
    instruction = str(system_instruction or "").strip()
    prior_id = str(previous_interaction_id or "").strip()
    if not key or not instruction or not text:
        raise GeminiInteractionError("INTERACTION_CONFIGURATION_INVALID")
    if len(text) > MAX_SUPERVISOR_INPUT_CHARS:
        raise GeminiInteractionError("INTERACTION_INPUT_TOO_LARGE")
    if prior_id and not _safe_interaction_id(prior_id):
        raise GeminiInteractionError("INTERACTION_PREVIOUS_ID_INVALID")

    payload = {
        "model": GEMINI_INTERACTIONS_MODEL,
        "store": True,
        "stream": True,
        "system_instruction": instruction,
        "input": text,
        "generation_config": {
            "max_output_tokens": MAX_SUPERVISOR_OUTPUT_TOKENS,
            "thinking_level": "low",
        },
    }
    if prior_id:
        payload["previous_interaction_id"] = prior_id

    headers = {
        "x-goog-api-key": key,
        "Content-Type": "application/json",
        "Accept": "text/event-stream",
    }
    prepared = requests.Request(
        "POST", GEMINI_INTERACTIONS_URL, headers=headers, json=payload
    ).prepare()
    request_body = prepared.body or b""
    if isinstance(request_body, str):
        request_body = request_body.encode("utf-8")

    response = None
    interaction_id = ""
    response_model = ""
    output_parts: list[str] = []
    usage: dict = {}
    completed = False
    event_name = ""
    data_lines: list[str] = []

    def _consume_event() -> None:
        nonlocal interaction_id, response_model, usage, completed
        if not data_lines:
            return
        raw = "\n".join(data_lines).strip()
        data_lines.clear()
        if not raw or raw == "[DONE]":
            return
        try:
            event_data = json.loads(raw)
        except (TypeError, ValueError):
            raise GeminiInteractionError("INTERACTION_STREAM_INVALID_JSON")
        if not isinstance(event_data, dict):
            raise GeminiInteractionError("INTERACTION_STREAM_INVALID_EVENT")
        kind = str(event_data.get("event_type") or event_name or "").strip()
        interaction = event_data.get("interaction")
        if not isinstance(interaction, dict):
            interaction = {}
        candidate_id = _safe_interaction_id(interaction.get("id") or event_data.get("id"))
        if candidate_id:
            interaction_id = candidate_id
            if kind == "interaction.created" and callable(on_interaction_created):
                try:
                    on_interaction_created(candidate_id)
                except Exception:
                    pass
        candidate_model = str(interaction.get("model") or event_data.get("model") or "").strip()
        if candidate_model:
            response_model = candidate_model
        if kind == "step.delta":
            delta = event_data.get("delta")
            if isinstance(delta, dict) and str(delta.get("type") or "") == "text":
                fragment = str(delta.get("text") or "")
                if fragment:
                    output_parts.append(fragment)
                    if callable(on_text_delta):
                        try:
                            on_text_delta(fragment)
                        except Exception:
                            # Presentation observers must not break model transport.
                            pass
        elif kind == "interaction.completed":
            candidate_usage = interaction.get("usage") or event_data.get("usage")
            if isinstance(candidate_usage, dict):
                usage = {
                    str(name): value
                    for name, value in candidate_usage.items()
                    if name in {
                        "total_tokens", "total_input_tokens", "total_output_tokens",
                        "total_cached_tokens", "input_tokens", "output_tokens",
                    }
                    and isinstance(value, (int, float))
                    and not isinstance(value, bool)
                    and 0 <= value <= 100_000_000
                }
            completed = True
        elif kind in {"error", "interaction.failed"}:
            raise GeminiInteractionError("INTERACTION_PROVIDER_ERROR")

    started_at = __import__("time").monotonic()
    if not isinstance(max_duration_seconds, (int, float)) or not 1.0 <= float(max_duration_seconds) <= 30.0:
        raise GeminiInteractionError("INTERACTION_DURATION_INVALID")
    hard_deadline = started_at + float(max_duration_seconds)
    try:
        response = requests.post(
            GEMINI_INTERACTIONS_URL,
            headers=dict(prepared.headers),
            data=request_body,
            timeout=timeout,
            stream=True,
        )
        if response.status_code < 200 or response.status_code >= 300:
            if response.status_code == 429:
                code = "INTERACTION_RATE_LIMITED"
            elif response.status_code in {401, 403}:
                code = "INTERACTION_AUTH_REJECTED"
            elif response.status_code in {400, 404, 422}:
                code = "INTERACTION_REQUEST_REJECTED"
            elif response.status_code >= 500:
                code = "INTERACTION_PROVIDER_UNAVAILABLE"
            else:
                code = "INTERACTION_HTTP_ERROR"
            raise GeminiInteractionError(code, response.status_code)

        for raw_line in response.iter_lines(decode_unicode=True):
            if __import__("time").monotonic() >= hard_deadline:
                raise GeminiInteractionError("INTERACTION_HARD_DEADLINE_EXCEEDED")
            if raw_line is None:
                continue
            line = raw_line.decode("utf-8", errors="replace") if isinstance(raw_line, bytes) else str(raw_line)
            if line == "":
                _consume_event()
                event_name = ""
                continue
            if line.startswith(":"):
                continue
            if line.startswith("event:"):
                event_name = line[6:].strip()
            elif line.startswith("data:"):
                data_lines.append(line[5:].lstrip())
        _consume_event()
    except GeminiInteractionError:
        raise
    except requests.Timeout:
        raise GeminiInteractionError("INTERACTION_NETWORK_TIMEOUT")
    except requests.RequestException:
        raise GeminiInteractionError("INTERACTION_NETWORK_ERROR")
    except Exception as exc:
        # Never leak raw exception strings, URLs containing secrets, or request data.
        raise GeminiInteractionError(type(exc).__name__.upper()[:64]) from None
    finally:
        if response is not None:
            try:
                response.close()
            except Exception:
                pass

    if not completed:
        raise GeminiInteractionError("INTERACTION_STREAM_INCOMPLETE")
    if not interaction_id:
        raise GeminiInteractionError("INTERACTION_ID_MISSING")
    if response_model and response_model != GEMINI_INTERACTIONS_MODEL:
        raise GeminiInteractionError("INTERACTION_MODEL_IDENTITY_MISMATCH")
    return {
        "interaction_id": interaction_id,
        "model": GEMINI_INTERACTIONS_MODEL,
        "content": "".join(output_parts),
        "usage": usage,
        "request_sha256": hashlib.sha256(request_body).hexdigest(),
        "output_chars": sum(len(part) for part in output_parts),
        "completed": True,
    }


def delete_gemini_interaction(*, api_key: str, interaction_id: str, timeout: tuple[float, float] = (5.0, 8.0)) -> bool:
    """Delete one stored interaction record. No retries; 404 means already absent."""
    key = str(api_key or "").strip()
    identity = _safe_interaction_id(interaction_id)
    if not key or not identity:
        return False
    try:
        response = requests.delete(
            f"{GEMINI_INTERACTIONS_URL}/{identity}",
            headers={
                "x-goog-api-key": key,
                "Api-Revision": GEMINI_INTERACTIONS_API_REVISION,
            },
            timeout=timeout,
        )
        try:
            return response.status_code in {200, 202, 204, 404}
        finally:
            response.close()
    except requests.RequestException:
        return False
