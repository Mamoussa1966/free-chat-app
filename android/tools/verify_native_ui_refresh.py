#!/usr/bin/env python3
"""Tap the native hosted-UI refresh control and verify its one-shot WebView reload."""

from __future__ import annotations

import json
import re
import subprocess
import time
from pathlib import Path
import xml.etree.ElementTree as ET


ROOT = Path(__file__).resolve().parents[2]
ARTIFACTS = ROOT / "artifacts" / "android-emulator"
REMOTE_UI = "/sdcard/ai-council-refresh-button-window.xml"
LABEL = "تحديث التطبيق"
TIMEOUT_SECONDS = 120


def command(args: list[str], timeout: int = 30, check: bool = True) -> str:
    result = subprocess.run(args, capture_output=True, text=True, timeout=timeout, check=False)
    if check and result.returncode != 0:
        raise RuntimeError(
            f"Command failed ({result.returncode}): {' '.join(args)}\n"
            f"stdout={result.stdout[-2000:]}\nstderr={result.stderr[-2000:]}"
        )
    return (result.stdout or "") + (result.stderr or "")


def adb(*args: str, timeout: int = 30, check: bool = True) -> str:
    return command(["adb", *args], timeout=timeout, check=check)


def node_has_label(node: ET.Element, expected: str) -> bool:
    """Match either accessibility label field without concatenating duplicates."""
    return any(
        (node.attrib.get(attribute) or "").strip() == expected
        for attribute in ("text", "content-desc")
    )


def find_refresh_button() -> tuple[int, int, dict[str, str]]:
    """Wait for the WebView to finish rendering and enable its native refresh control."""
    deadline = time.monotonic() + TIMEOUT_SECONDS
    local = ARTIFACTS / "native-refresh-button-window.xml"
    last_observation = "button not present in the accessibility hierarchy"

    while time.monotonic() < deadline:
        local.unlink(missing_ok=True)
        adb("shell", "uiautomator", "dump", REMOTE_UI, timeout=20, check=False)
        pulled = adb("pull", REMOTE_UI, str(local), timeout=15, check=False)
        if local.exists():
            try:
                root = ET.fromstring(local.read_text(encoding="utf-8"))
            except (ET.ParseError, OSError) as error:
                last_observation = f"accessibility hierarchy not ready ({type(error).__name__})"
            else:
                for node in root.iter("node"):
                    if not node_has_label(node, LABEL):
                        continue
                    if node.attrib.get("enabled") == "false":
                        last_observation = "button is present but still disabled while WebView loads"
                        break
                    bounds = node.attrib.get("bounds", "")
                    match = re.fullmatch(r"\[(\d+),(\d+)\]\[(\d+),(\d+)\]", bounds)
                    if not match:
                        last_observation = "enabled button has no valid accessibility bounds"
                        break
                    left, top, right, bottom = (int(value) for value in match.groups())
                    size_output = adb("shell", "wm", "size")
                    sizes = re.findall(r"(\d+)x(\d+)", size_output)
                    if not sizes:
                        raise RuntimeError("Could not read emulator screen dimensions for refresh-card placement.")
                    screen_width = int(sizes[-1][0])
                    if left > screen_width * 0.15:
                        raise RuntimeError(
                            f"The native refresh card is not at the far left: left={left}px screen={screen_width}px."
                        )
                    center_y = (top + bottom) // 2
                    if not (0.45 <= center_y / screen_width <= 0.80):
                        raise RuntimeError(
                            f"The native refresh card is outside the version-badge row: centerY={center_y}px "
                            f"screenWidth={screen_width}px."
                        )
                    return (left + right) // 2, center_y, node.attrib
        elif pulled:
            last_observation = "accessibility hierarchy could not be pulled yet"

        time.sleep(2)

    raise RuntimeError(
        f"The native '{LABEL}' button did not become visible and enabled within "
        f"{TIMEOUT_SECONDS}s; last observation: {last_observation}."
    )

def main() -> int:
    ARTIFACTS.mkdir(parents=True, exist_ok=True)
    adb("logcat", "-c")
    x, y, node = find_refresh_button()
    report: dict[str, object] = {
        "schema": "ai-council-native-ui-refresh-acceptance/v1",
        "button_label": LABEL,
        "button_node": node,
        "tap_px": [x, y],
        "status": "IN_PROGRESS",
    }
    adb("shell", "input", "tap", str(x), str(y))
    deadline = time.monotonic() + TIMEOUT_SECONDS
    final_log = ""
    while time.monotonic() < deadline:
        final_log = adb("logcat", "-d", "-s", "AICouncilWebViewCompat:I", timeout=20, check=False)
        if "WEBVIEW_USER_REFRESH=STARTED" in final_log:
            if "WEBVIEW_FRESH_NETWORK_LOAD=COMPLETE" in final_log and any(
                marker in final_log
                for marker in (
                    "WEBVIEW_USER_REFRESH=UPDATED",
                    "WEBVIEW_USER_REFRESH=ALREADY_CURRENT",
                    "WEBVIEW_USER_REFRESH=LOADED_UNVERIFIED",
                )
            ):
                report["status"] = "PASS"
                break
            if "WEBVIEW_FRESH_NETWORK_LOAD=FAILED" in final_log or "WEBVIEW_FRESH_NETWORK_LOAD=TIMEOUT" in final_log:
                break
        time.sleep(2)
    (ARTIFACTS / "native-ui-refresh-logcat.txt").write_text(final_log, encoding="utf-8")
    (ARTIFACTS / "native-ui-refresh-result.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if report["status"] != "PASS":
        raise RuntimeError(
            "Native UI refresh did not complete with a rendered page and an explicit verification outcome."
        )
    print("ANDROID_NATIVE_UI_REFRESH=PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
