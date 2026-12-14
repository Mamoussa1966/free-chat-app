# AI Council — PR #297 live-runtime identity follow-up (2026-12-14)

## Result

Post-merge live-runtime identity acceptance #49378229926 completed FAILURE at 2026-12-14T20:04:04Z. Its exact Production target was `a07cd820384cc726b560e8e6b43647cb6c286520`.

The job read `/healthz` successfully (HTTP 200, `status=ok`) but timed out after 19 attempts before obtaining an application runtime identity. The result is:
- `runtime_commit=NOT_PROVEN`
- `main_room_ui_revision=NOT_PROVEN`
- `source_bundle_sha256=NOT_PROVEN`
- `source_bundle_complete=false`
- `production_head_after=NOT_READ`
- `failure_code=TimeoutError`

This is not evidence of a runtime SHA mismatch, nor proof that the PR #297 source revision is being served. It is consistent with the already-documented anonymous Streamlit Community Cloud hosting/login boundary preventing Python runtime mount. No authenticated browser session or paid automation was used. Do not change Streamlit access/privacy settings to bypass the boundary.

## Android download/release status

The latest immutable Android release remains `android-v1.0.28`, versionCode 28:
- APK: https://github.com/Mamoussa1966/free-chat-app/releases/download/android-v1.0.28/app-debug.apk
- Release page: https://github.com/Mamoussa1966/free-chat-app/releases/tag/android-v1.0.28
- Size: 2,194,316 bytes
- SHA-256: `ca75ee0f8b6bf6e07e9c748f6ad90660d5137f9dfc8b7fd32d2eb6f762ca17dd`

PR #297 is a Streamlit Python/source identity change only. It did not build, sign, tag or publish a new Android APK; there is no v1.0.29 download. The existing v1.0.28 APK is already the version reported installed by the owner, so reinstalling that identical APK will not itself install the new Python source revision or fix a stale authenticated Streamlit page. The app is a WebView client to the hosted service; the source-side deployment and its authenticated serving state remain a separate proof boundary.

The owner-confirmed public App Catalog URL remains:
https://ai-council-app-catalog.onrender.com/download/?utm_source=chatgpt.com

## Current conclusion

PR #297 is merged at Production HEAD `a07cd820384cc726b560e8e6b43647cb6c286520`. Its CI, Mobile, Voice and HOTFIX164.15/.16/.17 post-merge code checks passed. The runtime identity check is NOT_PROVEN after timeout. Physical handset UI remains owner-observed as old layout. No new APK exists to install.

Strict $0 preserved. No provider/API calls, Cloudflare Worker/account, secrets, permissions, billing, DNS/TLS, Auth, Production database/RLS or user-data mutations. Owner decision `PUBLIC BETA — GO` and G9 `CLOSED — PASS WITH RECORDED RESIDUALS` remain unchanged.
