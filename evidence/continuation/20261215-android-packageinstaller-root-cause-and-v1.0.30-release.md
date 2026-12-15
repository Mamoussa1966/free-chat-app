# Android PackageInstaller root-cause review and v1.0.30 Production release

Date: 2026-12-15 (Asia/Riyadh)
Repository: `Mamoussa1966/free-chat-app`
Production branch: `gitops-v0.4-final`
Production HEAD at this checkpoint: `fe64295a36c27e2d567be405421606b9055c7e5c`

## Executive result

The PackageInstaller lifecycle repair from PR #303 and its acceptance-harness correction from PR #304 are both merged to Production in sequence. Android v1.0.30 is owner-signed, its release workflow completed successfully, and the public GitHub Release is published:

https://github.com/Mamoussa1966/free-chat-app/releases/tag/android-v1.0.30

This record distinguishes the functional Android 15 APK replacement acceptance from the separate API 23/API 29 in-app updater acceptance jobs. At the time this report was created, the post-release API 23 and API 29 in-app update workflows were still running; no PASS is claimed for those two jobs here.

## Relevant merged-PR root-cause review

### Initial foreground installer and resource lifecycle — PR #205

PR #205 added the first signed, verified foreground APK updater. The original `startPackageInstall()` implementation used try-with-resources for both `PackageInstaller.Session` and the APK input stream, submitted `session.commit()`, and routed any caught exception to `installer.abandonSession(sessionId)`.

That catch covered resource-close failures after the commit call as well as failures before commit. It did not distinguish a session that had already been handed to PackageInstaller from a session that had not yet been committed. The old receiver also logged only whether a status message was present, rather than retaining the exact status and detail.

### Foreground/background behavior drift — PRs #225 and #230

PR #225 changed the foreground lifecycle to download and open the system installer automatically after resume/update preparation. PR #230 added a second, WorkManager-based background discovery/download path. That worker stages a checksum-verified APK and notification; it does not independently perform the PackageInstaller commit.

The paths historically differed in their signer metadata extraction and update lifecycle. PR #248 subsequently corrected the consent regression from v1.0.16 by requiring an explicit in-app install tap before the system confirmation. Current Production source retains that user-consent boundary.

### Earlier compatibility corrections — PRs #264, #271, #274, #294 and #296

- PR #264 corrected the Android 6/API 23 acceptance harness: it now waits for a visibly rendered PackageInstaller confirmation window and identifies the actual INSTALL action rather than relying on focus order that could select CANCEL.
- PR #271 corrected a separate WebView-origin regression: Android's UI uses the native Streamlit host while the Worker remains the update transport. This is not the cause of a PackageInstaller abort.
- PR #274 introduced a shared strict single-signer verifier for foreground and WorkManager paths, including modern/legacy PackageManager archive-signature handling on Android 10/API 29. No signature bypass was introduced.
- PR #294 changed only the API 29 TCG previous-APK install timeout; its evidence showed the app and PackageInstaller had not been reached.
- PR #296 changed only the API 29 JobScheduler parser to recognize both AOSP JOB-header and ComponentInfo formats. It did not alter APK install behavior.

### Product repair — PR #303

PR #303 merged at `1f5877926736783d785052bf461c385661b84445`.

The repair:
- Closes and fsyncs the APK input/output streams before invoking PackageInstaller commit.
- Records `commitAttempted` before calling `session.commit()`.
- Calls `abandonSession()` only when commit has not been attempted.
- Treats Session.close() after commit as best-effort; a close exception is logged and cannot abandon the already-submitted session.
- Persists the numeric callback status, session ID, sanitized status detail, callback stage and timestamp locally.
- Logs whether the Android confirmation activity was launched, missing or failed to launch.
- Preserves SHA-256, package/version checks, the exact owner signer and explicit user confirmation.

The original handset toast alone did not contain enough status detail to prove which PackageInstaller condition caused that historical attempt to abort. The source-level lifecycle flaw is verified and removed; the detailed receiver diagnostics now exist for subsequent attempts.

### Acceptance-harness repair — PR #304

PR #304 merged at `fe64295a36c27e2d567be405421606b9055c7e5c`, directly on top of PR #303.

The preceding Android 15 job had functionally passed the v1.0.29-to-v1.0.30 owner-signed package replacement, drawn MainActivity, Streamlit DOM, foreground/native refresh and WorkManager registration. It returned failure later when ADB/QEMU teardown broke a late diagnostic capture. PR #304 moved the mandatory fatal-exception logcat check before optional screenshot/hierarchy collection and made the final screenshot diagnostic non-fatal after functional acceptance. It did not change application bytecode, release version, signing or PackageInstaller behavior.

