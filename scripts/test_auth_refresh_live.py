#!/usr/bin/env python3
"""Live, test-project-only Supabase Auth refresh-token acceptance test.

Exercises the actual Streamlit session restore path for two pre-authorized
disposable Auth accounts. It creates/revokes only Auth sessions; it never
reads/writes conversation rows, changes passwords, or calls AI providers.
"""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile
import sys
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
from urllib.parse import urlsplit

import requests

from supabase_auth import SupabaseAuthClient, SupabaseAuthError


EXPECTED_TEST_HOST = "pidcepvwsezdrlhxqksg.supabase.co"
# Cloudflare's documented always-pass Turnstile test key. This public key is
# used only by the pinned isolated Supabase Test project; never by runtime code.
TEST_TURNSTILE_SITE_KEY = "1x00000000000000000000AA"
EXPECTED_TEST_PUBLISHABLE_KEY_SHA256 = (
    "4466db377d54ad52d16b78002fa97e0cadfff82cd3691b143ecd93ffb0377b32"
)
EXPECTED_EMAIL_FINGERPRINTS = {
    "A": "f6cfaac879514b2d2f5ace8c2fe076d14c08639d669d40eb2f8cf3af87273d31",
    "B": "6c53ece92c5e1dcbe3785e183b66ee39f96e61f9b10ff8b4ee497baa54ae3e68",
}


class StatusOnlyTransport:
    """HTTP transport that retains only the most recent status code."""

    def __init__(self) -> None:
        self._session = requests.Session()
        self.last_status: int | None = None

    def request(self, *args, **kwargs):
        self.last_status = None
        response = self._session.request(*args, **kwargs)
        self.last_status = int(getattr(response, "status_code", 0) or 0)
        return response


class AuthRefreshProbeError(RuntimeError):
    """Safe phase metadata for browser-side Turnstile probe failures."""

    def __init__(self, stage: str, cause_type: str) -> None:
        self.stage = stage
        self.cause_type = cause_type
        super().__init__("Turnstile acquisition failed during a recorded probe stage.")


def required(name: str, *, strip: bool = True) -> str:
    value = os.environ.get(name, "")
    if not value.strip():
        raise RuntimeError(f"missing required configuration: {name}")
    return value.strip() if strip else value


