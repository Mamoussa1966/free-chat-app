# AI Council — Current State Snapshot

**Fresh reconciliation:** 2026-12-24 (Asia/Riyadh), after PR #452 merge  
**Repository:** `Mamoussa1966/free-chat-app`  
**Production branch:** `gitops-v0.4-final`  
**Production HEAD directly verified:** `868c13f811f5cc03eb0b3946f80d9ff6d14d09fb`  
**Evidence-only branch:** `evidence/acceptance/20261224-868c13f-gemini-chairman`

## Latest verified continuation pointers
- Latest Issue #79 status: [#8012124677](https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-8012124677).
- Prior Production checkpoint: [#8010779645](https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-8010779645).
- Immutable Acceptance Baseline commit/blob: `0d636f59ba8a79bbe011a4d68d4ba733fda3c646` / `0c2958a4c6886a5a169c68c131cd087067b50284`, both re-read and matched.
- PR #452 exact tested head: `d2fd284087af9422733a83e4f83c74b7d679329f`; squash merge and directly verified Production HEAD: `868c13f811f5cc03eb0b3946f80d9ff6d14d09fb`.
- PR #451 was closed UNMERGED as superseded by Gemini-only Chairman policy; comment #8012115328 records the rationale.

## Chairman designation correction — PR #452 MERGED
- PR #450 had left `DEFAULT_CHAIRMAN_SEAT_KEY = "groq_cloud"`, contradicting the owner's instruction that Gemini chairs the Council. Live Request `fe900252265343da88de2d87bb12e5ae` invoked Groq once, then received `RATE_LIMITED` / HTTP 413; the Chairman result was FAILED and no final synthesis was delivered.
- PR #452 makes Gemini the only Chairman candidate in the UI and the default. If Gemini does not pass the existing credential, zero-cost, model allowlist and dispatch-time validation gates, or is selected as a participant, Chairman remains unavailable. No substitution to Groq or another provider occurs.
- Groq's participant eligibility, credentials, Free cascade and provider permissions remain unchanged. Gemini's existing model allowlist, strict JSON Schema, dispatch-time Free validation, finite 420-second Chairman timeout, 8,192 output-token cap and MEDIUM thinking level remain unchanged.
- Only `main.py` and `tests/test_council_chairman.py` changed. No Auth/session/recovery, RLS, persistence schema/data, secrets, provider credentials, Cloudflare configuration, hosting settings, permissions or billing was changed.

## PR #452 exact-head acceptance
For exact PR head `d2fd284087af9422733a83e4f83c74b7d679329f`:
- AI Council CI #51455934097: SUCCESS; 1,647 passed / 3 skipped; continuity gate, frozen release identity and ZIP/SHA round-trip PASS.
- Exact branch push CI #51455908583: SUCCESS.
- Supabase RLS two-account isolation #51455916123 attempt 2: SUCCESS; isolated local stack, migrations, RLS tests and cleanup passed. Attempt 1 had Docker port 54324 in use and was rerun once.
- Auth encrypted restore/account switching #51455916163: SUCCESS.
- Phone viewport #51455916163: SUCCESS.
- Voice #51455916165: SUCCESS.
- Public Streamlit shell #51455916173: SUCCESS.
- PR #452 reviews and unresolved review threads: none.

## Exact Production post-merge checks
For Production SHA `868c13f811f5cc03eb0b3946f80d9ff6d14d09fb`:
- AI Council CI #51458255152: SUCCESS.
- Mobile phone viewport #51458255179: SUCCESS.
- Voice virtual microphone #51458255103: SUCCESS.
- HOTFIX164.15 #51458255184: workflow SUCCESS.
- HOTFIX164.16 #51458255241: SUCCESS.
- HOTFIX164.17 #51458255277: SUCCESS.
- Existing Cloudflare Workers Builds canary #159016942105: SUCCESS; this checks the existing build path only. No Cloudflare account/Worker configuration, traffic, permissions or billing was changed.
- Supabase Preview #159017250837: SUCCESS.

## Hosted deployment and live Chairman
- Live Runtime Identity workflow #51458255207 is IN_PROGRESS / NOT_VERIFIED at this snapshot. It must prove hosted Streamlit Git HEAD = `868c13f811f5cc03eb0b3946f80d9ff6d14d09fb`, complete source bundle and runtime attestation.
- The owner in-app Runtime Identity report before this merge was bound to SHA `59d41bbd4ca9ef25361fa90aa99e73e8b4313d3f` (PID 249); it cannot prove the new SHA.
- CI does not perform real inference. Live Chairman success and latency remain NOT_PROVEN / NOT_MEASURED until one owner-authenticated request on the new deployed SHA proves Gemini Chairman, exactly one invocation, natural provider completion, READY, one Round, durable Round checkpoint and final Request save.
- Do not trigger duplicate provider calls. Do not claim full closure before inspecting that single canonical record.

## Safety
Strict $0 remains in force. No paid APIs, Paid fallback, Local Engine, additional inference, billing, secrets, permissions, Auth/RLS settings, Supabase production data/schema, Cloudflare Worker settings, traffic or hosting configuration was changed. Cloudflare G9 and previously closed gates remain closed.

---

## Prior state snapshots retained below for audit

**Snapshot date:** 2026-12-23  
**Repository:** `Mamoussa1966/free-chat-app`  
**Production branch:** `gitops-v0.4-final`  
**Purpose:** durable resume state. This snapshot supplements, but never replaces, the mandatory fresh GitHub continuity preflight.

## Latest verified continuation pointers

- Latest Issue #79 status/reconciliation comment: [#8006209217](https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-8006209217), created 2026-12-23T19:38Z.
- Raw owner-provided Runtime Identity report: [#8005884518](https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-8005884518), created 2026-12-23T19:27:17Z. **This report is retrievable from GitHub; do not ask the owner to paste it again while the comment remains available.**
- Immutable owner-pinned Acceptance Baseline remains commit `0d636f59ba8a79bbe011a4d68d4ba733fda3c646`, blob `0c2958a4c6886a5a169c68c131cd087067b50284`. The baseline is not edited by this evidence update.
- Direct GitHub read of `refs/heads/gitops-v0.4-final`: `20ec6c5c213952c250dfb400030356db481eec72`.

## Owner-reported live Runtime Identity — PASS

The owner-provided in-app report for PID 244 (process start 2026-12-23 21:49:07 AST / 18:49:07 UTC) reports:

- Runtime checkout equals Production HEAD `20ec6c5c213952c250dfb400030356db481eec72`, sourced from `git_rev_parse_HEAD`.
- HOTFIX123 Release Identity = PASS; Runtime Match=True; public runtime probe = PASS; `source_bundle_complete=true`.
- Source contract: `hotfix164.30-deployment-source-attestation/v1`; main-room UI revision: `council-main-room-v4-20261216`.
- Module SHA-256: `a990f2af935c31556598c39d0838def90b4bbdd43e918ddf392bf6e54baf8e29`.
- Complete source bundle SHA-256: `28c88cc3c29d58b28adad34a886374f8c827ad4d4b3da55746da9f71f75135b6`.
- Public runtime probe source bundle SHA-256: `44626184852b474a3eb303402700976b14d356af2cc6f8822cb53820ae6d535b`.
- Process-global module import timestamps: started `18:51:19.646Z`, completed `18:51:20.116Z`, module ready `18:51:20.118Z`; the session's first script entry was `19:02:02.177Z`, and the latest script execution shown was `19:19:14.970Z`. These timestamps explain why the 642.059 s cross-scope interval must not be labeled browser startup.

These are owner-provided authenticated in-app evidence and bind the current runtime identity to the directly inspected Production SHA. Preserve the distinction from the anonymous GitHub Actions verification below, which failed to capture its probe schema.

## Runtime Identity workflow — CI probe failure, reconciled not hidden

- GitHub Actions run [#51408052885](https://github.com/Mamoussa1966/free-chat-app/actions/runs/51408052885), head SHA `20ec6c5c213952c250dfb400030356db481eec72`: attempt 1 failed with `RUNTIME_PROBE_SCHEMA_TIMEOUT`.
- The failed-job-only retry (attempt 2, job `158880660839`) also failed after 19 attempts with the same `RUNTIME_PROBE_SCHEMA_TIMEOUT`.
- Both attempts observed public app health HTTP 200, but did not observe the anonymous public runtime identity schema. Their workflow fields `runtime_commit`, `source_bundle_complete`, and `main_room_ui_revision` remain NOT_PROVEN by this CI probe.
- Do not mark the CI probe as PASS. Do not discard the independent owner in-app report above. They are two different evidence paths and both must remain accurately recorded.

## Startup timing — correct scope and interpretation

The report's `startup_module_ready_to_run_app_seconds=642.059` is **not** browser/UI startup duration. It subtracts a process-global module-ready timestamp (`18:51:20.118Z`) from a Streamlit session-scoped first script entry (`19:02:02.177Z`), so it may include elapsed time before that browser session began.

Latest completed normal-run server-side measurements in the owner report:
- Saved Supabase session revalidation: 1.3182 s.
- Supabase Auth gate: 1.3202 s.
- Main room shell render: 0.0849 s.
- Composer server render: 0.0023 s.
- Script-entry to composer phase: 1.4871 s.

These are server-side phase timings; they do not establish browser navigation→FCP or navigation→visible native textarea. Browser-side performance remains a separate open measurement.

## Production SHA-bound post-merge checks

For `20ec6c5c213952c250dfb400030356db481eec72`:
- AI Council CI [#51408052876](https://github.com/Mamoussa1966/free-chat-app/actions/runs/51408052876): SUCCESS; 1,639 passed / 3 skipped; release ZIP/SHA verification and round-trip passed. Release candidate SHA-256: `d1eb61b353d91a22fb9dfe7ec5710f1625d5acfea4c1aaafd239fb8a16d5c2f3`.
- HOTFIX164.15 [#51408052719](https://github.com/Mamoussa1966/free-chat-app/actions/runs/51408052719): workflow SUCCESS; publication step intentionally SKIPPED by closure condition.
- HOTFIX164.16 [#51408052737](https://github.com/Mamoussa1966/free-chat-app/actions/runs/51408052737): SUCCESS.
- HOTFIX164.17 [#51408052924](https://github.com/Mamoussa1966/free-chat-app/actions/runs/51408052924): SUCCESS.
- Mobile UI [#51408052797](https://github.com/Mamoussa1966/free-chat-app/actions/runs/51408052797): SUCCESS.
- Voice virtual microphone [#51408052811](https://github.com/Mamoussa1966/free-chat-app/actions/runs/51408052811): SUCCESS.
- Push-event Auth login/encrypted-restore/account-switch subjob was SKIPPED by workflow conditions; do not misstate it as a fresh post-merge Auth browser PASS. Relevant exact-head PR acceptance before merge had passed the Auth restore/account-switch subjob.

## Chairman live test — still NOT_PROVEN

- Test label: `8571a32c49ce`.
- Canonical Request ID: `b4d1d6cedb8a431da2f08d12bab9959c`; Round 1.
- Chairman provider was `groq_cloud`, which also appeared as a participant. The overlap guard blocked with `BLOCKED_CHAIRMAN_ENGINE_IS_PARTICIPANT`; invocation_count=0, result not READY, and no Chairman latency was measured.
- Fix required before another provider-consuming test: pre-Request selection eligibility must prevent creation of Message/Request/Round whenever Chairman provider is one of the selected participants. Keep the server-side overlap guard as defense in depth.
- Do not ask the owner to repeat the runtime report from comment #8005884518. Do not claim Chairman latency until one actual invocation naturally completes and its durable Round/Request checkpoints are confirmed.

## Relevant open performance PR

- PR #440, [browser composer mount telemetry](https://github.com/Mamoussa1966/free-chat-app/pull/440), remains OPEN and diagnostic-only.
- Its base SHA is stale: `209acecbdb53b3fbdfc2dfef788d56467cdf7c7c`, not current Production SHA `20ec6c5c213952c250dfb400030356db481eec72`. Its continuity preflight also references an older Issue #79 comment and old Production head.
- No review submissions or inline review threads were returned. GitHub currently reports mergeable=true, but that does not update its stale base/preflight. Do not merge as-is; any reuse requires refreshed continuity preflight, current-base review and exact-head CI.
- Its historic 8.947 s median is three warm-process samples on the old SHA, not a current-production measurement. Do not use it as a current baseline.

---

## Historical snapshot retained for audit — 2026-12-22

The prior snapshot text below is retained unchanged as historical context. Its production SHA, latest-comment pointer and run inventory are superseded by the 2026-12-23 evidence above. Always perform a fresh continuity preflight before acting.


**Snapshot date:** 2026-12-22  
**Repository:** `Mamoussa1966/free-chat-app`  
**Production branch:** `gitops-v0.4-final`  
**Purpose:** durable resume state. This is a snapshot, not a replacement for a fresh GitHub preflight.

## Authoritative references

- Owner-pinned Acceptance Baseline commit: `0d636f59ba8a79bbe011a4d68d4ba733fda3c646`
- Baseline file blob SHA: `0c2958a4c6886a5a169c68c131cd087067b50284`
- Baseline file: `docs/AI_COUNCIL_AUTHORITATIVE_ACCEPTANCE_BASELINE_2026-11-30.md`
- Latest Issue #79 comment observed: [#7960722509](https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-7960722509), created `2026-12-22T17:25:36Z` (`20:25:36` Asia/Riyadh).
- Immediately preceding engineering status: [#7959972983](https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-7959972983).

## Production source identity

Direct GitHub ref read for `refs/heads/gitops-v0.4-final` returned:

`d7143b6a3e94562fad66d3d5438d3e30011d4b39`

This is the verified Git production branch HEAD at this snapshot. It is **not** proof that the hosted Streamlit process has loaded this commit.

## Latest performance experiment and decision

- PR #435, `perf(auth): combine browser recovery and GitHub callback listeners`, final head `9fb3cc1c424c2837dd121a42fb2984f3b3c01c9a`, is **CLOSED / UNMERGED**.
- First three-run median: `2445.1 ms` (samples `2055.7 / 2445.1 / 2454.2 ms`).
- One justified repeat median: `2116.1 ms` (samples `2058.1 / 2116.1 / 2655.0 ms`).
- PR #431 reference median: `1934.0 ms`.
- Both PR #435 benchmark batches failed the performance gate and were slower than the PR #431 reference. No merge or deployment occurred. Do not reopen/retry the same component-combination hypothesis without materially new evidence.
- PR #431's `1934.0 ms` median was measured in an isolated local Streamlit + Supabase test-project harness, not on hosted Production. Hosted authenticated navigation-to-composer within 2 seconds remains **NOT_PROVEN**.

## Runtime identity and CI

For production SHA `d7143b6a3e94562fad66d3d5438d3e30011d4b39`:

- AI Council CI push run `51120379567` — SUCCESS.
- AI Council CI push run `51116329210` — SUCCESS.
- AI Council CI run `51113637990` — SUCCESS, `1620 passed / 3 skipped`, ZIP/SHA verification succeeded.
- HOTFIX164.15 run `51113637939` — workflow SUCCESS; final publication step was SKIPPED by its explicit closure condition.
- HOTFIX164.16 run `51113637844` — SUCCESS.
- HOTFIX164.17 run `51113637979` — SUCCESS.
- Runtime Identity run `51113638026` on the Production SHA — FAILURE after 19 attempts with `RUNTIME_PROBE_SCHEMA_TIMEOUT`. Health precheck returned HTTP 200, but the anonymous browser probe did not observe the runtime identity schema. Live runtime commit, complete source bundle and main-room revision are **NOT_PROVEN** by this production-head run.
- Newer PR-triggered workflow run `51121439223` (PR #435 head) — public unauthenticated Streamlit shell browser job SUCCESS; the separate “Verify deployed Streamlit runtime SHA against current Production HEAD” job was **SKIPPED** because this was a pull-request event. It is not production runtime identity evidence.
- PR #435 exact-head CI run `51121439305` — SUCCESS; related Auth, refresh-token, RLS and mobile browser acceptance runs were SUCCESS. Those functional passes did not override the failed performance gate or authorize merge.

Do not conflate passing CI with live deployment/runtime identity. The next runtime investigation must use the phase-specific sanitized diagnostics now present; it must not bypass authentication or recovery checks.

## Open PR inventory observed

The GitHub open-PR listing returned 24 open PRs after continuity PR #436 was created:

`#400, #280, #279, #357, #342, #276, #270, #267, #250, #239, #204, #175, #155, #154, #153, #143, #136, #135, #134, #128, #127, #118, #112, #436`.

PR #436 (`ci: enforce mandatory AI Council session continuity preflight`) is the new process-control PR on branch `docs/mandatory-continuity-gate-20261222`. Its exact head is recorded in its PR body and must be re-read after any push.

No open PR for the PR #435 startup component-combination experiment was present. Several listed items are historical Drafts, evidence-only PRs, dependency updates, or explicitly superseded/test-only work. Do not merge, close, rebase, or revive an unrelated PR as a side effect of startup work. Before any future PR, re-fetch the full open list and inspect the relevant PR's current diff, reviews, threads and exact-head CI.

## Cloudflare and closed gates

- Cloudflare G9 remains **CLOSED** under the owner-established baseline and project continuity instructions.
- This snapshot does not assert a new Cloudflare account/traffic/billing measurement. Read the latest retained evidence only when the task materially requires it; do not reopen G9 or request repeated proof without new evidence or explicit owner instruction.
- No Cloudflare Worker, Supabase, Streamlit hosting, secret, permission or billing setting was changed during this snapshot.

## Work performed in this continuity-gate change

- Read the pinned baseline at its exact immutable commit/blob reference.
- Read all Issue #79 comments and selected the newest comment by timestamp.
- Read production Git ref directly and verified the SHA above.
- Read the current open PR inventory, the current PR #435 closed/unmerged state and its performance disposition.
- Read exact-commit workflow runs and the active production ruleset.
- Verified PR #435's newer public-shell run separately from its skipped production Runtime Identity job.
- The live ruleset is ACTIVE and requires the status context `CI / regression-and-package`; the PR review-count rule is currently zero. The continuity validator is being added inside that existing required job, so no ruleset/permission mutation is needed.
- No application runtime source, production deployment, user data, provider, secret, permission, hosting, Worker, Supabase, or billing configuration is changed by this process-control change.

## Mandatory resume rule

At every new session, apply `docs/AI_COUNCIL_SESSION_CONTINUITY_GATE.md` from the beginning. Re-fetch all moving references. This snapshot is a pointer only and must never be treated as current without those reads.
