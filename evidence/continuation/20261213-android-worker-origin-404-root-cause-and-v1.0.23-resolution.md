# Android v1.0.22 Worker-origin 404 — root-cause investigation and v1.0.23 resolution

**Date:** 2026-12-13 (UTC)  
**Repository:** `Mamoussa1966/free-chat-app`  
**Production branch:** `gitops-v0.4-final`  
**Production HEAD at evidence checkpoint:** `e3bfd29d1d08476959b8c3771d9dd373fcd222a6`

## Final engineering disposition

The React page `Unexpected Application Error — 404 Not Found` shown after launching Android v1.0.22 was a **hosted UI-origin regression**, not an APK signing, package install, updater, or TLS validation failure.

The regression was introduced by merged PR #257, which changed the Android WebView app entry point from the native Streamlit Community Cloud origin to the compatibility Worker origin for every Android version. The compatibility Worker is suitable for the API 23 HTTPS compatibility/update relay, but its proxied browser origin does not correctly serve the React/Streamlit client route. It can return HTTP 200 while React Router renders an application-level 404.

PR #271 corrected the architecture and merged the fix into Production. Android API 24+ now loads the UI from the native Streamlit hostname. API 23 retains the tested Worker fallback because its legacy WebView platform trust/JavaScript capabilities differ. The Android updater continues using the Worker independently for release metadata, APK and checksum retrieval. The public immutable Android v1.0.23 APK was built and published from the PR #271 merge.

## Root-cause chain and historical PR review

- **PR #202** restored Android WebView loading and Turnstile handling for Streamlit/Cloudflare navigation.
- **PR #256** added compatibility-Worker proxying for the fixed Streamlit Share Auth redirect/callback origin, with cookie namespacing and redirect rewriting.
- **PR #257** then moved the Android UI WebView's `APP_URL` and `APP_HOST` to the Worker. This was intended to avoid API 23 platform trust issues, but applied the proxy origin to newer Android WebViews too. This introduced the root mismatch.
- **PR #268** added a one-shot JavaScript-module capability probe and legacy-engine fallback. It did not repair the proxied UI origin.
- **PR #269** rearmed the probe on each main-frame navigation and rejected stale callbacks. It fixed the lost API 23 compatibility warning after redirects, not the application-level 404. The API 23 warning-visibility PASS remains valid for its narrow acceptance scope.
- **PR #270** added a sanitized anonymous-browser diagnostic. Production reproduced the distinction: the Worker root returned HTTP 200 while the page body contained `Unexpected Application Error` and `404 Not Found`; the native Streamlit route and replay of the Worker-generated post-callback session against the native host did not reproduce that React Router error. This isolated the defect to the proxied browser origin/host handling, rather than a missing APK, bad package signature, or invalid user credential.
- **PR #271** restored the native Streamlit app host for Android API 24+ and kept the Worker only for API 23 fallback and updater relay. It merged at `28835c51a3b945584543d65de4291c0117f1f303`, directly based on previous Production HEAD `78119f9e5e13e7a9938fc51d87d7300d301ea4a6`. The merge was linear; the relevant PR had no submitted review submissions or unresolved review threads.
- **PR #272** removed the stale `1.0.20` hardcoded version assertion from the live catalog workflow, deriving the expected version from `android/version.properties`. It changed test workflow code only and merged at `0f335e7a90d60b3362ef9d4fb4afad03f77dc7ca`.
- **PR #273** added a narrowly scoped Production push trigger for the catalog download visual acceptance, so test/workflow-only changes also verify the already-published live APK/share path without forcing a new APK build. It merged at `e3bfd29d1d08476959b8c3771d9dd373fcd222a6`.

## Implementation now in Production

PR #271 introduced separate constants and API-aware selectors in `android/app/src/main/java/com/mamoussa/aicouncil/MainActivity.java`:

- Android API 24 and later: `https://free-chat-app-qmqyxzh2oe2n3qwcvqvpdh.streamlit.app`.
- Android API 23: `https://ai-council-streamlit-compat.electroplating-engineer.workers.dev`.
- Update discovery and APK/checksum download: continues through the compatibility Worker relay.

All initial load, retry, external-browser action, WebView host validation, permission-origin validation and compatibility probing use the API-aware app URL/host. The UI origin and update relay are now separate.

## Verification and release evidence

