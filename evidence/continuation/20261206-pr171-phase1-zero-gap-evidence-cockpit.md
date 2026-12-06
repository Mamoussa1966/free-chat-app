# PR #171 — Unified Phase 1 implementation and exact-head acceptance

Date: 2026-12-06 (Riyadh)

## Promotion identity

- Repository: `Mamoussa1966/free-chat-app`
- Production base: `gitops-v0.4-final`
- Production base SHA, re-read after verification: `d242274c74dd6ebeb2664215a100ded3491238be`
- PR: https://github.com/Mamoussa1966/free-chat-app/pull/171
- Feature branch: `feat/phase1-evidence-cockpit-council-record-20261206`
- Final tested feature head: `7d28983ae85ec0a791508fa4cb59f425b2427816`
- PR state: OPEN / UNMERGED / mergeable at last verification.
- PR reviews and inline review threads: none recorded at last verification.

## Delivered in one PR

1. Strict phone acceptance for the Council logo-to-first-content gap. The test requires exact numeric equality between first visible semantic content top and logo spacer bottom, plus computed row-gap exactly `0px`. Existing fixed positioning, full-image containment and zero-scroll-motion checks remain unchanged.
2. Evidence-first Council comparison. Outputs provider/model/round attribution, repeated normalized text candidates, unique statements for human review, safe source URLs and citation coverage. It expressly does not promote lexical overlap to semantic agreement, nor unique wording to a proven contradiction. Semantic confidence remains `NOT_COMPUTED`.
3. Local-only dispatch preflight. Reads the existing model allowlist and displays eligible/blocked seats and selected-seat readiness. It performs no network requests, provider API calls, inference or billing probes; it does not override the existing dispatch-time policy.
4. Operational evidence cockpit. Binds recorded CI and Controlled Account evidence to the exact Production SHA, compares the live runtime identity, and reports evidence freshness separately from source classification. It preserves the owner release decision and G9 closure separately from the technical residuals.
5. Secret-safe decision-record export. Uses only an existing Request and exports a redacted prompt, provider/round attribution, redacted answer excerpts, sanitized source URLs and an SHA-256 digest. URL query strings/fragments and credential-like strings are removed. Credentials, raw Request IDs, Bridge IDs/values and raw HTTP payloads are excluded.
6. Release integration. `council_evidence_tools.py` is explicitly required and syntax-compiled by `build_release.py`, and a regression test prevents omission from release archives.

## Exact final-head evidence

All following workflow runs target exact feature head `7d28983ae85ec0a791508fa4cb59f425b2427816`.

- AI Council CI [#47684719136](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47684719136): SUCCESS; 1,237 passed, 3 skipped; frozen provider and HOTFIX164.30 identity PASS; isolated release candidate, ZIP extraction round-trip and checksum sidecar PASS. Candidate ZIP SHA-256: `8f84a07f4a438a70eb1f3328f5a36227d97d1d1be010f1c277316e5e1007e6d9`.
- Mobile UI [#47684719121](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47684719121): SUCCESS. Real Council phone viewport Playwright test 1 passed in 10.54s; exact logo/content gap equality and `rowGap == 0px` assertions passed. Supabase Auth browser login, encrypted restore and account switching job also SUCCESS.
- Voice virtual-microphone smoke [#47684719100](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47684719100): SUCCESS.
- Isolated Supabase RLS [#47684719093](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47684719093): SUCCESS; local stack startup, versioned migrations, PostgreSQL RLS tests and local stack shutdown completed. No Production Supabase rows were modified.

Issue #79 durable checkpoint: https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-7462460425

## Cost, security and release boundaries

- Strict $0 preserved: no provider API/inference calls, Cloudflare API probes, paid operation, Worker source/config/deployment change, Production Supabase DB/Auth/RLS write, secret/permission change, or billing mutation.
- Existing dispatch-time policy remains the only execution authority. Gemini Free Tier and account-bound Cloudflare Workers Free confirmations remain required.
- Controlled Account report remains `PARTIAL_UNVERIFIED`; freshness is shown separately and does not alter that source classification. Missing/denied billing reads do not prove zero usage or zero cost.
- Owner decision remains `PUBLIC BETA — GO`; G9 remains `CLOSED — PASS WITH RECORDED RESIDUALS`.
- PR #171 is an implementation and acceptance proposal only. It remains unmerged, and no Production rollout or hosted Streamlit deployment is claimed. No merge/deployment authorization was inferred from the original task.

