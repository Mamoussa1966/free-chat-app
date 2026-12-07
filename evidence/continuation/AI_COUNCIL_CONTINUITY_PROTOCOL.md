# AI Council — permanent continuity and anti-repeat protocol

**Status:** ACTIVE  
**Effective date:** 2026-12-07  
**Scope:** All future work in `Mamoussa1966/free-chat-app` and AI Council continuation conversations.  
**Budget and safety:** strict $0; read-only unless the owner authorizes an exact bounded mutation.

## 1. Durable memory architecture

Personal chat memory is not the project's source of truth. The repository is the durable memory.

Use these records in this order:
1. `docs/AI_COUNCIL_AUTHORITATIVE_ACCEPTANCE_BASELINE_2026-11-30.md` — governing acceptance history and latest superseding status.
2. The newest actual comment on Issue #79 — current owner/project continuation checkpoint.
3. `evidence/continuation/AI_COUNCIL_CURRENT_STATE.json` — compact operational cache containing the latest gate matrix, exact Production SHA, evidence bindings, user-action ledger, and anti-repeat rules.
4. Re-read Production branch `gitops-v0.4-final`, exact-HEAD checks/artifacts, and relevant PR/reviews. Live GitHub state wins over a stale cached SHA.

The JSON is a derived index, not a replacement for the Baseline or Issue #79. When sources conflict, preserve their history and determine which later, explicit, scope-matching addendum supersedes the old status.

## 2. Mandatory session-start transaction

Before recommending work, requesting any user action, or describing readiness:
- Fetch the latest Baseline from the evidence branch.
- Fetch all Issue #79 comments and identify the newest actual comment.
- Fetch this JSON state snapshot.
- Fetch the live Production branch ref and compare its SHA with the snapshot.
- Fetch existing workflow runs for that exact SHA and inspect their conclusions/artifacts.
- Inspect relevant open PRs, reviews and review threads only when connected to the requested task.
- Read the user-action ledger and the recent conversation to detect requests already made and tasks already completed.

Do not skip this preflight because a prior summary or personal memory appears complete.

## 3. State resolution rules

- The latest explicit superseding addendum wins over older historical snapshots within the same scope.
- A paragraph labelled historical, superseded, prior, or stale is not an active task.
- PASS/CLOSED stays closed unless a relevant source/configuration changed or new contradictory evidence proves regression.
- A new Production SHA does not reset every gate. Revalidate only evidence whose source files, runtime binding, or acceptance scope was affected.
- Keep these separate in every status report:
  - Owner's release decision.
  - Technical readiness/evidence by individual gate.
- Never turn owner-authorized `PUBLIC BETA — GO` into NO-GO without the owner's explicit revocation.
- An owner-attested observation remains owner-attested; never call it assistant-observed or independent instrumentation.
- Preserve `NOT_PROVEN` historical scope separately from selected target PASS evidence.

## 4. Anti-repeat gate — mandatory before asking the owner

For every proposed user action, create a stable key such as `runtime_sha_copy_button_<production_sha>`.

Check:
1. Is the same action already completed in conversation, Issue #79, an artifact, or the user-action ledger?
2. Is a report/artifact already present for the relevant SHA?
3. Has the exact-commit workflow already passed?
4. Has this detailed instruction already been sent and is it awaiting a response?

Then apply:
- Completed: do not ask again.
- Exact-HEAD run exists: inspect/reuse its evidence; do not ask the owner to rerun.
- Previously requested and awaiting response: do not send the same instructions again; at most ask for the result/status, and only when the owner resumes that task.
- Evidence tied to old SHA: explain exactly which fields became stale; request only the smallest new delta.
- No evidence or tool path exists: state the limitation and ask for one narrowly scoped action, not a full repeated workflow.

Never use a generic "send screenshots / rerun all tests / export the report again" instruction.

## 5. Evidence and test reuse

- Search existing GitHub Actions runs and artifacts before suggesting any dispatch, manual run or test.
- Do not rerun successful CI, RLS, Auth refresh, mobile, Voice or Bridge tests merely to obtain a newer timestamp.
- Do not ask for report (16) again; it is retained and its exact scope is documented.
- Do not repeat the two selected Bridge target proofs.
- Do not dispatch the shared Production Auth/PostgREST test that inserts and deletes a temporary row against a potentially data-bearing Production project.
- Do not create a Production canary for Persistence; the accepted existing-record cross-session criterion is already CLOSED/PASS.
- A CI run only proves the exact source/test scope it executed. Do not infer live Streamlit process activation or Cloudflare account billing from ordinary CI.

## 6. Current accepted state — quick index (superseding checkpoint 2026-12-06)

Re-read live GitHub refs and latest records before any action. The latest governing checkpoint is:

