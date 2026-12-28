"""Live Supabase Auth browser acceptance on the isolated test project only.

Uses two existing, email-confirmed test accounts. It never signs up users,
sends email, submits a Council prompt, calls an AI provider, or writes a
conversation. A temporary Fernet key is generated only for this local test
process so the encrypted browser-session bridge can be exercised end to end.
"""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import time
import tomllib
from urllib.error import URLError
from urllib.request import urlopen
from urllib.parse import urlsplit

import pytest

pytest.importorskip(
    "playwright", reason="Supabase Auth browser acceptance requires Playwright Chromium"
)

from cryptography.fernet import Fernet
from playwright.sync_api import sync_playwright


ROOT = Path(__file__).resolve().parents[2]
TEST_PROJECT_URL = "https://pidcepvwsezdrlhxqksg.supabase.co"
# Public, deterministic Cloudflare test key; confined to this isolated test harness.
TEST_TURNSTILE_SITE_KEY = "1x00000000000000000000AA"
TEST_PUBLISHABLE_KEY_SHA256 = "4466db377d54ad52d16b78002fa97e0cadfff82cd3691b143ecd93ffb0377b32"
TEST_EMAIL_SHA256 = {
    "A": "f6cfaac879514b2d2f5ace8c2fe076d14c08639d669d40eb2f8cf3af87273d31",
    "B": "6c53ece92c5e1dcbe3785e183b66ee39f96e61f9b10ff8b4ee497baa54ae3e68",
}
BROWSER_STORAGE_KEY = "ai_council_supabase_session_v1"
NEW_CHAT_NOTICE = (
    "محادثة جديدة مستقلة وجاهزة. المحادثات السابقة محفوظة في السجل "
    "ولم يتم نقل رسائلها إلى هذه الغرفة."
)


def _age_encrypted_browser_session_for_revalidation_probe(envelope: str) -> str:
    """Age only trusted verification metadata in this isolated test envelope."""
    secrets_path = ROOT / ".streamlit" / "secrets.toml"
    try:
        secrets = tomllib.loads(secrets_path.read_text(encoding="utf-8"))
        key = str(secrets.get("SUPABASE_SESSION_ENCRYPTION_KEY") or "").strip()
        cipher = Fernet(key.encode("ascii"))
        decoded = json.loads(cipher.decrypt(envelope.encode("ascii")).decode("utf-8"))
    except Exception:
        raise AssertionError(
            "Could not prepare the encrypted test envelope for stale-verification measurement."
        ) from None

    session = decoded.get("session") if isinstance(decoded, dict) else None
    if not isinstance(session, dict):
        raise AssertionError("The isolated encrypted browser envelope has no session object.")

    now = int(time.time())
    decoded["saved_at"] = now
    session["verified_at"] = now - 301
    serialized = json.dumps(
        decoded,
        ensure_ascii=False,
        separators=(",", ":"),
        sort_keys=True,
    ).encode("utf-8")
    return cipher.encrypt(serialized).decode("ascii")


def _required_env(name: str) -> str:
    value = os.environ.get(name, "").strip()
    if not value:
        raise RuntimeError("Required isolated-test environment configuration is missing.")
    return value


def _load_pinned_test_config() -> dict[str, str]:
    url = _required_env("SUPABASE_URL").rstrip("/")
    key = _required_env("SUPABASE_PUBLISHABLE_KEY")
    site_key = TEST_TURNSTILE_SITE_KEY
    emails = {
        "A": _required_env("SUPABASE_TEST_USER_A_EMAIL").strip().casefold(),
        "B": _required_env("SUPABASE_TEST_USER_B_EMAIL").strip().casefold(),
    }
    if url != TEST_PROJECT_URL:
        raise RuntimeError("Auth browser acceptance is blocked: test project URL mismatch.")
    if hashlib.sha256(key.encode()).hexdigest() != TEST_PUBLISHABLE_KEY_SHA256:
        raise RuntimeError("Auth browser acceptance is blocked: test publishable-key fingerprint mismatch.")
    for label, email in emails.items():
        if hashlib.sha256(email.encode()).hexdigest() != TEST_EMAIL_SHA256[label]:
            raise RuntimeError(f"Auth browser acceptance is blocked: test identity {label} fingerprint mismatch.")
    return {
        "SUPABASE_URL": url,
        "SUPABASE_PUBLISHABLE_KEY": key,
        "SUPABASE_AUTH_CAPTCHA_SITE_KEY": site_key,
        "SUPABASE_TEST_USER_A_EMAIL": emails["A"],
        "SUPABASE_TEST_USER_A_PASSWORD": _required_env("SUPABASE_TEST_USER_A_PASSWORD"),
        "SUPABASE_TEST_USER_B_EMAIL": emails["B"],
        "SUPABASE_TEST_USER_B_PASSWORD": _required_env("SUPABASE_TEST_USER_B_PASSWORD"),
    }


def _toml_string(value: str) -> str:
    # JSON string quoting is compatible with TOML basic strings.
    return json.dumps(value, ensure_ascii=True)


