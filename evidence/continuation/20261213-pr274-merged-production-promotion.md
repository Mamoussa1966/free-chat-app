# Android WebView 404 and updater root-cause resolution — PR #274 merged

Date: 2026-12-13 (UTC)  
Repository: `Mamoussa1966/free-chat-app`  
Production branch: `gitops-v0.4-final`

## Executive result

PR #274 was squash-merged after every required exact-head check passed. Merge commit and verified Production HEAD: `bf9f50fa9c8d7b19222847861306924935f78d9c`. The merged PR head was `ba172c2e00c4684681561151dd7dc970aad28edc`, based on the previous Production HEAD `e3bfd29d1d08476959b8c3771d9dd373fcd222a6`.

The merge is not yet the same as a completed public release. The protected Production CI, Android release build, Android 15 in-place upgrade, catalog verification, and post-release Android 10 PackageInstaller workflow must complete before v1.0.24 and the updater transaction can be declared accepted.

## Root-cause review of relevant merged PRs

This review is scoped to merged PRs touching the Android WebView UI origin, compatibility Worker / update relay, updater signing and PackageInstaller acceptance. It is not a claim to review unrelated PRs in the repository.

- **#202** established the native Streamlit WebView shell and load-error/retry behavior.
- **#205** introduced the foreground in-app updater, including archive signer validation and PackageInstaller session hand-off.
- **#225** introduced the periodic WorkManager updater as a second implementation. This created a logical duplication point: foreground and background code each extracted APK signer metadata independently.
- **#248** added an explicit in-app install tap / user-consent boundary. This remains required; no silent install or consent bypass is introduced.
- **#252** introduced the isolated Worker as a compatibility UI route for Android API 23.
- **#255/#256** strengthened the API 23 Worker WebView / TLS and Streamlit share-auth redirect behavior. These changes are Worker compatibility work, not a reason to use the Worker as the UI origin for modern Android.
- **#257** changed MainActivity so every Android API used the compatibility Worker as the WebView UI origin. This was the confirmed 404 regression: an HTTP 200 from the proxy did not guarantee that React Router accepted that proxied browser origin; the frontend rendered “Unexpected Application Error — 404 Not Found.”
- **#261** moved foreground release metadata and APK transport through the Worker relay while the periodic WorkManager path still used a separate direct-GitHub transport. This was a second logical transport divergence.
- **#262** corrected that transport split by centralizing the foreground/background update relay through AndroidUpdateRelay.
- **#264** corrected a prior API 23 test-harness error: DPAD focus could select CANCEL rather than INSTALL. The accepted flow now detects the visible PackageInstaller INSTALL action from the rendered screen instead of assuming focus order. The previously closed API 23 updater gate remains closed.
- **#266** reconciled the isolated Worker deployment branch with Production as the single source of truth. It corrected a source/deploy-branch divergence; it did not cause the Android React 404 and did not change the API-specific UI routing.
- **#268/#269** addressed the API 23 JavaScript-module compatibility warning: #268's one-shot probe could be lost across redirects; #269 rearms it for the active navigation and rejects stale callbacks.
- **#271** fixed the 404 at its source: API 24+ loads the native Streamlit Community Cloud origin; API 23 retains its compatibility Worker route. Update metadata, APK and checksum remain independently on the Worker relay. Merge SHA: `28835c51a3b945584543d65de4291c0117f1f303`. This is already in Production and the public v1.0.23 release.
- **#272/#273** corrected stale release-version assumptions in catalog acceptance and enabled the narrow Production push-triggered visual check.

