"""Isolated browser resource timing for the Council composer-mount interval.

The test starts the real Streamlit entrypoint locally with provider/Auth secrets
removed. Browser requests are restricted to that local origin. It never clicks
Send, opens History, reads user data, and does not create a CPU profile or trace.
Only bounded timing/resource aggregates and browser initiator-type categories
are printed; URLs, function names, source text, DOM content and form values are
never emitted.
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
    "playwright", reason="isolated composer profile requires Playwright Chromium"
)
from playwright.sync_api import sync_playwright


ROOT = Path(__file__).resolve().parents[2]
PROVIDER_AND_ACCOUNT_ENV = (
    "OPENAI_API_KEY",
    "GEMINI_API_KEY",
    "GOOGLE_API_KEY",
    "ANTHROPIC_API_KEY",
    "XAI_API_KEY",
    "GROK_API_KEY",
    "GROQ_API_KEY",
    "KIMI_API_KEY",
    "MOONSHOT_API_KEY",
    "DEEPSEEK_API_KEY",
    "CLOUDFLARE_API_TOKEN",
    "CLOUDFLARE_ACCOUNT_ID",
    "AI_COUNCIL_EXTRA_AGENTS",
    "SUPABASE_AUTH_ENABLED",
    "SUPABASE_URL",
    "SUPABASE_PUBLISHABLE_KEY",
    "SUPABASE_ANON_KEY",
    "SUPABASE_SERVICE_ROLE_KEY",
)


def _round_ms(value: float) -> float:
    return round(max(0.0, float(value)), 1)


@pytest.fixture(scope="module")
def isolated_no_secrets_council_app(tmp_path_factory):
    """Start the actual app on loopback with an isolated home and no credentials."""
    if (ROOT / ".streamlit" / "secrets.toml").exists():
        pytest.fail("Refusing browser profiling because project-local Streamlit secrets exist.")

    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]

    base_url = f"http://127.0.0.1:{port}"
    isolated_home = tmp_path_factory.mktemp("composer-profile-home")
    log_path = tmp_path_factory.mktemp("composer-profile-log") / "streamlit.log"
    env = os.environ.copy()
    env["HOME"] = str(isolated_home)
    env["USERPROFILE"] = str(isolated_home)
    env["STREAMLIT_BROWSER_GATHER_USAGE_STATS"] = "false"
    env["STREAMLIT_CONFIG_DIR"] = str(isolated_home / ".streamlit")
    for name in PROVIDER_AND_ACCOUNT_ENV:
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
            healthy = False
            while time.monotonic() < deadline:
                if process.poll() is not None:
                    break
                try:
                    with urlopen(f"{base_url}/_stcore/health", timeout=1) as response:
                        if response.status == 200:
                            healthy = True
                            break
                except (URLError, TimeoutError, OSError):
                    time.sleep(0.25)

            if not healthy or process.poll() is not None:
                raise RuntimeError(
                    "The isolated local Council process did not become healthy; "
                    "server output is intentionally not emitted."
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


def _allow_only_local_origin(route, expected_port: int) -> None:
    """Abort all browser HTTP(S) requests except the ephemeral loopback app."""
    parsed = urlsplit(route.request.url)
    allowed = (
        parsed.scheme in ("http", "https")
        and parsed.hostname in ("127.0.0.1", "localhost")
        and parsed.port == expected_port
    )
    if allowed:
        route.continue_()
    else:
        route.abort()


def test_capture_composer_mount_resource_timing_without_profiler(
    isolated_no_secrets_council_app,
):
    """Capture exact-interval Long Tasks and resource timing with no CPU profiler."""
    base_url = isolated_no_secrets_council_app
    local_port = urlsplit(base_url).port
    assert local_port is not None

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        context = browser.new_context(
            viewport={"width": 390, "height": 844},
            device_scale_factor=1,
            is_mobile=True,
            has_touch=True,
        )
        context.route(
            "**/*",
            lambda route: _allow_only_local_origin(route, local_port),
        )
        page = context.new_page()
        try:
            page.goto(
                base_url,
                wait_until="domcontentloaded",
                timeout=30_000,
            )
            page.wait_for_function(
                "() => Boolean(document.querySelector('.st-key-council-composer-panel'))",
                polling="raf",
                timeout=60_000,
            )
            page.wait_for_function(
                """() => {
                    const panel = document.querySelector('.st-key-council-composer-panel');
                    return Boolean(panel && panel.querySelector(
                        "[data-testid='stTextArea'] textarea"
                    ));
                }""",
                polling="raf",
                timeout=45_000,
            )
            page.wait_for_function(
                """() => {
                    const report = window.__aiCouncilStartupTelemetry;
                    return Boolean(
                        report &&
                        report.schema === "ai-council-browser-startup-telemetry/v5" &&
                        Number.isFinite(report.composer_panel_dom_inserted_after_navigation_ms) &&
                        Number.isFinite(report.composer_textarea_widget_dom_inserted_after_navigation_ms)
                    );
                }""",
                polling="raf",
                timeout=5_000,
            )

            snapshot = page.evaluate(
                """() => {
                    const report = window.__aiCouncilStartupTelemetry;
                    const start = report.composer_panel_dom_inserted_after_navigation_ms;
                    const end = report.composer_textarea_widget_dom_inserted_after_navigation_ms;
                    const longTasks = performance.getEntriesByType("longtask").filter(
                        entry => entry.startTime < end && entry.startTime + entry.duration >= start
                    );
                    let longTaskTotal = 0;
                    let longTaskMax = 0;
                    for (const entry of longTasks) {
                        longTaskTotal += entry.duration;
                        longTaskMax = Math.max(longTaskMax, entry.duration);
                    }

                    const resourceGroups = Object.create(null);
                    const allowedInitiators = new Set([
                        "script", "css", "link", "img", "fetch", "xmlhttprequest"
                    ]);
                    for (const entry of performance.getEntriesByType("resource")) {
                        if (!(entry.startTime < end && entry.startTime + entry.duration >= start)) continue;
                        const kind = allowedInitiators.has(entry.initiatorType)
                            ? entry.initiatorType
                            : "other";
                        if (!resourceGroups[kind]) {
                            resourceGroups[kind] = {
                                count: 0,
                                transfer_bytes: 0,
                                max_duration_ms: 0
                            };
                        }
                        const group = resourceGroups[kind];
                        group.count += 1;
                        if (Number.isFinite(entry.transferSize) && entry.transferSize > 0) {
                            group.transfer_bytes += entry.transferSize;
                        }
                        group.max_duration_ms = Math.max(
                            group.max_duration_ms,
                            Number.isFinite(entry.duration) ? entry.duration : 0
                        );
                    }

                    const resources = Object.keys(resourceGroups).sort().map(kind => ({
                        category: kind,
                        count: resourceGroups[kind].count,
                        transfer_bytes: Math.round(resourceGroups[kind].transfer_bytes),
                        max_duration_ms: Math.round(
                            resourceGroups[kind].max_duration_ms * 10
                        ) / 10
                    }));

                    return {
                        panel_to_textarea_widget_ms: Math.max(0, end - start),
                        long_tasks: {
                            count: longTasks.length,
                            total_duration_ms: Math.round(longTaskTotal * 10) / 10,
                            max_duration_ms: Math.round(longTaskMax * 10) / 10
                        },
                        resource_overlaps: resources
                    };
                }"""
            )

            report = {
                "schema": "ai-council-composer-mount-resource-profile/v1",
                "scope": "local_no_secrets_loopback_only",
                "panel_to_textarea_widget_ms": _round_ms(
                    snapshot["panel_to_textarea_widget_ms"]
                ),
                "long_tasks": snapshot["long_tasks"],
                "resource_overlaps": snapshot["resource_overlaps"],
                "raw_urls_exported": False,
                "function_names_or_source_exported": False,
                "dom_or_form_content_exported": False,
            }
            print("COMPOSER_MOUNT_RESOURCE_PROFILE=" + json.dumps(report, sort_keys=True))

            assert report["panel_to_textarea_widget_ms"] >= 0, report
            assert set(item["category"] for item in report["resource_overlaps"]).issubset(
                {"script", "css", "link", "img", "fetch", "xmlhttprequest", "other"}
            ), report
            assert all(
                "url" not in key.lower()
                for item in report["resource_overlaps"]
                for key in item
            ), report
        finally:
            context.close()
            browser.close()
