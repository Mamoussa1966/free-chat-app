"""Verify the public-safe runtime source identity exposed by the live Streamlit app.

This check uses a fresh anonymous browser and a read-only status page. It never
signs in, reads conversations, submits prompts, or invokes an AI provider.
"""
from __future__ import annotations

from datetime import datetime, timezone
import json
import os
import re
import time
from urllib.request import Request, urlopen


APP_URL = "https://free-chat-app-mgbqhrgxmuryjfk2dwxgkv.streamlit.app.streamlit.app/"
PROBE_URL = APP_URL + "?runtime_probe=1"
HEALTH_URL = APP_URL.rstrip("/") + "/healthz"
BRANCH_API = (
    "https://api.github.com/repos/Mamoussa1966/free-chat-app/"
    "branches/gitops-v0.4-final"
)
SHA_RE = re.compile(r"^[0-9a-f]{40}$", re.IGNORECASE)
BUNDLE_RE = re.compile(r"^[0-9a-f]{64}$", re.IGNORECASE)
PROBE_SCHEMA = "ai-council-public-runtime-identity/v1"
MAIN_ROOM_UI_REVISION = "council-main-room-v4-20261216"
RUNTIME_SOURCE = "git_rev_parse_HEAD"
DEPLOYMENT_WAIT_SECONDS = 540
RETRY_INTERVAL_SECONDS = 15


PROBE_TIMEOUT_CODES = frozenset({
    "RUNTIME_PROBE_NAVIGATION_TIMEOUT",
    "RUNTIME_PROBE_SCHEMA_TIMEOUT",
    "RUNTIME_PROBE_SCHEMA_MISMATCH",
    "RUNTIME_PROBE_CODE_BLOCK_TIMEOUT",
    "RUNTIME_PROBE_JSON_INVALID",
    "RUNTIME_PROBE_PAYLOAD_INVALID",
    "RUNTIME_PROBE_NOT_YET_AVAILABLE",
    "LIVE_RUNTIME_NOT_YET_MATCHING_PRODUCTION",
    "PRODUCTION_BRANCH_SHA_UNAVAILABLE",
    "STREAMLIT_HEALTH_NOT_OK",
    "PRODUCTION_HEAD_CHANGED_DURING_PROBE",
    "LIVE_RUNTIME_SHA_DOES_NOT_MATCH_PRODUCTION_HEAD",
})


def _safe_probe_failure_code(exc: Exception) -> str:
    """Expose only fixed, non-sensitive failure identifiers in CI evidence."""
    detail = str(exc)
    if type(exc).__name__ == "RuntimeError" and detail in PROBE_TIMEOUT_CODES:
        return detail
    return type(exc).__name__


def _run_probe_step(operation, timeout_code: str):
    """Map a Playwright timeout to a safe, phase-specific diagnostic code."""
    try:
        return operation()
    except Exception as exc:
        if type(exc).__name__ == "TimeoutError":
            raise RuntimeError(timeout_code) from None
        raise


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def fetch_json(url: str, user_agent: str) -> tuple[int, dict]:
    headers = {
        "Accept": "application/json",
        "User-Agent": user_agent,
    }
    # The branch lookup is a read-only GitHub API request. Use the workflow's
    # short-lived contents:read token to avoid anonymous shared-IP rate limits.
    # Never forward this token to Streamlit health or runtime-probe URLs.
    if url.startswith("https://api.github.com/"):
        token = os.environ.get("GITHUB_TOKEN", "").strip()
        if token:
            headers["Authorization"] = f"Bearer {token}"
            headers["X-GitHub-Api-Version"] = "2022-11-28"
    request = Request(url, headers=headers)
    with urlopen(request, timeout=20) as response:
        payload = json.loads(response.read(16_384).decode("utf-8"))
        return response.status, payload


def fetch_production_head() -> str:
    status, payload = fetch_json(BRANCH_API, "ai-council-live-runtime-acceptance")
    sha = str(payload.get("commit", {}).get("sha") or "").strip().lower()
    if status != 200 or not SHA_RE.fullmatch(sha):
        raise RuntimeError("PRODUCTION_BRANCH_SHA_UNAVAILABLE")
    return sha


def fetch_health() -> dict[str, object]:
    status, payload = fetch_json(HEALTH_URL, "ai-council-live-runtime-acceptance")
    return {"http_status": status, "status": str(payload.get("status") or "").lower()}