@pytest.fixture(scope="module")
def authenticated_council_app():
    config = _load_pinned_test_config()
    streamlit_dir = ROOT / ".streamlit"
    streamlit_dir.mkdir(exist_ok=True)
    secrets_path = streamlit_dir / "secrets.toml"
    if secrets_path.exists():
        raise RuntimeError("Refusing to overwrite an existing Streamlit secrets file.")
    encryption_key = Fernet.generate_key().decode("ascii")
    # The app needs only its project URL/key and encryption key. Keep the
    # disposable test-user credentials in the pytest parent process; never
    # copy them into Streamlit's temporary secrets file.
    secrets = {
        "SUPABASE_URL": config["SUPABASE_URL"],
        "SUPABASE_PUBLISHABLE_KEY": config["SUPABASE_PUBLISHABLE_KEY"],
        "SUPABASE_AUTH_ENABLED": "true",
        "SUPABASE_AUTH_CAPTCHA_SITE_KEY": config["SUPABASE_AUTH_CAPTCHA_SITE_KEY"],
        "SUPABASE_SESSION_ENCRYPTION_KEY": encryption_key,
    }
    process = None
    created_secrets = False
    try:
        # Exclusive creation prevents a check-then-write race from truncating
        # an existing local secrets file. Mark ownership before writing so a
        # partial write is also removed by the finally block.
        with secrets_path.open("x", encoding="utf-8") as secrets_file:
            created_secrets = True
            secrets_file.write(
                "\n".join(f"{name} = {_toml_string(value)}" for name, value in secrets.items()) + "\n"
            )

        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            port = sock.getsockname()[1]
        base_url = f"http://127.0.0.1:{port}"
        env = os.environ.copy()
        env["STREAMLIT_BROWSER_GATHER_USAGE_STATS"] = "false"
        for name in (
            "SUPABASE_AUTH_ENABLED",
            "SUPABASE_URL",
            "SUPABASE_PUBLISHABLE_KEY",
            "SUPABASE_AUTH_CAPTCHA_SITE_KEY",
            "SUPABASE_SESSION_ENCRYPTION_KEY",
            "SUPABASE_TEST_USER_A_EMAIL",
            "SUPABASE_TEST_USER_A_PASSWORD",
            "SUPABASE_TEST_USER_B_EMAIL",
            "SUPABASE_TEST_USER_B_PASSWORD",
        ):
            env.pop(name, None)

        process = subprocess.Popen(
            [
                sys.executable,
                "-m",
                "streamlit",
                "run",
                str(ROOT / "main.py"),
                "--server.headless=true",
                f"--server.port={port}",
                "--server.address=127.0.0.1",
                "--browser.gatherUsageStats=false",
            ],
            cwd=ROOT,
            env=env,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        deadline = time.monotonic() + 60
        while time.monotonic() < deadline:
            if process.poll() is not None:
                raise RuntimeError("The isolated Auth-enabled Council process exited during startup.")
            try:
                with urlopen(f"{base_url}/_stcore/health", timeout=1) as response:
                    if response.status == 200:
                        break
            except (URLError, TimeoutError, OSError):
                time.sleep(0.25)
        else:
            raise RuntimeError("The isolated Auth-enabled Council process did not become healthy.")
        yield base_url
    finally:
        try:
            if process is not None and process.poll() is None:
                process.terminate()
                try:
                    process.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait(timeout=5)
        finally:
            if created_secrets:
                try:
                    secrets_path.unlink()
                except FileNotFoundError:
                    pass


def test_auth_browser_fixture_removes_temporary_secrets_when_server_start_fails(tmp_path, monkeypatch):
    module = sys.modules[__name__]
    monkeypatch.setattr(module, "ROOT", tmp_path)
    monkeypatch.setattr(
        module,
        "_load_pinned_test_config",
        lambda: {
            "SUPABASE_URL": TEST_PROJECT_URL,
            "SUPABASE_PUBLISHABLE_KEY": "test-publishable-key",
            "SUPABASE_AUTH_CAPTCHA_SITE_KEY": "test-turnstile-sitekey",
            "SUPABASE_TEST_USER_A_EMAIL": "a@example.invalid",
            "SUPABASE_TEST_USER_A_PASSWORD": "test-password-a",
            "SUPABASE_TEST_USER_B_EMAIL": "b@example.invalid",
            "SUPABASE_TEST_USER_B_PASSWORD": "test-password-b",
        },
    )

    class FakeSocket:
        def __enter__(self):
            return self

        def __exit__(self, *_args):
            return False

        def bind(self, _address):
            pass

        def getsockname(self):
            return ("127.0.0.1", 54321)

    for name, value in {
        "SUPABASE_TEST_USER_A_EMAIL": "a@example.invalid",
        "SUPABASE_TEST_USER_A_PASSWORD": "test-password-a",
        "SUPABASE_TEST_USER_B_EMAIL": "b@example.invalid",
        "SUPABASE_TEST_USER_B_PASSWORD": "test-password-b",
    }.items():
        monkeypatch.setenv(name, value)

    captured = {}

    def fail_to_start(*_args, **kwargs):
        captured["child_env"] = kwargs["env"]
        captured["secrets_text"] = (
            tmp_path / ".streamlit" / "secrets.toml"
        ).read_text(encoding="utf-8")
        raise OSError("simulated Streamlit startup failure")

    monkeypatch.setattr(socket, "socket", FakeSocket)
    monkeypatch.setattr(subprocess, "Popen", fail_to_start)

    fixture_generator = authenticated_council_app.__wrapped__()
    with pytest.raises(OSError, match="simulated Streamlit startup failure"):
        next(fixture_generator)

    assert not (tmp_path / ".streamlit" / "secrets.toml").exists()
    assert not any(
        name in captured["child_env"]
        for name in (
            "SUPABASE_TEST_USER_A_EMAIL",
            "SUPABASE_TEST_USER_A_PASSWORD",
            "SUPABASE_TEST_USER_B_EMAIL",
            "SUPABASE_TEST_USER_B_PASSWORD",
            "SUPABASE_AUTH_CAPTCHA_SITE_KEY",
        )
    )
    assert 'SUPABASE_AUTH_CAPTCHA_SITE_KEY = "test-turnstile-sitekey"' in captured["secrets_text"]
    assert not any(
        marker in captured["secrets_text"]
        for marker in (
            "SUPABASE_TEST_USER_A_EMAIL",
            "SUPABASE_TEST_USER_A_PASSWORD",
            "SUPABASE_TEST_USER_B_EMAIL",
            "SUPABASE_TEST_USER_B_PASSWORD",
            "a@example.invalid",
            "b@example.invalid",
            "test-password-a",
            "test-password-b",
        )
    )



def _open_sidebar(page) -> None:
    sidebar = page.locator('[data-testid="stSidebar"]')
    sidebar.wait_for(state="attached", timeout=15_000)
    if sidebar.get_attribute("data-collapsed") == "false":
        return
    # Streamlit's collapsed mobile sidebar control is a fixed icon-only target.
    page.mouse.click(30, 30)
    page.wait_for_function(
        """() => {
          const el = document.querySelector('[data-testid="stSidebar"]');
          return !!el && el.getAttribute("data-collapsed") === "false";
        }""",
        timeout=15_000,
    )


def _wait_for_login_form(page) -> None:
    page.get_by_text("تسجيل الدخول إلى مجلس الذكاء الاصطناعي", exact=False).wait_for(
        state="visible", timeout=30_000
    )
    page.get_by_label("البريد الإلكتروني").first.wait_for(state="visible", timeout=15_000)



def _install_turnstile_browser_diagnostics(page):
    """Collect bounded browser metadata without capturing credentials or tokens."""
    events = {
        "console_error_frames": [],
        "page_error_types": [],
        "turnstile_responses": [],
        "turnstile_request_failures": [],
    }

    def safe_location(raw_url: str) -> str:
        parsed = urlsplit(raw_url)
        if parsed.hostname != "challenges.cloudflare.com":
            return ""
        return f"{parsed.hostname}{parsed.path[:120]}"

    def on_console(message):
        if message.type != "error" or len(events["console_error_frames"]) >= 8:
            return
        location = safe_location((message.location or {}).get("url", ""))
        if location:
            events["console_error_frames"].append(location)

    def on_page_error(error):
        if len(events["page_error_types"]) < 8:
            events["page_error_types"].append(type(error).__name__)

    def on_response(response):
        location = safe_location(response.url)
        if location and len(events["turnstile_responses"]) < 12:
            events["turnstile_responses"].append(
                {"resource": location, "status": int(response.status)}
            )

    def on_request_failed(request):
        location = safe_location(request.url)
        if location and len(events["turnstile_request_failures"]) < 12:
            failure = request.failure or "unknown"
            safe_failure = str(failure).split(":")[0][:48]
            events["turnstile_request_failures"].append(
                {"resource": location, "failure": safe_failure}
            )

    page.on("console", on_console)
    page.on("pageerror", on_page_error)
    page.on("response", on_response)
    page.on("requestfailed", on_request_failed)

    def snapshot():
        frames = []
        for frame in page.frames:
            try:
                state = frame.evaluate(
                    """() => ({
                      turnstileApiAvailable: !!window.turnstile &&
                        typeof window.turnstile.render === "function",
                      widgetStatus: [...document.querySelectorAll("[data-turnstile-status]")]
                        .map(el => (el.innerText || "").slice(0, 180)).slice(0, 3),
                      iframeHosts: [...document.querySelectorAll("iframe")].map(el => {
                        try { return new URL(el.src, location.href).hostname; }
                        catch (_error) { return "invalid-url"; }
                      }).filter(host => host === "challenges.cloudflare.com").slice(0, 5)
                    })"""
                )
                if (
                    state.get("widgetStatus")
                    or state.get("iframeHosts")
                    or state.get("turnstileApiAvailable")
                ):
                    parsed = urlsplit(frame.url)
                    frames.append(
                        {
                            "frame_host": parsed.hostname or "unknown",
                            **state,
                        }
                    )
            except Exception:
                continue
        return {
            **events,
            "turnstile_frames": frames[:8],
        }

    return snapshot


def _sign_in(page, email: str, password: str, browser_diagnostics=None) -> None:
    _wait_for_login_form(page)
    # Streamlit preserves the selected tab across reruns. Explicitly activate
    # the sign-in tab so a previous signup-tab selection cannot capture input.
    sign_in_tab = page.get_by_role("tab", name="تسجيل الدخول")
    if sign_in_tab.count():
        sign_in_tab.click()
        page.wait_for_function(
            """() => {
              const tab = [...document.querySelectorAll('[role="tab"]')]
                .find(el => (el.innerText || "").includes("تسجيل الدخول"));
              return !!tab && tab.getAttribute("aria-selected") === "true";
            }""",
            timeout=8_000,
        )

    # Scope every locator to the first Streamlit form (the sign-in form).
    # The page has other email fields in password recovery and signup panels.
    sign_in_form = page.get_by_test_id("stForm").first
    email_field = sign_in_form.get_by_label("البريد الإلكتروني")
    password_field = sign_in_form.get_by_label("كلمة المرور")
    email_field.fill(email)
    password_field.fill(password)

    # Assert the rendered values correspond to the intended disposable account,
    # without ever printing the email or password.
    submitted_email_matches = email_field.input_value().strip().casefold() == email.strip().casefold()
    submitted_password_matches = password_field.input_value() == password
    if not submitted_email_matches or not submitted_password_matches:
        raise AssertionError(
            "The active sign-in form did not retain the intended test-account credentials."
        )

    # Never submit credentials until Turnstile has produced a current valid token.
    try:
        page.get_by_text(
            "تم اجتياز التحقق الأمني. سيُستهلك الرمز بعد طلب المصادقة.", exact=True
        ).wait_for(state="visible", timeout=45_000)
    except Exception:
        if browser_diagnostics is not None:
            print(
                "TURNSTILE_UI_DIAGNOSTICS="
                + json.dumps(browser_diagnostics(), ensure_ascii=False, sort_keys=True)
            )
        raise
    sign_in_form.get_by_role("button", name="تسجيل الدخول").click()
    try:
        brand_artwork = page.locator(".st-key-council-brand img").first
        brand_artwork.wait_for(state="visible", timeout=35_000)
        page.wait_for_function(
            """() => {
              const image = document.querySelector(".st-key-council-brand img");
              return !!image && image.complete
                && image.naturalWidth >= 1400 && image.naturalHeight >= 900;
            }""",
            timeout=10_000,
        )
    except Exception:
        state = page.evaluate(
            """() => {
              const text = document.body.innerText || "";
              const sidebar = document.querySelector('[data-testid="stSidebar"]');
              const forms = [...document.querySelectorAll('[data-testid="stForm"]')];
              return {
                hasCouncilBrand: !!document.querySelector(".st-key-council-brand"),
                hasLoginHeading: text.includes("تسجيل الدخول إلى مجلس الذكاء الاصطناعي"),
                hasLoginButton: [...document.querySelectorAll("button")].some(b => (b.innerText || "").includes("تسجيل الدخول")),
                hasLogoutButton: [...document.querySelectorAll("button")].some(b => (b.innerText || "").includes("تسجيل الخروج من التخزين السحابي")),
                hasInvalidCredentialsMessage: text.includes("غير صحيحين"),
                hasRateLimitMessage: text.includes("الحد المؤقت") || text.includes("تقييد"),
                hasGenericAuthError: text.includes("تعذر قبول بيانات المصادقة") || text.includes("تعذر إكمال المصادقة"),
                hasStreamlitException: !!document.querySelector('[data-testid="stException"]'),
                sidebarExpanded: !!sidebar && sidebar.getAttribute("data-collapsed") === "false",
                streamlitFormCount: forms.length,
                signinInputVisible: [...document.querySelectorAll('input')].some(el => el.offsetParent !== null && (el.getAttribute("aria-label") || "").includes("البريد")),
                visibleLoginButtonCount: [...document.querySelectorAll("button")].filter(b => b.offsetParent !== null && (b.innerText || "").includes("تسجيل الدخول")).length
              };
            }"""
        )
        raise AssertionError(f"Sign-in did not reach the Council screen: {state}") from None

    _open_sidebar(page)
    sidebar = page.locator('[data-testid="stSidebar"]')
    page.wait_for_function(
        """(email) => {
          const el = document.querySelector('[data-testid="stSidebar"]');
          return !!el && el.innerText.includes(email);
        }""",
        arg=email,
        timeout=20_000,
    )
    if email not in sidebar.inner_text():
        raise AssertionError("The authenticated account identity was not displayed.")


def _wait_for_streamlit_idle(page, *, quiet_ms: int = 450, timeout_ms: int = 10_000) -> None:
    """Wait for a quiet DOM interval so a component ack rerun cannot swallow the next click."""
    page.evaluate(
        """async ({quietMs, timeoutMs}) => {
          const root = document.querySelector('[data-testid="stAppViewContainer"]');
          if (!root) throw new Error('Streamlit app container is unavailable');
          await new Promise((resolve, reject) => {
            let settled = false;
            let quietTimer = null;
            const finish = () => {
              if (settled) return;
              settled = true;
              observer.disconnect();
              clearTimeout(quietTimer);
              clearTimeout(deadline);
              resolve();
            };
            const scheduleQuiet = () => {
              clearTimeout(quietTimer);
              quietTimer = setTimeout(finish, quietMs);
            };
            const observer = new MutationObserver(scheduleQuiet);
            observer.observe(root, {
              childList: true, subtree: true, attributes: true, characterData: true
            });
            const deadline = setTimeout(() => {
              if (settled) return;
              settled = true;
              observer.disconnect();
              clearTimeout(quietTimer);
              reject(new Error('Streamlit DOM did not become quiet'));
            }, timeoutMs);
            scheduleQuiet();
          });
        }""",
        {"quietMs": quiet_ms, "timeoutMs": timeout_ms},
    )


def _sign_out(page) -> None:
    _open_sidebar(page)
    sidebar = page.locator('[data-testid="stSidebar"]')
    button = sidebar.get_by_role(
        "button", name="تسجيل الخروج من التخزين السحابي", exact=True
    )
    button.wait_for(state="visible", timeout=10_000)
    button.scroll_into_view_if_needed()
    _wait_for_streamlit_idle(page)
    page.wait_for_timeout(750)
    if button.is_disabled():
        raise AssertionError("The authenticated sidebar logout control is unexpectedly disabled.")
    # Trigger the rendered sidebar control itself; avoid a broad page-level
    # locator that could resolve against an overlay or stale duplicate node.
    button.evaluate("(element) => element.click()")

    # Test the browser-side encrypted session clear independently from the
    # Streamlit rerun back to the login screen. This distinguishes a component
    # bridge failure from a server-side authentication state transition.
    try:
        page.wait_for_function(
            """(key) => localStorage.getItem(key) === null""",
            arg=BROWSER_STORAGE_KEY,
            timeout=20_000,
        )
    except Exception:
        state = page.evaluate(
            """(key) => ({
              browserSessionCleared: localStorage.getItem(key) === null,
              hasLoginHeading: (document.body.innerText || "").includes("تسجيل الدخول إلى مجلس الذكاء الاصطناعي"),
              hasLoginButton: [...document.querySelectorAll("button")].some(b => (b.innerText || "").includes("تسجيل الدخول")),
              hasLogoutButton: [...document.querySelectorAll("button")].some(b => (b.innerText || "").includes("تسجيل الخروج من التخزين السحابي")),
              hasAuthCaption: (document.body.innerText || "").includes("🔐 الحساب:"),
              hasStreamlitException: !!document.querySelector('[data-testid="stException"]')
            })""",
            BROWSER_STORAGE_KEY,
        )
        raise AssertionError(f"Logout did not clear the encrypted browser session: {state}") from None

    try:
        _wait_for_login_form(page)
    except Exception:
        state = page.evaluate(
            """(key) => ({
              browserSessionCleared: localStorage.getItem(key) === null,
              hasLoginHeading: (document.body.innerText || "").includes("تسجيل الدخول إلى مجلس الذكاء الاصطناعي"),
              hasLoginButton: [...document.querySelectorAll("button")].some(b => (b.innerText || "").includes("تسجيل الدخول")),
              hasLogoutButton: [...document.querySelectorAll("button")].some(b => (b.innerText || "").includes("تسجيل الخروج من التخزين السحابي")),
              hasAuthCaption: (document.body.innerText || "").includes("🔐 الحساب:"),
              hasStreamlitException: !!document.querySelector('[data-testid="stException"]')
            })""",
            BROWSER_STORAGE_KEY,
        )
        raise AssertionError(f"Logout cleared browser storage but the app did not return to login: {state}") from None

    # Streamlit keeps the mobile sidebar expanded across reruns. Collapse it
    # after logout so it cannot cover the login form while the next account signs in.
    sidebar = page.locator('[data-testid="stSidebar"]')
    if sidebar.get_attribute("data-collapsed") == "false":
        sidebar.hover()
        collapse_button = page.get_by_test_id("stSidebarCollapseButton").get_by_role(
            "button", name="Collapse sidebar"
        )
        collapse_button.click()
        page.wait_for_function(
            """() => {
              const el = document.querySelector('[data-testid="stSidebar"]');
              return !!el && el.getAttribute("data-collapsed") === "true";
            }""",
            timeout=10_000,
        )


def test_real_auth_ui_encrypted_restore_logout_and_account_switch(authenticated_council_app):
    config = _load_pinned_test_config()
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        context = browser.new_context(
            viewport={"width": 390, "height": 844},
            device_scale_factor=1,
            is_mobile=True,
            has_touch=True,
        )
        page = context.new_page()
        page.add_init_script(
            """
            document.addEventListener("DOMContentLoaded", () => {
              const hosted = document.createElement("a");
              hosted.id = "ai-council-test-hosted-badge";
              hosted.href = "https://streamlit.io/";
              hosted.textContent = "Hosted with Streamlit";
              document.body.appendChild(hosted);

              const docs = document.createElement("a");
              docs.id = "ai-council-test-streamlit-docs-link";
              docs.href = "https://docs.streamlit.io/";
              docs.textContent = "Streamlit documentation";
              document.body.appendChild(docs);

              for (const [id, testId] of [
                ["ai-council-test-account-actions", "stToolbarActions"],
                ["ai-council-test-hosted-control", "stAppDeployButton"],
                ["ai-council-test-manage-app", "stStatusWidget"]
              ]) {
                const control = document.createElement("div");
                control.id = id;
                control.setAttribute("data-testid", testId);
                control.textContent = "Streamlit developer control";
                document.body.appendChild(control);
              }
            }, { once: true });
            """
        )
        browser_diagnostics = _install_turnstile_browser_diagnostics(page)
        try:
            page.goto(authenticated_council_app, wait_until="domcontentloaded", timeout=30_000)
            _wait_for_login_form(page)
            page.wait_for_function(
                """() => {
                  const badge = document.querySelector("#ai-council-test-hosted-badge");
                  return !!badge && getComputedStyle(badge).display === "none";
                }""",
                timeout=15_000,
            )
            assert page.locator("#ai-council-test-streamlit-docs-link").is_visible(), (
                "The Hosted badge filter must not hide Streamlit documentation links."
            )
            page.wait_for_function(
                """() => [
                  "ai-council-test-account-actions",
                  "ai-council-test-hosted-control",
                  "ai-council-test-manage-app"
                ].every(id => {
                  const control = document.getElementById(id);
                  return !!control && getComputedStyle(control).display === "none";
                })""",
                timeout=10_000,
            )
            _sign_in(
                page,
                config["SUPABASE_TEST_USER_A_EMAIL"],
                config["SUPABASE_TEST_USER_A_PASSWORD"],
                browser_diagnostics=browser_diagnostics,
            )

            # The browser receives only an opaque Fernet envelope, never raw tokens.
            page.wait_for_function(
                """(key) => {
                  const value = localStorage.getItem(key);
                  return typeof value === "string" && value.startsWith("gAAAA");
                }""",
                arg=BROWSER_STORAGE_KEY,
                timeout=20_000,
            )
            envelope = page.evaluate("(key) => localStorage.getItem(key)", BROWSER_STORAGE_KEY)
            if any(secret in envelope for secret in (
                "access_token",
                "refresh_token",
                config["SUPABASE_TEST_USER_A_EMAIL"],
                config["SUPABASE_TEST_USER_B_EMAIL"],
            )):
                raise AssertionError("The browser session envelope contains readable identity or token fields.")

            # Recreate the reported slow path without weakening Auth: the Fernet
            # envelope remains valid and unchanged except that its signed,
            # encrypted verified_at metadata is older than the 5-minute window.
            # The probe uses only the disposable Supabase test identity/project.
            aged_envelope = _age_encrypted_browser_session_for_revalidation_probe(envelope)
            page.evaluate(
                "(args) => localStorage.setItem(args.key, args.value)",
                {"key": BROWSER_STORAGE_KEY, "value": aged_envelope},
            )

            # Measure three independent full-document navigations. The app's
            # existing browser telemetry reports FCP and actual composer
            # visibility from navigation start; Playwright independently
            # measures navigation-to-visible-composer wall time.
            # Close the login page so each sample is a brand-new browser page
            # and Streamlit session, while the context's same-origin localStorage
            # continues to hold only the encrypted Fernet envelope.
            page.close()
            startup_openings = []
            navigation_origins = set()
            for opening in range(1, 4):
                page = context.new_page()
                navigation_started = time.monotonic()
                page.goto(authenticated_council_app, wait_until="domcontentloaded", timeout=30_000)
                composer_panel = page.locator(".st-key-council-composer-panel")
                composer_panel.wait_for(state="visible", timeout=45_000)
                page.wait_for_function(
                    """() => {
                      const panel = document.querySelector(".st-key-council-composer-panel");
                      const textareaWidget = panel?.querySelector("[data-testid='stTextArea']");
                      const nativeTextarea = textareaWidget?.querySelector("textarea");
                      const actionRow = document.querySelector(".st-key-council-composer-actions");
                      const sendButton = actionRow?.querySelector("[data-testid='stFormSubmitButton'] button");
                      const visible = (element) => !!element && element.getClientRects().length > 0;
                      const telemetry = window.__aiCouncilStartupTelemetry;
                      return visible(panel) && visible(textareaWidget) && visible(nativeTextarea)
                        && !nativeTextarea.disabled && visible(actionRow) && visible(sendButton)
                        && telemetry?.schema === "ai-council-browser-startup-telemetry/v5"
                        && telemetry.composer_visible_status !== "PENDING";
                    }""",
                    timeout=20_000,
                )
                navigation_to_composer_ms = round(
                    (time.monotonic() - navigation_started) * 1000,
                    1,
                )
                telemetry = page.evaluate("() => window.__aiCouncilStartupTelemetry")
                if not isinstance(telemetry, dict):
                    raise AssertionError("The browser startup telemetry object was not available.")
                if telemetry.get("composer_visible_status") not in {
                    "PRESENT_AT_OBSERVER_START",
                    "OBSERVED_AFTER_OBSERVER",
                }:
                    raise AssertionError("The browser observer did not capture the visible composer milestone.")
                for milestone in (
                    "history_panel_status",
                    "participant_panel_status",
                    "advanced_panel_status",
                    "composer_panel_status",
                    "composer_textarea_status",
                    "composer_native_textarea_status",
                    "composer_send_button_status",
                ):
                    allowed_statuses = {"PRESENT_AT_OBSERVER_START", "OBSERVED_AFTER_OBSERVER"}
                    if milestone == "history_panel_status":
                        allowed_statuses.add("NOT_RENDERED")
                    if telemetry.get(milestone) not in allowed_statuses:
                        raise AssertionError(f"The browser observer did not capture {milestone}.")
                for inserted_key, visible_key in (
                    ("composer_panel_dom_inserted_after_navigation_ms", "composer_panel_observed_after_navigation_ms"),
                    ("composer_textarea_widget_dom_inserted_after_navigation_ms", "composer_textarea_observed_after_navigation_ms"),
                    ("composer_native_textarea_dom_inserted_after_navigation_ms", "composer_native_textarea_observed_after_navigation_ms"),
                    ("composer_send_button_dom_inserted_after_navigation_ms", "composer_send_button_observed_after_navigation_ms"),
                ):
                    inserted_at = telemetry.get(inserted_key)
                    visible_at = telemetry.get(visible_key)
                    if not isinstance(inserted_at, (int, float)) or not isinstance(visible_at, (int, float)):
                        raise AssertionError(f"Missing DOM-insertion or visibility timestamp: {inserted_key}.")
                    if inserted_at > visible_at:
                        raise AssertionError(f"DOM insertion was recorded after visibility: {inserted_key}.")
                if telemetry.get("long_task_observer_status") not in {"OBSERVING", "COMPLETE", "UNSUPPORTED"}:
                    raise AssertionError("Browser long-task observer did not report an allowlisted state.")
                navigation_origin = telemetry.get("navigation_time_origin_epoch_ms")
                if not isinstance(navigation_origin, (int, float)) or navigation_origin in navigation_origins:
                    raise AssertionError("The three startup samples did not come from independent document navigations.")
                navigation_origins.add(navigation_origin)

                _open_sidebar(page)
                page.wait_for_function(
                    """(email) => {
                      const el = document.querySelector('[data-testid="stSidebar"]');
                      return !!el && el.innerText.includes(email);
                    }""",
                    arg=config["SUPABASE_TEST_USER_A_EMAIL"],
                    timeout=45_000,
                )
                if config["SUPABASE_TEST_USER_A_EMAIL"] not in page.locator('[data-testid="stSidebar"]').inner_text():
                    raise AssertionError("Encrypted session restoration did not preserve account A.")

                current_envelope = page.evaluate(
                    "(key) => localStorage.getItem(key)",
                    BROWSER_STORAGE_KEY,
                )
                startup_openings.append({
                    "opening": opening,
                    "navigation_to_composer_ms": navigation_to_composer_ms,
                    "first_contentful_paint_ms": telemetry.get("first_contentful_paint_ms"),
                    "app_shell_marker_observed_after_navigation_ms": telemetry.get("app_shell_marker_observed_after_navigation_ms"),
                    "room_title_observed_after_navigation_ms": telemetry.get("room_title_observed_after_navigation_ms"),
                    "history_panel_status": telemetry.get("history_panel_status"),
                    "history_panel_resolved_after_navigation_ms": telemetry.get("history_panel_resolved_after_navigation_ms"),
                    "participant_panel_status": telemetry.get("participant_panel_status"),
                    "participant_panel_observed_after_navigation_ms": telemetry.get("participant_panel_observed_after_navigation_ms"),
                    "advanced_panel_status": telemetry.get("advanced_panel_status"),
                    "advanced_panel_observed_after_navigation_ms": telemetry.get("advanced_panel_observed_after_navigation_ms"),
                    "composer_panel_status": telemetry.get("composer_panel_status"),
                    "composer_panel_observed_after_navigation_ms": telemetry.get("composer_panel_observed_after_navigation_ms"),
                    "composer_textarea_status": telemetry.get("composer_textarea_status"),
                    "composer_textarea_observed_after_navigation_ms": telemetry.get("composer_textarea_observed_after_navigation_ms"),
                    "composer_native_textarea_status": telemetry.get("composer_native_textarea_status"),
                    "composer_native_textarea_observed_after_navigation_ms": telemetry.get("composer_native_textarea_observed_after_navigation_ms"),
                    "composer_send_button_status": telemetry.get("composer_send_button_status"),
                    "composer_send_button_observed_after_navigation_ms": telemetry.get("composer_send_button_observed_after_navigation_ms"),
                    "composer_visible_after_navigation_ms": telemetry.get("composer_visible_after_navigation_ms"),
                    "composer_visibility_status": telemetry.get("composer_visible_status"),
                    "composer_panel_dom_inserted_after_navigation_ms": telemetry.get("composer_panel_dom_inserted_after_navigation_ms"),
                    "composer_textarea_widget_dom_inserted_after_navigation_ms": telemetry.get("composer_textarea_widget_dom_inserted_after_navigation_ms"),
                    "composer_native_textarea_dom_inserted_after_navigation_ms": telemetry.get("composer_native_textarea_dom_inserted_after_navigation_ms"),
                    "composer_send_button_dom_inserted_after_navigation_ms": telemetry.get("composer_send_button_dom_inserted_after_navigation_ms"),
                    "composer_widget_insert_to_visible_ms": (
                        telemetry.get("composer_textarea_observed_after_navigation_ms", 0)
                        - telemetry.get("composer_textarea_widget_dom_inserted_after_navigation_ms", 0)
                    ),
                    "composer_native_insert_to_visible_ms": (
                        telemetry.get("composer_native_textarea_observed_after_navigation_ms", 0)
                        - telemetry.get("composer_native_textarea_dom_inserted_after_navigation_ms", 0)
                    ),
                    "long_task_observer_status": telemetry.get("long_task_observer_status"),
                    "long_task_entry_count": telemetry.get("long_task_entry_count"),
                    "long_task_total_duration_ms": telemetry.get("long_task_total_duration_ms"),
                    "long_task_max_duration_ms": telemetry.get("long_task_max_duration_ms"),
                    "long_task_entries_truncated": telemetry.get("long_task_entries_truncated"),
                    "stale_verified_at_envelope_retained": current_envelope == aged_envelope,
                    "authenticated_account_a_confirmed": True,
                })
                if opening < 3:
                    page.close()

            median_navigation_to_composer_ms = sorted(
                item["navigation_to_composer_ms"] for item in startup_openings
            )[1]
            print(
                "AI_COUNCIL_AUTHENTICATED_STARTUP_MEASUREMENTS="
                + json.dumps(
                    {
                        "schema": "ai-council-authenticated-startup-measurements/v1",
                        "scope": "isolated_local_streamlit_with_supabase_test_project",
                        "revalidation_age_seconds": 301,
                        "openings": startup_openings,
                        "median_navigation_to_composer_ms": median_navigation_to_composer_ms,
                        "two_second_median_target_met": median_navigation_to_composer_ms <= 2000,
                    },
                    ensure_ascii=False,
                    sort_keys=True,
                )
            )

            # Capture the old envelope so the test proves that the active-room
            # selection has actually been written, not merely queued in Python.
            browser_session_before_new_chat = page.evaluate(
                "(key) => localStorage.getItem(key)", BROWSER_STORAGE_KEY
            )
            # Create only a local empty draft; never submit a prompt or call a model.
            page.locator('[data-testid="stSidebar"]').get_by_role(
                "button", name="➕ محادثة جديدة مستقلة", exact=True
            ).click()
            page.get_by_text(NEW_CHAT_NOTICE, exact=False).wait_for(
                state="visible", timeout=15_000
            )
            # Do not proceed to sign-out until the encrypted envelope containing
            # the new active workspace has replaced the previous browser envelope.
            page.wait_for_function(
                """(args) => {
                  const current = localStorage.getItem(args.key);
                  return typeof current === "string" && current.length > 0
                    && current !== args.previous;
                }""",
                arg={
                    "key": BROWSER_STORAGE_KEY,
                    "previous": browser_session_before_new_chat,
                },
                timeout=20_000,
            )
            # Browser storage may change just before its component acknowledgement
            # reaches Python. Wait until the app releases its Auth gate, otherwise
            # the logout click can race that acknowledgement rerun and be dropped.
            page.get_by_text(
                "جارٍ حفظ اختيار المحادثة داخل الجلسة المشفّرة لهذا المتصفح",
                exact=False,
            ).wait_for(state="hidden", timeout=20_000)
            page.get_by_role(
                "button", name="تسجيل الخروج من التخزين السحابي", exact=True
            ).wait_for(state="visible", timeout=10_000)
            _sign_out(page)

            # Switching to B must not inherit A's local draft or account identity.
            _sign_in(
                page,
                config["SUPABASE_TEST_USER_B_EMAIL"],
                config["SUPABASE_TEST_USER_B_PASSWORD"],
                browser_diagnostics=browser_diagnostics,
            )
            sidebar_text = page.locator('[data-testid="stSidebar"]').inner_text()
            if config["SUPABASE_TEST_USER_B_EMAIL"] not in sidebar_text:
                raise AssertionError("Account B was not activated after account switching.")
            if config["SUPABASE_TEST_USER_A_EMAIL"] in sidebar_text:
                raise AssertionError("Account A identity leaked into account B's sidebar.")
            if NEW_CHAT_NOTICE in page.locator("body").inner_text():
                raise AssertionError("Account A's unsaved conversation draft survived account switching.")
        finally:
            # Revoke whichever test identity is active, and clear the encrypted browser record.
            try:
                if page.locator('[data-testid="stSidebar"]').count() and page.locator(
                    '[data-testid="stSidebar"]'
                ).get_attribute("data-collapsed") is not None:
                    _sign_out(page)
            except Exception:
                pass
            context.close()
            browser.close()
