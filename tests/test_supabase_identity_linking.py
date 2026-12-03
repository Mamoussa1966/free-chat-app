from __future__ import annotations

import base64
import hashlib
import time
from types import SimpleNamespace
from urllib.parse import parse_qs, urlsplit

import pytest

from supabase_identity_linking import (
    GITHUB_LINK_CALLBACK_URL,
    GITHUB_LINK_TRANSACTION_TTL_SECONDS,
    begin_github_identity_link,
    complete_github_identity_link,
    generate_pkce_pair,
    validate_pending_github_link,
)


USER_ID = "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa"
OTHER_USER_ID = "bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb"
ISSUER = "https://wzhsilufajemyqtednie.supabase.co/auth/v1"
AUTH_URL = (
    "https://github.com/login/oauth/authorize"
    "?client_id=test-client&state=one-time-auth-state"
    "&redirect_uri=https%3A%2F%2Fwzhsilufajemyqtednie.supabase.co%2Fauth%2Fv1%2Fcallback"
)


def _user(user_id: str = USER_ID, identities=None):
    return {
        "id": user_id,
        "identities": list(identities or []),
    }


class FakeAuthClient:
    issuer = ISSUER

    def __init__(self, *, users=None, exchange_user_id=USER_ID):
        self.users = list(users or [_user()])
        self.exchange_user_id = exchange_user_id
        self.requests = []

    def get_verified_user(self, _token):
        if self.users:
            return self.users.pop(0)
        return _user(self.exchange_user_id)

    def _request(self, method, path, *, payload=None, access_token=""):
        self.requests.append((method, path, payload, bool(access_token)))
        if method == "GET":
            return {"url": AUTH_URL}
        if method == "DELETE":
            return {}
        return {
            "access_token": "new-access-token",
            "refresh_token": "new-refresh-token",
            "expires_in": 3600,
        }

    def _session_from_tokens(self, _response, _access, _refresh):
        return SimpleNamespace(user_id=self.exchange_user_id)


def _github_identity(provider_id: str = "319539287"):
    return {
        "id": "cccccccc-cccc-4ccc-8ccc-cccccccccccc",
        "identity_id": "dddddddd-dddd-4ddd-8ddd-dddddddddddd",
        "provider": "github",
        "identity_data": {"sub": provider_id},
    }


def test_pkce_pair_is_s256_and_rfc7636_verifier_length():
    verifier, challenge = generate_pkce_pair()

    assert 43 <= len(verifier) <= 128
    assert challenge == base64.urlsafe_b64encode(
        hashlib.sha256(verifier.encode("ascii")).digest()
    ).decode("ascii").rstrip("=")
    assert "=" not in verifier
    assert "=" not in challenge


def test_begin_link_uses_authenticated_identity_endpoint_and_fixed_callback():
    now = 1_800_000_000
    client = FakeAuthClient()
    transaction = begin_github_identity_link(
        client,
        access_token="current-access-token",
        expected_user_id=USER_ID,
        now=now,
    )

    assert transaction["user_id"] == USER_ID
    assert transaction["issuer"] == ISSUER
    assert transaction["provider"] == "github"
    assert transaction["created_at"] == now
    assert transaction["expires_at"] == now + GITHUB_LINK_TRANSACTION_TTL_SECONDS
    assert transaction["authorization_url"] == AUTH_URL
    assert len(transaction["code_verifier"]) >= 43

    method, path, payload, has_bearer = client.requests[0]
    assert method == "GET"
    assert path.startswith("user/identities/authorize?")
    query = parse_qs(urlsplit("https://supabase.invalid/" + path).query)
    assert query["provider"] == ["github"]
    assert query["redirect_to"] == [GITHUB_LINK_CALLBACK_URL]
    assert query["code_challenge_method"] == ["s256"]
    assert query["skip_http_redirect"] == ["true"]
    assert len(query["code_challenge"][0]) == 43
    assert payload is None
    assert has_bearer is True


