# AI Council — Android WebView foreground refresh root-cause closure

**Date:** 2026-12-14  
**Repository:** `Mamoussa1966/free-chat-app`  
**Production branch:** `gitops-v0.4-final`  
**Scope:** Android WebView hosted-page freshness, owner-signed release v1.0.25, and public release-catalog workflow race corrections.

## Executive result

The root cause was a missing link between the Android native APK lifecycle and the hosted Streamlit page lifecycle. PR #225 added APK update checks in `AndroidUpdateManager.onResume()`, but did not reload the existing WebView document. A second stale-page path restored saved WebView state even after Android had killed and recreated the Activity process. Therefore a newer hosted UI source could exist while an installed app continued displaying its previously loaded document.

PR #288 adds a bounded, safety-aware foreground refresh and corrects stale WebView state restoration after process recreation. It was merged at `5546b1ee10511939e1a59df88ebfd09f8492ed6e`. Its owner-signed Android v1.0.25 release was built, upgraded in place over v1.0.24, tested on Android 15, and published as an immutable public release.

Two separate workflow defects surfaced during release acceptance: PR #289 prevents public APK checks from racing ahead of release publication, and PR #290 prevents a new push check from cancelling post-release validation. Both were merged. The final public download/share acceptance completed successfully. Current Production HEAD is `7d4c92097c93ccc8f914e3d9d68e0ea925da7841`.

## Historical PR reconciliation

- **#202:** established the Android WebView shell and initial hosted UI navigation; no foreground refresh contract.
- **#225:** added native APK update checking on resume, not hosted-page refresh. This is the central lifecycle gap.
- **#257:** temporarily routed WebView UI through the compatibility Worker and caused the separate React Router 404 regression.
- **#271:** fixed that origin regression: API 24+ uses native Streamlit host, API 23 retains its compatibility fallback, and Worker update relay stays separate. It did not add page refresh.
- **#274:** corrected APK signer metadata handling; not a WebView cache/lifecycle change.
- **#275:** fixed stale Streamlit Android version badge rendering by reading version properties per render; not an APK-side page refresh.
- **#166/#167/#246/#247:** artwork/sidebar/normal-flow positioning changes. PR #247 fixed logo/title overlap, not hosted content freshness.
- **#277/#281:** changed Streamlit main-room layout and first-fold/responsive behavior. These server-source changes did not force an already-loaded Android WebView document to fetch the new page.
- **#282/#284/#287:** runtime-attestation freshness, anonymous identity probe, and complete copied source-bundle evidence; not Android WebView refresh fixes.

No direct CSS merge conflict among the reviewed UI PRs was found as the cause of the stale page. The actionable defects were the missing WebView foreground reload and stale saved-document restore after process recreation.

## PR #288 — Android WebView refresh fix

**PR:** https://github.com/Mamoussa1966/free-chat-app/pull/288  
**Feature head:** `5ba6ff221a566fc4e50454ad731837f0b66d0853`  
**Production merge:** `5546b1ee10511939e1a59df88ebfd09f8492ed6e`  
**Result:** CLOSED / MERGED.

Implementation:
1. Record monotonic elapsed time in `onPause()`.
2. On foreground resume, keep the existing APK update check and consider WebView reload only after at least 15 seconds in the background.
3. Reload only when the WebView remains on the configured application origin.
4. Use one-navigation `LOAD_NO_CACHE`, then restore `LOAD_DEFAULT` after actual Streamlit DOM success/error/timeout.
5. Skip reload if text/editor content, selected file inputs, active audio/video/MediaRecorder, recording UI, or pending native file/audio operations are present.
6. Do not clear cookies, DOM Storage, local storage, authentication state, TLS settings, or trust stores.
7. Restore saved WebView state only within the same live process instance. If Android recreated the process, load the current hosted URL rather than trusting an old saved document.
8. Preserve API 23 compatibility origin and API 24+ native Streamlit origin.

A dedicated regression test and Android emulator lifecycle acceptance were added separately from the unrelated Android 10 signer test.

## Exact-head PR acceptance

On feature head `5ba6ff221a566fc4e50454ad731837f0b66d0853`:
- AI Council CI #49290194584: SUCCESS, 1,336 passed / 3 skipped.
- Catalog visual acceptance #49290194412: SUCCESS.
- Android PR workflow #49290194437: SUCCESS.
- Android 15 emulator job #151656612777: SUCCESS; artifact #16752873745, digest `sha256:48532c9947f368c8a1024b28487c56c2eac4096009c524a405aaecd342a5c478`.

The emulator proved install, network validation, Streamlit DOM rendering with `notFound=false`, and background→foreground WebView refresh (`WEBVIEW_FOREGROUND_REFRESH=PASS`, `WEBVIEW_FRESH_NETWORK_LOAD=PASS`). The PR APK used a disposable test signer and was not distributed.

## Production build, upgrade, and immutable Android release

**Production workflow:** https://github.com/Mamoussa1966/free-chat-app/actions/runs/49291350864  
**Release build target:** `5546b1ee10511939e1a59df88ebfd09f8492ed6e`.

All jobs succeeded:
- Owner-signed Release build and package verification, job #151659319066.
- Android 15 in-place upgrade and UI acceptance, job #151660358751.
- Public immutable release publication, job #151662447545.

The persistent owner signing key was available to the protected Production workflow. `OWNER_CERTIFICATE_MATCH=PASS`; package `com.mamoussa.aicouncil`; versionCode 25 / versionName 1.0.25; non-debuggable Release, zipalign, signer and checksum validations passed. Owner certificate SHA-256: `d5cb909317aba249fa3c64be5d219e795e9a2288ce5c3345619344279c2e54d8`.

