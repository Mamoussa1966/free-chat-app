# PR #269 Production merge and Android API 23 WebView compatibility checkpoint — 2026-12-13

## Scope and classification

This checkpoint supersedes the earlier Issue #79 comment that described PR #269 as open. PR #269 is now merged. It addresses the native Android shell's compatibility-warning lifecycle across WebView redirects; it does not make Android 6 / API 23 Chrome 44 support JavaScript modules or `globalThis`, and it does not make the modern Streamlit UI render inside that legacy WebView.

## Root cause

PR #268 added a one-shot JavaScript-module capability probe guarded by `webViewModuleSupportCheckStarted`. Each main-frame navigation hid `errorPanel` in `onPageStarted`, but the probe was not re-armed. Redirect/challenge navigation could therefore leave the final Worker page without a visible compatibility warning. A delayed callback from an earlier page could also modify the current page's state.

PR #269 corrects the lifecycle by resetting the probe/block flags for each main-frame navigation, restricting the probe to the configured Worker host, discarding callbacks whose checked URL is no longer the current main-frame URL, and verifying actual native panel/text/browser-button visibility after layout using `isShown()` and non-empty global visible bounds. API 23 acceptance now requires the exact visible warning marker and a screenshot, rather than Activity resume alone.

## PR and Production provenance

- PR: https://github.com/Mamoussa1966/free-chat-app/pull/269
- PR feature head: `33229bc234d5eeb1cec362426dd2d2ad04a8935f`
- PR base: `537883259d3279c0dba70d05a6022aed59c0a325`
- Merge commit / Production HEAD at checkpoint: `78119f9e5e13e7a9938fc51d87d7300d301ea4a6`
- Merged: `2026-12-13T12:58:56Z`
- Merge commit parent is exactly the PR base. No Git merge overwrite/conflict is evidenced in this integration.
- Changed files: `.github/scripts/verify_android_auto_update.py`, `.github/workflows/android-auto-update-acceptance.yml`, `android/app/src/main/java/com/mamoussa/aicouncil/MainActivity.java`, `android/tools/check_android_source.py`, `android/version.properties`, catalog/share landing pages and their tests. No Worker source/configuration, Cloudflare account settings, secrets, permissions, billing, DNS or TLS policy was changed.
- PR reviews: none; unresolved review threads: none.

## Verified CI and build results

Exact PR-head run #49108346926: SUCCESS. Android release lint/signing/package verification job #151062103886: SUCCESS. Android 15 emulator install/upgrade/launch job #151062657247: SUCCESS. Catalog visual acceptance #49108346903: SUCCESS. AI Council CI #49108346916: SUCCESS.

Post-merge Production checks on `78119f9e5e13e7a9938fc51d87d7300d301ea4a6`:
- AI Council CI #49112497397: SUCCESS.
- HOTFIX164.15 #49112497403: SUCCESS.
- HOTFIX164.17 #49112497378: SUCCESS.
- HOTFIX164.16 #49112497440: SUCCESS.
- Production status report #49112580771: SUCCESS.
- Production Android APK workflow #49112497404: IN_PROGRESS at checkpoint. Build/sign/package job #151075297016: SUCCESS; Android 15 in-place upgrade job #151075874359: IN_PROGRESS.
- Production build reports versionCode 22 / versionName 1.0.22 and `OWNER_CERTIFICATE_MATCH=PASS`. Owner signer SHA-256 remains `d5cb909317aba249fa3c64be5d219e795e9a2288ce5c3345619344279c2e54d8`.
- Production artifact #16675791114 SHA-256: `ad9e306805e754d5e0a1a953f643584209d5d2568e9b4c9bf0fbc53f689c5b1c`.
- Public release tag `android-v1.0.22` was not yet present at checkpoint. Publication remains gated on successful Production Android 15 job. Post-release API 23 compatibility-warning acceptance is NOT_YET_RUN.

## Independent API 23 platform diagnostic

PR #267 remains OPEN and diagnostic-only; it is not part of PR #269 and has not been merged. Its API 23 diagnostic run #49099867765 completed the diagnostic workflow successfully, but the report classification is `BLOCKED_UNSUPPORTED_WEBVIEW_MODULES`, not app-content PASS:
- Runtime: API 23, `Chrome/44.0.2403.119`.
- Worker TLS 1.2 handshake, hostname verification and platform certificate trust: PASS.
- Worker `/__compat_health`: PASS.
- Streamlit entrypoint has one `type=module` script; `module_support=0`.
- Worker page does not render the AI Council app room or sign-in form; diagnostic also records `globalThis is not defined`.
- Direct Streamlit upstream control fails with a main-frame SSL error on the separate upstream host. This is not evidence of Worker TLS failure.
- No TLS bypass, custom CA, certificate-validation relaxation, or provider/account change is permitted.

Therefore the native warning/fallback is the safe compatibility behavior on API 23. Full in-WebView rendering on Chrome 44 remains unsupported; the open-browser action is the intended fallback. A separate modernization/compatibility architecture would be needed if full embedded rendering on API 23 is required.

## Closed gates and safety

- Native Android automatic-update acceptance v1.0.19 → v1.0.20 on API 23 remains CLOSED / PASS on its exact Production SHA from the earlier recorded evidence. Do not rerun it as part of this WebView warning task.
- API 26/API 35 and G9 remain closed.
- Strict $0 maintained. No paid API/service, Worker deployment, Cloudflare account mutation, secret/permission/billing/DNS change, TLS bypass or custom CA was performed.
- Remaining task at this checkpoint: wait for Production Android 15 job #151075874359; if the Production APK workflow succeeds and publishes v1.0.22, let its configured `workflow_run` trigger perform the API 23 compatibility-warning acceptance. Do not dispatch or duplicate the run while the pipeline is active. Acceptance must prove visible Arabic warning text, visible open-browser action and screenshot on the final Worker navigation. Do not call the entire AI Council UI functional on API 23.
