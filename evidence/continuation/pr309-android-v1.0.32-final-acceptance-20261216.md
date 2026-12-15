# AI Council — PR #309 and Android v1.0.32 Production Acceptance

**Acceptance date:** 2026-12-15 UTC  
**Production branch:** `gitops-v0.4-final`  
**Production HEAD:** `577f59ab128d4e655e741ad55dde864bf8a8dbbc`

## Final outcome

PR #309 was squash-merged successfully. It corrects the Android emulator acceptance harness so the background interval is measured from the actual `MAIN_ACTIVITY_ON_PAUSE` lifecycle event, rather than from asynchronous `KEYCODE_HOME` dispatch. The change is test-only and modifies exactly:

- `android/tools/verify_emulator.sh`
- `tests/test_android_update_contract.py`

It does not alter Android application runtime behavior, the WebView refresh threshold, APK signing behavior, provider behavior, production secrets, permissions, billing, Cloudflare settings, DNS/TLS, Auth/RLS, database state, or user data.

The previously observed v1.0.32 emulator failure had a measured pause duration of 14.951 seconds against the app's intentional 15-second refresh threshold. The corrected harness now waits for the actual pause event, then 20 seconds, leaving a five-second margin. The PR-head Android 15 and Android 10 signer gates both passed before merge.

## PR #309 exact-head acceptance

- PR: https://github.com/Mamoussa1966/free-chat-app/pull/309
- PR head: `3973e54a28000ad0f1a4a47dd4b4f37e36835734`
- Exact base Production HEAD before merge: `0cd3fa3ddf971f2afd8ede2f416d777edf73c008`
- AI Council CI run #49644573024: SUCCESS.
- Android 15 emulator job #152901336816: SUCCESS; artifact #16930410782, digest `sha256:86390454b9e57d7ba3ae82f037776d0eb438d28c1405ec35cb6ba6793ae4b036`.
- Android 10/API29 PackageManager signer job #152900341875: SUCCESS. Log marker `ANDROID_API29_SIGNER_INSTRUMENTATION=PASS`; 10 instrumentation tests completed, 0 skipped, 0 failed. Artifact #16930735518, digest `sha256:09e6749917d4cc2b5df87047f03c75bbcb30e1eb2d2ae6976288d82334d375b1`.
- The PR Release job was skipped as expected for a pull-request event; no PR-side public release was claimed.

## Production merge and post-merge checks

- Squash merge commit: `577f59ab128d4e655e741ad55dde864bf8a8dbbc`.
- Merge time: `2026-12-15T21:01:07Z`.
- Production branch was independently re-read at the exact merge SHA.
- Production AI Council CI #49646353716: SUCCESS.
- Production HOTFIX164.15 #49646353821: SUCCESS.
- Production HOTFIX164.16 #49646353816: SUCCESS.
- Production HOTFIX164.17 #49646353791: SUCCESS.
- Supabase Preview check on the merge SHA: SUCCESS.
- Official Cloudflare Workers Builds check for `ai-council-cloudflare-canary` on the merge SHA: SUCCESS. This is a build check only; it is not evidence of Cloudflare account plan, billable usage, zero cost, or a configuration mutation.
- Production status report #49646565398: workflow SUCCESS; `current_commit_ci_status=PASS`, `provider_api_calls=0`, `repository_mutations=0`. Its overall report status was WARN because its recent-failure list included earlier failures on the preceding SHA `0cd3fa3...`; those historical failures were not assigned to the merge SHA.

## Android v1.0.32 Production build and emulator acceptance

Production Android workflow: https://github.com/Mamoussa1966/free-chat-app/actions/runs/49646353834 — SUCCESS.

- Build/signing job #152906771483: SUCCESS.
- APK package: `com.mamoussa.aicouncil`.
- Version: `1.0.32`, versionCode `32`, minimum Android API 23.
- Build variant: Gradle Release; `APK_VARIANT=RELEASE`, `APK_DEBUGGABLE=false`.
- Owner's persistent signing key: AVAILABLE.
- `OWNER_CERTIFICATE_MATCH=PASS`.
- Owner certificate SHA-256: `D5CB909317ABA249FA3C64BE5D219E795E9A2288CE5C3345619344279C2E54D8`.
- APK SHA-256: `69a49b09f7a5b7e05b610edfd7cbbe13005f86ee67dadb62353402db3f3c8e5b`.
- Build artifact #16930102611, size 2,423,022 bytes, digest `sha256:39a026e5970f57e5384ebbe7a27b1e26ec55f77aaf64afd6131901561845e08a`.

