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
adb shell pm path com.mamoussa.aicouncil | tee artifacts/android-emulator/installed-package-path.txt
grep -F 'package:' artifacts/android-emulator/installed-package-path.txt
adb shell cmd package resolve-activity --brief -a android.intent.action.MAIN -c android.intent.category.LAUNCHER com.mamoussa.aicouncil > artifacts/android-emulator/resolved-launch-activity.txt
cat artifacts/android-emulator/resolved-launch-activity.txt
grep -F 'com.mamoussa.aicouncil/.MainActivity' artifacts/android-emulator/resolved-launch-activity.txt

# Android 15 may report sys.boot_completed before its active Internet network is
# validated. The prior run launched Streamlit immediately after boot and captured
# WebView ERROR_HOST_LOOKUP (-2); ConnectivityService only reported VALIDATED
# minutes later. Require both an INTERNET+VALIDATED network and DNS resolution
# for the exact native Streamlit host before first navigation.
native_app_host="$(sed -n '/STREAMLIT_APP_HOST =/{n;s/^[[:space:]]*"\([^"]*\)".*/\1/p;}' android/app/src/main/java/com/mamoussa/aicouncil/MainActivity.java)"
if [[ -z "$native_app_host" ]]; then
  echo "ANDROID_EMULATOR_BLOCKED: could not resolve the native Streamlit host from MainActivity."
  exit 1
fi
network_deadline=$((SECONDS + 300))
network_stable_since=0
network_ready=0
while (( SECONDS < network_deadline )); do
  timeout 10s adb shell dumpsys connectivity > artifacts/android-emulator/connectivity-before-launch.txt 2>&1 || true
  connectivity_validated=0
  if grep -q 'INTERNET' artifacts/android-emulator/connectivity-before-launch.txt \
      && grep -q 'VALIDATED' artifacts/android-emulator/connectivity-before-launch.txt; then
    connectivity_validated=1
  fi

  dns_probe="$(timeout 8s adb shell ping -c 1 -W 3 "$native_app_host" 2>&1 || true)"
  printf '%s\n' "$dns_probe" > artifacts/android-emulator/native-host-dns-probe.txt
  host_dns_resolved=0
  if grep -Eiq '^PING[[:space:]].*\([0-9a-fA-F:.]+\)' artifacts/android-emulator/native-host-dns-probe.txt; then
    host_dns_resolved=1
  fi

  if [[ "$connectivity_validated" == "1" && "$host_dns_resolved" == "1" ]]; then
    if (( network_stable_since == 0 )); then
      network_stable_since=$SECONDS
    elif (( SECONDS - network_stable_since >= 10 )); then
      network_ready=1
      break
    fi
  else
    network_stable_since=0
  fi
  sleep 5
done
if [[ "$network_ready" != "1" ]]; then
  echo "ANDROID_NETWORK_VALIDATED=FAIL" >> artifacts/android-emulator/emulator-result.txt
  echo "STREAMLIT_HOST_DNS_RESOLUTION=FAIL" >> artifacts/android-emulator/emulator-result.txt
  adb shell getprop > artifacts/android-emulator/system-properties.txt 2>&1 || true
  adb shell settings get global private_dns_mode > artifacts/android-emulator/private-dns-mode.txt 2>&1 || true
  adb shell settings get global private_dns_specifier > artifacts/android-emulator/private-dns-specifier.txt 2>&1 || true
  adb logcat -d -t 8000 > artifacts/android-emulator/logcat.txt 2>&1 || true
  echo "ANDROID_EMULATOR_BLOCKED: Android Internet validation and native Streamlit host DNS were not stable before launch."
  exit 1
fi
echo "ANDROID_NETWORK_VALIDATED=PASS" >> artifacts/android-emulator/emulator-result.txt
echo "STREAMLIT_HOST_DNS_RESOLUTION=PASS" >> artifacts/android-emulator/emulator-result.txt

# Do not use synchronous am start -W: on a cold Android 15/WebView boot it can
# time out even though ActivityManager is still starting the requested Activity.
# Dispatch explicitly, then decide from ActivityManager state, not from the wait result.
launch_command_ok=1
if ! adb shell am start -n com.mamoussa.aicouncil/.MainActivity > artifacts/android-emulator/activity-launch.txt 2>&1; then
  launch_command_ok=0
fi
cat artifacts/android-emulator/activity-launch.txt
if [[ "$launch_command_ok" == "1" ]]; then
  echo "MAIN_ACTIVITY_LAUNCH_REQUEST=DISPATCHED" >> artifacts/android-emulator/emulator-result.txt
else
  echo "MAIN_ACTIVITY_LAUNCH_REQUEST=COMMAND_ERROR" >> artifacts/android-emulator/emulator-result.txt
fi

# Give Android a bounded launch window (up to 7.5 minutes worst case) to attach the process and resume the exact app
# Activity. Polling is bounded; every failure path saves logs, window state and
# a screenshot so a runner timeout cannot erase the diagnostic evidence.
launched=0
for attempt in $(seq 1 90); do
  if timeout 3s adb shell dumpsys activity activities > artifacts/android-emulator/activity-state-launch-latest.txt 2>/dev/null; then
    if grep -F 'topResumedActivity=ActivityRecord' artifacts/android-emulator/activity-state-launch-latest.txt | grep -F 'com.mamoussa.aicouncil/.MainActivity' >/dev/null; then
      launched=1
      cp artifacts/android-emulator/activity-state-launch-latest.txt artifacts/android-emulator/activity-state-launch.txt
      break
    fi
  fi

  if (( attempt % 15 == 0 )); then
    adb logcat -d -s AICouncilWebViewCompat:I AndroidRuntime:E > artifacts/android-emulator/activity-start-debug.txt 2>/dev/null || true
    echo "ANDROID_MAIN_ACTIVITY_START_WAIT attempt=$attempt"
  fi
  sleep 2
done
if [[ "$launched" != "1" ]]; then
  echo "ANDROID_MAIN_ACTIVITY_TOP_RESUMED=FAIL" >> artifacts/android-emulator/emulator-result.txt
  adb shell dumpsys activity activities > artifacts/android-emulator/activity-state.txt || true
  adb shell dumpsys window windows > artifacts/android-emulator/window-manager-state.txt || true
  adb shell dumpsys activity exit-info com.mamoussa.aicouncil > artifacts/android-emulator/application-exit-info.txt 2>&1 || true
  adb logcat -d -t 12000 > artifacts/android-emulator/logcat.txt || true
  adb logcat -d -s AICouncilWebViewCompat:I AndroidRuntime:E > artifacts/android-emulator/activity-start-debug.txt 2>/dev/null || true
  adb exec-out screencap -p > artifacts/android-emulator/installed-app-first-view.png || true
  echo "ANDROID_EMULATOR_BLOCKED: MainActivity did not become top-resumed within the bounded launch window."
  exit 1
fi
echo "ANDROID_MAIN_ACTIVITY_TOP_RESUMED=PASS" >> artifacts/android-emulator/emulator-result.txt

# Require a single current snapshot proving the same MainActivity is top-resumed,
# has state=RESUMED, reportedDrawn=true, and firstWindowDrawn=true. Do not retain
# a stale PASS from an earlier iteration if Android returns to Home afterwards.
ui_drawn=0
streamlit_dom_ready=0
for attempt in $(seq 1 240); do
  ui_drawn=0
  adb shell dumpsys activity activities > artifacts/android-emulator/activity-state-latest.txt
  if grep -F 'topResumedActivity=ActivityRecord' artifacts/android-emulator/activity-state-latest.txt \
      | grep -F 'com.mamoussa.aicouncil/.MainActivity' >/dev/null \
      && awk '
        function finish_record() {
          if (in_activity && reported_drawn && first_window_drawn && activity_resumed) {
            drawn = 1
          }
        }
        /ActivityRecord/ {
          finish_record()
          in_activity = index($0, "com.mamoussa.aicouncil/.MainActivity") > 0
          reported_drawn = 0
          first_window_drawn = 0
          activity_resumed = 0
        }
        in_activity && /reportedDrawn=true/ { reported_drawn = 1 }
        in_activity && /firstWindowDrawn=true/ { first_window_drawn = 1 }
        in_activity && /state=RESUMED/ { activity_resumed = 1 }
        END {
          finish_record()
          exit !drawn
        }
      ' artifacts/android-emulator/activity-state-latest.txt; then
    ui_drawn=1
  fi

  if (( attempt % 5 == 0 )); then
    adb logcat -d -s AICouncilWebViewCompat:I > artifacts/android-emulator/webview-acceptance-log.txt
    if grep -F 'MODULE_SUPPORT=SUPPORTED; COMPATIBILITY_PANEL=HIDDEN' artifacts/android-emulator/webview-acceptance-log.txt >/dev/null \
        && grep -F 'STREAMLIT_DOM_ACCEPTANCE="streamlitRoot=true;streamlitMain=true;mainContent=true;appTitle=true;notFound=false' artifacts/android-emulator/webview-acceptance-log.txt >/dev/null; then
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
  if grep -F 'MAIN_ACTIVITY_ON_CREATE' <(adb logcat -d -s AICouncilWebViewCompat:I) >/dev/null; then
    echo "MAIN_ACTIVITY_ON_CREATE=PASS" >> artifacts/android-emulator/emulator-result.txt
  else
    echo "MAIN_ACTIVITY_ON_CREATE=FAIL" >> artifacts/android-emulator/emulator-result.txt
  fi
  adb shell dumpsys window windows > artifacts/android-emulator/window-manager-state.txt || true
  adb logcat -d -t 8000 > artifacts/android-emulator/logcat.txt
  adb exec-out screencap -p > artifacts/android-emulator/installed-app-first-view.png || true
  # Preserve root-cause evidence for an Activity that resumes but never gets a
  # first window draw. This distinguishes app exit/crash from an overloaded emulator.
  adb shell dumpsys activity exit-info com.mamoussa.aicouncil > artifacts/android-emulator/application-exit-info.txt 2>&1 || true
  adb shell dumpsys cpuinfo > artifacts/android-emulator/system-cpuinfo.txt 2>&1 || true
  adb shell dumpsys meminfo com.mamoussa.aicouncil > artifacts/android-emulator/application-memory-info.txt 2>&1 || true
  adb shell cmd webviewupdate getCurrentWebViewPackage > artifacts/android-emulator/webview-provider.txt 2>&1 || true
  adb shell ps -A > artifacts/android-emulator/process-list.txt 2>&1 || true
  echo "ANDROID_EMULATOR_BLOCKED: current MainActivity draw state and native Streamlit DOM readiness must both pass."
  exit 1
fi

grep -E 'mResumedActivity|topResumedActivity' artifacts/android-emulator/activity-state.txt | grep -F 'com.mamoussa.aicouncil'
echo "ANDROID_APP_WINDOW_DRAWN=PASS" >> artifacts/android-emulator/emulator-result.txt
echo "STREAMLIT_DOM_ACCEPTANCE=PASS" >> artifacts/android-emulator/emulator-result.txt

# Exercise the actual native user-facing refresh button after initial rendering.
python3 android/tools/verify_native_ui_refresh.py
echo "ANDROID_NATIVE_UI_REFRESH=PASS" >> artifacts/android-emulator/emulator-result.txt
echo "ANDROID_LEGACY_REFRESH_TOAST=ABSENT" >> artifacts/android-emulator/emulator-result.txt

# Reproduce a live handset return from background. The WebView must fetch fresh
# hosted content after the threshold, without clearing cookies or local DOM storage.
adb logcat -d -s AICouncilWebViewCompat:I > artifacts/android-emulator/webview-before-background-refresh.txt
adb logcat -c
adb shell input keyevent KEYCODE_HOME

# Start the foreground-resume threshold only after Android actually pauses MainActivity.
# KEYCODE_HOME returns before lifecycle delivery; a fixed sleep from the command itself
# can therefore leave less than WEBVIEW_REFRESH_AFTER_BACKGROUND_MS in the paused state.
background_pause_seen=0
for attempt in $(seq 1 30); do
  adb logcat -d -s AICouncilWebViewCompat:I > artifacts/android-emulator/background-pause-wait-log.txt
  if grep -F 'MAIN_ACTIVITY_ON_PAUSE' artifacts/android-emulator/background-pause-wait-log.txt >/dev/null; then
    background_pause_seen=1
    break
  fi
  sleep 0.5
done
if [[ "$background_pause_seen" != "1" ]]; then
  echo "ANDROID_EMULATOR_BLOCKED: MainActivity did not emit MAIN_ACTIVITY_ON_PAUSE after HOME."
  exit 1
fi
echo "ANDROID_BACKGROUND_PAUSE_CONFIRMED=PASS" >> artifacts/android-emulator/emulator-result.txt

# Wait a full 20 seconds from the confirmed lifecycle event, leaving 5 seconds
# of margin over the app's 15-second refresh threshold.
sleep 20
# Reuse the existing top MainActivity; a plain am start creates a second instance
# for this standard-launchMode activity and bypasses its foreground-resume callback.
adb shell am start --activity-single-top -n com.mamoussa.aicouncil/.MainActivity \
  > artifacts/android-emulator/activity-resume-launch.txt 2>&1
refresh_started=0
refresh_completed=0
for attempt in $(seq 1 90); do
  adb logcat -d -s AICouncilWebViewCompat:I > artifacts/android-emulator/webview-foreground-refresh-log.txt
  if grep -F 'WEBVIEW_FOREGROUND_REFRESH=STARTED' artifacts/android-emulator/webview-foreground-refresh-log.txt >/dev/null; then
    refresh_started=1
  fi
  if [[ "$refresh_started" == "1" ]] \
      && grep -F 'WEBVIEW_FRESH_NETWORK_LOAD=COMPLETE' artifacts/android-emulator/webview-foreground-refresh-log.txt >/dev/null \
      && grep -F 'STREAMLIT_DOM_ACCEPTANCE="streamlitRoot=true;streamlitMain=true;mainContent=true;appTitle=true;notFound=false' artifacts/android-emulator/webview-foreground-refresh-log.txt >/dev/null; then
    refresh_completed=1
    break
  fi
  sleep 2
done
if [[ "$refresh_started" != "1" || "$refresh_completed" != "1" ]]; then
  echo "WEBVIEW_FOREGROUND_REFRESH=FAIL" >> artifacts/android-emulator/emulator-result.txt
  echo "WEBVIEW_FRESH_NETWORK_LOAD=FAIL" >> artifacts/android-emulator/emulator-result.txt
  adb shell dumpsys activity activities > artifacts/android-emulator/activity-state-refresh-failure.txt 2>&1 || true
  adb exec-out screencap -p > artifacts/android-emulator/foreground-refresh-failure.png || true
  adb logcat -d -t 10000 > artifacts/android-emulator/foreground-refresh-logcat.txt 2>&1 || true
  echo "ANDROID_EMULATOR_BLOCKED: WebView did not complete a fresh, rendered foreground refresh."
  exit 1
fi
echo "WEBVIEW_FOREGROUND_REFRESH=PASS" >> artifacts/android-emulator/emulator-result.txt
echo "WEBVIEW_FRESH_NETWORK_LOAD=PASS" >> artifacts/android-emulator/emulator-result.txt
cp artifacts/android-emulator/webview-foreground-refresh-log.txt artifacts/android-emulator/webview-acceptance-log.txt

adb shell dumpsys package com.mamoussa.aicouncil > artifacts/android-emulator/installed-package-state.txt
grep -F "versionCode=$release_version_code" artifacts/android-emulator/installed-package-state.txt
adb shell pm path com.mamoussa.aicouncil | tee artifacts/android-emulator/installed-package-path.txt
adb shell pm get-app-links com.mamoussa.aicouncil > artifacts/android-emulator/app-links.txt || true
# WorkManager registers its SystemJobService in PackageManager even when
# this upgrade scenario has no immediately runnable job. Verify the component
# is enabled in the installed package; an active JobScheduler entry is not
# required for this separate install/launch smoke.
grep -A 8 -F "enabledComponents:" artifacts/android-emulator/installed-package-state.txt | grep -F "androidx.work.impl.background.systemjob.SystemJobService"
echo "WORKMANAGER_SYSTEM_JOB_SERVICE=REGISTERED" >> artifacts/android-emulator/emulator-result.txt

# Keep dumpsys jobscheduler as optional diagnostics. Some Android 15 emulator
# runs close the ADB shell transport after writing the dump (exit 255); this
# must not invalidate the PackageManager component-registration proof or the
# functional upgrade/launch assertions above. The later required logcat check
# still fails closed if ADB remains unavailable.
if adb shell dumpsys jobscheduler > artifacts/android-emulator/background-work-schedule.txt 2>&1; then
  echo "ANDROID_BACKGROUND_SCHEDULER_DIAGNOSTIC=CAPTURED" >> artifacts/android-emulator/emulator-result.txt
else
  scheduler_diagnostic_exit_code=$?
  echo "ANDROID_BACKGROUND_SCHEDULER_DIAGNOSTIC=UNAVAILABLE exit_code=$scheduler_diagnostic_exit_code" >> artifacts/android-emulator/emulator-result.txt
fi

# Capture and inspect the runtime log while ADB is still known to be responsive.
# This is a required safety check: a real AI Council fatal exception must fail
# acceptance before any optional post-acceptance screenshot work begins.
adb logcat -d -t 8000 > artifacts/android-emulator/logcat.txt
if grep -A 10 "FATAL EXCEPTION" artifacts/android-emulator/logcat.txt | grep -F "com.mamoussa.aicouncil" >/dev/null; then
  echo "ANDROID_RUNTIME_FATAL_EXCEPTION=FAIL"
  exit 1
fi

# All functional update, rendered-window, Streamlit DOM, refresh, version and
# WorkManager assertions have now passed. Record that durable result before
# optional UI diagnostics: Android Emulator/QEMU may shut down its ADB transport
# while the final hierarchy/screenshot is collected. Losing that optional
# evidence must not turn a verified APK install into a false installation failure.
echo "APK_INSTALL=PASS" >> artifacts/android-emulator/emulator-result.txt
echo "MAIN_ACTIVITY_RESUMED=PASS" >> artifacts/android-emulator/emulator-result.txt

cp artifacts/android-emulator/webview-acceptance-log.txt artifacts/android-emulator/webview-acceptance-log-final.txt
if adb shell uiautomator dump /sdcard/ai-council-window.xml >/dev/null 2>&1 \
    && adb pull /sdcard/ai-council-window.xml artifacts/android-emulator/window-hierarchy.xml >/dev/null 2>&1 \
    && test -s artifacts/android-emulator/window-hierarchy.xml \
    && adb exec-out screencap -p > artifacts/android-emulator/installed-app-first-view.png 2>/dev/null \
    && test -s artifacts/android-emulator/installed-app-first-view.png; then
  echo "APP_SCREENSHOT=CAPTURED" >> artifacts/android-emulator/emulator-result.txt
else
  echo "APP_SCREENSHOT=UNAVAILABLE_POST_ACCEPTANCE_DIAGNOSTIC" >> artifacts/android-emulator/emulator-result.txt
fi
