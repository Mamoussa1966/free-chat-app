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


def find_refresh_button(validate_default_position: bool = True) -> tuple[int, int, dict[str, str]]:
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
                    screen_width, screen_height = (int(value) for value in sizes[-1])
                    center_x = (left + right) // 2
                    center_y = (top + bottom) // 2
                    if not (0 <= left < right <= screen_width and 0 <= top < bottom <= screen_height):
                        raise RuntimeError(
                            f"The native refresh card is outside the screen: bounds={bounds} "
                            f"screen={screen_width}x{screen_height}."
                        )
                    if validate_default_position:
                        if left > screen_width * 0.15:
                            raise RuntimeError(
                                f"The native refresh card is not at the far left: left={left}px screen={screen_width}px."
                            )
                        if not (0.45 <= center_y / screen_width <= 0.80):
                            raise RuntimeError(
                                f"The native refresh card is outside the initial version row: centerY={center_y}px "
                                f"screenWidth={screen_width}px."
                            )
                    return center_x, center_y, node.attrib
        elif pulled:
            last_observation = "accessibility hierarchy could not be pulled yet"

        time.sleep(2)

    raise RuntimeError(
        f"The native '{LABEL}' button did not become visible and enabled within "
        f"{TIMEOUT_SECONDS}s; last observation: {last_observation}."
    )

def _bounds(node: dict[str, str]) -> tuple[int, int, int, int]:
    match = re.fullmatch(r"\[(\d+),(\d+)\]\[(\d+),(\d+)\]", node.get("bounds", ""))
    if not match:
        raise RuntimeError("The refresh button returned invalid accessibility bounds.")
    return tuple(int(value) for value in match.groups())  # type: ignore[return-value]


def _drag_and_verify_refresh_button() -> dict[str, object]:
    initial_x, initial_y, initial_node = find_refresh_button()
    left, top, right, bottom = _bounds(initial_node)
    screen_size_output = adb("shell", "wm", "size")
    sizes = re.findall(r"(\d+)x(\d+)", screen_size_output)
    if not sizes:
        raise RuntimeError("Could not read emulator screen dimensions for drag acceptance.")
    screen_width, screen_height = (int(value) for value in sizes[-1])
    button_width, button_height = right - left, bottom - top

    # Exercise a rightward and upward drag. The target remains fully inside the screen.
    delta_x = max(64, round(screen_width * 0.12))
    delta_y = max(64, round(screen_width * 0.10))
    target_left = min(left + delta_x, screen_width - button_width - 8)
    target_top = max(8, top - delta_y)
    target_x = target_left + button_width // 2
    target_y = target_top + button_height // 2
    if target_left - left < 40 or top - target_top < 40:
        raise RuntimeError("Emulator dimensions do not leave enough room to validate horizontal and vertical dragging.")

    adb("shell", "input", "swipe", str(initial_x), str(initial_y), str(target_x), str(target_y), "650")
    dragged_x, dragged_y, dragged_node = find_refresh_button(validate_default_position=False)
    if abs(dragged_x - initial_x) < 40 or abs(dragged_y - initial_y) < 40:
        raise RuntimeError(
            f"The refresh card did not move on both axes: before=({initial_x},{initial_y}) "
            f"after=({dragged_x},{dragged_y})."
        )

    # Force-stop/relaunch proves that the user's position survives an app process restart.
    adb("shell", "am", "force-stop", "com.mamoussa.aicouncil")
    adb("shell", "monkey", "-p", "com.mamoussa.aicouncil", "1")
    restored_x, restored_y, restored_node = find_refresh_button(validate_default_position=False)
    if abs(restored_x - dragged_x) > 24 or abs(restored_y - dragged_y) > 24:
        raise RuntimeError(
            f"The user-selected refresh position did not persist after relaunch: "
            f"dragged=({dragged_x},{dragged_y}) restored=({restored_x},{restored_y})."
        )
    return {
        "initial": {"center_px": [initial_x, initial_y], "node": initial_node},
        "dragged": {"center_px": [dragged_x, dragged_y], "node": dragged_node},
        "restored_after_process_restart": {
            "center_px": [restored_x, restored_y],
            "node": restored_node,
        },
        "delta_px": [dragged_x - initial_x, dragged_y - initial_y],
        "horizontal_drag": "PASS",
        "vertical_drag": "PASS",
        "position_persistence": "PASS",
    }


def main() -> int:
    ARTIFACTS.mkdir(parents=True, exist_ok=True)
    drag_evidence = _drag_and_verify_refresh_button()
    adb("logcat", "-c")
    x, y, node = find_refresh_button(validate_default_position=False)
    report: dict[str, object] = {
        "schema": "ai-council-native-ui-refresh-acceptance/v2",
        "button_label": LABEL,
        "button_node": node,
        "drag_acceptance": drag_evidence,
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
    print("ANDROID_REFRESH_BUTTON_DRAG=PASS")
    print("ANDROID_NATIVE_UI_REFRESH=PASS")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
