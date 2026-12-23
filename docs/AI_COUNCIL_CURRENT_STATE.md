# AI Council — Current State Snapshot

**Snapshot date:** 2026-12-23  
**Repository:** `Mamoussa1966/free-chat-app`  
**Production branch:** `gitops-v0.4-final`  
**Purpose:** durable resume state. This is a snapshot, not a replacement for a fresh GitHub preflight.

## Authoritative references

- Owner-pinned Acceptance Baseline commit: `0d636f59ba8a79bbe011a4d68d4ba733fda3c646`
- Baseline file blob SHA: `0c2958a4c6886a5a169c68c131cd087067b50284`
- Baseline file: `docs/AI_COUNCIL_AUTHORITATIVE_ACCEPTANCE_BASELINE_2026-11-30.md`
- Latest Issue #79 comment observed: [#7973125391](https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-7973125391), created `2026-12-23T00:17:55Z` (`03:17:55` Asia/Riyadh).
- Immediately preceding engineering status: [#7959972983](https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-7959972983).

## Production source identity

Direct GitHub ref read for `refs/heads/gitops-v0.4-final` returned:

`13bfaec199333a3c86424cf9672f91e7e8b98db5`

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


## 2026-12-23 — PR #442 storage checkpoint hardening and deployment status

### Production and merge
- PR #441 merge commit: `ce27294649dd9ff45fea2484398fd4aba9cfe1f2`.
- PR #442: [merged](https://github.com/Mamoussa1966/free-chat-app/pull/442); exact tested head `1b2543d3a4a60d6017378dafd50ac154305c3636`; squash merge commit `13bfaec199333a3c86424cf9672f91e7e8b98db5`.
- Direct Production branch read after merge equals `13bfaec199333a3c86424cf9672f91e7e8b98db5`; previous head was `ce27294649dd9ff45fea2484398fd4aba9cfe1f2`; direct compare is ahead_by=1, behind_by=0.
- PR #442 changed only `supabase_conversation_repository.py` and `tests/test_supabase_conversation_repository.py`. No migration, Auth, encryption, recovery, account-switching, RLS policy, secret, permission, billing, hosting or Worker source/config change.

### Incident correlation
- Request `8a3f7f5e544c48f8991b9c30e0102d04` was created at `2026-12-22 22:33 UTC` and its conversation row updated at `22:41:21 UTC`; both predate PR #441 merge at `23:18:46 UTC`. It is not a post-PR-441 verification turn.
- Production Supabase read-only query after PR #442 merge confirms that this historical Request remains `COMPLETED`, its Round remains `COMPLETED`, Chairman was requested, one Chairman invocation was recorded with PARTIAL synthesis, and the row timestamp/content remain unchanged.
- Supabase PostgREST logs around the terminal checkpoint show GET/POST HTTP 200/201. The response body was not retained in available logs, so the exact client-side representation failure (empty, malformed or mismatched) is not proven.
- PR #442 keeps exact owner/checksum verification and adds one owner-scoped read-back after an empty, malformed or unusable successful upsert representation. Only a full canonical snapshot match is accepted. HTTP/auth/RLS errors and mismatches remain fail-closed.

### Exact-head tests for PR #442
- AI Council CI PR run `51205563091`: SUCCESS; continuity gate PASS; `1,631 passed, 3 skipped`; release ZIP round-trip and SHA-256 sidecar PASS. Candidate ZIP SHA-256 `f4bcbfa1b9e06cfe5dc77b0d6bc5df82f9deac23aaeef7db4c678021c06231c2`.
- Supabase RLS local database tests `51205549470`: SUCCESS.
- Auth live sessions/refresh/PostgREST two-account isolation `51205549476`: SUCCESS; account isolation and cleanup PASS.
- Live backup/restore two-account isolation `51205549454`: SUCCESS; idempotency and synthetic-record cleanup PASS.
- Mobile UI acceptance `51205549507`: SUCCESS; phone viewport test 2 passed.
- Anonymous public Streamlit shell check `51205549529`: SUCCESS; HTTP 200, Streamlit root present, no application error. This is an anonymous shell check, not an authenticated room test.
- Post-merge AI Council CI push run `51206151047`: SUCCESS; `1,631 passed, 3 skipped`; ZIP/SHA verification PASS.
- Post-merge HOTFIX164.15 run `51206151158`, HOTFIX164.16 run `51206151154`, HOTFIX164.17 run `51206151167`, and mobile UI run `51206150944`: SUCCESS.
- Cloudflare canary build check completed SUCCESS, build ID `73b87ca5-96a0-44ab-b258-fcae07660d11`, version ID `85a89000-47c0-4752-a855-ba801563cadb`. No Worker files were in PR #442's diff.
- PR #440 remains open on its old base and was not modified or re-run.

### Live runtime and performance status — do not overclaim
- Post-merge Runtime Identity run `51206151913` on Production SHA `13bfaec199333a3c86424cf9672f91e7e8b98db5` is currently IN_PROGRESS at the browser-install stage. Its deployed-SHA/source-bundle probe has not yet produced PASS; runtime identity is therefore NOT_YET_PROVEN for this merge.
- The free GitHub Actions browser produced anonymous 390x844 evidence (artifact `17610206438`). It redirected through Streamlit auth/login and back to the public app root, HTTP 200. It did not access the authenticated Council room or submit a request. Screenshot is retained in GitHub Actions artifact `17610206438` from run `51205549529` (anonymous public-shell evidence).
- PR #442's Auth UI test harness measured navigation-to-composer openings `2063.6 / 2105.9 / 2103.4 ms`, median `2103.4 ms`; the 2000 ms local target was not met. Scope is an isolated local Streamlit + dedicated Supabase test project, not hosted Production cold/warm timing.
- No post-PR-441 provider-backed live Council request has yet been proven with Chairman explicitly off. Do not infer the previous Request was a post-merge test.
- Strict $0 policy preserved. No paid browser automation or provider inference was used. CI test data used the dedicated test project and synthetic rows were cleaned up. Production conversation evidence was read-only.

## Mandatory resume rule

At every new session, apply `docs/AI_COUNCIL_SESSION_CONTINUITY_GATE.md` from the beginning. Re-fetch all moving references. This snapshot is a pointer only and must never be treated as current without those reads.
