from __future__ import annotations

import hashlib
import json
import time
from pathlib import Path

import pytest
from cryptography.fernet import Fernet

import supabase_streamlit_auth as auth


PROJECT_URL = "https://council-auth-test.supabase.co"
ISSUER = PROJECT_URL + "/auth/v1"
USER_ID = "aaaaaaaa-bbbb-4ccc-8ddd-eeeeeeee0001"


class FakeSecrets(dict):
    pass


class FakeState(dict):
    pass


class FakeStreamlit:
    def __init__(self, key):
        self.secrets = FakeSecrets({
            "SUPABASE_AUTH_ENABLED": "true",
            "SUPABASE_URL": PROJECT_URL,
            "SUPABASE_PUBLISHABLE_KEY": "sb_publishable_unit_test_key",
            "SUPABASE_SESSION_ENCRYPTION_KEY": key,
        })
        self.session_state = FakeState()


def session_state():
    now = int(time.time())
    return {
        "access_token": "access-token-A",
        "refresh_token": "refresh-token-A",
        "expires_at": now + 3600,
        "user_id": USER_ID,
        "email": "a@example.org",
        "issuer": ISSUER,
        "verified_at": now,
    }


def test_browser_session_envelope_is_encrypted_and_round_trips():
    key = Fernet.generate_key().decode("ascii")
    st = FakeStreamlit(key)
    state = session_state()

    token = auth._seal_browser_session_state(st, state)

    assert token
    assert state["access_token"] not in token
    assert state["refresh_token"] not in token
    assert auth._unseal_browser_session_state(st, token) == state


def test_browser_session_rejects_wrong_key():
    state = session_state()
    first = FakeStreamlit(Fernet.generate_key().decode("ascii"))
    second = FakeStreamlit(Fernet.generate_key().decode("ascii"))

    token = auth._seal_browser_session_state(first, state)

    assert auth._unseal_browser_session_state(second, token) is None


def test_browser_session_rejects_wrong_issuer():
    st = FakeStreamlit(Fernet.generate_key().decode("ascii"))
    state = session_state()
    token = auth._seal_browser_session_state(st, state)
    st.secrets["SUPABASE_URL"] = "https://different-project.supabase.co"

    assert auth._unseal_browser_session_state(st, token) is None


def test_pending_browser_clear_suppresses_stale_ready_session_result(monkeypatch):
    st = FakeStreamlit(Fernet.generate_key().decode("ascii"))
    clear_id = "clear-session-previous-user"
    st.session_state[auth._PENDING_BROWSER_CLEAR] = True
    st.session_state[auth._PENDING_BROWSER_CLEAR_ID] = clear_id

    def stale_component_result(**kwargs):
        assert kwargs["clear"] is True
        assert kwargs["clear_id"] == clear_id
        # Streamlit may return the component's previous value before the
        # browser handles the new clear command.
        return {"status": "ready", "payload": "stale-encrypted-session-envelope"}

    monkeypatch.setattr(auth, "_BROWSER_SESSION_COMPONENT", stale_component_result)

    result = auth._render_browser_session_bridge(st)

    assert result is None
    assert st.session_state[auth._PENDING_BROWSER_CLEAR] is True
    assert st.session_state[auth._PENDING_BROWSER_CLEAR_ID] == clear_id


def test_pending_browser_clear_finishes_only_after_matching_clear_ack(monkeypatch):
    st = FakeStreamlit(Fernet.generate_key().decode("ascii"))
    clear_id = "clear-session-previous-user"
    st.session_state[auth._PENDING_BROWSER_CLEAR] = True
    st.session_state[auth._PENDING_BROWSER_CLEAR_ID] = clear_id
    monkeypatch.setattr(
        auth,
        "_BROWSER_SESSION_COMPONENT",
        lambda **_kwargs: {"status": "empty", "clear_id": clear_id},
    )

    result = auth._render_browser_session_bridge(st)

    assert result == {"status": "empty", "clear_id": clear_id}
    assert auth._PENDING_BROWSER_CLEAR not in st.session_state
    assert auth._PENDING_BROWSER_CLEAR_ID not in st.session_state


def test_browser_session_rejects_expired_and_tampered_envelopes():
    key = Fernet.generate_key().decode("ascii")
    st = FakeStreamlit(key)
    cipher = Fernet(key.encode("ascii"))
    old = int(time.time()) - auth._BROWSER_SESSION_MAX_AGE_SECONDS - 60
    envelope = {
        "version": 1,
        "saved_at": old,
        "issuer": ISSUER,
        "session": session_state(),
    }
    expired = cipher.encrypt_at_time(
        json.dumps(envelope, separators=(",", ":"), sort_keys=True).encode("utf-8"),
        current_time=old,
    ).decode("ascii")

    assert auth._unseal_browser_session_state(st, expired) is None
    valid = auth._seal_browser_session_state(st, session_state())
    tampered = valid[:-1] + ("A" if valid[-1] != "A" else "B")
    assert auth._unseal_browser_session_state(st, tampered) is None


def test_missing_or_invalid_key_disables_browser_persistence():
    st = FakeStreamlit("not-a-fernet-key")
    assert auth._seal_browser_session_state(st, session_state()) == ""
    assert auth._unseal_browser_session_state(st, "not-a-token") is None


def _make_test_recovery_jwt(issuer: str) -> str:
    import base64

    payload = base64.urlsafe_b64encode(
        json.dumps({"iss": issuer}).encode("utf-8")
    ).decode("ascii").rstrip("=")
    return "header." + payload + ".signature"


def test_test_project_recovery_token_selects_only_allowlisted_test_client(monkeypatch):
    st = FakeStreamlit(Fernet.generate_key().decode("ascii"))
    st.secrets["SUPABASE_TEST_PUBLISHABLE_KEY"] = "sb_publishable_test_only"
    created = []

    class FakeClient:
        def __init__(self, *, supabase_url, publishable_key):
            created.append((supabase_url, publishable_key))

    monkeypatch.setattr(auth, "SupabaseAuthClient", FakeClient)
    token = _make_test_recovery_jwt("https://pidcepvwsezdrlhxqksg.supabase.co/auth/v1")

    client, project_kind = auth._client_for_recovery_token(st, token)

    assert project_kind == "test"
    assert isinstance(client, FakeClient)
    assert created == [(
        "https://pidcepvwsezdrlhxqksg.supabase.co",
        "sb_publishable_test_only",
    )]


def test_recovery_issuer_rejects_unknown_project_before_network(monkeypatch):
    st = FakeStreamlit(Fernet.generate_key().decode("ascii"))
    token = _make_test_recovery_jwt("https://unapproved.supabase.co/auth/v1")

    with pytest.raises(auth.SupabaseAuthError, match="لا يتبع"):
        auth._client_for_recovery_token(st, token)


