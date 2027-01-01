from __future__ import annotations

import json
import re
import time
from typing import Any, Callable, Iterable

import requests


INTERACTIONS_ENDPOINT = "https://generativelanguage.googleapis.com/v1beta/interactions"
INTERACTIONS_DELETE_ENDPOINT = "https://generativelanguage.googleapis.com/v1beta/interactions/{interaction_id}"


class GeminiInteractionError(RuntimeError):
    """Sanitized Interactions API failure; never carries credentials or raw bodies."""

    def __init__(
        self,
        message: str,
        *,
        error_class: str,
        status_code: int | None = None,
        cascade_eligible: bool = False,
        request_may_have_run: bool = False,
    ) -> None:
        super().__init__(str(message or error_class)[:180])
        self.error_class = str(error_class or "UNKNOWN")[:64]
        self.status_code = status_code if isinstance(status_code, int) else None
        self.cascade_eligible = bool(cascade_eligible)
        self.request_may_have_run = bool(request_may_have_run)


def _error_class(status_code: int | None, body: str) -> tuple[str, bool]:
    """Classify errors conservatively for Free-tier cascade handling.

    Only an explicit pre-generation unavailable, rate/quota, or provider-side
    5xx response may advance to the next configured Gemini Free candidate.
    Auth, validation and ambiguous transport failures stop.
    """
    low = str(body or "").lower()
    if status_code in (401, 403):
        return "AUTHENTICATION_ERROR", False
    if status_code == 429:
        if any(token in low for token in ("quota", "resource_exhausted", "daily limit", "requests per day")):
            return "QUOTA_EXCEEDED", True
        return "RATE_LIMITED", True
    if status_code == 404:
        if any(token in low for token in (
            "model unavailable", "model_unavailable", "model not found",
            "model_not_found", "unsupported model", "requested model",
        )):
            return "MODEL_UNAVAILABLE", True
        return "UNKNOWN", False
    if status_code is not None and 500 <= status_code <= 599:
        return "TRANSIENT_PROVIDER_ERROR", True
    if status_code in (400, 422):
        return "INVALID_REQUEST", False
    if status_code == 408:
        return "TIMEOUT_UNCONFIRMED", False
    if any(token in low for token in ("resource_exhausted", "quota", "daily limit")):
        return "QUOTA_EXCEEDED", True
    if any(token in low for token in ("rate_limit", "rate limit", "too many requests")):
        return "RATE_LIMITED", True
    if any(token in low for token in ("model unavailable", "model_unavailable", "model not found", "model_not_found", "unsupported model")):
        return "MODEL_UNAVAILABLE", True
    return "UNKNOWN", False


def _event_payload(data: str, sse_event: str) -> tuple[str, dict[str, Any]]:
    try:
        value = json.loads(data)
    except (TypeError, ValueError):
        return str(sse_event or ""), {}
    if not isinstance(value, dict):
        return str(sse_event or ""), {}
    return str(value.get("event_type") or sse_event or ""), value


