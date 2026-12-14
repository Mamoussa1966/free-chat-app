# AI Council — PR #291 and Android v1.0.26 production closeout

**Date:** 2026-12-14 (Asia/Riyadh)  
**Production branch:** `gitops-v0.4-final`  
**Production HEAD:** `8a9c39ad153bb9245b452691934f11d3a9b78f90`

## Root cause

The owner reported that the old main UI remained visible on Android v1.0.25 after a background interval exceeding 15 seconds. Review of the merged PR sequence confirmed that PR #225's `onResume()` checked APK updates but did not refresh an already-loaded WebView document; PR #257's Worker-origin/404 regression was separate and had already been corrected by PR #271. PRs #277/#281 updated the hosted Streamlit UI but did not force an existing WebView to fetch the new document. PR #288 added a refresh path, but its safety JavaScript treated an empty focused composer as unsent content, counted any audio/video `src` as active even when paused, and treated a transient null/undefined JavaScript probe as a permanent skip.

The supplied PID 245 / process start time 02:49:25 AST did not by itself prove stale Python code: Streamlit may rerun the app script in the same long-lived Python process. Process birth and script execution are distinct. Runtime Match=True proved checkout identity, not the last script execution time.

## PR #291 fix and merge

- PR: https://github.com/Mamoussa1966/free-chat-app/pull/291
- Feature head: `d39ab29425e8447318c0d447cfd8b6cef1c30c16`
- Squash merge / Production HEAD: `8a9c39ad153bb9245b452691934f11d3a9b78f90`

Corrections: empty focused composer no longer blocks a safe refresh; paused saved media no longer counts as active; active playback/live streams, drafts, selected files and pending voice capture/preview remain protected; a transient WebView JavaScript-not-ready result is retried up to eight times at 350 ms; origin/foreground checks remain enforced; cookies, DOM storage and TLS validation are retained. The advanced runtime identity now records `app_script_execution_started_at_utc` on each authenticated `run_app()` execution, independently of Linux process birth. Android is versionCode 26 / v1.0.26. Catalog, download and share links were updated.

`requirements.txt` and dependency versions were unchanged.

## Exact-head acceptance

Feature head `d39ab29425e8447318c0d447cfd8b6cef1c30c16`:
- AI Council CI: **1,337 passed / 3 skipped** (PR run #49323925071 and push run #49323910500 SUCCESS).
- Mobile UI/Auth/restore/account switching #49323925048 SUCCESS.
- Voice #49323925151 SUCCESS.
- Catalog visual #49323925172 SUCCESS.
- Isolated local Supabase RLS #49323925149 SUCCESS; local stack stopped.
- Public Streamlit shell #49323924906 SUCCESS. Its anonymous runtime-identity subjob was skipped/does not establish the authenticated owner's live Python runtime SHA.
- Android PR release build and Android 15 WebView lifecycle acceptance #49323924957 SUCCESS. PR artifact used a disposable signer and was not distributable.

## Owner-signed Production v1.0.26 release

Production Android workflow #49325610611: SUCCESS. Build job #151780492858 used the persistent owner signing key; `OWNER_CERTIFICATE_MATCH=PASS`, non-debuggable Release, zipalign and checksum checks passed.
- Certificate SHA-256: `d5cb909317aba249fa3c64be5d219e795e9a2288ce5c3345619344279c2e54d8`
- Package: `com.mamoussa.aicouncil`; versionCode 26; versionName 1.0.26
- APK size: 2,193,448 bytes
- APK SHA-256: `c43f4630e4cb7bcdc21b8e399f3eea114b1c9ba04399d8bc63149be7c4e7bf15`
- Immutable release: https://github.com/Mamoussa1966/free-chat-app/releases/tag/android-v1.0.26
- Direct APK: https://github.com/Mamoussa1966/free-chat-app/releases/download/android-v1.0.26/app-debug.apk
- Checksum: https://github.com/Mamoussa1966/free-chat-app/releases/download/android-v1.0.26/app-debug.apk.sha256
- Published: `2026-12-14T15:49:04Z`; target commit `8a9c39ad153bb9245b452691934f11d3a9b78f90`.

## Production Android 15 acceptance

Production emulator job #151781746226 in workflow #49325610611: SUCCESS. It installed owner-signed v1.0.25, upgraded in place to owner-signed v1.0.26 (`adb install -r`, Success), confirmed versionCode 26, launched/drew MainActivity, passed the Streamlit DOM check, then exercised HOME/background/resume. `WEBVIEW_FOREGROUND_REFRESH=PASS`, `WEBVIEW_FRESH_NETWORK_LOAD=PASS`, `STREAMLIT_DOM_ACCEPTANCE=PASS`, `APK_INSTALL=PASS`, and periodic update work registered. Evidence artifact #16774797962; SHA-256 `f666eb9beacb85866201b3128846c0043dc08f2e53e0df62598d5cc5ccdd2529` (expires 2026-12-28).

The emulator followed the unauthenticated Streamlit host path. This verifies owner-signed package upgrade and WebView refresh/Streamlit shell DOM, not the owner's authenticated main-room display on the physical phone.

## Post-publication and remaining boundary

Post-release Catalog Download Visual Acceptance #49326626865: SUCCESS. It downloaded the public APK and validated its digest, owner certificate, live download button and Android share fallback. Artifact #16774374428 digest `sha256:15bf6533bda68325547a3e417f80ae8d00986ff1b426bc4fe46d9b41689bb43e`.

At the time of this record, Android Automatic Update Acceptance #49326626691, Android API 29 PackageInstaller E2E #49326626647, and anonymous live Streamlit runtime identity acceptance #49325610210 were still running. Do not label them PASS until their terminal evidence is inspected. An anonymous Streamlit hosting-login boundary can leave runtime identity `NOT_PROVEN`; that is not evidence of an owner-session failure or source mismatch.

The owner reported v1.0.25 on the physical phone. The phone is not remotely controlled by this session. The remaining owner-side action is to install v1.0.26 over v1.0.25 using Android's normal update confirmation (no uninstall or data clear), then confirm the authenticated main UI. If it still appears old, use the new in-app advanced report once to compare `app_script_execution_started_at_utc`, `observed_git_commit_sha`, `source_bundle_sha256`, `source_bundle_complete`, and `runtime_commit_display_matches_attestation`. Do not repeat prior screenshots, old runtime fields, CI/emulator tests, or Cloudflare steps.

## Safety

Strict $0. No paid APIs/providers/browser automation, inference, Cloudflare/Worker or Streamlit access-policy changes, production DB/Auth/RLS writes, secrets, permissions, billing, DNS/TLS or user-data changes. `PUBLIC BETA — GO` and G9 `CLOSED — PASS WITH RECORDED RESIDUALS` remain unchanged; no API23/API26/API35 or G9 gate was reopened.
