#!/usr/bin/env bash
set -euo pipefail

echo "ANDROID_API29_SIGNER_TEST_START=1"
adb devices -l

api_level=""
boot_completed=""
device_state=""
for attempt in $(seq 1 40); do
  device_state="$(timeout 12s adb -s emulator-5554 get-state 2>/dev/null | tr -d '\r' || true)"
  api_level="$(timeout 12s adb -s emulator-5554 shell getprop ro.build.version.sdk 2>/dev/null | tr -d '\r' || true)"
  boot_completed="$(timeout 12s adb -s emulator-5554 shell getprop sys.boot_completed 2>/dev/null | tr -d '\r' || true)"

  if [[ "$device_state" == "device" && "$api_level" == "29" && "$boot_completed" == "1" ]]; then
    echo "ANDROID_API29_DEVICE_READY=PASS"
    break
  fi

  echo "ANDROID_API29_DEVICE_WARMUP attempt=$attempt state=$device_state api=$api_level boot=$boot_completed"
  sleep 3
done

if [[ "$device_state" != "device" || "$api_level" != "29" || "$boot_completed" != "1" ]]; then
  echo "ANDROID_API29_DEVICE_READY=FAIL state=$device_state api=$api_level boot=$boot_completed"
  adb devices -l || true
  exit 1
fi

# Let PackageManager and the instrumentation service settle after first boot.
sleep 15
echo "ANDROID_API29_INSTRUMENTATION_BEGIN=1"
gradle --no-daemon --max-workers=1 --no-parallel :app:connectedDebugAndroidTest -p android
echo "ANDROID_API29_SIGNER_INSTRUMENTATION=PASS"
