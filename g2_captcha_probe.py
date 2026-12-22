"""Safe, isolated Supabase CAPTCHA probes for the AI Council G2 test project.

The probe sends only password-grant Auth requests to the pinned Test project.
It never creates users, persists tokens, writes application data, or returns raw
provider response bodies. It uses a generated non-existent .invalid identity so
a valid CAPTCHA can be consumed without creating an authenticated session.
"""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import re
import secrets
import uuid
from typing import Any

import requests


TEST_PROJECT_URL = "https://pidcepvwsezdrlhxqksg.supabase.co"
TEST_PUBLISHABLE_KEY_SHA256 = (
    "4466db377d54ad52d16b78002fa97e0cadfff82cd3691b143ecd93ffb0377b32"
)
TEST_AUTH_USER_AGENT = "ai-council-g2-test-auth/1"
_ALLOWED_CASES = {
    "invalid-token",
    "expired-token",
    "replay-first",
    "replay-second",
}
_ALLOWED_AUTH_ERRORS = {
    "captcha_failed",
    "invalid_credentials",
    "invalid_grant",
    "validation_failed",
    "weak_password",
}
_REQUEST_ID_RE = re.compile(r"^[A-Za-z0-9._:-]{8,128}$")


class G2CaptchaProbeError(RuntimeError):
    """Safe, fixed-message error from the isolated G2 CAPTCHA probe."""


def validate_test_probe_target(supabase_url: str, publishable_key: str) -> None:
    """Fail before network access unless both Test project and key fingerprint match."""
    normalized_url = str(supabase_url or "").strip().rstrip("/")
    key = str(publishable_key or "").strip()
    if normalized_url != TEST_PROJECT_URL:
        raise G2CaptchaProbeError("G2 CAPTCHA probe blocked: target is not the allowlisted Test project.")
    if not key.startswith("sb_publishable_"):
        raise G2CaptchaProbeError("G2 CAPTCHA probe blocked: a Supabase publishable key is required.")
    fingerprint = hashlib.sha256(key.encode("utf-8")).hexdigest()
    if fingerprint != TEST_PUBLISHABLE_KEY_SHA256:
        raise G2CaptchaProbeError("G2 CAPTCHA probe blocked: Test project key fingerprint mismatch.")


def _safe_error_code(payload: Any) -> str:
    """Extract only an allowlisted GoTrue error code; never expose response text."""
    if not isinstance(payload, dict):
        return "NOT_RETURNED"
    containers = [payload]
    for key in ("error", "data"):
        nested = payload.get(key)
        if isinstance(nested, dict):
            containers.append(nested)
            nested_error = nested.get("error")
            if isinstance(nested_error, dict):
                containers.append(nested_error)

    for container in containers:
        for field in ("error_code", "code", "type", "error"):
            value = container.get(field)
            if isinstance(value, str):
                candidate = value.strip().lower()
                if candidate in _ALLOWED_AUTH_ERRORS:
                    return candidate
    return "NOT_RETURNED"


def _safe_request_id(headers: Any) -> str:
    """Retain a request identifier only when it matches a conservative safe format."""
    if not hasattr(headers, "get"):
        return "NOT_RETURNED"
    for name in ("sb-request-id", "x-request-id", "x-kong-request-id", "cf-ray"):
        try:
            candidate = str(headers.get(name) or "").strip()
        except Exception:
            candidate = ""
        if _REQUEST_ID_RE.fullmatch(candidate):
            return candidate
    return "NOT_RETURNED"


def _classify_response(status_code: int, error_code: str) -> str:
    if status_code == 400 and error_code == "captcha_failed":
        return "CAPTCHA_REJECTED"
    if status_code == 400 and error_code in {"invalid_credentials", "invalid_grant"}:
        return "CAPTCHA_ACCEPTED_CREDENTIALS_REJECTED"
    if status_code == 429:
        return "RATE_LIMITED"
    if 200 <= status_code < 300:
        return "UNEXPECTED_AUTH_SUCCESS"
    return "OTHER_AUTH_REJECTION"


def run_test_captcha_probe(
    case: str,
    captcha_token: str,
    *,
    supabase_url: str,
    publishable_key: str,
    transport: Any | None = None,
) -> dict[str, Any]:
    """Send one controlled password-grant probe and return a redacted result.

    The caller must keep a real Turnstile token only in transient server memory.
    No token, email, generated password, API key, or raw response body is returned.
    """
    if case not in _ALLOWED_CASES:
        raise G2CaptchaProbeError("G2 CAPTCHA probe blocked: unsupported test case.")
    validate_test_probe_target(supabase_url, publishable_key)

    token = str(captcha_token or "")
    if (
        not token
        or len(token) > 2048
        or token != token.strip()
        or any(ord(character) < 33 or ord(character) == 127 for character in token)
    ):
        raise G2CaptchaProbeError("G2 CAPTCHA probe blocked: token format is not eligible for server verification.")

    # Reserved .invalid identity and random password make successful login
    # impossible. A valid CAPTCHA is consumed before GoTrue rejects credentials.
    probe_email = f"g2-captcha-probe-{uuid.uuid4().hex}@example.invalid"
    probe_password = secrets.token_urlsafe(32)
    payload = {
        "email": probe_email,
        "password": probe_password,
        "gotrue_meta_security": {"captcha_token": token},
    }
    headers = {
        "apikey": str(publishable_key).strip(),
        "Accept": "application/json",
        "Content-Type": "application/json",
        "User-Agent": TEST_AUTH_USER_AGENT,
    }
    requester = transport if transport is not None else requests
    try:
        response = requester.post(
            f"{TEST_PROJECT_URL}/auth/v1/token?grant_type=password",
            json=payload,
            headers=headers,
            timeout=10.0,
        )
    except requests.RequestException:
        raise G2CaptchaProbeError("G2 CAPTCHA probe could not reach the isolated Test Auth endpoint.") from None
    except Exception:
        raise G2CaptchaProbeError("G2 CAPTCHA probe did not complete; no raw exception was retained.") from None

    try:
        status_code = int(getattr(response, "status_code", 0) or 0)
    except (TypeError, ValueError):
        status_code = 0
    try:
        response_payload = response.json()
    except Exception:
        response_payload = {}
    error_code = _safe_error_code(response_payload)

    return {
        "schema": "ai-council-g2-captcha-probe/v1",
        "case": case,
        "target": "isolated-test-project",
        "user_agent_marker": TEST_AUTH_USER_AGENT,
        "occurred_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "http_status": status_code,
        "error_code": error_code,
        "outcome": _classify_response(status_code, error_code),
        "request_id": _safe_request_id(getattr(response, "headers", {})),
        "read_only_application_data": True,
        "auth_user_created": False,
        "raw_response_exported": False,
        "captcha_token_exported": False,
        "credentials_exported": False,
    }
