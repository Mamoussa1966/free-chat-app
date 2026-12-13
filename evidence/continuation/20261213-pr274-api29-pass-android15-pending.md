# PR #274 — exact-head acceptance checkpoint (2026-12-13)

## Repository state

- PR: https://github.com/Mamoussa1966/free-chat-app/pull/274
- Exact PR head: `2b7bbe97b7328fc4afe62df0944a35e491f7c60e`
- Base / Production branch `gitops-v0.4-final`: `e3bfd29d1d08476959b8c3771d9dd373fcd222a6`
- Evidence-only branch: `evidence/acceptance/20261202-1a9af6d-live-gate-review`
- PR state at checkpoint: OPEN / UNMERGED.
- Production release at checkpoint: Android v1.0.23. No v1.0.24 published.

## Root causes and corrections in scope

1. PR #257 routed the Android WebView UI through the compatibility Worker for every API level. The Worker could return HTTP 200 while the React Router app shell rendered `Unexpected Application Error — 404 Not Found`. PR #271 already corrected Production: API 24+ uses Streamlit's native Community Cloud origin; API 23 retains the legacy Worker UI fallback. APK update metadata, APK and checksum transport stay on the fixed Worker Relay. Current-head native-origin browser acceptance passes.
2. PR #225 added a background WorkManager update path separate from the foreground updater. Signer archive metadata handling drifted between `AndroidUpdateManager` and `UpdateCheckWorker`. PR #274 introduces `AndroidUpdateSignatureVerifier` and uses it in both flows. On API 28+, the verifier requests both modern and legacy PackageManager signing flags, prefers non-empty modern metadata and uses the deprecated signatures field only as fallback. Both flows require exactly one identical signer; no trust bypass or policy relaxation.
3. The physical handset's `STATUS_FAILURE_ABORTED` remains a distinct PackageInstaller transaction issue. It does not prove signer mismatch or user cancellation. The receiver's diagnostics are privacy-safe; this API 29 signer test does not prove the physical PackageInstaller abort is resolved.
4. The prior Android 15 run on the earlier head exposed a false-positive acceptance harness: it latched a drawn-window signal from an earlier snapshot although the final activity was `com.android.fakesystemapp/.launcher.EmptyHomeActivity`; the screenshot was black and there was no WebView/Streamlit DOM evidence. The current head's harness now requires explicit `am start -W`, the exact MainActivity, top-resumed status and the same ActivityRecord showing `RESUMED`, `reportedDrawn` and `firstWindowDrawn`; it resets the draw flag on every poll and emits privacy-safe lifecycle/host markers.

## Exact-head CI evidence

All entries below are tied to PR head `2b7bbe97b7328fc4afe62df0944a35e491f7c60e`:

- AI Council CI #49151334745: SUCCESS.
- Native Streamlit origin browser acceptance #49151334719: SUCCESS.
- Catalog visual acceptance #49151334721: SUCCESS.
- Android Release lint/build/package identity/non-debuggable/zipalign/signature-structure/checksum job in #49151335001: SUCCESS. PR candidate is version 1.0.24 / versionCode 24, built with disposable CI signing material; it is not an owner-signed publishable update APK.
- Android 10 / API 29 real PackageManager instrumentation #49151334817: SUCCESS, 2/2 tests, 0 skipped, 0 failed. The test exercised PackageManager archive metadata on an Android 10 emulator, modern/legacy signer extraction and strict one-signer policy. The test artifact is #16692685185, SHA-256 `c83e5b0ea1ff1f2d5f17eee6910b89dc4a7483c31d0c2bf2dcf2ab9ca04d257f`.
- Android 15 install + exact MainActivity drawn-window + native Streamlit DOM acceptance #49151335001: IN PROGRESS at this checkpoint. The current job's emulator step has not returned final artifacts/logs; no PASS is claimed.

## Release and safety decision

- PR #274 remains OPEN / UNMERGED.
- No public Android v1.0.24 release has been created.
- Do not merge or publish until Android 15 renders the exact MainActivity and the native Streamlit DOM probe reports `.stApp` present with neither 404 nor error shell, and required checks complete successfully on the same head.
- When the merge gate passes, the protected Production release path must use the persistent owner signing key and test an in-place upgrade over v1.0.23 before publishing. A PR debug/test-signed APK must not be offered as an update.
- API 23, API 26, API 35 and G9 dispositions remain unchanged and closed. The API 29 instrumentation is a scoped compatibility test for PR #274, not a reopening of those gates.
- Strict $0 maintained. No paid provider/API calls, Production code change, Cloudflare Worker/account/route/configuration change, TLS bypass, DNS mutation, secret/token/permission/billing change, or user-data change occurred.


---

