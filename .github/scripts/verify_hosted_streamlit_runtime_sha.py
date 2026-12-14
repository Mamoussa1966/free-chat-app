"""Diagnose and verify the public-safe live Streamlit source identity.

Fresh anonymous browser only. Never signs in, reads saved conversations, enters
prompts, clicks Send, or invokes any model/provider. Failure evidence contains
only status flags, hashes, and stylesheet paths/statuses — never page text,
cookies, storage, headers, or response bodies.
"""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import time
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

from playwright.sync_api import sync_playwright

APP_URL = "https://free-chat-app-qmqyxzh2oe2n3qwcvqvpdh.streamlit.app/"
PROBE_URL = APP_URL + "?runtime_probe=1"
HEALTH_URL = APP_URL.rstrip("/") + "/healthz"
PRODUCTION_GIT_REMOTE = "https://github.com/Mamoussa1966/free-chat-app.git"
PRODUCTION_BRANCH_REF = "refs/heads/gitops-v0.4-final"
SHA_RE = re.compile(r"^[0-9a-f]{40}$", re.IGNORECASE)
BUNDLE_RE = re.compile(r"^[0-9a-f]{64}$", re.IGNORECASE)
PROBE_SCHEMA = "ai-council-public-runtime-identity/v1"
RUNTIME_SOURCE = "git_rev_parse_HEAD"
WAIT_SECONDS = max(15, min(180, int(os.environ.get("AI_COUNCIL_RUNTIME_WAIT_SECONDS", "45"))))
RETRY_INTERVAL_SECONDS = 15


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def fetch_json(url: str, user_agent: str) -> tuple[int, dict]:
    headers = {"Accept": "application/json", "User-Agent": user_agent}
    request = Request(url, headers=headers)
    with urlopen(request, timeout=20) as response:
        payload = json.loads(response.read(16_384).decode("utf-8"))
        return response.status, payload


def fetch_production_head() -> str:
    """Read the public Production ref using Git smart HTTP, not the rate-limited REST API."""
    process = subprocess.run(
        [
            "git",
            "ls-remote",
            PRODUCTION_GIT_REMOTE,
            PRODUCTION_BRANCH_REF,
        ],
        capture_output=True,
        text=True,
        timeout=20,
        check=False,
    )
    if process.returncode != 0:
        raise RuntimeError("PRODUCTION_BRANCH_GIT_LS_REMOTE_FAILED")
    fields = process.stdout.strip().split()
    sha = fields[0].lower() if len(fields) >= 2 and fields[1] == PRODUCTION_BRANCH_REF else ""
    if not SHA_RE.fullmatch(sha):
        raise RuntimeError("PRODUCTION_BRANCH_SHA_UNAVAILABLE")
    return sha


def fetch_health() -> dict[str, object]:
    status, payload = fetch_json(HEALTH_URL, "ai-council-live-runtime-acceptance")
    return {"http_status": status, "status": str(payload.get("status") or "").lower()}


def classify_page(body_text: str, root_present: bool, st_app_present: bool) -> str:
    page_text = (body_text or "").lower()
    if PROBE_SCHEMA in body_text:
        return "RUNTIME_PROBE_RENDERED"
    if (
        "unexpected application error" in page_text
        or "404 not found" in page_text
        or "unable to preload css" in page_text
    ):
        return "STREAMLIT_FRONTEND_ERROR"
    if (
        "تسجيل الدخول" in page_text
        or "sign in" in page_text
        or "log in" in page_text
        or "supabase auth" in page_text
    ):
        return "AUTH_GATE_WITHOUT_RUNTIME_PROBE"
    if root_present or st_app_present:
        return "STREAMLIT_SHELL_WITHOUT_RUNTIME_PROBE"
    return "APPLICATION_ROOT_NOT_RENDERED"


def _record_stylesheet_response(diagnostics: dict, response) -> None:
    try:
        if response.request.resource_type != "stylesheet":
            return
        row = {"path": urlsplit(response.url).path[:240], "status": response.status}
        rows = diagnostics["stylesheet_responses"]
        if len(rows) < 12:
            rows.append(row)
    except Exception:
        return