def check(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def ensure_playwright_browser() -> None:
    """Install the pinned browser test dependency only when the runner lacks it."""
    try:
        from playwright.sync_api import sync_playwright
    except ModuleNotFoundError:
        dependency_dir = Path(tempfile.mkdtemp(prefix="ai-council-auth-test-deps-"))
        subprocess.run(
            [
                sys.executable,
                "-m",
                "pip",
                "install",
                "--disable-pip-version-check",
                "--no-input",
                "--target",
                str(dependency_dir),
                "playwright==1.64.1",
            ],
            check=True,
            timeout=180,
        )
        sys.path.insert(0, str(dependency_dir))
        os.environ["PYTHONPATH"] = os.pathsep.join(
            item for item in (str(dependency_dir), os.environ.get("PYTHONPATH", "")) if item
        )
        try:
            from playwright.sync_api import sync_playwright
        except ModuleNotFoundError as exc:
            missing = exc.name or "unknown"
            print(
                "AUTH_REFRESH_PLAYWRIGHT_IMPORT=FAIL; missing_module=" + missing,
                file=sys.stderr,
            )
            raise RuntimeError("Pinned Playwright import is incomplete.") from None

    with sync_playwright() as playwright:
        browser_executable = Path(playwright.chromium.executable_path)
    if not browser_executable.is_file():
        subprocess.run(
            [
                sys.executable,
                "-m",
                "playwright",
                "install",
                "--with-deps",
                "chromium",
            ],
            check=True,
            timeout=360,
        )
        with sync_playwright() as playwright:
            browser_executable = Path(playwright.chromium.executable_path)
    if not browser_executable.is_file():
        raise RuntimeError("Pinned Playwright Chromium installation is unavailable.")


def obtain_turnstile_token(site_key: str) -> str:
    """Obtain a fresh, one-use token from the configured public Test widget.

    The token remains in process memory and is never printed or exported.
    The local page is bound to loopback; no production hostname or account is used.
    """
    from playwright.sync_api import sync_playwright

    encoded_site_key = json.dumps(site_key)
    page_html = f"""<!doctype html>
<html><head><meta charset=\"utf-8\">
<script>
window.__turnstileToken = \"\";
window.__turnstileError = \"\";
window.__turnstileScriptState = \"pending\";
window.__turnstileRenderState = \"waiting_api\";
function renderTurnstile() {{
  if (!window.turnstile || typeof window.turnstile.render !== \"function\") {{
    window.__turnstileRenderState = \"api_unavailable\";
    window.setTimeout(renderTurnstile, 100);
    return;
  }}
  try {{
    window.turnstile.render(\"#turnstile\", {{
      sitekey: {encoded_site_key},
      callback: (token) => {{ window.__turnstileToken = String(token || \"\"); }},
      \"error-callback\": (code) => {{
        const raw = String(code || \"unknown\");
        window.__turnstileError = /^\\d{3,8}$/.test(raw) ? raw : \"unknown\";
        return true;
      }}
    }});
    window.__turnstileRenderState = \"rendered\";
  }} catch (_error) {{
    window.__turnstileRenderState = \"render_error\";
  }}
}}
</script>
<script src=\"https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit\" async defer
  onload=\"window.__turnstileScriptState='loaded'; renderTurnstile()\"
  onerror=\"window.__turnstileScriptState='load_error'\"></script>
</head><body><div id=\"turnstile\"></div></body></html>"""

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            body = page_html.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *_args):
            return

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    worker = Thread(target=server.serve_forever, daemon=True)
    worker.start()
    browser = None
    stage = "playwright_initialization"
    try:
        with sync_playwright() as playwright:
            stage = "chromium_launch"
            browser = playwright.chromium.launch(headless=True)
            stage = "browser_page_create"
            page = browser.new_page()
            stage = "loopback_page_navigation"
            page.goto(
                f"http://127.0.0.1:{server.server_port}/",
                wait_until="domcontentloaded",
                timeout=30_000,
            )
            browser_events = {
                "console_error_count": 0,
                "page_error_types": [],
                "turnstile_responses": [],
                "turnstile_request_failures": [],
            }

            def safe_turnstile_location(raw_url: str) -> str:
                parsed = urlsplit(raw_url)
                if parsed.hostname != "challenges.cloudflare.com":
                    return ""
                return f"{parsed.hostname}{parsed.path[:120]}"

            def on_console(message):
                if message.type == "error":
                    browser_events["console_error_count"] += 1

            def on_page_error(error):
                if len(browser_events["page_error_types"]) < 8:
                    browser_events["page_error_types"].append(type(error).__name__)

            def on_response(response):
                location = safe_turnstile_location(response.url)
                if location and len(browser_events["turnstile_responses"]) < 12:
                    browser_events["turnstile_responses"].append(
                        {"resource": location, "status": int(response.status)}
                    )

            def on_request_failed(request):
                location = safe_turnstile_location(request.url)
                if location and len(browser_events["turnstile_request_failures"]) < 12:
                    failure = request.failure or "unknown"
                    browser_events["turnstile_request_failures"].append(
                        {
                            "resource": location,
                            "failure": str(failure).split(":")[0][:48],
                        }
                    )

            page.on("console", on_console)
            page.on("pageerror", on_page_error)
            page.on("response", on_response)
            page.on("requestfailed", on_request_failed)
            stage = "turnstile_token_wait"
            try:
                page.wait_for_function(
                    "() => typeof window.__turnstileToken === 'string' && window.__turnstileToken.length > 0",
                    timeout=45_000,
                )
            except Exception as wait_error:
                try:
                    browser_state = page.evaluate(
                        """() => {
                          const error = String(window.__turnstileError || "");
                          return {
                            script_state: String(window.__turnstileScriptState || "missing"),
                            render_state: String(window.__turnstileRenderState || "missing"),
                            turnstile_api_available: !!window.turnstile &&
                              typeof window.turnstile.render === "function",
                            error_code: /^\\d{3,8}$/.test(error) ? error : "none_or_unknown",
                            token_available: typeof window.__turnstileToken === "string" &&
                              window.__turnstileToken.length > 0,
                            iframe_hosts: [...document.querySelectorAll("iframe")].map(frame => {
                              try { return new URL(frame.src, location.href).hostname; }
                              catch (_error) { return "invalid-url"; }
                            }).filter(host => host === "challenges.cloudflare.com").slice(0, 5)
                          };
                        }"""
                    )
                except Exception:
                    browser_state = {"snapshot": "unavailable"}
                print(
                    "TURNSTILE_REFRESH_DIAGNOSTICS="
                    + json.dumps(
                        {"browser": browser_state, **browser_events},
                        ensure_ascii=False,
                        sort_keys=True,
                    )
                )
                raise AuthRefreshProbeError(stage, type(wait_error).__name__) from None
            stage = "turnstile_token_read"
            token = page.evaluate("window.__turnstileToken")
            if not isinstance(token, str) or not token:
                raise AuthRefreshProbeError(stage, "invalid_token_result")
            return token
    except AuthRefreshProbeError:
        raise
    except Exception as exc:
        raise AuthRefreshProbeError(stage, type(exc).__name__) from None
    finally:
        # A browser-close race must not overwrite a token already acquired (or
        # mask the primary probe failure). The runner is disposable; OS process
        # teardown is the final cleanup boundary if Chromium has already exited.
        cleanup_warnings = []
        if browser is not None:
            try:
                if browser.is_connected():
                    browser.close()
            except Exception as exc:
                cleanup_warnings.append("browser:" + type(exc).__name__)
        try:
            server.shutdown()
        except Exception as exc:
            cleanup_warnings.append("server_shutdown:" + type(exc).__name__)
        try:
            server.server_close()
        except Exception as exc:
            cleanup_warnings.append("server_close:" + type(exc).__name__)
        worker.join(timeout=5)
        if cleanup_warnings:
            print(
                "TURNSTILE_PROBE_CLEANUP=WARNING; types="
                + ",".join(cleanup_warnings),
                file=sys.stderr,
            )