## Production and release evidence

Production branch HEAD: `fe64295a36c27e2d567be405421606b9055c7e5c`.

Android release metadata on that branch:
- Version name: `1.0.30`
- Version code: `30`
- Package: `com.mamoussa.aicouncil`
- Minimum Android: API 23
- Owner signing certificate verification: PASS
- Non-debuggable Release build, lint, package identity, zipalign, signature and checksum verification: PASS

Public Release:
- Tag: `android-v1.0.30`
- URL: https://github.com/Mamoussa1966/free-chat-app/releases/tag/android-v1.0.30
- APK asset: `app-debug.apk`
- APK asset SHA-256 recorded by GitHub Release metadata: `95a3c17a0368aed105cb475f44f276f6d9ea3ab764755784c4b530cd72da7efd`
- APK size: 2,203,938 bytes

Production run evidence:
- Android APK workflow #49598231440: SUCCESS; its lint/build/signing job, Android 15 emulator job and public release job all completed SUCCESS.
- Production AI Council CI #49598231577: SUCCESS.
- HOTFIX164.15 #49598231535: SUCCESS.
- HOTFIX164.17 #49598231518: SUCCESS.
- HOTFIX164.16 #49598231613: SUCCESS.
- Catalog Download Visual Acceptance #49599316534: SUCCESS.

The exact Android 15 evidence artifact is run #49598231440, artifact #16907228652, digest `sha256:bc696a5f01a87f45fe6dfdf7aa15d9df88115d24027af4f6ba26498f6f7ce274`. Its `emulator-result.txt` records:
- `UPGRADE_SOURCE=android-v1.0.29_OWNER_SIGNED`
- `IN_PLACE_UPDATE=android-v1.0.29_TO_android-v1.0.30_PASS`
- `ANDROID_APP_WINDOW_DRAWN=PASS`
- `STREAMLIT_DOM_ACCEPTANCE=PASS`
- `ANDROID_NATIVE_UI_REFRESH=PASS`
- `WEBVIEW_FOREGROUND_REFRESH=PASS`
- `WEBVIEW_FRESH_NETWORK_LOAD=PASS`
- `BACKGROUND_PERIODIC_UPDATE_WORK=REGISTERED`
- `APK_INSTALL=PASS`
- `APP_SCREENSHOT=CAPTURED`

Important evidence boundary: this Android 15 release job uses the production release's clean-emulator `adb install -r` upgrade path. It proves owner-signed package replacement and the rendered app acceptance, but it is not by itself a test of the newly changed v1.0.30 in-app `AndroidUpdateManager.startPackageInstall()` implementation.

## Post-release in-app updater runs

The Production release automatically triggered two additional real in-app updater acceptance workflows from the exact Production release:
- Android 10/API 29 in-app update acceptance: run #49599316641; job #152737912630.
- Android 6/API 23 automatic update acceptance: run #49599316713; job #152737913191.

The Android API23 workflow has completed SUCCESS. The Android API29 workflow completed with a harness FAIL after the update itself reached versionCode 30 and the installer confirmation was approved; its artifact proves the final Activity was the launcher rather than AI Council MainActivity. PR #305 was created to correct this false-positive post-update relaunch check. Both post-release workflows start from the immediately previous public owner-signed APK v1.0.29; therefore they exercise the v1.0.29 updater while proving the in-app update to v1.0.30. The new v1.0.30 PackageInstaller code will be exercised by a subsequent v1.0.30-to-next-release in-app update, not by claiming that the previous package's code was retroactively changed.

## Open PR overlap review

Open Android-related PRs at this checkpoint:
- #250 affects only the Android auto-update acceptance script/workflow/contract tests.
- #267 affects only an API 23 Worker TLS probe.
- #270 affects only a Worker/Streamlit browser diagnostic.
- #239 affects only Android 15 emulator bootstrap workflow/test tooling.
- #204 affects only the Streamlit version badge.
None of these open PRs changes the Production `AndroidUpdateManager.java` or `UpdateInstallReceiver.java` product code. They were not merged as part of this repair.

## Safety and release scope

