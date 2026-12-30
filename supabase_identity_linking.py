"""Fail-closed GitHub identity linking for the existing Supabase Auth user.

The OAuth authorization URL and PKCE verifier are transaction material. Callers
must persist the returned transaction only inside the existing Fernet-encrypted
browser-session envelope and must never log or display its contents.
"""
from __future__ import annotations

import base64
import hashlib
import re
import secrets
import time
import uuid
from typing import Any
from urllib.parse import parse_qs, urlencode, urlsplit


GITHUB_PROVIDER = "github"
GITHUB_AUTHORIZATION_HOST = "github.com"
GITHUB_AUTHORIZATION_PATH = "/login/oauth/authorize"
GITHUB_OWNER_PROVIDER_ID = "319539287"
GITHUB_LINK_TRANSACTION_VERSION = 1
GITHUB_LINK_TRANSACTION_TTL_SECONDS = 600
GITHUB_LINK_CALLBACK_URL = "https://free-chat-app-mgbqhrgxmuryjfk2dwxgkv.streamlit.app.streamlit.app/"

_CODE_VERIFIER_RE = re.compile(r"^[A-Za-z0-9._~-]{43,128}$")
_AUTH_CODE_RE = re.compile(r"^[A-Za-z0-9._~-]{1,4096}$")


def _b64url(value: bytes) -> str:
    return base64.urlsafe_b64encode(value).decode("ascii").rstrip("=")


def generate_pkce_pair() -> tuple[str, str]:
    """Generate an RFC 7636 verifier and an S256 challenge."""
    verifier = _b64url(secrets.token_bytes(48))
    challenge = _b64url(hashlib.sha256(verifier.encode("ascii")).digest())
    if not _CODE_VERIFIER_RE.fullmatch(verifier):
        raise ValueError("تعذّر إنشاء معاملة ربط آمنة.")
    return verifier, challenge


def _normalise_user_id(value: Any) -> str:
    try:
        parsed = uuid.UUID(str(value or "").strip())
    except (TypeError, ValueError, AttributeError):
        raise ValueError("تعذّر إثبات هوية حساب Supabase الحالي.") from None
    return str(parsed)


def _github_identity_entries(user: dict[str, Any]) -> list[dict[str, Any]]:
    identities = user.get("identities")
    if not isinstance(identities, list):
        raise ValueError("تعذّر قراءة هويات الحساب من Supabase Auth.")
    return [
        identity for identity in identities
        if isinstance(identity, dict) and identity.get("provider") == GITHUB_PROVIDER
    ]


def _github_provider_id(identity: dict[str, Any]) -> str:
    data = identity.get("identity_data")
    provider_id = ""
    if isinstance(data, dict):
        provider_id = str(data.get("sub") or data.get("id") or "").strip()
    if not provider_id:
        provider_id = str(identity.get("provider_id") or "").strip()
    return provider_id


def _github_identity_ids(user: dict[str, Any]) -> list[str]:
    return [_github_provider_id(item) for item in _github_identity_entries(user)]


def _token_fingerprint(token: str) -> str:
    value = str(token or "").strip()
    if not value:
        raise ValueError("انتهت جلسة Supabase الأصلية؛ أوقفنا عملية الربط.")
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def _validate_github_authorization_url(
    value: Any, *, expected_callback_url: str
) -> str:
    url = str(value or "").strip()
    try:
        parsed = urlsplit(url)
        query = parse_qs(parsed.query, strict_parsing=False)
    except (TypeError, ValueError):
        raise ValueError("رفض التطبيق عنوان تفويض GitHub غير صالح.") from None
    redirect_uris = query.get("redirect_uri", [])
    if (
        parsed.scheme != "https"
        or parsed.hostname != GITHUB_AUTHORIZATION_HOST
        or parsed.path != GITHUB_AUTHORIZATION_PATH
        or parsed.username
        or parsed.password
        or not query.get("client_id")
        or not query.get("state")
        or redirect_uris != [str(expected_callback_url or "").strip()]
    ):
        raise ValueError(
            "رفض التطبيق عنوان تفويض GitHub أو callback غير مطابق للمشروع المعتمد."
        )
    return url


