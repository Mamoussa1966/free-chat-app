from __future__ import annotations

import json
import time
import uuid

import pytest
import requests

import supabase_auth as auth_module
from supabase_auth import SupabaseAuthClient, SupabaseAuthError, SupabaseAuthTransientError


PROJECT_URL = "https://council-auth-test.supabase.co"
PUBLISHABLE_KEY = "sb_publishable_unit_test_key"
USER_ID = "aaaaaaaa-bbbb-4ccc-8ddd-eeeeeeee0001"
ACCESS_A = "access-user-a"
REFRESH_A = "refresh-user-a"
ACCESS_B = "access-user-b"
REFRESH_B = "refresh-user-b"


class FakeResponse:
    def __init__(self, status_code, payload):
        self.status_code = status_code
        self._payload = payload

    def json(self):
        return self._payload


class FakeAuthTransport:
    def __init__(self):
        self.calls = []
        self.users = {
            ACCESS_A: {"id": USER_ID, "email": "a@gmail.com"},
            ACCESS_B: {"id": "bbbbbbbb-cccc-4ddd-8eee-ffffffff0002", "email": "b@gmail.com"},
            "new-access": {"id": USER_ID, "email": "a@gmail.com"},
        }

    def request(self, method, url, *, json=None, headers=None, timeout=None):
        self.calls.append({
            "method": method,
            "url": url,
            "json": json,
            "headers": dict(headers or {}),
            "timeout": timeout,
        })
        if url.endswith("/auth/v1/signup"):
            return FakeResponse(200, {
                "user": {"id": "00000000-0000-4000-8000-000000000099"},
                "access_token": ACCESS_A,
                "refresh_token": REFRESH_A,
                "expires_in": 3600,
                "expires_at": int(time.time()) + 3600,
            })
        if "/auth/v1/token?grant_type=password" in url:
            return FakeResponse(200, {
                "access_token": ACCESS_A,
                "refresh_token": REFRESH_A,
                "expires_in": 3600,
                "expires_at": int(time.time()) + 3600,
            })
        if "/auth/v1/token?grant_type=refresh_token" in url:
            return FakeResponse(200, {
                "access_token": "new-access",
                "refresh_token": "new-refresh",
                "expires_in": 3600,
                "expires_at": int(time.time()) + 3600,
            })
        if "/auth/v1/recover?redirect_to=" in url:
            return FakeResponse(200, {})
        if method == "PUT" and url.endswith("/auth/v1/user"):
            return FakeResponse(200, {"id": USER_ID, "email": "a@gmail.com"})
        if "/auth/v1/logout?scope=local" in url:
            return FakeResponse(204, {})
        if method == "GET" and url.endswith("/auth/v1/user"):
            token = (headers or {}).get("Authorization", "").removeprefix("Bearer ")
            user = self.users.get(token)
            if user:
                return FakeResponse(200, user)
            return FakeResponse(401, {"msg": "sensitive response body"})
        return FakeResponse(404, {"msg": "not found"})


def make_client(fake=None):
    transport = fake or FakeAuthTransport()
    return SupabaseAuthClient(
        supabase_url=PROJECT_URL,
        publishable_key=PUBLISHABLE_KEY,
        session=transport,
        password_breach_checker=lambda _password: False,
    ), transport


