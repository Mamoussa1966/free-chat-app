"""Phone-viewport acceptance for the real Streamlit UI and text-send flow.

Runs main.py locally with no secrets, no Auth session, or provider credentials.
The native microphone is enabled for local capture only; the single message
submission is isolated to local session state, and provider APIs/persistent
storage are unavailable.
"""
from __future__ import annotations

import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import time
from urllib.error import URLError
from urllib.parse import urlsplit
from urllib.request import urlopen

import pytest

pytest.importorskip(
    "playwright", reason="mobile browser acceptance requires Playwright Chromium"
)

ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture(scope="module")
def local_council_app(tmp_path_factory):
    """Start the production Streamlit entrypoint in a no-secrets local process."""
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]

    base_url = f"http://127.0.0.1:{port}"
    home = tmp_path_factory.mktemp("mobile-acceptance-home")
    log_path = tmp_path_factory.mktemp("mobile-acceptance") / "streamlit.log"
    env = os.environ.copy()
    env["HOME"] = str(home)
    env["USERPROFILE"] = str(home)
    env["STREAMLIT_CONFIG_DIR"] = str(home / ".streamlit")
    env["STREAMLIT_BROWSER_GATHER_USAGE_STATS"] = "false"
    env.pop("SUPABASE_AUTH_ENABLED", None)
    env.pop("SUPABASE_URL", None)
    env.pop("SUPABASE_PUBLISHABLE_KEY", None)
    # Keep the browser send test entirely offline: remove every built-in
    # provider credential and the dynamic-seat configuration before startup.
    for name in (
        "OPENAI_API_KEY", "GEMINI_API_KEY", "GOOGLE_API_KEY",
        "ANTHROPIC_API_KEY", "XAI_API_KEY", "GROK_API_KEY",
        "KIMI_API_KEY", "MOONSHOT_API_KEY", "DEEPSEEK_API_KEY",
        "GROQ_API_KEY", "GROQ_API_TOKEN", "CEREBRAS_API_KEY",
        "OPENROUTER_API_KEY", "CLOUDFLARE_API_TOKEN", "CLOUDFLARE_ACCOUNT_ID",
        "SUPABASE_ANON_KEY", "SUPABASE_SERVICE_ROLE_KEY",
        "AI_COUNCIL_EXTRA_AGENTS",
    ):
        env.pop(name, None)

    with log_path.open("w", encoding="utf-8") as log_file:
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
            stdout=log_file,
            stderr=subprocess.STDOUT,
        )
        try:
            deadline = time.monotonic() + 60
            while time.monotonic() < deadline:
                if process.poll() is not None:
                    break
                try:
                    with urlopen(f"{base_url}/_stcore/health", timeout=1) as response:
                        if response.status == 200:
                            break
                except (URLError, TimeoutError, OSError):
                    time.sleep(0.25)
            else:
                process.terminate()
                process.wait(timeout=5)
                raise RuntimeError(
                    "The local Council UI did not become healthy. "
                    f"Server log: {log_path.read_text(encoding='utf-8', errors='replace')}"
                )

            if process.poll() is not None:
                raise RuntimeError(
                    "The local Council UI exited during startup. "
                    f"Server log: {log_path.read_text(encoding='utf-8', errors='replace')}"
                )
            yield base_url
        finally:
            if process.poll() is None:
                process.terminate()
                try:
                    process.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait(timeout=5)




@pytest.fixture(scope="module")
def isolated_single_click_composer_app(tmp_path_factory):
    """Start a no-secrets local harness that tests one tap without the provider stack."""
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]

    base_url = f"http://127.0.0.1:{port}"
    home = tmp_path_factory.mktemp("single-click-composer-home")
    log_path = tmp_path_factory.mktemp("single-click-composer-log") / "streamlit.log"
    env = os.environ.copy()
    env["HOME"] = str(home)
    env["USERPROFILE"] = str(home)
    env["STREAMLIT_BROWSER_GATHER_USAGE_STATS"] = "false"
    env["STREAMLIT_CONFIG_DIR"] = str(home / ".streamlit")
    for name in (
        "OPENAI_API_KEY", "GEMINI_API_KEY", "GOOGLE_API_KEY",
        "ANTHROPIC_API_KEY", "XAI_API_KEY", "GROK_API_KEY",
        "KIMI_API_KEY", "MOONSHOT_API_KEY", "DEEPSEEK_API_KEY",
        "GROQ_API_KEY", "CLOUDFLARE_API_TOKEN", "CLOUDFLARE_ACCOUNT_ID",
        "SUPABASE_URL", "SUPABASE_PUBLISHABLE_KEY", "SUPABASE_ANON_KEY",
        "SUPABASE_SERVICE_ROLE_KEY", "SUPABASE_AUTH_ENABLED",
        "AI_COUNCIL_EXTRA_AGENTS",
    ):
        env.pop(name, None)

    with log_path.open("w", encoding="utf-8") as log_file:
        process = subprocess.Popen(
            [
                sys.executable,
                "-m",
                "streamlit",
                "run",
                str(ROOT / "tests" / "fixtures" / "composer_single_click_smoke_app.py"),
                "--server.headless=true",
                f"--server.port={port}",
                "--server.address=127.0.0.1",
                "--browser.gatherUsageStats=false",
            ],
            cwd=ROOT,
            env=env,
            stdout=log_file,
            stderr=subprocess.STDOUT,
        )
        try:
            deadline = time.monotonic() + 45
            healthy = False
            while time.monotonic() < deadline and process.poll() is None:
                try:
                    with urlopen(f"{base_url}/_stcore/health", timeout=1) as response:
                        if response.status == 200:
                            healthy = True
                            break
                except (URLError, TimeoutError, OSError):
                    time.sleep(0.25)
            if not healthy:
                detail = log_path.read_text(encoding="utf-8", errors="replace")
                raise RuntimeError(
                    "The isolated one-tap Streamlit fixture did not become healthy. "
                    f"Server log: {detail[-4000:]}"
                )
            yield base_url
        finally:
            if process.poll() is None:
                process.terminate()
                try:
                    process.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait(timeout=5)


def test_phone_touch_sends_latest_text_on_the_first_tap(isolated_single_click_composer_app):
    """A single physical-touch event sends one freshly typed payload, with no provider call."""
    from playwright.sync_api import sync_playwright

    message = "PHONE_SINGLE_TAP_QA_20270101"
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        context = browser.new_context(
            viewport={"width": 390, "height": 844},
            device_scale_factor=1,
            is_mobile=True,
            has_touch=True,
        )
        port = urlsplit(isolated_single_click_composer_app).port
        assert port is not None

        def allow_local_only(route):
            parsed = urlsplit(route.request.url)
            if (
                parsed.scheme in ("http", "https")
                and parsed.hostname in ("127.0.0.1", "localhost")
                and parsed.port == port
            ):
                route.continue_()
            else:
                route.abort()

        context.route("**/*", allow_local_only)
        page = context.new_page()
        try:
            page.goto(
                isolated_single_click_composer_app,
                wait_until="domcontentloaded",
                timeout=30_000,
            )
            composer = page.locator('textarea[aria-label="💬 رسالة المجلس"]')
            composer.wait_for(state="visible", timeout=30_000)
            send = page.get_by_role("button", name="📨 إرسال إلى المجلس")
            send.wait_for(state="visible", timeout=10_000)
            composer.fill(message)

            # No blur/click/wait is inserted between typing and the one physical-touch tap.
            send_box = send.bounding_box()
            assert send_box is not None, "Send button has no phone hit target."
            page.touchscreen.tap(
                send_box["x"] + send_box["width"] / 2,
                send_box["y"] + send_box["height"] / 2,
            )
            page.get_by_text(f"Accepted 1: {message}", exact=True).wait_for(
                state="visible",
                timeout=10_000,
            )
            accepted_marker = page.locator("#single-click-acceptance")
            assert accepted_marker.get_attribute("data-count") == "1"
            page.wait_for_timeout(500)
            assert accepted_marker.get_attribute("data-count") == "1"
            assert page.get_by_text(f"Accepted 1: {message}", exact=True).count() == 1
        finally:
            context.close()
            browser.close()





def test_production_main_accepts_a_phone_text_message_with_one_touch_and_no_models(local_council_app):
    """Exercise main.py's real Send handler once, using user-only mode to prevent provider calls."""
    from playwright.sync_api import sync_playwright

    message = "PRODUCTION_MAIN_SINGLE_TOUCH_NO_MODEL_QA_20270101"
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        context = browser.new_context(
            viewport={"width": 390, "height": 844},
            device_scale_factor=1,
            is_mobile=True,
            has_touch=True,
        )
        port = urlsplit(local_council_app).port
        assert port is not None

        def allow_local_only(route):
            parsed = urlsplit(route.request.url)
            if (
                parsed.scheme in ("http", "https")
                and parsed.hostname in ("127.0.0.1", "localhost")
                and parsed.port == port
            ):
                route.continue_()
            else:
                route.abort()

        context.route("**/*", allow_local_only)
        page = context.new_page()
        try:
            page.goto(local_council_app, wait_until="domcontentloaded", timeout=30_000)
            participant_panel = page.locator(".st-key-council-participant-panel")
            participant_panel.wait_for(state="visible", timeout=45_000)
            expander = participant_panel.locator("details")
            expander.wait_for(state="attached", timeout=10_000)
            if not expander.evaluate("(element) => element.open"):
                expander.locator("summary").tap()

            save_only = participant_panel.get_by_role(
                "checkbox",
                name="حفظ الرسالة فقط دون إرسالها إلى نموذج",
            )
            save_only.wait_for(state="visible", timeout=10_000)
            # Streamlit/React-Aria renders the input under a pointer-intercepting
            # label. Tap its visible Arabic label, then verify the actual input state.
            participant_panel.get_by_text(
                "حفظ الرسالة فقط دون إرسالها إلى نموذج",
                exact=True,
            ).tap()
            assert save_only.is_checked()
            participant_panel.get_by_text(
                "الحفظ فقط مفعّل؛ لن تُرسل الرسالة إلى أي نموذج.",
                exact=False,
            ).wait_for(state="visible", timeout=10_000)

            composer = page.locator(".st-key-council-composer-panel textarea").first
            composer.wait_for(state="visible", timeout=15_000)
            send = page.get_by_role("button", name="📨 إرسال إلى المجلس")
            send.wait_for(state="visible", timeout=10_000)
            assert send.is_enabled(), "User-only mode must enable Send without provider credentials."

            # Type into the actual production textarea and touch Send once without blurring.
            composer.fill(message)
            send_box = send.bounding_box()
            assert send_box is not None, "Production Send button has no phone hit target."
            page.touchscreen.tap(
                send_box["x"] + send_box["width"] / 2,
                send_box["y"] + send_box["height"] / 2,
            )

            history_message = page.locator(".st-key-council-history-panel").get_by_text(
                message,
                exact=True,
            )
            history_message.wait_for(state="visible", timeout=20_000)
            page.wait_for_function(
                """() => {
                    const textarea = document.querySelector(".st-key-council-composer-panel textarea");
                    return !!textarea && textarea.value === "";
                }""",
                timeout=15_000,
            )
            assert history_message.count() == 1
            assert page.get_by_text(message, exact=True).count() == 1
            assert participant_panel.get_by_text(
                "الحفظ فقط مفعّل؛ لن تُرسل الرسالة إلى أي نموذج.",
                exact=False,
            ).is_visible()
        finally:
            context.close()
            browser.close()


def _open_sidebar(page) -> None:
    sidebar = page.locator('[data-testid="stSidebar"]')
    sidebar.wait_for(state="attached", timeout=10_000)

    collapsed = sidebar.get_attribute("data-collapsed")
    if collapsed == "false":
        return

    # Streamlit 1.66 renders the collapsed mobile control as an icon-only
    # header hit target; its accessible label/test-id differs across builds.
    # The control occupies the fixed top-left corner at phone widths.
    page.mouse.click(30, 30)
    page.wait_for_function(
        """() => {
            const element = document.querySelector('[data-testid="stSidebar"]');
            return !!element && element.getAttribute("data-collapsed") === "false";
        }""",
        timeout=10_000,
    )
    assert sidebar.locator("button").count() > 0, "Sidebar opened without interactive controls"


def _close_sidebar(page) -> None:
    sidebar = page.locator('[data-testid="stSidebar"]')
    sidebar.wait_for(state="attached", timeout=10_000)
    if sidebar.get_attribute("data-collapsed") != "false":
        return

    # Reuse Streamlit's accessible collapse control rather than guessing
    # pointer coordinates; the sidebar is positioned below the fixed artwork.
    sidebar.hover()
    collapse_button = page.get_by_test_id("stSidebarCollapseButton").get_by_role(
        "button", name="Collapse sidebar"
    )
    collapse_button.click()
    page.wait_for_function(
        """() => {
            const element = document.querySelector('[data-testid="stSidebar"]');
            return !!element && element.getAttribute("data-collapsed") === "true";
        }""",
        timeout=10_000,
    )


