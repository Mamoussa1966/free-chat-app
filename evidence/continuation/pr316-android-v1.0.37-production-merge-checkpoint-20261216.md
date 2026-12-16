# AI Council — PR #316 Production merge checkpoint
Date: 2026-12-16
Repository: `Mamoussa1966/free-chat-app`

## Merge and Production identity
- PR #316: https://github.com/Mamoussa1966/free-chat-app/pull/316 — CLOSED / MERGED using Squash.
- Merge commit: `17af0bf29b70543fd2424293fda1513eb648d7cc`.
- The protected Production branch `gitops-v0.4-final` was re-read after merge and equals the exact merge SHA.
- Android source release target is `1.0.37` / versionCode `37`.
- Official public release remains immutable owner-signed Android `v1.0.36` / versionCode `36` until the post-merge release workflow succeeds.

## Pre-merge evidence retained
- AI Council CI #49773665516: SUCCESS, 1,350 passed / 3 skipped.
- Catalog Download Visual #49773665616: SUCCESS.
- Android Release lint/build/package #49773665492: SUCCESS; obsolete resource absent from APK.
- Android 15 PR job #153339482167: SUCCESS; fresh-install acceptance found the retired Toast absent during cold start and after the refresh tap. This was a PR disposable-signing artifact, not an owner-signed in-place update.
- Android 10/API29 PackageManager archive signer instrumentation #49773665622 / job #153338567460: SUCCESS; `ANDROID_API29_SIGNER_INSTRUMENTATION=PASS`.
- Public Streamlit shell job #153338567791 passed; the deployed Runtime SHA identity job #153338569984 was skipped for the PR event. Hosted Runtime/UI revision remains NOT_PROVEN.

## Post-merge Production workflows at this checkpoint
All runs below were observed on the exact Production merge commit `17af0bf29b70543fd2424293fda1513eb648d7cc` and were still IN_PROGRESS at the checkpoint:
- Android APK / owner-signed build and Android 15 in-place upgrade / release publication: run #49775841463; current build job #153346107833.
- AI Council CI: run #49775841365 / job #153346107981.
- Catalog Download Visual: run #49775841382 / job #153346107997.
- HOTFIX164.15: run #49775841375 / job #153346107486.
- HOTFIX164.16: run #49775841416 / job #153346107839.
- HOTFIX164.17: run #49775841617 / job #153346109207.

The Android production workflow must use the persistent owner signing key, verify certificate continuity, install the preceding owner-signed v1.0.36 package, upgrade it in place to versionCode 37, launch it, and only then create the immutable public v1.0.37 Release. At this checkpoint the owner-signed build, Android 15 in-place upgrade, and public release are NOT YET PROVEN. No public v1.0.37 link should be given yet.

## Physical handset and remaining independent residual
- Owner-confirmed installed package is v1.0.36; the old message remains visible before authentication.
- Android 15 PR evidence is emulator-only. Physical handset confirmation of the owner-signed public v1.0.37 remains pending.
- `live_ui_revision` and exact hosted Streamlit Runtime SHA/source bundle remain NOT_PROVEN; this is independent of the Android Toast fix.

## Cost, safety and mutation record
The authorized source merge changed Production code. No provider API/inference, paid operation, Cloudflare/Worker/DNS/TLS change, secret or permission change, billing action, Production Supabase/Auth/RLS/database write, or user-data mutation occurred. Strict `$0` remains in force. Owner decision `PUBLIC BETA — GO` and G9 `CLOSED_PASS_WITH_RECORDED_RESIDUALS` remain unchanged.