def test_default_auth_clients_share_only_transport_pool_and_isolate_session_state():
    first = SupabaseAuthClient(
        supabase_url=PROJECT_URL,
        publishable_key=PUBLISHABLE_KEY,
        password_breach_checker=lambda _password: False,
    )
    second = SupabaseAuthClient(
        supabase_url=PROJECT_URL,
        publishable_key=PUBLISHABLE_KEY,
        password_breach_checker=lambda _password: False,
    )

    first_session = first._session
    second_session = second._session
    first_adapter = first_session.get_adapter(PROJECT_URL)
    second_adapter = second_session.get_adapter(PROJECT_URL)

    # Only the HTTPS transport is shared; request/session state is per client.
    assert first_session is not second_session
    assert first_session.cookies is not second_session.cookies
    assert first_session.headers is not second_session.headers
    assert first_adapter is second_adapter
    assert first_adapter is auth_module._AUTH_HTTPS_ADAPTER
    assert first_adapter.max_retries.total == 0

    first_session.cookies.set("auth-session-probe", "account-a")
    first_session.headers["Authorization"] = "Bearer account-a"
    assert second_session.cookies.get("auth-session-probe") is None
    assert "Authorization" not in second_session.headers

    # Closing one per-client Session must not tear down the process-wide pool.
    first_session.close()
    assert second_session.get_adapter(PROJECT_URL) is auth_module._AUTH_HTTPS_ADAPTER


def test_signup_returns_identity_from_verified_auth_user_response():
    client, transport = make_client()
    session = client.sign_up("a@gmail.com", "Long-Password-123")
    assert session.user_id == USER_ID
    assert session.issuer == PROJECT_URL + "/auth/v1"
    assert session.access_token == ACCESS_A
    signup_call = next(c for c in transport.calls if c["url"].endswith("/auth/v1/signup"))
    assert signup_call["headers"]["apikey"] == PUBLISHABLE_KEY
    assert "Authorization" not in signup_call["headers"]
    # Session identity was read from GET /user, not trusted from signup JSON.
    assert any(c["method"] == "GET" and c["url"].endswith("/auth/v1/user") for c in transport.calls)


@pytest.mark.parametrize("email", [
    "not-an-email",
    "missing-domain@",
    "@example.com",
    "person@example",
    '"person@example.com"',
    "person@@example.com",
    "person name@example.com",
    "person..name@example.com",
    "person@example.test",
    "person@example.com",
    "person@localhost",
])
def test_email_validation_rejects_malformed_addresses_before_network(email):
    client, transport = make_client()
    with pytest.raises(ValueError, match="صيغة البريد|الجزء|النطاق|نطاق تجريبي"):
        client.sign_up(email, "Long-Password-123")
    assert transport.calls == []


def test_supabase_email_format_error_is_mapped_without_echoing_response():
    class InvalidEmailTransport(FakeAuthTransport):
        def request(self, method, url, **kwargs):
            if url.endswith("/auth/v1/signup"):
                return FakeResponse(400, {
                    "msg": "Unable to validate email address: invalid format",
                    "code": "validation_failed",
                })
            return super().request(method, url, **kwargs)

    client, _ = make_client(InvalidEmailTransport())
    with pytest.raises(SupabaseAuthError, match="صيغة البريد الإلكتروني غير صالحة"):
        client.sign_up("a@gmail.com", "Long-Password-123")


def test_signup_without_immediate_session_returns_pending_confirmation():
    class PendingTransport(FakeAuthTransport):
        def request(self, method, url, **kwargs):
            if url.endswith("/auth/v1/signup"):
                return FakeResponse(200, {"user": {"id": USER_ID, "email": "a@gmail.com"}})
            return super().request(method, url, **kwargs)

    client, _ = make_client(PendingTransport())
    assert client.sign_up("a@gmail.com", "Long-Password-123") is None


def test_isolated_g2_test_project_keeps_existing_auth_log_marker():
    transport = FakeAuthTransport()
    client = SupabaseAuthClient(
        supabase_url="https://pidcepvwsezdrlhxqksg.supabase.co",
        publishable_key=PUBLISHABLE_KEY,
        session=transport,
        password_breach_checker=lambda _password: False,
    )

    client.sign_in("a@gmail.com", "Long-Password-123")

    auth_calls = [call for call in transport.calls if "/auth/v1/" in call["url"]]
    assert auth_calls
    assert all(
        call["headers"]["User-Agent"] == "ai-council-g2-test-auth/1"
        for call in auth_calls
    )