def stream_gemini_interaction(
    *,
    api_key: str,
    model: str,
    user_input: str,
    system_instruction: str,
    response_schema: dict | None = None,
    previous_interaction_id: str = "",
    max_output_tokens: int | None = 1024,
    thinking_level: str | None = "low",
    store: bool = True,
    timeout_seconds: float = 420.0,
    on_text_delta: Callable[[str], None] | None = None,
    on_interaction_created: Callable[[str, str], None] | None = None,
) -> dict[str, Any]:
    """Create one stateful, streamed Gemini Interaction using the Free API endpoint.

    The caller owns cascade selection and interaction-history cleanup. Stateful
    turns require store=true; returned IDs must be deleted by the caller after
    the Request ends. Only model_output text deltas are forwarded to the UI.
    """
    credential = str(api_key or "").strip()
    candidate = str(model or "").strip()
    prompt = str(user_input or "")
    instruction = str(system_instruction or "")
    if not credential or not candidate or not prompt or not instruction:
        raise GeminiInteractionError(
            "Interactions request is missing required inputs.",
            error_class="CONFIGURATION",
        )
    if response_schema is not None and (not isinstance(response_schema, dict) or not response_schema):
        raise GeminiInteractionError(
            "Interactions structured output schema is invalid.",
            error_class="CONFIGURATION",
        )
    stateless = store is False
    parent_id = str(previous_interaction_id or "").strip()
    if stateless and parent_id:
        raise GeminiInteractionError(
            "Stateless Gemini interactions cannot use a previous interaction ID.",
            error_class="CONFIGURATION",
        )

    payload: dict[str, Any] = {
        "model": candidate,
        "input": prompt,
        "system_instruction": instruction,
        "store": bool(store),
        "stream": True,
    }
    generation_config: dict[str, Any] = {}
    if max_output_tokens is not None:
        try:
            max_tokens = max(256, min(int(max_output_tokens), 8192))
        except (TypeError, ValueError, OverflowError):
            max_tokens = 1024
        generation_config["max_output_tokens"] = max_tokens
    level = str(thinking_level or "").strip().lower()
    if level:
        if level not in {"minimal", "low", "medium", "high"}:
            level = "low"
        generation_config["thinking_level"] = level
    if generation_config:
        payload["generation_config"] = generation_config
    if isinstance(response_schema, dict):
        payload["response_format"] = {
            "type": "text",
            "mime_type": "application/json",
            "schema": response_schema,
        }
    if parent_id:
        payload["previous_interaction_id"] = parent_id

    started = time.perf_counter()
    request_budget = max(5.0, min(float(timeout_seconds), 600.0))
    request_deadline = started + request_budget
    headers = {
        "x-goog-api-key": credential,
        "Content-Type": "application/json",
        "Accept": "text/event-stream",
    }
    try:
        response = requests.post(
            INTERACTIONS_ENDPOINT,
            headers=headers,
            json=payload,
            stream=True,
            timeout=(min(10.0, request_budget), request_budget),
        )
    except requests.Timeout as exc:
        raise GeminiInteractionError(
            "Gemini Interactions transport timed out; automatic replay is disabled.",
            error_class="NETWORK_TIMEOUT",
            cascade_eligible=False,
            request_may_have_run=True,
        ) from exc
    except requests.RequestException as exc:
        raise GeminiInteractionError(
            "Gemini Interactions transport failed; automatic replay is disabled.",
            error_class="NETWORK_ERROR",
            cascade_eligible=False,
            request_may_have_run=True,
        ) from exc

    interaction_id = ""
    reported_model = ""
    completion_status = ""
    usage: dict[str, Any] = {}
    streamed_text: list[str] = []
    step_types: dict[int, str] = {}
    active_step_type = ""
    sse_event = ""
    data_lines: list[str] = []

    def consume_event(raw_data: str, event_name: str) -> None:
        nonlocal interaction_id, reported_model, completion_status, usage, active_step_type
        if not raw_data or raw_data.strip() == "[DONE]":
            return
        event_type, event = _event_payload(raw_data, event_name)
        nested = event.get("interaction") if isinstance(event.get("interaction"), dict) else {}
        if event_type == "interaction.created":
            interaction_id = str(nested.get("id") or event.get("id") or interaction_id).strip()
            reported_model = str(nested.get("model") or event.get("model") or reported_model).strip()
            if interaction_id and callable(on_interaction_created):
                on_interaction_created(interaction_id, reported_model)
            return
        if event_type == "step.start":
            step = event.get("step") if isinstance(event.get("step"), dict) else {}
            step_index = event.get("index")
            try:
                step_index = int(step_index)
            except (TypeError, ValueError):
                step_index = -1
            active_step_type = str(step.get("type") or "").strip()
            if step_index >= 0:
                step_types[step_index] = active_step_type
            return
        if event_type == "step.delta":
            delta = event.get("delta") if isinstance(event.get("delta"), dict) else {}
            step_index = event.get("index")
            try:
                step_index = int(step_index)
            except (TypeError, ValueError):
                step_index = -1
            step_type = step_types.get(step_index, active_step_type)
            # Never forward thought, thought_summary, tool-call or non-output steps.
            if step_type == "model_output" and str(delta.get("type") or "") == "text":
                chunk = str(delta.get("text") or "")
                if chunk:
                    streamed_text.append(chunk)
                    if callable(on_text_delta):
                        on_text_delta(chunk)
            return
        if event_type == "interaction.completed":
            completion = nested if nested else event
            interaction_id = str(completion.get("id") or interaction_id).strip()
            reported_model = str(completion.get("model") or reported_model).strip()
            completion_status = str(completion.get("status") or event.get("status") or "").strip().lower()
            raw_usage = completion.get("usage") or event.get("usage")
            if isinstance(raw_usage, dict):
                usage = {
                    key: raw_usage[key]
                    for key in ("total_input_tokens", "total_output_tokens", "total_tokens", "total_thought_tokens")
                    if key in raw_usage
                }
            return
        if event_type == "error":
            error_value = event.get("error") if isinstance(event.get("error"), dict) else event
            status = error_value.get("code") or event.get("status_code")
            try:
                status_code = int(status) if status is not None else None
            except (TypeError, ValueError):
                status_code = None
            error_text = " ".join(
                str(value or "") for value in (
                    status, error_value.get("message"), error_value.get("status"),
                )
            )
            cls, may_advance = _error_class(status_code, error_text)
            raise GeminiInteractionError(
                "Gemini Interactions stream returned an error event.",
                error_class=cls,
                status_code=status_code,
                cascade_eligible=may_advance,
                request_may_have_run=bool(interaction_id),
            )

    try:
        if not response.ok:
            body = ""
            try:
                body = response.text[:4000]
            except Exception:
                body = ""
            cls, may_advance = _error_class(response.status_code, body)
            raise GeminiInteractionError(
                f"Gemini Interactions returned HTTP {int(response.status_code)}.",
                error_class=cls,
                status_code=int(response.status_code),
                cascade_eligible=may_advance,
                request_may_have_run=False,
            )

        for raw_line in response.iter_lines(decode_unicode=True):
            if time.perf_counter() >= request_deadline:
                raise GeminiInteractionError(
                    "Gemini Interactions exceeded its bounded request deadline.",
                    error_class="TIMEOUT_UNCONFIRMED",
                    request_may_have_run=True,
                )
            if raw_line is None:
                continue
            line = raw_line.decode("utf-8", errors="replace") if isinstance(raw_line, bytes) else str(raw_line)
            if not line:
                if data_lines:
                    consume_event("\n".join(data_lines), sse_event)
                    data_lines = []
                    sse_event = ""
                continue
            if line.startswith(":"):
                continue
            if line.startswith("event:"):
                sse_event = line.split(":", 1)[1].strip()
            elif line.startswith("data:"):
                data_lines.append(line.split(":", 1)[1].lstrip())
        if data_lines:
            consume_event("\n".join(data_lines), sse_event)
    except GeminiInteractionError:
        raise
    except (requests.RequestException, OSError, ValueError) as exc:
        raise GeminiInteractionError(
            "Gemini Interactions stream ended unexpectedly; automatic replay is disabled.",
            error_class="STREAM_INTERRUPTED",
            request_may_have_run=True,
        ) from exc
    finally:
        try:
            response.close()
        except Exception:
            pass

    text = "".join(streamed_text)
    if not stateless and not interaction_id:
        raise GeminiInteractionError(
            "Gemini Interactions returned no interaction identity.",
            error_class="INTERACTION_ID_MISSING",
            request_may_have_run=True,
        )
    if completion_status != "completed":
        raise GeminiInteractionError(
            "Gemini Interactions did not report a completed generation.",
            error_class="GENERATION_NOT_COMPLETED",
            request_may_have_run=True,
        )
    if not text.strip():
        raise GeminiInteractionError(
            "Gemini Interactions completed without a model_output text block.",
            error_class="EMPTY_MODEL_OUTPUT",
            request_may_have_run=True,
        )
    return {
        "interaction_id": interaction_id,
        "model": reported_model,
        "text": text,
        "status": completion_status.upper(),
        "usage": usage,
        "http_status": int(response.status_code) if isinstance(response.status_code, int) else None,
        "latency_seconds": round(max(0.0, time.perf_counter() - started), 4),
    }


