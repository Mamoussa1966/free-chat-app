# AI Council — PR #316: Android refresh Toast removal and acceptance update
Date: 2026-12-16
Repository: `Mamoussa1966/free-chat-app`

## Owner-confirmed reproduction
The owner confirmed the installed Android package reports `1.0.36` / versionCode `36`. The exact message `تمت إعادة تحميل الواجهة، لكن تعذر مقارنة بصمة الإصدار السابقة.` remained visible on the physical phone before authentication and before the main room opened. This rules out the simple explanation that the user was still running an older package.

## Source diagnosis at Production HEAD
Production branch `gitops-v0.4-final` was verified at `8696223268bd5680fc221e8159ac15bf1de95745`, the merge commit of PR #315.
- `MainActivity.finishUserInitiatedUiRefresh()` no longer references the retired completion message. Its remaining completion Toast is a distinct genuine-failure notification.
- The obsolete Arabic text and `web_ui_refresh_loaded_unverified` key still existed as an unused Android string resource in `strings.xml`.
- The preceding Android 15 acceptance verified Logcat refresh outcomes but did not inspect the Android accessibility hierarchy for the exact retired text during cold start or following a refresh.
- The current Production source did not contain a Java call site for that resource key. Removing the resource from the next APK eliminates that retired text from the package itself.

## PR #316 — open, not merged
PR: https://github.com/Mamoussa1966/free-chat-app/pull/316
Branch: `fix/android-remove-retired-refresh-toast-20261216`
Head: `6ceced13fa6dd20c16f450a6e8896dedb6f1abf2`
Base: Production SHA `8696223268bd5680fc221e8159ac15bf1de95745`
Target package: Android `1.0.37`, versionCode `37`.

The PR changes 10 files:
- Removes the unused `web_ui_refresh_loaded_unverified` resource.
- Adds source checks against its reappearance in Android Java and resource XML.
- Adds Android UI-hierarchy assertions during cold start and after native refresh.
- Adds an APK resource-table check that blocks packaging while the retired resource key remains.
- Advances Android version metadata and the download/catalog/share-page version references to `1.0.37`.

## Exact PR-head checks
- AI Council CI: run #49773665516 — SUCCESS, `1,350 passed / 3 skipped`.
- Catalog Download Visual: run #49773665616 — SUCCESS.
- Public Streamlit shell: job #153338567791 in run #49773665602 — SUCCESS. The separate deployed-runtime SHA job #153338569984 was SKIPPED because this was a PR event; this is not Runtime identity proof.
- Android release lint/build/package job #153338568145 in run #49773665492 — SUCCESS. The APK resource-table check passed. Because this was a pull-request build, the owner signing secret was not used; the log classified the candidate as `OWNER_CERTIFICATE_MATCH=NOT_APPLICABLE_TO_PULL_REQUEST_DISPOSABLE_KEY`.
- Android 15 emulator job #153339482167 in run #49773665492 — SUCCESS. The workflow event was `pull_request`; `verify_emulator.sh` therefore used its `FRESH_INSTALL` path, not the owner-signed in-place upgrade path used by a Production push. The UI acceptance JSON records:
  - `legacy_refresh_toast_startup = ABSENT`
  - `legacy_refresh_toast_after_refresh = ABSENT`
  - `hosted_chrome_policy = PASS`
  - native UI refresh, horizontal/vertical drag and position persistence = PASS
  - `live_ui_revision = NOT_PROVEN_NOT_PRESENT_IN_LIVE_DOM`
- Android 10/API29 PackageManager archive-signer instrumentation: run #49773665622 / job #153338567460 — SUCCESS, `ANDROID_API29_SIGNER_INSTRUMENTATION=PASS`; artifact #16987786323.
- The public GitHub Release job #153341692356 in the Android workflow was SKIPPED on the PR event. No public `v1.0.37` release was created.

## Production and release boundary
At this checkpoint:
- PR #316 remains OPEN / unmerged.
- Production `gitops-v0.4-final` remains `8696223268bd5680fc221e8159ac15bf1de95745`.
- The official public owner-signed Android release remains `v1.0.36` / versionCode 36. The PR APK is a disposable test candidate and must not be distributed or installed over the owner's production APK.
- The Android 15 result proves the target text was absent from the cleanly installed PR test build at startup and after refresh. It is emulator evidence, not physical-handset confirmation.
- The independent hosted Streamlit Runtime SHA/UI revision remains NOT_PROVEN; no inference is drawn from the PR public-shell test.

## Cost, safety and mutation record
Strict `$0`. No provider API/inference, paid operation, Cloudflare/Worker/DNS/TLS change, secret or permission change, billing action, Production Supabase/Auth/RLS/database write, or user-data mutation occurred. No Production branch write, PR merge, or public release occurred. Owner decision `PUBLIC BETA — GO` and G9 `CLOSED_PASS_WITH_RECORDED_RESIDUALS` remain unchanged.

## Next controlled gate
Before any Production merge or public release, obtain the required explicit merge authorization and confirm all protected-branch checks. The Production Android workflow must then build with the persistent owner signing key, verify certificate continuity, and complete its Production Android 15 in-place upgrade from v1.0.36 to v1.0.37 before automatic public Release publication. The owner must subsequently confirm whether the physical handset no longer shows the retired message. No screenshots are requested at this stage.
