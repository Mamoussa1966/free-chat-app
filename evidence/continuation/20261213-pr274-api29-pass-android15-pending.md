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