def test_recovery_callback_is_verified_with_project_user_endpoint_and_scoped_to_test_account(monkeypatch):
    st = FakeStreamlit(Fernet.generate_key().decode("ascii"))
    calls = []

    class FakeClient:
        issuer = "https://pidcepvwsezdrlhxqksg.supabase.co/auth/v1"

        def get_verified_user(self, token):
            calls.append(token)
            return {
                "id": USER_ID,
                "email": "verified-test-user@example.invalid",
            }

    monkeypatch.setattr(
        auth,
        "_client_for_recovery_token",
        lambda _st, token: (FakeClient(), "test"),
    )
    monkeypatch.setattr(auth, "_recovery_account_label", lambda _email: "A")

    handled = auth._capture_password_recovery(st, {
        "status": "password_recovery",
        "recovery_id": "one-time-recovery-id",
        "access_token": "recovery-access-token",
        "refresh_token": "recovery-refresh-token",
        "expires_in": 900,
    })

    assert handled is True
    assert calls == ["recovery-access-token"]
    recovered = st.session_state[auth._RECOVERY_STATE_KEY]
    assert recovered["user_id"] == USER_ID
    assert recovered["project_kind"] == "test"
    assert recovered["account_label"] == "A"
    assert recovered["access_token"] == "recovery-access-token"


def test_recovery_callback_never_trusts_email_or_identity_before_auth_user_verification(monkeypatch):
    st = FakeStreamlit(Fernet.generate_key().decode("ascii"))

    class RejectingClient:
        issuer = "https://pidcepvwsezdrlhxqksg.supabase.co/auth/v1"

        def get_verified_user(self, _token):
            raise auth.SupabaseAuthError("invalid recovery token")

    monkeypatch.setattr(
        auth,
        "_client_for_recovery_token",
        lambda _st, _token: (RejectingClient(), "test"),
    )

    handled = auth._capture_password_recovery(st, {
        "status": "password_recovery",
        "recovery_id": "bad-recovery",
        "access_token": "unverified-access-token",
        "refresh_token": "unverified-refresh-token",
    })

    assert handled is True
    assert auth._RECOVERY_STATE_KEY not in st.session_state
    assert st.session_state[auth._AUTH_NOTICE_KEY]


def test_test_password_recovery_updates_only_with_recovery_session_and_does_not_activate_test_session(monkeypatch):
    from contextlib import nullcontext

    st = FakeStreamlit(Fernet.generate_key().decode("ascii"))
    st.session_state[auth._RECOVERY_STATE_KEY] = {
        "access_token": "test-recovery-access",
        "refresh_token": "test-recovery-refresh",
        "expires_at": int(time.time()) + 900,
        "user_id": USER_ID,
        "email": "verified-test-user@example.invalid",
        "issuer": "https://pidcepvwsezdrlhxqksg.supabase.co/auth/v1",
        "project_kind": "test",
        "account_label": "A",
    }
    updates = []

    class FakeClient:
        def __init__(self, *, supabase_url, publishable_key):
            assert supabase_url == "https://pidcepvwsezdrlhxqksg.supabase.co"
            assert publishable_key == auth._TEST_PROJECT_PUBLISHABLE_KEY

        def update_password(self, access_token, password):
            updates.append((access_token, password))
            return {"id": USER_ID, "email": "verified-test-user@example.invalid"}

    monkeypatch.setattr(auth, "SupabaseAuthClient", FakeClient)
    monkeypatch.setattr(st, "form", lambda *_args, **_kwargs: nullcontext(), raising=False)
    monkeypatch.setattr(st, "title", lambda *_args, **_kwargs: None, raising=False)
    monkeypatch.setattr(st, "info", lambda *_args, **_kwargs: None, raising=False)
    monkeypatch.setattr(st, "error", lambda *_args, **_kwargs: None, raising=False)
    values = iter(["New-Test-Password-2026", "New-Test-Password-2026"])
    monkeypatch.setattr(st, "text_input", lambda *_args, **_kwargs: next(values), raising=False)
    monkeypatch.setattr(st, "form_submit_button", lambda *_args, **_kwargs: True, raising=False)

    class RerunCalled(Exception):
        pass

    monkeypatch.setattr(st, "rerun", lambda: (_ for _ in ()).throw(RerunCalled()), raising=False)

    with pytest.raises(RerunCalled):
        auth._render_password_recovery(st)

    assert updates == [("test-recovery-access", "New-Test-Password-2026")]
    assert auth._RECOVERY_STATE_KEY not in st.session_state
    assert auth.AUTH_SESSION_KEY not in st.session_state
    assert "SUPABASE_TEST_USER_A_PASSWORD" in st.session_state[auth._RECOVERY_SUCCESS_NOTICE_KEY]



def test_recovery_and_encrypted_browser_session_share_the_top_level_component():
    source = auth._RECOVERY_CALLBACK_COMPONENT_JS

    assert "window.location.hash" in source
    assert "window.location.search" in source
    assert 'hashParams.get("type") === "recovery"' in source
    assert 'queryParams.get("type") === "recovery"' in source
    assert 'setStateValue("recovery_checked", true)' in source
    assert 'setTriggerValue("recovery_payload"' in source
    assert "window.history.replaceState" in source
    assert 'setStateValue("browser_session_result"' in source
    assert "window.localStorage.getItem(storageKey)" in source
    assert "window.localStorage.setItem(storageKey, persistedPayload)" in source
    assert "window.localStorage.removeItem(storageKey)" in source
    assert "window.parent" not in source
    assert "postMessage" not in source
    # The one browser-storage synchronization call is reachable only on ordinary URLs,
    # never on the password-recovery callback path.
    assert source.count("synchronizeEncryptedBrowserSession();") == 1
    assert source.index("if (!isRecovery)") < source.index("synchronizeEncryptedBrowserSession();") < source.index("if (captured) return;")


def test_recovery_callback_component_result_is_returned_to_python(monkeypatch):
    from types import SimpleNamespace

    payload = {
        "status": "password_recovery",
        "recovery_id": "v2-callback-id",
        "access_token": "callback-access-token",
    }

    class FakeComponent:
        def __call__(self, **kwargs):
            assert callable(kwargs["on_recovery_checked_change"])
            assert callable(kwargs["on_recovery_payload_change"])
            assert callable(kwargs["on_browser_session_result_change"])
            assert kwargs["data"]["storage_key"] == auth._BROWSER_STORAGE_KEY
            assert kwargs["data"]["clear"] is False
            assert kwargs["key"] == auth._AUTH_BROWSER_BRIDGE_COMPONENT_KEY
            return SimpleNamespace(
                recovery_payload=payload,
                recovery_checked=True,
                browser_session_result={"status": "ready", "payload": "stale-envelope"},
            )

    monkeypatch.setattr(auth, "_RECOVERY_CALLBACK_COMPONENT", FakeComponent())

    result = auth._render_recovery_callback_component(
        FakeStreamlit(Fernet.generate_key().decode("ascii"))
    )

    # A recovery callback always suppresses the previously saved browser envelope.
    assert result == (payload, True, True, None)



