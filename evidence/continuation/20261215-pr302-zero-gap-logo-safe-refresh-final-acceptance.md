# AI Council — PR #302 final acceptance: pinned zero-gap logo and safe in-app refresh

Date: 2026-12-15 (Asia/Riyadh)
Repository: `Mamoussa1966/free-chat-app`
Production branch: `gitops-v0.4-final`
Production merge SHA: `95bdb742addb1f8627595105f23186ea42f83a3b`

## Owner requirements implemented

### 1. Fixed top logo with zero top spacing

The approved brand artwork is fixed at the top of the viewport (`top: 0`) with zero outer margin and padding. Its own rendered height is reserved below it, so the following room content scrolls without moving the logo or being covered. The desktop treatment remains centered and size-capped; the mobile treatment remains full-width. The Streamlit sidebar toggle stays accessible above the fixed artwork. The mobile browser and responsive visual acceptance checks passed on the exact PR head and again on Production.

### 2. Safe in-app UI refresh

The Android app now includes a native **تحديث التطبيق** button. It refreshes the hosted Streamlit page in the existing WebView using a fresh network navigation; it does not reboot the shared Streamlit server and does not require user GitHub, Streamlit, or Cloudflare administration permissions.

Before navigation, the native code checks for unsent editable text, selected files, active audio/video or media streams, recorder controls, and pending file/audio permission operations. It inspects the main document and accessible same-origin Streamlit component frames, including the `st.audio_input` frame case. It blocks refresh while unsent user work is present. Cookies and WebView DOM storage are retained; no cache/storage wipe is used. No JavaScript-to-native bridge is exposed and no credentials or administrative tokens are embedded. After loading, the app checks the public UI revision marker and reports updated/current/unverified/failure rather than claiming an update without evidence.

The native refresh helper was exercised on the Android 15 emulator by locating and tapping the actual enabled **تحديث التطبيق** control. The run logged `ANDROID_NATIVE_UI_REFRESH=PASS`.

## PR and Production

- PR: https://github.com/Mamoussa1966/free-chat-app/pull/302 — merged.
- Exact tested feature head: `fe0fdb579b7bf625a1c1058348557c45c8d39592`.
- Squash merge SHA: `95bdb742addb1f8627595105f23186ea42f83a3b`.
- The protected Production branch was re-read after merge and points to that exact SHA.
- PR changed 19 files. No Cloudflare Worker source, Cloudflare configuration, secrets, repository permissions, billing, database/Auth/RLS production data, or user data was changed.

## Acceptance evidence

### Exact PR head `fe0fdb579b7bf625a1c1058348557c45c8d39592`

- AI Council CI #49566938655: PASS.
- Mobile UI/Auth and real Council phone viewport #49566938485: PASS.
- Voice browser #49566938502: PASS.
- Catalog responsive/mobile/desktop visual acceptance #49566938600: PASS.
- Isolated Supabase RLS tests #49566938544: PASS.
- Public Streamlit shell #49566938553: PASS. The deployed-runtime SHA sub-job was skipped for the PR event, as expected.
- Android Release build/identity/signature/package #49566938555: PASS.
- Android 15 emulator refresh acceptance #49566938555: PASS, including `ANDROID_NATIVE_UI_REFRESH=PASS`.
- Android 10/API 29 PackageManager signer compatibility #49566938521: PASS.
- Push AI Council CI #49566921765: PASS.

### Post-merge Production SHA `95bdb742addb1f8627595105f23186ea42f83a3b`

