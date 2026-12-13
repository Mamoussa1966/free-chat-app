# AI Council Android root-cause continuation — 2026-12-13

## Decision context

Repository: `Mamoussa1966/free-chat-app`  
Production branch: `gitops-v0.4-final`  
Production HEAD: `e3bfd29d1d08476959b8c3771d9dd373fcd222a6`  
Active PR: [#274](https://github.com/Mamoussa1966/free-chat-app/pull/274)  
Current PR head: `04cbd6895803e3d49c3e9ae6d9fe5dd378120831`  
Latest Issue #79 checkpoint: [#7679738147](https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-7679738147)

## 1. User-visible 404 root cause and production fix

The regression is traced to merged PR #257 (`a664f9119b32164321043da5e03a05592438e851`), which changed the Android WebView UI origin to the compatibility Worker for all Android API levels. A Worker HTTP 200 did not mean the proxied Streamlit SPA could route correctly: real Chromium reached the Worker but React Router rendered `Unexpected Application Error — 404 Not Found`.

Merged PR #271 (`28835c51a3b945584543d65de4291c0117f1f303`) fixed the root cause:
- Android API 24+ renders the WebView UI from the native Streamlit hostname.
- Android API 23 retains the compatibility route for the legacy runtime.
- APK metadata, SHA-256 and release asset traffic stays on the separate Worker Relay.

The correction is already present in Production and in the public owner-signed v1.0.23 release. This is distinct from the current v1.0.24 PR validation. Official APK:  
https://github.com/Mamoussa1966/free-chat-app/releases/download/android-v1.0.23/app-debug.apk  
Checksum:  
https://github.com/Mamoussa1966/free-chat-app/releases/download/android-v1.0.23/app-debug.apk.sha256

## 2. Merged updater PR interaction

- PR #205 introduced the foreground updater and its archive/installed-package signer validation.
- PR #225 introduced an independent WorkManager background update path with duplicated signer extraction. That duplication allowed policy drift between foreground and background.
- PR #248 corrected an earlier unsafe automatic PackageInstaller handoff: download completion, Activity resume and background completion must not start installation. The explicit in-app button and Android system confirmation remain mandatory.
- PRs #261/#262 retained the API 23 Worker Relay for release metadata, APK bytes and checksum; this is not the WebView UI origin.
- PR #264 corrected an API23 acceptance automation mistake where navigation focus could select CANCEL instead of INSTALL; its screenshot-confirmed installer checks remain distinct from this handset issue.
- PR #274 adds shared `AndroidUpdateSignatureVerifier` used by foreground and background paths. It applies the same strict one-signer comparison and modern/legacy PackageManager metadata fallback to both.

The previous API29 signer instrumentation result was 2/2, but that proves PackageManager archive metadata behavior only; it does not prove a PackageInstaller session succeeds. The physical handset `STATUS_FAILURE_ABORTED` remains UNATTRIBUTED pending a true owner-signed install/confirmation test.

## 3. Android 15 acceptance regression: CI environment mismatch

Historical acceptance changes:
- PR #238 (`7cd707276fae08061706d42a9ce37b1d9aab968d`) moved API35 acceptance to the WebView-capable `google_apis` image after prior AOSP launch failures.
- PR #240 (`576a451c23fa965e01db7726337e61ab6ac8d08f`) enabled KVM for API35 after TCG boot failures and ADB broken-pipe/system-service instability.
- PR #242 later corrected the WorkManager readiness assertion to match the actual Android 15 scheduler messages.

The separate Android APK release workflow had not adopted this proven configuration: it used `google_atd` and forced TCG while the new strict visual gate required a real Activity window draw and Streamlit DOM. On PR head `ea23abf...`, run #49155690628 showed:
- MainActivity reached top-resumed / RESUMED and WebView reported main-frame start/finish.
- WindowManager still reported no app window, `reportedDrawn=false`, `firstWindowDrawn=false`; no accepted `.stApp` DOM.
- There was no recorded fatal AI Council exception in the captured evidence.
- System pressure was high (CPU avg10 about 87.57%, heavy system_server/logd/kernel activity) and the unrelated Google Play services persistent process recorded an ANR during startup.

This does not prove an app crash. It is consistent with the release acceptance emulator being CPU-starved by a different image/TCG configuration than the historically passing Android 15 setup.

## 4. Correction applied to PR #274

At current head `04cbd6895803e3d49c3e9ae6d9fe5dd378120831`:
- Commit `2447f0a2117320eb2fc24aed6ed709b56c010a2d`: switch Android 15 release acceptance to `google_apis`; enable and verify `/dev/kvm`; remove forced TCG.
- Commit `07ba5c9c61e81e299807cc94a8836151ff6a0e3f`: on draw/DOM failure, preserve app exit-info, CPU, memory, WebView provider and process diagnostics.
- Commit `04cbd6895803e3d49c3e9ae6d9fe5dd378120831`: corrected/locked the workflow-contract assertions on the exact head.

### Current exact-head runs

| Gate | Run | Status |
|---|---:|---|
| AI Council CI | [#49158989149](https://github.com/Mamoussa1966/free-chat-app/actions/runs/49158989149) | SUCCESS |
| Native Streamlit origin | [#49158989140](https://github.com/Mamoussa1966/free-chat-app/actions/runs/49158989140) | SUCCESS |
| Catalog visual | [#49158989168](https://github.com/Mamoussa1966/free-chat-app/actions/runs/49158989168) | SUCCESS |
| Android APK build | [#49158989167](https://github.com/Mamoussa1966/free-chat-app/actions/runs/49158989167) | BUILD SUCCESS; KVM setup SUCCESS; Android 15 emulator still IN_PROGRESS at report time |
| Android 10 signer instrumentation | [#49158989121](https://github.com/Mamoussa1966/free-chat-app/actions/runs/49158989121) | IN_PROGRESS at report time |

The Android PR artifact is signed by a disposable CI key and is never distributable. Do not merge or publish v1.0.24 until the exact-head Android 15 window/DOM acceptance and required checks pass.

## 5. Release, cost and scope boundaries

- Production remains `e3bfd29d1d08476959b8c3771d9dd373fcd222a6`; PR #274 remains OPEN / UNMERGED.
- Public release remains v1.0.23; v1.0.24 has not been published.
- After required gates pass, the only publish path is the protected Production APK workflow with the existing persistent owner signing key and an in-place upgrade check over v1.0.23. The API29 owner-signed PackageInstaller acceptance workflow runs only after that Production release succeeds.
- API23/API26/API35/G9 closed dispositions are not reopened by this focused Android15 CI correction. The release window-draw smoke is not a reactivation of the closed auto-update matrix.
- Strict $0. No paid APIs/services, AI provider calls, Worker/Cloudflare account or config changes, TLS/DNS changes, secrets/tokens/permissions/billing changes, or user-data changes.
