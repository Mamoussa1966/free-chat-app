# AI Council — PR #314 Runtime DOM marker closure checkpoint

**Date:** 2026-12-16  
**Repository:** `Mamoussa1966/free-chat-app`  
**Production branch:** `gitops-v0.4-final`  
**Production HEAD:** `85e2429d67d5ac963ffb7ec02f8b2e9b55c79310`

## Outcome

PR #313's native WebView host-chrome fix remains the relevant Android binary fix. The official owner-signed Android v1.0.35 release is public and immutable. Production Android 15 verified the in-place update from v1.0.34 and recorded `targets=3;hidden=3;visible=0;observers=2`, confirming the purple Community Cloud status widget, Hosted badge and account/deploy toolbar elements were hidden in the emulator WebView.

PR #314 is merged to Production at `85e2429d67d5ac963ffb7ec02f8b2e9b55c79310`. It moves `#ai-council-main-room-ui-revision` from `st.html` into an ordinary app-document node emitted with `st.markdown(..., unsafe_allow_html=True)`, before the Auth gate. The mobile acceptance now performs the same direct `document.querySelector` lookup used by Android, rather than relying only on a Playwright locator.

Exact PR-head acceptance passed: AI Council CI #49759562739 (1,349 passed / 3 skipped), Mobile UI #49759562484 (2 passed, including direct DOM assertion), Voice #49759562512, Public Streamlit shell #49759562673, and isolated local Supabase RLS #49759563410. Post-merge Production checks also passed: CI #49760047718, Mobile #49760047866, Voice #49760047761, HOTFIX164.15 #49760047716, HOTFIX164.16 #49760047785 and HOTFIX164.17 #49760047682. PR #314 changes no Android source or APK, so v1.0.35 does not need rebuilding.

## Live Streamlit runtime identity — NOT PROVEN

Post-merge Live Runtime Identity #49760047627 / job #153292431122 completed FAILURE after 19 anonymous-browser attempts / 540 seconds (`TimeoutError`). Health returned HTTP 200 / `ok`, but `runtime_commit`, `runtime_commit_source`, `main_room_ui_revision`, `source_bundle_sha256` and `public_runtime_probe_module_sha256` all remain `NOT_PROVEN`; the source bundle was incomplete and the post-probe Production HEAD was not read. The anonymous Community Cloud path may be intercepted by the hosting/login boundary before Python mounts. This does not prove a wrong/stale SHA and does not invalidate PR #314's code or browser tests. Do not change host privacy/access, Cloudflare, tokens or permissions to force the anonymous probe, and do not rerun it unchanged.

## Android v1.0.35 public release

- Release: https://github.com/Mamoussa1966/free-chat-app/releases/tag/android-v1.0.35
- Direct APK: https://github.com/Mamoussa1966/free-chat-app/releases/download/android-v1.0.35/app-debug.apk
- Version `1.0.35`, versionCode `35`, package `com.mamoussa.aicouncil`, min API 23.
- APK size 2,208,462 bytes; SHA-256 `e13c1fc2e24d947552a8ac7bea96cb65c9fbff1f802daf5f00653d12f913a3e1`.
- Owner certificate SHA-256 `D5CB909317ABA249FA3C64BE5D219E795E9A2288CE5C3345619344279C2E54D8`.
- Android 15 Production run #49757177174 / job #153284024789: SUCCESS; artifact #16979618166, outer SHA-256 `92d10023a6fccd936076df8fcae417d7807b272d6e126eb55c27bfd5d6819977`.

## Post-release Android updater residuals

**Android 10 / API29 — run #49758307346, job #153286571790, artifact #16980227087.** The v1.0.34-to-v1.0.35 owner-signed in-app update completed: checksum/signer verification, explicit PackageInstaller approval, `PACKAGE_INSTALL_SUCCESS`, installed versionCode 35 and MainActivity relaunch PASS. WorkManager enqueue returned `SUCCESS` and WorkInfo showed `ENQUEUED`; the log recorded `WM-SystemJobScheduler: Scheduling work ID ... Job ID 1`. The acceptance still failed because no `SystemJobService` entry was found in `dumpsys jobscheduler` within 90 seconds. Therefore install/relaunch passed, but periodic background scheduling registration is NOT_PROVEN.

**Android API 23 — run #49758307120, job #153286570898, artifact #16979928521.** Release discovery, APK download, SHA and owner signer validation succeeded; the install control was tapped and PackageInstaller opened. System evidence shows package code-path replacement to the new APK, installed versionCode 35 and app-data retention. However, the receiver's explicit `PACKAGE_INSTALL_SUCCESS` callback was not observed and the harness did not relaunch MainActivity; Launcher was foreground at capture. Full API23 updater acceptance remains NOT_PROVEN. A WebView `X509Util` trust-anchor diagnostic appeared, but the APK updater's HTTPS download/checksum/signer steps had succeeded; do not attribute this callback gap to that unrelated WebView diagnostic. Do not rerun either API unchanged.

## Physical-device and safety boundary

The Production Android 15 proof is emulator evidence, not a remote inspection of the owner's physical phone. The owner reported that v1.0.34 did not change the screen; this is expected because v1.0.34 predates PR #313. The correct version for native host-chrome suppression is v1.0.35. Physical handset confirmation on v1.0.35 remains owner-pending.

Strict `$0` maintained. No provider API/inference, paid operation, Cloudflare/Worker/DNS/TLS, secret/token/permission/billing, Production Supabase/Auth/RLS/database, or user-data mutation occurred. The last Cloudflare account snapshot remains `PARTIAL_UNVERIFIED`; HTTP 403/404 and empty billing rows do not prove Free plan or zero cost. Do not reopen G9 or repeat the same read-only account report.