def _record_failed_stylesheet(diagnostics: dict, request) -> None:
    try:
        if request.resource_type != "stylesheet":
            return
        row = {
            "path": urlsplit(request.url).path[:240],
            "failure_type": str(request.failure or "REQUEST_FAILED")[:100],
        }
        rows = diagnostics["failed_stylesheets"]
        if len(rows) < 12:
            rows.append(row)
    except Exception:
        return


def read_page_diagnostics(page) -> dict:
    diagnostics = {
        "streamlit_root_preflight_status": None,
        "streamlit_root_preflight_path": "",
        "main_document_status": None,
        "probe_final_path": "",
        "runtime_probe_query_preserved_after_redirect": False,
        "page_title": "",
        "page_root_present": False,
        "streamlit_app_present": False,
        "streamlit_sidebar_present": False,
        "council_brand_present": False,
        "council_composer_present": False,
        "pre_element_count": 0,
        "iframe_count": 0,
        "iframe_locations": [],
        "websocket_count": 0,
        "websocket_closed_count": 0,
        "websocket_error_count": 0,
        "websocket_paths": [],
        "runtime_probe_marker_present": False,
        "page_text_sha256": "NOT_PROVEN",
        "page_state": "NOT_PROVEN",
        "stylesheet_responses": [],
        "failed_stylesheets": [],
        "page_error_count": 0,
        "console_error_count": 0,
    }

    page.on("response", lambda response: _record_stylesheet_response(diagnostics, response))
    page.on("requestfailed", lambda request: _record_failed_stylesheet(diagnostics, request))

    def record_websocket(websocket) -> None:
        diagnostics["websocket_count"] += 1
        path = urlsplit(websocket.url).path[:240]
        if path and len(diagnostics["websocket_paths"]) < 8:
            diagnostics["websocket_paths"].append(path)
        websocket.on(
            "close",
            lambda: diagnostics.__setitem__(
                "websocket_closed_count",
                int(diagnostics["websocket_closed_count"]) + 1,
            ),
        )
        websocket.on(
            "socketerror",
            lambda _error: diagnostics.__setitem__(
                "websocket_error_count",
                int(diagnostics["websocket_error_count"]) + 1,
            ),
        )

    page.on("websocket", record_websocket)
    page.on(
        "pageerror",
        lambda error: diagnostics.__setitem__(
            "page_error_count", int(diagnostics["page_error_count"]) + 1
        ),
    )
    page.on(
        "console",
        lambda message: diagnostics.__setitem__(
            "console_error_count", int(diagnostics["console_error_count"]) + 1
        ) if message.type == "error" else None,
    )

    # Streamlit Community Cloud may first redirect a fresh anonymous browser
    # through share.streamlit.io/-/auth/app and return it to "/". Complete that
    # public host handshake first, then request the diagnostic query in the
    # same anonymous context so the first redirect cannot silently discard it.
    root_response = page.goto(APP_URL, wait_until="domcontentloaded", timeout=45_000)
    diagnostics["streamlit_root_preflight_status"] = (
        root_response.status if root_response else None
    )
    diagnostics["streamlit_root_preflight_path"] = urlsplit(page.url).path[:240]
    page.wait_for_timeout(1_500)

    response = page.goto(PROBE_URL, wait_until="domcontentloaded", timeout=45_000)
    diagnostics["main_document_status"] = response.status if response else None
    diagnostics["probe_final_path"] = urlsplit(page.url).path[:240]
    diagnostics["runtime_probe_query_preserved_after_redirect"] = page.evaluate(
        "() => new URL(window.location.href).searchParams.get('runtime_probe') === '1'"
    )
    page.wait_for_timeout(4_000)

    try:
        body_text = page.locator("body").inner_text(timeout=8_000)
    except Exception:
        body_text = ""

    try:
        diagnostics["page_title"] = str(page.title() or "")[:100]
    except Exception:
        diagnostics["page_title"] = "NOT_AVAILABLE"

    diagnostics["page_root_present"] = page.locator("#root").count() > 0
    diagnostics["streamlit_app_present"] = (
        page.locator('[data-testid="stApp"]').count() > 0
        or page.locator('[data-testid="stAppViewContainer"]').count() > 0
    )
    diagnostics["streamlit_sidebar_present"] = page.locator('[data-testid="stSidebar"]').count() > 0
    diagnostics["council_brand_present"] = page.locator(".st-key-council-brand").count() > 0
    diagnostics["council_composer_present"] = (
        page.locator('textarea[aria-label="💬 رسالة المجلس"]').count() > 0
    )
    diagnostics["pre_element_count"] = page.locator("pre").count()
    frames = [frame for frame in page.frames if frame != page.main_frame]
    diagnostics["iframe_count"] = len(frames)
    diagnostics["iframe_locations"] = [
        {
            "host": urlsplit(frame.url).hostname or "",
            "path": urlsplit(frame.url).path[:240] or "/",
        }
        for frame in frames[:8]
        if frame.url and frame.url not in {"about:blank"}
    ]
    diagnostics["runtime_probe_marker_present"] = PROBE_SCHEMA in body_text
    diagnostics["page_text_sha256"] = (
        hashlib.sha256(body_text.encode("utf-8", errors="replace")).hexdigest()
        if body_text else "EMPTY"
    )
    diagnostics["page_state"] = classify_page(
        body_text,
        diagnostics["page_root_present"],
        diagnostics["streamlit_app_present"],
    )
    return diagnostics

