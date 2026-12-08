# AI Council Android WebView / Turnstile repair — PR #202 (2026-12-08)

## Owner-reported handset defect

The owner installed public APK v1.0.5 on an Android handset and reported that launch showed a blank white screen, then opened the separately installed Streamlit app. The issue was treated as an application defect, not as an owner installation error.

## Root-cause findings

- The live production Streamlit page returned HTTP 200 and presented the existing Cloudflare Turnstile gate before login.
- The previous Android WebView disabled third-party cookies.
- Its navigation allowlist retained only the exact AI Council host and the exact Supabase Auth host. Other HTTPS links were handed to Android `ACTION_VIEW`, allowing Streamlit redirects to escape to the installed Streamlit app.
- Internal `about:blank` and `about:srcdoc` frames were not allowed.
- Main-frame network failure only hid the progress indicator, leaving an apparently blank screen.

Cloudflare's official mobile Turnstile guidance requires third-party cookies in Android WebView and access to `challenges.cloudflare.com`, `about:blank`, and `about:srcdoc`. Reference: https://developers.cloudflare.com/turnstile/get-started/mobile-implementation/

## PR #202 — merged to protected Production

- PR: https://github.com/Mamoussa1966/free-chat-app/pull/202
- Feature branch: `fix/android-webview-turnstile-navigation-20261208`
- Exact tested PR head: `7e386e309529b4dee7962d2aa33767d4214e81a1`
- PR base before merge: `a1f159268c9fd05c92115a3e737f5ad5e1db0965`
- Squash merge / new protected Production HEAD: `220fe1b50a6623bc24547a588c0980b8b49ee029`
- Changed only four Android wrapper/checker/documentation files: `MainActivity.java`, `android/tools/check_android_source.py`, `strings.xml`, and `android/README.md`.

### Implementation

- Enables WebView third-party cookies for Cloudflare Turnstile.
- Keeps the exact AI Council origin, approved Streamlit app/domain hosts and subdomains, the pinned Supabase Auth host, and `challenges.cloudflare.com` inside WebView navigation.
- Allows only the Turnstile internal `about:blank` and `about:srcdoc` frames.
- Preserves HTTPS-only transport, mixed-content blocking, file-access restrictions, TLS certificate validation, default User-Agent, the exact audio permission origin check, and existing file chooser behavior.
- Adds Arabic main-frame network/HTTP/TLS error display and a retry button; a failed load no longer silently leaves a blank page.
- Extends fail-closed source-policy assertions and documents the approved behavior.

### Exact PR checks — SUCCESS

- Android APK workflow #48092513018: SUCCESS; build, lint, logo source generation, WebView/Turnstile policy checks, APK package identity and v1/v2 signature verification passed.
- AI Council CI #48092513015 and follow-up exact-head CI #48092498971: SUCCESS; regression/release packaging, ZIP round-trip and checksum validation passed.
- Target source checks printed:
  - `ANDROID_MANIFEST_PERMISSION_POLICY=PASS`
  - `ANDROID_WEBVIEW_SECURITY_POLICY=PASS`
  - `ANDROID_TURNSTILE_WEBVIEW_POLICY=PASS`
  - `ANDROID_VISIBLE_LOAD_ERROR_AND_RETRY=PASS`
  - `ANDROID_APP_ICON_512=PASS`

## Public Android release — v1.0.9

- Release: https://github.com/Mamoussa1966/free-chat-app/releases/tag/android-v1.0.9
- Direct APK: https://github.com/Mamoussa1966/free-chat-app/releases/download/android-v1.0.9/app-debug.apk
- 512x512 canonical logo icon: https://github.com/Mamoussa1966/free-chat-app/releases/download/android-v1.0.9/ai_council_icon_512.png
- Detached checksum: https://github.com/Mamoussa1966/free-chat-app/releases/download/android-v1.0.9/app-debug.apk.sha256
- Release workflow #48092998128: SUCCESS; exact production SHA `220fe1b50a6623bc24547a588c0980b8b49ee029`.
- APK package: `com.mamoussa.aicouncil`; display name `AI Council`; versionCode 9; versionName `1.0.9`; size 307,617 bytes.
- APK SHA-256: `cd2bef3252a0d84dec504e9794890ed76440cb7eb0c370009974a31164cd5297`.
- Signature verification: v1 and v2 PASS. Ephemeral GitHub runner debug certificate SHA-256: `07551208313f6cdc1dc2fb84049d0553c08a9b80f4eb74e8a37ded7d6ce89bb1`.
- Icon is generated from the unchanged production canonical source `ai_council_brand.png`; 512x512 image SHA-256: `02dd9e882282cb944ac00c2095a59f622b044f2edaf056c2d29e9a43f8eee3ee`.

