## Active conversation selection persistence — candidate branch, not Production — 2026-12-28

### Governance and verified starting point
- Immutable Acceptance Baseline remains pinned to commit `0d636f59ba8a79bbe011a4d68d4ba733fda3c646`, blob `0c2958a4c6886a5a169c68c131cd087067b50284`. Do not edit or re-anchor it.
- Protected Production `gitops-v0.4-final` was directly verified at `d811be3bc795acb47b29f8af1ef7fe5eb9419faa`, the PR #537 merge. Latest Issue #79 checkpoint before this work is comment `8140730435` (2026-12-28 05:50:34 UTC).
- The owner-provided Runtime Identity attachment for PID 248 independently confirms checkout `d811be3bc795acb47b29f8af1ef7fe5eb9419faa`, HOTFIX123 Release Identity PASS, Runtime Match=True, public runtime probe PASS, V26.3 authoritative persistence and Message→Request→Round chain preserved. It also records latest-saved-conversation startup recovery COMPLETED in 1.9413 seconds.
- Production PR #537 already added the composer control beside attachment plus while preserving the sidebar action. This follow-up does not change or rewrite PR #537.

### Reproduced cause
- The previous New Chat action only set a fresh in-memory `st.session_state` chat and canceled the one-time restore marker for that Streamlit connection.
- On a later browser/app reopen, Streamlit created a new session, lost that in-memory selection, and `_init_state()` scheduled the bounded latest-saved-conversation recovery. The latest saved conversation therefore became active again even though the owner had intentionally selected a new empty room.
- This is an active-workspace selection persistence defect, not evidence of deleted messages or a broken canonical Message→Request→Round chain.

### Candidate implementation
- Isolated branch: `fix/persist-new-chat-selection-20261228`. Initial exact base: Production SHA above. Source head immediately before this continuity-document refresh: `250307d8f8e376fb5eeeb03375a5d8fade4b56e9`; the mandatory PR preflight records the actual exact tested SHA.
- The composer control now displays only the Arabic label `محادثة جديدة` inside a compact rounded icon-style capsule, with an embedded sparkle and orange/pink/purple gradient. No separate adjacent caption or text label is added. The original sidebar button remains available.
- The selected conversation ID and session ID are placed inside the existing Fernet-encrypted Supabase browser-session envelope, bound to the authenticated user ID. They are not stored as readable browser data or in the URL. Supabase session revalidation must succeed for the same user before the pointer is restored; account switch/logout clears the user-scoped pointer.
- On a new Streamlit connection, an explicitly selected pointer wins over latest-history recovery. The application performs one exact owner-scoped lookup for that conversation. If the conversation has no remote row yet, the same empty chat is reconstructed with the same conversation/session IDs and is not replaced by the latest saved conversation. If it has messages, its exact canonical snapshot is restored and hydrated. Older encrypted envelopes without a pointer retain the previous bounded latest-only fallback.
- New chat, sidebar new chat, history selection, and chat deletion/clear selection update the pointer. Empty draft creation does not create a Message, Request, or Round and does not write a blank conversation row to Supabase.
- Preserve all prior conversations and every existing canonical identity. No provider is invoked, no Request is replayed, and no new review round or model call is introduced.

### Acceptance and restrictions
- Focused regression coverage was added for Fernet round-trip and owner boundaries, account switching, same-ID empty-draft reconstruction, exact owner-scoped selected-conversation restore, and the composer label/style.
- This branch is not Production and is not deployed. Its final exact-head CI and applicable Auth/RLS/mobile/voice checks must pass before merge; post-merge Production HEAD and live Runtime Identity must be separately verified. Do not represent this candidate as live before that evidence.
- Strict $0 / Free-only / no Paid fallback / no Local Engine. No provider allowlist/model change, secrets, billing, Cloudflare settings/traffic, hosting permissions, Supabase schema/migration/data mutation, Auth policy, RLS policy, or account permissions are part of this change.
- Keep unrelated PR #530 (Streamlit dependency update) separate and unmerged.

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

## PR #531 — checkpoint/session transport correction — 2026-12-28

- Production remains `gitops-v0.4-final` at `47c58001e3998d4b9cd91b7ae1c97fd82ee218fa`; the candidate is not merged.
- Request `8e3a5c4c4d45442dbea86f578a434b17` was later confirmed read-only as COMPLETED with Round 1 COMPLETED, Groq and Cloudflare participant outputs saved, and one Gemini Chairman invocation with a completed two-source manifest. The screenshot was an intermediate dispatch snapshot.
- Source-proven defect: `_durable_round_checkpoint()` previously persisted before adding the current checkpoint marker/terminal confirmation and did not refresh the captured canonical SessionState transport after the owner-scoped Supabase save. A later rerun could hydrate an old transport projection.
- PR #531 captures the canonical transport root before synchronous provider work, writes the checkpoint marker into the candidate canonical snapshot before the owner-scoped save, rolls back unconfirmed markers on save failure, and publishes only the confirmed snapshot to the captured plain-dictionary transport after save confirmation. No Streamlit proxy is accessed during the provider/Chairman execution path.
- The participant room distinguishes a missing result in RUNNING/STARTED/IN_PROGRESS as pending (explicitly says not to resend); terminal states retain the final no-result message.
- On exact candidate `776616e459311ba2fb4339ffdc3c7e6c1dd75d9b`, RLS, mobile UI/Auth, voice and public shell checks passed. AI Council CI reported 1,756 passed / 1 failed / 3 skipped. The only failure was a stale UI test expectation for the prior RUNNING-state wording, not an application runtime failure.
- Test-only correction on commit `c67e22f9c124f8143391edae8834cba5a5da753e` updates that test to assert pending/no-resend for RUNNING and terminal no-result wording for FAILED. Exact-head full CI must pass on the final candidate before merge.
- Strict $0 / Free-only / no Paid fallback / no Local Engine. No provider calls/retries/replay, production conversation writes, secrets/configuration/billing/Cloudflare/hosting permission changes, or Auth/RLS/schema changes.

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

## Fresh forensic checkpoint — 2026-12-27 (PR #527 isolates Chairman StopException)

### Immutable governance and Production
- Owner-pinned Acceptance Baseline remains commit `0d636f59ba8a79bbe011a4d68d4ba733fda3c646`, blob `0c2958a4c6886a5a169c68c131cd087067b50284`; do not re-anchor or edit it.
- Latest pre-change Issue #79 forensic record: comment #8127733732. It records the exact failed Request evidence and the candidate fix.
- Protected Production `gitops-v0.4-final` was directly re-read at `d46e4b1ccc6467105c77f749a9f0c0dcf3d586a3`.
- PR #526 is merged at that exact Production SHA. Exact PR-head CI passed 1,750 tests / 3 skipped; post-merge AI Council CI, mobile, voice and HOTFIX164.15–164.17 passed.
- Owner supplied fresh in-app Runtime Identity for exact Production SHA `d46e4b1ccc6467105c77f749a9f0c0dcf3d586a3`: HOTFIX123 PASS, Runtime Match=True, public runtime probe PASS, complete source bundle, module SHA `a990f2af935c31556598c39d0838def90b4bbdd43e918ddf392bf6e54baf8e29`, source bundle SHA `1eb61a22223edf12eea76eb88ae35aec62c4a92db6674b2e5f3995d03c5ba744`, public probe bundle SHA `ecda07cb8fcf936d79e35439cdfc114641c2f578c827913802dca4c110dd802c`. This is the active owner-attested runtime identity; do not repeat the anonymous CI probe merely to obtain another PASS.
- Latest checked-in Cloudflare account-read-only evidence remains 2026-12-06; G9 remains CLOSED with recorded residuals and account-wide Free/zero-billing remains PARTIAL_UNVERIFIED. No account-wide billing claim or Cloudflare change is authorized.

### Exact failed Request and root cause
- Request `c363412e3a8f462c816974946408a19e`, conversation `8eadbef8da4746d4bf5fad5a29ec77ce`, Message `a483988e62fa44d1858f3e2c533fc1f7`, Round 1.
- Canonical Request state FAILED; Round 1 STARTED.
- Groq Cloud `openai/gpt-oss-120b` returned SUCCESS / HTTP 200 in 6.875s; output persisted (9,545 chars).
- Cloudflare Workers AI `@cf/zai-org/glm-4.7-flash` returned SUCCESS / HTTP 200 in 29.231s; output persisted (5,667 chars).
- Durable participant checkpoint confirmed at `PARTICIPANTS_SAVED_BEFORE_CHAIRMAN`; Chairman Gemini was NOT_EXECUTED with no execution ID or output.
- Safe interruption metadata: exception class `StopException`; last confirmed phase `PARTICIPANTS_SAVED_BEFORE_CHAIRMAN`.
- Production source showed `_run_council()` invoking `_render_live_request_participant_checkpoint()` after the participant checkpoint and before `_run_council_chairman()`. That renderer calls Streamlit UI APIs inside synchronous orchestration. This exact call boundary matches the persisted StopException.
- PR #526 moved provider telemetry rendering out of participant execution but did not remove this second Streamlit render call. The earlier preflight-only diagnosis for this Request is superseded by the source-and-storage-confirmed root cause above.
- The failed Request was not replayed, rewritten or mutated.

### PR #527 — candidate fix, not merged
- PR #527, `fix/council: remove Streamlit render from Chairman execution path`, branch `fix/chairman-stop-exception-after-participant-checkpoint-20261227`.
- Initial code/test head `1ccda07bcbea12cd5558116e7dcdb962ba219be0`, based exactly on Production `d46e4b1...`.
- Removes the mid-orchestration participant renderer; preserves the durable participant checkpoint and one-shot Chairman claim. Participant answers are displayed by the normal room renderer after the synchronous Request returns.
- Updates the prior test that incorrectly required UI rendering before Chairman and adds a regression guard that makes the renderer raise a simulated Streamlit BaseException if called; the one-pass Chairman test must still reach one Chairman invocation.
- First PR CI attempt failed at mandatory continuity preflight because the PR body lacked the required marker and fields; it did not install dependencies or execute regression tests. PR body has since been corrected. A fresh PR synchronize event is required to validate the current body and exact head.
- PR #527 remains OPEN / NOT MERGEABLE UNTIL REQUIRED EXACT-HEAD CI PASSES. No merge or deployment is claimed.
- Current open PRs were enumerated. PRs #500, #440, #342 and older unrelated dependency/docs/Android work remain separate; do not merge or retarget them as part of this Chairman fix. PR #526 is the immediately preceding merged fix, not a duplicate candidate.

### Safety and acceptance boundary
- Strict $0, Free-only, no Paid fallback, no Local Engine. No provider configuration, keys, secrets, billing, Cloudflare settings, hosting permissions, Supabase Auth/RLS/schema or production conversation data changed.
- Preserve recovery-first Auth, encrypted session restore, account switching, RLS, backup/restore, and Message→Request→Round.
- Functional acceptance is NOT PROVEN until a new ordinary user Request, after PR #527 passes CI and is deployed with fresh exact-SHA Runtime Identity, durably completes both selected participant outputs, exactly one Gemini Chairman invocation, and Request/Round COMPLETED. Do not replay either failed Request `a891f070bc0347c7a678864e41f0373b` or `c363412e3a8f462c816974946408a19e`.
- Latest browser startup observation for Production `d46e4b1...`: navigation→composer visible 6.6307s; this is a single observation, not a general performance benchmark. Startup module-ready→first app script 33.534s remains a separate process-start metric, not this Chairman failure.


# AI Council — Current State Snapshot

## Reconciliation after project report v1.1 merge — 2026-12-26

