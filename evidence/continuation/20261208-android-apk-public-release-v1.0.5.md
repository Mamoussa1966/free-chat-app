# AI Council Android — Public APK Release v1.0.5

Date: 2026-12-08  
Production: `gitops-v0.4-final` at `a1f159268c9fd05c92115a3e737f5ad5e1db0965`

## Outcome

**PUBLIC GITHUB APK RELEASE — PUBLISHED**

- Release: https://github.com/Mamoussa1966/free-chat-app/releases/tag/android-v1.0.5
- Direct APK: https://github.com/Mamoussa1966/free-chat-app/releases/download/android-v1.0.5/app-debug.apk
- Package: `com.mamoussa.aicouncil`; label: `AI Council`
- Version: `1.0.5`, versionCode 5; minimum Android API 23; target API 34; compile API 35.
- APK: 305,307 bytes; SHA-256 `53ee3c945568c0df13728b31fba359e497a6a222344d92f0c1b190f06661b080`.
- Square launcher/store icon: PNG 512×512, `ai_council_icon_512.png`, 200,245 bytes; asset SHA-256 `02dd9e882282cb944ac00c2095a59f622b044f2edaf056c2d29e9a43f8eee3ee`.
- Detached `app-debug.apk.sha256` checksum attached.
- Release tag ref resolves directly to Production SHA `a1f159268c9fd05c92115a3e737f5ad5e1db0965`; Production branch was independently re-read at the same SHA.

## Merged changes

### PR #200 — Android app shell

- PR #200 merged by squash at `db14e5e41224917ae71a8870b85b088b401bf641`.
- Added an isolated Android WebView client that opens the existing hosted AI Council service. It is an online client, not a new backend, offline app, or local model engine.
- Canonical `ai_council_brand.png` generates launcher icons and the square 512×512 icon.
- Package ID `com.mamoussa.aicouncil`; display name `AI Council`; min API 23, target API 34, compile API 35.
- Android permissions: Internet and Record Audio only. Microphone permission is requested only for audio capture from the exact AI Council origin. File upload uses the system picker; other domains open externally. Clear-text HTTP, mixed content, file URL access, TLS certificate bypass and JavaScript-to-native bridge are disabled/not used.
- No provider API credentials, Supabase service-role keys, Cloudflare credentials, user passwords or other secrets are embedded.
- No Python/provider dispatch, persistence, Supabase Auth/RLS, database, Cloudflare Worker source, account, billing or production conversation-data file was changed.

### PR #201 — release job checkout fix

- PR #201 merged by squash at final Production HEAD `a1f159268c9fd05c92115a3e737f5ad5e1db0965`.
- Changed only `.github/workflows/android-apk.yml`: the publish job checks out the exact triggering Production commit before using GitHub CLI to create the first tag/release.
- The initial #200 Production APK build and artifact upload passed, but the first publish attempt failed because the artifact-only job workspace had no local Git repository for tag creation. This was isolated to the Release job and was corrected by PR #201.

## Exact-head evidence

- PR #200 head `3f193a877a6c83aa1d414afd524bb183f1159ceb`: AI Council CI #48081904462 SUCCESS; Android APK #48081904458 SUCCESS; artifact #16175374529.
- PR #201 head `194666ae0071cd5dcbd64dfc57019de3e32b86a4`: AI Council CI #48082788566 SUCCESS; Android APK #48082788690 SUCCESS.
- Final Production `a1f159268c9fd05c92115a3e737f5ad5e1db0965`:
  - Android workflow #48083158193 SUCCESS.
  - Android build job #147536358102 SUCCESS; source/manifest checks, icon generation, Android Lint, APK assembly, package metadata, signature, checksum and artifact upload all SUCCESS.
  - Public Release job #147537532956 SUCCESS; exact Production checkout, artifact download, tag creation and public Release publication all SUCCESS.
  - AI Council CI #48083158294 SUCCESS.
  - HOTFIX164.15 #48083158486, HOTFIX164.16 #48083158313, HOTFIX164.17 #48083158360 — all SUCCESS.
  - Production Status Report #48083341882 SUCCESS.
- Exact-Production build artifact #16177203515, `ai-council-android-5-1`, digest `sha256:6d10cf86f4381d4c35e4871f55078211994c06eb391dcc05930c363085298ac3`.
- APK metadata: package `com.mamoussa.aicouncil`, versionCode 5, versionName 1.0.5. Signature verification passed for APK v1 and v2. Signer is Android Debug; certificate SHA-256 `3a193a04b40eef1ff010f5738e0c9f017beeabf50e731027fe850843faee4367`.

## Signing and handset limitations

- The first public build is debug-signed using the isolated GitHub Actions runner key. No private signing key was committed to the public repository.
- Future builds may have a different debug certificate. Until an owner-controlled stable signing key is configured securely, installing a later APK may require uninstalling the previous APK first. Uninstalling clears local WebView cookies and local app data; sign in again afterward.
- Physical Android handset installation, launcher icon appearance, login, chat, file attachment and microphone behavior have **not** yet been owner-confirmed. CI proves APK build/package/signature and Release publication only.
- This APK is a native Android WebView wrapper requiring Internet. It does not bundle the Streamlit/Python backend or provide offline inference. It is distributed through GitHub Releases, not listed in Google Play.

## Exact-Production account and Cloudflare evidence

- Read-only Controlled Account Acceptance #48083158237 completed SUCCESS as a collection workflow; artifact #16177053575. Embedded report SHA-256 `b277cd9920525279c74a064ad22034d6bd64dec53a2d8a236721d5911300286c`; overall classification **PARTIAL_UNVERIFIED**.
- Cloudflare canary Worker health HTTP 200 and active-source mapping PASS: one active serving version, 100% traffic, exact Production SHA `a1f159...`. Worker subtree source commit remains `56d17132a15305ed9a6af592c0e5d23458f162fb`.
- Cloudflare observability is disabled (`observability_enabled=false`).
- Billable Usage V2 usage and cost each returned HTTP 403 / code 1171; V1 dataset is not covered; Workers AI usage/cost remain UNVERIFIED. Subscription and billing-history returned zero records, while billing-profile and unpaid-invoice detail endpoints returned 404. These results do not prove account Free or zero charges. Retain `CLOUDFLARE_WORKERS_AI_RELEASE_HOLD=True`.
- Supabase Auth/PostgREST read-only checks passed: CAPTCHA enabled; signup remains enabled; password minimum at least 12 but below 14; leaked-password protection disabled; TOTP enrollment/verification enabled. No Auth/RLS/database writes occurred.
- No Worker source, deployment settings, traffic, billing, Auth/RLS, database, secret, permission or account configuration was changed.

## Cost and release decision

- Used the public GitHub repository and standard GitHub-hosted workflows. No paid runner, paid build service, paid API, Google Play registration, provider inference or billing/configuration mutation was used.
- Owner decision remains **PUBLIC BETA — GO**. G9 remains **CLOSED — PASS WITH RECORDED RESIDUALS**; this Android release does not overwrite either decision.
- Cloudflare Workers AI remains blocked pending authoritative account-level Free/$0 evidence.
- Next owner-only acceptance: install this APK on a physical Android phone and confirm icon, sign-in, normal chat, attachment and microphone only if used.
