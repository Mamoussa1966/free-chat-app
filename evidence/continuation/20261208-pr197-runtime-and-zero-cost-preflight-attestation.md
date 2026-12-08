# AI Council — Production Runtime and zero-cost preflight attestation after PR #197

Date: 2026-12-08 (Asia/Riyadh)  
Production branch: `gitops-v0.4-final`  
Exact Production HEAD: `f45d844b8344c2e851cb8ced5d3083fa7f6e987f`  
Authoritative evidence branch: `evidence/acceptance/20261202-1a9af6d-live-gate-review`  
Issue #79 checkpoint: [comment #7517983981](https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-7517983981)

## 1. Owner-supplied Runtime diagnostic

The owner supplied the current live Streamlit Runtime diagnostic:

```text
Runtime checkout commit: f45d844b8344c2e851cb8ced5d3083fa7f6e987f
المصدر: git_rev_parse_HEAD · الفرع المرجعي: gitops-v0.4-final.
وقت بدء عملية Streamlit الحالية: 2026-12-08 16:01:33 AST (الرياض UTC+03) · 2026-12-08 13:01:33 UTC · PID 293 · المصدر linux_procfs.
HOTFIX123 Release Identity Gate: PASS • Frozen Provider=V22.1-HOTFIX123.2-SINGLE-REQUEST-DETERMINISM-LIVE-CASCADE • Runtime Match=True
V26.3: Authoritative Conversation Persistence · Message→Request→Round Chain · HOTFIX145 Core Preserved
```

GitHub's REST branch-ref endpoint was independently read during this review. `refs/heads/gitops-v0.4-final` points to the same exact SHA `f45d844b8344c2e851cb8ced5d3083fa7f6e987f`.

Classification: **PASS — OWNER-ATTESTED EXACT PRODUCTION SHA MATCH**.

- Runtime source: `git_rev_parse_HEAD`.
- Reference branch: `gitops-v0.4-final`.
- Runtime Match: `True`.
- Process started: `2026-12-08 16:01:33 AST / 13:01:33 UTC`.
- PID: `293`; process metadata source reported by owner: `linux_procfs`.
- HOTFIX123 Release Identity Gate: `PASS`.
- Frozen Provider: `V22.1-HOTFIX123.2-SINGLE-REQUEST-DETERMINISM-LIVE-CASCADE`.
- V26.3 authoritative Message→Request→Round chain: `PRESERVED`.
- HOTFIX145 Core: `PRESERVED`.

The in-app diagnostic and process metadata are owner-supplied. GitHub Production SHA equality was independently verified. No independent remote process-table or `/proc` inspection is claimed. This is a point-in-time attestation; do not request or repeat the diagnostic for this same process/SHA. Re-attest only after a process restart or a new Production SHA.

## 2. Owner-supplied local Dispatch Preflight

The owner supplied the local snapshot captured at `2026-12-08T13:01:51.412127+00:00`:

- Schema: `zero-cost-dispatch-preflight/v1`.
- `provider_api_calls=0`.
- `network_requests=0`.
- `billing_probes=0`.
- `execution_authority=EXISTING_DISPATCH_TIME_POLICY_ONLY`.
- `readiness=NO_PROVIDER_SELECTED`.
- `selected_provider_keys=[]`.
- `blocked_selected_provider_keys=[]`.
- `external_billing_plan=NOT_VERIFIED_BY_LOCAL_PREFLIGHT`.

Gemini seat 2 is locally `eligible=true`, with six explicit candidates in the returned order:

1. `gemini-3.8-flash`
2. `gemini-3.7-flash`
3. `gemini-3.6-flash`
4. `gemini-3.5-flash-lite`
5. `gemini-3-flash-preview`
6. `gemini-3.1-flash-lite`

The other seats remain fail-closed: ChatGPT/OpenAI, Claude, Grok, Kimi and DeepSeek are blocked because their API access is not permanently free under the project's policy; Cloudflare Workers AI is blocked because account-level Workers Free/$0 entitlement is not independently verified.

Classification: **PASS — LOCAL GEMINI ELIGIBILITY; NO PROVIDER SELECTED; NO DISPATCH**.

This preflight is local-only. It confirms the candidate configuration and dispatch gate result; it does not prove external billing entitlement and is not a live Gemini response.

## 3. Exact Production source, PR and CI cross-checks

- PR #197 is merged to Production. Its merge commit and current protected Production HEAD are `f45d844b8344c2e851cb8ced5d3083fa7f6e987f`; parent was `eb31d1f462f76cad9dfc1f4c4ec6845d521be244`.
- PR #197 exact-head AI Council CI #48063419061: **SUCCESS**.
- Exact merge-SHA Production checks: AI Council CI #48063656523, HOTFIX164.15 #48063656420, HOTFIX164.16 #48063656493, HOTFIX164.17 #48063656401, and read-only Controlled Account workflow #48063656777: **SUCCESS** as workflow outcomes.
- Controlled Account artifact #16168639116 report remains `PARTIAL_UNVERIFIED`; its successful collection workflow is not an account billing PASS.
- The current `providers.py` file at `f45d844b8344c2e851cb8ced5d3083fa7f6e987f` was read directly. It still defines `CLOUDFLARE_WORKERS_AI_RELEASE_HOLD = True` and retains the explicit dispatch block when account-level Workers Free/$0 is not proven. The PR #197 diff did not remove this hold.

## 4. Residuals and safety boundary

- Cloudflare Workers Free/account-wide zero-dollar entitlement remains **NOT INDEPENDENTLY VERIFIED**. The latest sanitized account report continues to show missing/inaccessible billing evidence and unresolved Workers AI billable usage/cost. Keep the Cloudflare release hold active.
- No provider was selected. No Gemini or other provider request was made in this attestation.
- No billing probe, paid operation, key/Secret/config write, Production source change/deployment, Supabase/Auth/RLS/database write, Cloudflare Worker/account/permission mutation, or production conversation write occurred.
- No successful Production CI or prior Gemini smoke was repeated.

The owner's separate release decision remains **PUBLIC BETA — GO**. G9 remains **CLOSED — PASS WITH RECORDED RESIDUALS**. The technical residual for Cloudflare stays visible and does not overwrite the owner's release decision. Strict $0 and fail-closed dispatch remain in force.
