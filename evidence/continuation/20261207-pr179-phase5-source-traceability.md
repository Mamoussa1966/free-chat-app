# Phase 5 — Offline source-to-claim traceability
Date: 2026-12-07 (Asia/Riyadh)

## Decision and delivery
- Owner release decision remains **PUBLIC BETA — GO** (authorized 2026-12-05; not revoked).
- Phase 5 was implemented as a local-only source-to-claim provenance register because the current authoritative baseline and latest Issue #79 comment did not define a separately named Phase 5 contract.
- PR [#179](https://github.com/Mamoussa1966/free-chat-app/pull/179) was merged by squash at 2026-12-07T11:18:45Z.
- Feature branch: `feat/phase5-source-traceability-20261207`.
- Feature head: `e445675bca37d86f9baee0c956c64876ea4dd5a0`.
- Production branch: `gitops-v0.4-final`.
- Production merge/HEAD: `0adccfcd8a321ef0ace7748c83f29140eb346b99`.
- Protected Production ref was independently fetched after merge and exactly equals the PR merge SHA.

## Delivered implementation
Five files changed in PR #179 (343 additions / 8 deletions):
1. `council_auto_adjudication.py`: offline URL syntax/risk inspection and deterministic source-traceability register. Source records receive stable SHA-256 references and are linked to available claim references and provider/seat/round attribution.
2. `council_evidence_tools.py`: integrates the register into the existing selected-Request evidence dossier and its integrity seal.
3. `main.py`: adds a collapsed Phase 5 UI panel with unique-source/host counts, attribution, claim references and clickable entries only for `HTTPS_URL_SYNTAX_VALID_ONLY`.
4. `tests/test_council_evidence_tools.py`: covers deduplication, claim/provider attribution, query and credential redaction, private IP rejection, zero-I/O declarations and SHA-256 integrity.
5. `build_release.py`: permits the intentional evidence-module/test changes in the release-baseline allowlist.

The validator is deliberately conservative. It strips URL query/fragment components and user-info, rejects credential-bearing URLs, flags local/private IPs and host suffixes, invalid hostnames, insecure HTTP and non-standard ports. It does not resolve DNS, fetch a page, validate TLS, rate a domain, semantically review claims, or verify factual content. `HTTPS_URL_SYNTAX_VALID_ONLY` means URL syntax only; it is not a source-trust or truth verdict. Phase 4 semantic/factual labels remain unverified.

## Exact-head feature acceptance
All named checks below were bound to feature head `e445675bca37d86f9baee0c956c64876ea4dd5a0`:
- AI Council CI / regression and package: runs #47808330789 and #47808361446 — **SUCCESS**; full suite **1,248 passed, 3 skipped**. First CI candidate ZIP SHA-256: `1d81f7b54cf053de753616b5838f9b7cde08270d8dbcddb0807cf86ae611880c`.
- Mobile UI phone-viewport: run #47808361302 / job #146592047360 — **SUCCESS**.
- Supabase Auth login/encrypted restore/account switching: run #47808361302 / job #146592047817 — **SUCCESS**.
- Virtual microphone/audio preview: run #47808361330 / job #146592048207 — **SUCCESS**.
- Isolated local Supabase RLS/two-account isolation: run #47808361390 / job #146592048127 — **SUCCESS**; local stack start, local migrations, RLS tests and cleanup all completed.
- Python matrix and Supabase Preview checks on the PR head were skipped by their existing workflow conditions; they are not reported as passing.

## Exact-head Production post-merge acceptance
All post-merge checks refer to Production SHA `0adccfcd8a321ef0ace7748c83f29140eb346b99`:
- AI Council CI run #47808827316 — **SUCCESS**; 1,248 passed, 3 skipped. Candidate ZIP SHA-256: `359d3b25b7dd3872e93053db13621b959401163ad836c8df50dfa36ef23c8e14`; artifact #16054514126.
- Full regression / Production Core / ZIP round-trip, run #47808827371 — **SUCCESS**; 1,248 passed, 3 skipped. Candidate ZIP SHA-256: `560f5cc3a5c80717c5b52ac4d5a4c79889f0a0e31128cb44912f075eca4ac9a5`; artifact #16054713224.
- HOTFIX164.15 validator/full tests/ZIP round-trip, run #47808827286 — **SUCCESS**; 1,248 passed, 3 skipped. Its separate publish-after-final-closure step was **SKIPPED** by the existing gate.
- HOTFIX164.16 Bridge Runtime Evidence Closure, run #47808827365 — **SUCCESS**.
- HOTFIX164.17 Per-Request Bridge Runtime Proof, run #47808827371 — **SUCCESS**.
- Mobile phone viewport, run #47808827344 — **SUCCESS**.
- Virtual microphone/audio preview, run #47808827241 — **SUCCESS**.
- Read-only Supabase/Cloudflare account workflow, run #47808827243 — workflow **SUCCESS**, but its internal report classification is **PARTIAL_UNVERIFIED** (not PASS); report SHA-256 `f6d01413f04b0ba2ec88ae6b8afc4f72df997750086804e798bc487377d5aed8`; artifact #16055096941; artifact digest `sha256:6ba409ebc20f6b5ae628ff7a8bd46e67d274efc9803384cb576da6c8155d957d`.
- Supabase Preview check #146594002308 — **SUCCESS**; no Supabase migration, schema, Auth or RLS file was changed by PR #179.

## Cloudflare Workers Builds side effect — disclose, do not infer traffic
Cloudflare's native Workers and Pages GitHub integration automatically triggered a production Workers Build on the merge. Check #146594040164 succeeded and returned:
- Build ID: `1daa3c03-1973-4c36-be4e-f65d2d856b0e`.
- Worker: `ai-council-cloudflare-canary`.
- Version ID: `88dfc9c6-00f0-4b5b-8380-bf07f75e58eb`.

The PR changed no Worker source or configuration. These exact file blobs are identical before and after the merge:
- `cloudflare/ai-council-cloudflare-canary/src/index.ts`: `688a4856ef404fb7c50a6ae61289bf9008bb3f56`.
- `cloudflare/ai-council-cloudflare-canary/wrangler.jsonc`: `17c8771a9a507aecb4e19c7bc1b13345d701ae6b`.
- `cloudflare/ai-council-cloudflare-canary/package.json`: `809b40a823c1a824fd6c8260fbd85ab0b27bf0ac`.
- `cloudflare/ai-council-cloudflare-canary/README.md`: `c91c6c9094e5534cc03960e92ab66afe7b2d3a08`.

The Worker README states that Workers Builds runs its deploy command for pushes to the configured production branch. Therefore this build created a new Worker version as an automatic integration side effect, despite there being no Worker source/config change in PR #179. No manual Worker configuration, traffic routing, token, secret or deployment command was changed by the assistant. The check provides a version ID, but active traffic allocation and post-deploy health were **not independently verified**; do not claim that they were.

## Residuals and safety
- Cloudflare account/billing remains **PARTIAL_UNVERIFIED**. HTTP 403/404, missing/empty rows or estimated Analytics do not establish a Free plan, zero usage or zero cost. This does not reopen G9.
- G9 remains **CLOSED — PASS WITH RECORDED RESIDUALS**.
- Hosted Streamlit Runtime has no new owner diagnostic for Production SHA `0adccfcd8a321ef0ace7748c83f29140eb346b99`. Prior Runtime attestation was for old SHA `13f0224110b6e61a347ed976484897bc1d6488e5`; it must not be reused.
- Owner decision remains **PUBLIC BETA — GO**; do not change it to NO-GO because these distinct evidence residuals remain.
- Phase 5 implementation performs no provider/API calls, HTTP requests, DNS lookups, billing probes, database writes, or new Message/Request/Round records. No paid provider/API use, secrets, permissions, billing settings, Supabase production DB/Auth/RLS settings, or Worker source/config changes were made.
- Existing release publish steps were respected; HOTFIX164.15 publish remained skipped.
- No passing check was rerun because of a regression. Feature and post-merge workflows ran automatically at their respective exact SHAs.

## Next verification boundary
For a full live-runtime closeout, obtain a fresh owner-supplied Streamlit Runtime diagnostic for exact SHA `0adccfcd8a321ef0ace7748c83f29140eb346b99`. Separately, active Worker traffic/health and Cloudflare metered billing remain unverified; do not alter Worker traffic, billing or token scopes to force a PASS.