def test_browser_session_component_state_is_combined_with_recovery_readiness(monkeypatch):
    """The V2 mount reports recovery readiness and the encrypted browser result together."""
    st = FakeStreamlit(Fernet.generate_key().decode("ascii"))
    saved = {"status": "ready", "payload": "opaque-fernet-envelope"}
    seen = {}

    class FakeComponent:
        def __call__(self, **kwargs):
            seen.update(kwargs)
            return {
                "recovery_checked": True,
                "recovery_payload": None,
                "browser_session_result": saved,
            }

    monkeypatch.setattr(auth, "_RECOVERY_CALLBACK_COMPONENT", FakeComponent())
    monkeypatch.setattr(
        auth,
        "_BROWSER_SESSION_COMPONENT",
        lambda **_kwargs: pytest.fail("The legacy V1 session iframe must not be mounted."),
    )

    result = auth._render_recovery_callback_component(st)

    assert result == (None, True, True, saved)
    assert seen["data"] == {
        "storage_key": auth._BROWSER_STORAGE_KEY,
        "persisted_payload": "",
        "clear": False,
        "clear_id": "",
        "skip_saved_restore": False,
    }
    assert callable(seen["on_browser_session_result_change"])


def test_browser_session_clear_requires_matching_v2_operation_ack(monkeypatch):
    st = FakeStreamlit(Fernet.generate_key().decode("ascii"))
    clear_id = "clear-session-current-account"
    st.session_state[auth._PENDING_BROWSER_CLEAR] = True
    st.session_state[auth._PENDING_BROWSER_CLEAR_ID] = clear_id

    monkeypatch.setattr(
        auth,
        "_RECOVERY_CALLBACK_COMPONENT",
        lambda **_kwargs: {
            "recovery_checked": True,
            "recovery_payload": None,
            "browser_session_result": {
                "status": "empty",
                "clear_id": "clear-session-stale-operation",
            },
        },
    )

    result = auth._render_recovery_callback_component(st)

    assert result == (None, True, True, None)
    assert st.session_state[auth._PENDING_BROWSER_CLEAR] is True
    assert st.session_state[auth._PENDING_BROWSER_CLEAR_ID] == clear_id


def test_browser_session_clear_accepts_only_matching_v2_ack(monkeypatch):
    st = FakeStreamlit(Fernet.generate_key().decode("ascii"))
    clear_id = "clear-session-current-account"
    st.session_state[auth._PENDING_BROWSER_CLEAR] = True
    st.session_state[auth._PENDING_BROWSER_CLEAR_ID] = clear_id

    seen = {}

    def component(**kwargs):
        seen.update(kwargs)
        return {
            "recovery_checked": True,
            "recovery_payload": None,
            "browser_session_result": {
                "status": "empty",
                "clear_id": clear_id,
            },
        }

    monkeypatch.setattr(auth, "_RECOVERY_CALLBACK_COMPONENT", component)

    result = auth._render_recovery_callback_component(st)

    assert seen["data"]["clear"] is True
    assert seen["data"]["clear_id"] == clear_id
    assert seen["data"]["persisted_payload"] == ""
    assert result == (None, True, True, {"status": "empty", "clear_id": clear_id})
    assert auth._PENDING_BROWSER_CLEAR not in st.session_state
    assert auth._PENDING_BROWSER_CLEAR_ID not in st.session_state



def test_explicit_login_fallback_is_forwarded_to_combined_browser_component(monkeypatch):
    st = FakeStreamlit(Fernet.generate_key().decode("ascii"))
    st.session_state[auth._SKIP_BROWSER_SESSION_RESTORE_KEY] = True
    seen = {}

    def component(**kwargs):
        seen.update(kwargs)
        return {
            "recovery_checked": True,
            "recovery_payload": None,
            # A late value from an earlier render must not be consumed after
            # the user explicitly selected login instead of saved-session restore.
            "browser_session_result": {
                "status": "ready",
                "payload": "late-old-user-envelope",
            },
        }

    monkeypatch.setattr(auth, "_RECOVERY_CALLBACK_COMPONENT", component)

    result = auth._render_recovery_callback_component(st)

    assert seen["data"]["skip_saved_restore"] is True
    assert seen["data"]["persisted_payload"] == ""
    assert result == (None, True, True, None)
    assert st.session_state[auth._SKIP_BROWSER_SESSION_RESTORE_KEY] is True




def test_browser_session_clear_accepts_unavailable_ack_when_storage_is_blocked(monkeypatch):
    st = FakeStreamlit(Fernet.generate_key().decode("ascii"))
    clear_id = "clear-session-storage-unavailable"
    st.session_state[auth._PENDING_BROWSER_CLEAR] = True
    st.session_state[auth._PENDING_BROWSER_CLEAR_ID] = clear_id
    seen = {}

    def component(**kwargs):
        seen.update(kwargs)
        return {
            "recovery_checked": True,
            "recovery_payload": None,
            "browser_session_result": {
                "status": "unavailable",
                "clear_id": clear_id,
            },
        }

    monkeypatch.setattr(auth, "_RECOVERY_CALLBACK_COMPONENT", component)

    result = auth._render_recovery_callback_component(st)

    assert seen["data"]["clear"] is True
    assert seen["data"]["clear_id"] == clear_id
    assert result == (None, True, True, {"status": "unavailable", "clear_id": clear_id})
    assert auth._PENDING_BROWSER_CLEAR not in st.session_state
    assert auth._PENDING_BROWSER_CLEAR_ID not in st.session_state



def test_browser_session_write_requires_exact_encrypted_payload_ack(monkeypatch):
    st = FakeStreamlit(Fernet.generate_key().decode("ascii"))
    expected = "gAAAA-encrypted-current-session"
    st.session_state[auth._PENDING_BROWSER_PAYLOAD] = expected

    monkeypatch.setattr(
        auth,
        "_RECOVERY_CALLBACK_COMPONENT",
        lambda **_kwargs: {
            "recovery_checked": True,
            "recovery_payload": None,
            "browser_session_result": {
                "status": "ready",
                "payload": "gAAAA-stale-previous-session",
            },
        },
    )

    result = auth._render_recovery_callback_component(st)

    assert result == (None, True, True, None)
    assert st.session_state[auth._PENDING_BROWSER_PAYLOAD] == expected


