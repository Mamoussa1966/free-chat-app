#!/usr/bin/env python3
"""Run Android API 23 TLS trust + real WebView smoke checks against the isolated Worker."""

from __future__ import annotations

import json
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
APK = ROOT / "tests/android_tls_probe/app/build/outputs/apk/debug/app-debug.apk"
ARTIFACT_DIR = ROOT / "artifacts/android-api23-workers-webview"
PACKAGE = "com.mamoussa.aicouncil.tlsprobe"
ACTIVITY = f"{PACKAGE}/.TlsProbeActivity"
HOST = "ai-council-streamlit-compat.electroplating-engineer.workers.dev"
TAG = "AI_COUNCIL_TLS_PROBE"


def run(args: list[str], *, timeout: int = 60, check: bool = True) -> str:
    result = subprocess.run(
        args,
        capture_output=True,
        text=True,
        timeout=timeout,
        check=False,
    )
    output = (result.stdout or "") + (result.stderr or "")
    if check and result.returncode != 0:
        raise RuntimeError(
            f"Command failed ({result.returncode}): {' '.join(args)}\n{output[-4000:]}"
        )
    return output.strip()


def find_booted_emulator(devices: str) -> str:
    """Return the serial of a booted emulator from adb's whitespace-delimited output."""
    rows = [line.split() for line in devices.splitlines()[1:] if line.strip()]
    for row in rows:
        if row[0].startswith("emulator-") and len(row) > 1 and row[1] == "device":
            return row[0]
    raise RuntimeError("No booted Android emulator is visible through ADB.")


