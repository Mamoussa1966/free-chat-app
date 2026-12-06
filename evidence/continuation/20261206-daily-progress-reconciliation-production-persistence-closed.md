# AI Council — daily progress reconciliation after Production Persistence closure

Date: 2026-12-06 (Asia/Riyadh)
Evidence branch: `evidence/acceptance/20261202-1a9af6d-live-gate-review`
Production branch: `gitops-v0.4-final`
Production HEAD re-read: `2784666b540ba8c929cc63a640602e52e54fbbca`

## Why this update was required

Earlier V26.3 planning and daily closeout text still described Production distinct-session persistence as UNKNOWN/PARTIAL and proposed a synthetic canary. Those statements were accurate snapshots before the owner completed the read-only cross-session check, but became stale afterward. They are retained as history and are superseded by the later owner-attested evidence below. The issue was stale status propagation, not a newly observed persistence failure.

## Production Persistence — PASS / CLOSED

The owner explicitly reported:
- First authenticated browser session: PASS.
- Independent second session: PASS.
- Same existing messages/transcript visible and matching: PASS.
- No message sent; no deletion or modification performed.

Evidence source: [owner-observed cross-session readback](20261206-production-persistence-owner-observed-cross-session-readback.md), recorded as owner-attested. The assistant did not inspect or independently witness the owner's browser sessions and did not capture a browser/network trace.

Combined read-only Production DB evidence already recorded in the governing Baseline:
- Two pre-existing conversation rows; 34 canonical Messages (17 user + 17 assistant), 17 Requests and 17 Rounds.
- Zero broken expected Message→Request→Round parent links.
- All Requests and Rounds COMPLETED; no nonterminal Request, STARTED/RUNNING Round, or missing finished_at.
- RLS enabled with owner-scoped policies; saved-history list/load path uses authenticated GET/read operations.
- No transcript contents, row IDs, account identifiers, tokens or cookies were collected.

**Current acceptance:** Production Persistence for existing saved records = **PASS / CLOSED**, specifically owner-attested read-only cross-session readback combined with prior DB linkage evidence. This does not assert a newly created conversation's complete save lifecycle, a new canary write, or an independently captured browser/network trace.

## Problem, resolution and lessons retained

- Problem: the continuation plan and daily closeout continued to display old UNKNOWN/PARTIAL statements and a canary recommendation after the later successful owner readback.
- Resolution: use the existing Production conversation in two independent authenticated sessions and compare the visible transcript; do not create or mutate records.
- Canary disposition: not required, not created, and not authorized under the owner's zero-risk condition. The shared Production test script remains unsafe because it inserts and deletes a temporary canonical row and carries Test-project CAPTCHA assumptions.
- Recordkeeping correction: append a superseding status rather than deleting historical entries; mark old UNKNOWN/PARTIAL/canary planning as historical and superseded.
- Future rule: preserve the evidence provenance exactly. An owner-attested observation must not be described as assistant-witnessed or independent browser/network instrumentation.

## Current Production and CI reconciliation

- PR #163 is CLOSED / MERGED; merge commit and current Production HEAD are `2784666b540ba8c929cc63a640602e52e54fbbca`.
- All six automatic push workflows on this exact commit completed SUCCESS:
  - AI Council CI: run `47637960252` — SUCCESS
  - HOTFIX164.15: run `47637960420` — SUCCESS
  - HOTFIX164.16: run `47637960131` — SUCCESS
  - HOTFIX164.17: run `47637960140` — SUCCESS
  - Mobile UI: run `47637960057` — SUCCESS
  - Voice: run `47637960086` — SUCCESS
- No workflow was rerun, no merge/deploy was performed in this reconciliation, and no Worker deployment was needed for PR #163.

## Current release decision and accepted gates

- Owner release decision **PUBLIC BETA — GO** remains unchanged and is distinct from technical evidence status.
- G9 CLOSED — PASS and Auth Refresh PASS remain preserved.
- The prior HOTFIX164.30 independent deployed-commit closure remains PASS only at its recorded SHA `b77fe7933004d3ac4534a67c49464f1e080d53fa`; no new independent closure run on `2784666b540ba8c929cc63a640602e52e54fbbca` is claimed.
- Strict $0 policy remains in force.

## Remaining technical evidence — do not conflate with Persistence

1. Live Streamlit runtime identity on the new Production HEAD and physical-handset verification of PR #163's SHA copy control remain **UNVERIFIED** until a fresh owner-observed runtime check is tied to `2784666b540ba8c929cc63a640602e52e54fbbca`. GitHub merge and CI alone do not prove the hosted process has loaded the new SHA.
2. Latest available Cloudflare account snapshot is historical and bound to an older Production SHA `56d17132a15305ed9a6af592c0e5d23458f162fb`. Current-HEAD Worker active traffic/source mapping, billing/billable usage and Workers AI actual usage are not established by that snapshot. HTTP 403 for billable usage and no Workers AI analytics rows must remain UNVERIFIED, not interpreted as zero. Zero subscription/billing-history rows alone do not prove no charge.
3. G9's accepted CLOSED — PASS status is preserved with its previously recorded residual evidence caveats; this note does not silently convert Cloudflare's unverified current-HEAD details into PASS or reopen G9.

## Safety / no-op ledger

No Production DB insert/update/delete; no message send; no Auth/RLS, secret, permission, Worker, billing, Cloudflare or provider-setting change; no provider API call; no paid service; no workflow dispatch/rerun; no production source change or deployment occurred. Production HEAD stayed `2784666b540ba8c929cc63a640602e52e54fbbca`.