def test_recovery_callback_with_missing_access_token_shows_actionable_notice():
    st = FakeStreamlit(Fernet.generate_key().decode("ascii"))

    handled = auth._capture_password_recovery(st, {
        "status": "password_recovery_invalid",
        "message": "رابط الاستعادة وصل دون رمز جلسة صالح. اطلب رسالة استعادة جديدة.",
    })

    assert handled is True
    assert "اطلب رسالة استعادة جديدة" in st.session_state[auth._AUTH_NOTICE_KEY]


def test_browser_storage_component_no_longer_contains_recovery_message_bridge():
    component_path = Path(__file__).resolve().parents[1] / "supabase_browser_session_component" / "index.html"
    component = component_path.read_text(encoding="utf-8")

    assert "localStorage.getItem" in component
    assert "localStorage.setItem" in component
    assert "AI_COUNCIL_AUTH_BRIDGE_READY" not in component
    assert "AI_COUNCIL_RECOVERY_PAYLOAD" not in component
    assert "AI_COUNCIL_RECOVERY_ACK" not in component
    assert "PARENT_ORIGIN" not in component


def test_recovery_callback_is_processed_before_any_saved_session_restore(monkeypatch):
    st = FakeStreamlit(Fernet.generate_key().decode("ascii"))
    st.success = lambda *_args, **_kwargs: None
    st.warning = lambda *_args, **_kwargs: None
    st.info = lambda *_args, **_kwargs: None

    payload = {
        "status": "password_recovery",
        "recovery_id": "ordered-recovery-id",
        "access_token": "ordered-access-token",
        "refresh_token": "ordered-refresh-token",
        "expires_in": 900,
    }
    calls = []

    monkeypatch.setattr(
        auth,
        "get_supabase_config",
        lambda _st: (PROJECT_URL, "sb_publishable_unit_test_key", True),
    )
    monkeypatch.setattr(auth, "_client", lambda _st: object())
    monkeypatch.setattr(auth, "_session_fernet", lambda _st: (None, "MISSING"))
    monkeypatch.setattr(
        auth,
        "_render_recovery_callback_component",
        lambda _st: (payload, True, True, {"status": "ready", "payload": "stale-encrypted-envelope"}),
    )

    def capture(_st, supplied):
        assert supplied == payload
        calls.append("capture")
        _st.session_state[auth._RECOVERY_STATE_KEY] = {
            "access_token": "ordered-access-token",
            "refresh_token": "ordered-refresh-token",
            "expires_at": int(time.time()) + 900,
            "user_id": USER_ID,
            "email": "a@example.org",
            "issuer": ISSUER,
            "project_kind": "test",
            "account_label": "A",
        }
        return True

    monkeypatch.setattr(auth, "_capture_password_recovery", capture)
    monkeypatch.setattr(
        auth,
        "_render_password_recovery",
        lambda _st: calls.append("password-form"),
    )
    monkeypatch.setattr(
        auth,
        "_render_browser_session_bridge",
        lambda _st: calls.append("legacy-browser-bridge"),
    )

    assert auth.ensure_supabase_auth(st) is False
    assert calls == ["capture", "password-form"]
    assert "legacy-browser-bridge" not in calls


def test_saved_session_result_is_not_consumed_until_recovery_listener_is_ready(monkeypatch):
    st = FakeStreamlit(Fernet.generate_key().decode("ascii"))
    st.success = lambda *_args, **_kwargs: None
    st.warning = lambda *_args, **_kwargs: None
    st.info = lambda *_args, **_kwargs: None

    monkeypatch.setattr(
        auth,
        "get_supabase_config",
        lambda _st: (PROJECT_URL, "sb_publishable_unit_test_key", True),
    )
    monkeypatch.setattr(auth, "_client", lambda _st: object())
    monkeypatch.setattr(auth, "_session_fernet", lambda _st: (None, "MISSING"))
    monkeypatch.setattr(
        auth,
        "_render_recovery_callback_component",
        lambda _st: (None, False, True, {"status": "ready", "payload": "stale-envelope"}),
    )
    browser_calls = []
    monkeypatch.setattr(
        auth,
        "_render_browser_session_bridge",
        lambda _st: browser_calls.append("mounted"),
    )

    assert auth.ensure_supabase_auth(st) is False
    assert browser_calls == []


def test_auth_ui_preserves_app_generated_password_validation_message():
    detail = "كلمة المرور يجب أن تكون بين 8 و1024 حرفًا."
    assert auth._auth_error_message(ValueError(detail), "fallback") == detail


def test_auth_ui_preserves_sanitized_supabase_auth_message():
    detail = "كلمة المرور لا تحتوي على أنواع الأحرف التي تتطلبها سياسة المشروع."
    assert auth._auth_error_message(auth.SupabaseAuthError(detail), "fallback") == detail


def test_auth_ui_uses_fallback_for_unknown_exception_type():
    class UnknownError(Exception):
        pass

    assert auth._auth_error_message(UnknownError("private detail"), "fallback") == "fallback"



def test_pending_browser_clear_ignores_mismatched_empty_ack(monkeypatch):
    st = FakeStreamlit(Fernet.generate_key().decode("ascii"))
    clear_id = "clear-session-current-user"
    st.session_state[auth._PENDING_BROWSER_CLEAR] = True
    st.session_state[auth._PENDING_BROWSER_CLEAR_ID] = clear_id
    monkeypatch.setattr(
        auth,
        "_BROWSER_SESSION_COMPONENT",
        lambda **_kwargs: {
            "status": "empty",
            "clear_id": "clear-session-stale-operation",
        },
    )

    result = auth._render_browser_session_bridge(st)

    assert result is None
    assert st.session_state[auth._PENDING_BROWSER_CLEAR] is True
    assert st.session_state[auth._PENDING_BROWSER_CLEAR_ID] == clear_id


def test_pending_browser_clear_accepts_matching_unavailable_ack(monkeypatch):
    st = FakeStreamlit(Fernet.generate_key().decode("ascii"))
    clear_id = "clear-session-current-user"
    st.session_state[auth._PENDING_BROWSER_CLEAR] = True
    st.session_state[auth._PENDING_BROWSER_CLEAR_ID] = clear_id
    monkeypatch.setattr(
        auth,
        "_BROWSER_SESSION_COMPONENT",
        lambda **_kwargs: {
            "status": "unavailable",
            "clear_id": clear_id,
        },
    )

    result = auth._render_browser_session_bridge(st)

    assert result == {"status": "unavailable", "clear_id": clear_id}
    assert auth._PENDING_BROWSER_CLEAR not in st.session_state
    assert auth._PENDING_BROWSER_CLEAR_ID not in st.session_state