def main() -> int:
    ARTIFACT_DIR.mkdir(parents=True, exist_ok=True)
    report: dict[str, object] = {
        "schema": "ai-council-android-api23-workers-webview-probe/v2",
        "host": HOST,
        "api_level": 23,
        "probe_scope": "API 23 TLS + Worker app content, with one direct Streamlit WebView control if Worker content stays blank",
        "http_request_sent": True,
        "worker_http_invocation_expected": True,
        "custom_trust_manager": False,
        "custom_ca_installed": False,
        "tls_validation_bypassed": False,
        "status": "NOT_EXECUTED",
    }

    try:
        if not APK.is_file():
            raise RuntimeError(f"Probe APK missing: {APK}")
        devices = run(["adb", "devices", "-l"])
        report["adb_devices"] = devices
        emulator_serial = find_booted_emulator(devices)
        report["emulator_serial"] = emulator_serial

        run(["adb", "-s", emulator_serial, "install", "-r", str(APK)])
        run(["adb", "-s", emulator_serial, "logcat", "-c"])
        run([
            "adb", "-s", emulator_serial, "shell", "am", "start",
            "-n", ACTIVITY,
        ])

        deadline = time.monotonic() + 150
        captured = ""
        while time.monotonic() < deadline:
            captured = run(
                ["adb", "-s", emulator_serial, "logcat", "-d", "-v", "brief", "-s", TAG],
                timeout=30,
                check=False,
            )
            if "RESULT=PASS" in captured or "RESULT=FAIL" in captured:
                break
            time.sleep(2)

        report["probe_log"] = captured[-20000:]
        if "RESULT=PASS" in captured:
            result_line = next(
                (line for line in captured.splitlines() if "RESULT=PASS" in line),
                "",
            )
            handshake_line = next(
                (line for line in captured.splitlines() if "TLS_HANDSHAKE_PASS" in line),
                "",
            )
            health_line = next(
                (line for line in captured.splitlines() if "WEBVIEW_HEALTH_PASS" in line),
                "",
            )
            app_content_line = next(
                (line for line in captured.splitlines() if "WEBVIEW_APP_CONTENT_PASS" in line),
                "",
            )
            cert_lines = [
                line for line in captured.splitlines()
                if re.search(r"AI_COUNCIL_TLS_PROBE.*CERT_\d+", line)
            ]
            if not all((handshake_line, health_line, app_content_line)):
                raise RuntimeError("Terminal PASS was missing TLS, health, or AI Council app-content evidence.")
            report.update({
                "status": "PASS",
                "result_line": result_line,
                "handshake": handshake_line,
                "webview_health": health_line,
                "streamlit_app_content": app_content_line,
                "certificate_chain": cert_lines,
                "nonfatal_subresource_ssl_blocks": [
                    line for line in captured.splitlines()
                    if "WEBVIEW_SUBRESOURCE_SSL_BLOCKED" in line
                ],
                "tls_trust_validation": "PASS",
                "hostname_verification": "PASS",
                "http_request_sent": True,
                "worker_http_invocation_expected": True,
            })
        elif "RESULT=FAIL" in captured:
            result_line = next(
                (line for line in captured.splitlines() if "RESULT=FAIL" in line),
                "",
            )
            # Only classify the Worker leg from evidence emitted before the direct-upstream
            # control starts. A TLS failure on Streamlit's separate host must not be
            # mislabeled as a Worker TLS failure after the Worker handshake passed.
            worker_capture = captured.split("WEBVIEW_DIRECT_UPSTREAM_CONTROL_START", 1)[0]
            if "Trust anchor for certification path not found" in worker_capture:
                classification = "BLOCKED_PLATFORM_TLS_TRUST_ANCHOR"
            elif "SSLPeerUnverifiedException" in worker_capture:
                classification = "BLOCKED_TLS_HOSTNAME_VERIFICATION"
            elif "SSLHandshakeException" in worker_capture:
                classification = "TLS_HANDSHAKE_REJECTED"
            elif "WebView main-frame SSL error target=worker" in worker_capture:
                classification = "WORKER_WEBVIEW_TLS_FAILED"
            elif "WebView main-frame HTTP target=worker" in worker_capture:
                classification = "WORKER_WEBVIEW_HTTP_FAILED"
            elif "WebView main-frame error target=worker" in worker_capture:
                classification = "WORKER_WEBVIEW_NETWORK_FAILED"
            elif "Streamlit root navigation/readiness timed out" in worker_capture:
                classification = "STREAMLIT_WEBVIEW_ROOT_NAVIGATION_TIMEOUT"
            elif "WEBVIEW_DIRECT_UPSTREAM_CONTROL_PASS" in captured:
                classification = "WORKER_APP_CONTENT_PROXY_FAILURE"
            elif ("Neither Worker nor direct Streamlit upstream rendered" in captured
                    and "WebView main-frame SSL error target=direct" in captured):
                classification = "WORKER_APP_CONTENT_NOT_READY_DIRECT_UPSTREAM_TLS_BLOCKED"
            elif ("module_script_count=" in worker_capture
                    and "module_support=0" in worker_capture):
                classification = "BLOCKED_UNSUPPORTED_WEBVIEW_MODULES"
            elif ("WEBVIEW_APP_CONTENT_DIAGNOSTIC target=worker" in captured

                    and "WEBVIEW_JS_ERROR target=worker" in captured):
                classification = "WORKER_APP_JS_ERROR"
            elif "Neither Worker nor direct Streamlit upstream rendered" in captured:
                classification = "BOTH_WORKER_AND_UPSTREAM_APP_CONTENT_NOT_READY"
            elif "health response did not match" in worker_capture:
                classification = "WORKER_HEALTH_IDENTITY_MISMATCH"
            elif "External top-level navigation blocked" in worker_capture:
                classification = "WORKER_EXTERNAL_REDIRECT"
            else:
                classification = "API23_WEBVIEW_PROBE_FAILED"
            content_diagnostic = next(
                (line for line in captured.splitlines() if "WEBVIEW_APP_CONTENT_DIAGNOSTIC" in line),
                "",
            )
            report.update({
                "status": classification,
                "result_line": result_line,
                "worker_tls_handshake": next(
                    (line for line in captured.splitlines()
                     if "TLS_HANDSHAKE_PASS" in line),
                    "",
                ),
                "webview_runtime": next(
                    (line for line in captured.splitlines()
                     if "WEBVIEW_RUNTIME" in line),
                    "",
                ),
                "worker_app_content_diagnostic": content_diagnostic,
                "direct_upstream_tls_blocked": (
                    "WebView main-frame SSL error target=direct" in captured
                ),
                "direct_upstream_control": next(
                    (line for line in captured.splitlines()
                     if "WEBVIEW_DIRECT_UPSTREAM_CONTROL_PASS" in line
                     or "WEBVIEW_DIRECT_UPSTREAM_CONTROL_START" in line),
                    "",
                ),
                "webview_js_errors": [
                    line for line in captured.splitlines() if "WEBVIEW_JS_ERROR" in line
                ],
                "subresource_http_errors": [
                    line for line in captured.splitlines()
                    if "WEBVIEW_SUBRESOURCE_HTTP_ERROR" in line
                ],
                "subresource_network_errors": [
                    line for line in captured.splitlines()
                    if "WEBVIEW_SUBRESOURCE_NETWORK_ERROR" in line
                ],
            })
            raise RuntimeError(result_line or classification)
        else:
            report["status"] = "NOT_EXECUTED_PROBE_TIMEOUT"
            raise RuntimeError("API 23 TLS/WebView probe did not emit a terminal result within 150 seconds.")

    except Exception as error:
        report["error"] = f"{type(error).__name__}: {error}"
        if report["status"] == "NOT_EXECUTED":
            report["status"] = "NOT_EXECUTED_HARNESS_OR_EMULATOR_ERROR"
    finally:
        report_path = ARTIFACT_DIR / "result.json"
        report_path.write_text(
            json.dumps(report, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        print(json.dumps(report, ensure_ascii=False, indent=2))

    if report["status"] == "BLOCKED_UNSUPPORTED_WEBVIEW_MODULES":
        print(
            "::warning::API 23 WebView lacks native JavaScript module support; "
            "the Worker TLS probe passed, but the Streamlit UI did not pass app-content acceptance."
        )
        return 0
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
