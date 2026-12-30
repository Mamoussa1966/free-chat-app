from __future__ import annotations

from pathlib import Path
import subprocess
import importlib.util
import xml.etree.ElementTree as ET


ROOT = Path(__file__).resolve().parents[1]


def test_android_release_requires_persistent_owner_signing_for_production():
    workflow = (ROOT / ".github/workflows/android-apk.yml").read_text(encoding="utf-8")
    gradle = (ROOT / "android/app/build.gradle.kts").read_text(encoding="utf-8")

    for secret_name in (
        "ANDROID_KEYSTORE_BASE64",
        "ANDROID_KEYSTORE_PASSWORD",
        "ANDROID_KEY_ALIAS",
        "ANDROID_KEY_PASSWORD",
    ):
        assert f"secrets.{secret_name}" in workflow
        assert secret_name in workflow

    assert "Prepare the persistent owner signing key for Production releases" in workflow
    assert "Missing repository secret ANDROID_KEYSTORE_BASE64" in workflow
    assert "ANDROID_OWNER_SIGNING_KEY=AVAILABLE" in workflow
    assert 'create("owner")' in gradle
    assert 'signingConfig = signingConfigs.getByName("owner")' in gradle
    assert "ANDROID_SIGNING_STORE_PASSWORD" in gradle
    assert 'release {' in gradle
    assert 'isDebuggable = false' in gradle
    assert 'signingConfig = if (ownerSigningAvailable)' in gradle
    assert ':app:lintRelease :app:assembleRelease' in workflow
    assert 'application-debuggable' in workflow
    assert 'Android 15 Emulator' in workflow
    assert "script: bash android/tools/verify_emulator.sh" in workflow
    emulator_job = workflow.split("\n  emulator:", 1)[1].split("\n  publish:", 1)[0]
    # Match the historically proven API 35 WebView/UI environment from PR #238/#240.
    assert "Enable KVM group permissions for the Android 15 release emulator" in emulator_job
    assert "sudo udevadm trigger --name-match=kvm" in emulator_job
    assert "test -r /dev/kvm && test -w /dev/kvm" in emulator_job
    assert "target: google_apis" in emulator_job
    assert "target: google_atd" not in emulator_job
    assert "disable-linux-hw-accel: false" in emulator_job
    assert "ANDROID_I_WANT_MY_TCG" not in emulator_job
    # Animation toggling triggered an ADB system-service broken pipe after emulator boot.
    assert "disable-animations: false" in workflow
    # Re-running only the emulator job increments run_attempt; its build artifact
    # must remain addressable by run_number, with rebuilds replacing the same artifact.
    assert workflow.count("ai-council-android-${{ github.run_number }}") == 3
    assert "ai-council-android-${{ github.run_number }}-${{ github.run_attempt }}" not in workflow
    assert "          overwrite: true" in workflow
    assert "android-emulator-acceptance-${{ github.sha }}-${{ github.run_attempt }}" in workflow
    emulator_script = (ROOT / "android/tools/verify_emulator.sh").read_text(encoding="utf-8")
    assert "release_version_code=" in emulator_script
    assert "release_version_name=" in emulator_script
    assert "previous_version_code=$((release_version_code - 1))" in emulator_script
    assert 'previous_tag="android-v$previous_version_name"' in emulator_script
    assert 'grep -F "versionCode=$release_version_code"' in emulator_script
    assert 'IN_PLACE_UPDATE=android-v${previous_version_name}_TO_android-v${release_version_name}_PASS' in emulator_script
    assert 'adb install -r --no-streaming dist/app-debug.apk' in emulator_script
    assert 'adb shell dumpsys activity exit-info com.mamoussa.aicouncil' in emulator_script
    assert 'native_app_host="$(sed -n' in emulator_script
    assert 'adb shell dumpsys connectivity' in emulator_script
    assert "grep -q 'INTERNET'" in emulator_script
    assert "grep -q 'VALIDATED'" in emulator_script
    assert 'adb shell ping -c 1 -W 3 "$native_app_host"' in emulator_script
    assert 'ANDROID_NETWORK_VALIDATED=PASS' in emulator_script
    assert 'STREAMLIT_HOST_DNS_RESOLUTION=PASS' in emulator_script
    assert (
        'grep -A 8 -F "enabledComponents:" artifacts/android-emulator/installed-package-state.txt '
        '| grep -F "androidx.work.impl.background.systemjob.SystemJobService"'
    ) in emulator_script
    assert 'adb shell dumpsys jobscheduler > artifacts/android-emulator/background-work-schedule.txt 2>&1' in emulator_script
    assert "if adb shell dumpsys jobscheduler" in emulator_script
    assert "ANDROID_BACKGROUND_SCHEDULER_DIAGNOSTIC=CAPTURED" in emulator_script
    assert "ANDROID_BACKGROUND_SCHEDULER_DIAGNOSTIC=UNAVAILABLE exit_code=" in emulator_script
    assert 'grep -F "androidx.work.impl.background.systemjob.SystemJobService" artifacts/android-emulator/background-work-schedule.txt' not in emulator_script
    assert "WORKMANAGER_SYSTEM_JOB_SERVICE=REGISTERED" in emulator_script
    # The required fatal-exception check runs before the optional scheduler dump.
    assert emulator_script.index(
        'adb logcat -d -t 8000 > artifacts/android-emulator/logcat.txt'
    ) < emulator_script.index("if adb shell dumpsys jobscheduler")
    assert "ANDROID_RUNTIME_FATAL_EXCEPTION=FAIL" in emulator_script
    assert emulator_script.index('ANDROID_NETWORK_VALIDATED=PASS') < emulator_script.index('adb shell am start -n com.mamoussa.aicouncil/.MainActivity')
    syntax_check = subprocess.run(
        ["bash", "-n"],
        input=emulator_script,
        text=True,
        capture_output=True,
        check=False,
    )
    assert syntax_check.returncode == 0, syntax_check.stderr

    # Anchor the background interval to the Android lifecycle event, not the
    # asynchronous HOME key dispatch. This prevents a 14.951s false failure
    # against MainActivity's intentional 15s foreground-refresh threshold.
    background_return = emulator_script.split(
        "# Reproduce a live handset return from background.", 1
    )[1].split("refresh_started=0", 1)[0]
    home_index = background_return.index("adb shell input keyevent KEYCODE_HOME")
    pause_poll_index = background_return.index("MAIN_ACTIVITY_ON_PAUSE")
    confirmed_index = background_return.index("ANDROID_BACKGROUND_PAUSE_CONFIRMED=PASS")
    wait_index = background_return.index("sleep 20")
    resume_index = background_return.index("adb shell am start --activity-single-top -n com.mamoussa.aicouncil/.MainActivity")
    assert "adb shell am start -n com.mamoussa.aicouncil/.MainActivity" not in background_return
    assert home_index < pause_poll_index < confirmed_index < wait_index < resume_index
    assert "for attempt in $(seq 1 30)" in background_return
    assert "sleep 17" not in background_return


def test_android_version_file_is_the_single_release_version_source():
    properties = {}
    for line in (ROOT / "android/version.properties").read_text(encoding="utf-8").splitlines():
        if line.strip() and not line.lstrip().startswith("#") and "=" in line:
            key, value = line.split("=", 1)
            properties[key.strip()] = value.strip()

    assert set(properties) == {"appVersionCode", "appVersionName"}
    assert int(properties["appVersionCode"]) > 0
    assert len(properties["appVersionName"].split(".")) == 3
    assert all(part.isdigit() for part in properties["appVersionName"].split("."))
    assert properties["appVersionCode"] == properties["appVersionName"].split(".")[-1]
    assert properties["appVersionName"].startswith("1.0.")

    workflow = (ROOT / ".github/workflows/android-apk.yml").read_text(encoding="utf-8")
    main_source = (ROOT / "main.py").read_text(encoding="utf-8")
    assert "android/version.properties" in workflow
    assert "android-version-name" not in workflow
    assert 'tag="android-v${app_version_name}"' in workflow
    assert "android_app_version = _load_android_app_version()" in main_source
    assert "ANDROID_APP_VERSION" not in main_source