def test_github_link_transaction_is_encrypted_inside_existing_browser_envelope():
    key = Fernet.generate_key().decode("ascii")
    st = FakeStreamlit(key)
    state = session_state()
    now = int(time.time())
    pending = {
        "version": 1,
        "provider": "github",
        "user_id": USER_ID,
        "issuer": ISSUER,
        "created_at": now,
        "expires_at": now + 600,
        "code_verifier": "A" * 64,
        "transaction_id": "0123456789abcdef0123456789abcdef",
        "session_fingerprint": hashlib.sha256(b"access-token-A").hexdigest(),
        "authorization_url": (
            "https://github.com/login/oauth/authorize"
            "?client_id=test-client&state=one-time-state"
            "&redirect_uri=https%3A%2F%2Fcouncil-auth-test.supabase.co%2Fauth%2Fv1%2Fcallback"
        ),
    }

    token = auth._seal_browser_session_state(
        st, state, pending_github_link=pending
    )

    assert token
    assert state["access_token"] not in token
    assert state["refresh_token"] not in token
    assert pending["code_verifier"] not in token
    assert pending["authorization_url"] not in token
    restored = auth._unseal_browser_session_envelope(st, token)
    assert restored == (state, pending, None)


def test_unseal_browser_envelope_discards_expired_link_transaction_but_keeps_session():
    key = Fernet.generate_key().decode("ascii")
    st = FakeStreamlit(key)
    state = session_state()
    now = int(time.time())
    pending = {
        "version": 1,
        "provider": "github",
        "user_id": USER_ID,
        "issuer": ISSUER,
        "created_at": now - 900,
        "expires_at": now - 300,
        "code_verifier": "A" * 64,
        "transaction_id": "0123456789abcdef0123456789abcdef",
        "session_fingerprint": hashlib.sha256(b"access-token-A").hexdigest(),
        "authorization_url": (
            "https://github.com/login/oauth/authorize"
            "?client_id=test-client&state=one-time-state"
        ),
    }

    token = auth._seal_browser_session_state(
        st, state, pending_github_link=pending
    )
    restored = auth._unseal_browser_session_envelope(st, token)

    assert restored == (state, None, None)


def test_github_link_callback_component_scrubs_code_before_returning_it_to_python():
    source = auth._GITHUB_LINK_CALLBACK_COMPONENT_JS

    assert 'search.get("code")' in source
    assert 'searchParams.delete(name)' in source
    assert '"code", "error", "error_description", "error_code", "state"' in source
    assert "window.history.replaceState" in source
    assert 'setTriggerValue("github_link_callback"' in source
    assert "window.localStorage" not in source
    assert "window.parent" not in source


def test_activate_session_preserves_only_a_matching_pending_github_link_on_reconnect():
    from supabase_auth import SupabaseAuthSession

    st = FakeStreamlit(Fernet.generate_key().decode("ascii"))
    now = int(time.time())
    pending = {
        "version": 1,
        "provider": "github",
        "user_id": USER_ID,
        "issuer": ISSUER,
        "created_at": now,
        "expires_at": now + 600,
        "code_verifier": "A" * 64,
        "transaction_id": "0123456789abcdef0123456789abcdef",
        "session_fingerprint": hashlib.sha256(b"access").hexdigest(),
        "authorization_url": (
            "https://github.com/login/oauth/authorize"
            "?client_id=test-client&state=one-time-state"
        ),
    }
    st.session_state[auth.GITHUB_LINK_PENDING_KEY] = pending
    same_user_session = SupabaseAuthSession(
        access_token="access",
        refresh_token="refresh",
        expires_at=now + 3600,
        user_id=USER_ID,
        email="a@example.org",
        issuer=ISSUER,
        verified_at=now,
    )

    auth._activate_session(st, same_user_session)

    assert st.session_state[auth.GITHUB_LINK_PENDING_KEY] == pending

    other_user_session = SupabaseAuthSession(
        access_token="other-access",
        refresh_token="other-refresh",
        expires_at=now + 3600,
        user_id="bbbbbbbb-bbbb-4ccc-8ddd-eeeeeeee0002",
        email="b@example.org",
        issuer=ISSUER,
        verified_at=now,
    )
    auth._activate_session(st, other_user_session)

    assert auth.GITHUB_LINK_PENDING_KEY not in st.session_state
    assert st.session_state[auth.AUTH_SESSION_KEY]["user_id"] == other_user_session.user_id



def _prepare_auth_login_ui_stubs(st, monkeypatch):
    from contextlib import nullcontext

    for name in ("success", "warning", "info", "error", "title", "caption"):
        monkeypatch.setattr(st, name, lambda *_args, **_kwargs: None, raising=False)
    monkeypatch.setattr(st, "tabs", lambda _labels: (nullcontext(), nullcontext()), raising=False)
    monkeypatch.setattr(st, "form", lambda *_args, **_kwargs: nullcontext(), raising=False)
    monkeypatch.setattr(st, "text_input", lambda *_args, **_kwargs: "", raising=False)
    monkeypatch.setattr(st, "form_submit_button", lambda *_args, **_kwargs: False, raising=False)


def test_pending_encrypted_browser_restore_defers_turnstile_and_offers_explicit_login_fallback(monkeypatch):
    st = FakeStreamlit(Fernet.generate_key().decode("ascii"))
    messages, buttons, captcha_calls = [], [], []

    monkeypatch.setattr(auth, "_client", lambda _st: object())
    monkeypatch.setattr(auth, "_render_recovery_callback_component", lambda _st: (None, True, True, None))
    monkeypatch.setattr(auth, "_render_github_link_callback_component", lambda _st: (None, True, True))
    monkeypatch.setattr(auth, "_render_browser_session_bridge", lambda _st: None)
    monkeypatch.setattr(auth, "_render_auth_captcha", lambda _st: captcha_calls.append(True) or ("", True, "loading"))
    monkeypatch.setattr(st, "info", lambda message: messages.append(message), raising=False)
    monkeypatch.setattr(st, "button", lambda *args, **kwargs: buttons.append((args, kwargs)) or False, raising=False)

    assert auth.ensure_supabase_auth(st) is False
    assert captcha_calls == []
    assert len(buttons) == 1
    assert "المتابعة إلى تسجيل الدخول" in buttons[0][0][0]
    assert any("الجلسة المحفوظة والمشفّرة" in message for message in messages)
    assert auth._SKIP_BROWSER_SESSION_RESTORE_KEY not in st.session_state