def validate_pending_github_link(
    transaction: Any,
    *,
    expected_user_id: str,
    expected_issuer: str,
    now: int | None = None,
    current_access_token: str = "",
) -> dict[str, Any]:
    """Validate an encrypted pending transaction before consuming a callback."""
    if not isinstance(transaction, dict):
        raise ValueError("لا توجد معاملة ربط GitHub معلّقة.")
    timestamp = int(time.time()) if now is None else int(now)
    try:
        version = transaction.get("version")
        provider = transaction.get("provider")
        user_id = _normalise_user_id(transaction.get("user_id"))
        issuer = str(transaction.get("issuer") or "").strip()
        created_at = int(transaction.get("created_at"))
        expires_at = int(transaction.get("expires_at"))
        verifier = str(transaction.get("code_verifier") or "")
        transaction_id = str(transaction.get("transaction_id") or "")
        session_fingerprint = str(transaction.get("session_fingerprint") or "")
        authorization_url = _validate_github_authorization_url(
            transaction.get("authorization_url"),
            expected_callback_url=f"{str(expected_issuer or '').rstrip('/')}/callback",
        )
    except (TypeError, ValueError, OverflowError):
        raise ValueError("بيانات معاملة ربط GitHub غير مكتملة أو غير صالحة.") from None

    expected_id = _normalise_user_id(expected_user_id)
    if (
        version != GITHUB_LINK_TRANSACTION_VERSION
        or provider != GITHUB_PROVIDER
        or user_id != expected_id
        or issuer != str(expected_issuer or "").strip()
        or not _CODE_VERIFIER_RE.fullmatch(verifier)
        or not re.fullmatch(r"[0-9a-f]{32}", transaction_id)
        or not re.fullmatch(r"[0-9a-f]{64}", session_fingerprint)
        or (
            current_access_token
            and session_fingerprint != _token_fingerprint(current_access_token)
        )
        or created_at > timestamp + 30
        or expires_at <= timestamp
        or expires_at <= created_at
        or expires_at - created_at > GITHUB_LINK_TRANSACTION_TTL_SECONDS
    ):
        raise ValueError(
            "انتهت معاملة ربط GitHub أو لم تعد مرتبطة بجلسة Supabase الأصلية. ابدأ الربط من جديد."
        )

    return {
        "version": GITHUB_LINK_TRANSACTION_VERSION,
        "provider": GITHUB_PROVIDER,
        "user_id": user_id,
        "issuer": issuer,
        "created_at": created_at,
        "expires_at": expires_at,
        "code_verifier": verifier,
        "transaction_id": transaction_id,
        "session_fingerprint": session_fingerprint,
        "authorization_url": authorization_url,
    }


def begin_github_identity_link(
    client: Any,
    *,
    access_token: str,
    expected_user_id: str,
    redirect_to: str = GITHUB_LINK_CALLBACK_URL,
    now: int | None = None,
) -> dict[str, Any]:
    """Start Supabase manual identity linking for the currently signed-in user.

    This only creates the short-lived Auth flow state and returns a sanitized-
    scope URL. It does not grant Worker Admin access.
    """
    expected_id = _normalise_user_id(expected_user_id)
    callback = str(redirect_to or "").strip()
    if callback != GITHUB_LINK_CALLBACK_URL:
        raise ValueError("عنوان العودة لربط GitHub ليس ضمن قائمة السماح الثابتة.")

    token = str(access_token or "").strip()
    if not token:
        raise ValueError("انتهت جلسة Supabase؛ سجّل الدخول من جديد.")
    try:
        current_user = client.get_verified_user(token)
    except Exception:
        raise ValueError("تعذّر إعادة التحقق من جلسة Supabase الحالية.") from None
    current_id = _normalise_user_id(current_user.get("id"))
    if current_id != expected_id:
        raise ValueError("تغيّرت هوية جلسة Supabase؛ أوقفنا عملية الربط.")

    existing_github_ids = _github_identity_ids(current_user)
    if existing_github_ids:
        if GITHUB_OWNER_PROVIDER_ID in existing_github_ids:
            raise ValueError("هوية GitHub المطلوبة مرتبطة بالفعل بهذا الحساب.")
        raise ValueError(
            "هذا الحساب يحتوي بالفعل على هوية GitHub مختلفة. أوقفنا الربط لمنع إضافة هوية غير المالك."
        )

    verifier, challenge = generate_pkce_pair()
    params = urlencode(
        {
            "provider": GITHUB_PROVIDER,
            "redirect_to": callback,
            "code_challenge": challenge,
            "code_challenge_method": "s256",
            "skip_http_redirect": "true",
        }
    )
    try:
        response = client._request(
            "GET",
            f"user/identities/authorize?{params}",
            access_token=token,
        )
    except Exception:
        raise ValueError("تعذّر بدء ربط GitHub عبر Supabase Auth.") from None

    if not isinstance(response, dict):
        raise ValueError("لم يُرجع Supabase رابط تفويض صالحًا.")
    authorization_url = _validate_github_authorization_url(
        response.get("url"),
        expected_callback_url=f"{str(client.issuer).rstrip('/')}/callback",
    )
    created_at = int(time.time()) if now is None else int(now)
    return {
        "version": GITHUB_LINK_TRANSACTION_VERSION,
        "provider": GITHUB_PROVIDER,
        "user_id": expected_id,
        "issuer": str(client.issuer),
        "created_at": created_at,
        "expires_at": created_at + GITHUB_LINK_TRANSACTION_TTL_SECONDS,
        "code_verifier": verifier,
        "transaction_id": uuid.uuid4().hex,
        "session_fingerprint": _token_fingerprint(token),
        "authorization_url": authorization_url,
    }


