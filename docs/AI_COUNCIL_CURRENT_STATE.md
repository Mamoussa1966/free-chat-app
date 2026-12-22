# LATEST OWNER-PROVIDED RUNTIME CHECKPOINT — 2026-12-22 21:07 AST

This addendum supersedes the older Runtime Identity and startup-performance statements below where they conflict. It does not replace the immutable owner-pinned Acceptance Baseline.

## PR #437 — browser startup stage diagnostics (all required checks PASS; open, not merged)

- PR: [#437](https://github.com/Mamoussa1966/free-chat-app/pull/437), branch `perf/browser-composer-mount-diagnostics-20261222`.
- Exact PR head: `ed51b474188632b461fde049e3aef468644b6272`; base Production SHA: `da5b6e4f6e517183e7ab652bb6b3bdf29cacdb19`.
- Scope: diagnostics-only browser milestone instrumentation in `main.py` and three tests. No Auth, Recovery, Fernet, RLS, persistence, provider, Cloudflare, hosting, secret, permission, billing, or production data changes.
- Exact-head AI Council CI run 7323 on exact final head: SUCCESS, including continuity preflight, frozen HOTFIX164.30 identity contract, full regression/package, release ZIP and SHA-256 sidecar.
- Exact-head Mobile UI acceptance run 754 on exact final head: SUCCESS, including phone viewport and Auth UI encrypted restore/account-switching browser jobs. Authenticated browser UI acceptance: SUCCESS, including login, encrypted restore, stale verified_at envelope retention, and account A→B isolation.
- Exact-head Supabase RLS/two-account isolation run 942 on exact final head: SUCCESS.
- Exact-head Runtime Identity acceptance run 600 on exact final head: SUCCESS (PR workflow result only; not a substitute for post-merge production Runtime Identity).
- Exact-head Voice browser smoke run 848 on exact final head: SUCCESS.
- Supabase Auth refresh-token live acceptance run 127 on exact final head: SUCCESS. Log confirms account A and B sign-in, restore refresh, refresh chain, identity isolation, and both session cleanups.
- Initial CI run 7307 failed only at continuity preflight because the PR body recorded a stale head SHA; no tests ran in that attempt. The preflight was corrected to the exact head; the subsequent run 7309 passed. Run 7308 was cancelled during head/body synchronization.
- Authenticated browser test emitted three local isolated openings: median navigation→composer 2,065.5 ms (target ≤2,000 ms NOT MET); first FCP 236–240 ms; shell 1,102–1,123 ms; room title 1,634–2,187 ms; participant/advanced/composer panel about 1,745–2,301 ms; textarea 1,936–2,422 ms. Empty timeline correctly classified `NOT_RENDERED`. These are isolated test-environment measurements, not Production timing.
- PR #437 remains OPEN and unmerged. No production deployment or source mutation occurred. No review threads or reviews were present at the inspected head. All required exact-head checks are PASS. The old AI Council CI run 7322 failed only at the continuity preflight due a stale recorded SHA and skipped all tests; exact-head run 7323 passed after the PR body was synchronized. Authenticated browser median remains 2,065.5 ms, so the ≤2 s target is NOT MET.

## Fresh continuity references
- Owner-pinned Acceptance Baseline commit: `0d636f59ba8a79bbe011a4d68d4ba733fda3c646`.
- Baseline file blob SHA: `0c2958a4c6886a5a169c68c131cd087067b50284`.
- Latest Issue #79 evidence: [#7962476188](https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-7962476188).
- Previous mandatory-continuity merge checkpoint: [#7961723554](https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-7961723554).
- Production `gitops-v0.4-final` SHA: `da5b6e4f6e517183e7ab652bb6b3bdf29cacdb19`, independently recorded in the immediately preceding Issue #79 merge checkpoint and confirmed by owner-provided Runtime Identity.

## Owner-provided live Runtime Identity — PASS
- Runtime checkout SHA: `da5b6e4f6e517183e7ab652bb6b3bdf29cacdb19`; branch `gitops-v0.4-final`; PID 247.
- HOTFIX123 Release Identity Gate PASS; Runtime Match=true; frozen provider/core identity `V22.1-HOTFIX123.2-SINGLE-REQUEST-DETERMINISM-LIVE-CASCADE`.
- V26.3 Authoritative Conversation Persistence / Message→Request→Round Chain / HOTFIX145 Core Preserved.
- Runtime schema `ai-council-runtime-source-identity/v1`; complete source bundle; `hotfix164.30-deployment-source-attestation/v1`; public runtime probe PASS and matches runtime attestation.
- Module SHA-256: `a990f2af935c31556598c39d0838def90b4bbdd43e918ddf392bf6e54baf8e29`.
- Public probe source bundle SHA-256: `b4ac9646ffeb098ec39e8bc431fd46cb256295f9e97c7d2b55838acaf61ff5bb`.
- Runtime source bundle SHA-256: `dbc9342f54d27a149bf41d5b428592a8b95e995d18984c7ac56bb045d4279c3e`.
- Main room UI revision: `council-main-room-v4-20261216`.

## Browser startup measurements — one owner-provided navigation
- Navigation time origin: 2026-12-22 18:07:42.7126 UTC.
- Response start 336.1 ms; DOMContentLoaded 1,530.8 ms; load 1,531.5 ms; FCP 2,988 ms.
- Observer started 3,618.5 ms; app shell 3,874.4 ms; room title 4,924.1 ms; composer panel + textarea + submit button visible 8,030 ms.
- Room title→usable composer: 3,105.9 ms. Navigation→composer: 8.030 s.
- This is one observed navigation, not a three-run cold/warm acceptance batch. Hosted navigation→composer ≤2 s remains NOT_PROVEN.

## Correct interpretation of server phases
- Process start 18:07:08 UTC; module import 0.4577 s; module-ready→first app script 27.5179 s; process→first app script 37.006 s.
- Navigation began 18:07:42.7126 UTC; first app script entry 18:07:45.511 UTC, 2.7984 s after navigation. Thus module-ready→app primarily includes idle wait for the first browser-triggered Streamlit script; it is not 27.5 s of Python import or room-render work.
- Recovery readiness 1.5198 s spans run 1 entry 18:07:45.511 UTC to run 2 entry 18:07:47.032 UTC (1.521 s). It is a valid cross-rerun recovery-first readiness interval, not a timing contradiction.
- Auth Gate ALLOWED; saved session SESSION_VALID; runtime attestation MATCH; release identity PASS.
- Server render phases: room shell 86.5 ms; sidebar 23.6 ms; participant controls 4.1 ms; composer server render 4.1 ms; normal room script completion 130.7 ms.
- These server timings do not explain the browser-visible 3.106 s gap from room title to composer. The remaining measured delay is in browser-side Streamlit UI delivery/mounting, but the current telemetry does not isolate history/participant/advanced-panel and textarea/button sub-stages.

## Engineering decision
- Do not modify Auth, recovery-first, Fernet encryption, saved-session revalidation, refresh-token rotation, RLS, persistence, or Message→Request→Round to pursue speed.
- Do not repeat PR #435's failed combined-listener experiment.
- A future narrow diagnostics-only PR may add privacy-safe browser milestones for history, participant controls, advanced controls, composer panel, textarea and submit button separately. It must not inspect values/text/URLs/cookies/storage, make network/provider calls, or alter auth/persistence behavior. Exact-head CI and relevant Auth/RLS/browser regressions remain mandatory before merge.
- No application source, hosting, Worker, Supabase, secrets, permissions, billing, provider, or production-data mutation was made for this checkpoint.
- Strict $0 preserved. Cloudflare G9 remains CLOSED.
- Current open PR inventory after PR #436: 23 open PRs as recorded in Issue #79 comment #7961723554; no active startup-performance PR is present. PR #342 is an unrelated saved-provider-telemetry change; PR #357 is an evidence-only PR based on an evidence branch, not Production.

---

# AI Council — Current State Snapshot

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
