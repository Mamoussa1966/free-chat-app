"""Anonymous browser comparison for the live Streamlit upstream and its Worker proxy.

No login, secrets, cookies from a user profile, form submissions, or AI requests are used.
Only URL host/path, status codes, cookie *names*, and boolean UI markers are recorded.
Query-string values and response bodies are never written to logs or artifacts.
"""
from __future__ import annotations

import json
from pathlib import Path
from urllib.parse import parse_qsl, urlsplit

from playwright.sync_api import sync_playwright

UPSTREAM = "https://free-chat-app-qmqyxzh2oe2n3qwcvqvpdh.streamlit.app/"
UPSTREAM_HOST = "free-chat-app-qmqyxzh2oe2n3qwcvqvpdh.streamlit.app"
WORKER = "https://ai-council-streamlit-compat.electroplating-engineer.workers.dev/"
OUT = Path("artifacts/worker-live-browser")
OUT.mkdir(parents=True, exist_ok=True)


def safe_url(value: str) -> dict[str, object]:
    parsed = urlsplit(value)
    return {
        "host": parsed.hostname or "",
        "path": parsed.path or "/",
        "query_keys": sorted({key for key, _ in parse_qsl(parsed.query, keep_blank_values=True)}),
    }


def cookie_names(header: str) -> list[str]:
    names: list[str] = []
    for item in header.split(";"):
        name, sep, _value = item.strip().partition("=")
        if sep and name:
            names.append(name)
    return sorted(set(names))



def replay_worker_cookie_session(browser, worker_context) -> dict[str, object]:
    """Replay the post-callback session at the upstream origin without exposing cookie values."""
    source_cookies = worker_context.cookies([WORKER])
    selected: dict[str, dict[str, object]] = {}
    for cookie in source_cookies:
        name = str(cookie.get("name", ""))
        if name == "__aic_share__streamlit_csrf":
            selected["_streamlit_csrf"] = cookie
        elif name in ("streamlit_session", "proxy-tracking-id"):
            selected[name] = cookie

    replay_context = browser.new_context(viewport={"width": 412, "height": 915}, is_mobile=True, has_touch=True)
    page = replay_context.new_page()
    events: list[dict[str, object]] = []
    result: dict[str, object] = {
        "cookie_names_replayed": sorted(selected.keys()),
        "navigation": {},
        "final_url": {},
        "unexpected_application_error": False,
        "not_found_text": False,
        "title_present": False,
    }

    try:
        replay_cookies = []
        for name, cookie in selected.items():
            replay_cookies.append({
                "name": name,
                "value": cookie["value"],
                "url": UPSTREAM,
                "path": "/",
                "secure": bool(cookie.get("secure", True)),
                "httpOnly": bool(cookie.get("httpOnly", False)),
                "sameSite": cookie.get("sameSite", "Lax"),
            })
        if replay_cookies:
            replay_context.add_cookies(replay_cookies)

        def on_response(response) -> None:
            request = response.request
            if request.is_navigation_request() or request.resource_type in ("xhr", "fetch"):
                if len(events) < 60:
                    item: dict[str, object] = {
                        "request": safe_url(request.url),
                        "status": response.status,
                        "resource_type": request.resource_type,
                        "navigation": request.is_navigation_request(),
                    }
                    location = response.headers.get("location")
                    if location:
                        from urllib.parse import urljoin
                        item["redirect"] = safe_url(urljoin(request.url, location))
                    events.append(item)

        page.on("response", on_response)
        try:
            response = page.goto(UPSTREAM, wait_until="domcontentloaded", timeout=30_000)
            if response is not None:
                result["navigation"] = {"status": response.status}
        except Exception as exc:
            result["navigation"] = {"error_type": type(exc).__name__}

        try:
            page.wait_for_timeout(8_000)
            body = page.locator("body").inner_text(timeout=3_000)
        except Exception:
            body = ""
        result["unexpected_application_error"] = "Unexpected Application Error" in body
        result["not_found_text"] = "404 Not Found" in body
        result["final_url"] = safe_url(page.url)
        try:
            result["title_present"] = bool(page.title().strip())
        except Exception:
            pass
        result["responses"] = events
        try:
            result["streamlit_app_present"] = bool(page.locator(".stApp, [data-testid='stApp']").count())
        except Exception:
            result["streamlit_app_present"] = False
    finally:
        replay_context.close()

    return result

