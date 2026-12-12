# AI Council Streamlit Compatibility Worker (isolated API 23 test)

This is a separate, test-only reverse proxy intended to check whether Android API 23 WebView can reach AI Council through a Cloudflare `workers.dev` TLS endpoint while the upstream Streamlit hostname remains unchanged.

## Fixed isolation boundary

- Worker name: `ai-council-streamlit-compat`.
- Only accepts HTTPS requests on a `*.workers.dev` hostname.
- The app upstream is pinned in source to `https://free-chat-app-qmqyxzh2oe2n3qwcvqvpdh.streamlit.app`. The only additional upstream host is the fixed Streamlit share-auth origin `https://share.streamlit.io`, reachable only through the reserved `/_compat_upstream/share.streamlit.io/` path; client-supplied hosts or URL parameters cannot change either destination.
- No custom domain, route, production DNS, production app URL, Android APK, release asset, signer, or current `ai-council-cloudflare-canary` modification.
- No secrets, environment variables, KV, D1, R2, Durable Objects, provider APIs, Workers AI, or database access.
- No body transformation, user-data persistence, or request/response logging.
- WebSocket upgrade requests are forwarded to the fixed upstream and a 101 response is returned directly.
- App and share-auth redirects are rewritten to the isolated `workers.dev` origin. Share-auth cookies are separately namespaced, and are filtered from app-origin requests; app cookies are filtered from share-auth requests. Cookie `Domain` attributes are removed without weakening Secure/HttpOnly/SameSite flags.
- TLS and hostname validation remain enabled on the Android client; this code does not add a custom trust manager or accept invalid certificates.
- Observability logs/traces are disabled in the Worker config.

## Build and local contract tests

```bash
npm install --no-audit --no-fund
npm test
npm run check
```

`npm run check` is a Wrangler dry-run only. It does not create or deploy a Worker.

## Scoped GitHub Actions deployment — existing Worker only

Do not use Cloudflare Workers Builds for this test Worker. Use the per-Worker token flow instead:

1. In the already-created Worker, open **Settings → API token for external CI/CD** and create the account API token offered for this Worker. Confirm its scope is only **Individual Worker: `ai-council-streamlit-compat`** with the **Editor** role. Do not grant Workers product-wide access, delete/Admin rights, Workers Routes, KV, R2, or access to the existing `ai-council-cloudflare-canary`.
2. In GitHub repository `Mamoussa1966/free-chat-app`, open **Settings → Secrets and variables → Actions → New repository secret**. Set the name to `CLOUDFLARE_API_TOKEN` and paste the token only into GitHub's secret-value field. Never paste it into chat, commit it to source, or expose it in logs. The account ID is already set in the dedicated deploy workflow and is not a secret.
3. Once the narrowly scoped workflow change is merged, a push to the exact branch `cloudflare/streamlit-compat-api23-20261212` automatically starts the deployment workflow; manual dispatch remains available as a fallback. The job-level guard still permits deployment only from that exact branch.
4. The workflow installs the pinned Wrangler version, runs the isolated contract tests, runs a credential-free dry-run, and only then deploys this existing Worker using the scoped token. It does not connect Workers Builds, enable previews, set custom domains/routes, or deploy the Production app.

Stop without running the workflow if Cloudflare offers a paid upgrade, requests a payment method, or shows a scope broader than this single Worker. Preserve the strict $0 boundary.

## Acceptance after isolated deployment

1. `GET /__compat_health` returns `200`, `ok: true`, and the exact service/release identity.
2. `GET /` follows the Streamlit app redirect and fixed `share.streamlit.io` auth handoff through the Worker origin.
3. Verify namespaced share-auth cookies, app cookies, XSRF-protected requests, file upload and WebSocket session continuity.
4. Run the API 23 WebView acceptance against the new `workers.dev` hostname with default system trust and hostname verification. Do not repeat API 26/API 35 PASS tests.
5. Do not change the Android app's configured URL or publish a new APK as part of this Worker-only test.

A Wrangler dry-run is not proof of deployment or proxy compatibility. Stop if Cloudflare requires an upgrade, payment method, paid feature, broad account permissions, or a production route. Preserve the strict $0 boundary.


## Android update relay (API 23 TLS compatibility)

The same isolated Worker exposes two fixed, read-only endpoints for Android's native update manager:

- `GET /__updates/releases` reads the public GitHub Releases API from Cloudflare and returns only immutable, published, non-prerelease `android-v1.0.X` releases that contain both the APK and SHA-256 sidecar.
- `GET /__updates/assets/{tag}/{asset}` serves only `app-debug.apk` or `app-debug.apk.sha256` for a validated Android release tag, proxying the fixed repository asset URL. It is not an open proxy.

The Android client still verifies the APK SHA-256, package identity, monotonically increasing version, and exact installed owner signer before showing the explicit Install update action. Android's native PackageInstaller confirmation remains mandatory. The Worker does not install an APK, bypass TLS, or expose any private repository, token, secret, or provider API. All client-facing requests use the same API 23-tested `workers.dev` host; Cloudflare performs the upstream GitHub requests server-side.
