#!/usr/bin/env python3
"""Exercise AndroidUpdateManager and PackageInstaller against public GitHub Releases."""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
import time
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Callable


ROOT = Path(__file__).resolve().parents[2]
PACKAGE = "com.mamoussa.aicouncil"
UPDATE_LOG_TAG = "AICouncilUpdater"
MAIN_ACTIVITY = f"{PACKAGE}/.MainActivity"
MAX_APK_BYTES = 30 * 1024 * 1024
WAIT_SECONDS = 600
UI_DUMP_TIMEOUT_SECONDS = 90
UI_DUMP_READ_TIMEOUT_SECONDS = 30
UI_DUMP_MIN_INTERVAL_SECONDS = 8
UI_DUMP_PATH = "/data/local/tmp/ai-council-auto-update-window.xml"
ARTIFACTS = ROOT / "artifacts" / "android-auto-update"
_last_ui_dump_at = 0.0


def command(args: list[str], *, timeout: int = 30, check: bool = True) -> str:
    result = subprocess.run(
        args,
        check=False,
        capture_output=True,
        text=True,
        timeout=timeout,
    )
    if check and result.returncode != 0:
        raise RuntimeError(
            f"Command failed ({result.returncode}): {' '.join(args)}\n"
            f"stdout={result.stdout[-3000:]}\nstderr={result.stderr[-3000:]}"
        )
    return (result.stdout or "") + (result.stderr or "")


def adb(*args: str, timeout: int = 30, check: bool = True) -> str:
    return command(["adb", *args], timeout=timeout, check=check)



def workmanager_jobscheduler_registration_lines(output: str) -> list[str]:
    """Return live Android JobScheduler registrations owned by WorkManager.

    Android 10/API 29 uses the AOSP JOB header format. Newer/vendor dumps may
    expose the component as "ComponentInfo" with a "jId" attribute. Accept both
    representations while requiring this package's exact SystemJobService.
    """
    service = (
        f"{PACKAGE}/androidx.work.impl.background.systemjob.SystemJobService"
    )
    component = f"ComponentInfo{{{service}}}"
    matches: list[str] = []
    for line in output.splitlines():
        stripped = line.strip()
        modern_format = component in line and re.search(r",jId=\d+", line)
        api29_format = (
            service in line
            and re.match(r"JOB\s+#\S+:\s+\d+\s+", stripped) is not None
        )
        if modern_format or api29_format:
            matches.append(stripped)
    return matches


def read_version_properties() -> tuple[int, str]:
    values: dict[str, str] = {}
    for line in (ROOT / "android" / "version.properties").read_text(encoding="utf-8").splitlines():
        if line.strip() and not line.lstrip().startswith("#") and "=" in line:
            key, value = line.split("=", 1)
            values[key.strip()] = value.strip()

    version_code = int(values["appVersionCode"])
    version_name = values["appVersionName"]
    match = re.fullmatch(r"(\d+)\.(\d+)\.(\d+)", version_name)
    if not match:
        raise RuntimeError(f"Unsupported Android version format: {version_name}")
    if version_code != int(match.group(3)):
        raise RuntimeError(
            "The updater currently maps android-v1.0.X release tags to versionCode X; "
            "the version metadata no longer follows that contract."
        )
    return version_code, version_name


def download(url: str, destination: Path, maximum_bytes: int) -> bytes:
    request = urllib.request.Request(
        url,
        headers={"User-Agent": "AI-Council-Android-Auto-Update-Acceptance"},
    )
    with urllib.request.urlopen(request, timeout=90) as response:
        if response.status != 200:
            raise RuntimeError(f"Download returned HTTP {response.status}: {url}")
        payload = response.read(maximum_bytes + 1)
    if not payload or len(payload) > maximum_bytes:
        raise RuntimeError(f"Downloaded asset is empty or exceeds {maximum_bytes} bytes: {url}")
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(payload)
    return payload


def wait_for_package_install_success_and_process_exit(
    expected_version_code: int,
    report: dict[str, object],
    *,
    timeout_seconds: int = 120,
) -> None:
    """Wait for PackageInstaller SUCCESS, the expected APK, and exit of the old app process.

    Android may start a fresh package process to deliver the install-success receiver
    callback or other package events. Therefore pidof(PACKAGE) is not expected to be
    empty after replacement. The correct boundary is that the PID of the pre-update
    MainActivity process is no longer running, while the target version and terminal
    PackageInstaller SUCCESS callback are both visible.
    """
    deadline = time.monotonic() + timeout_seconds
    success_line = ""
    last_pid_output = ""
    last_version: int | None = None
    last_log = ""
    previous_pid = str(
        report.get("pre_update_main_activity_process_id", "")
    ).strip()
    if not previous_pid:
        raise RuntimeError(
            "The acceptance test did not retain the pre-update MainActivity PID; "
            "the package-replacement process boundary cannot be verified."
        )

    while time.monotonic() < deadline:
        last_log = adb("logcat", "-d", "-t", "6000", check=False)
        failure_lines = [
            line for line in last_log.splitlines()
            if "PACKAGE_INSTALL_FAILURE" in line
        ]
        if failure_lines:
            failure_line = failure_lines[-1].strip()
            report["package_installer_failure_callback"] = failure_line[-600:]
            raise RuntimeError(
                "PackageInstaller reported a failure callback after the version query: "
                + failure_line[-600:]
            )

        if not success_line:
            success_lines = [
                line for line in last_log.splitlines()
                if "PACKAGE_INSTALL_SUCCESS" in line
            ]
            if success_lines:
                success_line = success_lines[-1].strip()

        last_version = installed_version_code()
        last_pid_output = adb("shell", "pidof", PACKAGE, check=False).strip()
        current_pids = set(last_pid_output.split())
        old_process_still_running = previous_pid in current_pids

        if success_line and last_version == expected_version_code and not old_process_still_running:
            teardown_lines = [
                line.strip() for line in last_log.splitlines()
                if (
                    f"Force stopping {PACKAGE}" in line
                    or ("Killing " in line and PACKAGE in line)
                )
            ]
            report["package_installer_success_callback_seen"] = True
            report["package_installer_success_callback_log"] = success_line[-600:]
            report["package_replacement_installed_version_code"] = last_version
            report["package_replacement_old_process_id"] = previous_pid
            report["package_replacement_old_process_exit"] = "PASS"
            report["package_replacement_remaining_process_ids"] = sorted(current_pids)
            report["package_replacement_process_transition"] = (
                "NEW_PACKAGE_PROCESS_PRESENT" if current_pids else "NO_PACKAGE_PROCESS_PRESENT"
            )
            report["package_replacement_teardown_log"] = teardown_lines[-3:]
            return
        time.sleep(1)

    report["package_installer_success_callback_seen"] = bool(success_line)
    report["package_installer_success_callback_log"] = success_line[-600:]
    report["package_replacement_installed_version_code"] = last_version
    report["package_replacement_old_process_id"] = previous_pid
    report["package_replacement_old_process_still_running"] = (
        previous_pid in set(last_pid_output.split())
    )
    report["package_replacement_remaining_process_ids"] = last_pid_output or "NONE"
    report["package_replacement_last_log_tail"] = last_log[-2500:]
    raise RuntimeError(
        "The test did not observe PackageInstaller's explicit SUCCESS callback, "
        "the expected installed version, and termination of the pre-update MainActivity "
        "process before relaunch. "
        f"success_callback={bool(success_line)}; version={last_version}; "
        f"old_pid={previous_pid}; current_pids={last_pid_output or 'NONE'}."
    )

