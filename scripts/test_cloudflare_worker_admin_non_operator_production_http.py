#!/usr/bin/env python3
"""Real production HTTPS/PostgREST negative probe for the Worker Admin gateway.

This is intentionally a no-op authorization probe:
- project origin is pinned to ai-council-storage-prod;
- credentials come only from GitHub Actions secrets;
- only the public publishable/anon key is accepted;
- the session is verified with /auth/v1/user;
- the RPC uses operation='deploy' with an intentionally INVALID empty payload.
  Authorization checks run before payload validation. If the test user is a
  non-operator, the gateway returns operator_not_enrolled. If it is an
  operator, it can only return another denial or invalid_payload; the Worker
  deploy helper is never reached because the payload contains no version_id.
- tokens/passwords/user identifiers/raw response bodies are never printed.
- one production security-audit row is expected when the denial is recorded.
"""
from __future__ import annotations

import base64
import json
import os
import sys
import uuid
from urllib.parse import urlsplit

import requests

EXPECTED_ORIGIN = "https://wzhsilufajemyqtednie.supabase.co"
EXPECTED_CODE = "admin_access_denied"
EXPECTED_REASON = "operator_not_enrolled"


class SafeProbeError(RuntimeError):
    """A diagnostic failure containing no credentials or response body."""


def required(name: str) -> str:
    value = os.environ.get(name, "").strip()
    if not value:
        raise SafeProbeError(f"missing configured secret: {name}")
    return value


def is_public_key(value: str) -> bool:
    if value.startswith("sb_publishable_") and len(value) > len("sb_publishable_"):
        return True
    parts = value.split(".")
    if len(parts) != 3:
        return False
    try:
        payload = parts[1] + "=" * (-len(parts[1]) % 4)
        claims = json.loads(base64.urlsafe_b64decode(payload.encode("ascii")))
        return isinstance(claims, dict) and claims.get("role") == "anon"
    except Exception:
        return False


def read_json(response: requests.Response, label: str) -> dict:
    try:
        value = response.json()
    except (ValueError, requests.JSONDecodeError):
        raise SafeProbeError(f"{label} returned a non-JSON response") from None
    if not isinstance(value, dict):
        raise SafeProbeError(f"{label} returned an unexpected response shape")
    return value


