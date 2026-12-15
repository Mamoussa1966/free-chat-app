# PR #311 — Android v1.0.33 final acceptance and live-runtime residual

**Recorded:** 2026-12-16 (Asia/Riyadh)  
**Repository:** `Mamoussa1966/free-chat-app`  
**Production branch:** `gitops-v0.4-final`

## Merge and implementation
- PR #311: https://github.com/Mamoussa1966/free-chat-app/pull/311
- Exact PR head: `5768050525638d63f9e88ac25dacb53540a7ee3b`.
- Squash merge and independently verified Production HEAD: `0561942854ba3e3944c9ff895deaf87763936018`.
- Native Android `تحديث التطبيق` pill supports bounded horizontal/vertical drag; its position persists after process restart; ordinary tap retains refresh behavior.
- Hosted version badge CSS matches the native pill: 36px height, 12px horizontal padding, white outline, navy fill, pill radius, bold white 10px text.
- Android target: `1.0.33`, `versionCode=33`; catalog, download and share page references updated.

## Exact PR-head acceptance — PASS
All checks below ran against exact PR head `5768050525638d63f9e88ac25dacb53540a7ee3b`.
- AI Council CI #49668724065, Supabase RLS #49668724350, Catalog #49668723928, Voice #49668723898, and Mobile UI #49668723783 — SUCCESS.
- Android Release build/package job #152986780138 — SUCCESS (PR-only disposable signing key; not used for publication).
- Android 15 emulator #152988075947 — SUCCESS: `ANDROID_REFRESH_BUTTON_DRAG=PASS`, `ANDROID_NATIVE_UI_REFRESH=PASS`; horizontal drag, vertical drag, and restore after process restart passed. Artifact #16939079407 digest `sha256:65f9f0366518459c5fe9c55ce8389b8340f7fe10ac9619ddab47579f515730d4`.
- Android 10/API29 signer compatibility #49668723952 / job #152986782002 — SUCCESS: 10 tests, 0 skipped, 0 failed; `ANDROID_API29_SIGNER_INSTRUMENTATION=PASS`. Artifact #16940614016 digest `sha256:6dc3f51262562ff33568d9c094c729986da18f6c268c80d5cb38add4fa2e82c2`.
- Auth login, encrypted restore, account switching #152986779617 — SUCCESS, 2 passed.
- No PR review submissions or unresolved inline review threads at merge time.

## Post-merge Production acceptance — PASS
All checks below ran against Production SHA `0561942854ba3e3944c9ff895deaf87763936018`.
- AI Council CI #49670851357, HOTFIX164.15 #49670851314, HOTFIX164.16 #49670851213, HOTFIX164.17 #49670851042, Catalog #49670851134, Voice #49670851231, and Mobile UI #49670851221 — SUCCESS.
- HOTFIX164.17 regression: 1,347 passed, 3 skipped; Production Core and ZIP round-trip PASS.

### Owner-signed Production APK
Production Android workflow #49670851209 completed SUCCESS.
- Build/signature job #152994300725 — SUCCESS; Release variant, non-debuggable, package `com.mamoussa.aicouncil`, version 1.0.33 / versionCode 33.
- Persistent owner signing key loaded for protected Production push; `OWNER_CERTIFICATE_MATCH=PASS`.
- Owner certificate SHA-256: `D5CB909317ABA249FA3C64BE5D219E795E9A2288CE5C3345619344279C2E54D8`.
- APK SHA-256: `f75f06ebc43e99292fb7e3b2bca274d1fb8b7c76bd7bd75faa1ddf3c5a357ccd`.
- Build artifact #16941241299 digest: `sha256:5db4ee829d22ed51e3457eca56b76ecee69e151e5fe57d4b1076c7e7d19e001b`.

### Production Android 15 update and drag acceptance
Production Android 15 job #152995470622 — SUCCESS.
- Verified exact Production APK artifact digest before install.
- Installed previous owner-signed 1.0.32 / versionCode 32, then upgraded in place to 1.0.33 / versionCode 33.
- Horizontal drag PASS; vertical drag PASS; position persistence after process restart PASS; normal tap/native refresh `ANDROID_NATIVE_UI_REFRESH=PASS`; overall `ANDROID_REFRESH_BUTTON_DRAG=PASS`.
- Evidence artifact #16942410811, size 4,376,489 bytes, digest `sha256:c879f9283dff70ca16cebeac0d6ef2c42a285f1e1fafb4475932078258d62d1b`.

### Public Android release
Publish job #152997734553 — SUCCESS.
- Immutable public release: https://github.com/Mamoussa1966/free-chat-app/releases/tag/android-v1.0.33
- Tag `android-v1.0.33`; published `2026-12-15T23:15:27Z`; immutable=true; draft=false; prerelease=false.
- APK asset `app-debug.apk`, 2,206,715 bytes, SHA-256 `f75f06ebc43e99292fb7e3b2bca274d1fb8b7c76bd7bd75faa1ddf3c5a357ccd`.
- Checksum sidecar `app-debug.apk.sha256`, SHA-256 `6fb746dffa24152deac7d346773685cf8d5739876ffa17c834b6787f8d9dccdd`.
- Icon `ai_council_icon_512.png`, SHA-256 `02dd9e882282cb944ac00c2095a59f622b044f2edaf056c2d29e9a43f8eee3ee`.
- Legacy APK asset filename retained for updater compatibility. Published APK is the non-debuggable Gradle Release build signed with the established owner certificate.

## Separate residual — Live Streamlit Runtime Identity NOT PROVEN
Production Live Runtime Identity workflow #49670851280 / job #152994267915 completed FAILURE.
- Production HEAD before probe: `0561942854ba3e3944c9ff895deaf87763936018`.
- Streamlit health endpoint: HTTP 200, status `ok`; runtime probe attempts: 19.
- Final result `FAIL`; failure type `RuntimeError`; failure code `TimeoutError`.
- Runtime commit/source, source-bundle SHA/completeness, probe-module SHA, and main-room UI revision are all `NOT_PROVEN`.
- Streamlit health was OK, but the expected public `runtime_probe=1` identity payload did not appear in the configured verification window. Evidence does not distinguish deployment delay from another probe/routing issue, so no stronger root-cause claim is made. Hosted Streamlit runtime and live rendering of the matching web version card remain NOT PROVEN by this run. This does not invalidate the owner-signed Android v1.0.33 release or Android 15 acceptance.
- The probe used a fresh anonymous browser and read-only public source identity only: no login, conversation access, prompt submission, Send action or provider inference.

## Scope and unchanged residuals
- Strict $0 scope maintained.
- No provider inference/API calls were initiated by the read-only runtime probe or release acceptance.
- No secrets, permissions, billing, Auth/RLS/database, Cloudflare/Worker configuration, DNS/TLS policy or user data were changed.
- Existing Cloudflare account plan, billing/usage, account-wide Workers AI usage, Observability and Log Explorer evidence remain UNVERIFIED.
- Unrelated open PRs were left untouched.

## Final disposition
- PR #311 MERGED; Production HEAD `0561942854ba3e3944c9ff895deaf87763936018`.
- Android v1.0.33 PUBLIC / IMMUTABLE RELEASE.
- Android 15 drag, persistence, tap and in-place update PASS.
- PR and Production code/regression checks PASS as itemized above.
- Live Streamlit Runtime Identity/source-bundle verification NOT PROVEN (TimeoutError after 19 attempts; health remained HTTP 200/ok).