## CURRENT ROOT-CAUSE REVIEW AND EXACT-HEAD CHECKPOINT — 2026-12-13

This update supersedes the prior PR #274 checkpoint above for current execution state while preserving all closed historical gates.

### Source refs
- Production branch remains: `e3bfd29d1d08476959b8c3771d9dd373fcd222a6`.
- PR #274 remains OPEN / UNMERGED, head `266a19e4f6a8fda67a79e7822d718fcf71861256`, base `e3bfd29d1d08476959b8c3771d9dd373fcd222a6`.
- Evidence branch head before this update: `88c1a9f9bf5ab12b64253485c7af17d4e5b71704`.

### Consolidated root causes from merged Android-path PRs
- PR #202 established the native Streamlit WebView shell, error/retry UI, and Turnstile cookie behavior.
- PR #252 introduced the separate API 23 Worker compatibility origin; #255/#256 expanded its TLS/share-auth behavior.
- PR #257 misapplied that Worker to every Android API as the WebView UI origin. HTTP 200 from the proxy did not guarantee React Router success; the Streamlit frontend rendered the 404 error shell. PR #271 corrected the routing split (API24+ native Streamlit; API23 Worker fallback) while retaining Worker Relay for update assets. That correction is already in Production v1.0.23.
- PR #205 foreground updater + #225 separate WorkManager updater left duplicate signer metadata paths; #248 explicit user-tap requirement and #261/#262 relay changes are retained. PR #274 centralizes signer extraction and exact single-owner-signer comparison in AndroidUpdateSignatureVerifier for both paths.
- PR #264 previously corrected API23 acceptance automation that had used DPAD focus and could select CANCEL instead of INSTALL. Its screenshot-based INSTALL detection remains preserved; Production run #49129104287 demonstrates that API23 sequence only.
- Earlier Android15 “success” #49128041977 was a false positive: artifact #16682551564 contains a black screenshot and no first-window draw proof. The next strict run #49151335001 exposed a separate harness stop condition: synchronous am start -W timed out before Activity/draw/DOM diagnosis. Current #266a19e4 head replaces it with an asynchronous launch and bounded exact-MainActivity polling plus failure snapshots/logs, without weakening drawn-window or Streamlit DOM requirements.

### Exact-head checks
- AI Council CI #49153259447: SUCCESS.
- Native Streamlit-origin acceptance #49153259454: SUCCESS.
- Catalog visual acceptance #49153259445: SUCCESS.
- Android release APK build/package checks in #49153259480: SUCCESS for candidate v1.0.24 / versionCode 24, non-debuggable; PR job skips persistent owner signing secret, so its test-signed artifact is not distributable.
- API29 signer instrumentation #49153259704: **SUCCESS**; 2/2 tests passed, 0 skipped, 0 failed. Artifact #16692583769, zip SHA256 `65fe53140a4dd5aef218152fc3458cc09d78433eb87794bc7b71731f1638da39`.
- Android15 install/MainActivity/drawn-window/Streamlit DOM acceptance #49153259480: **IN_PROGRESS** at evidence capture time. No PASS claim is made unless the completed run artifact independently proves a non-black app screenshot, same-Activity top-resumed/drawn state, and `.stApp=true;notFound=false`.

### PackageInstaller transaction attribution
The physical handset's STATUS_FAILURE_ABORTED / INSTALL_FAILED_ABORTED remains **UNATTRIBUTED**. The earlier API29 diagnostic #49133783479 did not reach PackageInstaller: the app rejected a candidate with a disposable CI signer before installer settings/confirmation. API29 signer instrumentation verifies PackageManager archive metadata only. The historical API23 CANCEL-vs-INSTALL harness bug is not proof of the physical phone's cause. No unsafe bypass or automatic consent was added.

### Release boundary
- PR #274 remains OPEN / UNMERGED; Production stays at `e3bfd29d1d08476959b8c3771d9dd373fcd222a6`; public release remains v1.0.23 and v1.0.24 is unpublished.
- Do not distribute any PR artifact signed by temporary CI material.
- After all exact-head gates pass, the official protected Production workflow must use the persistent owner signing key and pass in-place upgrade validation over v1.0.23.
- API23/API26/API35/G9 closed decisions remain unchanged. Strict $0; no Cloudflare, Worker, TLS, DNS, secrets, permissions, billing, account, or user-data changes.


---

## EXACT-HEAD UPDATE — 2026-12-13 (bounded Android 15 poll correction)