def test_begin_link_rejects_account_swap_before_auth_request():
    client = FakeAuthClient(users=[_user(OTHER_USER_ID)])

    with pytest.raises(ValueError, match="تغيّرت هوية جلسة Supabase"):
        begin_github_identity_link(
            client,
            access_token="other-user-access",
            expected_user_id=USER_ID,
        )

    assert client.requests == []


def test_begin_link_rejects_existing_github_identity():
    client = FakeAuthClient(users=[_user(identities=[_github_identity()])])

    with pytest.raises(ValueError, match="مرتبطة بالفعل"):
        begin_github_identity_link(
            client,
            access_token="current-access-token",
            expected_user_id=USER_ID,
        )

    assert client.requests == []


def test_begin_link_rejects_non_allowlisted_redirect():
    client = FakeAuthClient()

    with pytest.raises(ValueError, match="قائمة السماح"):
        begin_github_identity_link(
            client,
            access_token="current-access-token",
            expected_user_id=USER_ID,
            redirect_to="https://attacker.invalid/callback",
        )

    assert client.requests == []


def test_begin_link_rejects_non_github_authorization_url():
    class UnsafeUrlClient(FakeAuthClient):
        def _request(self, method, path, *, payload=None, access_token=""):
            self.requests.append((method, path, payload, bool(access_token)))
            return {"url": "https://attacker.invalid/collect?client_id=x&state=y"}

    client = UnsafeUrlClient()
    with pytest.raises(ValueError, match="callback غير مطابق"):
        begin_github_identity_link(
            client,
            access_token="current-access-token",
            expected_user_id=USER_ID,
        )


def _transaction(now: int):
    verifier, _ = generate_pkce_pair()
    return {
        "version": 1,
        "provider": "github",
        "user_id": USER_ID,
        "issuer": ISSUER,
        "created_at": now,
        "expires_at": now + 600,
        "code_verifier": verifier,
        "transaction_id": "0123456789abcdef0123456789abcdef",
        "session_fingerprint": hashlib.sha256(
            b"original-access-token"
        ).hexdigest(),
        "authorization_url": AUTH_URL,
    }


def test_pending_transaction_is_bound_to_original_user_and_issuer():
    tx = _transaction(1_800_000_000)

    checked = validate_pending_github_link(
        tx,
        expected_user_id=USER_ID,
        expected_issuer=ISSUER,
        now=1_800_000_100,
    )

    assert checked["user_id"] == USER_ID

    with pytest.raises(ValueError, match="جلسة Supabase الأصلية"):
        validate_pending_github_link(
            tx,
            expected_user_id=OTHER_USER_ID,
            expected_issuer=ISSUER,
            now=1_800_000_100,
        )

    other_issuer_tx = dict(tx)
    other_issuer_tx["authorization_url"] = (
        "https://github.com/login/oauth/authorize"
        "?client_id=test-client&state=one-time-auth-state"
        "&redirect_uri=https%3A%2F%2Fother-project.supabase.co%2Fauth%2Fv1%2Fcallback"
    )
    with pytest.raises(ValueError, match="جلسة Supabase الأصلية"):
        validate_pending_github_link(
            other_issuer_tx,
            expected_user_id=USER_ID,
            expected_issuer="https://other-project.supabase.co/auth/v1",
            now=1_800_000_100,
        )


def test_pending_transaction_expires_and_rejects_replay_window():
    tx = _transaction(1_800_000_000)

    with pytest.raises(ValueError, match="انتهت معاملة"):
        validate_pending_github_link(
            tx,
            expected_user_id=USER_ID,
            expected_issuer=ISSUER,
            now=1_800_000_601,
        )


def test_complete_link_exchanges_pkce_code_and_requires_exact_owner_identity():
    now = int(time.time())
    tx = _transaction(now)
    client = FakeAuthClient(
        users=[
            _user(),  # original live session
            _user(identities=[_github_identity()]),  # user read after code exchange
        ],
        exchange_user_id=USER_ID,
    )

    session, proof = complete_github_identity_link(
        client,
        transaction=tx,
        access_token="original-access-token",
        current_user_id=USER_ID,
        auth_code="one-time-auth-code",
        now=now + 1,
    )

    assert session.user_id == USER_ID
    assert proof == {
        "provider": "github",
        "provider_id": "319539287",
        "user_id": USER_ID,
        "transaction_id": tx["transaction_id"],
    }
    method, path, payload, has_bearer = client.requests[0]
    assert method == "POST"
    assert path == "token?grant_type=pkce"
    assert payload == {
        "auth_code": "one-time-auth-code",
        "code_verifier": tx["code_verifier"],
    }
    assert has_bearer is False


