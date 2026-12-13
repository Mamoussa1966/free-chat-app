# AI Council — API 23 WebView Warning Visibility Closure

**Date:** 2026-12-13 (UTC)  
**Repository:** `Mamoussa1966/free-chat-app`  
**Production branch:** `gitops-v0.4-final`  
**Production HEAD:** `78119f9e5e13e7a9938fc51d87d7300d301ea4a6`

## Final disposition

`API23_WEBVIEW_COMPATIBILITY_WARNING_VISIBILITY = PASS / CLOSED` on the exact Production HEAD above.

The v1.0.22 production publication and the follow-on API 23 acceptance both completed successfully. The captured Android API 23 screen shows the Arabic compatibility warning, the Retry action, and the external-browser action. The automated test additionally verifies the native views' actual visible bounds and the exact warning/button text; it does not infer visibility from source code or Activity resume alone.

## Root-cause chain and correction

- PR #202 fixed WebView navigation and Cloudflare Turnstile handling, including the internal-frame and cookie requirements.
- PR #257 moved the Android WebView origin to the compatibility Worker, whose upstream flow includes redirects.
- PR #268 introduced the JavaScript-module capability check for the legacy API 23 WebView, but made the check one-shot. On a later main-frame navigation, `onPageStarted()` hid `errorPanel` without rearming the probe. A delayed callback from an earlier navigation could also be stale.
- PR #269 corrected the lifecycle race: rearm the probe for every main-frame navigation; run the capability check only for the configured Worker host and current URL; discard callbacks for an obsolete URL; and after layout verify that the native panel, exact warning text, and browser button are actually visible with non-empty global bounds.

The PR #269 feature branch was based directly on Production `537883259d3279c0dba70d05a6022aed59c0a325`. The merge advanced Production by one merge commit to `78119f9e5e13e7a9938fc51d87d7300d301ea4a6`. No Git merge-overwrite conflict was found in the inspected ancestry; PR #269 had no submitted review and no unresolved review threads. Its exact-head CI, catalog visual acceptance and Android 15 PR acceptance all passed.

## Production release and exact-run evidence

- PR #269: MERGED at `78119f9e5e13e7a9938fc51d87d7300d301ea4a6`; feature head `33229bc234d5eeb1cec362426dd2d2ad04a8935f`.
- PR-head AI Council CI #49108346916: SUCCESS.
- PR-head Catalog Download Visual Acceptance #49108346903: SUCCESS.
- PR-head Android APK / Android 15 acceptance #49108346926: SUCCESS.
- Production Android APK workflow #49112497404: SUCCESS.
- Production Android 15 in-place install/upgrade job #151075874359: SUCCESS.
- Public owner-signed release `android-v1.0.22` published 2026-12-13T13:12:27Z; `versionCode=22`.
- APK SHA-256: `b381ae3f5aee58affa32083589b1a7fafba2c7bd695f8e40f3c0857f130047d0`.
- Release page: https://github.com/Mamoussa1966/free-chat-app/releases/tag/android-v1.0.22
- Direct APK: https://github.com/Mamoussa1966/free-chat-app/releases/download/android-v1.0.22/app-debug.apk

## Production API 23 acceptance — exact result

Workflow [#49113870939](https://github.com/Mamoussa1966/free-chat-app/actions/runs/49113870939), job `151079591476`, completed **SUCCESS** on Production HEAD `78119f9e5e13e7a9938fc51d87d7300d301ea4a6`.

The uploaded result JSON records:

- API level: 23.
- Previous release: v1.0.21 / `versionCode=21`; previous APK SHA-256 `28a82374e8c819224e0968645e8694a1d672c6d3b3b58f5cca4bdafc3a84d42f`.
- Target release: v1.0.22 / `versionCode=22`.
- Previous release installation: PASS.
- In-app update discovery, download, checksum/signer validation and explicit user-confirmed installation: PASS.
- Native update button tapped once; Android PackageInstaller displayed its real confirmation screen; explicit confirmation was submitted; installed target `versionCode=22` verified.
- Updated MainActivity relaunch: PASS.
- `api23_webview_compatibility_warning`: **PASS**.
- `periodic_background_update_work`: PASS; two WorkManager `SystemJobService` jobs observed in JobScheduler.

The exact log marker emitted after the real native views were laid out was:

```text
MODULE_SUPPORT=UNSUPPORTED; COMPATIBILITY_PANEL=VISIBLE; WARNING_TEXT_VISIBLE=true; OPEN_BROWSER_VISIBLE=true; PANEL_BOUNDS=0 63 1080 1794; WARNING_BOUNDS=74 675 1006 1001; BROWSER_BOUNDS=293 1127 786 1253
```

The captured screenshot `api23-webview-compatibility-panel.png` was visually inspected. It clearly shows the Arabic “تعذر فتح AI Council” compatibility warning, the “إعادة المحاولة” button and the “فتح AI COUNCIL في المتصفح” action.

## Evidence integrity

- GitHub Actions artifact: [#16676890915](https://github.com/Mamoussa1966/free-chat-app/actions/runs/49113870939/artifacts/16676890915)
- Artifact name: `android-auto-update-api-23-49113870939-1`
- Artifact size: 2,734,637 bytes.
- Artifact SHA-256: `a0a2490c5886f8477b320dcd9100f114c11fd0df2af5a9a1eda6cf664eba64ca`.
- `result.json` SHA-256: `a6707b1ad50d8230fb03f71836f1ab4f691a06dc04d7828b9a9e60ae191b7452`.
- Compatibility screenshot SHA-256: `f3fab2bfce56138e3744ce657e2a1fcdc64d8416ed6e8f6fec8a999c91d87d32`.

## Important distinction / residual

This acceptance proves that API 23 receives the correct compatibility fallback after redirects. It does **not** prove that Chrome/WebView 44 can render the current Streamlit application. The separate diagnostic established that the legacy engine lacks the JavaScript-module capability required by the current app; `module_support=0` remains a platform limitation. The expected safe behavior is therefore to show the warning and provide the external-browser action. No JavaScript-module polyfill or insecure TLS bypass is introduced.

The run also retained an unattributed Chromium `X509Util` trust-anchor log line. It was not attributable to the Worker main-frame request and was not treated as proof of a Worker TLS failure. No TLS trust policy, certificate store, custom CA, Cloudflare configuration, secret, account permission, billing or provider setting was changed. PR #267 remains a separate open diagnostic PR and was not merged.

## Boundaries and closure

- API 23 WebView warning visibility: **PASS / CLOSED**.
- v1.0.21 → v1.0.22 API 23 update path: **PASS**.
- Android 15 Production release acceptance: **PASS**.
- Previously closed API 26/API 35 and G9 gates remain closed and were not rerun.
- No paid service/API, paid credits, provider inference, TLS bypass, custom CA, secret/scope/permission/billing change or unrelated PR merge occurred.
- No further code patch is justified for the specific lost-warning-after-redirect defect unless a new reproducible regression appears.
