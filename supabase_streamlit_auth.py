"""Streamlit UI/session boundary for Supabase email-password Auth.

Supabase tokens stay in server-side Streamlit state while connected. When the
browser-persistence key is configured, a custom component stores only an
authenticated, Fernet-encrypted session envelope in browser localStorage so a
new Streamlit connection can restore and revalidate it. Never store tokens in
URLs, logs, chat history, or plaintext browser storage.
"""
from __future__ import annotations

import base64
import hashlib
import json
import os
import re
import time
import uuid
from pathlib import Path
from typing import Any

from cryptography.fernet import Fernet, InvalidToken
from streamlit.components.v1 import declare_component
from streamlit.components.v2 import component as declare_component_v2

from supabase_auth import (
    SupabaseAuthClient,
    SupabaseAuthError,
    SupabaseAuthSession,
    SupabaseAuthTransientError,
)
from supabase_identity_linking import (
    begin_github_identity_link,
    complete_github_identity_link,
    validate_pending_github_link,
)


AUTH_SESSION_KEY = "_supabase_auth_session"
ACTIVE_SUBJECT_KEY = "_supabase_active_subject"
ACTIVE_CONVERSATION_KEY = "_supabase_active_conversation_selection"
_PENDING_BROWSER_PAYLOAD = "_supabase_pending_browser_payload"
_PENDING_BROWSER_CLEAR = "_supabase_pending_browser_clear"
_PENDING_BROWSER_CLEAR_ID = "_supabase_pending_browser_clear_id"
_AUTH_NOTICE_KEY = "_supabase_auth_notice"
_BROWSER_COMPONENT_KEY = "_supabase_browser_session_bridge"
_SKIP_BROWSER_SESSION_RESTORE_KEY = "_supabase_skip_saved_session_restore_for_login"
_BROWSER_STORAGE_KEY = "ai_council_supabase_session_v1"
_BROWSER_SESSION_MAX_AGE_SECONDS = 30 * 24 * 60 * 60
_RECOVERY_STATE_KEY = "_supabase_password_recovery"
_RECOVERY_SUCCESS_NOTICE_KEY = "_supabase_recovery_success_notice"
_CLEAR_RECOVERY_WIDGETS_KEY = "_supabase_clear_recovery_widgets"
_RECOVERY_PASSWORD_WIDGET_KEY = "supabase_recovery_new_password"
_RECOVERY_CONFIRM_WIDGET_KEY = "supabase_recovery_confirm_password"
GITHUB_LINK_PENDING_KEY = "_supabase_pending_github_identity_link"
GITHUB_LINK_SUCCESS_NOTICE_KEY = "_supabase_github_identity_link_success"
GITHUB_LINK_CALLBACK_READY_KEY = "_supabase_github_identity_link_callback_ready"
_GITHUB_LINK_CALLBACK_COMPONENT_KEY = "_supabase_github_identity_link_callback"
_GITHUB_LINK_CALLBACK_PENDING_KEY = "_supabase_github_identity_link_callback_pending"
_AUTH_CAPTCHA_RESET_GENERATION_KEY = "_supabase_auth_captcha_generation"
_AUTH_CAPTCHA_COMPONENT_KEY = "_supabase_auth_captcha"
_AUTH_CAPTCHA_NOTICE_KEY = "_supabase_auth_captcha_notice"
_AUTH_BROWSER_BRIDGE_COMPONENT_KEY = "_supabase_auth_recovery_browser_bridge"
_AUTH_BROWSER_BRIDGE_ACTIVE_COMPONENT_KEY = "_supabase_auth_recovery_browser_bridge_active_key"
_RECOVERY_CALLBACK_COMPONENT_JS = r"""
export default function(component) {
  const { setStateValue, setTriggerValue, data = {} } = component;
  let captured = false;
  let initializationReported = false;
  const bridgeState = window.__aiCouncilAuthSessionBridgeState || { lastClearId: "" };
  window.__aiCouncilAuthSessionBridgeState = bridgeState;

  function reportRecoveryReady() {
    if (initializationReported) return;
    initializationReported = true;
    setStateValue("recovery_checked", true);
  }

  function synchronizeEncryptedBrowserSession() {
    const storageKey = (
      typeof data.storage_key === "string" && data.storage_key
    ) ? data.storage_key : "ai_council_supabase_session_v1";
    const persistedPayload = typeof data.persisted_payload === "string"
      ? data.persisted_payload : "";
    const clearRequested = data.clear === true;
    const clearId = typeof data.clear_id === "string" ? data.clear_id : "";

    try {
      if (clearRequested) {
        window.localStorage.removeItem(storageKey);
        bridgeState.lastClearId = clearId;
        setStateValue("browser_session_result", {
          status: "empty",
          clear_id: clearId
        });
        return;
      }

      if (persistedPayload) {
        const current = window.localStorage.getItem(storageKey);
        if (current !== persistedPayload) {
          window.localStorage.setItem(storageKey, persistedPayload);
        }
        setStateValue("browser_session_result", {
          status: "ready",
          payload: persistedPayload
        });
        return;
      }

      if (data.skip_saved_restore === true) {
        setStateValue("browser_session_result", { status: "skipped" });
        return;
      }

      const saved = window.localStorage.getItem(storageKey);
      if (saved) {
        setStateValue("browser_session_result", {
          status: "ready",
          payload: saved
        });
      } else {
        // Preserve the exact clear acknowledgement on the next rerun. Emitting
        // a second, semantically equivalent empty state would cause another
        // Streamlit rerun after logout/account switching.
        setStateValue("browser_session_result", {
          status: "empty",
          clear_id: bridgeState.lastClearId || ""
        });
      }
    } catch (_error) {
      // Browser storage can be unavailable by policy. Only encrypted opaque
      // envelopes are ever read or written; raw tokens never enter localStorage.
      if (clearRequested) bridgeState.lastClearId = clearId;
      setStateValue("browser_session_result", {
        status: "unavailable",
        clear_id: clearRequested ? clearId : (bridgeState.lastClearId || "")
      });
    }
  }

  function captureRecoveryCallback() {
    // Components v2 shares the top-level app page. Inspect and process a
    // recovery URL before reading or changing the saved browser session.
    const hashText = String(window.location.hash || "");
    const queryText = String(window.location.search || "");
    const hashParams = new URLSearchParams(hashText.startsWith("#") ? hashText.slice(1) : hashText);
    const queryParams = new URLSearchParams(queryText.startsWith("?") ? queryText.slice(1) : queryText);

    const isRecovery =
      hashParams.get("type") === "recovery" ||
      queryParams.get("type") === "recovery";

    if (!isRecovery) {
      reportRecoveryReady();
      synchronizeEncryptedBrowserSession();
      return;
    }
    if (captured) return;

    captured = true;
    const accessToken = String(hashParams.get("access_token") || queryParams.get("access_token") || "");
    const refreshToken = String(hashParams.get("refresh_token") || queryParams.get("refresh_token") || "");
    const tokenType = String(hashParams.get("token_type") || queryParams.get("token_type") || "bearer");
    const expiresIn = Number(hashParams.get("expires_in") || queryParams.get("expires_in") || 1800);

    // Recovery readiness and the one-time callback are reported together.
    // Never inspect or restore the previous saved session on a recovery URL.
    reportRecoveryReady();

    // Strip one-time credentials from both query and fragment before notifying Python.
    try {
      const safeUrl = new URL(window.location.href);
      [
        "access_token",
        "refresh_token",
        "token_type",
        "expires_in",
        "expires_at",
        "type"
      ].forEach((name) => safeUrl.searchParams.delete(name));
      safeUrl.hash = "";
      window.history.replaceState(
        window.history.state,
        document.title,
        safeUrl.pathname + safeUrl.search
      );
    } catch (_error) {
      // Token handling still proceeds; the app never logs or displays the URL.
    }

    const recoveryId = (window.crypto && crypto.randomUUID)
      ? crypto.randomUUID()
      : String(Date.now()) + "-" + Math.random().toString(36).slice(2);

    if (!accessToken || accessToken.length > 8192 || refreshToken.length > 8192) {
      setTriggerValue("recovery_payload", {
        status: "password_recovery_invalid",
        message: "رابط الاستعادة وصل دون رمز جلسة صالح. اطلب رسالة استعادة جديدة."
      });
      return;
    }

    setTriggerValue("recovery_payload", {
      status: "password_recovery",
      recovery_id: recoveryId,
      access_token: accessToken,
      refresh_token: refreshToken,
      token_type: tokenType,
      expires_in: Number.isFinite(expiresIn) ? expiresIn : 1800
    });
  }

  captureRecoveryCallback();
  window.addEventListener("hashchange", captureRecoveryCallback);
  window.addEventListener("popstate", captureRecoveryCallback);

  return () => {
    window.removeEventListener("hashchange", captureRecoveryCallback);
    window.removeEventListener("popstate", captureRecoveryCallback);
  };
}
"""
_RECOVERY_CALLBACK_COMPONENT = declare_component_v2(
    "ai_council_supabase_recovery_callback_v2",
    html="<span aria-hidden='true'></span>",
    css="span { display: none !important; }",
    js=_RECOVERY_CALLBACK_COMPONENT_JS,
)