Strict $0. No paid API/provider calls, Cloudflare/Worker changes, DNS/TLS policy changes, secret values or signing-key changes, permissions changes, billing changes, Auth/RLS/database writes, or user-data changes. Existing owner signing secrets were consumed only by the protected Production Android Release workflow; their values were not read or exposed in the repository or chat. The verified APK is an in-place update with the same package and owner signing certificate; uninstalling the existing app is not required.



### API 23 post-release in-app update — completed PASS

- Run #49599316713; job #152737913191: SUCCESS.
- Artifact #16908454902; SHA-256 `f7d363fa833a71c968a03d546c77e99bd8d4a495d051d3b86e7a4d5d72ff87bc`.
- Result JSON records `status=PASS`, `previous_release_install=PASS`, `main_activity_launch=PASS`, exactly one in-app update-button tap, a real PackageInstaller `Displayed` event and resumed confirmation activity, a rendered confirmation screenshot, explicit test-device INSTALL confirmation, installed versionCode 30, updated-app relaunch PASS and WorkManager periodic job PASS.
- `automatic_discovery_download_checksum_validation_and_user_confirmed_install=PASS`.
- Confirmation-screen screenshot: `api23-package-installer-confirmation.png`. Android displayed the existing-app update confirmation and the OS message that existing app data would not be lost.
- The report includes an unattributed WebView/X509Util trust warning in its diagnostics. The release-discovery/download/checksum/signer/PackageInstaller acceptance nevertheless completed PASS. No TLS bypass or trust-store override was used.

### API 29 post-release in-app update — installer PASS, harness FAIL

Run #49599316641; job #152737912630 completed FAILURE. Artifact #16910270506; SHA-256 `f05d79911d8aadbb11be14931652697e05dff34e54e046deb381b5dd66564d97`.

The artifact's functional PackageInstaller outcome is positive:
- Previous owner-signed v1.0.29 APK installed successfully.
- MainActivity opened before the update.
- The explicit in-app update button was tapped.
- Android's install-from-this-source permission was granted.
- PackageInstaller confirmation was seen and approved.
- PackageManager reported installed versionCode 30.
- The updater result recorded updated_app_relaunch=PASS.

But the captured final foreground activity is `com.android.launcher3/.Launcher`, not AI Council. Logcat records Android force-stopping the package and killing the old app process during package replacement. WorkManager initialization and scheduling (`SystemJobService`, `Scheduling work ID ... Job ID 0`) were logged before package replacement; after replacement the artifact contains no registered AI Council JobScheduler entry.

This exposes an acceptance-harness false positive, not a demonstrated PackageInstaller abort: the post-update relaunch predicate merely checked that the package string appeared somewhere in dumpsys and that some activity was resumed. That could pass while the Home launcher was foregrounded and an old AI Council TaskRecord remained in history. The artifact's final screenshot independently shows the Android Home launcher.

### Follow-up harness repair — PR #305

PR #305, `test(android): verify updated MainActivity before WorkManager acceptance`, was opened on the exact Production base `fe64295a36c27e2d567be405421606b9055c7e5c`, head `4b7a48f10cc7a67880616e24a6981080836b9203`.

- After installer reports target versionCode, it now calls the existing strict `launch_and_verify_main_activity()` verifier again.
- It preserves the pre-update launch evidence separately.
- It requires the exact resumed `com.mamoussa.aicouncil/.MainActivity` and a live app PID before setting updated_app_relaunch=PASS.
- It leaves the WorkManager JobScheduler registry assertion mandatory and only runs that check after the updated Activity is proven live.
- Changed files are limited to the API29 updater acceptance script, its contract test, and the release-integrity allowlist. No APK/app bytecode/release version/product behavior was changed.

Exact-head PR #305 checks before merge:
- AI Council CI #49602702908: SUCCESS.
- Public Streamlit shell #49602703151: SUCCESS; its deployed runtime-SHA subjob was skipped on the PR event.
- Android 10 APK signer compatibility #49602703007: SUCCESS.
- PR #305 merged to protected Production at `8a75c9a5fc83ebd49c5f0da7917ac1e813a5c6c6`.

The Production API29 acceptance workflow has now been triggered by the merged script change, against the already published immutable v1.0.30 release without rebuilding or publishing a new APK: run #49604223243 / job #152755570147 (IN_PROGRESS at this report revision). Production CI #49604223194 and HOTFIX164.16 #49604223090 both completed SUCCESS. The release remains v1.0.30.


## FINAL ROOT-CAUSE CONTINUATION — PR #306/#307 and Android 1.0.31 — 2026-12-15

