# AI Council — Chairman Progressive Failure Investigation (2027-01-01)

## Authority and production snapshot

- Immutable Acceptance Baseline: `0d636f59ba8a79bbe011a4d68d4ba733fda3c646` (blob `0c2958a4c6886a5a169c68c131cd087067b50284`); unchanged.
- Investigated production branch: `gitops-v0.4-final`.
- Production HEAD at investigation: `aa2bc4374083b704678b734871afe2aed2daddf6`.
- Owner Runtime Identity for process PID 247: HOTFIX123 PASS; Runtime Match=True; V26.3 Message→Request→Round chain active.
- Incident Request: `a6ea80e5319c4e83a9a91fdd2ea3c996`, Round 1.
- Participants: DeepSeek 3.167s SUCCESS/HTTP 200/STOP; Groq 1.475s SUCCESS/HTTP 200/STOP; Cloudflare 8.574s SUCCESS/HTTP 200/STOP.
- Gemini Chairman final synthesis: `FAILED / PROGRESSIVE_CHAIRMAN_WORKER_EXCEPTION`.
- All three participant calculations returned C) 16% correctly. This was not an end-to-end Council PASS.

## PR-history review

GitHub title search returned 70 PRs with `chairman` in the title from initial creation through PR #572. Their changed-file inventories were reviewed, with direct execution-path changes examined in source.

Milestones:
- #327 introduced optional source-grounded Chairman synthesis.
- #329 introduced strict structured output; #330 bounded execution.
- #334 decoupled the synthesis engine from participant seats.
- #336–#370 iteratively tightened source grounding, parsing, multilingual handling, evidence coverage, and safe partial output.
- #371/#379 moved Chairman to the Free Gemini structured-synthesis path and verified Free cascade; #381/#382 expanded reasoning/output/time budgets.
- #390, #393, #396–#402 refined directive isolation, source selection, Request/Round persistence, shared-results flow, and exact source quotes.
- #441–#456 revised opt-in/selection, Gemini exclusivity, bounded model attempts, and per-attempt timeout diagnostics.
- #462 made participant answers durably visible before Chairman.
- #527 removed Streamlit rendering from Chairman's execution path.
- #548 restored Chairman response projection in the conversation timeline.
- #551 made participant selection and Chairman opt-in explicit.
- #556 first introduced parallel participant execution with progressive Chairman supervision; that implementation was reverted in #558.
- #571 restored parallel participants and reintroduced progressive Chairman through new `progressive_chairman.py` and `chairman_interactions.py` modules plus queue/checkpoint orchestration in `main.py`.
- #572 added the final decision evidence ledger and removed the Auditor sidecar from `main.py`; it did not change `progressive_chairman.py` or `chairman_interactions.py`.
- #587 changed only the DeepSeek provider adapter/evidence and its tests. It did not change Chairman scheduling, prompts, selected model, or budgets.

Closed, non-merged items in the title result were not treated as Production changes (#361 and #451).

## Findings

### Confirmed implementation defect: provisional-output validation can abort the entire progressive session

In `progressive_chairman.py`, nested `dispatch_turn()` correctly verifies the completed Gemini interaction, model identity, and stored interaction ID, then calls `_progress_result()` for a non-final/provisional turn. `_progress_result()` raises `ValueError("PROGRESSIVE_CHAIRMAN_JSON_INVALID")` when the completed output lacks a non-empty `supervisor_update` or is invalid JSON.

Before this repair, that validation exception was not handled locally. It escaped the turn dispatcher and reached the broad outer worker handler, which converted unrelated failures to `PROGRESSIVE_CHAIRMAN_WORKER_EXCEPTION`. The session then returned FAILED before processing remaining participant events and final synthesis.

This is a real unhandled failure path in the production source. It is a plausible explanation for the owner's incident, but the incident UI did not expose the exact Python exception or failure phase; therefore the exact historical cause remains unconfirmed.

### Confirmed observability gap

The outer handler reported only the generic worker classification and exception type. It did not retain a safe phase identifier, and successful Interactions responses did not retain the HTTP status code. That made it difficult to distinguish provider transport, output validation, final payload construction, and result parsing failures.

### Confirmed cleanup-isolation risk

The session's `finally` block called `delete_gemini_interactions()` without a local guard. A cleanup exception could therefore escape after a valid final result had been computed and mask that result when the Future was collected.

## Repair on isolated branch

Branch: `fix/chairman-progressive-recovery-20270101`, created from exact Production HEAD `aa2bc4374083b704678b734871afe2aed2daddf6`.

Changed files:
- `progressive_chairman.py`
- `chairman_interactions.py`
- `tests/test_progressive_chairman.py`

Changes:
1. A malformed completed provisional update is now recorded as a bounded validation failure and shown as `PROVISIONAL_UNAVAILABLE`; the same stateful Gemini interaction continues using its already returned `previous_interaction_id`. No replay, retry, extra provider call, model switch, cascade expansion, or paid fallback is introduced.
2. The final structured synthesis still runs once after the participant results are received, subject to the existing minimum distinct-source and Request lifecycle conditions.
3. Final prompt/schema construction, final payload assembly, and final output validation have explicit failure-phase reporting.
4. Unexpected worker exceptions now retain a bounded `failure_phase` and `exception_class`, without storing raw exception bodies, prompt text, credentials, or interaction IDs.
5. Safe per-attempt diagnostics retain the model, completion outcome, numeric HTTP status, interaction-ID-observed boolean, and (for known transport errors) error class/status/request-may-have-run state.
6. Gemini successful Interactions responses now retain the numeric HTTP status.
7. Interaction cleanup is best-effort; a cleanup failure is separately recorded and cannot erase a completed Chairman result.

Regression test added:
- A completed first provisional interaction returns structurally invalid JSON (missing `supervisor_update`).
- The second participant still flows through the same interaction chain.
- Final synthesis is invoked exactly once and returns READY.
- A simulated cleanup exception does not change the READY outcome.
- The test checks exactly three model invocations (two progressive turns plus one final turn), the same model pin, and the expected previous-interaction chain.

The existing final synthesis validator remains strict. Invalid final structured output is not promoted to READY and no final validation gate was relaxed.

## Invariants intentionally unchanged

- $0 policy for this repair: no paid provider calls or fallbacks; no DeepSeek call.
- Gemini remains the configured Chairman engine.
- Existing approved Free model candidates, identity checks, cascade eligibility, timeout budget, turn ceiling, and single final synthesis remain unchanged.
- One Request / one Round / canonical Message→Request→Round persistence remains unchanged.
- Participant prompts, participant dispatch/results/bytes, and selected participants are not modified by this repair.
- No Secrets, billing, Auth/RLS, permissions, Cloudflare configuration, database records, or production branch were changed.

## Verification status

The branch contains source and regression-test changes. CI and exact-head automated release/runtime checks must pass before merge. No live Gemini/provider call was used for development verification. A Production merge/deploy and owner in-app Runtime Identity PASS have not yet been claimed by this document.
