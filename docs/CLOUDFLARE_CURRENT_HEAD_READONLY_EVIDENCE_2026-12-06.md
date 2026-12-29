# Cloudflare current-Production read-only evidence — 2026-12-06

## Problem identified

The production status report workflow only reads GitHub branch/CI metadata. It does not have a Cloudflare account token and cannot produce account usage or billing evidence.

The separate workflow `.github/workflows/controlled-account-acceptance.yml` already performs sanitized, read-only Supabase and Cloudflare checks, but before this change it ran only on a daily schedule or owner-triggered `workflow_dispatch`. It did not run automatically after a merge to `gitops-v0.4-final`. The latest available account snapshot was therefore bound to the older Worker-observability commit `56d17132a15305ed9a6af592c0e5d23458f162fb`, rather than the later Production HEAD.

## Changes proposed in this PR

1. Run the controlled account workflow on owner-originated pushes to `gitops-v0.4-final`, while retaining its scheduled and owner-only manual paths and the `acceptance-readonly` GitHub Environment.
2. Record the live application Production SHA and resolve the latest commit touching `cloudflare/ai-council-cloudflare-canary` separately. Map each active Cloudflare serving version to the latest Worker-source commit's official Cloudflare Workers Builds check. A Streamlit-only/UI-only commit must not falsely make an unchanged Worker source appear stale.
3. Replace the legacy billable-usage GET query with Cloudflare's documented read-only Billable Usage v2 POST query, using two fixed metrics over the same bounded 30-day UTC window:
   - `Metric=usage` for metered quantities, including quantities covered by free-tier allowances.
   - `Metric=cost` for rated cost records without `Granularity`, preserving native rated breakdowns and currencies. Cloudflare documents that `DAILY` cost granularity sums only USD-held cost and can understate a total when other credit types are present.
4. Expand Workers AI adaptive Analytics from a single UTC date to a 31-calendar-day date range. This remains an Analytics estimate, not a billing meter.
5. Store only allowlisted aggregate totals, product families, units, currency totals and status flags. No invoice IDs/URLs, billing addresses, payment details, account IDs/names, raw result rows, API tokens or secrets are emitted.

## Important interpretation rules

- Cloudflare documents Billable Usage v2 as a read-only POST operation requiring the account-level `Billing Read` permission. POST is used to supply the fixed query body; it is not a mutation.
- The usage metric returns metered quantities, including free-tier consumption. A returned quantity does not imply a charge.
- Cloudflare documents that cost rows are populated only when the underlying data source supports the cost metric. An empty cost result is recorded as `NO_ROWS_RETURNED_NOT_ZERO_COST`, not zero cost.
- An empty usage result is `NO_ROWS_RETURNED_NOT_ZERO_USAGE`, not zero usage.
- Workers AI Analytics rows are estimates and not an invoice meter. Missing or empty rows remain unverified rather than being converted to zero.
- The app Production SHA remains separately recorded in the report, even when the active Worker source SHA is older because its source directory has not changed since that commit.

## Safety and release boundary

- Strict $0: no inference/provider call, Workers AI inference, paid operation, Worker deployment, traffic change, Worker settings change, Billing configuration change, secret change, permission change, Production database write, Auth/RLS change or Supabase/Cloudflare mutation is performed.
- Existing GitHub Environment secrets and variables are referenced by name only; their values are never read into logs or artifacts.
- The workflow remains read-only and is owner-gated on Production pushes and manual dispatch.
- This PR does not merge itself. The push-triggered current-HEAD Cloudflare report will run only after the owner authorizes and merges the change into the Production branch. Until that exact run and artifact exist, current-HEAD Cloudflare evidence remains UNVERIFIED.
- Existing G9 disposition remains CLOSED — PASS WITH RECORDED RESIDUALS until new current-HEAD evidence is collected and reviewed.


Cloudflare API reference verified 2026-12-06: the read-only query endpoint documents that setting cost granularity can aggregate across tiers and only sum USD-held cost, while an ungrouped cost query returns each rated breakdown. Source: https://developers.cloudflare.com/api/resources/billing/subresources/usage/methods/query_account_usage_v2/.


---

## 2026-12-29 follow-up — current-head Cloudflare account evidence remains unavailable

The earlier sections describing push-triggered current-head collection were proposals/historical context, not the active workflow trigger at this checkpoint.

- The production copy of `.github/workflows/controlled-account-acceptance.yml` is currently `workflow_dispatch` only. Its job is owner-gated to the repository, Production branch `gitops-v0.4-final`, actor `Mamoussa1966`, and the `acceptance-readonly` environment.
- PR #547 merge SHA is `c7de0d9b35d0aa410c94cf3547b171ac10bbab09`. No controlled-account workflow run or fresh account/billing artifact for that SHA was found in the inspected production runs.
- The latest available account evidence remains this 2026-12-06 read-only snapshot. G9 remains CLOSED — PASS WITH RECORDED RESIDUALS. Account-wide zero-usage/zero-cost is not newly proven; retain `PARTIAL_UNVERIFIED` where specified.
- The separate read-only production status report #52402408738 reads GitHub workflow metadata only; it does not query Cloudflare account or billing data.
- No Cloudflare Worker deploy, traffic/configuration change, billing/secret/permission change, inference or database write was performed for PR #547. This follow-up records the evidence gap and does not trigger the owner-only account workflow or alter Cloudflare.



## 2026-12-29 follow-up — PR #548 merge does not change Cloudflare account evidence

- PR #548 merged the Chairman timeline display-only fix at Production SHA `b72170210097df5a64693429767e0b23d476e119`. No Cloudflare Worker code, traffic, settings, account, billing, secrets, permissions, inference or controlled-account workflow was changed or invoked.
- The live public Runtime Identity page reports the exact Production Git SHA and complete application source bundle; this is application deployment evidence only, not Cloudflare account/billing evidence.
- The production controlled-account acceptance workflow remains owner-gated/manual `workflow_dispatch`. No new account-level usage or billing read was performed for PR #548.
- Latest account evidence remains the 2026-12-06 read-only snapshot. G9 remains CLOSED — PASS WITH RECORDED RESIDUALS. Account-wide Free/zero-billing remains `PARTIAL_UNVERIFIED`; no empty report or app runtime probe is treated as proof of zero cost.
- Strict $0 / no Paid fallback / no Local Engine remains mandatory. No Cloudflare, billing, secrets, permission, Worker, traffic or Supabase mutation was made.
