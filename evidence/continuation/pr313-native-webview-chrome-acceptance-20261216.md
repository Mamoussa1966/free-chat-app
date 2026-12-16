# AI Council — PR #313 Native WebView Chrome Fix

**Checkpoint:** 2026-12-16  
**Repository:** `Mamoussa1966/free-chat-app`  
**Production HEAD:** `c98a8567d371e96899c9d47aaa9499ad7a1082c5`

## Root cause

The v1.0.34 Android 15 artifact `16976026928` showed the purple Streamlit status control and red Hosted badge. Its native refresh log recorded `WEBVIEW_FRESH_NETWORK_LOAD=COMPLETE`, `WEBVIEW_USER_REFRESH=LOADED_UNVERIFIED`, and an empty `uiRevision=`. The previous acceptance script nevertheless returned PASS because it accepted `LOADED_UNVERIFIED`. Therefore page reload and APK installation had been mistaken for proof that the hosted chrome was removed and the live UI revision verified.

The separate anonymous Streamlit runtime workflow `49748949778` ended in a 19-attempt TimeoutError. Health was HTTP 200, but Runtime SHA, UI revision, and source bundle remained NOT_PROVEN; this did not prove a SHA mismatch.

## PR #313 and merge

PR #313 was squash-merged at `c98a8567d371e96899c9d47aaa9499ad7a1082c5` into protected `gitops-v0.4-final`.

The fix runs inside the top-level Android WebView document and hides `stToolbarActions`, `stAppDeployButton`, `stStatusWidget`, and the Hosted with Streamlit link. It installs MutationObservers to suppress host reinsertion after rerenders. The native refresh acceptance now requires `STREAMLIT_HOSTED_CHROME_POLICY=PASS`; the live Streamlit UI revision is reported separately and remains NOT_PROVEN when its marker is absent. Android version metadata and catalog/share references advance to 1.0.35 / versionCode 35.

## Exact PR-head evidence

On PR head `afeb3fb0a9d784400853dc8fb7cd35bf2943757a`:

- AI Council CI `49755679221`: SUCCESS, 1,349 passed / 3 skipped; Production Core PASS.
- Catalog visual `49755679224`: SUCCESS.
- Public Streamlit shell `49755679281`: SUCCESS; the deployed-runtime SHA subjob was skipped for a PR event.
- Android Release build `49755679257` / build job `153277926937`: SUCCESS, non-debuggable Gradle Release using a disposable PR key.
- Android 15 emulator `49755679257` / job `153279190891`: SUCCESS; artifact `16978368308`, SHA-256 `9ffdff786066bcacb50137644c140d7ce67a2b9452223ca445aedcb84a35e478`.
- Emulator evidence confirms `ANDROID_NATIVE_UI_REFRESH=PASS`, `STREAMLIT_HOSTED_CHROME_POLICY=PASS`, `targets=3;hidden=3;visible=0;observers=2`, successful fresh network load, and horizontal/vertical refresh-button drag plus position persistence. The screenshot shows the purple status control, Hosted badge, and GitHub/account toolbar icon absent.
- `live_ui_revision=NOT_PROVEN_NOT_PRESENT_IN_LIVE_DOM` is retained accurately because the hosted page still exposed no UI revision marker.

The PR-only Android 10 signer diagnostic `49755679280` failed due runner/environment errors: ADB daemon connection failure and HTTP 429 from Maven Central/Gradle Plugin Portal while resolving `com.google.errorprone:error_prone_annotations:2.3.1`. No PackageManager signer mismatch was reported. This diagnostic is not a required branch-protection check; the actual Production Android 10 in-app updater acceptance is triggered after the Production APK workflow succeeds.

## Production v1.0.35 build and publication gate

Production Android APK workflow `49757177174` on merge SHA `c98a8567d371e96899c9d47aaa9499ad7a1082c5` built and verified the owner-signed Release APK; build job `153282784124` succeeded.

- Package `com.mamoussa.aicouncil`; version `1.0.35`; versionCode `35`; min API 23.
- `APK_VARIANT=RELEASE`; `APK_DEBUGGABLE=false`; `APK_ZIPALIGN=PASS`.
- Owner certificate SHA-256: `D5CB909317ABA249FA3C64BE5D219E795E9A2288CE5C3345619344279C2E54D8`.
- APK size: 2,208,462 bytes; APK SHA-256: `e13c1fc2e24d947552a8ac7bea96cb65c9fbff1f802daf5f00653d12f913a3e1`.
- Build artifact `16979727429`; outer artifact SHA-256 `3e5aaf602a6edf0a4b63449e5e7c46cdf708ff7cde7cfb2e0231296409ee32d5`.

