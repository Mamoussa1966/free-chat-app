# AI Council continuation — PR #197 adds Gemini 3.7 Flash as a distinct Free Tier candidate

Date: 2026-12-08 (UTC)

## Source and release

- PR: https://github.com/Mamoussa1966/free-chat-app/pull/197
- Feature head tested by PR CI: `574c4e8a849339e585e1be8a82be47a114de59c4`.
- PR exact-head AI Council CI: run #48063419061 — SUCCESS; frozen HOTFIX164.30 identity, complete regression/release build, ZIP/SHA-256 verification, and artifact upload all passed.
- Squash merge: `f45d844b8344c2e851cb8ced5d3083fa7f6e987f`, merged 2026-12-08T12:49:44Z to protected Production `gitops-v0.4-final`, parent `eb31d1f462f76cad9dfc1f4c4ec6845d521be244`.
- Production branch compared against the merge SHA after merge: IDENTICAL.
- PR scope: only `providers.py` and `tests/test_zero_cost_api_policy.py`. No review submissions; owner-authored PR. No Secrets, provider keys, project IDs, billing configuration, Cloudflare, Supabase/Auth/RLS, permissions, or production data were changed.

## Gemini model decision

Google Gemini API pricing currently lists `gemini-3.7-flash` with Standard Free Tier input and output marked Free of charge:
https://ai.google.dev/gemini-api/docs/pricing

Google's model lifecycle document lists `gemini-3.7-flash` as active with retirement date 2027-01-28 and replacement `gemini-4-hydrogen`:
https://docs.cloud.google.com/gemini/platform/models/model-versions

PR #197 adds `gemini-3.7-flash` to `GEMINI_ZERO_COST_MODEL_ALLOWLIST` as an independent model and removes its former remapping to `gemini-3.8-flash`. All other legacy mappings remain unchanged. Candidate order remains the explicit owner Secret order. No runtime discovery, grounding, paid tier, or paid fallback was added.

Expected Gemini dispatch candidates from the current owner-configured list:
1. `gemini-3.8-flash`
2. `gemini-3.7-flash`
3. `gemini-3.6-flash`
4. `gemini-3.5-flash-lite`
5. `gemini-3-flash-preview`
6. `gemini-3.1-flash-lite`

The existing `MAX_MODELS_PER_SEAT=10` bound remains unchanged. The confirmed unbilled Free Tier project/key gate remains mandatory.

## Exact post-merge Production CI

All workflows below ran against exact Production SHA `f45d844b8344c2e851cb8ced5d3083fa7f6e987f` and completed SUCCESS:
- AI Council CI #48063656523.
- HOTFIX164.15 #48063656420.
- HOTFIX164.16 #48063656493.
- HOTFIX164.17 #48063656401.
- AI Council Controlled Account Acceptance (read-only) #48063656777.

The read-only account workflow artifact is #16168639116, SHA-256 `abf2982ba613e7a911bd4ab7e913f3cad0ca0b10983346ef4d2bb5b7b07f01f8`. Sanitized report SHA-256: `d623a61733ab7a44e6c526ae34adfc23891912632a58d8de9575ded1c4cd2647`.

## Owner-supplied Runtime evidence received before PR #197 merge

The owner supplied a Runtime diagnostic bound to previous Production SHA `eb31d1f462f76cad9dfc1f4c4ec6845d521be244`, matching branch `gitops-v0.4-final` and the Streamlit process checkout:
- Process start: 2026-12-08 15:41:52 AST (2026-12-08 12:41:52 UTC), PID 292, source `linux_procfs`.
- HOTFIX123 Release Identity Gate PASS; Runtime Match=True; frozen provider identity `V22.1-HOTFIX123.2-SINGLE-REQUEST-DETERMINISM-LIVE-CASCADE`.
- V26.3 authoritative conversation persistence/message→request→round chain and HOTFIX145 core reported preserved.
- Preflight capture: 2026-12-08T12:42:08.879589Z; `network_requests=0`, `provider_api_calls=0`, `billing_probes=0`, `readiness=NO_PROVIDER_SELECTED`.
- Gemini was eligible and exposed the previous five candidates; all other API provider seats were blocked. Cloudflare Workers AI remained blocked.

This is owner-supplied runtime attestation for the previous SHA only. PR #197 moved Production to `f45d844...`; the hosted Streamlit process must be re-attested against the new SHA after deployment/restart. Do not claim the live UI has exposed six candidates until a fresh Runtime and Dispatch Preflight show that exact SHA and six IDs. No live Gemini smoke was requested or performed for PR #197.

## Latest Cloudflare and Supabase read-only account evidence

The report matches the new Production SHA and confirms the canary Worker's serving source maps to the successful Production build (one active serving version, 100% traffic). These deployment facts do not prove Workers Free plan entitlement.

Cloudflare billing/plan remains UNVERIFIED:
- Subscription and billing-history endpoints returned zero records; these empty results are not treated as proof of a Free plan or zero charges.
- Billing profile HTTP 404; unpaid-invoices endpoint HTTP 404.
- Billable Usage v2 and Cost v2 returned HTTP 403 (error code 1171).
- V1 billable usage dataset says NOT_COVERED_BY_V1_DATASET.
- Workers AI usage and cost remain UNVERIFIED; analytics is an adaptive estimate, not a billing meter.
- Worker execution usage model `standard` explicitly does not establish the account plan.
- Therefore keep `CLOUDFLARE_WORKERS_AI_RELEASE_HOLD=True`; no Cloudflare model dispatch until independent account-level Workers Free/$0 evidence is accepted.

Supabase account read: Auth HTTP 200, CAPTCHA enabled, signup is not disabled, leaked-password protection disabled, minimum password length at least 12 but not 14, TOTP enrollment and verification enabled. No Auth/RLS/database write occurred.

## Safety and release-state invariants

- No provider inference/API request, no billing probe, no database write, no Auth/RLS write, no Worker deployment/settings write, and no raw secrets/logs persisted by the read-only workflow.
- Strict $0, fail-closed provider policy retained.
- Owner release decision remains **PUBLIC BETA — GO**, distinct from technical evidence/readiness. G9 remains **CLOSED — PASS WITH RECORDED RESIDUALS**.
- Cloudflare Workers AI remains blocked; the owner-supplied Runtime attestation for the new Production SHA is still pending.