def test_in_app_updater_verifies_package_checksum_version_and_installed_signer():
    source = (
        ROOT
        / "android/app/src/main/java/com/mamoussa/aicouncil/AndroidUpdateManager.java"
    ).read_text(encoding="utf-8")

    required_fragments = (
        "AndroidUpdateRelay.RELEASES_API",
        "AndroidUpdateRelay.validateAssetUrl",
        "AndroidUpdateRelay.openHttpsStream",
        'MessageDigest.getInstance("SHA-256")',
        "AndroidUpdateSignatureVerifier.getArchivePackageInfo(",
        "AndroidUpdateSignatureVerifier.getInstalledPackageInfo(",
        "AndroidUpdateSignatureVerifier.signatures(installed)",
        "AndroidUpdateSignatureVerifier.signatures(candidate)",
        "AndroidUpdateSignatureVerifier.hasMatchingSingleSigner(installed, candidate)",
        "versionCode(candidate) != expectedVersionCode",
        "PackageInstaller.SessionParams.USER_ACTION_REQUIRED",
        "Settings.ACTION_MANAGE_UNKNOWN_APP_SOURCES",
        "session.commit(statusPendingIntent.getIntentSender())",
        "CHECK_INTERVAL_MS",
        "UPDATE_CHECK_STARTED force=",
        "UPDATE_RELEASE_METADATA_RECEIVED count=",
        "UPDATE_RELEASE_AVAILABLE versionCode=",
        "UPDATE_CHECK_FAILED type=",
        "UPDATE_PREPARE_FAILED type=",
        "downloadAndPrepareUpdate();",
        "resumePendingUpdate(pending)",
        "PackageInstaller.SessionParams.USER_ACTION_REQUIRED",
        "Settings.ACTION_MANAGE_UNKNOWN_APP_SOURCES",
    )
    for fragment in required_fragments:
        assert fragment in source

    download_flow = source.split("private void downloadAndPrepareUpdate()", 1)[1].split(
        "private void resumePendingUpdate(", 1
    )[0]
    resume_flow = source.split("private void resumePendingUpdate(", 1)[1].split(
        "private void showPreparedUpdate()", 1
    )[0]
    click_flow = source.split("private void onUpdateClicked()", 1)[1].split(
        "private void downloadAndPrepareUpdate()", 1
    )[0]
    assert ".putBoolean(PREF_PENDING_REQUIRES_TAP, true)" in download_flow
    assert "installPendingUpdate(" not in download_flow
    assert "installPendingUpdate(" not in resume_flow
    assert "installPendingUpdate(pending)" in click_flow

    worker_source = (
        ROOT / "android/app/src/main/java/com/mamoussa/aicouncil/UpdateCheckWorker.java"
    ).read_text(encoding="utf-8")
    assert ".putBoolean(AndroidUpdateManager.PREF_PENDING_REQUIRES_TAP, true)" in worker_source
    assert "AndroidUpdateSignatureVerifier.getArchivePackageInfo(" in worker_source
    assert "AndroidUpdateSignatureVerifier.getInstalledPackageInfo(" in worker_source
    assert "AndroidUpdateSignatureVerifier.hasMatchingSingleSigner(installed, candidate)" in worker_source
    assert "getPackageArchiveInfo(" not in worker_source
    signature_verifier = (
        ROOT / "android/app/src/main/java/com/mamoussa/aicouncil/AndroidUpdateSignatureVerifier.java"
    ).read_text(encoding="utf-8")
    assert "PackageManager.GET_SIGNING_CERTIFICATES | PackageManager.GET_SIGNATURES" in signature_verifier
    assert "currentSigners != null && currentSigners.length > 0" in signature_verifier
    assert "info.signatures == null ? new Signature[0] : info.signatures" in signature_verifier
    assert "hasMatchingSingleSigner" in signature_verifier
    assert "addJavascriptInterface(" not in source
    assert "http://" not in source

    activity = (
        ROOT
        / "android/app/src/main/java/com/mamoussa/aicouncil/MainActivity.java"
    ).read_text(encoding="utf-8")
    assert "protected void onResume()" in activity
    assert "updateManager.onResume()" in activity
    assert "updateManager.onPause()" in activity
    assert "WebView.setWebContentsDebuggingEnabled(false);" in activity
    assert '"https://free-chat-app-mgbqhrgxmuryjfk2dwxgkv.streamlit.app.streamlit.app"' in activity
    assert '"free-chat-app-mgbqhrgxmuryjfk2dwxgkv.streamlit.app.streamlit.app"' in activity
    assert '"https://ai-council-streamlit-compat.electroplating-engineer.workers.dev"' in activity
    assert '"ai-council-streamlit-compat.electroplating-engineer.workers.dev"' in activity
    assert "Build.VERSION.SDK_INT <= Build.VERSION_CODES.M" in activity
    assert "private String getAppUrl()" in activity
    assert "private String getAppHost()" in activity
    ssl_handler = activity.split("public void onReceivedSslError(", 1)[1].split("        });", 1)[0]
    assert "handler.cancel();" in ssl_handler
    assert "if (!mainFrameSslError)" in ssl_handler
    assert "showLoadError(getString(R.string.ssl_error_message));" in ssl_handler

    assert "UpdateCheckWorker.schedule(this)" in activity
    assert "POST_NOTIFICATIONS" in activity
    assert "notification_permission_asked" in activity
    assert "STREAMLIT_DOM_ACCEPTANCE=" in activity
    assert "stAppViewContainer" in activity
    assert "stMain" in activity
    assert "stMainBlockContainer" in activity
    assert "innerText.trim().length>0" in activity
    assert "appTitle=" in activity
    assert "pageText.indexOf('Unexpected Application Error')" in activity
    assert "pageText.indexOf('404 Not Found')" in activity
    assert "streamlitRoot=" in activity and "streamlitMain=" in activity and "mainContent=" in activity
    strings = (ROOT / "android/app/src/main/res/values/strings.xml").read_text(encoding="utf-8")
    assert "update_waiting_install_confirmation" in strings
    assert "update_install_aborted" in strings


def test_package_installer_update_permission_and_status_receiver_are_declared():
    manifest = (ROOT / "android/app/src/main/AndroidManifest.xml").read_text(encoding="utf-8")
    checker = (ROOT / "android/tools/check_android_source.py").read_text(encoding="utf-8")
    receiver = (
        ROOT
        / "android/app/src/main/java/com/mamoussa/aicouncil/UpdateInstallReceiver.java"
    ).read_text(encoding="utf-8")

    assert "android.permission.REQUEST_INSTALL_PACKAGES" in manifest
    assert 'android:name=".UpdateInstallReceiver"' in manifest
    assert 'android:exported="false"' in manifest
    assert "PackageInstaller.STATUS_PENDING_USER_ACTION" in receiver
    assert "PACKAGE_INSTALL_CALLBACK" in receiver
    assert "PACKAGE_INSTALL_PENDING_USER_ACTION" in receiver
    assert "PACKAGE_INSTALL_CONFIRMATION_INTENT_MISSING" in receiver
    assert "PACKAGE_INSTALL_SUCCESS" in receiver
    assert "PACKAGE_INSTALL_FAILURE" in receiver
    assert "EXTRA_STATUS_MESSAGE" in receiver
    assert "sanitizeStatusDetail" in receiver
    assert "statusDetail=" in receiver
    assert "last_install_status_detail" in receiver
    assert "confirmation_activity_launched" in receiver
    assert "PACKAGE_INSTALL_CONFIRMATION_LAUNCH_FAILED" in receiver
    assert "INSTALL_FAILED_ABORTED" in receiver
    assert "version_match = re.fullmatch(r\"1\\.0\\.(\\d+)\"" in checker
    assert "version_code == version_match.group(1)" in checker
    assert '"20"' not in checker and '"1.0.20"' not in checker
    assert "ANDROID_SIGNED_IN_PLACE_UPDATE_POLICY=PASS" in checker


def test_package_installer_commit_cannot_be_abandoned_after_submission():
    manager = (
        ROOT
        / "android/app/src/main/java/com/mamoussa/aicouncil/AndroidUpdateManager.java"
    ).read_text(encoding="utf-8")
    start = manager.index("private void startPackageInstall(")
    end = manager.index("private String readHttpsText(", start)
    install = manager[start:end]

    input_close = install.index("try (InputStream input = new FileInputStream(apkFile))")
    callback_setup = install.index("Intent callbackIntent", input_close)
    commit = install.index("session.commit(statusPendingIntent.getIntentSender())")
    attempted = install.index("commitAttempted = true;", callback_setup)
    submitted = install.index("commitSubmitted = true;", attempted)
    abandon_guard = install.index("if (!commitAttempted)", submitted)
    abandon = install.index("installer.abandonSession(sessionId);", abandon_guard)
    finally_close = install.index("session.close();", abandon)

    assert input_close < callback_setup < commit
    assert attempted < commit < submitted < abandon_guard < abandon < finally_close
    assert "UPDATE_PACKAGE_INSTALL_COMMIT_ATTEMPTED" in install
    assert "UPDATE_PACKAGE_INSTALL_COMMIT_RESULT_UNCERTAIN" in install
    staged = install[input_close:callback_setup]
    assert "session.fsync(output)" in staged
    assert "try (OutputStream output = session.openWrite(" in staged
    assert "UPDATE_PACKAGE_INSTALL_COMMIT_SUBMITTED" in install
    assert "UPDATE_PACKAGE_INSTALL_POST_COMMIT_ERROR" in install


