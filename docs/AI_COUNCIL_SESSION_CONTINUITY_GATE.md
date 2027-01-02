## Active conversation selection persistence — continuity checkpoint — 2026-12-28

- Immutable Acceptance Baseline: commit `0d636f59ba8a79bbe011a4d68d4ba733fda3c646`, blob `0c2958a4c6886a5a169c68c131cd087067b50284`; immutable.
- Exact Production base: `d811be3bc795acb47b29f8af1ef7fe5eb9419faa`, branch `gitops-v0.4-final`.
- Latest Issue #79 comment: `8140730435` (2026-12-28 05:50:34 UTC).
- Owner-supplied Runtime Identity report: PID 248; checkout SHA equals the Production base; HOTFIX123 PASS; Runtime Match=True; public probe PASS; V26.3 and Message→Request→Round preserved. Startup telemetry confirms bounded latest-conversation restore COMPLETED in 1.9413 seconds.
- Incident: PR #537's New Chat action changed only the current Streamlit `session_state`. A new Streamlit connection discarded the active selection and triggered latest-saved-conversation recovery.
- Candidate branch: `fix/persist-new-chat-selection-20261228`; exact source head immediately before this continuity-document refresh: `250307d8f8e376fb5eeeb03375a5d8fade4b56e9`. Final test head must match the mandatory PR preflight field.
- Candidate change: retain only the active `conversation_id` + `session_id` + authenticated `user_id` inside the existing Fernet-encrypted browser Auth envelope. Restore after Supabase same-owner session revalidation; exact owner-scoped snapshot load if saved; reconstruct same empty IDs without latest fallback if not yet saved. Legacy envelopes without a pointer retain the existing bounded latest-only fallback.
- UI: composer action label exactly `محادثة جديدة`, inside one rounded sparkle capsule with orange/pink/purple gradient. Sidebar New Chat action is preserved.
- Regression tests cover encrypted envelope ownership and roundtrip, account switch clearing, exact empty-draft continuity, exact selected conversation loading, and the mobile composer control.
- NOT MERGED / NOT DEPLOYED at this checkpoint. Exact-head CI and Auth/RLS/mobile/voice checks, applicable reviews, and explicit merge authorization remain required. Post-merge runtime identity is a separate gate.
- Strict $0; Free-only; no Paid fallback; no Local Engine. No providers/API dispatch, secrets, billing, Cloudflare configuration, Supabase schema/data, RLS/Auth policy, hosting permissions, or Request/Message/Round semantics changed.

---
## Owner-confirmed mobile background/resume acceptance — PASS; Phase 2 becomes next active work — 2026-12-28

### Mobile session restoration closure
- Owner explicitly confirmed in Issue #79 comment #8137344570 that, after returning to AI Council from Android background, the same conversation and its model answers remained visible in the active room.
- No Saved History navigation was needed; no new Council prompt, Request, provider call, replay or resend was used for this acceptance.
- PR #532 mobile session-loss restoration is ACCEPTED/CLOSED. Its application-source merge SHA is `a9260ae68f5d30dda69a75c44ca983e32c2cef74`; owner-generated PID 247 Runtime Identity and completed one-time latest-conversation recovery evidence remain recorded in comment #8136950345.
- Current protected repository Production HEAD after documentation-only PR #534 is `e34ed9b6babb3c3826d882511437a440cf536d50`. PR #534 changed only `docs/AI_COUNCIL_CURRENT_STATE.md` and `docs/AI_COUNCIL_SESSION_CONTINUITY_GATE.md`. The owner-generated Runtime Identity still proves the application-source SHA `a9260ae68f5d30dda69a75c44ca983e32c2cef74`; do not conflate the docs-only HEAD with the running app source.
- Anonymous runtime workflow #52208300604 remains its original `RUNTIME_PROBE_CODE_BLOCK_TIMEOUT` failure; owner physical acceptance does not rewrite that separate CI result.

### Next active engineering work — Phase 2 evidence-grounded accuracy
- Mobile resume acceptance is closed. The next active work is to extend the existing post-generation Independent Auditor / safe source-verification path into a typed material-claim and evidence ledger, with contextual source-support/conflict assessment, nickel/electroplating-specific checks and evidence-aware advisory context for the existing single Chairman invocation.
- The owner-provided prior Request output is review material; do not replay it or issue a duplicate provider call. Investigate suspicious exact formulas, numeric thresholds, species/units/basis and source claims as claims to verify, not as already-proven errors.
- Phase 2 implementation is now in isolated branch `feat/phase2-material-claim-ledger-20261228`, based on the exact Production HEAD above. The first slice extends the existing post-generation Auditor with a bounded offline typed claim ledger, dedicated saved-room display, and compact advisory metadata for the existing single Chairman invocation. It is not merged or deployed until exact-head CI/review gates pass.
- Preserve unrestricted participant generation and all original answers. Auditor findings are additive and advisory; no rewriting, suppression, pre-answer filtering, extra model call or review round.
- Preserve one Request / one Round / one call per participant / one Chairman invocation; strict $0 / Free-only / no Paid fallback / no Local Engine; existing SSRF, DNS/IP pinning, TLS, redirect, timeout and size limits; encrypted Auth/session, RLS, backups, persistence and Message→Request→Round invariants.
- Do not merge PR #530's Streamlit dependency change as a byproduct. It remains separate and requires an explicit compatibility review and passing exact-head checks.

---

## Production checkpoint — PR #532 merged; live runtime identity and startup recovery proven — 2026-12-28

### Production identity and immutable governance
- Protected Production branch `gitops-v0.4-final` was directly read after merge and points to `a9260ae68f5d30dda69a75c44ca983e32c2cef74`; PR #532 is CLOSED/MERGED at this exact squash commit.
- Immutable Acceptance Baseline remains pinned to commit `0d636f59ba8a79bbe011a4d68d4ba733fda3c646`, blob `0c2958a4c6886a5a169c68c131cd087067b50284`. Do not modify or re-anchor it.
- PR #532 candidate `a3f594fb33f62a5514a18da2a1c41fc25d35e35f` passed exact-head AI Council CI #52207776257: 1,763 passed / 3 skipped; HOTFIX164.30 release identity and release ZIP/SHA round-trip PASS. PR-head RLS/two-account isolation #52207776339, mobile UI/Auth encrypted restore/account switching #52207776287, voice #52207776292 and public app shell #52207776288 all passed. No PR reviews or inline threads were recorded.
- Post-merge gates bound to exact Production SHA `a9260ae68f5d30dda69a75c44ca983e32c2cef74`: AI Council CI #52208300614, mobile UI #52208300790, voice #52208300607, HOTFIX164.15 #52208300691, HOTFIX164.16 #52208300615 and HOTFIX164.17 #52208300558 all SUCCESS.

### Live Runtime Identity and automatic conversation recovery
- Owner-generated in-app Runtime Identity report (2026-12-28 05:37:07 AST / 02:37:07 UTC, PID 247), recorded in Issue #79 comment #8136950345, confirms runtime checkout and `git rev-parse HEAD` exactly equal `a9260ae68f5d30dda69a75c44ca983e32c2cef74`; HOTFIX123 Release Identity PASS; Runtime Match=True; frozen Provider remains `V22.1-HOTFIX123.2-SINGLE-REQUEST-DETERMINISM-LIVE-CASCADE`.
- V26.3 Authoritative Conversation Persistence, Message→Request→Round chain and HOTFIX145 remain preserved. Runtime module SHA-256: `a990f2af935c31556598c39d0838def90b4bbdd43e918ddf392bf6e54baf8e29`. Complete source bundle SHA-256: `0a8333599984997b56b0c1fdfb3f056c29ff37a638b9b37c4f62782dc72d4a29`. Public runtime probe PASS; probe bundle SHA-256: `5b48603cef14867678bdc091b73e45d64648a070730a4c42362fbbc019fac77c`.
- Saved browser session revalidation: SESSION_VALID; Supabase Auth gate ALLOWED. On the new Streamlit session, latest owner-saved conversation recovery completed in 1.9554 seconds; active conversation hydration, timeline, participant controls and composer rendered; room completed normally in 3.627 seconds. A later one-time recovery SKIPPED event was expected after the pending marker was consumed and is not a failure.
- Anonymous hosted-runtime workflow #52208300604 remains FAILURE `RUNTIME_PROBE_CODE_BLOCK_TIMEOUT` after 15 attempts despite HTTP 200 app health. Preserve that failure; it is an anonymous code-block extraction timeout, not evidence of SHA mismatch. The owner-generated in-app identity above independently proves the exact live checkout and complete bundle. Do not rerun solely to erase the failure.
- The only remaining acceptance item is owner confirmation of the physical Android background/resume UX. No Council Request, provider call, replay or resend is needed for that visual check.

### PR disposition and cost boundary
- PR #500 mobile logo-gap change was closed as SUPERSEDED, not merged: Production already contains the mobile `.st-key-council-room-intro` override `margin: 0 0 0.35rem`, and `tests/test_council_mobile_ux.py` asserts it.
- PR #530 Streamlit 1.66.1→1.69.0 remains OPEN/UNMERGED and separate. Its exact-head AI Council CI #52196511546 and Dependabot Python Compatibility #52196511577 failed; mobile and voice workflows passed. Do not merge without a new exact-head review and complete passing gates.
- Other legacy open PRs remain separate; do not mass-merge or replay stale experiments.
- Strict $0 / Free-only / no Paid fallback / no Local Engine. Cloudflare evidence remains the 2026-12-06 read-only snapshot; G9 remains CLOSED — PASS WITH RECORDED RESIDUALS, with no fresh account-wide zero-billing/usage assertion.
- No provider allowlist, secret, billing, Cloudflare, hosting permission, Supabase schema/data, Auth/session encryption/account switching, RLS or Message→Request→Round behavior was changed by PR #532.

---

## Production checkpoint — PR #531 completion and mobile active-conversation restoration — 2026-12-28

### Production and immutable governance
- Protected Production `gitops-v0.4-final` remains at merge commit `ac3836c560e6b7e918f67043877270a1bc127eb0` from PR #531.
- Immutable Acceptance Baseline remains pinned to commit `0d636f59ba8a79bbe011a4d68d4ba733fda3c646`, blob `0c2958a4c6886a5a169c68c131cd087067b50284`. Do not modify or re-anchor it.
- PR #531 is CLOSED/MERGED. Exact-head AI Council CI passed 1,757 tests / 3 skipped; post-merge AI Council CI, mobile UI, voice, HOTFIX164.15, HOTFIX164.16 and HOTFIX164.17 gates passed.
- Owner-generated Runtime Identity comment #8135844097 binds the live Streamlit checkout exactly to Production `ac3836c...`: HOTFIX123 PASS, Runtime Match=True, public probe PASS, complete source bundle, Supabase Auth ALLOWED and saved session SESSION_VALID.
- Latest post-PR #531 live functional Request #8136014538 is canonical PASS: Request `9f493c08787c498b8bec7016812c7e41` COMPLETED, Round 1 COMPLETED, Groq and Cloudflare SUCCESS, Gemini Chairman READY with exactly one logical invocation, 5,723-character draft, two-source manifest, and intact Message→Request→Round identity chain. No replay or resend occurred.
- Anonymous runtime workflow #52203784005 remains recorded as FAILURE `RUNTIME_PROBE_CODE_BLOCK_TIMEOUT` after 15 anonymous browser attempts despite app health HTTP 200. It did not prove a SHA mismatch; do not relabel or rerun solely to clear this status.
- Cloudflare evidence remains the 2026-12-06 read-only snapshot; G9 remains CLOSED — PASS WITH RECORDED RESIDUALS. No fresh account-wide zero-billing/usage assertion is made.

### Newly reported issue — active room lost after mobile background/resume
- Owner's version 1.0.42 capture shows that after returning from the mobile background, the current room appeared empty, but opening Saved Conversation History and selecting the latest conversation displayed the full Groq, Cloudflare and Gemini Chairman results.
- The same Request was already read-only confirmed in Supabase as COMPLETED with Round 1 COMPLETED and a confirmed REQUEST_COMPLETED checkpoint. This is a session/workspace restoration problem, not loss of canonical conversation data or provider generation.
- Source-proven path: a genuinely new Streamlit session makes `_init_state()` create a blank local chat; `run_app()` deliberately defers full History hydration until the operator requests it; before this change there was no bounded step to reactivate the latest saved conversation as the active room after session loss.
- PR #532, `fix/mobile-resume-active-conversation-20261228`, implements one-time recovery only for a newly initialized session. After the room heading is rendered and the verified Auth owner is available, it requests only `repository.list_ids(owner, limit=1)` and loads that one owner-scoped, checksum-validated canonical snapshot. The saved conversation becomes active while the new empty draft remains preserved in the local chat list.
- Explicit “محادثة جديدة مستقلة” cancels pending startup recovery. The full saved-history loader remains deferred; no full-history scan is added to the startup critical path.
- Recovery failure is handled safely: the room remains usable and points the owner to the existing History loader; raw Auth/database/transport details are not exposed.
- No provider inference, Request replay, provider retry, Supabase migration/schema/data write, Auth/session encryption/recovery/account switching, RLS, provider allowlist, secret, billing, Cloudflare, hosting or permission change is part of PR #532.

### PR #532 acceptance status
- Branch: `fix/mobile-resume-active-conversation-20261228`.
- Application implementation and focused tests are in the PR. The first exact-head CI attempt on candidate `6baed5bdd616eb402006b87556ff58e22d3d772e` ran 1,763 tests: 1,762 passed and 1 failed / 3 skipped. The single failure was a test-fixture mismatch: an ordinary Python dict did not model Streamlit SessionState attribute access. The fixture was corrected with a small dict-compatible attribute-access test double on candidate `8f82274474f923f915d991c4fdec10e922933d85`.
- The first PR workflow on corrected candidate `8f822...` stopped at continuity preflight because the PR body still recorded the preceding SHA; it did not run the regression suite on that corrected candidate. The PR body has now been synchronized to the exact corrected SHA. Final documentation-synchronized head still requires a fresh exact-head CI and all applicable gates before merge.
- PR #530 (Streamlit dependency 1.66.1→1.69.0) remains open/unmerged and separate. Do not merge it as a byproduct.
- Do not claim the mobile resume issue fixed in Production until PR #532 is reviewed, exact-head gates pass, it is merged with a SHA guard, Production/runtime identity match the merge SHA, and a real mobile background/resume acceptance validates that the latest saved conversation reappears as the active room.

### Cost and safety
- Strict $0 / Free-only / no Paid fallback / no Local Engine.
- Preserve HOTFIX123 frozen provider identity, V26.3 authoritative persistence, HOTFIX145, encrypted Auth session restoration/account switching/RLS and immutable Message→Request→Round bindings.
- No secrets, provider/model allowlists, billing, Cloudflare configuration/traffic, hosting permissions, Supabase schema or production conversation data were changed.
- Full-history load remains user-requested; startup recovery reads at most one latest owner-owned conversation.

---

## PR #531 — durable checkpoint and canonical SessionState transport — 2026-12-28

- Candidate fix addresses a source-proven checkpoint ordering and Streamlit transport synchronization defect. The captured canonical transport root is taken before provider execution; checkpoint markers and terminal confirmation are persisted in the owner-scoped canonical snapshot; the captured plain-dictionary transport is refreshed only after Supabase confirms that save. Failed saves roll markers back. No Streamlit SessionState proxy access occurs inside provider/Chairman execution.
- UI state is now truthful for an intermediate Request: a selected participant without an output in RUNNING/STARTED/IN_PROGRESS is labelled pending, with an instruction not to resend; a final FAILED/COMPLETED Request with no output retains the terminal no-result message.
- Candidate `776616e459311ba2fb4339ffdc3c7e6c1dd75d9b` passed RLS, mobile UI/Auth, voice and public shell gates. Its full AI Council CI had 1,756 passed / 1 failed / 3 skipped because one existing UI regression test still expected the old RUNNING-state missing-result text.
- Follow-up test commit `c67e22f9c124f8143391edae8834cba5a5da753e` corrects only that test expectation and adds a FAILED request fixture to preserve coverage of terminal no-result wording. The final documentation-synchronized candidate requires a fresh exact-head CI pass before merge.
- Production at this checkpoint: `47c58001e3998d4b9cd91b7ae1c97fd82ee218fa`. PR #531 is not merged. Keep PR #530 (Streamlit dependency update) separate and unmerged.
- Cost and safety: strict $0 / Free-only / no Paid fallback / no Local Engine. No provider calls, retries, Request replay, production data mutation, secrets/configuration/billing/Cloudflare/hosting permissions, or Auth/RLS/schema changes.

---

## Production Request acceptance and checkpoint/session synchronization — 2026-12-28

