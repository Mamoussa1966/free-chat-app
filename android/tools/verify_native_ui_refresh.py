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
LEGACY_REFRESH_TOAST_TEXT = "تمت إعادة تحميل الواجهة، لكن تعذر مقارنة بصمة الإصدار السابقة."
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
                hierarchy_text = local.read_text(encoding="utf-8")
                if LEGACY_REFRESH_TOAST_TEXT in hierarchy_text:
                    diagnostic = ARTIFACTS / "legacy-refresh-toast-startup.xml"
                    diagnostic.write_text(hierarchy_text, encoding="utf-8")
                    raise RuntimeError(
                        "Retired refresh-completion Toast appeared during cold-start UI acceptance."
                    )
                root = ET.fromstring(hierarchy_text)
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

def _assert_no_legacy_refresh_toast(stage: str) -> None:
    """Capture the Android window tree and fail if the retired Toast is visible."""
    local = ARTIFACTS / f"legacy-refresh-toast-{stage}.xml"
    local.unlink(missing_ok=True)
    adb("shell", "uiautomator", "dump", REMOTE_UI, timeout=20, check=False)
    adb("pull", REMOTE_UI, str(local), timeout=15, check=False)
    if not local.exists():
        raise RuntimeError(f"Could not capture Android UI hierarchy for Toast check ({stage}).")
    hierarchy_text = local.read_text(encoding="utf-8")
    if LEGACY_REFRESH_TOAST_TEXT in hierarchy_text:
        raise RuntimeError(f"Retired refresh-completion Toast appeared ({stage}).")


def _bounds(node: dict[str, str]) -> tuple[int, int, int, int]:
    match = re.fullmatch(r"\[(\d+),(\d+)\]\[(\d+),(\d+)\]", node.get("bounds", ""))
    if not match:
        raise RuntimeError("The refresh button returned invalid accessibility bounds.")
    return tuple(int(value) for value in match.groups())  # type: ignore[return-value]


def _read_refresh_button_log() -> str:
    return adb("logcat", "-d", "-s", "AICouncilWebViewCompat:I", timeout=20, check=False)


def _swipe_and_find(start_x: int, start_y: int, end_x: int, end_y: int) -> tuple[int, int, dict[str, str]]:
    adb(
        "shell", "input", "touchscreen", "swipe",
        str(start_x), str(start_y), str(end_x), str(end_y), "900"
    )
    time.sleep(0.5)
    return find_refresh_button(validate_default_position=False)


