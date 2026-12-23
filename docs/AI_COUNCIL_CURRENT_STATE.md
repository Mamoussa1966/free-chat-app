# AI Council — Current State Snapshot

**Fresh reconciliation:** 2026-12-24 (Asia/Riyadh)  
**Repository:** `Mamoussa1966/free-chat-app`  
**Production branch:** `gitops-v0.4-final`  
**Production HEAD directly verified:** `925f5d8230f8c6ee64df7406f364ff3d42f31332`  
**Evidence branch:** `evidence/acceptance/20261224-925f5d8-postmerge-reconciliation`

## Latest verified continuation pointers
- Latest Issue #79 reconciliation comment: [#8009156863](https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-8009156863).
- Immutable Acceptance Baseline commit: `0d636f59ba8a79bbe011a4d68d4ba733fda3c646`; blob: `0c2958a4c6886a5a169c68c131cd087067b50284`.
- Previous owner-provided in-app Runtime Identity report remains retrievable at Issue #79 comment [#8005884518](https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-8005884518). It proves the older runtime SHA `20ec6c5c213952c250dfb400030356db481eec72`, not the current `925f5d8…`.

## Merged production changes
- PR #448 merged at `d1cf0c0347de223d0ebf6c67be7bb9fc557e7674`. Final tested PR head `aa43a61f5eac6abe7e7b8152e82f50be7576dbf0`; its exact-head CI, final phone/Auth UI, Auth refresh, RLS and Voice checks passed. The earlier phone-viewport failure on an older head found a JavaScript runtime-copy handler issue; the fix was included on the final tested head before merge.
- PR #449 was rebuilt on the exact #448 merge base `d1cf0c0347de223d0ebf6c67be7bb9fc557e7674`, final tested head `40fe474d1ee711e7d9eefae4c0c2b9ef04c6201e`, and merged at current Production HEAD `925f5d8230f8c6ee64df7406f364ff3d42f31332`.
- #449's fail-closed Chairman submission preflight recomputes the current zero-cost eligible Chairman pool and rejects missing, disabled, ineligible or participant-overlapping choices before history restore and before Message/Request/Round identity allocation. The lower-level overlap guard remains defense in depth.