### Production lineage and fixes
- PR #306 merged at `7832211df0025920f8fd1dab74ed7db5503495df`. It corrected a real WorkManager re-registration defect: Android removes old JobScheduler entries during package replacement while WorkManager's persisted WorkSpec remains. `ExistingPeriodicWorkPolicy.KEEP` did not recreate the system job. The worker now uses `ExistingPeriodicWorkPolicy.UPDATE`, records enqueue success/failure and WorkInfo state, and retains the 12-hour cadence, 1-hour initial delay, CONNECTED constraint, checksum and owner-signer verification.
- Production Android release v1.0.31 / versionCode 31 was built with the persistent owner key and published by APK workflow run #49617465724. Release APK SHA-256: `7149f92009c5e69bdf544cd16a86f0a3e391b1e2aac6765bcf4ab87f1e86c9cd`. Owner certificate SHA-256: `D5CB909317ABA249FA3C64BE5D219E795E9A2288CE5C3345619344279C2E54D8`.
- The Android 15 release artifact #16916657239 records owner-signed in-place upgrade v1.0.30→v1.0.31 PASS, APK install PASS, exact MainActivity resumed PASS, drawn application window PASS, Streamlit DOM PASS, native WebView refresh PASS, fresh network refresh PASS and WorkManager periodic update registration PASS. Artifact digest: `sha256:be19d29ae6d4b56d25edad51eaf377bfe48d4f771007083512b4c32e6cd5bd6f`.
- PR #307 merged at `46cc76048996669dcd88b01b4a132766663d5658`. It changes only the API29 acceptance script and contract test: wait for PackageInstaller terminal SUCCESS + target version + termination of the exact pre-update MainActivity PID, while allowing Android to create a different process for install callbacks. It does not change application source, APK, signer, version, WorkManager or permissions.

### API29 evidence and status
- Before PR #307, Production API29 run #49617465623 / job #152803267643 successfully installed v1.0.31 from v1.0.30: the receiver logged `PACKAGE_INSTALL_SUCCESS sessionId=1422424493`; installed versionCode was 31; pre-update MainActivity PID was 3574; new callback process PID was 3992. The run failed only because the old harness incorrectly required `pidof com.mamoussa.aicouncil` to be empty, rejecting the valid new PID 3992. This was not a PackageInstaller abort.
- Corrected Production API29 retest #49621495598 / job #152817753036 started automatically after PR #307 merged. At this checkpoint it remains IN_PROGRESS in the real Android 10 install/update acceptance step. Do not claim PASS until its final result and artifact prove PackageInstaller success, versionCode 31, exact new MainActivity PID, WorkManager UPDATE enqueue success and actual SystemJobService registration in Android JobScheduler.
- PR #307 exact-head checks: AI Council CI #49620005837 SUCCESS; Live Runtime Identity #49620005931 SUCCESS; Android 10 archive signer compatibility #49620006151 SUCCESS; Dependabot compatibility SKIPPED. Post-merge Production CI #49621495398, HOTFIX164.15 #49621495340, HOTFIX164.16 #49621495269 and HOTFIX164.17 #49621495220 all SUCCESS.

### Separate API23 release-smoke residual (not the PackageInstaller defect)
- Production API23 smoke run #49618538709 / job #152807111593 failed before any installation was attempted: `UPDATE_CHECK_FAILED type=IOException`; no update-ready button was exposed, the test recorded `taps=0`, and installed version remained 30. Its screen shows the previously documented unsupported legacy WebView state. There was no PackageInstaller session or callback in this run, so it does not establish an Android installation abort. The exact underlying IOException/HTTP stage was not retained by that older APK logger. Preserve the previously closed API23 acceptance disposition; do not call this test PASS or use it to reopen that closed gate. No TLS bypass or Cloudflare/Worker change was attempted.

### Production and safety boundary
- Production `gitops-v0.4-final` after PR #307: `46cc76048996669dcd88b01b4a132766663d5658`; Android version remains 1.0.31 / code31. The public APK and catalog/share pointers remain v1.0.31; PR #307 did not trigger a rebuild or new release.
- Strict $0. No Cloudflare/Worker configuration, TLS/DNS, secrets, signing key, permissions, billing, Auth/RLS/database, providers or user data were changed. Explicit in-app install tap and normal Android system confirmation remain required. No uninstall or app-data wipe is required for this same-signer upgrade.
