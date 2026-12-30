"""Credential-free live browser acceptance for Android's hosted app origin.

This verifies that the Android WebView entry URL points at Streamlit's native
Community Cloud hostname and that its SPA shell is not the Worker-hosted 404.
No user credentials, stored profile, prompt submission, secrets, or AI provider
calls are used. Only safe URL host/path, status and UI markers are recorded.
"""
from __future__ import annotations

import json
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright

APP_URL = "https://free-chat-app-qmqyxzh2oe2n3qwcvqvpdh.streamlit.app/"
EXPECTED_HOST = "free-chat-app-qmqyxzh2oe2n3qwcvqvpdh.streamlit.app"
OUT = Path("artifacts/android-native-streamlit-origin")
OUT.mkdir(parents=True, exist_ok=True)


def safe_url(value: str) -> dict[str, str]:
    parsed = urlsplit(value)
    return {
        "host": parsed.hostname or "",
        "path": parsed.path or "/",
    }


def main() -> int:
    report: dict[str, object] = {
        "schema": "ai-council-android-native-streamlit-origin/v1",
        "expected_host": EXPECTED_HOST,
        "start_url": safe_url(APP_URL),
        "redirects": [],
        "final_url": {},
        "http_status": None,
        "title": "",
        "root_element_present": False,
        "body_text_length": 0,
        "unexpected_application_error": False,
        "not_found_text": False,
        "streamlit_page_shell": False,
        "result": "NOT_RUN",
        "scope": "anonymous fresh Chromium context; no user session, credentials or AI requests",
    }

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        context = browser.new_context(
            viewport={"width": 390, "height": 844},
            device_scale_factor=1,
            is_mobile=True,
            has_touch=True,
        )
        page = context.new_page()

        def on_response(response) -> None:
            if not response.request.is_navigation_request() or len(report["redirects"]) >= 15:
                return
            entry = {
                "url": safe_url(response.url),
                "status": response.status,
            }
            location = response.headers.get("location")
            if location:
                from urllib.parse import urljoin
                entry["redirect"] = safe_url(urljoin(response.url, location))
            report["redirects"].append(entry)

        page.on("response", on_response)

        try:
            response = page.goto(APP_URL, wait_until="domcontentloaded", timeout=60_000)
            report["http_status"] = response.status if response is not None else None
            page.wait_for_function(
                "() => (document.title && document.title.toLowerCase().includes('ai council')) "
                "|| (document.body && document.body.innerText.toLowerCase().includes('you do not have access to this app'))",
                timeout=45_000,
            )
            page.wait_for_timeout(3_000)

            title = page.title()
            body = page.locator("body").inner_text(timeout=5_000)
            final = safe_url(page.url)
            root_present = page.locator("#root").count() == 1
            streamlit_shell = page.locator("#root").count() == 1 and bool(title.strip())
            unexpected = "Unexpected Application Error" in body
            not_found = "404 Not Found" in body
            redirects = report.get("redirects") or []
            saw_streamlit_auth_app = any(
                item.get("url", {}).get("host") == "share.streamlit.io"
                and item.get("url", {}).get("path") == "/-/auth/app"
                and item.get("status") == 303
                for item in redirects if isinstance(item, dict)
            )
            saw_native_login = any(
                item.get("url", {}).get("host") == EXPECTED_HOST
                and item.get("url", {}).get("path") == "/-/login"
                and item.get("status") == 303
                for item in redirects if isinstance(item, dict)
            )
            auth_denial = (
                "you do not have access to this app" in body.lower()
                and "please sign in to continue" in body.lower()
            )
            native_streamlit_auth_gate = bool(
                saw_streamlit_auth_app and saw_native_login and auth_denial
            )

            report.update({
                "final_url": final,
                "title": title,
                "root_element_present": root_present,
                "body_text_length": len(body),
                "unexpected_application_error": unexpected,
                "not_found_text": not_found,
                "streamlit_page_shell": streamlit_shell,
                "native_streamlit_auth_gate": native_streamlit_auth_gate,
            })
            page.screenshot(
                path=str(OUT / "native-streamlit-first-view-390x844.png"),
                full_page=True,
            )

            if native_streamlit_auth_gate:
                # A private Community Cloud app legitimately returns the native
                # Streamlit sign-in gate to an anonymous browser. This proves the
                # configured host and auth redirect path; it does NOT claim the
                # authenticated AI Council shell was rendered.
                assert response is not None and response.status in {200, 404}, (
                    f"Unexpected HTTP status on the native Streamlit auth gate: {report['http_status']}"
                )
                assert final["host"] in {EXPECTED_HOST, "share.streamlit.io"}, (
                    f"Authentication gate left the native Streamlit host: {final}"
                )
                assert not unexpected and not not_found, (
                    f"Native Streamlit auth gate rendered an application/Worker error: {report}"
                )
                report["result"] = "PASS_NATIVE_STREAMLIT_AUTH_GATE"
            else:
                assert final["host"] == EXPECTED_HOST, (
                    f"App navigation left the native Streamlit host: {final}"
                )
                assert response is not None and response.status == 200, (
                    f"Native Streamlit root did not return HTTP 200: {report['http_status']}"
                )
                assert root_present and streamlit_shell, (
                    f"Native Streamlit SPA shell did not initialize: {report}"
                )
                assert not unexpected and not not_found, (
                    f"Native Streamlit host returned the reported Worker 404 shell: {report}"
                )
                assert "AI Council" in title, f"Unexpected hosted app title: {title!r}"
                report["result"] = "PASS_NATIVE_STREAMLIT_SHELL"
        except Exception as exc:
            report["result"] = "FAIL"
            report["error_type"] = type(exc).__name__
            try:
                page.screenshot(
                    path=str(OUT / "native-streamlit-failure-390x844.png"),
                    full_page=True,
                )
            except Exception:
                pass
            raise
        finally:
            (OUT / "result.json").write_text(
                json.dumps(report, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
            )
            context.close()
            browser.close()

    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
