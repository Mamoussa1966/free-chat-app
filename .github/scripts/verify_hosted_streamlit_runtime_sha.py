"""Read-only live Streamlit runtime SHA acceptance.

Uses a fresh anonymous Chromium context. It opens the public AI Council UI,
reads only the existing advanced runtime diagnostic, and compares the live
checkout SHA with the protected Production branch twice. It does not sign in,
read saved conversations, submit prompts, click Send, or invoke a model.
"""
from __future__ import annotations

from datetime import datetime, timezone
import json
import re
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from playwright.sync_api import sync_playwright

APP_URL = "https://free-chat-app-qmqyxzh2oe2n3qwcvqvpdh.streamlit.app/"
HEALTH_URL = APP_URL.rstrip("/") + "/healthz"
BRANCH_API = (
    "https://api.github.com/repos/Mamoussa1966/free-chat-app/"
    "branches/gitops-v0.4-final"
)
SHA_RE = re.compile(r"\b([0-9a-f]{40})\b", re.IGNORECASE)
EXPECTED_RUNTIME_SOURCE = "git_rev_parse_HEAD"


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def fetch_production_head() -> str:
    request = Request(
        BRANCH_API,
        headers={
            "Accept": "application/vnd.github+json",
            "User-Agent": "ai-council-live-runtime-acceptance",
        },
    )
    with urlopen(request, timeout=20) as response:
        if response.status != 200:
            raise RuntimeError(f"PRODUCTION_BRANCH_HTTP_{response.status}")
        payload = json.loads(response.read().decode("utf-8"))
    sha = str(payload.get("commit", {}).get("sha") or "").strip().lower()
    if not SHA_RE.fullmatch(sha):
        raise RuntimeError("PRODUCTION_BRANCH_SHA_UNAVAILABLE")
    return sha


def fetch_health() -> dict[str, object]:
    request = Request(
        HEALTH_URL,
        headers={"Accept": "application/json", "User-Agent": "ai-council-live-runtime-acceptance"},
    )
    with urlopen(request, timeout=20) as response:
        body = response.read(4096).decode("utf-8", errors="replace")
        payload = json.loads(body)
        return {
            "http_status": response.status,
            "status": str(payload.get("status") or "").lower(),
        }


def open_sidebar(page) -> None:
    sidebar = page.locator('[data-testid="stSidebar"]')
    sidebar.wait_for(state="attached", timeout=15_000)
    if sidebar.get_attribute("data-collapsed") == "true":
        # The Streamlit collapsed-sidebar hit target is at the top-left edge.
        page.mouse.click(30, 30)
        page.wait_for_function(
            """() => {
                const node = document.querySelector('[data-testid="stSidebar"]');
                return !!node && node.getAttribute("data-collapsed") === "false";
            }""",
            timeout=15_000,
        )


def main() -> int:
    report: dict[str, object] = {
        "schema": "ai-council-live-streamlit-runtime-sha/v1",
        "checked_at_utc": utc_now(),
        "app_health": {},
        "production_head_before": "NOT_READ",
        "production_head_after": "NOT_READ",
        "runtime_commit": "NOT_PROVEN",
        "runtime_commit_source": "NOT_PROVEN",
        "process_start_time_available": False,
        "result": "NOT_RUN",
        "privacy_scope": (
            "fresh anonymous browser; no login, no saved-chat interaction, "
            "no prompt submission, no Send action, no provider inference"
        ),
    }
    step = "read_production_head"
    browser = None
    try:
        production_head_before = fetch_production_head()
        report["production_head_before"] = production_head_before

        step = "read_health_endpoint"
        health = fetch_health()
        report["app_health"] = health
        if health["http_status"] != 200 or health["status"] != "ok":
            raise RuntimeError("STREAMLIT_HEALTH_NOT_OK")

        step = "open_live_app"
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(headless=True)
            context = browser.new_context(
                viewport={"width": 1365, "height": 900},
                device_scale_factor=1,
                locale="ar-SA",
                timezone_id="Asia/Riyadh",
                service_workers="block",
            )
            page = context.new_page()
            page.goto(APP_URL, wait_until="domcontentloaded", timeout=90_000)

            step = "wait_for_council_ui"
            page.get_by_text("غرفة المجلس", exact=True).wait_for(
                state="visible", timeout=90_000
            )
            if page.locator("#root").count() != 1:
                raise RuntimeError("STREAMLIT_ROOT_NOT_PRESENT")

            step = "open_runtime_diagnostics"
            open_sidebar(page)
            sidebar = page.locator('[data-testid="stSidebar"]')
            runtime_group = sidebar.locator('[data-testid="stExpander"]').filter(
                has_text="🛠️ معلومات الإصدار والتشغيل (متقدم)"
            ).first
            runtime_group.wait_for(state="attached", timeout=30_000)
            details = runtime_group.locator("details").first
            if details.count() != 1:
                raise RuntimeError("RUNTIME_DIAGNOSTICS_EXPANDER_NOT_FOUND")
            if not details.evaluate("(node) => node.open"):
                details.locator("summary").click()

            step = "read_runtime_commit"
            runtime_text = runtime_group.inner_text()
            match = re.search(
                r"Runtime checkout commit:\s*([0-9a-f]{40})\b",
                runtime_text,
                flags=re.IGNORECASE,
            )
            if not match:
                raise RuntimeError("RUNTIME_CHECKOUT_COMMIT_NOT_PROVEN")
            runtime_commit = match.group(1).lower()
            source_match = re.search(
                r"المصدر:\s*([A-Za-z0-9_]+)",
                runtime_text,
            )
            runtime_source = source_match.group(1) if source_match else "NOT_PROVEN"

            report["runtime_commit"] = runtime_commit
            report["runtime_commit_source"] = runtime_source
            report["process_start_time_available"] = (
                "وقت بدء عملية Streamlit الحالية:" in runtime_text
                and "المصدر linux_procfs" in runtime_text
            )

            context.close()
            browser.close()
            browser = None

        step = "recheck_production_head"
        production_head_after = fetch_production_head()
        report["production_head_after"] = production_head_after

        if production_head_before != production_head_after:
            raise RuntimeError("PRODUCTION_HEAD_CHANGED_DURING_PROBE")
        if runtime_commit != production_head_before:
            raise RuntimeError("LIVE_RUNTIME_SHA_DOES_NOT_MATCH_PRODUCTION_HEAD")
        if runtime_source != EXPECTED_RUNTIME_SOURCE:
            raise RuntimeError("RUNTIME_SHA_DID_NOT_COME_FROM_GIT_REV_PARSE_HEAD")

        report["result"] = "PASS_LIVE_RUNTIME_MATCHES_PRODUCTION"
    except Exception as exc:
        report["result"] = "FAIL"
        report["failure_step"] = step
        report["failure_type"] = type(exc).__name__
        report["failure_code"] = str(exc)[:160]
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