def test_background_update_worker_is_periodic_verified_and_resumable():
    root = Path(__file__).resolve().parents[1]
    worker = (root / "android/app/src/main/java/com/mamoussa/aicouncil/UpdateCheckWorker.java").read_text(encoding="utf-8")
    manager = (root / "android/app/src/main/java/com/mamoussa/aicouncil/AndroidUpdateManager.java").read_text(encoding="utf-8")
    receiver = (root / "android/app/src/main/java/com/mamoussa/aicouncil/UpdateInstallReceiver.java").read_text(encoding="utf-8")
    gradle = (root / "android/app/build.gradle.kts").read_text(encoding="utf-8")
    gradle_properties = (root / "android/gradle.properties").read_text(encoding="utf-8")
    manifest = (root / "android/app/src/main/AndroidManifest.xml").read_text(encoding="utf-8")

    assert 'implementation("androidx.work:work-runtime:2.10.1")' in gradle
    assert "android.useAndroidX=true" in gradle_properties
    assert "buildConfig = true" in gradle
    assert "PeriodicWorkRequest" in worker and "12, TimeUnit.HOURS" in worker
    assert ".setInitialDelay(1, TimeUnit.HOURS)" in worker
    assert "NetworkType.CONNECTED" in worker
    # Existing periodic work survives package replacement in WorkManager's DB, while
    # Android drops the old JobScheduler entry. UPDATE re-registers the persisted WorkSpec;
    # KEEP would be a no-op for the still-ENQUEUED unique work.
    assert "ExistingPeriodicWorkPolicy.UPDATE" in worker
    assert "ExistingPeriodicWorkPolicy.KEEP" not in worker
    assert "BACKGROUND_UPDATE_WORK_ENQUEUE_REQUESTED policy=UPDATE" in worker
    assert "BACKGROUND_UPDATE_WORK_ENQUEUE=SUCCESS policy=UPDATE" in worker
    assert "BACKGROUND_UPDATE_WORK_ENQUEUE=FAILED type=" in worker
    assert "BACKGROUND_UPDATE_WORK_STATE count=" in worker
    assert "downloadAndVerifyApk" in worker
    assert 'MessageDigest.getInstance("SHA-256")' in worker
    assert "AndroidUpdateSignatureVerifier.getArchivePackageInfo(" in worker
    assert "AndroidUpdateSignatureVerifier.getInstalledPackageInfo(" in worker
    assert "AndroidUpdateSignatureVerifier.hasMatchingSingleSigner(installed, candidate)" in worker
    assert "getPackageArchiveInfo(" not in worker
    assert "getApkContentsSigners()" not in worker
    assert "PREF_PENDING_APK" in worker and "NotificationManager" in worker
    assert "POST_NOTIFICATIONS" in worker
    assert "restorePendingUpdate()" in manager and "PREF_PENDING_REQUIRES_TAP" in manager
    assert "STATUS_SUCCESS" in receiver and "PREF_PENDING_APK" in receiver
    assert "status == PackageInstaller.STATUS_FAILURE_ABORTED" in receiver
    assert "android.permission.POST_NOTIFICATIONS" in manifest


def test_api29_update_acceptance_waits_for_packageinstaller_success_and_old_pid_exit():
    script = (
        ROOT / ".github/scripts/verify_android_auto_update.py"
    ).read_text(encoding="utf-8")
    helper_start = script.index("def wait_for_package_install_success_and_process_exit(")
    helper_end = script.index("def installed_version_code(", helper_start)
    helper = script[helper_start:helper_end]

    assert '"PACKAGE_INSTALL_SUCCESS" in line' in helper
    assert '"PACKAGE_INSTALL_FAILURE" in line' in helper
    assert 'report.get("pre_update_main_activity_process_id", "")' in helper
    assert "old_process_still_running = previous_pid in current_pids" in helper
    assert "not old_process_still_running" in helper
    assert "package_replacement_remaining_process_ids" in helper
    # A callback receiver or package event may start a new process; the verifier
    # must not require pidof(PACKAGE) to be entirely empty after a successful update.
    assert 'and not last_pid_output' not in helper
    assert "and not last_pid" not in helper

    main = script.index('report["pre_update_main_activity_launch"]')
    wait_call = script.index(
        "wait_for_package_install_success_and_process_exit(current_code, report)",
        main,
    )
    relaunch_call = script.index("launch_and_verify_main_activity(report, api_level)", wait_call)
    assert wait_call < relaunch_call
    assert 'report.get("package_installer_success_callback_seen") is True' in script
    assert "BACKGROUND_UPDATE_WORK_ENQUEUE=SUCCESS policy=UPDATE" in script
    assert "work_enqueue_success" in script


def test_foreground_and_background_updaters_share_the_pinned_worker_transport():
    root = Path(__file__).resolve().parents[1]
    manager = (root / "android/app/src/main/java/com/mamoussa/aicouncil/AndroidUpdateManager.java").read_text(encoding="utf-8")
    worker = (root / "android/app/src/main/java/com/mamoussa/aicouncil/UpdateCheckWorker.java").read_text(encoding="utf-8")
    relay = (root / "android/app/src/main/java/com/mamoussa/aicouncil/AndroidUpdateRelay.java").read_text(encoding="utf-8")

    for name, updater in (("foreground", manager), ("background", worker)):
        assert "AndroidUpdateRelay.RELEASES_API" in updater, f"{name} metadata path drifted from Worker relay"
        assert "AndroidUpdateRelay.validateAssetUrl" in updater, f"{name} asset validator drifted from Worker relay"
        assert "AndroidUpdateRelay.openHttpsStream" in updater, f"{name} HTTPS transport drifted from Worker relay"
        assert "api.github.com/repos/Mamoussa1966/free-chat-app/releases?per_page=30" not in updater
        assert "github.com" not in updater
        assert "setInstanceFollowRedirects(true)" not in updater

    assert 'ai-council-streamlit-compat.electroplating-engineer.workers.dev' in relay
    assert '"/__updates/releases"' in relay
    assert '"/__updates/assets/' in relay
    assert "setInstanceFollowRedirects(false)" in relay
    assert "setInstanceFollowRedirects(true)" not in relay
    assert "https://api.github.com/repos/Mamoussa1966/free-chat-app/releases?per_page=30" not in relay
    assert 'url.getPort() != -1' in relay
    assert 'url.getUserInfo() != null' in relay
    assert 'url.getQuery() != null' in relay
    assert 'url.getRef() != null' in relay
    assert '!HOST.equalsIgnoreCase(url.getHost())' in relay
    assert '!expectedPath.equals(url.getPath())' in relay
    assert 'expectedTag.matches("^android-v1\\\\.0\\\\.\\\\d+$")' in relay


