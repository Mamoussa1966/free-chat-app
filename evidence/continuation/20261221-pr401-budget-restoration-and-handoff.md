# AI Council — PR #401 Budget Restoration and Shared Handoff

Date: 2026-12-21

## Production result
- PR: https://github.com/Mamoussa1966/free-chat-app/pull/401
- State: CLOSED / MERGED (squash)
- PR head: `5d2501b1173f124fd5af5225a5f038eeaf8d0f70`
- Production merge SHA: `01ffee366534a1d46b2b482cf8a22df68d99f65d`
- Branch: `gitops-v0.4-final` (protected)

## Restored execution budgets
| Budget | Value |
|---|---:|
| Gemini Chairman invocation | 900 s |
| Whole Request default | 600 s |
| Provider attempt default | 50 s |
| Provider attempt override maximum | 240 s |
| Cloudflare HTTP timeout | 180 s |
| Per-seat cascade budget | 600 s |
| Participant output default | 4,800 tokens |
| Effective participant output maximum | 8,192 tokens |
| Cloudflare output maximum | 8,192 tokens |
| Shared context end-to-end | 90,000 chars |
| Groq Free target context | 9,000 chars |
| Gemini structured output ceiling | 32,000 tokens |
| Gemini thinking | HIGH |

## Functional repair
The current Request's Cloudflare response is prioritized in the subsequent Groq Free prepared request. Long output uses a balanced excerpt retaining all four numbered theme headings, and receipts bind the canonical source SHA-256 plus delivered-excerpt SHA-256/length to the exact prepared body. Fixes cover false heading matches, separator-budget accounting, and canonical trimmed source hash semantics.

## CI / acceptance evidence
- PR-head AI Council CI: SUCCESS, 1,570 passed / 3 skipped in both regression runs; HOTFIX164.30 identity and ZIP/SHA checks PASS.
- PR-head Mobile viewport, Voice, RLS/two-account isolation and Auth encrypted restore/account switching: SUCCESS.
- Post-merge AI Council CI on `01ffee366534a1d46b2b482cf8a22df68d99f65d`: SUCCESS, 1,570 passed / 3 skipped in both regression runs; ZIP/SHA checks PASS.
- Post-merge Mobile: SUCCESS.
- Post-merge Voice: SUCCESS.
- HOTFIX164.15 validator: SUCCESS; conditional publication child remains SKIPPED by strict-Bridge gate.
- HOTFIX164.16 Bridge Runtime Evidence Closure: SUCCESS.
- HOTFIX164.17 Per-Request Bridge Runtime Proof: SUCCESS.
- Cloudflare Worker build `ai-council-cloudflare-canary`: SUCCESS.
- Supabase Preview and read-only Production Status Report: SUCCESS.

## Runtime gate
Workflow 50714606288 / job 156492751426 is still IN_PROGRESS at its hosted Streamlit Git HEAD and complete-source-bundle verification step. Exact Runtime Match to `01ffee366534a1d46b2b482cf8a22df68d99f65d` is NOT PROVEN until the final report. Previous owner PASS at `f85d765...` is not transferable to this SHA.

## Next live acceptance request after Runtime Match
Cloudflare Workers AI + Groq Cloud as ordinary participants; Gemini Chairman-only. One canonical Round, one dispatch per participant, one Chairman synthesis. Require both participants SUCCESS and both actual source records, IDs, hashes and texts in the Gemini Chairman manifest, plus Gemini Chairman SUCCESS. No extra pass and no provider requests from CI.

## Guardrails
Strict $0 / verified-Free-only. No paid API/fallback, Local Engine, additional participant pass, secrets/billing/permissions changes, Production data/config changes, or provider inference by CI. G9 remains CLOSED — PASS WITH RECORDED RESIDUALS. Issue #79 checkpoint: https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-7899659786
