# AI Council — Cloudflare evidence resolution (2026-12-07)

## Executive result

- Active Worker version-to-source/traffic mapping is **PASS and closed** for Production `b73c6f3d86bb3eb4e17ab8f75ba328ccc87021e5`.
- Billing plan, charges and exact zero-cost status remain **NOT VERIFIED**. The available Billable Usage V1 dataset explicitly returns `covered=false`; V2 is restricted (HTTP 403 / code 1171); billing profile and unpaid-invoice detail return HTTP 404. None proves zero charges or a Free plan.
- The Worker setting is `usage_model=standard`, a **Paid/Enterprise risk signal** under Cloudflare's current pricing docs. Workers Paid has a $5/month minimum. Do not label the Cloudflare account zero-cost until plan/charge evidence is authoritative.

## PRs and production

- PR #182: https://github.com/Mamoussa1966/free-chat-app/pull/182 — merged by squash at `ab79de8738f1738f727d566a73650fc36ea3fdf0` (2026-12-07T13:20:50Z). It introduced read-only V1 billing fallback, sanitized usage aggregation and exact Production-SHA build-check reconciliation. PR-head CI #47829254149: SUCCESS, 1,265 passed / 3 skipped; candidate SHA-256 `79c318b1d577aef95e6e8c4a8447393f3383c42941625c00dff6446ba6d20507`.
- The first #182 post-merge artifact exposed an early-exit bug: an empty pre-fetch placeholder prevented the Cloudflare Deployments GET. This was corrected by PR #183.
- PR #183: https://github.com/Mamoussa1966/free-chat-app/pull/183 — merged by squash at `b73c6f3d86bb3eb4e17ab8f75ba328ccc87021e5` (2026-12-07T13:26:15Z). PR-head CI #47830380412: SUCCESS, 1,266 passed / 3 skipped; candidate SHA-256 `1b65030674953b6f4da98b6f2943ab147e8a64249bfe09f116f31e9e2995ccda`.
- GitHub confirms Production `gitops-v0.4-final` is IDENTICAL to `b73c6f3...`. Exact push runs: AI Council CI #47830549284, HOTFIX164.15 #47830549289, HOTFIX164.16 #47830549343, HOTFIX164.17 #47830549433 and Controlled Account #47830549484 — all SUCCESS.

## Final Controlled Account artifact

- Run: https://github.com/Mamoussa1966/free-chat-app/actions/runs/47830549484 — workflow SUCCESS.
- Source SHA: `b73c6f3d86bb3eb4e17ab8f75ba328ccc87021e5`.
- Artifact ID `16063678337`; artifact digest `sha256:101e38fde70793e6cd5fe0727b93a167f02747932da46863a94241fcdb116d5f`.
- Sanitized JSON raw SHA-256 `4ab1792f43caa32b3220c8d04caad7b6f48a83521bf335dd57066f47f4881ec8`.
- Internal report SHA-256 `3d65e2074d29fbf04ed6fa1633652c7d10bbe832a5f069f4a2daae9a2bf55cdc`.
- Overall status `PARTIAL_UNVERIFIED`; the only required unverified item is V1 dataset coverage. Billing profile/invoice 404s remain separately marked optional-unverified.

## Worker mapping — PASS

- Cloudflare Deployments GET HTTP 200, deployment status PASS; latest active deployment created `2026-12-07T13:26:50.68367Z`.
- Exactly one active serving version, traffic 100%.
- GitHub check-runs HTTP 200, 7 returned / 7 total. Reconciliation succeeded on attempt 4 after 30 seconds.
- Mapping: `PASS`; active versions 1, mapped versions 1, successful Cloudflare build checks 1, Production branch matches 1, Production commit matches 1, total traffic 100%, mismatch reasons empty.
- Matched build outcome `success`, branch `gitops-v0.4-final`, exact Production commit `b73c6f3...`. Worker subtree last-touch SHA `56d17132a15305ed9a6af592c0e5d23458f162fb` is recorded separately from the Production build-trigger SHA.
- This closes the former Worker active-version/source mismatch for this exact Production SHA. No manual Worker deploy, rollback or traffic mutation occurred.

## Billing and zero-dollar status — NOT VERIFIED

- V2 usage and cost each HTTP 403; sanitized Cloudflare error code `[1171]`. No raw error messages or payloads exported.
- V1 info HTTP 200; `covered=false`; zero subscription rows. V1 usage rows were not requested because the account is outside this endpoint's coverage.
- Billing profile HTTP 404; unpaid invoices HTTP 404. These are not zero-balance/no-invoice results. Subscription/history returned zero rows; this does not prove no charge.
- Workers AI adaptive analytics: estimate only, about 181.7674 neurons / 10 inferences over 31 days; not a billing meter.
- Worker setting `usage_model=standard`. Cloudflare docs state Workers Paid customers have access to Standard; Enterprise accounts use a contract-defined usage model. Workers Paid has a $5/month minimum. This is a Paid/Enterprise risk signal, not a definitive current plan or invoice; do not assert zero cost.
- The allowlisted model `@cf/zai-org/glm-4.7-flash` is listed as available on Workers Free, with a 10,000-Neuron/day no-charge allocation. That does not remove a separate Workers Paid plan or other Cloudflare charges.
- Official docs: https://developers.cloudflare.com/api/resources/billing/subresources/usage/ ; https://developers.cloudflare.com/billing/manage/billable-usage/ ; https://developers.cloudflare.com/workers/platform/pricing/ ; https://developers.cloudflare.com/workers-ai/platform/pricing/ ; https://developers.cloudflare.com/workers-ai/models/glm-4.7-flash/ .

## Safety and final classification

- No provider inference, paid API call, Worker deployment/rollback, traffic change, token/scope/permission change, account/billing mutation, secret change, or Production DB/Auth/RLS write occurred.
- Cloudflare queries were read-only; existing V2 POSTs are fixed billable-usage read queries, not mutations.
- **Worker mapping: CLOSED — PASS** for `b73c6f3...`.
- **Billing / exact Workers plan / $0 guarantee: OPEN — NOT VERIFIABLE from current read-only dataset.** An authoritative plan/charge response is needed; PR merge does not authorize a billing or token-scope mutation.
- Owner release decision remains `PUBLIC BETA — GO`; G9 remains `CLOSED — PASS WITH RECORDED RESIDUALS`.
