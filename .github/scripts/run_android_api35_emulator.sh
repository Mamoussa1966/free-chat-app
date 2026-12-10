#!/usr/bin/env bash
# API 35 TCG emulator bootstrap with explicit ADB readiness and unlock retries.
# This replaces android-emulator-runner's one-shot keyevent immediately after
# sys.boot_completed; that action can race an ADB device that is still offline.
set -Eeuo pipefail

ANDROID_HOME="${ANDROID_HOME:-${ANDROID_SDK_ROOT:-/usr/local/lib/android/sdk}}"
export ANDROID_HOME
export ANDROID_AVD_HOME="${ANDROID_AVD_HOME:-$HOME/.android/avd}"
export ANDROID_SERIAL="emulator-5554"
export ANDROID_I_WANT_MY_TCG="yes"

AVD_NAME="ai-council-api35"
EMULATOR_PORT=5554
SERIAL="emulator-${EMULATOR_PORT}"
SYSTEM_IMAGE="system-images;android-35;google_apis;x86_64"
ARTIFACT_DIR="artifacts/android-auto-update"
LOG_FILE="${RUNNER_TEMP:-/tmp}/ai-council-api35-emulator.log"
EMU_PID=""
FAILURE_REASON=""
ACCEPTANCE_STARTED=0

mkdir -p "$ANDROID_AVD_HOME" "$ARTIFACT_DIR"
SDKMANAGER="$ANDROID_HOME/cmdline-tools/latest/bin/sdkmanager"
AVDMANAGER="$ANDROID_HOME/cmdline-tools/latest/bin/avdmanager"
EMULATOR="$ANDROID_HOME/emulator/emulator"
ADB="$ANDROID_HOME/platform-tools/adb"

[[ -x "$SDKMANAGER" ]] || SDKMANAGER="$(command -v sdkmanager)"
[[ -x "$AVDMANAGER" ]] || AVDMANAGER="$(command -v avdmanager)"
[[ -x "$EMULATOR" ]]
[[ -x "$ADB" ]]

collect_failure_evidence() {
  local exit_code="$1"
  {
    echo "classification=NOT_EXECUTED_EMULATOR_STARTUP_FAILURE"
    echo "exit_code=$exit_code"
    echo "failure_reason=${FAILURE_REASON:-unspecified}"
    echo "production_sha=${GITHUB_SHA:-unknown}"
    echo "android_serial=$SERIAL"
    echo "--- adb devices ---"
    "$ADB" devices -l 2>&1 || true
    echo "--- emulator process ---"
    ps -ef | grep '[e]mulator.*ai-council-api35' || true
    echo "--- emulator log tail ---"
    tail -n 180 "$LOG_FILE" 2>/dev/null || true
  } > "$ARTIFACT_DIR/api35-emulator-launch-diagnostics.txt"
  local classification="NOT_EXECUTED_EMULATOR_STARTUP_FAILURE"
  if [[ "$ACCEPTANCE_STARTED" -eq 1 ]]; then
    classification="ACCEPTANCE_SCRIPT_EXECUTED_FAILURE"
  fi
  python3 - "$ARTIFACT_DIR/api35-emulator-launch-result.json" "$exit_code" "${FAILURE_REASON:-unspecified}" "$classification" <<'PY'
import json, sys
from pathlib import Path
Path(sys.argv[1]).write_text(json.dumps({
    "classification": sys.argv[4],
    "exit_code": int(sys.argv[2]),
    "failure_reason": sys.argv[3],
}, indent=2) + "\n", encoding="utf-8")
PY
}

cleanup() {
  local status="$?"
  trap - EXIT
  if [[ "$status" -ne 0 && -z "${FAILURE_REASON}" ]]; then
    FAILURE_REASON="Launcher or acceptance command exited with status $status."
  fi
  if [[ "$status" -ne 0 ]]; then
    collect_failure_evidence "$status" || true
  fi
  if [[ -n "$EMU_PID" ]]; then
    "$ADB" -s "$SERIAL" emu kill >/dev/null 2>&1 || true
    kill "$EMU_PID" >/dev/null 2>&1 || true
  fi
  exit "$status"
}
trap cleanup EXIT

echo "ANDROID_SDK_ROOT=$ANDROID_HOME"
echo "Installing API 35 Google APIs emulator components."
set +o pipefail
yes | "$SDKMANAGER" --licenses >/dev/null
set -o pipefail
"$SDKMANAGER" --install "platform-tools" "emulator" "platforms;android-35" "$SYSTEM_IMAGE"

