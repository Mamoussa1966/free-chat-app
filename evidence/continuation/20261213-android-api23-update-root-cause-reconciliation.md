# Android API 23 automatic-update root-cause reconciliation — 2026-12-13

## Scope and authority

- Protected Production branch: `gitops-v0.4-final`.
- Production HEAD after merged PR #262: `8bf906668da930908507718617d35c145e015f0f`.
- Owner release decision remains `PUBLIC BETA — GO`; G9 remains `CLOSED_PASS_WITH_RECORDED_RESIDUALS`.
- Strict $0. No paid APIs/providers, no TLS bypass, no changes to secrets, billing, permissions, Worker settings, DNS, or user data.

## Relevant merged PR history reviewed

| PR | Merge SHA | Relevant scope and finding |
|---|---|---|
| #225 | `5d7419fde0cfc965b2aae6861fa83bf2ac30d5c7` | Initial foreground automatic download and verified APK update flow. |
| #230 | `45739e6dda1137da2a9ddb3f07bd4651c14bf4e0` | Added periodic WorkManager updates. Its background transport initially differed from the later foreground Worker relay. |
| #248 | `4fa2846342cbb46878e4a9c65d01e5f7e88fd913` | Enforced explicit in-app install tap and Android PackageInstaller confirmation; staging alone is not consent. |
| #249 | `8996bd12db2fc9de98e265f5302b3e6d0eaaa4bd` | Fixed API 23/26 TCG emulator startup by setting `ANDROID_I_WANT_MY_TCG=yes` for no-KVM jobs. This is runner setup, not app transport. |
| #252 | `0691b876bcf01bffc5fa5769cb8c94ded7c68bfd` | Added isolated Streamlit compatibility Worker. |
| #255 | `0bb5e67f9b2151428e9bb8684f9afced18efc5c6` | Added API 23 Worker TLS/WebView probe. It proves the Worker host TLS scope only; it does not prove that the upstream Streamlit app is publicly reachable or renders. |
| #256 | `cf7cd4f65ffe260cac379574f4acdd04f0ae27e7` | Proxies Streamlit share-auth redirects/cookies through the Worker. The upstream login gate remains authoritative. |
| #257 | `a664f9119b32164321043da5e03a05592438e851` | Routes Android MainActivity through the Worker and prepares v1.0.18. |
| #258 | `39d231230af36378fc1a83934a0387371fc07433` | Moves updater acceptance after APK publication; intermediate workflow configuration was normalized by #259. |
| #259 | `3c673acd85bada841d599479034158f1a864ab62` | Makes API 23 the only active updater acceptance row; API 26/API 35 remain closed. |
| #261 | `32ba2d0f5e126b98305fa7f51aff611176233917` | Moves the foreground native updater to the Worker relay and creates v1.0.19 as the one-time bootstrap. Background periodic transport was still divergent at this point. |
| #262 | `8bf906668da930908507718617d35c145e015f0f` | Unifies foreground and periodic transport through `AndroidUpdateRelay`, prepares and publishes v1.0.20, and adds API 23 evidence hooks. |

The relevant merge ancestry is intact: PR #255's merge commit has PR #256's merge commit as its parent; PRs #257→#258→#259→#261→#262 are sequential. No Git merge overwrite/conflict was found in this chain. The material conflict was logical: after #261, foreground and periodic update paths used different transports until #262 unified them.

## Confirmed API 23 false-negative in Production acceptance

