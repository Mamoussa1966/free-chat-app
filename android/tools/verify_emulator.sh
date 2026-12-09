#!/usr/bin/env bash
set -euo pipefail

repo_root="${GITHUB_WORKSPACE:-$(pwd)}"
cd "$repo_root"
mkdir -p artifacts/android-emulator

if [[ "${GITHUB_EVENT_NAME:-}" == "push" && "${GITHUB_REF:-}" == "refs/heads/gitops-v0.4-final" ]]; then
  old_url="https://github.com/Mamoussa1966/free-chat-app/releases/download/android-v1.0.15/app-debug.apk"
  old_sha="4383c60d21e1d1524c499cf766141762ec8e352d531b533c61c1c06001946d24"
  curl --fail --show-error --silent --location --retry 3 --retry-all-errors \
    --connect-timeout 20 --max-time 180 "$old_url" -o artifacts/android-emulator/v1.0.14.apk
  printf '%s  %s\n' "$old_sha" artifacts/android-emulator/v1.0.14.apk | sha256sum --check -
  adb install --no-streaming artifacts/android-emulator/v1.0.14.apk
  adb shell dumpsys package com.mamoussa.aicouncil > artifacts/android-emulator/old-package-state.txt
  grep -F "versionCode=15" artifacts/android-emulator/old-package-state.txt
  echo "UPGRADE_SOURCE=v1.0.15_OWNER_SIGNED" > artifacts/android-emulator/emulator-result.txt
  adb install -r --no-streaming dist/app-debug.apk | tee artifacts/android-emulator/upgrade-install.txt
  grep -F "Success" artifacts/android-emulator/upgrade-install.txt
  echo "IN_PLACE_UPDATE=v1.0.15_TO_v1.0.16_PASS" >> artifacts/android-emulator/emulator-result.txt
else
  adb install --no-streaming dist/app-debug.apk | tee artifacts/android-emulator/upgrade-install.txt
  grep -F "Success" artifacts/android-emulator/upgrade-install.txt
  echo "FRESH_INSTALL=PASS" > artifacts/android-emulator/emulator-result.txt
fi

adb shell am force-stop com.mamoussa.aicouncil
adb logcat -c
if [ "$(adb shell getprop ro.build.version.sdk | tr -d '\\r')" -ge 33 ]; then
  adb shell pm grant com.mamoussa.aicouncil android.permission.POST_NOTIFICATIONS || true
fi
adb shell am start -n com.mamoussa.aicouncil/.MainActivity | tee artifacts/android-emulator/activity-launch.txt
launched=0
for attempt in $(seq 1 60); do
  if adb shell dumpsys activity activities | grep -E 'mResumedActivity|topResumedActivity' | grep -F 'com.mamoussa.aicouncil' >/dev/null; then
    launched=1
    break
  fi
  sleep 2
done
test "$launched" = "1"
adb shell dumpsys activity activities > artifacts/android-emulator/activity-state.txt
grep -E 'mResumedActivity|topResumedActivity' artifacts/android-emulator/activity-state.txt | grep -F 'com.mamoussa.aicouncil'
adb shell dumpsys package com.mamoussa.aicouncil > artifacts/android-emulator/installed-package-state.txt
grep -F "versionCode=16" artifacts/android-emulator/installed-package-state.txt
adb shell pm path com.mamoussa.aicouncil | tee artifacts/android-emulator/installed-package-path.txt
adb shell pm get-app-links com.mamoussa.aicouncil > artifacts/android-emulator/app-links.txt || true
adb shell dumpsys jobscheduler > artifacts/android-emulator/background-work-schedule.txt
grep -F "androidx.work.impl.background.systemjob.SystemJobService" artifacts/android-emulator/background-work-schedule.txt
echo "BACKGROUND_PERIODIC_UPDATE_WORK=REGISTERED" >> artifacts/android-emulator/emulator-result.txt
adb shell uiautomator dump /sdcard/ai-council-window.xml >/dev/null 2>&1 || true
adb pull /sdcard/ai-council-window.xml artifacts/android-emulator/window-hierarchy.xml >/dev/null 2>&1 || true
adb exec-out screencap -p > artifacts/android-emulator/installed-app-first-view.png
test -s artifacts/android-emulator/installed-app-first-view.png
adb logcat -d -t 5000 > artifacts/android-emulator/logcat.txt
if grep -A 10 "FATAL EXCEPTION" artifacts/android-emulator/logcat.txt | grep -F "com.mamoussa.aicouncil" >/dev/null; then
  echo "ANDROID_RUNTIME_FATAL_EXCEPTION=FAIL"
  exit 1
fi
echo "APK_INSTALL=PASS" >> artifacts/android-emulator/emulator-result.txt
echo "MAIN_ACTIVITY_RESUMED=PASS" >> artifacts/android-emulator/emulator-result.txt
echo "APP_SCREENSHOT=CAPTURED" >> artifacts/android-emulator/emulator-result.txt
