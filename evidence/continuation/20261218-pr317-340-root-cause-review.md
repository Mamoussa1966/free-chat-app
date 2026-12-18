# AI Council — 36-hour PR review and provider-path root-cause remediation

Date: 2026-12-18 (Asia/Riyadh)
Repository: `Mamoussa1966/free-chat-app`
Production branch: `gitops-v0.4-final`

## Disposition

**Review complete. PR #339 and PR #340 merged. Exact Production HEAD: `ff86684c267a6ab8b287fc2090cc283b819f31dc`. Post-merge AI Council CI and HOTFIX164.15/164.16/164.17 all SUCCESS. Hosted Runtime Identity remains NOT PROVEN; no live provider request was issued by this review.**

## Review scope and inventory

Reviewed all 22 PRs created during the requested 36-hour window: #317–#338. Nineteen merged; three closed without merge.

- #317 added the Groq Cloud Free-gated seat; retained.
- #318 removed the Cloudflare source release hold behind the explicit Free-plan/account gate; retained.
- #319/#323 exposed safe provider-attempt/handoff diagnostics; retained.
- #320 duplicated #321 and was closed without merge. #321 introduced normal shared-context receipt attestation; #322 tightened complete-snapshot proof.
- #324 fixed Cloudflare empty-response/transport diagnostics and disables GLM-4.7 hidden thinking; retained.
- #325 proposed replacing `max_completion_tokens` with deprecated `max_tokens`; closed without merge. Production retains the documented `max_completion_tokens` contract.
- #326 fixed repeated UI projection dropping the handoff receipt; retained.
- #327 introduced Chairman v1 with the Chairman constrained to participant selection; #334 explicitly corrected this. Current code separates Chairman engine selection from ordinary participant selection.
- #328 restored ordinary shared-context delivery to Gemini; #332 isolates Bridge protocol prompts from ordinary inference. These are complementary, not conflicting.
- #329 introduced strict-schema Chairman v2; #330 gave Chairman its own bounded 45-second execution window; both retained.
- #331 duplicated/superseded #332 and was closed without merge.
- #333 added Groq Cloud to the independent-seat-deadline set. Cloudflare and Gemini already had independent 300-second seat budgets; this change prevents late Gemini from suppressing Groq. It did not increase either provider's per-attempt HTTP timeout.
- #335 preserved Gemini execution identity diagnostics across projections; retained.
- #336 added Chairman v3 source-grounded comparison rows and one quality assessment per source; retained. It correctly rejects partial output as NOT READY.
- #337 preserved safe Groq rejection metadata; #338 fixed a separate diagnostics truncation bug by extracting allowlisted `error.code/type/param` before prose truncation. Both retained.

