# Cloudflare Streamlit compatibility Worker — execution preflight

## Authorized target and isolation boundary

The owner authorized a new, separate Worker named `ai-council-streamlit-compat` to test whether an HTTPS `workers.dev` endpoint can serve the AI Council Streamlit application to Android API 23 WebView. The intended scope is isolated testing only:

- Keep `ai-council-cloudflare-canary` unchanged.
- Do not route production Android traffic through the new Worker.
- Do not modify the published `android-v1.0.17` APK, its signature, or release asset.
- Do not bypass TLS certificate or hostname validation.
- Preserve strict `$0`; do not enable a Paid plan, paid service, provider call, or billable fallback.

## Findings from live repository and account records

1. Production source remains `gitops-v0.4-final` at `4b0311ba75a5d4e30ca80a45c0c1a6962b1fc405`. The newest Issue #79 comment before this preflight is `7652072137` (2026-12-12 13:04:05Z). The current immutable Android release remains `android-v1.0.17`.
2. API 23's exact Production updater run [#48897610783](https://github.com/Mamoussa1966/free-chat-app/actions/runs/48897610783) confirms that Android 6 boots, installs v1.0.16, and resumes `MainActivity`, but WebView rejects the Streamlit host with `Trust anchor for certification path not found`. API 26 and API 35 are already PASS and are not repeated.
3. The earlier API 23 raw TLS probe to `ai-council-cloudflare-canary.electroplating-engineer.workers.dev` passed TLS 1.2, default platform trust and hostname verification, but it sent no HTTP request and did not test Streamlit proxying. It cannot be treated as evidence that a new application proxy works. [Probe run #48607859922](https://github.com/Mamoussa1966/free-chat-app/actions/runs/48607859922).
4. The existing Worker source is health-only: it serves `/` and `/health`, returns 404 for other paths, and performs no upstream fetch. The existing Worker was not edited.
5. The repository's [Worker Admin gateway documentation](https://github.com/Mamoussa1966/free-chat-app/blob/gitops-v0.4-final/docs/CLOUDFLARE_WORKER_ADMIN_GATEWAY.md) says the Individual Workers Editor role can deploy existing selected Workers but cannot create a Worker. Its operator allow-list is empty by default; Production operator enrollment, a Production Cloudflare token and Production gateway activation are separate guarded operations. The current read-only controlled-account report [#48897610793](https://github.com/Mamoussa1966/free-chat-app/actions/runs/48897610793) is `PARTIAL_UNVERIFIED`; Cloudflare Free-plan entitlement and account-wide charges are not proven.
6. The current session exposes GitHub repository operations and read-only Cloudflare account evidence only. It exposes no Cloudflare account write/deploy action. Plugin discovery did not return a Cloudflare account-management integration. The repository's [cloudflare-canary-check.yml](https://github.com/Mamoussa1966/free-chat-app/blob/gitops-v0.4-final/.github/workflows/cloudflare-canary-check.yml) is explicitly a credential-free Wrangler dry-run; the Controlled Account workflow uses `CLOUDFLARE_READONLY_API_TOKEN` and asserts `worker_deploy_or_settings_writes=false`.
7. Current Cloudflare documentation states that Workers Free includes 100,000 requests/day and 10 ms CPU per invocation; Workers Paid has a minimum $5/month account charge. Workers Builds Free has 3,000 build minutes/month. These are published plan limits, not proof of this account's selected plan or available budget. Cloudflare's [Create Worker API](https://developers.cloudflare.com/api/workers/methods/create/) accepts Workers Admin or Workers Scripts Write; Cloudflare's [role documentation](https://developers.cloudflare.com/workers/authorization/workers/) says creating new Workers requires product-level Admin, while the Individual Workers Editor is scoped to existing Workers.

## Execution outcome

**BLOCKED BEFORE ANY CLOUDFLARE WRITE.** The new Worker was not created or deployed. No Cloudflare credential was requested, exposed, widened or changed. No token, operator, Worker allow-list row, billing setting, Workers plan, DNS setting, production Worker, production traffic, APK or application source was modified. No GitHub Actions rerun, provider inference, paid browser automation, or paid operation was performed.

The blocker is not a failed Worker build or a failed proxy test. It is the absence of a usable Cloudflare write/deploy channel together with the lack of independently verified $0 account-plan status. A dashboard-backed Workers Build setup for the new Worker, or a separately approved and properly scoped Cloudflare product-level create permission, is required before provisioning. Do not try to route creation through the existing Individual Workers Editor gateway; it cannot create a new Worker.

## Next safe execution path

1. Establish account-level Workers plan and billing status using a permitted read-only Cloudflare account interface; do not infer Free/$0 from missing usage records or HTTP 403 responses.
2. Create the new Worker through Cloudflare's supported dashboard flow (Create application → GitHub) using its own repository root and `workers.dev` hostname, or provide a connected Cloudflare management integration capable of the exact creation operation. Do not paste API tokens into chat.
3. Once the Worker exists, scope deployment to that Worker only, retain the existing health-only Worker unchanged, and use a non-production URL for proxy tests.
4. Validate HTTP, redirects, cookies, Streamlit WebSocket upgrade/session, Turnstile, file upload and Android API 23 WebView trust/hostname validation. A successful TLS handshake alone is insufficient.
5. Only after the isolated proxy passes and zero-cost limits are verified should a separate task consider changing the Android app's WebView URL or publishing a new APK.

## Decision preservation

Owner release decision `PUBLIC BETA — GO` and G9 `CLOSED — PASS WITH RECORDED RESIDUALS` are unchanged. This preflight does not reopen either gate, and it does not change the existing API 26/API 35 PASS results or API 23's recorded BLOCKED status.
