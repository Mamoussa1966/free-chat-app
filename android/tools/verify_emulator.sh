#!/usr/bin/env bash
set -euo pipefail

repo_root="${GITHUB_WORKSPACE:-$(pwd)}"
cd "$repo_root"
mkdir -p artifacts/android-emulator

release_version_code="$(awk -F= '$1 == "appVersionCode" { print $2 }' android/version.properties)"
release_version_name="$(awk -F= '$1 == "appVersionName" { print $2 }' android/version.properties)"
if [[ ! "$release_version_code" =~ ^[0-9]+$ ]]; then
  echo "ANDROID_EMULATOR_BLOCKED: appVersionCode must be numeric."
  exit 1
fi
if [[ ! "$release_version_name" =~ ^1\.0\.([0-9]+)$ ]]; then
  echo "ANDROID_EMULATOR_BLOCKED: appVersionName must use the 1.0.N release sequence."
  exit 1
fi
current_patch="${BASH_REMATCH[1]}"
if [[ "$release_version_code" != "$current_patch" ]]; then
  echo "ANDROID_EMULATOR_BLOCKED: appVersionCode must match the 1.0.N patch number."
  exit 1
fi

if [[ "${GITHUB_EVENT_NAME:-}" == "push" && "${GITHUB_REF:-}" == "refs/heads/gitops-v0.4-final" ]]; then
  previous_version_code=$((release_version_code - 1))
  previous_patch=$((current_patch - 1))
  if (( previous_version_code < 1 || previous_patch < 1 )); then
    echo "ANDROID_EMULATOR_BLOCKED: no sequential previous release exists."
    exit 1
  fi
  previous_version_name="1.0.$previous_patch"
  previous_tag="android-v$previous_version_name"
  old_apk="artifacts/android-emulator/$previous_tag.apk"
  old_checksum="artifacts/android-emulator/$previous_tag.apk.sha256"
  old_url="https://github.com/Mamoussa1966/free-chat-app/releases/download/$previous_tag/app-debug.apk"
  old_checksum_url="$old_url.sha256"

  curl --fail --show-error --silent --location --retry 3 --retry-all-errors \
    --connect-timeout 20 --max-time 180 "$old_url" -o "$old_apk"
  curl --fail --show-error --silent --location --retry 3 --retry-all-errors \
    --connect-timeout 20 --max-time 60 "$old_checksum_url" -o "$old_checksum"
  old_sha="$(tr -d '\r' < "$old_checksum" | awk 'NR == 1 { print $1 }')"
  if [[ ! "$old_sha" =~ ^[[:xdigit:]]{64}$ ]]; then
    echo "ANDROID_EMULATOR_BLOCKED: previous release checksum is malformed."
    exit 1
  fi
  printf '%s  %s\n' "$old_sha" "$old_apk" | sha256sum --check -

  adb install --no-streaming "$old_apk"
  adb shell dumpsys package com.mamoussa.aicouncil > artifacts/android-emulator/old-package-state.txt
  grep -F "versionCode=$previous_version_code" artifacts/android-emulator/old-package-state.txt
  echo "UPGRADE_SOURCE=${previous_tag}_OWNER_SIGNED" > artifacts/android-emulator/emulator-result.txt
  adb install -r --no-streaming dist/app-debug.apk | tee artifacts/android-emulator/upgrade-install.txt
  grep -F "Success" artifacts/android-emulator/upgrade-install.txt
  echo "IN_PLACE_UPDATE=android-v${previous_version_name}_TO_android-v${release_version_name}_PASS" >> artifacts/android-emulator/emulator-result.txt
else
  adb install --no-streaming dist/app-debug.apk | tee artifacts/android-emulator/upgrade-install.txt
  grep -F "Success" artifacts/android-emulator/upgrade-install.txt
  echo "FRESH_INSTALL=PASS" > artifacts/android-emulator/emulator-result.txt
fi

adb shell am force-stop com.mamoussa.aicouncil
adb logcat -c
if [ "$(adb shell getprop ro.build.version.sdk | tr -d '\r')" -ge 33 ]; then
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