_GITHUB_LINK_CALLBACK_COMPONENT_JS = r"""
export default function({ setStateValue, setTriggerValue }) {
  let captured = false;
  let inspected = false;

  function inspectCallback() {
    const search = new URLSearchParams(String(window.location.search || "").replace(/^\?/, ""));
    const hashText = String(window.location.hash || "");
    const hash = new URLSearchParams(hashText.replace(/^#/, ""));
    const code = search.get("code") || hash.get("code") || "";
    const error = search.get("error") || hash.get("error") || "";

    if (!code && !error) {
      if (!inspected) {
        inspected = true;
        setStateValue("github_link_checked", true);
      }
      return;
    }
    if (captured) return;
    captured = true;

    // Scrub one-time authorization values before sending the callback to Python.
    let scrubbed = false;
    try {
      const safeUrl = new URL(window.location.href);
      ["code", "error", "error_description", "error_code", "state"].forEach(
        (name) => safeUrl.searchParams.delete(name)
      );
      safeUrl.hash = "";
      window.history.replaceState(
        window.history.state,
        document.title,
        safeUrl.pathname + safeUrl.search
      );
      scrubbed = true;
    } catch (_error) {
      // Fail closed: never forward the OAuth code if the URL cannot be scrubbed.
    }

    if (!inspected) {
      inspected = true;
      setStateValue("github_link_checked", true);
    }
    if (!scrubbed) {
      setTriggerValue("github_link_callback", {
        status: "invalid_callback",
        error: "url_scrub_failed"
      });
      return;
    }
    if (!code || code.length > 4096) {
      setTriggerValue("github_link_callback", {
        status: "invalid_callback",
        error: error ? "oauth_denied" : "missing_code"
      });
      return;
    }
    setTriggerValue("github_link_callback", {
      status: "callback",
      auth_code: code,
      error: error || ""
    });
  }

  inspectCallback();
  window.addEventListener("popstate", inspectCallback);
  window.addEventListener("hashchange", inspectCallback);
  return () => {
    window.removeEventListener("popstate", inspectCallback);
    window.removeEventListener("hashchange", inspectCallback);
  };
}
""";
_GITHUB_LINK_CALLBACK_COMPONENT = declare_component_v2(
    "ai_council_supabase_github_link_callback_v2",
    html="<span aria-hidden='true'></span>",
    css="span { display: none !important; }",
    js=_GITHUB_LINK_CALLBACK_COMPONENT_JS,
)

_AUTH_CAPTCHA_COMPONENT_JS = r"""
export default function(component) {
  const { data = {}, parentElement, setStateValue } = component;
  const siteKey = String(data.site_key || "").trim();
  const generation = Number.isSafeInteger(data.generation) ? data.generation : 0;
  const root = parentElement.querySelector("[data-turnstile-root]");
  const status = parentElement.querySelector("[data-turnstile-status]");
  let disposed = false;
  let widgetId = null;

  function publish(name, value) {
    if (!disposed) setStateValue(name, value);
  }

  function setStatus(value, message) {
    if (status) status.textContent = message;
    publish("status", value);
  }

  if (!root) {
    setStatus("component_root_missing", "تعذّر العثور على مساحة Turnstile داخل مكوّن التطبيق.");
    return () => {};
  }

  const previousGeneration = root.dataset.authCaptchaGeneration;
  if (previousGeneration !== String(generation)) {
    root.dataset.authCaptchaGeneration = String(generation);
    publish("generation", generation);
    publish("token", "");
  }

  if (!siteKey || siteKey.length > 255 || /\s/.test(siteKey)) {
    setStatus("sitekey_invalid", "إعداد مفتاح موقع Turnstile غير صالح.");
    return () => {};
  }

  function renderWidget() {
    if (disposed || !root.isConnected) return;
    if (!window.turnstile || typeof window.turnstile.render !== "function") {
      setStatus("api_unavailable", "تم تحميل ملف Cloudflare لكن واجهة Turnstile غير متاحة داخل المكوّن.");
      return;
    }
    try {
      widgetId = window.turnstile.render(root, {
        sitekey: siteKey,
        action: "auth",
        "response-field": false,
        "retry": "auto",
        "refresh-expired": "auto",
        callback(token) {
          if (!disposed && typeof token === "string" && token.length > 0 && token.length <= 2048) {
            publish("generation", generation);
            publish("token", token);
            setStatus("verified", "تم اجتياز التحقق الأمني.");
          }
        },
        "expired-callback"() {
          publish("token", "");
          setStatus("expired", "انتهت صلاحية التحقق؛ أكمل التحدي مرة أخرى.");
        },
        "error-callback"(errorCode) {
          publish("token", "");
          const rawCode = String(errorCode ?? "");
          const safeCode = /^\d{3,8}$/.test(rawCode) ? rawCode : "unknown";
          setStatus(
            "cloudflare_error_" + safeCode,
            safeCode === "unknown"
              ? "أبلغ Cloudflare عن خطأ في التحقق دون رمز معروف."
              : "أبلغ Cloudflare عن خطأ في التحقق. رمز التشخيص: " + safeCode
          );
          return true;
        },
        "timeout-callback"() {
          publish("token", "");
          setStatus("expired", "انتهت مهلة التحقق؛ أعد المحاولة.");
        }
      });
      setStatus("ready", "أكمل اختبار Cloudflare Turnstile للمتابعة.");
    } catch (_error) {
      publish("token", "");
      setStatus("render_error", "تعذّر تركيب أداة Turnstile داخل صفحة التطبيق.");
    }
  }

  function failToLoad() {
    publish("token", "");
    setStatus("script_load_error", "تعذّر على المتصفح تحميل مكتبة Cloudflare Turnstile.");
  }

  function onScriptLoaded() {
    if (!window.turnstile || typeof window.turnstile.render !== "function") {
      setStatus("api_unavailable", "اكتمل تحميل ملف Cloudflare لكن واجهة Turnstile لم تصبح متاحة.");
      return;
    }
    renderWidget();
  }

  if (window.turnstile && typeof window.turnstile.render === "function") {
    renderWidget();
  } else {
    let script = document.querySelector("script[data-ai-council-turnstile='true']");
    const created = !script;
    if (!script) {
      script = document.createElement("script");
      script.src = "https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit";
      script.async = true;
      script.defer = true;
      script.dataset.aiCouncilTurnstile = "true";
    }
    script.addEventListener("load", onScriptLoaded, { once: true });
    script.addEventListener("error", failToLoad, { once: true });
    if (created) document.head.appendChild(script);
    setStatus("loading", "جارٍ تحميل التحقق الأمني…");
  }

  return () => {
    disposed = true;
    if (widgetId !== null && window.turnstile) {
      try { window.turnstile.remove(widgetId); } catch (_error) {}
    }
    if (root) root.replaceChildren();
  };
}
""";
_AUTH_CAPTCHA_COMPONENT = declare_component_v2(
    "ai_council_supabase_turnstile_captcha_v2",
    html=(
        "<div class='auth-turnstile-shell' "
        "style='display:flex;flex-direction:column;align-items:flex-start;"
        "gap:.35rem;min-height:82px;'>"
        "<div data-turnstile-root></div>"
        "<div data-turnstile-status role='status' aria-live='polite' "
        "style='font-size:.82rem;color:var(--st-text-color);'>"
        "جارٍ تحميل التحقق الأمني…</div></div>"
    ),
    js=_AUTH_CAPTCHA_COMPONENT_JS,
)

# Publishable key is intentionally public by Supabase design. It is used only
# to validate recovery sessions issued by the isolated test project. No admin
# or service-role credential is embedded in this application.
_TEST_PROJECT_URL = "https://pidcepvwsezdrlhxqksg.supabase.co"
_TEST_PROJECT_PUBLISHABLE_KEY = "sb_publishable_DYeRykN5_v4KIpwfF6uY6A_yj18ggAz"
_TEST_EMAIL_FINGERPRINTS = {
    "A": "f6cfaac879514b2d2f5ace8c2fe076d14c08639d669d40eb2f8cf3af87273d31",
    "B": "6c53ece92c5e1dcbe3785e183b66ee39f96e61f9b10ff8b4ee497baa54ae3e68",
}

_BROWSER_SESSION_COMPONENT = declare_component(
    "ai_council_supabase_browser_session",
    path=str(Path(__file__).resolve().parent / "supabase_browser_session_component"),
)


def _auth_error_message(exc: Exception, fallback: str) -> str:
    """Preserve only app-generated validation and sanitized Auth messages."""
    if isinstance(exc, (ValueError, SupabaseAuthError)):
        detail = str(exc).strip()
        if detail and len(detail) <= 500:
            return detail
    return fallback


def _secret(st: Any, name: str) -> str:
    value = ""
    try:
        value = str(st.secrets.get(name, "") or "").strip()
    except Exception:
        value = ""
    return value or str(os.environ.get(name, "") or "").strip()


def get_supabase_config(st: Any) -> tuple[str, str, bool]:
    """Return (project URL, publishable key, explicitly_enabled)."""
    url = _secret(st, "SUPABASE_URL")
    key = _secret(st, "SUPABASE_PUBLISHABLE_KEY")
    flag = _secret(st, "SUPABASE_AUTH_ENABLED").lower()
    return url, key, flag in {"1", "true", "yes", "on"}


def _session_fernet(st: Any) -> tuple[Fernet | None, str]:
    """Return (cipher, status); the encryption key must remain server-side."""
    raw = _secret(st, "SUPABASE_SESSION_ENCRYPTION_KEY")
    if not raw:
        return None, "MISSING"
    try:
        return Fernet(raw.encode("ascii")), "READY"
    except (ValueError, TypeError, UnicodeError):
        return None, "INVALID"


def _validated_active_conversation(
    value: Any,
    *,
    expected_user_id: str,
) -> dict[str, str] | None:
    """Accept only an encrypted, owner-bound pointer to one Council workspace."""
    if not isinstance(value, dict):
        return None
    user_id = str(value.get("user_id") or "").strip()
    conversation_id = str(value.get("conversation_id") or "").strip()
    session_id = str(value.get("session_id") or "").strip()
    expected = str(expected_user_id or "").strip()
    if not expected or user_id != expected:
        return None
    if not re.fullmatch(r"[0-9a-f]{32}", conversation_id):
        return None
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,128}", session_id):
        return None
    return {"user_id": expected, "conversation_id": conversation_id, "session_id": session_id}