- AI Council CI #49568507756: PASS.
- Mobile UI acceptance #49568507518: PASS.
- Voice #49568507452: PASS.
- Catalog visual acceptance #49568507449: PASS.
- HOTFIX164.15 #49568507546: PASS.
- HOTFIX164.16 #49568507767: PASS.
- HOTFIX164.17 #49568507420: PASS.
- Production APK build: run #49568507561 build job #152627288802 PASS.
- Persistent owner signing key was available and the owner certificate matched: `OWNER_CERTIFICATE_MATCH=PASS`.
- APK release lint, non-debuggable Release variant, package identity, alignment, signature, and checksum checks passed.
- Android 15 emulator job #152628854868 completed SUCCESS. It downloaded the exact APK artifact, checked its digest, installed the immediately preceding owner-signed release `android-v1.0.28`, then performed the in-place upgrade to `android-v1.0.29`, launched the updated application, exercised the native refresh button, and verified the foreground refresh/normal background-work path. The complete emulator script exited successfully and uploaded its evidence artifact.
- Emulator result file explicitly records: `IN_PLACE_UPDATE=android-v1.0.28_TO_android-v1.0.29_PASS`, `ANDROID_APP_WINDOW_DRAWN=PASS`, `STREAMLIT_DOM_ACCEPTANCE=PASS`, `ANDROID_NATIVE_UI_REFRESH=PASS`, `WEBVIEW_FOREGROUND_REFRESH=PASS`, `WEBVIEW_FRESH_NETWORK_LOAD=PASS`, `BACKGROUND_PERIODIC_UPDATE_WORK=REGISTERED`, and `APK_INSTALL=PASS`.

## Published Android release

GitHub Release `android-v1.0.29` is published (not draft, not prerelease):

https://github.com/Mamoussa1966/free-chat-app/releases/tag/android-v1.0.29

- Version name: `1.0.29`.
- Version code: `29`.
- Package: `com.mamoussa.aicouncil`.
- Minimum Android: API 23.
- APK asset: `app-debug.apk` (legacy public filename preserved for existing updater clients).
- APK SHA-256: `c67aca14c87c61d03d781066796eaf00a9293816a06155740e3b4ec7ab6ebac4`.
- Checksum asset: `app-debug.apk.sha256`.
- Canonical app icon: `ai_council_icon_512.png`.

An installed 1.0.28 app must receive this one Android package upgrade to 1.0.29 to gain the native in-app refresh control. Subsequent hosted Streamlit UI deployments can be refreshed from that control without another APK download, provided the new Streamlit version has completed deployment. The refresh control is not a server-side Streamlit Reboot and does not grant administrator access.

## Live Streamlit source-identity boundary — NOT PROVEN

Post-merge Live Runtime Identity run #49568507712 on exact Production SHA `95bdb742addb1f8627595105f23186ea42f83a3b` completed FAILURE after 19 anonymous-browser attempts and a `TimeoutError` waiting for the public runtime identity marker. The sanitized result records health HTTP 200 / `ok`, but `runtime_commit`, `main_room_ui_revision`, `runtime_commit_source`, `source_bundle_sha256`, and `public_runtime_probe_module_sha256` are all `NOT_PROVEN`; `source_bundle_complete` is false and `production_head_after` is `NOT_READ`.

This establishes that the anonymous probe did not return the identity payload. It does **not** prove that an old or incorrect revision is deployed. The exact Production SHA is independently verified from the protected Git branch. This residual does not reverse the successful CI, browser, Android emulator, signing, and APK release evidence above. Do not weaken Auth/sharing/privacy or use paid automation to bypass this boundary.

## Cost and safety

Strict $0 preserved. No provider/API inference or paid service was used. No Cloudflare Worker deployment/configuration change, secret change, permission change, billing change, Production database/Auth/RLS write, DNS/TLS change, or user-data mutation was made. The only Production changes were the reviewed PR #302 app/UI/Android/source-validation updates.

## Owner's separate Streamlit Cloud administration step

When the owner needs to manually reboot/redeploy the hosted Streamlit service after a hosted Streamlit source update, the correct administration portal is **https://share.streamlit.io/** (not the public `*.streamlit.app` app URL). Sign in with the linked GitHub account, select workspace `Mamoussa1966`, locate AI Council, open the three-dot `⋮` menu beside the app, choose **Reboot**, and confirm. This action is separate from the users' in-app WebView refresh and is not performed by the Android refresh button.