echo "Creating a clean API 35 AVD."
printf 'no\n' | "$AVDMANAGER" create avd --force -n "$AVD_NAME" -k "$SYSTEM_IMAGE" --device "pixel_2"

"$ADB" start-server
echo "Starting the emulator with TCG; hardware acceleration is disabled by policy."
"$EMULATOR" -port "$EMULATOR_PORT" -avd "$AVD_NAME" \
  -no-window -no-audio -no-boot-anim -no-snapshot -no-snapshot-load \
  -gpu swiftshader_indirect -accel off \
  >"$LOG_FILE" 2>&1 &
EMU_PID="$!"

# Do not treat sys.boot_completed=1 by itself as readiness. Require ADB's
# device state to be online and the activity/package/input services to remain
# available continuously before sending any UI event.
BOOT_TIMEOUT_SECONDS=1800
REQUIRED_STABLE_SECONDS=45
deadline=$((SECONDS + BOOT_TIMEOUT_SECONDS))
stable_since=0
last_reconnect=0
last_log=0
ready=0

while (( SECONDS < deadline )); do
  state="$("$ADB" devices 2>/dev/null | awk -v serial="$SERIAL" '$1 == serial {print $2; exit}')"
  now="$SECONDS"
  boot_complete="unknown"
  activity_service="unknown"
  package_service="unknown"
  input_service="unknown"

  if [[ "$state" == "offline" ]]; then
    stable_since=0
    if (( now - last_reconnect >= 20 )); then
      echo "ADB reports $SERIAL offline; requesting reconnect."
      "$ADB" reconnect offline >/dev/null 2>&1 || true
      last_reconnect="$now"
    fi
  elif [[ "$state" == "device" ]]; then
    boot_complete="$(timeout 20s "$ADB" -s "$SERIAL" shell getprop sys.boot_completed 2>/dev/null | tr -d '\r' || true)"
    activity_service="$(timeout 20s "$ADB" -s "$SERIAL" shell service check activity 2>/dev/null | tr -d '\r' || true)"
    package_service="$(timeout 20s "$ADB" -s "$SERIAL" shell service check package 2>/dev/null | tr -d '\r' || true)"
    input_service="$(timeout 20s "$ADB" -s "$SERIAL" shell service check input 2>/dev/null | tr -d '\r' || true)"

    if [[ "$boot_complete" == "1" ]] \
      && [[ "$activity_service" == *": found" ]] \
      && [[ "$package_service" == *": found" ]] \
      && [[ "$input_service" == *": found" ]]; then
      if (( stable_since == 0 )); then
        stable_since="$now"
        echo "Android services ready; beginning ${REQUIRED_STABLE_SECONDS}-second stability window."
      elif (( now - stable_since >= REQUIRED_STABLE_SECONDS )); then
        ready=1
        break
      fi
    else
      stable_since=0
    fi
  else
    stable_since=0
  fi

  if (( now - last_log >= 30 )); then
    echo "API35 boot wait: adb_state=${state:-missing}; boot=${boot_complete}; activity=${activity_service}; package=${package_service}; input=${input_service}; elapsed=$((now - (deadline - BOOT_TIMEOUT_SECONDS)))s"
    last_log="$now"
  fi
  sleep 5
done

if [[ "$ready" -ne 1 ]]; then
  FAILURE_REASON="API 35 emulator did not reach 45 seconds of online ADB plus stable boot/activity/package/input services within ${BOOT_TIMEOUT_SECONDS}s."
  echo "$FAILURE_REASON" >&2
  exit 1
fi

# Retry the exact unlock event which failed in the prior pinned action. Each
# attempt first confirms ADB is online; a transient Broken pipe is not fatal.
unlocked=0
for attempt in $(seq 1 8); do
  "$ADB" -s "$SERIAL" wait-for-device
  if timeout 30s "$ADB" -s "$SERIAL" shell input keyevent 82; then
    unlocked=1
    echo "API35_UNLOCK_EVENT=PASS attempt=$attempt"
    break
  fi
  echo "API35 unlock attempt $attempt failed; waiting for ADB/system services before retry."
  "$ADB" reconnect offline >/dev/null 2>&1 || true
  sleep 5
done

if [[ "$unlocked" -ne 1 ]]; then
  FAILURE_REASON="The API 35 emulator stayed booted but input keyevent 82 failed after 8 bounded retries."
  echo "$FAILURE_REASON" >&2
  exit 1
fi

echo "API35_EMULATOR_BOOTSTRAP=PASS"
ACCEPTANCE_STARTED=1
python3 .github/scripts/verify_android_auto_update.py