### Immutable governance and live runtime
- Immutable Acceptance Baseline remains commit 0d636f59ba8a79bbe011a4d68d4ba733fda3c646, blob 0c2958a4c6886a5a169c68c131cd087067b50284. Do not modify or re-anchor it.
- Protected Production gitops-v0.4-final remains 47c58001e3998d4b9cd91b7ae1c97fd82ee218fa (PR #529 merge).
- Owner-provided PID 248 Runtime Identity supplied in the 2026-12-28 session is bound to the same exact Production SHA: HOTFIX123 Release Identity PASS, Runtime Match=True, public Runtime Probe PASS and matching attestation, complete source bundle, Supabase Auth ALLOWED, saved session SESSION_VALID. Source bundle SHA-256 46ddcd61a17d75e037a37524b78211cbaa3e0ffa04fcffb84c6cee69496a1322; public-probe bundle SHA-256 1cbb7320b7fd40ef298227a164da38e45a989b953f5136015aa091b26d5fa99f. The anonymous CI browser extraction failure remains RUNTIME_PROBE_CODE_BLOCK_TIMEOUT, not a SHA mismatch; do not repeat solely to obtain another PASS.
- Latest Issue #79 evidence/reconciliation comment: https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-8135314282.

### Request 8e3a5c4c4d45442dbea86f578a434b17 — canonical functional PASS
- The owner screenshot showed an intermediate state at the participant-saved / Chairman-dispatch stage. A read-only Supabase query first confirmed the two successful participant results while the Request was still RUNNING and Chairman was DISPATCH_CLAIMED.
- Later read-only canonical verification confirmed Request COMPLETED and Round 1 COMPLETED. Conversation: 60e0a8b235fc4761b4edd98dd4d6dd7d. Message: 662b6eab34744e6d92461abd8375743e. Exactly one canonical user Message, one matching Request and one matching Round exist; all Message→Request→Round identity fields cross-bind, and the Round ID is conversation_id:request_id:r1.
- Groq Cloud openai/gpt-oss-120b: SUCCESS, execution ID 1db0ef0729d183426470952d, 9.166 seconds, 11,263 response characters saved.
- Cloudflare Workers AI @cf/zai-org/glm-4.7-flash: SUCCESS, execution ID 7195ee7e9f52adf974bf6ff9, 22.849 seconds, 5,008 response characters saved.
- Gemini Chairman: READY, model gemini-3.5-flash-lite, invocation_count=1, source_count=2 / manifest_count=2, generation_termination_status=COMPLETED. Structured Chairman draft length 4,803 characters, executive summary 583 characters, and non-empty output SHA-256 df655e0d7e2b152a9ad0d5da2669bdc643b2df6c4a46021ce240af02b7c8a8f4.
- No provider retry, Request replay, historical-request mutation, or diagnostic provider call occurred.

### Source-proven checkpoint defect — candidate remediation
- At Production 47c58001..., _durable_round_checkpoint() previously assigned durable_checkpoint_last and request_finalization_checkpoint_confirmed only after the captured Supabase repository save. Therefore those fields were absent or stale in the exact snapshot saved for that checkpoint, even though the Request terminal state and result rows could be saved.
- The same function persisted to Supabase but did not synchronize the already-captured v26_3_canonical_conversation_store SessionState transport. A later Streamlit rerun could therefore hydrate an older transport snapshot and conceal participant results already confirmed in Supabase.
- Candidate branch fix/durable-checkpoint-session-sync-20261228 moves the checkpoint marker and terminal confirmation into the candidate snapshot before repository.save, rolls back unconfirmed markers if saving fails, and refreshes the captured plain-dictionary SessionState transport only after the owner-scoped save succeeds. It does not read/write the Streamlit SessionState proxy from synchronous participant/Chairman execution.
- Focused regression coverage verifies that the Supabase save contains the exact checkpoint phase, confirmed results survive a subsequent canonical hydration, REQUEST_COMPLETED carries its confirmation flag in the same snapshot, and a rerun-sensitive SessionState proxy is not re-entered.
- Exact-final-head AI Council CI and relevant gates, review, post-merge Production HEAD and owner-generated Runtime Identity are still required before merge/deploy. The branch is not Production and the patch is not yet accepted.

### Safety
- Strict $0 / Free-only / no Paid fallback / no Local Engine. No new provider inference, provider/model allowlist change, secret/configuration, billing, Cloudflare, hosting permission, Supabase Auth/RLS/schema or production conversation data change.
- PR #530 (Streamlit 1.66.1→1.69.0) remains open/unmerged and outside this incident fix. Do not merge it as a side effect.
- Do not replay or modify failed historical Requests. Do not repeat successful live tests without a relevant source/configuration change or regression.

---

## PR #529 continuity-preflight correction — 2026-12-27

- First PR-triggered AI Council CI run `#52164399684` on exact code head `b24e53e536faf47b8587fa27da9a35f6c608ebc2` failed at the mandatory continuity preflight only. The validator required three exact field labels (open PR/review/CI inventory, latest Runtime Identity/Cloudflare evidence, and post-merge production/runtime verification). It stopped before installing project dependencies, validating release identity or running any tests.
- The PR body was corrected to include the exact required field names and values; the original run is retained as a preflight failure, not misclassified as a source/test regression.
- A documentation-only synchronization commit will trigger a fresh pull_request run whose event head is paired with the corrected exact SHA in the PR body before the branch ref moves. Runtime source/tests are unchanged by this synchronization note.
- No production branch, production conversation, provider inference/configuration, secret, billing, Cloudflare, hosting permission, Supabase Auth/RLS/schema, or user data was changed.

---

## Current forensic checkpoint — 2026-12-27 (PR #529 guards terminal Request finalization)

### Production and runtime identity
- Immutable acceptance baseline remains commit `0d636f59ba8a79bbe011a4d68d4ba733fda3c646`, blob `0c2958a4c6886a5a169c68c131cd087067b50284`. Do not modify or re-anchor it.
- Production `gitops-v0.4-final` is `bf4792062b7a146e9a7bbfef3ae79c55f7d2d881`, PR #528 merge. It was directly confirmed after merge.
- Owner-provided live Runtime Identity matches that exact SHA: HOTFIX123 Release Identity PASS, Runtime Match=True, public runtime probe PASS, source bundle complete, Auth ALLOWED, saved session SESSION_VALID. Module SHA-256 `a990f2af935c31556598c39d0838def90b4bbdd43e918ddf392bf6e54baf8e29`; source bundle SHA-256 `88359337f1b3f60ec5901c276671c0761821738aad4b9ce8d8d4d35913f90fa1`; public probe bundle SHA-256 `e5ecb86d2cdf26a075c82cd7fb64de01ebaf50b4c21368769a459ebc54f450a9`.
- Post-merge gates on PR #528 Production SHA: AI Council CI 1,754 passed / 3 skipped; HOTFIX164.15/.16/.17 PASS; mobile phone viewport/Auth restore and voice PASS.

### New production Request — read-only evidence
- Request `decc27b464ad45a0a96d08185c6c410e`; Message `ee7396e4dfbd4f83830cc225f3421ba8`; conversation `49ee2e1afa3e42ea9fecad93f072ab43`.
- Canonical Supabase state observed: Request `RUNNING`, Round 1 `COMPLETED`, `result_count=8`; last durable checkpoint marker `CHAIRMAN_RESULT_SAVED`. The canonical Request and its `_streamlit_state.request_records` projection contain no Chairman synthesis/status/invocation metadata. Chairman outcome is therefore `NOT_PROVEN`; do not infer provider success/rejection.
- Groq Cloud `openai/gpt-oss-120b`: `SUCCESS`, approximately 6.55 seconds, non-empty output saved.
- Cloudflare Workers AI `@cf/zai-org/glm-4.7-flash`: `NO_RESPONSE`, approximately 57.5 seconds, `deadline_exceeded / NETWORK_TIMEOUT`, no HTTP response and no saved output. No automatic retry.
- Supabase PostgREST read/write logs for the request window showed successful 200/201 responses; no REST storage failure was identified. The request was inspected read-only and was not edited, resumed or replayed. Older failed Request IDs `a891f070bc0347c7a678864e41f0373b`, `c363412e3a8f462c816974946408a19e`, and `28a0897b6ad6442ba33a9c1574d9abec` remain immutable.

### Source defect and PR #529 remediation
- At Production source SHA `bf479206...`, the `_run_council()` exception guard covered provider execution and Round completion, but the Request finalization block (audit snapshot, authoritative metrics, synthesis, provenance, canonical Request upsert and conversation audit) executed after that guard. An exception in this block could escape without transitioning the exact Request from `RUNNING`, despite its Round already being `COMPLETED`.
- The exact throwing statement for Request `decc27...` is not proven. This patch closes the source-proven unguarded finalization boundary rather than attributing the incident to an unobserved line.
- Candidate branch `fix/council-final-request-commit-20261227` (PR #529): re-resolve the active Request projection by immutable Request ID before/after Chairman; guard all post-Round Request finalization; set `COMPLETED` only after local finalization data is built; and require an owner-scoped `REQUEST_COMPLETED` durable checkpoint before returning to the UI.
- If terminal finalization fails, the candidate records exact safe exception class/phase, sets that Request to `FAILED`, preserves already-saved participant results and any returned Chairman result, and attempts a `REQUEST_FINALIZATION_FAILED` checkpoint. The Send handler recovers only an exact Request explicitly marked with this finalization phase; unrelated exceptions and Streamlit rerun control flow are not swallowed. No provider replay or automatic retry is added.
- Regression tests simulate a request-record projection replacement during the Chairman call, assert distinct Round and Request completion checkpoints, and force a post-Round metrics failure to prove a FAILED Request is durably saved while the Round and participant result remain intact.

### Safety and acceptance boundary
- Strict $0 / Free-only / no Paid fallback / no Local Engine. No provider inference was made during this investigation or patch creation.
- No secrets, provider configuration, billing, Cloudflare, hosting permissions, Supabase Auth/RLS/schema or production conversation data changed. Failed Requests were not mutated.
- Preserve recovery-first Auth, encrypted session restore/account switching, RLS and immutable Message→Request→Round identity.
- Exact-head CI, full review, post-merge Production SHA and owner-provided live Runtime Identity are required before functional retest. Functional acceptance remains NOT_PROVEN until one new ordinary user Send request completes with durable participant results, a valid single Chairman outcome (or explicit blocked status if insufficient participant sources), Request `COMPLETED`, Round `COMPLETED`, and normal room rendering.

---

## Exact-head CI reconciliation — PR #528 iteration 1

- Initial code head `b3b5a68306c124a879d59dd428cf5261f3e5b117`: mandatory continuity preflight PASS; frozen release identity PASS; regression suite reported 1,751 passed / 3 failed / 3 skipped. This head was not eligible to merge.
- The three failures were caused by stale test assumptions after the deliberate architectural split:
  1. The Chairman result now has an explicit `CHAIRMAN_RESULT_SAVED` checkpoint before Round completion, so the source-order test must assert that point rather than expect a later `checkpoint_record` assignment.
  2. The new durable Chairman checkpoint adds one expected storage snapshot. The integration test now asserts that Chairman result/checkpoint was saved while the same Round remained STARTED.
  3. The SessionState-free orchestrator updates the in-memory canonical record and the owner-scoped storage callback. The actual Streamlit Send boundary publishes that canonical record into the SessionState transport after the orchestrator returns. The reliability round-trip test now models this outer commit explicitly before reading the transport snapshot.
- No production behavior was weakened to make tests pass; no assertions were removed. The changes update the expected checkpoint order/count and reproduce the real outer persistence boundary.
- Corrected candidate head: `31efb8d56ea702516c0d5792876745d6d72d055a`, one commit ahead of `b3b5a68306c124a879d59dd428cf5261f3e5b117`; exact-head CI must run again on this SHA. PR #528 remains open and unmerged.

---

## Fresh forensic checkpoint — 2026-12-27 (PR #528 fixes post-provider Streamlit boundary and Send recovery)

### Immutable governance, Issue #79 and Production
- Owner-pinned Acceptance Baseline remains commit `0d636f59ba8a79bbe011a4d68d4ba733fda3c646`, blob `0c2958a4c6886a5a169c68c131cd087067b50284`; do not re-anchor or edit it.
- Latest Issue #79 continuity record is comment [#8127765106](https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-8127765106), updated with the new incident and exact-SHA Runtime Identity evidence.
- Protected Production `gitops-v0.4-final` was directly re-read at `f62884cc09e34f51dcf1a18470d16821cd1b42b4`.
- PR #527 is merged at that exact Production SHA. Exact-head AI Council CI passed 1,750 tests / 3 skipped; mobile UI/Auth restore/account switching, voice, isolated Supabase RLS/two-account tests and HOTFIX164.17 post-merge gate passed.
- Owner supplied live Runtime Identity for exact SHA `f62884cc09e34f51dcf1a18470d16821cd1b42b4`: HOTFIX123 PASS; Runtime Match=True; public runtime probe PASS; complete source bundle; module SHA `a990f2af935c31556598c39d0838def90b4bbdd43e918ddf392bf6e54baf8e29`; source bundle SHA `57ac9fc84508ebc1008b8ba762c2374aaf72c491932681aa267ee566c1935280`; public probe bundle SHA `425fdf4b598dc4381d36cf14371f2093bf41da388dcdc98eb7180f431bcd60c5`; saved session SESSION_VALID; Supabase Auth ALLOWED.
- Anonymous post-merge Runtime Identity workflow #52155038701 failed with `RUNTIME_PROBE_CODE_BLOCK_TIMEOUT` after 15 anonymous browser attempts while app health remained HTTP 200. It did not report a SHA mismatch. The owner-provided exact-SHA in-app report above is the active Runtime Identity proof; do not repeat the anonymous probe just to get another PASS.
- Latest repository Cloudflare account-read-only evidence remains 2026-12-06; G9 remains CLOSED with recorded residuals, and account-wide Free/zero-billing remains PARTIAL_UNVERIFIED. No Cloudflare or billing changes are authorized.

### New exact production incident — Request `28a0897b6ad6442ba33a9c1574d9abec`
- Read-only canonical Supabase record: Request FAILED; Round 1 COMPLETED; Message `03a072500b484bcfb51f676f6ea67b16`; Round ID `834d91e88c6a41cba63cb8e62cf7058d:28a0897b6ad6442ba33a9c1574d9abec:r1`.
- Last confirmed checkpoint `PARTICIPANTS_SAVED_BEFORE_CHAIRMAN`; exception `StopException`.
- Groq Cloud `openai/gpt-oss-120b`: SUCCESS, 5.389s, 7,843 characters saved, execution ID `671fe4428fa1832a61a5adab`.
- Cloudflare Workers AI `@cf/zai-org/glm-4.7-flash`: SUCCESS, 20.667s, 5,676 characters saved, execution ID `eaac74c407b89552b14e2e07`.
- Gemini Chairman was requested, but canonical Chairman result/status/invocation count/checkpoint are absent. Outcome is NOT_PROVEN. Do not imply Chairman success or provider rejection.
- The user's page displayed RUNNING/STARTED even though the canonical store contained FAILED/COMPLETED. The failed Request was inspected read-only and was not replayed, mutated or repaired. The prior failed Requests `a891f070bc0347c7a678864e41f0373b` and `c363412e3a8f462c816974946408a19e` also remain immutable.

### Root-cause investigation and scoped remediation
- PR #527 removed the mid-orchestration Streamlit renderer from `_run_council()`, but the post-provider completion path still passed the captured Streamlit SessionState proxy into `finish_round(...)` and `persist_identity(...)`. Those functions commit the canonical conversation through `commit_canonical_record(chat, session_state)`. This is a remaining unsafe Streamlit control-flow boundary inside synchronous orchestration, after the participant checkpoint. The exact throwing statement for the new Request remains NOT_PROVEN; the patch removes the remaining boundary rather than assuming which proxy operation threw.
- PR #528 candidate branch: `fix/council-stop-boundary-and-ui-recovery-20261227`, based directly on Production `f62884cc09e34f51dcf1a18470d16821cd1b42b4`.
- The candidate keeps post-provider Round mutations pure by passing no SessionState to `finish_round` and `persist_identity`; the captured owner-scoped durable checkpoint callback remains the external storage writer.
- It saves the Chairman result and its source-constrained synthesis at `CHAIRMAN_RESULT_SAVED` before Round finalization; adds a safe internal execution phase to interruption metadata; and changes the Send handler to recover only Streamlit `StopException` by displaying the exact Request's persisted results. It does not swallow `RerunException` or other BaseException exits and performs no automatic provider retry.
- Regression coverage checks the post-provider no-SessionState boundary, Chairman-result checkpoint ordering, exact-Request-only recovery and narrow exception classification.
- Relevant open PRs inspected: #440 (composer telemetry), #342 (saved Cloudflare transport diagnostics), and #500 (mobile logo spacing). Their changed hunks do not overlap this orchestration/Send-handler fix. All have no review submissions or unresolved threads. Exact-head CI runs #440 `51181603181`, #342 `50337682551`, and #500 `51907714062` report SUCCESS; an earlier cancelled/failed attempt on #440/#500 is not the latest successful validation.
- PR #527 is the immediate merged predecessor, not a duplicate candidate. No unrelated PR is merged or retargeted by this remediation.

### Safety and acceptance boundary
- Strict $0 / Free-only / no Paid fallback / no Local Engine. No provider model/configuration, credentials, secrets, billing, Cloudflare, hosting permissions, Supabase Auth/RLS/schema or production conversation data changes.
- Preserve recovery-first Auth, encrypted session restore/account switching, RLS, immutable failed Requests and the complete Message→Request→Round chain.
- Functional acceptance remains NOT_PROVEN until the candidate passes exact-head CI, is merged, receives owner-generated Runtime Identity for the new exact Production SHA, and one new ordinary user Send request confirms both selected participant outputs, exactly one Gemini Chairman invocation, Request/Round COMPLETED and a normal refreshed room. No failed historical Request is eligible for replay.

---

## Fresh continuation checkpoint — 2026-12-27

This section supersedes older rolling Production, runtime, and Chairman failure pointers below where they conflict. The immutable Acceptance Baseline remains unchanged.

- Baseline: commit `0d636f59ba8a79bbe011a4d68d4ba733fda3c646`, blob `0c2958a4c6886a5a169c68c131cd087067b50284`.
- Latest forensic Issue #79 record before this docs update: comment #8127733732.
- Direct Production HEAD: `d46e4b1ccc6467105c77f749a9f0c0dcf3d586a3`. PR #526 is merged there.
- Fresh owner Runtime Identity for that exact SHA is PASS: HOTFIX123 PASS, Runtime Match=True, public probe PASS, complete source bundle; source bundle SHA `1eb61a22223edf12eea76eb88ae35aec62c4a92db6674b2e5f3995d03c5ba744`. Do not repeat the failed anonymous CI probe solely for a second PASS.
- Latest Cloudflare read-only repository evidence remains dated 2026-12-06; G9 CLOSED with recorded residuals; account-wide Free/zero-billing PARTIAL_UNVERIFIED. Do not infer billing state or change Cloudflare.
- Request `c363412e3a8f462c816974946408a19e` is canonically FAILED after Groq and Cloudflare both succeeded and were durably saved. Last checkpoint `PARTICIPANTS_SAVED_BEFORE_CHAIRMAN`; exception `StopException`; Gemini Chairman NOT_EXECUTED.
- Confirmed unsafe source ordering: `_run_council()` called Streamlit renderer `_render_live_request_participant_checkpoint()` after the participant checkpoint and before the one Chairman call. PR #526 had removed provider telemetry rendering but missed this second Streamlit render call.
- PR #527 is the scoped candidate fix. It removes that renderer from synchronous orchestration and adds static/dynamic regression coverage. Initial CI failed only because its PR body lacked the mandatory continuity preflight. The PR body is now populated; require a fresh synchronize event and exact-head CI before merge.
- PR #527 is not merged. Do not claim deployment. Do not replay or mutate the failed Request.
- Strict $0, Free-only, no Paid fallback, no Local Engine; preserve Auth/session/recovery, RLS, persisted data and Message→Request→Round. No secrets, provider config, billing, Cloudflare, hosting permissions or production data changed.
- Functional live acceptance remains NOT_PROVEN until post-merge exact-SHA Runtime Identity and one new ordinary user Request prove both participant outputs, exactly one Gemini Chairman result, and completed Request/Round.


# AI Council — Mandatory Session Continuity Gate

## 2026-12-26 reconciliation after report v1.1 merge

- PR #512 merged documentation-only at Production HEAD `648f9f0e826211d6ef01ecb7e5197df74fecad1b`; its report was authored against the prior `4c4dfc...` snapshot. Latest Issue #79 comment at this point is #8092991936.
- The owner Runtime Identity PASS in Issue #79 comment #8092512365 proves exact SHA `4c4dfc5306b60a4f4840da98c9aefb2b7892905f` only. Do not reuse it as proof for current repository HEAD `648f9f0...`. Keep the historical attestation and anonymous probe failure distinct; current exact-HEAD Runtime Identity is `NOT_PROVEN` until a fresh in-app report/public probe confirms the exact SHA and complete source bundle.
- The merged report and this continuation record are documentation-only. No app code, provider/API, secrets, permissions, billing, hosting, Cloudflare, Supabase/Auth/RLS, storage, or Message→Request→Round behavior changed.
- Cloudflare's latest repository evidence remains the 2026-12-06 read-only snapshot; G9 remains closed with recorded residuals, while account-wide Free/zero-billing remains `PARTIAL_UNVERIFIED`. Do not repeat account-level reads or make configuration changes without a concrete reason and explicit scope.
- PR #511 is being rebased/synchronized on top of `648f9f0...`. After its eventual merge, re-read Production HEAD and obtain a fresh in-app Runtime Identity attestation for the resulting exact SHA; merge/CI success alone is not deployment proof.

**Status: REQUIRED before every project action or continuation.**  
**Scope:** all AI Council engineering, review, testing, evidence, PR, merge and deployment work.

This gate exists so project continuity is determined from current repository evidence, not from model memory, old chat summaries, issue bodies, or assumptions. A new chat/session is not an exception.

## 1. Hard stop before work

Before inspecting source for a proposed change, editing files, creating a branch/PR, requesting owner action, merging, or deploying:

1. Read the owner-pinned Acceptance Baseline from the exact immutable commit recorded below or from the newer owner-designated baseline. Verify both the commit SHA and file blob SHA. Do not substitute an older baseline copied into the production branch.
2. Read **all available Issue #79 comments** and select the newest by `created_at`; read its full body. The issue description/body is historical context only and is never a substitute for its newest comment.
3. Read the production branch ref directly from GitHub (`gitops-v0.4-final`) and record its exact current commit SHA. Never infer production HEAD from a previous response, a PR merge message, an Android release, or a runtime attestation.
4. List every currently open PR. For each PR relevant to the intended files or behavior, inspect base/head SHAs, state, draft status, diff, review submissions, unresolved review threads, and exact-head checks. Identify closed/unmerged experiments and superseded PRs so they are not repeated.
5. Read the latest relevant CI runs bound to the exact production SHA and the latest read-only Runtime Identity and Cloudflare evidence. Keep CI success, artifact integrity, runtime identity, deployment, traffic, billing and performance as separate claims. Do not reopen a closed acceptance gate without new evidence or an owner request.
6. Reconcile the above with `docs/AI_COUNCIL_CURRENT_STATE.md`. Update that file only from evidence actually fetched; preserve prior IDs, SHAs, run IDs, version IDs and evidence hashes.

**If any required source cannot be read or its identity cannot be verified, stop implementation and mark that item `NOT_VERIFIED`.** Do not silently fall back to memory, an old comment, a guessed path, or an unverified runtime. Do not ask the owner to repeat information already present in GitHub.

## 2. Required preflight record on every production-bound PR

Every PR targeting `gitops-v0.4-final` must use `.github/pull_request_template.md` and contain the exact marker and all required fields. The required CI job validates the record and validates that its recorded PR-head SHA equals the actual event head SHA.

The required fields record:
- immutable Acceptance Baseline commit and blob;
- newest Issue #79 comment ID and URL;
- directly inspected production HEAD;
- review of open PRs, relevant reviews/threads and exact-head checks;
- review of latest Runtime Identity and Cloudflare evidence;
- review of closed/superseded experiments;
- acknowledgement of zero-cost, Auth/session/RLS, persistence and Message→Request→Round invariants;
- exact PR head SHA and the need for post-merge runtime verification.

A blank, placeholder, stale-format, malformed, or mismatched field fails the existing required `CI / regression-and-package` check. The workflow does not grant credentials, call external providers, or read secrets.

## 3. Execution and release rules

- Evidence first; implementation second. No speculative PR when the current evidence does not establish a root cause or measurable benefit.
- Test the final exact PR head. A test on an earlier head does not qualify after another push.
- Review the complete diff for scope creep, privacy, injection, security and regressions. Do not merge while required CI is pending/failed, unresolved review threads remain, or the candidate's exact-head identity is uncertain.
- A successful merge is not proof of deployment. After merge, re-read production HEAD, verify the exact commit's CI, and obtain fresh app-generated Runtime Identity/source-bundle evidence. Record unavailable evidence as `NOT_PROVEN` / `NOT_VERIFIED`.
- Deployment is complete only when the live application identity is bound to the production commit. Do not claim the application updated merely because GitHub shows a merge.
- Do not rerun passed tests without a source/configuration change, material evidence gap, or concrete regression.

## 4. Non-negotiable invariants

The gate may not be bypassed for speed or convenience. Preserve:
- the strict **$0** policy; no paid APIs, paid fallback, paid runner, billing change, or unapproved provider call;
- recovery-first handling, PKCE/OAuth validation, Fernet-encrypted browser sessions, Auth `/user` revalidation, refresh-token rotation, logout and account-switch isolation;
- RLS and cross-account isolation;
- persisted conversation integrity and continuity, backup/restore guarantees, and the complete Message→Request→Round lifecycle;
- Cloudflare G9 and every other closed gate unless new evidence or an explicit owner request justifies reopening it;
- secrets, permissions, production data, hosting, Worker configuration and billing remain unchanged unless the owner gives specific authorization for that exact change.

## 5. Authoritative pointers

- Repository: `Mamoussa1966/free-chat-app`
- Production branch: `gitops-v0.4-final`
- Owner-pinned Acceptance Baseline commit: `0d636f59ba8a79bbe011a4d68d4ba733fda3c646`
- Acceptance Baseline file blob: `0c2958a4c6886a5a169c68c131cd087067b50284`
- Baseline path: `docs/AI_COUNCIL_AUTHORITATIVE_ACCEPTANCE_BASELINE_2026-11-30.md`
- Latest verified continuation pointer at this snapshot: Issue #79 comment `8006209217` (2026-12-23 status reconciliation).
- Raw owner-provided Runtime Identity report: Issue #79 comment `8005884518` (2026-12-23). It is retained in GitHub; retrieve it directly and do not ask the owner to paste it again while the comment remains available.
- Production HEAD last directly recorded with that report: `20ec6c5c213952c250dfb400030356db481eec72`. Re-fetch the live branch ref at every continuation.
- Owner report records HOTFIX123 PASS, Runtime Match=True, public probe PASS, complete `hotfix164.30-deployment-source-attestation/v1` source bundle, module SHA `a990f2af935c31556598c39d0838def90b4bbdd43e918ddf392bf6e54baf8e29`, source bundle SHA `28c88cc3c29d58b28adad34a886374f8c827ad4d4b3da55746da9f71f75135b6`, and public probe bundle SHA `44626184852b474a3eb303402700976b14d356af2cc6f8822cb53820ae6d535b`.
- Runtime CI run `51408052885` failed on both attempts with `RUNTIME_PROBE_SCHEMA_TIMEOUT` despite health HTTP 200; preserve this as a failed anonymous CI probe, separately from the owner-provided in-app Runtime Identity PASS.
- Rolling state: `docs/AI_COUNCIL_CURRENT_STATE.md`
- Enforcement: the preflight validator runs inside the ruleset-required `CI / regression-and-package` job.

When a newer baseline is explicitly designated by the owner, update these pointers and the validator/template/tests in the same reviewed PR. Never silently re-anchor the baseline.


## 6. Retained owner Runtime Identity report — do not request it again

The owner-provided in-app Runtime Identity report is stored in Issue #79 comment [#8005884518](https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-8005884518). The latest status reconciliation is [#8006209217](https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-8006209217). On continuation, retrieve the complete comment from GitHub; do not ask the owner to repaste the report while that comment is available.

The owner report is an authenticated in-app source-identity observation for PID 244 and Production SHA `20ec6c5c213952c250dfb400030356db481eec72`. Its Runtime Match, HOTFIX123 PASS, public probe PASS and complete source bundle are distinct evidence from GitHub Actions Runtime Identity run `51408052885`, whose two anonymous-browser attempts failed to observe the public schema after an HTTP 200 health response. Report both without conflating them.

The reported `642.059s` module-ready→first-session-script interval is not browser/UI startup. Process-global module timestamps and session-scoped Streamlit phase history have different scopes. Use the owner report's sub-second room-shell/composer server phases only as server-side timings; browser navigation→visible composer must be measured independently. Chairman test `8571a32c49ce` remains NOT_PROVEN with zero invocations due provider overlap; do not claim Chairman latency.


## 7. Latest owner mission and runtime correction — 2026-12-25

The latest owner reaffirmation and runtime reconciliation is Issue #79 comment [#8047507911](https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-8047507911). Read its full body on each continuation; do not ask the owner to repeat the objective or the runtime report already available in chat/GitHub.

### Current production/runtime evidence
- Direct Production branch HEAD after PR #465: `29689b45cf21300f98d195c9e76779eda8bb8e08`.
- The owner-supplied PID 248 Runtime Identity report for `c0bbd418cf7aec7442151f809bd518ba4dae2ea5` is historical relative to current HEAD. It remains valid for the earlier SHA only; it does not prove `29689b45...` is deployed.
- Post-merge checks recorded for `29689b45...`: AI Council CI #51672257816 and #51672610689 PASS; HOTFIX164.15 #51672257802 PASS; HOTFIX164.16 #51672257787 PASS; HOTFIX164.17 #51672257748 PASS; Mobile #51672257731 PASS; Voice #51672257709 PASS.
- Live Runtime Identity for `29689b45...` remains `NOT_PROVEN` until workflow #51672257834 succeeds at live Git HEAD/source-bundle verification or a fresh owner-generated in-app attestation binds the live runtime to that exact SHA and complete source bundle.
- Keep code CI, deployment completion and live Runtime Identity as three separate facts.

### Current mission
Complete the six owner-authorized packages in one connected implementation effort: review all generation/adjudication/evidence paths; complete an independent post-generation Auditor; extend safe $0 evidence retrieval; improve contextual Chairman evidence use/calibration; build diverse quality tests; review exact final PR heads and prove merge/deployment/runtime identity.

Preserve unrestricted participant reasoning, hypotheses, response styles/lengths, disagreement and answer visibility. No restrictive prompts/schemas, forced abstention, output caps, pre-answer filters, hidden rewriting, censorship or forced consensus. The Auditor is additive after generation. Preserve one Request / one Round / one call per participant / one Chairman invocation.

Strict $0 remains. No paid API/model/fallback, Local Engine, metered browser automation or unverified free-tier dependency. Preserve provider policy unless a specific defect is proven; protect Auth/session encryption/recovery/account switching, RLS, backups, persistence and Message→Request→Round. No unscoped secrets, permissions, billing, Cloudflare, hosting, Supabase or production changes. A true in-app ChatGPT seat must not be claimed without an officially authorized no-cost inference path.

Phase 1 Auditor is merged by PR #465; broader evidence discovery, typed claim ledger, contextual source support/conflict verification, bath-specific chemistry validation, improved synthesis and factual-result statuses remain open. Extend the existing secure HTTPS verifier; do not duplicate or weaken its protections.

This section supersedes older rolling-state/runtime pointers above where they conflict. The immutable Acceptance Baseline pins at `0d636f59ba8a79bbe011a4d68d4ba733fda3c646` / blob `0c2958a4c6886a5a169c68c131cd087067b50284` and is not re-anchored.


## 9. Fresh owner Runtime Identity and inline voice composer PR — 2026-12-25

### Current exact Production/runtime identity
- Production branch was directly read as gitops-v0.4-final = 356e541867248f9665a9aaf8f47cc22cb120b24c.
- A fresh owner-generated in-app Runtime Identity report for PID 247 in the current conversation matches this exact SHA: HOTFIX123 PASS; Runtime Match=True; public runtime probe PASS; complete hotfix164.30-deployment-source-attestation/v1 bundle.
- Module SHA-256: a990f2af935c31556598c39d0838def90b4bbdd43e918ddf392bf6e54baf8e29.
- Source bundle SHA-256: 9e6e67ec4668d10f1c44bdc5b23dfbdcf8c4bd0974397f9f4206d31a5f374b00.
- Public probe bundle SHA-256: 74d1d50a08c32c8656215873734c2c67141f0160c70c30e8528a9c8bebad5db2.
- This resolves live Runtime Identity for 356e541... only. It is not proof for any later commit.

### Inline voice composer implementation branch
- Branch feat/voice-composer-inline-recorder-20261225, created from exact Production SHA 356e541....
- The microphone recorder is integrated as a native st.audio_input form control in the same row as the existing Send submit control. Recording by itself does not dispatch a request; user presses Send to submit the transcript/audio.
- The inline recorder is disabled unless Gemini is explicitly selected and existing two-seat preflight is satisfied. Existing zero-cost/free-tier provider gates remain authoritative.
- Transcription is invoked only after the Send submit action, via the existing transcribe_audio_gemini route. Duplicate audio fingerprints, the 8 MB limit, current-chat binding and persisted voice attachment behavior are preserved.
- The recorder's widget key is scoped to the active chat so an unsubmitted recording cannot leak into another conversation. If a text-limit validation causes a rerun, the pending recording is retained for that same chat.
- Voice button visual styles are scoped to the composer and provide a gradient microphone control, hover/focus states, and a visible disabled state. Browser acceptance checks same-form membership, same-row alignment, phone width, gradient treatment and no horizontal overflow.
- No provider allowlists, secrets, model prompts, billing, Auth/RLS, Cloudflare, hosting, or Message→Request→Round lifecycle changes are included. Participant call count and Chairman invocation count remain unchanged.
- No merge or deployment is claimed by this branch record.

### Other current PR continuity
- PR #467 (Crossref evidence discovery) remains open/Draft and separate. Its exact current head at this snapshot is abaeb07e8e25673e6875ea9cf131ac90cd706b3e; CI #51677706683 failed, while a newer exact-head AI Council CI run #51677719112 was still in progress at the time of inspection. The PR has no submitted reviews or unresolved review threads. Its code failure must be diagnosed independently and must not be conflated with the voice UI branch.
- The production voice PR is independent and based on Production, not stacked on PR #467.


## 8. Phase 2 evidence-discovery PR preflight — 2026-12-25

### Current authoritative snapshot
- Pinned baseline was re-read by immutable commit 0d636f59ba8a79bbe011a4d68d4ba733fda3c646; fetched blob SHA remains 0c2958a4c6886a5a169c68c131cd087067b50284. Do not re-anchor.
- Latest Issue #79 comment at preflight: https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-8047628547 . Its body records PR #466 merge and exact Production checks/runtime limitation.
- Production branch was read directly: gitops-v0.4-final = 356e541867248f9665a9aaf8f47cc22cb120b24c.
- PR #466 is merged and documentation-only. Post-merge AI Council CI #51674597826, HOTFIX164.15 #51674597608, HOTFIX164.16 #51674597588 and HOTFIX164.17 #51674597633 passed on exact 356e541....
- PR #465 Phase 1 Auditor is merged; its scope and post-merge checks are retained in Issue #79 comments #8047245669 and #8047411444.
- Current open PRs were listed. The only new mission PR is #467; older open Worker/mobile/UX/telemetry/maintenance PRs were reviewed for overlap. No prior Crossref metadata-discovery PR was found.
- Review of latest Runtime evidence: owner PID 248 report binds only to historical SHA c0bbd418...; anonymous runtime workflow #51672257834 failed on previous SHA 29689b45... with RUNTIME_PROBE_SCHEMA_TIMEOUT; no current owner attestation for 356e541... was supplied. The docs-only #466 commit did not trigger the app-runtime workflow. Current live Runtime Identity for 356e541... remains NOT_PROVEN.
- Cloudflare continuity artifact docs/CLOUDFLARE_CURRENT_HEAD_READONLY_EVIDENCE_2026-12-06.md was re-read. It preserves G9 CLOSED with recorded residuals and warns that no fresh current-HEAD account snapshot is claimed. No billing, Worker or account change is part of PR #467.
- Strict $0, frozen provider policy, encrypted Auth/session/recovery/account switching, RLS, backup/restore, persistence, and Message→Request→Round invariants were reviewed. No production settings or secrets are changed.

### PR #467 scope and status
- PR #467: https://github.com/Mamoussa1966/free-chat-app/pull/467 , base Production SHA 356e541..., branch feat/free-crossref-evidence-discovery-20261225.
- Feature is opt-in/default-off. A separate user-entered public topic is the only query payload; full question, conversation, attachments and factory measurements are not sent. Search happens after participant generation and before the one existing Chairman call.
- Crossref public pool has no authentication, API key or mailto identity. Current list-query ceiling is 1 request/second and concurrency 1. Implementation uses at most one request, a process-local lock/cooldown, six-hour cache and no automatic retries.
- Results are up to five bibliographic metadata candidates, never claim support or factual verification. No full text retrieval is implemented in this PR. Chairman gets candidates only with explicit metadata-only caveats.
- Existing secure source fetcher remains deny-query by default; only exact Crossref host is query-enabled. HTTPS, DNS/public-IP validation, IP pinning/TLS, redirects disabled, and original response/time bounds are preserved.
- A first preflight run #51676458135 failed solely because the PR body lacked required fields; it stopped before app tests/dependency installation/release build. It is not evidence of a code-test failure. No test PASS is claimed from that run.
- The PR is not ready for merge until exact final head preflight passes, full suite/release package gates pass, all relevant browser/security/persistence checks pass, the complete diff is reviewed, and any review threads are resolved.

### Runtime and deployment boundary
A successful PR CI or merge is not proof of deployment. After any application-code merge, re-read Production HEAD and obtain a fresh owner-generated live Runtime Identity/source-bundle attestation for that exact SHA or successful runtime workflow. Do not treat the historical PID 248 report or old anonymous probe as proof for a later SHA.

## 2026-12-25 — current Production base and isolated voice-composer PR

- Current Production `gitops-v0.4-final` HEAD is `c928b20539779ff41cb03678e348f89bc684af9c`; the owner-generated PID 248 Runtime Identity attestation and source hashes are recorded in Issue #79 comment #8048419905.
- PR #468's original head `10019bba4b735f66d58307a5352b5cb5b3e38b29` was based on the previous Production SHA `356e541...` and was therefore not mergeable after PR #467. Its six-file change was reapplied onto the exact `c928b205...` tree with clean context matching; Crossref changes from PR #467 were retained. The rebase/merge commit is `a90af8b4f3d161e4da52807ef4f2be50aa32c811`, whose first parent is current Production and second parent is the original PR head.
- Compare against Production confirms 14 commits ahead, 0 behind, merge-base exactly `c928b205...`, and only the six intended PR #468 files in the PR diff.
- Keep PR #468 Draft until a fresh exact-head continuity preflight, complete regression/package CI, mobile phone viewport, voice, Auth/session, RLS, and full diff review all pass. Do not treat any cancelled pre-rebase browser job or stale-event preflight as a code-test pass.

## 2026-12-25 — PR #468 mobile native audio input fix

- Production base is `c928b20539779ff41cb03678e348f89bc684af9c`; branch comparison must remain 0 behind.
- Phone acceptance failed on candidate `dddcda85332c092fe4b6f3e0a11ca71bf40fd943` because the microphone wrapper had no descendant native audio action button.
- The fix moves only the `st.audio_input` construction before the form submit button while preserving the same visual columns and explicit Send-controlled Request dispatch. Regression source-order assertions were updated.
- New code commits: `22931086cb980a002e9d9fa3fd86dc837c4baa88`, `f8ea79db49143d5b0272d3a826a40779593c01ef`, `538d9df482252b0ca236ea27a66b46e16f4b65fc`.
- Do not merge based on previous-head CI. Fresh exact-final-head phone browser, complete CI/package, Auth/session, RLS, voice, and final diff/review gates are mandatory. Issue #79 records the repair in comment #8048604808.

## 2026-12-25 — PR #468 form-order repair and regression assertion correction

- A new mobile smoke found the microphone wrapper without a descendant native action button after the original exact-head rebase. The audio input widget is now constructed before the single form submitter in the same microphone column; this preserves visual Send/microphone/status order and same-form explicit-send semantics.
- Production fix commit: `22931086cb980a002e9d9fa3fd86dc837c4baa88`.
- A full regression pass then identified one source inspection test that still encoded the old submit-before-audio order; it was corrected in `cd8305be1695d71b23774965be73d571c123cd63`.
- No previous browser failure is reclassified as PASS. Fresh exact-final-head mobile phone, Auth, voice, RLS and full CI/release tests remain mandatory. PR #468 remains Draft/unmerged. Issue #79 comments #8048604808 and #8048661003 contain evidence and correction details.


## 10. Owner-directed voice composer follow-up — 2026-12-25

The older Section 9 voice note required explicit Gemini participant selection and deferred transcription until Send. The owner has explicitly superseded that interaction requirement after confirming successful recording in Android APK 1.0.38.

- Production HEAD before this candidate: `6ffb17c39b9f9854d758ed0d638dbb9fc470b554`; newest Issue #79 status comment: [#8055270816](https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-8055270816).
- Related PRs #470/#472/#474/#475/#476 were reviewed. Preserve original native `st.audio_input`/WaveSurfer; never hide or replace native internal elements. Android 1.0.38 corrected WebView audio routing using `MODIFY_AUDIO_SETTINGS` while preserving the app-origin-only audio-capture permission grant.
- Stop triggers automatic transcription through existing `transcribe_audio_gemini`; Gemini is mandatory as sole transcriber and is not required in participant selection. Insert transcript into editable composer text, preserving already typed text. User explicitly presses ordinary Send.
- Gemini uses the existing key/project-bound Free Tier attestation and explicit Gemini Free model allowlist. No paid fallback, provider substitution, Local Engine, model discovery or automatic Gemini participant selection. Failure retains the recording and offers retry/discard; never dispatch.
- Recording/transcription must create no Message/Request/Round and invoke no Council participants. Explicit Send alone persists editable prompt and optional audio attachment using the existing single Message→Request→Round pipeline. Participant choices remain independent (e.g. Groq/Cloudflare only).
- Style outer recorder wrapper only. Do not target `stAudioInputWaveSurfer`, `stAudioInputActionButton`, native record/stop lifecycle, timer or playback internals.
- Preserve 8 MB cap, SHA-256 deduplication, active-chat scoping, discard, audio attachment playback/deletion, text cap, Auth/session/recovery, RLS, backups/persistence and strict $0.
- Owner Runtime Identity available in Issue #79 is for prior SHA `2e231633913550af929c4fd8eda5b48faa7aa707`, not Android-only Production SHA `6ffb17c39b9f9854d758ed0d638dbb9fc470b554`; mark current identity NOT_VERIFIED until a fresh in-app report.
- AI Council CI #51794981502 and Production Status Report #51795099813 were SUCCESS on base `6ffb17c...`. Open PR #440 is unrelated telemetry with no recorder-file overlap and no reviews/unresolved threads. Cloudflare G9 remains CLOSED.
- No secrets, billing, hosting, Worker, Android permissions, Supabase Auth/RLS/schema/data or production configuration changes are part of this Streamlit-only update.


## 2026-12-26 addendum — PR #508 and Runtime Identity schema timeout

The latest verified record is [Issue #79 comment #8092022382](https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-8092022382). The owner-pinned Acceptance Baseline remains commit `0d636f59ba8a79bbe011a4d68d4ba733fda3c646` / blob `0c2958a4c6886a5a169c68c131cd087067b50284`; Production `gitops-v0.4-final` is `c14e75d23e097f4e6be099553153faf94ab570ce`.

### Mandatory distinctions for future sessions
- PR #508 is merged at the exact Production SHA. Exact-merge CI (1,732 passed / 3 skipped), mobile browser (3 passed), voice (5 passed), and HOTFIX164.15/.16/.17 are already successful. Do not rerun absent a relevant code/configuration change or concrete regression.
- Runtime workflow #51939797269 is a separate FAILURE: health endpoint HTTP 200, anonymous identity probe 19 attempts, `RUNTIME_PROBE_SCHEMA_TIMEOUT`; runtime SHA and source bundle remain `NOT_PROVEN`, and Production HEAD after probe was `NOT_READ`. Do not conflate health with identity or call this a deployment PASS.
- Prior PID 245 owner report proves only parent SHA `fd72bbfa644878cff7debc47eb1597f51740c077`, not `c14e75d...`.
- Required next proof is a fresh owner-generated in-app Runtime Identity report tied to exact `c14e75d...`, with HOTFIX123/release identity, Runtime Match and complete source bundle hashes. If it reports an older SHA or mismatch, the owner may use the safe Streamlit app-level Reboot path (Streamlit Share → workspace Mamoussa1966 → AI Council → ⋮ → Reboot), then collect a new report. Never use a server reboot, hosting changes or validator weakening. If still unverifiable, retain `NOT_PROVEN`.
- Browser automation run #51939797240 used Playwright `page.mouse` pointer events. It is not physical Android touch proof. A physical finger-drag check is still needed after exact live identity is established.
- PR #500 remains open on stale base `d43fc95...`, GitHub `mergeable=false`, no review submissions; do not merge until rebased, fully re-reviewed and exact-head validated. PR #440 is separate diagnostic telemetry on historical base `209acec...`, with no reviews.
- PR #508 had no submitted review; preserve owner-review-only governance and do not claim independent approval. No fresh Auth/RLS test was needed because its changes did not touch those paths.
- This remains a UI-only $0 change. No paid API, paid fallback, Local Engine, provider call, Cloudflare/Worker, secrets, permissions, billing, hosting configuration, Supabase Auth/RLS/data/schema, encryption, backup or conversation lifecycle change was made.

### Root-cause discipline
The observed failure is precisely an anonymous public identity **schema timeout** after 19 attempts while health is HTTP 200. The available log does not prove why the schema response timed out. Do not invent a provider outage, deployment delay, stale app, broken process or incomplete live source bundle. The safe path is first inspect a fresh in-app identity report; only its exact SHA/bundle result determines whether a safe app-level Reboot is needed. Preserve the failed anonymous workflow as a failure even if an independent in-app attestation later passes.

At every future continuation, repeat the gate's mandatory first steps: re-read the exact pinned Acceptance Baseline and blob SHA, all Issue #79 comments and newest timestamp, Production ref, all open PRs and relevant reviews/threads, exact-head CI, latest runtime evidence and Cloudflare evidence. Then reconcile against the newest Current State checkpoint. Never rely on personal memory as the authority.

## 2026-12-26 follow-up — documentation PR #509 merged; distinguish repository HEAD from app runtime SHA

- Latest Issue #79 comment is [#8092113469](https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-8092113469).
- Production `gitops-v0.4-final` HEAD is now documentation-only commit `7d49b41a92dae13bf7cb86a09053fd679bb75193`, merged via PR #509. Its first parent `c14e75d23e097f4e6be099553153faf94ab570ce` remains the app-code commit whose live Runtime Identity must be proven.
- PR #509 changed exactly three docs and no runtime/app/config/workflow behavior. Its exact PR-event run #51942487504 passed the mandatory continuity gate, HOTFIX164.30 identity, full regression/package and ZIP/SHA checks.
- Its first PR CI event #51942379849 failed only due the exact required field mismatch. Fix is the literal template field `Post-merge production HEAD and live Runtime Identity verification: REQUIRED`; the PR `edited` event then triggered successful run #51942487504. The original run stopped before test execution and is not a code-test failure.
- Do not treat the new docs-only Production HEAD as the target Streamlit runtime SHA. For the UI app merge, the runtime target remains `c14e75d...`; Runtime Identity is NOT_PROVEN because workflow #51939797269 timed out on the anonymous public identity schema after 19 attempts, while health HTTP 200 returned. Prior PID245 attestation remains parent SHA `fd72bbf...` only.
- Next proof remains a fresh owner-generated in-app Runtime Identity report tied to exact app SHA `c14e75d...`, with release/HOTFIX123 PASS, Runtime Match and complete source-bundle hashes. Only if this report shows an old SHA/mismatch should the owner use app-level Streamlit Reboot (not server reboot), followed by a new report. Preserve anonymous workflow #51939797269 as FAILURE; do not weaken its validator or infer the cause of its schema timeout.
- Do not rerun PR #508 successful application suites for a docs-only commit. Physical Android finger-drag test is still outstanding; Playwright page.mouse is not handset touch proof.
- Preserve strict $0 / no Paid fallback / no Local Engine, owner-review-only governance, and all Auth/session/RLS/persistence/Message→Request→Round invariants.


## 2026-12-26 correction — owner Runtime Identity PASS for current Production HEAD

The newest owner attestation is recorded at [Issue #79 comment #8092512365](https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-8092512365). This supersedes the previous addendum's active `NOT_PROVEN` condition:
- Pinned Baseline commit/blob remain `0d636f59ba8a79bbe011a4d68d4ba733fda3c646` / `0c2958a4c6886a5a169c68c131cd087067b50284`.
- Direct current protected Production HEAD is `4c4dfc5306b60a4f4840da98c9aefb2b7892905f`.
- Owner Runtime Identity report (2026-12-26 14:37:15 AST / 11:37:15 UTC, PID 245) reports checkout and observed Git HEAD exactly equal to current Production `4c4dfc...`, `observed_git_commit_from_git=true`, HOTFIX123 PASS, frozen core identity, Runtime Match=True, complete HOTFIX164.30 source bundle, and public runtime probe PASS that matches the runtime attestation.
- Module SHA-256 `a990f2af935c31556598c39d0838def90b4bbdd43e918ddf392bf6e54baf8e29`; source-bundle SHA-256 `d24c493ebca24ee6b8a4dd5781897521c97eb4628e8dd1170dfb612fd5952f62`; public probe bundle SHA-256 `1a6b0df8607a36c2d29555ef4b6c9b29ca2bcc6732846aacecdd61b47c8b3f36`; UI revision `council-main-room-v4-20261216`.
- Therefore current exact Production Runtime Identity is PASS. Historical anonymous workflow #51939797269 remains recorded as its original FAILURE / `RUNTIME_PROBE_SCHEMA_TIMEOUT`; the newer owner attestation is separate, later evidence and does not rewrite the failed run.
- A separate startup delay remains unclassified: process→module-import start 599.203s; module import 0.3661s; module-ready→first app script 948.751s; process→first app script 1548.326s. Browser: FCP 2.876s, room title 10.029s, composer textarea 11.929s; insertion→visible 6ms; server composer render 5.5ms. Long-task and resource measurements are detailed in Current State and Issue #79. No cause is established.
- Do not infer provider, Supabase, Streamlit scheduler, deployment or infrastructure failure from those intervals. A further investigation must begin read-only, correlate exact UTC timestamps and host/process lifecycle evidence, and preserve Auth/session and request lifecycle invariants. No configuration or infrastructure change is authorized by this measurement alone.
- Preserve intermediate run history (AUTH_BLOCKED, RERUN_OR_ABORT_UNCLASSIFIED, later ROOM_COMPLETED, first attestation mismatch/rebuild, subsequent MATCH/CACHED) as supplied. Final report PASS does not mean all previous attempts passed.
- Physical Android finger-drag validation remains NOT_PROVEN; phone viewport Playwright pointer events are not a physical touch test.
- Continue to re-read Baseline, newest Issue #79, Production ref, relevant open PRs/reviews, exact-SHA CI and latest Runtime Identity/Cloudflare evidence before every future project action. Do not repeat passed tests without relevant code/configuration change or regression.


### Participant UI state clarification
- In the Request room, a selected participant without a result while its Request is RUNNING/STARTED/IN_PROGRESS is now labelled as pending for this snapshot, not as a completed missing-result failure. Terminal/non-running Requests retain the explicit no-result message. This is display-only; it does not trigger provider calls, retries or changes to lifecycle state.


## 2026-12-28 — PR #538 owner follow-up: visible compact composer New Chat and five-second toast

- Production `gitops-v0.4-final` remains `d811be3bc795acb47b29f8af1ef7fe5eb9419faa`; the owner-generated PID 246 report supplied in chat identifies that exact runtime. PR #538 is still OPEN/UNMERGED and is not part of that runtime.
- Owner acceptance: composer New Chat must be visible beside attachment plus, materially smaller than the original oversized pill, while the sidebar New Chat remains. The existing success sentence must disappear automatically after five seconds.
- PR #538 candidate implementation: compact centered `✦ محادثة جديدة` button (7.35rem × 2.2rem, max-width constrained to its column) with the vivid gradient preserved; button uses content width rather than filling its whole column. The sidebar action is retained.
- An explicit click sets a one-shot pending toast ID. Only the newly created active room may consume it; `st.toast` uses `duration=5`; ordinary reruns and reopening a previously selected empty draft do not redisplay or restart the toast.
- Regression additions: unit coverage for one-shot explicit-only toast behavior; 390×844 browser coverage for visible button, compact bounds, pointer activation, exact confirmation text, five-second dismissal and continued button visibility. Existing persisted encrypted room selection and Message→Request→Round invariants remain unchanged.
- Exact-head predecessor `9e08e582a3056843807817d4dcefb92a03ce43a8`: AI Council CI/release package PASS #52241438681; phone viewport PASS; Auth UI logout/account-switch browser acceptance FAIL within Mobile/Auth run #52241424461. The latter remains an open acceptance blocker until reproduced/resolved on the final candidate. Live Auth #52241424448, refresh #52241424562, RLS #52241424533, Voice #52241424381 and runtime identity shell #52241424468 were SUCCESS. The deployed runtime proof supplied by the owner is distinct from PR candidate validation.
- Cloudflare latest account-wide snapshot remains 2026-12-06 PARTIAL_UNVERIFIED; no new billing/usage read, no zero-cost assertion, no account setting or traffic modification.
- Strict $0; no Paid fallback, Local Engine, API inference, secrets, billing, hosting permissions, Cloudflare changes, Auth/session/recovery/account-switch policy, RLS/schema/data or existing conversation mutation. Do not merge until exact final-head full CI/package, phone/Auth browser, Auth/refresh, RLS, Voice, Runtime Identity and final diff/review gates pass. After merge require exact Production HEAD plus owner live Runtime Identity before calling it deployed.


## 2026-12-28 — PR #538 mobile selector correction evidence

- Exact predecessor head `a421f611dfb3d2daec8b6f17ac36fc295ecf1f78`: AI Council CI/release #52243414580 SUCCESS, 1,784 passed / 3 skipped, verified release ZIP and SHA-256; artifact #18030065067, candidate SHA-256 `c0aedc859c476858b2f56925f3967e0d62effcd074ddbc3adc85c7400d986263`.
- Phone workflow #52243390554 phone job FAILED at the newly added New Chat visibility assertion because its CSS locator resolved two nested DOM buttons in strict mode. Captured DOM listed the intended unique visible accessible button `✦ محادثة جديدة`; the app had not demonstrated a missing button. Artifact #18029320939 retains the failure screenshot/diagnostics. Preserve the workflow FAILURE as recorded; do not call it a phone PASS.
- Corrected only the test selector to use the first actual button node, including the post-toast visibility assertion. No application source/CSS/behavior was changed in this selector-only follow-up. Re-run all gates against the newly synchronized exact PR head.
- Auth live acceptance #52243390533 SUCCESS; Voice #52243390541 SUCCESS; public shell #52243390576 SUCCESS. Auth refresh #52243390575, RLS #52243390616 and Mobile/Auth browser workflow #52243390554 were still in progress when recorded.
- Production remains `d811be3bc795acb47b29f8af1ef7fe5eb9419faa`, owner runtime report PID246 confirms it; this does not prove deployment of PR #538.


## 2026-12-28 — mobile New Chat selector: visible node is the second DOM match

- Exact predecessor `45cce95bd8ecb11655a6b7bbb0fbfc93a09af6c4` failed the first-button `is_visible()` assertion. Artifact #18029685666 includes the 390px screenshot and confirms the compact gradient New Chat control is visibly present beside attachment plus/trash, at roughly 118×35 CSS pixels. The locator's first match is hidden; the displayed one is a subsequent DOM match.
- Test-only correction selects `.st-key-council-composer-new-chat-control button:visible` rather than `.first`. No application CSS/widget or business logic changes in this correction. Preserve predecessor failure and validate the next exact head fully.


## 2026-12-28 — PR #538 final UI acceptance checkpoint and merge blocker

- App/browser selector source head tested: `25a0d37fc3060416899971e9e5f099eadc3f64bc`. Real phone-viewport job #161559659624 PASS (3 passed / 23.84s): compact visible composer New Chat, tap, one-time toast, five-second auto-dismiss and button remains visible. Selector now selects the visible button node.
- AI Council CI #52243991184 PASS (1,784 passed / 3 skipped), HOTFIX164.30 release ZIP/SHA round-trip PASS. Candidate SHA-256 `08502ce8b953fd8787ce49e350aacc7a69857ca2a058dd20342133f7dab173fd`; artifact #18028702304, uploaded digest `dbf3d79b86e77653e66234106a9407f7172430e87c4ff0f14978b1690168cb44`.
- Auth live #52243942099 PASS; Auth refresh #52243942019 PASS; RLS #52243941925 PASS; Voice #52243942054 PASS; public app shell Runtime Identity #52243942021 PASS (Production-vs-PR exact SHA inner step SKIPPED because PR unmerged).
- Mobile/Auth workflow #52243942028 overall FAIL: phone viewport PASS, but separate Auth browser logout/account-switch job #161559659136 FAIL. After authenticated user A creates a new empty room and the encrypted Fernet envelope is updated, test activates the real enabled sidebar logout button; the browser session is not removed and the page remains authenticated (`browserSessionCleared=false`, `hasLoginHeading=false`, `hasLogoutButton=true`, no Streamlit exception). Preserve this as a blocker; do not weaken logout, session encryption, account isolation, Auth/recovery, or RLS to pass it.
- Production remains `d811be3bc795acb47b29f8af1ef7fe5eb9419faa` per owner PID246 Runtime Identity. PR #538 is OPEN/UNMERGED; candidate not deployed. Cloudflare account-wide evidence remains 2026-12-06 PARTIAL_UNVERIFIED; strict $0, no Paid fallback or Local Engine. No secret/billing/hosting/provider/schema/Production mutation.
- PR #538 comment `8142316898` records the acceptance status. Latest Issue #79 comment remains `8140730435`. **Do not merge** until Auth browser logout/account switch passes on a fresh exact head with all required gates green. Then perform final review, merge under owner authorization, verify Production HEAD and collect owner Runtime Identity for the exact merge SHA.

## 2026-12-28 — PR #538 Auth logout callback-order follow-up

- Production gitops-v0.4-final remains d811be3bc795acb47b29f8af1ef7fe5eb9419faa. PR #538 remains OPEN/UNMERGED; this follow-up is candidate-only.
- The latest reproduced Auth browser failure remains preserved: after the authenticated sidebar logout click, the encrypted browser envelope remained and the UI still showed the authenticated account; no Streamlit exception was observed. That failure does not establish whether the click was lost or the browser-session bridge failed.
- Read-only source tracing found the sidebar Logout action was handled in the post-render if-st.button branch, while ensure_supabase_auth(st) is evaluated earlier in the same script. A pending Auth component rerun can therefore prevent the app from reaching that branch. This is a concrete ordering risk, not a proven retrospective explanation of the prior run.
- Candidate change 3a7f5b1ce4c3f7a1c921467e513e5bcdeb6702b4: replace the conditional branch with a Streamlit on_click callback, which executes before the next script run and its early Auth gate. The callback preserves the existing logout_supabase_user(st) path (Supabase local-session revocation attempt, server-side session/account-state clearing, and operation-ID-bound encrypted-browser clear); it also retains backup cleanup and restore-uploader nonce rotation.
- Added a focused callback regression in tests/test_council_mobile_ux.py. Auth policy, Fernet envelope, recovery logic, account ownership checks, RLS, Supabase schema/data, and Message→Request→Round behavior are not relaxed or replaced.
- Exact-head CI, phone viewport, and Auth UI encrypted logout/account-switch checks must be run on the final synchronized PR head. Previous Auth UI failure remains FAILURE until an exact-head rerun passes; no merge/deploy is permitted before all required gates pass.
- Strict $0 remains in force. Cloudflare account-wide evidence remains PARTIAL_UNVERIFIED; no billing, secrets, provider, hosting, permissions, or Production settings were changed.

## 2026-12-28 — PR #538 exact-head acceptance after logout callback correction

- Candidate branch source head tested: 2746ead35858d64d608d5a6e2bf918625367f5fb. Callback fix: 6eddc3834c743e137a55494efb2029bab6cf7a81; focused regression: 3a7f5b1ce4c3f7a1c921467e513e5bcdeb6702b4. Documentation is being synchronized after these checks; candidate is not Production.
- AI Council CI #52247134953 PASS, continuity preflight PASS, 1,785 passed / 3 skipped, release ZIP/SHA round-trip PASS. Candidate ZIP SHA-256 7529e5ef2cd65f74fd66969cb1ccb2db1840841376b71fdea68fb1443d6c4143; artifact ID 18029917384; artifact digest 9514b9802b6e8d6093222cfe2760382eba78621cd66c54eac4bb29272e85d431.
- Mobile phone viewport job #161569705969 PASS (3 passed / 23.53s). Auth UI real browser job #161569706288 PASS (2 passed / 21.14s), including exact encrypted localStorage deletion, return to login, subsequent account B login, and no account A identity/draft leakage. Authenticated startup median was 1,925.6 ms; the 2-second target was met.
- Auth live acceptance #52247106618 PASS. RLS/two-account SQL run #52247106687 PASS. Voice #52247106708 PASS. Public app shell Runtime Identity #52247106670 PASS; its Production-vs-PR SHA assertion was SKIPPED because the candidate was still an open PR.
- Auth refresh live acceptance #52244676355 PASS. Its four in-scope source/test files (supabase_auth.py, supabase_streamlit_auth.py, scripts/test_auth_refresh_live.py, tests/test_supabase_streamlit_auth.py) have identical blob SHAs at the tested revision and current candidate head. Later duplicate run #52247106673 remains pending with no job created; do not label it as a current-run PASS. The previous success remains applicable because its complete test scope is byte-identical.
- The earlier preflight-only CI failure #52247106608 is superseded by the subsequent exact-head CI #52247134953 PASS; no regression test failure remained. Earlier Auth UI failure #161561894524 is resolved by callback-order correction and subsequently passed at #161569706288; it was not waived.
- No Auth/session/encryption/recovery/account-switch/RLS behavior was weakened. The callback executes the existing logout function before the early Auth gate, preserving server revocation attempt, server session clearing, UUID-bound encrypted-browser clear acknowledgement, and backup/uploader cleanup.
- Production gitops-v0.4-final remains d811be3bc795acb47b29f8af1ef7fe5eb9419faa; PR #538 is OPEN/UNMERGED. Final documentation-head checks and review still required before squash merge. After merge, verify branch HEAD and exact merge SHA with a fresh live Runtime Identity. Strict $0; Cloudflare account-wide status PARTIAL_UNVERIFIED; no provider/secrets/billing/hosting/Cloudflare/Supabase/Production configuration mutations.


## 2026-12-28 — Green compact New Chat styling follow-up

- Re-read pinned Acceptance Baseline commit `0d636f59ba8a79bbe011a4d68d4ba733fda3c646`; it remains immutable. Latest pre-change Issue #79 checkpoint: comment `8143275579`. Production base re-read directly from `gitops-v0.4-final`: `75df575bfed60c17c585be62b45507462f5b2846`.
- The owner-provided PID 248 live Runtime Identity report (2026-12-28 10:51 AST) binds the running checkout to this Production SHA and reports HOTFIX123 Release Identity PASS, Runtime Match=True, public runtime probe PASS and complete source bundle. The report is newer than the last Issue #79 comment and is supplied as owner evidence.
- Candidate branch `ux/green-compact-new-chat-20261228` is based exactly on Production SHA `75df575bfed60c17c585be62b45507462f5b2846`. It only changes the composer New Chat CSS and focused assertions: green default/hover/focus treatment and width 7.1rem (from 7.35rem), with 2.2rem height and label unchanged. The existing sidebar control, encrypted active-room pointer, independent-room action and five-second confirmation remain intact.
- Phone browser acceptance now asserts the computed green gradient, white text and 108–116px rendered width. Unit coverage asserts the green palette and new width. Exact-head CI and mobile workflow must validate the final PR head; do not merge or deploy on prior-head results.
- Open unrelated dependency PR #530 remains separate; no Streamlit dependency update is included. No overlapping open New Chat styling PR was found. No Auth/session, logout/recovery, encrypted persistence, RLS, history, Message→Request→Round, provider or dispatch code is in scope.
- Cloudflare account-wide state remains `PARTIAL_UNVERIFIED` per the latest checkpoint (2026-12-06); no new account, billing, usage, Free-tier or zero-charge evidence was collected. Strict $0 / no Paid fallback / no Local Engine continues.
- This branch has not been merged or deployed. No production, secret, permission, billing, Cloudflare, Supabase, Auth/RLS, hosting or data mutation was performed.


## 2026-12-28 — Compact composer delete-icon polish candidate

- Exact Production base: `d73c6d29cbbfead2b6dd1e406510c77bd2bb9f8f` on protected `gitops-v0.4-final`; the owner-supplied PID 246 Runtime Identity report confirms this same checkout, HOTFIX123 Release Identity PASS, Runtime Match=True, public runtime probe PASS and a complete source bundle.
- Candidate branch: `ux/compact-composer-trash-icon-20261228`. Scope is limited to the composer-only control `.st-key-council-composer-delete-voice-control`: replace the emoji glyph with a small white outline SVG trash-can, reduce the button to 2.2rem × 2.2rem, use a restrained red gradient, and remove box shadows, glow, hover lift and focus halo. The disabled-state background remains unchanged.
- The control's Streamlit key, callback, disabled condition, tooltip and deletion function `_stage_voice_transcript_removal(...)` are unchanged. Sidebar conversation deletion, typed message text, attachment selection, voice capture and Message→Request→Round behavior are not modified.
- Unit coverage asserts the scoped CSS and unchanged delete callback. The 390×844 mobile browser check asserts the rendered 16px SVG icon, compact 38px maximum bounds, and absence of box-shadow/outline. Exact-head CI and phone viewport acceptance are required before merge.
- This is candidate-only; no Production source, conversation data, Auth/session, RLS, Supabase, provider, secret, hosting, Cloudflare or billing settings were changed. Strict $0 / no Paid fallback / no Local Engine continues; Cloudflare account-wide status remains PARTIAL_UNVERIFIED.


### Regression-test expectation correction — 2026-12-28
- Initial exact-head AI Council CI run `52261264318` passed the continuity preflight and executed the full suite: 1,785 passed, 1 failed, 3 skipped. The sole failure was a legacy assertion in `tests/test_voice_preview_contract.py::test_inline_audio_input_is_outside_send_form_and_cached_before_submit` that hard-coded the former trash-button gradient, dimensions and emoji. The failing expectations were stale because the scoped icon styling intentionally changed; the deletion logic and widget contract were not failing.
- Updated that test to assert the new composer-only 2.2rem icon, SVG data URI and no-glow CSS while retaining the existing transcript deletion behavior checks. The exact updated PR head must pass the complete regression/package job and mobile browser acceptance before merge.

- A follow-up syntax validation found an escaping error in the refreshed test assertion itself (`tests/test_voice_preview_contract.py:77`); corrected the assertion to use a single-quoted Python literal around the SVG URL. This was a test-source syntax issue, not an application defect. The latest PR head and exact-head CI must be refreshed again before review/merge.


## 2026-12-28 — Composer trash now clears all unsent text (candidate)

- Exact Production base: `gitops-v0.4-final` at `3c71f91631249f7d43b1da3161c4fe86eef86a60`. The owner's in-app Runtime Identity report (PID 248; 2026-12-28 12:21 AST / 09:21 UTC) confirms the same `git_rev_parse_HEAD`, HOTFIX123 Release Identity PASS, Runtime Match=True, public runtime probe PASS, and complete HOTFIX164.30 source bundle. The report is preserved in Issue #79 comment `8145977637`.
- Root cause: the trash button was disabled unless voice transcript state existed; when clicked it only staged voice transcript removal. Typed manual text alone therefore could neither enable nor be cleared by the button.
- Candidate branch: `fix/composer-clear-all-text-20261228`. The control's action is now “مسح النص”, enabled when the textarea contains any text or active-chat unsent voice transcript state exists. Clicking it rotates a dedicated `composer_text_nonce` in the textarea widget key, forcing the textarea to remount empty. This clears manually typed text and any inserted voice transcript as one operation without sending the message.
- The separate `input_nonce` is unchanged by text clearing; attachment uploader, camera capture, send form and their widget keys are therefore preserved. Existing voice state is cleared only when present, using the existing `_stage_voice_transcript_removal(...)` path. The voice-specific accessible button label remains present only when voice cleanup is pending, preserving Android safe-refresh protection; otherwise its accessible label is simply “مسح النص”.
- Tests updated: source-level UI contract; nonce-isolation test proving only the textarea key rotates; existing voice cleanup behavior contract; Android safe-refresh label contract; and a real 390×844 Playwright interaction that types manual text, taps the trash icon, and asserts the textarea becomes empty without sending.
- No changes to provider dispatch, Message→Request→Round, saved history, New Chat, sending, attachment handling, Supabase/auth/session/encryption/recovery/RLS, conversation data, Cloudflare configuration, secrets, billing, hosting permissions or Android native permission flows. Strict $0 / no Paid fallback / no Local Engine remains. Cloudflare account-wide status is still PARTIAL_UNVERIFIED (last recorded report #48074721689 on 2026-12-08); no additional Cloudflare/account/billing query or change was performed.
- Exact-head AI Council CI, phone viewport/Auth, Voice and the usual guarded RLS/release checks must pass before merge. After merge, verify Production HEAD and obtain a fresh owner Runtime Identity for the exact merge SHA.


### PR #541 validation diagnostics — 2026-12-28
- First exact source-head AI Council CI #52267751443 reached 1,787 passed / 3 skipped / 2 failed. Both failures were stale source-contract expectations for the replaced trash-button key/voice-only label and for a dynamic accessible label passed through `clear_button_label`. No runtime, persistence, dispatch or security test failed. These test expectations were updated.
- The first PR-event preflight #52267896704 failed closed because the PR body had two noncanonical field labels. The body is being synchronized to the exact branch head with the required exact labels before the next final exact-head CI event.
- Diagnostic details and corrections are recorded in Issue #79 comment `8146051999`. Only test assertions and PR metadata were changed to address these failures; the application implementation remains the clear-all textarea behavior described above.


### Voice-browser contract refresh — 2026-12-28
- Voice browser run #52268214479 on the prior PR head correctly found two stale expected labels in `tests/browser/test_virtual_microphone.py` and the isolated native voice harness `tests/browser/voice_audio_smoke_app.py` still exposed the previous accessible name. These tests now target the conditional voice-pending name `🗑️ مسح النص · حذف التسجيلات والتفريغات`.
- The isolated transcript-delete harness `tests/browser/voice_composer_delete_smoke_app.py` now uses a dedicated text widget nonce; a single click performs the existing voice cleanup and remounts the textarea empty, removing both manual text and all inserted voice transcripts. It asserts no Council message was sent and that the clear control is disabled once empty.
- The Android safe-refresh marker in MainActivity remains unchanged and is still found in the conditional voice-pending label. Manual-only drafts use the simple accessible name `🗑️ مسح النص`.
- Issue #79 diagnostic/update comment: `8146051999` covers the preceding stale contract failures; this voice-browser update is recorded in the subsequent Issue #79 comment.


### Phone UI acceptance synchronization correction — 2026-12-28
- Phone run #52269266255 showed the new manual-text test asserted the button enabled immediately after a textarea fill, before the Streamlit rerun had updated its server-rendered disabled property. The browser test now confirms the typed text value and waits for the server-rendered button to become enabled before tapping it. This tests the real post-rerun state rather than a client/server timing race.
- The same phone run exposed a stale voice-recorder selector expecting the old voice-only accessible label; it now expects `🗑️ مسح النص · حذف التسجيلات والتفريغات` while an unsent voice preview is pending. Production code was not modified in this test-only correction.
- Issue #79 records this update in a new comment.


## 2026-12-28 — Always-available composer clear control (final root-cause correction)

- The phone viewport screenshot from run #52269686920 proved the textarea visibly held `resize-state-check` while the clear button remained disabled. Streamlit can keep typed textarea edits in browser state until a widget event synchronizes them with the server. A server-side disabled condition based on `typed_prompt` therefore cannot safely govern a button needed to clear an unsynchronized draft.
- The composer trash button is now always enabled. Pressing it rotates only `composer_text_nonce`, remounting the text area with an empty value. It does not depend on the server having received the current typed text. When the active chat has unsent voice state, the existing `_stage_voice_transcript_removal(...)` helper continues to clear that voice media/transcript state before the widget key rotates.
- Clicking the button clears manual text, inserted voice transcripts, or mixed content without sending a message. Empty-field clicks are harmless and keep the clear control available. Attachment uploader, camera, independent `input_nonce`, send form, send button and voice recorder keys remain unchanged.
- The phone browser test now types unsynchronized text, confirms the button is enabled, taps it, verifies an empty textarea, and verifies the button remains available on an empty field. The voice test harness verifies mixed manual text plus transcript content is fully cleared with no Council send.
- Prior AI Council CI #52269802375 passed 1,789 tests / 3 skipped with package SHA verification, but the later phone screenshot revealed the enablement gap. That run is diagnostic/superseded for this behavior. Voice #52269686943 and local RLS #52269687586 passed on the previous candidate, but exact-head revalidation is required after the latest main.py change.
- Root-cause correction is recorded in Issue #79 comment (new comment follows).



## 2026-12-28 — Immediate answer publication and fail-closed active restore (PR validation)

- Owner-reported live Runtime Identity proves Production HEAD `7a2779d5c0d3fe62a65197d0bf0f87a74c8e0f7b`, `git_rev_parse_HEAD`, HOTFIX123 Release Identity PASS, Runtime Match=True, public runtime probe PASS, and complete `hotfix164.30-deployment-source-attestation/v1` source bundle. Deployment identity is not the cause of the reported display behavior.
- The same owner report recorded `latest_saved_conversation_restore=ERROR` on the first authenticated app run. Inspection found the startup restore exception was reduced to one generic warning, while the app could keep running against a reconstructed empty active-chat shell. A matching encrypted active pointer could therefore be used by Send before its owner-scoped conversation presentation had been restored. The repair marks that exact active conversation as blocked after restore failure, disables Send for that room, and offers an exact owner-scoped retry. A partial/missing presentation is rejected when canonical Message/Request/Round history exists; an actual empty draft remains valid. A successful full History load clears the block only when it includes that same conversation.
- The Send layout previously rendered Request answer rooms before provider dispatch and then depended on the later full Streamlit rerun to publish the newly saved results. The repair places Request rooms in a replaceable `st.empty()` slot; after canonical request reconciliation, canonical hydration/index rebuild, commit, and the final persistence attempt, it replaces the slot with the latest Request-scoped answers in the same Send run. Existing conversation history remains visible on validation failures and read-only continuation; provider execution and one-Request/one-Round semantics are unchanged.
- New regression coverage exercises failed explicit active restore, exact same-conversation retry, rejection of partial presentation over canonical history, and same-run replacement of Request answer cards. CI and browser/Auth/RLS results remain pending on this candidate until exact-head workflows finish.
- Candidate branch: `fix/immediate-answer-render-and-active-restore-20261228`. Production remains unchanged at the verified HEAD above. No merge or deployment has been authorized for this candidate. No provider configuration/API use, paid fallback, Local Engine, secrets, Cloudflare controls, Supabase schema/RLS, billing, permissions, or production data were changed; project cost policy remains $0.

 
---

## 2026-12-29 continuity gate — Independent Auditor must not control Council execution

- Owner directive recorded in Issue #79 comment `8165723599`: preserve Reliability, Intelligence, Evidence, Performance, Security, and Android Usability; Independent Audit is a non-blocking sidecar, never a participant/Chairman gate.
- Production source base: `792154d4e8e918ba7f4dfe392db8d98675fa6bfc`. Immutable baseline commit/blob unchanged: `0d636f59ba8a79bbe011a4d68d4ba733fda3c646` / `0c2958a4c6886a5a169c68c131cd087067b50284`.
- Candidate branch `fix/independent-auditor-post-request-isolation-20261229` is isolated and not Production. It removes synchronous audit and Crossref from the orchestrator, removes Auditor input/instructions from the Chairman prompt, and schedules best-effort audit only after final completed-request save/render.
- Auditor failure/timeout/slow execution/malformed output/capacity deferral may change only the sidecar status. It must not change Request/Round terminal state, provider dispatch, Chairman call count, participant bytes/hashes, visible answers or persistence state.
- The worker is bounded to one executor thread and at most four queued/active audits. No provider/model/API call is added. Crossref metadata lookup stays user-opt-in and is run only in the sidecar.
- Auditor report is currently process-local and not durable over service restart. This is intentional to avoid unsafe stale whole-conversation writes. Do not call it a persisted report. Durable artifact storage requires a separately reviewed concurrency-safe owner-scoped write path and RLS tests.
- Before merge: inspect final diff; require exact-head full CI/release ZIP+SHA, applicable RLS/Auth/session restore/mobile/voice gates, no open review threads, and post-merge exact Production HEAD plus owner Runtime Identity for that SHA. No production merge/deploy until each gate is proven.


---

## 2026-12-30 — Owner-directed Cloudflare normal five-model cascade correction

### Owner clarification rule
- The owner requires that, before introducing any new idea, design, UI, feature, workflow or scope not expressly stated, the assistant must ask what the owner means and wait for clarification. Do not infer intent or independently invent an alternate solution. Apply already-clear explicit instructions without asking the same question again. This rule is recorded in personal memory and Issue #79 comment `8201860820`.

### Scope and correction
- Owner-confirmed request: remove the standalone Cloudflare comparison concept introduced by PR #549, including its separate comparison button/prompt, runner, renderer, adapter/helper, diagnostic constants/allowlist, comparison-only tests and comparison specification. Do not roll back unrelated changes from PR #549 or any earlier production commits.
- Restore Cloudflare Workers AI to the existing normal Council participant path using one ordered candidate list:
  1. Gemma 4 — `@cf/google/gemma-4-26b-a4b-it`
  2. GPT-OSS 120B — `@cf/openai/gpt-oss-120b`
  3. Qwen 3.8 27B — `@cf/qwen/qwen3.8-27b`
  4. IBM Granite 4.0 H-Micro — `@cf/ibm-granite/granite-4.0-h-micro`
  5. GLM-4.7-Flash — `@cf/zai-org/glm-4.7-flash`
- Use the existing Message→Request→Round participant dispatch and save/render path. Invoke candidates one at a time and stop at first valid success. Cloudflare advances only when the internal error is explicitly `model_not_found_or_invalid` and the public classification is `MODEL_UNAVAILABLE`. Quota/rate/busy/capacity, paid-plan/billing, authentication/permission, timeout/deadline, network/transport, generic API, configuration, generic HTTP 404 and every other error stop the Cloudflare cascade. No same-model transport retry; the existing transport retry budget remains zero.
- The returned response identity remains checked against the requested candidate. The normal participant result displays and persists the provider-reported/executed model ID. Gemini and all other provider cascade policies are unchanged.

### Governance and safety boundary
- Immutable Acceptance Baseline remains commit `0d636f59ba8a79bbe011a4d68d4ba733fda3c646` / blob `0c2958a4c6886a5a169c68c131cd087067b50284`; do not edit or re-anchor it.
- Starting Production HEAD for this correction: `e5f18377141dc7d9f98b09af427d66099136a137`. Isolated correction branch: `fix/cloudflare-normal-five-model-cascade-20261230`. No production merge or deployment is claimed at this checkpoint.
- PR #549's post-merge Runtime Identity run #52611506709 ended FAILURE `RUNTIME_PROBE_CODE_BLOCK_TIMEOUT`; an exact live Runtime Match/source-bundle match is not proven. Keep this failure visible; do not relabel it as deployment PASS.
- Cloudflare account evidence remains the existing 2026-12-06 read-only snapshot. No new account-wide billing/usage assertion is made. The Free-plan confirmation is an owner attestation, not independent live billing verification.
- Strict $0: no provider inference was run for this correction. No secrets, credentials, Cloudflare account/plan/billing/permissions, Worker deployment/settings, hosting controls, Supabase/Auth/RLS/schema, or production data were changed. Keep Workers Free fail-closed; no Paid fallback, Local Engine, or quota bypass.
- New regression coverage is scoped to ordered normal dispatch, one-at-a-time fallback only for the model-specific unavailable classification, stop behavior for all other failures, exact provider-reported identity, standard Cloudflare payload and absence of standalone comparison UI/path. Exact-head CI/review gates are pending until the PR is opened.


---

## 2026-12-30 — Owner-approved explicit participant selection and opt-in Chairman

- Owner approval recorded in Issue #79 comment `8203656585`; this implementation is limited to the three approved behaviors.
- Production base is `a921bf7129c39fbde68f19313a7bfc27b177b1bc`; candidate branch is `fix/explicit-participant-selection-opt-in-chairman-20261230`. Production remains unchanged while this PR is validated.
- The participant multiselect now defaults to an empty selection. Every message requires explicit provider selection; the existing explicit “save without AI” path remains available. The widget key was versioned to `v3` to prevent an already-open browser session from reusing prior auto-selected provider state.
- Chairman synthesis is now off by default. It runs only after the owner checks its option. Gemini remains the preferred eligible Chairman engine when it is distinct from the selected participant seats. The Chairman checkbox and provider selector keys were versioned to `v4` to clear prior default-on state.
- Internal `NOT_SELECTED / OPERATOR_DID_NOT_SELECT_PROVIDER` rows remain in the request ledger for accurate execution accounting. They are excluded from participant answer projection and from user-facing result/attempt cards, rather than rendered as generic provider failures.
- Added regression coverage for empty participant defaults, Chairman opt-in, strict selected-seat answer projection, and suppression of `NOT_SELECTED` result/telemetry cards.
- Message→Request→Round persistence, one-round behavior, provider cascade rules, Gemini Chairman eligibility, existing audit ledgers, and Android composer behavior remain unchanged.
- No provider inference was run. No secrets, credentials, billing, Cloudflare account/plan/settings, permissions, hosting controls, Auth/RLS, schema or production data were changed. Strict $0 remains mandatory.
- The owner’s ask-before-unrequested-scope rule remains active: no unrelated idea, UI, workflow, diagnostic or feature may be introduced without asking and waiting for clarification.


---

## 2026-12-30 — PR #555 canonical Request answer projection regression

### Authority and exact production base
- Immutable Acceptance Baseline re-read at commit `0d636f59ba8a79bbe011a4d68d4ba733fda3c646`; pinned blob remains `0c2958a4c6886a5a169c68c131cd087067b50284`. Do not modify or re-anchor it.
- Protected Production branch read directly from GitHub: `gitops-v0.4-final` = `ee29a6edeb9553cafbf7461cf9ba51279a9c9770`. Owner Runtime Identity for this exact SHA reports HOTFIX123 PASS, Runtime Match=True, complete source bundle, V26.3 authoritative persistence and Message→Request→Round chain preserved.
- Latest incident checkpoint and PR scope were recorded in Issue #79 comment #8209716856; preflight audit and blocked CI disposition were recorded in comment #8209814714.

### Root cause evidence and narrow candidate
- Request `101ce674e2de430ab63af260fe732b8d` (conversation `64d7424313b349cab33507654c3b85f0`) is canonical `COMPLETED`. Groq Cloud and Cloudflare Workers AI are both selected and each has a saved `SUCCESS` result with full content in both canonical `requests` and the `_streamlit_state.request_records` projection. UI showed `UNKNOWN` plus the no-result message under both cards. This localizes the observed defect to visible-room projection/reconciliation.
- PR #555 source candidate `44b3d061dc275408bf1a6a836b003dc58467cb6d` adds an exact canonical Request fallback to `_latest_seat_execution_result` and a presentation-only merge of terminal state, selected seats and missing result rows in `_render_agent_rooms`. Added focused regression test asserts that both saved Groq and Cloudflare answers are restored from canonical rows while the session projection is stale.
- No provider calls/inference, model or dispatch changes, ordering, prompt/budget/timeout change, Chairman/Auditor change, Auth/RLS/schema or production data mutation, secrets/billing/Cloudflare/hosting permission action. Strict $0 maintained.

### Exact-head gate disposition at first run
- PR #555 is OPEN against exact base Production SHA `ee29a6edeb9553cafbf7461cf9ba51279a9c9770`; application candidate head at first run `44b3d061dc275408bf1a6a836b003dc58467cb6d`.
- Reviews: none; inline review threads: none. Open PR inventory and related closed answer-visibility experiments reviewed; no overlapping open answer-projection implementation identified.
- AI Council CI #52678109218 failed at step `Enforce mandatory AI Council continuity preflight`, because the PR body did not contain marker `<!-- AI_COUNCIL_CONTINUITY_GATE:v1 -->` or its required fields. The regression/package and release ZIP/SHA steps were SKIPPED. This is a governance-metadata blocker, not a passing code test and not a product-code failure.
- Runtime Identity shell workflow #52678109073 PASS; its production-vs-PR runtime SHA comparison was SKIPPED because PR #555 was unmerged. Supabase RLS #52678109168 PASS. Voice #52678109116 PASS. Mobile/Auth #52678109083 had authenticated login/encrypted restore/account switching PASS while the phone viewport job was still IN_PROGRESS at the recorded checkpoint.
- Next step: fill the mandatory PR description fields with the immutable baseline hashes, latest Issue #79 comment, directly verified Production base SHA, inspected review/PR/runtime/cost invariants, exact final PR head, and post-merge identity requirement. The CI workflow triggers on PR `edited`; require a fresh run on final exact PR head. Re-run/confirm mobile exact-head acceptance. Merge remains blocked until all required gates pass.


### PR #555 follow-up — display projection must be non-mutating
- Source review caught shallow copies in the first candidate merge: nested `results` lists could alias the active/canonical Request and be changed by the view merge. This was fixed before merge: `_render_agent_rooms` now deep-copies live Request rows and canonical-only rows before reconciling terminal state, selected seats and result rows.
- Added `test_render_agent_rooms_recovers_canonical_answers_without_mutating_source_records`: stale live projection + canonical COMPLETED with both saved provider answers; verifies both selected answer rooms are rendered and the original active/canonical chat remains unchanged.
- Source follow-up commit: `e01aa8d504d2f7c8cc7055805b2aebc71022b2a7`; regression-test commit/final code head before continuity-document refresh: `c2fbf645bf1c89f6e506ff72638045e3880dccde`.
- This amendment preserves the exact scope: read-only UI projection only; no provider inference/dispatch, request replay, Message/Request/Round mutation, model/order/prompt/budget/timeout/Chairman/Auditor change, secret/billing/Cloudflare/Auth/RLS/schema/production data change. Strict $0 remains in force.
- Exact final-head CI, Mobile, Voice, RLS and Runtime Identity acceptance must be freshly confirmed after the documentation and PR-body head fields are synchronized. Do not merge on stale candidate runs.

---

## 2026-12-30 — Auth session preservation after transient Supabase failures (candidate)

- Immutable Acceptance Baseline remains pinned at commit `0d636f59ba8a79bbe011a4d68d4ba733fda3c646`, blob `0c2958a4c6886a5a169c68c131cd087067b50284`; no re-anchor or edit.
- PR #557 was based on `39efb4217e2f22923a79e0c4427de94ac175cace`; its merge commit is `3fe14c07c98118a7ceea961b32391553cfda4e3f` on protected `gitops-v0.4-final`. Latest owner incident report/source audit: Issue #79 comment #8213586237.
- Confirmed source defect: transport/network errors were wrapped as the same exception type as rejected Auth credentials, and the restore gate cleared the encrypted browser session for either. A timeout, rate limit, or Auth server 5xx could therefore erase a recoverable login envelope.
- Candidate branch `fix/preserve-auth-session-on-transient-supabase-errors-20261230` separates retryable Auth transport/service failures from explicit credential/session rejection. Transient errors keep the browser envelope intact and show a manual retry. A rotated token pair whose subsequent /user validation fails transiently is re-sealed with `verified_at=0`; app access remains blocked until the same owner is confirmed by Auth.
- Explicit invalid-grant/401, owner identity mismatch and malformed/tampered local envelopes remain fail-closed. No unverified token is accepted as authenticated, and no ambiguous refresh POST is replayed automatically.
- No live login, token refresh, password reset, service mutation, secret/config change, Auth settings, RLS/schema/data, Cloudflare, or provider inference occurred. No paid API or quota was used; strict $0 maintained.
- Exact-head regression and release ZIP/SHA, Mobile/Auth, Voice, applicable RLS, merge review and post-merge Runtime Identity are required. PR #557 is merged at 3fe14c07c98118a7ceea961b32391553cfda4e3f. Live Runtime Identity for the owner-confirmed MGB hostname remains unproven.


---

## 2026-12-30 — Owner Runtime Identity PASS on MGB; explain missing sidebar email; PR #556 and Android root-cause reconciliation

### Authoritative production runtime evidence (owner-supplied in-app report)

- Owner supplied a fresh live Runtime Identity report for the exact protected Production checkout `gitops-v0.4-final` commit `8b258146f3d18667f7886117a9414b554aca71ec`.
- `observed_git_commit_from_git=true`; `observed_git_commit_source=git_rev_parse_HEAD`; `observed_git_commit_sha=8b258146f3d18667f7886117a9414b554aca71ec`; displayed runtime commit agrees; `Runtime Match=True`.
- HOTFIX123 Release Identity Gate = PASS; frozen provider = `V22.1-HOTFIX123.2-SINGLE-REQUEST-DETERMINISM-LIVE-CASCADE`.
- V26.3 authoritative conversation persistence and Message→Request→Round chain are reported present; HOTFIX145 core preserved.
- Runtime UI revision = `council-main-room-v4-20261216`.
- Source-bundle contract = `hotfix164.30-deployment-source-attestation/v1`; `source_bundle_complete=true`; source bundle SHA-256 = `df8cde8f51fc0223ac7deb9fa1447a4c9345e02a3b7a40ee4bbbf69edb5e37d3`.
- Public runtime probe = PASS and matches runtime attestation; public module SHA-256 = `a990f2af935c31556598c39d0838def90b4bbdd43e918ddf392bf6e54baf8e29`; public-probe source-bundle SHA-256 = `b089e9d5133353f41d58ac1155614db23119124c9bfad03dec94a68d064069a0`.
- Linux process start = 2026-12-30 09:36:17 UTC / 12:36:17 AST, PID 247. Main import completed at 09:36:26.042 UTC. The first owner browser script entry in the provided metrics is 14:59:30.870 UTC; `startup_module_ready_to_run_app_seconds=19384.818` measures the elapsed idle interval from module-ready to that first script execution, not the page's browser loading duration. A normal room script completed in 0.0566 seconds in run 1; browser first-contentful-paint was 3400 ms and the composer was visible at about 5454 ms. Do not interpret the 5h23m elapsed field as a 5h23m page load.

### Sidebar email absence — source-proven explanation; no account deletion

- The same owner report records `supabase_auth_configuration=DISABLED` and `supabase_auth_gate=ALLOWED`. This means the current Streamlit process did not activate Supabase Auth; the normal Council UI was allowed to continue without the Supabase login gate.
- Source: `supabase_streamlit_auth.py:get_supabase_config()` reads `SUPABASE_AUTH_ENABLED` and treats only `1/true/yes/on` as enabled. `is_supabase_auth_active()` additionally requires the Supabase URL, publishable key, and a verified Auth session object.
- Source: `main.py:_render_sidebar()` displays `🔐 الحساب: ...` and the Supabase logout button only inside `if is_supabase_auth_active(st)`. The email is read from the active Auth session; it is not a hard-coded label or a separate account record.
- Therefore the missing sidebar email/logout is explained by the current Auth configuration/session state, not deletion of the user account. The report does not reveal the actual secret value; it is only safe to conclude that the Auth enable flag was not effective in this runtime (e.g. disabled/unset). Do not expose, log, or guess secret values.
- `docs/SUPABASE_AUTH_ROLLOUT.md` explicitly states Auth is opt-in, defaults `SUPABASE_AUTH_ENABLED` to false, and should only be enabled after the live two-account Auth/PostgREST acceptance gate. `.streamlit/secrets.toml.example` likewise documents the flag as disabled by default.
- The same third return value from `get_supabase_config()` is used as `storage_enabled` by the canonical conversation checkpoint path. When false, the code returns before creating the owner-bound Supabase repository; account-scoped durable conversation loading/saving is therefore not active in that process. Session-only UI use is distinct from durable cloud persistence.
- Existing Supabase account and conversation records were not deleted by PR #556, PR #557, or PR #558. The earlier read-only account check found the existing account/email confirmed; no account-delete, password reset, Auth setting mutation, RLS/schema/data mutation, or secret modification was performed in this recovery.
- Exact reason why the live MGB app's Auth enable setting is currently ineffective is NOT_PROVEN from the runtime report. The connected GitHub tools do not expose Streamlit Secrets values; do not infer that a secret was removed. Do not change Secrets or enable Auth until the app's current Streamlit configuration and required live Auth/PostgREST gate are verified and the owner explicitly authorizes that change.
- Importance: the sidebar email and logout control are indicators/actions for the authenticated account. Active Supabase Auth is also required for owner-bound cloud history/storage and RLS context. Their absence does not prove data deletion, but means this process is not currently using the authenticated durable-storage path.

### PR #556 causal analysis

- PR #556 (#556, merge SHA `39efb4217e2f22923a79e0c4427de94ac175cace`) introduced parallel participant execution and progressive Chairman/Gemini Interactions supervision. It changed orchestration/Chairman code in `main.py`, `council_chairman.py`, and added `chairman_interactions.py` / `progressive_chairman.py` plus related tests and acceptance documentation.
- Exact PR #556 changed-file inventory was nine files. It did not change `supabase_auth.py`, `supabase_streamlit_auth.py`, the browser session bridge, the Android `MainActivity.java`, Auth/redirect settings, Streamlit Secrets, RLS/schema, or user account/conversation data. Unified PR diff inspection found no Auth-session/config/clear-session code hunks.
- Thus PR #556 did not directly delete the email, revoke the account, clear Auth storage, or change Android's native host. Its deployment/restart may have coincided with re-execution of an existing session-restore path, but the precise Auth response during the owner's incident is NOT_PROVEN because no dedicated Auth log stream was available. Preserve this distinction: temporal association is not proof of direct causation.
- The separate pre-existing Auth defect was independently identified: transport/network errors could be normalized as `SupabaseAuthError`, then treated by the restore gate as definitive credential rejection, clearing the encrypted browser session envelope. PR #557 added `SupabaseAuthTransientError` handling so transient service/network failures preserve the session; explicit invalid credentials/owner mismatch/tampered envelope remain fail-closed. PR #557 remains in Production.
- The actual Android mobile-host mismatch was independently proven: the pre-PR #558 Android `MainActivity.java` loaded the qmq Streamlit host, while the owner-confirmed host is exactly `https://free-chat-app-mgbqhrgxmuryjfk2dwxgkv.streamlit.app/`. PR #556 did not touch Android source. This hard-coded host mismatch explains why the installed Android 1.0.42 could open the wrong Streamlit app/access boundary; it is distinct from the missing sidebar email/Auth configuration.

### PR #558 rollback and Android release outcome

- PR #558 was squash-merged into protected Production as `8b258146f3d18667f7886117a9414b554aca71ec`. It removes the complete PR #556 execution/progressive-Chairman delta, retains PR #557's Auth transient-session fix, and changes Android 7+ native WebView/probes to the exact owner-confirmed MGB origin. Android 6 compatibility Worker path is unchanged.
- Android version 1.0.43 / versionCode 43 was built on the protected Production commit using the persistent owner signing key. The owner certificate check passed; APK was non-debuggable, zipaligned, checksum-verified, and the Android 15 emulator successfully upgraded from 1.0.42 and launched the app.
- Immutable GitHub Release `android-v1.0.43` (release ID 504072769) was published successfully: https://github.com/Mamoussa1966/free-chat-app/releases/tag/android-v1.0.43
- APK: https://github.com/Mamoussa1966/free-chat-app/releases/download/android-v1.0.43/app-debug.apk
- APK SHA-256: `62a43d49c7a8a2b7fcb7495aab3cd658673ee208fa50ed611fb91e795956bc`.
- Historical anonymous post-merge Runtime Identity workflow #52772217333 failed with `RUNTIME_PROBE_CODE_BLOCK_TIMEOUT` after 15 attempts despite health HTTP 200. Keep that workflow's failure as historical evidence. The newer owner in-app Runtime Identity above independently proves the exact Production SHA and complete source bundle; therefore current live Runtime Identity is now PASS, without rewriting the old CI result.
- No Cloudflare account/Worker/deployment, billing, paid provider/API, Local Engine, secrets, Auth settings, password/tokens, RLS/schema, account, or production conversation data were changed. Strict $0 / no Paid fallback remains.

### Required next handling

- Do not tell the owner that the account/email was deleted. The observed cause of the missing sidebar identity is the inactive Supabase Auth configuration/session path.
- Do not enable `SUPABASE_AUTH_ENABLED`, modify Streamlit/Supabase Secrets, or alter Auth redirects until the current MGB app configuration is inspected without disclosing secret values, the documented live two-account Auth/PostgREST acceptance gate is confirmed, and the owner explicitly authorizes configuration changes.
- If restoring the email/account indicator is requested, verify Auth enable flag + project URL + publishable key + session-encryption configuration in Streamlit Secrets (read/check only without exposing values), verify the correct existing Supabase project, then perform only the approved live acceptance/configuration steps. Do not create a duplicate account or delete/recreate existing identities.
 
---

## Owner-approved Chairman Decision Evidence Ledger — 2026-12-31

### Accepted objective
After the complete, saved final Chairman answer, display a separate collapsed section titled **"كيف بُني هذا الحكم؟"** with only:
1. Names of participants/sources the Chairman actually cited or relied upon in the saved structured result.
2. Verbatim original excerpts from those participants' saved responses, bound to the exact application-issued source ID and parser-validated source text; no paraphrasing or generated quotations.
3. Disagreements explicitly identified by the Chairman.
4. Limitations, uncertainties and open questions explicitly stated by the Chairman.

The section is read-only provenance and appears below the entire final answer. It must not modify, rewrite, regenerate, or append to the canonical Chairman answer. Unbound or ambiguous source references/quotes fail closed and are omitted or clearly marked unavailable. A quote proves only that the text appeared in the participant response, not that the claim or cited external source is true.

### Explicit owner non-goals
- The owner explicitly rejected participant follow-up/revision rounds. Do not add Chairman review requests, participant re-answering, peer-review revision passes, extra Rounds, retries, or a changed dispatch mode.
- Do not alter participant prompts/answers, concurrency, progressive Chairman execution, Chairman invocation count, provider/model selection, cascades, token/time budgets, or Message→Request→Round persistence.
- No new model/provider calls, external network lookups, Crossref, cost, quota use, paid APIs/fallback, or Local Engine.
- No DB schema/migration, secrets, billing, Auth/session, RLS, Cloudflare, account, or permission changes.
- Independent Auditor is retired from the live Request/answer-room path because it adds no value to this approved objective. Keep historical saved Auditor fields and legacy module/tests for compatibility; do not delete historical records or reinterpret Auditor output as the evidence ledger.

### Governance and implementation checkpoint
- Immutable Acceptance Baseline remains commit `0d636f59ba8a79bbe011a4d68d4ba733fda3c646`, blob `0c2958a4c6886a5a169c68c131cd087067b50284`; never edit or re-anchor it.
- Production `gitops-v0.4-final` remains `06bb0337ac1d06248b46454ff4a39eb08a646c18` at this checkpoint. No merge or deployment has occurred.
- The scope, non-goals and corrections are recorded in Issue #79 comments `#8263578154`, `#8263656638`, and `#8263692664`, PR #572, and `docs/AI_COUNCIL_DECISION_EVIDENCE_RECORD_2026-12-31.md`.
- PR #572's three later commits that introduced bounded Chairman review requests and a progressive participant review pass were removed from its branch because they violated the owner's prior rejection.
- The evidence ledger is reconstructed locally from the saved READY Chairman result; it lists only sources actually linked by the Chairman, original validated quotes, Chairman-stated disagreements, and Chairman-stated limitations/open questions. It is collapsed and placed after the complete final answer.
- Strict $0 / no paid fallback / no Local Engine remains mandatory. No secrets, providers, billing, Cloudflare, Auth/RLS, account, or persisted conversation data were changed.
- Merge remains blocked until the exact final PR head passes the mandatory continuity gate, full AI Council regression/release ZIP/SHA checks, Mobile/Auth, Voice and RLS gates, followed by direct Production HEAD verification and a fresh owner Runtime Identity matching the exact merge SHA and complete source bundle.


## Owner operating mandate and next-session guardrails — 2027-01-01

Before acting on the next request, preserve these separate workstreams and role boundaries:

- **External moderator in this ChatGPT conversation:** when the owner supplies AI Council participant answers, compare them, preserve exact attribution/quotes, produce an evidence-grounded synthesis for owner review, and distinguish participant claims, provider agreement, independently verified findings, and uncertainties. This is not the app's Chairman or an in-app API seat. Never imply automatic access to the Streamlit room or personal ChatGPT thread.
- **In-app Decision Evidence Ledger:** remains a read-only provenance section after the full Chairman answer. It is not independent factual validation and does not replace the external moderator. Independent Auditor remains retired from the live path; do not re-enable it or introduce participant review rounds/extra calls.
- **Google/OpenAI request:** destination is unresolved. Owner recollection says Google; pasted historical assistant text says OpenAI and describes remote-hosted Sign in with ChatGPT/plan-usage approval. The current read-only search of both connected Gmail accounts located no matching support case, acknowledgement, or outbound AI Council request. Do not merge Google AI Studio Free Tier into the OpenAI hosted-app approval track. Receipt is not approval; approval is not activation. Request original ticket/email/form evidence before any follow-up or implementation.
- **Performance priority:** keep room startup, saved History loading, and Runtime Identity generation/copy as three independent diagnostic paths. Instrument first, identify causality, change one isolated path at a time, and run only relevant regression plus mandatory gates. Preserve all conversation content/IDs/checksums, account scope/RLS, active-room restoration, auth/session behavior, Message→Request→Round, model outputs, Chairman behavior, voice and Send. No apparent speed improvement may be achieved by deleting/truncating data, bypassing authentication, skipping validation, or hiding features.
- **Delegation boundary:** the owner's create/merge/deploy delegation recorded for the performance objective applies to fixes necessary for those performance paths under the mandatory preflight and acceptance gates. It is not blanket permission for new provider integrations, OAuth, secrets, account/permission/billing changes, vendor communications, or scope expansion.
- **Production proof:** at this checkpoint protected Production and owner-supplied live Runtime Identity both match fa678fbf9a16b9b5ca81f70d7481ad070a439ef7; HOTFIX123 PASS, Runtime Match=True, source_bundle_complete=true, Public Runtime Probe PASS. Do not repeat green CI/identity checks without a real reason.

Full evidence and mailbox-search limitations are in AI_COUNCIL_OWNER_MODERATOR_AND_EXTERNAL_ACCESS_2027-01-01.md.

## Owner Runtime Identity and room-opening diagnostic update — 2027-01-01

- Protected Production `gitops-v0.4-final` = `1609413e93c9a81ddbdb5a66b40137b7dc6a36e9`. Owner in-app Runtime Identity (PID 244) reports the exact SHA via `git_rev_parse_HEAD`, HOTFIX123 PASS, Runtime Match=True, complete HOTFIX164.30 source bundle, Public Runtime Probe PASS and probe/attestation match true. The previously failed anonymous runtime workflow #53045401369 remains historical FAILURE; the later owner report is separate live proof for this same SHA.
- Owner report's browser telemetry: FCP 2,004 ms; app shell 2,430.3 ms; room title 5,265.6 ms; composer/Send 8,156.4 ms; native textarea DOM insertion 11,602.2 ms and visible at 11,610.6 ms (8.4 ms insertion-to-visible). Fourteen long tasks total 5,569 ms (max 714 ms); six overlapped the composer wait for 2,835 ms (max overlap 559 ms). Attribution to a responsible script/module is not yet established.
- Server telemetry: process→main import start 9.828 s; import duration 0.4016 s; module-ready→first app script 7.0406 s; process→first app script 17.278 s. First completed normal room script took 2.2875 s, including 1.9329 s in latest saved conversation restore. Later completed room scripts took 0.0675 s and 0.0863 s. Supabase recovery readiness and saved-session revalidation each reached about 1.13 s in this sequence. Do not generalize this single sample to every open.
- History was not opened in the supplied browser sample (`history_panel_status=NOT_RENDERED`, history load phase `DEFERRED`); no full History-load timings were captured. Runtime Identity panel generation and clipboard durations also remain unmeasured separately.
- Detailed event, measured fields, limitations and next diagnostic order: `docs/AI_COUNCIL_PERFORMANCE_DIAGNOSTIC_2027-01-01.md`.
- No application/source/config/data changes were made as a result of this report. Strict $0 and all existing history, ownership/RLS, session, Message→Request→Round, model, Chairman, voice and Send invariants remain.
- Immutable Acceptance Baseline unchanged: `0d636f59ba8a79bbe011a4d68d4ba733fda3c646` / blob `0c2958a4c6886a5a169c68c131cd087067b50284`.


## 2027-01-01 — Runtime diagnostics timing and History dependency audit candidate

- The owner authorized a single careful implementation run for (1) Runtime diagnostics build timing and browser rendering timing if needed, (2) a complete read-only dependency audit for saved History, and (3) preserving the Council room unchanged.
- Preflight re-read immutable Baseline commit/blob, latest Issue #79 comment, Production branch HEAD/protection/ruleset, open PR inventory/diffs, reviews/threads, exact Production CI runs, and recorded Runtime/Cloudflare evidence. Production at start: `01a9173ac16e11741f70e320890b01e2f49eee8b`; branch protected; active ruleset #25483477 requires `CI / regression-and-package`, resolved review threads, squash merge and linear history. Approval count is configured to zero.
- Candidate branch `perf/runtime-diagnostics-history-map-20270101` starts at exact Production SHA. This candidate measures `_build_runtime_diagnostics_payload()` and `build_public_runtime_identity()` without skipping source hashes or attestation checks, and records click-to-expander-open/copy-control-visible browser timings only after an explicit owner click. Browser observer is bounded to 30 seconds and exports only allowlisted numeric/status fields.
- Full saved-History dependency map is documented in `docs/AI_COUNCIL_HISTORY_DEPENDENCY_AUDIT_2027-01-01.md`. No history loading contract, `st.session_state.chats`, chat identity, records, checksums, ownership, RLS, Auth/session or voice-media behavior is changed.
- Council room UI, provider dispatch, participant prompts/results, Message→Request→Round, Chairman call count, independent Auditor isolation, Send, attachments and voice are outside the diff and remain unchanged.
- Candidate is not yet merged or deployed at this record point. Exact-head CI / ZIP-SHA, Mobile/Auth, Voice and RLS gates must pass before merge. Then verify protected Production HEAD and require the owner's fresh live Runtime Identity for the exact merge SHA. Strict $0; no paid APIs, Local Engine, secrets, billing, permissions, Cloudflare or production-data changes.

## 2027-01-01 — PR #576 owner timing evidence and residuals

- Production merge SHA and owner live Runtime Identity: `5b1c3b2bfb19e83bc690b70f2f95a1c1ec0b1da2`; branch protected; HOTFIX123 PASS, Runtime Match=True, complete HOTFIX164.30 source bundle, Public Runtime Probe PASS. Immutable Acceptance Baseline commit/blob remain unchanged.
- Runtime diagnostics report construction/full identity build is `17.3ms` (`build_public_runtime_identity()` `16.4ms`); identity validation PASS; integrity checks not skipped. Browser expander opens in `31.9ms`; new report copy control visible in `1.9629s`; clipboard remains unmeasured. Hash building is not the earlier ~15-second bottleneck.
- Saved History server load `12.428s` (ID list `1.7262s`, four snapshot batches `7.724s`, hydration `2.9742s`, merge `0.0004s`); visible list rendering in two post-rerun samples `58.6ms` and `75.4ms`. Full snapshots/validation/hydration are the expensive path. No summary-only History refactor is permitted without a separately designed full consumer/ownership/identity contract.
- One latest-saved restore ERROR occurred (`1.3335s` maximum); later statuses SKIPPED, therefore no restore PASS claim.
- Anonymous post-merge runtime workflow #53053749469 failed with `RUNTIME_PROBE_CODE_BLOCK_TIMEOUT` after 15 attempts despite health HTTP 200/ok. Owner authenticated in-app Runtime Identity is a separate exact-SHA PASS. Maintain both facts distinctly and do not convert the anonymous check to PASS.
- No Council room/provider/persistence/Auth/RLS/voice/Send or production data/config changes followed this report. Strict $0.
 
## 2027-01-01 — Startup module-to-runner handoff diagnostic candidate

- Mandatory preflight refreshed against immutable Acceptance Baseline commit/blob, newest Issue #79 comment `8263787509`, protected Production `f0147564c8f4b4885a132e54bd4a15bb973c3dc8`, 26-open-PR inventory, relevant PR diffs/reviews/threads, exact Production checks and active ruleset `25483477`.
- Owner PID 246 Runtime Identity matches Production exactly via `git_rev_parse_HEAD`; HOTFIX123 PASS; Runtime Match=True; complete HOTFIX164.30 source bundle; Public Runtime Probe PASS and matching attestation.
- Measured module-ready to first app-script entry is `44.1707s`, distinct from `0.3883s` module import and `0.011s` module definition. Existing source already times wall clock only; it does not explain whether the delay is CPU work, same-thread waiting or a runner/thread handoff.
- Isolated candidate `perf/startup-runner-handoff-diagnostics-20270101` adds measurement-only wall, same-thread CPU (only if same thread), process CPU and a boolean thread-match projection. No raw thread IDs, user data, conversation content, credentials, URLs, Auth/session data or browser storage are exported.
- Candidate leaves UI/room rendering, Auth/session/recovery, active conversation restoration, History, owner/checksum/RLS validation, Message→Request→Round, models/providers, Chairman, participant output, voice and Send unchanged. It performs no provider calls, DB writes or external requests.
- Exact final-head CI/release ZIP-SHA, Mobile/Auth, Voice and isolated RLS checks must pass before squash merge. After merge, independently verify Production HEAD and the owner’s live Runtime Identity for the exact merge SHA. No deployment/reboot or production setting change without the post-merge proof requirement.
- Immutable Acceptance Baseline remains `0d636f59ba8a79bbe011a4d68d4ba733fda3c646` / `0c2958a4c6886a5a169c68c131cd087067b50284`. Strict $0; no Paid API/fallback, Local Engine, secret, billing, permissions, Cloudflare, Auth/RLS or Supabase schema/data changes.


- First-run retention was explicitly reviewed because the observed initial session included AUTH_BLOCKED reruns before Runtime Attestation is built. The candidate now stores the metric in the existing startup telemetry report before the Auth gate, keeps it across reruns, and refuses to substitute a later run if initial evidence is absent. New regressions cover both cases.

 
## 2027-01-01 — Active-restore diagnostic classification gate

- Current protected Production base for this candidate: `03e8607c274aa0ac6a761a3402b55d39e3ef0732`. Owner PID 247 Runtime Identity matches this exact SHA; HOTFIX123 PASS, Runtime Match=True, complete source bundle and Public Runtime Probe PASS.
- One latest saved conversation restore failure remains unclassified in the owner report. Do not weaken owner-scoped repository loading, checksum/canonical validation, encrypted active pointer, exact retry, fail-closed Send block, or Auth recovery readiness to improve apparent startup speed.
- Candidate branch `perf/classify-active-restore-failure-20270101` adds only a fixed allowlisted exception category to existing startup telemetry. Raw exception strings, tracebacks, identifiers, user content, credentials and URLs are forbidden. Tests must prove the allowlist and no-message-leak behavior.
- Candidate is not merged. Mandatory exact-head regression/ZIP-SHA and relevant Mobile/Auth, Voice and RLS checks remain prerequisites. After any merge, independently verify Production HEAD and a fresh owner Runtime Identity for the exact merge SHA before a deployment claim.
- Strict $0, no Paid API/fallback, no Local Engine, no secret/billing/Cloudflare/permission/hosting/Auth/RLS/schema/data changes; immutable Acceptance Baseline is unchanged.

 
## 2027-01-01 — PR #579 verified live; restore classification handoff follow-up

- Protected Production `gitops-v0.4-final` HEAD: `f754e7ed290fae48dda733eed8b82cffa04035b9`. Owner PID 246 Runtime Identity independently reports the same SHA from `git_rev_parse_HEAD`; HOTFIX123 PASS, Runtime Match=True, complete source bundle, Public Runtime Probe PASS, and no integrity-check skip. Source bundle SHA-256: `161e2b641848d3eb020d878b3229efaa830efc6c6b1f4056fa2e9942d4bc5f30`.
- Merge-SHA core CI, HOTFIX164.15/.16/.17, Mobile and Voice are SUCCESS; PR #579 pre-merge exact-head full regression, ZIP/SHA, Auth login/encrypted restore/account switching and isolated RLS are SUCCESS.
- The anonymous public runtime workflow #53084276525 failed with `RUNTIME_PROBE_CODE_BLOCK_TIMEOUT` after 15 attempts and health HTTP 200. It did not prove a source mismatch; it returned runtime SHA/source bundle NOT_PROVEN. The owner-authenticated live Runtime Identity is the independent PASS for the exact Production SHA.
- Restore run 2 still recorded ERROR (`0.9051s`), then run 3 SKIPPED. The run-2 phase event lacks the classification introduced in PR #579; do not infer cause or mark restore PASS. Preserve the recovery readiness/Auth gate (`1.7642s`, ALLOWED), exact owner scope, encrypted active pointer, canonical validation/checksums and fail-closed Send behavior.
- Candidate branch `perf/return-restore-diagnostic-outcome-20270101` passes the fixed category through an explicit local output object to phase telemetry; this removes reliance on a transient SessionState key while preserving every restore outcome and side effect. Candidate is not merged; exact-head CI/full suite/ZIP SHA, Mobile/Auth, Voice and isolated RLS must pass before squash merge.
- Strict $0; no inference/provider call, production DB write, Auth/RLS/schema/data changes, secrets, Cloudflare, billing, permissions or hosting changes. Immutable Acceptance Baseline remains unchanged.


## PR #580 first CI attempt — test expectation correction — 2027-01-01

- First push CI run `#53086552216` completed the full regression attempt with `1,891 passed, 3 skipped, 1 failed`. The only failure was the source-order assertion `test_latest_restore_runs_after_first_room_title_but_before_sidebar_and_active_chat`, which still searched for the former direct restore-function call after the candidate intentionally routed it through `_restore_latest_saved_conversation_with_diagnostics()`.
- This was a stale test expectation, not an observed application/runtime regression. The follow-up commit changes only that source-level assertion to verify the wrapper remains between the room title and sidebar; the restore execution semantics remain unchanged. Exact-head CI must rerun on the corrected SHA; the failed attempt is retained, not relabelled PASS.
- No Production source, hosting, Auth/session, Supabase data, secrets, billing, Cloudflare or provider configuration was changed.
## 2027-01-01 — LoAF performance attribution guardrail

- Start from protected Production 15575676990921407bab95d47c5d490d4e73d91a; keep the immutable Acceptance Baseline unchanged.
- Optional LoAF observation is limited to 15 seconds and at most 64 script entries per frame. Only allowlisted numeric aggregates, invoker-type enums and execution-window relation enums can reach the copied report.
- Never read or emit script source URLs, function names, raw invoker strings, Window objects, prompts, conversation text, form values, URLs, cookies, browser storage or Auth/session information.
- LoAF is experimental/limited-availability and is not required for app operation. Preserve the existing Long Tasks telemetry and report UNSUPPORTED when feature detection fails.
- Coarse enum buckets do not identify an exact package/function or establish root cause. Do not implement a performance optimization until fresh owner telemetry identifies a repeatable, attributable cost centre.
- No change to Council execution, persistence, History, restore, Auth, Send, voice, providers, Chairman, Message->Request->Round, external services, billing or secrets.

## 2027-01-01 — Mobile acceptance guard for LoAF telemetry

- The mobile browser test now explicitly accepts and validates the additive LoAF nested record instead of treating the intentional new field as an unknown v5 top-level schema change.
- It verifies a strict nested allowlist and data types; unsupported LoAF browsers remain an accepted fallback. This is an acceptance-test correction only and does not change the Council runtime path.

## 2027-01-01 — LoAF telemetry monotonicity acceptance

- Runtime Diagnostics copies a later observation snapshot. LoAF counts and durations are expected to advance between the initial browser sample and clipboard copy while the 15-second observer is active.
- Acceptance compares monotonic counters and durations with only a 0.051 ms tolerance for one-decimal serialization; schema, field sets, callback/window enum keys and status-transition rules remain strict.


## 2027-01-01 — PR candidate: LoAF zero-renderStart telemetry correction

- Latest owner-supplied Runtime Identity confirms protected Production `567883c6ee46b7b0876e119e3bcf7b0bcdc3219b`, PID 247, HOTFIX123 PASS, Runtime Match=True, complete source bundle, Public Runtime Probe PASS and integrity checks not skipped.
- The current report records one LoAF script entry (874.4ms) of `module_script` type, but this enum does not identify its source file. No Streamlit dependency bump, custom widget substitution, or composer reordering is justified from this evidence.
- Source inspection found `renderStart === 0` was accepted as an ordinary timestamp. Per W3C, zero means that no rendering update occurred. The old code therefore mislabeled an absolute navigation-relative frame-end time as render duration. The isolated candidate corrects the zero sentinel and adds a targeted regression assertion.
- Branch `perf/fix-loaf-zero-renderstart-20270101` is based exactly on Production `567883c6ee46b7b0876e119e3bcf7b0bcdc3219b`. No production change has occurred at this checkpoint. Exact-head CI and applicable mobile browser acceptance must pass before merge.
- All functional invariants remain fixed: complete conversation records/checksums/ownership/RLS, encrypted active pointer, Auth/session recovery, restore, Message→Request→Round, participant answer bytes, one Chairman call, Send, attachments and Voice. No provider calls, paid API, Paid fallback, Local Engine, secrets, billing, Cloudflare, hosting, permissions, or database mutations.


## PR #583 first CI attempt — regression-assertion correction — 2027-01-01

- Exact PR-head AI Council CI run #53159353359 passed the continuity preflight and frozen HOTFIX164.30 identity contract, then ended FAILURE in the regression suite: `1,894 passed, 3 skipped, 1 failed`.
- The only failure was the newly added source regression assertion. It searched for the substring `render_phase_total_ms`, which also appears inside the valid field name `pre_render_phase_total_ms`. The application calculation itself was not the failing assertion; no runtime or functional regression was reported.
- The test is narrowed to reject only a call to `addDuration("render_phase_total_ms", ...)` inside the `renderStart === 0` branch. The first CI failure remains recorded and is not relabelled. A new exact-head CI run is required on the corrected commit.
- No production source, UI, Auth/session, restore, History, Send, Voice, provider, database, secrets, billing, Cloudflare, permission or hosting change was made to address this test-only failure.


## 2027-01-02 — PR #596 candidate: independent Auditor, single-pass Chairman, DeepSeek restored

- Immutable Acceptance Baseline remains commit `0d636f59ba8a79bbe011a4d68d4ba733fda3c646` / blob `0c2958a4c6886a5a169c68c131cd087067b50284`; it was not changed.
- Start Production HEAD on protected `gitops-v0.4-final`: `3c6df73c40be8ee0df2a0093f6226a4f3db28bda`. Owner-supplied authenticated Runtime Identity matched this exact SHA with HOTFIX123 PASS, Runtime Match=True and complete source bundle.
- Candidate branch: `fix/auditor-independent-chairman-single-pass-deepseek-restore-20270102`; PR #596 targets `gitops-v0.4-final`. PR head at this record: `640ff2aa7e216dac881bdaf531f96f14a4bff7fd`. No production merge/deployment is claimed.
- The normal background Request no longer starts a per-participant progressive Chairman sidecar. The final-round flow durably checkpoints participant results and calls the existing strict final Chairman path once. Chairman source eligibility/schema/validation/model cascade/budgets remain unchanged.
- Auditor remains an independent observer receiving sanitized deltas and durable participant-result checkpoints. Its status does not depend on two-source Chairman rules or Chairman success. It does not make AI/network calls or mutate participant answers. Durable restore from canonical RequestRecord and #592 reserved-round behavior remain present.
- DeepSeek dispatch was restored only as a separately owner-authorized, explicitly selected token-billed participant with the prior official Chat Completions transport, fixed ordered model allowlist and synchronous request path. It is not described as Free and is not an automatic fallback. No Secrets, stored keys, account settings, billing or payment method were changed. This is a narrow, explicit owner exception to the baseline's $0 default; all other non-Free seats remain blocked and no Paid fallback was introduced.
- Regression coverage added/restored for single-participant Auditor completion, DeepSeek owner-authorized allowlist/dispatch/synchronous behavior, and the single-final-Chairman orchestration contract.
- First exact PR-head CI run `53239259977` on `640ff2aa7e216dac881bdaf531f96f14a4bff7fd` failed in the mandatory continuity metadata preflight because six required field labels/values in the PR body did not match the gate's exact contract. Dependency installation, frozen HOTFIX164.30 verification, regression/package tests, ZIP/SHA and artifact upload were skipped. This is a metadata-gate failure, not a source-test result; no test PASS is claimed from this attempt.
- The PR body has been corrected to the exact mandatory continuity field names and values. A follow-up commit is being added to preserve the checkpoint in the Current State and Session Continuity Gate logs; a new exact-head CI run is required.
- PR #596 review inventory at this point: no review submissions and no unresolved inline review threads. Relevant open PR overlaps reviewed: #584 only browser composer timing tests, #585 composer/mobile/voice, #588 docs-only. Cloudflare G9 remains CLOSED — PASS WITH RECORDED RESIDUALS; no Cloudflare work is part of this candidate.
- No Auth/session/recovery, Supabase RLS/schema/data, Message→Request→Round identity, Bridge contract, participant prompt/answer bytes, other-provider selection/cascade/retries/budgets, secrets, billing settings, GitHub permissions or hosting changes are intended.


## 2027-01-02 — Owner-authorized Chairman single-participant unlock candidate

- Immutable Acceptance Baseline remains commit `0d636f59ba8a79bbe011a4d68d4ba733fda3c646`, blob `0c2958a4c6886a5a169c68c131cd087067b50284`; do not modify or re-anchor it.
- Latest Issue #79 checkpoint reviewed before this candidate: comment `8297518084` (PR #596 merge and runtime evidence).
- Candidate branch `fix/chairman-single-participant-unlock-20270102` starts from exact protected Production SHA `b4e2b2321fe3c02a0fbf00a40ff67d9d020f6bf8`; current candidate head after source/test edits: `8417a57650872f22a11eba25e7c78009ba7d097f`.
- Root cause confirmed in the live source: Chairman was disabled in the UI unless at least two participants were selected; the eligible Chairman engine list was also hidden until two were selected; the prompt builder and provider JSON schema independently rejected fewer than two usable sources.
- Candidate removes only that artificial two-participant minimum. Chairman remains explicitly opt-in and must use a distinct, currently eligible engine. One selected participant is sufficient; with one source, Chairman must summarize/assess that source and must not invent comparison, consensus, or disagreement. Consensus/disagreement claims still require at least two issued source IDs.
- Existing structured output, source-ID/quote provenance, model identity, generation completion, zero-cost provider eligibility, one-final-Chairman-call, Request/Round persistence, participant answer immutability, and Auditor independence remain unchanged. No Auditor constraints or acceptance gates were added.
- DeepSeek remains a separately owner-authorized token-billed participant, not Free and not a fallback. No provider API call, secret, billing, quota, Cloudflare, Auth/RLS, hosting, permission, or production setting was changed.
- Focused regression coverage adds one-participant prompt/schema/parser, UI eligibility, and live-smoke preflight/acceptance cases. Exact-head CI and required checks are pending; no Production merge or deployment is claimed.


## 2027-01-02 — Owner-authorized Chairman dynamic engine pool and same-provider role separation

- Immutable Acceptance Baseline remains commit `0d636f59ba8a79bbe011a4d68d4ba733fda3c646`, blob `0c2958a4c6886a5a169c68c131cd087067b50284`; it is unchanged.
- Latest Issue #79 checkpoint reviewed before this candidate: comment `8298205491`, recording PR #597 merge and the residual Chairman provider-overlap/Gemini-only restrictions.
- Owner supplied a fresh in-app Runtime Identity for Production SHA `c885ae14996d01e0f1b9ac7150938868e5bbd7b1`: source `git_rev_parse_HEAD`, branch `gitops-v0.4-final`, PID 247, HOTFIX123 Release Identity Gate PASS, Runtime Match=True, public probe PASS, complete source bundle, and V26.3/HOTFIX145 preserved.
- The anonymous browser-only Runtime Identity workflow #53243776492 ended FAILURE with `RUNTIME_PROBE_CODE_BLOCK_TIMEOUT` after 15 attempts while app health returned HTTP 200. This did not override or contradict the owner's authenticated in-app identity; no live probe, login, prompt submission, Send action, or provider inference was performed by that workflow.
- Candidate branch `fix/chairman-dynamic-engine-overlap-20270102` is based exactly on Production SHA `c885ae14996d01e0f1b9ac7150938868e5bbd7b1`. Candidate source changes are limited to Chairman engine capability registration, candidate selection, overlap dispatch/preflight, UI help/selection text, historical failure guidance, focused tests and continuity documentation.
- Chairman menu is generated from the live eligible provider-seat collection and registered strict-JSON-schema adapter/model capabilities. Gemini is the default selection only, not the only available engine. Current verified candidates remain limited to engines with a tested schema adapter and current zero-cost dispatch eligibility; unsupported Cloudflare structured output and separately billable DeepSeek Chairman calls are not enabled. Future engines can join by registering their adapter kind, schema mode and model allowlist, without changing the UI selection algorithm.
- The selected Chairman engine may also be a participant in the same Request. Its participant invocation and Chairman synthesis invocation remain separate role calls: exactly one participant dispatch per selected participant and exactly one Chairman dispatch, with no participant re-dispatch for synthesis. Participant prompt/answer bytes, cascade policy, budgets, timeouts, no-paid-fallback policy, durable Request/Round persistence and Chairman opt-in remain unchanged.
- Auditor implementation, prompts, side-channel timing, validation, completion state and acceptance gates are unchanged. No additional Auditor experiments or strict Auditor tests are introduced.
- Focused tests now cover dynamic eligible-engine enumeration, future adapter registration, same-provider Chairman invocation count of one, and overlap acceptance in live preflight. Exact-head CI and applicable checks are pending; no Production merge or deployment is claimed.
- No provider API calls, live Chairman request, DeepSeek paid request, secrets, billing, Cloudflare, Auth/RLS, user data, GitHub permissions or hosting settings were changed.


### PR #598 continuity-preflight correction — 2027-01-02

- The first PR #598 pull-request CI run `#53296399965` stopped in `verify_ai_council_continuity_gate.py` before dependencies, regression tests or release packaging. The only failures were two metadata fields that contained explanatory suffixes instead of the exact required value `YES`.
- The PR description was corrected so both fields contain exactly `YES`; the explanatory runtime-workflow and Cloudflare G9 context was moved to a separate paragraph. No source or test file was changed to address this metadata-only failure.
- Preserve run `#53296399965` as a continuity-gate FAILURE, not a source-test result. A fresh pull-request event on the corrected exact head is required before any code-test result can be claimed.
- The separate push-triggered AI Council CI run is tracked independently; do not treat it as a substitute for the pull-request continuity gate.


### PR #598 first source-regression run — stale assertions corrected — 2027-01-02

- After the continuity metadata correction, exact PR-head AI Council CI run `#53296525825` passed the continuity gate and executed the full suite: `1,922 passed, 3 skipped, 3 failed`.
- All three failures were stale source assertions in `tests/test_council_chairman.py`: one still expected the former helper body inline, one expected the removed Gemini-only UI warning, and one expected the old provider-specific schema-mode label. No runtime exception, provider call, Auditor test failure, persistence failure or package-integrity failure was reported.
- The three assertions were updated to match the new generic candidate helper and registered schema contract. No application source was changed in response to this test run.
- Preserve run `#53296525825` as a FAILURE with 1,922/3/3; a fresh exact-head CI run is required. Do not relabel this attempt as PASS.


### PR #598 second source-regression run — single-pass help-text assertion corrected — 2027-01-02

- Exact PR-head AI Council CI run `#53296689991` passed the continuity gate and completed the full suite with `1,924 passed, 3 skipped, 1 failed`.
- The only failure was a source assertion requiring the existing explicit UI statement that there is no second review round. The implementation already preserved the single-pass flow; the revised help text had omitted that explanatory phrase while describing separate participant and Chairman calls.
- The Chairman help text now explicitly states that there is no second review round, no participant re-dispatch, no automatic provider switch and no paid fallback. This is a wording-only source correction; the execution path is unchanged.
- Preserve run `#53296689991` as FAILURE with 1,924/3/1. A fresh exact-head CI run is required.


### PR #599 mobile browser acceptance — help-copy fixture synchronized — 2027-01-02

- Exact-head core CI run `#53296938928` passed continuity, frozen release identity, full regression suite (`1,925 passed / 3 skipped`), release ZIP/SHA verification and artifact upload.
- Voice virtual-microphone browser acceptance run `#53296938987` passed.
- The mobile browser workflow `#53296939013` failed only because its expected help-text fixture still contained the removed distinct-provider/Gemini-era wording. The actual page rendered the new approved wording correctly; the browser failure was an outdated test expectation, not a layout or runtime defect.
- The browser fixture was updated to expect the new same-provider role-separation copy. No production UI layout, provider dispatch or runtime source was changed for this fixture failure.
- RLS and Auth/account-switching workflows remain tracked separately; exact-head acceptance is not closed until all required applicable checks complete.


## 2027-01-02 — Owner follow-up: every eligible participant transport may also chair, independent role budgets

- Owner supplied fresh authenticated in-app Runtime Identity for exact Production `gitops-v0.4-final` SHA `8e6cf53ac3145ab442a1dfe47d46370a5fb45daf`: source `git_rev_parse_HEAD`, HOTFIX123 Release Identity Gate PASS, Runtime Match=True, public runtime probe PASS, complete HOTFIX164.30 source bundle, V26.3 and HOTFIX145 preserved; PID 244, process start 2027-01-02 15:46:20 AST.
- Latest owner checkpoint in Issue #79 before this branch: comment `8306874321`; Production base was independently confirmed at `8e6cf53ac3145ab442a1dfe47d46370a5fb45daf`. PR #600 remains merged; no later open Production PR was present at preflight.
- PR #600's dynamic pool still registered only Gemini, Groq/Chat Completions and Cloudflare; DeepSeek had been intentionally left out of the Chairman transport registry. This follow-up makes the Chairman choice derive from every currently eligible, configured provider seat whose transport has a registered output adapter.
- Registered current participant transport contracts:
  - Gemini native JSON Schema.
  - Chat Completions (including Groq and compatible eligible seats) strict JSON Schema.
  - Cloudflare Workers AI strict JSON Schema using its documented response-format path.
  - DeepSeek official Chat Completions JSON Object mode, followed by the existing local Chairman V3 parser for all semantic fields, source IDs, quote provenance and limits.
- Additional built-in transport adapters are present for OpenAI Responses JSON Schema and Anthropic Messages JSON Schema, but their current provider dispatch remains subject to the existing strict zero-cost gate. Registering a Chairman adapter does not make a paid or otherwise blocked participant dispatch-eligible. The xAI Responses adapter is not advertised as Chairman until a verified structured-output contract is implemented.
- Gemini is still a valid ordinary participant and can also be selected as Chairman. In owner Request `782e745ce16341379ecfbebe0888d62c`, Gemini was actually selected and dispatched through its six configured model attempts; the observed outcomes were HTTP 503 on the first two attempts and `invalid_response` after HTTP 200 on later attempts. This is not evidence of a participant-selection gate. The exact cause of the Gemini provider-response failures remains unconfirmed; no live retry or diagnostic provider call was made.
- DeepSeek is an owner-authorized, explicitly selected, token-billed exception. It is available for the Chairman seat when its official API credential/model configuration is present and is visibly labelled paid by token. Its Chairman invocation uses only the DeepSeek transport/cascade; there is no cross-provider fallback and no paid fallback from Free engines.
- Same provider overlap is allowed for every registered eligible transport. The participant retains its ordinary parallel dispatch and participant seat budget. After participant answers are checkpointed, the orchestrator creates a new Chairman deadline and executes one separate Chairman-role call with the full Chairman-role budget. Participant time does not consume Chairman time; participant prompts/results are not re-dispatched or modified.
- The Chairman feature remains optional. No participant dispatch policy, model allowlist, provider cascade, participant budget, Request deadline, chairman total timeout, persistence identity, RLS, Auth, secrets or billing configuration was changed. No live provider inference/API request was performed.
- Auditor source, prompts, timing, side-channel, outputs, validation, lifecycle and gates are unchanged; no Auditor-specific tests were added.
- Focused offline regression tests cover all current Chairman transport registrations, future transport registration, DeepSeek participant/Chairman overlap with exactly one mocked Chairman invocation, JSON Object wire payload, and independent Chairman budget creation after participant completion.
- OpenAI/Anthropic schema contracts and DeepSeek API JSON mode are based on their published request formats; they do not grant any provider Free-tier entitlement. No Cloudflare or provider settings were changed.
- This branch is based exactly on Production SHA `8e6cf53ac3145ab442a1dfe47d46370a5fb45daf`. It remains unmerged pending exact-head CI, release ZIP/SHA and applicable mobile/voice/Auth/RLS checks. No production merge or deployment is claimed.
