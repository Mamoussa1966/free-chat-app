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


## CURRENT RESUME STATE — 2026-12-22 after PR #436 (supersedes stale snapshot fields above)

### Fresh continuity preflight
- Owner-pinned Acceptance Baseline was re-read at immutable commit `0d636f59ba8a79bbe011a4d68d4ba733fda3c646`; exact file blob SHA: `0c2958a4c6886a5a169c68c131cd087067b50284`.
- All available Issue #79 comments were re-read. Newest by `created_at`: [#7961723554](https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-7961723554), created `2026-12-22T17:55:54Z`.
- Production branch ref was fetched directly from GitHub: `refs/heads/gitops-v0.4-final = da5b6e4f6e517183e7ab652bb6b3bdf29cacdb19`.
- PR #436 is MERGED at that exact Production HEAD. Exact PR head `8acda7150ce293bfa89b4e15366a46d6b708f123`; required CI run [#51126490648](https://github.com/Mamoussa1966/free-chat-app/actions/runs/51126490648) SUCCESS. Four production-push workflows on `da5b6e4...`: AI Council CI [#51129015751](https://github.com/Mamoussa1966/free-chat-app/actions/runs/51129015751), HOTFIX164.15 [#51129015704](https://github.com/Mamoussa1966/free-chat-app/actions/runs/51129015704), HOTFIX164.16 [#51129015589](https://github.com/Mamoussa1966/free-chat-app/actions/runs/51129015589), HOTFIX164.17 [#51129015753](https://github.com/Mamoussa1966/free-chat-app/actions/runs/51129015753) — all workflow conclusions SUCCESS. HOTFIX164.15's conditional final-publication child remained SKIPPED by its evidence gate; this is not publication PASS.
- Latest open PR inventory after #436 merge: 18 PRs — `#357, #342, #270, #267, #250, #239, #204, #155, #154, #153, #143, #136, #135, #134, #128, #127, #118, #112`. No active PR is a competing main-room startup optimization. #154 and #155 explicitly state they were superseded by merged #156; do not independently revive them. PR #435 remains CLOSED / UNMERGED after two performance batches slower than #431; do not repeat that listener-combination experiment.
- Continuity gate document is present at Production HEAD. The mandatory preflight applies to this next PR. The current-state file itself was stale after #436 and is being reconciled in the new candidate branch before opening its PR.

### Owner-supplied live Runtime Identity and browser evidence
- Owner-provided runtime report is tied to the directly verified Production SHA `da5b6e4f6e517183e7ab652bb6b3bdf29cacdb19`, source `git_rev_parse_HEAD`, branch `gitops-v0.4-final`. This is owner-supplied app evidence recorded here; it was not independently queried from the hosted browser by the GitHub connector.
- Runtime Identity: HOTFIX123 Release Identity Gate PASS; frozen provider `V22.1-HOTFIX123.2-SINGLE-REQUEST-DETERMINISM-LIVE-CASCADE`; `Runtime Match=True`. Public runtime probe schema v1 PASS and matches the runtime attestation. `source_bundle_complete=true`; source-bundle contract `hotfix164.30-deployment-source-attestation/v1`; runtime bundle SHA-256 `dbc9342f54d27a149bf41d5b428592a8b95e995d18984c7ac56bb045d4279c3e`; public probe module SHA-256 `a990f2af935c31556598c39d0838def90b4bbdd43e918ddf392bf6e54baf8e29`; public probe bundle SHA-256 `b4ac9646ffeb098ec39e8bc431fd46cb256295f9e97c7d2b55838acaf61ff5bb`; main-room UI revision `council-main-room-v4-20261216`.
- Process PID 247; Streamlit process start `2026-12-22 21:07:08 AST / 18:07:08 UTC`. Main-module import `0.4577s`; process-start to module import `9.029s`; module-ready to first app-script entry `27.518s`; process-start to first app-script entry `37.006s`. These are process-lifecycle timings, not navigation-to-visible-room timings.
- The browser navigation time origin converts to `2026-12-22 21:07:42.7126 AST`, about 34.7 seconds after the Streamlit process start; first script entry was `21:07:45.511 AST`, about 2.8 seconds after that navigation origin. Therefore the 37.006-second process-to-script metric must not be reported as the user's observed page-open time.
- Supplied browser timings for that navigation: response start `336.1ms`; DOMContentLoaded `1530.8ms`; load event `1531.5ms`; FCP `2988ms`; hidden app-shell marker `3874.4ms`; room title `4924.1ms`; composer textbox visible `8030ms`. The title-to-composer interval was `3105.9ms`. The shell marker is hidden instrumentation, not proof of user-visible room readiness.
- Same report: Auth gate execution about `2.7ms`; room-shell render `86.5ms`; full normal room script `130.7ms`; participant controls render `4.1ms`; composer server render `4.1ms`; Recovery readiness wait reported `1.5198s` across a Streamlit rerun/recovery-readiness path. The Auth decision must remain fail-closed; no Auth wait may be bypassed based on these numbers.
- This is one owner-supplied hosted navigation sample. Cold/warm classification and a repeated hosted median are **NOT_VERIFIED**. Do not treat it as a benchmark batch.