def _seal_browser_session_state(
    st: Any,
    session_state: dict[str, Any],
    *,
    pending_github_link: dict[str, Any] | None = None,
) -> str:
    """Encrypt session and optional OAuth transaction; never persist plaintext."""
    cipher, status = _session_fernet(st)
    if cipher is None or status != "READY":
        return ""
    url, _, _ = get_supabase_config(st)
    if not url:
        return ""
    envelope = {
        "version": 1,
        "saved_at": int(time.time()),
        "issuer": f"{url.rstrip('/')}/auth/v1",
        "session": dict(session_state),
    }
    if pending_github_link is not None:
        # PKCE verifier and authorization URL remain inside Fernet ciphertext.
        envelope["pending_github_link"] = dict(pending_github_link)
    active_conversation = _validated_active_conversation(
        getattr(st, "session_state", {}).get(ACTIVE_CONVERSATION_KEY),
        expected_user_id=str(session_state.get("user_id") or ""),
    )
    if active_conversation is not None:
        envelope["active_conversation"] = active_conversation
    serialized = json.dumps(envelope, ensure_ascii=False, separators=(",", ":"), sort_keys=True)
    return cipher.encrypt(serialized.encode("utf-8")).decode("ascii")


def _unseal_browser_session_envelope(
    st: Any, token: str
) -> tuple[dict[str, Any], dict[str, Any] | None, dict[str, str] | None] | None:
    """Decrypt and validate Auth, the optional OAuth transaction, and active workspace."""
    cipher, status = _session_fernet(st)
    if cipher is None or status != "READY" or not isinstance(token, str) or not token:
        return None
    if len(token) > 32768:
        return None
    try:
        raw = cipher.decrypt(token.encode("ascii"), ttl=_BROWSER_SESSION_MAX_AGE_SECONDS)
        envelope = json.loads(raw.decode("utf-8"))
    except (InvalidToken, UnicodeError, ValueError, TypeError, json.JSONDecodeError):
        return None
    if not isinstance(envelope, dict) or envelope.get("version") != 1:
        return None
    try:
        saved_at = int(envelope.get("saved_at") or 0)
    except (TypeError, ValueError):
        return None
    now = int(time.time())
    if saved_at <= 0 or saved_at > now + 60 or now - saved_at > _BROWSER_SESSION_MAX_AGE_SECONDS:
        return None

    url, _, enabled = get_supabase_config(st)
    expected_issuer = f"{url.rstrip('/')}/auth/v1" if url else ""
    session_state = envelope.get("session")
    if (
        not enabled
        or envelope.get("issuer") != expected_issuer
        or not isinstance(session_state, dict)
        or not str(session_state.get("access_token") or "").strip()
        or not str(session_state.get("refresh_token") or "").strip()
        or not str(session_state.get("user_id") or "").strip()
        or str(session_state.get("issuer") or "") != expected_issuer
    ):
        return None
    try:
        expires_at = int(session_state.get("expires_at") or 0)
    except (TypeError, ValueError):
        return None
    if expires_at <= 0:
        return None

    pending = envelope.get("pending_github_link")
    if pending is not None:
        try:
            pending = validate_pending_github_link(
                pending,
                expected_user_id=str(session_state.get("user_id") or ""),
                expected_issuer=expected_issuer,
                current_access_token=str(session_state.get("access_token") or ""),
            )
        except (TypeError, ValueError):
            pending = None
    active_conversation = _validated_active_conversation(
        envelope.get("active_conversation"),
        expected_user_id=str(session_state.get("user_id") or ""),
    )
    return dict(session_state), pending, active_conversation


def _unseal_browser_session_state(st: Any, token: str) -> dict[str, Any] | None:
    """Compatibility helper returning only the validated Auth session."""
    envelope = _unseal_browser_session_envelope(st, token)
    return envelope[0] if envelope is not None else None


def _browser_payload_from_result(value: Any) -> str:
    if isinstance(value, dict) and value.get("status") == "ready":
        payload = value.get("payload")
        return payload if isinstance(payload, str) else ""
    return ""


def _browser_session_requires_persistence_update(
    previous: dict[str, Any],
    refreshed: dict[str, Any],
) -> bool:
    """Return whether encrypted browser storage must receive new session material.

    verified_at is server-side revalidation metadata, not a credential. A
    successful /user check updates it in the active Streamlit session, but
    persisting that timestamp alone needlessly writes through the legacy
    browser component and forces another full app rerun. The encrypted browser
    copy may retain the older timestamp; a later Streamlit connection will
    safely revalidate it again. All other session fields, including access and
    refresh tokens, expiry, issuer, user ID, and email, remain persistence-critical.
    """
    if not isinstance(previous, dict) or not isinstance(refreshed, dict):
        return True
    previous_material = dict(previous)
    refreshed_material = dict(refreshed)
    previous_material.pop("verified_at", None)
    refreshed_material.pop("verified_at", None)
    return previous_material != refreshed_material


def _render_recovery_callback_component(
    st: Any,
) -> tuple[dict[str, Any] | None, bool, bool, dict[str, Any] | None]:
    """Inspect recovery callbacks and synchronize the encrypted browser session in one V2 component.

    The same-page component publishes recovery readiness and the browser
    session result together. Python will not consume a saved envelope until
    the recovery listener has confirmed that it inspected the current URL.
    """
    state = st.session_state
    pending_payload = str(state.get(_PENDING_BROWSER_PAYLOAD) or "")
    clear_pending = bool(state.get(_PENDING_BROWSER_CLEAR))
    clear_id = str(state.get(_PENDING_BROWSER_CLEAR_ID) or "")
    skip_saved_restore = (
        state.get(_SKIP_BROWSER_SESSION_RESTORE_KEY) is True
        and not isinstance(state.get(AUTH_SESSION_KEY), dict)
        and not clear_pending
    )
    active_component_key = str(
        state.get(_AUTH_BROWSER_BRIDGE_ACTIVE_COMPONENT_KEY) or _AUTH_BROWSER_BRIDGE_COMPONENT_KEY
    )
    if clear_pending:
        # A fresh V2 component instance prevents a stale ready-envelope value
        # from the prior authenticated room from masking the browser clear ack.
        active_component_key = f"{_AUTH_BROWSER_BRIDGE_COMPONENT_KEY}_clear_{clear_id}"
        state[_AUTH_BROWSER_BRIDGE_ACTIVE_COMPONENT_KEY] = active_component_key
    else:
        state[_AUTH_BROWSER_BRIDGE_ACTIVE_COMPONENT_KEY] = active_component_key
    component_data = {
        "storage_key": _BROWSER_STORAGE_KEY,
        "persisted_payload": pending_payload if not clear_pending and not skip_saved_restore else "",
        "clear": clear_pending,
        "clear_id": clear_id,
        "skip_saved_restore": skip_saved_restore,
    }
    try:
        result = _RECOVERY_CALLBACK_COMPONENT(
            data=component_data,
            default={
                "recovery_checked": False,
                "browser_session_result": None,
            },
            on_recovery_checked_change=lambda: None,
            on_recovery_payload_change=lambda: None,
            on_browser_session_result_change=lambda: None,
            key=active_component_key,
        )
    except Exception:
        state[_AUTH_NOTICE_KEY] = (
            "تعذّر تشغيل مستقبِل رابط الاستعادة داخل التطبيق. "
            "أعد تحميل التطبيق واطلب رسالة استعادة جديدة."
        )
        return None, False, False, None

    payload = getattr(result, "recovery_payload", None)
    checked = getattr(result, "recovery_checked", False)
    browser_result = getattr(result, "browser_session_result", None)
    if isinstance(result, dict):
        if not isinstance(payload, dict):
            payload = result.get("recovery_payload")
        checked = result.get("recovery_checked", checked)
        if not isinstance(browser_result, dict):
            browser_result = result.get("browser_session_result")

    if not isinstance(payload, dict):
        payload = None
    if not isinstance(browser_result, dict):
        browser_result = None

    # Recovery always wins over an old browser envelope. The callback URL is
    # scrubbed by the component before its one-time payload reaches Python.
    if payload is not None or not bool(checked):
        browser_result = None
    elif clear_pending:
        clear_acknowledged = (
            isinstance(browser_result, dict)
            and browser_result.get("clear_id") == clear_id
            and browser_result.get("status") in {"empty", "unavailable"}
        )
        if clear_acknowledged:
            state.pop(_PENDING_BROWSER_CLEAR, None)
            state.pop(_PENDING_BROWSER_CLEAR_ID, None)
        else:
            # Never let a previously returned ready envelope race a logout or
            # account switch. Wait for this operation's exact clear ID.
            browser_result = None
    elif pending_payload:
        payload_acknowledged = (
            isinstance(browser_result, dict)
            and browser_result.get("status") == "ready"
            and browser_result.get("payload") == pending_payload
        )
        if payload_acknowledged:
            state.pop(_PENDING_BROWSER_PAYLOAD, None)
        elif (
            isinstance(browser_result, dict)
            and browser_result.get("status") == "unavailable"
        ):
            # Storage denial is a terminal result, not an endless pending write.
            # Keep the authenticated in-memory session usable and surface the
            # existing browser-storage warning; never claim the selection is durable.
            state.pop(_PENDING_BROWSER_PAYLOAD, None)
        else:
            browser_result = None
    elif skip_saved_restore:
        if not (
            isinstance(browser_result, dict)
            and browser_result.get("status") == "skipped"
        ):
            browser_result = None

    return payload, bool(checked), True, browser_result


def _render_github_link_callback_component(st: Any) -> tuple[dict[str, Any] | None, bool, bool]:
    """Capture and immediately scrub the one-time Supabase PKCE callback code."""
    try:
        result = _GITHUB_LINK_CALLBACK_COMPONENT(
            on_github_link_checked_change=lambda: None,
            on_github_link_callback_change=lambda: None,
            key=_GITHUB_LINK_CALLBACK_COMPONENT_KEY,
        )
    except Exception:
        st.session_state[_AUTH_NOTICE_KEY] = (
            "تعذّر تشغيل مستقبِل عودة ربط GitHub. أعد تحميل التطبيق."
        )
        return None, False, False

    payload = getattr(result, "github_link_callback", None)
    checked = getattr(result, "github_link_checked", False)
    if isinstance(result, dict):
        if not isinstance(payload, dict):
            payload = result.get("github_link_callback")
        checked = result.get("github_link_checked", checked)
    return payload if isinstance(payload, dict) else None, bool(checked), True


