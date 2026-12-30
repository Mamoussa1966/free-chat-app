"""Supabase Auth REST client for Streamlit sessions.

Only the publishable/legacy anon project key and the current user's access JWT
are used. Never put a service-role or sb_secret key in this module.
"""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import re
import time
from typing import Any
from urllib.parse import quote, urlsplit
import uuid

import requests


class _SharedAuthHTTPAdapter(requests.adapters.HTTPAdapter):
    """Process-wide connection pool; per-client Sessions keep identity state isolated."""

    def close(self) -> None:
        # This adapter is shared by independent requests.Session objects.
        # Closing one client's Session must not clear transport pools used by others.
        return None


# Reuse only HTTPS transport connections across Auth clients. Cookies, default
# headers, bearer tokens and per-request state remain on each distinct Session.
# Retries stay disabled because refresh-token POSTs are not safe to replay.
_AUTH_HTTPS_ADAPTER = _SharedAuthHTTPAdapter(
    pool_connections=4,
    pool_maxsize=16,
    max_retries=0,
    pool_block=False,
)


# Non-secret project-scoped User-Agent labels let Supabase Auth logs distinguish
# G2 authentication events without exposing account identifiers or credentials.
_G2_AUTH_LOG_USER_AGENTS = {
    "https://pidcepvwsezdrlhxqksg.supabase.co": "ai-council-g2-test-auth/1",
    "https://wzhsilufajemyqtednie.supabase.co": "ai-council-g2-production-auth/1",
}



def _check_pwned_passwords_range(password: str) -> bool:
    """Check HIBP with k-anonymity and validate the complete padded response.

    Only the first five SHA-1 characters leave this process. The HIBP
    Add-Padding contract returns 800-1000 unique 35-hex-character suffixes.
    Any incomplete, malformed, or unexpected response fails closed.
    """
    digest = hashlib.sha1(
        str(password).encode("utf-8"), usedforsecurity=False
    ).hexdigest().upper()
    prefix, suffix = digest[:5], digest[5:]

    try:
        response = requests.get(
            f"https://api.pwnedpasswords.com/range/{prefix}",
            headers={
                "User-Agent": "AI-Council-Password-Screen/1.0",
                "Add-Padding": "true",
            },
            timeout=5.0,
        )
    except requests.RequestException:
        raise SupabaseAuthError(
            "تعذر الاتصال بخدمة التحقق من كلمات المرور المسربة؛ "
            "لم يتم إنشاء الحساب أو تغيير كلمة المرور. أعد المحاولة لاحقًا."
        ) from None

    try:
        status_code = int(getattr(response, "status_code", 0) or 0)
    except (TypeError, ValueError):
        status_code = 0
    if status_code != 200:
        raise SupabaseAuthError(
            "تعذّر إكمال فحص أمان كلمة المرور؛ لم يتم حفظ التغيير. أعد المحاولة لاحقًا."
        )

    body = getattr(response, "text", None)
    if not isinstance(body, str) or not body or len(body) > 64_000:
        raise SupabaseAuthError(
            "استجابة خدمة فحص كلمات المرور غير مكتملة أو غير صالحة؛ لم يتم حفظ التغيير."
        )

    lines = body.splitlines()
    if not 800 <= len(lines) <= 1000:
        raise SupabaseAuthError(
            "استجابة خدمة فحص كلمات المرور لا تطابق تنسيق الحشو المتوقع؛ لم يتم حفظ التغيير."
        )

    seen_suffixes: set[str] = set()
    compromised = False
    for line in lines:
        candidate, separator, raw_count = line.partition(":")
        if (
            not separator
            or re.fullmatch(r"[0-9A-Fa-f]{35}", candidate) is None
            or re.fullmatch(r"[0-9]{1,12}", raw_count) is None
        ):
            raise SupabaseAuthError(
                "استجابة خدمة فحص كلمات المرور تحتوي على سجل غير صالح؛ لم يتم حفظ التغيير."
            )

        normalized_suffix = candidate.upper()
        if normalized_suffix in seen_suffixes:
            raise SupabaseAuthError(
                "استجابة خدمة فحص كلمات المرور تحتوي على سجلات مكررة؛ لم يتم حفظ التغيير."
            )
        seen_suffixes.add(normalized_suffix)

        # Padded records always have a zero count and are not compromised hits.
        count = int(raw_count)
        if normalized_suffix == suffix and count > 0:
            compromised = True

    return compromised