### Comparable isolated browser baseline and performance interpretation
- PR #431 exact-head Auth browser workflow [#51107081760](https://github.com/Mamoussa1966/free-chat-app/actions/runs/51107081760), on head `f4d85263f7b628fc104c13c95a162a61185b59dc`, measured three independent page navigations using the isolated local Streamlit harness and pinned Supabase test project. The Fernet envelope remained encrypted and its `verified_at` age was 301 seconds; Account A remained authenticated in all openings.
- Exact output: navigation-to-visible-composer `1933.8 / 1934.0 / 1938.0ms`; median `1934.0ms`. FCP `156–164ms`; shell marker `693.3–749.9ms`; title `1502.4–1559.8ms`; composer milestone `1714.3–1790.6ms`. The job's two tests passed. This is a local isolated baseline, **not hosted Production timing**.
- Do not compare the hosted single sample (`8030ms`) directly to the isolated CI baseline (`1934ms`); they are different environments. The app-server script/render path is short after script entry. A measured title-to-composer delay and the source's two default-collapsed but eagerly computed primary-room option panels justify a narrow, testable lazy-render candidate; they do not yet prove causality.
- Candidate merge gate: three independent authenticated runs on the exact final PR head must achieve median navigation-to-visible-composer `<=1784ms` (at least 150ms better than the `1934ms` baseline), with no median FCP, shell or title regression exceeding 150ms, and all session/security/function acceptance green. If improvement is not repeatable or any required evidence is missing/fails, do not merge; close the candidate unmerged.

### Current performance candidate — NOT MERGED
- Branch: `perf/lazy-main-room-controls-20261222`; latest observed head before this Current State reconciliation: `5a7ef741677e61b319c6c9bdefe87e6c53b75e25` (re-fetch branch ref after this doc update).
- Change scope: `main.py`, `tests/test_council_mobile_ux.py`, `tests/browser/test_mobile_acceptance.py`. It renders the main-room participant and optional advanced panels lazily with Streamlit expander `on_change="rerun"` / `.open`; after first opening, it keeps the widgets mounted so selected providers, save-only state, advanced two-provider option, Chairman option and folder upload are not lost on collapse. Existing widget keys are preserved, including `council_require_two_providers_{selection_nonce}`; state from previously mounted widgets is detected for hot-reload continuity.
- Existing Auth gate ordering and implementation, recovery-first behavior, Fernet storage, refresh, account switching, RLS, persistence, Request/Round allocation, provider dispatch, composer submit gate, and the actual message/attachment submission path are not intentionally changed. The initial closed panels should not render their inner controls; the composer remains the primary first-use action.
- Browser acceptance additions verify the panels are initially closed and inner controls absent, then open/collapse/reopen them and assert widget values and folder uploader remain mounted. No prompt, provider call or production data write is made by this check.
- Final branch diff was reviewed against Production: three source/test files only before this Current State appendix; 3 commits ahead, zero behind. The exact PR-head CI and authenticated three-opening performance test have **NOT_RUN** on this candidate. No PR has been opened, no merge authorized/executed, and Production remains unchanged. After updating this file, re-read the branch head, re-review the full four-file diff, and include its exact SHA in the PR continuity record.
- Acceptance docs referenced for the Streamlit behavior: `st.expander` API `https://docs.streamlit.io/1.65.0/develop/api-reference/layout/st.expander` and performance guidance `https://docs.streamlit.io/develop/concepts/design/performance`. Lazy rendering is an implementation hypothesis until the browser benchmark passes.

### Cloudflare and cost boundary — unchanged
- Cloudflare G9 remains **CLOSED**. No new Cloudflare account, deployment, traffic, billing, entitlement, Workers AI or Observability evidence was obtained in this continuation. Account-level Cloudflare plan/entitlements, billable usage, actual Workers AI usage, actual Observability and Log Explorer remain at their prior **UNVERIFIED / PARTIAL** disposition; do not infer zero usage/Free plan or reopen G9.
- No Cloudflare Worker, traffic split, token/scope/secret, Supabase/Auth/RLS/database, Streamlit hosting, permission, billing or production setting was changed. No provider API/inference request was made. Strict `$0` preserved.
