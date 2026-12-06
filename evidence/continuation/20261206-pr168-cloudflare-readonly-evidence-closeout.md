# PR #168 — Cloudflare current-Production read-only evidence path

Date: 2026-12-06
Repository: Mamoussa1966/free-chat-app
Production branch: `gitops-v0.4-final`
Production HEAD during review: `34dda3899e9e8ea755c907b230e5c0aaa89ab4a2`

## Problem and root cause

The successful Production Status Report workflow is GitHub/CI-only. It does not contain Cloudflare account access and therefore cannot create Cloudflare account usage/billing/Workers AI evidence.

The existing `.github/workflows/controlled-account-acceptance.yml` already uses the `acceptance-readonly` GitHub Environment and named read-only Cloudflare/Supabase credentials. Before this PR, it ran only on a daily schedule or owner-triggered `workflow_dispatch`; it had no automatic Production-push trigger. Consequently the newest Cloudflare account snapshot remained historical at Worker-observability SHA `56d17132a15305ed9a6af592c0e5d23458f162fb`.

A second mismatch was found: active Cloudflare Worker builds were compared with the whole-app Production HEAD. The latest commit in the Worker source folder is `56d17132a15305ed9a6af592c0e5d23458f162fb`, while newer Production commits changed only the Streamlit application/UI. Comparing the Worker build with whole-app SHA therefore treats an unchanged Worker as stale.

The legacy Billable Usage v1 GET returned HTTP 403 in the earlier account report.

## PR #168

- PR: https://github.com/Mamoussa1966/free-chat-app/pull/168
- Title: `fix(cloudflare): bind read-only account evidence to current Production`
- State: OPEN / READY FOR REVIEW; not merged.
- Branch: `fix/cloudflare-current-head-readonly-evidence-20261206`
- Final PR head at record time: `74473b6651fae0f61a9539eef6fdb963310b38eb`
- Base / live Production HEAD: `34dda3899e9e8ea755c907b230e5c0aaa89ab4a2`
- Compare: 13 commits ahead / 0 behind.
- No review submissions or inline threads were recorded at the time of this snapshot.

### Proposed implementation in the PR

1. Add a push trigger to the existing account acceptance workflow for `gitops-v0.4-final`, with an owner/repository/ref guard. The daily schedule and owner-only manual dispatch remain.
2. Continue recording the exact whole-app Production SHA. Separately resolve the latest commit that touched `cloudflare/ai-council-cloudflare-canary` and compare active serving Worker versions with the official Cloudflare Workers Builds check for that Worker-source commit. This prevents unrelated Streamlit/UI changes from invalidating Worker build provenance.
3. Replace the legacy GET with Cloudflare Billable Usage v2 read-only POST queries over a bounded 30-day UTC window:
   - `Metric=usage`, daily granularity, for metered usage quantities (including free-tier covered quantities).
   - `Metric=cost`, with no granularity, to preserve native rated breakdowns and currency values. Cloudflare documents that DAILY cost granularity sums only USD-held cost and can understate a total when other credit types are present.
4. Extend Workers AI adaptive Analytics from a single UTC date to a 31-calendar-day range. This is an Analytics estimate, not an invoice/billing meter.
5. Add privacy-preserving projections, tests for empty/error/malformed records, tests that embedded workflow Python parses, and a contract test that JSON list parsing is explicitly opted into only for the Worker-source-history endpoint.

### Fail-closed interpretation

- No rows for usage remains `NO_ROWS_RETURNED_NOT_ZERO_USAGE`.
- No rows for cost remains `NO_ROWS_RETURNED_NOT_ZERO_COST`; Cloudflare says the cost metric is available only when the underlying usage source is ClickHouse and other sources return empty results.
- Workers AI adaptive Analytics remains an estimate, not a billing meter.
- No zero-use, zero-cost, or Free-plan assertion is inferred from empty data, 403 responses, or unavailable sources.
- The final Cloudflare account report will be bound to the actual Production SHA and will separately record the Worker-source commit.

## Exact-head verification

Final PR head: `74473b6651fae0f61a9539eef6fdb963310b38eb`.

- Exact-head push AI Council CI run #47663211607: SUCCESS.
- Exact-head pull_request AI Council CI run #47663217636: IN_PROGRESS at the time of this record; do not claim it passed.
- Run #47663211607 test suite: 1,229 passed, 3 skipped.
- HOTFIX164.30 release identity gate: PASS.
- Isolated release candidate build, ZIP integrity, SHA-256 sidecar verification, and CI artifact upload: SUCCESS.
- Push CI artifact ID: `15993099348`; SHA-256: `69751b2f686c970249f3f6d2051cab88cd03dcec822825192231618b088e69e6`.
- Artifact content contains a CI candidate only; it is not a Cloudflare account report and does not run Cloudflare account queries.

## Safety / owner authorization boundary

- Strict $0 preserved. No provider/inference calls or Workers AI inference.
- No Cloudflare Worker deployment/source/config/traffic mutation, Billing configuration change, token/secret rotation, permission change, Production DB/Auth/RLS mutation, or Supabase mutation.
- Existing GitHub Environment secret and variable names are used; values are not printed or persisted.
- PR #168 is review-only. No merge or deployment is authorized by this record.
- The current Cloudflare account/usage/billing/Workers AI evidence remains **UNVERIFIED_ON_CURRENT_HEAD** until the owner authorizes merge and the read-only workflow runs on the resulting exact Production ref and its sanitized artifact is inspected.
- After merge, the automatic owner-originated Production push trigger should run the report. If the event actor is not the repository owner or the scheduled/manual route is required, the owner can use the preserved manual workflow path. The stored token needs Cloudflare `Billing Read` for Billable Usage v2; `Billing Edit` is not required. A missing scope or unsupported cost source must remain UNVERIFIED, not be worked around with a write scope.
- Existing G9 disposition remains CLOSED — PASS WITH RECORDED RESIDUALS. Owner release decision **PUBLIC BETA — GO** remains unchanged.

## PR #159 reuse decision

PR #159 was inspected before creating this PR. It is closed, its branch is 5 commits behind and 1 commit ahead of Production, and its changes concern the live dispatch allowlist and its tests, not Cloudflare. Reusing it would combine unrelated changes and risk overwriting history. Therefore PR #168 is intentionally a separate Cloudflare-only change, consistent with the owner's safe-reuse condition.