## Exact Production-HEAD acceptance
For `925f5d8230f8c6ee64df7406f364ff3d42f31332`:
- AI Council CI [#51438167086](https://github.com/Mamoussa1966/free-chat-app/actions/runs/51438167086): SUCCESS; **1,644 passed / 3 skipped**; frozen release identity, ZIP/SHA-256 sidecar and extracted ZIP round-trip PASS.
- Mobile phone viewport [#51438167080](https://github.com/Mamoussa1966/free-chat-app/actions/runs/51438167080): SUCCESS.
- Voice [#51438166860](https://github.com/Mamoussa1966/free-chat-app/actions/runs/51438166860): SUCCESS.
- HOTFIX164.15 [#51438166614](https://github.com/Mamoussa1966/free-chat-app/actions/runs/51438166614): workflow SUCCESS; publication was intentionally skipped by its closure condition.
- HOTFIX164.16 [#51438166728](https://github.com/Mamoussa1966/free-chat-app/actions/runs/51438166728): SUCCESS.
- HOTFIX164.17 [#51438166676](https://github.com/Mamoussa1966/free-chat-app/actions/runs/51438166676): SUCCESS.
- The push-event Mobile/Auth run's Auth UI subjob was SKIPPED by its workflow condition. Exact-head PR #449 encrypted Auth restore/account-switch UI acceptance passed in #51436747538; do not describe that as a new post-merge Auth UI run.

## Live deployment identity — NOT_PROVEN
- Runtime Identity workflow [#51438166642](https://github.com/Mamoussa1966/free-chat-app/actions/runs/51438166642) completed FAILURE after 19 anonymous-browser attempts.
- Public app health returned HTTP 200 / `ok`, but the anonymous browser did not observe `ai-council-public-runtime-identity/v1`; failure code: `RUNTIME_PROBE_SCHEMA_TIMEOUT`.
- The workflow's `runtime_commit`, `runtime_commit_source`, `main_room_ui_revision`, `source_bundle_sha256`, `source_bundle_complete` and public probe module SHA remain **NOT_PROVEN** for current Production HEAD.
- This CI probe did not sign in, read chats, submit a prompt, press Send or invoke any provider. HTTP 200 alone is not deployed-source proof.
- Do not repeat the same anonymous probe without a material access-path change. A fresh authenticated in-app Runtime Identity report for exact Production SHA `925f5d8230f8c6ee64df7406f364ff3d42f31332` is required to close this gate.

## Assistant-side GitHub re-verification — 2026-12-24

- Re-read the immutable owner-pinned Acceptance Baseline at commit `0d636f59ba8a79bbe011a4d68d4ba733fda3c646`; the fetched file blob is `0c2958a4c6886a5a169c68c131cd087067b50284`, matching the recorded pointer.
- Re-fetched every available Issue #79 comment. The newest remains #8009156863, created `2026-12-23T21:16:50Z` (00:16:50 Asia/Riyadh on Dec 24).
- Direct GitHub refs independently confirm Production `gitops-v0.4-final` = `925f5d8230f8c6ee64df7406f364ff3d42f31332`. The evidence-only branch was at `94875c4d341b017ce9ab3a687a18d42c7f74b166` before this supplementary note. No Production ref was changed.
- Re-read the exact-HEAD Runtime Identity run #51438166642 (run 671; head `925f5d8230f8c6ee64df7406f364ff3d42f31332`). Its job failed after 19 anonymous-browser attempts: health HTTP 200 / `ok`, but `RUNTIME_PROBE_SCHEMA_TIMEOUT`; `runtime_commit`, source, UI revision, bundle hash/completeness and probe-module hash remain NOT_PROVEN. The log records no post-probe Production HEAD read.
- Inspected the exact Production verifier and probe source. The verifier opens `?runtime_probe=1`, waits 12 seconds for visible schema text, reads the last `pre` block, and retries for up to 540 seconds at 15-second intervals. The app source contains a read-only public probe route before the normal Auth gate. The failure log deliberately omits page content and response bodies, so the specific live cause (route not served, hosting/access boundary, or browser-visible rendering mismatch) is NOT_IDENTIFIED; do not claim a root cause from the timeout alone.
- The workflow currently declares only `pull_request` and `push` triggers; it has no `workflow_dispatch`. The available GitHub connection can read workflow runs/logs and rerun failed jobs but exposes no workflow-dispatch operation. Rerunning the same failed job would repeat the unchanged anonymous access path; it was not repeated. No authenticated Streamlit session is available through the GitHub read connection, so no authenticated in-app identity report was generated by this assistant.
- Runtime Identity for Production SHA `925f5d8230f8c6ee64df7406f364ff3d42f31332` therefore remains **NOT_PROVEN**. The retained owner in-app report #8005884518 is valid only for older SHA `20ec6c5c213952c250dfb400030356db481eec72` and cannot be carried forward.
- Relevant open PR #440 remains OPEN, non-mergeable, based on stale `209acecbdb53b3fbdfc2dfef788d56467cdf7c7c`, head `2a5d92d1c089c6937a95b8622250fc58dfa5da08`; review submissions and review threads are both empty. Its older v4 diagnostic work is superseded by PR #448's v5 telemetry. Do not merge it as-is.
- No app/source/Production commit, deployment, hosting, Auth/RLS, Supabase, Cloudflare, provider, secret, permission, billing, conversation or session mutation occurred in this verification. No provider inference or paid browser action was performed.

---

## Performance and Chairman status
- PR #448 now supplies web-only cached display-sized JPEG serving and browser telemetry v5. The canonical PNG remains the Android/share/app-icon asset. Telemetry emits bounded numeric DOM-insertion, long-task and resource aggregates only; it does not export resource URLs/names, user text, Auth state, cookies or browser storage.
- Browser startup improvement remains **NOT MEASURED**. No equivalent authenticated navigation-to-composer v5 report has been supplied; logo size or CI success alone is not performance evidence.
- Chairman live inference and latency remain **NOT_PROVEN**. The previous overlapping selection was blocked with zero invocations; the new preflight is unit/CI validated, but no live Chairman request was run.
- PR #440 remains open on a stale base; its older v4 diagnostic work is superseded by v5 carried in #448. Do not merge it as-is.

## Safety and invariants
Strict $0 only. No paid APIs, paid fallback, Local Engine, provider inference, billing, secret, permission, Auth/RLS, Supabase, Cloudflare Worker, hosting or production configuration changes were made. Preserve recovery-first Auth, encrypted sessions, refresh rotation, account-switch isolation, RLS, and persisted Message→Request→Round integrity.

---

## Historical snapshot retained for audit — 2026-12-23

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