Production Android 15 emulator job #152908189914: SUCCESS. Artifact #16930517743, size 4,238,786 bytes, digest `sha256:7d7ba2960c676372d8cd8434c63826687e6dab143ed2c28c2cca4aa495fdc919`.

The emulator artifact's `emulator-result.txt` records:

- `IN_PLACE_UPDATE=android-v1.0.31_TO_android-v1.0.32_PASS`
- `ANDROID_NETWORK_VALIDATED=PASS`
- `STREAMLIT_HOST_DNS_RESOLUTION=PASS`
- `ANDROID_MAIN_ACTIVITY_TOP_RESUMED=PASS`
- `ANDROID_APP_WINDOW_DRAWN=PASS`
- `STREAMLIT_DOM_ACCEPTANCE=PASS`
- `ANDROID_NATIVE_UI_REFRESH=PASS`
- `ANDROID_BACKGROUND_PAUSE_CONFIRMED=PASS`
- `WEBVIEW_FOREGROUND_REFRESH=PASS`
- `WEBVIEW_FRESH_NETWORK_LOAD=PASS`
- `BACKGROUND_PERIODIC_UPDATE_WORK=REGISTERED`
- `APK_INSTALL=PASS`
- `MAIN_ACTIVITY_RESUMED=PASS`

The actual lifecycle log confirms `MAIN_ACTIVITY_ON_PAUSE`, then `MAIN_ACTIVITY_ON_RESUME`; `WEBVIEW_FOREGROUND_REFRESH=STARTED`; `WEBVIEW_FRESH_NETWORK_LOAD=COMPLETE`; and Streamlit DOM acceptance passed on attempt 3. The native `تحديث التطبيق` button was also found enabled and clickable, and its acceptance record reported PASS.

## Public Android release

The production workflow's publish job #152910456217 completed SUCCESS only after build and Android 15 emulator success.

- Release: https://github.com/Mamoussa1966/free-chat-app/releases/tag/android-v1.0.32
- Tag: `android-v1.0.32`
- Published: `2026-12-15T21:06:29Z`
- Release is public, non-draft, non-prerelease.
- APK asset: `app-debug.apk` (legacy filename intentionally retained for older updater clients); 2,205,315 bytes; asset digest `sha256:69a49b09f7a5b7e05b610edfd7cbbe13005f86ee67dadb62353402db3f3c8e5b`.
- Checksum asset: `app-debug.apk.sha256`; 80 bytes; asset digest `sha256:268ed858f7a5d4e22c6771931f23eed49f8df118766dc43c150509cf8020269a`.
- Icon asset: `ai_council_icon_512.png`; 200,245 bytes; asset digest `sha256:02dd9e882282cb944ac00c2095a59f622b044f2edaf056c2d29e9a43f8eee3ee`.

This is a free GitHub release, not a Google Play listing. The published APK digest matches the production build log and release asset metadata.

## Remaining independent residuals and scope

- The Production Live Runtime Identity workflow was not triggered by PR #309 because its push path filter excludes the test-only changed files. The prior Production identity failure on SHA `0cd3fa3...` therefore remains a separate `NOT_PROVEN` residual. No new Production Streamlit runtime SHA/PID/source-bundle PASS is claimed, and the PR public-shell check is not substituted for it.
- Cloudflare's official Workers Builds check passed for this commit, but the previously recorded Cloudflare account plan, billing/usage, account-wide Workers AI usage, Observability usage, and Log Explorer status remain unverified. No Cloudflare setting, route, traffic split, account scope, or billing plan was changed.
- Strict $0: no paid service, paid provider API call, provider inference, secret update, permission change, billing mutation, or user-data/database write was performed for this acceptance.