def test_explicit_login_fallback_never_restores_a_late_old_browser_envelope(monkeypatch):
    st = FakeStreamlit(Fernet.generate_key().decode("ascii"))

    class RerunRequested(Exception):
        pass

    monkeypatch.setattr(auth, "_client", lambda _st: object())
    monkeypatch.setattr(auth, "_render_recovery_callback_component", lambda _st: (None, True, True, None))
    monkeypatch.setattr(auth, "_render_github_link_callback_component", lambda _st: (None, True, True))
    monkeypatch.setattr(auth, "_render_browser_session_bridge", lambda _st: None)
    monkeypatch.setattr(st, "info", lambda *_args, **_kwargs: None, raising=False)
    monkeypatch.setattr(st, "button", lambda *_args, **_kwargs: True, raising=False)
    monkeypatch.setattr(st, "rerun", lambda: (_ for _ in ()).throw(RerunRequested()), raising=False)

    with pytest.raises(RerunRequested):
        auth.ensure_supabase_auth(st)
    assert st.session_state[auth._SKIP_BROWSER_SESSION_RESTORE_KEY] is True

    monkeypatch.setattr(
        auth, "_render_browser_session_bridge",
        lambda _st: {"status": "ready", "payload": "old-user-encrypted-envelope"},
    )
    monkeypatch.setattr(
        auth, "_unseal_browser_session_envelope",
        lambda *_args, **_kwargs: pytest.fail("late browser envelope must be ignored"),
    )
    _prepare_auth_login_ui_stubs(st, monkeypatch)
    captcha_calls = []
    monkeypatch.setattr(auth, "_render_auth_captcha", lambda _st: captcha_calls.append(True) or ("", True, "ready"))

    assert auth.ensure_supabase_auth(st) is False
    assert captcha_calls == [True]
    assert st.session_state[auth._STARTUP_PHASE_METRICS_KEY]["phases"][
        "supabase_browser_session_bridge"
    ]["last_status"] == "SKIPPED"


def test_pending_browser_clear_does_not_offer_login_fallback_or_mount_turnstile(monkeypatch):
    st = FakeStreamlit(Fernet.generate_key().decode("ascii"))
    st.session_state[auth._PENDING_BROWSER_CLEAR] = True
    st.session_state[auth._PENDING_BROWSER_CLEAR_ID] = "logout-clear-ack"
    messages, buttons, captcha_calls = [], [], []

    monkeypatch.setattr(auth, "_client", lambda _st: object())
    monkeypatch.setattr(auth, "_render_recovery_callback_component", lambda _st: (None, True, True, None))
    monkeypatch.setattr(auth, "_render_github_link_callback_component", lambda _st: (None, True, True))
    monkeypatch.setattr(auth, "_render_browser_session_bridge", lambda _st: None)
    monkeypatch.setattr(st, "info", lambda message: messages.append(message), raising=False)
    monkeypatch.setattr(st, "button", lambda *args, **kwargs: buttons.append((args, kwargs)) or True, raising=False)
    monkeypatch.setattr(auth, "_render_auth_captcha", lambda _st: captcha_calls.append(True) or ("", True, "loading"))

    assert auth.ensure_supabase_auth(st) is False
    assert buttons == []
    assert captcha_calls == []
    assert any("مسح الجلسة السابقة" in message for message in messages)
    assert auth._PENDING_BROWSER_CLEAR in st.session_state


def test_browser_session_persistence_ignores_verified_at_only():
    stored = session_state()
    refreshed = dict(stored, verified_at=stored["verified_at"] + 600)

    assert auth._browser_session_requires_persistence_update(stored, refreshed) is False

    for field, value in (
        ("access_token", "rotated-access-token"),
        ("refresh_token", "rotated-refresh-token"),
        ("expires_at", stored["expires_at"] + 3600),
        ("user_id", "bbbbbbbb-bbbb-4ccc-8ddd-eeeeeeee0002"),
        ("email", "updated@example.org"),
        ("issuer", "https://other-project.supabase.co/auth/v1"),
    ):
        changed = dict(refreshed, **{field: value})
        assert auth._browser_session_requires_persistence_update(stored, changed) is True


def test_verified_at_refresh_updates_server_session_without_browser_write_or_rerun(monkeypatch):
    from types import SimpleNamespace

    st = FakeStreamlit(Fernet.generate_key().decode("ascii"))
    stored = session_state()
    stored["verified_at"] -= 600
    refreshed = dict(stored, verified_at=int(time.time()))
    st.session_state[auth.AUTH_SESSION_KEY] = stored
    st.session_state[auth.ACTIVE_SUBJECT_KEY] = USER_ID
    st.session_state[auth._SKIP_BROWSER_SESSION_RESTORE_KEY] = True
    browser_writes = []

    class FakeClient:
        def restore_or_refresh(self, value):
            assert value == stored
            return SimpleNamespace(
                user_id=USER_ID,
                issuer=ISSUER,
                to_state=lambda: dict(refreshed),
            )

    monkeypatch.setattr(auth, "_client", lambda _st: FakeClient())
    monkeypatch.setattr(
        auth,
        "_render_recovery_callback_component",
        lambda _st: (None, True, True, None),
    )
    monkeypatch.setattr(
        auth,
        "_render_github_link_callback_component",
        lambda _st: (None, True, True),
    )
    monkeypatch.setattr(auth, "_render_browser_session_bridge", lambda _st: None)
    monkeypatch.setattr(
        auth,
        "_schedule_browser_write",
        lambda *_args, **_kwargs: browser_writes.append(True),
    )
    monkeypatch.setattr(
        st,
        "rerun",
        lambda: (_ for _ in ()).throw(AssertionError("metadata-only validation must not force a browser-write rerun")),
        raising=False,
    )

    assert auth.ensure_supabase_auth(st) is True
    assert st.session_state[auth.AUTH_SESSION_KEY] == refreshed
    assert auth._SKIP_BROWSER_SESSION_RESTORE_KEY not in st.session_state
    assert browser_writes == []
    assert auth._PENDING_BROWSER_PAYLOAD not in st.session_state


def test_rotated_auth_tokens_still_require_encrypted_browser_write_and_rerun(monkeypatch):
    from types import SimpleNamespace

    st = FakeStreamlit(Fernet.generate_key().decode("ascii"))
    stored = session_state()
    stored["expires_at"] = int(time.time()) + 30
    refreshed = dict(
        stored,
        access_token="rotated-access-token",
        refresh_token="rotated-refresh-token",
        expires_at=int(time.time()) + 3600,
        verified_at=int(time.time()),
    )
    st.session_state[auth.AUTH_SESSION_KEY] = stored
    st.session_state[auth.ACTIVE_SUBJECT_KEY] = USER_ID
    browser_writes = []

    class RerunRequested(Exception):
        pass

    class FakeClient:
        def restore_or_refresh(self, value):
            assert value == stored
            return SimpleNamespace(
                user_id=USER_ID,
                issuer=ISSUER,
                to_state=lambda: dict(refreshed),
            )

    monkeypatch.setattr(auth, "_client", lambda _st: FakeClient())
    monkeypatch.setattr(
        auth,
        "_render_recovery_callback_component",
        lambda _st: (None, True, True, None),
    )
    monkeypatch.setattr(
        auth,
        "_render_github_link_callback_component",
        lambda _st: (None, True, True),
    )
    monkeypatch.setattr(auth, "_render_browser_session_bridge", lambda _st: None)
    monkeypatch.setattr(
        auth,
        "_schedule_browser_write",
        lambda _st, value, **_kwargs: browser_writes.append(dict(value)),
    )
    monkeypatch.setattr(
        st,
        "rerun",
        lambda: (_ for _ in ()).throw(RerunRequested()),
        raising=False,
    )

    with pytest.raises(RerunRequested):
        auth.ensure_supabase_auth(st)

    assert browser_writes == [refreshed]
    assert st.session_state[auth.AUTH_SESSION_KEY] == refreshed


