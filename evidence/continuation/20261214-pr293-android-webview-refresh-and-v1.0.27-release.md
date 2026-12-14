# AI Council — Android WebView stale-page correction and v1.0.27 release

Date: 2026-12-14 (AST)
Production branch: `gitops-v0.4-final`
Production HEAD: `0025e5710b116e1af8a73dbba909dfcda2da2061`
Merged PR: [#293](https://github.com/Mamoussa1966/free-chat-app/pull/293)
PR head: `edda8b1174f51068107829190a5a6a8cde296d26`

## Root-cause reconciliation

The new main-room UI source was introduced and polished by PRs #277 and #281. The reviewed changes do not show a CSS/layout revert in the subsequent Android updater PRs. The stale screen is consistent with a WebView document that is restored or retained rather than a missing APK UI asset:

- PR #202 established the native Streamlit WebView shell, Turnstile cookies and visible navigation errors.
- PR #225 added native APK update discovery/download/verification. It did not itself guarantee that an already-open WebView document reloaded to fetch changed hosted UI.
- PR #257 incorrectly routed all Android WebView UI traffic through the compatibility Worker; PR #271 restored the native Streamlit host for API 24+ while retaining the Worker for API 23 compatibility/update transport. This was the historical 404 regression, not the current stale-UI cause.
- PR #275 removed a module-import snapshot of the Android version badge so a long-lived Streamlit process rereads version metadata on render.
- PR #277 and #281 implemented the new compact, response-led and responsive main-room UI. These UI changes remain present in current Production source.
- PR #288 added a 15-second foreground/resume WebView freshness check with user-data/media safety.
- PR #291 corrected focused-empty-composer, paused-media and transient JavaScript-probe false positives, but the draft scan still treated nonempty hidden/non-visible controls as user drafts. The saved same-process WebView restoration path also lacked an explicit package-upgrade freshness check.
- PR #293 narrows draft protection to visible, editable controls and detects package update time/version when restoring a same-process WebView snapshot. It requests the existing bounded safety probe before any no-cache navigation; it does not clear cookies, DOM storage or authentication state.

The observed failure was not proven to be a CSS conflict. The remaining deterministic client-side failure path was the safe-refresh guard incorrectly treating hidden controls as drafts and silently skipping reload. The exact physical-device DOM state from the user's 1.0.26 session was not remotely captured, so this is a source-level root-cause correction validated by the production emulator, not a claim that the old handset's DOM was observed.

## Production release

- PR #293 merged by squash; Production HEAD: `0025e5710b116e1af8a73dbba909dfcda2da2061`.
- Release: [android-v1.0.27](https://github.com/Mamoussa1966/free-chat-app/releases/tag/android-v1.0.27), published 2026-12-14 17:10:51Z.
- Version: `1.0.27`; versionCode `27`; package `com.mamoussa.aicouncil`; minSdk 23.
- Release APK: `app-debug.apk` (legacy asset name retained for updater compatibility), 2,193,733 bytes.
- APK SHA-256: `6cd56760a6ca27605124328c4d39d5b752cf0a92bb8c26bd9bb7354aa6600fca`.
- Owner certificate SHA-256: `D5CB909317ABA249FA3C64BE5D219E795E9A2288CE5C3345619344279C2E54D8`; Production signing check PASS.
- The Release variant is non-debuggable; package/version, alignment, ZIP integrity, checksum and signature verification all passed.
- Official APK URL: https://github.com/Mamoussa1966/free-chat-app/releases/download/android-v1.0.27/app-debug.apk

## Exact evidence

- PR #293 exact-head AI Council CI: 1,337 passed / 3 skipped.
- PR #293 Android Release build, Chromium responsive acceptance and anonymous public Streamlit shell checks: SUCCESS.
- Production AI Council CI #49343167835: SUCCESS.
- Production HOTFIX164.15 #49343167810, HOTFIX164.16 #49343167836 and HOTFIX164.17 #49343167791: SUCCESS.
- Production Android Release workflow #49343167881: SUCCESS.
- Production Android 15 emulator artifact #16788710303 confirms:
  - Previous owner-signed `android-v1.0.26` package installed and upgraded in place to `android-v1.0.27`.
  - `IN_PLACE_UPDATE=android-v1.0.26_TO_android-v1.0.27_PASS`.
  - Android network validation and native Streamlit host DNS: PASS.
  - MainActivity top-resumed and app window drawn: PASS.
  - Streamlit DOM: `streamlitRoot=true`, `streamlitMain=true`, `mainContent=true`, `notFound=false`.
  - After the 15-second background interval, `WEBVIEW_FOREGROUND_REFRESH=STARTED`; `WEBVIEW_FRESH_NETWORK_LOAD=COMPLETE`; DOM acceptance passed.
- Production Catalog Download Visual Acceptance #49344377915: SUCCESS. Direct APK download HTTP 200, size and SHA-256 match release metadata/sidecar, owner certificate matches, browser download and Android share fallback are validated.
- Post-release Android 10/API 29 in-app updater acceptance #49344377801: IN PROGRESS at evidence capture.
- Post-release Android API 23 automatic-update acceptance #49344377822: IN PROGRESS at evidence capture.
- PR #292 remains open and is a narrowly scoped API 29 TCG test-harness timeout correction only; it does not change Android app code or the published APK. It is not merged in this record.

## Proof boundary

The emulator verifies fresh WebView network navigation and the Streamlit DOM shell, but it is not an authenticated owner session and does not prove that the exact authenticated main-room layout was rendered on the user's handset. The anonymous runtime-SHA probe remains subject to the existing Streamlit Community Cloud authentication boundary; no new authenticated runtime SHA is claimed here. Physical handset adoption of v1.0.27 is not remotely observable.

## Safety and frozen decisions

Strict $0. No paid APIs, provider inference, Cloudflare/Worker mutation, secrets, account permissions, billing, DNS/TLS, Supabase Auth/RLS/database or user-data changes. No TLS bypass, cookie/storage clearing or silent PackageInstaller action. Owner decision `PUBLIC BETA — GO` and G9 `CLOSED — PASS WITH RECORDED RESIDUALS` remain unchanged.


## Post-release follow-up — API 23 and API 29

- Android API 23 automatic-update acceptance #49344377822: **SUCCESS**. Evidence reports previous-release install, MainActivity launch, updated-app relaunch, API 23 WebView compatibility warning, periodic work registration, automatic discovery/download/checksum validation and user-confirmed install all PASS. Log records `WEBVIEW_PACKAGE_UPGRADE=DETECTED versionCode=27`.
- Android 10/API 29 acceptance #49344377801: **FAIL before product launch**. The TCG-backed emulator's previous owner-signed v1.0.26 APK install exceeded the harness's 120-second `adb install --no-streaming` deadline; installed version remained 26 and MainActivity/PackageInstaller were never reached. This is a harness timeout, not an app or signature failure.
- The original PR #292 correction was rebased onto current Production as PR #294, merged at `1e0e9a1fc502536687c7a1b46c76edfda06aacda`. It changes only the API29 harness install deadline to 300 seconds and adds a narrow Production push trigger. PR #292 was closed as superseded.
- The new API 29 updater acceptance #49346837729 is **IN PROGRESS** against Production HEAD `1e0e9a1fc502536687c7a1b46c76edfda06aacda`; do not claim PASS until that run concludes successfully.
- PR #294 exact-head AI Council CI: 1,337 passed / 3 skipped. Its public shell check passed; authenticated runtime SHA remained skipped.
- No APK rebuild or release replacement was caused by PR #294. The immutable v1.0.27 APK and SHA-256 remain unchanged.
