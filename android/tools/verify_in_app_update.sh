#!/usr/bin/env bash
set -euo pipefail

mkdir -p artifacts/android-in-app-update
old_url="https://github.com/Mamoussa1966/free-chat-app/releases/download/android-v1.0.15/app-debug.apk"
old_sha="4383c60d21e1d1524c499cf766141762ec8e352d531b533c61c1c06001946d24"
curl --fail --show-error --silent --location --retry 3 --retry-all-errors \
  --connect-timeout 20 --max-time 180 "$old_url" \
  -o artifacts/android-in-app-update/v1.0.15.apk
printf '%s  %s\n' "$old_sha" artifacts/android-in-app-update/v1.0.15.apk | sha256sum --check -
adb install --no-streaming artifacts/android-in-app-update/v1.0.15.apk \
  | tee artifacts/android-in-app-update/old-install.txt
grep -F "Success" artifacts/android-in-app-update/old-install.txt
sdk="$(adb shell getprop ro.build.version.sdk | tr -d '\r')"
if [ "$sdk" -ge 26 ]; then
  adb shell appops set com.mamoussa.aicouncil REQUEST_INSTALL_PACKAGES allow
else
  adb shell settings put secure install_non_market_apps 1
fi
adb logcat -c
adb shell am start -n com.mamoussa.aicouncil/.MainActivity \
  | tee artifacts/android-in-app-update/old-app-launch.txt

find_button_center() {
  python3 - "$1" <<'PY'
import re
import sys
import xml.etree.ElementTree as ET

root = ET.parse(sys.argv[1]).getroot()
for node in root.iter("node"):
    text = (node.attrib.get("text") or "").strip()
    description = (node.attrib.get("content-desc") or "").strip()
    if text in {"Install", "تثبيت"} or description in {"Install", "تثبيت"}:
        match = re.fullmatch(r"\[(\d+),(\d+)\]\[(\d+),(\d+)\]", node.attrib.get("bounds", ""))
        if match:
            x1, y1, x2, y2 = map(int, match.groups())
            print((x1 + x2) // 2, (y1 + y2) // 2)
            raise SystemExit(0)
raise SystemExit(1)
PY
}

prompt_seen=0
for attempt in $(seq 1 180); do
  adb shell dumpsys activity activities > artifacts/android-in-app-update/activity-state.txt
  if grep -E "PackageInstallerActivity|InstallStart|InstallStaging|packageinstaller" \
      artifacts/android-in-app-update/activity-state.txt >/dev/null; then
    adb shell uiautomator dump /sdcard/ai-council-installer.xml >/dev/null 2>&1 || true
    adb pull /sdcard/ai-council-installer.xml \
      artifacts/android-in-app-update/installer-window.xml >/dev/null 2>&1 || true
    if [ -s artifacts/android-in-app-update/installer-window.xml ]; then
      coords="$(find_button_center artifacts/android-in-app-update/installer-window.xml || true)"
      if [ -n "$coords" ]; then
        read -r x y <<< "$coords"
        adb shell input tap "$x" "$y"
        prompt_seen=1
        break
      fi
    fi
  fi
  sleep 2
done

if [ "$prompt_seen" != "1" ]; then
  adb logcat -d -t 8000 > artifacts/android-in-app-update/update-flow-logcat.txt
  echo "IN_APP_UPDATE_INSTALL_CONFIRMATION=FAIL"
  exit 1
fi

installed=0
for attempt in $(seq 1 120); do
  adb shell dumpsys package com.mamoussa.aicouncil \
    > artifacts/android-in-app-update/package-state.txt
  if grep -F "versionCode=16" artifacts/android-in-app-update/package-state.txt >/dev/null; then
    installed=1
    break
  fi
  adb shell uiautomator dump /sdcard/ai-council-installer.xml >/dev/null 2>&1 || true
  adb pull /sdcard/ai-council-installer.xml \
    artifacts/android-in-app-update/installer-window.xml >/dev/null 2>&1 || true
  if [ -s artifacts/android-in-app-update/installer-window.xml ]; then
    coords="$(python3 - artifacts/android-in-app-update/installer-window.xml <<'PY'
import re
import sys
import xml.etree.ElementTree as ET

root = ET.parse(sys.argv[1]).getroot()
for node in root.iter("node"):
    text = (node.attrib.get("text") or "").strip()
    if text in {"Open", "Done", "فتح", "تم"}:
        match = re.fullmatch(r"\[(\d+),(\d+)\]\[(\d+),(\d+)\]", node.attrib.get("bounds", ""))
        if match:
            x1, y1, x2, y2 = map(int, match.groups())
            print((x1 + x2) // 2, (y1 + y2) // 2)
            raise SystemExit(0)
raise SystemExit(1)
PY
)" || true
    if [ -n "$coords" ]; then
      read -r x y <<< "$coords"
      adb shell input tap "$x" "$y"
    fi
  fi
  sleep 2
done

if [ "$installed" != "1" ]; then
  adb logcat -d -t 8000 > artifacts/android-in-app-update/update-flow-logcat.txt
  echo "IN_APP_UPDATE_V1_0_15_TO_V1_0_16=FAIL"
  exit 1
fi

if [ "$sdk" -ge 33 ]; then
  adb shell pm grant com.mamoussa.aicouncil android.permission.POST_NOTIFICATIONS || true
fi
adb shell am force-stop com.mamoussa.aicouncil
adb shell am start -n com.mamoussa.aicouncil/.MainActivity \
  | tee artifacts/android-in-app-update/updated-app-launch.txt
sleep 8
adb shell dumpsys activity activities > artifacts/android-in-app-update/updated-activity-state.txt
grep -E "mResumedActivity|topResumedActivity" \
  artifacts/android-in-app-update/updated-activity-state.txt \
  | grep -F "com.mamoussa.aicouncil"
adb shell dumpsys jobscheduler > artifacts/android-in-app-update/background-work-schedule.txt
grep -F "androidx.work.impl.background.systemjob.SystemJobService" \
  artifacts/android-in-app-update/background-work-schedule.txt
adb logcat -d -t 8000 > artifacts/android-in-app-update/update-flow-logcat.txt
if grep -A 10 "FATAL EXCEPTION" artifacts/android-in-app-update/update-flow-logcat.txt \
    | grep -F "com.mamoussa.aicouncil" >/dev/null; then
  echo "IN_APP_UPDATE_RUNTIME=FAIL"
  exit 1
fi
echo "IN_APP_UPDATE_V1_0_15_TO_V1_0_16_PASS" \
  > artifacts/android-in-app-update/update-result.txt
echo "ANDROID_USER_CONFIRMATION_SIMULATED_ON_EMULATOR=PASS" \
  >> artifacts/android-in-app-update/update-result.txt
echo "BACKGROUND_PERIODIC_UPDATE_WORK=REGISTERED" \
  >> artifacts/android-in-app-update/update-result.txt