def installed_version_code() -> int | None:
    output = adb("shell", "dumpsys", "package", PACKAGE, check=False)
    match = re.search(r"\bversionCode=(\d+)", output)
    return int(match.group(1)) if match else None


def dump_ui() -> tuple[str, ET.Element | None]:
    global _last_ui_dump_at
    remaining = UI_DUMP_MIN_INTERVAL_SECONDS - (time.monotonic() - _last_ui_dump_at)
    if remaining > 0:
        time.sleep(remaining)
    adb("shell", "rm", "-f", UI_DUMP_PATH, check=False)
    adb(
        "shell",
        "uiautomator",
        "dump",
        UI_DUMP_PATH,
        timeout=UI_DUMP_TIMEOUT_SECONDS,
        check=False,
    )
    _last_ui_dump_at = time.monotonic()
    raw = adb("shell", "cat", UI_DUMP_PATH, timeout=UI_DUMP_READ_TIMEOUT_SECONDS, check=False)
    try:
        return raw, ET.fromstring(raw)
    except ET.ParseError:
        return raw, None


def clickable_node(
    root: ET.Element | None,
    matcher: Callable[[str], bool],
) -> ET.Element | None:
    if root is None:
        return None
    for node in root.iter("node"):
        if node.attrib.get("enabled") == "false":
            continue
        label = " ".join(
            part for part in (node.attrib.get("text", ""), node.attrib.get("content-desc", ""))
            if part
        ).strip()
        if label and matcher(label.casefold()) and node.attrib.get("bounds"):
            # Android Settings may expose the switch label as a non-clickable
            # TextView while the enclosing row handles the touch. Tapping the
            # label's bounds correctly dispatches to that parent row.
            return node
    return None


class AcceptanceBlocked(RuntimeError):
    def __init__(self, message: str, classification: str) -> None:
        super().__init__(message)
        self.classification = classification


def raise_if_tls_trust_blocked(raw: str) -> None:
    if (
        "Trust anchor for certification path not found" in raw
        or "تعذر التحقق من أمان الاتصال" in raw
    ):
        raise AcceptanceBlocked(
            "Android platform trust store rejected the HTTPS certificate chain; "
            "certificate validation remains enforced.",
            "BLOCKED_PLATFORM_TLS_TRUST_ANCHOR",
        )


def recover_system_anr(root: ET.Element | None) -> bool:
    if root is None:
        return False
    labels = [
        " ".join((node.attrib.get("text", ""), node.attrib.get("content-desc", ""))).strip()
        for node in root.iter()
    ]
    if not any("system ui isn't responding" in label.casefold() for label in labels):
        return False
    wait_button = clickable_node(root, lambda label: label.strip().casefold() == "wait")
    if wait_button is None:
        return False
    tap_node(wait_button)
    time.sleep(5)
    return True


