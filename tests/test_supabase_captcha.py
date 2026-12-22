from __future__ import annotations

import time

import pytest

from supabase_auth import SupabaseAuthClient


PROJECT_URL = "https://council-auth-test.supabase.co"
PUBLISHABLE_KEY = "sb_publishable_unit_test_key"
USER_ID = "aaaaaaaa-bbbb-4ccc-8ddd-eeeeeeee0001"
CAPTCHA_TOKEN = "turnstile-test-token"


class FakeResponse:
    def __init__(self, status_code, payload):
        self.status_code = status_code
        self._payload = payload

    def json(self):
        return self._payload


class FakeAuthTransport:
    def __init__(self):
        self.calls = []

    def request(self, method, url, *, json=None, headers=None, timeout=None):
        self.calls.append(
            {
                "method": method,
                "url": url,
                "json": json,
                "headers": dict(headers or {}),
                "timeout": timeout,
            }
        )
        if url.endswith("/auth/v1/signup"):
            return FakeResponse(
                200,
                {
                    "access_token": "access-test",
                    "refresh_token": "refresh-test",
                    "expires_in": 3600,
                    "expires_at": int(time.time()) + 3600,
                },
            )
        if "/auth/v1/token?grant_type=password" in url:
            return FakeResponse(
                200,
                {
                    "access_token": "access-test",
                    "refresh_token": "refresh-test",
                    "expires_in": 3600,
                    "expires_at": int(time.time()) + 3600,
                },
            )
        if "/auth/v1/recover?redirect_to=" in url:
            return FakeResponse(200, {})
        if method == "GET" and url.endswith("/auth/v1/user"):
            return FakeResponse(200, {"id": USER_ID, "email": "person@gmail.com"})
        return FakeResponse(404, {"msg": "not found"})


def make_client():
    transport = FakeAuthTransport()
    client = SupabaseAuthClient(
        supabase_url=PROJECT_URL,
        publishable_key=PUBLISHABLE_KEY,
        session=transport,
        password_breach_checker=lambda _password: False,
    )
    return client, transport


def _call_for(transport, fragment):
    return next(call for call in transport.calls if fragment in call["url"])


def test_signup_passes_turnstile_token_using_gotrue_meta_security():
    client, transport = make_client()

    session = client.sign_up(
        "person@gmail.com",
        "Long-Password-2026!",
        captcha_token=CAPTCHA_TOKEN,
    )

    assert session.user_id == USER_ID
    signup = _call_for(transport, "/auth/v1/signup")
    assert signup["json"]["gotrue_meta_security"] == {"captcha_token": CAPTCHA_TOKEN}
    assert "captcha_token" not in signup["json"]


def test_password_signin_passes_turnstile_token_using_gotrue_meta_security():
    client, transport = make_client()

    session = client.sign_in(
        "person@gmail.com",
        "Existing-Password-2026!",
        captcha_token=CAPTCHA_TOKEN,
    )

    assert session.user_id == USER_ID
    signin = _call_for(transport, "/auth/v1/token?grant_type=password")
    assert signin["json"]["gotrue_meta_security"] == {"captcha_token": CAPTCHA_TOKEN}
    assert "captcha_token" not in signin["json"]


def test_password_recovery_passes_turnstile_token_using_gotrue_meta_security():
    client, transport = make_client()

    client.send_password_recovery(
        "person@gmail.com",
        "https://council-auth-test.example/recovery",
        captcha_token=CAPTCHA_TOKEN,
    )

    recovery = _call_for(transport, "/auth/v1/recover?")
    assert recovery["json"] == {
        "email": "person@gmail.com",
        "gotrue_meta_security": {"captcha_token": CAPTCHA_TOKEN},
    }
    assert "captcha_token" not in recovery["url"]


@pytest.mark.parametrize("operation", ["signup", "signin", "recovery"])
def test_missing_optional_captcha_token_preserves_pre_captcha_request_shape(operation):
    client, transport = make_client()

    if operation == "signup":
        client.sign_up("person@gmail.com", "Long-Password-2026!")
        call = _call_for(transport, "/auth/v1/signup")
        assert call["json"] == {
            "email": "person@gmail.com",
            "password": "Long-Password-2026!",
        }
    elif operation == "signin":
        client.sign_in("person@gmail.com", "Existing-Password-2026!")
        call = _call_for(transport, "/auth/v1/token?grant_type=password")
        assert call["json"] == {
            "email": "person@gmail.com",
            "password": "Existing-Password-2026!",
        }
    else:
        client.send_password_recovery(
            "person@gmail.com",
            "https://council-auth-test.example/recovery",
        )
        call = _call_for(transport, "/auth/v1/recover?")
        assert call["json"] == {"email": "person@gmail.com"}


@pytest.mark.parametrize("bad_token", ["token with space", " token", "token ", "token\nwith-newline", "x" * 2049])
def test_invalid_captcha_token_is_rejected_before_auth_network_request(bad_token):
    client, transport = make_client()

    with pytest.raises(ValueError, match="رمز التحقق الأمني"):
        client.sign_in(
            "person@gmail.com",
            "Existing-Password-2026!",
            captcha_token=bad_token,
        )

    assert transport.calls == []


def test_turnstile_token_at_provider_maximum_is_accepted():
    client, transport = make_client()
    boundary_token = "x" * 2048

    client.sign_in(
        "person@gmail.com",
        "Existing-Password-2026!",
        captcha_token=boundary_token,
    )

    signin = _call_for(transport, "/auth/v1/token?grant_type=password")
    assert signin["json"]["gotrue_meta_security"] == {"captcha_token": boundary_token}