The three closed/unmerged PRs (#320, #325, #331) did not change Production. No unrelated open Android, dependency, UX or security PR was merged as part of this remediation.

## Root cause A — Cloudflare's 25-second transport timeout

The owner-provided Request `9b9dbfa35aee478dbf6d276a0122b5b0` shows Cloudflare Workers AI making its single approved `@cf/zai-org/glm-4.7-flash` attempt, then returning `NO_RESPONSE` after 25.065 seconds without an HTTP status. Production already gave Cloudflare an independent 300-second seat budget; the actual single HTTP attempt still inherited the generic 25-second provider timeout. The adapter intentionally has no transport retry and no alternate Cloudflare model.

With Gemini eventually succeeding and Cloudflare not producing a validated response, only one distinct participant source existed. `TWO_DISTINCT_SUCCESSFUL_SEATS_REQUIRED` correctly prevented Groq Chairman from being invoked. The Chairman was not the cause of this Request's block.

### PR #339 — merged

- PR: https://github.com/Mamoussa1966/free-chat-app/pull/339
- Merge: `40c9856505bcdc784d497918469d3b987d77e165`
- Adds a Cloudflare-only 90-second per-attempt timeout when no explicit `COUNCIL_PROVIDER_TIMEOUT_SECONDS` setting exists. An explicit owner-wide timeout remains authoritative.
- Does not change the official endpoint, Free-plan/account attestation, model allowlist, payload, quota/paid-plan fail-closed behavior, or `rejectIfBusy`.
- Remains exactly one approved model attempt; no retry, model fallback, cross-provider fallback or paid path.
- PR CI #50311402728: **1,432 passed / 3 skipped / 0 failed**, release ZIP and SHA-256 sidecar verified.
- Post-merge Production checks: AI Council CI #50311939368, HOTFIX164.15 #50311939334, HOTFIX164.16 #50311939191 and HOTFIX164.17 #50311939349 all **SUCCESS**, each with 1,432 passed / 3 skipped.

## Root cause B — participant output could be silently truncated

The same Request shows Gemini usage metadata with 1,196 output tokens while the prior default output budget was 1,200; its visible answer ends mid-way through theme four. The old Gemini and normal Cloudflare adapter projections did not retain provider finish reasons, so a provider response stopped by its output-token ceiling could be stored as SUCCESS without an explicit truncation signal. The historical record does not expose `finishReason`, so the cause of that exact truncated response is strongly indicated, not retrospectively proven.

### PR #340 — merged

- PR: https://github.com/Mamoussa1966/free-chat-app/pull/340
- Merge: `ff86684c267a6ab8b287fc2090cc283b819f31dc`
- Raises the default participant output limit from 1,200 to 2,400 tokens; the explicit `MAX_OUTPUT_TOKENS` override and existing 128–4,096 bounds remain authoritative.
- Captures Gemini `candidates[0].finishReason` and Cloudflare `choices[0].finish_reason`.
- Rejects Gemini `MAX_TOKENS` and Cloudflare `length`/`max_tokens` as incomplete responses rather than valid source material. Gemini may advance only through its already-configured Free cascade; Cloudflare remains one model/one attempt and fails closed.
- PR CI #50312946539: **1,437 passed / 3 skipped / 0 failed**, Production Core PASS, release ZIP and SHA-256 sidecar verified.
- Post-merge Production checks: AI Council CI #50313370644, HOTFIX164.15 #50313370688, HOTFIX164.16 #50313370607 and HOTFIX164.17 #50313370782 all **SUCCESS**, each with 1,437 passed / 3 skipped. Production Core, Request Lifecycle, Free Cascade, model reporting, false-success protection, context/transaction guard and secret redaction all PASS.

## Current acceptance boundary

- Production HEAD was directly re-read as `ff86684c267a6ab8b287fc2090cc283b819f31dc`.
- The supplied Request remains a historical failure record; it is not rewritten or relabeled as accepted.
- Chairman v3's prior partial result for Request `0b89edc9f398465aa646f8ac6311875d` remains NOT ACCEPTED because it lacked complete source-comparison and source-quality rows.
- The current Request `9b9dbfa35aee478dbf6d276a0122b5b0` did not invoke Groq Chairman: the distinct-source gate blocked it after Cloudflare `NO_RESPONSE`. This is expected guard behavior, not a Chairman invocation failure.
- The anonymous hosted Runtime Identity workflow #50306422146 on prior Production SHA `fbedeb5...` ended FAIL after 19 attempts / `TimeoutError`; `/health` was HTTP 200, but deployed runtime SHA, source bundle and UI revision were NOT PROVEN. No Runtime Identity workflow ran on the newer #339/#340 SHAs in the post-merge workflow set. Do not infer the hosted runtime SHA from GitHub's branch HEAD, and do not claim the hosted app is down. No probe retry, access-policy change or production restart was made.
- After a fresh authenticated in-app Runtime Identity matching `ff86684...` is available, the one controlled live acceptance remains: Gemini + Cloudflare Workers AI as ordinary participants, Groq `openai/gpt-oss-20b` as Chairman only, one round, Bridge OFF, both participants SUCCESS, validated Gemini modelVersion, Chairman SUCCESS and parser READY with all-source comparison and one quality row per source.

## Safety / governance

Strict `$0` preserved. No provider inference/request was issued by this review or by the test jobs; tests use mocked transport. No secrets, credentials, account settings, Cloudflare Worker configuration/traffic, billing, permissions, Supabase Production, or Android state were changed. No retry/fallback to paid service was introduced. G9 remains CLOSED — PASS WITH RECORDED RESIDUALS; owner PUBLIC BETA — GO unchanged. HOTFIX164.15 publication subjobs were skipped by their configured conditions; no external release publication is claimed.