def delete_gemini_interactions(api_key: str, interaction_ids: Iterable[str]) -> dict[str, int]:
    """Best-effort deletion of all server-stored turns; never retries or exposes IDs."""
    credential = str(api_key or "").strip()
    # Remove the newest child turns first, preserving their parent chain until each child is gone.
    ids = list(reversed(dict.fromkeys(str(value or "").strip() for value in interaction_ids if str(value or "").strip())))
    deleted = 0
    failed = 0
    if not credential:
        return {"deleted": 0, "failed": len(ids)}
    headers = {"x-goog-api-key": credential}
    for interaction_id in ids:
        if not re.fullmatch(r"[A-Za-z0-9_-]{8,160}", interaction_id):
            failed += 1
            continue
        try:
            response = requests.delete(
                INTERACTIONS_DELETE_ENDPOINT.format(interaction_id=interaction_id),
                headers=headers,
                timeout=(2.0, 3.0),
            )
            if response.status_code in (200, 202, 204, 404):
                deleted += 1
            else:
                failed += 1
            response.close()
        except requests.RequestException:
            failed += 1
    return {"deleted": deleted, "failed": failed}


def extract_json_string_field(text: str, field: str) -> str:
    """Extract a bounded, possibly incomplete JSON string field for safe live preview."""
    raw = str(text or "")
    if len(raw) > 250_000:
        raw = raw[-250_000:]
    match = re.search(r'"' + re.escape(str(field)) + r'"\s*:\s*"', raw)
    if not match:
        return ""
    start = match.end()
    content: list[str] = []
    escaped = False
    for character in raw[start:]:
        if escaped:
            content.append("\\" + character)
            escaped = False
            continue
        if character == "\\":
            escaped = True
            continue
        if character == '"':
            break
        content.append(character)
    candidate = "".join(content)
    # Decode a valid prefix only. Incomplete trailing escapes are ignored rather
    # than shown as malformed characters in the mobile live panel.
    for trim in range(0, min(5, len(candidate)) + 1):
        try:
            return json.loads('"' + candidate[: len(candidate) - trim] + '"')[:12_000]
        except (TypeError, ValueError):
            continue
    return ""