class SupabaseAuthError(RuntimeError):
    """Expected, user-safe authentication failure (never contains response bodies)."""


class SupabaseAuthTransientError(SupabaseAuthError):
    """A temporary Auth transport/service failure; the saved session is not rejected."""

    def __init__(
        self,
        message: str,
        *,
        operation: str = "",
        pending_session_state: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(str(message or "تعذر التحقق من جلسة الدخول مؤقتًا."))
        self.operation = str(operation or "")[:96]
        # This remains server-side only. Exception args/repr never contain tokens.
        self.pending_session_state = (
            dict(pending_session_state) if isinstance(pending_session_state, dict) else None
        )


@dataclass(frozen=True)
class SupabaseAuthSession:
    access_token: str
    refresh_token: str
    expires_at: int
    user_id: str
    email: str
    issuer: str
    verified_at: int

    def to_state(self) -> dict[str, Any]:
        # Tokens are runtime session material; callers must keep this only in
        # Streamlit's server-side session state, never in files, logs, or URLs.
        return {
            "access_token": self.access_token,
            "refresh_token": self.refresh_token,
            "expires_at": int(self.expires_at),
            "user_id": self.user_id,
            "email": self.email,
            "issuer": self.issuer,
            "verified_at": int(self.verified_at),
        }


def _validate_project_url(value: str) -> str:
    parsed = urlsplit(str(value or "").strip())
    if (
        parsed.scheme != "https"
        or not parsed.netloc
        or parsed.username
        or parsed.password
        or parsed.query
        or parsed.fragment
        or parsed.path not in ("", "/")
    ):
        raise ValueError("SUPABASE_URL must be an HTTPS project origin")
    return f"https://{parsed.netloc}".rstrip("/")


def _validate_publishable_key(value: str) -> str:
    key = str(value or "").strip()
    if key.startswith("sb_publishable_") and len(key) > len("sb_publishable_"):
        return key
    # Compatibility with existing Supabase projects using the legacy anon key.
    if key.count(".") == 2:
        try:
            import base64
            import json
            encoded = key.split(".")[1]
            claims = json.loads(
                base64.urlsafe_b64decode(encoded + "=" * (-len(encoded) % 4)).decode("utf-8")
            )
            if claims.get("role") == "anon":
                return key
            if claims.get("role") in {"service_role", "supabase_admin"}:
                raise ValueError("A service-role/admin key is forbidden")
        except ValueError:
            raise
        except Exception:
            pass
    if key.startswith("sb_secret_"):
        raise ValueError("A Supabase secret key is forbidden")
    raise ValueError("SUPABASE_PUBLISHABLE_KEY must be a publishable or legacy anon key")


class SupabaseAuthClient:
    """Small REST client that verifies identity with Auth's /user endpoint."""

    def __init__(
        self,
        *,
        supabase_url: str,
        publishable_key: str,
        timeout_seconds: float = 10.0,
        session: Any | None = None,
        password_breach_checker: Any | None = None,
    ) -> None:
        self.base_url = _validate_project_url(supabase_url)
        self.publishable_key = _validate_publishable_key(publishable_key)
        self.issuer = f"{self.base_url}/auth/v1"
        try:
            self.timeout = float(timeout_seconds)
        except (TypeError, ValueError):
            raise ValueError("timeout_seconds must be positive") from None
        if not 0 < self.timeout <= 30:
            raise ValueError("timeout_seconds must be between 0 and 30")
        if session is None:
            self._session = requests.Session()
            # Share only urllib3's per-origin connection pools. The Session
            # object, cookie jar, headers and request authentication stay local
            # to this Auth client and its Streamlit execution context.
            self._session.mount("https://", _AUTH_HTTPS_ADAPTER)
        else:
            self._session = session
        self._password_breach_checker = password_breach_checker or _check_pwned_passwords_range

    def _reject_compromised_password(self, password: str) -> None:
        try:
            compromised = bool(self._password_breach_checker(password))
        except SupabaseAuthError:
            raise
        except Exception:
            raise SupabaseAuthError(
                "تعذّر إكمال فحص أمان كلمة المرور؛ لم يتم حفظ التغيير. أعد المحاولة لاحقًا."
            ) from None
        if compromised:
            raise SupabaseAuthError(
                "كلمة المرور التي اخترتها ظهرت في تسريبات معروفة؛ "
                "اختر كلمة مرور جديدة وفريدة لم تستخدمها من قبل."
            )

    def _request(
        self,
        method: str,
        path: str,
        *,
        payload: dict[str, Any] | None = None,
        access_token: str = "",
    ) -> dict[str, Any]:
        headers = {
            "apikey": self.publishable_key,
            "Accept": "application/json",
            "Content-Type": "application/json",
        }
        # Keep the marker project-scoped; all unrelated Supabase projects retain
        # the default requests User-Agent and no caller-supplied identity is sent.
        auth_user_agent = _G2_AUTH_LOG_USER_AGENTS.get(self.base_url)
        if auth_user_agent:
            headers["User-Agent"] = auth_user_agent
        if access_token:
            headers["Authorization"] = f"Bearer {access_token}"
        operation = (
            f"{str(method or '').upper()} /{str(path or '').split('?', 1)[0].lstrip('/')}"
        )[:96]
        try:
            response = self._session.request(
                method,
                f"{self.base_url}/auth/v1/{path.lstrip('/')}",
                json=payload,
                headers=headers,
                timeout=self.timeout,
            )
        except requests.RequestException:
            # A timeout/network error is not proof that an Auth session was revoked.
            # In particular, a refresh POST may have reached GoTrue even if its
            # response was lost; preserve the parent refresh token for safe recovery.
            raise SupabaseAuthTransientError(
                "تعذر الاتصال بخدمة تسجيل الدخول مؤقتًا. لم يتم اعتبار الجلسة منتهية.",
                operation=operation
            ) from None
        except Exception:
            # Exceptions raised by the transport adapter are also non-authoritative:
            # keep the encrypted session and let the caller retry deliberately.
            raise SupabaseAuthTransientError(
                "تعذر إكمال طلب التحقق من تسجيل الدخول مؤقتًا.",
                operation=operation
            ) from None

        status = int(getattr(response, "status_code", 0) or 0)
        request_path = str(path or "").split("?", 1)[0].strip("/").lower()
        transient_status = (
            status <= 0
            or status in {408, 425, 429}
            or 500 <= status <= 599
            # GoTrue documents 403 as a feature/permission denial in some cases;
            # it is not sufficient evidence that a saved user session is revoked.
            or (
                status in {403, 404}
                and str(method or "").upper() == "GET"
                and request_path == "user"
            )
        )
        if not 200 <= status < 300:
            # Inspect only an allowlisted pattern to give actionable errors.
            # Never return or log raw response data, which can contain user values.
            provider_message = ""
            provider_error_code = ""
            weak_password_reasons: list[str] = []
            try:
                error_data = response.json()
                if isinstance(error_data, dict):
                    provider_message = " ".join(
                        str(error_data.get(field) or "")
                        for field in ("msg", "message", "error_description")
                        if isinstance(error_data.get(field), str)
                    ).lower()
                    containers = [error_data]
                    nested_error = error_data.get("error")
                    if isinstance(nested_error, dict):
                        containers.append(nested_error)
                    nested_data = error_data.get("data")
                    if isinstance(nested_data, dict):
                        containers.append(nested_data)
                        if isinstance(nested_data.get("error"), dict):
                            containers.append(nested_data["error"])

                    # GoTrue's current error shape may put the canonical code
                    # in error_code and detail reasons in weak_password.reasons.
                    weak_password_detail = error_data.get("weak_password")
                    if isinstance(weak_password_detail, dict):
                        raw_reasons = weak_password_detail.get("reasons")
                        if isinstance(raw_reasons, list):
                            weak_password_reasons = [
                                reason for reason in raw_reasons
                                if isinstance(reason, str)
                                and reason in {"length", "characters", "pwned"}
                            ]

                    allowed_password_codes = {
                        "weak_password",
                        "password_too_short",
                        "password_too_long",
                        "invalid_credentials",
                        "invalid_grant",
                    }
                    for container in containers:
                        for field in ("code", "error_code", "type", "error"):
                            candidate = container.get(field)
                            if isinstance(candidate, str) and candidate.strip().lower() in allowed_password_codes:
                                provider_error_code = candidate.strip().lower()
                                break
                        if provider_error_code:
                            break
            except Exception:
                pass

            password_error_messages = {
                "weak_password": (
                    "رفض Supabase كلمة المرور وفق سياسة قوة كلمة المرور في المشروع. "
                    "اختر كلمة مرور أطول وفريدة؛ فقد يفرض المشروع حدًا أعلى من 8 أحرف."
                ),
                "password_too_short": (
                    "كلمة المرور أقصر من الحد الأدنى الذي يفرضه مشروع Supabase. "
                    "زِد طولها ثم أعد المحاولة."
                ),
                "password_too_long": (
                    "كلمة المرور أطول من الحد الذي يقبله مشروع Supabase. "
                    "استخدم كلمة مرور أقصر."
                ),
            }

            if (
                "unable to validate email address" in provider_message
                and "invalid format" in provider_message
            ):
                message = (
                    "صيغة البريد الإلكتروني غير صالحة في Supabase؛ "
                    "استخدم عنوانًا حقيقيًا بصيغة name@example.com."
                )
            elif provider_error_code == "weak_password" and weak_password_reasons:
                reason_messages = {
                    "length": "كلمة المرور أقصر من الحد الأدنى الذي يفرضه المشروع.",
                    "characters": "كلمة المرور لا تحتوي على أنواع الأحرف التي تتطلبها سياسة المشروع.",
                    "pwned": "كلمة المرور موجودة ضمن كلمات مرور مسرّبة أو مخترقة؛ اختر كلمة مختلفة وفريدة.",
                }
                details = [reason_messages[item] for item in ("length", "characters", "pwned") if item in weak_password_reasons]
                minimum_match = re.search(
                    r"\bpassword\b.*?\b(?:at least|minimum(?: of)?)\s+([0-9]{1,3})\s+characters?\b",
                    provider_message,
                )
                if "length" in weak_password_reasons and minimum_match:
                    minimum = int(minimum_match.group(1))
                    if 8 <= minimum <= 1024:
                        details[0] = (
                            f"الحد الأدنى لطول كلمة المرور هو {minimum} أحرف وفق سياسة المشروع."
                        )
                message = "رفض Supabase كلمة المرور للأسباب التالية: " + " ".join(details)
            elif provider_error_code in {"invalid_credentials", "invalid_grant"}:
                message = (
                    "البريد الإلكتروني أو كلمة المرور غير صحيحين. "
                    "راجع البيانات أو استخدم خيار استعادة كلمة المرور."
                )
            elif provider_error_code in password_error_messages:
                message = password_error_messages[provider_error_code]
            elif status in (401, 403):
                message = (
                    "البريد الإلكتروني أو كلمة المرور غير صحيحين، أو انتهت الجلسة. "
                    "راجع البيانات أو استخدم خيار استعادة كلمة المرور."
                )
            elif status == 429:
                # Supabase Auth returns a structured minimum-wait message for
                # recovery throttling. Extract only the integer duration; never
                # echo the provider body, which may contain private values.
                wait_seconds = None
                response_headers = getattr(response, "headers", {}) or {}
                try:
                    retry_after = response_headers.get("Retry-After")
                    if retry_after is not None and re.fullmatch(r"\d{1,5}", str(retry_after).strip()):
                        candidate_wait = int(str(retry_after).strip())
                        if 1 <= candidate_wait <= 3600:
                            wait_seconds = candidate_wait
                except (AttributeError, TypeError, ValueError):
                    wait_seconds = None
                if wait_seconds is None:
                    wait_match = re.search(
                        r"only request this after +([0-9]{1,5}) +seconds?",
                        provider_message,
                    )
                    if wait_match:
                        candidate_wait = int(wait_match.group(1))
                        if 1 <= candidate_wait <= 3600:
                            wait_seconds = candidate_wait

                is_recovery_request = path.split("?", 1)[0].rstrip("/").lower() == "recover"
                if is_recovery_request:
                    message = "تم تقييد إرسال رابط استعادة كلمة المرور مؤقتًا."
                else:
                    message = "تم تجاوز الحد المؤقت لطلبات المصادقة."
                if wait_seconds is not None:
                    message += f" انتظر {wait_seconds} ثانية قبل المحاولة التالية."
                else:
                    message += " انتظر قليلًا قبل المحاولة التالية."
                if is_recovery_request:
                    message += " لا تضغط زر إرسال رابط الاستعادة مرة أخرى خلال هذه المدة."
            elif status in (400, 422):
                minimum_match = re.search(
                    r"\bpassword\b.*?\b(?:at least|minimum(?: of)?)\s+([0-9]{1,3})\s+characters?\b",
                    provider_message,
                )
                if minimum_match and 8 <= int(minimum_match.group(1)) <= 1024:
                    minimum = int(minimum_match.group(1))
                    message = (
                        f"كلمة المرور أقصر من الحد الأدنى الذي يفرضه مشروع "
                        f"Supabase ({minimum} أحرف). استخدم {minimum} أحرف "
                        "على الأقل ثم أعد المحاولة."
                    )
                elif "password" in provider_message and any(
                    marker in provider_message
                    for marker in ("weak", "too short", "not strong", "strength")
                ):
                    message = password_error_messages["weak_password"]
                else:
                    message = "تعذر قبول بيانات المصادقة. راجع البريد الإلكتروني والبيانات المدخلة."
            elif status == 409:
                message = "تعذر إنشاء الحساب بهذه البيانات."
            else:
                message = f"تعذر إكمال المصادقة (HTTP {status or 'unknown'})."
            if transient_status and provider_error_code not in {"invalid_credentials", "invalid_grant"}:
                raise SupabaseAuthTransientError(message, operation=operation)
            raise SupabaseAuthError(message)

        # Supabase Auth sign-out commonly returns HTTP 204 with no JSON body.
        if status == 204:
            return {}

        try:
            data = response.json()
        except Exception:
            raise SupabaseAuthTransientError(
                "أرجعت خدمة المصادقة استجابة غير مكتملة مؤقتًا. أعد المحاولة.",
                operation=operation
            ) from None
        if not isinstance(data, dict):
            raise SupabaseAuthTransientError(
                "أرجعت خدمة المصادقة استجابة غير مكتملة مؤقتًا. أعد المحاولة.",
                operation=operation
            )
        return data

    @staticmethod
    def _normalized_email(email: str) -> str:
        value = str(email or "").strip()
        if not value or len(value) > 254 or "\n" in value or "\r" in value:
            raise ValueError(
                "صيغة البريد غير صالحة؛ أدخل عنوانًا كاملًا بصيغة name@domain.com."
            )
        if value.count("@") != 1:
            raise ValueError(
                "صيغة البريد غير صالحة؛ يجب أن يحتوي العنوان على علامة @ واحدة فقط، "
                "ومن دون علامات اقتباس أو مسافات داخلية."
            )
        local, domain = value.rsplit("@", 1)
        local_pattern = r"^[A-Za-z0-9.!#$%&'*+/=?^_{|}~-]+$"
        domain_label_pattern = re.compile(
            r"^[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?$"
        )
        labels = domain.split(".")
        if (
            not local
            or len(local) > 64
            or local.startswith(".")
            or local.endswith(".")
            or ".." in local
            or re.fullmatch(local_pattern, local) is None
        ):
            raise ValueError(
                "الجزء الذي يسبق @ غير صالح؛ أزل علامات الاقتباس والمسافات "
                "واستخدم اسم صندوق بريد صحيحًا."
            )
        if (
            len(labels) < 2
            or any(
                not label
                or len(label) > 63
                or domain_label_pattern.fullmatch(label) is None
                for label in labels
            )
        ):
            raise ValueError(
                "النطاق بعد @ غير صالح؛ استخدم نطاق بريد كاملًا مثل نطاق مزود بريد حقيقي."
            )
        if domain.lower() in {"example.com", "example.net", "example.org"} or labels[-1].lower() in {
            "test", "example", "invalid", "localhost", "local", "internal"
        }:
            raise ValueError(
                "هذا نطاق تجريبي/محجوز لا يستقبل بريد تأكيد؛ استخدم عنوانًا حقيقيًا "
                "تستطيع فتح رسائله."
            )
        return value

    @staticmethod
    def _validate_password(password: str) -> str:
        value = str(password or "")
        if len(value) < 8 or len(value) > 1024:
            raise ValueError("كلمة المرور يجب أن تكون بين 8 و1024 حرفًا.")
        if "\x00" in value:
            raise ValueError("كلمة المرور غير صالحة.")
        return value

    @staticmethod
    def _validate_login_password(password: str) -> str:
        """Validate an existing credential without applying new-password policy."""
        value = str(password or "")
        if not value:
            raise ValueError("أدخل كلمة المرور.")
        if len(value) > 1024:
            raise ValueError("كلمة المرور أطول من الحد الذي تقبله خدمة المصادقة.")
        if "\x00" in value:
            raise ValueError("كلمة المرور غير صالحة.")
        return value

    @staticmethod
    def _captcha_security_metadata(captcha_token: str | None) -> dict[str, Any]:
        """Return Supabase GoTrue CAPTCHA metadata without persisting the token."""
        raw_token = str(captcha_token or "")
        if not raw_token:
            return {}
        if (
            raw_token != raw_token.strip()
            or len(raw_token) > 2048
            or any(ord(character) < 33 or ord(character) == 127 for character in raw_token)
        ):
            raise ValueError("رمز التحقق الأمني غير صالح؛ أعد إكمال اختبار CAPTCHA.")
        return {"gotrue_meta_security": {"captcha_token": raw_token}}

    def sign_up(
        self, email: str, password: str, *, captcha_token: str | None = None
    ) -> SupabaseAuthSession | None:
        """Register an email/password user.

        Returns a verified session when Supabase issues one immediately. When
        email confirmation is required, returns None and the UI must ask the
        user to confirm their email before signing in.
        """
        email = self._normalized_email(email)
        password = self._validate_password(password)
        self._reject_compromised_password(password)
        data = self._request(
            "POST",
            "signup",
            payload={
                "email": email,
                "password": password,
                **self._captcha_security_metadata(captcha_token),
            },
        )
        session_data = data.get("session") if isinstance(data.get("session"), dict) else data
        access = str(session_data.get("access_token") or "").strip()
        refresh = str(session_data.get("refresh_token") or "").strip()
        if not access or not refresh:
            return None
        return self._session_from_tokens(session_data, access, refresh)

    @staticmethod
    def _validated_recovery_redirect(redirect_to: str) -> str:
        value = str(redirect_to or "").strip()
        parsed = urlsplit(value)
        if (
            parsed.scheme != "https"
            or not parsed.netloc
            or parsed.username
            or parsed.password
            or parsed.fragment
        ):
            raise ValueError("رابط استعادة كلمة المرور يجب أن يكون HTTPS صالحًا.")
        return value

    def send_password_recovery(
        self,
        email: str,
        redirect_to: str,
        *,
        captcha_token: str | None = None,
    ) -> None:
        """Send a recovery email that returns to an HTTPS page able to set a new password."""
        normalized_email = self._normalized_email(email)
        redirect = self._validated_recovery_redirect(redirect_to)
        encoded_redirect = quote(redirect, safe="")
        self._request(
            "POST",
            f"recover?redirect_to={encoded_redirect}",
            payload={
                "email": normalized_email,
                **self._captcha_security_metadata(captcha_token),
            },
        )

    def update_password(self, access_token: str, password: str) -> dict[str, Any]:
        """Set a new password using the short-lived authenticated recovery session."""
        token = str(access_token or "").strip()
        if not token:
            raise SupabaseAuthError("انتهت جلسة استعادة كلمة المرور؛ اطلب رابطًا جديدًا.")
        validated_password = self._validate_password(password)
        self._reject_compromised_password(validated_password)
        updated = self._request(
            "PUT",
            "user",
            payload={"password": validated_password},
            access_token=token,
        )
        updated_id = str(updated.get("id") or "").strip()
        verified = self.get_verified_user(token)
        if updated_id and updated_id.lower() != verified["id"]:
            raise SupabaseAuthError("لم تتطابق هوية الحساب بعد تحديث كلمة المرور.")
        return verified

    def sign_in(
        self, email: str, password: str, *, captcha_token: str | None = None
    ) -> SupabaseAuthSession:
        email = self._normalized_email(email)
        # Existing accounts may have credentials created under an earlier
        # minimum-length policy. Do not apply sign-up/update rules to login.
        password = self._validate_login_password(password)
        data = self._request(
            "POST",
            "token?grant_type=password",
            payload={
                "email": email,
                "password": password,
                **self._captcha_security_metadata(captcha_token),
            },
        )
        access = str(data.get("access_token") or "").strip()
        refresh = str(data.get("refresh_token") or "").strip()
        if not access or not refresh:
            raise SupabaseAuthError("لم تُصدر خدمة المصادقة جلسة صالحة.")
        return self._session_from_tokens(data, access, refresh)

    def sign_out(self, access_token: str) -> None:
        """Revoke the current user's session with Supabase Auth (local scope)."""
        token = str(access_token or "").strip()
        if not token:
            return
        self._request("POST", "logout?scope=local", access_token=token)

    def refresh_session(
        self,
        refresh_token: str,
        *,
        expected_user_id: str = "",
        previous_email: str = "",
    ) -> SupabaseAuthSession:
        token = str(refresh_token or "").strip()
        if not token:
            raise SupabaseAuthError("انتهت الجلسة؛ سجّل الدخول من جديد.")
        data = self._request(
            "POST",
            "token?grant_type=refresh_token",
            payload={"refresh_token": token},
        )
        access = str(data.get("access_token") or "").strip()
        refresh = str(data.get("refresh_token") or "").strip()
        if not access or not refresh:
            raise SupabaseAuthTransientError(
                "تعذر تأكيد استجابة تجديد الجلسة. احتفظنا بالجلسة السابقة؛ أعد المحاولة.",
                operation="POST /token",
            )
        return self._session_from_tokens(
            data,
            access,
            refresh,
            expected_user_id=expected_user_id,
            previous_email=previous_email,
        )

    def get_verified_user(self, access_token: str) -> dict[str, Any]:
        token = str(access_token or "").strip()
        if not token:
            raise SupabaseAuthError("لا توجد جلسة صالحة. سجّل الدخول.")
        user = self._request("GET", "user", access_token=token)
        user_id = str(user.get("id") or "").strip()
        try:
            normalized_id = str(uuid.UUID(user_id))
        except (TypeError, ValueError, AttributeError):
            raise SupabaseAuthTransientError(
                "تعذر التحقق من هوية المستخدم من استجابة المصادقة. أعد المحاولة.",
                operation="GET /user"
            ) from None
        if normalized_id != user_id.lower():
            raise SupabaseAuthTransientError(
                "تعذر التحقق من هوية المستخدم من استجابة المصادقة. أعد المحاولة.",
                operation="GET /user"
            )
        # The ID is accepted only from the authenticated Auth /user response;
        # never derive authorization identity from an email or decoded JWT claim.
        return {**user, "id": normalized_id}

    def _session_from_tokens(
        self,
        response_data: dict[str, Any],
        access_token: str,
        refresh_token: str,
        *,
        expected_user_id: str = "",
        previous_email: str = "",
    ) -> SupabaseAuthSession:
        try:
            expires_at = int(
                response_data.get("expires_at")
                or (int(time.time()) + int(response_data.get("expires_in") or 3600))
            )
        except (TypeError, ValueError):
            expires_at = int(time.time()) + 3600
        try:
            user = self.get_verified_user(access_token)
        except SupabaseAuthTransientError as exc:
            # GoTrue may already have rotated the refresh token. Keep the new pair
            # encrypted and server-side for a later /user verification; do not treat
            # these unverified credentials as an authenticated app session.
            if expected_user_id:
                exc.pending_session_state = {
                    "access_token": str(access_token or ""),
                    "refresh_token": str(refresh_token or ""),
                    "expires_at": int(expires_at),
                    "user_id": str(expected_user_id),
                    "email": str(previous_email or ""),
                    "issuer": self.issuer,
                    "verified_at": 0,
                }
            raise
        user_id = str(user["id"])
        return SupabaseAuthSession(
            access_token=access_token,
            refresh_token=refresh_token,
            expires_at=expires_at,
            user_id=user_id,
            email=str(user.get("email") or ""),
            issuer=self.issuer,
            verified_at=int(time.time()),
        )

    def restore_or_refresh(self, session_state: dict[str, Any]) -> SupabaseAuthSession:
        """Revalidate a stored Streamlit session and rotate tokens near expiry."""
        access = str(session_state.get("access_token") or "").strip()
        refresh = str(session_state.get("refresh_token") or "").strip()
        try:
            expires_at = int(session_state.get("expires_at") or 0)
        except (TypeError, ValueError):
            expires_at = 0
        old_user_id = str(session_state.get("user_id") or "").strip()

        if not access or not refresh or not old_user_id:
            raise SupabaseAuthError("انتهت الجلسة؛ سجّل الدخول من جديد.")
        now = int(time.time())
        if expires_at <= now + 90:
            renewed = self.refresh_session(
                refresh,
                expected_user_id=old_user_id,
                previous_email=str(session_state.get("email") or ""),
            )
            if renewed.user_id != old_user_id:
                raise SupabaseAuthError("تغيّرت هوية الجلسة؛ سجّل الدخول من جديد.")
            return renewed

        try:
            verified_at = int(session_state.get("verified_at") or 0)
        except (TypeError, ValueError):
            verified_at = 0
        if now - verified_at >= 300:
            # Revalidate periodically, not on every Streamlit keystroke/rerun.
            # The signed access JWT is still verified by Auth/PostgREST on requests.
            user = self.get_verified_user(access)
            if user["id"] != old_user_id:
                raise SupabaseAuthError("لا تتطابق هوية الجلسة مع المستخدم المصادق عليه.")
            return SupabaseAuthSession(
                access_token=access,
                refresh_token=refresh,
                expires_at=expires_at,
                user_id=user["id"],
                email=str(user.get("email") or session_state.get("email") or ""),
                issuer=self.issuer,
                verified_at=now,
            )
        return SupabaseAuthSession(
            access_token=access,
            refresh_token=refresh,
            expires_at=expires_at,
            user_id=old_user_id,
            email=str(session_state.get("email") or ""),
            issuer=self.issuer,
            verified_at=verified_at,
        )