def _normalize_auth_captcha_status(value: Any) -> str:
    """Accept only known component statuses and sanitized numeric Cloudflare codes."""
    raw = str(value or "loading")
    allowed = {
        "loading",
        "ready",
        "verified",
        "expired",
        "not_configured",
        "sitekey_invalid",
        "component_root_missing",
        "component_mount_error",
        "api_unavailable",
        "script_load_error",
        "render_error",
    }
    if raw in allowed:
        return raw
    prefix = "cloudflare_error_"
    if raw.startswith(prefix):
        code = raw[len(prefix):]
        if code == "unknown" or (code.isdigit() and 3 <= len(code) <= 8):
            return prefix + code
    return "unknown_error"


def _auth_captcha_status_message(status: str) -> str:
    """Return a safe Arabic explanation without exposing browser data or secrets."""
    messages = {
        "sitekey_invalid": "مفتاح موقع Turnstile غير صالح من ناحية التنسيق. راجع المفتاح العام المحفوظ للتطبيق الاختباري.",
        "component_root_missing": "لم ينشئ مكوّن التطبيق مساحة عرض Turnstile المطلوبة.",
        "component_mount_error": "تعذّر تشغيل مكوّن التحقق داخل Streamlit.",
        "api_unavailable": "وصل ملف Cloudflare، لكن واجهة Turnstile لم تصبح متاحة داخل التطبيق.",
        "script_load_error": "المتصفح لم يتمكن من تحميل مكتبة Cloudflare. قد يكون التحميل محجوبًا داخل الصفحة أو الإطار.",
        "render_error": "رفضت واجهة Turnstile تركيب أداة التحقق داخل صفحة التطبيق.",
        "expired": "انتهت صلاحية التحقق. أكمل التحدي الجديد قبل المتابعة.",
        "unknown_error": "حدث خطأ غير معروف أثناء تهيئة Turnstile. لم تُرسل أي بيانات مصادقة.",
    }
    if status in messages:
        return messages[status]
    prefix = "cloudflare_error_"
    if status.startswith(prefix):
        code = status[len(prefix):]
        cloudflare_messages = {
            "110100": "مفتاح الموقع غير صالح.",
            "110110": "مفتاح الموقع غير موجود في إعدادات Cloudflare.",
            "110200": "اسم نطاق التطبيق غير موجود في قائمة النطاقات المسموح بها للـ Widget.",
            "110600": "انتهت مهلة التحدي؛ حاول إكماله مجددًا.",
            "110620": "انتهت مهلة التفاعل مع التحدي؛ أعد المحاولة.",
            "200100": "هناك مشكلة محتملة في ساعة الجهاز أو التخزين المؤقت.",
            "200500": "تعذّر تحميل إطار التحقق من Cloudflare؛ تحقق من إمكانية الوصول إلى challenges.cloudflare.com داخل التطبيق.",
            "400020": "مفتاح الموقع غير صالح.",
            "400021": "هناك عدم تطابق بين منطقة مفتاح الموقع والنطاق.",
            "400070": "مفتاح الموقع معطّل في إعدادات Cloudflare.",
        }
        detail = cloudflare_messages.get(
            code,
            "فشل Cloudflare في إكمال التحدي. راجع رمز التشخيص مع وثائق Cloudflare."
        )
        return f"{detail} (رمز Cloudflare: {code})"
    return "حدث خطأ أثناء تهيئة Turnstile. لم تُرسل أي بيانات مصادقة."


def _render_auth_captcha(st: Any) -> tuple[str, bool, str]:
    """Render one transient Turnstile challenge shared by login/signup/recovery."""
    site_key = _secret(st, "SUPABASE_AUTH_CAPTCHA_SITE_KEY")
    if not site_key:
        return "", False, "not_configured"
    if len(site_key) > 255 or any(character.isspace() for character in site_key):
        return "", True, "sitekey_invalid"

    try:
        generation = int(st.session_state.get(_AUTH_CAPTCHA_RESET_GENERATION_KEY, 0))
    except (TypeError, ValueError):
        generation = 0
        st.session_state[_AUTH_CAPTCHA_RESET_GENERATION_KEY] = generation

    try:
        result = _AUTH_CAPTCHA_COMPONENT(
            data={"site_key": site_key, "generation": generation},
            default={"token": "", "generation": generation, "status": "loading"},
            on_token_change=lambda: None,
            on_generation_change=lambda: None,
            on_status_change=lambda: None,
            key=_AUTH_CAPTCHA_COMPONENT_KEY,
        )
    except Exception:
        return "", True, "component_mount_error"

    if isinstance(result, dict):
        token = result.get("token", "")
        token_generation = result.get("generation")
        status = result.get("status", "loading")
    else:
        token = getattr(result, "token", "")
        token_generation = getattr(result, "generation", None)
        status = getattr(result, "status", "loading")

    if token_generation != generation:
        token = ""
    if not isinstance(token, str) or not token or len(token) > 2048:
        token = ""
    return token, True, _normalize_auth_captcha_status(status)


def _rotate_auth_captcha(st: Any, *, notice_level: str = "", notice: str = "") -> None:
    """Invalidate the single-use token after every attempted Auth request."""
    if notice and notice_level in {"success", "info", "warning", "error"}:
        st.session_state[_AUTH_CAPTCHA_NOTICE_KEY] = (notice_level, notice)
    try:
        generation = int(st.session_state.get(_AUTH_CAPTCHA_RESET_GENERATION_KEY, 0))
    except (TypeError, ValueError):
        generation = 0
    st.session_state[_AUTH_CAPTCHA_RESET_GENERATION_KEY] = generation + 1
    st.rerun()


def _render_auth_captcha_notice(st: Any) -> None:
    notice = st.session_state.pop(_AUTH_CAPTCHA_NOTICE_KEY, None)
    if not isinstance(notice, (tuple, list)) or len(notice) != 2:
        return
    level, message = notice
    if level in {"success", "info", "warning", "error"} and isinstance(message, str):
        getattr(st, level)(message)


def _render_browser_session_bridge(st: Any) -> Any:
    """Synchronize pending encrypted persistence/clear operations with the browser."""
    state = st.session_state
    payload = str(state.get(_PENDING_BROWSER_PAYLOAD) or "")
    clear_pending = bool(state.get(_PENDING_BROWSER_CLEAR))
    clear_id = str(state.get(_PENDING_BROWSER_CLEAR_ID) or "")
    try:
        result = _BROWSER_SESSION_COMPONENT(
            persisted_payload=payload,
            clear=clear_pending,
            clear_id=clear_id,
            storage_key=_BROWSER_STORAGE_KEY,
            default=None,
            key=_BROWSER_COMPONENT_KEY,
        )
    except Exception:
        return None

    if clear_pending:
        # A Streamlit component can briefly return its previous value before
        # the browser processes the new clear command. Never expose that stale
        # encrypted "ready" payload to ensure_supabase_auth while logout or
        # account switching is in progress: doing so would resurrect the
        # previous user's session immediately after it was cleared server-side.
        clear_acknowledged = (
            isinstance(result, dict)
            and result.get("clear_id") == clear_id
            and result.get("status") in {"empty", "unavailable"}
        )
        if clear_acknowledged:
            state.pop(_PENDING_BROWSER_CLEAR, None)
            state.pop(_PENDING_BROWSER_CLEAR_ID, None)
            return result
        return None

    if payload and _browser_payload_from_result(result) == payload:
        state.pop(_PENDING_BROWSER_PAYLOAD, None)
    return result


def _schedule_browser_write(
    st: Any,
    session_state: dict[str, Any],
    *,
    pending_github_link: dict[str, Any] | None = None,
) -> None:
    sealed = _seal_browser_session_state(
        st, session_state, pending_github_link=pending_github_link
    )
    if sealed:
        st.session_state[_PENDING_BROWSER_PAYLOAD] = sealed


def persist_active_conversation_selection(
    st: Any,
    *,
    conversation_id: str,
    session_id: str,
) -> bool:
    """Persist only the verified owner's active workspace inside Fernet ciphertext."""
    state = st.session_state
    auth_state = state.get(AUTH_SESSION_KEY)
    if not isinstance(auth_state, dict):
        return False
    selection = _validated_active_conversation(
        {
            "user_id": auth_state.get("user_id"),
            "conversation_id": conversation_id,
            "session_id": session_id,
        },
        expected_user_id=str(auth_state.get("user_id") or ""),
    )
    if selection is None:
        return False
    state[ACTIVE_CONVERSATION_KEY] = selection
    pending = state.get(GITHUB_LINK_PENDING_KEY)
    _schedule_browser_write(
        st,
        auth_state,
        pending_github_link=pending if isinstance(pending, dict) else None,
    )
    return bool(state.get(_PENDING_BROWSER_PAYLOAD))


def _schedule_browser_clear(st: Any) -> None:
    st.session_state.pop(_PENDING_BROWSER_PAYLOAD, None)
    st.session_state[_PENDING_BROWSER_CLEAR] = True
    st.session_state[_PENDING_BROWSER_CLEAR_ID] = uuid.uuid4().hex


def is_supabase_auth_active(st: Any) -> bool:
    url, key, enabled = get_supabase_config(st)
    return bool(enabled and url and key and isinstance(st.session_state.get(AUTH_SESSION_KEY), dict))


def _client(st: Any) -> SupabaseAuthClient:
    url, key, enabled = get_supabase_config(st)
    if not (enabled and url and key):
        raise SupabaseAuthError("تسجيل الدخول الدائم غير مفعّل أو إعداداته غير مكتملة.")
    return SupabaseAuthClient(supabase_url=url, publishable_key=key)