def assert_test_project(project_url: str, publishable_key: str) -> None:
    parsed = urlsplit(project_url)
    check(
        parsed.scheme == "https"
        and parsed.netloc.lower() == EXPECTED_TEST_HOST
        and parsed.path in ("", "/")
        and not parsed.query
        and not parsed.fragment,
        "test project URL is not the pinned dedicated test project",
    )
    key_fingerprint = hashlib.sha256(publishable_key.encode("utf-8")).hexdigest()
    check(
        key_fingerprint == EXPECTED_TEST_PUBLISHABLE_KEY_SHA256,
        "publishable key does not match the pinned test project",
    )


def assert_identity(label: str, original, renewed, previous_refresh_token: str) -> None:
    check(renewed.user_id == original.user_id, f"account {label} identity changed during refresh")
    check(renewed.issuer == original.issuer, f"account {label} issuer changed during refresh")
    check(bool(renewed.access_token), f"account {label} renewed access token is missing")
    check(bool(renewed.refresh_token), f"account {label} renewed refresh token is missing")
    check(
        renewed.refresh_token != previous_refresh_token,
        f"account {label} refresh token did not rotate",
    )
    check(renewed.expires_at > int(time.time()), f"account {label} renewed access token is expired")


def main() -> int:
    project_url = required("SUPABASE_URL").rstrip("/")
    publishable_key = required("SUPABASE_PUBLISHABLE_KEY")
    site_key = TEST_TURNSTILE_SITE_KEY
    ensure_playwright_browser()
    print("AUTH_REFRESH_BROWSER_RUNTIME=PASS; pinned Playwright Chromium ready")
    accounts = {
        "A": (
            required("SUPABASE_TEST_USER_A_EMAIL"),
            required("SUPABASE_TEST_USER_A_PASSWORD", strip=False),
        ),
        "B": (
            required("SUPABASE_TEST_USER_B_EMAIL"),
            required("SUPABASE_TEST_USER_B_PASSWORD", strip=False),
        ),
    }

    for label, (email, _password) in accounts.items():
        fingerprint = hashlib.sha256(email.strip().casefold().encode("utf-8")).hexdigest()
        check(
            fingerprint == EXPECTED_EMAIL_FINGERPRINTS[label],
            f"account {label} email does not match its allowlisted disposable test identity",
        )
        print(f"AUTH_ACCOUNT_{label}_IDENTITY_PIN=PASS")

    assert_test_project(project_url, publishable_key)
    print("AUTH_REFRESH_TARGET=PASS; pinned dedicated test project only")

    transport = StatusOnlyTransport()
    auth = SupabaseAuthClient(
        supabase_url=project_url,
        publishable_key=publishable_key,
        session=transport,
    )
    active_sessions = {}
    user_ids = {}
    failures = []

    try:
        for label, (email, password) in accounts.items():
            stage = "turnstile_token_acquisition"
            try:
                captcha_token = obtain_turnstile_token(site_key)
                stage = "supabase_password_sign_in"
                initial = auth.sign_in(email, password, captcha_token=captcha_token)
                active_sessions[label] = initial
                user_ids[label] = initial.user_id
                print(f"AUTH_ACCOUNT_{label}_SIGN_IN=PASS")

                # Exercise the same code path used when Streamlit restores a
                # session whose access JWT has expired or is within 90 seconds
                # of expiry. This changes only this local in-memory snapshot.
                expired_state = initial.to_state()
                expired_state["expires_at"] = int(time.time()) - 1
                stage = "session_restore_refresh"
                restored = auth.restore_or_refresh(expired_state)
                active_sessions[label] = restored
                assert_identity(label, initial, restored, initial.refresh_token)
                print(f"AUTH_ACCOUNT_{label}_RESTORE_REFRESH=PASS")

                # Prove the newly rotated refresh token is itself usable,
                # without reusing the old token or triggering reuse detection.
                stage = "rotated_refresh_token_chain"
                chained = auth.refresh_session(restored.refresh_token)
                active_sessions[label] = chained
                assert_identity(label, initial, chained, restored.refresh_token)
                print(f"AUTH_ACCOUNT_{label}_REFRESH_CHAIN=PASS")

            except Exception as exc:
                failures.append(label)
                status = transport.last_status
                status_label = str(status) if status is not None else "unknown"
                failure_stage = exc.stage if isinstance(exc, AuthRefreshProbeError) else stage
                failure_type = exc.cause_type if isinstance(exc, AuthRefreshProbeError) else type(exc).__name__
                print(
                    f"AUTH_ACCOUNT_{label}_REFRESH=FAIL; "
                    f"failure_stage={failure_stage}; error_type={failure_type}; "
                    f"http_status={status_label}",
                    file=sys.stderr,
                )

        if len(user_ids) == 2:
            check(user_ids["A"] != user_ids["B"], "test accounts did not resolve to distinct Auth users")
            print("AUTH_REFRESH_TWO_ACCOUNT_IDENTITY_ISOLATION=PASS")

    finally:
        cleanup_failures = []
        for label, session in reversed(list(active_sessions.items())):
            try:
                auth.sign_out(session.access_token)
                print(f"AUTH_ACCOUNT_{label}_SESSION_CLEANUP=PASS")
            except Exception as exc:
                cleanup_failures.append(label)
                print(
                    f"AUTH_ACCOUNT_{label}_SESSION_CLEANUP=FAIL; "
                    f"error_type={type(exc).__name__}",
                    file=sys.stderr,
                )

    if failures or cleanup_failures:
        print("LIVE_AUTH_REFRESH_ACCEPTANCE=FAIL", file=sys.stderr)
        return 1

    if len(user_ids) != 2:
        print("LIVE_AUTH_REFRESH_ACCEPTANCE=FAIL; both accounts were not tested", file=sys.stderr)
        return 1

    print("LIVE_AUTH_REFRESH_ACCEPTANCE=PASS")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        # Never print passwords, email addresses, tokens, payloads or raw HTTP bodies.
        detail = (
            "; missing_module=" + (exc.name or "unknown")
            if isinstance(exc, ModuleNotFoundError)
            else ""
        )
        print(
            f"LIVE_AUTH_REFRESH_ACCEPTANCE=FAIL; error_type={type(exc).__name__}{detail}",
            file=sys.stderr,
        )
        raise SystemExit(1)
