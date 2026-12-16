# AI Council — PR #316 post-merge owner-signed Android build checkpoint
Date: 2026-12-16
Production: `gitops-v0.4-final` at `17af0bf29b70543fd2424293fda1513eb648d7cc`

## Owner-signed v1.0.37 APK build — PASS
- Production Android workflow #49775841463, build job #153346107833: SUCCESS.
- `ANDROID_OWNER_SIGNING_KEY=AVAILABLE`.
- `OWNER_CERTIFICATE_MATCH=PASS`; the production APK uses the persistent owner signing certificate, not the PR disposable key.
- Package `com.mamoussa.aicouncil`, versionName `1.0.37`, versionCode `37`.
- Obsolete resource guard: `APK_LEGACY_REFRESH_TOAST_RESOURCE=ABSENT`.
- APK SHA-256: `155908540222e4cd78f48763bd952e479ac6a749e8f7732fae189fce2ad09840`.
- GitHub Actions artifact #16987516512, name `ai-council-android-289`, 2,425,682 bytes; outer artifact SHA-256 `281ee1fd0ec56b2c4e7a881f55c69c243b0f8e66412ff72209d6107d170fb63d`.

## Other exact merge-SHA checks — PASS
- AI Council CI #49775841365: SUCCESS.
- Catalog Download Visual #49775841382: SUCCESS.
- HOTFIX164.15 #49775841375: SUCCESS.
- HOTFIX164.16 #49775841416: SUCCESS.
- HOTFIX164.17 #49775841617: SUCCESS.

## Android 15 owner-signed in-place upgrade — IN PROGRESS
- Run #49775841463, emulator job #153347255683 is still running its install/upgrade/launch step.
- Because the trigger was a push to protected Production, `verify_emulator.sh` follows the production path: install the immediately preceding public owner-signed v1.0.36 APK, then use `adb install -r` to upgrade it in place to v1.0.37. The job must prove the owner-signed update and repeat the cold-start / post-refresh UI absence assertion before the public Release step is allowed.
- The public Release step has not yet completed. Do not announce or distribute a public v1.0.37 link while Android 15 is pending.

## Production and physical handset
- Production remains at `17af0bf29b70543fd2424293fda1513eb648d7cc`.
- Official public owner-signed release remains v1.0.36 until the Android 15 production upgrade gate passes and GitHub publishes v1.0.37.
- Owner's physical phone remains on v1.0.36 and has the original Toast before authentication. Physical confirmation after installing the new owner-signed public release remains pending.
- Hosted Streamlit Runtime SHA and `live_ui_revision` remain NOT_PROVEN; unrelated to this Android fix.

Strict `$0`. No provider API/inference, paid operation, Cloudflare/Worker/DNS/TLS, secrets/permission/billing, Production Auth/RLS/database or user-data mutation. This is a post-merge release checkpoint only.