def start_github_identity_link(st: Any) -> dict[str, Any]:
    """Start GitHub linking for the already verified Worker Admin session."""
    state = st.session_state
    auth_state = state.get(AUTH_SESSION_KEY)
    if not isinstance(auth_state, dict):
        raise SupabaseAuthError("تسجيل الدخول إلى حساب Supabase مطلوب قبل ربط GitHub.")
    _, cipher_status = _session_fernet(st)
    if cipher_status != "READY":
        raise SupabaseAuthError(
            "يلزم تفعيل حفظ جلسة Supabase المشفّر قبل بدء ربط GitHub."
        )
    existing = state.get(GITHUB_LINK_PENDING_KEY)
    if isinstance(existing, dict):
        try:
            validate_pending_github_link(
                existing,
                expected_user_id=str(auth_state.get("user_id") or ""),
                expected_issuer=str(auth_state.get("issuer") or ""),
                current_access_token=str(auth_state.get("access_token") or ""),
            )
        except (TypeError, ValueError):
            state.pop(GITHUB_LINK_PENDING_KEY, None)
        else:
            raise SupabaseAuthError(
                "توجد عملية ربط GitHub لم تنتهِ بعد. أكملها أو أعد تحميل الصفحة بعد انتهاء صلاحيتها."
            )

    client = _client(st)
    transaction = begin_github_identity_link(
        client,
        access_token=str(auth_state.get("access_token") or ""),
        expected_user_id=str(auth_state.get("user_id") or ""),
    )
    state[GITHUB_LINK_PENDING_KEY] = transaction
    _schedule_browser_write(
        st, auth_state, pending_github_link=transaction
    )
    if not state.get(_PENDING_BROWSER_PAYLOAD):
        state.pop(GITHUB_LINK_PENDING_KEY, None)
        raise SupabaseAuthError(
            "تعذّر حفظ معاملة PKCE داخل الجلسة المشفّرة. لم نبدأ الانتقال إلى GitHub."
        )
    return transaction


def _consume_github_link_callback(
    st: Any,
    client: SupabaseAuthClient,
    current_session: SupabaseAuthSession,
    callback: dict[str, Any],
) -> bool:
    """Consume one OAuth callback; preserve the original Auth user or fail closed."""
    state = st.session_state
    status = str(callback.get("status") or "")
    code = str(callback.get("auth_code") or "")
    fingerprint = hashlib.sha256(code.encode("utf-8")).hexdigest() if code else status
    if state.get("_supabase_github_link_callback_consumed") == fingerprint:
        state.pop(_GITHUB_LINK_CALLBACK_PENDING_KEY, None)
        return False
    state["_supabase_github_link_callback_consumed"] = fingerprint
    state.pop(_GITHUB_LINK_CALLBACK_PENDING_KEY, None)

    pending = state.get(GITHUB_LINK_PENDING_KEY)
    try:
        if status != "callback" or callback.get("error"):
            raise ValueError(
                "لم تكتمل موافقة GitHub أو أُعيد رابط OAuth غير صالح. ابدأ عملية ربط جديدة."
            )
        if not isinstance(pending, dict):
            raise ValueError(
                "لم نعثر على معاملة ربط صالحة في جلسة Supabase الأصلية. لم نعتمد رمز العودة."
            )
        new_session, _proof = complete_github_identity_link(
            client,
            transaction=pending,
            access_token=current_session.access_token,
            current_user_id=current_session.user_id,
            auth_code=code,
        )
    except ValueError as exc:
        state.pop(GITHUB_LINK_PENDING_KEY, None)
        _schedule_browser_write(st, current_session.to_state())
        state[_AUTH_NOTICE_KEY] = _auth_error_message(
            exc, "تعذّر إكمال ربط GitHub. لم نغيّر صلاحيات Worker Admin."
        )
        return True

    # The helper returns only after Auth /user proves the same UUID and the
    # exact owner GitHub provider ID. Do not modify operator/role rows here.
    state.pop(GITHUB_LINK_PENDING_KEY, None)
    _activate_session(st, new_session)
    _schedule_browser_write(st, new_session.to_state())
    state[GITHUB_LINK_SUCCESS_NOTICE_KEY] = (
        "تم ربط هوية GitHub بالجلسة الحالية بنجاح. لم تُمنح أي صلاحية Worker Admin جديدة."
    )
    return True


def _clear_session_data(state: Any, *, keep_auth: dict[str, Any] | None = None, subject: str = "") -> None:
    # Startup timings are application-level, allowlisted aggregates, not
    # account data. Preserve this one validated report so restoring/switching
    # an Auth subject cannot erase the first script-entry timestamp.
    startup_metrics = state.get(_STARTUP_PHASE_METRICS_KEY)
    active_browser_component_key = state.get(_AUTH_BROWSER_BRIDGE_ACTIVE_COMPONENT_KEY)
    if (
        not isinstance(startup_metrics, dict)
        or startup_metrics.get("schema") != "ai-council-startup-phase-telemetry/v2"
    ):
        startup_metrics = None

    # All conversation, context, audit, and widget state is user-scoped. Clear it
    # on account changes and sign-out so one user cannot inherit another session.
    for key in list(state.keys()):
        # Streamlit forbids changing a component widget's state after it has
        # been instantiated in the current run. Keep its opaque browser result;
        # the pending write/clear operation below replaces it on the next run.
        if key in {_BROWSER_COMPONENT_KEY, active_browser_component_key}:
            continue
        try:
            del state[key]
        except Exception:
            pass

    # This contains only fixed timing values/status codes and no identity,
    # prompts, conversation records, Auth tokens or widget values.
    if startup_metrics is not None:
        state[_STARTUP_PHASE_METRICS_KEY] = startup_metrics
    if isinstance(active_browser_component_key, str) and active_browser_component_key:
        state[_AUTH_BROWSER_BRIDGE_ACTIVE_COMPONENT_KEY] = active_browser_component_key
    if keep_auth is not None:
        state[AUTH_SESSION_KEY] = keep_auth
    if subject:
        state[ACTIVE_SUBJECT_KEY] = subject


def _activate_session(st: Any, session: SupabaseAuthSession) -> None:
    state = st.session_state
    previous_subject = str(state.get(ACTIVE_SUBJECT_KEY) or "")
    auth_state = session.to_state()
    if previous_subject != session.user_id:
        pending = state.get(GITHUB_LINK_PENDING_KEY)
        _clear_session_data(state, keep_auth=auth_state, subject=session.user_id)
        # A transaction restored beside this same encrypted session may survive
        # a fresh Streamlit connection, but never an account switch.
        if (
            isinstance(pending, dict)
            and str(pending.get("user_id") or "") == session.user_id
            and str(pending.get("issuer") or "") == session.issuer
        ):
            state[GITHUB_LINK_PENDING_KEY] = pending
    else:
        state[AUTH_SESSION_KEY] = auth_state
        state[ACTIVE_SUBJECT_KEY] = session.user_id


def logout_supabase_user(st: Any) -> None:
    """Revoke the current Supabase session when possible and clear browser state."""
    state = st.session_state
    auth_state = state.get(AUTH_SESSION_KEY)
    logout_failed = False
    if isinstance(auth_state, dict):
        try:
            _client(st).sign_out(str(auth_state.get("access_token") or ""))
        except Exception:
            # Local logout and browser cleanup must still happen even if the
            # Auth endpoint is unavailable; surface the limitation to the user.
            logout_failed = True
    _clear_session_data(state)
    _schedule_browser_clear(st)
    if logout_failed:
        state[_AUTH_NOTICE_KEY] = (
            "تم مسح الجلسة من هذا المتصفح، لكن تعذّر تأكيد إبطالها من خادم Supabase. "
            "تحقّق من الاتصال وسجّل الدخول مجددًا."
        )


def _unverified_jwt_issuer(access_token: str) -> str:
    """Read only the JWT issuer to select an allowlisted Auth endpoint.

    This value is not trusted for identity. The selected project's /user endpoint
    must validate the token signature before any recovery action is enabled.
    """
    parts = str(access_token or "").split(".")
    if len(parts) != 3 or len(parts[1]) > 8192:
        raise SupabaseAuthError("رابط استعادة كلمة المرور غير صالح أو منتهي.")
    try:
        encoded = parts[1]
        payload = json.loads(
            base64.urlsafe_b64decode(encoded + "=" * (-len(encoded) % 4)).decode("utf-8")
        )
    except Exception:
        raise SupabaseAuthError("تعذر قراءة جلسة استعادة كلمة المرور.") from None
    issuer = str(payload.get("iss") or "") if isinstance(payload, dict) else ""
    if not issuer:
        raise SupabaseAuthError("جلسة الاستعادة لا تحتوي على هوية مشروع صالحة.")
    return issuer


def _recovery_account_label(email: str) -> str:
    normalized = str(email or "").strip().casefold()
    fingerprint = hashlib.sha256(normalized.encode("utf-8")).hexdigest()
    for label, expected in _TEST_EMAIL_FINGERPRINTS.items():
        if fingerprint == expected:
            return label
    return ""


def _client_for_recovery_token(st: Any, access_token: str) -> tuple[SupabaseAuthClient, str]:
    """Choose only between production and the allowlisted isolated test project."""
    issuer = _unverified_jwt_issuer(access_token)
    url, key, enabled = get_supabase_config(st)
    production_issuer = f"{url.rstrip('/')}/auth/v1" if url else ""

    if issuer == f"{_TEST_PROJECT_URL}/auth/v1":
        return (
            SupabaseAuthClient(
                supabase_url=_TEST_PROJECT_URL,
                publishable_key=_secret(st, "SUPABASE_TEST_PUBLISHABLE_KEY") or _TEST_PROJECT_PUBLISHABLE_KEY,
            ),
            "test",
        )
    if enabled and url and key and issuer == production_issuer:
        return SupabaseAuthClient(supabase_url=url, publishable_key=key), "production"
    raise SupabaseAuthError("رابط الاستعادة لا يتبع مشروع اختبار أو إنتاج معتمدًا.")


