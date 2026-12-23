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

---

## POST-PR #442 LIVE SINGLE-PASS TURN ACCEPTANCE — 2026-12-23

### Production identity and code acceptance
- Production branch remains `gitops-v0.4-final` at `13bfaec199333a3c86424cf9672f91e7e8b98db5`.
- Owner in-app Runtime Identity report identifies the same checkout SHA; HOTFIX123 Release Identity PASS; Runtime Match=True; public runtime probe PASS; complete source bundle under `hotfix164.30-deployment-source-attestation/v1`.
- PR #442 is MERGED at the above SHA. Exact tested PR head: `1b2543d3a4a60d6017378dafd50ac154305c3636`.
- PR #442 exact-head AI Council CI run #51205563091: SUCCESS; mandatory continuity PASS; 1,631 passed / 3 skipped; ZIP/SHA round-trip PASS.
- Post-merge AI Council CI push run #51206729498: SUCCESS on exact Production SHA `13bfaec199333a3c86424cf9672f91e7e8b98db5`.
- Post-merge HOTFIX164.15 #51206151158, HOTFIX164.16 #51206151154, HOTFIX164.17 #51206151167, and Mobile UI #51206150944: SUCCESS.
- Supabase RLS #51205549470, Auth session/refresh/PostgREST isolation #51205549476, and backup/restore two-account isolation #51205549454: SUCCESS.
- Cloudflare canary build: SUCCESS; build ID `73b87ca5-96a0-44ab-b258-fcae07660d11`, version ID `85a89000-47c0-4752-a855-ba801563cadb`. No Worker source/config changed in PR #442.
- The separate GitHub Actions Runtime Identity browser run #51206151913 ended with `RUNTIME_PROBE_SCHEMA_TIMEOUT`: app health HTTP 200, but the probe used a fresh anonymous browser with no login, saved-chat access, prompt submission, Send action, or provider inference. It therefore did not prove a runtime SHA and is not a contradictory authenticated in-app report. Owner in-app Runtime Identity evidence above is retained as a distinct evidence source.

### Owner-performed live Council request — durable PASS
- Conversation ID: `03c5ee52dd214f5cbf96295ac59fdd03`.
- Request ID: `9cefb303ba0d4ad6a6c0a647aa1b388c`.
- Message ID: `fa0980b476a549f899964c6f9c7a7717`.
- Canonical Round ID: `03c5ee52dd214f5cbf96295ac59fdd03:9cefb303ba0d4ad6a6c0a647aa1b388c:r1`.
- Canonical Round start: `2026-12-23T00:28:19.906Z`; finish: `2026-12-23T00:28:31.534Z`; persisted start-to-finish duration: 11.628 seconds.
- Request state `COMPLETED`; one round; Round state `COMPLETED`; two selected seats, two provider executions, two successful seats, two attempts total.
- Selected/executed seats: `cloudflare_workers_ai` and `groq_cloud`. Owner-visible provider timings: Cloudflare 8.125s, Groq 1.935s. Both provider outputs were visible with finish reason `STOP · COMPLETED`.
- Chairman requested: `false`; peer review requested: `false`; peer-review status: `NOT_REQUESTED_SINGLE_PASS`. No second/review round.
- Canonical request and runtime request projection both show `COMPLETED`; request has exactly one linked user Message and one canonical Round. Canonical storage `canonical_store_committed=true`, revision `33`, checksum present; Supabase row updated at `2026-12-23T00:28:35.769788Z`.
- Seat-result slots retain per-seat keys; only the two explicitly selected seats executed successfully. Other seats remained `NOT_CONFIGURED` / `NOT_EXECUTED`; no unselected provider dispatch is shown.
- This is a successful live single-pass turn and a durable checkpoint acceptance for PR #442. No synthetic database rows were created and no historical rows were edited.

### Remaining performance boundary — do not conflate with send latency
- The owner-performed send/round test completed in under one minute; database start-to-finish for the Round was 11.628 seconds.
- This does **not** close cold-start/navigation performance. The latest owner runtime sample on this SHA reported process-start→run_app 113.447s, main-module-ready→run_app 76.504s, and browser navigation→native textarea visible 7,305.3ms. The browser sample is a single observation; it is not a benchmark.
- The existing PR #440 remains OPEN / unmerged at head `2a5d92d1c089c6937a95b8622250fc58dfa5da08`, based on old Production SHA `209acecbdb53b3fbdfc2dfef788d56467cdf7c7c`; do not repeat or merge it as a side effect. Performance target remains open pending a distinct, measured root cause and a small behavior change with exact-head acceptance.
- No Auth/session/recovery/RLS/persistence logic, production data, secrets, permissions, Streamlit hosting, Worker configuration, billing, or provider policy was changed for this evidence update. Strict $0 remains in force.