- Production API 23 run: [#49028797608](https://github.com/Mamoussa1966/free-chat-app/actions/runs/49028797608).
- Evidence artifact: [#16640405983](https://github.com/Mamoussa1966/free-chat-app/actions/runs/49028797608/artifacts/16640405983).
- Installed source was v1.0.19; target release was v1.0.20.
- The source APK v1.0.19 predates the target-only `UPDATE_STAGED` and `UPDATE_INSTALL_BUTTON_TAPPED` log markers introduced for v1.0.20. The harness incorrectly waited for those markers from the old source APK, then classified the run as blocked even though its captured final screenshot visibly showed the ready-to-install banner and the native Install update button.
- The screenshot is 1080×1920. The PR #264 pixel detector was independently checked against that exact artifact: 21,978 matching neutral-grey pixels; detected button bounds `[794, 1662, 1037, 1757]`. This confirms the detector finds the actual visible button in the retained screenshot.
- The harness also treated un-attributed Chromium/WebView `X509Util` logcat warnings as a native updater TLS failure. Those warnings do not identify the URL or client path and are not evidence that the fixed-host `HttpsURLConnection` used by `AndroidUpdateRelay` failed.
- Reclassification of the old run: the download/stage state is supported by the screenshot; the old run did not prove the button tap, PackageInstaller hand-off, user confirmation, or final installed versionCode 20. Therefore it is a harness false-negative for staging, not a completed API 23 update acceptance.

## Separate hosted WebView root issue

- Read-only diagnostic run: [#49036955862](https://github.com/Mamoussa1966/free-chat-app/actions/runs/49036955862).
- The Worker local health endpoint `/__compat_health` returned HTTP 200, while Worker root `/` redirected HTTP 303 to Streamlit `/-/login` in a redirect loop. The direct Streamlit root and `/_stcore/health` also returned HTTP 303 to login.
- This explains the blank WebView independently of the native update relay. The Worker can serve `/__updates/releases` and `/__updates/assets/...` while the upstream app page remains login-gated.
- No Streamlit visibility/privacy or account permission was changed. Do not claim the hosted UI is fixed by the updater PR.

## Current bounded repair

- PR #263 was closed unmerged as a competing fixed-coordinate tap implementation.
- PR #264 is the selected harness-only repair: [PR #264](https://github.com/Mamoussa1966/free-chat-app/pull/264), current head `67843f32d770bd3c0df089e71c224e94468fc0f8`, based on Production `8bf906668da930908507718617d35c145e015f0f`.
- It changes only the API 23 acceptance script, its workflow, and contract tests. It detects the visible native button from screenshot pixels, taps its measured bounds, treats WebView TLS warnings as diagnostics only, and requires PackageInstaller to become foreground only after a real tap. A guard rejects PackageInstaller appearing before that tap.
- Exact-head CI run [#49038498716](https://github.com/Mamoussa1966/free-chat-app/actions/runs/49038498716): SUCCESS. No review submissions or unresolved review threads.
- Candidate API 23 acceptance run [#49038502269](https://github.com/Mamoussa1966/free-chat-app/actions/runs/49038502269): IN_PROGRESS at this checkpoint. Do not call API 23 automatic-update acceptance PASS until the run proves: explicit button tap, PackageInstaller hand-off, Android confirmation, installed versionCode 20, and relaunch.
- Older candidate runs #49038222776 and #49038480806 belong to superseded PR heads; #49038502269 is the selected current-head run.

## Published release evidence

- Immutable GitHub releases `android-v1.0.19` and `android-v1.0.20` exist.
- Owner signing certificate SHA-256: `d5cb909317aba249fa3c64be5d219e795e9a2288ce5c3345619344279c2e54d8`.
- v1.0.19 APK SHA-256: `20eda0fd1ebf5c7d68e9dd801255dc478023c8b43752c3e6bf3eea1397fc400c`.
- v1.0.20 APK SHA-256: `d7b80f35658de66c2443faea59d622d593bf945f35963a196f1b13fccec9fac5`.
- Production Android release workflow [#49027687941](https://github.com/Mamoussa1966/free-chat-app/actions/runs/49027687941) passed owner-signature verification and Android 15 in-place install/upgrade. This is not a substitute for API 23 in-app acceptance.

## Disposition

- Production remains at `8bf906668da930908507718617d35c145e015f0f`; PR #264 has not been merged.
- API 23 acceptance remains pending. Merge PR #264 only after the selected API 23 run is conclusive and all required checks pass; then verify the Production-triggered API 23 acceptance on the merge SHA.
- API 26/API 35 gates remain closed. G9 and owner `PUBLIC BETA — GO` remain unchanged.
- No TLS bypass, paid API/provider, Worker deployment/configuration change, secret, permission, billing, DNS, or Production app-code change was made in this reconciliation.


---

## Final outcome addendum — 2026-12-13 (supersedes the pending disposition above)

### Selected API 23 repair merged

- PR [#264](https://github.com/Mamoussa1966/free-chat-app/pull/264) is now **CLOSED / MERGED**. Exact feature head: `73e071892a746c36d645e00a93046475b5f35ada`; merge commit: `ad22ffe86b98c9f668dd4605bd8f964a6cafc2dd`; merged at `2026-12-13T08:41:23Z`.
- Protected Production `gitops-v0.4-final` was re-read and matches `ad22ffe86b98c9f668dd4605bd8f964a6cafc2dd`. Merge commit parent is the previous Production SHA `8bf906668da930908507718617d35c145e015f0f`.
- The merge changes exactly three files: `.github/scripts/verify_android_auto_update.py`, `.github/workflows/android-auto-update-acceptance.yml`, and `tests/test_android_update_contract.py`. It contains no Android application source, APK build metadata, Worker source/configuration, secrets, permissions, billing, DNS, or privacy change.
- Exact PR-head AI Council CI [#49087422220](https://github.com/Mamoussa1966/free-chat-app/actions/runs/49087422220): SUCCESS.
- Exact PR-head API 23 functional acceptance [#49087422346](https://github.com/Mamoussa1966/free-chat-app/actions/runs/49087422346): SUCCESS; job ID `150996054531`; artifact [#16665052545](https://github.com/Mamoussa1966/free-chat-app/actions/runs/49087422346/artifacts/16665052545).

### API 23 functional evidence

The exact run proves the signed, already-published v1.0.19 source APK upgraded in place to v1.0.20 on API 23:

- Package `com.mamoussa.aicouncil`; source versionCode 19; target versionCode 20.
- Source APK SHA-256: `20eda0fd1ebf5c7d68e9dd801255dc478023c8b43752c3e6bf3eea1397fc400c`.
- The visible native update button was detected on a 1080×1920 screenshot at bounds `[794, 1662, 1037, 1757]` (21,978 matching pixels), then tapped exactly once at `[915, 1709]`.
- A fresh ActivityManager `Displayed com.android.packageinstaller/.PackageInstallerActivity` event and a non-blank rendered confirmation screenshot were observed after the in-app tap.
- The test device explicitly approved the rendered PackageInstaller INSTALL action. PackageManager then reported target versionCode 20 installed; the updated app relaunched successfully.
- WorkManager's periodic SystemJobScheduler registration was read from the live Android JobScheduler registry: two jobs registered; periodic update work PASS.
- The run records the Chromium/WebView X509Util trust-anchor warning as unattributed diagnostic telemetry only. It does not claim a native updater TLS failure and does not bypass certificate or hostname validation.

### Production post-merge checks

- Exact Production AI Council CI [#49088431886](https://github.com/Mamoussa1966/free-chat-app/actions/runs/49088431886): SUCCESS.
- Exact Production HOTFIX164.15 [#49088431884](https://github.com/Mamoussa1966/free-chat-app/actions/runs/49088431884), HOTFIX164.17 [#49088431883](https://github.com/Mamoussa1966/free-chat-app/actions/runs/49088431883), and HOTFIX164.16 [#49088431888](https://github.com/Mamoussa1966/free-chat-app/actions/runs/49088431888): SUCCESS.
- Production-triggered API 23 acceptance [#49088431860](https://github.com/Mamoussa1966/free-chat-app/actions/runs/49088431860), job `150999198559`, was **IN_PROGRESS** at the last exact status read (`2026-12-13T08:41:28Z`). The functional API 23 result above is already PASS on the exact PR head that was merged; do not represent the additional Production push rerun as complete until its own conclusion is read.
- No APK rebuild or new release was triggered or needed by PR #264 because it only fixes the test harness. The current immutable public release remains `android-v1.0.20`, published `2026-12-12T21:31:13Z`. APK size 2,185,807 bytes; APK SHA-256 `d7b80f35658de66c2443faea59d622d593bf945f35963a196f1b13fccec9fac5`; official asset: https://github.com/Mamoussa1966/free-chat-app/releases/download/android-v1.0.20/app-debug.apk

### Final classification

- Native Android update functional acceptance: **PASS on API 23 for v1.0.19 → v1.0.20**.
- PR #264: **MERGED**; Production branch points at exact merge SHA `ad22ffe86b98c9f668dd4605bd8f964a6cafc2dd`.
- Production push-triggered API 23 recheck: **IN_PROGRESS at last read**; inspect this exact run rather than rerunning any earlier successful test.
- API 26/API 35 remain closed and were not re-opened. G9 remains closed with its recorded residuals; owner decision remains `PUBLIC BETA — GO`.
- The separate hosted WebView issue from run #49036955862 remains distinct: Worker health returned HTTP 200 while Worker/Streamlit page routes redirected HTTP 303 to Streamlit `/-/login`. It was not changed or claimed fixed by this native updater repair.
- Strict $0 preserved. No paid API, provider inference, TLS bypass, Worker deployment/configuration mutation, secret, permission, billing, DNS, privacy, or user-data change occurred.


---

## Final Production-head API 23 acceptance — 2026-12-13

- Production-triggered workflow [#49088431860](https://github.com/Mamoussa1966/free-chat-app/actions/runs/49088431860) completed **SUCCESS** on exact Production SHA `ad22ffe86b98c9f668dd4605bd8f964a6cafc2dd` at `2026-12-13T08:49:06Z`.
- Acceptance job `150999198559`: SUCCESS. The emulator acceptance step, evidence upload, and job cleanup all completed successfully.
- Final artifact [#16665731208](https://github.com/Mamoussa1966/free-chat-app/actions/runs/49088431860/artifacts/16665731208), name `android-auto-update-api-23-49088431860-1`, size 2,485,965 bytes, SHA-256 `e2c354617384e1ba2927b13ebca0a9b1be8233ce675b95c3f937ecf42d410fec`.
- The exact Production log reports status PASS, API level 23, source v1.0.19/versionCode 19, target v1.0.20/versionCode 20; native update button observed and tapped once; PackageInstaller Displayed event and rendered confirmation screen observed; PackageInstaller confirmation approved; target versionCode 20 installed; updated app relaunch PASS.
- Live JobScheduler dump contains two registered WorkManager SystemJobService entries; periodic background update work PASS.
- The same unattributed WebView X509Util warning is recorded as diagnostic only. Native updater acceptance passed without relaxing TLS or hostname verification.
- This closes the additional Production push recheck. No more API 23 rerun is required. The exact Production commit and functional updater acceptance are PASS.


---

## Supplemental clarification from latest Issue #79 review — 2026-12-13

- The former PackageInstaller acceptance harness also used DPAD focus movement. On the API 23 system confirmation screen that focus movement selected CANCEL rather than the rendered INSTALL action. The corrected harness reads the actual rendered INSTALL label from the screenshot, locates its pixel bounds, and taps that measured target; it does not depend on DPAD focus order. The successful Production artifact records the measured installer INSTALL-label bounds and confirmation result.
- The final Production API 23 run proves the updater transaction and that MainActivity relaunched/resumed. It also captured a black post-relaunch WebView screen. The earlier read-only hosted-page diagnostic #49036955862 showed HTTP 303 redirects from Worker/Streamlit root paths to Streamlit /-/login. These observations are consistent with a separate hosted-content access/rendering residual, but do not by themselves prove every cause of the black screen. Do not describe the WebView page content as fixed or infer it is part of the native APK update failure.
- The native updater result remains PASS on Production SHA ad22ffe86b98c9f668dd4605bd8f964a6cafc2dd; the separate WebView page content remains a distinct unresolved item. No access/privacy setting was changed.
- Latest Issue #79 clarification: https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-7669259912