def _capture_password_recovery(st: Any, browser_result: Any) -> bool:
    """Verify a one-time browser recovery callback with the token's own project."""
    state = st.session_state
    if not isinstance(browser_result, dict):
        return False
    if browser_result.get("status") == "password_recovery_invalid":
        state[_AUTH_NOTICE_KEY] = str(
            browser_result.get("message")
            or "تعذّر قراءة رمز الاستعادة. اطلب رابط استعادة جديدًا."
        )
        return True
    if browser_result.get("status") != "password_recovery":
        return False

    access_token = str(browser_result.get("access_token") or "").strip()
    refresh_token = str(browser_result.get("refresh_token") or "").strip()
    if not access_token or len(access_token) > 8192:
        state[_AUTH_NOTICE_KEY] = "رابط استعادة كلمة المرور غير مكتمل. اطلب رابطًا جديدًا."
        return True

    try:
        client, project_kind = _client_for_recovery_token(st, access_token)
        user = client.get_verified_user(access_token)
    except (ValueError, SupabaseAuthError):
        state[_AUTH_NOTICE_KEY] = (
            "تعذر التحقق من رابط الاستعادة. ربما انتهت صلاحيته أو لا يتبع مشروع Supabase المعتمد. "
            "اطلب رابط استعادة جديدًا."
        )
        return True

    account_label = _recovery_account_label(str(user.get("email") or "")) if project_kind == "test" else ""
    if project_kind == "test" and not account_label:
        state[_AUTH_NOTICE_KEY] = "الحساب الذي وصل منه الرابط ليس أحد حسابَي الاختبار المعتمدين."
        return True

    try:
        expires_in = int(browser_result.get("expires_in") or 1800)
    except (TypeError, ValueError):
        expires_in = 1800
    expires_in = max(60, min(expires_in, 3600))
    state[_RECOVERY_STATE_KEY] = {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "expires_at": int(time.time()) + expires_in,
        "user_id": str(user["id"]),
        "email": str(user.get("email") or ""),
        "issuer": client.issuer,
        "project_kind": project_kind,
        "account_label": account_label,
    }
    return True


def _render_password_recovery(st: Any) -> None:
    """Complete recovery with the user-scoped access token from the email link."""
    state = st.session_state
    recovery = state.get(_RECOVERY_STATE_KEY)
    if state.pop(_CLEAR_RECOVERY_WIDGETS_KEY, False):
        state.pop(_RECOVERY_PASSWORD_WIDGET_KEY, None)
        state.pop(_RECOVERY_CONFIRM_WIDGET_KEY, None)

    st.title("🔑 تعيين كلمة مرور جديدة")
    if not isinstance(recovery, dict):
        st.error("لا توجد جلسة استعادة صالحة.")
        return

    if int(recovery.get("expires_at") or 0) <= int(time.time()):
        state.pop(_RECOVERY_STATE_KEY, None)
        st.error("انتهت صلاحية رابط استعادة كلمة المرور. اطلب رابطًا جديدًا.")
        return

    project_kind = str(recovery.get("project_kind") or "")
    account_label = str(recovery.get("account_label") or "")
    if project_kind == "test":
        st.info(
            f"الحساب التجريبي ({account_label}) — مشروع الاختبار فقط. "
            "بعد الحفظ سنحدّث السر المقابل في GitHub Actions."
        )
    else:
        st.info("سيتم تحديث كلمة مرور حسابك في مشروع الإنتاج بعد التحقق من جلسة الاستعادة.")

    with st.form("supabase_password_recovery_form"):
        new_password = st.text_input(
            "كلمة المرور الجديدة (8 أحرف على الأقل؛ قد يطلب المشروع شروطًا إضافية)",
            type="password",
            key=_RECOVERY_PASSWORD_WIDGET_KEY,
        )
        confirm_password = st.text_input(
            "تأكيد كلمة المرور الجديدة",
            type="password",
            key=_RECOVERY_CONFIRM_WIDGET_KEY,
        )
        submitted = st.form_submit_button(
            "حفظ كلمة المرور الجديدة",
            type="primary",
            use_container_width=True,
        )

    if submitted:
        if new_password != confirm_password:
            st.error("كلمتا المرور غير متطابقتين.")
            return
        try:
            if len(new_password) < 8 or len(new_password) > 1024:
                raise ValueError("كلمة المرور يجب أن تكون بين 8 و1024 حرفًا.")
            if project_kind == "test":
                client = SupabaseAuthClient(
                    supabase_url=_TEST_PROJECT_URL,
                    publishable_key=_secret(st, "SUPABASE_TEST_PUBLISHABLE_KEY") or _TEST_PROJECT_PUBLISHABLE_KEY,
                )
            elif project_kind == "production":
                client = _client(st)
            else:
                raise SupabaseAuthError("مشروع الاسترداد غير معتمد.")
            user = client.update_password(str(recovery.get("access_token") or ""), new_password)
        except (ValueError, SupabaseAuthError) as exc:
            st.error(_auth_error_message(exc, "كلمة المرور الجديدة غير صالحة."))
            return

        state.pop(_RECOVERY_STATE_KEY, None)
        state[_CLEAR_RECOVERY_WIDGETS_KEY] = True
        if project_kind == "test":
            state[_RECOVERY_SUCCESS_NOTICE_KEY] = (
                f"تم تحديث كلمة مرور حساب الاختبار ({account_label}) بنجاح. "
                f"حدّث الآن GitHub Secret المقابل: SUPABASE_TEST_USER_{account_label}_PASSWORD "
                "بنفس كلمة المرور الجديدة، ثم أعد اختبار Auth وPostgREST."
            )
        else:
            refresh_token = str(recovery.get("refresh_token") or "").strip()
            if refresh_token:
                expires_at = int(time.time()) + 1800
                session = SupabaseAuthSession(
                    access_token=str(recovery.get("access_token") or ""),
                    refresh_token=refresh_token,
                    expires_at=expires_at,
                    user_id=str(user["id"]),
                    email=str(user.get("email") or recovery.get("email") or ""),
                    issuer=client.issuer,
                    verified_at=int(time.time()),
                )
                _activate_session(st, session)
                _schedule_browser_write(st, session.to_state())
                state[_RECOVERY_SUCCESS_NOTICE_KEY] = "تم تحديث كلمة مرور حسابك وتأكيد الجلسة بنجاح."
            else:
                state[_RECOVERY_SUCCESS_NOTICE_KEY] = (
                    "تم تحديث كلمة المرور بنجاح. سجّل الدخول مجددًا بكلمة المرور الجديدة."
                )
        st.rerun()



_STARTUP_PHASE_METRICS_KEY = "_ai_council_startup_phase_metrics"
_RECOVERY_READINESS_WAIT_KEY = "_ai_council_recovery_readiness_wait"

def _record_startup_phase(st: Any, phase: str, started_monotonic: float, status: str) -> None:
    """Append safe timings to the shared startup report without touching Auth decisions."""
    allowed_phases = {
        "supabase_auth_configuration", "supabase_recovery_listener",
        "supabase_recovery_readiness_wait", "supabase_github_callback_listener",
        "supabase_browser_session_bridge", "supabase_saved_session_revalidation",
        "supabase_turnstile_mount",
    }
    allowed_statuses = {
        "DISABLED", "ENABLED", "INVALID_CONFIG", "READY", "WAITING",
        "MOUNT_ERROR", "RETURNED", "NO_RESULT", "SESSION_VALID",
        "SESSION_REJECTED", "TOKEN_READY", "LOGIN_REQUIRED", "UNAVAILABLE",
        "EMPTY", "REFRESHED", "SKIPPED", "ERROR",
    }
    if phase not in allowed_phases:
        return
    safe_status = status if status in allowed_statuses else "ERROR"
    try:
        finished = time.perf_counter()
        duration = round(max(0.0, finished - float(started_monotonic)), 4)
        report = st.session_state.get(_STARTUP_PHASE_METRICS_KEY)
        if not isinstance(report, dict) or report.get("schema") != "ai-council-startup-phase-telemetry/v2":
            report = {"schema": "ai-council-startup-phase-telemetry/v2", "script_run_count": 0, "phases": {}, "runs": []}
        phases = report.get("phases")
        if not isinstance(phases, dict):
            phases = {}
        item = phases.get(phase)
        if not isinstance(item, dict):
            item = {"attempts": 0, "total_duration_seconds": 0.0, "max_duration_seconds": 0.0}
        item["attempts"] = int(item.get("attempts") or 0) + 1
        item["total_duration_seconds"] = round(float(item.get("total_duration_seconds") or 0.0) + duration, 4)
        item["max_duration_seconds"] = round(max(float(item.get("max_duration_seconds") or 0.0), duration), 4)
        item["last_duration_seconds"] = duration
        item["last_status"] = safe_status
        phases[phase] = item
        report["phases"] = phases

        # Main creates each run. Auth contributes only fixed phase/status codes
        # and monotonic timings; no tokens, cookies, email, URL or Auth payload.
        runs = report.get("runs")
        if isinstance(runs, list) and runs and isinstance(runs[-1], dict):
            current_run = runs[-1]
            run_started = current_run.get("started_monotonic")
            if isinstance(run_started, (int, float)) and not isinstance(run_started, bool):
                elapsed = round(max(0.0, finished - float(run_started)), 4)
                item["last_elapsed_from_script_entry_seconds"] = elapsed
                events = current_run.get("phase_events")
                if not isinstance(events, list):
                    events = []
                events.append({
                    "phase": phase,
                    "status": safe_status,
                    "duration_seconds": duration,
                    "elapsed_from_script_entry_seconds": elapsed,
                })
                current_run["phase_events"] = events[-48:]

        st.session_state[_STARTUP_PHASE_METRICS_KEY] = report
    except Exception:
        # Startup diagnostics are strictly observational and must never block Auth.
        return


