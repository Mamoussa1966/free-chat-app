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


## Post-merge evidence — PR #437 (2026-12-22)

### Current production identity
- Production branch: `gitops-v0.4-final`.
- Directly fetched Production HEAD after merge: `158984643ca9a4376388ec7929ae21b6a8aa6a80`.
- PR #437: [perf(telemetry): split browser room startup milestones](https://github.com/Mamoussa1966/free-chat-app/pull/437) — MERGED by squash at `2026-12-22T18:36:52Z`.
- Exact tested PR head: `ed51b474188632b461fde049e3aef468644b6272`; merge commit is a single commit ahead of previous Production HEAD `da5b6e4f6e517183e7ab652bb6b3bdf29cacdb19`.
- Diff scope: only `main.py`, `tests/browser/test_mobile_acceptance.py`, `tests/browser/test_supabase_auth_ui.py`, and `tests/test_startup_phase_telemetry.py`. Change adds read-only browser visibility milestones; no application workflow, authentication, storage, provider dispatch, database, secret or billing behavior was intentionally modified.
- Newest Issue #79 comment at this checkpoint: [#7963412734](https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-7963412734).

### Exact-head PR and security/function acceptance
- AI Council CI on exact PR head [run #51136854695](https://github.com/Mamoussa1966/free-chat-app/actions/runs/51136854695): PASS. Continuity preflight, frozen provider identity, HOTFIX164.30 identity, full pytest, production core gate, release ZIP and SHA-256 sidecar all passed; `1,627 passed, 3 skipped`. Same-head push CI [#51136783087](https://github.com/Mamoussa1966/free-chat-app/actions/runs/51136783087): PASS.
- Supabase two-account RLS [#51136798117](https://github.com/Mamoussa1966/free-chat-app/actions/runs/51136798117): PASS; 53 SQL tests across the two policy files.
- Auth refresh/rotated-token acceptance [#51136798151](https://github.com/Mamoussa1966/free-chat-app/actions/runs/51136798151): PASS.
- Auth browser login, encrypted-session restore and account switching: second job of [Mobile UI workflow #51136798021](https://github.com/Mamoussa1966/free-chat-app/actions/runs/51136798021), PASS; 2 tests in 40.28s.
- Phone viewport acceptance [#51136798021](https://github.com/Mamoussa1966/free-chat-app/actions/runs/51136798021): PASS; 2 browser tests in 14.99s. It explicitly verifies the empty-history panel is `NOT_RENDERED`, rather than counting the always-present outer container as a rendered timeline.
- Voice virtual-microphone browser smoke [#51136798143](https://github.com/Mamoussa1966/free-chat-app/actions/runs/51136798143): PASS.
- Public Streamlit runtime-shell preflight [#51136798066](https://github.com/Mamoussa1966/free-chat-app/actions/runs/51136798066): PASS. The deployed-SHA job was appropriately skipped for the PR event and is handled by the post-merge push workflow.
- The authenticated browser batch used three independent document navigations in the isolated local Streamlit + pinned Supabase test project. Fernet envelope revalidation age: 301 seconds. Account A was confirmed authenticated after each opening; the encrypted envelope was retained. No prompt was submitted and no model/provider inference was called.

### Comparable startup diagnostics (local isolated browser only)
- Prior baseline: PR #431 browser acceptance [run #51107081760](https://github.com/Mamoussa1966/free-chat-app/actions/runs/51107081760), three authenticated openings; median navigation-to-visible-composer `1,934.0 ms`.
- New diagnostics: PR #437 Auth browser acceptance, three openings; median navigation-to-visible-composer `1,692.2 ms` (`241.8 ms` lower observation). Per-opening total times: `2,494.5 / 1,669.2 / 1,692.2 ms`.
- Median FCP: `160 → 192 ms` (+32ms). Median room-title: `1,553.8 → 1,465.1 ms` (88.7ms faster). Median composer-visibility telemetry: `1,723.9 → 1,628.5 ms` (95.4ms faster).
- The hidden `app_shell_marker` median was `740.6 → 896.4 ms` (+155.8ms). This is a hidden instrumentation marker and is not a visible shell/readiness proof; retain it as a separate diagnostic, never report it as user-visible opening time.
- All three authenticated empty-room openings classified the timeline as `NOT_RENDERED`. Cold/warm classification remains `NOT_VERIFIED`. These are comparable isolated local-harness observations, not hosted-production navigation results. PR #437 is a diagnostic instrumentation change; do not claim it itself establishes a production speed gain. Use the new hosted measurements to locate any remaining delay before choosing the next performance change.

### Post-merge Production checks
- Direct Production ref read after merge returned exactly `158984643ca9a4376388ec7929ae21b6a8aa6a80`.
- Post-merge AI Council CI [#51138141259](https://github.com/Mamoussa1966/free-chat-app/actions/runs/51138141259): PASS.
- HOTFIX164.15 [#51138141202](https://github.com/Mamoussa1966/free-chat-app/actions/runs/51138141202): PASS; publication-only step remained SKIPPED behind its explicit final-closure evidence gate (not a publication PASS).
- HOTFIX164.16 [#51138141208](https://github.com/Mamoussa1966/free-chat-app/actions/runs/51138141208): PASS.
- HOTFIX164.17 [#51138141334](https://github.com/Mamoussa1966/free-chat-app/actions/runs/51138141334): PASS.
- Post-merge mobile [#51138141178](https://github.com/Mamoussa1966/free-chat-app/actions/runs/51138141178): PASS.
- Post-merge voice [#51138141238](https://github.com/Mamoussa1966/free-chat-app/actions/runs/51138141238): PASS.
- Read-only production report [#51138399936](https://github.com/Mamoussa1966/free-chat-app/actions/runs/51138399936): workflow PASS, report status WARN. It records current commit CI PASS, 307 CI runs and 0 CI failures in the last 30 days, while broad workflow history had 77 failures among the capped 1,000-run sample; listed recent failures include superseded PR-head attempts and unrelated Dependabot branches. Treat the warning as historical workflow noise, not a failure of the accepted Production commit.
- Hosted Streamlit Runtime Identity run [#51138141335](https://github.com/Mamoussa1966/free-chat-app/actions/runs/51138141335): terminal FAILURE after 19 anonymous probe attempts across the 540-second deployment wait. Health endpoint returned HTTP 200/status=ok, but `?runtime_probe=1` never exposed the required `ai-council-public-runtime-identity/v1` schema; fixed failure code `RUNTIME_PROBE_SCHEMA_TIMEOUT`. Runtime SHA, commit source, UI revision and source-bundle hashes were all `NOT_PROVEN`; `production_head_before` was `158984643ca9a4376388ec7929ae21b6a8aa6a80`, while `production_head_after` remained `NOT_READ` because the probe never yielded a payload. Hosted runtime identity remains `NOT_VERIFIED`; this is not evidence of a mismatched runtime SHA.

### Cloudflare integration side effect and cost boundary
- The GitHub Cloudflare Workers and Pages app emitted a successful automatic check for `ai-council-cloudflare-canary` after the Production merge: Build ID `bc25d934-6241-423d-b1cc-d76b189c0fb4`; Version ID `1c00c0f5-21a5-44d2-b2be-8d062f894948`; check `Workers Builds` completed SUCCESS.
- This was an automatic repository integration side effect; no manual Cloudflare dashboard action, Worker source/config edit, secret/token/scope change, traffic allocation, billing or account setting change was performed. Activation/traffic weight of that version is `NOT_VERIFIED`; do not infer an account-level billing/Free entitlement or reopen G9.
- No provider API/inference calls were made. No paid API or paid service was invoked. Strict `$0` policy remains in force. G9 stays CLOSED with all previously recorded residuals unchanged.


### Final post-merge Runtime Identity failure — 2026-12-22
- Workflow [AI Council Live Runtime Identity Acceptance #51138141335](https://github.com/Mamoussa1966/free-chat-app/actions/runs/51138141335) reached terminal FAILURE at `2026-12-22T18:46:56Z`; exact Production commit under test: `158984643ca9a4376388ec7929ae21b6a8aa6a80`.
- Exact sanitized report emitted by `.github/scripts/verify_hosted_streamlit_runtime_sha.py`:
  - `app_health.http_status=200`, `app_health.status=ok`
  - `attempts=19`
  - `failure_type=RuntimeError`
  - `failure_code=RUNTIME_PROBE_SCHEMA_TIMEOUT`
  - `last_probe_failure_code=RUNTIME_PROBE_SCHEMA_TIMEOUT`
  - `runtime_commit=NOT_PROVEN`
  - `runtime_commit_source=NOT_PROVEN`
  - `main_room_ui_revision=NOT_PROVEN`
  - `source_bundle_complete=false`
  - `source_bundle_sha256=NOT_PROVEN`
  - `public_runtime_probe_module_sha256=NOT_PROVEN`
  - `production_head_before=158984643ca9a4376388ec7929ae21b6a8aa6a80`
  - `production_head_after=NOT_READ`
  - `result=FAIL`
- Interpretation: browser automation did not observe the public runtime identity schema within the deployment wait window. The job did not receive a runtime identity payload, so it cannot assert that the deployed commit mismatched GitHub. A healthy `/healthz` endpoint alone is insufficient proof that Streamlit has executed the app script and rendered the query-param probe.
- Code inspection at the exact Production SHA confirms `_render_public_runtime_identity_probe()` reads only `runtime_probe=1`, builds a public-safe source fingerprint, emits the v1 JSON in `st.code`, then stops before the normal Auth gate; ordinary routes still pass through normal Auth. The helper reads Git/source/module files only and does not access sessions, conversations, secrets or provider APIs. No Auth bypass/change is justified by this failure.
- This same anonymous hosting-access limitation is referenced in the existing workflow comment and prior continuity evidence. It remains an unresolved deployment-verification boundary, not permission to disable authentication or skip the identity check.
- The directly read Production ref still equals `158984643ca9a4376388ec7929ae21b6a8aa6a80`. PR #437 is merged; all other exact-head and post-merge CI/security/functional checks listed above remain PASS.
- No Streamlit reboot, app setting, hosting, secret, access control, Supabase/RLS, Cloudflare, Worker, traffic, billing or account configuration was changed. No provider calls; strict `$0` remains preserved.
- The Cloudflare GitHub integration's automatic successful build/version identifiers are recorded above; deployment activation/traffic remain `NOT_VERIFIED`, and G9 remains CLOSED.

### Immediate next action
- Investigate the anonymous runtime-probe visibility boundary with read-only source/workflow review only. `/healthz` returned 200, but the browser did not see the probe schema after 19 attempts; the application route is intentionally served before normal Auth and only exposes non-sensitive source identity. Do not weaken Auth, bypass recovery, read saved chats, add a probe exception, change Streamlit hosting settings, or manually reboot the app as a shortcut. The script's timeout code is `RUNTIME_PROBE_SCHEMA_TIMEOUT`, not an SHA mismatch.
- Obtain a fresh, owner-controlled runtime attestation for Production HEAD `158984643ca9a4376388ec7929ae21b6a8aa6a80` only through an already authorized safe read-only path; until then leave Runtime Identity `NOT_VERIFIED`. Do not treat the prior owner-supplied `da5b6...` attestation as proof for the new SHA.
- Only after hosted runtime evidence is independently matched should the diagnostics be used to choose the next narrow performance change. Do not revive PR #435 or bypass Auth/recovery readiness, RLS, encrypted-session restoration, or persistence gates.
