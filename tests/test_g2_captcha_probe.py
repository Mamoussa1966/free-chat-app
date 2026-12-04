from __future__ import annotations

import json

import pytest

from g2_captcha_probe import (
    G2CaptchaProbeError,
    TEST_AUTH_USER_AGENT,
    TEST_PROJECT_URL,
    run_test_captcha_probe,
    validate_test_probe_target,
)


TEST_KEY = "sb_publishable_DYeRykN5_v4KIpwfF6uY6A_yj18ggAz"


class FakeResponse:
    def __init__(self, status_code, payload, headers=None):
        self.status_code = status_code
        self._payload = payload
        self.headers = headers or {}

    def json(self):
        return self._payload


class FakeTransport:
    def __init__(self, response=None):
        self.response = response or FakeResponse(
            400,
            {"error_code": "captcha_failed", "msg": "raw body must not be exported"},
            {"sb-request-id": "01a2414f-c727-732f-aba8-597b4d2cdf81"},
        )
        self.calls = []

    def post(self, url, *, json=None, headers=None, timeout=None):
        self.calls.append({
            "url": url,
            "json": json,
            "headers": dict(headers or {}),
            "timeout": timeout,
        })
        return self.response


def test_probe_target_is_hard_pinned_to_test_project_and_key_fingerprint():
    validate_test_probe_target(TEST_PROJECT_URL, TEST_KEY)

    with pytest.raises(G2CaptchaProbeError, match="allowlisted Test project"):
        validate_test_probe_target(
            "https://wzhsilufajemyqtednie.supabase.co",
            TEST_KEY,
        )

    with pytest.raises(G2CaptchaProbeError, match="fingerprint mismatch"):
        validate_test_probe_target(TEST_PROJECT_URL, "sb_publishable_wrong")


def test_invalid_token_probe_sends_only_to_test_project_with_marker():
    transport = FakeTransport()

    result = run_test_captcha_probe(
        "invalid-token",
        "g2-intentionally-invalid-token",
        supabase_url=TEST_PROJECT_URL,
        publishable_key=TEST_KEY,
        transport=transport,
    )

    call = transport.calls[0]
    assert call["url"] == TEST_PROJECT_URL + "/auth/v1/token?grant_type=password"
    assert call["headers"]["User-Agent"] == TEST_AUTH_USER_AGENT
    assert call["json"]["gotrue_meta_security"]["captcha_token"] == "g2-intentionally-invalid-token"
    assert call["json"]["email"].endswith("@example.invalid")
    assert result["outcome"] == "CAPTCHA_REJECTED"
    assert result["error_code"] == "captcha_failed"
    assert result["request_id"] == "01a2414f-c727-732f-aba8-597b4d2cdf81"


def test_valid_token_consumption_is_distinguished_from_captcha_rejection():
    transport = FakeTransport(
        FakeResponse(400, {"error_code": "invalid_credentials"})
    )

    result = run_test_captcha_probe(
        "replay-first",
        "transient-valid-turnstile-token",
        supabase_url=TEST_PROJECT_URL,
        publishable_key=TEST_KEY,
        transport=transport,
    )

    assert result["outcome"] == "CAPTCHA_ACCEPTED_CREDENTIALS_REJECTED"
    assert result["http_status"] == 400


def test_probe_refuses_malformed_local_token_before_network():
    transport = FakeTransport()

    with pytest.raises(G2CaptchaProbeError, match="token format"):
        run_test_captcha_probe(
            "invalid-token",
            "bad token with spaces",
            supabase_url=TEST_PROJECT_URL,
            publishable_key=TEST_KEY,
            transport=transport,
        )

    assert transport.calls == []


def test_probe_result_never_exports_token_credentials_or_raw_response():
    secret_token = "UNIQUE-TOKEN-THAT-MUST-NOT-LEAK"
    transport = FakeTransport(
        FakeResponse(
            400,
            {
                "error_code": "captcha_failed",
                "msg": f"{secret_token} raw-private-response",
            },
            {"sb-request-id": "01a2414f-c727-732f-aba8-597b4d2cdf81"},
        )
    )

    result = run_test_captcha_probe(
        "expired-token",
        secret_token,
        supabase_url=TEST_PROJECT_URL,
        publishable_key=TEST_KEY,
        transport=transport,
    )
    exported = json.dumps(result)

    assert secret_token not in exported
    assert "raw-private-response" not in exported
    assert "example.invalid" not in exported
    assert "password" not in exported.lower()
    assert result["captcha_token_exported"] is False
    assert result["credentials_exported"] is False
    assert result["raw_response_exported"] is False
    assert result["auth_user_created"] is False


def test_rate_limit_is_inconclusive_not_a_captcha_pass():
    transport = FakeTransport(FakeResponse(429, {"error_code": "captcha_failed"}))

    result = run_test_captcha_probe(
        "invalid-token",
        "g2-intentionally-invalid-token",
        supabase_url=TEST_PROJECT_URL,
        publishable_key=TEST_KEY,
        transport=transport,
    )

    assert result["outcome"] == "RATE_LIMITED"
