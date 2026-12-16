# AI Council — PR #316 final Android v1.0.37 Production release acceptance

Date: 2026-12-16  
Repository: `Mamoussa1966/free-chat-app`  
Evidence branch: `evidence/acceptance/20261216-pr314-runtime-dom-closure`  
Production branch: `gitops-v0.4-final`

## Result

**PASS — owner-signed Android v1.0.37 was published publicly after the Production Android 15 in-place upgrade and UI acceptance passed.** This report supersedes the earlier checkpoint that still showed Android 15 as in progress.

## Production source identity

- PR #316: CLOSED / MERGED (Squash).
- Merge SHA: `17af0bf29b70543fd2424293fda1513eb648d7cc`.
- GitHub branch-ref read confirms `gitops-v0.4-final` points to the same SHA.
- PR #316 reviews and inline review threads: none recorded at inspection.
- No changes were made to Production source after this merge for this evidence closure.

## Owner-signed APK build

Production Android workflow: [run #49775841463](https://github.com/Mamoussa1966/free-chat-app/actions/runs/49775841463)  
Build job: `153346107833` — SUCCESS.

- Package: `com.mamoussa.aicouncil`.
- Version name / code: `1.0.37` / `37`.
- Build variant: `RELEASE`; `APK_DEBUGGABLE=false`.
- Persistent owner signing key: available.
- `OWNER_CERTIFICATE_MATCH=PASS`.
- Owner certificate SHA-256: `D5CB909317ABA249FA3C64BE5D219E795E9A2288CE5C3345619344279C2E54D8`.
- Legacy Toast string resource in the APK: `ABSENT`.
- APK SHA-256: `155908540222e4cd78f48763bd952e479ac6a749e8f7732fae189fce2ad09840`.
- Build artifact: #16987516512 (`ai-council-android-289`), 2,425,682 bytes; archive SHA-256 `281ee1fd0ec56b2c4e7a881f55c69c243b0f8e66412ff72209d6107d170fb63d`.

The public release keeps the historical asset filename `app-debug.apk` for updater compatibility. The exact build attestation and `apk-badging` checks establish that this is the non-debuggable Gradle Release variant, not a debug build.

## Production Android 15 in-place upgrade — PASS

Android emulator job: `153347255683` — SUCCESS, under Production run #49775841463.

The job log records the previously published owner-signed v1.0.36 APK checksum as valid, installs that package and observes `versionCode=36`, then applies the v1.0.37 Release APK as an update (`Performing Push Install` / `Success`). The installed package is subsequently observed at `versionCode=37`; the flow does not use the PR's disposable signing key or a fresh-install-only shortcut.

The live UI acceptance payload records:

- `status=PASS`.
- `legacy_refresh_toast_startup=ABSENT`.
- `legacy_refresh_toast_after_refresh=ABSENT`.
- `ANDROID_LEGACY_REFRESH_TOAST=ABSENT`.
- `hosted_chrome_policy=PASS`.
- Native UI refresh, horizontal drag, vertical drag and position persistence: PASS.

Android emulator evidence artifact: #16988716018 (`android-emulator-acceptance-17af0bf29b70543fd2424293fda1513eb648d7cc-1`), 3,247,073 bytes.

This proves the release-candidate behavior on the Production Android 15 emulator after the signed in-place upgrade. It is not physical-handset evidence.

## Post-merge Production checks

All are bound to merge SHA `17af0bf29b70543fd2424293fda1513eb648d7cc` and completed SUCCESS:

- AI Council CI: [run #49775841365](https://github.com/Mamoussa1966/free-chat-app/actions/runs/49775841365).
- Catalog Download Visual: [run #49775841382](https://github.com/Mamoussa1966/free-chat-app/actions/runs/49775841382).
- HOTFIX164.15: [run #49775841375](https://github.com/Mamoussa1966/free-chat-app/actions/runs/49775841375).
- HOTFIX164.16: [run #49775841416](https://github.com/Mamoussa1966/free-chat-app/actions/runs/49775841416).
- HOTFIX164.17: [run #49775841617](https://github.com/Mamoussa1966/free-chat-app/actions/runs/49775841617).

The exact PR-head CI result was 1,350 passed / 3 skipped (`#49773665516`); the separate post-merge CI run above is also SUCCESS.

## Public GitHub Release

GitHub confirms the latest release is the non-draft, non-prerelease release:

- Tag: `android-v1.0.37`.
- Release ID: `484627695`.
- Published: `2026-12-16T10:37:32Z`.
- Release page: https://github.com/Mamoussa1966/free-chat-app/releases/tag/android-v1.0.37
- APK asset ID: `889955171`, filename `app-debug.apk`, size 2,207,934 bytes.
- APK asset SHA-256: `155908540222e4cd78f48763bd952e479ac6a749e8f7732fae189fce2ad09840` (matches the owner-signed build).
- Checksum asset ID: `889955185`, filename `app-debug.apk.sha256`.
- Icon asset ID: `889955187`, filename `ai_council_icon_512.png`.

Direct downloads:
- APK: https://github.com/Mamoussa1966/free-chat-app/releases/download/android-v1.0.37/app-debug.apk
- SHA-256: https://github.com/Mamoussa1966/free-chat-app/releases/download/android-v1.0.37/app-debug.apk.sha256
- App icon: https://github.com/Mamoussa1966/free-chat-app/releases/download/android-v1.0.37/ai_council_icon_512.png

## Remaining owner confirmation and scope boundaries

- The owner's last handset report was v1.0.36 with the retired message still visible. No new physical-phone observation is available after publication. The owner should install the official v1.0.37 package and confirm whether the old message is gone. A same-certificate update is intended; uninstalling or clearing app data is not required.
- Do not send or install any PR-only APK. Only the public Release asset above is distributable.
- Hosted Streamlit Runtime SHA / source-bundle / live UI revision remains a separate `NOT_PROVEN` residual. The Android release does not resolve it.
- Cloudflare account-wide Free-plan / zero-cost evidence remains `PARTIAL_UNVERIFIED`; the release does not change that classification and does not reopen G9. Do not infer zero Cloudflare charges from this Android workflow.
- Owner release decision `PUBLIC BETA — GO` remains separate from technical evidence. G9 remains `CLOSED — PASS WITH RECORDED RESIDUALS`.
- Strict `$0` was preserved. No provider inference/API call, paid operation, Cloudflare/Worker/account mutation, DNS/TLS, secret, permission, billing, Production Auth/RLS/database or user-data mutation occurred. No workflow was dispatched or rerun during this verification.

## Provenance

This report is based on read-only GitHub PR, branch-ref, release, artifact, workflow-run, job-state and job-log inspection on 2026-12-16. No Production or account mutation was performed.
