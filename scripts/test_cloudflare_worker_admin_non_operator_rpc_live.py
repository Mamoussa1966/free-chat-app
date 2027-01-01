#!/usr/bin/env python3
"""Real HTTP/PostgREST negative test for the non-operator Worker Admin gateway.

This test is restricted to the dedicated ai-council-storage-test project.
It uses the existing, owner-configured GitHub Actions test-user secret and
the project's public publishable key. It never prints credentials, tokens,
emails, full HTTP response bodies, or user identifiers.

The tested operation is rejected by the gateway before any Cloudflare helper
is called. One denial audit row is intentionally retained in the TEST project.
"""
from __future__ import annotations

import json
import os
import sys
import uuid
from urllib.parse import urlsplit

import requests

EXPECTED_TEST_ORIGIN = "https://pidcepvwsezdrlhxqksg.supabase.co"
EXPECTED_DENIAL = {
    "ok": False,
    "code": "admin_access_denied",
    "reason": "operator_not_enrolled",
}


class ProbeFailure(RuntimeError):
    """Safe, non-sensitive failure reason."""


def required_env(name: str) -> str:
    value = os.environ.get(name, "").strip()
    if not value:
        raise ProbeFailure(f"missing environment variable: {name}")
    return value


def safe_json(response: requests.Response) -> dict:
    try:
        data = response.json()
    except (ValueError, requests.JSONDecodeError):
        raise ProbeFailure("Supabase returned a non-JSON response") from None
    if not isinstance(data, dict):
        raise ProbeFailure("Supabase returned an unexpected response shape")
    return data


def main() -> int:
    base_url = required_env("SUPABASE_URL").rstrip("/")
    key = required_env("SUPABASE_PUBLISHABLE_KEY")
    email = required_env("SUPABASE_TEST_USER_A_EMAIL")
    password = required_env("SUPABASE_TEST_USER_A_PASSWORD")

    parsed = urlsplit(base_url)
    if parsed.scheme != "https" or parsed.netloc != urlsplit(EXPECTED_TEST_ORIGIN).netloc:
        raise ProbeFailure("target is not the allowlisted dedicated test project")
    if not (key.startswith("sb_publishable_") or key.count(".") == 2):
        raise ProbeFailure("the configured key is not a publishable/legacy anon key")

    common_headers = {
        "apikey": key,
        "Accept": "application/json",
    }
    timeout = (5, 20)
    access_token: str | None = None
    session = requests.Session()
    session.trust_env = False

    try:
        # Authenticate only against the dedicated test project's Auth endpoint.
        try:
            auth_response = session.post(
                f"{EXPECTED_TEST_ORIGIN}/auth/v1/token",
                params={"grant_type": "password"},
                headers={**common_headers, "Content-Type": "application/json"},
                json={"email": email, "password": password},
                timeout=timeout,
                allow_redirects=False,
            )
        except requests.RequestException:
            raise ProbeFailure("Auth HTTPS request failed before a usable session was issued") from None

        if auth_response.status_code != 200:
            raise ProbeFailure(f"Auth sign-in rejected (HTTP {auth_response.status_code})")

        auth_data = safe_json(auth_response)
        token = auth_data.get("access_token")
        auth_user = auth_data.get("user")
        auth_user_id = auth_user.get("id") if isinstance(auth_user, dict) else None
        if not isinstance(token, str) or not token or not isinstance(auth_user_id, str):
            raise ProbeFailure("Auth response did not contain a verified user session")
        access_token = token
        password = ""

        # Validate the live session with Supabase Auth itself, without printing identity.
        try:
            user_response = session.get(
                f"{EXPECTED_TEST_ORIGIN}/auth/v1/user",
                headers={**common_headers, "Authorization": f"Bearer {access_token}"},
                timeout=timeout,
                allow_redirects=False,
            )
        except requests.RequestException:
            raise ProbeFailure("Auth /user verification request failed") from None
        if user_response.status_code != 200:
            raise ProbeFailure(f"Auth /user verification rejected (HTTP {user_response.status_code})")
        user_data = safe_json(user_response)
        if user_data.get("id") != auth_user_id:
            raise ProbeFailure("Auth session identity did not match the verified /user identity")

        request_id = str(uuid.uuid4())
        rpc_payload = {
            "p_operation": "refresh_versions",
            "p_worker_name": "rpc-deny-probe",
            "p_payload": {},
            "p_confirmation": None,
            "p_request_id": request_id,
        }
        try:
            rpc_response = session.post(
                f"{EXPECTED_TEST_ORIGIN}/rest/v1/rpc/cloudflare_worker_admin_dispatch",
                headers={
                    **common_headers,
                    "Authorization": f"Bearer {access_token}",
                    "Content-Type": "application/json",
                },
                json=rpc_payload,
                timeout=timeout,
                allow_redirects=False,
            )
        except requests.RequestException:
            raise ProbeFailure("PostgREST RPC HTTPS request failed") from None

        rpc_data = safe_json(rpc_response)
        actual = {field: rpc_data.get(field) for field in EXPECTED_DENIAL}
        if rpc_response.status_code != 200 or actual != EXPECTED_DENIAL:
            safe_code = rpc_data.get("code") if isinstance(rpc_data.get("code"), str) else "unknown"
            safe_reason = rpc_data.get("reason") if isinstance(rpc_data.get("reason"), str) else "unknown"
            raise ProbeFailure(
                f"RPC denial assertion failed (HTTP {rpc_response.status_code}, "
                f"code={safe_code}, reason={safe_reason})"
            )

        print("AUTH_SESSION=PASS")
        print("AUTH_USER_ID_MATCH=PASS")
        print(f"POSTGREST_HTTP_STATUS={rpc_response.status_code}")
        print(f"RPC_CODE={rpc_data['code']}")
        print(f"RPC_REASON={rpc_data['reason']}")
        print(f"RPC_REQUEST_ID={request_id}")
        print("LIVE_NON_OPERATOR_WORKER_ADMIN_RPC=PASS")
        return 0
    finally:
        # Revoke the test session best-effort; do not emit logout response data.
        if access_token:
            try:
                session.post(
                    f"{EXPECTED_TEST_ORIGIN}/auth/v1/logout",
                    headers={**common_headers, "Authorization": f"Bearer {access_token}"},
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
    except ProbeFailure as exc:
        print(f"LIVE_NON_OPERATOR_WORKER_ADMIN_RPC=BLOCKED ({exc})", file=sys.stderr)
        raise SystemExit(2)
    except Exception as exc:
        # Never echo raw requests exceptions or response bodies.
        print(f"LIVE_NON_OPERATOR_WORKER_ADMIN_RPC=FAIL ({type(exc).__name__})", file=sys.stderr)
        raise SystemExit(1)
