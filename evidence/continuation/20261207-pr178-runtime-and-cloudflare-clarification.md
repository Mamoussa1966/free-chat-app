# AI Council — Runtime attestation and Cloudflare evidence clarification

**Date:** 2026-12-07  
**Repository:** Mamoussa1966/free-chat-app  
**Production branch:** `gitops-v0.4-final`  
**Verified Production SHA:** `13f0224110b6e61a347ed976484897bc1d6488e5`  
**Phase 4 PR:** #178, CLOSED / MERGED  
**Scope:** read-only evidence classification; no Production or Cloudflare mutation

## 1. Live Streamlit Runtime — owner attestation accepted

The owner supplied the live Runtime diagnostic for the exact current Production SHA:

- Runtime checkout commit: `13f0224110b6e61a347ed976484897bc1d6488e5`
- Source: `git_rev_parse_HEAD`
- Reference branch: `gitops-v0.4-final`
- Process start: `2026-12-07 13:53:25 AST` / `2026-12-07 10:53:25 UTC`
- PID: `292`
- Process metadata source: `linux_procfs`
- HOTFIX123 Release Identity Gate: `PASS`
- Frozen Provider: `V22.1-HOTFIX123.2-SINGLE-REQUEST-DETERMINISM-LIVE-CASCADE`
- Runtime Match: `True`
- V26.3: `Authoritative Conversation Persistence · Message→Request→Round Chain`
- HOTFIX145: `Core Preserved`

The protected GitHub Production branch was independently re-read and its SHA exactly matches the owner-supplied Runtime checkout SHA.

**Classification:** `PASS_OWNER_ATTESTED_EXACT_PRODUCTION_SHA_MATCH`.

**Provenance limit:** Runtime/process values, PID and `linux_procfs` metadata are owner-supplied. GitHub Production ref equality was independently checked. The assistant did not directly inspect the hosted process table or `/proc`. This is point-in-time evidence for the process started at the supplied time, not a guarantee after a future host restart.

## 2. Cloudflare Controlled Account — correctly retained as PARTIAL_UNVERIFIED

The existing read-only account workflow is bound to the exact Production SHA above:

- Workflow run: [#47802284801](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47802284801)
- Workflow execution: `success`
- Internal report classification: **`PARTIAL_UNVERIFIED`** — not PASS
- Report SHA-256: `7fe32d323293d7c1d1a2b34fbc2c4c3c5d0dd0dbfee114e10820bec537d86623`
- Artifact: `16051597025`
- Artifact digest: `sha256:3076e9ace9eea1a6e4bf9b36c173fce6fd95fb197f928b837dc6e3530089430f`

### Confirmed read results

- Worker health: HTTP 200 / PASS.
- Worker deployments: HTTP 200; one active serving version at 100% traffic.
- Workers Analytics: HTTP 200; nine adaptive rows returned, aggregate 9 requests, 0 errors and 0 subrequests in the returned rows.
- Workers AI adaptive Analytics: HTTP 200; one row, estimated 181.7674 neurons and 10 estimated inferences over the 31-calendar-day window. This is an Analytics estimate, not a billable-usage meter.
- Worker observability/settings reads: PASS.
- Worker-level `usage_model`: `standard`. The report's own schema marks this as a Worker execution setting, not an account-plan field.
- Subscriptions and billing-history endpoints: HTTP 200, zero records returned.
- Credits endpoint: HTTP 200, `has_record=false`.
- Spend-policy endpoint: HTTP 200, zero policies returned.

### Unverified / mismatched reads

- Billable Usage v2 `Metric=usage`: HTTP 403.
- Billable Usage v2 `Metric=cost`: HTTP 403.
- Billing profile: HTTP 404.
- Unpaid-invoice endpoint: HTTP 404.
- Active Worker version/source mapping: `MISMATCH_ACTIVE_VERSION_NOT_BUILT_FROM_CURRENT_PRODUCTION_SHA`; one active version was not mapped to the successful official Workers Builds check for the latest commit touching the Worker source directory.
- The report therefore does not establish a complete billable usage result, a rated cost total, the active account plan, or zero cost.

### Additional cost interpretation

Cloudflare's current pricing documentation says the Workers Paid plan has a minimum charge of USD 5 per month per account, and that users on Workers Paid have access to the Standard usage model. Enterprise accounts use their contractual usage model. Consequently, the returned Worker setting `usage_model=standard` is a **billing-risk signal that requires caution**, not proof of a current invoice or a definitive account-plan classification. Combined with HTTP 403/404 and empty billing/subscription responses, it is not valid to state that the account is Free or that cost is zero.

Cloudflare documents the Billable Usage dashboard as available to Pay-as-you-go accounts only. Its v2 query API is Alpha/Restricted. A separate v1 Alpha `GET /billable-usage/info` endpoint is documented to return a `covered` boolean and subscription metadata; it was **not queried** in the inspected report and no result is inferred from it.

References:
- [Cloudflare Workers pricing](https://developers.cloudflare.com/workers/platform/pricing/)
- [Monitor billable usage](https://developers.cloudflare.com/billing/manage/billable-usage/)
- [Cloudflare billable usage API](https://developers.cloudflare.com/api/resources/billing/subresources/usage/)
- [Cloudflare API token permissions](https://developers.cloudflare.com/fundamentals/api/reference/permissions/)

## 3. Resolution and status boundary

- The Runtime identity point is **CLOSED — PASS_OWNER_ATTESTED_EXACT_PRODUCTION_SHA_MATCH** for SHA `13f0224110b6e61a347ed976484897bc1d6488e5`.
- The Cloudflare report is **CLOSED AS A CORRECTLY CLASSIFIED EVIDENCE RESIDUAL — PARTIAL_UNVERIFIED**. It is not converted to PASS and is not represented as zero cost.
- This does not reopen G9, change the owner’s separate `PUBLIC BETA — GO` decision, or turn any previously closed gate into a pending action.
- No token was read or changed, no permission/scope was changed, and no account, billing, subscription, Worker, deployment, traffic, secret, database, Auth or RLS mutation was performed.
- No workflow was re-run, and no provider/API inference or paid operation was initiated during this inspection.
- No Cloudflare Worker deployment is claimed.

## 4. Anti-repeat

The Runtime attestation for SHA `13f0224110b6e61a347ed976484897bc1d6488e5` is complete. Do not request its SHA, process start, PID or procfs metadata again for this exact SHA. Do not repeat the successful Phase 4 tests or the Controlled Account workflow without a material new input, authorized read scope, new source change or concrete regression.

The Cloudflare classification remains `PARTIAL_UNVERIFIED` until new authoritative billing/usage and Worker-version evidence actually changes it. An empty result, HTTP 403/404, or successful workflow execution alone cannot establish zero cost.
