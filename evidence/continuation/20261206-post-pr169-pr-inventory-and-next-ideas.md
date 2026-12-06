# AI Council — post-PR #169 read-only continuation review

Date: 2026-12-06 (Asia/Riyadh)  
Production branch: `gitops-v0.4-final`  
Production HEAD: `3ce3a1bbb1eca87c7da49ef050d24f7d881c9af7`  
Latest Issue #79 checkpoint: [comment #7461336694](https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-7461336694)

## Production verification
- GitHub branch read confirms exact Production HEAD `3ce3a1bbb1eca87c7da49ef050d24f7d881c9af7`; branch reports protected.
- PR #169 is CLOSED / MERGED at the Production HEAD.
- Production Status Report workflow #47675430051 completed SUCCESS against the exact Production SHA. Its scope is a read-only GitHub/CI status report. Artifact #15998132507; SHA-256 `46f06c40b9dc6be3105b9ab5985f72a5dd3fa01d2e949a7982dfda5a8e3af473`.
- Exact-Production workflows remain successful: AI Council CI #47675350484 (1,229 passed / 3 skipped), Mobile UI #47675350594, Voice #47675350593, HOTFIX164.15 #47675350515, HOTFIX164.16 #47675350566, HOTFIX164.17 #47675350571. No successful workflow was repeated.

## Cloudflare/account evidence
- The most recent exact-Production Controlled Account Acceptance is #47675350535, tied to `3ce3a1bbb1eca87c7da49ef050d24f7d881c9af7`; artifact #15998321992; archive SHA-256 `090e420673e2b8d6700a72c70137529cbe39aff43fcac55e2c1d45f24193c457`; internal report SHA-256 `b195e095bd5be228937323534cd9d885cfa5bd3df0af2c8b7bc3bdb18fcb693c`.
- Its own classification remains `PARTIAL_UNVERIFIED`. Billable Usage v2 usage/cost reads returned HTTP 403; billing profile and unpaid-invoice reads returned HTTP 404; active Worker serving-version/source mapping did not match the expected current Worker build. Worker health/Observability and selected Supabase/Auth/PostgREST reads were positive; Workers AI Analytics remains an estimate, not a billing meter.
- Empty/unavailable records do not prove zero usage, zero cost or a Free account. This read-only result does not authorize Worker deployment, token/scope, billing, secret, permission or Production DB/Auth/RLS changes.

## Open PR inventory reviewed against current Production
| PR | Current state | Comparison to Production | Disposition |
|---|---|---:|---|
| #157 Gemini Free-tier project/key attestation | OPEN / DRAFT | 6 ahead / 11 behind; no reviews or inline threads | Candidate for a fresh exact-head design review only. Its own description calls the result an operator attestation, not an authoritative billing-state API. Do not merge/rebase as-is or treat it as proof the project cannot bill. |
| #143 Worker Admin invoker boundary | OPEN / non-Draft; mergeable=false | 7 ahead / 22 behind; no reviews or inline threads | Migration `20261202091508` is recorded as already applied/read back in Production. Do not merge or reapply it. |
| #135 dispatch-time zero-cost allowlist | OPEN / DRAFT | 7 ahead / 27 behind | Existing Production source already contains equivalent live dispatch revalidation per the Baseline. Treat this branch as superseded; do not merge. |
| #154 and #155 UX drafts | OPEN / DRAFT | Each 3 ahead / 12 behind | Both explicitly superseded by PR #156, which is merged; PR #169 subsequently delivered the requested Sidebar move. Do not merge either draft independently. |
| #136 handoff document | OPEN / non-Draft | 2 ahead / 27 behind | Documentation-only and contains an obsolete NO-GO snapshot; its own body says not to merge. |
| #159 old dispatch/logo branch | CLOSED / unmerged | Historical/stale | Baseline already determined it was not a safe reuse candidate because it contains unrelated work. Do not reopen or repurpose automatically. |

No reviewed open PR is currently eligible for a safe Production merge. No PR was edited, retargeted, rebased, merged or closed during this review.

## Preserved scope and closures
- Production persistence remains `CLOSED_PASS` for the recorded owner-attested existing-record/cross-session scope. Do not repeat it, run a canary, or dispatch scripts that create/delete Production rows.
- G9 remains `CLOSED — PASS WITH RECORDED RESIDUALS`. Owner release decision remains `PUBLIC BETA — GO`; neither is overwritten by the separate `PARTIAL_UNVERIFIED` account report.
- The private hosted Streamlit process was not independently observed at the new PR #169 SHA in this read-only review. The earlier owner-attested process record remains bound only to its recorded earlier SHA. This note does not ask for screenshots or re-request earlier process metadata.

## New development ideas — proposals only
1. **Evidence-first Council synthesis:** present an agreement matrix, disputed claims, confidence, source citations and a final synthesis that preserves meaningful disagreement between models.
2. **Zero-cost preflight:** show the selected provider set, evidence freshness and explicit Free-tier eligibility, with a fail-closed stop before dispatch whenever evidence is missing or stale. Diagnostics must not issue provider requests.
3. **Operational evidence cockpit:** compactly show Production SHA, exact-head CI, live-runtime attestation age and Cloudflare evidence freshness, while displaying owner release decision separately from technical residuals.
4. **Decision-record export:** one-tap export of prompt, provider attribution, round order, citations and integrity hash while excluding secrets and credentials.

Recommended next engineering slice: review the Gemini Free-tier attestation concept against current Production code and tests, then prepare a test-only exact-current-head proposal only if a real gap remains. PR #157 is not a ready-to-merge implementation; no Gemini enablement or provider request is authorized by this recommendation.

Strict $0 preserved. This review used GitHub/file reads only. No provider inference, paid operation, Production mutation, Worker deployment, secret/permission change or billing change occurred.