def inspect_target(browser, label: str, start_url: str, mimic_forwarded_headers: bool = False) -> dict[str, object]:
    context = browser.new_context(
        viewport={"width": 412, "height": 915},
        device_scale_factor=1,
        is_mobile=True,
        has_touch=True,
    )
    page = context.new_page()
    events: list[dict[str, object]] = []
    result: dict[str, object] = {
        "target": label,
        "start": safe_url(start_url),
        "navigation": {},
        "responses": events,
        "request_failures": [],
        "app_brand_visible": False,
        "brand_image_loaded": False,
        "unexpected_application_error": False,
        "not_found_text": False,
        "final_url": {},
        "title_present": False,
        "auth_route_reached": False,
        "mimic_forwarded_headers": mimic_forwarded_headers,
        "cookies_after_navigation": [],
        "document_response_headers": [],
        "document_shape": {},
        "resource_scripts": [],
        "resource_stylesheets": [],
        "page_error_types": [],
    }

    def on_response(response) -> None:
        request = response.request
        if request.resource_type not in ("document", "xhr", "fetch") and response.status < 300:
            return
        if len(events) >= 100:
            return
        item: dict[str, object] = {
            "request": safe_url(request.url),
            "status": response.status,
            "resource_type": request.resource_type,
            "navigation": request.is_navigation_request(),
        }
        if request.is_navigation_request():
            allowed_headers = (
                "content-type", "cache-control", "server", "vary",
                "x-frame-options", "content-security-policy", "cf-cache-status",
                "x-content-type-options", "x-powered-by",
            )
            item["response_headers"] = {
                key: response.headers[key]
                for key in allowed_headers
                if key in response.headers
            }
            result["document_response_headers"].append(item["response_headers"])
        location = response.headers.get("location")
        if location:
            base = urlsplit(request.url)
            from urllib.parse import urljoin
            item["redirect"] = safe_url(urljoin(request.url, location))
        set_cookie = response.headers.get("set-cookie", "")
        if set_cookie:
            item["set_cookie_names"] = cookie_names(set_cookie)
        events.append(item)

    def on_request_failed(request) -> None:
        if len(result["request_failures"]) < 50:
            result["request_failures"].append({
                "request": safe_url(request.url),
                "resource_type": request.resource_type,
            })

    page.on("response", on_response)
    page.on("requestfailed", on_request_failed)
    page.on("pageerror", lambda error: result["page_error_types"].append(type(error).__name__))

    if mimic_forwarded_headers:
        def add_proxy_forwarded_headers(route) -> None:
            request_url = urlsplit(route.request.url)
            headers = dict(route.request.headers)
            if request_url.hostname == UPSTREAM_HOST:
                headers["x-forwarded-host"] = UPSTREAM_HOST
                headers["x-forwarded-proto"] = "https"
                headers.pop("forwarded", None)
            route.continue_(headers=headers)
        page.route("**/*", add_proxy_forwarded_headers)

    try:
        try:
            response = page.goto(start_url, wait_until="domcontentloaded", timeout=30_000)
            if response is not None:
                result["navigation"] = {
                    "status": response.status,
                    "resource_type": response.request.resource_type,
                }
        except Exception as exc:
            # Intentionally omit exception text: browser exceptions can contain full URLs.
            result["navigation"] = {
                "error_type": type(exc).__name__,
            }

        try:
            page.locator(".st-key-council-brand img").wait_for(state="visible", timeout=15_000)
            result["app_brand_visible"] = True
            image_state = page.locator(".st-key-council-brand img").first.evaluate(
                "img => ({complete: img.complete, naturalWidth: img.naturalWidth, naturalHeight: img.naturalHeight})"
            )
            result["brand_image_loaded"] = bool(
                image_state["complete"] and image_state["naturalWidth"] > 0
            )
            result["brand_image"] = image_state
        except Exception:
            pass

        try:
            body_text = page.locator("body").inner_text(timeout=5_000)
        except Exception:
            body_text = ""
        result["unexpected_application_error"] = "Unexpected Application Error" in body_text
        result["not_found_text"] = "404 Not Found" in body_text
        result["final_url"] = safe_url(page.url)
        result["auth_route_reached"] = (
            result["final_url"]["path"] == "/-/login"
            or str(result["final_url"]["path"]).startswith("/-/auth/")
        )
        try:
            result["title_present"] = bool(page.title().strip())
        except Exception:
            pass
        if label == "worker":
            result["cookie_replay_direct_to_upstream"] = replay_worker_cookie_session(browser, context)
        try:
            result["document_shape"] = page.evaluate("""() => {
                const safe = value => {
                    try {
                        const u = new URL(value, window.location.href);
                        return {host: u.hostname, path: u.pathname || "/"};
                    } catch (_) { return {host: "", path: ""}; }
                };
                return {
                    title: document.title,
                    readyState: document.readyState,
                    bodyChildren: Array.from(document.body.children).slice(0, 20).map(e => ({
                        tag: e.tagName,
                        id: e.id || "",
                        classes: typeof e.className === "string" ? e.className.split(/\\s+/).filter(Boolean).slice(0, 8) : []
                    })),
                    streamlitApp: !!document.querySelector(".stApp, [data-testid='stApp']"),
                    streamlitMain: !!document.querySelector("[data-testid='stMain']"),
                    streamlitHeader: !!document.querySelector("[data-testid='stHeader']"),
                    reactRoot: !!document.querySelector("#root"),
                    scripts: Array.from(document.scripts).slice(0, 40).map(e => ({
                        ...safe(e.src || window.location.href),
                        type: e.type || "",
                        module: e.type === "module"
                    })),
                    stylesheets: Array.from(document.querySelectorAll("link[rel='stylesheet']")).slice(0, 40).map(e => safe(e.href))
                };
            }""")
        except Exception:
            result["document_shape"] = {}
        try:
            result["resource_scripts"] = [
                safe_url(entry["name"])
                for entry in page.evaluate("""() => performance.getEntriesByType("resource")
                    .filter(e => e.initiatorType === "script")
                    .slice(0, 60).map(e => e.name)""")
            ]
        except Exception:
            result["resource_scripts"] = []
        try:
            cookie_rows = context.cookies([
                UPSTREAM,
                WORKER,
                "https://share.streamlit.io/",
            ])
            result["cookies_after_navigation"] = [
                {
                    "name": cookie.get("name", ""),
                    "domain": cookie.get("domain", ""),
                    "path": cookie.get("path", ""),
                    "secure": cookie.get("secure", False),
                    "http_only": cookie.get("httpOnly", False),
                    "same_site": cookie.get("sameSite", ""),
                }
                for cookie in cookie_rows
            ]
        except Exception:
            result["cookies_after_navigation"] = []

        if not result["app_brand_visible"] or result["unexpected_application_error"] or result["not_found_text"]:
            page.screenshot(path=str(OUT / f"{label}-failure.png"), full_page=True)
    finally:
        context.close()

    return result


