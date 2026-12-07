# PR #191 — Cloudflare Workers AI account-level Free evidence hold

Date: 2026-12-07  
Repository: `Mamoussa1966/free-chat-app`  
Production branch: `gitops-v0.4-final`  
Production SHA: `d55d0464a8cbcf85c315680dcc3efce34cdd8913`

## Decision

Cloudflare Workers AI is **hard-blocked at the Production provider policy boundary** until authoritative account-level Workers Free / $0 evidence is independently accepted. A local preflight may not infer account entitlement from a token, model allowlist, or manually configured owner flags.

## Production implementation

PR [#191](https://github.com/Mamoussa1966/free-chat-app/pull/191) was squash-merged at 2026-12-07 21:00:25 UTC.

- Feature head: `e9730653a211d318678cd80f7950d35ad6042480`
- Merge SHA: `d55d0464a8cbcf85c315680dcc3efce34cdd8913`
- Files changed: `providers.py`, `tests/test_cloudflare_workers_ai_policy.py`, `README.md`
- New constant: `CLOUDFLARE_WORKERS_AI_RELEASE_HOLD = True`.
- `provider_zero_cost_policy_block_reason` returns an explicit block when the Cloudflare seat is evaluated, even when the local API token, account ID, model allowlist and previous owner attestation flags are present.
- `get_model_candidates_for_dispatch` therefore returns no Cloudflare candidate; diagnostics fail closed before provider invocation.
- The allowlisted adapter/model remains in source for a future separately reviewed decision. Removing the hold requires documented authoritative account-level Free evidence; no local switch may bypass it.

PR #159 was inspected first. It is closed/unmerged, based on a stale Production SHA and carries an unrelated Gemini legacy compatibility change. Reusing it would mix policy scopes and risk weakening the stricter Gemini project/key binding in PR #188. A separate minimal PR was the safe path.

## Exact-head and post-merge checks

PR-head CI and push CI both passed after isolating three adapter-transport unit tests from the Production release-hold constant. The production eligibility/diagnostic tests retain the hold and assert no call reaches the provider.

Exact Production checks on `d55d046...`:

| Check | Run | Result |
|---|---:|---|
| AI Council CI / regression + release package | [#47917885001](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47917885001) | SUCCESS — 1,279 passed / 3 skipped |
| HOTFIX164.15 | [#47917884964](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47917884964) | SUCCESS; final publish sub-job skipped by its existing gate |
| HOTFIX164.16 | [#47917884898](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47917884898) | SUCCESS |
| HOTFIX164.17 | [#47917884993](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47917884993) | SUCCESS |
| Supabase Preview | Production merge check | SUCCESS |
| Cloudflare Workers Builds | Production merge check | SUCCESS |
| Controlled Account read-only | [#47917884938](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47917884938) | Workflow SUCCESS; internal report PARTIAL_UNVERIFIED |

The build and exact Production branch read confirm source/CI, not a current hosted Streamlit process attestation. The last owner Runtime process attestation (PID 293) belongs to the old SHA `3e1ac52...`; new Runtime identity on `d55d046...` is still NOT YET OWNER-ATTESTED.

## Latest account-level evidence — read-only

Controlled Account artifact #16102907567 was downloaded and inspected. Internal report SHA-256:

`2016810126e938cbdd8d4e2629e64e42a2a5fe42242fd9cc7f5c6d75b0848557`

Overall status: **PARTIAL_UNVERIFIED**.

Positive infrastructure observations:
- Canary deployment/source mapping PASS: one active serving version, 100% traffic, mapped to the official successful Workers Build check on exact Production SHA `d55d046...`.
- Canary health PASS: HTTP 200, service/release identity match.
- Observability setting object was returned; `observability_enabled=false`.
- `usage_model=standard` is Worker execution mode, not an account plan.

Account-plan/billing limitations:
- Subscriptions GET 200: zero returned records.
- Billing history GET 200: zero returned records.
- Credits GET 200: no record.
- Billing profile GET 404; unpaid invoice detail GET 404.
- Billable Usage V2 and Cost V2 each HTTP 403, error code 1171.
- Billable Usage V1 coverage: false / `NOT_COVERED_BY_V1_DATASET`.
- Workers AI billable usage and cost remain UNVERIFIED.
- Adaptive analytics estimate for the 31-day window: 10 inference calls and 181.7674 Neurons. The report explicitly labels this **not a billing meter**. It is historical analytics and is not attributed to PR #191.

These results do not prove Workers Free, no usage, no charges, or no payment liability. Green workflow status means the read-only report was collected and uploaded; the report's internal classification remains PARTIAL_UNVERIFIED.

## Safety and cost record

No provider inference/provider API call, billing probe or billing mutation, Cloudflare Worker setting/deployment/traffic mutation, Supabase Auth/RLS/database write, permission change, or secret read/write was performed by PR #191 or its post-merge checks. No paid service was used.

The source-level hold remains active. Do not remove it until account-level Workers Free entitlement and any applicable billing liability are established with authoritative evidence and documented in the Baseline.

## Gemini remains a separate unfinished task

The owner's paired Google AI Studio screenshots remain accepted as Free Tier/no billing evidence for exact project ID `gen-lang-client-0662159229`; no further screenshots are requested.

The key previously exposed in chat is treated as compromised and must never be reused. Follow Google's official leaked-key sequence: create a replacement key in the exact project, update the deployed app and verify it is active, then disable/delete the exposed key. Do not delete the old key before the replacement is confirmed active, because this may interrupt the app. Since 2026-05-28, new keys created in AI Studio are automatically Authentication keys; still confirm the replacement's Key Type is `AUTH`. Official guidance: https://ai.google.dev/gemini-api/docs/api-key. The assistant did not create, test, hash, store, transmit or configure a key and did not write Streamlit Secrets.

Owner-only next operations:

1. Create a replacement key under project `gen-lang-client-0662159229`; new keys created in AI Studio are Authentication keys by default since 2026-05-28, but confirm the replacement's Key Type is `AUTH`.
2. In Streamlit Community Cloud → app Settings → Secrets, update the replacement key and these bindings:
   - `GEMINI_API_ZERO_COST_CONFIRMED=true`
   - `GEMINI_PROJECT_ID=gen-lang-client-0662159229`
   - `GEMINI_API_ZERO_COST_CONFIRMED_PROJECT_ID=gen-lang-client-0662159229`
   - `GEMINI_API_ZERO_COST_CONFIRMED_KEY_SHA256=<offline SHA-256 of the replacement active key>`
   - `GEMINI_API_ZERO_COST_CONFIRMED_BILLING_TIER=FREE`
   - `GEMINI_API_ZERO_COST_CONFIRMED_KEY_TYPE=AUTH`
   - `GEMINI_FREE_MODELS=gemini-3.1-flash-lite`
3. Save the private Secrets and refresh/restart the app. Do not paste the key in chat, GitHub or a repository file.
4. Supply a fresh Runtime diagnostic and local Dispatch Preflight on Production SHA `d55d046...`. Only proceed when Gemini is eligible and `gemini-3.1-flash-lite` is the sole candidate.
5. Then run one generic one-round Gemini-only smoke, no attachments, no Bridge, prompt: `Reply with exactly GEMINI_OK and nothing else.` Verify the Google-returned `modelVersion`, `responseId`, allowed usage metadata, canonical Message→Request→Round linkage, and owner-scoped Supabase save/readback. Do not create/delete production canary rows.
6. Only after this smoke proves the replacement key is active should the owner disable/delete the exposed old key in Google Cloud Console. Never reuse it. Google's official guidance explicitly recommends proving the new key is active before disabling the old one to avoid app interruption.

Gemini inference has **NOT RUN**. The live Shared Context Bridge remains deferred because its current contract needs a distinct second eligible provider; DeepSeek and other non-permanent-free API seats remain blocked.
## Separate release decisions

- Owner decision: **PUBLIC BETA — GO** (unchanged).
- G9: **CLOSED — PASS WITH RECORDED RESIDUALS** (unchanged).
- Technical dispatch: Cloudflare hard-blocked pending account Free evidence; Gemini pending safe key replacement/configuration and a fresh current-SHA local preflight.
- Strict $0 and no paid/provider calls remain mandatory.