def test_live_android_auto_update_acceptance_runs_api23_only_after_release_success():
    workflow = (
        ROOT / ".github/workflows/android-auto-update-acceptance.yml"
    ).read_text(encoding="utf-8")
    script = (
        ROOT / ".github/scripts/verify_android_auto_update.py"
    ).read_text(encoding="utf-8")

    assert 'workflows:\n      - "AI Council Android APK"' in workflow
    assert "github.event.workflow_run.conclusion == 'success'" in workflow
    assert "\n  workflow_run:\n" in workflow
    assert "workflow_dispatch:" in workflow
    assert "\n  push:\n" not in workflow
    assert "\n  pull_request:\n" not in workflow
    assert "Do not race the APK build with a push-triggered test" in workflow
    assert "branches:" in workflow and "- gitops-v0.4-final" in workflow
    assert "script: python3 .github/scripts/verify_android_auto_update.py" in workflow
    assert "Install API 23 native-button screenshot detector" in workflow
    assert "python3 -m pip install --disable-pip-version-check pillow" in workflow
    assert "github.event_name == 'workflow_run' && github.event.workflow_run.head_sha || github.sha" in workflow
    assert "disable-linux-hw-accel: ${{ !matrix.hardware-acceleration }}" in workflow
    active_matrix = workflow.split("      matrix:", 1)[1].split("    steps:", 1)[0]
    assert active_matrix.count("          - api-level: 23") == 1
    assert "api-level: 26" not in active_matrix and "api-level: 35" not in active_matrix
    assert "matrix.api-level == 23" not in workflow.split("jobs:", 1)[1].split("steps:", 1)[0]
    assert "ANDROID_I_WANT_MY_TCG: ${{ !matrix.hardware-acceleration && 'yes' || '' }}" in workflow
    assert "disable-linux-hw-accel: ${{ !matrix.hardware-acceleration }}" in workflow
    assert "Historical closed profiles retained as documentation only" in workflow
    active_matrix = workflow.split("      matrix:", 1)[1].split("    steps:", 1)[0]
    assert active_matrix.count("          - api-level: 23") == 1
    assert "api-level: 26" not in active_matrix and "api-level: 35" not in active_matrix
    assert "target: default" in active_matrix and "google_apis" not in active_matrix
    assert "exclude:" not in active_matrix
    assert workflow.count("target: google_apis") == 2
    assert "Enable KVM group permissions for the API 35 emulator" in workflow
    assert "matrix.api-level == 35" not in workflow
    assert "persist-credentials: false" in workflow
    assert "contents: read" in workflow
    assert "python3 .github/scripts/verify_android_auto_update.py" in workflow
    assert "UI_DUMP_TIMEOUT_SECONDS = 90" in script
    assert "UI_DUMP_MIN_INTERVAL_SECONDS = 8" in script
    assert "WAIT_SECONDS = 600" in script
    assert '.strip().casefold().endswith(": found")' in script
    assert "BLOCKED_PLATFORM_TLS_TRUST_ANCHOR" in script
    assert '"chromium:E", "X509Util:V"' in script
    assert "find_api23_ready_button" in script
    assert "foreground_installer_line" in script
    assert "api23_package_installer_opened_after_native_button_tap" in script
    assert "source therefore cannot emit UPDATE_STAGED" in script
    assert "do not identify" in script
    assert "staged_deadline" not in script
    assert "tls_first_seen" not in script
    assert "minimum_uptime_seconds=240" in script
    assert 're.match(r"([0-9]+(?:\\.[0-9]+)?)"' in script
    assert "prepare_api35_emulator()" in script
    assert "find_api23_installer_install_button" in script
    assert 'adb("shell", "input", "tap", str(install_x), str(install_y))' in script
    assert "WM-SystemJobScheduler" in script
    assert "Scheduling work ID" in script
    assert 'adb("shell", "input", "tap", "800", "440", check=False)' in script
    assert "launch_and_verify_main_activity(report, api_level)" in script
    assert "topResumedActivity" in script and "mResumedActivity" in script
    assert 'adb("shell", "pidof", PACKAGE' in script

    # The post-PackageInstaller relaunch must verify the actual AI Council MainActivity
    # and process, not merely a stale package TaskRecord plus the Home launcher's resume.
    assert script.count("launch_and_verify_main_activity(report, api_level)") == 2
    updated_relaunch = script.split('report["pre_update_main_activity_launch"]', 1)[1].split(
        'if api_level == 23:', 1
    )[0]
    assert "post_update_resumed = report.get(\"main_activity_resumed_line\", \"\")" in updated_relaunch
    assert "post_update_pid = report.get(\"main_activity_process_id\", \"\")" in updated_relaunch
    assert '"mainactivity" in post_update_resumed.casefold()' in updated_relaunch
    assert "bool(post_update_pid)" in updated_relaunch
    assert 'if PACKAGE in activity_state and (' not in updated_relaunch
    assert 'report["updated_app_relaunch"] = (' in updated_relaunch
    assert "main_activity_launch_diagnostics" in script
    assert "BLOCKED_EMULATOR_SYSTEM_SERVER_UNSTABLE" in script
    assert "BLOCKED_EMULATOR_WEBVIEW_PROVIDER_MISSING" in script
    assert '"webviewupdate", "getCurrentWebViewPackage"' in script
    assert workflow.count("target: default") == 1
    assert workflow.count("target: google_apis") == 2
    assert "BLOCKED_PLATFORM_TLS_TRUST_ANCHOR" in script
    assert "system ui isn't responding" in script.casefold()
    assert 'label.strip().casefold() == "wait"' in script

    for fragment in (
        "android-v{previous_name}",
        "app-debug.apk.sha256",
        "hashlib.sha256",
        "installed_version_code",
        "REQUEST_INSTALL_PACKAGES",
        "first_use_install_button_tapped",
        "first_use_install_button_tap_count",
        "legacy_source_update = previous_code < 17",
        "legacy_source_auto_opened_package_installer",
        "previous_code < 17",
        "allow from this source",
        "PackageInstaller",
        "uiautomator",
        "in_app_install_button = lambda label",
        '"تثبيت التحديث"',
        "in_app_update_install_button_tapped_by_test_device",
        "package_installer_confirmation_approved_by_test_device",
        "automatic_discovery_download_checksum_validation_and_user_confirmed_install",
    ):
        assert fragment in script

    # The smoke must use the app's updater and the Android system confirmation,
    # never a direct adb upgrade that would bypass the behaviour being tested.
    assert 'adb("install", "--no-streaming"' in script
    assert "install_timeout = 300 if api_level in {26, 29} else 120" in script
    assert 'adb("install", "-r"' not in script
    assert 'adb("shell", "input", "tap"' in script


def test_v1_0_19_is_a_manual_bootstrap_not_an_automatic_update_pass():
    script = (ROOT / ".github/scripts/verify_android_auto_update.py").read_text(encoding="utf-8")
    assert 'if current_code == 19 and current_name == "1.0.19":' in script
    assert '"SKIPPED_BOOTSTRAP_RELEASE"' in script
    assert '"NOT_YET_PROVEN"' in script
    assert '"1.0.19 -> 1.0.20"' in script


