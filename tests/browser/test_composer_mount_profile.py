"""Isolated browser CPU attribution for the Council composer-mount interval.

The test starts the real Streamlit entrypoint locally with provider/Auth secrets
removed. Browser requests are restricted to that local origin. It never clicks
Send, opens History, reads user data, or stores a raw CPU profile or trace.
Only bounded timing/resource aggregates and coarse script-origin categories
are printed; URLs, function names, source text, DOM content and form values are
never emitted.
"""
from __future__ import annotations

from collections import defaultdict
import json
import math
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


def _script_category(raw_url: str, app_origin: str) -> str:
    """Reduce a CPU-profile frame URL to a fixed privacy-safe category."""
    if not raw_url:
        return "inline_or_anonymous"
    try:
        parsed = urlsplit(raw_url)
    except ValueError:
        return "non_http_or_inline"
    if parsed.scheme in ("chrome", "chrome-extension", "devtools"):
        return "browser_internal"
    if parsed.scheme in ("blob", "data"):
        return "inline_or_blob"
    if parsed.scheme in ("http", "https"):
        if f"{parsed.scheme}://{parsed.netloc}" == app_origin:
            return "same_origin"
        return "other_http_origin"
    return "non_http_or_inline"


def _aggregate_cpu_profile(profile: dict, app_origin: str) -> dict:
    nodes = {
        node.get("id"): node
        for node in profile.get("nodes", [])
        if isinstance(node, dict) and node.get("id") is not None
    }
    samples = profile.get("samples") or []
    deltas = profile.get("timeDeltas") or []
    totals: dict[str, dict[str, float | int]] = defaultdict(
        lambda: {"sample_count": 0, "sampled_cpu_ms": 0.0}
    )
    total_cpu_us = 0.0

    for node_id, delta_us in zip(samples, deltas):
        if not isinstance(delta_us, (int, float)) or not math.isfinite(delta_us) or delta_us < 0:
            continue
        node = nodes.get(node_id) or {}
        call_frame = node.get("callFrame") or {}
        category = _script_category(str(call_frame.get("url") or ""), app_origin)
        totals[category]["sample_count"] += 1
        totals[category]["sampled_cpu_ms"] += float(delta_us) / 1000.0
        total_cpu_us += float(delta_us)

    categories = []
    for category in sorted(totals):
        item = totals[category]
        categories.append(
            {
                "category": category,
                "sample_count": int(item["sample_count"]),
                "sampled_cpu_ms": _round_ms(float(item["sampled_cpu_ms"])),
            }
        )

    return {
        "status": "SAMPLED" if total_cpu_us > 0 else "NO_CPU_SAMPLES",
        "sample_count": sum(int(item["sample_count"]) for item in categories),
        "sampled_cpu_ms": _round_ms(total_cpu_us / 1000.0),
        "categories": categories,
    }


