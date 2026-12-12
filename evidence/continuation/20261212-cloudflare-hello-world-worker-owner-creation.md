# Cloudflare isolated Worker — owner-reported Hello World creation

**Date:** 2026-12-12  
**Evidence class:** OWNER-REPORTED DASHBOARD OBSERVATION  
**Scope:** isolated API 23 compatibility Worker only

## Observation

The owner reports that, after selecting **Deploy** on Cloudflare's **Deploy Hello World** screen with the Worker name `ai-council-streamlit-compat`, Cloudflare redirected to:

`https://dash.cloudflare.com/1171975142d29fc55425b752629bb8bd/workers/services/view/ai-council-streamlit-compat/production`

The owner supplied the page URL and stated that the redirect occurred immediately after Deploy. The preceding Cloudflare page showed the Hello World starter Worker source and Worker name `ai-council-streamlit-compat` as Available.

This is recorded as an owner-reported creation/deployment of the temporary Hello World Worker. The assistant did not authenticate to or independently inspect the Cloudflare dashboard.

## What this proves — and does not prove

- A dedicated Cloudflare Worker service named `ai-council-streamlit-compat` was created through the dashboard flow, according to the owner's report.
- This is **not** deployment of the repository's Streamlit compatibility proxy.
- The GitHub repository/branch connection is not yet confirmed.
- No public `workers.dev` URL was supplied or independently verified in this observation.
- The Worker health route, Streamlit landing page, redirects, cookies, XSRF requests, uploads, WebSocket/session continuity, and Android API 23 WebView acceptance remain untested.
- Account Free/Paid entitlement and account-wide zero-cost status remain **PARTIAL_UNVERIFIED**. Successful navigation to the service page is not evidence of a zero-cost plan or $0 account-wide usage.
- No conclusion is made about the existing `ai-council-cloudflare-canary` beyond the intended isolation boundary; no change to it was requested or performed by the assistant.
- Android APK `v1.0.17`, app source, Production branch, TLS validation, custom domains, DNS and production traffic were not changed by the assistant.

## Exact known boundaries

- Worker: `ai-council-streamlit-compat`
- Intended host: dedicated `workers.dev` endpoint only
- Production Git branch snapshot: `gitops-v0.4-final` at `4b0311ba75a5d4e30ca80a45c0c1a6962b1fc405`
- Implementation PR: [#252](https://github.com/Mamoussa1966/free-chat-app/pull/252), open/unmerged at the time of this note
- PR #252 exact-head checks: Cloudflare Worker contract/dry-run workflow and AI Council CI both SUCCESS
- Existing Cloudflare account report: `PARTIAL_UNVERIFIED`

## Next safe action

Inspect only the new Worker's **Settings → Builds** screen. Do not click **Connect**, reuse or modify the existing canary build token, authorize a repository connection, trigger a build/deploy, enable previews, add secrets/bindings, or change any billing/plan setting until the cost and token-scope constraints are resolved. Preserve the strict $0 boundary.

## Acceptance status

`OWNER_REPORTED_HELLO_WORLD_WORKER_CREATED`  
`COMPATIBILITY_PROXY_NOT_DEPLOYED`  
`API23_NOT_TESTED`  
`ZERO_COST_ENTITLEMENT_PARTIAL_UNVERIFIED`