def test_real_council_sidebar_order_new_chat_and_phone_layout(local_council_app):
    from playwright.sync_api import sync_playwright

    artifact_dir = ROOT / "artifacts" / "mobile-acceptance"
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        context = browser.new_context(
            viewport={"width": 390, "height": 844},
            device_scale_factor=1,
            is_mobile=True,
            has_touch=True,
        )
        context.grant_permissions(["clipboard-read", "clipboard-write"], origin=local_council_app)
        page = context.new_page()
        try:
            page.goto(local_council_app, wait_until="domcontentloaded", timeout=30_000)
            brand = page.locator(".st-key-council-brand")
            brand.wait_for(state="visible", timeout=45_000)
            brand_mark = brand.locator("img").first
            brand_mark.wait_for(state="visible", timeout=10_000)
            # Verify the actual browser media response, not just the source contract.
            logo_src = brand_mark.get_attribute("src")
            assert logo_src, "Council brand image has no browser media URL."
            logo_response = context.request.get(logo_src, timeout=10_000)
            assert logo_response.ok, {
                "status": logo_response.status,
                "url": logo_src,
            }
            logo_content_type = str(logo_response.headers.get("content-type") or "").lower()
            logo_response_bytes = logo_response.body()
            assert "image/jpeg" in logo_content_type, {
                "content_type": logo_content_type,
            }
            canonical_png_bytes = (ROOT / "ai_council_brand.png").stat().st_size
            assert 0 < len(logo_response_bytes) < canonical_png_bytes * 0.25, {
                "content_type": logo_content_type,
                "rendered_bytes": len(logo_response_bytes),
                "canonical_png_bytes": canonical_png_bytes,
            }
            assert logo_response_bytes[:3] == bytes((0xFF, 0xD8, 0xFF)), "Brand media is not a JPEG stream."
            print(
                "COUNCIL_BRAND_WEB_MEDIA=PASS "
                f"bytes={len(logo_response_bytes)} content_type={logo_content_type}"
            )
            mark_box = brand_mark.bounding_box()
            assert mark_box, "Approved full-width Council artwork has no visible box."
            artwork_metrics = brand_mark.evaluate(
                """element => {
                    const rect = element.getBoundingClientRect();
                    const style = window.getComputedStyle(element);
                    return {
                        complete: element.complete,
                        naturalWidth: element.naturalWidth,
                        naturalHeight: element.naturalHeight,
                        renderedWidth: rect.width,
                        renderedHeight: rect.height,
                        left: rect.left,
                        right: rect.right,
                        viewportWidth: window.innerWidth,
                        devicePixelRatio: window.devicePixelRatio,
                        opacity: Number(style.opacity),
                        filter: style.filter,
                        aspectRatio: rect.width / rect.height
                    };
                }"""
            )
            assert artwork_metrics["complete"], artwork_metrics
            assert artwork_metrics["naturalWidth"] >= artwork_metrics["renderedWidth"] * artwork_metrics["devicePixelRatio"], artwork_metrics
            assert artwork_metrics["naturalHeight"] >= artwork_metrics["renderedHeight"] * artwork_metrics["devicePixelRatio"], artwork_metrics
            assert artwork_metrics["renderedWidth"] >= artwork_metrics["viewportWidth"] - 2, artwork_metrics
            assert abs(artwork_metrics["left"]) <= 1, artwork_metrics
            assert abs(artwork_metrics["right"] - artwork_metrics["viewportWidth"]) <= 1, artwork_metrics
            assert 1.40 <= artwork_metrics["aspectRatio"] <= 1.60, artwork_metrics
            assert artwork_metrics["renderedHeight"] >= 220, artwork_metrics
            assert artwork_metrics["opacity"] >= 0.99, artwork_metrics
            assert artwork_metrics["filter"] == "none", artwork_metrics

            # The logo has zero outer margin/padding and remains pinned while page content scrolls.
            brand_layout = page.evaluate(
                """() => {
                    const brand = document.querySelector(".st-key-council-brand");
                    const wrapper = document.querySelector(
                        'div[data-testid="stLayoutWrapper"]:has(> .st-key-council-brand)'
                    );
                    if (!brand || !wrapper) return null;
                    const style = window.getComputedStyle(brand);
                    const wrapperStyle = window.getComputedStyle(wrapper);
                    const rect = brand.getBoundingClientRect();
                    return {
                        position: style.position,
                        top: parseFloat(style.top),
                        marginTop: parseFloat(style.marginTop),
                        paddingTop: parseFloat(style.paddingTop),
                        wrapperPaddingTop: parseFloat(wrapperStyle.paddingTop),
                        wrapperMarginTop: parseFloat(wrapperStyle.marginTop),
                        fixedTop: rect.top,
                        fixedBottom: rect.bottom
                    };
                }"""
            )
            assert brand_layout is not None, brand_layout
            assert brand_layout["position"] == "fixed", brand_layout
            assert abs(brand_layout["top"]) <= 1, brand_layout
            assert brand_layout["marginTop"] == 0, brand_layout
            assert brand_layout["paddingTop"] == 0, brand_layout
            assert brand_layout["wrapperPaddingTop"] == 0, brand_layout
            assert brand_layout["wrapperMarginTop"] == 0, brand_layout
            page.mouse.wheel(0, 320)
            page.wait_for_timeout(150)
            pinned_top_after_scroll = brand_mark.evaluate(
                "element => element.getBoundingClientRect().top"
            )
            assert abs(pinned_top_after_scroll - brand_layout["fixedTop"]) <= 1, {
                "before": brand_layout["fixedTop"],
                "after": pinned_top_after_scroll,
            }
            page.evaluate("window.scrollTo(0, 0)")
            page.wait_for_timeout(100)
            print("COUNCIL_BRAND_FIXED_ZERO_OUTER_SPACING=PASS")

            # The user-facing room must expose the new visual treatment, not only a
            # source revision marker. Check the rendered styles at a real phone viewport.
            intro = page.locator(".st-key-council-room-intro")
            assert intro.is_visible()
            badge_placement = page.evaluate(
                """() => {
                    const frame = document.querySelector(".st-key-council-room-intro");
                    const topLine = frame && frame.querySelector(".council-room-topline");
                    const badge = topLine && topLine.querySelector(".council-version-badge");
                    const eyebrow = topLine && topLine.querySelector(".council-room-eyebrow");
                    const oldLogoBadge = document.querySelector(
                        ".st-key-council-brand .council-version-badge"
                    );
                    if (!frame || !topLine || !badge || !eyebrow) return null;
                    const frameRect = frame.getBoundingClientRect();
                    const rowRect = topLine.getBoundingClientRect();
                    const badgeRect = badge.getBoundingClientRect();
                    const eyebrowRect = eyebrow.getBoundingClientRect();
                    return {
                        badgeText: badge.textContent.trim(),
                        badgePosition: window.getComputedStyle(badge).position,
                        badgeCenterX: (badgeRect.left + badgeRect.right) / 2,
                        frameCenterX: (frameRect.left + frameRect.right) / 2,
                        badgeCenterY: (badgeRect.top + badgeRect.bottom) / 2,
                        badgeHeight: badgeRect.height,
                        eyebrowHeight: eyebrowRect.height,
                        rowHeight: rowRect.height,
                        badgeBackgroundImage: window.getComputedStyle(badge).backgroundImage,
                        rowTop: rowRect.top,
                        eyebrowCenterY: (eyebrowRect.top + eyebrowRect.bottom) / 2,
                        badgeInsideFrame: badgeRect.left >= frameRect.left &&
                            badgeRect.right <= frameRect.right &&
                            badgeRect.top >= frameRect.top &&
                            badgeRect.bottom <= frameRect.bottom,
                        badgeOnRight: (badgeRect.left + badgeRect.right) / 2 >
                            (frameRect.left + frameRect.right) / 2,
                        sameTopRow: Math.abs(
                            ((badgeRect.top + badgeRect.bottom) / 2) -
                            ((eyebrowRect.top + eyebrowRect.bottom) / 2)
                        ) <= 2,
                        oldLogoBadgeCount: oldLogoBadge ? 1 : 0
                    };
                }"""
            )
            assert badge_placement is not None, badge_placement
            assert badge_placement["badgeText"].startswith("الإصدار "), badge_placement
            assert badge_placement["badgePosition"] == "static", badge_placement
            assert badge_placement["badgeInsideFrame"], badge_placement
            assert badge_placement["badgeOnRight"], badge_placement
            assert badge_placement["sameTopRow"], badge_placement
            assert abs(badge_placement["badgeHeight"] - badge_placement["eyebrowHeight"]) <= 1, badge_placement
            assert abs(badge_placement["rowHeight"] - badge_placement["eyebrowHeight"]) <= 1, badge_placement
            assert "linear-gradient" in badge_placement["badgeBackgroundImage"], badge_placement
            assert badge_placement["oldLogoBadgeCount"] == 0, badge_placement
            print(f"COUNCIL_VERSION_BADGE_FIRST_FRAME_RIGHT=PASS {badge_placement}")
            spacer_clearance = page.evaluate(
                """() => {
                    const wrapper = document.querySelector(
                        'div[data-testid="stLayoutWrapper"]:has(> .st-key-council-brand)'
                    );
                    const image = document.querySelector(".st-key-council-brand img");
                    const brand = document.querySelector(".st-key-council-brand");
                    const intro = document.querySelector(".st-key-council-room-intro");
                    if (!wrapper || !image || !brand || !intro) return null;
                    const imageRect = image.getBoundingClientRect();
                    const brandRect = brand.getBoundingClientRect();
                    const brandStyle = window.getComputedStyle(brand);
                    const introRect = intro.getBoundingClientRect();
                    const reserved = parseFloat(
                        window.getComputedStyle(wrapper, "::before").height
                    );
                    return {
                        imageHeight: imageRect.height,
                        imageBottom: imageRect.bottom,
                        brandHeight: brandRect.height,
                        brandBottom: brandRect.bottom,
                        brandImageBottomDelta: brandRect.bottom - imageRect.bottom,
                        brandBackground: brandStyle.backgroundColor,
                        brandOverflow: brandStyle.overflow,
                        reservedSpacerHeight: reserved,
                        introTop: introRect.top,
                        reservedExtra: reserved - imageRect.height,
                        visibleClearance: introRect.top - imageRect.bottom
                    };
                }"""
            )
            assert spacer_clearance is not None, spacer_clearance
            assert abs(spacer_clearance["brandHeight"] - spacer_clearance["imageHeight"]) <= 1, spacer_clearance
            assert abs(spacer_clearance["brandImageBottomDelta"]) <= 1, spacer_clearance
            assert spacer_clearance["brandBackground"] == "rgba(0, 0, 0, 0)", spacer_clearance
            assert spacer_clearance["brandOverflow"] == "hidden", spacer_clearance
            assert abs(spacer_clearance["reservedExtra"] - 10) <= 1, spacer_clearance
            assert spacer_clearance["visibleClearance"] >= 9, spacer_clearance
            assert spacer_clearance["visibleClearance"] <= 12, spacer_clearance
            print(f"COUNCIL_MOBILE_LOGO_FRAME_CLEARANCE=PASS {spacer_clearance}")
            page.wait_for_function(
                """() => {
                    const report = window.__aiCouncilStartupTelemetry;
                    return Boolean(
                        report &&
                        report.schema === "ai-council-browser-startup-telemetry/v5" &&
                        report.app_shell_marker_status !== "PENDING" &&
                        report.room_title_status !== "PENDING" &&
                        [
                            "history_panel_status",
                            "participant_panel_status",
                            "advanced_panel_status",
                            "composer_panel_status",
                            "composer_textarea_status",
                            "composer_native_textarea_status",
                            "composer_send_button_status",
                            "composer_visible_status"
                        ].every((key) => report[key] !== "PENDING")
                    );
                }""",
                timeout=15_000,
            )
            browser_telemetry = page.evaluate("() => window.__aiCouncilStartupTelemetry")
            expected_browser_fields = {
                "schema",
                "navigation_time_origin_epoch_ms",
                "page_response_start_ms",
                "dom_content_loaded_ms",
                "load_event_end_ms",
                "first_contentful_paint_ms",
                "observer_started_after_navigation_ms",
                "app_shell_marker_status",
                "app_shell_marker_observed_after_navigation_ms",
                "room_title_status",
                "room_title_observed_after_navigation_ms",
                "history_panel_status",
                "history_panel_resolved_after_navigation_ms",
                "participant_panel_status",
                "participant_panel_observed_after_navigation_ms",
                "advanced_panel_status",
                "advanced_panel_observed_after_navigation_ms",
                "composer_panel_status",
                "composer_panel_observed_after_navigation_ms",
                "composer_textarea_status",
                "composer_textarea_observed_after_navigation_ms",
                "composer_native_textarea_status",
                "composer_native_textarea_observed_after_navigation_ms",
                "composer_send_button_status",
                "composer_send_button_observed_after_navigation_ms",
                "composer_visible_status",
                "composer_visible_after_navigation_ms",
                "composer_panel_dom_inserted_after_navigation_ms",
                "composer_textarea_widget_dom_inserted_after_navigation_ms",
                "composer_native_textarea_dom_inserted_after_navigation_ms",
                "composer_send_button_dom_inserted_after_navigation_ms",
                "long_task_observer_status",
                "long_task_entry_count",
                "long_task_total_duration_ms",
                "long_task_max_duration_ms",
                "long_task_entries_truncated",
                "long_animation_frame_telemetry",
            }
            assert set(browser_telemetry) == expected_browser_fields, browser_telemetry
            assert browser_telemetry["schema"] == "ai-council-browser-startup-telemetry/v5"
            loaf_telemetry = browser_telemetry["long_animation_frame_telemetry"]
            expected_loaf_fields = {
                "schema",
                "observer_status",
                "entry_count",
                "total_duration_ms",
                "max_duration_ms",
                "total_blocking_duration_ms",
                "pre_render_phase_total_ms",
                "render_phase_total_ms",
                "script_entry_count",
                "script_duration_total_ms",
                "script_max_duration_ms",
                "script_forced_style_layout_total_ms",
                "script_entries_truncated",
                "script_invoker_type_counts",
                "script_duration_by_invoker_type_ms",
                "script_window_attribution_counts",
            }
            assert set(loaf_telemetry) == expected_loaf_fields, loaf_telemetry
            assert loaf_telemetry["schema"] == "ai-council-long-animation-frame-telemetry/v1"
            assert loaf_telemetry["observer_status"] in {"OBSERVING", "COMPLETE", "UNSUPPORTED"}
            for key in ("entry_count", "script_entry_count"):
                value = loaf_telemetry[key]
                assert isinstance(value, int) and not isinstance(value, bool) and value >= 0, loaf_telemetry
            for key in (
                "total_duration_ms",
                "max_duration_ms",
                "total_blocking_duration_ms",
                "pre_render_phase_total_ms",
                "render_phase_total_ms",
                "script_duration_total_ms",
                "script_max_duration_ms",
                "script_forced_style_layout_total_ms",
            ):
                value = loaf_telemetry[key]
                assert isinstance(value, (int, float)) and not isinstance(value, bool) and value >= 0, loaf_telemetry
            assert isinstance(loaf_telemetry["script_entries_truncated"], bool)
            expected_invoker_keys = {
                "event_listener", "user_callback", "resolve_promise", "reject_promise",
                "classic_script", "module_script", "unknown",
            }
            expected_window_keys = {"self", "ancestor", "descendant", "same_page", "other", "unknown"}
            assert set(loaf_telemetry["script_invoker_type_counts"]) == expected_invoker_keys
            assert set(loaf_telemetry["script_duration_by_invoker_type_ms"]) == expected_invoker_keys
            assert set(loaf_telemetry["script_window_attribution_counts"]) == expected_window_keys
            for bucket_map in (
                loaf_telemetry["script_invoker_type_counts"],
                loaf_telemetry["script_window_attribution_counts"],
            ):
                assert all(
                    isinstance(value, int) and not isinstance(value, bool) and value >= 0
                    for value in bucket_map.values()
                ), loaf_telemetry
            assert all(
                isinstance(value, (int, float)) and not isinstance(value, bool) and value >= 0
                for value in loaf_telemetry["script_duration_by_invoker_type_ms"].values()
            ), loaf_telemetry
            for inserted_key, visible_key in (
                ("composer_panel_dom_inserted_after_navigation_ms", "composer_panel_observed_after_navigation_ms"),
                ("composer_textarea_widget_dom_inserted_after_navigation_ms", "composer_textarea_observed_after_navigation_ms"),
                ("composer_native_textarea_dom_inserted_after_navigation_ms", "composer_native_textarea_observed_after_navigation_ms"),
                ("composer_send_button_dom_inserted_after_navigation_ms", "composer_send_button_observed_after_navigation_ms"),
            ):
                inserted_at = browser_telemetry[inserted_key]
                visible_at = browser_telemetry[visible_key]
                assert isinstance(inserted_at, (int, float)), browser_telemetry
                assert isinstance(visible_at, (int, float)), browser_telemetry
                assert inserted_at <= visible_at, browser_telemetry
            assert browser_telemetry["long_task_observer_status"] in {"OBSERVING", "COMPLETE", "UNSUPPORTED"}
            assert isinstance(browser_telemetry["long_task_entry_count"], int)
            assert isinstance(browser_telemetry["long_task_entries_truncated"], bool)
            assert browser_telemetry["app_shell_marker_status"] in {
                "PRESENT_AT_OBSERVER_START",
                "OBSERVED_AFTER_OBSERVER",
            }, browser_telemetry
            assert browser_telemetry["room_title_status"] in {
                "PRESENT_AT_OBSERVER_START",
                "OBSERVED_AFTER_OBSERVER",
            }, browser_telemetry
            history_timeline_is_visible = page.evaluate(
                """() => {
                    const timeline = document.querySelector(
                        ".st-key-council-history-panel [data-testid='stExpander']"
                    );
                    return !!timeline && timeline.getClientRects().length > 0;
                }"""
            )
            if history_timeline_is_visible:
                assert browser_telemetry["history_panel_status"] in {
                    "PRESENT_AT_OBSERVER_START",
                    "OBSERVED_AFTER_OBSERVER",
                }, browser_telemetry
            else:
                assert browser_telemetry["history_panel_status"] == "NOT_RENDERED", browser_telemetry

            for milestone in (
                "history_panel_status",
                "participant_panel_status",
                "advanced_panel_status",
                "composer_panel_status",
                "composer_textarea_status",
                "composer_native_textarea_status",
                "composer_send_button_status",
                "composer_visible_status",
            ):
                allowed_statuses = {"PRESENT_AT_OBSERVER_START", "OBSERVED_AFTER_OBSERVER"}
                if milestone == "history_panel_status":
                    allowed_statuses.add("NOT_RENDERED")
                assert browser_telemetry[milestone] in allowed_statuses, browser_telemetry
            assert browser_telemetry["navigation_time_origin_epoch_ms"] > 0
            assert browser_telemetry["observer_started_after_navigation_ms"] >= 0
            assert browser_telemetry["app_shell_marker_observed_after_navigation_ms"] >= 0
            assert browser_telemetry["room_title_observed_after_navigation_ms"] >= 0
            for timing_field in (
                "history_panel_resolved_after_navigation_ms",
                "participant_panel_observed_after_navigation_ms",
                "advanced_panel_observed_after_navigation_ms",
                "composer_panel_observed_after_navigation_ms",
                "composer_textarea_observed_after_navigation_ms",
                "composer_native_textarea_observed_after_navigation_ms",
                "composer_send_button_observed_after_navigation_ms",
                "page_response_start_ms",
                "dom_content_loaded_ms",
                "load_event_end_ms",
                "first_contentful_paint_ms",
            ):
                value = browser_telemetry[timing_field]
                assert value is None or value >= 0, browser_telemetry
            assert browser_telemetry["room_title_observed_after_navigation_ms"] >= (
                browser_telemetry["app_shell_marker_observed_after_navigation_ms"]
            ), browser_telemetry
            assert browser_telemetry["history_panel_resolved_after_navigation_ms"] >= (
                browser_telemetry["room_title_observed_after_navigation_ms"]
            ), browser_telemetry
            assert browser_telemetry["participant_panel_observed_after_navigation_ms"] >= (
                browser_telemetry["history_panel_resolved_after_navigation_ms"]
            ), browser_telemetry
            assert browser_telemetry["advanced_panel_observed_after_navigation_ms"] >= (
                browser_telemetry["participant_panel_observed_after_navigation_ms"]
            ), browser_telemetry
            assert browser_telemetry["composer_panel_observed_after_navigation_ms"] >= (
                browser_telemetry["advanced_panel_observed_after_navigation_ms"]
            ), browser_telemetry
            assert browser_telemetry["composer_textarea_observed_after_navigation_ms"] >= (
                browser_telemetry["composer_panel_observed_after_navigation_ms"]
            ), browser_telemetry
            assert browser_telemetry["composer_native_textarea_observed_after_navigation_ms"] >= (
                browser_telemetry["composer_textarea_observed_after_navigation_ms"]
            ), browser_telemetry
            assert browser_telemetry["composer_send_button_observed_after_navigation_ms"] >= (
                browser_telemetry["composer_panel_observed_after_navigation_ms"]
            ), browser_telemetry
            assert browser_telemetry["composer_visible_after_navigation_ms"] >= max(
                browser_telemetry["composer_native_textarea_observed_after_navigation_ms"],
                browser_telemetry["composer_send_button_observed_after_navigation_ms"],
            ), browser_telemetry
            advanced_controls_precede_composer = page.evaluate(
                """() => {
                    const composer = document.querySelector(".st-key-council-composer-panel");
                    const advanced = document.querySelector(".st-key-council-advanced-panel");
                    return Boolean(
                        composer && advanced &&
                        (advanced.compareDocumentPosition(composer) & Node.DOCUMENT_POSITION_FOLLOWING)
                    );
                }"""
            )
            assert advanced_controls_precede_composer, "Optional advanced controls must precede the primary composer."
            assert intro.locator(".council-room-eyebrow").inner_text() == (
                "AI COUNCIL · مساحة عمل ذكية"
            )
            intro_style = page.evaluate(
                """() => {
                    const node = document.querySelector(".st-key-council-room-intro");
                    if (!node) return null;
                    const style = window.getComputedStyle(node);
                    return {
                        radius: parseFloat(style.borderTopLeftRadius),
                        backgroundImage: style.backgroundImage,
                        paddingTop: parseFloat(style.paddingTop)
                    };
                }"""
            )
            assert intro_style is not None, intro_style
            assert intro_style["radius"] >= 18, intro_style
            assert intro_style["backgroundImage"] != "none", intro_style
            assert intro_style["paddingTop"] >= 7.5, intro_style

            composer_panel = page.locator(".st-key-council-composer-panel")
            assert composer_panel.is_visible()
            composer_panel_style = page.evaluate(
                """() => {
                    const node = document.querySelector(".st-key-council-composer-panel");
                    if (!node) return null;
                    const style = window.getComputedStyle(node);
                    return {
                        radius: parseFloat(style.borderTopLeftRadius),
                        backgroundImage: style.backgroundImage,
                        borderWidth: parseFloat(style.borderTopWidth)
                    };
                }"""
            )
            assert composer_panel_style is not None, composer_panel_style
            assert composer_panel_style["radius"] >= 16, composer_panel_style
            assert composer_panel_style["backgroundImage"] != "none", composer_panel_style
            assert composer_panel_style["borderWidth"] >= 1, composer_panel_style

            # A real multi-line help tooltip must expose every line at phone width.
            # This is the shared Streamlit tooltip surface used by the app's help icons.
            tooltip_trigger = page.locator(
                ".st-key-council-composer-textarea-shell [data-testid='stTooltipHoverTarget']"
            ).first
            tooltip_trigger.wait_for(state="visible", timeout=10_000)
            tooltip_trigger.click()
            tooltip = page.locator('[data-testid="stTooltipContent"]').last
            tooltip.wait_for(state="visible", timeout=5_000)
            expected_help = "الحد الأقصى 20,000 حرف. يعرض العداد المدمج عدد الأحرف أثناء الكتابة."
            tooltip_metrics = tooltip.evaluate(
                """element => {
                    const content = element.querySelector("p") || element;
                    const scrollContainer = element.matches('[role="tooltip"]')
                        ? element
                        : (element.closest('[role="tooltip"]') || element);
                    const rect = element.getBoundingClientRect();
                    const scrollRect = scrollContainer.getBoundingClientRect();
                    const contentRect = content.getBoundingClientRect();
                    const contentStyle = getComputedStyle(content);
                    const tooltipStyle = getComputedStyle(scrollContainer);
                    return {
                        text: element.innerText || element.textContent || "",
                        left: rect.left,
                        right: rect.right,
                        top: rect.top,
                        bottom: rect.bottom,
                        width: rect.width,
                        height: rect.height,
                        scrollLeft: scrollRect.left,
                        scrollRight: scrollRect.right,
                        scrollTop: scrollRect.top,
                        scrollBottom: scrollRect.bottom,
                        viewportWidth: window.innerWidth,
                        viewportHeight: window.innerHeight,
                        contentHeight: contentRect.height,
                        lineHeight: parseFloat(contentStyle.lineHeight) || 0,
                        contentScrollHeight: content.scrollHeight,
                        contentClientHeight: content.clientHeight,
                        tooltipScrollHeight: scrollContainer.scrollHeight,
                        tooltipClientHeight: scrollContainer.clientHeight,
                        overflowY: tooltipStyle.overflowY,
                        maxHeight: tooltipStyle.maxHeight
                    };
                }"""
            )
            assert expected_help in tooltip_metrics["text"], tooltip_metrics
            assert tooltip_metrics["right"] <= tooltip_metrics["viewportWidth"] + 1, tooltip_metrics
            assert tooltip_metrics["left"] >= -1, tooltip_metrics
            assert tooltip_metrics["top"] >= -1, tooltip_metrics
            assert tooltip_metrics["bottom"] <= tooltip_metrics["viewportHeight"] + 1, tooltip_metrics
            assert tooltip_metrics["width"] <= tooltip_metrics["viewportWidth"] - 1, tooltip_metrics
            assert tooltip_metrics["scrollLeft"] >= -1, tooltip_metrics
            assert tooltip_metrics["scrollRight"] <= tooltip_metrics["viewportWidth"] + 1, tooltip_metrics
            assert tooltip_metrics["scrollTop"] >= -1, tooltip_metrics
            assert tooltip_metrics["scrollBottom"] <= tooltip_metrics["viewportHeight"] + 1, tooltip_metrics
            assert tooltip_metrics["contentHeight"] > tooltip_metrics["lineHeight"] * 1.2, tooltip_metrics
            assert tooltip_metrics["contentScrollHeight"] <= tooltip_metrics["contentClientHeight"] + 1, tooltip_metrics
            assert tooltip_metrics["overflowY"] in {"auto", "scroll"}, tooltip_metrics
            page.mouse.move(5, 5)
            page.wait_for_timeout(120)
            # Let the first native help bubble finish its five-second lifetime
            # before opening a different help target in the same Streamlit portal.
            page.wait_for_timeout(5_250)
            assert not tooltip.is_visible(), "The initial composer help bubble should auto-dismiss."

            # Every question-mark control in both target sections must expose full text.
            participant_panel = page.locator(".st-key-council-participant-panel")
            participant_panel.locator("[data-testid='stExpander'] summary").click()
            advanced_panel = page.locator(".st-key-council-advanced-panel")
            advanced_panel.locator("[data-testid='stExpander'] summary").click()

            # The entire document and both option panels must remain horizontally
            # contained at phone width. Check the actual Streamlit stColumn nodes,
            # not only help text portals, so a row cannot silently widen the page.
            mobile_layout_metrics = page.evaluate(
                """() => {
                    const viewportWidth = window.innerWidth;
                    const root = document.documentElement;
                    const body = document.body;
                    const failures = [];
                    const rectOf = element => {
                        const rect = element.getBoundingClientRect();
                        return {
                            left: rect.left,
                            right: rect.right,
                            width: rect.width,
                            scrollWidth: element.scrollWidth,
                            clientWidth: element.clientWidth
                        };
                    };
                    if (root.scrollWidth > root.clientWidth + 1) {
                        failures.push({kind: "document-horizontal-overflow", ...rectOf(root)});
                    }
                    if (body.scrollWidth > body.clientWidth + 1) {
                        failures.push({kind: "body-horizontal-overflow", ...rectOf(body)});
                    }

                    for (const selector of [
                        ".st-key-council-participant-panel",
                        ".st-key-council-advanced-panel"
                    ]) {
                        const panel = document.querySelector(selector);
                        if (!panel) {
                            failures.push({kind: "missing-panel", selector});
                            continue;
                        }
                        const panelRect = panel.getBoundingClientRect();
                        const panelBounds = rectOf(panel);
                        if (panelRect.left < -1 || panelRect.right > viewportWidth + 1) {
                            failures.push({kind: "panel-outside-viewport", selector, ...panelBounds});
                        }
                        if (panel.scrollWidth > panel.clientWidth + 1) {
                            failures.push({kind: "panel-internal-overflow", selector, ...panelBounds});
                        }

                        const rows = panel.querySelectorAll("[class*='st-key-council-help-row-']");
                        for (const row of rows) {
                            const rowRect = row.getBoundingClientRect();
                            const rowBounds = rectOf(row);
                            if (rowRect.left < panelRect.left - 1 ||
                                rowRect.right > panelRect.right + 1) {
                                failures.push({kind: "help-row-outside-panel", ...rowBounds});
                            }
                            if (row.scrollWidth > row.clientWidth + 1) {
                                failures.push({kind: "help-row-internal-overflow", ...rowBounds});
                            }

                            const horizontal = row.querySelector("[data-testid='stHorizontalBlock']");
                            if (!horizontal) {
                                failures.push({kind: "missing-help-row-horizontal-block"});
                                continue;
                            }
                            const horizontalRect = horizontal.getBoundingClientRect();
                            if (horizontalRect.left < rowRect.left - 1 ||
                                horizontalRect.right > rowRect.right + 1) {
                                failures.push({
                                    kind: "horizontal-block-outside-row",
                                    ...rectOf(horizontal)
                                });
                            }

                            const columns = [...horizontal.querySelectorAll(":scope > [data-testid='stColumn']")];
                            if (columns.length !== 2) {
                                failures.push({kind: "unexpected-help-column-count", count: columns.length});
                            }
                            for (const column of columns) {
                                const columnRect = column.getBoundingClientRect();
                                if (columnRect.left < horizontalRect.left - 1 ||
                                    columnRect.right > horizontalRect.right + 1) {
                                    failures.push({
                                        kind: "help-column-outside-row",
                                        ...rectOf(column)
                                    });
                                }
                            }

                            for (const label of row.querySelectorAll(
                                ".council-help-control-label, [data-testid='stCheckbox'] label"
                            )) {
                                const labelRect = label.getBoundingClientRect();
                                if (labelRect.left < rowRect.left - 1 ||
                                    labelRect.right > rowRect.right + 1) {
                                    failures.push({
                                        kind: "help-label-outside-row",
                                        ...rectOf(label)
                                    });
                                }
                            }
                        }

                        for (const widget of panel.querySelectorAll(
                            "[data-testid='stSelectbox'], [data-testid='stMultiSelect']"
                        )) {
                            const widgetRect = widget.getBoundingClientRect();
                            if (widgetRect.left < panelRect.left - 1 ||
                                widgetRect.right > panelRect.right + 1) {
                                failures.push({
                                    kind: "selection-widget-outside-panel",
                                    ...rectOf(widget)
                                });
                            }
                        }
                    }
                    return {
                        viewportWidth,
                        documentScrollWidth: root.scrollWidth,
                        documentClientWidth: root.clientWidth,
                        bodyScrollWidth: body.scrollWidth,
                        bodyClientWidth: body.clientWidth,
                        failures
                    };
                }"""
            )
            assert mobile_layout_metrics["documentScrollWidth"] <= (
                mobile_layout_metrics["documentClientWidth"] + 1
            ), mobile_layout_metrics
            assert mobile_layout_metrics["bodyScrollWidth"] <= (
                mobile_layout_metrics["bodyClientWidth"] + 1
            ), mobile_layout_metrics
            assert mobile_layout_metrics["failures"] == [], mobile_layout_metrics
            print("COUNCIL_MOBILE_PANEL_AND_DOCUMENT_WIDTH_CONTAINMENT=PASS")

            help_cases = [
                (
                    participant_panel,
                    "participant-transcriber",
                    "اختر النموذج الذي يحوّل التسجيل الصوتي إلى نص. "
                    "هذا الاختيار متزامن مع القائمة الموجودة بجوار زر التسجيل.",
                    True,
                ),
                (
                    participant_panel,
                    "participant-save-only",
                    "يحفظ رسالتك في سجل المحادثة دون إرسالها لأي نموذج.",
                    False,
                ),
                (
                    participant_panel,
                    "participant-model-selection",
                    "لن يُرسل أي طلب إلا إلى النماذج التي تختارها صراحةً.",
                    False,
                ),
                (
                    advanced_panel,
                    "advanced-two-provider",
                    "خيار تقني للاختبار فقط؛ لا يغير قائمة المشاركين ولا يختار أي نموذج تلقائيًا.",
                    False,
                ),
                (
                    advanced_panel,
                    "advanced-chairman",
                    "يرسل التطبيق الطلب مرة واحدة إلى كل مشارك مختار، ثم يستخدم رئيس المجلس "
                    "مزوّدًا مؤهلًا مختلفًا عن جميع المشاركين في استدعاء توليف واحد. لا توجد "
                    "جولة مراجعة ثانية أو إعادة استدعاء للمشاركين أو انتقال تلقائي إلى مزوّد "
                    "آخر أو بديل مدفوع أو Local Engine.",
                    True,
                ),
            ]

            for help_panel, help_key, expected_help_text, must_be_multiline in help_cases:
                help_button = help_panel.locator(
                    f".st-key-council-help-trigger-{help_key} button"
                )
                # The provider-selection multiselect is only rendered when an eligible
                # participant is configured. This local no-secret fixture has none.
                if help_key == "participant-model-selection" and help_button.count() == 0:
                    continue
                assert help_button.count() == 1, help_key
                row = help_panel.locator(f".st-key-council-help-row-{help_key}")
                assert row.count() == 1, help_key
                marker_bounds = help_button.bounding_box()
                row_bounds = row.bounding_box()
                assert marker_bounds is not None and row_bounds is not None, help_key
                assert 14 <= marker_bounds["width"] <= 18, (help_key, marker_bounds)
                assert 14 <= marker_bounds["height"] <= 18, (help_key, marker_bounds)
                assert marker_bounds["x"] + marker_bounds["width"] >= (
                    row_bounds["x"] + row_bounds["width"] - 24
                ), (help_key, marker_bounds, row_bounds)
                row_label = row.locator(
                    ".council-help-control-label, [data-testid='stCheckbox'] label"
                )
                assert row_label.count() == 1, help_key
                row_label_bounds = row_label.bounding_box()
                assert row_label_bounds is not None, help_key
                marker_center_y = marker_bounds["y"] + marker_bounds["height"] / 2
                assert row_label_bounds["y"] - 2 <= marker_center_y <= (
                    row_label_bounds["y"] + min(24, row_label_bounds["height"])
                ), (help_key, marker_bounds, row_label_bounds)

                # Native checkbox order must remain: square first, Arabic text
                # immediately to its right, while the help marker stays farther right.
                checkbox_root_for_row = row.locator("[data-testid='stCheckbox']")
                if checkbox_root_for_row.count():
                    checkbox_label_for_row = checkbox_root_for_row.locator("label")
                    checkbox_frame_for_row = checkbox_label_for_row.locator(
                        ":scope > div:first-of-type"
                    )
                    checkbox_text_for_row = checkbox_label_for_row.locator(
                        ":scope > div:nth-of-type(2)"
                    )
                    assert checkbox_frame_for_row.count() == 1, help_key
                    assert checkbox_text_for_row.count() == 1, help_key
                    order_metrics = checkbox_label_for_row.evaluate(
                        """label => {
                            const frame = label.querySelector(':scope > div:first-of-type');
                            const text = label.querySelector(':scope > div:nth-of-type(2)');
                            const frameRect = frame.getBoundingClientRect();
                            const textRect = text.getBoundingClientRect();
                            const style = getComputedStyle(text);
                            const labelStyle = getComputedStyle(label);
                            return {
                                frameRight: frameRect.right,
                                textLeft: textRect.left,
                                textRight: textRect.right,
                                markerLeft: null,
                                labelDirection: labelStyle.direction,
                                labelDisplay: labelStyle.display,
                                labelFlexDirection: labelStyle.flexDirection,
                                direction: style.direction,
                                textAlign: style.textAlign,
                                whiteSpace: style.whiteSpace,
                                scrollWidth: text.scrollWidth,
                                clientWidth: text.clientWidth
                            };
                        }"""
                    )
                    order_metrics["markerLeft"] = marker_bounds["x"]
                    assert order_metrics["frameRight"] <= order_metrics["textLeft"] + 2, (
                        help_key, order_metrics
                    )
                    assert order_metrics["textRight"] <= order_metrics["markerLeft"] + 2, (
                        help_key, order_metrics
                    )
                    assert order_metrics["labelDirection"] == "ltr", (help_key, order_metrics)
                    assert order_metrics["labelDisplay"] == "flex", (help_key, order_metrics)
                    assert order_metrics["labelFlexDirection"] == "row", (help_key, order_metrics)
                    assert order_metrics["direction"] == "rtl", (help_key, order_metrics)
                    assert order_metrics["textAlign"] == "right", (help_key, order_metrics)
                    assert order_metrics["whiteSpace"] == "normal", (help_key, order_metrics)
                    assert order_metrics["scrollWidth"] <= order_metrics["clientWidth"] + 1, (
                        help_key, order_metrics
                    )
                help_button.click()
                help_message = page.locator(
                    f'.council-inline-help-message[data-help-key="{help_key}"]'
                )
                help_message.wait_for(state="visible", timeout=5_000)
                actual_help_text = " ".join(help_message.inner_text().split())
                normalized_expected = " ".join(expected_help_text.split())
                assert actual_help_text == normalized_expected, (help_key, actual_help_text)
                metrics = help_message.evaluate(
                    """element => {
                        const style = getComputedStyle(element);
                        const rect = element.getBoundingClientRect();
                        const textRange = document.createRange();
                        textRange.selectNodeContents(element);
                        const renderedLines = [...textRange.getClientRects()].filter(
                            line => line.width > 0 && line.height > 0
                        ).length;
                        return {
                            animationName: style.animationName,
                            animationDuration: style.animationDuration,
                            renderedLines,
                            left: rect.left,
                            right: rect.right,
                            viewportWidth: window.innerWidth
                        };
                    }"""
                )
                assert metrics["animationName"] == "council-inline-help-auto-dismiss", (
                    help_key, metrics
                )
                assert metrics["animationDuration"] == "5s", (help_key, metrics)
                assert metrics["renderedLines"] >= 1, (help_key, metrics)
                if must_be_multiline:
                    assert metrics["renderedLines"] >= 2, (help_key, metrics)
                assert metrics["left"] >= -1, (help_key, metrics)
                assert metrics["right"] <= metrics["viewportWidth"] + 1, (
                    help_key, metrics
                )
                page.wait_for_timeout(5_250)
                assert not help_message.is_visible(), (
                    f"{help_key} help message should disappear automatically after five seconds."
                )

            # The long Chairman option must wrap in its own row without pushing
            # the compact question mark off the right edge of the phone viewport.
            chairman_row = advanced_panel.locator(
                ".st-key-council-help-row-advanced-chairman"
            )
            chairman_checkbox_label = chairman_row.locator(
                "[data-testid='stCheckbox'] label"
            )
            chairman_checkbox_text = chairman_checkbox_label.locator(
                ":scope > div:nth-of-type(2)"
            )
            assert chairman_checkbox_text.count() == 1, "Chairman text block is missing."
            chairman_label_metrics = chairman_checkbox_text.evaluate(
                """element => {
                    const range = document.createRange();
                    range.selectNodeContents(element);
                    const style = getComputedStyle(element);
                    const rects = [...range.getClientRects()].filter(
                        rect => rect.width > 0 && rect.height > 0
                    );
                    const rect = element.getBoundingClientRect();
                    return {
                        text: element.innerText || element.textContent || "",
                        lineCount: rects.length,
                        scrollWidth: element.scrollWidth,
                        clientWidth: element.clientWidth,
                        left: rect.left,
                        right: rect.right,
                        direction: style.direction,
                        textAlign: style.textAlign,
                        whiteSpace: style.whiteSpace
                    };
                }"""
            )
            assert "تحكيم رئيس المجلس لإجابات المشاركين" in chairman_label_metrics["text"], (
                chairman_label_metrics
            )
            assert chairman_label_metrics["lineCount"] >= 2, chairman_label_metrics
            assert chairman_label_metrics["scrollWidth"] <= (
                chairman_label_metrics["clientWidth"] + 1
            ), chairman_label_metrics
            assert chairman_label_metrics["direction"] == "rtl", chairman_label_metrics
            assert chairman_label_metrics["textAlign"] == "right", chairman_label_metrics
            assert chairman_label_metrics["whiteSpace"] == "normal", chairman_label_metrics
            chairman_marker = chairman_row.locator(
                ".st-key-council-help-trigger-advanced-chairman button"
            )
            chairman_marker_bounds = chairman_marker.bounding_box()
            chairman_label_bounds = chairman_checkbox_label.bounding_box()
            assert chairman_marker_bounds is not None and chairman_label_bounds is not None
            assert chairman_label_bounds["x"] + chairman_label_bounds["width"] <= chairman_marker_bounds["x"] + 2, (
                chairman_label_bounds, chairman_marker_bounds
            )
            checkbox_root = chairman_row.locator('[data-testid="stCheckbox"]')
            assert checkbox_root.count() == 1, "Chairman checkbox widget is missing."
            checkbox_frame = checkbox_root.locator("label > div:first-of-type")
            assert checkbox_frame.count() == 1, "Chairman checkbox frame element is missing."
            checkbox_border = checkbox_frame.evaluate(
                """element => {
                    const style = getComputedStyle(element);
                    return {color: style.borderColor, width: style.borderWidth};
                }"""
            )
            assert checkbox_border["color"] == "rgb(17, 17, 17)", checkbox_border
            assert checkbox_border["width"] == "2px", checkbox_border

            # Restore both panels to their original collapsed state.
            advanced_panel.locator("[data-testid='stExpander'] summary").click()
            participant_panel.locator("[data-testid='stExpander'] summary").click()
            page.mouse.move(5, 5)
            page.wait_for_timeout(120)

            # Verify the new transcription guidance is rendered between the title and model choices.
            transcriber_scope = page.locator(".st-key-council-composer-transcriber-select")
            transcriber_trigger = transcriber_scope.get_by_role("button").first
            transcriber_trigger.wait_for(state="visible", timeout=10_000)
            assert transcriber_scope.get_by_role("button").count() == 1, (
                "The recorder-side transcriber container must expose one chevron-only trigger."
            )
            transcriber_trigger.click()
            transcriber_body = page.locator('[data-testid="stPopoverBody"]').last
            transcriber_body.wait_for(state="visible", timeout=5_000)
            transcriber_text = transcriber_body.inner_text()
            ordered_guidance = [
                "محرك التفريغ",
                "اختر نموذجًا لتفريغ الصوت إلى نص",
                "Gemini",
                "Whisper Large v3",
                "Whisper Turbo",
            ]
            guidance_positions = [transcriber_text.find(item) for item in ordered_guidance]
            assert all(position >= 0 for position in guidance_positions), {
                "text": transcriber_text,
                "missing": [item for item, position in zip(ordered_guidance, guidance_positions) if position < 0],
            }
            assert guidance_positions == sorted(guidance_positions), {
                "text": transcriber_text,
                "positions": guidance_positions,
            }
            transcriber_trigger.click()
            print("COUNCIL_MOBILE_HELP_TOOLTIP_FULL_TEXT_AND_TRANSCRIBER_GUIDANCE=PASS")

            # The duplicate composer action must remain visible at phone width,
            # compact rather than full-column, and operable by a real tap.
            new_chat_button = page.locator(
                ".st-key-council-composer-new-chat-control button:visible"
            ).first
            assert new_chat_button.is_visible(), "The composer New Chat button is missing or hidden."
            assert "محادثة جديدة" in new_chat_button.inner_text(), new_chat_button.inner_text()
            new_chat_bounds = new_chat_button.bounding_box()
            assert new_chat_bounds is not None, "The composer New Chat button has no layout box."
            assert 104 <= new_chat_bounds["width"] <= 128, new_chat_bounds
            assert 30 <= new_chat_bounds["height"] <= 40, new_chat_bounds
            assert new_chat_bounds["x"] >= 0, new_chat_bounds
            assert new_chat_bounds["x"] + new_chat_bounds["width"] <= 391, new_chat_bounds
            new_chat_button.click()
            new_chat_toast = page.get_by_text(
                "محادثة جديدة مستقلة وجاهزة. المحادثات السابقة محفوظة في السجل ولم يتم نقل رسائلها إلى هذه الغرفة.",
                exact=True,
            )
            new_chat_toast.wait_for(state="visible", timeout=15_000)
            new_chat_toast.wait_for(state="hidden", timeout=7_000)
            assert page.locator(
                ".st-key-council-composer-new-chat-control button:visible"
            ).first.is_visible(), "The composer New Chat button disappeared after creating a room."
            print("COUNCIL_COMPOSER_NEW_CHAT_VISIBLE_COMPACT_AND_FIVE_SECOND_TOAST=PASS")
            print("COUNCIL_MAIN_ROOM_VISIBLE_DESIGN=PASS")

            # Owner-facing app chrome must not expose Streamlit account/deploy controls.
            toolbar = page.locator('[data-testid="stToolbar"]')
            if toolbar.count():
                assert toolbar.is_visible(), "Streamlit header must remain available for navigation."
            toolbar_actions = page.locator('[data-testid="stToolbarActions"]')
            if toolbar_actions.count():
                assert not toolbar_actions.is_visible(), "Streamlit account/source controls must be hidden."
            deploy_button = page.locator('[data-testid="stAppDeployButton"]')
            if deploy_button.count():
                assert not deploy_button.is_visible(), "Streamlit Hosted/deploy control must be hidden."
            manage_app_widget = page.locator('[data-testid="stStatusWidget"]')
            if manage_app_widget.count():
                assert not manage_app_widget.is_visible(), "Community Cloud Manage app status widget must be hidden."
            hosted_badge = page.locator('a[href^="https://streamlit.io"], a[href^="https://www.streamlit.io"]')
            for badge_index in range(hosted_badge.count()):
                assert not hosted_badge.nth(badge_index).is_visible(), "Community Cloud Hosted with Streamlit badge must be hidden."
            sidebar_toggle = page.locator('[data-testid="stExpandSidebarButton"]')
            if sidebar_toggle.count():
                assert sidebar_toggle.is_visible(), "Sidebar toggle must remain visible."
            global_revision = page.locator("#ai-council-main-room-ui-revision")
            assert global_revision.count() == 1, "The UI revision must be emitted once at app-shell level."
            assert global_revision.get_attribute("data-revision") == "council-main-room-v4-20261216"
            # Match Android's native WebView query path rather than relying
            # only on Playwright's locator traversal across DOM boundaries.
            direct_dom_revision = page.evaluate("""() => {
                var docs = [document];
                for (var frameIndex = 0; frameIndex < window.frames.length && frameIndex < 32; frameIndex++) {
                    try {
                        var frameDoc = window.frames[frameIndex].document;
                        if (frameDoc) docs.push(frameDoc);
                    } catch (_error) {}
                }
                for (var docIndex = 0; docIndex < docs.length; docIndex++) {
                    var marker = docs[docIndex].querySelector("#ai-council-main-room-ui-revision");
                    if (marker) return marker.getAttribute("data-revision") || "";
                }
                return "";
            }""")
            assert direct_dom_revision == "council-main-room-v4-20261216", direct_dom_revision
            print("COUNCIL_GLOBAL_UI_REVISION_DIRECT_DOM=PASS")
            main_text = page.locator('[data-testid="stMain"] .block-container').inner_text()
            assert "Fork" not in main_text
            assert "بوابة الإصدار:" not in main_text
            assert "وكلاء مهيؤون للإرسال المجاني:" not in main_text
            assert "نجاح آخر جولة:" not in main_text
            assert "لا Local Engine ولا Paid fallback" not in main_text
            assert "سياسة عدم التكلفة" not in main_text
            assert "Cloudflare Workers AI" not in main_text
            assert "لا ترسل كلمات مرور أو مفاتيح API أو بيانات حساسة" not in main_text
            assert "No options to select" not in main_text
            assert "PREFLIGHT CLEAR" not in main_text
            # Detailed evidence/diagnostic controls belong in the sidebar, not the
            # primary conversation surface. User answers and the composer remain here.
            for advanced_panel in (
                "Transactional Bridge — Proof Audit",
                "🧪 الفحص المستقل للمزودين",
                "Council Synthesis / Authoritative Result Set",
                "🧩 مصفوفة الأدلة: النص المشترك والعبارات المنفردة",
                "🗂️ سجل الطلبات السابقة ومقارنة الجولات وتصدير القرار",
                "🧭 ملف الأدلة المتكامل — المراحل الثالثة والرابعة والخامسة",
                "HOTFIX141 — A/B/C Independent Lifecycle Harness",
            ):
                assert advanced_panel not in main_text, advanced_panel
            assert "اختبار متقدم: مشاركة السياق بين نموذجين" not in main_text
            print("COUNCIL_MAIN_ROOM_USER_COPY=PASS")

            # First-use page must not waste the phone viewport on empty provider
            # waiting cards; the composer and Send action are also checked against
            # the initial 390×844 fold below.
            waiting_cards = page.get_by_text("بانتظار أول جولة…", exact=True)
            assert waiting_cards.count() == 0, "Empty provider seats must not render placeholder cards."

            # The primary text composer and its Send action must appear in the
            # initial phone fold; DOM presence alone is not sufficient UX proof.
            first_fold = page.evaluate(
                """() => {
                    const composer = document.querySelector('textarea[aria-label="💬 رسالة المجلس"]');
                    const send = [...document.querySelectorAll("button")]
                        .find((button) => button.innerText.includes("إرسال إلى المجلس"));
                    const statusAnchor = document.querySelector('[data-testid="ai-council-send-status-anchor"]');
                    if (!composer || !send || !statusAnchor) {
                        return {
                            missingComposer: !composer,
                            missingSend: !send,
                            missingStatusAnchor: !statusAnchor
                        };
                    }
                    const composerRect = composer.getBoundingClientRect();
                    const sendRect = send.getBoundingClientRect();
                    const statusDisplay = window.getComputedStyle(statusAnchor).display;
                    const actionRow = document.querySelector(
                        ".st-key-council-composer-actions [data-testid='stHorizontalBlock']"
                    );
                    return {
                        scrollY: window.scrollY,
                        viewportHeight: window.innerHeight,
                        composerTop: composerRect.top,
                        composerBottom: composerRect.bottom,
                        sendTop: sendRect.top,
                        sendBottom: sendRect.bottom,
                        sendLeft: sendRect.left,
                        sendRight: sendRect.right,
                        sendCenterY: (sendRect.top + sendRect.bottom) / 2,
                        statusIsHidden: statusDisplay === "none",
                        statusInsideForm: !!statusAnchor.closest('[data-testid="stForm"]'),
                        statusInsideActionRow: !!actionRow && actionRow.contains(statusAnchor)
                    };
                }"""
            )
            assert not first_fold.get("missingComposer") and not first_fold.get("missingSend"), first_fold
            assert first_fold["scrollY"] == 0, first_fold
            assert first_fold["composerTop"] < first_fold["viewportHeight"], first_fold
            assert first_fold["sendTop"] < first_fold["viewportHeight"], first_fold
            assert not first_fold.get("missingStatusAnchor"), first_fold
            # The progress placeholder is hidden and outside the two-button
            # action row until a Request starts; it must not reserve a third column.
            assert first_fold["statusIsHidden"] is True, first_fold
            assert first_fold["statusInsideForm"] is False, first_fold
            assert first_fold["statusInsideActionRow"] is False, first_fold

            # Attachments are grouped in the unified plus popover beside the composer.
            attachment_button = page.locator(".st-key-council-composer-panel").get_by_role("button", name="➕").first
            assert attachment_button.is_visible()
            attachment_button.evaluate("element => element.click()")
            page.get_by_text("📎 إرفاق ملفات أو صور (اختياري)", exact=True).wait_for(
                state="visible", timeout=10_000
            )
            page.get_by_text("اختر ملفًا أو أكثر", exact=True).wait_for(
                state="visible", timeout=10_000
            )
            page.get_by_text("📷 التصوير باستخدام كاميرا الهاتف", exact=True).wait_for(
                state="visible", timeout=10_000
            )
            attachment_button.evaluate("element => element.click()")

            # The artwork is pinned below the Streamlit toolbar; its reserved
            # flow spacer keeps the main heading from being covered.
            initial_brand_metrics = brand.evaluate(
                """element => {
                    const image = element.querySelector("img").getBoundingClientRect();
                    const heading = document.querySelector('[data-testid="stMain"] .block-container h1');
                    const headingRect = heading ? heading.getBoundingClientRect() : null;
                    return {
                        position: window.getComputedStyle(element).position,
                        zIndex: window.getComputedStyle(element).zIndex,
                        imageTop: image.top,
                        imageBottom: image.bottom,
                        imageWidth: image.width,
                        imageHeight: image.height,
                        headingTop: headingRect ? headingRect.top : null,
                        headingBottom: headingRect ? headingRect.bottom : null,
                        viewportWidth: window.innerWidth,
                        headerHeight: document.querySelector('[data-testid="stHeader"]').getBoundingClientRect().height
                    };
                }"""
            )
            assert initial_brand_metrics["position"] == "fixed", initial_brand_metrics
            assert abs(initial_brand_metrics["imageTop"]) <= 1, initial_brand_metrics
            assert initial_brand_metrics["headerHeight"] >= 59, initial_brand_metrics
            assert initial_brand_metrics["imageBottom"] > initial_brand_metrics["imageTop"], initial_brand_metrics
            assert initial_brand_metrics["headingTop"] is not None, initial_brand_metrics
            assert initial_brand_metrics["headingTop"] >= initial_brand_metrics["imageBottom"] - 1, initial_brand_metrics
            assert initial_brand_metrics["imageWidth"] >= initial_brand_metrics["viewportWidth"] - 2, initial_brand_metrics
            print("COUNCIL_LOGO_FIXED_ZERO_TOP=PASS " + json.dumps(initial_brand_metrics, ensure_ascii=False))

            scroll_metrics = page.evaluate(
                """() => {
                    const brandElement = document.querySelector(".st-key-council-brand");
                    let ancestor = brandElement.parentElement;
                    while (ancestor && ancestor !== document.body) {
                        const style = window.getComputedStyle(ancestor);
                        if (/(auto|scroll)/.test(style.overflowY)
                            && ancestor.scrollHeight > ancestor.clientHeight + 1) {
                            break;
                        }
                        ancestor = ancestor.parentElement;
                    }
                    const scroller = ancestor && ancestor !== document.body
                        ? ancestor
                        : document.scrollingElement;
                    const before = brandElement.getBoundingClientRect().top;
                    const composerFrame = document.querySelector(".st-key-council-composer-panel");
                    const actionRow = document.querySelector(".st-key-council-composer-actions");
                    const frameRect = composerFrame?.getBoundingClientRect();
                    const actionsRect = actionRow?.getBoundingClientRect();
                    const frameStyle = composerFrame ? getComputedStyle(composerFrame) : null;
                    const target = Math.min(600, scroller.scrollHeight - scroller.clientHeight);
                    scroller.scrollTop = target;
                    return {
                        before,
                        after: brandElement.getBoundingClientRect().top,
                        actionRowTopAfter: actionRow?.getBoundingClientRect().top || 0,
                        scrollTop: scroller.scrollTop,
                        maxScroll: scroller.scrollHeight - scroller.clientHeight,
                        frameBottom: frameRect?.bottom || 0,
                        frameBottomBorderWidth: parseFloat(frameStyle?.borderBottomWidth || "0"),
                        actionRowTop: actionsRect?.top || 0,
                        actionRowBottom: actionsRect?.bottom || 0,
                        actionRowTopBefore: actionsRect?.top || 0,
                        viewportHeight: window.innerHeight
                    };
                }"""
            )
            # The room is a normal vertical page: the content and bottom action
            # row move when scrolling, while the brand artwork remains pinned.
            assert scroll_metrics["maxScroll"] > 1, scroll_metrics
            assert scroll_metrics["scrollTop"] > 0, scroll_metrics
            assert scroll_metrics["actionRowTopAfter"] < scroll_metrics["actionRowTopBefore"] - 1, scroll_metrics
            assert scroll_metrics["frameBottomBorderWidth"] >= 1, scroll_metrics
            assert scroll_metrics["actionRowTop"] > scroll_metrics["frameBottom"], scroll_metrics
            assert abs(scroll_metrics["after"] - scroll_metrics["before"]) <= 1, scroll_metrics
            page.evaluate("() => window.scrollTo(0, 0)")
            page.wait_for_function("window.scrollY === 0", timeout=10_000)
            _open_sidebar(page)

            sidebar = page.locator('[data-testid="stSidebar"]')
            sidebar_bounds = sidebar.bounding_box()
            logo_bounds = brand_mark.bounding_box()
            assert sidebar_bounds and logo_bounds
            assert sidebar_bounds["y"] >= logo_bounds["y"] + logo_bounds["height"] - 1, {
                "sidebar": sidebar_bounds, "logo": logo_bounds
            }
            sidebar_text = sidebar.inner_text()
            assert "سياسة عدم التكلفة" in sidebar_text
            # This browser fixture deliberately removes AI_COUNCIL_EXTRA_AGENTS
            # and every provider credential. Cloudflare is a dynamic seat, so it
            # must not appear in this isolated no-secrets test environment.
            assert "Cloudflare Workers AI" not in sidebar_text
            assert "فحص محلي قبل الإرسال" in sidebar_text
            assert "الإرسال مقتصر على الوكلاء والنماذج التي تجتاز بوابة عدم التكلفة الحالية" in sidebar_text
            assert "الخصوصية ومعلومات الاستخدام" in sidebar_text
            for expected in (
                "🧪 التدقيقات الفنية",
                "📚 سجل المحادثات",
                "🗑️ مسح المحادثة الحالية",
                "🧹 مسح جميع المحادثات",
                "📦 النسخ الاحتياطية",
                "➕ محادثة جديدة مستقلة",
            ):
                assert expected in sidebar_text, f"Missing sidebar control: {expected}"

            labels = [
                "📚 سجل المحادثات",
                "🗑️ مسح المحادثة الحالية",
                "🧹 مسح جميع المحادثات",
                "📦 النسخ الاحتياطية",
            ]
            # Streamlit may render button labels inside nested divs/spans rather
            # than as direct button.innerText. The sidebar's accessible visible
            # text is the layout contract being accepted, not a private DOM shape.
            sidebar_text = sidebar.inner_text()
            positions = [sidebar_text.find(label) for label in labels]
            assert all(position >= 0 for position in positions), {
                "missing_labels": [label for label, position in zip(labels, positions) if position < 0],
                "sidebar_text": sidebar_text,
            }
            assert positions == sorted(positions), {
                "expected_order": labels,
                "visible_sidebar_text": sidebar_text,
            }

            # Advanced diagnostics stay available but do not occupy the default sidebar view.
            provider_group = sidebar.locator('[data-testid="stExpander"]').filter(
                has_text="🧪 تشخيصات المزوّدين"
            ).first
            provider_details = provider_group.locator("details")
            assert provider_details.count() == 1
            assert provider_details.evaluate("(element) => element.open") is False
            provider_details.locator("summary").click()
            assert page.get_by_role("button", name="🔍 فحص جميع الوكلاء الآن").is_visible()
            assert page.get_by_role("button", name="🧪 اختبار Cloudflare Workers AI فقط").is_visible()
            assert page.get_by_role("button", name="🧪 اختبار Gemini فقط").is_visible()
            provider_details.locator("summary").click()

            platform_group = sidebar.locator('[data-testid="stExpander"]').filter(
                has_text="🧰 صحة المنصة والتدقيقات"
            ).first
            platform_details = platform_group.locator("details")
            assert platform_details.count() == 1
            assert platform_details.evaluate("(element) => element.open") is False
            platform_details.locator("summary").click()
            assert page.get_by_role("button", name="🩺 Platform Health").is_visible()
            assert page.get_by_role("button", name="🔐 Security Isolation Audit").is_visible()
            assert page.get_by_role("button", name="🧠 Context Compaction Audit").is_visible()
            platform_details.locator("summary").click()

            # Creating an empty local chat is safe: no message is sent and no provider is called.
            assert sidebar.get_by_role(
                "button", name="➕ محادثة جديدة مستقلة", exact=True
            ).is_visible()
            _close_sidebar(page)
            page.locator(".st-key-council-composer-new-chat-control").get_by_role(
                "button", name="✦ محادثة جديدة", exact=True
            ).click()
            page.get_by_text(
                "محادثة جديدة مستقلة وجاهزة. المحادثات السابقة محفوظة في السجل ولم يتم نقل رسائلها إلى هذه الغرفة.",
                exact=False,
            ).wait_for(state="visible", timeout=15_000)
            # The composer action collapses the mobile overlay; reopen the Sidebar
            # before interacting with its Phase 6 and pre-send evidence controls.
            _open_sidebar(page)
            # Phase 6 is exposed directly in the Sidebar, but remains fail-closed
            # for this empty chat: no saved Request means no source fetch is possible.
            sidebar = page.locator('[data-testid="stSidebar"]')
            assert sidebar.get_by_text("🧪 المرحلة السادسة — فحص محتوى المصدر", exact=True).is_visible()
            phase6_button = sidebar.get_by_role("button", name="فحص محتوى المصدر المحدد")
            assert phase6_button.is_visible()
            assert phase6_button.is_disabled()

            # The pre-send snapshot copy control is deliberately compact and copies
            # the complete serialized JSON, not only the visible summary.
            preflight_group = sidebar.locator('[data-testid="stExpander"]').filter(
                has_text="تفاصيل لقطة ما قبل الإرسال"
            ).first
            preflight_details = preflight_group.locator("details")
            assert preflight_details.count() == 1
            assert preflight_details.evaluate("(element) => element.open") is False
            preflight_details.locator("summary").click()
            preflight_copy_frame = preflight_group.frame_locator("iframe")
            preflight_copy_button = preflight_copy_frame.get_by_role(
                "button", name="نسخ لقطة ما قبل الإرسال"
            )
            preflight_copy_button.wait_for(state="visible", timeout=10_000)
            preflight_copy_button.click()
            preflight_copy_frame.get_by_text("✓ تم نسخ اللقطة", exact=True).wait_for(
                state="visible", timeout=10_000
            )
            copied_preflight = json.loads(page.evaluate("navigator.clipboard.readText()"))
            assert isinstance(copied_preflight.get("eligible_seats"), list)
            assert isinstance(copied_preflight.get("blocked_seats"), list)
            preflight_details.locator("summary").click()

            # Runtime details now live in the Sidebar alongside the advanced diagnostics.
            main_text = page.locator("body").inner_text()
            assert "بوابة الإصدار:" not in main_text
            assert "العقد:" not in main_text
            assert "تنبيه الخصوصية:" not in main_text
            _open_sidebar(page)
            runtime_group = sidebar.locator('[data-testid="stExpander"]').filter(
                has_text="🛠️ معلومات الإصدار والتشغيل (متقدم)"
            ).first
            runtime_group.wait_for(state="attached", timeout=15_000)
            runtime_group.scroll_into_view_if_needed()
            runtime_details = runtime_group.locator("details")
            assert runtime_details.count() == 1
            assert runtime_details.evaluate("(element) => element.open") is False
            # Collapsed advanced details must not mount the runtime-copy widget
            # or build the source-bundle/evidence report during initial room render.
            assert runtime_group.locator("[data-testid='ai-council-runtime-copy-control']").count() == 0
            runtime_details.locator("summary").click()
            runtime_copy_widget = runtime_group.locator(
                "[data-testid='ai-council-runtime-copy-control']"
            )
            runtime_copy_widget.wait_for(state="visible", timeout=15_000)
            runtime_text = runtime_group.inner_text()
            assert "Runtime checkout commit:" in runtime_text
            assert "وقت بدء عملية Streamlit" in runtime_text
            assert "HOTFIX123 Release Identity Gate:" in runtime_text
            assert "V26.3: Authoritative Conversation Persistence" in runtime_text
            # The diagnostics control shares the main app document with
            # the startup observer; it must not depend on a cross-origin iframe.
            copy_button = runtime_group.get_by_role("button", name="نسخ تقرير التشغيل كاملًا")
            copy_button.wait_for(state="visible", timeout=10_000)
            assert copy_button.evaluate("(element) => element.ownerDocument.defaultView === window")
            copy_button.click()
            runtime_group.get_by_text("✓ تم نسخ تقرير التشغيل كاملًا", exact=True).wait_for(
                state="visible", timeout=10_000
            )
            copied_payload = page.evaluate("navigator.clipboard.readText()")
            browser_telemetry_marker = "Browser startup telemetry JSON: "
            assert browser_telemetry_marker in copied_payload
            copied_browser_telemetry = json.loads(
                copied_payload.split(browser_telemetry_marker, 1)[1].splitlines()[0]
            )
            # Long-task counters are live aggregates and may advance between the
            # browser snapshot above and the clipboard copy. Compare the stable
            # milestones exactly, then verify monotonic counters and derived fields.
            mutable_telemetry_fields = {
                "long_task_entry_count",
                "long_task_total_duration_ms",
                "long_task_max_duration_ms",
            }
            progressive_telemetry_fields = {"long_task_observer_status"}
            progressive_observer_states = {
                "NOT_STARTED": {"NOT_STARTED", "OBSERVING", "COMPLETE", "UNSUPPORTED"},
                "OBSERVING": {"OBSERVING", "COMPLETE"},
                "COMPLETE": {"COMPLETE"},
                "UNSUPPORTED": {"UNSUPPORTED"},
            }
            derived_telemetry_fields = {
                "composer_widget_insert_to_visible_ms",
                "composer_native_insert_to_visible_ms",
                "composer_wait_long_task_count",
                "composer_wait_long_task_total_ms",
                "composer_wait_long_task_max_ms",
            }
            resource_telemetry_fields = {
                "logo_image_status", "logo_image_natural_width", "logo_image_natural_height",
                "image_resource_count", "image_resource_transfer_bytes", "image_resource_decoded_bytes",
                "image_resource_max_duration_ms", "script_resource_count", "script_resource_transfer_bytes",
                "script_resource_max_duration_ms", "stylesheet_resource_count",
                "stylesheet_resource_transfer_bytes", "stylesheet_resource_max_duration_ms",
            }
            assert set(copied_browser_telemetry) == (
                set(browser_telemetry) | derived_telemetry_fields | resource_telemetry_fields
            ), copied_browser_telemetry
            for key, expected_value in browser_telemetry.items():
                actual_value = copied_browser_telemetry[key]
                if key in mutable_telemetry_fields:
                    assert isinstance(actual_value, (int, float)) and actual_value >= expected_value, (
                        key, expected_value, actual_value
                    )
                elif key in progressive_telemetry_fields:
                    assert actual_value in progressive_observer_states.get(
                        expected_value, {expected_value}
                    ), (key, expected_value, actual_value)
                elif key == "long_animation_frame_telemetry":
                    expected_loaf = expected_value
                    actual_loaf = actual_value
                    assert set(actual_loaf) == set(expected_loaf), (key, expected_loaf, actual_loaf)
                    assert actual_loaf["schema"] == "ai-council-long-animation-frame-telemetry/v1"
                    loaf_status_transitions = {
                        "NOT_STARTED": {"NOT_STARTED", "OBSERVING", "COMPLETE", "UNSUPPORTED", "NOT_AVAILABLE"},
                        "OBSERVING": {"OBSERVING", "COMPLETE"},
                        "COMPLETE": {"COMPLETE"},
                        "UNSUPPORTED": {"UNSUPPORTED"},
                        "NOT_AVAILABLE": {"NOT_AVAILABLE", "OBSERVING", "COMPLETE", "UNSUPPORTED"},
                    }
                    assert actual_loaf["observer_status"] in loaf_status_transitions.get(
                        expected_loaf["observer_status"], {expected_loaf["observer_status"]}
                    ), (key, expected_loaf, actual_loaf)
                    for field in (
                        "entry_count",
                        "script_entry_count",
                    ):
                        assert isinstance(actual_loaf[field], int) and actual_loaf[field] >= expected_loaf[field], (field, expected_loaf, actual_loaf)
                    for field in (
                        "total_duration_ms",
                        "max_duration_ms",
                        "total_blocking_duration_ms",
                        "pre_render_phase_total_ms",
                        "render_phase_total_ms",
                        "script_duration_total_ms",
                        "script_max_duration_ms",
                        "script_forced_style_layout_total_ms",
                    ):
                        assert isinstance(actual_loaf[field], (int, float)) and actual_loaf[field] >= expected_loaf[field] - 0.051, (field, expected_loaf, actual_loaf)
                    assert isinstance(actual_loaf["script_entries_truncated"], bool)
                    assert not expected_loaf["script_entries_truncated"] or actual_loaf["script_entries_truncated"], (key, expected_loaf, actual_loaf)
                    for field in ("script_invoker_type_counts", "script_window_attribution_counts"):
                        assert set(actual_loaf[field]) == set(expected_loaf[field]), (field, expected_loaf, actual_loaf)
                        for bucket, expected_count in expected_loaf[field].items():
                            assert isinstance(actual_loaf[field][bucket], int) and actual_loaf[field][bucket] >= expected_count, (field, bucket, expected_loaf, actual_loaf)
                    assert set(actual_loaf["script_duration_by_invoker_type_ms"]) == set(expected_loaf["script_duration_by_invoker_type_ms"])
                    for bucket, expected_duration in expected_loaf["script_duration_by_invoker_type_ms"].items():
                        assert isinstance(actual_loaf["script_duration_by_invoker_type_ms"][bucket], (int, float)) and actual_loaf["script_duration_by_invoker_type_ms"][bucket] >= expected_duration - 0.051, (bucket, expected_loaf, actual_loaf)
                else:
                    assert actual_value == expected_value, (key, expected_value, actual_value)
            wait_long_task_fields = {
                "composer_wait_long_task_count",
                "composer_wait_long_task_total_ms",
                "composer_wait_long_task_max_ms",
            }
            for key in derived_telemetry_fields:
                value = copied_browser_telemetry[key]
                if key in wait_long_task_fields:
                    assert value is None or (
                        isinstance(value, (int, float)) and not isinstance(value, bool) and value >= 0
                    ), (key, value)
                else:
                    assert isinstance(value, (int, float)) and value >= 0, (key, value)
            if (
                copied_browser_telemetry["long_task_observer_status"] in {"OBSERVING", "COMPLETE"}
                and not copied_browser_telemetry["long_task_entries_truncated"]
            ):
                for key in wait_long_task_fields:
                    assert isinstance(copied_browser_telemetry[key], (int, float)), (
                        key, copied_browser_telemetry[key]
                    )
            assert copied_browser_telemetry["logo_image_status"] in {"LOADED", "FAILED", "NOT_FOUND", "NOT_COMPLETE"}
            for key in resource_telemetry_fields - {"logo_image_status"}:
                value = copied_browser_telemetry[key]
                assert value is None or (isinstance(value, (int, float)) and not isinstance(value, bool) and value >= 0), (key, value)
            for derived_key, inserted_key, visible_key in (
                (
                    "composer_widget_insert_to_visible_ms",
                    "composer_textarea_widget_dom_inserted_after_navigation_ms",
                    "composer_textarea_observed_after_navigation_ms",
                ),
                (
                    "composer_native_insert_to_visible_ms",
                    "composer_native_textarea_dom_inserted_after_navigation_ms",
                    "composer_native_textarea_observed_after_navigation_ms",
                ),
            ):
                expected_delta = round(
                    (copied_browser_telemetry[visible_key] - copied_browser_telemetry[inserted_key]) * 10
                ) / 10
                assert copied_browser_telemetry[derived_key] == expected_delta, (
                    derived_key, expected_delta, copied_browser_telemetry[derived_key]
                )
            assert "access_token" not in json.dumps(copied_browser_telemetry)
            assert "refresh_token" not in json.dumps(copied_browser_telemetry)
            assert "long_task_entries" not in copied_browser_telemetry
            for expected_line in (
                "Runtime checkout commit:",
                "المصدر:",
                "الفرع المرجعي: gitops-v0.4-final",
                "وقت بدء عملية Streamlit",
                "HOTFIX123 Release Identity Gate:",
                "Frozen Provider=",
                "Runtime Match=",
                "V26.3: Authoritative Conversation Persistence",
                "Message→Request→Round Chain",
                "HOTFIX145 Core Preserved",
            ):
                assert expected_line in copied_payload, expected_line
            runtime_details.locator("summary").click()
            _close_sidebar(page)

            # The actual production composer must accept a touch-sized form
            # submission. With all provider credentials removed, this cannot
            # make an outbound AI request or charge an account.
            # The technical audit headings remain present in the phone UI.
            # Their default collapsed state is separately asserted by
            # tests/test_council_mobile_ux.py against expanded=False in source.
            _open_sidebar(page)
            for audit_heading in (
                "HOTFIX118 — Authoritative Historical Conversation Audit",
                "Conversation Runtime / Provenance",
                "V23 Security / Context / Platform Audit",
            ):
                expander = sidebar.locator('[data-testid="stExpander"]').filter(
                    has_text=audit_heading
                ).first
                expander.wait_for(state="attached", timeout=15_000)
                details = expander.locator("details")
                assert details.count() == 1, f"Expected one details element for {audit_heading}"
                assert details.evaluate("(element) => element.open") is False, (
                    f"Technical audit unexpectedly starts expanded: {audit_heading}"
                )

            _close_sidebar(page)

            # Streamlit's built-in max_chars counter is client-side and live
            # even within a form. The server-side over-limit check remains a
            # separate fail-closed guard, covered by the composer unit tests.
            composer = page.locator('textarea[aria-label="💬 رسالة المجلس"]').last
            assert composer.is_visible()

            # Validate the visual contract in a real phone-sized browser:
            # dark glossy titles, fresh cool backgrounds, and larger bold input text.
            visual_metrics = page.evaluate(
                """() => {
                    const heading = document.querySelector('.st-key-council-room-intro h1');
                    const textarea = document.querySelector('textarea[aria-label="💬 رسالة المجلس"]');
                    const sendButton = document.querySelector('.st-key-council-composer-actions [data-testid="stButton"] button');
                    const main = document.querySelector('[data-testid="stAppViewContainer"]');
                    const composerPanel = document.querySelector('.st-key-council-composer-panel');
                    const composerActions = document.querySelector('.st-key-council-composer-actions');
                    const composerRect = composerPanel?.getBoundingClientRect();
                    const actionsRect = composerActions?.getBoundingClientRect();
                    const expanderTitle = document.querySelector('.st-key-council-participant-panel [data-testid="stExpander"] summary');
                    const style = element => element ? getComputedStyle(element) : null;
                    const headingStyle = style(heading);
                    const textareaStyle = style(textarea);
                    const placeholderStyle = textarea ? getComputedStyle(textarea, '::placeholder') : null;
                    const sendStyle = style(sendButton);
                    const expanderStyle = style(expanderTitle);
                    return {
                        headingColor: headingStyle?.color || '',
                        headingWeight: parseInt(headingStyle?.fontWeight || '0', 10),
                        headingShadow: headingStyle?.textShadow || 'none',
                        expanderColor: expanderStyle?.color || '',
                        mainBackground: style(main)?.backgroundImage || '',
                        composerBackground: style(composerPanel)?.backgroundImage || '',
                        composerHeight: composerRect?.height || 0,
                        textareaHeight: textarea?.getBoundingClientRect().height || 0,
                        composerBottom: composerRect?.bottom || 0,
                        composerBottomBorderWidth: parseFloat(style(composerPanel)?.borderBottomWidth || '0'),
                        actionRowTop: actionsRect?.top || 0,
                        actionRowGap: actionsRect && composerRect ? actionsRect.top - composerRect.bottom : -1,
                        sendIsOutsideComposerFrame: !!composerActions && !composerPanel?.contains(composerActions),
                        resizeHandleVisible: !!document.querySelector(".council-composer-resize-handle")?.getClientRects().length,
                        resizeHandleLabel: document.querySelector(".council-composer-resize-handle")?.getAttribute("aria-label") || "",
                        textareaResizeMode: textareaStyle?.resize || "",
                        textareaMinHeight: parseFloat(textareaStyle?.minHeight || "0"),
                        textareaFontSize: parseFloat(textareaStyle?.fontSize || '0'),
                        textareaWeight: parseInt(textareaStyle?.fontWeight || '0', 10),
                        textareaColor: textareaStyle?.color || '',
                        textareaDirection: textareaStyle?.direction || '',
                        textareaTextAlign: textareaStyle?.textAlign || '',
                        placeholderFontSize: parseFloat(placeholderStyle?.fontSize || '0'),
                        placeholderLineCount: (textarea?.placeholder || '').split('\\n').length,
                        placeholderContainsEnglishEnter: /\\bEnter\\b/.test(textarea?.placeholder || ''),
                        sendFontSize: parseFloat(sendStyle?.fontSize || '0'),
                        sendWeight: parseInt(sendStyle?.fontWeight || '0', 10),
                        sendMinHeight: parseFloat(sendStyle?.minHeight || '0'),
                        voiceHeight: parseFloat(style(document.querySelector('.st-key-council-composer-voice-button'))?.height || '0'),
                    };
                }"""
            )
            assert visual_metrics["headingColor"] == "rgb(11, 18, 32)", visual_metrics
            assert visual_metrics["headingWeight"] >= 900, visual_metrics
            assert visual_metrics["headingShadow"] != "none", visual_metrics
            assert visual_metrics["expanderColor"] == "rgb(11, 18, 32)", visual_metrics
            assert "linear-gradient" in visual_metrics["mainBackground"], visual_metrics
            assert "linear-gradient" in visual_metrics["composerBackground"], visual_metrics
            assert 150 <= visual_metrics["composerHeight"] <= 260, visual_metrics
            assert visual_metrics["composerBottomBorderWidth"] >= 1, visual_metrics
            assert visual_metrics["actionRowGap"] >= 4, visual_metrics
            assert visual_metrics["actionRowTop"] > visual_metrics["composerBottom"], visual_metrics
            assert visual_metrics["sendIsOutsideComposerFrame"], visual_metrics
            assert 108 <= visual_metrics["textareaHeight"] <= 128, visual_metrics
            assert visual_metrics["textareaMinHeight"] >= 112, visual_metrics
            assert visual_metrics["textareaResizeMode"] == "none", visual_metrics
            assert visual_metrics["resizeHandleVisible"], visual_metrics
            assert visual_metrics["resizeHandleLabel"] == "اسحب لزيادة أو تقليل ارتفاع مربع الكتابة", visual_metrics
            assert 15.5 <= visual_metrics["textareaFontSize"] <= 16.5, visual_metrics
            assert visual_metrics["textareaWeight"] >= 700, visual_metrics
            assert visual_metrics["textareaColor"] == "rgb(17, 24, 39)", visual_metrics
            assert visual_metrics["textareaDirection"] == "rtl", visual_metrics
            assert visual_metrics["textareaTextAlign"] == "right", visual_metrics
            assert visual_metrics["placeholderFontSize"] < visual_metrics["textareaFontSize"], visual_metrics
            assert visual_metrics["placeholderLineCount"] == 3, visual_metrics
            assert visual_metrics["placeholderContainsEnglishEnter"], visual_metrics
            assert visual_metrics["sendFontSize"] >= 16, visual_metrics
            assert visual_metrics["sendWeight"] >= 900, visual_metrics
            assert visual_metrics["sendMinHeight"] >= 54, visual_metrics
            assert visual_metrics["voiceHeight"] >= 54, visual_metrics

            # The touch-sized resize grip must enlarge and shrink the native
            # textarea without replacing it or changing the Send/voice actions.
            resize_handle = page.get_by_role(
                "button", name="اسحب لزيادة أو تقليل ارتفاع مربع الكتابة"
            )
            resize_handle.wait_for(state="visible", timeout=10_000)
            initial_textarea_height = composer.evaluate(
                "(element) => element.getBoundingClientRect().height"
            )
            resize_box = resize_handle.bounding_box()
            assert resize_box and resize_box["width"] >= 56 and resize_box["height"] >= 44, resize_box
            page.mouse.move(
                resize_box["x"] + resize_box["width"] / 2,
                resize_box["y"] + resize_box["height"] / 2,
            )
            page.mouse.down()
            page.wait_for_function(
                "() => document.querySelector('.council-composer-resize-handle')?.getAttribute('data-resize-active') === 'true'",
                timeout=3_000,
            )
            page.mouse.move(
                resize_box["x"] + resize_box["width"] / 2,
                resize_box["y"] + resize_box["height"] / 2 + 44,
                steps=6,
            )
            page.mouse.up()
            page.wait_for_function(
                '(minimum) => Number(window.__aiCouncilComposerResizeHeightPx) >= minimum && document.querySelector(\'textarea[aria-label="💬 رسالة المجلس"]\').getBoundingClientRect().height >= minimum',
                arg=initial_textarea_height + 30,
                timeout=5_000,
            )
            expanded_textarea_height = composer.evaluate(
                "(element) => element.getBoundingClientRect().height"
            )
            assert expanded_textarea_height >= initial_textarea_height + 30, {
                "initial": initial_textarea_height, "expanded": expanded_textarea_height
            }
            resize_box = resize_handle.bounding_box()
            assert resize_box
            page.mouse.move(
                resize_box["x"] + resize_box["width"] / 2,
                resize_box["y"] + resize_box["height"] / 2,
            )
            page.mouse.down()
            page.wait_for_function(
                "() => document.querySelector('.council-composer-resize-handle')?.getAttribute('data-resize-active') === 'true'",
                timeout=3_000,
            )
            page.mouse.move(
                resize_box["x"] + resize_box["width"] / 2,
                resize_box["y"] + resize_box["height"] / 2 - 32,
                steps=5,
            )
            page.mouse.up()
            page.wait_for_function(
                '(maximum) => document.querySelector(\'textarea[aria-label="💬 رسالة المجلس"]\').getBoundingClientRect().height <= maximum',
                arg=expanded_textarea_height - 15,
                timeout=5_000,
            )
            collapsed_textarea_height = composer.evaluate(
                "(element) => element.getBoundingClientRect().height"
            )
            assert collapsed_textarea_height < expanded_textarea_height - 15, {
                "expanded": expanded_textarea_height, "collapsed": collapsed_textarea_height
            }
            assert collapsed_textarea_height >= 112, collapsed_textarea_height
            # A normal Streamlit rerender keeps the owner's chosen height.
            composer.fill("resize-state-check")
            page.wait_for_function(
                '(minimum) => document.querySelector(\'textarea[aria-label="💬 رسالة المجلس"]\').getBoundingClientRect().height >= minimum',
                arg=collapsed_textarea_height - 2,
                timeout=10_000,
            )

            delete_control = composer_panel.locator(
                ".st-key-council-composer-delete-voice-control [data-testid='stBaseButton-secondary']"
            ).last
            delete_control.wait_for(state="visible", timeout=10_000)
            assert composer.input_value() == "resize-state-check"
            # Clear remains enabled while the textarea draft exists only in
            # browser state; the click itself triggers the server rerun.
            assert delete_control.is_enabled(), "The composer clear control must stay available for an unsynced draft."
            delete_style = delete_control.evaluate(
                """element => {
                    const style = getComputedStyle(element);
                    const icon = getComputedStyle(element, "::after");
                    return {
                        backgroundImage: style.backgroundImage,
                        height: element.getBoundingClientRect().height,
                        width: element.getBoundingClientRect().width,
                        boxShadow: style.boxShadow,
                        outlineStyle: style.outlineStyle,
                        iconImage: icon.backgroundImage,
                        iconSize: icon.backgroundSize
                    };
                }"""
            )
            assert "linear-gradient" in delete_style["backgroundImage"], delete_style
            assert delete_style["height"] <= 38, delete_style
            assert delete_style["width"] <= 38, delete_style
            assert delete_style["boxShadow"] == "none", delete_style
            assert delete_style["outlineStyle"] == "none", delete_style
            assert "data:image/svg+xml" in delete_style["iconImage"], delete_style
            assert delete_style["iconSize"] == "16px 16px", delete_style

            # The trash button clears manually typed text, not just voice text.
            # The message is never sent, and the composer remains available.
            delete_control.click()
            page.wait_for_function(
                '() => document.querySelector(\'textarea[aria-label="💬 رسالة المجلس"]\')?.value === ""',
                timeout=10_000,
            )
            assert composer.input_value() == ""
            assert delete_control.is_enabled(), "The clear control remains available even when the textarea is empty."
            # There is one compact native microphone action inside the same
            # composer form. The former optional lower-page voice expander is gone.
            voice_action = page.locator(
                '.st-key-council-composer-voice-button [data-testid="stAudioInputActionButton"]'
            )
            voice_action.wait_for(state="visible", timeout=15_000)
            assert voice_action.count() == 1
            assert page.locator('[data-testid="stAudioInput"]').count() == 1
            voice_label = page.get_by_text("🎙️ تسجيل صوتي", exact=True)
            assert voice_label.is_visible()
            voice_geometry = page.locator(
                ".st-key-council-composer-voice-button [data-testid='stAudioInput']"
            ).evaluate("""audio => {
                const label = audio.querySelector(':scope > [data-testid="stWidgetLabel"]');
                const labelText = label?.querySelector('p') || label;
                const lane = Array.from(audio.children).find(child => child !== label);
                const action = audio.querySelector('[data-testid="stAudioInputActionButton"]');
                const rectHeight = element => element ? element.getBoundingClientRect().height : 0;
                return {
                    fontSize: labelText ? parseFloat(getComputedStyle(labelText).fontSize) : 0,
                    lineHeight: labelText ? parseFloat(getComputedStyle(labelText).lineHeight) : 0,
                    labelClientHeight: labelText?.clientHeight || 0,
                    labelScrollHeight: labelText?.scrollHeight || 0,
                    laneHeight: rectHeight(lane),
                    actionHeight: rectHeight(action),
                };
            }""")
            assert voice_geometry["fontSize"] >= 16, voice_geometry
            assert voice_geometry["lineHeight"] >= 19, voice_geometry
            assert voice_geometry["labelScrollHeight"] <= voice_geometry["labelClientHeight"] + 1, voice_geometry
            assert 20 <= voice_geometry["laneHeight"] <= 26, voice_geometry
            assert voice_geometry["actionHeight"] > 0, voice_geometry
            voice_box = page.locator(".st-key-council-composer-voice-button").bounding_box()
            send_box = page.locator(
                '.st-key-council-composer-actions [data-testid="stButton"] button'
            ).bounding_box()
            assert voice_box and send_box, {"voice": voice_box, "send": send_box}
            assert abs(voice_box["height"] - send_box["height"]) <= 3, {
                "voice_height": voice_box["height"], "send_height": send_box["height"]
            }
            assert voice_box["height"] >= 54, voice_box
            assert send_box["height"] >= 54, send_box
            voice_bottom = voice_box["y"] + voice_box["height"]
            send_bottom = send_box["y"] + send_box["height"]
            assert abs(voice_bottom - send_bottom) <= 3, {
                "voice_bottom": voice_bottom, "send_bottom": send_bottom
            }
            plus_button = page.locator(".st-key-council-composer-panel").get_by_role("button", name="➕")
            plus_geometry = plus_button.evaluate(
                """element => ({
                    width: element.getBoundingClientRect().width,
                    height: element.getBoundingClientRect().height,
                    clientWidth: element.clientWidth,
                    scrollWidth: element.scrollWidth,
                })"""
            )
            assert plus_geometry["width"] >= 52, plus_geometry
            assert plus_geometry["height"] >= 38, plus_geometry
            assert plus_geometry["scrollWidth"] <= plus_geometry["clientWidth"] + 1, plus_geometry
            plus_button.evaluate("element => element.click()")
            page.get_by_text("📎 إرفاق ملفات أو صور (اختياري)", exact=True).wait_for(state="visible")
            assert page.get_by_text("📷 التصوير باستخدام كاميرا الهاتف", exact=True).is_visible()
            plus_button.evaluate("element => element.click()")
            assert page.get_by_text(
                "🎙️ تسجيل رسالة صوتية (اختياري)", exact=True
            ).count() == 0
            composer.fill("x" * 20_000)
            counter = page.get_by_text("20000/20000", exact=True).last
            counter.wait_for(state="visible", timeout=15_000)
            assert len(composer.input_value()) == 20_000
            plus_box = plus_button.bounding_box()
            new_chat_button = page.locator(
                ".st-key-council-composer-new-chat-control"
            ).get_by_role("button", name="✦ محادثة جديدة", exact=True)
            new_chat_box = new_chat_button.bounding_box()
            new_chat_style = new_chat_button.evaluate(
                "(element) => { const style = getComputedStyle(element); return { background: style.backgroundImage, color: style.color }; }"
            )
            assert "rgb(4, 120, 87)" in new_chat_style["background"], new_chat_style
            assert new_chat_style["color"] == "rgb(255, 255, 255)", new_chat_style
            assert new_chat_box and 108 <= new_chat_box["width"] <= 116, new_chat_box
            delete_box = delete_control.bounding_box()
            assert plus_box and new_chat_box and delete_box, {
                "plus": plus_box, "new_chat": new_chat_box, "delete": delete_box
            }
            row_centers = [
                plus_box["y"] + plus_box["height"] / 2,
                new_chat_box["y"] + new_chat_box["height"] / 2,
                delete_box["y"] + delete_box["height"] / 2,
            ]
            assert max(row_centers) - min(row_centers) <= 16, {
                "plus": plus_box, "new_chat": new_chat_box, "delete": delete_box
            }

            def horizontal_gap(first, second):
                return max(
                    first["x"] - second["x"] - second["width"],
                    second["x"] - first["x"] - first["width"],
                    0,
                )

            assert plus_box["x"] < new_chat_box["x"] < delete_box["x"], {
                "plus": plus_box, "new_chat": new_chat_box, "delete": delete_box
            }
            assert horizontal_gap(plus_box, new_chat_box) <= 20, {
                "plus": plus_box, "new_chat": new_chat_box
            }
            assert horizontal_gap(new_chat_box, delete_box) <= 20, {
                "new_chat": new_chat_box, "delete": delete_box
            }

            # An additional character must be rejected by the widget boundary.
            composer.press("End")
            composer.press("a")
            assert len(composer.input_value()) == 20_000
            page.get_by_text("20000/20000", exact=True).wait_for(
                state="visible", timeout=15_000
            )

            # Confirm that the composer still works after the character-boundary probe.
            # Sending itself is intentionally blocked here because the fixture has no eligible provider.
            message = "MOBILE-NO-PROVIDER-GUARD-20261202"
            composer = page.locator('textarea[aria-label="💬 رسالة المجلس"]').last
            assert composer.is_visible()
            composer.fill(message)

            # Participant choice is intentionally collapsed on first load to
            # preserve the primary Send action in the initial mobile fold.
            # Expand it here to verify the no-provider state remains available.
            participant_panel = page.locator(".st-key-council-participant-panel")
            participant_expander = participant_panel.locator("details")
            assert participant_expander.count() == 1
            assert participant_expander.evaluate("(element) => element.open") is False
            participant_expander.locator("summary").click()
            page.get_by_text(
                "لا توجد نماذج مؤهلة للإرسال الآن",
                exact=False,
            ).wait_for(state="visible", timeout=10_000)

            # All provider credentials are intentionally removed for this
            # offline phone-layout smoke. The safe expected behavior is that
            # Send remains disabled and no Message/Request/Round is dispatched.
            send_button = page.get_by_role("button", name="📨 إرسال إلى المجلس")
            assert not send_button.is_enabled()
            assert composer.input_value() == message


            # Dynamically inserted or href-mutated Hosted badges stay hidden.
            # Neither probe link is navigated to; this only exercises the observer.
            badge_probe = page.evaluate(
                """() => {
                    const wrapper = document.createElement("div");
                    wrapper.id = "ai-council-hosted-badge-probe";
                    const direct = document.createElement("a");
                    direct.id = "ai-council-hosted-badge-direct";
                    direct.href = "https://streamlit.io/community-cloud";
                    wrapper.appendChild(direct);
                    const nestedWrapper = document.createElement("div");
                    const nested = document.createElement("a");
                    nested.id = "ai-council-hosted-badge-nested";
                    nested.href = "https://www.streamlit.io/";
                    nestedWrapper.appendChild(nested);
                    wrapper.appendChild(nestedWrapper);
                    document.body.appendChild(wrapper);
                    const changed = document.createElement("a");
                    changed.id = "ai-council-hosted-badge-href-change";
                    changed.href = "https://example.org/not-hosted";
                    document.body.appendChild(changed);
                    changed.setAttribute("href", "https://www.streamlit.io/changed");
                    return {direct: direct.id, nested: nested.id, changed: changed.id};
                }"""
            )
            page.wait_for_function(
                """ids => {
                    const hidden = id => {
                        const node = document.getElementById(id);
                        return !!node &&
                            getComputedStyle(node).display === "none" &&
                            node.style.getPropertyPriority("display") === "important";
                    };
                    return hidden(ids.direct) && hidden(ids.nested) && hidden(ids.changed);
                }""",
                arg=badge_probe,
                timeout=10_000,
            )
            page.evaluate(
                """() => {
                    document.getElementById("ai-council-hosted-badge-probe")?.remove();
                    document.getElementById("ai-council-hosted-badge-href-change")?.remove();
                }"""
            )

            dimensions = page.evaluate(
                """() => ({
                    viewportWidth: window.innerWidth,
                    documentWidth: document.documentElement.scrollWidth,
                    bodyWidth: document.body.scrollWidth
                })"""
            )
            assert dimensions["documentWidth"] <= dimensions["viewportWidth"] + 3, dimensions
            assert dimensions["bodyWidth"] <= dimensions["viewportWidth"] + 3, dimensions
            assert "تسجيل الدخول إلى مجلس الذكاء الاصطناعي" not in page.locator("body").inner_text()
        except Exception:
            artifact_dir.mkdir(parents=True, exist_ok=True)
            page.screenshot(
                path=str(artifact_dir / "mobile-acceptance-failure.png"),
                full_page=True,
            )
            raise
        finally:
            context.close()
            browser.close()



