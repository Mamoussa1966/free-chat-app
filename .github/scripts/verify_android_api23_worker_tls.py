#!/usr/bin/env python3
"""Run an API 23 TLS-only trust/hostname probe; deliberately send no HTTP request."""

from __future__ import annotations

import json
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
APK = ROOT / "tests/android_tls_probe/app/build/outputs/apk/debug/app-debug.apk"
ARTIFACT_DIR = ROOT / "artifacts/android-api23-workers-tls"
PACKAGE = "com.mamoussa.aicouncil.tlsprobe"
ACTIVITY = f"{PACKAGE}/.TlsProbeActivity"
HOST = "ai-council-cloudflare-canary.electroplating-engineer.workers.dev"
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
        "schema": "ai-council-android-api23-workers-tls-probe/v1",
        "host": HOST,
        "api_level": 23,
        "probe_scope": "TCP connect + TLS handshake + default HTTPS hostname verifier only",
        "http_request_sent": False,
        "worker_http_invocation_expected": False,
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

        deadline = time.monotonic() + 90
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

        report["probe_log"] = captured[-16000:]
        if "RESULT=PASS" in captured:
            result_line = next(
                (line for line in captured.splitlines() if "RESULT=PASS" in line),
                "",
            )
            handshake_line = next(
                (line for line in captured.splitlines() if "TLS_HANDSHAKE_PASS" in line),
                "",
            )
            cert_lines = [
                line for line in captured.splitlines()
                if re.search(r"AI_COUNCIL_TLS_PROBE.*CERT_\d+", line)
            ]
            report.update({
                "status": "PASS",
                "result_line": result_line,
                "handshake": handshake_line,
                "certificate_chain": cert_lines,
                "tls_trust_validation": "PASS",
                "hostname_verification": "PASS",
            })
        elif "RESULT=FAIL" in captured:
            result_line = next(
                (line for line in captured.splitlines() if "RESULT=FAIL" in line),
                "",
            )
            if "Trust anchor for certification path not found" in captured:
                classification = "BLOCKED_PLATFORM_TLS_TRUST_ANCHOR"
            elif "SSLPeerUnverifiedException" in captured:
                classification = "BLOCKED_TLS_HOSTNAME_VERIFICATION"
            elif "SSLHandshakeException" in captured:
                classification = "TLS_HANDSHAKE_REJECTED"
            elif "SocketTimeoutException" in captured:
                classification = "TLS_CONNECT_OR_HANDSHAKE_TIMEOUT"
            else:
                classification = "TLS_PROBE_FAILED"
            report.update({
                "status": classification,
                "result_line": result_line,
            })
            raise RuntimeError(result_line or classification)
        else:
            report["status"] = "NOT_EXECUTED_PROBE_TIMEOUT"
            raise RuntimeError("TLS probe did not emit a terminal result within 90 seconds.")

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

    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