- Current PR #274 head: `c166cf66afb8c4cc8ce9ae990afce48f652e42b5`; Production/base unchanged: `e3bfd29d1d08476959b8c3771d9dd373fcd222a6`.
- The prior Android 15 run #49153259480 was cancelled when this correction superseded its commit. The prior run had remained in the emulator step longer than earlier Android 15 jobs; its per-call timeout (20 seconds) was multiplied by 180 attempts, contradicting its six-minute comment and allowing an over-one-hour theoretical wait.
- New current-head correction: Android 15 launch polling now uses 90 attempts, a 3-second maximum per dumpsys query, and a 2-second interval. Worst-case polling window is 450 seconds (7.5 minutes). The source-contract test now asserts both limits.

### Current-head run states
- AI Council CI pull_request #49155057000: **COMPLETED**.
- AI Council CI push #49155053703: **COMPLETED**; this is a second event-triggered run on the same commit.
- Native Streamlit-origin #49155057103: **SUCCESS**.
- Catalog visual #49155057005: **SUCCESS**.
- API29 signer instrumentation #49155057046: **IN_PROGRESS**. Parent-head run #49153259704 independently completed SUCCESS, 2/2 tests; current workflow was retriggered because the contract test file changed, not because signer implementation changed.
- Android APK/Android15 #49155056985: **IN_PROGRESS**. Build step is currently running; Android15 emulator step has not yet started for this head.
- Superseded Android15 run #49153259480 is **CANCELLED** and is not a PASS/FAIL result for the application.

### Decision / safeguards
- PR #274 remains OPEN / UNMERGED. No Production deployment or v1.0.24 release.
- Native Streamlit origin and Catalog Visual checks on this exact head already passed. Exact-head CI, API29 workflow, Android APK build, and Android15 gate remain in progress.
- Physical handset PackageInstaller STATUS_FAILURE_ABORTED remains UNATTRIBUTED; do not infer the API23 automation defect or the API29 signer helper is its cause.
- API23/API26/API35/G9 closed decisions unchanged. Strict $0. No paid APIs, Worker/Cloudflare, TLS, DNS, secrets, permissions, billing, or user-data changes.


---

## EXACT-HEAD UPDATE — 2026-12-13 (API29 official installer workflow added)

- PR #274 is OPEN / UNMERGED at `ea23abf74f1eb3b2fc732408dfc8f97e4bcdfefd`; Production/base remains `e3bfd29d1d08476959b8c3771d9dd373fcd222a6`.
- Root cause and fix summary remains as recorded in the prior checkpoint: PR #257's Worker UI-origin scope regression was corrected by #271 in Production v1.0.23; updater signer-policy divergence between #205 and #225 is unified in this PR; strict Android15 acceptance was corrected to use 90 polls × 3-second query timeout + 2-second interval (450 seconds max).
- Added `.github/workflows/android-api29-in-app-update-acceptance.yml`. It runs only after a successful protected Production APK workflow release, or owner workflow_dispatch on the Production branch. It uses Android 10/API29 emulator and the existing in-app updater acceptance script against the previous public owner-signed release and the new owner-signed release, requiring explicit install-source consent and the PackageInstaller confirmation action. It does not expose signing secrets to PRs and does not activate API23/API26/API35 auto-update matrix rows.

### Current exact-head evidence (PR head ea23abf74f1eb3b2fc732408dfc8f97e4bcdfefd)
- AI Council CI pull_request #49155690479: **COMPLETED/SUCCESS**.
- AI Council CI push #49155686651: **COMPLETED/SUCCESS**.
- Native Streamlit origin #49155690425: **COMPLETED/SUCCESS**.
- Catalog visual #49155690485: **COMPLETED/SUCCESS**.
- API29 PackageManager signer instrumentation #49155690452: **IN_PROGRESS**. Parent-head instrumentation #49153259704 was SUCCESS 2/2, zero skips/failures.
- Android APK pipeline #49155690628: **IN_PROGRESS**. Its build/package job completed SUCCESS and uploaded candidate artifact #16693507911 (2,403,507 bytes; SHA-256 digest `d194e9e3031e2ff6ce82cf6a20369cd56e7a36b28244635b4464170f3b4a8e33`). Android15 emulator job #151213303393 is now running the install/launch/draw/Streamlit DOM acceptance step; no final evidence has been reviewed yet.

### Merge/release decision
- The active Production ruleset permits Squash only, requires `CI / regression-and-package`, requires review-thread resolution, and currently requires zero approving reviews. No bypass actor is available. PR #274 has no submitted reviews or unresolved review threads. Additional project gate: do not merge until exact-head CI, Native Streamlit, Catalog Visual, Android package build, API29 signer test, and Android15 rendered UI evidence are all PASS.
- Physical handset STATUS_FAILURE_ABORTED remains UNATTRIBUTED until actual API29 PackageInstaller callback/confirmation evidence is produced. The new owner-signed post-release API29 workflow will capture this on the emulator without testing an ephemeral PR signer; it is post-release evidence and does not retroactively identify the handset's prior abort.
- Production remains `e3bfd29d1d08476959b8c3771d9dd373fcd222a6`; public release remains v1.0.23; no v1.0.24 release is published. PR-signed artifacts are not distributable.
- API23/API26/API35/G9 closed dispositions unchanged. Strict $0; no paid APIs, Cloudflare/Worker, TLS, DNS, secrets, permissions, billing, or user-data changes.