| Item | Current disposition |
|---|---|
| Owner release decision | PUBLIC BETA — GO |
| Production | Protected `gitops-v0.4-final` at `dec7320db7fb4422a5f7a98d74bc1a39fe510f26` |
| PR #174 | CLOSED / MERGED; Phase 2 squash merge at the exact current Production SHA |
| Main status UI | Full-width bordered frame restored; complete Arabic summary on two intentional normal-size lines |
| Operational evidence | In one collapsed Sidebar section; complete JSON in nested collapsed details |
| PR #173 exact-head checks | AI Council CI, mobile/Auth, Voice and isolated local RLS all SUCCESS |
| PR #173 Production merge checks | AI Council CI, Mobile, Voice, HOTFIX164.15/.16/.17, Supabase Preview and Workers Builds all SUCCESS |
| HOTFIX123 runtime identity | PASS, owner-attested on current Production SHA |
| Hosted Streamlit process | PASS_OWNER_ATTESTED_EXACT_PRODUCTION_SHA_MATCH on `dec7320db7fb4422a5f7a98d74bc1a39fe510f26`; process start 2026-12-07 09:23:57 UTC / 12:23:57 AST, PID 292, linux_procfs; source git_rev_parse_HEAD; Runtime Match=True |
| V26.3 / HOTFIX145 | Authoritative Conversation Persistence · Message→Request→Round Chain; Core Preserved |
| Production AI Council CI | PASS on current SHA; last-30-day AI Council CI 92 runs / 0 failures |
| Production Status Report | Workflow SUCCESS, report WARN due 88 historical failures in repository-wide 1,000-run last-30-day window; do not confuse this aggregate with current-SHA CI |
| Controlled Account / Cloudflare | PARTIAL_UNVERIFIED on current merge SHA; not proof of zero usage/cost or Free plan |
| Cloudflare Worker | Workers Builds check SUCCESS for existing source only; no Worker deployment or traffic/configuration change |
| G9 | CLOSED — PASS WITH RECORDED RESIDUALS; preserve the owner disposition |
| Production persistence | CLOSED_PASS in its already accepted owner-attested scope |
| Historical non-target Bridge Requests | Two separate NOT_PROVEN records; never fabricate or rerun |
| Strict cost / safety | $0 only; no unauthorized provider calls or production/account mutations |

The latest Streamlit observation is owner-supplied and reports SHA `dec7320db7fb4422a5f7a98d74bc1a39fe510f26`, process start 2026-12-07 12:23:57 AST / 09:23:57 UTC, PID 292, linux_procfs. The SHA matches the separately re-read GitHub Production branch exactly. The timestamp/PID are owner-attested procfs values; the assistant did not independently inspect the hosted process table. Treat this as point-in-time owner attestation at process start, not a promise of continuity after future restarts. Details: `evidence/continuation/20261207-pr174-live-runtime-owner-attestation.md`.

Historical account/report qualifications remain in their own recorded scope and do not change the owner-approved closure state. Do not volunteer, re-open, or reframe unrelated gates in routine updates; mention them only when the owner specifically asks about them or a new authoritative record explicitly changes their disposition.

## 7. Current user-action ledger — superseding checkpoint 2026-12-06

- `pr173_merge_and_postmerge_checks_1fdd527`: COMPLETED. PR #173 was owner-authorized, merged and verified against protected Production HEAD. Do not request another merge authorization or rerun successful tests absent relevant source/configuration change or concrete regression.
- `runtime_owner_attestation_1fdd527`: COMPLETED_OWNER_ATTESTED_EXACT_SHA_MATCH. Current runtime display reports SHA `1fdd527496cbe191a03c5078e17acfacd692de6d`, process start 22:33:45 AST / 19:33:45 UTC, PID 292, linux_procfs, HOTFIX123 PASS, frozen Provider V22.1..., Runtime Match=True, V26.3 persistence chain and HOTFIX145 Core Preserved. Do not ask again for this SHA/process metadata.
- `cloudflare_current_head_report_1fdd527`: WORKFLOW_SUCCESS_REPORT_PARTIAL_UNVERIFIED. Keep its read-only finding separate. No zero-cost claim, no Worker deployment, no billing or permission changes. No repeated account query just for a newer timestamp.
- The PR #174 Runtime identity delta is now COMPLETED_OWNER_ATTESTED_EXACT_SHA_MATCH on `dec7320...`. Do not request the same SHA, process start, PID or procfs fields again. Only a newer Production SHA, concrete Runtime regression, or explicit owner-directed task can justify a new narrow validation request.
- The enabled `AI Council Daily Progress` automation remains report-only and active on its existing daily Asia/Riyadh schedule. It must read the Baseline, newest Issue #79 comment, this protocol, Current State JSON, live Production ref, exact-SHA workflow/artifact evidence and relevant PR reviews in that order. Do not request data already supplied or repeat successful tests.

## 8. Strict safety and cost boundary