def main() -> int:
    configured_url = required("SUPABASE_URL").rstrip("/")
    publishable_key = required("SUPABASE_PUBLISHABLE_KEY")
    email = required("SUPABASE_TEST_USER_EMAIL")
    password = required("SUPABASE_TEST_USER_PASSWORD")

    parsed = urlsplit(configured_url)
    expected = urlsplit(EXPECTED_ORIGIN)
    if parsed.scheme != "https" or parsed.netloc != expected.netloc or parsed.path not in ("", "/"):
        raise SafeProbeError("configured URL is not the allowlisted production project")
    if not is_public_key(publishable_key):
        raise SafeProbeError("configured key is not a public publishable/anon key")

    session = requests.Session()
    # Do not inherit HTTP(S)_PROXY or other proxy settings from the runner
    # environment when sending production credentials or bearer tokens.
    session.trust_env = False
    access_token: str | None = None
    timeout = (5, 20)
    base_headers = {"apikey": publishable_key, "Accept": "application/json"}
    request_id = str(uuid.uuid4())

    try:
        # Issue a real HTTPS password-grant request using the dedicated
        # production test-user secrets; values are never emitted.
        try:
            auth_response = session.post(
                f"{EXPECTED_ORIGIN}/auth/v1/token",
                params={"grant_type": "password"},
                headers={**base_headers, "Content-Type": "application/json"},
                json={"email": email, "password": password},
                timeout=timeout,
                allow_redirects=False,
            )
        except requests.RequestException:
            raise SafeProbeError("production Auth HTTPS sign-in request failed") from None
        if auth_response.status_code != 200:
            raise SafeProbeError(f"production Auth sign-in rejected (HTTP {auth_response.status_code})")

        auth_data = read_json(auth_response, "production Auth")
        candidate_token = auth_data.get("access_token")
        auth_user = auth_data.get("user")
        auth_user_id = auth_user.get("id") if isinstance(auth_user, dict) else None
        if not isinstance(candidate_token, str) or not candidate_token or not isinstance(auth_user_id, str):
            raise SafeProbeError("Auth response did not contain a usable user session")
        access_token = candidate_token
        password = ""

        # Verify the session at the canonical Supabase Auth user endpoint.
        try:
            user_response = session.get(
                f"{EXPECTED_ORIGIN}/auth/v1/user",
                headers={**base_headers, "Authorization": f"Bearer {access_token}"},
                timeout=timeout,
                allow_redirects=False,
            )
        except requests.RequestException:
            raise SafeProbeError("production Auth /user verification request failed") from None
        if user_response.status_code != 200:
            raise SafeProbeError(f"production Auth /user rejected (HTTP {user_response.status_code})")
        user_data = read_json(user_response, "production Auth /user")
        if user_data.get("id") != auth_user_id or user_data.get("is_anonymous") is True:
            raise SafeProbeError("verified Auth identity mismatch or anonymous session")

        # Critical no-op safety: use deploy with empty payload. The gateway's
        # operator/AAL2 checks precede payload validation. Without version_id,
        # a mistaken operator identity cannot reach the Cloudflare deploy helper.
        payload = {
            "p_operation": "deploy",
            "p_worker_name": "rpc-deny-probe",
            "p_payload": {},
            "p_confirmation": None,
            "p_request_id": request_id,
        }
        try:
            rpc_response = session.post(
                f"{EXPECTED_ORIGIN}/rest/v1/rpc/cloudflare_worker_admin_dispatch",
                headers={
                    **base_headers,
                    "Authorization": f"Bearer {access_token}",
                    "Content-Type": "application/json",
                },
                json=payload,
                timeout=timeout,
                allow_redirects=False,
            )
        except requests.RequestException:
            raise SafeProbeError("production PostgREST RPC HTTPS request failed") from None

        rpc_data = read_json(rpc_response, "production PostgREST RPC")
        if rpc_response.status_code != 200:
            raise SafeProbeError(f"PostgREST RPC returned HTTP {rpc_response.status_code}")
        if (
            rpc_data.get("ok") is not False
            or rpc_data.get("code") != EXPECTED_CODE
            or rpc_data.get("reason") != EXPECTED_REASON
        ):
            returned_reason = rpc_data.get("reason")
            safe_reason = returned_reason if isinstance(returned_reason, str) else "unknown"
            safe_code = rpc_data.get("code")
            safe_code = safe_code if isinstance(safe_code, str) else "unknown"
            raise SafeProbeError(
                f"production RPC did not confirm a non-operator denial "
                f"(code={safe_code}, reason={safe_reason}); no Worker deploy can occur with the empty payload"
            )

        print("PRODUCTION_AUTH_SESSION=PASS")
        print("PRODUCTION_AUTH_USER_VERIFIED=PASS")
        print("PRODUCTION_POSTGREST_HTTP_STATUS=200")
        print("PRODUCTION_RPC_CODE=admin_access_denied")
        print("PRODUCTION_RPC_REASON=operator_not_enrolled")
        print(f"PRODUCTION_RPC_REQUEST_ID={request_id}")
        print("PRODUCTION_NON_OPERATOR_WORKER_ADMIN_RPC=PASS")
        return 0
    finally:
        if access_token:
            try:
                session.post(
                    f"{EXPECTED_ORIGIN}/auth/v1/logout",
                    headers={**base_headers, "Authorization": f"Bearer {access_token}"},
                    timeout=timeout,
                    allow_redirects=False,
                )
            except requests.RequestException:
                pass
        access_token = None
        password = ""
        session.close()


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except SafeProbeError as exc:
        print(f"PRODUCTION_NON_OPERATOR_WORKER_ADMIN_RPC=BLOCKED ({exc})", file=sys.stderr)
        raise SystemExit(2)
    except Exception as exc:
        print(
            f"PRODUCTION_NON_OPERATOR_WORKER_ADMIN_RPC=FAIL ({type(exc).__name__})",
            file=sys.stderr,
        )
        raise SystemExit(1)