def main() -> int:
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        try:
            upstream = inspect_target(browser, "upstream", UPSTREAM)
            upstream_forwarded = inspect_target(
                browser, "upstream-forwarded", UPSTREAM, mimic_forwarded_headers=True
            )
            worker = inspect_target(browser, "worker", WORKER)
        finally:
            browser.close()

    if worker["unexpected_application_error"] or worker["not_found_text"]:
        finding = "WORKER_BROWSER_404"
    elif worker["app_brand_visible"] and worker["brand_image_loaded"]:
        finding = "WORKER_COUNCIL_BRAND_RENDERED"
    elif worker["auth_route_reached"] or upstream["auth_route_reached"]:
        finding = "AUTH_HANDOFF_REACHED_BUT_COUNCIL_NOT_RENDERED"
    elif upstream["app_brand_visible"] and not worker["app_brand_visible"]:
        finding = "WORKER_PROXY_REGRESSION"
    else:
        finding = "HOSTED_COUNCIL_CONTENT_NOT_PROVEN"

    report = {
        "schema": "ai-council-worker-live-browser-diagnostic/v1",
        "finding": finding,
        "upstream": upstream,
        "upstream_with_worker_forwarded_headers": upstream_forwarded,
        "worker": worker,
        "scope": "anonymous fresh Chromium contexts; no stored user session or credentials",
    }
    report_path = OUT / "result.json"
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "finding": finding,
        "upstream_navigation": upstream.get("navigation"),
        "upstream_final_url": upstream.get("final_url"),
        "upstream_app_brand_visible": upstream.get("app_brand_visible"),
        "upstream_unexpected_application_error": upstream.get("unexpected_application_error"),
        "upstream_forwarded_final_url": upstream_forwarded.get("final_url"),
        "upstream_forwarded_app_brand_visible": upstream_forwarded.get("app_brand_visible"),
        "upstream_forwarded_unexpected_application_error": upstream_forwarded.get("unexpected_application_error"),
        "upstream_cookie_names": [c["name"] for c in upstream.get("cookies_after_navigation", [])],
        "upstream_forwarded_cookie_names": [c["name"] for c in upstream_forwarded.get("cookies_after_navigation", [])],
        "worker_cookie_names": [c["name"] for c in worker.get("cookies_after_navigation", [])],
        "worker_navigation": worker.get("navigation"),
        "worker_final_url": worker.get("final_url"),
        "worker_app_brand_visible": worker.get("app_brand_visible"),
        "worker_brand_image_loaded": worker.get("brand_image_loaded"),
        "worker_unexpected_application_error": worker.get("unexpected_application_error"),
        "worker_not_found_text": worker.get("not_found_text"),
        "worker_auth_route_reached": worker.get("auth_route_reached"),
        "upstream_document_shape": upstream.get("document_shape"),
        "upstream_forwarded_document_shape": upstream_forwarded.get("document_shape"),
        "worker_document_shape": worker.get("document_shape"),
        "worker_cookie_replay_direct_to_upstream": worker.get("cookie_replay_direct_to_upstream"),
        "worker_page_error_types": worker.get("page_error_types"),
        "worker_cookie_replay_final_url": (worker.get("cookie_replay_direct_to_upstream") or {}).get("final_url"),
        "worker_cookie_replay_streamlit_app_present": (worker.get("cookie_replay_direct_to_upstream") or {}).get("streamlit_app_present"),
        "worker_cookie_replay_unexpected_application_error": (worker.get("cookie_replay_direct_to_upstream") or {}).get("unexpected_application_error"),
        "report": str(report_path),
    }, ensure_ascii=False, indent=2))

    if finding == "WORKER_BROWSER_404":
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