def test_profile_only_the_composer_panel_to_textarea_mount_window(
    isolated_no_secrets_council_app,
):
    """Attribute sampled browser CPU without exporting page or source identity."""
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
        cdp = context.new_cdp_session(page)
        profiler_started = False
        try:
            # Enable the profiler before the target interval so setup latency
            # cannot consume the interval we are trying to measure.
            cdp.send("Profiler.enable")
            cdp.send("Profiler.setSamplingInterval", {"interval": 1000})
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
            cdp.send("Profiler.start")
            profiler_started = True
            profiler_start_perf_ms = float(page.evaluate("() => performance.now()"))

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

            end_snapshot = page.evaluate(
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
                    for (const entry of performance.getEntriesByType("resource")) {
                        if (!(entry.startTime < end && entry.startTime + entry.duration >= start)) continue;
                        const allowed = new Set(["script", "css", "link", "img", "fetch", "xmlhttprequest"]);
                        const kind = allowed.has(entry.initiatorType) ? entry.initiatorType : "other";
                        if (!resourceGroups[kind]) {
                            resourceGroups[kind] = {count: 0, transfer_bytes: 0, max_duration_ms: 0};
                        }
                        const group = resourceGroups[kind];
                        group.count += 1;
                        if (Number.isFinite(entry.transferSize) && entry.transferSize > 0) {
                            group.transfer_bytes += entry.transferSize;
                        }
                        group.max_duration_ms = Math.max(group.max_duration_ms, entry.duration || 0);
                    }
                    const resources = Object.keys(resourceGroups).sort().map(kind => ({
                        category: kind,
                        count: resourceGroups[kind].count,
                        transfer_bytes: Math.round(resourceGroups[kind].transfer_bytes),
                        max_duration_ms: Math.round(resourceGroups[kind].max_duration_ms * 10) / 10
                    }));
                    return {
                        app_origin: location.origin,
                        panel_inserted_after_navigation_ms: start,
                        textarea_widget_inserted_after_navigation_ms: end,
                        panel_to_textarea_widget_ms: Math.max(0, end - start),
                        profile_window_end_perf_ms: performance.now(),
                        long_tasks: {
                            count: longTasks.length,
                            total_duration_ms: Math.round(longTaskTotal * 10) / 10,
                            max_duration_ms: Math.round(longTaskMax * 10) / 10
                        },
                        resource_overlaps: resources
                    };
                }"""
            )
            profile_window_end_perf_ms = float(end_snapshot["profile_window_end_perf_ms"])
            stopped = cdp.send("Profiler.stop")
            profiler_started = False

            app_origin = str(end_snapshot["app_origin"])
            cpu = _aggregate_cpu_profile(stopped.get("profile") or {}, app_origin)
            whole_interval_ms = float(end_snapshot["panel_to_textarea_widget_ms"])
            profile_start_offset_ms = max(
                0.0,
                profiler_start_perf_ms
                - float(end_snapshot["panel_inserted_after_navigation_ms"]),
            )
            profiled_wall_ms = max(
                0.0, profile_window_end_perf_ms - profiler_start_perf_ms
            )
            profile_coverage_pct = (
                min(100.0, (profiled_wall_ms / whole_interval_ms) * 100.0)
                if whole_interval_ms > 0
                else 100.0
            )
            report = {
                "schema": "ai-council-composer-mount-browser-profile/v1",
                "scope": "local_no_secrets_loopback_only",
                "panel_to_textarea_widget_ms": _round_ms(whole_interval_ms),
                "profiler_start_offset_after_panel_ms": _round_ms(profile_start_offset_ms),
                "profiled_wall_window_ms": _round_ms(profiled_wall_ms),
                "profile_coverage_pct": round(profile_coverage_pct, 1),
                "long_tasks": end_snapshot["long_tasks"],
                "resource_overlaps": end_snapshot["resource_overlaps"],
                "cpu_profile": cpu,
                "raw_urls_exported": False,
                "function_names_or_source_exported": False,
                "dom_or_form_content_exported": False,
            }
            print("COMPOSER_MOUNT_PROFILE=" + json.dumps(report, sort_keys=True))

            assert whole_interval_ms >= 0, report
            assert profile_start_offset_ms <= min(75.0, whole_interval_ms * 0.2 + 5.0), report
            assert profile_coverage_pct >= 80.0, report
            assert set(item["category"] for item in cpu["categories"]).issubset(
                {
                    "same_origin",
                    "other_http_origin",
                    "inline_or_anonymous",
                    "inline_or_blob",
                    "browser_internal",
                    "non_http_or_inline",
                }
            ), report
            assert all(
                "url" not in key.lower() and "function" not in key.lower()
                for item in cpu["categories"]
                for key in item
            ), report
        finally:
            if profiler_started:
                try:
                    cdp.send("Profiler.stop")
                except Exception:
                    pass
            try:
                cdp.detach()
            except Exception:
                pass
            context.close()
            browser.close()
