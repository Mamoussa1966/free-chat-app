"""Unit tests for the live Test-project Auth/PostgREST CAPTCHA harness."""
from __future__ import annotations

import pytest

from scripts import test_supabase_auth_postgrest_live as live


class FakeAuthClient:
    def __init__(self) -> None:
        self.calls: list[dict[str, str]] = []

    def sign_in(self, email: str, password: str, *, captcha_token: str | None = None):
        self.calls.append(
            {
                "email": email,
                "password": password,
                "captcha_token": captcha_token or "",
            }
        )
        return {"user": email}


def test_each_account_sign_in_receives_a_fresh_test_turnstile_token(monkeypatch, capsys):
    auth = FakeAuthClient()
    supplied_tokens = iter(("test-token-account-a", "test-token-account-b"))
    requested_site_keys: list[str] = []

    def fake_obtain_token(site_key: str) -> str:
        requested_site_keys.append(site_key)
        return next(supplied_tokens)

    monkeypatch.setattr(live, "obtain_turnstile_token", fake_obtain_token)

    result_a = live.sign_in_with_test_captcha(auth, "a@example.test", "password-a")
    result_b = live.sign_in_with_test_captcha(auth, "b@example.test", "password-b")

    assert result_a == {"user": "a@example.test"}
    assert result_b == {"user": "b@example.test"}
    assert requested_site_keys == [
        live.TEST_TURNSTILE_SITE_KEY,
        live.TEST_TURNSTILE_SITE_KEY,
    ]
    assert [call["captcha_token"] for call in auth.calls] == [
        "test-token-account-a",
        "test-token-account-b",
    ]
    assert auth.calls[0]["captcha_token"] != auth.calls[1]["captcha_token"]

    output = capsys.readouterr()
    assert "test-token-account-a" not in output.out
    assert "test-token-account-b" not in output.out


def test_missing_turnstile_token_fails_closed_before_auth_request(monkeypatch):
    auth = FakeAuthClient()
    monkeypatch.setattr(live, "obtain_turnstile_token", lambda _site_key: "")

    with pytest.raises(RuntimeError, match="fresh one-use Test Turnstile token"):
        live.sign_in_with_test_captcha(auth, "a@example.test", "password-a")

    assert auth.calls == []