def test_github_callback_listener_not_ready_does_not_block_existing_auth_session(monkeypatch):
    from types import SimpleNamespace

    st = FakeStreamlit(Fernet.generate_key().decode("ascii"))
    stored = session_state()
    st.session_state[auth.AUTH_SESSION_KEY] = stored

    class FakeClient:
        def restore_or_refresh(self, _state):
            return SimpleNamespace(
                user_id=USER_ID,
                issuer=ISSUER,
                to_state=lambda: dict(stored),
            )

    monkeypatch.setattr(auth, "_client", lambda _st: FakeClient())
    monkeypatch.setattr(
        auth,
        "_render_recovery_callback_component",
        lambda _st: (None, True, True, None),
    )
    monkeypatch.setattr(
        auth,
        "_render_github_link_callback_component",
        lambda _st: (None, False, True),
    )
    monkeypatch.setattr(auth, "_render_browser_session_bridge", lambda _st: None)

    assert auth.ensure_supabase_auth(st) is True
    assert st.session_state[auth.AUTH_SESSION_KEY]["user_id"] == USER_ID
    assert auth.GITHUB_LINK_CALLBACK_READY_KEY not in st.session_state


def test_active_conversation_pointer_is_fernet_encrypted_and_round_trips_for_same_owner():
    key = Fernet.generate_key().decode("ascii")
    st = FakeStreamlit(key)
    state = session_state()
    selection = {
        "user_id": USER_ID,
        "conversation_id": "0123456789abcdef0123456789abcdef",
        "session_id": "sess_abcdef0123456789abcdef0123456789",
    }
    st.session_state[auth.ACTIVE_CONVERSATION_KEY] = selection

    token = auth._seal_browser_session_state(st, state)

    assert token
    assert selection["conversation_id"] not in token
    assert selection["session_id"] not in token
    assert USER_ID not in token
    assert auth._unseal_browser_session_envelope(st, token) == (state, None, selection)


def test_active_conversation_pointer_is_discarded_when_owner_does_not_match_auth_session():
    st = FakeStreamlit(Fernet.generate_key().decode("ascii"))
    state = session_state()
    st.session_state[auth.ACTIVE_CONVERSATION_KEY] = {
        "user_id": "bbbbbbbb-cccc-4ddd-8eee-ffffffff0002",
        "conversation_id": "0123456789abcdef0123456789abcdef",
        "session_id": "sess_abcdef0123456789abcdef0123456789",
    }

    token = auth._seal_browser_session_state(st, state)

    assert token
    assert auth._unseal_browser_session_envelope(st, token) == (state, None, None)


def test_persist_active_conversation_selection_schedules_encrypted_browser_write():
    st = FakeStreamlit(Fernet.generate_key().decode("ascii"))
    state = session_state()
    st.session_state[auth.AUTH_SESSION_KEY] = state
    persisted = auth.persist_active_conversation_selection(
        st,
        conversation_id="0123456789abcdef0123456789abcdef",
        session_id="sess_abcdef0123456789abcdef0123456789",
    )

    assert persisted is True
    token = st.session_state[auth._PENDING_BROWSER_PAYLOAD]
    restored = auth._unseal_browser_session_envelope(st, token)
    assert restored[0] == state
    assert restored[1] is None
    assert restored[2] == st.session_state[auth.ACTIVE_CONVERSATION_KEY]


def test_account_switch_clears_the_previous_users_active_conversation_pointer():
    from supabase_auth import SupabaseAuthSession

    st = FakeStreamlit(Fernet.generate_key().decode("ascii"))
    now = int(time.time())
    st.session_state[auth.ACTIVE_SUBJECT_KEY] = USER_ID
    st.session_state[auth.AUTH_SESSION_KEY] = session_state()
    st.session_state[auth.ACTIVE_CONVERSATION_KEY] = {
        "user_id": USER_ID,
        "conversation_id": "0123456789abcdef0123456789abcdef",
        "session_id": "sess_abcdef0123456789abcdef0123456789",
    }
    other_user = SupabaseAuthSession(
        access_token="other-access",
        refresh_token="other-refresh",
        expires_at=now + 3600,
        user_id="bbbbbbbb-cccc-4ddd-8eee-ffffffff0002",
        email="b@example.org",
        issuer=ISSUER,
        verified_at=now,
    )

    auth._activate_session(st, other_user)

    assert auth.ACTIVE_CONVERSATION_KEY not in st.session_state




def test_active_conversation_browser_write_must_be_acknowledged_before_auth_room_opens(monkeypatch):
    from types import SimpleNamespace

    st = FakeStreamlit(Fernet.generate_key().decode("ascii"))
    stored = session_state()
    st.session_state[auth.AUTH_SESSION_KEY] = stored
    st.session_state[auth.ACTIVE_SUBJECT_KEY] = USER_ID
    st.session_state[auth.ACTIVE_CONVERSATION_KEY] = {
        "user_id": USER_ID,
        "conversation_id": "0123456789abcdef0123456789abcdef",
        "session_id": "sess_abcdef0123456789abcdef0123456789",
    }
    st.session_state[auth._PENDING_BROWSER_PAYLOAD] = "pending-encrypted-active-selection"
    messages = []
    captcha_calls = []

    class FakeClient:
        def restore_or_refresh(self, value):
            assert value == stored
            return SimpleNamespace(
                user_id=USER_ID,
                issuer=ISSUER,
                to_state=lambda: dict(stored),
            )

    monkeypatch.setattr(auth, "_client", lambda _st: FakeClient())
    monkeypatch.setattr(auth, "_render_recovery_callback_component", lambda _st: (None, True, True, None))
    monkeypatch.setattr(auth, "_render_github_link_callback_component", lambda _st: (None, True, True))
    monkeypatch.setattr(auth, "_render_auth_captcha", lambda *_args: captcha_calls.append(True) or ("", True, "ready"))
    monkeypatch.setattr(st, "info", lambda message: messages.append(message), raising=False)

    assert auth.ensure_supabase_auth(st) is False
    assert auth._PENDING_BROWSER_PAYLOAD in st.session_state
    assert captcha_calls == []
    assert any("حفظ اختيار المحادثة" in message for message in messages)