def read_runtime_payload(page) -> dict | None:
    try:
        code_blocks = page.locator("pre")
        for index in range(code_blocks.count() - 1, -1, -1):
            code = code_blocks.nth(index).inner_text(timeout=2_000)
            if PROBE_SCHEMA not in code:
                continue
            payload = json.loads(code)
            return payload if isinstance(payload, dict) else None
    except Exception:
        return None
    return None


def write_evidence(report: dict) -> None:
    target = Path("artifacts/live-runtime-identity/report.json")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(
        json.dumps(report, ensure_ascii=False, sort_keys=True, indent=2) + "\n",
        encoding="utf-8",
    )


def main() -> int:
    report: dict[str, object] = {
        "schema": "ai-council-live-streamlit-runtime-sha/v3",
        "checked_at_utc": utc_now(),
        "app_health": {},
        "production_head_before": "NOT_READ",
        "production_head_after": "NOT_READ",
        "runtime_commit": "NOT_PROVEN",
        "runtime_commit_source": "NOT_PROVEN",
        "source_bundle_sha256": "NOT_PROVEN",
        "source_bundle_complete": False,
        "public_runtime_probe_module_sha256": "NOT_PROVEN",
        "attempts": 0,
        "last_page_diagnostic": {},
        "result": "NOT_RUN",
        "privacy_scope": (
            "fresh anonymous browser; public source identity and boolean page diagnostics only; "
            "no login, saved-chat access, prompt submission, Send action, provider inference, "
            "cookies, browser storage, response bodies, or raw page text"
        ),
    }
    browser = None
    try:
        production_head_before = fetch_production_head()
        report["production_head_before"] = production_head_before

        health = fetch_health()
        report["app_health"] = health
        if health["http_status"] != 200 or health["status"] != "ok":
            raise RuntimeError("STREAMLIT_HEALTH_NOT_OK")

        deadline = time.monotonic() + WAIT_SECONDS
        last_state = "RUNTIME_PROBE_NOT_RENDERED"

        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(headless=True)
            while time.monotonic() < deadline:
                report["attempts"] = int(report["attempts"]) + 1
                if fetch_production_head() != production_head_before:
                    raise RuntimeError("PRODUCTION_HEAD_CHANGED_DURING_PROBE")

                context = browser.new_context(
                    viewport={"width": 1024, "height": 768},
                    device_scale_factor=1,
                    locale="ar-SA",
                    timezone_id="Asia/Riyadh",
                    service_workers="block",
                )
                page = context.new_page()
                try:
                    diagnostic = read_page_diagnostics(page)
                    report["last_page_diagnostic"] = diagnostic
                    last_state = str(diagnostic.get("page_state") or "NOT_PROVEN")

                    payload = read_runtime_payload(page)
                    if payload:
                        report["runtime_commit"] = str(
                            payload.get("observed_git_commit_sha") or "NOT_PROVEN"
                        ).lower()
                        report["runtime_commit_source"] = str(
                            payload.get("observed_git_commit_source") or "NOT_PROVEN"
                        )
                        report["source_bundle_sha256"] = str(
                            payload.get("source_bundle_sha256") or "NOT_PROVEN"
                        ).lower()
                        report["source_bundle_complete"] = (
                            payload.get("source_bundle_complete") is True
                        )
                        report["public_runtime_probe_module_sha256"] = str(
                            payload.get("public_runtime_probe_module_sha256") or "NOT_PROVEN"
                        ).lower()
                        report["runtime_probe_result"] = str(
                            payload.get("result") or "NOT_PROVEN"
                        )
                        report["runtime_probe_generated_at_utc"] = str(
                            payload.get("generated_at_utc") or ""
                        )

                        if (
                            payload.get("schema") == PROBE_SCHEMA
                            and report["runtime_probe_result"] == "PASS"
                            and report["runtime_commit"] == production_head_before
                            and report["runtime_commit_source"] == RUNTIME_SOURCE
                            and report["source_bundle_complete"] is True
                            and BUNDLE_RE.fullmatch(str(report["source_bundle_sha256"]))
                            and BUNDLE_RE.fullmatch(
                                str(report["public_runtime_probe_module_sha256"])
                            )
                        ):
                            report["result"] = "PASS_LIVE_RUNTIME_MATCHES_PRODUCTION"
                            break
                        last_state = "LIVE_RUNTIME_SHA_OR_SOURCE_BUNDLE_MISMATCH"
                    else:
                        last_state = str(diagnostic.get("page_state") or "RUNTIME_PROBE_NOT_RENDERED")
                except Exception as exc:
                    last_state = type(exc).__name__
                    report["last_browser_error_type"] = last_state
                finally:
                    context.close()

                time.sleep(RETRY_INTERVAL_SECONDS)
            else:
                report["result"] = "NOT_PROVEN"
                report["failure_code"] = last_state
                if last_state == "AUTH_GATE_WITHOUT_RUNTIME_PROBE":
                    report["next_interpretation"] = (
                        "The hosted page still presents the Auth gate; the public runtime probe "
                        "is not being served by the active deployment or its route did not execute."
                    )
                elif last_state == "STREAMLIT_FRONTEND_ERROR":
                    report["next_interpretation"] = (
                        "The hosted page presents a frontend error before the public runtime "
                        "identity can render. Inspect the recorded stylesheet/status flags only."
                    )
                elif last_state == "STREAMLIT_SHELL_WITHOUT_RUNTIME_PROBE":
                    report["next_interpretation"] = (
                        "The Streamlit shell loads but the runtime identity marker is absent."
                    )
                else:
                    report["next_interpretation"] = (
                        "The public runtime identity did not render within the bounded diagnostic window."
                    )

            browser.close()
            browser = None

        production_head_after = fetch_production_head()
        report["production_head_after"] = production_head_after
        if production_head_after != production_head_before:
            raise RuntimeError("PRODUCTION_HEAD_CHANGED_DURING_PROBE")
        if report["result"] == "PASS_LIVE_RUNTIME_MATCHES_PRODUCTION":
            if report["runtime_commit"] != production_head_after:
                raise RuntimeError("LIVE_RUNTIME_SHA_DOES_NOT_MATCH_PRODUCTION_HEAD")

    except Exception as exc:
        report["result"] = "FAIL"
        report["failure_type"] = type(exc).__name__
        report["failure_code"] = str(exc)[:160]
    finally:
        if browser is not None:
            try:
                browser.close()
            except Exception:
                pass

    report["completed_at_utc"] = utc_now()
    write_evidence(report)
    print(json.dumps(report, ensure_ascii=False, sort_keys=True))
    return 0 if report["result"] == "PASS_LIVE_RUNTIME_MATCHES_PRODUCTION" else 1


if __name__ == "__main__":
    raise SystemExit(main())