def test_production_g2_project_adds_non_secret_auth_log_marker():
    transport = FakeAuthTransport()
    client = SupabaseAuthClient(
        supabase_url="https://wzhsilufajemyqtednie.supabase.co",
        publishable_key=PUBLISHABLE_KEY,
        session=transport,
        password_breach_checker=lambda _password: False,
    )

    client.sign_in("a@gmail.com", "Long-Password-123")

    login = next(call for call in transport.calls if "grant_type=password" in call["url"])
    user = next(
        call for call in transport.calls
        if call["method"] == "GET" and call["url"].endswith("/auth/v1/user")
    )
    assert login["headers"]["User-Agent"] == "ai-council-g2-production-auth/1"
    assert user["headers"]["User-Agent"] == "ai-council-g2-production-auth/1"
    assert "password" not in login["headers"]
    assert "Authorization" not in login["headers"]


def test_login_verifies_user_with_auth_endpoint_and_uses_publishable_key():
    client, transport = make_client()
    session = client.sign_in("a@gmail.com", "Long-Password-123")
    assert session.user_id == USER_ID
    login = next(c for c in transport.calls if "grant_type=password" in c["url"])
    assert login["headers"]["apikey"] == PUBLISHABLE_KEY
    assert "service_role" not in repr(login["headers"])
    assert "sb_secret_" not in repr(login["headers"])
    assert login["json"]["password"] == "Long-Password-123"


def test_refresh_rotates_tokens_and_revalidates_the_user():
    client, transport = make_client()
    session = client.refresh_session(REFRESH_A)
    assert session.access_token == "new-access"
    assert session.refresh_token == "new-refresh"
    refresh = next(c for c in transport.calls if "grant_type=refresh_token" in c["url"])
    assert refresh["json"] == {"refresh_token": REFRESH_A}
    user_call = [c for c in transport.calls if c["url"].endswith("/auth/v1/user")][-1]
    assert user_call["headers"]["Authorization"] == "Bearer new-access"


def test_restore_refreshes_near_expiry_and_rejects_subject_change():
    client, _ = make_client()
    session = client.restore_or_refresh({
        "access_token": ACCESS_A,
        "refresh_token": REFRESH_A,
        "expires_at": 1,
        "user_id": USER_ID,
        "email": "a@gmail.com",
        "issuer": PROJECT_URL + "/auth/v1",
    })
    assert session.access_token == "new-access"
    assert session.user_id == USER_ID

    class SwappedRefresh(FakeAuthTransport):
        def request(self, method, url, **kwargs):
            if "grant_type=refresh_token" in url:
                return FakeResponse(200, {
                    "access_token": ACCESS_B,
                    "refresh_token": "refresh-b",
                    "expires_in": 3600,
                    "expires_at": int(time.time()) + 3600,
                })
            return super().request(method, url, **kwargs)

    swapped, _ = make_client(SwappedRefresh())
    with pytest.raises(SupabaseAuthError, match="هوية"):
        swapped.restore_or_refresh({
            "access_token": ACCESS_A,
            "refresh_token": REFRESH_A,
            "expires_at": 1,
            "user_id": USER_ID,
        })


def test_auth_errors_do_not_echo_response_body_or_tokens():
    class BadLogin(FakeAuthTransport):
        def request(self, method, url, **kwargs):
            if "grant_type=password" in url:
                return FakeResponse(401, {
                    "msg": "token=SECRET_VALUE password=PRIVATE_VALUE"
                })
            return super().request(method, url, **kwargs)

    client, _ = make_client(BadLogin())
    with pytest.raises(SupabaseAuthError) as caught:
        client.sign_in("a@gmail.com", "Long-Password-123")
    assert "SECRET_VALUE" not in str(caught.value)
    assert "PRIVATE_VALUE" not in str(caught.value)


@pytest.mark.parametrize("url", [
    "http://council-auth-test.supabase.co",
    "https://user:password@council-auth-test.supabase.co",
    "https://council-auth-test.supabase.co/path",
])
def test_project_url_requires_https_origin(url):
    with pytest.raises(ValueError):
        SupabaseAuthClient(
            supabase_url=url,
            publishable_key=PUBLISHABLE_KEY,
            session=FakeAuthTransport(),
        )


