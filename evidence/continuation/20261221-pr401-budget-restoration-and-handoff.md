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

## CI / post-merge evidence
- PR-head AI Council CI: SUCCESS, 1,570 passed / 3 skipped in both regression runs; frozen HOTFIX164.30 identity and ZIP/SHA checks PASS.
- PR-head Mobile viewport, Voice, RLS/two-account isolation and Auth encrypted restore/account switching: SUCCESS.
- Post-merge AI Council CI on `01ffee366534a1d46b2b482cf8a22df68d99f65d`: SUCCESS, 1,570 passed / 3 skipped in both regression runs; ZIP/SHA checks PASS.
- Post-merge Mobile and Voice: SUCCESS.
- HOTFIX164.15 validator, HOTFIX164.16 Bridge Runtime Evidence Closure and HOTFIX164.17 Per-Request Bridge Runtime Proof: SUCCESS.
- Cloudflare Worker build `ai-council-cloudflare-canary`, Supabase Preview, and read-only Production Status Report: SUCCESS.
- HOTFIX164.15 conditional publication child remains SKIPPED by strict-Bridge evidence gate.

## Runtime gate — not proven
Workflow `50714606288`, job `156492751426`, completed FAILURE after 19 anonymous-browser attempts:
- App health: HTTP 200 / ok.
- Failure: `RuntimeError / TimeoutError`.
- `runtime_commit=NOT_PROVEN`, `production_head_after=NOT_READ`, `main_room_ui_revision=NOT_PROVEN`.
- `source_bundle_complete=false`; source and public-probe hashes NOT_PROVEN.

This is an anonymous observer timeout, not proof of a wrong/stale deployment. Exact hosted Runtime Match for `01ffee366534a1d46b2b482cf8a22df68d99f65d` is NOT PROVEN.

## One owner action
From the already signed-in app browser, open the read-only URL:
`https://free-chat-app-qmqyxzh2oe2n3qwcvqvpdh.streamlit.app/?runtime_probe=1`

Alternatively use the app's advanced Runtime Identity copy-report control. Provide only the resulting JSON. Required: exact checkout/observed SHA `01ffee366534a1d46b2b482cf8a22df68d99f65d`, source `git_rev_parse_HEAD`, Runtime Match true, complete source bundle, valid source and public-probe SHA-256 values, public probe PASS/match, and current `main_room_ui_revision`. No prompt, secret, provider request or reboot.

After Runtime PASS, the live acceptance Request remains Cloudflare Workers AI + Groq Cloud participants and Gemini Chairman-only: one canonical Round, one dispatch each, one Chairman synthesis, both participant SUCCESS and both actual Request-scoped sources/hashes in the manifest.

## Guardrails
Strict $0 / verified-Free-only. No paid API/fallback, Local Engine, additional participant pass, secrets/billing/permissions changes, Production data/config changes, or provider inference by CI. G9 remains CLOSED — PASS WITH RECORDED RESIDUALS. Issue #79 checkpoint: https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-7899659786