def read_runtime_probe(page) -> dict:
    _run_probe_step(
        lambda: page.goto(PROBE_URL, wait_until="domcontentloaded", timeout=30_000),
        "RUNTIME_PROBE_NAVIGATION_TIMEOUT",
    )
    # Streamlit renders st.code as a visible <pre>. Read that machine-readable
    # payload first; matching text nested inside the code block is renderer-
    # dependent and caused false schema timeouts even when the probe could render.
    code_block = page.locator("pre").last
    _run_probe_step(
        lambda: code_block.wait_for(state="visible", timeout=20_000),
        "RUNTIME_PROBE_CODE_BLOCK_TIMEOUT",
    )
    code = _run_probe_step(
        lambda: code_block.inner_text(timeout=5_000),
        "RUNTIME_PROBE_CODE_BLOCK_TIMEOUT",
    )
    try:
        payload = json.loads(code)
    except (json.JSONDecodeError, TypeError):
        raise RuntimeError("RUNTIME_PROBE_JSON_INVALID") from None
    if not isinstance(payload, dict):
        raise RuntimeError("RUNTIME_PROBE_PAYLOAD_INVALID")
    if payload.get("schema") != PROBE_SCHEMA:
        raise RuntimeError("RUNTIME_PROBE_SCHEMA_MISMATCH")
    return payload


def main() -> int:
    report: dict[str, object] = {
        "schema": "ai-council-live-streamlit-runtime-sha/v2",
        "checked_at_utc": utc_now(),
        "app_health": {},
        "production_head_before": "NOT_READ",
        "production_head_after": "NOT_READ",
        "runtime_commit": "NOT_PROVEN",
        "main_room_ui_revision": "NOT_PROVEN",
        "runtime_commit_source": "NOT_PROVEN",
        "source_bundle_sha256": "NOT_PROVEN",
        "source_bundle_complete": False,
        "public_runtime_probe_module_sha256": "NOT_PROVEN",
        "attempts": 0,
        "result": "NOT_RUN",
        "privacy_scope": (
            "fresh anonymous browser; public source identity only; no login, "
            "saved-chat access, prompt submission, Send action, or provider inference"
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

        deadline = time.monotonic() + DEPLOYMENT_WAIT_SECONDS
        last_failure = "RUNTIME_PROBE_NOT_YET_AVAILABLE"
        report["last_probe_failure_code"] = last_failure
        from playwright.sync_api import sync_playwright

        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(headless=True)
            while time.monotonic() < deadline:
                report["attempts"] = int(report["attempts"]) + 1

                current_head = fetch_production_head()
                if current_head != production_head_before:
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
                    payload = read_runtime_probe(page)
                    report["runtime_commit"] = str(
                        payload.get("observed_git_commit_sha") or "NOT_PROVEN"
                    ).lower()
                    report["main_room_ui_revision"] = str(
                        payload.get("main_room_ui_revision") or "NOT_PROVEN"
                    )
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
                        and report["main_room_ui_revision"] == MAIN_ROOM_UI_REVISION
                        and report["runtime_commit_source"] == RUNTIME_SOURCE
                        and report["source_bundle_complete"] is True
                        and BUNDLE_RE.fullmatch(str(report["source_bundle_sha256"]))
                        and BUNDLE_RE.fullmatch(str(report["public_runtime_probe_module_sha256"]))
                    ):
                        report["result"] = "PASS_LIVE_RUNTIME_MATCHES_PRODUCTION"
                        break

                    last_failure = "LIVE_RUNTIME_NOT_YET_MATCHING_PRODUCTION"
                    report["last_probe_failure_code"] = last_failure
                except Exception as exc:
                    # Record only a fixed phase code or exception type. Page text,
                    # URLs, response bodies and browser state are never exported.
                    last_failure = _safe_probe_failure_code(exc)
                    report["last_probe_failure_code"] = last_failure
                finally:
                    context.close()

                time.sleep(RETRY_INTERVAL_SECONDS)
            else:
                raise RuntimeError(last_failure)

            browser.close()
            browser = None

        production_head_after = fetch_production_head()
        report["production_head_after"] = production_head_after
        if production_head_after != production_head_before:
            raise RuntimeError("PRODUCTION_HEAD_CHANGED_DURING_PROBE")
        if report["runtime_commit"] != production_head_after:
            raise RuntimeError("LIVE_RUNTIME_SHA_DOES_NOT_MATCH_PRODUCTION_HEAD")

    except Exception as exc:
        report["result"] = "FAIL"
        report["failure_type"] = type(exc).__name__
        report["failure_code"] = _safe_probe_failure_code(exc)
    finally:
        if browser is not None:
            try:
                browser.close()
            except Exception:
                pass

    report["completed_at_utc"] = utc_now()
    print(json.dumps(report, ensure_ascii=False, sort_keys=True))
    return 0 if report["result"] == "PASS_LIVE_RUNTIME_MATCHES_PRODUCTION" else 1


if __name__ == "__main__":
    raise SystemExit(main())
