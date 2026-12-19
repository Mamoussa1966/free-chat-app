# AI Council Chairman Quality Fixes — PR #366 and PR #367

Date: 2026-12-19  
Production branch: `gitops-v0.4-final`

## Executive status

PR #366 and PR #367 are merged. Production HEAD is `0fcbd8b7c05fdab4d6a9d650dd2713c7956e6f36`. All post-merge code/release, Mobile, Voice, HOTFIX164.15, HOTFIX164.16 and HOTFIX164.17 checks are SUCCESS. The post-merge Runtime Identity workflow `50480385388` is still waiting for the hosted Streamlit process to expose its exact live SHA and complete source bundle. The most recent owner-supplied Runtime report confirms the previous production SHA `ee34a2310bdc36ef867b1a75da4c58f9568c69c1`, not the new merge SHA. No live Runtime Match for `0fcbd8b7...` is asserted.

## PR #366 — preserve partial comparison rows and full-response quote evidence

- PR: https://github.com/Mamoussa1966/free-chat-app/pull/366
- Merge SHA / Production at that step: `ee34a2310bdc36ef867b1a75da4c58f9568c69c1`
- The quote catalog now samples candidate excerpts across the full bounded source response instead of returning after the first 48 candidates. This prevents an opening preamble from taking the entire quote budget.
- Comparison rows are validated independently. A failed row remains withheld but no longer deletes sibling rows that pass source ownership, quote-verbatim, aspect relevance, coverage and classification checks. The whole matrix remains PARTIAL when any row is rejected; partial content is not promoted to READY.
- PR-head CI `50478572099`: SUCCESS — 1,490 passed / 3 skipped.
- Required PR RLS, Mobile, Voice and Runtime checks succeeded.
- Owner in-app Runtime Identity report later confirmed exact Production SHA `ee34a2310bdc36ef867b1a75da4c58f9568c69c1`, source `git_rev_parse_HEAD`, Runtime Match=True, source_bundle_complete=true and public probe PASS/match. Streamlit process start was 2026-12-19 14:06:30 AST / 11:06:30 UTC, PID 245; runtime source-bundle SHA-256 `118ea5d3bdce8483360295f101071829ffd9a665e7cfe3a089b08d137d5f2bad`.

## PR #367 — explicit accuracy and language assessments for Chairman

- PR: https://github.com/Mamoussa1966/free-chat-app/pull/367
- Feature head: `90dfb65f6d20cf35c88a7edc5d1d8c6464d899bb`
- Merge SHA / exact Production HEAD: `0fcbd8b7c05fdab4d6a9d650dd2713c7956e6f36`
- Every source/aspect comparison now carries independent structured fields:
  - `accuracy_assessment`: CORRECT, PARTIALLY_CORRECT, INCORRECT or UNVERIFIED.
  - `language_compliance`: COMPLIANT, NON_COMPLIANT, NOT_SPECIFIED or UNCLEAR.
  - Existing coverage remains ADDRESSED, NOT_ADDRESSED or UNCLEAR and is not conflated with correctness.
- Parser rejects missing/unrecognized assessment enums; non-ADDRESSED/UNCLEAR participants cannot receive a positive correctness assessment. UI labels all these as Chairman's model judgments, not independent factual verification.
- Groq Chairman remains the same `openai/gpt-oss-20b` model on the same single-call/no-retry path; reasoning effort changed from low to medium. No provider, retry, token ceiling, paid fallback, Local Engine, secret, billing, permission, Worker, Production database/Auth/RLS, Android or Streamlit-hosting setting was changed.
- Official Groq documentation lists low/medium/high reasoning effort as supported for GPT-OSS 20B. This validates parameter compatibility, not an empirical claim of better accuracy.
- Initial PR CI failures came from three tests still expecting the previous low setting. The expectations were corrected.
- Final PR-head CI `50480112208`: SUCCESS — 1,492 passed / 3 skipped in both full-suite executions. Candidate artifact ID `17307140784`, uploaded digest `7fd573e6b199bce55f4ac70e73dec1efd8e30001cf2bae5241a6d07b92f99f54`.
- PR RLS `50480113949`, Mobile `50480113932`, Voice `50480113891` and Runtime PR acceptance `50480113903`: SUCCESS.
- Post-merge AI Council CI `50480385321`: SUCCESS — 1,492 passed / 3 skipped in both full-suite executions; artifact ID `17307116374`, uploaded digest `7fd573e6b199bce55f4ac70e73dec1efd8e30001cf2bae5241a6d07b92f99f54`.
- Post-merge HOTFIX164.15 `50480385347`, HOTFIX164.16 `50480385420`, HOTFIX164.17 `50480385414`, Mobile `50480385373` and Voice `50480385364`: SUCCESS.

## Current runtime gate and owner next step

The supplied Runtime report at `ee34a231...` proves the previously deployed build and closes that SHA's runtime gate. It does not prove that the subsequent PR #367 merge `0fcbd8b...` has been loaded by Streamlit.

- Post-merge Runtime Identity workflow: `50480385388` — IN PROGRESS at this evidence cutoff; the browser job is waiting for deployed Git HEAD and source bundle. Public-shell subjob is SKIPPED for this push event.
- Do not restart/reboot Streamlit, change hosting settings or send a new provider Request merely to force deployment.
- Wait for the hosted app's normal deployment/reload, then obtain one owner-authenticated Runtime Identity report showing exact checkout and observed Git SHA `0fcbd8b7c05fdab4d6a9d650dd2713c7956e6f36`, branch `gitops-v0.4-final`, `git_rev_parse_HEAD`, Runtime Match=True, source_bundle_complete=true, valid source/probe digests and public probe PASS/match.
- After that exact identity is proven, run one new single-round functional acceptance Request: Gemini + Cloudflare Workers AI as ordinary participants; Groq Cloud as Chairman-only; Chairman enabled; Advanced Context Bridge OFF; no files; only eligible Free models. Do not replay Request `02a30547c3b74de5bff958b1875b8c89`.
- Inspect each aspect separately for coverage, accuracy, completeness and per-case language compliance. Confirm that Cloudflare's known IPv4 error is explicitly marked INCORRECT and its language/result defects are not hidden by aggregate agreement. Confirm that Groq returns the structured comparison statuses and source-owned quotes. A quote proves attribution only; Chairman's accuracy status is not independent verification.
- Record empirical results before deciding whether Cloudflare should remain enabled or be substituted. Do not infer a model ranking from a single HTTP 200 or one test.

Strict $0 remains. G9 remains CLOSED — PASS WITH RECORDED RESIDUALS; owner PUBLIC BETA — GO. No provider API calls were made by CI.