Production Android 15 emulator artifact #16753668991, digest `sha256:c7c53d151bca30fe51c694669e6e0c87c8a7b7280dce6f9d095bd7a137387332`, records:
- Previous owner-signed v1.0.24 installed first.
- `IN_PLACE_UPDATE=android-v1.0.24_TO_android-v1.0.25_PASS`.
- `STREAMLIT_DOM_ACCEPTANCE=PASS`.
- `WEBVIEW_FOREGROUND_REFRESH=PASS`.
- `WEBVIEW_FRESH_NETWORK_LOAD=PASS`.
- `BACKGROUND_PERIODIC_UPDATE_WORK=REGISTERED`.
- `APK_INSTALL=PASS`; `MAIN_ACTIVITY_RESUMED=PASS`.

The captured sequence was `MAIN_ACTIVITY_ON_PAUSE` → `MAIN_ACTIVITY_ON_RESUME` → `WEBVIEW_FOREGROUND_REFRESH=STARTED` → fresh network load → Streamlit DOM accepted with `notFound=false` → `WEBVIEW_FRESH_NETWORK_LOAD=COMPLETE`.

**Immutable public release:** `android-v1.0.25`, published 2026-12-14T13:01:56Z, targeting commit `5546b1ee10511939e1a59df88ebfd09f8492ed6e`.  
Release page: https://github.com/Mamoussa1966/free-chat-app/releases/tag/android-v1.0.25  
APK: https://github.com/Mamoussa1966/free-chat-app/releases/download/android-v1.0.25/app-debug.apk  
Size: `2,192,943` bytes.  
APK SHA-256: `5f59730f8e2e51340677f2d284826ec35cd5dff510d1557deaac7423f39ae53a`.

## Public catalog/download/share acceptance and workflow race fixes

The initial push-triggered catalog job raced Android build/publication and attempted to fetch v1.0.25 before the Release existed. Its HTTP 404 was a workflow ordering race, not an APK defect.

- **PR #289** merged at `4063d499705fd67936552a7f7d6c4c8c09488514`. It keeps responsive page checks on push but gates public APK asset/download/signature/share checks until the Android APK workflow completes successfully.
- A later push event cancelled the in-progress post-release `workflow_run` acceptance because both event types shared one concurrency group.
- **PR #290** merged at `7d4c92097c93ccc8f914e3d9d68e0ea925da7841`. It includes `github.event_name` in the Catalog workflow concurrency key, preventing push checks from cancelling post-release validation.

Post-release Catalog Download Visual Acceptance #49292306745 completed SUCCESS on attempt 2; job #151666945803 completed all steps SUCCESS:
- Catalog HTTP 200; card opened download landing page; displayed version 1.0.25.
- Live download button pointed to official public Release.
- APK transfer HTTP 200, correct APK content type, 2,192,943 bytes.
- `APK_DOWNLOAD=PASS`; SHA-256 `5f59730f8e2e51340677f2d284826ec35cd5dff510d1557deaac7423f39ae53a`.
- Package version and persistent owner certificate verification passed.
- `button_download_matches_release=true`.
- Android share-page fallback started an APK download and `matches_release=true` with the same SHA-256.

Post-release browser artifact #16754176889, digest `sha256:c2b18a787900d39d8c20c37f0727006760ee1c015abb0bfb59b89ed43dfde992`.

The anonymous hosted-app check classified the app `AUTH_REQUIRED`; it did not attempt authenticated actions and made no privacy changes. This is not a claim about the owner's signed-in session.

## Current Production and remaining proof boundary

- Current protected Production HEAD: `7d4c92097c93ccc8f914e3d9d68e0ea925da7841`.
- PR #288, #289 and #290 are CLOSED / MERGED.
- AI Council CI push run #49292893988: SUCCESS on the PR #290 source head `2f7e72898bfa2e0a7caa52f5631eef793d64dbf2`; subsequent Production commit #290 is workflow-only.
- Catalog push run #49293455369: SUCCESS on Production HEAD `7d4c9209...`.
- Post-release Catalog workflow #49292306745, attempt 2: SUCCESS.

**Important proof boundary:** Android emulator and public catalog tests verify the APK/WebView lifecycle and public release path. They do not independently attest the hosted Streamlit Python process SHA. Earlier anonymous probes encountered Streamlit Community Cloud's hosting/login boundary; the post-release anonymous check classified the app `AUTH_REQUIRED`. The live process SHA/source bundle remains `NOT_PROVEN` until a current authenticated owner runtime report is available. This is not evidence of a stale-source mismatch or a broken authenticated owner session. No Streamlit access policy or Cloudflare setting was changed.

The physical handset's installed version is not remotely observable here. v1.0.25 is publicly available; the handset must receive the normal in-app update prompt or use the owner-signed Release link and Android's standard installer confirmation. No silent install or signature bypass was introduced.

## Safety and governance

Strict $0. No paid browser automation, paid APIs/providers, model inference, or provider calls. No Cloudflare/Worker operation, Streamlit sharing/auth policy change, secrets, permissions, billing, DNS/TLS, Supabase Auth/RLS/database mutation, or user-data change. Android install remains user-consented through the normal PackageInstaller flow. Owner decision `PUBLIC BETA — GO` and G9 `CLOSED — PASS WITH RECORDED RESIDUALS` remain unchanged.