@pytest.mark.parametrize("key", [
    "sb_secret_do_not_use",
    "eyJhbGciOiJIUzI1NiJ9.eyJyb2xlIjoic2VydmljZV9yb2xlIn0.signature",
])
def test_admin_keys_are_rejected(key):
    with pytest.raises(ValueError):
        SupabaseAuthClient(
            supabase_url=PROJECT_URL,
            publishable_key=key,
            session=FakeAuthTransport(),
        )



def test_sign_out_revokes_only_the_current_supabase_session():
    client, transport = make_client()
    client.sign_out(ACCESS_A)
    logout = next(c for c in transport.calls if "/auth/v1/logout?scope=local" in c["url"])
    assert logout["method"] == "POST"
    assert logout["headers"]["Authorization"] == f"Bearer {ACCESS_A}"
    assert logout["headers"]["apikey"] == PUBLISHABLE_KEY


def test_password_recovery_request_uses_validated_https_redirect_and_publishable_key():
    client, transport = make_client()
    client.send_password_recovery(
        "a@gmail.com",
        "https://free-chat-app.example.streamlit.app/",
    )
    call = next(c for c in transport.calls if "/auth/v1/recover?" in c["url"])
    assert call["method"] == "POST"
    assert call["json"] == {"email": "a@gmail.com"}
    assert "redirect_to=https%3A%2F%2Ffree-chat-app.example.streamlit.app%2F" in call["url"]
    assert call["headers"]["apikey"] == PUBLISHABLE_KEY
    assert "Authorization" not in call["headers"]


@pytest.mark.parametrize("redirect", [
    "http://free-chat-app.example.streamlit.app/",
    "https://user:pass@free-chat-app.example.streamlit.app/",
    "https://free-chat-app.example.streamlit.app/#fragment",
])
def test_password_recovery_rejects_unsafe_redirect_before_network(redirect):
    client, transport = make_client()
    with pytest.raises(ValueError, match="HTTPS"):
        client.send_password_recovery("a@gmail.com", redirect)
    assert transport.calls == []


def test_password_update_requires_recovery_access_token_and_revalidates_identity():
    client, transport = make_client()
    user = client.update_password(ACCESS_A, "New-Test-Password-2026")
    assert user["id"] == USER_ID
    update = next(c for c in transport.calls if c["method"] == "PUT")
    assert update["url"].endswith("/auth/v1/user")
    assert update["json"] == {"password": "New-Test-Password-2026"}
    assert update["headers"]["Authorization"] == f"Bearer {ACCESS_A}"
    assert update["headers"]["apikey"] == PUBLISHABLE_KEY
    assert any(
        c["method"] == "GET" and c["url"].endswith("/auth/v1/user")
        for c in transport.calls
    )


def test_password_update_rejects_missing_access_token_without_network():
    client, transport = make_client()
    with pytest.raises(SupabaseAuthError, match="جلسة استعادة"):
        client.update_password("", "New-Test-Password-2026")
    assert transport.calls == []


def test_login_does_not_apply_new_password_minimum_to_existing_account():
    client, transport = make_client()
    session = client.sign_in("a@gmail.com", "short7")

    assert session.user_id == USER_ID
    login = next(c for c in transport.calls if "grant_type=password" in c["url"])
    assert login["json"]["password"] == "short7"


def test_signup_keeps_minimum_length_policy_for_new_passwords():
    client, transport = make_client()

    with pytest.raises(ValueError, match="8 و1024"):
        client.sign_up("a@gmail.com", "short7")

    assert transport.calls == []


def test_login_requires_a_non_empty_password_before_network():
    client, transport = make_client()

    with pytest.raises(ValueError, match="أدخل كلمة المرور"):
        client.sign_in("a@gmail.com", "")

    assert transport.calls == []

