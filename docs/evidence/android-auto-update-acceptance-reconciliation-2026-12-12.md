# Android automatic-update acceptance — result reconciliation (2026-12-12)

Production source under test: `8996bd12db2fc9de98e265f5302b3e6d0eaaa4bd` (protected branch `gitops-v0.4-final`).
Workflow: [Android Automatic Update Acceptance #48888529625](https://github.com/Mamoussa1966/free-chat-app/actions/runs/48888529625).

## Current matrix — exact run

| Android API | Result | Evidence |
|---|---|---|
| API 23 | **BLOCKED_PLATFORM_TLS_TRUST_ANCHOR** | Emulator TCG booted; v1.0.16 installed; MainActivity launched. WebView rejected the hosted AI Council page with `Trust anchor for certification path not found`; no PackageInstaller activity opened within 60 seconds. Artifact [#16576400675](https://github.com/Mamoussa1966/free-chat-app/actions/runs/48888529625/artifacts/16576400675). |
| API 26 | **FAIL — emulator install timeout (harness)** | Emulator TCG booted (165,421 ms); updater script started; installing previous v1.0.16 APK with `adb install --no-streaming` exceeded the script's 120-second command timeout. The app acceptance script did not reach functional update assertions. This is not evidence of an app updater defect. Artifact [#16575249562](https://github.com/Mamoussa1966/free-chat-app/actions/runs/48888529625/artifacts/16575249562), SHA-256 `45aaf1a28f0ebb5ecdbecef5604b716f5d7ec334c402ff57c98092a89e2930ac`. |
| API 35 | **PASS** | Full v1.0.16 → v1.0.17 automatic-update acceptance completed successfully, including installer confirmation, versionCode 17 verification, relaunch and WorkManager periodic scheduling. Artifact [#16575550938](https://github.com/Mamoussa1966/free-chat-app/actions/runs/48888529625/artifacts/16575550938), SHA-256 `567b559b0fff176ea40d8c6b73bbddc7f57b59583c5b265f2d95b46cc6dc68fa`. |

## Reuse of previously merged fixes — do not recreate them

- PR #236 (`425b770`) corrected emulator readiness and API 23 TLS classification.
- PR #237 (`7ac8caf`) restored a WebView-capable API 26 emulator image.
- PR #238 (`7cd7072`) hardened API 35 app launch acceptance.
- PR #240 (`576a451`) enabled KVM for API 35.
- PR #241 (`d9b559d`) scoped the then-repair push matrix.
- PR #242 (`5d19781`) recognized WorkManager scheduler initialization on API 35.
- PR #243 (`588a890`) added an isolated API 23 system trust-store / hostname-verification probe. Its successful workers.dev TLS probe is a separate test scope; it does **not** prove that the legacy Android 6 WebView trusts the certificate chain of the hosted AI Council page. The current API 23 WebView residual therefore remains distinct and must not be called fixed by the workers.dev probe.
- PR #249 (`8996bd1`) repaired the missing `ANDROID_I_WANT_MY_TCG=yes` opt-in for no-KVM API 23/26 emulator jobs and restored the full three-level matrix. Current run proves the TCG emulator startup issue is resolved: API 23 and API 26 both booted far enough to execute their acceptance script; API 35 remained on KVM and passed.

## Next bounded engineering actions

1. API 26: investigate a CI-harness-only increase to the 120-second ADB APK-install timeout (the exact failure is the timeout, after the emulator has booted). Keep the app, APK and signer unchanged.
2. API 23: preserve `BLOCKED_PLATFORM_TLS_TRUST_ANCHOR`. Any resolution must be a legitimate, verifiable CA-chain/trust-store correction; no permissive TrustManager, hostname-verifier bypass, custom unverified CA, or false PASS.
3. Do not rerun API 35 absent a source/configuration change. Its exact Production result is PASS.

## Release and safety

- Immutable Android `v1.0.17` remains unchanged.
- No app source, APK, signer, TLS validation policy, secrets, permissions, Cloudflare/Supabase settings, billing, account settings, or user data were changed by this evidence reconciliation.
- Strict $0 preserved; no paid runners, providers or APIs.
- Owner release decision remains **PUBLIC BETA — GO**, distinct from technical evidence: API 35 PASS, API 26 harness failure, API 23 blocked by the platform WebView trust anchor.
- Governing Baseline branch: `evidence/acceptance/20261202-1a9af6d-live-gate-review`. This addendum supplements its 2026-12-12 PR #249 merge checkpoint.