No Git textual merge conflict was detected in the reviewed history. The faults were behavioral/architectural: an incorrectly globalized Worker UI origin; two updater signer parsers that could diverge; a foreground/background transport split (later fixed by #262); and several acceptance-harness false positives/false negatives.

## PR #274 implementation

- Added one AndroidUpdateSignatureVerifier shared by foreground AndroidUpdateManager and periodic UpdateCheckWorker.
- On Android P/API 28+, archive parsing requests both modern and legacy signer metadata. Non-empty modern signer metadata is preferred; legacy metadata is fallback only when the modern field is absent/empty.
- Both installed and candidate packages must each have exactly one signer, and the signer values must match. No permissive signature fallback, uninstall/reinstall workaround, TLS bypass, or user-confirmation bypass was added.
- Added privacy-safe PackageInstaller session/status diagnostics (no raw system status text or secrets).
- Strengthened Android 15 acceptance so it requires a real MainActivity window draw and the actual Streamlit app root/main/nonempty content, AI Council document title, and no 404. It also waits for validated Internet and DNS before navigation and uses the known-good Google APIs + KVM emulator configuration.

## Exact PR-head evidence

Exact PR head: `ba172c2e00c4684681561151dd7dc970aad28edc`.

- AI Council CI #49165389664: SUCCESS; push CI #49165387946: SUCCESS.
- Native Streamlit origin #49165389531: SUCCESS.
- Catalog Download Visual #49165389637: SUCCESS.
- Android APK release lint/build/package verification in #49165389651: SUCCESS (disposable CI signer; not distributable).
- Android 15 emulator job in #49165389651: SUCCESS. Artifact #16697757950; SHA-256 `308d7273a92d8259d970a4974ad7dcc3d8c4b622b4b207afd12de5901dd6bd1f`. Evidence records fresh install, validated network, native-host DNS, MainActivity top-resumed, app window drawn, Streamlit DOM PASS, versionCode 24, and successful launch. DOM markers: `streamlitRoot=true;streamlitMain=true;mainContent=true;appTitle=true;notFound=false`. Screenshot was visually inspected: it shows the AI Council Streamlit app, not a black screen or 404.
- Android 10/API29 signer instrumentation #49165389554: SUCCESS; 2 tests passed, zero skips/failures. Artifact #16698330315; SHA-256 `672be94b2797aee21d7280c24632f25bbd03518d33a6e51d8a520996ebbae5ee`. Tests covered archive signer metadata and strict legacy fallback/single-signer policy.

## Merge and Production promotion

PR #274: https://github.com/Mamoussa1966/free-chat-app/pull/274  
Merged by Squash at `bf9f50fa9c8d7b19222847861306924935f78d9c`.  
Production branch was independently reread at that exact SHA.

Immediately after merge, these Production push workflows started on the exact merge SHA:
- Android APK #49166574218 (owner-signed release build, Android 15 emulator and publish gate).
- AI Council CI #49166574240.
- Catalog visual #49166574287.
- HOTFIX164.15 #49166574338.
- HOTFIX164.16 #49166574344.
- HOTFIX164.17 #49166574274.

At this evidence capture, these workflows were still running; v1.0.24 had not yet been published. The public release remained v1.0.23.

## Explicit residual — physical PackageInstaller abort

The owner's earlier handset screenshot proves a PackageInstaller session reached `STATUS_FAILURE_ABORTED`; it does not establish whether Android/user confirmation was cancelled or another platform/session condition caused the abort. Passing the API29 PackageManager signer instrumentation does not prove a PackageInstaller transaction.

PR #274 adds an owner-signed Android 10/API29 in-app update workflow, triggered only after the protected Production Android APK workflow succeeds, or by a manual owner dispatch from Production. It must verify release discovery, download/checksum, shared signer validation, explicit in-app Install tap, Android install-source permission as applicable, rendered PackageInstaller confirmation, callback outcome, installed version, app relaunch, and WorkManager scheduling. This workflow had not started at this evidence capture because the Production APK release workflow was still in progress. Do not declare the physical handset's OEM-specific abort fully attributed until that evidence is reviewed; the emulator is not the physical handset.

## Safety and cost

Strict $0. No paid API/provider calls. No Cloudflare or Worker configuration change, secret/token/permission mutation, billing/account change, DNS/TLS policy change, or user-data mutation occurred in this continuation. API 23, API 26, API 35 and G9 previously closed dispositions remain unchanged. Do not distribute any PR APK signed with disposable CI material; only the protected Production release can use the persistent owner signing key.


---

## POST-PUBLICATION ACCEPTANCE CHECKPOINT — 2026-12-13 21:46Z

### Production release confirmed

Production HEAD remains `bf9f50fa9c8d7b19222847861306924935f78d9c`.

The protected Android Production workflow #49166574218 completed SUCCESS with all three jobs:
- Release lint, signing and package verification #151247379428: SUCCESS.
- Android 15 install/upgrade/launch/DOM acceptance #151248078110: SUCCESS.
- Public GitHub Release publish #151248977853: SUCCESS.

Immutable owner-signed release: [android-v1.0.24](https://github.com/Mamoussa1966/free-chat-app/releases/tag/android-v1.0.24), release ID `480829621`, APK asset `app-debug.apk`, 2,191,088 bytes, SHA-256 `f30a22e8cd5b2ad49c5938058589acc47c0cc7e763b81e83454bce54c206dc57`. Despite the legacy filename, build attestation records RELEASE variant, `debuggable=false`, package `com.mamoussa.aicouncil`, versionName `1.0.24`, versionCode 24, zipalign PASS, and owner certificate SHA-256 `D5CB909317ABA249FA3C64BE5D219E795E9A2288CE5C3345619344279C2E54D8`.

### Android 15 Production in-place upgrade

Production artifact #16698910331; digest `sha256:23a4e54d72791b4d863f5461618e278e9184633606b13a39786d3453d0eadf21`.

The captured emulator result confirms source release v1.0.23 / code 23, in-place update to v1.0.24 / code 24, validated network and native Streamlit host DNS, exact MainActivity top-resumed, app window drawn, actual Streamlit root/main/content DOM acceptance, and successful app relaunch. The WebView DOM marker has `streamlitRoot=true;streamlitMain=true;mainContent=true;appTitle=true;notFound=false`. The screenshot was inspected and shows the application UI, not a black screen or 404.

### Catalog visual acceptance after publication

The immediate push-triggered Catalog workflow #49166574287 failed because it requested the public v1.0.24 APK before the Android release job had published that version (HTTP 404 in the early race). This was a workflow ordering race, not a live catalog defect. The correctly sequenced post-release workflow #49167096721 completed SUCCESS on the exact Production SHA. Artifact #16698512184 digest `sha256:e4782c54a8a5742eeb0b446b89e9f1b51cdcafb1c529160685e2ba2d88a16b49`; user-path artifact #16698228562 digest `sha256:fe8653871bf0df148a19b3e6cb7ad968e65bc7e922bc3ef476251a3efc7cb8b8`. Live download, APK checksum/version/certificate and mobile/short-phone/desktop visual acceptance passed. Tested viewports: 390x844, 360x640 and 1365x900; no horizontal overflow; help/verification details closed by default.

### Legacy API 23 workflow was automatically triggered

An existing active workflow `.github/workflows/android-auto-update-acceptance.yml` still has a `workflow_run` trigger after every successful Production APK publication. Thus run #49167096708 executed automatically; it was not manually started. It tested the released v1.0.23-to-v1.0.24 update and completed SUCCESS. Artifact #16699200608 digest `sha256:b3b047ee78b1aed344062909c81b3670ccc8b07ff5426f71379728efd2fd3e39`. Its result records previous APK checksum validation, explicit in-app Install tap, visible PackageInstaller confirmation, measured INSTALL button tap (not DPAD focus), installed code 24, relaunch PASS and WorkManager job registration PASS. This incidental smoke run does not reopen or change the previously closed API23 compatibility/native-rendering acceptance disposition; the API23 compatibility warning remains the expected fallback. An unrelated unattributed WebView X509Util trust-anchor log is preserved as diagnostic only and is not evidence of updater TLS failure.

### Android 10 / API 29 in-app update end-to-end — still pending

Production-triggered run #49167096692, job #151249053178, is the dedicated API29 test of the exact published v1.0.23 → v1.0.24 owner-signed in-app updater and PackageInstaller flow. At this checkpoint the job remains IN_PROGRESS in its emulator execution step; no result artifact is yet available and job logs return BlobNotFound while the job is active. Therefore no API29 transaction PASS or FAIL is claimed.

This is the relevant AOSP Android 10 PackageInstaller acceptance evidence for the previous physical handset `STATUS_FAILURE_ABORTED` report. Even a passing emulator transaction cannot prove the original OEM handset's exact cause without that handset's PackageInstaller callback/log evidence. The shared signer verifier has already passed its separate API29 PackageManager instrumentation 2/2, but that is not a substitute for this transaction.

### Final scope

The root 404 fix from PR #271 is already in released v1.0.23 and retained in v1.0.24. The PR #274 signer fix is in Production v1.0.24. Strict $0 remains in force. No paid API/provider calls, Cloudflare/Worker account or routing changes, TLS/DNS policy changes, secrets/tokens/permissions, billing/account changes, or user-data changes occurred. Previously closed API23/API26/API35/G9 gate dispositions were not changed. Only the pre-existing API23 post-release workflow ran automatically; it is recorded as an incidental smoke result, not a reopened gate.