def test_browser_session_write_storage_denial_clears_pending_without_blocking_session(monkeypatch):
    st = FakeStreamlit(Fernet.generate_key().decode("ascii"))
    st.session_state[auth._PENDING_BROWSER_PAYLOAD] = "pending-encrypted-active-selection"
    seen = {}

    def component(**kwargs):
        seen.update(kwargs)
        return {
            "recovery_checked": True,
            "recovery_payload": None,
            "browser_session_result": {"status": "unavailable", "clear_id": ""},
        }

    monkeypatch.setattr(auth, "_RECOVERY_CALLBACK_COMPONENT", component)

    result = auth._render_recovery_callback_component(st)

    assert seen["data"]["persisted_payload"] == "pending-encrypted-active-selection"
    assert result == (None, True, True, {"status": "unavailable", "clear_id": ""})
    assert auth._PENDING_BROWSER_PAYLOAD not in st.session_state


def test_browser_clear_uses_fresh_component_instance_and_keeps_it_for_the_next_auth_session(monkeypatch):
    st = FakeStreamlit(Fernet.generate_key().decode("ascii"))
    clear_id = "fresh-browser-clear-operation"
    st.session_state[auth._PENDING_BROWSER_CLEAR] = True
    st.session_state[auth._PENDING_BROWSER_CLEAR_ID] = clear_id
    seen = []

    def component(**kwargs):
        seen.append(kwargs)
        return {
            "recovery_checked": True,
            "recovery_payload": None,
            "browser_session_result": {"status": "empty", "clear_id": clear_id},
        }

    monkeypatch.setattr(auth, "_RECOVERY_CALLBACK_COMPONENT", component)

    result = auth._render_recovery_callback_component(st)

    expected_key = f"{auth._AUTH_BROWSER_BRIDGE_COMPONENT_KEY}_clear_{clear_id}"
    assert seen[0]["key"] == expected_key
    assert seen[0]["data"]["clear"] is True
    assert result == (None, True, True, {"status": "empty", "clear_id": clear_id})
    assert st.session_state[auth._AUTH_BROWSER_BRIDGE_ACTIVE_COMPONENT_KEY] == expected_key
    assert auth._PENDING_BROWSER_CLEAR not in st.session_state

    auth._clear_session_data(st.session_state)
    assert st.session_state[auth._AUTH_BROWSER_BRIDGE_ACTIVE_COMPONENT_KEY] == expected_key

    monkeypatch.setattr(
        auth,
        "_RECOVERY_CALLBACK_COMPONENT",
        lambda **kwargs: {
            "recovery_checked": True,
            "recovery_payload": None,
            "browser_session_result": {"status": "empty", "clear_id": clear_id},
        },
    )
    auth._render_recovery_callback_component(st)
    assert seen[0]["key"] == expected_key
    assert st.session_state[auth._AUTH_BROWSER_BRIDGE_ACTIVE_COMPONENT_KEY] == expected_key

def test_transient_auth_revalidation_keeps_server_session_and_does_not_clear_browser(monkeypatch):
    st = FakeStreamlit(Fernet.generate_key().decode("ascii"))
    stored = session_state()
    st.session_state[auth.AUTH_SESSION_KEY] = dict(stored)
    st.session_state[auth.ACTIVE_SUBJECT_KEY] = USER_ID
    warnings = []
    buttons = []
    clear_calls = []

    class FakeClient:
        def restore_or_refresh(self, _value):
            raise auth.SupabaseAuthTransientError(
                "تعذر الاتصال بخدمة تسجيل الدخول مؤقتًا.",
                operation="GET /user",
            )

    monkeypatch.setattr(auth, "_client", lambda _st: FakeClient())
    monkeypatch.setattr(
        auth,
        "_render_recovery_callback_component",
        lambda _st: (None, True, True, None),
    )
    monkeypatch.setattr(
        auth,
        "_render_github_link_callback_component",
        lambda _st: (None, True, True),
    )
    monkeypatch.setattr(auth, "_schedule_browser_clear", lambda _st: clear_calls.append(True))
    monkeypatch.setattr(st, "warning", lambda message: warnings.append(message), raising=False)
    monkeypatch.setattr(
        st,
        "button",
        lambda *args, **kwargs: buttons.append((args, kwargs)) or False,
        raising=False,
    )

    assert auth.ensure_supabase_auth(st) is False
    assert st.session_state[auth.AUTH_SESSION_KEY] == stored
    assert st.session_state[auth.ACTIVE_SUBJECT_KEY] == USER_ID
    assert auth._PENDING_BROWSER_CLEAR not in st.session_state
    assert clear_calls == []
    assert buttons and buttons[0][1]["key"] == "supabase_retry_saved_session_revalidation"
    assert warnings and "لم نمسح الجلسة" in warnings[0]


def test_transient_post_refresh_user_failure_persists_rotated_pair_without_authenticating(monkeypatch):
    st = FakeStreamlit(Fernet.generate_key().decode("ascii"))
    stored = session_state()
    st.session_state[auth.AUTH_SESSION_KEY] = dict(stored)
    st.session_state[auth.ACTIVE_SUBJECT_KEY] = USER_ID
    pending = {
        **stored,
        "access_token": "rotated-access-only-in-server-memory",
        "refresh_token": "rotated-refresh-only-in-server-memory",
        "expires_at": int(time.time()) + 3600,
        "verified_at": 0,
    }
    browser_writes = []
    clear_calls = []

    class RerunRequested(Exception):
        pass

    class FakeClient:
        def restore_or_refresh(self, _value):
            raise auth.SupabaseAuthTransientError(
                "تعذر التحقق من هوية الحساب مؤقتًا.",
                operation="GET /user",
                pending_session_state=pending,
            )

    monkeypatch.setattr(auth, "_client", lambda _st: FakeClient())
    monkeypatch.setattr(
        auth,
        "_render_recovery_callback_component",
        lambda _st: (None, True, True, None),
    )
    monkeypatch.setattr(
        auth,
        "_render_github_link_callback_component",
        lambda _st: (None, True, True),
    )
    monkeypatch.setattr(
        auth,
        "_schedule_browser_write",
        lambda _st, value, **kwargs: browser_writes.append(dict(value)),
    )
    monkeypatch.setattr(auth, "_schedule_browser_clear", lambda _st: clear_calls.append(True))
    monkeypatch.setattr(st, "warning", lambda *_args, **_kwargs: None, raising=False)
    monkeypatch.setattr(
        st,
        "rerun",
        lambda: (_ for _ in ()).throw(RerunRequested()),
        raising=False,
    )

    with pytest.raises(RerunRequested):
        auth.ensure_supabase_auth(st)

    assert st.session_state[auth.AUTH_SESSION_KEY] == pending
    assert browser_writes == [pending]
    assert clear_calls == []
    assert auth._PENDING_BROWSER_CLEAR not in st.session_state