## Production post-merge checks

- Production HEAD independently re-read and equals `220fe1b50a6623bc24547a588c0980b8b49ee029`.
- AI Council CI #48092998131: SUCCESS.
- HOTFIX164.15 #48092998323: SUCCESS (optional final-closure publication remained SKIPPED).
- HOTFIX164.16 #48092998264: SUCCESS.
- HOTFIX164.17 #48092998125: SUCCESS.
- Supabase Preview and read-only Production Status Report #48093221696: SUCCESS.
- Existing GitHub-to-Cloudflare Workers Builds check #147572318890: SUCCESS. No Worker source file or Worker settings/traffic was manually changed by PR #202.

## Account-read evidence and residuals

The pre-existing protected read-only Controlled Account Acceptance workflow #48092998122 completed as a collection run, with artifact #16180844054 and report SHA-256 `2de5df021817a06e492fd215e3d2e171f94e12dddf75d00d47fbe422307212a6`. Its classification is **PARTIAL_UNVERIFIED**, not Free/$0 proof.

- Cloudflare active-source mapping: PASS; one serving version at 100% traffic, exact Production SHA match.
- Worker health: HTTP 200 / PASS.
- Observability: disabled.
- Billable Usage V2 usage and cost: both HTTP 403 / code 1171.
- Billable Usage V1 dataset: not covered.
- Workers AI usage/cost and account-level Free/$0 entitlement: UNVERIFIED.
- Subscription and billing history returned zero records; this does not prove the account has no charges. Billing-profile and unpaid-invoice detail returned HTTP 404; those gaps also do not establish zero balance or Free tier.
- Supabase Auth read: CAPTCHA enabled; signup remains enabled; leaked-password protection disabled; password minimum >=12 but <14; TOTP enabled. No Auth/RLS or database write occurred.

Retain the existing `CLOUDFLARE_WORKERS_AI_RELEASE_HOLD=True`. No provider inference, paid API/service/runner, billing/configuration mutation, secret/permission change, Supabase Auth/RLS/database write, Worker settings/source mutation, or production conversation-data write was performed as part of this Android fix. The account workflow made only its existing documented read-only reads, including documented billable-usage read-only queries.

## Owner handset acceptance still required

The GitHub build verifies source policy, build, package and signature, but does not itself prove successful opening on the owner's physical Android handset. The owner must install v1.0.9 and confirm that the app remains in its own window and displays the Turnstile/login page or an explicit Arabic retry error. This is not claimed as a physical-device PASS yet.

**Signing/update note:** v1.0.9 was debug-signed with the isolated GitHub runner key. Its certificate differs from v1.0.5, so Android may require uninstalling the old AI Council APK before installing v1.0.9. This removes local WebView cookies/session and local application data; server-side conversations remain in the existing AI Council account. The owner should uninstall only the old AI Council app, not the separate Streamlit app.

## Cost, deployment and release boundary

- $0 target retained; no paid API, external paid build service or paid runner.
- No Google Play registration/publishing fee; this is a public GitHub Release, not a Google Play listing.
- No backend/Streamlit application, provider dispatch, production data, secrets, billing, account settings, Supabase/Auth/RLS, or Cloudflare Worker source/configuration change.
- Owner's separate release decision **PUBLIC BETA — GO** remains unchanged; G9 remains **CLOSED — PASS WITH RECORDED RESIDUALS**.
