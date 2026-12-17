# AI Council — Chairman engine decoupling acceptance (2026-12-18)

## Root cause

The Chairman role was coupled to ordinary participant-seat selection in two places:

- PR #327 introduced Chairman v1 with the explicit rule that the Chairman engine must be one of the already-selected participant seats. Its UI selected the Chairman from that participant list, and runtime validated membership in the selected-seat set.
- PR #329 upgraded the synthesis contract to strict JSON Schema v2 and intentionally narrowed the supported engine to the verified Groq Cloud `openai/gpt-oss-20b` strict-schema route. The change also narrowed UI candidates to Groq only, but retained the participant-membership filter and runtime membership guard. The UI therefore displayed the instruction to select Groq Cloud among participant seats.
- PR #330 added an independent 45-second Chairman execution window; PR #332 corrected Bridge prompt isolation; PR #333 gave Groq its independent participant deadline. Those changes did not introduce the participant/Chairman coupling.

The defect was not that Groq lacked strict-schema support. The defect was treating the current strict-schema implementation provider as if it had to be a Council participant.

## Correction — PR #334

- Chairman remains a functional synthesis role, not a provider/model identity.
- The Chairman engine is selected independently from ordinary participant seats.
- The engine may synthesize two or more successful participant responses from the same Request without itself being selected as a participant.
- The old Arabic UI message requiring Groq Cloud among participant seats was removed.
- A capability allowlist now separates strict-schema support from current Free-tier eligibility. The only currently approved pair remains Groq Cloud + `openai/gpt-oss-20b`, subject to the existing zero-cost policy gate, credentials, model allowlist and identity checks.
- Additional engines may be added only after their exact Free model, request adapter, strict JSON Schema behavior and response validation are tested.
- The existing strict JSON Schema v2, source-ID validation, same Request/final Round persistence, single invocation, zero retries, no provider fallback, no paid fallback and no hidden Request/Round remain intact.

## Verification

- PR #334: https://github.com/Mamoussa1966/free-chat-app/pull/334
- Feature head: `955f62798c1d9a8b9047c88d27b2b909a1b755af`
- Squash merge / Production commit: `4df9c15c6613a556912eb64293947f2b6565b309`
- Production branch comparison: exactly one commit ahead of prior Production `57f769cb2d650f490604849fa75d82ce09c5db89`, zero behind.
- PR exact-head AI Council CI run `50163951225`: SUCCESS — 1,418 passed / 3 skipped; release ZIP and SHA-256 sidecar verified.
- Post-merge Production AI Council CI run `50164266958`: SUCCESS — 1,418 passed / 3 skipped; release ZIP and SHA-256 sidecar verified.
- Post-merge Mobile phone viewport run `50164266949`: SUCCESS.
- Post-merge Voice run `50164266880`: SUCCESS.
- Post-merge HOTFIX164.16 run `50164266903`: SUCCESS.
- Post-merge HOTFIX164.17 run `50164266866`: SUCCESS.
- Post-merge HOTFIX164.15 run `50164266969`: SUCCESS.
- Post-merge Live Runtime Identity run `50164266954`: IN PROGRESS at report creation; deployed Streamlit Git HEAD/source-bundle match is not claimed until its exact result completes.

## Scope and safeguards

This change modifies only Streamlit application source, Chairman tests and Chairman acceptance documentation. No live provider inference was made. No secrets, provider account configuration, Cloudflare Worker/account/routes/traffic, billing, permissions, Supabase Production data/Auth/RLS or Android assets were changed. No paid API, paid fallback or extra provider retry was enabled. Strict $0 policy is preserved.

G9 remains CLOSED — PASS WITH RECORDED RESIDUALS. Owner release decision PUBLIC BETA — GO remains unchanged.