def _drag_and_verify_refresh_button() -> dict[str, object]:
    initial_x, initial_y, initial_node = find_refresh_button()
    left, top, right, bottom = _bounds(initial_node)
    screen_size_output = adb("shell", "wm", "size")
    sizes = re.findall(r"(\d+)x(\d+)", screen_size_output)
    if not sizes:
        raise RuntimeError("Could not read emulator screen dimensions for drag acceptance.")
    screen_width, screen_height = (int(value) for value in sizes[-1])
    button_width, button_height = right - left, bottom - top

    # Test the positive horizontal axis independently, using an explicit touchscreen source.
    horizontal_target_x = min(
        initial_x + max(96, round(screen_width * 0.12)),
        screen_width - button_width // 2 - 8
    )
    if horizontal_target_x - initial_x < 48:
        raise RuntimeError("Emulator dimensions do not leave enough horizontal drag space.")
    after_horizontal_x, after_horizontal_y, horizontal_node = _swipe_and_find(
        initial_x, initial_y, horizontal_target_x, initial_y
    )
    horizontal_dx = after_horizontal_x - initial_x
    horizontal_dy = after_horizontal_y - initial_y
    if horizontal_dx < 40 or abs(horizontal_dy) > 32:
        diagnostic = _read_refresh_button_log()
        (ARTIFACTS / "native-refresh-touch-diagnostics.txt").write_text(
            diagnostic, encoding="utf-8"
        )
        raise RuntimeError(
            f"Horizontal drag did not move the button as expected: before=({initial_x},{initial_y}) "
            f"after=({after_horizontal_x},{after_horizontal_y}); native touch log tail: {diagnostic[-5000:]}"
        )

    # Then test the negative vertical axis independently from the newly observed position.
    current_left, current_top, current_right, current_bottom = _bounds(horizontal_node)
    vertical_target_y = max(
        current_top + button_height // 2 - max(96, round(screen_width * 0.12)),
        8 + button_height // 2
    )
    if after_horizontal_y - vertical_target_y < 40:
        raise RuntimeError("Emulator dimensions do not leave enough vertical drag space.")
    final_x, final_y, vertical_node = _swipe_and_find(
        after_horizontal_x, after_horizontal_y, after_horizontal_x, vertical_target_y
    )
    vertical_dy = final_y - after_horizontal_y
    if vertical_dy > -40 or abs(final_x - after_horizontal_x) > 32:
        diagnostic = _read_refresh_button_log()
        (ARTIFACTS / "native-refresh-touch-diagnostics.txt").write_text(
            diagnostic, encoding="utf-8"
        )
        raise RuntimeError(
            f"Vertical drag did not move the button as expected: before=({after_horizontal_x},{after_horizontal_y}) "
            f"after=({final_x},{final_y}); native touch log tail: {diagnostic[-5000:]}"
        )

    # Force-stop/relaunch proves that the user's position survives an app process restart.
    adb("shell", "am", "force-stop", "com.mamoussa.aicouncil")
    adb("shell", "monkey", "-p", "com.mamoussa.aicouncil", "1")
    restored_x, restored_y, restored_node = find_refresh_button(validate_default_position=False)
    if abs(restored_x - final_x) > 24 or abs(restored_y - final_y) > 24:
        raise RuntimeError(
            f"The user-selected refresh position did not persist after relaunch: "
            f"dragged=({final_x},{final_y}) restored=({restored_x},{restored_y})."
        )
    return {
        "initial": {"center_px": [initial_x, initial_y], "node": initial_node},
        "after_horizontal_drag": {
            "center_px": [after_horizontal_x, after_horizontal_y],
            "node": horizontal_node,
        },
        "after_vertical_drag": {"center_px": [final_x, final_y], "node": vertical_node},
        "restored_after_process_restart": {
            "center_px": [restored_x, restored_y],
            "node": restored_node,
        },
        "horizontal_delta_px": [horizontal_dx, horizontal_dy],
        "vertical_delta_px": [final_x - after_horizontal_x, vertical_dy],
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
        "hosted_chrome_policy": "NOT_REPORTED",
        "live_ui_revision": "NOT_PROVEN",
        "legacy_refresh_toast_startup": "ABSENT",
        "legacy_refresh_toast_after_refresh": "IN_PROGRESS",
    }
    adb("shell", "input", "tap", str(x), str(y))
    deadline = time.monotonic() + TIMEOUT_SECONDS
    final_log = ""
    while time.monotonic() < deadline:
        _assert_no_legacy_refresh_toast("after-refresh")
        report["legacy_refresh_toast_after_refresh"] = "ABSENT"
        final_log = adb("logcat", "-d", "-s", "AICouncilWebViewCompat:I", timeout=20, check=False)
        if "WEBVIEW_USER_REFRESH=STARTED" in final_log:
            policy_markers = re.findall(r"STREAMLIT_HOSTED_CHROME_POLICY=(PASS|FAIL)", final_log)
            policy_status = policy_markers[-1] if policy_markers else "NOT_REPORTED"
            refresh_outcome = any(
                marker in final_log
                for marker in (
                    "WEBVIEW_USER_REFRESH=UPDATED",
                    "WEBVIEW_USER_REFRESH=ALREADY_CURRENT",
                    "WEBVIEW_USER_REFRESH=LOADED_CURRENT_REVISION_VERIFIED",
                    "WEBVIEW_USER_REFRESH=LOADED_UNVERIFIED",
                )
            )
            if (
                "WEBVIEW_FRESH_NETWORK_LOAD=COMPLETE" in final_log
                and refresh_outcome
                and policy_status == "PASS"
            ):
                report["status"] = "PASS"
                report["hosted_chrome_policy"] = "PASS"
                report["live_ui_revision"] = (
                    "VERIFIED"
                    if "council-main-room-ui-revision" in final_log
                    and "council-main-room-v4-20261216" in final_log
                    else "NOT_PROVEN_NOT_PRESENT_IN_LIVE_DOM"
                )
                break
            if policy_status == "FAIL" or "WEBVIEW_FRESH_NETWORK_LOAD=FAILED" in final_log or "WEBVIEW_FRESH_NETWORK_LOAD=TIMEOUT" in final_log:
                report["hosted_chrome_policy"] = policy_status
                break
        time.sleep(2)
    (ARTIFACTS / "native-ui-refresh-logcat.txt").write_text(final_log, encoding="utf-8")
    (ARTIFACTS / "native-ui-refresh-result.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if report["status"] == "PASS":
        print("ANDROID_LEGACY_REFRESH_TOAST=ABSENT")
    if report["status"] != "PASS":
        raise RuntimeError(
            "Native UI refresh did not complete with a rendered page and an explicit verification outcome."
        )
    print("ANDROID_REFRESH_BUTTON_DRAG=PASS")
    print("ANDROID_NATIVE_UI_REFRESH=PASS")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