- PR #512 was squash-merged as documentation-only commit `648f9f0e826211d6ef01ecb7e5197df74fecad1b` on protected Production branch `gitops-v0.4-final`. It adds the Arabic project status/roadmap Markdown and a PDF SHA-256 sidecar; it does not change application source, provider configuration, secrets, billing, hosting, Cloudflare, Supabase/Auth/RLS, or conversation data.
- The owner-generated Runtime Identity report in [Issue #79 comment #8092512365](https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-8092512365) remains a valid PASS for the exact earlier SHA `4c4dfc5306b60a4f4840da98c9aefb2b7892905f` only. It is not an exact-HEAD attestation for repository Production HEAD `648f9f0e826211d6ef01ecb7e5197df74fecad1b`. Therefore preserve the earlier PASS as historical evidence and classify Runtime Identity for `648f9f0...` as `NOT_PROVEN` pending a fresh app-generated report/public probe bound to that exact SHA and complete source bundle. CI success alone is not Runtime Identity proof.
- Project report v1.1 was prepared against Production HEAD `4c4dfc...`; its SHA and runtime status are a dated snapshot, not a claim that it already described the later PR #512 merge commit. Its PDF checksum is recorded in the repository sidecar. The PDF/DOCX binaries are separately distributed artifacts and are not repository binaries in PR #512.
- Latest Issue #79 report record at this checkpoint: [comment #8092991936](https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-8092991936).
- Cloudflare evidence has not been refreshed by the documentation merge. The latest checked-in account-read-only evidence remains dated 2026-12-06; keep account-wide Free/zero-billing status `PARTIAL_UNVERIFIED` and G9 `CLOSED — PASS WITH RECORDED RESIDUALS`. Do not infer zero billing, run another account read, or alter Cloudflare without a specific new basis and authorization.
- PR #511 is being synchronized on top of `648f9f0...`. Its eventual merge will create another repository HEAD; obtain a fresh exact-HEAD Runtime Identity report after that merge before claiming deployed identity. This documentation work does not authorize a Streamlit reboot or hosting change.

## Fresh continuity checkpoint — 2026-12-26 (owner Runtime Identity PASS for current Production HEAD)

**Recorded:** 2026-12-26, Asia/Riyadh. This section supersedes the immediately preceding checkpoint's active `Runtime Identity: NOT PROVEN` status. The historical failure remains preserved as a historical failed attempt.

### Baseline, Issue #79 and current Production
- Immutable owner-pinned Acceptance Baseline remains commit `0d636f59ba8a79bbe011a4d68d4ba733fda3c646`, blob `0c2958a4c6886a5a169c68c131cd087067b50284`; do not re-anchor or edit it.
- Immediately preceding Issue #79 checkpoint was comment #8092113469. New owner attestation and complete metrics were recorded in [Issue #79 comment #8092512365](https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-8092512365).
- Protected Production branch `gitops-v0.4-final` directly re-read as `4c4dfc5306b60a4f4840da98c9aefb2b7892905f`.
- The app-code PR #508 remains merged in the ancestry at `c14e75d23e097f4e6be099553153faf94ab570ce`; documentation PRs #509/#510 advanced the repository HEAD to `4c4dfc...`. The new owner report explicitly attests to the **current exact Production HEAD** `4c4dfc...`, so no app-SHA substitution is being made.

### Fresh owner-generated Runtime Identity — PASS
- Owner supplied the fresh in-app Runtime Identity report at 2026-12-26 14:37:15 AST / 11:37:15 UTC, Streamlit PID 245.
- Runtime checkout commit, observed Git commit and Production HEAD all equal `4c4dfc5306b60a4f4840da98c9aefb2b7892905f`; observed source is `git_rev_parse_HEAD`; `observed_git_commit_from_git=true`.
- HOTFIX123 Release Identity Gate: PASS. Frozen Provider: `V22.1-HOTFIX123.2-SINGLE-REQUEST-DETERMINISM-LIVE-CASCADE`. Runtime Match=True.
- V26.3 Authoritative Conversation Persistence, Message→Request→Round chain and HOTFIX145 core are reported preserved.
- Runtime source identity schema: `ai-council-runtime-source-identity/v1`. Source contract: `hotfix164.30-deployment-source-attestation/v1`. `source_bundle_complete=true`.
- Module SHA-256: `a990f2af935c31556598c39d0838def90b4bbdd43e918ddf392bf6e54baf8e29`.
- Source bundle SHA-256: `d24c493ebca24ee6b8a4dd5781897521c97eb4628e8dd1170dfb612fd5952f62`.
- Public probe: PASS; schema `ai-council-public-runtime-identity/v1`; `public_runtime_probe_matches_runtime_attestation=true`. Public module SHA is the same `a990f2af...`; public probe bundle SHA-256: `1a6b0df8607a36c2d29555ef4b6c9b29ca2bcc6732846aacecdd61b47c8b3f36`.
- App runtime UI revision: `council-main-room-v4-20261216`.
- This establishes a fresh, current-Production Runtime Identity PASS. It does not rewrite historical workflow #51939797269: that anonymous workflow remains FAILURE / `RUNTIME_PROBE_SCHEMA_TIMEOUT` after 19 attempts. The later owner in-app report plus matching public runtime probe is the separate successful evidence that resolves the previously open identity gate.

### Startup/performance findings — separate issue, root cause not yet established
- Streamlit process began 11:37:15 UTC. Main module import began 11:47:15.198 UTC (process→import start 599.203s).
- Module import itself took only 0.3661s; module ready at 11:47:15.570 UTC.
- First app script began at 12:03:04.321 UTC. Module-ready→first script entry was 948.751s; process-start→first app script was 1548.326s.
- The report does not identify why the host/process waited so long before module import or first script execution. Do not attribute this delay to Python module import, composer rendering, Supabase, provider calls, Streamlit scheduling or a host outage without further evidence.
- Browser startup telemetry v5: navigation→FCP 2.876s; app-shell marker 5.921s; room title 10.029s; composer panel 10.579s; native textarea 11.929s. Textarea DOM insertion 11.923s; insertion→visible 6ms. Send button 10.930s.
- Composer server render 0.0055s. Sixteen long tasks totalled 2.255s (max 477ms); three overlapping the composer wait totalled 805ms (max overlap 348ms).
- Observed resources: 89 script resources / 509,619 transfer bytes (longest 2,632.2ms); 4 stylesheet resources / 373,728 bytes (longest 1,206.3ms); one logo image / 205,915 transfer bytes (longest 643.5ms).
- Treat these as one runtime/browser diagnostic sample, not a general performance benchmark. The 6ms insertion-to-visible delta says final layout was prompt after DOM insertion, but does not explain earlier time before insertion. The 948.751s module-ready→app-entry gap is the strongest process-start observation and needs a separately scoped, read-only investigation if performance work is authorized.

### App script and Auth sequence
- Five script runs were present in the report. Runs 1 and 3 were `AUTH_BLOCKED`; run 2 was `RERUN_OR_ABORT_UNCLASSIFIED` and shows saved-session refresh; run 4 completed `ROOM_COMPLETED`, with session valid, a first attestation mismatch followed by successful rebuild and Release Identity PASS; run 5 was `IN_PROGRESS` at report capture and showed `SESSION_VALID`, attestation `MATCH`, rebuild `CACHED`, and Release Identity PASS.
- Preserve the intermediate attempts and statuses. The final owner attestation is PASS; do not relabel every intermediate attempt as PASS or erase the initial mismatch/rebuild.
- Saved history status was `DEFERRED` until explicitly requested. This report does not indicate saved-history replay or extra Request/Round creation.

### Current and remaining status
- Production source HEAD: `4c4dfc...` (documentation-only merge on top of app-code commit `c14e75d...`).
- Live Runtime Identity: **PASS** for exact Production SHA `4c4dfc...`.
- Prior anonymous identity workflow #51939797269: historical FAILURE preserved, now superseded as the active proof gap by the fresh owner attestation.
- PR #508 composer tests and exact-merge gates remain successful; do not repeat the 1,732-test, mobile, voice or HOTFIX164.15–.17 checks absent relevant source/configuration change or concrete regression.
- Physical Android finger-drag validation remains not proven; Playwright `page.mouse` was not a real device finger test.
- Startup delay is an open diagnostic observation, not a diagnosed root cause and not evidence that Runtime Identity failed.
- Strict $0; no Paid fallback; no Local Engine. The report/recording made no provider calls, production writes, secrets, billing, hosting, permission, Cloudflare, Supabase Auth/RLS/data or conversation lifecycle changes.

## Fresh continuity checkpoint — 2026-12-26 (PR #508 merged; live identity probe unresolved)

**Recorded:** 2026-12-26, Asia/Riyadh. This checkpoint supersedes older status statements below where they conflict; historical evidence remains preserved.

### Immutable baseline and latest continuity record
- Owner-pinned Acceptance Baseline remains immutable at commit `0d636f59ba8a79bbe011a4d68d4ba733fda3c646`, blob `0c2958a4c6886a5a169c68c131cd087067b50284`. Do not re-anchor or rewrite it as part of this checkpoint.
- Latest owner continuity record reviewed before this update: [Issue #79 comment #8091771381](https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-8091771381).
- Follow-up runtime reconciliation posted at [Issue #79 comment #8092022382](https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-8092022382).
- Production branch `gitops-v0.4-final` directly re-read at exact HEAD `c14e75d23e097f4e6be099553153faf94ab570ce`.

### PR #508 — composer frame and touch resizing
- PR #508, [fix(mobile): restore composer frame and touch resizing](https://github.com/Mamoussa1966/free-chat-app/pull/508), is CLOSED/MERGED. Squash merge commit equals exact Production HEAD `c14e75d23e097f4e6be099553153faf94ab570ce`; parent/base was `fd72bbfa644878cff7debc47eb1597f51740c077`. Merge time: 2026-12-26 11:15:27 UTC.
- Scope: `main.py` plus three targeted UI/source test files only (4 files; 306 additions / 39 deletions). No review submissions or unresolved review threads were present. This is owner-review-only governance; do not claim independent approval.
- Composer frame restored with desktop padding `0.35rem 0.65rem`, 22px radius; mobile padding `0.55rem`, 18px radius and restored mobile spacing. Text area starts at 112px and is bounded 112–384px. A visible `↕` grip (56×44px or larger) supports pointer/touch drag; keyboard arrows and Home/End also resize. Height is retained across ordinary Streamlit rerenders in the browser session.
- Send and native Voice Recording action row are siblings outside and below the framed composer. Existing recording/stop/preview/transcription behavior and Send as the sole Council dispatch action remain unchanged.
- Page scrolls vertically while the Council logo remains fixed. The resize handler does not read/export draft message content.
- **Physical-device boundary:** Mobile Browser run #51939797240 drove pointer events with Playwright `page.mouse`; it verifies the pointer handler and expand/shrink behavior in a phone viewport, but it is not proof of a real finger gesture on physical Android Chrome. A short owner handset check remains outstanding after the live deployment identity gate is resolved.

### Exact-merge validation — PASS
- AI Council CI / release package [#51939797208](https://github.com/Mamoussa1966/free-chat-app/actions/runs/51939797208): SUCCESS; 1,732 passed / 3 skipped; frozen provider identity PASS; HOTFIX164.30 release identity PASS; ZIP round-trip and SHA-256 sidecar validation PASS. Candidate SHA-256: `e4535eee27de86e882b3e81fb9431512a2c32a97b8f746104f1e1ae1d6f5798`.
- Mobile Browser [#51939797240](https://github.com/Mamoussa1966/free-chat-app/actions/runs/51939797240): SUCCESS, 3 passed in 20.59s. Restored frame geometry, bottom border, action-row separation, pointer drag expand/shrink, rerender height retention, vertical page scroll and fixed logo passed.
- Voice virtual-microphone [#51939797231](https://github.com/Mamoussa1966/free-chat-app/actions/runs/51939797231): SUCCESS, 5 passed in 8.12s.
- HOTFIX164.15 [#51939797169](https://github.com/Mamoussa1966/free-chat-app/actions/runs/51939797169), HOTFIX164.16 [#51939797179](https://github.com/Mamoussa1966/free-chat-app/actions/runs/51939797179), and HOTFIX164.17 [#51939797181](https://github.com/Mamoussa1966/free-chat-app/actions/runs/51939797181): all SUCCESS on the exact merge SHA.
- These successful runs are durable evidence; do not repeat them without relevant source/configuration change or a concrete regression. No new Auth/RLS test was run because PR #508 did not change Auth, RLS or persistence paths.

### Live deployment / Runtime Identity — NOT PROVEN
- Exact-SHA Runtime Identity workflow [#51939797269](https://github.com/Mamoussa1966/free-chat-app/actions/runs/51939797269), run against `c14e75d...`, completed FAILURE. Failed job: `160587507039`, step “Wait for Streamlit deployment and verify live Git HEAD plus source bundle”.
- Raw job result at 2026-12-26 11:25:12 UTC: app health was HTTP 200 / `ok`; anonymous public identity probe exhausted 19 attempts and returned `RUNTIME_PROBE_SCHEMA_TIMEOUT`.
- The report recorded `production_head_before=c14e75d...`, but `production_head_after=NOT_READ`; `runtime_commit=NOT_PROVEN`; `runtime_commit_source=NOT_PROVEN`; public module SHA `NOT_PROVEN`; `source_bundle_complete=false`; source bundle SHA `NOT_PROVEN`; main-room UI revision `NOT_PROVEN`.
- Interpretation: the health endpoint answered, but the required identity schema did not arrive. This does **not** prove the app process is down, and HTTP 200 does **not** prove deployed code identity. The `source_bundle_complete=false` value means the workflow did not obtain/validate the bundle; it is not proof that the live app's local bundle is incomplete. Root cause beyond the schema timeout is not established by this run.
- Earlier owner-generated Runtime Identity report (PID 245) is bound only to parent SHA `fd72bbfa644878cff7debc47eb1597f51740c077`; never carry it forward to `c14e75d...`.

### Safe resolution sequence — preserve the evidence boundary
1. Obtain a fresh owner-generated **in-app Runtime Identity** report from the currently running AI Council app, explicitly showing checkout/runtime SHA `c14e75d23e097f4e6be099553153faf94ab570ce`, release identity/HOTFIX123 PASS, Runtime Match=True, complete source bundle and its SHA-256s.
2. If the in-app report proves exact `c14e75d...`, record that as owner in-app attestation while leaving workflow #51939797269 as FAILURE / `RUNTIME_PROBE_SCHEMA_TIMEOUT`. These are different evidence channels; do not rewrite the failed workflow result.
3. If the report shows an older SHA or an actual bundle mismatch, only then use the safe Streamlit app-level path: Streamlit Share → workspace `Mamoussa1966` → app `AI Council` → ⋮ → **Reboot**. This is an app refresh, not a server reboot. Obtain a new in-app report afterward. Do not reboot before checking the report.
4. If no report can be obtained or it still fails identity/bundle checks, leave runtime identity `NOT_PROVEN` and diagnose the anonymous probe/schema contract. Do not weaken the validator, substitute health-only evidence, expose credentials, or change hosting/settings.
5. After exact runtime identity is established, perform the missing short physical Android Chrome finger-drag check; record its result separately from Playwright browser automation.

### Relevant open PRs and scope boundaries
- PR #500, [remove only the gap below the council logo](https://github.com/Mamoussa1966/free-chat-app/pull/500), remains OPEN and is based on old Production SHA `d43fc95a08b875a2c3d5dad6b40c16d08aaecaaa`; GitHub reports `mergeable=false`; 2 files; no submitted reviews. Do not merge this stale candidate. Rebase/reconcile against current `c14e75d...`, inspect the final diff and rerun only relevant exact-head checks before any separate merge decision.
- PR #440 remains OPEN, diagnostic-only browser composer telemetry, based on historical SHA `209acecbdb53b3fbdfc2dfef788d56467cdf7c7c`; no review submissions. It is not part of PR #508 and has no measured speed improvement claim.
- Other open PRs were enumerated; no additional composer-resize duplicate was identified. Do not merge unrelated dependency, Android, security, telemetry or superseded work as part of this checkpoint.
- PR #508 changed no provider/model/API/prompt, secrets, permissions, billing, hosting configuration, Cloudflare Worker, Android permission/signing, Supabase Auth/RLS/schema/data, database migration, encryption, backup, persistence, or Message→Request→Round/HOTFIX145 code. Strict $0, no Paid fallback and no Local Engine remain mandatory. Cloudflare G9 remains historically CLOSED; no fresh Cloudflare check was needed or performed for this UI-only change.

### Current status
- Composer source change: MERGED / Production source verified.
- Exact-SHA CI and automated phone/voice tests: PASS.
- Live app identity for `c14e75d...`: NOT PROVEN; public probe failed with schema timeout.
- Physical Android finger-drag validation: NOT YET PROVEN.
- Next action: owner in-app Runtime Identity report for exact `c14e75d...`; then, if needed, safe app-level Reboot and handset test.

## Fresh continuity checkpoint — 2026-12-26 (PR #493 runtime confirmed; PR #494 visual refresh)

- Immutable owner-pinned Acceptance Baseline: commit `0d636f59ba8a79bbe011a4d68d4ba733fda3c646`; baseline blob SHA `0c2958a4c6886a5a169c68c131cd087067b50284`. Do not re-anchor.
- Latest Issue #79 comment before this checkpoint: [#8081821323](https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-8081821323), created 2026-12-26T01:54:13Z. It records the owner-generated in-app Runtime Identity PASS for PR #493's Production SHA.
- Production `gitops-v0.4-final` HEAD directly confirmed by recent commit history and source retrieval: `f8ead03dc595aee69e803c16576dc02121b1a444` (PR #493).
- PR #493 owner runtime report (PID 248, 2026-12-26 04:50:28 AST / 01:50:28 UTC): runtime checkout and observed SHA equal `f8ead03...`; HOTFIX123 PASS; Runtime Match=True; public runtime probe PASS; complete `hotfix164.30-deployment-source-attestation/v1` source bundle. Module SHA-256 `a990f2af935c31556598c39d0838def90b4bbdd43e918ddf392bf6e54baf8e29`; source bundle SHA-256 `5ea227a399e90cd85a975a1d5435e12c1ac153011e48ecd17f27c937805e44be`; public probe bundle SHA-256 `9eb7793948ff33fe56a828829126111ed423224d4289f43987c376e4b5c5fc46`.
- PR #493 post-merge exact-SHA workflows: AI Council CI #51879679343, Mobile #51879679377, Voice #51879679402, HOTFIX164.15 #51879679325, HOTFIX164.16 #51879679407 and HOTFIX164.17 #51879679373 SUCCESS. Anonymous Runtime Identity workflow #51879679348 / run 903 ended FAILURE; preserve that result separately from the independently successful owner in-app attestation. Do not relabel the failed workflow as PASS.
- Owner browser telemetry on `f8ead03...`: FCP 2.008s; room title 4.876s; composer textarea 8.724s after navigation; 18 observed long tasks totaling 3.588s, maximum 939ms. Keep these as browser-performance observations only; they do not invalidate the Runtime Identity or PR #493 composer geometry acceptance. PR #440 remains a separate diagnostic-only browser telemetry proposal; it is based on stale Production SHA `209acecbdb53b3fbdfc2dfef788d56467cdf7c7c`, has no submitted reviews or inline review threads, and has no overlapping visual CSS changes.
- The latest read-only Cloudflare continuity artifact is `docs/CLOUDFLARE_CURRENT_HEAD_READONLY_EVIDENCE_2026-12-06.md` (blob `7e7c50de56823edd249b59240bbebb682ab32d17`). It preserves G9 CLOSED with recorded residuals; it does not claim a fresh current-head billing/traffic snapshot. This UI task does not invoke or modify Cloudflare.
- Open drafts #154 and #155 are explicitly SUPERSEDED by closed PR #156; do not merge or revive them. Open PR #175's Streamlit 1.68 dependency upgrade remains separate and is not adopted by this visual change. Other current open PRs are dependency, Android, evidence or telemetry work, with no duplicate main-room global theme implementation identified.
- **Current owner-requested UI work:** PR #494, [refresh app theme and make composer text bolder](https://github.com/Mamoussa1966/free-chat-app/pull/494), branch `feat/fresh-visual-theme-bold-composer-20261226`. The candidate sets main-room/sidebar h1–h6 to deep charcoal `#0b1220`, weight 900 and restrained text shadow; refreshes main app/sidebar, room intro, participant and composer backgrounds with cool white/mint/pale-blue gradients; and changes only the composer textarea typography to `1.08rem`, weight 700, dark text and white surface. The existing textarea geometry, Send button, audio capture/waveform/transcription, attachment UI and dispatch lifecycle remain unchanged.
- PR #494 adds source-level visual contract assertions and phone-browser computed-style checks. Exact final-head CI/mobile acceptance and diff review are required before merge; PR #494 was open and not yet merged at this checkpoint. After merge, re-read Production HEAD and obtain an owner in-app Runtime Identity report for that exact new SHA; PR CI alone is not deployment proof.
- Strict $0 remains. No paid API/provider, paid fallback, Local Engine, paid runner, billing, secrets, permissions, hosting, Android APK/signing, Cloudflare Worker, Supabase Auth/RLS/schema/data, provider allowlist, or production data change is in scope. Preserve Auth/session/recovery/account switching, encrypted session and Message→Request→Round invariants.


## Fresh continuity checkpoint — 2026-12-26 (after PR #492 and owner Runtime Identity confirmation)

- Immutable owner-pinned Acceptance Baseline: commit `0d636f59ba8a79bbe011a4d68d4ba733fda3c646`; baseline blob SHA `0c2958a4c6886a5a169c68c131cd087067b50284`.
- Latest Issue #79 comment reviewed before this follow-up: [#8080522444](https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-8080522444), created 2026-12-26T00:48:15Z. This thread is now supplemented by the owner's fresh runtime report in this checkpoint.
- Production `gitops-v0.4-final` HEAD: `d43e9a03092c4951a4133750c489daba3daeb884` (PR #492, merged). Direct commit metadata and source tree were re-read.
- PR #492 changed composer notice placement and outer recorder/delete presentation. Post-merge exact-SHA checks: AI Council CI #51874531267, mobile browser #51874531103, voice browser #51874531115, HOTFIX164.15 #51874531087, HOTFIX164.16 #51874531111, HOTFIX164.17 #51874531074, and Supabase RLS #51874071924 all SUCCESS. No need to repeat these unchanged checks for the current CSS-only follow-up.
- **Owner-provided live Runtime Identity — PASS:** on 2026-12-26 04:20:47 AST / 01:20:47 UTC, PID 246 reports `git_rev_parse_HEAD=d43e9a03092c4951a4133750c489daba3daeb884`; HOTFIX123 Release Identity PASS; Runtime Match=True; public probe PASS with schema `ai-council-public-runtime-identity/v1`; `source_bundle_complete=true`; source contract `hotfix164.30-deployment-source-attestation/v1`. Module SHA-256 `a990f2af935c31556598c39d0838def90b4bbdd43e918ddf392bf6e54baf8e29`; complete source-bundle SHA-256 `96b19a160ea71a96e6a755122fa3ac68536bea83af756fecdd962fb7170cece0`; public probe source-bundle SHA-256 `fbc94525de3d81263ee8029389649288891b03817ceddcfb14018d66095d9757`; public probe matches runtime attestation=True. Treat this as owner-provided in-app evidence, distinct from the earlier anonymous browser timeout.
- The plus-button width/height CSS is scoped only to the Streamlit popover trigger (`[data-testid="stPopover"] > div > button`), not to nested file-uploader or camera buttons; attachment controls inside the popover retain their native sizing.
- The focused UX follow-up addresses three measured source constraints: the plus popover was assigned a 3.2rem grid cell while the padded default button could overflow it; recorder label text used 0.92rem / 1.05 line-height; and the native audio control lane was constrained to 1.75rem. The fix widens the plus cell/button, keeps the recorder tile at 8rem × 3.15rem, makes the label 1rem / 1.25 line-height, and reduces only the white native control lane to 1.5rem. The original native `st.audio_input`, waveform, action button, capture, and playback implementation remain unmodified.
- Preserve Gemini Free-only transcription, explicit Send-only Council dispatch, 8 MB cap, per-chat scoping, audio cleanup/persistence, attachment preview, and Message→Request→Round. No Android APK/signing, Auth/session/recovery, RLS, Supabase production data/schema, provider allowlist, secrets, Cloudflare, hosting, billing or permissions changes.
- Strict $0 remains mandatory. No paid API/provider, paid fallback, Local Engine, dynamic model discovery, billing change, or paid runner top-up.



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

---

## Incident 2026-12-24 — shared conversation room regression and duplicate send

- Production HEAD was directly read as `45c74b1fade8b2493753e787b603bda34fb9215b` before the fix branch was created.
- Latest Issue #79 comment at investigation time: [#8017186937](https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-8017186937). It contains the owner-provided Runtime Identity PASS for the same production SHA; module/source-bundle hashes and run IDs remain in that comment.
- Owner-observed conversation: `d10d92dc08de4051bc98576e7b8e8016`.
  - First Request `5064a6ccc5ec4345ba0de7cc45f50dfd`: canonical state `COMPLETED`, Round 1 `COMPLETED`, `result_count=8`, Chairman `READY` / one invocation.
  - Second Request `952d67f7b30e4afc9fe053551f5ae4da`: canonical state `RUNNING`, Round 2 `STARTED`, no persisted result set or Chairman result/checkpoint.
  - The first Request's answers remain in canonical persisted history. Their disappearance from the visible room was a projection/rendering regression, not evidence that they were erased from storage.
- Confirmed source regression: PR #441 scoped the response-room renderer and each provider card to only the latest Request's selected seats. That contradicted the shared-results-room contract and hid the first Request's answers after a later Request selected different seats.
- Duplicate-send hardening: the compact `request_ids` list is now checked alongside fingerprints stored on canonical RequestRecords; a browser-side one-shot form guard covers both submit actions; in-flight submission state is tracked per conversation/request. The orchestrator's interruption cleanup now handles Streamlit control exceptions and records an incomplete/failed lifecycle rather than leaving a stale `RUNNING` Request.
- Corrective PR: [#458](https://github.com/Mamoussa1966/free-chat-app/pull/458), branch `fix/shared-results-single-submit-20261224`. The current application change restores conversation-wide cards; it does not rewrite prior Requests or create replacement IDs. Regression tests cover cumulative room rendering, canonical fingerprint idempotency, browser form lock contract and interruption cleanup.
- Exact original PR application head before this continuity-record commit: `d5cc714f80efe05132f0c39a9856ee9625819f04`. The final PR head must be re-read after every branch update and must be the SHA recorded in the PR body and verified by exact-head CI.
- Initial PR CI exposed a mandatory continuity-preflight failure because required PR-body fields were not present at first run. The PR body was then populated with the pinned baseline SHAs, latest Issue #79 comment pointer, directly inspected Production HEAD, inspection attestations, exact application head, and the required post-merge verification marker. A new synchronization run must validate that corrected record on the final PR head.
- Cloudflare G9 remains **CLOSED**; no Worker, route, account, billing, secrets, Auth/RLS, production database, provider configuration, or production deployment was changed. The latest relevant Runtime Identity/Cloudflare evidence pointer is retained in Issue #79 comments; do not reopen the Cloudflare gate.
- Strict $0 remains in force. No provider APIs were called as part of this code review or tests. The incomplete second Request remains historical evidence and must not be replayed or repaired.


---

## Owner-authorized accuracy and Independent Auditor workstream — 2026-12-25

- Current Production HEAD verified directly: `c0bbd418cf7aec7442151f809bd518ba4dae2ea5` on `gitops-v0.4-final`.
- Owner has authorized a single connected workstream from full source review through implementation, varied tests, reviewed PRs, merge/deployment and live Runtime Identity verification. This is authorization subject to exact-head evidence, not permission to bypass safety or acceptance gates.
- Current owner instruction: preserve unrestricted natural participant generation and disagreement; do not add restrictive global prompts, rigid schemas, forced abstention, answer-length caps, pre-answer filtering or hidden rewriting/suppression. Audit participant answers after generation and keep unsupported claims visible with transparent evidence labels.
- Add a distinct visible application-owned Independent Auditor separate from Chairman. Assess relevance, factual/internal consistency, numeric/unit/species/formula basis, source support, conflicts, omissions and truncation. Do not mutate participant answers or canonical history.
- Preserve the execution contract: one Request, one Round, one call per participant, one Chairman invocation; no hidden re-calls or replay.
- Build context-aware optional no-cost public evidence retrieval, with terms/quotas verified, content-level provenance, safe fetch controls and no transmission of full prompts/proprietary plant data. Prioritize electroplating/nickel chemistry checks (salt vs ion, hydrate basis, stoichiometry, units, bath family and source scope). Confidence must be contextual/evidence-derived, not restricted by arbitrary global caps.
- The in-chat ChatGPT reviewer is not an in-app API entitlement. Do not claim a free ChatGPT seat or add OpenAI API/paid calls unless an officially permitted $0 in-app path is proven. Otherwise use an honestly described application-owned deterministic/evidence Auditor.
- Strict $0 and all security/persistence invariants remain: no paid API/fallback/Local Engine/metered browser automation; no unapproved changes to providers, secrets, permissions, billing, Cloudflare, hosting, Supabase Auth/RLS/data, encryption/session recovery, or Message→Request→Round.
- Six-step continuous execution scope and detailed acceptance metrics are recorded in [AI_COUNCIL_ACCURACY_AND_AUDITOR_CONTINUITY_2026-12-25.md](AI_COUNCIL_ACCURACY_AND_AUDITOR_CONTINUITY_2026-12-25.md) and Issue #79 comment [#8046574195](https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-8046574195).
- Owner-provided Runtime Identity for this SHA: PID 248; HOTFIX123 PASS; Runtime Match=True; public probe PASS; complete source bundle. Module SHA `a990f2af935c31556598c39d0838def90b4bbdd43e918ddf392bf6e54baf8e29`; source bundle `c250b108b24c80588837849b86f875ba048be6cb160e514f7dbcaea0b2275495`; public probe bundle `2b8a729ba607191e11efde58e39bf5c76129eddbedb2d822d898414c8909f371`; module-ready-to-app 22.993 s. This is runtime identity/startup evidence, not factual-quality evidence.
- Post-merge runs reported for the same Production SHA: AI Council CI #51665694782 and #51660671247 PASS; Mobile #51660671293 PASS; HOTFIX164.15 #51660671424 PASS; HOTFIX164.16 #51660671236 PASS; HOTFIX164.17 #51660671253 PASS; Voice #51660671242 PASS. Anonymous runtime workflow #51660671231 failed its wait/probe job and remains distinct from the authenticated owner-supplied runtime identity PASS.
- The owner-pinned baseline is unchanged: commit `0d636f59ba8a79bbe011a4d68d4ba733fda3c646`, blob `0c2958a4c6886a5a169c68c131cd087067b50284`. Do not re-anchor it silently.
- Documentation snapshot only. No Auditor, evidence retrieval engine, chemistry validator, confidence change, provider change or production release is claimed as implemented by this record.

### Additional production source finding — existing Phase 6 retrieval (2026-12-25)
- A fresh read of `council_source_verification.py` confirms a bounded, zero-provider public HTTPS fetch already exists. It is user-initiated from the Phase 6 sidebar after manual claim/source selection, not automatic Request-time evidence discovery.
- Security controls include DNS resolution and rejection of non-public answers, a connection pinned to the validated IP with TLS hostname verification, redirect rejection, standard HTTPS port only, bounded timeouts, 384 KiB body cap and 120,000-character extracted text cap.
- Its support assessment is lexical token overlap only (candidate classification at 45% coverage and at least three matched terms); it explicitly returns factual verification NOT_PROVEN and semantic assessment NOT_COMPUTED_NO_MODEL.
- `council_evidence_tools.py` and `council_auto_adjudication.py` supply a read-only existing-Request dossier, normalized exact-text overlap, URL attribution/traceability and round-text variation. They do not establish semantic agreement or factual truth and do not provide a live integrated Auditor.
- Precise gap: automatic task-aware discovery, typed material-claim extraction/ledger, contextual source-support/contradiction analysis, electroplating/nickel domain rules, and a visible independent post-generation Auditor in the shared results room. The implementation should extend existing secure retrieval; do not duplicate it or weaken its safeguards.
- Latest Issue #79 clarification: [#8046634953](https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-8046634953).


### 2026-12-25 — Phase 1 Independent Auditor implementation (PR #465)
- PR #465 squash-merged; accepted head `cb23fb2ed8118fa0c779728dfb73145255e38082`; merge commit and directly verified Production HEAD: `29689b45cf21300f98d195c9e76779eda8bb8e08`.
- Exact PR-head AI Council CI #51671782207 SUCCESS: `1,692 passed, 3 skipped`; HOTFIX164.30 release identity and release ZIP/SHA-256 round-trip PASS; release candidate SHA-256 `72265b31cba6faf4697063618a3ed4c45c4f8adf098702b1f58b7208e4c2e78c`.
- Exact PR-head Supabase RLS #51671778115 SUCCESS; Mobile/Auth encrypted restore/account switch #51671778081 SUCCESS; Voice #51671778096 SUCCESS; public Streamlit shell #51671778156 SUCCESS (runtime comparison intentionally SKIPPED for PR context).
- Post-merge on Production merge SHA: AI Council CI #51672257816 SUCCESS; HOTFIX164.15 #51672257802 SUCCESS; HOTFIX164.16 #51672257787 SUCCESS; HOTFIX164.17 #51672257748 SUCCESS; Mobile #51672257731 SUCCESS; Voice #51672257709 SUCCESS.
- Post-merge live Runtime Identity #51672257834 remains IN_PROGRESS at the wait/verify-live-Git-HEAD/source-bundle step; do not report a live SHA match until it completes successfully or fresh owner-generated runtime attestation confirms exact SHA.
- New `council_independent_auditor.py` performs a zero-model-call / zero-network-call local check over the exact Request/Round after participant outputs and before the one existing Chairman dispatch. It reuses existing deterministic checks, checks provider truncation, detects narrowly scoped hydrated nickel salt vs ionic-species mass-basis errors by formula stoichiometry, counts actual response outputs separately from failed/empty seat records, hashes response content and redacts credential-shaped snippets.
- Report is persisted alongside Request/Synthesis and rendered as a separate Independent Auditor panel. A compact advisory summary reaches the one existing Chairman invocation; Chairman may disagree. Chairman's model confidence is preserved, with an independent conflict notice when a material Auditor finding conflicts with model-reported HIGH.
- Participant prompts/permissions/outputs are unchanged. One Request / one Round / one call per participant / one Chairman call preserved. No new dependency, API, network fetch, secrets, provider allowlists, billing, Cloudflare, hosting, Supabase Auth/RLS/data or lifecycle change.
- Limitations: generic semantic relevance and broad factual truth remain NOT_ASSESSED; these initial chemistry checks only compare hydrated-salt to ionic-species mass basis and do not certify a bath recipe or process settings; URLs remain unverified. Existing Phase 6 manual HTTPS retrieval is unchanged; automatic external evidence discovery is still pending.
- Detailed acceptance, scope and live runtime proof status: Issue #79 comment [#8047245669](https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-8047245669).


## Owner mission continuation — 2026-12-25 (latest authoritative correction)

- Latest owner directive: Issue #79 comment [#8047411444](https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-8047411444). It defines one continuous mission: review all generation/adjudication paths; establish the Auditor; extend free evidence retrieval; improve contextual adjudication; add diverse quality tests; review exact PR heads, merge/deploy only after gates, and prove live Runtime Identity.
- **Current Production HEAD is 29689b45cf21300f98d195c9e76779eda8bb8e08, not c0bbd418cf7aec7442151f809bd518ba4dae2ea5.** The latter is the previous runtime-attested build and must be treated as historical. PR #465's merge commit is the directly fetched protected-branch head.
- Phase 1 Independent Auditor is already implemented and merged by PR #465. It reads exact Request/Round outputs after generation, does not call a model/network, does not modify participant responses, persists and renders its own report, and gives advisory findings to the one existing Chairman call. It includes narrow hydrated nickel salt/ion stoichiometry checks only; it is not a general semantic/factual verifier and does not validate Watts bath recipes or plant settings.
- Exact PR #465-head CI #51671782207: SUCCESS (1,692 passed / 3 skipped); RLS #51671778115, Mobile/Auth #51671778081, Voice #51671778096, public shell #51671778156 SUCCESS. Post-merge checks on 29689b45: AI Council CI #51672257816 and #51672610689 SUCCESS; HOTFIX164.15 #51672257802, HOTFIX164.16 #51672257787, HOTFIX164.17 #51672257748, Mobile #51672257731 and Voice #51672257709 SUCCESS.
- Live Runtime Identity for 29689b45 is **NOT YET PROVEN**. Workflow #51672257834 was still in the live wait/verify-live-Git-HEAD/source-bundle step when checked. The owner-supplied Runtime Identity at c0bbd418 does not prove that 29689b45 is deployed. Keep code CI, deployment and live runtime identity as separate states.
- Open documentation PR #466 is based on Production 29689b45; exact PR head 4e1068dc24cd2d9d17efa20a97576027e1b70f85; AI Council CI #51672704132 SUCCESS including continuity preflight and full regression/release package. No submitted reviews or unresolved threads were returned. This head must be updated to include latest owner directive #8047411444 before it is merged; re-run exact-head gates after any change.
- **Freedom rule:** participant prompts, model permissions and answer outputs remain unchanged. No new restrictive global prompt, response schema, forced abstention, answer-length ceiling, pre-answer filtering, hidden rewriting or suppression. Auditor operates after generation and displays unsupported claims, conflicts and disagreements alongside the unmodified answers.
- Preserve one Request / one Round / one call per participant / one Chairman call, unless a separately demonstrated need and explicit owner authorization justify a measured change. No historical replay.
- **Next engineering phases:** build optional task-aware evidence discovery by extending council_source_verification.py and preserving DNS/public-IP validation, pinned TLS, redirect rejection, size/time bounds and SSRF safeguards; verify public source terms/quotas and real $0 operation; build a typed claim/evidence ledger and contextual claim-support/contradiction checks; expand sourced nickel/electroplating validators; improve Chairman's evidence-based contextual calibration without arbitrary global confidence caps; make execution, synthesis and factual verification states distinct; test diverse open-ended and adversarial natural-language tasks.
- The in-chat ChatGPT reviewer is not an API entitlement. Do not claim a free OpenAI/ChatGPT app seat unless an official authorized $0 inference interface is proven. Continue to describe the application-owned Auditor honestly; no paid API, paid fallback, Local Engine or metered browser automation.
- Keep strict $0 and all Auth/session encryption/recovery/account-switch, RLS, persistence, backup/restore and Message→Request→Round invariants. Do not change provider allowlists, secrets, billing, permissions, Cloudflare, hosting, Supabase Auth/RLS/schema/data or production state without a specific verified defect and scoped authorization. Do not repeat successful tests without a code/config change, material evidence gap or regression.


## Owner reaffirmation and runtime correction — 2026-12-25 (Issue #79 comment #8047507911)

The owner reaffirmed the six-stage continuous mission and the full model-freedom / zero-cost / production-safety requirements. This entry supersedes older rolling-state interpretations; the immutable Acceptance Baseline remains pinned at commit `0d636f59ba8a79bbe011a4d68d4ba733fda3c646`, blob `0c2958a4c6886a5a169c68c131cd087067b50284`.

### Six required work packages
1. Review all participant-generation, provider dispatch, Chairman prompt/dispatch/parser/adjudication, Auditor, retrieval, deterministic audit, result rendering, persistence and relevant PR paths.
2. Complete an independent Auditor seat without narrowing participant freedom or changing the execution lifecycle.
3. Build a genuinely $0, safe, source-grounded discovery/retrieval and claim-audit engine, testing misleading snippets, irrelevant links, unsupported sources and hostile URLs.
4. Improve evidence-aware Chairman synthesis and contextual confidence assessment without rigid prompts/schemas, forced abstention, answer caps, pre-answer filtering, rewriting/suppression, forced consensus or arbitrary global confidence ceilings.
5. Add varied natural-language/open-ended/adversarial tests. Measure factual support, relevance, fabricated context, numbers/units/species/formula basis, source provenance/support, contradictions, confidence calibration, disagreement preservation and latency.
6. Review every final exact PR head, run applicable gates, merge/deploy only after acceptance, and independently prove live Runtime Identity for the exact Production SHA.

### Runtime identity correction
- Current Production branch read: `gitops-v0.4-final = 29689b45cf21300f98d195c9e76779eda8bb8e08` (PR #465 merge).
- The owner-supplied PID 248 runtime report in this conversation is bound to `c0bbd418cf7aec7442151f809bd518ba4dae2ea5`; it reports HOTFIX123 PASS, Runtime Match=True, public probe PASS and a complete source bundle. It is valid evidence for that prior build, but is historical relative to current Production HEAD.
- The exact Production merge SHA `29689b45...` has post-merge AI Council CI #51672257816 and #51672610689, HOTFIX164.15 #51672257802, HOTFIX164.16 #51672257787, HOTFIX164.17 #51672257748, Mobile #51672257731 and Voice #51672257709 recorded PASS.
- Live Runtime Identity for `29689b45...` remains `NOT_PROVEN` pending workflow #51672257834 completing the live SHA/source-bundle check or a fresh owner-generated runtime report for that exact SHA. CI success is not deployment proof.

### Phase 1 and open work
- Phase 1 Independent Auditor was merged in PR #465. It runs after generation against exact Request/Round outputs, makes no additional model/network calls, preserves original participant answers, persists/renders a separate Auditor report, and sends advisory findings to the existing single Chairman call.
- Phase 1's chemistry checks are deliberately narrow: hydrated nickel salt vs ionic species stoichiometry and truncation/empty-seat diagnostics. It does not establish general semantic relevance, scientific truth, Watts bath validity, plant recipe validity or process setpoints.
- Existing `council_source_verification.py` is a bounded manual HTTPS retrieval component with DNS/public-IP validation, IP pinning/TLS, redirect rejection, limits and SSRF defenses. Its lexical overlap is only candidate relevance; it does not prove semantic support or facts. Extend it; do not replace or weaken it.
- Open work: optional task-aware free discovery, typed claim/evidence ledger, contextual support/conflict verification, broader nickel/electroplating validators tied to authoritative source scope, evidence-aware contextual Chairman adjudication and distinct execution/synthesis/factual status display.
- Preserve unrestricted natural generation, response content/style/length, hypotheses and disagreements. Auditor is post-generation and additive; it must not rewrite, censor or hide participant answers. Keep one Request / one Round / one call per participant / one Chairman invocation.
- Strict $0; no paid API/fallback, Local Engine, metered browser automation or unverified free-tier dependency. No unscoped provider, secret, permission, billing, Cloudflare, hosting, Supabase Auth/RLS/data, persistence, encryption or backup changes. Do not claim a free in-app ChatGPT API seat without an official authorized $0 route.

Authoritative latest mission and runtime reconciliation: [Issue #79 comment #8047507911](https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-8047507911). This documentation does not claim that the open work has been implemented or that Runtime Identity for `29689b45...` has passed.


## Fresh owner Runtime Identity — Production SHA 356e541 (2026-12-25)

- The owner supplied a fresh in-app Runtime Identity report in the current session for PID 247.
- Runtime checkout commit and direct Production branch HEAD both equal 356e541867248f9665a9aaf8f47cc22cb120b24c; Runtime Match=True.
- HOTFIX123 Release Identity Gate PASS; public runtime probe PASS and matches the authenticated runtime attestation.
- Module SHA-256: a990f2af935c31556598c39d0838def90b4bbdd43e918ddf392bf6e54baf8e29.
- Complete hotfix164.30-deployment-source-attestation/v1 source bundle SHA-256: 9e6e67ec4668d10f1c44bdc5b23dfbdcf8c4bd0974397f9f4206d31a5f374b00.
- Public runtime probe bundle SHA-256: 74d1d50a08c32c8656215873734c2c67141f0160c70c30e8528a9c8bebad5db2.
- Process PID 247, Streamlit start 2026-12-25 01:08:04 AST / 2026-12-24 22:08:04 UTC. Module import 0.461 s; module-ready→app-ready 32.534 s. Browser navigation→composer visible 16.073 s. Server composer render 0.0034 s. These are separate scopes; do not call the browser navigation time a Chairman or provider latency.
- This fresh owner-generated identity supersedes the previous NOT_PROVEN state for SHA 356e541... only; it does not prove a later commit.
- The owner-requested inline voice composer follow-up is isolated in branch feat/voice-composer-inline-recorder-20261225, based directly on Production SHA 356e541..., and is being proposed as a separate PR. It places the native voice recorder in the same action row as Send, requires explicit Gemini selection, and transcribes only after the form's Send action. Participant generation and the single-pass Request lifecycle are not changed.


## Phase 2 implementation checkpoint — optional Crossref public metadata discovery (PR #467)

- Branch: feat/free-crossref-evidence-discovery-20261225; PR #467 targets gitops-v0.4-final. It remains Draft until final exact-head CI, review and release-package validation succeed.
- The current Production base at PR creation is 356e541867248f9665a9aaf8f47cc22cb120b24c. This is the source branch commit, not proof of the live Streamlit Runtime.
- The prior owner-supplied PID 248 Runtime Identity is bound to c0bbd418cf7aec7442151f809bd518ba4dae2ea5, which is historical. The anonymous runtime probe for 29689b45... failed with RUNTIME_PROBE_SCHEMA_TIMEOUT; the docs-only merge 356e541... did not trigger the runtime workflow because no runtime paths changed. Therefore current live Runtime Identity for 356e541... remains NOT_PROVEN.
- PR #467 implements an explicit user-opt-in public Crossref metadata lookup using a separate short topic (max 180 characters). It is disabled by default, sends only that topic—not the full prompt, conversation, attachments or plant measurements—and runs once after participant outputs are saved and before the one existing Chairman call.
- Only up to five bibliographic candidates are returned. Their title/author/year/publisher/DOI are labelled METADATA_CANDIDATE_NOT_CLAIM_VERIFICATION; full text is not fetched and claim support/factual truth remain NOT_ASSESSED / NOT_PROVEN. The Chairman receives candidates as advisory discovery leads, not as verified citations.
- The extension reuses council_source_verification.py; generic source fetch still denies query strings by default. Query-enabled fetch requires exact api.crossref.org host allowlisting and preserves HTTPS, DNS/public-IP checks, pinned TLS hostname verification, redirect rejection, response/time limits and bounded output.
- The public Crossref list-query pool is used without authentication, mailto identity, API key or paid tier. Current list-query limits are one request per second and one concurrent request; the module serializes requests, applies a cooldown/cache and never retries automatically. Official references: https://www.crossref.org/documentation/retrieve-metadata/rest-api/access-and-authentication ; https://community.crossref.org/t/refining-rest-api-limits-for-improved-stability-and-reliability/16137 ; https://www.crossref.org/documentation/retrieve-metadata/rest-api/ .
- Crossref metadata discovery is only the first retrieval stage. It is not general web search, does not fetch article full text, and is not proof of source support. Full-text/source retrieval, typed claim ledger, semantic support/conflict analysis, broader electroplating validators and contextual Chairman calibration remain open.
- Initial PR run #51676458135 failed in the mandatory continuity preflight because the PR body was missing the required template fields. The job stopped before dependency installation, Python tests, release packaging or other app checks; do not report this as an application regression or as a passing test. The preflight record is being synchronized before the next exact-head run.
- No provider/model allowlist, participant prompt, secret, billing, Cloudflare, hosting, Supabase Auth/RLS/data, persistence or Message→Request→Round behavior has been changed by this PR. Participant outputs remain unrestricted and unchanged; one Request / one Round / one call per participant / one Chairman invocation remains intact.

Authoritative continuity pointer at this checkpoint: https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-8047628547 . Update this pointer when a newer progress comment becomes authoritative.

## Owner Runtime Identity — Production `c928b205` (2026-12-25)

- Owner-generated in-app identity report for `gitops-v0.4-final` confirms Runtime checkout SHA `c928b20539779ff41cb03678e348f89bc684af9c`, `git_rev_parse_HEAD`, HOTFIX123 Release Identity PASS, Runtime Match=True, and V26.3 Message→Request→Round preservation.
- PID 248; Streamlit process start 2026-12-25 01:33:27 AST / 2026-12-24 22:33:27 UTC.
- Module SHA-256 `a990f2af935c31556598c39d0838def90b4bbdd43e918ddf392bf6e54baf8e29`.
- Complete HOTFIX164.30 source bundle SHA-256 `8c8622e02f72f360c70a3d7cecfbbd800224870405b276d9ec55033e9accfd24`; public probe bundle SHA-256 `c916fd15bd973e6f194a69f4fd59d56b671c887f6cc12948b3fe2349b57b66a3`; public runtime probe PASS and matches attestation.
- Module import 0.4455 s. Module-ready→first app script 70.511 s and process-start→first app script 76.03 s are process-to-first-execution measurements, not the browser composer-render duration. Browser navigation→composer visible 11.110 s; FCP 4.468 s; server composer render 0.0043 s.
- Post-merge CI, mobile viewport, virtual-microphone, and HOTFIX164.15/.16/.17 closure workflows on merge commit `c928b205...` completed SUCCESS. The separate GitHub runtime-identity workflow was still in progress when this note was recorded; the owner-generated PID 248 attestation independently proves the live runtime identity.

## PR #468 — mobile voice action-row rendering fix (2026-12-25)

- Exact Production base remains `c928b20539779ff41cb03678e348f89bc684af9c`; live PID 248 Runtime Identity and complete source bundle are recorded in Issue #79 comment #8048419905.
- On candidate head `dddcda85332c092fe4b6f3e0a11ca71bf40fd943`, the phone browser test found the voice wrapper but no descendant native audio action button; this was a real mobile acceptance failure, not an approved PASS.
- Corrected the Streamlit form element order: construct the native `st.audio_input` inside the microphone column before the form's single `st.form_submit_button`. The visual column order is unchanged (Send / microphone / progress anchor). The input remains in the same form; only explicit Send triggers Gemini transcription and the existing single Request path.
- Source commit `22931086cb980a002e9d9fa3fd86dc837c4baa88`; source-order regression updates `f8ea79db49143d5b0272d3a826a40779593c01ef` and `538d9df482252b0ca236ea27a66b46e16f4b65fc`.
- Fresh phone viewport and all exact-final-head gates are still required. PR #468 remains Draft/unmerged. See Issue #79 comment #8048604808.

## PR #468 form order follow-up (2026-12-25)

- A phone browser run on candidate `dddcda85332c092fe4b6f3e0a11ca71bf40fd943` showed the microphone wrapper without a descendant native audio button. The fix moves `st.audio_input` construction before the form's only submit button, preserving the same three-column display order (Send / microphone / progress).
- Source fix: `22931086cb980a002e9d9fa3fd86dc837c4baa88`.
- The full regression run then exposed one source-order assertion still expecting the previous widget order. It was corrected in `cd8305be1695d71b23774965be73d571c123cd63`; no production code changed in that follow-up.
- Issue #79 comments #8048604808 and #8048661003 hold the exact failure/fix history. Final phone browser acceptance remains required before PR #468 can be marked accepted. PR #468 stays Draft/unmerged.


## Owner-directed voice transcription and composer update — 2026-12-25

- Production HEAD before this candidate: `6ffb17c39b9f9854d758ed0d638dbb9fc470b554`; immutable Acceptance Baseline remains commit `0d636f59ba8a79bbe011a4d68d4ba733fda3c646`, blob `0c2958a4c6886a5a169c68c131cd087067b50284`.
- Latest Issue #79 comment: [#8055270816](https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-8055270816). Related voice PRs #470/#472/#474/#475/#476 reviewed; #476 corrected Android 1.0.38 WebView audio routing.
- Owner confirms native recording succeeds in APK 1.0.38. New flow: Gemini automatically transcribes after Stop; users do not select Gemini as a participant; successful transcript is inserted into editable message textarea; only ordinary explicit Send creates the Council Request.
- Gemini uses the existing Free-only transcriber and key/project-bound Free Tier gate. No provider substitution, paid/local fallback, or automatic Gemini participant selection. If Gemini is ineligible or transcription fails, the saved recording remains available for retry/discard and no dispatch occurs.
- Recording/transcription create no Message/Request/Round. Explicit Send preserves single Message→Request→Round and optional original audio attachment. Submitted prompt is exactly visible textarea text; no hidden duplicate transcript suffix.
- Visual styling is limited to outer recorder wrapper (violet/blue/teal gradient, rounded border, soft shadow). Native Streamlit recorder, WaveSurfer, timer, preview and Play/Pause remain untouched.
- Preserve 8 MB, active-chat binding, SHA-256 dedupe, explicit Send, 20,000-character boundary, Auth/session/recovery, RLS, encrypted session, backups/persistence and strict $0.
- CI #51794981502 and Production Status Report #51795099813 SUCCESS on base SHA. Owner Runtime Identity report for `2e231633...` does not prove `6ffb17c...`; current runtime identity remains NOT_VERIFIED. Cloudflare G9 stays CLOSED.
- Open PR #440 is unrelated browser telemetry and has no recorder source overlap; no reviews/unresolved threads.

## PR #492 — continuity preflight correction (2026-12-26)

- Candidate initially opened at `7df317dd0523d1c93a8e3abfff850a2160d0850e`.
- CI run #51873808554 stopped in mandatory `Enforce mandatory AI Council continuity preflight` before dependency installation, unit tests or release packaging. The only errors were that the required Runtime Identity/Cloudflare review and closed/superseded-experiment fields contained explanatory parenthetical text instead of the exact required value `YES`.
- This was a preflight-format rejection, not an application test failure. No app regression result is inferred from that run. PR body was corrected so those two required values are exactly `YES`, with the evidence context moved to a separate paragraph.
- Re-run all applicable exact-head CI, phone viewport, voice and RLS gates after updating the branch head. PR #492 is not approved for merge while any required check is pending or failed.

## PR #492 — stale palette assertions corrected (2026-12-26)

- On PR head `2727f07de5e1d1d5540c1ba43e02c083ff05c53a`, CI run #51873923206 passed continuity preflight, dependency installation and HOTFIX164.30 identity-contract verification, then the full regression runner reported 1,725 passed, 3 skipped and 2 failed.
- Both failures were stale color expectations in `tests/test_council_mobile_ux.py` (`#064e3b` and `#d1fae5`), directly superseded by the requested violet/blue/cyan recorder palette. The composer behavior tests, including notice placement, passed. The dedicated virtual-microphone workflow #51873913906 succeeded.
- Updated both source contracts to assert the new palette while retaining the exact 3.15rem height, 8rem width, native input and microphone label constraints. No production logic was changed in this correction.
- Re-run complete CI and remaining browser/RLS checks on the new exact PR head before merge.
## Newest repository-head reconciliation — after documentation PR #509 (2026-12-26)

- Latest Issue #79 continuity comment: [#8092113469](https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-8092113469).
- The protected Production branch `gitops-v0.4-final` now points to `7d49b41a92dae13bf7cb86a09053fd679bb75193`. This is PR #509's documentation-only squash merge; its first parent is the app-code commit `c14e75d23e097f4e6be099553153faf94ab570ce`.
- PR #509 [docs: record PR #508 outcome and runtime identity boundary](https://github.com/Mamoussa1966/free-chat-app/pull/509) is CLOSED/MERGED. It changed only three documentation files (+85/−0): this Current State file, the Session Continuity Gate, and Accuracy/Auditor Continuity. It made no app, config, CI, hosting or production runtime change.
- Exact PR-event validation for PR #509: run [#51942487504](https://github.com/Mamoussa1966/free-chat-app/actions/runs/51942487504) SUCCESS on PR head `7d981e5b51e7c946c3a07d498448e70d0acabc36`; continuity preflight PASS, frozen HOTFIX164.30 identity PASS, full regression/release package PASS, ZIP and SHA sidecar round-trip PASS, artifact upload PASS. Candidate SHA-256 `1bfba1cd23400e68522ee9014ea6680db9a80ba7874604357fe0fefd28a75796`; artifact ID `17909278282`.
- The first PR event [#51942379849](https://github.com/Mamoussa1966/free-chat-app/actions/runs/51942379849) failed only because the PR body did not use the validator's exact field name/value. It stopped at continuity preflight, before dependencies or tests. The required exact line is `Post-merge production HEAD and live Runtime Identity verification: REQUIRED`. After editing the PR body, event #51942487504 passed. The failure was a documentation/preflight-format issue, not a code or regression test failure. Push run #51942353248 also passed the regression/package flow, but its PR-only preflight was skipped as expected for a push event.
- **Critical SHA distinction:** the current repository Production HEAD is the docs commit `7d49b41...`; the deployed Streamlit app identity that still requires proof is the previous app-code SHA `c14e75d...`. Do not ask the runtime app to identify itself as the docs-only commit and do not treat the docs merge as an app deployment.
- The live Runtime Identity result for app SHA `c14e75d...` remains NOT_PROVEN: workflow #51939797269 failed with `RUNTIME_PROBE_SCHEMA_TIMEOUT` after 19 anonymous attempts, despite health HTTP 200. A fresh owner-generated in-app identity report must explicitly prove app SHA `c14e75d...`, HOTFIX123/release PASS, Runtime Match=True and a complete source bundle/hash. Existing PID 245 report is only for parent SHA `fd72bbf...`. Preserve the failed workflow as failed.
- PR #508's 1,732/3 full CI, mobile 3-test browser, voice 5-test and HOTFIX164.15/.16/.17 passes remain accepted and must not be repeated absent relevant application source/configuration change or concrete regression. Playwright `page.mouse` is not physical Android finger-touch evidence; physical gesture check remains pending.
- Strict $0 / no Paid fallback / no Local Engine and all Auth/session/RLS, persistence, backup and Message→Request→Round invariants remain unchanged.


### Participant UI state clarification
- In the Request room, a selected participant without a result while its Request is RUNNING/STARTED/IN_PROGRESS is now labelled as pending for this snapshot, not as a completed missing-result failure. Terminal/non-running Requests retain the explicit no-result message. This is display-only; it does not trigger provider calls, retries or changes to lifecycle state.


## 2026-12-28 owner follow-up — compact New Chat action and five-second confirmation

- The owner's live in-app Runtime Identity report supplied in chat confirms the deployed app checkout remains Production `gitops-v0.4-final` SHA `d811be3bc795acb47b29f8af1ef7fe5eb9419faa` (PID 246). This is the post-PR #537 production build; PR #538 remains a separate open, unmerged candidate and is not in that runtime.
- New owner-reported UI defects/requirements: (1) the composer New Chat button was not visible after the latest UI change, (2) the action looked oversized, and (3) the success message `محادثة جديدة مستقلة وجاهزة. المحادثات السابقة محفوظة في السجل ولم يتم نقل رسائلها إلى هذه الغرفة.` remained visible instead of auto-dismissing after five seconds.
- PR #538 retains the existing sidebar New Chat control and the encrypted active-room pointer. The composer control is now content-sized (7.35rem wide, 2.2rem high), centered in its column, and does not request full-column width. It retains the vivid orange/pink/purple gradient and visible keyboard focus treatment; the visible label remains `✦ محادثة جديدة`.
- The confirmation is now emitted only after an explicit New Chat action through `st.toast(..., duration=5)`. A one-shot pending ID is consumed before the next rerun, preventing duplicate notifications or restarting the five-second timer. Restoring the encrypted selected room on a later app reopen does not create a new-chat toast.
- Added unit coverage for one-shot/explicit-only toast behavior and a real 390×844 browser acceptance that verifies the composer button is visible, compact, pointer-activatable, and remains present after activation; the exact confirmation text appears and auto-hides.
- The prior exact-head CI on PR #538 head `9e08e582a3056843807817d4dcefb92a03ce43a8` passed full regression/release packaging (run #52241438681). The same head's phone-viewport job passed, but the combined Mobile/Auth browser workflow failed in its separate encrypted-session logout/account-switch test: the visible logout click returned without clearing the browser envelope. Auth live acceptance, Auth refresh-token, RLS, Voice and public app-shell Runtime Identity checks passed. This failure is retained as FAILURE, not reclassified as an application PASS; all applicable gates must pass on the final updated head before merge.
- Latest recorded Cloudflare account-wide evidence remains the 2026-12-06 read-only snapshot, PARTIAL_UNVERIFIED. No new account/billing/usage read was made and no Free-tier/zero-billing inference is claimed. Strict $0 / no Paid fallback / no Local Engine remain unchanged.
- Current branch head before this documentation update: `5e46e18e9843120941db7687fa2fda9394563d2f`. The documentation update itself is evidence/continuity only. Production is unchanged; no deploy, app restart, secret, billing, provider, Auth/RLS policy, Supabase schema/data or hosting mutation occurred here.
- Required next step: synchronize PR #538's exact-head continuity field and validate the final updated head through full AI Council CI/release ZIP/SHA, mobile phone viewport + Auth UI, live Auth/refresh, RLS, Voice and Runtime Identity workflows. Merge only if all applicable required gates pass and final review finds no unresolved blocker. After merge, independently compare Production HEAD and collect a fresh owner Runtime Identity for the exact merge SHA before calling the change live.


## 2026-12-28 PR #538 mobile acceptance selector correction

- Exact PR source head `a421f611dfb3d2daec8b6f17ac36fc295ecf1f78` passed AI Council CI/release packaging: run #52243414580; full regression `1,784 passed, 3 skipped`; release ZIP round-trip and SHA-256 verification passed; candidate SHA-256 `c0aedc859c476858b2f56925f3967e0d62effcd074ddbc3adc85c7400d986263`; artifact ID `18030065067`, digest `2f2e43be59c65df9102a04dfc55b802728c4c65d4333ddf0ede9cf472ab87ea1`.
- On that same head, phone browser acceptance reached the new button assertion, then failed because the CSS selector `.st-key-council-composer-new-chat-control button` matched two nested DOM buttons (the same visible control wrapper/button structure), producing a Playwright strict-mode violation. The DOM failure log showed exactly one button named `✦ محادثة جديدة`; the failure did not show the app hiding/removing the action. Mobile screenshots/diagnostics are attached to artifact #18029320939. Do not reclassify the run as PASS; test selector was corrected on the next source head to use the first actual rendered button node.
- The selector correction is test-only: no Streamlit widget, CSS, application behavior, Auth/session, encrypted persistence or conversation data logic changed in this step. A new exact-head mobile/Auth and complete set of release gates must validate the updated branch.
- Auth live acceptance #52243390533 completed SUCCESS; Auth refresh #52243390575, RLS #52243390616, and Mobile/Auth browser run #52243390554 were still in progress when this record was appended. Voice #52243390541 and public runtime shell #52243390576 completed SUCCESS. Runtime inner production-SHA workflow step was SKIPPED by design for the PR candidate; the owner's live runtime report still proves current deployed Production SHA `d811be3bc795acb47b29f8af1ef7fe5eb9419faa`, not the PR candidate.


## 2026-12-28 PR #538 visible-button selector evidence

- On exact predecessor `45cce95bd8ecb11655a6b7bbb0fbfc93a09af6c4`, the phone viewport job still failed at the first-button locator, but failure artifact #18029685666 includes `mobile-acceptance-failure.png` showing the actual 390px phone screen: the orange/pink/purple `✦ محادثة جديدة` control is visibly rendered beside attachment plus and trash. Measured from the rendered screenshot, it is approximately 118px wide × 35px high; it is not missing or oversized. The first matching DOM button is hidden; a later matching button is the displayed control.
- Replaced the `.first` selector with the CSS `:visible` selector for initial and post-toast checks. This is a browser-test-only correction; no app/CSS/UI source was changed by this selector fix. The exact final head needs fresh mobile/Auth acceptance and all other gates.


## 2026-12-28 PR #538 final UI acceptance checkpoint

- Application and browser-test candidate source head: `25a0d37fc3060416899971e9e5f099eadc3f64bc`. The latest test-only selector correction uses `button:visible`, avoiding the hidden-first DOM copy. The phone viewport workflow phone job #161559659624 PASS: 3 passed in 23.84s. This verifies visible compact New Chat action, tap activation, one-shot confirmation, automatic dismissal within the five-second window, and button remaining visible.
- AI Council CI run #52243991184 PASS: 1,784 passed, 3 skipped; HOTFIX164.30 release candidate ZIP round-trip and SHA-256 verified. Candidate SHA-256: `08502ce8b953fd8787ce49e350aacc7a69857ca2a058dd20342133f7dab173fd`; artifact #18028702304, uploaded digest `dbf3d79b86e77653e66234106a9407f7172430e87c4ff0f14978b1690168cb44`.
- Live Auth #52243942099 PASS; Auth refresh #52243942019 PASS; RLS #52243941925 PASS; Voice #52243942054 PASS; public app shell Runtime Identity #52243942021 PASS. The Runtime Identity workflow's inner check of the deployed Production SHA vs PR candidate was SKIPPED, as expected for an unmerged PR.
- **Unresolved required blocker:** the separate encrypted-session/logout/account-switch browser acceptance job #161559659136 in Mobile/Auth workflow #52243942028 FAILED. It created a new room and observed its encrypted envelope persist; after a real pointer click on the authenticated sidebar logout control, browser localStorage still contained the encrypted entry and the page still displayed the authenticated account/logout control (`browserSessionCleared=false`, `hasLoginHeading=false`, `hasLogoutButton=true`, no Streamlit exception). This is not waived and must be fixed/retested before merge; no Auth/session or RLS weakening is permitted.
- Production stays `d811be3bc795acb47b29f8af1ef7fe5eb9419faa`; the owner-supplied PID 246 Runtime Identity report identifies this same Production checkout. PR #538 remains open and unmerged; none of these candidate checks proves deployment.
- Cloudflare account-wide evidence remains PARTIAL_UNVERIFIED (latest recorded snapshot 2026-12-06). No additional usage/billing read and no Free-tier/zero-billing claim. Strict $0 / no Paid fallback / no Local Engine retained; no secrets, provider settings, billing, hosting permissions, schema/data, RLS or Production change.
- A PR #538 conversation comment ID `8142316898` records this result. Latest Issue #79 comment remains `8140730435` until separately updated. Merge is BLOCKED by the Auth UI logout/account-switch acceptance; after correction, rerun required exact-head gates, review the full final diff, then independently verify Production HEAD and a fresh owner Runtime Identity for the merge SHA.

## 2026-12-28 — PR #538 Auth logout callback-order follow-up

- Production gitops-v0.4-final remains d811be3bc795acb47b29f8af1ef7fe5eb9419faa. PR #538 remains OPEN/UNMERGED; this follow-up is candidate-only.
- The latest reproduced Auth browser failure remains preserved: after the authenticated sidebar logout click, the encrypted browser envelope remained and the UI still showed the authenticated account; no Streamlit exception was observed. That failure does not establish whether the click was lost or the browser-session bridge failed.
- Read-only source tracing found the sidebar Logout action was handled in the post-render if-st.button branch, while ensure_supabase_auth(st) is evaluated earlier in the same script. A pending Auth component rerun can therefore prevent the app from reaching that branch. This is a concrete ordering risk, not a proven retrospective explanation of the prior run.
- Candidate change 3a7f5b1ce4c3f7a1c921467e513e5bcdeb6702b4: replace the conditional branch with a Streamlit on_click callback, which executes before the next script run and its early Auth gate. The callback preserves the existing logout_supabase_user(st) path (Supabase local-session revocation attempt, server-side session/account-state clearing, and operation-ID-bound encrypted-browser clear); it also retains backup cleanup and restore-uploader nonce rotation.
- Added a focused callback regression in tests/test_council_mobile_ux.py. Auth policy, Fernet envelope, recovery logic, account ownership checks, RLS, Supabase schema/data, and Message→Request→Round behavior are not relaxed or replaced.
- Exact-head CI, phone viewport, and Auth UI encrypted logout/account-switch checks must be run on the final synchronized PR head. Previous Auth UI failure remains FAILURE until an exact-head rerun passes; no merge/deploy is permitted before all required gates pass.
- Strict $0 remains in force. Cloudflare account-wide evidence remains PARTIAL_UNVERIFIED; no billing, secrets, provider, hosting, permissions, or Production settings were changed.

## 2026-12-28 — PR #538 exact-head acceptance after logout callback correction

- Candidate branch source head under test: 2746ead35858d64d608d5a6e2bf918625367f5fb. Application callback fix: 6eddc3834c743e137a55494efb2029bab6cf7a81; focused regression commit: 3a7f5b1ce4c3f7a1c921467e513e5bcdeb6702b4. Production remains d811be3bc795acb47b29f8af1ef7fe5eb9419faa; PR #538 is still OPEN/UNMERGED.
- Exact-head AI Council CI run 52247134953 PASS: continuity preflight PASS, 1,785 passed / 3 skipped, release ZIP round-trip PASS and SHA sidecar verified. Candidate ZIP SHA-256 7529e5ef2cd65f74fd66969cb1ccb2db1840841376b71fdea68fb1443d6c4143; artifact ID 18029917384; uploaded artifact digest 9514b9802b6e8d6093222cfe2760382eba78621cd66c54eac4bb29272e85d431.
- Phone viewport job 161569705969 PASS: 3 passed in 23.53s. It verifies the visible compact composer action, activation, exact confirmation behavior and auto-dismissal.
- Auth UI browser job 161569706288 PASS: 2 passed in 21.14s. The exact encrypted-envelope logout/account-switch test now passes; logout removes the encrypted browser record and returns to login before account B signs in, with no account A identity or draft leakage. Authenticated startup median was 1,925.6 ms (the 2-second target was met in this run).
- Supabase Auth live acceptance run 52247106618 PASS. Supabase local PostgreSQL RLS/two-account isolation run 52247106687 PASS (versioned migrations applied; PostgreSQL RLS tests returned PASS). Voice virtual-microphone run 52247106708 PASS. Public Streamlit shell Runtime Identity run 52247106670 PASS; the Production-vs-PR exact-SHA inner check was correctly SKIPPED while the PR remained unmerged.
- Auth refresh-token live acceptance run 52244676355 PASS. The refresh workflow's in-scope source/test files are unchanged at candidate head 2746ead (same blob SHAs for supabase_auth.py, supabase_streamlit_auth.py, scripts/test_auth_refresh_live.py and tests/test_supabase_streamlit_auth.py). A later duplicate event run 52247106673 remains pending with no job created; it is not represented as a new PASS. The successful run remains applicable because no files in its test scope changed.
- An earlier CI event run 52247106608 failed only the mandatory preflight due to the stale body SHA at event time. The later exact-head run 52247134953 passed preflight and the complete regression/package job; retain the earlier failure as superseded, not as a code-test failure.
- The prior Auth UI failure at job 161561894524 is resolved by the callback ordering change and is not waived: the subsequent exact-head real-browser run 161569706288 passes. The callback calls the existing logout path; no Auth/session encryption/recovery/RLS protections or account ownership checks were reduced.
- Merge remains contingent on final PR-head/body synchronization and exact current status verification. After merge, verify Production gitops-v0.4-final HEAD and require a fresh live Runtime Identity matching the exact merge SHA. Strict $0 remains; Cloudflare account-wide evidence remains PARTIAL_UNVERIFIED. No paid APIs, secrets, billing, provider, hosting permission, Cloudflare configuration/traffic, Supabase schema/data, or Production settings were changed.


## 2026-12-28 — Green compact New Chat styling candidate

- Exact Production base: `gitops-v0.4-final` at `75df575bfed60c17c585be62b45507462f5b2846`. The owner-supplied live Runtime Identity report from 2026-12-28 10:51 AST identifies the same checkout; HOTFIX123 Release Identity Gate=PASS, Runtime Match=True, public runtime probe=PASS, and source bundle complete. The report records module import in 0.4721s and module-ready-to-app in 7.408s; browser first-contentful-paint was 1.748s and the composer became visible at 11.367s after navigation.
- New isolated branch: `ux/green-compact-new-chat-20261228`, created from the exact Production base above. Source-only scope: the composer New Chat button now uses a green gradient (`#047857 → #059669 → #15803d`), green hover gradient (`#059669 → #10b981 → #16a34a`), green shadow/focus treatment, and width `7.1rem` instead of `7.35rem`. Its height, label, font size, hit target behavior and action remain unchanged.
- The original sidebar New Chat button is preserved. The composer button still creates one independent room and persists its encrypted active-room pointer; the five-second one-shot confirmation is unchanged. Auth/session/logout/recovery, RLS, encrypted ownership, history, Message→Request→Round, providers and dispatch are not modified.
- Updated regression assertions in `tests/test_council_mobile_ux.py` for the green default/hover/focus palette and compact width. Updated `tests/browser/test_mobile_acceptance.py` to inspect the computed rendered green gradient, white text and 108–116px button-width interval on the phone viewport.
- This is a candidate branch only. Exact-head CI and mobile acceptance are required before any merge. No merge, deployment, Streamlit restart, provider call, Supabase mutation, secret/permission change, billing change or Cloudflare operation occurred.
- Latest Cloudflare account-wide evidence remains `PARTIAL_UNVERIFIED` (latest checkpoint 2026-12-06, retained in Issue #79 comment `8143275579`). No account-wide Free-tier, zero-billing or actual Workers AI usage claim is made; strict $0 / no Paid fallback / no Local Engine remains in force.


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

## 2026-12-29 — Owner-mandated Independent Auditor isolation

- Immutable Acceptance Baseline remains pinned to commit `0d636f59ba8a79bbe011a4d68d4ba733fda3c646`, blob `0c2958a4c6886a5a169c68c131cd087067b50284`. It is not modified.
- Production base reviewed directly: `gitops-v0.4-final` at `792154d4e8e918ba7f4dfe392db8d98675fa6bfc`. Prior owner directive and concrete coupling review are recorded in Issue #79 comment `8165723599`.
- Owner requires all six platform axes to remain protected: Reliability, Intelligence, Evidence, Performance, Security, and Android Usability. Independent Audit is a non-authoritative sidecar, never a control gate.
- Isolated implementation branch: `fix/independent-auditor-post-request-isolation-20261229`, based directly on the Production SHA above. Not merged or deployed.
- Source change removes synchronous `build_independent_auditor_report` and optional Crossref discovery from `_run_council`; removes all Auditor data/instructions from `build_council_chairman_prompt`; and schedules the Auditor only from the UI finalization path after `_supabase_persist_completed_chat(chat)` has been attempted and the final Request answer room has been rendered.
- Auditor execution uses one background worker with a maximum of four queued/active sidecar jobs. Explicitly opted-in Crossref metadata discovery is also kept inside this sidecar. The sidecar updates only its process-local job artifact/status; it cannot update Request/Round lifecycle state, participant output, Chairman result, prompt, dispatch, or hashes.
- If the Auditor is slow, fails, raises, has malformed output or is deferred by the sidecar capacity limit, the terminal Request remains COMPLETED and its participant/Chairman results remain intact. No new Message, Request, Round, provider call, Chairman call, review round, paid API, Local Engine or billing action is introduced.
- Important storage boundary: this first isolation slice deliberately does **not** upsert a stale full-conversation snapshot from the Auditor thread. The report is linked by exact Request ID and owner conversation/session IDs in the current process only; it is not yet durable across service restart. The existing repository saves a whole canonical conversation snapshot, so a sidecar upsert could overwrite a newer message. A durable report artifact requires a separate concurrency-safe owner-scoped update path and its own RLS acceptance; do not claim durable Auditor history until that work passes.
- Regression tests added for slow Auditor and forced exception while asserting Request terminal state, participant bytes/content and Chairman result remain unchanged; successful reports are checked as process-local additive artifacts. Chairman prompt regression asserts that Auditor payload/instructions are absent.
- Exact-head CI, security/RLS, mobile, voice, release ZIP/SHA and post-merge exact-SHA Runtime Identity are still required. No merge or deployment is claimed.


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

## 2026-12-30 — PR #555 canonical saved-answer projection recovery (candidate; not merged)

- Production `gitops-v0.4-final` was directly inspected at `ee29a6edeb9553cafbf7461cf9ba51279a9c9770`, matching owner Runtime Identity for PR #554.
- Incident Request `101ce674e2de430ab63af260fe732b8d` in conversation `64d7424313b349cab33507654c3b85f0` is canonical `COMPLETED`; both selected seats (`groq_cloud`, `cloudflare_workers_ai`) have saved `SUCCESS` results and content. The same two results are present in the saved `_streamlit_state.request_records` projection. The visible room's `UNKNOWN` / no-result status is therefore a presentation/reconciliation regression, not provider execution or data loss.
- PR #555 `fix(ui): recover saved answers from canonical request records` initially opened at application candidate head `44b3d061dc275408bf1a6a836b003dc58467cb6d`, based exactly on Production `ee29a6e...`. The source change adds a read-only canonical Request fallback to result projection and merges missing canonical Request state/selected-seat/results into a presentation-only room projection. Regression coverage asserts recovery of both Groq and Cloudflare answers from canonical records when the live session projection is stale.
- No provider dispatch/model/prompt/ordering/budget/timeout/Chairman/Auditor changes; no secrets, Cloudflare account or billing changes, Auth/RLS/schema, or production conversation writes. No live inference or quota consumption. Strict $0 and Free-only constraints remain.
- Exact-head checks opened for PR #555: AI Council CI #52678109218 stopped at the mandatory continuity preflight because the PR description lacked the required marker/metadata; regression/package steps were SKIPPED, not passed. Runtime Identity shell #52678109073 passed, with production-vs-PR check correctly skipped while unmerged; RLS #52678109168 and Voice #52678109116 passed; Mobile/Auth #52678109083 had Auth encrypted restore/account-switch PASS while phone viewport remained in progress at this checkpoint.
- No PR reviews or inline threads. Open-PR inventory checked; older answer-visibility experiments are closed and PR #554 is part of the production base. See Issue #79 comment #8209814714 for the preflight audit and exact blocker. PR #555 remains OPEN/UNMERGED; do not merge until the PR-description continuity gate, full exact-head regression/package, and exact-head mobile gate pass.


### PR #555 follow-up — projection-copy isolation
- Source follow-up commit `e01aa8d504d2f7c8cc7055805b2aebc71022b2a7` changed the Request-room projection to deep-copy both live `request_records` and canonical Request rows before merging missing result rows. This prevents the presentation merge from mutating either source list or canonical conversation data.
- Regression follow-up in test commit `c2fbf645bf1c89f6e506ff72638045e3880dccde` exercises both selected seats (Groq + Cloudflare) with a stale live projection and asserts the original chat and canonical rows remain byte/value-equivalent after rendering.
- The final PR head is subsequently synchronized in the mandatory PR continuity description; only checks tied to that exact final head can authorize merge.

---

## 2026-12-30 — Session-expired production incident and Auth recovery correction (candidate)

- Immutable Acceptance Baseline remains commit `0d636f59ba8a79bbe011a4d68d4ba733fda3c646`, blob `0c2958a4c6886a5a169c68c131cd087067b50284`; it is not edited or re-anchored.
- PR #557 was created against the PR #556 merge commit `39efb4217e2f22923a79e0c4427de94ac175cace` and merged as `3fe14c07c98118a7ceea961b32391553cfda4e3f`. Latest incident evidence/owner report is tracked in Issue #79 comment #8213586237.
- Owner reported that after the PR #556 deployment the app displayed the expired-session notice and would not open. PR #556 did not modify `supabase_auth.py`, `supabase_streamlit_auth.py`, the browser-session component, Auth settings, secrets, RLS, schema, or user conversation records.
- Source inspection confirmed a pre-existing fail-closed classification bug: `SupabaseAuthClient._request()` mapped network errors/timeouts to `SupabaseAuthError`, while `ensure_supabase_auth()` treated every such error during restore/refresh as definitive token rejection and cleared both Streamlit session data and the encrypted localStorage envelope. This could erase a still-recoverable session during a temporary Auth outage.
- The exact Auth response for the owner's incident is NOT_PROVEN: the connected Supabase unified-log source inventory in the incident window exposed `edge_logs`, `pgbouncer_logs`, `realtime_logs`, and `workflow_run_logs`, not a dedicated Auth log stream. The post-merge anonymous runtime probe returned health HTTP 200 but `RUNTIME_PROBE_CODE_BLOCK_TIMEOUT`; it is not authenticated-app or Auth evidence.
- Corrective candidate on `fix/preserve-auth-session-on-transient-supabase-errors-20261230`: introduce a distinct transient Auth exception for network/timeout, 408/425/429, 5xx, and malformed service responses. Keep the encrypted session and offer explicit retry for transient errors; only explicit invalid/revoked credentials, owner mismatch, or invalid local envelope remain fail-closed. If refresh returns a new pair but the subsequent identity read fails transiently, persist the new pair encrypted with `verified_at=0` and keep the room gated until a later Auth /user verification succeeds.
- This is deliberately a code-only correction. No Auth configuration, secret/key, password, token, session revocation, RLS, schema, Supabase data, Cloudflare, provider, billing, or Production service setting is changed. No live provider inference or Auth login/refresh request was performed by CI tests. Strict $0 remains mandatory.
- PR #557 merged at 3fe14c07c98118a7ceea961b32391553cfda4e3f after exact-head automated acceptance. Production HEAD is verified at that merge SHA; live Streamlit Runtime Identity remains unproven for the owner-confirmed MGB hostname. Required gates include full regression/release ZIP+SHA, Mobile/Auth session restore and account isolation, Voice, applicable RLS, code/review inspection, then post-merge Production HEAD and fresh owner Runtime Identity.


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


## Owner mandate — moderator role, external access request, and performance guardrails (2027-01-01)

- The owner reiterates that ChatGPT in the ongoing conversation should act as an **external AI Council moderator** when the owner supplies participant answers: preserve original provider/model attribution, compare and synthesize the answers, distinguish agreement/disagreement from independently verified facts, provide evidence/citations for material claims, label uncertainty and unresolved questions, and prepare the result for the owner's approval. Do not claim owner approval before it is given.
- This is not an in-app Council seat, not an extra Chairman call, and not an automatic connection to this personal ChatGPT conversation. The user must provide the transcript/answers unless a separately approved integration is later established.
- Keep this role distinct from the read-only in-app **«كيف بُني هذا الحكم؟»** provenance ledger and the retired live Independent Auditor. The evidence ledger shows where the Chairman's judgment came from; it is not independent truth verification and must not be used to restore the Auditor.
- Historical external-access discussion is unresolved: the user recalls a request to Google, while the supplied historical assistant text names OpenAI and discusses remote-hosted **Sign in with ChatGPT / ChatGPT plan usage**. These are distinct tracks. The two connected Gmail accounts were searched read-only on 2027-01-01; no matching official Google/OpenAI support acknowledgement or outbound AI Council request was located. Product newsletters/notices and automated ChatGPT progress emails are not vendor-case evidence. The request destination, case ID, submission date, and acknowledgement are NOT ESTABLISHED. Do not call this an approval or activated entitlement.
- Do not begin OAuth, token handling, OpenAI Responses API calls, new provider integration, or a vendor follow-up until the original request/acknowledgement and current official eligibility/approval are verified. Strict $0/no-paid-fallback/no-Local-Engine remains in force; no consumption of paid plan allocation or API billing by assumption.
- Performance remains a separately protected owner-approved objective: independently diagnose (1) room opening, (2) saved-history listing/selection and complete snapshot hydration, and (3) Runtime Identity report generation vs clipboard copy. Preserve all conversation records/content/checksums, ownership/RLS, encrypted active pointer, auth/session recovery, Message→Request→Round, participant answers, Chairman call count, voice and Send behavior. Never trade correctness or function for apparent speed.
- Detailed decision, mailbox-search boundaries, performance telemetry and guardrails: see AI_COUNCIL_OWNER_MODERATOR_AND_EXTERNAL_ACCESS_2027-01-01.md.
- Current protected Production SHA and owner Runtime Identity are both fa678fbf9a16b9b5ca81f70d7481ad070a439ef7; HOTFIX123 PASS, Runtime Match=True, complete source bundle and Public Runtime Probe PASS. Immutable Baseline is unchanged.

## Owner Runtime Identity and room-opening diagnostic update — 2027-01-01

- Protected Production `gitops-v0.4-final` = `1609413e93c9a81ddbdb5a66b40137b7dc6a36e9`. Owner in-app Runtime Identity (PID 244) reports the exact SHA via `git_rev_parse_HEAD`, HOTFIX123 PASS, Runtime Match=True, complete HOTFIX164.30 source bundle, Public Runtime Probe PASS and probe/attestation match true. The previously failed anonymous runtime workflow #53045401369 remains historical FAILURE; the later owner report is separate live proof for this same SHA.
- Owner report's browser telemetry: FCP 2,004 ms; app shell 2,430.3 ms; room title 5,265.6 ms; composer/Send 8,156.4 ms; native textarea DOM insertion 11,602.2 ms and visible at 11,610.6 ms (8.4 ms insertion-to-visible). Fourteen long tasks total 5,569 ms (max 714 ms); six overlapped the composer wait for 2,835 ms (max overlap 559 ms). Attribution to a responsible script/module is not yet established.
- Server telemetry: process→main import start 9.828 s; import duration 0.4016 s; module-ready→first app script 7.0406 s; process→first app script 17.278 s. First completed normal room script took 2.2875 s, including 1.9329 s in latest saved conversation restore. Later completed room scripts took 0.0675 s and 0.0863 s. Supabase recovery readiness and saved-session revalidation each reached about 1.13 s in this sequence. Do not generalize this single sample to every open.
- History was not opened in the supplied browser sample (`history_panel_status=NOT_RENDERED`, history load phase `DEFERRED`); no full History-load timings were captured. Runtime Identity panel generation and clipboard durations also remain unmeasured separately.
- Detailed event, measured fields, limitations and next diagnostic order: `docs/AI_COUNCIL_PERFORMANCE_DIAGNOSTIC_2027-01-01.md`.
- No application/source/config/data changes were made as a result of this report. Strict $0 and all existing history, ownership/RLS, session, Message→Request→Round, model, Chairman, voice and Send invariants remain.
- Immutable Acceptance Baseline unchanged: `0d636f59ba8a79bbe011a4d68d4ba733fda3c646` / blob `0c2958a4c6886a5a169c68c131cd087067b50284`.


## Owner-approved performance instrumentation candidate — 2027-01-01

- Candidate branch `perf/runtime-diagnostics-history-map-20270101` starts from Production `01a9173ac16e11741f70e320890b01e2f49eee8b`; the live owner Runtime Identity supplied for that Production SHA passed HOTFIX123, Runtime Match, complete-source-bundle and Public Runtime Probe checks.
- Candidate app diff is restricted to the advanced Runtime diagnostics report builder and a click-gated browser timing observer. It appends separate timing telemetry while retaining the original report lines and source identity JSON. The hash/attestation path still runs in full and fail-closed; no cache or bypass is introduced.
- Browser timing uses only the expander open event, a generation attribute on the existing copy control, visibility, `performance.now()`, a bounded observer lifetime and allowlisted numeric/status fields. No prompts, text, URLs, secrets, tokens, browser storage or Auth state are inspected or exported.
- A source-level saved-History dependency audit is added at `docs/AI_COUNCIL_HISTORY_DEPENDENCY_AUDIT_2027-01-01.md`. Full chat records are required by current selection/hydration, voice cleanup, delete, backup/export, restore, security-audit and Council execution paths. No change to history loading or `st.session_state.chats` is part of this candidate.
- Production remains at `01a9173ac16e11741f70e320890b01e2f49eee8b` at this checkpoint. The candidate has not been merged or deployed. Exact-head CI, Mobile/Auth, Voice and RLS acceptance is required before any merge. Post-merge verification must independently check Production HEAD and owner Runtime Identity for the merge SHA.
- Immutable Acceptance Baseline remains `0d636f59ba8a79bbe011a4d68d4ba733fda3c646` / `0c2958a4c6886a5a169c68c131cd087067b50284`. Strict $0 and all Auth/RLS, persistence, model, Chairman, voice and Send invariants remain.

## 2027-01-01 — Production PR #576 live measurement result

- Protected Production `gitops-v0.4-final` and owner in-app Runtime Identity both report exact merge SHA `5b1c3b2bfb19e83bc690b70f2f95a1c1ec0b1da2`; HOTFIX123 PASS, Runtime Match=True, source bundle complete and Public Runtime Probe PASS. Source bundle SHA `0050a9fa237f739f22320b6b1cdeaa79bbfe7aad344ffd8125e7a93fdb94a0c3`; probe module SHA `a990f2af935c31556598c39d0838def90b4bbdd43e918ddf392bf6e54baf8e29`.
- Runtime diagnostics report builder = `0.0173s` total (`build_public_runtime_identity()` `0.0164s`, identity validation `0.0000s` at report precision, payload assembly `0.0009s`), `integrity_checks_skipped=false`. Browser click→expander-open `31.9ms`; click→new report-copy control visible `1,962.9ms`; clipboard duration remains unmeasured.
- Explicit saved-History load = `12.428s`: ID listing `1.7262s`, four full snapshot batches `7.7240s`, chat hydration `2.9742s`, session merge `0.0004s`. Subsequent visible History-list render = `58.6ms` and `75.4ms` (two attempts / `0.134s` total). Full snapshot transfer and hydration, not list rendering, dominate this server-side load.
- No change to the History loading contract or `st.session_state.chats`; the complete-history dependency audit remains applicable. No change to Council room or model/Chairman/Auditor/Send/voice behavior.
- Owner report includes one `latest_saved_conversation_restore` ERROR (`1.3335s` max) followed by SKIPPED statuses; restore is not certified PASS by this evidence.
- Post-merge anonymous public Streamlit runtime workflow #53053749469 failed after 15 attempts with `RUNTIME_PROBE_CODE_BLOCK_TIMEOUT` although health returned HTTP 200/ok. This is distinct from owner-authenticated exact-SHA Runtime Identity PASS; retain it as an open anonymous probe access/render residual, not a Production SHA mismatch.
- Exact-Production core CI/release/ZIP, HOTFIX164.15/.16/.17, Mobile phone viewport and Voice virtual-microphone workflows for merge SHA were SUCCESS. The live owner Runtime Identity independently confirms the running application SHA. No manual reboot or hosting change was performed.
- Next decision: do not tune runtime hash construction. Preserve full History validation; any future redesign must separately handle every active/delete/voice/export/restore/security/Council consumer. Strict $0 and immutable Baseline unchanged.
 
## 2027-01-01 — Startup module-to-runner handoff diagnostic candidate

- Owner supplied PID 246 Runtime Identity for exact protected Production `f0147564c8f4b4885a132e54bd4a15bb973c3dc8`: `git_rev_parse_HEAD`, HOTFIX123 PASS, Runtime Match=True, complete source bundle, Public Runtime Probe PASS and matching attestation. Runtime diagnostics build was `0.0142s`; full public identity build `0.0138s`; validation PASS; integrity checks not skipped.
- The report measures `44.1707s` from module-ready (`2027-01-01T02:26:11.248Z`) to first app-script entry (`02:26:55.419Z`), while main import itself is `0.3883s` and module definition `0.011s`. The source marker is at the end of `main.py` immediately before `run_app()`. Existing evidence cannot distinguish thread scheduling / Streamlit runner handoff from CPU work during this interval.
- A narrow isolated candidate branch `perf/startup-runner-handoff-diagnostics-20270101` starts from exact Production SHA `f0147564c8f4b4885a132e54bd4a15bb973c3dc8`. It measures wall time, same-thread CPU time only when thread identity matches, and process CPU time at this exact handoff. Raw thread identifiers are not exported.
- Only the existing Runtime diagnostics build telemetry JSON receives a fixed-schema nested projection; the final Runtime source identity JSON line and existing report structure remain unchanged. Three focused tests cover same-thread clocks, cross-thread handling, and invalid measurements.
- This is measurement-only. No application flow, widget/UI, session or Auth logic, active-chat restore, full History, persistence, providers, Chairman, participant results, Message→Request→Round, voice or Send are changed. No API/provider inference or production data mutation.
- Mandatory exact-head CI, mobile/Auth, Voice and RLS checks remain required before any merge. The immutable Acceptance Baseline remains `0d636f59ba8a79bbe011a4d68d4ba733fda3c646` / blob `0c2958a4c6886a5a169c68c131cd087067b50284`. Latest Issue #79 checkpoint before this candidate: `8263787509`. Strict $0; no paid APIs, Local Engine, secrets, billing, permissions, Cloudflare or Supabase changes.


- Implementation safeguard: first-run handoff diagnostics are retained inside the existing startup phase metrics report immediately after first-run registration, before the Auth gate can return. Later reruns cannot replace this value; a missing first-run metric stays NOT_PROVEN. The existing startup telemetry object is already covered by the Auth-session preservation regression.

 
## 2027-01-01 — Active restore failure classification candidate

- Owner PID 247 Runtime Identity matches protected Production `03e8607c274aa0ac6a761a3402b55d39e3ef0732` with HOTFIX123 PASS, Runtime Match=True, complete source bundle and Public Runtime Probe PASS. Latest owner telemetry contains one `latest_saved_conversation_restore=ERROR` (`0.9921s`); later phase is SKIPPED. The restore is not marked PASS.
- The `57.1305s` module-to-first-script wall interval consists of `38.441s` before browser navigation plus `18.688s` from navigation to first app script. Module import is `0.4469s`; process CPU across the measured handoff is `2.4777s` and thread identity changed. Do not optimize Python import or bypass the Streamlit/Auth lifecycle based on this interval.
- Branch `perf/classify-active-restore-failure-20270101` is a measurement-only candidate from exact Production HEAD. It adds fixed allowlisted restore error categories to existing bounded startup diagnostics, without exporting raw exception text or changing restore/auth/send behavior. Exact-head tests and review are pending.
- Existing browser long-task totals (`2.960s` over 17 entries) have no source attribution; no library or component is identified as the cause. Do not make a speculative dependency/UI change.
- No production mutation or deployment occurred. Strict $0 and immutable Baseline `0d636f59ba8a79bbe011a4d68d4ba733fda3c646` / `0c2958a4c6886a5a169c68c131cd087067b50284` unchanged.

 
## 2027-01-01 — PR #579 production identity and active-restore telemetry follow-up

- PR #579 was squash-merged as `f754e7ed290fae48dda733eed8b82cffa04035b9`; protected `gitops-v0.4-final` and the owner’s fresh PID 246 Runtime Identity both match this exact SHA. HOTFIX123 PASS, Runtime Match=True, Public Runtime Probe PASS, source bundle complete, and integrity checks not skipped. Source bundle SHA-256: `161e2b641848d3eb020d878b3229efaa830efc6c6b1f4056fa2e9942d4bc5f30`.
- Exact merge-SHA AI Council CI, HOTFIX164.15/.16/.17, Mobile and Voice checks are SUCCESS. PR #579 pre-merge additionally passed full suite (`1,891 passed, 3 skipped`), ZIP/SHA, Auth login/encrypted restore/account switching and isolated Supabase RLS.
- Owner’s 2027-01-01 PID 246 performance report: Runtime identity build `15.4ms`; main import `0.3983s`; module-ready→first app script `44.5941s` (thread changed; process CPU `3.6272s`); FCP `3.476s`; composer native textarea visible `8.9935s`; textarea insertion→visible `8.5ms`. Compared with the prior owner sample (FCP `18.808s`, composer `28.4576s`), first content and composer are materially earlier. Existing long-task telemetry is aggregate and cannot identify a responsible script/package.
- Auth recovery readiness was `1.7642s`, Auth ALLOWED and saved session valid. Preserve this security ordering.
- One restore ERROR (`0.9051s`) still occurred; the later run skipped restore. PR #579’s fixed classifier is present in the deployed source, but the run-2 phase event contains no category. The restore is not PASS and its cause remains unknown.
- Anonymous public live-SHA workflow #53084276525 failed after 15 attempts with `RUNTIME_PROBE_CODE_BLOCK_TIMEOUT`, health HTTP 200, runtime SHA NOT_PROVEN. This does not override the owner-authenticated exact-SHA Runtime Identity PASS. Keep the two evidence sources distinct.
- Candidate `perf/return-restore-diagnostic-outcome-20270101` changes only diagnostic transport: a local allowlisted category result is returned from restore and passed into existing startup telemetry instead of using a transient SessionState key. No restore/Auth/Send/History/persistence/provider/UI behavior changes. Tests verify timeout/repository classification and explicit handoff without session-state mutation.
- No production Auth/RLS/schema/data, secrets, Cloudflare, billing, permissions, hosting or provider changes. Strict $0; immutable Acceptance Baseline unchanged.


## PR #580 first CI attempt — test expectation correction — 2027-01-01

- First push CI run `#53086552216` completed the full regression attempt with `1,891 passed, 3 skipped, 1 failed`. The only failure was the source-order assertion `test_latest_restore_runs_after_first_room_title_but_before_sidebar_and_active_chat`, which still searched for the former direct restore-function call after the candidate intentionally routed it through `_restore_latest_saved_conversation_with_diagnostics()`.
- This was a stale test expectation, not an observed application/runtime regression. The follow-up commit changes only that source-level assertion to verify the wrapper remains between the room title and sidebar; the restore execution semantics remain unchanged. Exact-head CI must rerun on the corrected SHA; the failed attempt is retained, not relabelled PASS.
- No Production source, hosting, Auth/session, Supabase data, secrets, billing, Cloudflare or provider configuration was changed.
## 2027-01-01 — Optional LoAF startup diagnostics

- Production base at start: 15575676990921407bab95d47c5d490d4e73d91a; immutable Acceptance Baseline remains 0d636f59ba8a79bbe011a4d68d4ba733fda3c646 / 0c2958a4c6886a5a169c68c131cd087067b50284.
- Added a bounded optional Long Animation Frames observer to the existing browser startup telemetry. The original v5 startup schema and existing Long Tasks observer are preserved; LoAF is a separately versioned nested diagnostic record.
- Captures aggregates only (frame/script duration, blocking/render phases, allowlisted callback-type and frame-context counts); no script URLs, function names, invoker strings, user content, form values, session/Auth state, or raw Performance entries are retained or exported.
- Feature detection and an explicit UNSUPPORTED state protect browsers without LoAF support. The 15-second observation window and per-frame script-entry cap bound overhead.
- This is diagnostics only: no UI behavior, authentication, recovery, restore, History, persistence, Message->Request->Round, participant/Chairman calls, Send, voice or provider execution changed. See the Performance Diagnostic record for limitations and browser-API references.

## 2027-01-01 — LoAF phone acceptance schema coverage

- PR #582's phone-viewport browser acceptance now asserts that the existing startup telemetry v5 contract contains exactly the original fields plus the versioned LoAF record.
- The nested LoAF record is checked for its exact allowlisted field set, schema/version, supported status values, non-negative numeric aggregates, truncation flag type and exact callback/window enum bucket keys.
- The test does not require LoAF support from every browser: UNSUPPORTED is an accepted safe result. It does not trigger a provider call or use user data.

## 2027-01-01 — LoAF telemetry snapshot/copy comparison

- The phone acceptance compares the nested LoAF telemetry between the browser snapshot and the later copy action as a live monotonic stream, not as a byte-for-byte immutable snapshot.
- Counts and duration aggregates must stay monotonic; observer state may advance from OBSERVING to COMPLETE; truncation may switch from false to true only. Duration comparisons allow 0.051 ms for the one-decimal copy projection. Fixed keys, enum buckets, schema and types remain exact.


## Owner Runtime Identity and LoAF telemetry correction candidate — 2027-01-01

- Owner-supplied live Runtime Identity now matches protected Production `gitops-v0.4-final` at `567883c6ee46b7b0876e119e3bcf7b0bcdc3219b` (PID 247; HOTFIX123 PASS; Runtime Match=True; complete source bundle; Public Runtime Probe PASS; integrity checks not skipped). Immutable Acceptance Baseline remains `0d636f59ba8a79bbe011a4d68d4ba733fda3c646` / `0c2958a4c6886a5a169c68c131cd087067b50284`.
- The new browser report records FCP 3.064s, composer panel insertion 6.294s, native textarea insertion 7.067s and visibility 7.072s. Long Tasks total 4.061s with a maximum 875ms. The single LoAF script is classified `module_script` (874.4ms); exact script/package attribution is unavailable, so no frontend dependency upgrade or UI rearrangement is justified.
- Source audit found a telemetry arithmetic defect: `renderStart === 0` means the frame had no rendering update, but the prior calculation subtracted zero from the absolute frame-end timestamp and mislabeled that timestamp as render duration. This candidate corrects the sentinel handling only and adds a focused regression test.
- Candidate branch: `perf/fix-loaf-zero-renderstart-20270101`; exact Production base: `567883c6ee46b7b0876e119e3bcf7b0bcdc3219b`. No production merge/deployment is claimed at this candidate checkpoint.
- Scope is restricted to browser LoAF diagnostic calculations, a source-regression test, and diagnostic/continuity documentation. No UI, application lifecycle, Auth/session, restore, Saved History, Send, Voice, provider, Chairman, Auditor, persistence, Message→Request→Round, data, secrets, Cloudflare, billing, permissions, or hosting changes. Strict $0; no API/provider calls.
- Require exact-head AI Council CI/regression/package, ZIP/SHA integrity, and the applicable mobile browser acceptance before merge. Verify exact merge-SHA checks, protected Production HEAD, and a fresh owner Runtime Identity separately after merge. Do not repeat unrelated successful gates without a code-relevant trigger.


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