- PR #271 native-host acceptance workflow **#49126917873** / job `151120729740`: SUCCESS. A fresh anonymous Chromium context followed the native Streamlit redirect chain and recorded HTTP 200, title `AI Council — Free Cascade · Streamlit`, root element present, Streamlit shell present, and `unexpected_application_error=false`. Evidence artifact #16681456445.
- PR #271 CI #49126917874 and catalog visual acceptance #49126917882: SUCCESS.
- Production Android APK workflow #49128041977: SUCCESS. Release lint/signature/package job #151124344084, Android 15 install/upgrade/relaunch job #151124853305, and immutable release publication job #151127647539: SUCCESS.
- Public immutable release `android-v1.0.23`, `versionCode=23`, published 2026-12-13T15:39:56Z. Package `com.mamoussa.aicouncil`; APK size 2,188,559 bytes; APK SHA-256 `543853b128700e4df9cc6c3f06e9a270f583157e4070dd932e7a31e530c8f7c0`.
- Release URL: https://github.com/Mamoussa1966/free-chat-app/releases/tag/android-v1.0.23
- Direct APK: https://github.com/Mamoussa1966/free-chat-app/releases/download/android-v1.0.23/app-debug.apk
- Production API 23 post-release updater acceptance #49129104287 / job #151127736359: SUCCESS. This validates the in-app update path to v1.0.23 on API 23; it does not claim that API 23 can render the current Streamlit UI. The previously closed API 23 compatibility warning remains the safe fallback.
- A separate Production catalog workflow had previously failed because it still expected the old display version `1.0.20`; the actual APK download, asset digest, package and owner certificate checks had already passed. PR #272 corrected this stale test and the PR CI/visual checks passed (#49131151101 and #49131151099).
- PR #273 and its PR CI/visual checks passed (#49131442703 and #49131442705). After merge, the Production push acceptance #49131664254 began against exact Production HEAD `e3bfd29d1d08476959b8c3771d9dd373fcd222a6`. At the evidence checkpoint, its responsive live page, APK fetch/SHA-256, package/version and persistent owner certificate steps were PASS; the final browser click/share/hosted-app real-user-path step was still IN_PROGRESS. Do not mislabel that final workflow as completed PASS until its final job conclusion is fetched.
- Production CI, HOTFIX164.15, HOTFIX164.16 and HOTFIX164.17 push checks on `e3bfd29d1d08476959b8c3771d9dd373fcd222a6` completed SUCCESS.

## Important scope distinctions and non-actions

- The PR #269 API 23 gate proves visibility of the native compatibility warning and external-browser action on an unsupported old WebView; it does not prove Streamlit UI rendering on API 23.
- API 23 keeps the legacy Worker fallback. Android API 26, API 35 and G9 were not reopened.
- Automated evidence covers the native-origin Chromium browser acceptance and Android 15 emulator release acceptance, plus API 23 updater acceptance. A physical Android 10 handset launch has not been independently observed in this evidence set; the new API-aware code routes Android 10/API 29 to the native Streamlit origin, but handset confirmation remains distinct from emulator/browser evidence.
- No Cloudflare Worker source, route, deployment instruction, DNS, TLS policy, custom CA, trust store, secret, token, permission, account setting or billing setting was changed by PRs #271–#273. No AI provider request or paid service/credit was used. Strict $0 was preserved.
- No APK rebuild was performed for the test-only PRs #272 or #273; the released v1.0.23 binary remains the immutable artifact from PR #271.

## Final status

- Android v1.0.22 Worker-origin React Router 404: **ROOT CAUSE IDENTIFIED**.
- Android API 24+ WebView UI origin fix: **MERGED / IN PRODUCTION**.
- Android API 23 compatibility fallback: **UNCHANGED; prior narrow warning-visibility PASS retained**.
- Android v1.0.23: **PUBLISHED / OWNER-SIGNED**.
- API 23 updater to v1.0.23: **PASS**.
- Physical Android 10 handset confirmation: **NOT YET CAPTURED**.
- Final Production catalog real-user-path job #49131664254: **final click/share step IN_PROGRESS at evidence checkpoint**.
- Strict zero-cost and no-Cloudflare-account-change boundaries: **PRESERVED**.


## Post-checkpoint finalization — 2026-12-13T16:06:14Z

The Production Catalog Download Visual Acceptance workflow **#49131664254** completed **SUCCESS** on exact Production HEAD `e3bfd29d1d08476959b8c3771d9dd373fcd222a6`; job `151135931827` completed successfully.

The completed real-user path recorded:

- Catalog version `1.0.23` and download-page link matched the published release.
- The live catalog download button downloaded the actual APK; its SHA-256 was `543853b128700e4df9cc6c3f06e9a270f583157e4070dd932e7a31e530c8f7c0`, identical to the published release APK.
- Android share-page fallback initiated a download; its SHA-256 was the same `543853b128700e4df9cc6c3f06e9a270f583157e4070dd932e7a31e530c8f7c0`.
- Package ID/version and persistent owner certificate checks passed.
- The hosted app page title was `AI Council — Free Cascade · Streamlit`; a Streamlit frame was found and the mobile sidebar collapse action passed.
- Access classification was `AUTH_REQUIRED` because the diagnostic used a fresh anonymous browser context and did not sign in. This confirms that no private user session was used; it is not evidence of a 404 and is not a test of an already-authenticated handset session.

