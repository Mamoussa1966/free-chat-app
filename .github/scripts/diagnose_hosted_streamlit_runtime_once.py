"""One-shot, anonymous diagnostics for the deployed Streamlit runtime probe.

This script is informational on PRs. It records only sanitized URL metadata,
HTTP statuses, boolean page markers, and allowlisted runtime identity fields.
It never records page text, cookies, query values, user state, or credentials.
"""
from __future__ import annotations

from datetime import datetime, timezone
import json
import re
from pathlib import Path
from urllib.parse import parse_qs, urlsplit
from urllib.request import Request, urlopen

APP_URL = "https://free-chat-app-qmqyxzh2oe2n3qwcvqvpdh.streamlit.app/"
PROBE_URL = APP_URL + "?runtime_probe=1"
HEALTH_URL = APP_URL.rstrip("/") + "/healthz"
BRANCH_API = (
    "https://api.github.com/repos/Mamoussa1966/free-chat-app/"
    "branches/gitops-v0.4-final"
)
PROBE_SCHEMA = "ai-council-public-runtime-identity/v1"
SHA_RE = re.compile(r"^[0-9a-f]{40}$", re.IGNORECASE)
BUNDLE_RE = re.compile(r"^[0-9a-f]{64}$", re.IGNORECASE)
OUT = Path("artifacts/hosted-streamlit-runtime-diagnostic")


def safe_location(value: str) -> dict[str, object]:
    parsed = urlsplit(str(value or ""))
    params = parse_qs(parsed.query, keep_blank_values=True)
    return {
        "host": parsed.hostname or "",
        "path": parsed.path or "/",
        "runtime_probe_parameter_present": params.get("runtime_probe") == ["1"],
    }


def summarize_body(body: str) -> dict[str, object]:
    value = str(body or "")
    lower = value.lower()
    return {
        "body_text_length": len(value),
        "probe_schema_visible": PROBE_SCHEMA in value,
        "login_text_visible": any(
            marker in lower
            for marker in (
                "sign in",
                "log in",
                "login",
                "continue with google",
                "تسجيل الدخول",
                "سجل الدخول",
                "الرجاء تسجيل الدخول",
            )
        ),
        "unexpected_application_error_visible": "unexpected application error" in lower,
        "not_found_visible": "404 not found" in lower,
        "streamlit_connection_error_visible": "connection error" in lower,
    }


def extract_public_payload(pre_blocks: list[str]) -> dict[str, object] | None:
    allowed = (
        "schema",
        "repository",
        "expected_deployment_branch",
        "generated_at_utc",
        "observed_git_commit_sha",
        "observed_git_commit_source",
        "source_bundle_sha256",
        "source_bundle_complete",
        "public_runtime_probe_module_sha256",
        "result",
    )
    for block in pre_blocks:
        try:
            candidate = json.loads(block)
        except (TypeError, ValueError):
            continue
        if isinstance(candidate, dict) and candidate.get("schema") == PROBE_SCHEMA:
            return {key: candidate[key] for key in allowed if key in candidate}
    return None


def fetch_json(url: str, user_agent: str) -> tuple[int, dict]:
    request = Request(
        url,
        headers={"Accept": "application/json", "User-Agent": user_agent},
    )
    with urlopen(request, timeout=20) as response:
        payload = json.loads(response.read(16_384).decode("utf-8"))
        if not isinstance(payload, dict):
            raise RuntimeError("JSON_OBJECT_REQUIRED")
        return response.status, payload


def fetch_production_head() -> str:
    status, payload = fetch_json(BRANCH_API, "ai-council-runtime-probe-diagnostic")
    sha = str(payload.get("commit", {}).get("sha") or "").strip().lower()
    if status != 200 or not SHA_RE.fullmatch(sha):
        raise RuntimeError("PRODUCTION_BRANCH_SHA_UNAVAILABLE")
    return sha