At this checkpoint, Production Android 15 emulator job `153284024789` was still IN_PROGRESS. It must prove the owner-signed in-place update from public v1.0.34 to v1.0.35 before the automated Publish job can create the public Release. The public tag `android-v1.0.35` had not yet been created; do not use the PR artifact with its disposable signing key.

Other Production checks on merge SHA `c98a8567...` completed SUCCESS: AI Council CI `49757178250`, HOTFIX164.15 `49757177976`, HOTFIX164.16 `49757177406`, HOTFIX164.17 `49757177436`, and Catalog visual `49757177741`.

## Safety and residuals

Strict $0. No provider API/inference calls, paid operations, Cloudflare/Worker/DNS/TLS changes, secret, permission, billing, Supabase Production Auth/RLS/database, or user-data changes occurred. PR #313 did not change Python/Streamlit source; the native WebView policy hides hosted chrome independently of the unverified Python Runtime SHA. The owner decision `PUBLIC BETA — GO` is unchanged and distinct from technical evidence. The public v1.0.35 release and post-release Android 10 in-app update acceptance remain pending the Production Android 15 result.

## Production v1.0.35 release — published after in-place Android 15 PASS

- Production Android workflow #49757177174 completed SUCCESS on merge SHA `c98a8567d371e96899c9d47aaa9499ad7a1082c5`.
- Production Android 15 emulator job #153284024789 completed SUCCESS. Its artifact #16979618166 has outer SHA-256 `92d10023a6fccd936076df8fcae417d7807b272d6e126eb55c27bfd5d6819977`.
- The emulator's `emulator-result.txt` proves `UPGRADE_SOURCE=android-v1.0.34_OWNER_SIGNED` and `IN_PLACE_UPDATE=android-v1.0.34_TO_android-v1.0.35_PASS`; network validation, DNS, Activity top-resumed/window-drawn, Streamlit DOM, native UI refresh, background pause, foreground refresh, fresh network load, WorkManager registration, APK install and relaunch all PASS.
- The Production native refresh result records `hosted_chrome_policy=PASS`, `live_ui_revision=NOT_PROVEN_NOT_PRESENT_IN_LIVE_DOM`, horizontal/vertical drag PASS, and position persistence PASS. The screenshot shows the Streamlit purple status widget and red Hosted badge absent in the native WebView.
- Immutable public GitHub Release `android-v1.0.35` was published at `2026-12-16T08:55:58Z`: https://github.com/Mamoussa1966/free-chat-app/releases/tag/android-v1.0.35. Release ID `484502557`; `draft=false`; `prerelease=false`; `immutable=true`; target commit equals the Production merge SHA.
- Public APK asset ID `889560694`, size 2,208,462 bytes; SHA-256 `e13c1fc2e24d947552a8ac7bea96cb65c9fbff1f802daf5f00653d12f913a3e1`. Official checksum sidecar asset ID `889560697`; icon asset ID `889560690`.
- Direct APK: https://github.com/Mamoussa1966/free-chat-app/releases/download/android-v1.0.35/app-debug.apk

## Post-release Android 10 and API 23 in-app update acceptance

Both official Production post-release workflows were triggered automatically after the successful public APK workflow and were IN_PROGRESS at this checkpoint:

- Android 10/API 29 real in-app updater and PackageInstaller acceptance: run #49758307346, job #153286571790.
- Android API 23 automatic in-app updater acceptance: run #49758307120, job #153286570898.

Do not claim either API target PASS until each workflow returns its final status and the artifact proves actual release discovery, checksum/signer validation, explicit in-app user tap/PackageInstaller confirmation where applicable, installed target version, relaunch, and scheduled worker assertions.

The prior PR-only Android 10 signer diagnostic #49755679280 remains an infrastructure failure (ADB daemon startup and Maven/Gradle HTTP 429), not a signer mismatch; it is superseded for user acceptance by the actual post-release workflows above. Do not rerun it.