# ActivityManager can report MainActivity as resumed before its first application
# window is drawn. The previous acceptance captured immediately at that point,
# producing a black screenshot while WebView was still starting. Require both a
# drawn MainActivity window and the native Streamlit DOM probe before PASS.
ui_drawn=0
streamlit_dom_ready=0
for attempt in $(seq 1 150); do
  adb shell dumpsys activity activities > artifacts/android-emulator/activity-state-latest.txt
  if awk '
      /Hist[[:space:]]+#0: ActivityRecord/ {
        in_main_activity = index($0, "com.mamoussa.aicouncil/.MainActivity") > 0
      }
      in_main_activity && /reportedDrawn=true/ { drawn = 1 }
      in_main_activity && /windows=\[Window\{/ && index($0, "com.mamoussa.aicouncil/com.mamoussa.aicouncil.MainActivity") > 0 {
          && index($0, "com.mamoussa.aicouncil/com.mamoussa.aicouncil.MainActivity") > 0 {
        main_window = 1
      }
      END { exit !(drawn && main_window) }
    ' artifacts/android-emulator/activity-state-latest.txt; then
    ui_drawn=1
  fi

  if (( attempt % 5 == 0 )); then
    adb logcat -d -s AICouncilWebViewCompat:I > artifacts/android-emulator/webview-acceptance-log.txt
    if grep -F 'MODULE_SUPPORT=SUPPORTED; COMPATIBILITY_PANEL=HIDDEN' artifacts/android-emulator/webview-acceptance-log.txt >/dev/null \
        && grep -F 'STREAMLIT_DOM_ACCEPTANCE="stApp=true;notFound=false"' artifacts/android-emulator/webview-acceptance-log.txt >/dev/null; then
      streamlit_dom_ready=1
    fi
  fi

  if [[ "$ui_drawn" == "1" && "$streamlit_dom_ready" == "1" ]]; then
    break
  fi
  sleep 2
done

mv artifacts/android-emulator/activity-state-latest.txt artifacts/android-emulator/activity-state.txt
if [[ "$ui_drawn" != "1" || "$streamlit_dom_ready" != "1" ]]; then
  echo "ANDROID_APP_WINDOW_DRAWN=$([[ "$ui_drawn" == "1" ]] && echo PASS || echo FAIL)" >> artifacts/android-emulator/emulator-result.txt
  echo "STREAMLIT_DOM_ACCEPTANCE=$([[ "$streamlit_dom_ready" == "1" ]] && echo PASS || echo FAIL)" >> artifacts/android-emulator/emulator-result.txt
  adb shell dumpsys window windows > artifacts/android-emulator/window-manager-state.txt || true
  adb logcat -d -t 8000 > artifacts/android-emulator/logcat.txt
  adb exec-out screencap -p > artifacts/android-emulator/installed-app-first-view.png || true
  echo "ANDROID_EMULATOR_BLOCKED: MainActivity resume was not sufficient; a drawn window and successful native Streamlit DOM probe are required."
  exit 1
fi

grep -E 'mResumedActivity|topResumedActivity' artifacts/android-emulator/activity-state.txt | grep -F 'com.mamoussa.aicouncil'
echo "ANDROID_APP_WINDOW_DRAWN=PASS" >> artifacts/android-emulator/emulator-result.txt
echo "STREAMLIT_DOM_ACCEPTANCE=PASS" >> artifacts/android-emulator/emulator-result.txt
adb shell dumpsys package com.mamoussa.aicouncil > artifacts/android-emulator/installed-package-state.txt
grep -F "versionCode=$release_version_code" artifacts/android-emulator/installed-package-state.txt
adb shell pm path com.mamoussa.aicouncil | tee artifacts/android-emulator/installed-package-path.txt
adb shell pm get-app-links com.mamoussa.aicouncil > artifacts/android-emulator/app-links.txt || true
adb shell dumpsys jobscheduler > artifacts/android-emulator/background-work-schedule.txt
grep -F "androidx.work.impl.background.systemjob.SystemJobService" artifacts/android-emulator/background-work-schedule.txt
echo "BACKGROUND_PERIODIC_UPDATE_WORK=REGISTERED" >> artifacts/android-emulator/emulator-result.txt
adb shell uiautomator dump /sdcard/ai-council-window.xml >/dev/null 2>&1
adb pull /sdcard/ai-council-window.xml artifacts/android-emulator/window-hierarchy.xml >/dev/null
test -s artifacts/android-emulator/window-hierarchy.xml
adb exec-out screencap -p > artifacts/android-emulator/installed-app-first-view.png
test -s artifacts/android-emulator/installed-app-first-view.png
cp artifacts/android-emulator/webview-acceptance-log.txt artifacts/android-emulator/webview-acceptance-log-final.txt
adb logcat -d -t 8000 > artifacts/android-emulator/logcat.txt
if grep -A 10 "FATAL EXCEPTION" artifacts/android-emulator/logcat.txt | grep -F "com.mamoussa.aicouncil" >/dev/null; then
  echo "ANDROID_RUNTIME_FATAL_EXCEPTION=FAIL"
  exit 1
fi
echo "APK_INSTALL=PASS" >> artifacts/android-emulator/emulator-result.txt
echo "MAIN_ACTIVITY_RESUMED=PASS" >> artifacts/android-emulator/emulator-result.txt
echo "APP_SCREENSHOT=CAPTURED" >> artifacts/android-emulator/emulator-result.txt