Evidence artifact #16683024167 (`android-apk-user-path-e3bfd29d1d08476959b8c3771d9dd373fcd222a6`), size 302,000 bytes, SHA-256 `0c64218a12e41eb7988914c9b58f3cb852cd9628349972e27c5e3fb7ea4bd2ab`. Catalog visual artifact #16682808659, size 919,270 bytes.

**Final Production live catalog/download/share acceptance: PASS.** The physical Android 10 handset itself remains a separate owner-side confirmation; the API-aware code routes API 24+ to the native Streamlit origin, and the anonymous browser/Android 15/API23 CI results must not be relabeled as a physical Android 10 test.


## NEW HANDSET EVIDENCE — Android PackageInstaller abort during v1.0.22 → v1.0.23 (2026-12-13)

The owner supplied a physical-device screenshot (921×2048) showing all three simultaneously:

1. The app WebView still displays `Unexpected Application Error — 404 Not Found`.
2. The Android updater banner says the update was downloaded and verified and asks the user to press “Install update”.
3. An Android toast says: “أوقف Android جلسة التثبيت قبل اكتمالها. لم يتغير الإصدار المثبّت...” (“Android stopped the installation session before completion; the installed version did not change.”)

### What the toast proves — and what it does not

The text exactly matches `R.string.update_install_aborted` in `android/app/src/main/res/values/strings.xml`. The current `UpdateInstallReceiver.onReceive()` selects this text only when `PackageInstaller.EXTRA_STATUS` equals `STATUS_FAILURE_ABORTED`, or when `PackageInstaller.EXTRA_STATUS_MESSAGE` contains `INSTALL_FAILED_ABORTED`.

Therefore the APK download and verification completed far enough to reach PackageInstaller, but the install transaction did not complete and the installed package version remained unchanged. The screenshot does **not** identify the initiating cause: it cannot distinguish the user declining/cancelling the system confirmation from another PackageInstaller abort/session-abandon condition.

The current receiver reads `EXTRA_STATUS_MESSAGE` into a local variable but does not persist or log the full status, message, session ID or callback sequence. Consequently, assigning a more specific PackageInstaller root cause from this screenshot would be speculation.

### Why v1.0.23's WebView correction is not yet active on this handset

The updater source was compared by exact Git blob SHA at the v1.0.22 Production source commit `78119f9e5e13e7a9938fc51d87d7300d301ea4a6` and current v1.0.23 Production source:

- `AndroidUpdateManager.java`: same blob `289da7497a3281b19b69bfa12b56e20c4e0a82f6`.
- `UpdateInstallReceiver.java`: same blob `1edcb799ee76e03a66f86822b164e1fc5ec74c43`.
- `MainActivity.java` changed in PR #271; that is where the app WebView origin was corrected.

Thus v1.0.23 changes the hosted UI origin, but it does not change the PackageInstaller/update transaction. The user's screenshot says the installed version did not change; while the precise installed versionCode is not visible in the image, the previous reported source was v1.0.22. The 404 therefore remains consistent with the old binary still launching the Worker UI origin because the new APK has not yet been installed successfully.

### Focused diagnostic opened

PR #274 (`7bbdd7b048048f0a63087db4fa8b3df5e296b912`) adds a no-cost Android **API 29 only** diagnostic that runs the existing real updater acceptance script against the published v1.0.22 → v1.0.23 transition and uploads installer screenshots, logcat, PackageInstaller handoff and final installed version. It does not reopen API 23, API 26, API 35 or G9. At this evidence update, PR #274's API 29 emulator job and normal CI were still running; no result is claimed yet. It changes test/workflow files only, not Production source or APK.

### Safe recovery path

Because the in-app transaction has aborted, a supported bootstrap route is to install the already-published owner-signed v1.0.23 APK directly via Android's Downloads/Files or browser download. Install it **over the existing AI Council app**; do not uninstall the current app. The v1.0.23 release uses the persistent owner signing certificate already used for the prior production release. Verify the installed version in Android App Info after PackageInstaller finishes; only then should the native Streamlit origin in v1.0.23 become active.

- Release: https://github.com/Mamoussa1966/free-chat-app/releases/tag/android-v1.0.23
- Direct APK: https://github.com/Mamoussa1966/free-chat-app/releases/download/android-v1.0.23/app-debug.apk
- APK SHA-256: `543853b128700e4df9cc6c3f06e9a270f583157e4070dd932e7a31e530c8f7c0`

No Production source, Worker, Cloudflare account/route, TLS trust policy, DNS, secrets, permissions, account or billing setting was changed. Strict $0 preserved.