def test_android_settings_switch_label_can_be_tapped_when_text_node_is_not_clickable():
    script_path = ROOT / ".github/scripts/verify_android_auto_update.py"
    spec = importlib.util.spec_from_file_location("verify_android_auto_update", script_path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    root = ET.fromstring(
        '<hierarchy><node class="android.widget.LinearLayout" clickable="true" '
        'enabled="true" bounds="[0,400][1080,700]">'
        '<node class="android.widget.TextView" text="Allow from this source" '
        'clickable="false" enabled="true" bounds="[180,500][620,580]" />'
        '</node></hierarchy>'
    )
    node = module.clickable_node(
        root, lambda label: "allow from this source" in label
    )
    assert node is not None
    assert node.attrib["text"] == "Allow from this source"
    assert node.attrib["clickable"] == "false"


def test_api23_update_uses_visible_native_button_and_proves_package_installer_handoff():
    source = (ROOT / "android/app/src/main/java/com/mamoussa/aicouncil/AndroidUpdateManager.java").read_text(encoding="utf-8")
    script = (ROOT / ".github/scripts/verify_android_auto_update.py").read_text(encoding="utf-8")
    workflow = (ROOT / ".github/workflows/android-auto-update-acceptance.yml").read_text(encoding="utf-8")
    assert 'private static final String TAG = "AICouncilUpdater";' in source
    assert "updateButton.setWidth(dp(136));" in source
    assert "updateButton.setHeight(dp(48));" in source
    assert 'Log.i(TAG, "UPDATE_STAGED versionCode=" + availableVersionCode);' in source
    assert 'Log.i(TAG, "UPDATE_INSTALL_BUTTON_TAPPED versionCode=" + availableVersionCode);' in source
    assert "def find_api23_ready_button(path: Path)" in script
    assert "from PIL import Image" in script
    assert "abs(red - 214) <= 3" in script
    assert "abs(green - 215) <= 3" in script
    assert "abs(blue - 215) <= 3" in script
    assert "def tap_api23_in_app_update_button(" in script
    assert "foreground_installer_line(installer_markers)" in script
    assert "recent_package_installer_displayed_event" in script
    assert '"displayed " in folded' in script
    assert '"start u0"' not in script
    assert "inspect_api23_installer_confirmation_screen" in script
    assert "installer_window_dark_sample_pixels" in script
    assert "api23_package_installer_confirmation_screen_visible" in script
    assert "api23_package_installer_confirmation_input_sent_by_test_device" in script
    assert "confirmation_action_sent" in script
    assert "no second tap or system confirmation " in script
    assert "installer_display_event and installer and tap_count == 1" in script
    assert "installer_display_event and installer and tap_count == 1" in script
    assert "api23_package_installer_opened_after_native_button_tap" in script
    assert 'adb("shell", "input", "tap", str(tap_x), str(tap_y))' in script
    assert "if app_is_foreground and tap_count == 0:" in script
    assert "handoff_deadline = time.monotonic() + 90" in script
    assert "next_tap_at" not in script
    assert "api23-current-screen.png" in script
    assert "ready_screenshot_path.write_bytes(screen_path.read_bytes())" in script
    assert "tap_api23_in_app_update_button(current_code, report, installer_markers)" in script
    assert 'api23-in-app-update-ready.png' in script
    assert "staged_marker =" not in script and "tap_marker =" not in script
    assert "source therefore cannot emit UPDATE_STAGED" in script
    assert "Install API 23 native-button screenshot detector" in workflow
    assert "python3 -m pip install --disable-pip-version-check pillow" in workflow
    matrix = workflow.split("      matrix:", 1)[1].split("    steps:", 1)[0]
    assert matrix.count("api-level: 23") == 1
    assert "api-level: 26" not in matrix and "api-level: 35" not in matrix


def test_resumed_activity_line_prefers_the_last_current_activity_record():
    script = (ROOT / ".github/scripts/verify_android_auto_update.py").read_text(encoding="utf-8")
    assert "matches = [" in script
    assert 'return matches[-1] if matches else ""' in script


def test_api23_button_tap_cannot_be_reused_as_package_installer_confirmation():
    script = (ROOT / ".github/scripts/verify_android_auto_update.py").read_text(encoding="utf-8")
    tap_helper = script.split("def tap_api23_in_app_update_button(", 1)[1].split("\n\ndef ", 1)[0]
    assert "tap_count == 0" in tap_helper
    assert "time.sleep(0.5)" in tap_helper
    assert "no second tap or system confirmation " in tap_helper
    assert "api23_package_installer_display_event" in tap_helper
    assert "confirmation_tapped = True" in script
    assert "package_installer_confirmation_approved_by_test_device" in script


def test_api23_confirmation_taps_rendered_install_action_not_dpad_cancel():
    script = (ROOT / ".github/scripts/verify_android_auto_update.py").read_text(encoding="utf-8")
    assert "def find_api23_installer_install_button(path: Path)" in script
    assert "button_x0 = round(width * 0.58)" in script
    assert "button_y0 = round(height * 0.84)" in script
    assert "green >= red * 1.45" in script
    assert "green >= blue * 1.02" in script
    assert "right-hand INSTALL action" in script
    assert 'adb("shell", "input", "tap", str(install_x), str(install_y))' in script
    assert "api23_package_installer_install_button_observation" in script
    assert "api23_package_installer_install_tap_px" in script
    assert 'adb("shell", "input", "keyevent", "22")' not in script
    assert 'adb("shell", "input", "keyevent", "66")' not in script


def test_api23_acceptance_avoids_unavailable_uiautomator_and_uses_system_installer_evidence():
    script = (ROOT / ".github/scripts/verify_android_auto_update.py").read_text(encoding="utf-8")
    assert 'if api_level == 23:' in script
    assert "api23_package_installer_opened_after_native_button_tap" in script
    assert "foreground_installer_line(installer_markers)" in script
    assert 'ARTIFACTS / "api23-package-installer-confirmation.png"' in script
    assert "UIAutomator is unavailable in this system image" in script


def test_api35_uses_kvm_and_waits_for_stable_services_without_tcg_restart():
    script = (ROOT / ".github/scripts/verify_android_auto_update.py").read_text(encoding="utf-8")
    workflow = (ROOT / ".github/workflows/android-auto-update-acceptance.yml").read_text(encoding="utf-8")
    assert "def prepare_api35_emulator()" in script
    assert "wait_for_android_services(timeout_seconds=360, stable_seconds=60)" in script
    assert "prepare_api35_tcg_emulator" not in script
    assert "ro.hw_timeout_multiplier" not in script
    assert "api-level: 35" in workflow
    api35 = workflow.split("api-level: 35", 1)[1].split("steps:", 1)[0]
    assert "hardware-acceleration: true" in api35
    assert "Enable KVM group permissions for the API 35 emulator" in workflow


def test_periodic_work_acceptance_uses_live_jobscheduler_registration_not_only_logs():
    script = (ROOT / ".github/scripts/verify_android_auto_update.py").read_text(encoding="utf-8")
    assert "def workmanager_jobscheduler_registration_lines(output: str)" in script
    assert "androidx.work.impl.background.systemjob.SystemJobService" in script
    assert 're.search(r",jId=\\d+", line)' in script
    assert 're.match(r"JOB\\s+#\\S+:\\s+\\d+\\s+", stripped)' in script
    assert "workmanager_jobscheduler_registration_lines(" in script
    assert '"jobscheduler_system_job_service_registered": bool(workmanager_job_lines)' in script
    assert '"scheduler_log_lines_are_optional_diagnostics": True' in script
    assert "if not workmanager_job_lines:" in script
    assert "Scheduling work ID" in script  # retained as supplementary diagnostics only
    assert "Created SystemJobScheduler and enabled SystemJobService" in script
    assert "workmanager_deadline = time.monotonic() + 90" in script


def test_workmanager_jobscheduler_parser_accepts_api29_and_componentinfo_formats():
    script_path = ROOT / ".github/scripts/verify_android_auto_update.py"
    spec = importlib.util.spec_from_file_location("verify_android_auto_update", script_path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    service = (
        f"{module.PACKAGE}/androidx.work.impl.background.systemjob.SystemJobService"
    )
    api29_line = f"JOB #u0a55/4: 987654 {service}"
    component_info_line = f"ComponentInfo{{{service}}},jId=44"
    unrelated_line = (
        "JOB #u0a55/5: 987655 com.example.other/"
        "androidx.work.impl.background.systemjob.SystemJobService"
    )

    assert module.workmanager_jobscheduler_registration_lines(
        "\n".join([api29_line, component_info_line, unrelated_line])
    ) == [api29_line, component_info_line]


def test_api23_webview_tls_messages_are_diagnostic_only_for_native_updater():
    script = (ROOT / ".github/scripts/verify_android_auto_update.py").read_text(encoding="utf-8")
    api23_branch = script.split("            if api_level == 23:", 1)[1].split("            else:\\n                raw, root = dump_ui()", 1)[0]
    assert "Trust anchor for certification path not found" in api23_branch
    assert "unattributed_webview_tls_warning_observed" in api23_branch
    assert "raise AcceptanceBlocked" not in api23_branch
    assert "no webview x509util message is treated as an updater transport failure" in script.casefold()
    assert "last_webview_tls_scan_at >= 10" in script


def test_android_service_wait_rejects_the_literal_not_found_state():
    script = (ROOT / ".github/scripts/verify_android_auto_update.py").read_text(encoding="utf-8")
    assert 'activity_service.strip().casefold().endswith(": found")' in script
    assert 'package_service.strip().casefold().endswith(": found")' in script


def test_api35_main_activity_launch_requires_actual_resumed_component_and_process():
    script = (ROOT / ".github/scripts/verify_android_auto_update.py").read_text(encoding="utf-8")
    assert "def resumed_activity_line(activity_state: str)" in script
    assert "def launch_and_verify_main_activity(report: dict[str, object], api_level: int)" in script
    assert 'PACKAGE in last_resumed and "MainActivity" in last_resumed and last_pid' in script
    assert "main_activity_launch_diagnostics" in script
    assert "main-activity-launch-failure.png" in script
    assert "BLOCKED_APP_ACTIVITY_NOT_RESUMED" in script


def test_api35_notification_prompt_is_pregranted_only_on_disposable_acceptance_emulator():
    script = (ROOT / ".github/scripts/verify_android_auto_update.py").read_text(encoding="utf-8")
    assert "notification_permission_pregranted_for_test_before_first_launch" in script
    assert "This test is about package-install consent, not notification consent." in script



def test_api23_webview_module_capability_is_checked_and_unsupported_engines_get_a_clear_fallback():
    activity = (
        ROOT
        / "android/app/src/main/java/com/mamoussa/aicouncil/MainActivity.java"
    ).read_text(encoding="utf-8")
    strings = (ROOT / "android/app/src/main/res/values/strings.xml").read_text(encoding="utf-8")
    updater_script = (ROOT / ".github/scripts/verify_android_auto_update.py").read_text(encoding="utf-8")
    source_checker = (ROOT / "android/tools/check_android_source.py").read_text(encoding="utf-8")

    on_page_started = activity.split("public void onPageStarted", 1)[1].split("@Override", 1)[0]
    assert "webViewModuleSupportCheckStarted = false" in on_page_started
    assert "webViewModuleSupportBlocked = false" in on_page_started
    assert "if (!checkedUrl.equals(currentMainFrameUrl))" in activity
    assert "&& url.equals(currentMainFrameUrl)" in activity
    assert "MODULE_SUPPORT=UNSUPPORTED; COMPATIBILITY_PANEL=" in activity
    assert 'api23_webview_compatibility_warning' in updater_script
    assert 'WARNING_TEXT_VISIBLE=true; OPEN_BROWSER_VISIBLE=true' in updater_script
    assert 'api23-webview-compatibility-panel.png' in updater_script
    assert 'logCompatibilityPanelVisibility(checkedUrl)' in activity
    assert 'addOnGlobalLayoutListener(' in activity
    assert 'removeOnGlobalLayoutListener(this)' in activity
    assert 'getGlobalVisibleRect(panelBounds)' in activity
    assert 'getGlobalVisibleRect(warningBounds)' in activity
    assert 'getGlobalVisibleRect(browserBounds)' in activity
    assert 'WARNING_TEXT_VISIBLE=' in activity
    assert 'OPEN_BROWSER_VISIBLE=' in activity
    assert 'android.graphics.Rect' in activity
    assert 'visible-to-user' not in updater_script
    assert 'logCompatibilityPanelVisibility(checkedUrl)' in source_checker
    assert 'addOnGlobalLayoutListener(' in source_checker
    assert 'removeOnGlobalLayoutListener(this)' in source_checker
    assert 'MODULE_SUPPORT=UNSUPPORTED; COMPATIBILITY_PANEL=' in source_checker
    assert 'getGlobalVisibleRect(panelBounds)' in source_checker
    assert 'getGlobalVisibleRect(warningBounds)' in source_checker
    assert 'getGlobalVisibleRect(browserBounds)' in source_checker
    assert 'MODULE_SUPPORT=UNSUPPORTED; COMPATIBILITY_PANEL=VISIBLE' not in source_checker
    assert "webViewModuleSupportCheckStarted" in activity
    assert "webViewModuleSupportBlocked" in activity
    assert "view.evaluateJavascript(" in activity
    assert "'noModule' in document.createElement('script')" in activity
    assert "new Function('return ({})?.value ?? true;')()===true" in activity
    assert "MODERN_JS_FEATURES=SUPPORTED" in activity
    assert "MODERN_JS_FEATURES=UNSUPPORTED" in activity
    assert "STREAMLIT_DOM_ACCEPTANCE=SKIPPED reason=unsupported_webview" in activity
    assert "WebView.getCurrentWebViewPackage()" in activity
    assert "WEBVIEW_PROVIDER_VERSION=" in activity
    assert "web_load_error_webview_too_old" in activity
    assert "openBrowserButton.setVisibility(View.VISIBLE)" in activity
    assert "Intent.ACTION_VIEW, Uri.parse(getAppUrl())" in activity
    assert "webViewModuleSupportCheckStarted = false" in activity
    assert "حدّث Android System WebView أو Google Chrome" in strings
    assert "web_load_open_browser" in strings


def test_android_archive_signer_lookup_uses_modern_and_legacy_metadata():
    verifier = (
        ROOT / "android/app/src/main/java/com/mamoussa/aicouncil/AndroidUpdateSignatureVerifier.java"
    ).read_text(encoding="utf-8")
    manager = (
        ROOT / "android/app/src/main/java/com/mamoussa/aicouncil/AndroidUpdateManager.java"
    ).read_text(encoding="utf-8")
    worker = (
        ROOT / "android/app/src/main/java/com/mamoussa/aicouncil/UpdateCheckWorker.java"
    ).read_text(encoding="utf-8")
    assert "PackageManager.GET_SIGNING_CERTIFICATES | PackageManager.GET_SIGNATURES" in verifier
    assert "currentSigners != null && currentSigners.length > 0" in verifier
    assert "info.signatures == null ? new Signature[0] : info.signatures" in verifier
    assert "installedSigners.length == 1" in verifier
    assert "candidateSigners.length == 1" in verifier
    assert "installedSigners[0].equals(candidateSigners[0])" in verifier
    assert "AndroidUpdateSignatureVerifier.getArchivePackageInfo(" in manager
    assert "AndroidUpdateSignatureVerifier.getInstalledPackageInfo(" in manager
    assert "AndroidUpdateSignatureVerifier.hasMatchingSingleSigner(installed, candidate)" in manager
    assert "AndroidUpdateSignatureVerifier.getArchivePackageInfo(" in worker
    assert "AndroidUpdateSignatureVerifier.getInstalledPackageInfo(" in worker
    assert "AndroidUpdateSignatureVerifier.hasMatchingSingleSigner(installed, candidate)" in worker
    assert "UPDATE_SIGNER_METADATA" in manager
    assert "BACKGROUND_UPDATE_SIGNER_METADATA" in worker


def test_android_api29_instrumented_signer_compatibility_runs_only_api29():
    workflow = (
        ROOT / ".github" / "workflows" / "android-api29-in-app-update-diagnostic.yml"
    ).read_text(encoding="utf-8")
    emulator_script = (
        ROOT / ".github/scripts/run_android_api29_signer_test.sh"
    ).read_text(encoding="utf-8")
    gradle = (ROOT / "android/app/build.gradle.kts").read_text(encoding="utf-8")
    instrumented_test = (
        ROOT / "android/app/src/androidTest/java/com/mamoussa/aicouncil/"
        "AndroidUpdateSignerCompatibilityTest.java"
    ).read_text(encoding="utf-8")
    assert "androidx.test.runner.AndroidJUnitRunner" in gradle
    assert 'androidTestImplementation("androidx.test:runner:1.6.2")' in gradle
    assert 'androidTestImplementation("androidx.test.ext:junit:1.2.1")' in gradle
    assert "AndroidUpdateSignatureVerifier.archiveSigningFlags()" in instrumented_test
    assert "AndroidUpdateSignatureVerifier.installedPackageFlags()" in instrumented_test
    assert "AndroidUpdateSignatureVerifier.getArchivePackageInfo(" in instrumented_test
    assert "AndroidUpdateSignatureVerifier.getInstalledPackageInfo(" in instrumented_test
    assert "AndroidUpdateSignatureVerifier.hasMatchingSingleSigner(installed, archive)" in instrumented_test
    assert "legacyArchiveSignatureFallbackAndSingleSignerPolicyRemainStrict" in instrumented_test
    assert "AndroidUpdateSignatureVerifier.signatures(legacyArchive)" in instrumented_test
    assert "assertFalse(AndroidUpdateSignatureVerifier.hasMatchingSingleSigner(" in instrumented_test
    assert "legacyArchiveSignatureFallbackAndSingleSignerPolicyRemainStrict" in instrumented_test
    assert "api-level: 29" in workflow
    assert "bash .github/scripts/run_android_api29_signer_test.sh" in workflow
    assert "connectedDebugAndroidTest" in emulator_script
    assert "ANDROID_API29_DEVICE_READY=PASS" in emulator_script
    assert "api-level: 23" not in workflow
    assert "api-level: 26" not in workflow
    assert "api-level: 35" not in workflow

def test_android15_emulator_requires_a_drawn_streamlit_page_not_only_resumed_activity():
    script = (
        ROOT / "android/tools/verify_emulator.sh"
    ).read_text(encoding="utf-8")
    activity = (
        ROOT
        / "android/app/src/main/java/com/mamoussa/aicouncil/MainActivity.java"
    ).read_text(encoding="utf-8")
    assert "adb shell am start -n com.mamoussa.aicouncil/.MainActivity" in script
    assert "adb shell am start -W" not in script
    assert "MAIN_ACTIVITY_LAUNCH_REQUEST=DISPATCHED" in script
    assert "for attempt in $(seq 1 90)" in script
    assert "timeout 3s adb shell dumpsys activity activities" in script
    assert "topResumedActivity=ActivityRecord" in script
    assert "activity-start-debug.txt" in script
    assert "application-exit-info.txt" in script
    assert "in_main_activity && /reportedDrawn=true/" not in script
    assert "in_activity && /reportedDrawn=true/" in script
    assert "in_activity && /firstWindowDrawn=true/" in script
    assert "in_activity && /state=RESUMED/" in script
    assert "        /ActivityRecord/ {" in script
    assert "ui_drawn=0" in script
    assert "windows=" not in script
    assert "MODULE_SUPPORT=SUPPORTED; COMPATIBILITY_PANEL=HIDDEN" in script
    assert 'STREAMLIT_DOM_ACCEPTANCE="streamlitRoot=true;streamlitMain=true;mainContent=true;appTitle=true;notFound=false' in script
    assert 'ANDROID_APP_WINDOW_DRAWN=PASS' in script
    assert 'STREAMLIT_DOM_ACCEPTANCE=PASS' in script
    logcat_capture = script.index('adb logcat -d -t 8000 > artifacts/android-emulator/logcat.txt')
    fatal_check = script.index('FATAL EXCEPTION', logcat_capture)
    install_pass = script.index('echo "APK_INSTALL=PASS"', fatal_check)
    optional_window_dump = script.index('if adb shell uiautomator dump /sdcard/ai-council-window.xml', install_pass)
    optional_screenshot = script.index('adb exec-out screencap -p > artifacts/android-emulator/installed-app-first-view.png', optional_window_dump)
    assert logcat_capture < fatal_check < install_pass < optional_window_dump < optional_screenshot
    assert 'APP_SCREENSHOT=UNAVAILABLE_POST_ACCEPTANCE_DIAGNOSTIC' in script
    assert 'APP_SCREENSHOT=CAPTURED' in script
    assert 'android-emulator/webview-acceptance-log.txt' in script
    assert ".stAppViewContainer,.stApp" in activity
    assert ".stMain" in activity and ".stMainBlockContainer" in activity
    assert "AI Council" in activity and "appTitle=" in activity
    assert "frameCount=" in activity and "frameHosts=" in activity
    assert "accessibleDocuments=" in activity
    assert "for attempt in $(seq 1 240)" in script
    assert "MAIN_ACTIVITY_ON_CREATE sdk=" in activity
    assert "MAIN_ACTIVITY_ON_RESUME" in activity
    assert "MAIN_ACTIVITY_ON_PAUSE" in activity
    assert "WEBVIEW_MAIN_FRAME_STARTED host=" in activity
    assert "WEBVIEW_MAIN_FRAME_FINISHED host=" in activity
    assert "probeStreamlitDom(view, checkedUrl, 0)" in activity
    assert "targetView.postDelayed(" in activity
    assert "attempt >= 420" in activity
    assert "if (!checkedUrl.equals(currentMainFrameUrl))" in activity
    assert "STREAMLIT_DOM_ACCEPTANCE=" in activity
    assert "pageText.indexOf('Unexpected Application Error')" in activity
    assert "pageText.indexOf('404 Not Found')" in activity

def test_user_initiated_hosted_ui_refresh_preserves_user_state_and_verifies_revision():
    activity = (
        ROOT
        / "android/app/src/main/java/com/mamoussa/aicouncil/MainActivity.java"
    ).read_text(encoding="utf-8")
    strings = (ROOT / "android/app/src/main/res/values/strings.xml").read_text(encoding="utf-8")
    updater = activity.split("private void onUserRefreshClicked()", 1)[1].split(
        "private void maybeRefreshWebViewAfterForeground", 1
    )[0]

    assert '<string name="web_ui_refresh_button">تحديث التطبيق</string>' in strings
    assert "R.string.web_ui_refresh_button" in activity
    assert "تحديث التطبيق" in strings
    assert "private static final String SAFE_WEBVIEW_REFRESH_SCRIPT" in activity
    assert "private static final String UI_REVISION_SCRIPT" in activity
    assert "targetView.evaluateJavascript(SAFE_WEBVIEW_REFRESH_SCRIPT" in updater
    assert "targetView.evaluateJavascript(UI_REVISION_SCRIPT" in updater
    assert "fileChooserCallback != null || pendingAudioRequest != null" in updater
    assert "unsent_user_content_or_active_media" in updater
    assert 'beginFreshWebViewLoad("user_requested_update", true)' in updater
    assert "private void finishUserInitiatedUiRefresh(boolean rendered, String domResult)" in activity
    assert "revisionFromDomAcceptance(domResult)" in activity
    assert "WEBVIEW_USER_REFRESH=UPDATED" in activity
    assert "WEBVIEW_USER_REFRESH=ALREADY_CURRENT" in activity
    assert "WEBVIEW_USER_REFRESH=LOADED_CURRENT_REVISION_VERIFIED" in activity
    completion = activity.split("private void finishUserInitiatedUiRefresh(", 1)[1].split(
        "private void onUserRefreshClicked()", 1
    )[0]
    assert completion.count("Toast.makeText") == 1
    assert "R.string.web_ui_refresh_failed" in completion
    for message_key in (
        "web_ui_refresh_loaded_unverified",
        "web_ui_refresh_updated",
        "web_ui_refresh_current",
        "web_ui_refresh_loaded_verified",
    ):
        assert f"R.string.{message_key}" not in completion
    assert "uiRevision='+encodeURIComponent(uiRevision)" in activity
    assert 'name="web_ui_refresh_loaded_unverified"' not in strings
    assert "تمت إعادة تحميل الواجهة، لكن تعذر مقارنة بصمة الإصدار السابقة." not in strings

    # Safety checks must also inspect same-origin Streamlit component frames; audio_input
    # can be rendered in an iframe even though the outer page contains no recorder control.
    safe_script = activity.split(
        "private static final String SAFE_WEBVIEW_REFRESH_SCRIPT", 1
    )[1].split("private static final String UI_REVISION_SCRIPT", 1)[0]
    assert "var docs=[document]" in safe_script
    assert "#ai-council-request-execution-in-progress" in safe_script
    assert "#ai-council-submission-cycle[data-pending=true]" in safe_script
    assert "pendingExecution" in safe_script
    assert "window.frames.length" in safe_script
    assert "var frameDoc=window.frames[f].document" in safe_script
    assert "var doc=docs[d]" in safe_script
    assert "doc.querySelectorAll('audio,video')" in safe_script
    assert "var composer=doc.querySelector('.st-key-council-composer-panel');" in safe_script
    assert "frameElement.closest('.st-key-council-composer-panel')" in safe_script
    assert "scope.querySelectorAll('input[type=file]')" in safe_script
    assert "scope.querySelectorAll('button')" in safe_script
    assert "var actionable=!button.disabled&&button.getAttribute('aria-disabled')!=='true';" in safe_script
    assert "delete recording before sending" in safe_script

    # Refresh may bypass the HTTP cache for one request, but never clears WebView
    # cookies/storage or exposes a JavaScript-to-native privileged bridge.
    assert "webView.clearCache(" not in activity
    assert "cookieManager.removeAllCookies(" not in activity
    assert "addJavascriptInterface(" not in activity
    assert "cookieManager.setAcceptCookie(true)" in activity
    assert "cookieManager.setAcceptThirdPartyCookies(webView, true)" in activity
    assert "WebSettings.LOAD_DEFAULT" in activity


def test_streamlit_account_chrome_and_revision_marker_are_global_before_auth():
    source = (ROOT / "main.py").read_text(encoding="utf-8")
    helper_start = source.index("def _render_global_shell_policy()")
    helper_end = source.index("\ndef run_app()", helper_start)
    helper = source[helper_start:helper_end]
    run_app = source[source.index("def run_app()"):]

    assert "stToolbarActions" in helper
    assert "stAppDeployButton" in helper
    assert "stStatusWidget" in helper
    assert "display:none !important" in helper
    # Hosted chrome and the revision marker are handled by the parent app
    # document; the startup observer must not depend on a component iframe.
    assert "const host = window;" in helper
    assert "const doc = window.document;" in helper
    assert "window.top.document" not in helper
    assert "st.components.v1.html(" not in helper
    assert "st.html(" in helper
    assert "unsafe_allow_javascript=True" in helper
    assert "MutationObserver" in helper
    assert 'target.hostname === "streamlit.io"' in helper
    assert "visibility:hidden !important" in helper
    assert "ai-council-main-room-ui-revision" in helper
    assert 'doc.getElementById("ai-council-main-room-ui-revision")' in helper
    assert run_app.index("_render_global_shell_policy()") < run_app.index("ensure_supabase_auth(st)")
    # Count only the actual emitted HTML id attribute; the read-only telemetry
    # selector may also name that existing marker without creating a duplicate.
    assert source.count("id='ai-council-main-room-ui-revision'") == 1


def test_android_webview_hides_community_cloud_chrome_on_load_and_after_streamlit_mount():
    activity = (
        ROOT
        / "android/app/src/main/java/com/mamoussa/aicouncil/MainActivity.java"
    ).read_text(encoding="utf-8")
    native_script = (
        ROOT / "android/tools/verify_native_ui_refresh.py"
    ).read_text(encoding="utf-8")

    policy_start = activity.index("STREAMLIT_HOSTED_CHROME_POLICY_SCRIPT")
    policy_end = activity.index("private WebView webView;", policy_start)
    policy = activity[policy_start:policy_end]
    for selector in (
        "stToolbarActions",
        "stAppDeployButton",
        "stStatusWidget",
        "hosted with streamlit",
        "streamlit.io",
    ):
        assert selector in policy
    assert "MutationObserver" in policy
    assert "pointer-events" in policy
    assert "visibility" in policy
    assert "result.visible===0&&result.observers>0?'PASS':'FAIL'" in policy

    page_finish = activity.split("public void onPageFinished", 1)[1].split("@Override", 1)[0]
    assert "applyNativeStreamlitChromePolicy(view, url)" in page_finish
    dom_probe = activity.split("private void probeStreamlitDom", 1)[1].split(
        "private void logCompatibilityPanelVisibility", 1
    )[0]
    assert "applyNativeStreamlitChromePolicy(targetView, checkedUrl)" in dom_probe
    assert "STREAMLIT_HOSTED_CHROME_POLICY=" in activity

    # Android refresh acceptance must require the native chrome policy. Missing
    # server UI revision is reported separately and cannot masquerade as verified.
    assert "STREAMLIT_HOSTED_CHROME_POLICY=(PASS|FAIL)" in native_script
    assert 'report["hosted_chrome_policy"] = "PASS"' in native_script
    assert '"NOT_PROVEN_NOT_PRESENT_IN_LIVE_DOM"' in native_script


def test_native_refresh_button_supports_two_axis_drag_and_persists_position():
    activity = (
        ROOT
        / "android/app/src/main/java/com/mamoussa/aicouncil/MainActivity.java"
    ).read_text(encoding="utf-8")
    dragger = activity.split(
        "private void installRefreshButtonDragging(FrameLayout root)", 1
    )[1].split("private void restoreRefreshButton()", 1)[0]
    assert "setOnTouchListener(" in dragger
    assert "MotionEvent.ACTION_DOWN" in dragger
    assert "MotionEvent.ACTION_MOVE" in dragger
    assert "MotionEvent.ACTION_UP" in dragger
    assert "event.getRawX()" in dragger and "event.getRawY()" in dragger
    assert "root.requestDisallowInterceptTouchEvent(true);" in dragger
    assert "refreshButtonTouchActive = true;" in dragger
    assert "refreshButtonTouchActive = false;" in dragger
    assert "event.getRawX() - refreshTouchDownRawX" in dragger
    assert "event.getRawY() - refreshTouchDownRawY" in dragger
    assert "moveRefreshButtonFromTouch(root, view, finalDeltaX, finalDeltaY);" in dragger
    assert "|| refreshButtonTouchActive" in activity.split("private void positionRefreshButton(FrameLayout root)", 1)[1].split("private void applyRefreshButtonPosition", 1)[0]
    assert "root.requestDisallowInterceptTouchEvent(false);" in dragger
    assert "WEBVIEW_REFRESH_BUTTON_TOUCH=DOWN" in dragger
    assert "WEBVIEW_REFRESH_BUTTON_TOUCH=DRAG_STARTED" in dragger
    assert "ViewConfiguration.get(this).getScaledTouchSlop()" in activity
    move_helper = activity.split(
        "private void moveRefreshButtonFromTouch(", 1
    )[1].split("private void saveRefreshButtonPosition(", 1)[0]
    assert "moveRefreshButtonFromTouch(root, view, deltaX, deltaY);" in dragger
    assert "moveRefreshButtonFromTouch(root, view, finalDeltaX, finalDeltaY);" in dragger
    assert "applyRefreshButtonPosition(root, nextLeft, nextTop)" in move_helper
    assert "Math.max(0, Math.min(" in move_helper
    assert "saveRefreshButtonPosition(root)" in dragger
    assert "putBoolean(REFRESH_POSITION_CUSTOM_KEY, true)" in activity
    assert "putFloat(REFRESH_POSITION_LEFT_KEY" in activity
    assert "putFloat(REFRESH_POSITION_TOP_KEY" in activity
    assert "getBoolean(REFRESH_POSITION_CUSTOM_KEY, false)" in activity
    assert "view.performClick();" in dragger
    assert "WEBVIEW_REFRESH_BUTTON_POSITION=SAVED" in activity



def test_legacy_refresh_completion_toast_is_absent_from_apk_resources_and_runtime_acceptance():
    strings = (ROOT / "android/app/src/main/res/values/strings.xml").read_text(encoding="utf-8")
    legacy_key = "web_ui_refresh_loaded_unverified"
    legacy_text = "تمت إعادة تحميل الواجهة، لكن تعذر مقارنة بصمة الإصدار السابقة."
    assert legacy_key not in strings
    assert legacy_text not in strings

    java_root = ROOT / "android/app/src/main/java"
    for source_path in java_root.rglob("*.java"):
        source = source_path.read_text(encoding="utf-8")
        assert legacy_key not in source, f"Retired Toast reference remains in {source_path}."

    checker = (ROOT / "android/tools/check_android_source.py").read_text(encoding="utf-8")
    assert "retired_refresh_completion_key" in checker
    assert 'java_source_root.rglob("*.java")' in checker

    helper = (ROOT / "android/tools/verify_native_ui_refresh.py").read_text(encoding="utf-8")
    assert "LEGACY_REFRESH_TOAST_TEXT" in helper
    assert "legacy_refresh_toast_startup" in helper
    assert '_assert_no_legacy_refresh_toast("after-refresh")' in helper
    assert "ANDROID_LEGACY_REFRESH_TOAST=ABSENT" in helper

    emulator = (ROOT / "android/tools/verify_emulator.sh").read_text(encoding="utf-8")
    assert 'echo "ANDROID_LEGACY_REFRESH_TOAST=ABSENT"' in emulator

    workflow = (ROOT / ".github/workflows/android-apk.yml").read_text(encoding="utf-8")
    assert '"$aapt" dump resources dist/app-debug.apk' in workflow
    assert "APK_LEGACY_REFRESH_TOAST_RESOURCE=ABSENT" in workflow


def test_native_ui_refresh_acceptance_helper_and_release_emulator_invocation():
    root = Path(__file__).resolve().parents[1]
    helper = (root / "android/tools/verify_native_ui_refresh.py").read_text(encoding="utf-8")
    emulator = (root / "android/tools/verify_emulator.sh").read_text(encoding="utf-8")
    checker = (root / "android/tools/check_android_source.py").read_text(encoding="utf-8")

    assert 'LABEL = "تحديث التطبيق"' in helper
    assert "def node_has_label(node: ET.Element, expected: str) -> bool:" in helper
    assert 'if not node_has_label(node, LABEL):' in helper
    helper_path = root / "android/tools/verify_native_ui_refresh.py"
    helper_spec = importlib.util.spec_from_file_location("verify_native_ui_refresh", helper_path)
    assert helper_spec is not None and helper_spec.loader is not None
    helper_module = importlib.util.module_from_spec(helper_spec)
    helper_spec.loader.exec_module(helper_module)
    duplicated_label = ET.fromstring(
        '<node text="تحديث التطبيق" content-desc="تحديث التطبيق" enabled="true" />'
    )
    split_label = ET.fromstring(
        '<node text="" content-desc="تحديث التطبيق" enabled="true" />'
    )
    unrelated_label = ET.fromstring(
        '<node text="تحديث القائمة" content-desc="Main menu" enabled="true" />'
    )
    assert helper_module.node_has_label(duplicated_label, "تحديث التطبيق")
    assert helper_module.node_has_label(split_label, "تحديث التطبيق")
    assert not helper_module.node_has_label(unrelated_label, "تحديث التطبيق")
    assert 'left > screen_width * 0.15' in helper
    assert 'center_y / screen_width' in helper
    assert '"touchscreen", "swipe"' in helper
    assert 'horizontal_target_x' in helper and 'vertical_target_y' in helper
    assert 'horizontal_drag": "PASS"' in helper
    assert 'vertical_drag": "PASS"' in helper
    assert 'native-refresh-touch-diagnostics.txt' in helper
    assert r're.fullmatch(r"\[(\d+),(\d+)\]\[(\d+),(\d+)\]", bounds)' in helper
    assert 'WEBVIEW_USER_REFRESH=STARTED' in helper
    assert 'WEBVIEW_FRESH_NETWORK_LOAD=COMPLETE' in helper
    assert 'WEBVIEW_USER_REFRESH=UPDATED' in helper
    assert 'WEBVIEW_USER_REFRESH=ALREADY_CURRENT' in helper
    assert 'WEBVIEW_USER_REFRESH=LOADED_CURRENT_REVISION_VERIFIED' in helper
    assert 'WEBVIEW_USER_REFRESH=LOADED_UNVERIFIED' in helper
    assert "ANDROID_NATIVE_UI_REFRESH=PASS" in helper
    assert "python3 android/tools/verify_native_ui_refresh.py" in emulator
    assert "ANDROID_NATIVE_UI_REFRESH=PASS" in emulator
    assert "verify_native_ui_refresh.py" in checker

    import re
    match = re.fullmatch(r"\[(\d+),(\d+)\]\[(\d+),(\d+)\]", "[12,34][56,78]")
    assert match is not None
    assert tuple(int(value) for value in match.groups()) == (12, 34, 56, 78)

