# AI Council — permanent continuity and anti-repeat protocol

**Status:** ACTIVE  
**Effective date:** 2026-12-06  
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

## 6. Current accepted state — quick index

This section is a quick index only; fetch the JSON and current GitHub refs before acting.

| Item | Current disposition |
|---|---|
| Owner release decision | PUBLIC BETA — GO |
| Production | `gitops-v0.4-final` at `2784666b540ba8c929cc63a640602e52e54fbbca` |
| PR #163 | CLOSED / MERGED |
| Six exact-HEAD post-merge workflows | SUCCESS |
| Production Persistence (existing records) | CLOSED / PASS; owner-attested cross-session readback |
| G9 | CLOSED / PASS with exact recorded Cloudflare residual caveats |
| Auth Refresh | PASS |
| HOTFIX164.30 independent closure | PASS at `698d911...` run `47634360927`; not yet rebound to post-PR163 SHA |
| Two selected strict-live Bridge requests | PASS at report (16) SHA `698d911...` |
| Two separate historical non-target Requests | NOT_PROVEN; do not backfill or rerun |
| Hosted Streamlit runtime and copy-button on `2784666...` | UNVERIFIED |
| Current-HEAD Cloudflare account/billable usage/Workers AI details | UNVERIFIED; old snapshot is not current-HEAD proof |

## 7. Current user-action ledger

As of this snapshot, the detailed instructions for the post-PR163 runtime/copy-button observation and the current-HEAD read-only Cloudflare account run were already sent once in the immediately preceding conversation turn. They are awaiting the owner's result. **Do not repeat the instructions.** If the owner returns to the closure task, ask only whether each previously requested action was completed and process the result.

Production Persistence is already owner-attested CLOSED/PASS; never request that test again.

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