def test_restore_classifies_network_timeout_as_transient_and_never_as_session_rejection():
    class TimeoutOnUser(FakeAuthTransport):
        def request(self, method, url, **kwargs):
            if method == "GET" and url.endswith("/auth/v1/user"):
                raise requests.Timeout("sensitive transport detail")
            return super().request(method, url, **kwargs)

    client, _ = make_client(TimeoutOnUser())
    state = {
        "access_token": ACCESS_A,
        "refresh_token": REFRESH_A,
        "expires_at": int(time.time()) + 3600,
        "user_id": USER_ID,
        "email": "a@gmail.com",
        "verified_at": int(time.time()) - 600,
    }

    with pytest.raises(SupabaseAuthTransientError) as caught:
        client.restore_or_refresh(state)

    assert caught.value.operation == "GET /user"
    assert "sensitive transport detail" not in str(caught.value)
    assert "access-user-a" not in str(caught.value)
    assert caught.value.pending_session_state is None


def test_restore_classifies_auth_503_as_transient_not_as_a_revoked_session():
    class UnavailableUser(FakeAuthTransport):
        def request(self, method, url, **kwargs):
            if method == "GET" and url.endswith("/auth/v1/user"):
                return FakeResponse(503, {"msg": "token=DO_NOT_LEAK"})
            return super().request(method, url, **kwargs)

    client, _ = make_client(UnavailableUser())
    state = {
        "access_token": ACCESS_A,
        "refresh_token": REFRESH_A,
        "expires_at": int(time.time()) + 3600,
        "user_id": USER_ID,
        "email": "a@gmail.com",
        "verified_at": int(time.time()) - 600,
    }

    with pytest.raises(SupabaseAuthTransientError) as caught:
        client.restore_or_refresh(state)

    assert caught.value.operation == "GET /user"
    assert "DO_NOT_LEAK" not in str(caught.value)


def test_refresh_keeps_rotated_tokens_when_following_identity_read_times_out():
    class RotatedButUserUnavailable(FakeAuthTransport):
        def request(self, method, url, **kwargs):
            if method == "GET" and url.endswith("/auth/v1/user"):
                authorization = (kwargs.get("headers") or {}).get("Authorization", "")
                if authorization == "Bearer new-access":
                    raise requests.Timeout("identity verification timed out")
            return super().request(method, url, **kwargs)

    client, _ = make_client(RotatedButUserUnavailable())
    state = {
        "access_token": ACCESS_A,
        "refresh_token": REFRESH_A,
        "expires_at": 1,
        "user_id": USER_ID,
        "email": "owner@example.org",
        "verified_at": 0,
    }

    with pytest.raises(SupabaseAuthTransientError) as caught:
        client.restore_or_refresh(state)

    pending = caught.value.pending_session_state
    assert pending is not None
    assert pending["access_token"] == "new-access"
    assert pending["refresh_token"] == "new-refresh"
    assert pending["user_id"] == USER_ID
    assert pending["email"] == "owner@example.org"
    assert pending["issuer"] == PROJECT_URL + "/auth/v1"
    assert pending["expires_at"] > int(time.time())
    assert pending["verified_at"] == 0
    assert "new-access" not in str(caught.value)
    assert "new-refresh" not in str(caught.value)

def test_explicit_auth_401_still_rejects_a_saved_session():
    class RejectedUser(FakeAuthTransport):
        def request(self, method, url, **kwargs):
            if method == "GET" and url.endswith("/auth/v1/user"):
                return FakeResponse(401, {"msg": "invalid token"})
            return super().request(method, url, **kwargs)

    client, _ = make_client(RejectedUser())
    state = {
        "access_token": ACCESS_A,
        "refresh_token": REFRESH_A,
        "expires_at": int(time.time()) + 3600,
        "user_id": USER_ID,
        "email": "a@gmail.com",
        "verified_at": int(time.time()) - 600,
    }

    with pytest.raises(SupabaseAuthError) as caught:
        client.restore_or_refresh(state)

    assert not isinstance(caught.value, SupabaseAuthTransientError)