def test_phone_voice_recorder_is_styled_beside_send_outside_the_form(local_council_app):
    """The original native Streamlit recorder works beside Send without internal CSS overrides."""
    import json
    from playwright.sync_api import sync_playwright

    artifact_dir = ROOT / "artifacts" / "mobile-acceptance"
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(
            headless=True,
            args=[
                "--use-fake-device-for-media-stream",
                "--use-fake-ui-for-media-stream",
                "--autoplay-policy=no-user-gesture-required",
            ],
        )
        context = browser.new_context(
            viewport={"width": 390, "height": 844},
            device_scale_factor=1,
            is_mobile=True,
            has_touch=True,
            permissions=["microphone"],
        )
        context.grant_permissions(["microphone"], origin=local_council_app)
        page = context.new_page()
        diagnostics = {}
        try:
            page.goto(local_council_app, wait_until="domcontentloaded", timeout=30_000)
            composer_panel = page.locator(".st-key-council-composer-panel")
            composer_panel.wait_for(state="visible", timeout=45_000)
            composer_actions = page.locator(".st-key-council-composer-actions")
            composer_actions.wait_for(state="visible", timeout=10_000)
            assert composer_panel.locator(".st-key-council-composer-actions").count() == 0

            send_button = composer_actions.get_by_role("button", name="📨 إرسال إلى المجلس")
            send_button.wait_for(state="visible", timeout=10_000)
            voice_shell = composer_actions.locator(".st-key-council-composer-voice-button")
            voice_shell.wait_for(state="visible", timeout=10_000)
            voice_style = voice_shell.evaluate("(element) => { const css = getComputedStyle(element); return {radius: css.borderTopLeftRadius, background: css.backgroundImage, border: css.borderTopStyle}; }")
            assert voice_style["radius"] == "16px", voice_style
            assert "linear-gradient" in voice_style["background"], voice_style
            assert "rgb(124, 58, 237)" in voice_style["background"], voice_style
            assert "rgb(37, 99, 235)" in voice_style["background"], voice_style
            assert "rgb(8, 145, 178)" in voice_style["background"], voice_style
            assert voice_style["border"] == "solid", voice_style
            voice_button = voice_shell.locator(
                '[data-testid="stAudioInputActionButton"][aria-label="Record"]'
            )
            voice_button.wait_for(state="visible", timeout=12_000)
            waveform_surface = voice_shell.locator('[data-testid="stAudioInputWaveSurfer"]')
            waveform_metrics = waveform_surface.evaluate(
                """element => {
                    const style = getComputedStyle(element);
                    const rect = element.getBoundingClientRect();
                    return {
                        display: style.display,
                        visibility: style.visibility,
                        width: rect.width,
                        height: rect.height
                    };
                }"""
            )
            # Preserve Streamlit's native state: WaveSurfer stays hidden while idle,
            # then becomes measurable and visible only after recording starts.
            assert waveform_metrics["display"] == "none", waveform_metrics
            assert "An error has occurred, please try again." not in composer_panel.inner_text() + composer_actions.inner_text()

            send_box = send_button.bounding_box()
            voice_box = voice_button.bounding_box()
            voice_shell_box = voice_shell.bounding_box()
            assert send_box and voice_box and voice_shell_box, {
                "send": send_box,
                "voice": voice_box,
                "voice_shell": voice_shell_box,
            }
            assert 124 <= voice_shell_box["width"] <= 132, voice_shell_box
            original_voice_shell_height = 118.453125
            measured_reduction = (1 - voice_shell_box["height"] / original_voice_shell_height) * 100
            print(
                "VOICE_RECORDER_OUTER_HEIGHT_PX="
                f"{voice_shell_box['height']:.2f}; BASELINE_PX={original_voice_shell_height:.2f}; "
                f"REDUCTION_PERCENT={measured_reduction:.2f}"
            )
            assert measured_reduction >= 50.0, voice_shell_box
            assert 16 <= voice_box["width"] <= 24, voice_box
            assert 16 <= voice_box["height"] <= 24, voice_box
            voice_label = voice_shell.get_by_text("🎙️ تسجيل صوتي", exact=True)
            voice_label.wait_for(state="visible", timeout=5_000)

            voice_label_style = voice_label.evaluate(
                """element => {
                    const style = getComputedStyle(element);
                    return {
                        fontSize: parseFloat(style.fontSize),
                        fontWeight: style.fontWeight,
                        whiteSpace: style.whiteSpace,
                        outerHTML: element.outerHTML,
                    };
                }"""
            )
            assert 10 <= voice_label_style["fontSize"] <= 16, voice_label_style
            assert int(voice_label_style["fontWeight"]) >= 700, voice_label_style
            assert voice_label_style["whiteSpace"] == "nowrap", voice_label_style

            # Send remains readable; the original native audio input owns
            # its action icons, playback and waveform layout.
            send_text = send_button.inner_text().strip()
            send_visual = send_button.evaluate(
                """element => {
                    const style = getComputedStyle(element);
                    const rect = element.getBoundingClientRect();
                    const label = element.querySelector('[data-testid="stMarkdownContainer"]');
                    const labelStyle = label ? getComputedStyle(label) : null;
                    return {
                        text: element.innerText,
                        backgroundImage: style.backgroundImage,
                        borderRadius: style.borderRadius,
                        whiteSpace: style.whiteSpace,
                        overflow: style.overflow,
                        width: rect.width,
                        height: rect.height,
                        labelWhiteSpace: labelStyle?.whiteSpace || "",
                        labelOverflow: labelStyle?.overflow || "",
                        labelFontSize: labelStyle?.fontSize || "",
                        labelTextWidth: (() => {
                            if (!label) return 0;
                            const textNode = label.querySelector("p") || label;
                            const range = document.createRange();
                            range.selectNodeContents(textNode);
                            return range.getBoundingClientRect().width;
                        })(),
                        buttonContentWidth: rect.width
                            - parseFloat(style.paddingLeft)
                            - parseFloat(style.paddingRight),
                    };
                }"""
            )
            assert "إرسال إلى المجلس" in send_text, send_visual
            assert send_box["width"] > 0, {"send": send_box, "visual": send_visual}
            horizontal_overlap = min(send_box["x"] + send_box["width"], voice_box["x"] + voice_box["width"]) - max(send_box["x"], voice_box["x"])
            vertical_overlap = min(send_box["y"] + send_box["height"], voice_box["y"] + voice_box["height"]) - max(send_box["y"], voice_box["y"])
            assert horizontal_overlap <= 1 or vertical_overlap <= 1, {
                "send": send_box, "voice": voice_box,
                "horizontal_overlap": horizontal_overlap,
                "vertical_overlap": vertical_overlap,
            }
            assert send_visual["whiteSpace"] == "nowrap", send_visual
            assert send_visual["labelWhiteSpace"] == "nowrap", send_visual
            assert float(send_visual["labelFontSize"].replace("px", "")) >= 14, send_visual
            assert send_visual["labelTextWidth"] <= send_visual["buttonContentWidth"] + 2, send_visual
            assert send_visual["borderRadius"] in {"14px", "0.875rem"}, send_visual
            assert "linear-gradient" in send_visual["backgroundImage"], send_visual

            record_visual = voice_button.evaluate(
                """element => {
                    const style = getComputedStyle(element);
                    const rect = element.getBoundingClientRect();
                    return {
                        backgroundImage: style.backgroundImage,
                        borderRadius: style.borderRadius,
                        width: rect.width,
                        height: rect.height,
                        disabled: element.disabled === true
                            || element.getAttribute("aria-disabled") === "true",
                        ariaLabel: element.getAttribute("aria-label"),
                        visibleArabicLabel: getComputedStyle(element, "::after").content,
                        sameForm: !!element.closest('[data-testid="stForm"]'),
                    };
                }"""
            )
            diagnostics["record_visual"] = record_visual
            assert record_visual["ariaLabel"] == "Record", record_visual
            assert "تسجيل صوتي" not in record_visual["visibleArabicLabel"], record_visual
            assert record_visual["disabled"] is False, record_visual
            assert record_visual["sameForm"] is False, record_visual
            assert record_visual["backgroundImage"] == "none", record_visual
            assert 16 <= record_visual["width"] <= 24, record_visual
            assert 16 <= record_visual["height"] <= 24, record_visual

            # There is one live recorder and one action while idle. The native
            # Record button must actually enter its Stop state with the granted
            # synthetic microphone; this proves capture starts, not just styling.
            send_control_state = page.evaluate(
                """({sendSelector, voiceSelector}) => {
                    const send = document.querySelector(sendSelector);
                    const voice = document.querySelector(voiceSelector);
                    const sendControl = send?.closest('[data-testid="stButton"]');
                    const rect = sendControl?.getBoundingClientRect();
                    return {
                        sendIsStandardButton: !!sendControl,
                        sendInForm: !!send?.closest('[data-testid="stForm"]'),
                        voiceOutsideForm: !voice?.closest('[data-testid="stForm"]'),
                        sendControlWidth: rect?.width || 0,
                        voiceActionCount: document.querySelectorAll(
                            '[data-testid="stAudioInputActionButton"]'
                        ).length,
                        audioInputCount: document.querySelectorAll(
                            '[data-testid="stAudioInput"]'
                        ).length,
                    };
                }""",
                {
                    "sendSelector": '.st-key-council-composer-actions [data-testid="stButton"] button',
                    "voiceSelector": '.st-key-council-composer-voice-button [data-testid="stAudioInputActionButton"][aria-label="Record"]',
                },
            )
            diagnostics["send_control_state"] = send_control_state
            diagnostics["send_box"] = send_box
            diagnostics["voice_box"] = voice_box
            assert send_control_state["sendIsStandardButton"] is True, send_control_state
            assert send_control_state["sendInForm"] is False, send_control_state
            assert send_control_state["voiceOutsideForm"] is True, send_control_state
            assert send_control_state["voiceActionCount"] == 1, send_control_state
            assert send_control_state["audioInputCount"] == 1, send_control_state

            voice_button.click()
            stop_button = voice_shell.locator(
                '[data-testid="stAudioInputActionButton"][aria-label="Stop recording"]'
            )
            stop_button.wait_for(state="visible", timeout=10_000)
            stop_visual = stop_button.evaluate(
                """element => ({
                    disabled: element.disabled === true
                        || element.getAttribute("aria-disabled") === "true",
                    visibleArabicLabel: getComputedStyle(element, "::after").content,
                    sameForm: !!element.closest('[data-testid="stForm"]'),
                    width: element.getBoundingClientRect().width
                })"""
            )
            diagnostics["stop_visual"] = stop_visual
            assert stop_visual["disabled"] is False, stop_visual
            assert "إيقاف التسجيل" not in stop_visual["visibleArabicLabel"], stop_visual
            assert stop_visual["sameForm"] is False, stop_visual
            assert 16 <= stop_visual["width"] <= 24, stop_visual
            active_waveform = waveform_surface.evaluate(
                """element => ({
                    display: getComputedStyle(element).display,
                    width: element.getBoundingClientRect().width,
                    height: element.getBoundingClientRect().height
                })"""
            )
            assert active_waveform["display"] == "block", active_waveform
            assert active_waveform["width"] > 0 and active_waveform["height"] > 0, active_waveform

            page.wait_for_timeout(900)
            stop_button.click()
            voice_button = voice_shell.locator(
                '[data-testid="stAudioInputActionButton"][aria-label="Record"]'
            )
            voice_button.wait_for(state="visible", timeout=10_000)
            play_button = voice_shell.locator(
                '[data-testid="stAudioInputActionButton"][aria-label="Play"]'
            )
            play_button.wait_for(state="visible", timeout=10_000)
            play_box = play_button.bounding_box()
            assert play_box and 16 <= play_box["width"] <= 24, play_box
            # A real preview action appears only after a non-empty recording
            # has been finalized; exercise it and confirm playback can pause.
            play_button.click()
            pause_button = voice_shell.locator(
                '[data-testid="stAudioInputActionButton"][aria-label="Pause"]'
            )
            pause_button.wait_for(state="visible", timeout=10_000)
            pause_button.click()
            play_button.wait_for(state="visible", timeout=10_000)
            # The server must retain the completed audio blob before the user
            # presses Send; otherwise the next form submit sees no text or audio.
            pending_notice = page.locator(".st-key-council-composer-feedback").get_by_text(
                "التسجيل محفوظ، لكن Gemini لم يُكمل التفريغ.",
                exact=False,
            )
            pending_notice.wait_for(state="visible", timeout=12_000)
            assert composer_actions.locator('[data-testid="stAudioInput"]').count() == 1
            discard = composer_panel.get_by_role("button", name="🗑️ مسح النص · حذف التسجيلات والتفريغات")
            discard.wait_for(state="visible", timeout=10_000)
            # Restore the original discard capability without adding a second Send.
            discard.click()
            pending_notice.wait_for(state="hidden", timeout=12_000)
            voice_shell.locator(
                '[data-testid="stAudioInputActionButton"][aria-label="Record"]'
            ).wait_for(state="visible", timeout=10_000)
            # With no provider credentials this fixture leaves Send disabled;
            # record, preview and discard never dispatch a Request.
            assert send_button.is_disabled()
            cycle = page.locator("#ai-council-submission-cycle")
            assert cycle.get_attribute("data-pending") == "false"
            assert len(page.locator('[data-testid="stAudioInputActionButton"]').all()) <= 2

            dimensions = page.evaluate(
                """() => {
                    const row = document.querySelector(".st-key-council-composer-actions [data-testid='stHorizontalBlock']");
                    return {
                        viewportWidth: window.innerWidth,
                        documentWidth: document.documentElement.scrollWidth,
                        bodyWidth: document.body.scrollWidth,
                        actionRowWidth: row?.clientWidth || 0,
                        actionRowScrollWidth: row?.scrollWidth || 0
                    };
                }"""
            )
            # Streamlit native audio controls can report up to 3 CSS px of
            # internal scrollWidth rounding while the 390px page remains
            # within the viewport; the document/body bounds below stay strict.
            assert dimensions["actionRowScrollWidth"] <= dimensions["actionRowWidth"] + 4, dimensions
            diagnostics["dimensions"] = dimensions
            assert dimensions["documentWidth"] <= dimensions["viewportWidth"] + 3, dimensions
            assert dimensions["bodyWidth"] <= dimensions["viewportWidth"] + 3, dimensions
        except Exception:
            artifact_dir.mkdir(parents=True, exist_ok=True)
            try:
                diagnostics["page_url"] = page.url
                diagnostics["composer_html"] = page.locator(
                    ".st-key-council-composer-panel"
                ).evaluate("element => element.outerHTML.slice(0, 30000)")
                diagnostics["action_row_html"] = page.locator(
                    ".st-key-council-composer-actions"
                ).evaluate("element => element.outerHTML.slice(0, 16000)")
                diagnostics["actions"] = page.locator(
                    '[data-testid="stAudioInputActionButton"]'
                ).evaluate_all(
                    """elements => elements.map(element => ({
                        ariaLabel: element.getAttribute("aria-label"),
                        disabled: element.disabled,
                        outerHTML: element.outerHTML,
                        width: element.getBoundingClientRect().width,
                        height: element.getBoundingClientRect().height,
                    }))"""
                )
            except Exception as diagnostic_error:
                diagnostics["diagnostic_error_type"] = type(diagnostic_error).__name__
            (artifact_dir / "voice-composer-dom-diagnostics.json").write_text(
                json.dumps(diagnostics, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
            page.screenshot(
                path=str(artifact_dir / "voice-composer-layout-failure.png"),
                full_page=True,
            )
            raise
        finally:
            context.close()
            browser.close()



def test_real_council_desktop_layout_is_centered_and_composer_led(local_council_app):
    """Exercise the actual Streamlit page at a desktop viewport, without credentials."""
    from playwright.sync_api import sync_playwright

    artifact_dir = ROOT / "artifacts" / "desktop-acceptance"
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        context = browser.new_context(
            viewport={"width": 1365, "height": 900},
            device_scale_factor=1,
            is_mobile=False,
            has_touch=False,
        )
        page = context.new_page()
        try:
            page.goto(local_council_app, wait_until="domcontentloaded", timeout=30_000)
            brand = page.locator(".st-key-council-brand")
            brand.wait_for(state="visible", timeout=45_000)
            image = brand.locator("img").first
            image.wait_for(state="visible", timeout=10_000)
            brand_metrics = image.evaluate(
                """element => {
                    const rect = element.getBoundingClientRect();
                    const main = document.querySelector('[data-testid="stMain"] .block-container');
                    const mainRect = main.getBoundingClientRect();
                    return {
                        left: rect.left,
                        right: rect.right,
                        width: rect.width,
                        height: rect.height,
                        viewportWidth: window.innerWidth,
                        mainLeft: mainRect.left,
                        mainWidth: mainRect.width,
                        complete: element.complete,
                        naturalWidth: element.naturalWidth,
                        naturalHeight: element.naturalHeight,
                        devicePixelRatio: window.devicePixelRatio,
                        scrollWidth: document.documentElement.scrollWidth
                    };
                }"""
            )
            assert brand_metrics["complete"], brand_metrics
            assert brand_metrics["naturalWidth"] >= brand_metrics["width"] * brand_metrics["devicePixelRatio"], brand_metrics
            assert brand_metrics["naturalHeight"] >= brand_metrics["height"] * brand_metrics["devicePixelRatio"], brand_metrics
            assert brand_metrics["width"] <= 522, brand_metrics
            expected_brand_left = brand_metrics["mainLeft"] + (
                brand_metrics["mainWidth"] - brand_metrics["width"]
            ) / 2
            assert abs(brand_metrics["left"] - expected_brand_left) <= 3, brand_metrics

            heading = page.get_by_role("heading", name="غرفة المجلس")
            heading_box = heading.bounding_box()
            assert heading_box and heading_box["y"] >= brand_metrics["height"] - 1, {
                "heading": heading_box,
                "brand": brand_metrics,
            }

            composer = page.locator('textarea[aria-label="💬 رسالة المجلس"]').last
            composer_box = composer.bounding_box()
            send_button = page.get_by_role("button", name="📨 إرسال إلى المجلس")
            send_box = send_button.bounding_box()
            assert composer_box and send_box, {
                "composer": composer_box,
                "send": send_box,
            }
            assert composer_box["y"] < 900, composer_box
            assert send_box["y"] < 900, send_box
            assert not send_button.is_enabled(), "No-provider desktop fixture must fail closed."

            dimensions = page.evaluate(
                """() => ({
                    viewportWidth: window.innerWidth,
                    documentWidth: document.documentElement.scrollWidth,
                    bodyWidth: document.body.scrollWidth
                })"""
            )
            assert dimensions["documentWidth"] <= dimensions["viewportWidth"] + 3, dimensions
            assert dimensions["bodyWidth"] <= dimensions["viewportWidth"] + 3, dimensions
        except Exception:
            artifact_dir.mkdir(parents=True, exist_ok=True)
            page.screenshot(
                path=str(artifact_dir / "desktop-acceptance-failure.png"),
                full_page=True,
            )
            raise
        finally:
            context.close()
            browser.close()
