# 2026-12-19 — PR #363: isolate Chairman-only instructions

## Root cause

The multilingual acceptance prompt placed the Chairman's comparison instructions in the same user prompt sent to ordinary participants. Cloudflare was asked to compare Gemini and Cloudflare without receiving Gemini's peer response. It therefore produced an unsupported comparison narrative about Gemini. That narrative became an ordinary source response for the actual Chairman. The local Chairman V3 validator correctly withheld the invalid comparison matrix; the defect was that the orchestration leaked the Chairman-only instruction section to participants before the local validation gate ran.

## PR #363 — MERGED

- PR: https://github.com/Mamoussa1966/free-chat-app/pull/363
- Base Production SHA: `3680a188433dc9eb1fd5ebabd2c9769db8772d0a`.
- Feature head: `2d44ec67de144fcdc1c207a11a393735fb2acdce`.
- Squash merge / Production `gitops-v0.4-final` HEAD: `1cc452c9bfca336216435d52b1d2dfd820249775`.
- Files changed: `council_chairman.py`, `main.py`, `tests/test_council_chairman.py`.

## Implementation

1. Added `split_council_prompt()` with explicit `[[AI_COUNCIL_CHAIRMAN_ONLY_BEGIN]]` / `[[AI_COUNCIL_CHAIRMAN_ONLY_END]]` boundaries.
2. Recognizes the legacy heading `Instrucciones para Chairman` used in the failed test, plus English and Arabic equivalents.
3. `_run_council()` now passes only the participant task body to every ordinary `_run_round()` call, and passes task + private directive only to `_run_council_chairman()`.
4. Malformed or ambiguous boundaries fail closed before provider dispatch. A Chairman-only section cannot be submitted with Chairman disabled.
5. The original user message and canonical Request/Round identity remain unchanged. Only a boolean `chairman_only_directive_present` audit flag is recorded; the directive is not duplicated in persistent metadata.
6. Bridge classification and round-count detection use the participant-facing task only. Provider allowlists, retry budgets, model/token settings and zero-cost policy are unchanged.

## Regression and exact-head checks

On exact PR head `2d44ec67de144fcdc1c207a11a393735fb2acdce`:
- AI Council CI runs `50470053589` and `50470050469`: SUCCESS, each **1,483 passed / 3 skipped / 0 failed**; HOTFIX164.30 Release Identity PASS; candidate ZIP and SHA-256 round-trip PASS.
- Voice browser smoke `50470053597`: SUCCESS.
- Mobile UI acceptance `50470053607`: SUCCESS.
- Isolated Supabase RLS/two-account tests `50470053654`: SUCCESS; local stack teardown completed.
- PR Runtime workflow `50470053625`: SUCCESS; public shell check SUCCESS, deployed-runtime SHA subjob SKIPPED in PR context (not Production runtime evidence).
- No review submissions or threads; current owner-only review governance applies.

## Post-merge Production checks

On exact Production SHA `1cc452c9bfca336216435d52b1d2dfd820249775`:
- AI Council CI `50470329616`: SUCCESS, **1,483 passed / 3 skipped / 0 failed**; HOTFIX164.30 Release Identity PASS; release ZIP and SHA-256 sidecar round-trip PASS.
- Candidate ZIP SHA-256: `0109bbb69abb58da0f4e88fce418f008956fb5d3a9451bb50996eee92bf9c222`.
- HOTFIX164.15 `50470329628`: SUCCESS; gated publish job SKIPPED (no final-closure publication was requested).
- HOTFIX164.16 `50470329618`: SUCCESS.
- HOTFIX164.17 `50470329693`: SUCCESS.
- Mobile UI `50470329620`: SUCCESS; its separate Auth/restore/account-switching subjob was SKIPPED.
- Voice `50470329642`: SUCCESS.
- Runtime Identity workflow `50470329648`: IN PROGRESS at this evidence cutoff. It checked out the exact Production SHA and is waiting for the hosted Streamlit deployment to expose its live Git HEAD and complete source bundle. No Runtime Match is claimed yet.

## Acceptance boundary and next step

The source-level correction is merged and its full regression, release, mobile, voice and RLS checks pass. Do not replay the flawed historical Request `7929170d05df46b2bbf0c60c5258ac89`. It is immutable evidence of the old prompt-routing defect.

Before a new live provider Request, obtain one owner-authenticated in-app Runtime Identity report for exact Production SHA `1cc452c9bfca336216435d52b1d2dfd820249775`, with `git_rev_parse_HEAD`, matching observed Git SHA, `Runtime Match=True`, `source_bundle_complete=true`, valid source-bundle and public-probe SHA-256 values, public probe PASS/match, and current `main_room_ui_revision`. The anonymous workflow is still running at this cutoff. Do not reboot Streamlit or change hosting settings.

After that identity proof, one new single-round functional Request may reuse the same multilingual test text: ordinary participants receive only the four task cases; Chairman receives the private comparison section. Use Gemini + Cloudflare Workers AI as ordinary participants and Groq Cloud as the separate Chairman-only engine, Chairman synthesis ON, Advanced Context Bridge OFF, no attachments, and only currently eligible Free models. Do not count Groq ordinary-seat NOT_EXECUTED as a failure.

## Governance

Strict $0 preserved. No provider API calls were made by CI; no paid fallback, Local Engine, secret, billing, permission, Cloudflare Worker/account, Supabase Production data/Auth/RLS, Android/APK, Streamlit hosting/account or reboot changes occurred. G9 remains CLOSED — PASS WITH RECORDED RESIDUALS; owner PUBLIC BETA — GO unchanged.