- $0 only. No paid API/provider, paid browser credit, provider inference or Workers AI inference.
- No secrets, API tokens, passwords, cookies, refresh tokens or service-role credentials in chat or reports.
- No Production DB/Auth/RLS/Cloudflare/Worker/billing/permission changes without exact explicit owner authorization.
- No merge, deployment, workflow dispatch/rerun or branch mutation without exact scope authorization.
- Empty data, HTTP 403/404, missing analytics rows and inaccessible dashboards are UNVERIFIED, not zero usage/cost.
- If the available tools cannot do a requested read, state the limitation. Never claim an action or check was performed when it was not.

## 9. Update transaction

When new evidence changes a status:
1. Update the JSON current-state file and its action ledger.
2. Add one concise superseding note to the authoritative Baseline.
3. Add one matching summary comment to Issue #79.
4. Update the daily automation prompt only if its operating instructions or current snapshot references need a change.
5. Verify each write by fetching the exact saved path/comment and rechecking Production HEAD is unchanged.

Do not log ordinary unchanged rechecks as new milestones. Do not create duplicate evidence notes. Historical records are preserved; the current-state index is kept compact and unambiguous.


## Superseding checkpoint — Phase 2 PR #174 merged (2026-12-07)

- Production `gitops-v0.4-final` HEAD: `dec7320db7fb4422a5f7a98d74bc1a39fe510f26`; PR #174 CLOSED / MERGED, tested head `ada04e0e9f7c528282cabea4ce8590bc402fe55`, squash merged 2026-12-06T20:36:59Z.
- Phase 2 is complete: read-only deduplicated request history, selected-request safe export, and exact-normalized-text cross-round comparison per provider/seat. Semantic agreement/stability/contradiction remain NOT_COMPUTED.
- Feature-head acceptance: CI 1,242 passed / 3 skipped; Mobile/Auth, Voice and isolated RLS PASS. Exact Production merge-SHA post-checks: AI Council CI, Mobile, Voice and HOTFIX164.15/.16/.17 all SUCCESS. Reuse these results; do not rerun absent a relevant source/configuration change or regression.
- No provider/API calls, network inference, billing probes, DB/Auth/RLS writes, Worker deployment, secret/permission/billing mutation or paid operation occurred. Strict $0 preserved.
- Current Production SHA is ahead of the last owner-attested Runtime SHA `1fdd527...`. Runtime identity on `dec7320...` is NOT YET OWNER-ATTESTED. The prior PID/start metadata must not be reused as proof for the new SHA.
- Controlled Account read-only workflow #47698743978 is execution SUCCESS, not automatic evidence PASS; preserve its internal classification after inspection. Publish-after-final-closure was skipped. No Worker deployment is claimed.
- PUBLIC BETA — GO and G9 CLOSED — PASS WITH RECORDED RESIDUALS remain unchanged.

Anti-repeat ledger: `phase2_pr174_merge_dec7320` = COMPLETED; `phase2_exact_head_checks_ada04e0` = COMPLETED; `phase2_postmerge_checks_dec7320` = COMPLETED. Do not create a duplicate PR or repeat these checks. Only a new concrete defect, source change, or current-SHA runtime attestation justifies follow-up.


## Superseding checkpoint — PR #174 live Runtime attestation (2026-12-07)

- Current Production: `gitops-v0.4-final` at `dec7320db7fb4422a5f7a98d74bc1a39fe510f26`; PR #174 CLOSED / MERGED.
- Owner-supplied live Runtime diagnostic reports the exact same SHA from `git_rev_parse_HEAD` on `gitops-v0.4-final`; process start 2026-12-07 12:23:57 AST / 09:23:57 UTC; PID 292; metadata source `linux_procfs`.
- HOTFIX123 Release Identity Gate PASS; frozen Provider `V22.1-HOTFIX123.2-SINGLE-REQUEST-DETERMINISM-LIVE-CASCADE`; Runtime Match=True; V26.3 Authoritative Conversation Persistence · Message→Request→Round Chain; HOTFIX145 Core Preserved.
- GitHub Production branch ref was independently re-read and matches the owner-displayed Runtime SHA exactly.
- Classification: `PASS_OWNER_ATTESTED_EXACT_PRODUCTION_SHA_MATCH`. Process metadata remains owner-attested; assistant did not directly inspect hosted `/proc`. This is point-in-time evidence.
- Evidence note: `evidence/continuation/20261207-pr174-live-runtime-owner-attestation.md`. Baseline addendum commit `a9f2e23e7c17d77dfe383ed031abeec06ba5f3ca`; Issue #79 comment `7477835264`.
- User-action ledger: `runtime_owner_attestation_dec7320` = COMPLETED_OWNER_ATTESTED_EXACT_SHA_MATCH. Do not request or repeat the same fields for this SHA.
- No Production mutation, deployment, provider/API call, database/Auth/RLS write, secret/permission/billing change, paid operation or test rerun was performed for this record.
- Reporting discipline: do not surface unrelated historical or already-closed subjects as open actions. Do not repeat or reopen any completed gate unless the owner requests its review or new authoritative evidence changes its status.