def ensure_supabase_auth(st: Any) -> bool | None:
    """Gate the app when enabled; None means Supabase Auth is not configured."""
    config_started = time.perf_counter()
    url, key, enabled = get_supabase_config(st)
    if not enabled:
        _record_startup_phase(st, "supabase_auth_configuration", config_started, "DISABLED")
        return None
    _record_startup_phase(st, "supabase_auth_configuration", config_started, "ENABLED" if url and key else "INVALID_CONFIG")
    if not url or not key:
        st.error(
            "تم تفعيل SUPABASE_AUTH_ENABLED لكن SUPABASE_URL أو "
            "SUPABASE_PUBLISHABLE_KEY غير مضبوط في Streamlit Secrets."
        )
        return False

    try:
        client = _client(st)
    except (ValueError, SupabaseAuthError):
        st.error("إعداد Supabase Auth غير صالح. راجع عنوان المشروع ومفتاح Publishable.")
        return False

    cipher, cipher_status = _session_fernet(st)
    recovery_listener_started = time.perf_counter()
    recovery_payload, recovery_checked, recovery_component_ok, browser_result = _render_recovery_callback_component(st)
    _record_startup_phase(st, "supabase_recovery_listener", recovery_listener_started, "MOUNT_ERROR" if not recovery_component_ok else "READY" if recovery_checked else "WAITING")
    wait_state = st.session_state.get(_RECOVERY_READINESS_WAIT_KEY)
    wait_state_process_id = 0
    if isinstance(wait_state, dict):
        try:
            wait_state_process_id = int(wait_state.get("process_id") or 0)
        except (TypeError, ValueError, OverflowError):
            wait_state_process_id = 0
    if recovery_component_ok and not recovery_checked:
        if not isinstance(wait_state, dict) or wait_state_process_id != os.getpid():
            st.session_state[_RECOVERY_READINESS_WAIT_KEY] = {"process_id": os.getpid(), "started_monotonic": time.perf_counter()}
    elif recovery_checked and isinstance(wait_state, dict) and wait_state_process_id == os.getpid():
        try:
            wait_started = float(wait_state.get("started_monotonic"))
            _record_startup_phase(st, "supabase_recovery_readiness_wait", wait_started, "READY")
        except (TypeError, ValueError, OverflowError):
            _record_startup_phase(st, "supabase_recovery_readiness_wait", time.perf_counter(), "ERROR")
        st.session_state.pop(_RECOVERY_READINESS_WAIT_KEY, None)
    github_listener_started = time.perf_counter()
    github_link_payload, github_link_checked, github_link_component_ok = (
        _render_github_link_callback_component(st)
    )
    _record_startup_phase(st, "supabase_github_callback_listener", github_listener_started, "MOUNT_ERROR" if not github_link_component_ok else "READY" if github_link_checked else "WAITING")
    if github_link_payload is not None:
        # Keep the one-time code only in server-side Streamlit state while the
        # encrypted browser envelope restores the matching original session.
        st.session_state[_GITHUB_LINK_CALLBACK_PENDING_KEY] = github_link_payload
    pending_github_callback = st.session_state.get(_GITHUB_LINK_CALLBACK_PENDING_KEY)
    success_notice = st.session_state.pop(_RECOVERY_SUCCESS_NOTICE_KEY, "")
    if success_notice:
        st.success(str(success_notice))
    github_link_success = st.session_state.pop(GITHUB_LINK_SUCCESS_NOTICE_KEY, "")
    if github_link_success:
        st.success(str(github_link_success))
    notice = st.session_state.pop(_AUTH_NOTICE_KEY, "")
    if notice:
        st.warning(str(notice))

    if not isinstance(st.session_state.get(_RECOVERY_STATE_KEY), dict):
        recovery_handled = _capture_password_recovery(st, recovery_payload)
        if recovery_handled and not isinstance(st.session_state.get(_RECOVERY_STATE_KEY), dict):
            callback_notice = st.session_state.pop(_AUTH_NOTICE_KEY, "")
            if callback_notice:
                st.warning(str(callback_notice))
            # Do not mount the v1 storage iframe in the same run that handles
            # a recovery callback; it must not compete for the rerun or payload.
            return False
    if isinstance(st.session_state.get(_RECOVERY_STATE_KEY), dict):
        _render_password_recovery(st)
        return False
    if not recovery_component_ok:
        return False
    if not recovery_checked:
        st.info("جارٍ تهيئة استقبال رابط الاستعادة بأمان…")
        return False
    # The callback listener is mounted early but must not block ordinary
    # email/password sign-in while its first browser state update is pending.
    # Worker Admin keeps the link action disabled until readiness is confirmed.
    if github_link_component_ok and github_link_checked:
        st.session_state[GITHUB_LINK_CALLBACK_READY_KEY] = True
    elif not github_link_component_ok:
        st.session_state[GITHUB_LINK_CALLBACK_READY_KEY] = False

    # The recovery V2 component has already inspected the URL and returned
    # the encrypted localStorage result in the same frontend update. Do not
    # mount the legacy V1 iframe or consume any result before recovery readiness.
    browser_bridge_started = time.perf_counter()
    skip_saved_session_restore = (
        st.session_state.get(_SKIP_BROWSER_SESSION_RESTORE_KEY) is True
        and not isinstance(st.session_state.get(AUTH_SESSION_KEY), dict)
        and not st.session_state.get(_PENDING_BROWSER_CLEAR)
    )
    if skip_saved_session_restore:
        browser_result = {"status": "skipped"}

    browser_bridge_status = "NO_RESULT"
    if isinstance(browser_result, dict):
        raw_browser_status = str(browser_result.get("status") or "").lower()
        browser_bridge_status = (
            "SKIPPED" if raw_browser_status == "skipped"
            else "UNAVAILABLE" if raw_browser_status == "unavailable"
            else "EMPTY" if raw_browser_status == "empty"
            else "RETURNED"
        )
    _record_startup_phase(st, "supabase_browser_session_bridge", browser_bridge_started, browser_bridge_status)
    if (
        st.session_state.get(_PENDING_BROWSER_PAYLOAD)
        and not st.session_state.get(_PENDING_BROWSER_CLEAR)
        and recovery_payload is None
    ):
        # A chat/account selection is not considered durable until the same-page
        # component confirms that the encrypted envelope reached browser storage.
        # Keep the room/auth controls hidden during this single acknowledgement turn.
        st.info("جارٍ حفظ اختيار المحادثة داخل الجلسة المشفّرة لهذا المتصفح…")
        return False
    if cipher_status != "READY":
        st.warning(
            "استعادة الدخول عند فتح اتصال جديد غير مفعّلة بعد. أضف سر "
            "SUPABASE_SESSION_ENCRYPTION_KEY (مفتاح Fernet محفوظ في Streamlit Secrets) "
            "لتمكين حفظ الجلسة المشفّر؛ تسجيل الدخول الحالي يظل متاحًا."
        )
    elif isinstance(browser_result, dict) and browser_result.get("status") == "unavailable":
        st.warning(
            "تعذّر الوصول إلى التخزين المحلي للمتصفح؛ سيعمل الدخول واختيار المحادثة "
            "في الجلسة الحالية فقط، وقد لا تبقى المحادثة النشطة بعد إغلاق التطبيق."
        )

    stored = st.session_state.get(AUTH_SESSION_KEY)
    recovered_from_browser = False
    restored_active_conversation = None
    if not isinstance(stored, dict) and cipher is not None and cipher_status == "READY":
        browser_payload = _browser_payload_from_result(browser_result)
        if browser_payload:
            recovered_envelope = _unseal_browser_session_envelope(st, browser_payload)
            if recovered_envelope is None:
                _schedule_browser_clear(st)
                st.rerun()
                return False
            stored, pending_github_link, restored_active_conversation = recovered_envelope
            if pending_github_link is not None:
                st.session_state[GITHUB_LINK_PENDING_KEY] = pending_github_link
            recovered_from_browser = True

    if pending_github_callback is not None and not isinstance(stored, dict):
        if isinstance(browser_result, dict) and browser_result.get("status") in {"empty", "unavailable"}:
            st.session_state.pop(_GITHUB_LINK_CALLBACK_PENDING_KEY, None)
            st.error(
                "لم نستطع استعادة جلسة Supabase المشفّرة المرتبطة بمعاملة الربط. "
                "لم نستخدم رمز OAuth؛ سجّل الدخول مجددًا وابدأ عملية ربط جديدة."
            )
            return False
        st.info("جارٍ استعادة جلسة Supabase الأصلية المشفّرة قبل معالجة عودة GitHub…")
        return False

    if isinstance(stored, dict):
        session_restore_started = time.perf_counter()
        try:
            session = client.restore_or_refresh(stored)
        except SupabaseAuthTransientError as exc:
            _record_startup_phase(
                st,
                "supabase_saved_session_revalidation",
                session_restore_started,
                "RETRYABLE_SERVICE_ERROR",
            )
            pending_state = exc.pending_session_state
            if isinstance(pending_state, dict):
                # Accept a rotated pair only for the exact previously bound owner.
                # It remains unauthenticated until a later Auth /user check passes.
                expected_user_id = str(stored.get("user_id") or "").strip()
                expected_issuer = f"{url.rstrip('/')}/auth/v1"
                try:
                    pending_expires_at = int(pending_state.get("expires_at") or 0)
                except (TypeError, ValueError, OverflowError):
                    pending_expires_at = 0
                if (
                    expected_user_id
                    and str(pending_state.get("user_id") or "") == expected_user_id
                    and str(pending_state.get("issuer") or "") == expected_issuer
                    and str(pending_state.get("access_token") or "").strip()
                    and str(pending_state.get("refresh_token") or "").strip()
                    and pending_expires_at > 0
                ):
                    if (
                        isinstance(restored_active_conversation, dict)
                        and restored_active_conversation.get("user_id") == expected_user_id
                    ):
                        st.session_state[ACTIVE_CONVERSATION_KEY] = restored_active_conversation
                    pending_link = st.session_state.get(GITHUB_LINK_PENDING_KEY)
                    st.session_state[AUTH_SESSION_KEY] = dict(pending_state)
                    _schedule_browser_write(
                        st,
                        dict(pending_state),
                        pending_github_link=pending_link if isinstance(pending_link, dict) else None,
                    )
                    st.warning(
                        "تم استلام بيانات تجديد الجلسة، لكن تعذّر تأكيد هوية الحساب بسبب عطل اتصال مؤقت. "
                        "حفظنا البيانات الجديدة مشفّرة، ولن نفتح الغرفة قبل التحقق من الهوية."
                    )
                    st.rerun()
                    return False

            # Crucially, a timeout, rate limit, or Auth 5xx is not proof of a
            # revoked session. Keep both server state and encrypted browser state.
            st.warning(
                "تعذّر التحقق من جلسة الدخول بسبب مشكلة مؤقتة في الاتصال بخدمة المصادقة. "
                "لم نمسح الجلسة المحفوظة أو المشفّرة. أعد المحاولة بعد استقرار الاتصال."
            )
            if st.button(
                "إعادة محاولة التحقق من الجلسة",
                key="supabase_retry_saved_session_revalidation",
                use_container_width=True,
            ):
                st.rerun()
            return False
        except SupabaseAuthError:
            _record_startup_phase(st, "supabase_saved_session_revalidation", session_restore_started, "SESSION_REJECTED")
            _clear_session_data(st.session_state)
            _schedule_browser_clear(st)
            st.session_state[_AUTH_NOTICE_KEY] = (
                "انتهت جلسة الدخول أو لم تعد صالحة. تم طلب مسح الجلسة المحفوظة؛ سجّل الدخول مجددًا."
            )
            st.rerun()
            return False
        else:
            refreshed_state = session.to_state()
            needs_browser_update = _browser_session_requires_persistence_update(
                stored,
                refreshed_state,
            )
            session_status = "REFRESHED" if needs_browser_update else "SESSION_VALID"
            _record_startup_phase(st, "supabase_saved_session_revalidation", session_restore_started, session_status)
            _activate_session(st, session)
            if (
                recovered_from_browser
                and restored_active_conversation is not None
                and restored_active_conversation.get("user_id") == session.user_id
            ):
                # Rehydrate only after Supabase /user validates the same owner.
                st.session_state[ACTIVE_CONVERSATION_KEY] = restored_active_conversation
            st.session_state.pop(_SKIP_BROWSER_SESSION_RESTORE_KEY, None)
            # Consume the callback before any refresh-triggered rerun; the
            # one-time authorization code is scrubbed from the URL already.
            if pending_github_callback is not None:
                if _consume_github_link_callback(st, client, session, pending_github_callback):
                    st.rerun()
                    return False
            if needs_browser_update and cipher_status == "READY":
                pending = st.session_state.get(GITHUB_LINK_PENDING_KEY)
                _schedule_browser_write(
                    st, refreshed_state,
                    pending_github_link=pending if isinstance(pending, dict) else None,
                )
                st.rerun()
                return False
            if recovered_from_browser and cipher_status == "READY" and not needs_browser_update:
                # The encrypted browser envelope has already been read and is
                # valid; avoid rewriting it on every rerun.
                pass
            return True

    if pending_github_callback is not None:
        st.error(
            "وصلت عودة OAuth دون جلسة Supabase أصلية صالحة. لم نستخدم الرمز ولم نبدّل الحساب."
        )
        st.session_state.pop(_GITHUB_LINK_CALLBACK_PENDING_KEY, None)
        return False

    # Do not mount login-only Turnstile while the encrypted browser-session
    # component is still resolving. Recovery and GitHub callback inspection
    # remain ahead of this point, and Auth /user verification is unchanged.
    if browser_result is None and st.session_state.get(_PENDING_BROWSER_CLEAR):
        st.info("جارٍ تأكيد مسح الجلسة السابقة من المتصفح. لن نستخدم أي جلسة قديمة.")
        return False

    if (
        browser_result is None
        and cipher is not None
        and cipher_status == "READY"
        and not isinstance(st.session_state.get(AUTH_SESSION_KEY), dict)
    ):
        st.info("جارٍ التحقق من الجلسة المحفوظة والمشفّرة في هذا المتصفح…")
        if st.button(
            "المتابعة إلى تسجيل الدخول دون استعادة الجلسة المحفوظة",
            key="supabase_skip_saved_session_restore",
            use_container_width=True,
        ):
            st.session_state[_SKIP_BROWSER_SESSION_RESTORE_KEY] = True
            st.rerun()
        return False

    captcha_started = time.perf_counter()
    captcha_token, captcha_enabled, captcha_status = _render_auth_captcha(st)
    _record_startup_phase(st, "supabase_turnstile_mount", captcha_started, "TOKEN_READY" if captcha_enabled and captcha_token else "WAITING" if captcha_enabled else "DISABLED")
    _render_auth_captcha_notice(st)

    st.title("🔐 تسجيل الدخول إلى مجلس الذكاء الاصطناعي")
    st.caption("تُحفظ المحادثات تحت حسابك المصادق عليه. لا تستخدم مفاتيح إدارية هنا.")
    if captcha_enabled:
        if captcha_status in {"verified"} and captcha_token:
            st.success("تم اجتياز التحقق الأمني. سيُستهلك الرمز بعد طلب المصادقة.")
        elif captcha_status in {"loading", "ready", "expired"}:
            st.info(_auth_captcha_status_message(captcha_status) if captcha_status == "expired" else "أكمل اختبار Cloudflare Turnstile قبل تسجيل الدخول أو إنشاء الحساب أو طلب الاستعادة.")
        else:
            st.error(_auth_captcha_status_message(captcha_status))

    sign_in_tab, sign_up_tab = st.tabs(["تسجيل الدخول", "إنشاء حساب"])

    with sign_in_tab:
        with st.form("supabase_email_password_signin"):
            email = st.text_input("البريد الإلكتروني", key="supabase_signin_email")
            password = st.text_input("كلمة المرور", type="password", key="supabase_signin_password")
            submitted = st.form_submit_button("تسجيل الدخول", type="primary", use_container_width=True)
        if submitted:
            if captcha_enabled and not captcha_token:
                st.error("أكمل اختبار التحقق الأمني أولًا. لم يتم إرسال بيانات تسجيل الدخول.")
            else:
                auth_error = ""
                try:
                    session = client.sign_in(
                        email,
                        password,
                        captcha_token=captcha_token or None,
                    )
                    _activate_session(st, session)
                    _schedule_browser_write(st, session.to_state())
                except (ValueError, SupabaseAuthError) as exc:
                    auth_error = _auth_error_message(exc, "راجع البريد الإلكتروني وكلمة المرور.")
                if captcha_enabled:
                    _rotate_auth_captcha(
                        st,
                        notice_level="error" if auth_error else "",
                        notice=auth_error,
                    )
                elif auth_error:
                    st.error(auth_error)
                else:
                    st.rerun()

        with st.form("supabase_password_recovery_request"):
            recovery_email = st.text_input(
                "استعادة كلمة المرور — البريد الإلكتروني",
                key="supabase_recovery_request_email",
            )
            recovery_requested = st.form_submit_button(
                "إرسال رابط استعادة كلمة المرور",
                use_container_width=True,
            )
        if recovery_requested:
            if captcha_enabled and not captcha_token:
                st.error("أكمل اختبار التحقق الأمني أولًا. لم يتم إرسال طلب الاستعادة.")
            else:
                recovery_redirect = (
                    _secret(st, "SUPABASE_AUTH_RECOVERY_REDIRECT_URL")
                    or "https://free-chat-app-mgbqhrgxmuryjfk2dwxgkv.streamlit.app.streamlit.app/"
                )
                auth_error = ""
                success_message = ""
                try:
                    client.send_password_recovery(
                        recovery_email,
                        recovery_redirect,
                        captcha_token=captcha_token or None,
                    )
                except (ValueError, SupabaseAuthError) as exc:
                    auth_error = _auth_error_message(
                        exc,
                        "راجع عنوان البريد الإلكتروني ورابط الاستعادة.",
                    )
                else:
                    success_message = (
                        "تم إرسال طلب الاستعادة إن كان البريد مرتبطًا بحساب. "
                        "افتح رسالة Supabase واتبع الرابط لتعيين كلمة مرور جديدة."
                    )
                if captcha_enabled:
                    _rotate_auth_captcha(
                        st,
                        notice_level="error" if auth_error else "success",
                        notice=auth_error or success_message,
                    )
                elif auth_error:
                    st.error(auth_error)
                else:
                    st.success(success_message)

    with sign_up_tab:
        with st.form("supabase_email_password_signup"):
            new_email = st.text_input("البريد الإلكتروني", key="supabase_signup_email")
            new_password = st.text_input("كلمة المرور (8 أحرف على الأقل؛ قد يطلب المشروع شروطًا إضافية)", type="password", key="supabase_signup_password")
            confirm_password = st.text_input("تأكيد كلمة المرور", type="password", key="supabase_signup_password_confirm")
            create = st.form_submit_button("إنشاء حساب", type="primary", use_container_width=True)
        if create:
            if new_password != confirm_password:
                st.error("كلمتا المرور غير متطابقتين.")
            elif captcha_enabled and not captcha_token:
                st.error("أكمل اختبار التحقق الأمني أولًا. لم يتم إرسال طلب إنشاء الحساب.")
            else:
                auth_error = ""
                success_message = ""
                try:
                    session = client.sign_up(
                        new_email,
                        new_password,
                        captcha_token=captcha_token or None,
                    )
                except (ValueError, SupabaseAuthError) as exc:
                    auth_error = _auth_error_message(exc, "راجع البريد الإلكتروني وكلمة المرور.")
                else:
                    if session is None:
                        success_message = (
                            "تم استقبال طلب إنشاء الحساب. افتح رسالة التأكيد التي يرسلها Supabase ثم سجّل الدخول."
                        )
                    else:
                        _activate_session(st, session)
                        _schedule_browser_write(st, session.to_state())
                if captcha_enabled:
                    _rotate_auth_captcha(
                        st,
                        notice_level="error" if auth_error else ("success" if success_message else ""),
                        notice=auth_error or success_message,
                    )
                elif auth_error:
                    st.error(auth_error)
                elif success_message:
                    st.success(success_message)
                else:
                    st.rerun()
    st.caption("المصادقة تتم عبر Supabase Auth؛ يتم تأكيد هوية المستخدم من استجابة /auth/v1/user.")
    return False