def test_complete_link_rejects_session_account_swap_before_code_exchange():
    now = int(time.time())
    tx = _transaction(now)
    client = FakeAuthClient(users=[_user(OTHER_USER_ID)])

    with pytest.raises(ValueError, match="هوية المستخدم أثناء OAuth"):
        complete_github_identity_link(
            client,
            transaction=tx,
            access_token="original-access-token",
            current_user_id=USER_ID,
            auth_code="one-time-auth-code",
            now=now + 1,
        )

    assert client.requests == []


def test_complete_link_rejects_and_rolls_back_single_wrong_github_identity():
    now = int(time.time())
    tx = _transaction(now)
    client = FakeAuthClient(
        users=[
            _user(),
            _user(identities=[_github_identity("987654")]),
            _user(),
        ],
        exchange_user_id=USER_ID,
    )

    with pytest.raises(ValueError, match="أزلنا الهوية الجديدة"):
        complete_github_identity_link(
            client,
            transaction=tx,
            access_token="original-access-token",
            current_user_id=USER_ID,
            auth_code="one-time-auth-code",
            now=now + 1,
        )

    cleanup = [item for item in client.requests if item[0] == "DELETE"]
    assert len(cleanup) == 1
    assert cleanup[0][1] == "user/identities/dddddddd-dddd-4ddd-8ddd-dddddddddddd"
    assert cleanup[0][3] is True


def test_complete_link_rejects_changed_original_session_token_before_exchange():
    now = int(time.time())
    tx = _transaction(now)
    client = FakeAuthClient()

    with pytest.raises(ValueError, match="معاملة ربط GitHub"):
        complete_github_identity_link(
            client,
            transaction=tx,
            access_token="different-access-token",
            current_user_id=USER_ID,
            auth_code="one-time-auth-code",
            now=now + 1,
        )

    assert client.requests == []


def test_complete_link_rejects_different_auth_user_returned_by_pkce_exchange():
    now = int(time.time())
    tx = _transaction(now)
    client = FakeAuthClient(
        users=[_user()],
        exchange_user_id=OTHER_USER_ID,
    )

    with pytest.raises(ValueError, match="تعذّر إكمال ربط GitHub"):
        complete_github_identity_link(
            client,
            transaction=tx,
            access_token="original-access-token",
            current_user_id=USER_ID,
            auth_code="one-time-auth-code",
            now=now + 1,
        )


def test_complete_link_rejects_malformed_auth_code():
    now = int(time.time())
    tx = _transaction(now)
    client = FakeAuthClient()

    with pytest.raises(ValueError, match="رمز عودة GitHub"):
        complete_github_identity_link(
            client,
            transaction=tx,
            access_token="original-access-token",
            current_user_id=USER_ID,
            auth_code="not a valid code",
            now=now + 1,
        )

    assert client.requests == []


def test_begin_link_rejects_github_authorization_url_with_wrong_supabase_callback():
    class WrongCallbackClient(FakeAuthClient):
        def _request(self, method, path, *, payload=None, access_token=""):
            self.requests.append((method, path, payload, bool(access_token)))
            return {
                "url": (
                    "https://github.com/login/oauth/authorize"
                    "?client_id=test-client&state=one-time-auth-state"
                    "&redirect_uri=https%3A%2F%2Fattacker.invalid%2Fcallback"
                )
            }

    client = WrongCallbackClient()
    with pytest.raises(ValueError, match="callback غير مطابق"):
        begin_github_identity_link(
            client,
            access_token="current-access-token",
            expected_user_id=USER_ID,
        )
