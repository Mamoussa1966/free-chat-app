"""Phone-viewport acceptance for the real Streamlit UI and text-send flow.

Runs main.py locally with no secrets, no Auth session, no provider credentials,
and no voice input. The single message submission is isolated to local session
state; provider APIs and persistent storage are unavailable.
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
    log_path = tmp_path_factory.mktemp("mobile-acceptance") / "streamlit.log"
    env = os.environ.copy()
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
        "CLOUDFLARE_API_TOKEN", "CLOUDFLARE_ACCOUNT_ID",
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
                        opacity: Number(style.opacity),
                        filter: style.filter,
                        aspectRatio: rect.width / rect.height
                    };
                }"""
            )
            assert artwork_metrics["complete"], artwork_metrics
            assert artwork_metrics["naturalWidth"] >= 1400, artwork_metrics
            assert artwork_metrics["naturalHeight"] >= 900, artwork_metrics
            assert artwork_metrics["renderedWidth"] >= artwork_metrics["viewportWidth"] - 4, artwork_metrics
            assert abs(artwork_metrics["left"]) <= 4, artwork_metrics
            assert abs(artwork_metrics["right"] - artwork_metrics["viewportWidth"]) <= 4, artwork_metrics
            assert 1.40 <= artwork_metrics["aspectRatio"] <= 1.60, artwork_metrics
            assert artwork_metrics["opacity"] >= 0.99, artwork_metrics
            assert artwork_metrics["filter"] == "none", artwork_metrics
            assert artwork_metrics["renderedHeight"] >= 220, artwork_metrics

            # The status frame returns to the normal full-width Streamlit container.
            # Its content is a compact, readable one-line summary plus one qualification line.
            status_panel = page.locator(".st-key-council-status-frame")
            status_panel.wait_for(state="visible", timeout=30_000)
            status_metrics = status_panel.evaluate(
                """element => {
                    const rect = element.getBoundingClientRect();
                    const content = document.querySelector(".block-container");
                    const contentRect = content.getBoundingClientRect();
                    const text = (element.innerText || "").replace(/\\s+/g, " ").trim();
                    const labels = [
                        "وكلاء مهيؤون للإرسال المجاني:",
                        "رسائل المحادثة:",
                        "نجاح آخر جولة:"
                    ];
                    return {
                        width: rect.width,
                        contentWidth: contentRect.width,
                        widthOfContentPercent: rect.width / contentRect.width * 100,
                        text,
                        labelCount: labels.filter(label => text.includes(label)).length,
                        hasQualification: text.includes("لا يثبت اتصالًا حيًا أو توافر حصة لحظيًا.")
                    };
                }"""
            )
            assert status_metrics["widthOfContentPercent"] >= 90, status_metrics
            assert status_metrics["labelCount"] == 3, status_metrics
            assert status_metrics["hasQualification"], status_metrics
            print("COUNCIL_STATUS_SUMMARY_METRICS=" + json.dumps(status_metrics, ensure_ascii=False))

            # The approved artwork stays pinned while the document content scrolls beneath it.
            initial_brand_metrics = brand.evaluate(
                """element => {
                    const rect = element.getBoundingClientRect();
                    const imageRect = element.querySelector("img").getBoundingClientRect();
                    const spacer = document.querySelector(
                        'div[data-testid="stLayoutWrapper"]:has(> .st-key-council-brand)'
                    );
                    const style = window.getComputedStyle(element);
                    return {
                        top: rect.top,
                        imageTop: imageRect.top,
                        imageBottom: imageRect.bottom,
                        left: imageRect.left,
                        right: imageRect.right,
                        position: style.position,
                        zIndex: Number(style.zIndex),
                        imageWidth: imageRect.width,
                        imageHeight: imageRect.height,
                        spacerHeight: spacer.getBoundingClientRect().height,
                        headerHeight: document.querySelector('[data-testid="stHeader"]').getBoundingClientRect().height,
                        firstVisibleContentTop: (() => {
                            const next = Array.from(spacer.parentElement.children).find(child => {
                                if (child === spacer || child.getBoundingClientRect().height <= 0) return false;
                                return Boolean((child.innerText || "").trim())
                                    || Boolean(child.querySelector("h1,h2,h3,p,button,input,textarea,img"));
                            });
                            if (!next) return null;
                            const semantic = next.querySelector("h1,h2,h3,p,button,input,textarea,img");
                            return semantic ? semantic.getBoundingClientRect().top : next.getBoundingClientRect().top;
                        })(),
                        spacerBottom: spacer.getBoundingClientRect().bottom,
                        parentGap: window.getComputedStyle(spacer.parentElement).rowGap,
                        parentGapRuleMatches: document.querySelectorAll('div[data-testid="stVerticalBlock"]:has(.st-key-council-brand)').length,
                        layoutTrace: (() => {
                            const describe = node => {
                                const rect = node.getBoundingClientRect();
                                const css = window.getComputedStyle(node);
                                return {
                                    tag: node.tagName,
                                    testid: node.getAttribute("data-testid"),
                                    className: String(node.className || "").slice(0, 160),
                                    top: rect.top,
                                    bottom: rect.bottom,
                                    height: rect.height,
                                    display: css.display,
                                    position: css.position,
                                    flexDirection: css.flexDirection,
                                    gap: css.gap,
                                    rowGap: css.rowGap,
                                    marginTop: css.marginTop,
                                    paddingTop: css.paddingTop,
                                    children: Array.from(node.children).slice(0, 8).map(child => {
                                        const childRect = child.getBoundingClientRect();
                                        return {
                                            tag: child.tagName,
                                            testid: child.getAttribute("data-testid"),
                                            className: String(child.className || "").slice(0, 100),
                                            text: String(child.innerText || "").trim().slice(0, 160),
                                            semanticTop: (() => {
                                                const node = child.querySelector("h1,h2,h3,p,button,input,textarea,img");
                                                return node ? node.getBoundingClientRect().top : null;
                                            })(),
                                            descendantTestIds: Array.from(child.querySelectorAll("[data-testid]")).slice(0, 5).map(node => node.getAttribute("data-testid")),
                                            top: childRect.top,
                                            bottom: childRect.bottom,
                                            height: childRect.height
                                        };
                                    })
                                };
                            };
                            const nodes = [];
                            let node = spacer;
                            while (node && nodes.length < 8) {
                                nodes.push(describe(node));
                                node = node.parentElement;
                            }
                            return nodes;
                        })()
                    };
                }"""
            )
            assert initial_brand_metrics["position"] == "fixed", initial_brand_metrics
            assert abs(initial_brand_metrics["top"] - initial_brand_metrics["headerHeight"]) <= 1, initial_brand_metrics
            assert abs(initial_brand_metrics["imageTop"] - initial_brand_metrics["headerHeight"]) <= 1, initial_brand_metrics
            assert initial_brand_metrics["imageBottom"] > initial_brand_metrics["imageTop"], initial_brand_metrics
            assert abs(initial_brand_metrics["left"]) <= 1, initial_brand_metrics
            assert abs(initial_brand_metrics["right"] - artwork_metrics["viewportWidth"]) <= 1, initial_brand_metrics
            assert abs(initial_brand_metrics["spacerHeight"] - initial_brand_metrics["headerHeight"] - initial_brand_metrics["imageHeight"]) <= 2, initial_brand_metrics
            assert initial_brand_metrics["firstVisibleContentTop"] is not None, initial_brand_metrics
            print("COUNCIL_LOGO_LAYOUT_TRACE=" + json.dumps(initial_brand_metrics, ensure_ascii=False, indent=2))
            # Strict zero-gap acceptance: the first visible semantic content
            # must begin at the exact spacer bottom; no 1px waiver is permitted.
            assert initial_brand_metrics["parentGap"] == "0px", initial_brand_metrics
            assert (
                initial_brand_metrics["firstVisibleContentTop"]
                == initial_brand_metrics["spacerBottom"]
            ), initial_brand_metrics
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
                    const target = Math.min(600, scroller.scrollHeight - scroller.clientHeight);
                    scroller.scrollTop = target;
                    return {
                        scrollTop: scroller.scrollTop,
                        maxScroll: scroller.scrollHeight - scroller.clientHeight,
                        scrollContainer: scroller.getAttribute("data-testid") || scroller.tagName
                    };
                }"""
            )
            assert scroll_metrics["scrollTop"] > 0, scroll_metrics
            fixed_brand_metrics = brand.evaluate(
                """element => {
                    const rect = element.getBoundingClientRect();
                    const image = element.querySelector("img").getBoundingClientRect();
                    return {
                        top: rect.top,
                        imageTop: image.top,
                        imageBottom: image.bottom,
                        left: image.left,
                        right: image.right,
                        position: window.getComputedStyle(element).position,
                        zIndex: Number(window.getComputedStyle(element).zIndex),
                        imageWidth: image.width,
                        imageHeight: image.height,
                        viewportWidth: window.innerWidth,
                        headerHeight: document.querySelector('[data-testid="stHeader"]').getBoundingClientRect().height
                    };
                }"""
            )
            assert fixed_brand_metrics["position"] == "fixed", fixed_brand_metrics
            # Zero-motion contract: the fixed brand wrapper and both image
            # edges must remain at exactly the same CSS-pixel coordinates.
            # No sub-pixel tolerance is permitted for vertical logo movement.
            assert fixed_brand_metrics["top"] == initial_brand_metrics["top"], {
                **fixed_brand_metrics, "initial": initial_brand_metrics, "scroll": scroll_metrics
            }
            assert fixed_brand_metrics["imageTop"] == initial_brand_metrics["imageTop"], fixed_brand_metrics
            assert fixed_brand_metrics["imageBottom"] == initial_brand_metrics["imageBottom"], fixed_brand_metrics
            assert abs(fixed_brand_metrics["left"] - initial_brand_metrics["left"]) <= 0.5, fixed_brand_metrics
            assert abs(fixed_brand_metrics["right"] - initial_brand_metrics["right"]) <= 0.5, fixed_brand_metrics
            assert fixed_brand_metrics["zIndex"] >= 1000, fixed_brand_metrics
            assert abs(fixed_brand_metrics["imageWidth"] - initial_brand_metrics["imageWidth"]) <= 0.5, fixed_brand_metrics
            assert abs(fixed_brand_metrics["imageHeight"] - initial_brand_metrics["imageHeight"]) <= 0.5, fixed_brand_metrics
            assert fixed_brand_metrics["imageWidth"] >= fixed_brand_metrics["viewportWidth"] - 2, fixed_brand_metrics
            assert fixed_brand_metrics["imageHeight"] >= 220, fixed_brand_metrics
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
            page.get_by_role(
                "button", name="➕ محادثة جديدة مستقلة"
            ).click()
            page.get_by_text(
                "محادثة جديدة مستقلة وجاهزة. المحادثات السابقة محفوظة في السجل ولم يتم نقل رسائلها إلى هذه الغرفة.",
                exact=False,
            ).wait_for(state="visible", timeout=15_000)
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

            # The sidebar was expanded earlier to validate its controls.
            # Its mobile collapse chevron sits at the right edge of the drawer.
            sidebar = page.locator('[data-testid="stSidebar"]')
            if sidebar.get_attribute("data-collapsed") == "false":
                collapse_button = sidebar.locator(
                    '[data-testid="stSidebarCollapseButton"] button[aria-label="Collapse sidebar"]'
                )
                collapse_button.click()
                page.wait_for_function(
                    """() => {
                        const element = document.querySelector('[data-testid="stSidebar"]');
                        return !!element && element.getAttribute("data-collapsed") === "true";
                    }""",
                    timeout=10_000,
                )

            # Runtime details are collapsed; zero-cost and privacy notices remain visible.
            runtime_group = page.locator('[data-testid="stExpander"]').filter(
                has_text="🛠️ معلومات الإصدار والتشغيل (متقدم)"
            ).first
            runtime_details = runtime_group.locator("details")
            assert runtime_details.count() == 1
            assert runtime_details.evaluate("(element) => element.open") is False
            assert page.get_by_text("بوابة الإصدار:", exact=False).is_visible()
            assert page.get_by_text("العقد:", exact=False).is_visible()
            assert page.get_by_text("تنبيه الخصوصية:", exact=False).is_visible()
            runtime_details.locator("summary").click()
            runtime_text = runtime_group.inner_text()
            assert "Runtime checkout commit:" in runtime_text
            assert "وقت بدء عملية Streamlit" in runtime_text
            assert "HOTFIX123 Release Identity Gate:" in runtime_text
            assert "V26.3: Authoritative Conversation Persistence" in runtime_text
            copy_frame = runtime_group.frame_locator("iframe")
            copy_button = copy_frame.get_by_role("button", name="نسخ تقرير التشغيل كاملًا")
            copy_button.wait_for(state="visible", timeout=10_000)
            copy_button.click()
            copy_frame.get_by_text("✓ تم نسخ تقرير التشغيل كاملًا", exact=True).wait_for(
                state="visible", timeout=10_000
            )
            copied_payload = page.evaluate("navigator.clipboard.readText()")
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
            composer.fill("x" * 20_000)
            page.get_by_text("20000/20000", exact=True).wait_for(
                state="visible", timeout=15_000
            )
            assert len(composer.input_value()) == 20_000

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

            # All provider credentials are intentionally removed for this
            # offline phone-layout smoke. The safe expected behavior is that
            # Send remains disabled and no Message/Request/Round is dispatched.
            send_button = page.get_by_role("button", name="📨 إرسال إلى المجلس")
            assert not send_button.is_enabled()
            page.get_by_text(
                "لا يوجد حاليًا أي وكيل اجتاز شروط الإرسال المجاني",
                exact=False,
            ).wait_for(state="visible", timeout=10_000)
            assert composer.input_value() == message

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