def main() -> int:
    report: dict[str, object] = {
        "schema": "ai-council-runtime-probe-diagnostic/v1",
        "checked_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "production_head_before": "NOT_READ",
        "production_head_after": "NOT_READ",
        "production_head_stable": False,
        "health_http_status": None,
        "health_status": "NOT_READ",
        "requested_url": safe_location(PROBE_URL),
        "navigation_response_status": None,
        "final_url": {},
        "redirect_chain": [],
        "websocket_origins": [],
        "page_title_is_ai_council": False,
        "root_element_present": False,
        "pre_element_count": 0,
        "runtime_payload": None,
        "runtime_commit_matches_production": False,
        "page_markers": {},
        "page_error_count": 0,
        "navigation_error_type": None,
        "result": "DIAGNOSTIC_ONLY",
        "privacy_scope": (
            "anonymous, read-only; no login, cookies, prompt, Send action, "
            "saved conversations, provider inference, or secret access"
        ),
    }

    browser = None
    try:
        report["production_head_before"] = fetch_production_head()
        health_status, health_payload = fetch_json(
            HEALTH_URL, "ai-council-runtime-probe-diagnostic"
        )
        report["health_http_status"] = health_status
        report["health_status"] = str(health_payload.get("status") or "").lower()

        from playwright.sync_api import sync_playwright

        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(headless=True)
            context = browser.new_context(
                viewport={"width": 1024, "height": 768},
                locale="ar-SA",
                timezone_id="Asia/Riyadh",
                service_workers="block",
            )
            page = context.new_page()

            def record_response(response) -> None:
                if not response.request.is_navigation_request():
                    return
                chain = report["redirect_chain"]
                if len(chain) >= 20:
                    return
                item: dict[str, object] = {
                    "location": safe_location(response.url),
                    "status": response.status,
                }
                redirect = response.headers.get("location")
                if redirect:
                    from urllib.parse import urljoin
                    item["redirect_target"] = safe_location(urljoin(response.url, redirect))
                chain.append(item)

            def record_websocket(socket) -> None:
                rows = report["websocket_origins"]
                if len(rows) < 10:
                    rows.append(safe_location(socket.url))

            page.on("response", record_response)
            page.on("websocket", record_websocket)
            page.on("pageerror", lambda _error: report.__setitem__(
                "page_error_count", int(report["page_error_count"]) + 1
            ))

            try:
                response = page.goto(
                    PROBE_URL, wait_until="domcontentloaded", timeout=30_000
                )
                report["navigation_response_status"] = (
                    response.status if response is not None else None
                )
            except Exception as exc:
                report["navigation_error_type"] = type(exc).__name__

            try:
                page.wait_for_timeout(5_000)
                body = page.locator("body").inner_text(timeout=5_000)
                title = page.title()
                report["final_url"] = safe_location(page.url)
                report["page_title_is_ai_council"] = "ai council" in title.lower()
                report["root_element_present"] = page.locator("#root").count() == 1
                report["page_markers"] = summarize_body(body)

                pre_blocks = page.locator("pre").all_inner_texts()
                report["pre_element_count"] = len(pre_blocks)
                public_payload = extract_public_payload(pre_blocks)
                if public_payload is not None:
                    report["runtime_payload"] = public_payload
                    report["runtime_commit_matches_production"] = (
                        str(public_payload.get("observed_git_commit_sha") or "").lower()
                        == str(report["production_head_before"]).lower()
                        and public_payload.get("observed_git_commit_source") == "git_rev_parse_HEAD"
                        and public_payload.get("source_bundle_complete") is True
                        and bool(BUNDLE_RE.fullmatch(
                            str(public_payload.get("source_bundle_sha256") or "")
                        ))
                        and bool(BUNDLE_RE.fullmatch(
                            str(public_payload.get("public_runtime_probe_module_sha256") or "")
                        ))
                        and public_payload.get("result") == "PASS"
                    )
            except Exception as exc:
                report["snapshot_error_type"] = type(exc).__name__

            context.close()
            browser.close()
            browser = None

        report["production_head_after"] = fetch_production_head()
        report["production_head_stable"] = (
            report["production_head_before"] == report["production_head_after"]
        )
        if report["runtime_commit_matches_production"] and report["production_head_stable"]:
            report["result"] = "PASS_LIVE_RUNTIME_MATCHES_PRODUCTION"
    except Exception as exc:
        report["diagnostic_error_type"] = type(exc).__name__
    finally:
        if browser is not None:
            try:
                browser.close()
            except Exception:
                pass
        OUT.mkdir(parents=True, exist_ok=True)
        report["completed_at_utc"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
        (OUT / "result.json").write_text(
            json.dumps(report, ensure_ascii=False, sort_keys=True, indent=2) + "\n",
            encoding="utf-8",
        )
        print(json.dumps(report, ensure_ascii=False, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