def complete_github_identity_link(
    client: Any,
    *,
    transaction: Any,
    access_token: str,
    current_user_id: str,
    auth_code: str,
    expected_provider_id: str = GITHUB_OWNER_PROVIDER_ID,
    now: int | None = None,
) -> tuple[Any, dict[str, str]]:
    """Exchange a one-time PKCE code and require the exact original Auth user.

    The returned session must be activated only after this function succeeds.
    A different provider ID is a hard failure; no operator role is granted here.
    """
    tx = validate_pending_github_link(
        transaction,
        expected_user_id=current_user_id,
        expected_issuer=client.issuer,
        now=now,
        current_access_token=access_token,
    )
    code = str(auth_code or "").strip()
    if not _AUTH_CODE_RE.fullmatch(code):
        raise ValueError("رمز عودة GitHub غير صالح أو منتهي.")

    token = str(access_token or "").strip()
    if not token:
        raise ValueError("انتهت جلسة Supabase الأصلية؛ أوقفنا عملية الربط.")
    try:
        before_user = client.get_verified_user(token)
    except Exception:
        raise ValueError("تعذّر التحقق من جلسة Supabase الأصلية قبل إكمال الربط.") from None
    if _normalise_user_id(before_user.get("id")) != tx["user_id"]:
        raise ValueError("تغيّرت هوية المستخدم أثناء OAuth؛ لم نعتمد نتيجة الربط.")

    try:
        response = client._request(
            "POST",
            "token?grant_type=pkce",
            payload={
                "auth_code": code,
                "code_verifier": tx["code_verifier"],
            },
        )
        if not isinstance(response, dict):
            raise ValueError("missing_token_response")
        new_access = str(response.get("access_token") or "").strip()
        new_refresh = str(response.get("refresh_token") or "").strip()
        if not new_access or not new_refresh:
            raise ValueError("missing_session_tokens")
        session = client._session_from_tokens(response, new_access, new_refresh)
        if _normalise_user_id(session.user_id) != tx["user_id"]:
            raise ValueError("auth_subject_changed")
        linked_user = client.get_verified_user(new_access)
    except Exception:
        raise ValueError(
            "تعذّر إكمال ربط GitHub أو لم تتطابق الجلسة الناتجة مع حساب Supabase الأصلي."
        ) from None

    linked_user_id = _normalise_user_id(linked_user.get("id"))
    if linked_user_id != tx["user_id"]:
        raise ValueError("تغيّرت هوية حساب Supabase بعد OAuth؛ لم نعتمد الجلسة الجديدة.")

    github_entries = _github_identity_entries(linked_user)
    linked_ids = [_github_provider_id(item) for item in github_entries]
    if linked_ids.count(str(expected_provider_id)) != 1 or len(linked_ids) != 1:
        # At start, this account had no GitHub identity. If OAuth has just
        # linked exactly one different GitHub account, remove only that newly
        # created identity by its Auth identity UUID and verify the rollback.
        # Never remove identities when the result is ambiguous or multiple.
        if len(github_entries) == 1 and linked_ids[0] != str(expected_provider_id):
            identity_uuid = str(
                github_entries[0].get("identity_id") or ""
            ).strip()
            try:
                identity_uuid = str(uuid.UUID(identity_uuid))
                client._request(
                    "DELETE",
                    f"user/identities/{identity_uuid}",
                    access_token=new_access,
                )
                after_cleanup = client.get_verified_user(new_access)
                if (
                    _normalise_user_id(after_cleanup.get("id")) == tx["user_id"]
                    and not _github_identity_entries(after_cleanup)
                ):
                    raise ValueError(
                        "رفضنا حساب GitHub غير المالك وأزلنا الهوية الجديدة تلقائيًا. "
                        "ابدأ الربط من جديد، ولا توافق إلا بعد ظهور حساب Mamoussa1966."
                    )
            except ValueError as exc:
                if "أزلنا الهوية الجديدة" in str(exc):
                    raise
                raise ValueError(
                    "رُصد حساب GitHub غير متوقع وتعذّر التحقق من إزالة هويته. "
                    "أوقفنا صلاحية Worker Admin؛ يلزم فحص يدوي قبل أي متابعة."
                ) from None
            except Exception:
                raise ValueError(
                    "رُصد حساب GitHub غير متوقع وتعذّر إزالته بصورة مؤكدة. "
                    "أوقفنا صلاحية Worker Admin؛ يلزم فحص يدوي قبل أي متابعة."
                ) from None
        raise ValueError(
            "لم تتطابق هوية GitHub المرتبطة مع حساب المالك المتوقع. "
            "لم نمنح صلاحية Worker Admin."
        )

    proof = {
        "provider": GITHUB_PROVIDER,
        "provider_id": str(expected_provider_id),
        "user_id": tx["user_id"],
        "transaction_id": tx["transaction_id"],
    }
    return session, proof