## 2026-12-13 — Streamlit 1.66.1 DOM probe false-negative isolated

Exact PR head: `399fa29e666b03ee1357a900a24cd6cc4918a6d6`.

The previous Android15 artifact screenshot showed the actual Streamlit application, correct native Streamlit host, resumed/drawn MainActivity and `notFound=false`. The only failed result was the old `.stApp` query. Production pins Streamlit 1.66.1, whose AppView root/main selectors are `stAppViewContainer`, `stMain`, and `stMainBlockContainer`; the old selector was not a valid acceptance contract for this version.

PR #274 now requires all three Streamlit containers plus nonempty main content and no 404. Shell acceptance marker and Python contract tests were updated. A test assertion initially failed because it over-matched Java escaping; it was corrected.

Exact-head checks:
- AI Council CI #49163165487: SUCCESS, 1,325 passed / 3 skipped.
- Native Streamlit Origin #49163165352: SUCCESS.
- Catalog Visual #49163165396: SUCCESS.
- Android Release build job #151236680779 in workflow #49163165471: SUCCESS; Android15 emulator job #151237383196 still running at this checkpoint.
- Android10/API29 signer job #151236602161 in workflow #49163165372 still running at this checkpoint.

Production remains at `e3bfd29d1d08476959b8c3771d9dd373fcd222a6`, release v1.0.23. PR #274 is open/unmerged. Physical-device PackageInstaller STATUS_FAILURE_ABORTED remains unattributed pending owner-signed API29 end-to-end updater evidence after release. Strict $0. No Cloudflare/secrets/permissions/DNS/TLS/billing/account/user-data changes.


## API29 exact-head instrumentation result — 2026-12-13

Run #49163165372 completed SUCCESS on PR head `399fa29e666b03ee1357a900a24cd6cc4918a6d6`. Artifact #16697221043 SHA-256 `0e07f867aacf998d1f3eb245d49fc350b15f88963dbc9418fef9bf766e737821`. The downloaded raw `test-result.textproto` has `test_status: PASSED` for both instrumentation methods: `packageArchiveSignerMetadataMatchesInstalledPackage` and `legacyArchiveSignatureFallbackAndSingleSignerPolicyRemainStrict`; testlog reports `OK (2 tests)`.

AI Council CI #49163165487 PASS (1,325 passed / 3 skipped), Native Streamlit #49163165352 PASS, Catalog Visual #49163165396 PASS, and Android Release build job #151236680779 PASS. Android15 emulator job #151237383196 remains in progress. No merge until its own screenshot and DOM criteria pass. Physical STATUS_FAILURE_ABORTED remains un-attributed until post-release owner-signed API29 PackageInstaller end-to-end acceptance.


## Android 15 follow-up — polling window aligned and AI Council page identity checked

Previous exact-head run #49163165471 on `399fa29e666b03ee1357a900a24cd6cc4918a6d6` failed only DOM acceptance. The log shows first page finish 21:04:47Z and the Java probe stopped at attempt 30 at 21:05:26Z, while the shell waited about five minutes and captured a rendered Streamlit page at failure time. Artifact #16696943456 SHA-256 `41df4901f06f30b71d4865425c5de02f49ec3e07c205e26207637230e855901b`. The screenshot is not a black page or 404, but it did not independently prove the AI Council document title.

New head `f3f6b5013f82dcb8a528093fffa3ef655d35ac92` extends the JS DOM probe to 420 seconds and outer emulator wait to 8 minutes; checks top-level and accessible same-origin frames, the Streamlit root/main/content classes, an AI Council document title, and absence of 404. It emits only safe metadata (frame hostnames/count, encoded document title, accessible document count, readyState), never page body contents or query parameters.

Current-head runs #49164980222 CI, #49164980285 Android APK, #49164980268 API29 signer, #49164980213 native Streamlit and #49164980270 catalog were IN_PROGRESS at this checkpoint. No current-head pass is claimed.

Physical PackageInstaller STATUS_FAILURE_ABORTED remains unattributed; actual owner-signed post-release API29 PackageInstaller E2E is still required. Production unchanged at `e3bfd29d1d08476959b8c3771d9dd373fcd222a6`; public v1.0.23. Strict $0; no Cloudflare, secrets, DNS/TLS, billing, permissions or user-data changes.