def tap_node(node: ET.Element) -> None:
    bounds = node.attrib.get("bounds", "")
    match = re.fullmatch(r"\[(\d+),(\d+)\]\[(\d+),(\d+)\]", bounds)
    if not match:
        raise RuntimeError(f"UI node has no usable screen bounds: {node.attrib}")
    x1, y1, x2, y2 = (int(value) for value in match.groups())
    adb("shell", "input", "tap", str((x1 + x2) // 2), str((y1 + y2) // 2))


def wait_for_node(
    matcher: Callable[[str], bool],
    *,
    timeout_seconds: int,
    description: str,
) -> ET.Element:
    deadline = time.monotonic() + timeout_seconds
    last_ui = ""
    while time.monotonic() < deadline:
        raw, root = dump_ui()
        last_ui = raw
        raise_if_tls_trust_blocked(raw)
        if recover_system_anr(root):
            continue
        node = clickable_node(root, matcher)
        if node is not None:
            return node
        time.sleep(2)
    raise RuntimeError(f"Timed out waiting for {description}. Last UI: {last_ui[-5000:]}")


def resumed_activity_line(activity_state: str) -> str:
    """Return the last top/resumed record, which is the current foreground Activity."""
    matches = [
        line.strip() for line in activity_state.splitlines()
        if "mResumedActivity" in line or "topResumedActivity" in line
    ]
    return matches[-1] if matches else ""


def collect_android_launch_diagnostics() -> dict[str, str]:
    """Capture bounded emulator diagnostics when the target Activity does not resume."""
    diagnostics: dict[str, str] = {}
    commands = {
        "adb_devices": ["devices", "-l"],
        "boot_completed": ["shell", "getprop", "sys.boot_completed"],
        "activity_service": ["shell", "service", "check", "activity"],
        "package_service": ["shell", "service", "check", "package"],
        "webview_provider": ["shell", "cmd", "webviewupdate", "getCurrentWebViewPackage"],
        "package_path": ["shell", "pm", "path", PACKAGE],
        "package_pid": ["shell", "pidof", PACKAGE],
    }
    for key, args in commands.items():
        try:
            diagnostics[key] = adb(*args, timeout=20, check=False).strip()[-3000:]
        except Exception as error:
            diagnostics[key] = f"diagnostic command failed: {error}"

    try:
        packages = adb("shell", "pm", "list", "packages", timeout=30, check=False)
        diagnostics["webview_packages"] = "\n".join(
            line for line in packages.splitlines() if "webview" in line.casefold()
        )[-3000:]
    except Exception as error:
        diagnostics["webview_packages"] = f"diagnostic command failed: {error}"

    try:
        activity_state = adb(
            "shell", "dumpsys", "activity", "activities", timeout=30, check=False
        )
        diagnostics["resumed_activity"] = resumed_activity_line(activity_state)
        diagnostics["activity_state_tail"] = activity_state[-5000:]
    except Exception as error:
        diagnostics["activity_state"] = f"diagnostic command failed: {error}"

    try:
        process_list = adb("shell", "ps", timeout=20, check=False)
        diagnostics["matching_processes"] = "\n".join(
            line for line in process_list.splitlines() if PACKAGE in line
        )[-3000:]
    except Exception as error:
        diagnostics["matching_processes"] = f"diagnostic command failed: {error}"

    try:
        logcat = adb("logcat", "-d", "-t", "2500", timeout=30, check=False)
        markers = (
            PACKAGE, "AndroidRuntime", "FATAL EXCEPTION", "WebViewFactory",
            "MissingWebViewPackageException", "ActivityTaskManager", "ActivityManager",
            "PermissionController", "PackageInstaller", "system_server", "X509Util",
        )
        diagnostics["filtered_logcat"] = "\n".join(
            line for line in logcat.splitlines()
            if any(marker.casefold() in line.casefold() for marker in markers)
        )[-18000:]
    except Exception as error:
        diagnostics["filtered_logcat"] = f"diagnostic command failed: {error}"

    try:
        diagnostics["launch_screen_captured"] = str(
            capture_screenshot(ARTIFACTS / "main-activity-launch-failure.png")
        )
    except Exception as error:
        diagnostics["launch_screen_captured"] = f"diagnostic capture failed: {error}"
    return diagnostics


def launch_and_verify_main_activity(report: dict[str, object], api_level: int) -> None:
    """Launch the installed app and require its real process and resumed Activity."""
    if api_level >= 33:
        # This test is about package-install consent, not notification consent.
        # Pre-grant the unrelated runtime permission only on the disposable emulator
        # so its first-launch dialog cannot obscure the updater's Settings hand-off.
        report["notification_permission_pregranted_for_test_before_first_launch"] = adb(
            "shell", "pm", "grant", PACKAGE, "android.permission.POST_NOTIFICATIONS",
            timeout=30, check=False,
        ).strip()

    report["android_webview_provider_before_launch"] = adb(
        "shell", "cmd", "webviewupdate", "getCurrentWebViewPackage", timeout=30, check=False
    ).strip()
    adb("logcat", "-c", check=False)
    launch_output = adb(
        "shell", "am", "start", "-W", "-n", MAIN_ACTIVITY, timeout=120, check=False
    )
    report["main_activity_launch_output"] = launch_output[-4000:]

    last_state = ""
    last_resumed = ""
    last_pid = ""
    for _ in range(30):
        last_state = adb(
            "shell", "dumpsys", "activity", "activities", timeout=30, check=False
        )
        last_resumed = resumed_activity_line(last_state)
        last_pid = adb("shell", "pidof", PACKAGE, timeout=20, check=False).strip()
        if PACKAGE in last_resumed and "MainActivity" in last_resumed and last_pid:
            report["main_activity_resumed_line"] = last_resumed
            report["main_activity_process_id"] = last_pid
            report["main_activity_launch"] = "PASS"
            return
        time.sleep(2)

    diagnostics = collect_android_launch_diagnostics()
    report["main_activity_launch"] = "FAIL"
    report["main_activity_last_resumed_line"] = last_resumed
    report["main_activity_last_pidof"] = last_pid
    report["main_activity_launch_diagnostics"] = diagnostics

    activity_service = diagnostics.get("activity_service", "").casefold()
    package_service = diagnostics.get("package_service", "").casefold()
    boot_complete = diagnostics.get("boot_completed", "").strip()
    webview_provider = diagnostics.get("webview_provider", "").casefold()
    if boot_complete != "1" or not activity_service.endswith(": found") or not package_service.endswith(": found"):
        classification = "BLOCKED_EMULATOR_SYSTEM_SERVER_UNSTABLE"
    elif not webview_provider or "null" in webview_provider or "not found" in webview_provider:
        classification = "BLOCKED_EMULATOR_WEBVIEW_PROVIDER_MISSING"
    else:
        classification = "BLOCKED_APP_ACTIVITY_NOT_RESUMED"
    raise AcceptanceBlocked(
        "The installed AI Council MainActivity did not become the actual resumed Activity "
        "with a running app process. The test stopped before the updater-permission wait; "
        "see main_activity_launch_diagnostics in result.json. "
        f"am start output={launch_output[-1500:]}; resumed={last_resumed}; pid={last_pid}.",
        classification,
    )



def api23_updater_log() -> str:
    return adb(
        "logcat", "-d", "-t", "2000", "-s",
        f"{UPDATE_LOG_TAG}:V", "chromium:E", "X509Util:V",
        check=False,
    )


def find_api23_ready_button(path: Path) -> dict[str, object] | None:
    """Identify the native update button from its rendered pixels; API 23 has no usable UiAutomator."""
    from PIL import Image

    with Image.open(path) as source:
        image = source.convert("RGB")
        width, height = image.size
        x0, x1 = round(width * 0.68), round(width * 0.995)
        y0, y1 = round(height * 0.82), round(height * 0.96)
        pixels = image.load()
        xs: list[int] = []
        ys: list[int] = []
        for y in range(y0, y1):
            for x in range(x0, x1):
                red, green, blue = pixels[x, y]
                # The Android native Button uses a neutral grey fill. The pale-blue
                # banner background and dark WebView content are deliberately excluded.
                if (
                    abs(red - 214) <= 3
                    and abs(green - 215) <= 3
                    and abs(blue - 215) <= 3
                ):
                    xs.append(x)
                    ys.append(y)
        if len(xs) < 1000:
            return None
        bounds = [min(xs), min(ys), max(xs), max(ys)]
        if bounds[2] - bounds[0] < 70 or bounds[3] - bounds[1] < 24:
            return None
        return {"bounds_px": bounds, "matching_pixels": len(xs), "screen_px": [width, height]}


def foreground_installer_line(installer_markers: tuple[str, ...]) -> str:
    state = adb("shell", "dumpsys", "activity", "activities", check=False)
    line = resumed_activity_line(state)
    if any(marker in line.casefold() for marker in installer_markers):
        return line
    return ""


def recent_package_installer_displayed_event(
    installer_markers: tuple[str, ...], previous_activity_log: str
) -> str:
    """Return only a new ActivityManager Displayed event for the PackageInstaller UI."""
    current_log = adb(
        "logcat", "-d", "-t", "1000", "-s",
        "ActivityManager:I", "ActivityTaskManager:I", check=False
    )
    previous_lines = set(previous_activity_log.splitlines())
    for line in reversed(current_log.splitlines()):
        folded = line.casefold()
        if line in previous_lines:
            continue
        if "displayed " in folded and any(marker in folded for marker in installer_markers):
            return line.strip()
    return ""


def inspect_api23_installer_confirmation_screen(path: Path) -> dict[str, object] | None:
    """Reject the blank pre-render frame; require rendered content inside the installer window."""
    from PIL import Image

    with Image.open(path) as source:
        image = source.convert("RGB")
        width, height = image.size
        top = round(height * 0.12)
        bottom = round(height * 0.90)
        left = round(width * 0.06)
        right = round(width * 0.94)
        pixels = image.load()
        dark_pixels = 0
        for y in range(top, bottom, 2):
            for x in range(left, right, 2):
                red, green, blue = pixels[x, y]
                if max(red, green, blue) < 135:
                    dark_pixels += 1
        if dark_pixels < 250:
            return None
        return {
            "screen_px": [width, height],
            "installer_window_dark_sample_pixels": dark_pixels,
            "sample_stride_px": 2,
            "content_region_px": [left, top, right, bottom],
        }



def find_api23_installer_install_button(path: Path) -> dict[str, object] | None:
    """Locate the rendered right-hand INSTALL label on API 23's native PackageInstaller screen.

    The AOSP confirmation screen places CANCEL on the left and INSTALL on the right.
    Use the actual rendered accent-colour text, not DPAD focus order or a guessed
    screen coordinate, so a focus move can never turn the acceptance action into CANCEL.
    """
    from PIL import Image

    with Image.open(path) as source:
        image = source.convert("RGB")
        width, height = image.size
        # Restrict detection to the lower-right action row. This excludes the app
        # heading, body text, left-side CANCEL action, and Android navigation bar.
        button_x0 = round(width * 0.58)
        button_x1 = round(width * 0.96)
        button_y0 = round(height * 0.84)
        button_y1 = round(height * 0.94)
        pixels = image.load()
        xs: list[int] = []
        ys: list[int] = []
        for y in range(button_y0, button_y1):
            for x in range(button_x0, button_x1):
                red, green, blue = pixels[x, y]
                # Android 6's native PackageInstaller uses teal (#009688) action
                # labels; include antialiased edge pixels while rejecting grey UI.
                if (
                    green >= 95
                    and red <= 130
                    and blue <= 210
                    and green >= red * 1.45
                    and green >= blue * 1.02
                ):
                    xs.append(x)
                    ys.append(y)

        if len(xs) < 120:
            return None
        bounds = [min(xs), min(ys), max(xs), max(ys)]
        label_width = bounds[2] - bounds[0]
        label_height = bounds[3] - bounds[1]
        if not (25 <= label_width <= 190 and 8 <= label_height <= 50):
            return None
        return {
            "bounds_px": bounds,
            "matching_pixels": len(xs),
            "screen_px": [width, height],
        }

def foreground_installer_line(installer_markers: tuple[str, ...]) -> str:
    state = adb("shell", "dumpsys", "activity", "activities", check=False)
    line = resumed_activity_line(state)
    if any(marker in line.casefold() for marker in installer_markers):
        return line
    return ""


def tap_api23_in_app_update_button(
    current_code: int,
    report: dict[str, object],
    installer_markers: tuple[str, ...],
) -> None:
    """Tap the app button once, then wait for the *rendered* PackageInstaller screen.

    v1.0.19 is the installed source APK and predates v1.0.20's updater log markers.
    The source therefore cannot emit UPDATE_STAGED or UPDATE_INSTALL_BUTTON_TAPPED.
    An ActivityManager START event or a resumed ActivityRecord is only a hand-off request;
    it is not proof that PackageInstaller has rendered its confirmation UI.
    """
    deadline = time.monotonic() + WAIT_SECONDS
    screen_path = ARTIFACTS / "api23-current-screen.png"
    ready_screenshot_path = ARTIFACTS / "api23-in-app-update-ready.png"
    installer_screenshot_path = ARTIFACTS / "api23-package-installer-confirmation.png"
    previous_activity_log = adb(
        "logcat", "-d", "-t", "1000", "-s",
        "ActivityManager:I", "ActivityTaskManager:I", check=False
    )
    tap_count = 0
    last_resumed = ""
    last_button: dict[str, object] | None = None
    last_tap: list[int] | None = None
    installer_display_event = ""
    handoff_deadline: float | None = None

    while time.monotonic() < deadline:
        event = recent_package_installer_displayed_event(
            installer_markers, previous_activity_log
        )
        if event:
            installer_display_event = event

        installer = foreground_installer_line(installer_markers)
        if installer_display_event and installer and tap_count == 1:
            # ActivityManager's START event can precede the first rendered frame by
            # several seconds on the API 23 TCG emulator. Do not capture or approve
            # the white pre-render frame.
            time.sleep(2)
            installer = foreground_installer_line(installer_markers)
            if not installer:
                time.sleep(0.5)
                continue
            if not capture_screenshot(installer_screenshot_path):
                raise RuntimeError(
                    "PackageInstaller was displayed but its confirmation screenshot could not be captured."
                )
            screen_observation = inspect_api23_installer_confirmation_screen(
                installer_screenshot_path
            )
            if screen_observation is None:
                raise RuntimeError(
                    "PackageInstaller ActivityManager Displayed event was recorded, "
                    "but the captured confirmation window is still blank. No system "
                    "confirmation input was sent."
                )

            report["in_app_update_install_button_tapped_by_test_device"] = True
            report["api23_package_installer_opened_after_native_button_tap"] = True
            report["api23_package_installer_display_event"] = installer_display_event
            report["api23_package_installer_resumed_activity"] = installer
            report["api23_package_installer_confirmation_screen_visible"] = True
            report["api23_package_installer_confirmation_screenshot"] = str(
                installer_screenshot_path.relative_to(ROOT)
            )
            report["api23_package_installer_screen_observation"] = screen_observation
            report["api23_install_button_tap_count"] = tap_count
            report["api23_install_button_last_tap_px"] = last_tap
            report["api23_ready_button_observation"] = last_button
            return

        state = adb("shell", "dumpsys", "activity", "activities", check=False)
        last_resumed = resumed_activity_line(state)
        app_is_foreground = (
            PACKAGE.casefold() in last_resumed.casefold()
            and "mainactivity" in last_resumed.casefold()
        )
        if app_is_foreground and tap_count == 0:
            if not capture_screenshot(screen_path):
                raise RuntimeError(
                    "Could not capture API 23 screen while locating the native update button."
                )
            last_button = find_api23_ready_button(screen_path)
            if last_button is not None:
                ready_screenshot_path.write_bytes(screen_path.read_bytes())
                x1, y1, x2, y2 = last_button["bounds_px"]
                tap_x = (int(x1) + int(x2)) // 2
                tap_y = (int(y1) + int(y2)) // 2
                adb("shell", "input", "tap", str(tap_x), str(tap_y))
                tap_count = 1
                last_tap = [tap_x, tap_y]
                handoff_deadline = time.monotonic() + 90
                report["api23_ready_button_observed"] = True
                report["api23_ready_button_screenshot"] = str(
                    ready_screenshot_path.relative_to(ROOT)
                )
                report["api23_ready_button_observation"] = last_button
                report["api23_install_button_tap_count"] = tap_count
                report["api23_install_button_last_tap_px"] = last_tap

        if handoff_deadline is not None and time.monotonic() >= handoff_deadline:
            raise RuntimeError(
                "The single explicit app-button tap did not produce a rendered "
                "PackageInstaller confirmation screen within 90 seconds. An ActivityManager "
                "START/resume alone is insufficient; no second tap or system confirmation "
                f"input was sent. last_resumed={last_resumed}; "
                f"last_button={last_button}; last_tap={last_tap}; "
                f"display_event={installer_display_event!r}."
            )
        time.sleep(0.5)

    raise RuntimeError(
        "API 23 did not expose the native ready button and rendered PackageInstaller "
        f"confirmation screen within the acceptance deadline. taps={tap_count}; "
        f"last_resumed={last_resumed}; last_button={last_button}; "
        f"last_tap={last_tap}; display_event={installer_display_event!r}."
    )


def capture_screenshot(path: Path) -> bool:
    screenshot = subprocess.run(
        ["adb", "exec-out", "screencap", "-p"],
        check=False,
        capture_output=True,
        timeout=30,
    )
    if screenshot.returncode != 0 or not screenshot.stdout:
        return False
    path.write_bytes(screenshot.stdout)
    return True


def wait_for_android_services(
    *,
    minimum_uptime_seconds: int = 0,
    timeout_seconds: int = 300,
    stable_seconds: int = 15,
) -> None:
    deadline = time.monotonic() + timeout_seconds
    stable_since: float | None = None
    last_state = ""
    while time.monotonic() < deadline:
        boot_complete = adb("shell", "getprop", "sys.boot_completed", check=False).strip()
        uptime_text = adb("shell", "cat", "/proc/uptime", check=False)
        uptime_match = re.match(r"([0-9]+(?:\.[0-9]+)?)", uptime_text.strip())
        uptime_seconds = float(uptime_match.group(1)) if uptime_match else 0.0
        activity_service = adb("shell", "service", "check", "activity", check=False)
        package_service = adb("shell", "service", "check", "package", check=False)
        ready = (
            boot_complete == "1"
            and uptime_seconds >= minimum_uptime_seconds
            and activity_service.strip().casefold().endswith(": found")
            and package_service.strip().casefold().endswith(": found")
        )
        last_state = (
            f"boot={boot_complete}; uptime={uptime_seconds:.1f}; "
            f"activity={activity_service.strip()}; package={package_service.strip()}"
        )
        if ready:
            if stable_since is None:
                stable_since = time.monotonic()
            elif time.monotonic() - stable_since >= stable_seconds:
                return
        else:
            stable_since = None
        time.sleep(5)
    raise AcceptanceBlocked(
        "Android system services did not remain ready after emulator startup: " + last_state,
        "BLOCKED_EMULATOR_SYSTEM_SERVER_UNSTABLE",
    )


def prepare_api35_emulator() -> None:
    """Require stable Android services; API 35 now runs with KVM, not slow TCG."""
    wait_for_android_services(timeout_seconds=360, stable_seconds=60)


def capture_evidence(report: dict[str, object]) -> None:
    ARTIFACTS.mkdir(parents=True, exist_ok=True)
    try:
        report["installed_version_code_at_capture"] = installed_version_code()
        report["foreground_activity_at_capture"] = adb(
            "shell", "dumpsys", "activity", "activities", check=False
        )[-12000:]
        if int(report.get("api_level", 0)) == 23:
            (ARTIFACTS / "final-window.xml").write_text(
                "API 23: UIAutomator is unavailable in this system image; "
                "installer foreground activity and screenshots are used instead.\\n",
                encoding="utf-8",
            )
        else:
            raw, _ = dump_ui()
            (ARTIFACTS / "final-window.xml").write_text(raw, encoding="utf-8")
        capture_screenshot(ARTIFACTS / "final-screen.png")
        logcat = adb("logcat", "-d", "-t", "6000", timeout=30, check=False)
        (ARTIFACTS / "logcat.txt").write_text(logcat, encoding="utf-8")
    except Exception as error:  # preserve the primary acceptance outcome
        report["evidence_capture_warning"] = str(error)
    (ARTIFACTS / "result.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def main() -> int:
    ARTIFACTS.mkdir(parents=True, exist_ok=True)
    current_code, current_name = read_version_properties()
    major, minor, patch = current_name.split(".")
    previous_patch = int(patch) - 1
    if previous_patch <= 0:
        raise RuntimeError("No immediately previous patch release exists for updater acceptance.")
    previous_code = current_code - 1
    previous_name = f"{major}.{minor}.{previous_patch}"
    api_level = int(adb("shell", "getprop", "ro.build.version.sdk").strip())
    legacy_source_update = previous_code < 17
    report: dict[str, object] = {
        "status": "IN_PROGRESS",
        "api_level": api_level,
        "package": PACKAGE,
        "from_version": previous_name,
        "from_version_code": previous_code,
        "to_version": current_name,
        "to_version_code": current_code,
        "method": (
            "legacy_v1_0_16_to_v1_0_17_transition_with_android_system_confirmation"
            if legacy_source_update
            else "in_app_release_discovery_download_checksum_signer_validation_explicit_button_tap_and_android_package_installer"
        ),
        "legacy_source_update": legacy_source_update,
        "user_action_policy": (
            "The legacy v1.0.16 source may open the Android installer during this one-time transition; "
            "the system confirmation must still be observed and approved. The installed v1.0.18 target "
            "contains the explicit-tap updater for subsequent releases."
            if legacy_source_update
            else "Both the in-app Install update tap and Android system confirmation are required; no launch-time or background auto-install."
        ),
    }

    if current_code == 19 and current_name == "1.0.19":
        report["status"] = "SKIPPED_BOOTSTRAP_RELEASE"
        report["automatic_update_acceptance"] = "NOT_YET_PROVEN"
        report["skip_reason"] = (
            "v1.0.18 uses the legacy direct GitHub updater endpoint and cannot bootstrap through "
            "the API 23-tested Worker relay. v1.0.19 is the one-time manually installed bootstrap."
        )
        report["next_required_transition"] = "1.0.19 -> 1.0.20"
        report["scope_note"] = (
            "This is not an automatic-update PASS. Run the real in-app updater acceptance "
            "after v1.0.20 is published, with owner-signed v1.0.19 installed as the source."
        )
        (ARTIFACTS / "result.json").write_text(
            json.dumps(report, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 0

    try:
        if api_level < 23:
            raise RuntimeError(f"Device API {api_level} is below the declared minSdk 23.")
        if api_level == 23:
            # Android 6 images can complete a first-boot cryptfs restart after the
            # emulator action's initial boot-complete signal. Wait for stable system
            # services and a mature uptime before installing or launching the app.
            wait_for_android_services(
                minimum_uptime_seconds=240,
                timeout_seconds=600,
                stable_seconds=20,
            )
            report["api23_emulator_system_services_stable"] = "PASS"
            # Dismiss the stock Android 6 Launcher3 first-run coach mark if present.
            # This is a launcher-only onboarding overlay, not an install-consent screen.
            adb("shell", "input", "tap", "800", "440", check=False)
            time.sleep(2)
            # Android 6 uses the legacy global unknown-sources setting rather than
            # Android 8+'s per-source REQUEST_INSTALL_PACKAGES app-op.
            adb("shell", "settings", "put", "secure", "install_non_market_apps", "1")
        elif api_level >= 35:
            # KVM-backed API 35 needs stable services, not the TCG-only framework restart.
            prepare_api35_emulator()
            report["api35_android_services_stable"] = "PASS"

        release_base = (
            "https://github.com/Mamoussa1966/free-chat-app/releases/download/"
            f"android-v{previous_name}"
        )
        download_dir = ARTIFACTS / "previous-release"
        apk_path = download_dir / "app-debug.apk"
        checksum_path = download_dir / "app-debug.apk.sha256"
        download(f"{release_base}/app-debug.apk", apk_path, MAX_APK_BYTES)
        checksum = download(f"{release_base}/app-debug.apk.sha256", checksum_path, 4096)
        checksum_text = checksum.decode("utf-8").strip()
        expected_sha = checksum_text.split()[0].lower()
        if not re.fullmatch(r"[0-9a-f]{64}", expected_sha):
            raise RuntimeError("Previous public release has an invalid SHA-256 sidecar.")
        actual_sha = hashlib.sha256(apk_path.read_bytes()).hexdigest()
        if actual_sha != expected_sha:
            raise RuntimeError(
                f"Previous public APK checksum mismatch: expected={expected_sha}, actual={actual_sha}"
            )
        report["previous_apk_sha256"] = actual_sha

        # API 26 and API 29 run under TCG on hosted runners. The legacy base
        # APK may take longer than the default 120-second ADB deadline to install;
        # API 29 previously timed out on this step before the app was launched.
        # Extend only this test-harness install operation; no app behavior changes.
        install_timeout = 300 if api_level in {26, 29} else 120
        adb("install", "--no-streaming", str(apk_path), timeout=install_timeout)
        old_installed = installed_version_code()
        if old_installed != previous_code:
            raise RuntimeError(
                f"Installed base version mismatch: expected {previous_code}, found {old_installed}"
            )
        report["previous_release_install"] = "PASS"
        launch_and_verify_main_activity(report, api_level)

        installer_markers = (
            "com.google.android.packageinstaller",
            "com.android.packageinstaller",
            "com.google.android.permissioncontroller",
            "com.android.permissioncontroller",
        )
        install_button = lambda label: label.strip() in {
            "install", "update", "install update", "update app", "تثبيت", "تحديث"
        }
        in_app_install_button = lambda label: label.strip() in {
            "install update", "تثبيت التحديث"
        }
        in_app_install_tapped = False
        legacy_source_auto_install_seen = False
        permission_flow_pass = api_level < 26
        if api_level >= 26:
            # v1.0.16 may show "Allow install" and auto-open PackageInstaller after
            # staging. v1.0.17+ requires the in-app Install update tap. Accept either
            # source-permission handoff or a directly opened installer when permission
            # was already granted, but preserve the version-specific consent assertion.
            source_switch = None
            installer_opened_before_permission = False
            first_use_deadline = time.monotonic() + WAIT_SECONDS
            first_use_taps = 0
            install_action = lambda label: label.strip().casefold() in {
                "install update", "تثبيت التحديث", "allow install", "السماح بالتثبيت"
            }
            source_permission_switch = lambda label: (
                "allow from this source" in label
                or "السماح من هذا المصدر" in label
                or "السماح من هذا التطبيق" in label
            )

            while time.monotonic() < first_use_deadline:
                try:
                    action_node = wait_for_node(
                        install_action,
                        timeout_seconds=min(18, max(1, int(first_use_deadline - time.monotonic()))),
                        description="the available in-app update or first-use permission action",
                    )
                    action_label = str(action_node.attrib.get("text", "")).strip().casefold()
                    tap_node(action_node)
                    first_use_taps += 1
                    report["first_use_install_button_tapped"] = True
                    report["first_use_install_button_tap_count"] = first_use_taps
                    if (
                        not legacy_source_update
                        and action_label in {"install update", "تثبيت التحديث"}
                    ):
                        in_app_install_tapped = True
                        report["in_app_update_install_button_tapped_by_test_device"] = True
                except RuntimeError:
                    pass

                try:
                    source_switch = wait_for_node(
                        source_permission_switch,
                        timeout_seconds=min(8, max(1, int(first_use_deadline - time.monotonic()))),
                        description="Android's per-source install permission switch",
                    )
                    break
                except RuntimeError:
                    activity_state = adb(
                        "shell", "dumpsys", "activity", "activities", check=False
                    )
                    resumed_line = resumed_activity_line(activity_state)
                    if any(marker in resumed_line.casefold() for marker in installer_markers):
                        installer_opened_before_permission = True
                        if legacy_source_update:
                            legacy_source_auto_install_seen = True
                            report["legacy_source_auto_opened_package_installer"] = True
                        break

            if source_switch is not None:
                report["first_use_install_source_settings_opened"] = True
                if source_switch.attrib.get("checked") != "true":
                    tap_node(source_switch)
                    time.sleep(2)

                appops = adb(
                    "shell", "appops", "get", PACKAGE, "REQUEST_INSTALL_PACKAGES", check=False
                )
                report["install_source_appop"] = appops.strip()
                if "allow" not in appops.casefold():
                    raise RuntimeError(
                        "Android's install-from-this-source permission did not become allowed: "
                        + appops
                    )
                adb("shell", "input", "keyevent", "4")
                time.sleep(4)
                if not legacy_source_update:
                    # The first tap only opened Android Settings; require a second,
                    # separate tap on the ready button to start PackageInstaller.
                    in_app_install_tapped = False
                    report["in_app_update_install_button_tapped_by_test_device"] = False
                permission_flow_pass = True
                report["first_use_install_source_permission"] = "PASS"
            elif installer_opened_before_permission:
                permission_flow_pass = True
                report["first_use_install_source_permission"] = "ALREADY_ALLOWED"
            else:
                raise RuntimeError(
                    "The app did not reach Android's install-source settings or PackageInstaller."
                )
        else:
            report["first_use_install_source_permission"] = "NOT_REQUIRED_BELOW_ANDROID_8"

        if not permission_flow_pass:
            raise RuntimeError("The Android install-source permission flow did not complete.")
        if api_level == 23:
            # Android 6's AOSP image lacks a reliable UiAutomation tree. Detect the
            # rendered native ready button, issue one measured tap, and require a
            # distinct PackageInstaller hand-off before the separate confirmation step.
            tap_api23_in_app_update_button(current_code, report, installer_markers)
            in_app_install_tapped = True
        confirmation_seen = bool(
            report.get("api23_package_installer_confirmation_screen_visible", False)
        ) if api_level == 23 else False
        confirmation_tapped = False
        confirmation_action_sent = False
        deadline = time.monotonic() + WAIT_SECONDS
        last_activity = ""
        last_ui = ""
        last_webview_tls_scan_at = 0.0
        while time.monotonic() < deadline:
            installed = installed_version_code()
            if installed == current_code:
                if api_level == 23 and confirmation_action_sent and confirmation_seen:
                    confirmation_tapped = True
                    report["package_installer_confirmation_approved_by_test_device"] = True
                    report["package_installer_installed_target_version"] = installed
                break

            last_activity = adb(
                "shell", "dumpsys", "activity", "activities", check=False
            )
            resumed_line = resumed_activity_line(last_activity)
            foreground_is_installer = any(
                marker in resumed_line.casefold() for marker in installer_markers
            )
            if (
                foreground_is_installer
                and legacy_source_update
                and not in_app_install_tapped
            ):
                legacy_source_auto_install_seen = True
                report["legacy_source_auto_opened_package_installer"] = True
            if api_level == 23:
                # WebView TLS warnings are independent of the native updater's fixed-host
                # HttpsURLConnection. Keep them as diagnostics only: they do not identify
                # the failed URL or client path and must never cancel a verified APK update.
                # No WebView X509Util message is treated as an updater transport failure.
                recent_logcat = ""
                if time.monotonic() - last_webview_tls_scan_at >= 10:
                    recent_logcat = adb(
                        "logcat", "-d", "-t", "300", "-s",
                        "chromium:E", "X509Util:V", check=False
                    )
                    last_webview_tls_scan_at = time.monotonic()
                if (
                    "Trust anchor for certification path not found" in recent_logcat
                    or "CERTIFICATE_VERIFY_FAILED" in recent_logcat
                ):
                    report["unattributed_webview_tls_warning_observed"] = True
                    report["unattributed_webview_tls_log_excerpt"] = recent_logcat[-3000:]
                if foreground_is_installer:
                    confirmation_seen = bool(
                        report.get("api23_package_installer_confirmation_screen_visible", False)
                    )
                    if confirmation_seen and not confirmation_action_sent:
                        # This input is sent only after a new ActivityManager Displayed
                        # event and a non-blank screenshot of the actual installer UI.
                        installer_button = find_api23_installer_install_button(
                            ARTIFACTS / "api23-package-installer-confirmation.png"
                        )
                        if installer_button is None:
                            raise RuntimeError(
                                "The rendered API 23 PackageInstaller screen was visible, "
                                "but its right-hand INSTALL action could not be identified. "
                                "No system confirmation input was sent."
                            )
                        button_x1, button_y1, button_x2, button_y2 = (
                            int(value) for value in installer_button["bounds_px"]
                        )
                        install_x = (button_x1 + button_x2) // 2
                        install_y = (button_y1 + button_y2) // 2
                        # Tap the measured INSTALL label itself. DPAD_RIGHT + ENTER
                        # previously focused CANCEL on this API 23 image and aborted.
                        adb("shell", "input", "tap", str(install_x), str(install_y))
                        confirmation_action_sent = True
                        report["api23_package_installer_confirmation_input_sent_by_test_device"] = True
                        report["api23_package_installer_install_button_observation"] = installer_button
                        report["api23_package_installer_install_tap_px"] = [install_x, install_y]
                        if not capture_screenshot(
                            ARTIFACTS / "api23-package-installer-after-confirmation-input.png"
                        ):
                            raise RuntimeError(
                                "The PackageInstaller INSTALL tap was sent, "
                                "but the post-input screenshot could not be captured."
                            )
                        time.sleep(1)
            else:
                raw, root = dump_ui()
                last_ui = raw
                raise_if_tls_trust_blocked(raw)
                if recover_system_anr(root):
                    continue

                # Staging a verified APK must not open PackageInstaller. Exercise
                # the required explicit tap on AI Council's own update button first.
                app_is_foreground = (
                    PACKAGE.casefold() in resumed_line.casefold()
                    and "mainactivity" in resumed_line.casefold()
                )
                if app_is_foreground and not in_app_install_tapped:
                    app_button = clickable_node(root, in_app_install_button)
                    if app_button is not None:
                        (ARTIFACTS / "in-app-update-confirmation.xml").write_text(
                            raw, encoding="utf-8"
                        )
                        tap_node(app_button)
                        in_app_install_tapped = True
                        report["in_app_update_install_button_tapped_by_test_device"] = True
                        time.sleep(3)

                if foreground_is_installer:
                    button = clickable_node(root, install_button)
                    if button is not None:
                        confirmation_seen = True
                        if not confirmation_tapped:
                            (ARTIFACTS / "package-installer-confirmation.xml").write_text(
                                raw, encoding="utf-8"
                            )
                            tap_node(button)
                            confirmation_tapped = True
                            time.sleep(3)
            time.sleep(2)

        final_version = installed_version_code()
        report["in_app_update_install_button_tapped_by_test_device"] = in_app_install_tapped
        report["legacy_source_auto_opened_package_installer"] = legacy_source_auto_install_seen
        report["package_installer_confirmation_seen"] = confirmation_seen
        report["package_installer_confirmation_input_sent_by_test_device"] = confirmation_action_sent
        report["package_installer_confirmation_approved_by_test_device"] = False
        report["installed_version_code_after_update"] = final_version
        if final_version != current_code:
            raise RuntimeError(
                "The installed app did not reach the current release through its in-app updater. "
                f"Expected versionCode={current_code}, found {final_version}. "
                f"Last activity={last_activity[-5000:]}; last UI={last_ui[-5000:]}"
            )
        if legacy_source_update:
            if not legacy_source_auto_install_seen:
                raise RuntimeError(
                    "The v1.0.16 transition did not reach PackageInstaller; the legacy source hand-off was not observed."
                )
        elif not in_app_install_tapped:
            raise RuntimeError(
                "The v1.0.17+ updater did not expose the in-app Install update button for an explicit test-device tap."
            )
        if not confirmation_seen or not confirmation_tapped:
            raise RuntimeError(
                "The app reached the target version without an observed Android system "
                "installation-confirmation action; explicit-confirmation evidence is required."
            )

        if api_level >= 33:
            # Avoid the Android 13+ notification permission dialog obscuring the
            # post-update relaunch check; notification permission is not the
            # PackageInstaller consent being tested above.
            adb("shell", "pm", "grant", PACKAGE, "android.permission.POST_NOTIFICATIONS")
            report["notification_permission_pregranted_for_test"] = True
        else:
            report["notification_permission_pregranted_for_test"] = False

        # PackageInstaller replaces the APK and Android terminates the old app process.
        # Reuse the strict launch verifier: a historical TaskRecord containing our package
        # plus an unrelated resumed launcher Activity is not proof that the updated app ran.
        report["pre_update_main_activity_launch"] = report.get("main_activity_launch")
        report["pre_update_main_activity_resumed_line"] = report.get("main_activity_resumed_line")
        report["pre_update_main_activity_process_id"] = report.get("main_activity_process_id")

        # Do not confuse PackageManager's early versionCode visibility with a completed
        # install. Wait for the receiver's STATUS_SUCCESS callback and for Android to stop
        # the process that was loaded before the package replacement, then launch the new APK.
        wait_for_package_install_success_and_process_exit(current_code, report)
        report["package_installer_confirmation_approved_by_test_device"] = (
            confirmation_tapped
            and final_version == current_code
            and report.get("package_installer_success_callback_seen") is True
        )

        launch_and_verify_main_activity(report, api_level)
        post_update_resumed = report.get("main_activity_resumed_line", "")
        post_update_pid = report.get("main_activity_process_id", "")
        post_update_is_ai_council = (
            PACKAGE.casefold() in post_update_resumed.casefold()
            and "mainactivity" in post_update_resumed.casefold()
            and bool(post_update_pid)
        )
        report["updated_app_relaunch_resumed_line"] = post_update_resumed
        report["updated_app_relaunch_process_id"] = post_update_pid
        report["updated_app_relaunch"] = (
            "PASS" if report.get("main_activity_launch") == "PASS" and post_update_is_ai_council
            else "FAIL"
        )
        if report["updated_app_relaunch"] != "PASS":
            raise RuntimeError(
                "The updated app's exact MainActivity did not become the resumed Activity "
                "with a running process after PackageInstaller completed. "
                f"resumed={post_update_resumed!r}; pid={post_update_pid!r}."
            )

        if api_level == 23:
            # Chrome 44 may finish an intermediate redirect page before the final Worker
            # response. Require the native shell to log that the unsupported-module panel
            # was actually made visible on the final active page, not merely that Activity resumed.
            compatibility_deadline = time.monotonic() + 45
            compatibility_log = ""
            compatibility_marker = (
                "MODULE_SUPPORT=UNSUPPORTED; COMPATIBILITY_PANEL=VISIBLE; "
                "WARNING_TEXT_VISIBLE=true; OPEN_BROWSER_VISIBLE=true"
            )
            while time.monotonic() < compatibility_deadline:
                compatibility_log = adb("logcat", "-d", "-t", "6000", check=False)
                if compatibility_marker in compatibility_log:
                    break
                time.sleep(2)
            report["api23_webview_compatibility_warning"] = (
                "PASS" if compatibility_marker in compatibility_log else "FAIL"
            )
            report["api23_webview_compatibility_log_excerpt"] = [
                line for line in compatibility_log.splitlines()
                if "AICouncilWebViewCompat" in line
            ][-10:]
            if compatibility_marker not in compatibility_log:
                raise RuntimeError(
                    "API 23 legacy WebView did not report the user-visible "
                    "unsupported-JavaScript-modules compatibility panel after relaunch."
                )
            compatibility_screenshot = ARTIFACTS / "api23-webview-compatibility-panel.png"
            if not capture_screenshot(compatibility_screenshot):
                raise RuntimeError(
                    "API 23 compatibility warning was logged but its screenshot was not captured."
                )
            report["api23_webview_compatibility_panel_screenshot"] = str(
                compatibility_screenshot.relative_to(ROOT)
            )

        workmanager_deadline = time.monotonic() + 90
        workmanager_log = ""
        jobscheduler_dump = ""
        scheduled_lines: list[str] = []
        service_enabled_lines: list[str] = []
        enqueue_success_lines: list[str] = []
        enqueue_failed_lines: list[str] = []
        work_state_lines: list[str] = []
        workmanager_job_lines: list[str] = []
        while time.monotonic() < workmanager_deadline:
            workmanager_log = adb("logcat", "-d", "-t", "6000", check=False)
            scheduled_lines = [
                line for line in workmanager_log.splitlines()
                if "WM-SystemJobScheduler" in line and "Scheduling work ID" in line
            ]
            service_enabled_lines = [
                line for line in workmanager_log.splitlines()
                if "WM-Schedulers" in line
                and "Created SystemJobScheduler and enabled SystemJobService" in line
            ]
            enqueue_success_lines = [
                line for line in workmanager_log.splitlines()
                if "BACKGROUND_UPDATE_WORK_ENQUEUE=SUCCESS policy=UPDATE" in line
            ]
            enqueue_failed_lines = [
                line for line in workmanager_log.splitlines()
                if "BACKGROUND_UPDATE_WORK_ENQUEUE=FAILED" in line
            ]
            work_state_lines = [
                line for line in workmanager_log.splitlines()
                if "BACKGROUND_UPDATE_WORK_STATE" in line
            ]
            # The app must reconcile the persisted unique WorkSpec after package
            # replacement; a successful enqueue operation alone is not sufficient.
            # The OS JobScheduler registry remains the authoritative scheduled-job proof.
            jobscheduler_dump = adb(
                "shell", "dumpsys", "jobscheduler", check=False
            )
            workmanager_job_lines = workmanager_jobscheduler_registration_lines(
                jobscheduler_dump
            )
            if enqueue_failed_lines:
                break
            if enqueue_success_lines and workmanager_job_lines:
                break
            time.sleep(3)
        report["periodic_background_update_diagnostics"] = {
            "system_job_service_enabled": bool(service_enabled_lines),
            "system_job_service_initialization_log_lines": service_enabled_lines[-5:],
            "work_enqueue_success": bool(enqueue_success_lines),
            "work_enqueue_success_log_lines": enqueue_success_lines[-5:],
            "work_enqueue_failure_log_lines": enqueue_failed_lines[-5:],
            "work_state_log_lines": work_state_lines[-5:],
            "scheduler_log_lines": scheduled_lines[-5:],
            "scheduler_log_lines_are_optional_diagnostics": True,
            "jobscheduler_system_job_service_registered": bool(workmanager_job_lines),
            "jobscheduler_system_job_service_job_count": len(workmanager_job_lines),
            "jobscheduler_system_job_service_job_lines": workmanager_job_lines[-10:],
        }
        if enqueue_failed_lines:
            report["jobscheduler_dump_tail"] = jobscheduler_dump[-8000:]
            raise RuntimeError(
                "WorkManager rejected the periodic update scheduling request: "
                + enqueue_failed_lines[-1].strip()[-700:]
            )
        if not enqueue_success_lines:
            report["jobscheduler_dump_tail"] = jobscheduler_dump[-8000:]
            raise RuntimeError(
                "The updated app did not confirm enqueueUniquePeriodicWork(UPDATE) "
                "within 90 seconds."
            )
        if not workmanager_job_lines:
            report["jobscheduler_dump_tail"] = jobscheduler_dump[-8000:]
            raise RuntimeError(
                "WorkManager accepted the UPDATE operation but Android JobScheduler "
                "did not register SystemJobService within 90 seconds."
            )
        report["periodic_background_update_work"] = "PASS"

        fatal = adb("logcat", "-d", "-t", "6000", check=False)
        if "FATAL EXCEPTION" in fatal and PACKAGE in fatal:
            raise RuntimeError("Android logcat contains a fatal exception for AI Council.")

        report["status"] = "PASS"
        report["automatic_discovery_download_checksum_validation_and_user_confirmed_install"] = "PASS"
        report["scope_note"] = (
            "This proves the released updater flow on the listed emulator API level; "
            "it is not a claim that every OEM device was physically tested."
        )
        return_code = 0
    except Exception as error:
        report["status"] = "BLOCKED" if isinstance(error, AcceptanceBlocked) else "FAIL"
        if isinstance(error, AcceptanceBlocked):
            report["functional_test_classification"] = error.classification
        report["error"] = str(error)
        return_code = 1
    finally:
        capture_evidence(report)

    print(json.dumps(report, ensure_ascii=False, indent=2))
    return return_code


if __name__ == "__main__":
    sys.exit(main())
