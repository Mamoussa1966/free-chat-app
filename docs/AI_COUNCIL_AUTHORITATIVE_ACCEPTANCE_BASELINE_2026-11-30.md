# AI Council — Authoritative Acceptance Baseline (2026-11-30)

> This is the current durable engineering baseline. It supersedes earlier progress summaries and older status text where those conflict. Verify the linked exact-run evidence before changing a completed item. Do not repeat successful tests unless source/configuration changes or a real regression occurs.

## Source of truth
- Repository: `Mamoussa1966/free-chat-app`
- Production branch: `gitops-v0.4-final`
- Production HEAD (verified after PR #129 merge, 2026-11-30): `8768e4abcfc133717ff7fe423e05485de8e0bd17`
- Branch is protected.
- Frozen provider/core identity: `V22.1-HOTFIX123.2-SINGLE-REQUEST-DETERMINISM-LIVE-CASCADE`.
- Application release identity: `HOTFIX164.30 — DEPLOYED-COMMIT-BOUND LIVE CLOSURE`.
- This refreshed ledger is stored on evidence-only branch `evidence/acceptance/20261130-8768e4a-mobile-fix`, based on the current production commit; it is not a production commit.

## Latest release status — PR #129 merged (2026-11-30)
- User explicitly authorized review and merge of PR #129 only.
- PR #129, [Fix live 20,000-character counter in mobile composer](https://github.com/Mamoussa1966/free-chat-app/pull/129), was reviewed and squash-merged into `gitops-v0.4-final`.
- Merge commit and current production branch HEAD: `8768e4abcfc133717ff7fe423e05485de8e0bd17`. GitHub confirms the PR is closed/merged and the protected production branch points to this exact SHA.
- The merge changes only three files: `main.py`, `tests/browser/test_mobile_acceptance.py`, and `tests/test_council_mobile_ux.py`. The application change adds `max_chars=MAX_PROMPT_CHARS` to the Streamlit text area and explanatory Arabic help; it removes the stale Python caption count. The independent server-side `len(prompt) > MAX_PROMPT_CHARS` guard remains before continuation, Request, Round, Bridge and provider-dispatch work.
- Runtime dependency is pinned to `streamlit==1.66.1`, the version validated with the native `max_chars` browser-side counter.
- Exact merge-commit checks succeeded:
  - AI Council CI / release package: [#46488759161](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46488759161) SUCCESS.
  - Mobile phone-viewport browser acceptance: [#46488759567](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46488759567) SUCCESS.
  - HOTFIX164.15 release/regression gate: [#46488759184](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46488759184) SUCCESS.
  - HOTFIX164.16 Bridge evidence closure: [#46488759213](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46488759213) SUCCESS.
  - HOTFIX164.17 per-Request Bridge proof: [#46488759281](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46488759281) SUCCESS.
- The post-merge virtual microphone smoke [#46488759175](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46488759175) also completed SUCCESS; this run is ancillary to the composer fix and matches the prior exact-head voice acceptance.
- The mobile browser test on the merged SHA verifies live `20000/20000` display, refusal of the 20,001st character, all three audit panels closed by default, and no horizontal overflow at simulated 390×844 viewport. This remains browser evidence, not proof from the user's physical handset.

## Non-negotiable engineering constraints
- $0 only. No paid API/provider, paid fallback, local engine, dynamic model discovery, billing change, paid runner top-up or project upgrade.
- Official provider APIs only, explicit Free-model allowlists, no implicit dispatch to unselected providers.
- Production writes, Auth/RLS changes, operator enrollment changes, secrets changes and Worker deployment require a specific verified defect and a safe isolated plan; none is authorized by this ledger.
- Never place secrets, passwords, OTPs, API tokens, JWTs, refresh tokens or cookies in chat, logs, commits or reports.
- Read-only diagnostics must not create Message/Request/Round/Bridge records or trigger provider calls.
- Never repeat a successful live test only to generate a newer timestamp.

## Historical deployed-commit closure — prior production SHA 487fd1d (not the current SHA)
- Fresh app-generated attestation: `2026-11-30T15:34:06Z`.
- App-observed `git_rev_parse_HEAD` and current production branch HEAD both equal `487fd1d24d8cac2180a76102725ef4c5a8e07569`.
- Complete nine-file source map; source-bundle SHA-256 `e7ab6633a493c365ffa32c8156734761cc51b17e4ee2dc7a5038dc78a950a34a`.
- Two selected canonical Requests #1 and #2 each passed Bridge proof, request/round/response binding, prepared HTTP body integrity, nine-phase sequence, and no-identity-leak checks.
- Canonical counts were 16 Messages, 16 Requests and 16 Rounds; identity chain/counters consistent; history hash stable; no audit-created records.
- Two non-target historical Requests individually remain `NOT_PROVEN` because cascade summaries and executed-model artifacts are absent. The independent gate classified these exact rows as non-target historical blockers, while both selected targets and historical-scope classification passed. Do not describe those two individual records as PASS.
- Independent closure run [#46452717606](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46452717606): SUCCESS; `targeted_scope_status=PASS`, `historical_scope_status=PASS`, no errors, and `HOTFIX164.30_DEPLOYED_COMMIT_FINAL_CLOSURE=PASS`.
- Full regression, release ZIP integrity, detached SHA-256 validation and evidence artifact upload passed in that run.

## Verified complete — production Worker Admin non-operator denial
- Dedicated test identity was checked read-only: Auth user exists, confirmed email, non-anonymous, not currently banned, and not enrolled in `private_cloudflare.worker_admin_operators`.
- Real production Auth password sign-in and `/auth/v1/user` verification passed.
- Real PostgREST RPC returned outer HTTP 200 with JSON `code=admin_access_denied` and `reason=operator_not_enrolled`.
- A read-only production audit lookup found exactly one matching record: `gateway_denied:deploy`, internal security status 403, `api_success=false`, reason `operator_not_enrolled`, expected authenticated gateway interface and matching actor.
- Probe used an intentionally empty deploy payload and was rejected before any Worker helper. No deploy operation was recorded.
- Exact production HTTP and Auth/RLS run [#46478782851](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46478782851): SUCCESS.
- Exact-head AI Council CI and release package run [#46478782865](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46478782865): SUCCESS.
- PR #128 remains Draft/unmerged; it is test/evidence wiring, not an application release. Do not merge as a byproduct of this test.
- PR #129 (live 20,000-character mobile composer boundary) is **squash-merged** into `gitops-v0.4-final` at `8768e4abcfc133717ff7fe423e05485de8e0bd17`; it is no longer Draft/unmerged. Its browser, CI, voice and HOTFIX164.15–164.17 post-merge checks are recorded in the Latest release section above. Physical Android Chrome validation is separately tracked below.

## Verified complete — authenticated storage / backup / restore
- PR #110 durable Round checkpoints is merged; its merge commit `b4883ff5f33aa721c42909a2b09a2f2baf8325e8` is an ancestor of current production HEAD (9 commits ahead, 0 behind).
- Production terminal Request/Round state monotonicity migration `20261110091030` is applied; production smoke attempts to downgrade terminal states were rejected and canonical hash remained unchanged.
- PR #80 is merged. On its final head, live test-project Auth refresh-token rotation passed for both isolated test accounts: [run #42471791300](https://github.com/Mamoussa1966/free-chat-app/actions/runs/42471791300).
- Insert-only restore and two-account RLS isolation passed: [run #42471791270](https://github.com/Mamoussa1966/free-chat-app/actions/runs/42471791270). It tested insert of missing row, skip/no-overwrite of existing IDs, idempotency, cross-owner read/list/delete/overwrite denial and scoped cleanup.
- Production logical DB export and isolated PostgreSQL 17 restore, schema/extension/RLS/row-count compare, SHA-256, AES-256-GCM/scrypt encryption, decrypt round trip and plaintext removal passed: [run #42460521449](https://github.com/Mamoussa1966/free-chat-app/actions/runs/42460521449).
- Encrypted off-site copy was verified in Dropbox: `/AI-Council-Backups/supabase-db-dump-2026-11-08.zip` (240,624 bytes). No public link was created.
- Backup snapshot had zero Storage objects. Project-level Auth/API/JWT and Edge Function secrets/settings are not contained in the database archive.

## Verified complete — mobile code/browser checks (not physical handset proof)
- PR #110 is merged; its mobile browser smoke passed at 390 × 844: [run #42788914829](https://github.com/Mamoussa1966/free-chat-app/actions/runs/42788914829).
- Follow-up mobile UI browser smoke passed at PR #126 exact head: [run #46446641797](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46446641797).
- Unit/source tests cover exact 20,000-character allowance, rejection beyond 20,000, character count/remaining display, and collapsed audit expander defaults.
- Those checks do not constitute a real physical Android Chrome acceptance.

## Other PR boundaries
- PR #125 is merged (password screening hardening). Native Supabase Free-plan leaked-password protection remains disabled by the Free plan; this is a documented residual limitation, not evidence of an unexpected application failure.
- PR #126 (saved-history ID caption) is Draft/unmerged; optional UI, not required for the core security acceptance.
- PR #127 (isolated test-project non-operator HTTP probe) is Draft/unmerged; historical test-only evidence.
- PR #128 (production non-operator HTTP test) is Draft/unmerged; required proof is already captured, but the PR remains an isolated test/evidence change.
- PR #118 autonomous Gemini agent remains paused/Draft. Do not enable unless the Google AI Studio project is verified to be Free Tier and not billing-linked.
- PR #112 Clerk pilot is superseded by native Supabase Auth; keep it isolated and Draft, do not merge or delete its test artifacts.

## Physical Android Chrome acceptance — post-merge (2026-11-30)
- The user-confirmed production runtime checkout SHA is `8768e4abcfc133717ff7fe423e05485de8e0bd17`, matching the protected `gitops-v0.4-final` branch and the PR #129 squash-merge commit.
- Following the Streamlit Community Cloud reboot, the user confirmed on a physical Android Chrome session that the native Streamlit counter is visible and updates while typing.
- At exactly 20,000 characters the counter changes to red; an attempted 20,001st character is not entered by the composer. This is a **physical handset PASS** for live counter visibility/update and the 20,000-character input boundary. The server-side length guard remains independently present in `main.py`.
- No message was sent during this test. No provider call or production conversation Message/Request/Round/Bridge mutation was performed or required.
- Separate automated mobile acceptance on the merged SHA remains successful at simulated viewport 390×844: [run #46488759567](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46488759567). The browser test covers extra-character rejection, the three audit panels collapsed by default and no horizontal overflow. The user has since confirmed the collapsed state of the three panels and that the full page fits inside the phone viewport and scrolls vertically only, with no horizontal overflow.
- The user confirmed that entering four separate lines in the physical Android Chrome composer works and the transition to the next line is functional. This is a **physical handset PASS for multiline composer behavior**. The user confirmed that all three technical audit panels (HOTFIX118, Conversation Runtime / Provenance, and V23 Security / Context / Platform Audit) appear collapsed by default on initial page view, without any click. This is a **physical handset PASS for default-collapsed audit panels**. The user also confirmed the page fits the phone viewport and moves vertically only, with no horizontal scrolling. This is a **physical handset PASS for no horizontal overflow**.
- HOTFIX164.30 deployed-commit closure for SHA `8768e4abcfc133717ff7fe423e05485de8e0bd17` is **PASS**, completed by independent workflow [#46496993439](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46496993439) using fresh read-only app evidence bound to the exact deployed source commit. Full result and artifact hashes are recorded in the final authoritative update below.

## The remaining tracked acceptance gates
- [x] Production runtime displays merge SHA `8768e4abcfc133717ff7fe423e05485de8e0bd17` and the native Streamlit counter is loaded after the app reboot.
- [x] On physical Android Chrome, the native counter updates while typing, turns red at 20,000 characters, and rejects the attempted 20,001st character without sending the message.
- [x] On physical Android Chrome, verify multiline composer behavior: user entered four lines and confirmed that moving to the next line works.
- [x] On physical Android Chrome, verify all three technical audit panels (HOTFIX118, Conversation Runtime / Provenance, V23 Security / Context / Platform Audit) are collapsed by default on page load without interaction.
- [x] On physical Android Chrome, verify the page fits within the phone viewport and scrolls vertically only, with no horizontal overflow.
- [x] Fresh read-only HOTFIX164.30 report exported from the authenticated application, retained on `evidence/hotfix16430/8768e4a-20261130-android-acceptance`, and independently closed against the exact production SHA by workflow [#46496993439](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46496993439). No new Request/Round/Bridge and no provider call occurred.

## Resume instructions for future sessions
1. Read this file first, then [Issue #79](https://github.com/Mamoussa1966/free-chat-app/issues/79), then inspect only newer evidence tied to the current production SHA.
2. Treat `8768e4abcfc133717ff7fe423e05485de8e0bd17` as the current production HEAD until GitHub reports a newer `gitops-v0.4-final` commit.
3. Do not ask the user to repeat completed Supabase credentials, password reset, backup, restore, Gemini, Cloudflare, Auth refresh, RLS, Worker Admin denial or the historical HOTFIX164.30 closure on SHA `487fd1d...`.
4. The physical Android acceptance and HOTFIX164.30 deployed-commit closure are complete. Do not repeat them unless production SHA changes or a concrete regression occurs. At each new session, read the final authoritative update and newest Issue #79 comments, then check the current production HEAD and proceed to the next unfinished objective. Do not merge or deploy unrelated Draft PRs.

---

## FINAL AUTHORITATIVE UPDATE — HOTFIX164.30 CLOSED (2026-11-30 19:37 UTC)

This section is the newest controlling status and **supersedes the earlier "remaining HOTFIX164.30 gate" and "fresh report still required" statements above**. The evidence was obtained and the independent deployed-commit closure is now complete.

### Production identity and branch immutability
- Production branch: `gitops-v0.4-final`.
- Production HEAD independently re-read from GitHub after the workflow: `8768e4abcfc133717ff7fe423e05485de8e0bd17`.
- The fresh authenticated application attestation reported the same SHA from `git_rev_parse_HEAD`, generated at `2026-11-30T19:32:29+00:00`.
- The independent workflow confirmed that the evidence-only branch was based on the exact production SHA and that production HEAD remained unchanged throughout closure: `PRODUCTION_HEAD_STABLE_THROUGH_CLOSURE=PASS`.
- Evidence-only branch: `evidence/hotfix16430/8768e4a-20261130-android-acceptance`.
- Evidence commit / workflow head: `de7d984c797535ba6978e9369223dfce61f557a5`.
- Fresh raw application report is retained at `evidence/HOTFIX164.30_DEPLOYMENT_BRIDGE_EVIDENCE.json` on that evidence branch. No production source commit was made for this evidence update.

### Fresh application evidence — read-only, no dispatch
- Attestation: `read_only=true`; `provider_api_calls_made=0); `cascade_execution=0).
- Read-only audit side effects: `new_requests=0`, `new_rounds=0`, `new_bridges=0`.
- Canonical counts at audit time: 16 messages, 16 Requests, 16 Rounds; canonical history hash remained stable.
- Explicit target Request `025b74c0d0e044ac9a54cb56d4bd85f8` (Round 1): **PASS**. All ten required artifact categories present; request/round binding, execution identity, result identity and strict live Bridge proof passed.
- Explicit target Request `947c8cd69e0c4349892423af4751a426` (Round 2): **PASS**. All ten required artifact categories present; request/round binding, execution identity, result identity and strict live Bridge proof passed.
- Strict live Bridge proof: `PASS`, exactly two selected target records, no missing evidence or failure reasons. Raw Bridge IDs/values and raw prompt/HTTP bodies were not exported.
- Two unrelated historical Requests remain individually `NOT_PROVEN`: `58f1dba1a5164b8caa12eb00be111b4c` and `6758325c035a492680030ed83a6368a7`, due to missing historical cascade summaries/executed-model artifacts. They were not silently relabeled PASS and were not substituted for either selected target.

### Independent GitHub Actions deployed-commit closure
- Workflow: [HOTFIX164.30 Deployed Commit-Bound Live Closure — run #46496993439](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46496993439).
- Result: **SUCCESS**; final assertion emitted `HOTFIX164.30_DEPLOYED_COMMIT_FINAL_CLOSURE=PASS`.
- Independent result: `status=PASS`, `live_final_closure_proven=true`, `production_head_binding_status=PASS`, `targeted_scope_status=PASS`, `historical_scope_status=PASS`, `verified_manifest_status=WRITTEN_AFTER_PASS`.
- Exact identity binding method: `EXACT_GIT_COMMIT_AND_SOURCE_BUNDLE`.
- Deployment source bundle SHA-256: `1b0f47bc482b8a9839f1614a0f281e62bf2e8f257b97fc79d1d60f7023594fc8`.
- Fresh evidence SHA-256: `949b26c66dc187052de82ad03aa7a260ff1ee0d217586a6f428e6e292add3e5a`.
- Full offline regression suite: **1,062 passed, 3 skipped**. Production core gate and frozen provider/request lifecycle contracts passed.
- The workflow created the full root-level release candidate, verified its detached SHA-256, bound it to the deployed SHA/source bundle, rechecked production HEAD and uploaded the candidate only after the final closure assertion passed.

### Release candidate and reproducible integrity records
- GitHub Actions verified candidate artifact: [artifact 15414996985](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46496993439/artifacts/15414996985).
- Artifact name: `HOTFIX164.30-deployed-commit-closure-verified-candidate`; size 950,418 bytes; GitHub artifact SHA-256: `fb5a0f612582406a40dda78c6a0ee6642a24133f1368cfd56db332e3ee0918b7`. The downloaded ZIP was independently re-hashed locally and matched this digest.
- The outer artifact contains four files: the full release ZIP, its detached checksum, the independent closure result JSON and the verified release manifest.
- Full release candidate ZIP SHA-256 (detached checksum independently recomputed and matched): `d9cb8c4b5f4ef5c08af735f5dd19950c605f2a20a7122aa40857a4d9b6305930`.
- HOTFIX164.30 release manifest SHA-256: `dd36ee8b60f164c055ba9c8ddaa41e0e48d95524a6b74829f723c5e1b0b4fa2e`.
- The full release ZIP was inspected: 548 entries and required root entries `main.py`, `conversation_store.py`, `VERSION.txt` and `tests/` are present.
- GitHub Actions artifacts expire on 2026-12-30. Their IDs/digests and the independent outcome are preserved in this durable repository baseline; do not mistake the temporary artifact-retention window for permanent archival of the binary itself.

### Physical Android acceptance and current disposition
- All five physical Android Chrome checks are complete and PASS: live counter while typing; red counter at exactly 20,000 and rejection of 20,001; four-line multiline entry; all three audit panels collapsed by default; phone-width fit with vertical-only scrolling/no horizontal overflow.
- PR #129 is merged; current production SHA is `8768e4abcfc133717ff7fe423e05485de8e0bd17`.
- **No remaining HOTFIX164.30 deployed-commit closure gate.** Do not ask the user to export the report again, re-enter either target Request ID, repeat the physical Android checks, or rerun the successful 1,062-test suite unless production source/configuration changes or a concrete regression occurs.
- For every future session: read this baseline and the newest comments on Issue #79 first; then check whether `gitops-v0.4-final` has advanced beyond `8768e4abcfc133717ff7fe423e05485de8e0bd17`. Continue from the newest recorded state only. If the production SHA is unchanged and no regression is reported, move to the next uncompleted project objective rather than replaying completed acceptance.
- No user action is currently required for this closure.

## NEXT-PHASE STATUS — ZERO-COST PROVIDER AND OPEN-PR GATES (2026-11-30)

This is a read-only follow-up after final acceptance. It does not authorize a provider dispatch, billing change, deployment, PR merge or account mutation.

### Official zero-cost provider policy snapshot
- Cloudflare's official Workers AI pricing page, last updated 2026-11-18, states that Workers Free has **10,000 Neurons/day**. The allowance resets at 00:00 UTC. On Workers Free, operations fail after the allowance is exceeded; using more requires signing up for Workers Paid, where overage is billable. The Council remains strictly Workers Free; do not upgrade, purchase AI Gateway credits or enable any paid fallback. Source: [Cloudflare Workers AI pricing](https://developers.cloudflare.com/workers-ai/platform/pricing/).
- Cloudflare's 2026-07-28 changelog explicitly lists `@cf/zai-org/glm-4.7-flash` among models still available on Workers Free, and lists several models restricted to Workers Paid. Source: [Select models now require the Workers Paid plan](https://developers.cloudflare.com/changelog/post/2026-07-28-models-require-workers-paid/). Production README currently allowlists only `@cf/zai-org/glm-4.7-flash` for the reserved Cloudflare Workers AI adapter.
- The production README requires `CLOUDFLARE_API_TOKEN`, `CLOUDFLARE_ACCOUNT_ID`, the explicit model allowlist, a Cloudflare extra-agent declaration, `CLOUDFLARE_WORKERS_FREE_PLAN_CONFIRMED=true`, and `CLOUDFLARE_WORKERS_FREE_CONFIRMED_ACCOUNT_ID` equal to the configured account ID. Importantly, these values are **operator attestations, not a live Cloudflare billing/plan API**. A matching account ID prevents stale confirmation from being reused after the account changes; it does not prove that the account is actually on Workers Free. See [production README at deployed SHA](https://github.com/Mamoussa1966/free-chat-app/blob/8768e4abcfc133717ff7fe423e05485de8e0bd17/README.md).
- Therefore, Cloudflare account-level eligibility remains unverified until the account's actual plan and billing state are inspected in the Cloudflare dashboard. Do not send a Workers AI test request merely because the config flags are present. Do not use models Cloudflare marks as requiring a paid billing method.
- Google's official Gemini Developer API pricing page lists free input/output usage for eligible models on the Free tier, but it is a limited model tier and says Free-tier content may be used to improve Google's products. Paid features and model rows must not be mistaken for Free-tier eligibility. Source: [Gemini Developer API pricing](https://ai.google.dev/gemini-api/docs/pricing).
- The production policy requires explicit operator confirmation that the exact Google AI Studio project is Free Tier and not billing-linked before Gemini dispatch. That confirmation is not inferred from the presence of an API key. Until independently confirmed, keep Gemini text and voice dispatch blocked; no Gemini API request was made as part of this follow-up.

### Open work inventory — do not merge implicitly
- PR #128, production Worker Admin non-operator denial probe: still Draft/test-only. Production denial evidence is already recorded in workflow [#46478782851](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46478782851) and in the issue history; do not merge this test harness as a production release.
- PR #127, isolated test-project non-operator probe: still Draft/test-only and historical evidence; no merge required for the accepted production result.
- PR #126, saved-history visible conversation ID UX: Draft/optional. Not a release blocker.
- PR #118, autonomous maintenance agent: Draft/NO-GO until the exact Gemini project is verified Free and not billing-linked. Its documented latest exact-head CI passed, but **no Gemini API inference request was made**. Do not enable its schedule or merge its inference path under the current no-cost restriction.
- PR #112, Clerk Development pilot: Draft/NO-GO for production and superseded as a primary authentication path by native Supabase Auth. Keep its test migrations, test table and records isolated for audit; do not merge, deploy Clerk as primary auth, or delete its evidence. The duplicate Clerk email-delivery investigation remained unresolved in the pilot report; it does not block the accepted native Supabase Auth production path.
- Open Dependabot PRs (#113, #87, #86 and #85) remain separate dependency-maintenance proposals. Review them against exact current production SHA and CI before any merge; none is implicitly authorized by this acceptance.
- Current non-PR open issue inventory contained only Issue #79. This issue remains open as the durable acceptance/resume index, not because the just-completed HOTFIX164.30 closure is pending.

### Resume ordering for the next session
1. Read this baseline and the latest Issue #79 comments. Verify production HEAD before touching source.
2. Continue with the outstanding account-level no-cost eligibility review for Cloudflare Workers Free and Google AI Studio Free Tier. Public pricing documentation is not a substitute for account billing-state verification.
3. Keep Gemini, Cloudflare Workers AI and autonomous automation gated until their exact account/project eligibility is proven. No provider call, plan upgrade, payment method, API Gateway credit purchase or credential exposure is authorized by this note.
4. Do not reopen or replay the completed physical Android, HOTFIX164.30, backup/restore, Auth/RLS, voice, mobile or 1,062-test regression evidence unless the deployed SHA changes or a concrete regression is observed.

### Scheduled Cloudflare account review — verified enabled
- Existing automation `Automation_96148afec6088191bafa1fd20e1e32e0`, title `مراقبة Cloudflare اليومية حتى 1 ديسمبر 2026`, was re-enabled on 2026-11-30 for its final scheduled report at `2026-12-01T09:00:00+03:00` (Asia/Riyadh). A subsequent Automations read confirmed `is_enabled=true` and the exact next-run time.
- Its read-only instructions explicitly prohibit Firecrawl, TinyFish or any browser/provider/service that consumes user credits; no paid credits, billing changes, token/secret edits, plan upgrades, feature enablement or provider dispatch are permitted. If no authorized no-extra-cost session is available, the task must report account-specific data as unverified rather than infer a Free plan or zero usage.
- The duplicate automation `6aef6367c42c81918c3c27cfc15f0aec` remains disabled; it was not reactivated, avoiding duplicate monitoring.
- This scheduled run is for the 1 December 2026 final report only; do not continue monitoring after that date.

---

## SELF-EXECUTED ENGINEERING CONTINUATION — 2026-11-30 19:53 UTC

### Repository and task state revalidated
- Read the production branch again before work: `gitops-v0.4-final` remains at `8768e4abcfc133717ff7fe423e05485de8e0bd17`. No production commit or deployment was made.
- Read Issue #79, the latest baseline, all open PRs and their current heads. No production SHA drift was observed.
- The existing daily engineering automation `Automation_47dfcab693cc819181915f7498af1219` was updated successfully at 2026-11-30 19:52 UTC. It is enabled, retains its daily Asia/Riyadh schedule, and now begins every run by reading this baseline and Issue #79 and rechecking Production HEAD. The previous stale embedded production SHA was replaced with instructions to fetch the live head each time. It prohibits credits-consuming tools, provider calls before free-account eligibility verification, secrets exposure, and unapproved merge/deploy.
- The existing Cloudflare final-report automation remains a separate task ending after 2026-12-01. Its no-extra-credit restriction is preserved.

### Safe UI correction opened from current production HEAD — PR #130
- A known usability issue remained in the saved-conversation sidebar: captions showed message count/timestamp but not a stable Conversation ID, making it harder to distinguish similar saved chats and to reopen the intended canonical history.
- Instead of relying on stale PR #126 (based on `487fd1d...`, which is behind current production), created a fresh branch from exact current production SHA `8768e4abcfc133717ff7fe423e05485de8e0bd17`: `fix/history-visible-conversation-id-current-8768e4a`.
- PR: [#130 — Improve saved conversation identification in sidebar history](https://github.com/Mamoussa1966/free-chat-app/pull/130).
- PR head: `69c00ca7250d84f2c618bf105849eb2a93444660`; exact PR base SHA at creation: `8768e4abcfc133717ff7fe423e05485de8e0bd17`.
- Only two files changed: `main.py` and `tests/test_conversation_history_caption.py`. Captions for saved conversations with messages include the first 16 characters of the saved Conversation ID. Message count and timestamp remain; empty local drafts retain their old draft label. Tests cover the timestamp and missing-timestamp cases.
- Scope is UI-only: no schema, database/persistence behavior, Auth/RLS, secrets, provider dispatch, canonical Request/Round/Bridge lifecycle, billing, or production records changed.
- PR #130 remains **Draft / unmerged**. Do not treat it as deployed or ask the user to test it on production.
- Exact-head CI run [#46500129232](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46500129232) started on head `69c00ca...`; at the last recorded check, the full regression/release-package build was in progress after Python setup, dependency installation and frozen HOTFIX164.30 identity contract all passed.
- Voice virtual-microphone smoke run [#46500129288](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46500129288) started on the same head; at the last recorded check, dependencies were installing. Neither run was complete at this update. Read final conclusions before changing PR status; fix only a concrete failure. PR #130 is not a blocker for HOTFIX164.30 and must not be merged without explicit authorization.
- Old PR #126 remains Draft/unmerged and based on `487fd1d...`; it is superseded as an implementation route by PR #130. Do not merge both.

### Official free-tier documentation rechecked (public docs only; account billing remains unverified)
- Cloudflare Workers AI pricing page, last updated 2026-11-18, confirms 10,000 Neurons/day on Workers Free, reset at 00:00 UTC. If a Workers Free account exceeds the allocation, further operations fail; on Workers Paid usage above allocation is billed at $0.011 per 1,000 Neurons. Do not upgrade. Source: [Cloudflare Workers AI pricing](https://developers.cloudflare.com/workers-ai/platform/pricing/).
- Cloudflare's 2026-07-28 changelog explicitly identifies `@cf/zai-org/glm-4.7-flash` as still available on Workers Free and names models restricted to Workers Paid. The currently committed adapter allowlist uses `@cf/zai-org/glm-4.7-flash`. Source: [Cloudflare model eligibility changelog](https://developers.cloudflare.com/changelog/post/2026-07-28-models-require-workers-paid/).
- The pricing page's public status does not prove this user's specific Cloudflare account is Free. Configuration confirmation flags are not a live billing API. Account plan/billing state remains **UNVERIFIED** until a free, authorized first-party view is available; no Cloudflare API/provider request was made.
- Google's current Gemini Developer API pricing page lists Free-tier access as limited to certain models, with free input/output tokens for eligible rows and Google AI Studio access; it explicitly states Free-tier content is used to improve Google's products. The current page lists `gemini-3.8-flash` Standard free input/output tokens, but that is not proof that the user's exact project is unattached to paid billing or that its selected quota is Free. Source: [Gemini Developer API pricing](https://ai.google.dev/gemini-api/docs/pricing).
- Gemini project billing/eligibility remains **UNVERIFIED**. Keep dispatch blocked until the exact project is independently confirmed Free and not billing-linked. No key was read or printed and no API inference request was made.

### Next action
1. Re-poll exact-head PR #130 checks and update this section with actual final result.
2. If all required checks pass, keep PR Draft pending maintainer review and do not merge automatically.
3. Continue the next independent engineering task only after reviewing the live production SHA, this baseline and Issue #79. Keep account-level provider eligibility gated; do not substitute public pricing facts for private account status.

## PR #130 exact-head validation update — 2026-11-30 19:55 UTC

This update supersedes the earlier PR #130 check status in the 19:53 section. The actual run outputs were read from GitHub Actions job details and logs.

- PR #130 head remains `69c00ca7250d84f2c618bf105849eb2a93444660`; PR remains Draft/open. Production HEAD independently rechecked: `8768e4abcfc133717ff7fe423e05485de8e0bd17` (unchanged).
- AI Council CI [run #46500129232](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46500129232): **SUCCESS**. Frozen provider identity, HOTFIX164.30 identity, non-preclaimed live closure, production core gate, full test suite and archive integrity all passed. Exact suite result: **1,063 passed, 3 skipped**. The release-candidate package ZIP SHA-256 is `027c80716cc74e280f6c622ed2e6fc2a929620cadf0db813375b10da73f10acf`; detached checksum verification passed and `unzip -t` reported no compressed-data errors. Candidate artifact was uploaded by the CI workflow.
- Voice virtual-microphone browser smoke [run #46500129288](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46500129288): **SUCCESS**, `2 passed`.
- Browser/Auth login, encrypted session restore and account-switch isolation: **SUCCESS**, `2 passed`, using the dedicated test identities and masked secret values. [Workflow #46500129171](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46500129171).
- Browser phone viewport acceptance: **SUCCESS**, `1 passed`, on the CI virtual phone viewport. This is an automated browser test; it is not an additional physical Android test. It does not replace or invalidate the five already completed physical handset checks.
- Supabase Preview: **SKIPPED** because preview branches are disabled in the Supabase project integration. This is not a failed test and does not authorize enabling Preview.
- Supabase local RLS/two-account isolation [run #46500129166](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46500129166): still **IN_PROGRESS** at the last check. Local Supabase stack startup passed; reset/apply versioned migrations was still running; the RLS SQL test step had not started. No production database or RLS policy was touched. Do not call this PASS until GitHub reports the job completed successfully.
- Python version matrix was **SKIPPED** by workflow conditions. Do not mislabel it as passed.
- Current PR decision: keep #130 **Draft / unmerged** while the local RLS workflow finishes. No production deployment or live closure is implied by branch CI. No further user action is required for these checks.

### Next action
Re-read only the still-running RLS job for #46500129166 and final exact-head check-runs on PR #130. If RLS completes successfully, record the result and keep the PR in Draft pending explicit merge authorization. If it fails, inspect its actual logs, identify the exact cause and fix only if the failure is attributable to this change. Do not rerun successful jobs merely to refresh the timestamp.

## PR #130 FINAL EXACT-HEAD ACCEPTANCE — 2026-11-30 19:57 UTC

This is the controlling update for PR #130 and supersedes the 19:53/19:55 in-progress notes immediately above.

### Final checks and test evidence
- Production HEAD rechecked: `8768e4abcfc133717ff7fe423e05485de8e0bd17` (unchanged).
- PR #130 head: `69c00ca7250d84f2c618bf105849eb2a93444660`; base exact production SHA: `8768e4abcfc133717ff7fe423e05485de8e0bd17`.
- PR status: **OPEN / READY FOR REVIEW / NOT MERGED**. Mergeable=true at last GitHub read. No production deployment occurred.
- AI Council full core suite and package: [run #46500129232](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46500129232) **SUCCESS**, **1,063 passed, 3 skipped**. Frozen provider identity, HOTFIX164.30 identity, no-preclaimed-live-closure guard, production core gate, archive creation, ZIP check and detached SHA-256 sidecar verification passed.
- Candidate ZIP SHA-256: `027c80716cc74e280f6c622ed2e6fc2a929620cadf0db813375b10da73f10acf`.
- CI artifact [15416855881](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46500129232/artifacts/15416855881), name `HOTFIX164.30-automation-foundation-46500129232-1`, 996,746 bytes, GitHub outer artifact SHA-256 `f6fb31264afffd09b8c8763b4944bda065b2310d6bdea8785b7fbb4f2e8812b9`.
- The artifact was downloaded, independently re-hashed and inspected. Outer artifact hash matched GitHub. Nested candidate ZIP sidecar matched its internal SHA-256 `027c807...`; both ZIP integrity checks passed. Required root entries `main.py`, `conversation_store.py`, `VERSION.txt` and `tests/` were present. Its CI attestation explicitly records `live_deployment_closure_proven=false`; do not present this candidate as a production deployment or a new HOTFIX164.30 live closure.
- Voice virtual-microphone/audio preview: [run #46500129288](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46500129288) **SUCCESS — 2 passed**.
- Browser Auth UI, encrypted session restore and account switching: [run #46500129171](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46500129171) **SUCCESS — 2 passed**, using the dedicated test identities; secret values were masked.
- Browser real-app phone viewport: same [run #46500129171](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46500129171), **SUCCESS — 1 passed**. This is a simulated browser viewport, not an additional physical handset test.
- Local Supabase RLS/two-account isolation: [run #46500129166](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46500129166) **SUCCESS — 37 SQL tests passed** across the Cloudflare Worker Admin gateway and Council conversation RLS SQL files. Local Supabase stack shutdown also passed.
- Supabase Preview skipped because preview branches are disabled in the project integration. Optional Python version matrix skipped by workflow condition; neither skipped check is called PASS.
- All completed exact-head checks on PR #130 ended SUCCESS or intentionally SKIPPED; no failed check remained.

### PR lifecycle and superseded branch cleanup
- PR #130 was moved from Draft to **Ready for review** after exact-head checks passed. It remains unmerged pending explicit maintainer authorization. A detailed check report was posted at [PR #130 comment #7290185857](https://github.com/Mamoussa1966/free-chat-app/pull/130#issuecomment-7290185857).
- Old PR #126 had the same change but was based on stale production SHA `487fd1d...`. It was closed as superseded by current-head PR #130; its history and branch remain available. No production code changed. Closure comment: [PR #126 comment #7290186838](https://github.com/Mamoussa1966/free-chat-app/pull/126#issuecomment-7290186838).
- No PR was merged. No production source, production Supabase database/RLS/Auth setting, provider credential, Cloudflare plan or Worker was mutated by this work.
- No provider API calls or billable external-service credits were used.

### Continuation after this acceptance
1. PR #130 is code-complete and validated; it awaits maintainer review/merge authorization only. Do not duplicate it or rerun its complete successful suite.
2. Keep Production HEAD at `8768e4...` until GitHub reports otherwise; if PR #130 is explicitly approved and merged later, verify the new deployed Runtime SHA before any production-closure claim.
3. The next independent blocker remains private account-level proof that Cloudflare is Workers Free and the Gemini project is Free Tier/not billing-linked. Public pricing research does not answer private account status. Keep provider dispatch blocked and do not request or expose secrets.
4. Continue only from the newest baseline and Issue #79 state, not any superseded PR #126 or stale production SHA.

## ZERO-COST PROVIDER GATE SOURCE AUDIT — 2026-11-30 19:59 UTC

Read-only audit of exact production source SHA `8768e4abcfc133717ff7fe423e05485de8e0bd17`. No provider request was made and no tests were rerun; the exact-head CI suite on PR #130 already passed the unchanged provider core.

### What the production code enforces
- `ZERO_COST_API_PROVIDER_KEYS` contains only `gemini` and `cloudflare_workers_ai`. Any other seat is blocked before provider dispatch, even if a credential and `*_FREE_MODELS` list are present.
- `get_model_candidates_for_dispatch()` first enforces the zero-cost policy, then requires a credential, and then filters candidates against explicit allowlists. Gemini accepts only `gemini-3.8-flash`, `gemini-3.6-flash`, `gemini-3.5-flash-lite` and `gemini-3.1-flash-lite`. Cloudflare accepts only `@cf/zai-org/glm-4.7-flash` and at most one model; there is no intra-provider fallback.
- The Cloudflare reserved identity is pinned to its own credential name, model setting and official Cloudflare API endpoint. User-supplied endpoint redirects are ignored. Dispatch requires a valid 32-character Account ID and a separate confirmation Account ID matching it exactly, plus the explicit Workers Free confirmation flag.
- The Cloudflare error adapter maps daily Free quota exhaustion and paid-plan-required error 5035 to stable policy classes. Quota, capacity and paid-plan errors stop the cascade; no second Cloudflare model is attempted.
- Voice transcription is subject to Gemini's explicit Free Tier gate and model allowlist.
- The existing regression suite covers disabled Gemini confirmation, allowlist filtering, blocking non-Gemini providers, voice no-network behavior, Cloudflare account-ID mismatch/invalid-ID/absent-confirmation, reserved endpoint/credential pinning, disallowed-model direct seat selection, no fallback on quota/paid-plan errors, and sanitized structured errors. The 1,063-test exact-head CI passed these tests.

### Residual attestation limitation — Gemini
- Unlike the Cloudflare account gate, `gemini_free_tier_is_confirmed()` currently checks only the boolean operator flag `GEMINI_API_ZERO_COST_CONFIRMED`; it does not cryptographically or structurally bind that confirmation to a Google project ID or API-key fingerprint.
- This is a known residual configuration risk if a Gemini API key/project is replaced while the boolean remains true. The application cannot infer private Google billing state from the API key. Until the exact AI Studio project's Free Tier and no-billing status have been independently confirmed, leave the flag false/unset and keep all Gemini text and voice dispatch blocked.
- Any future change of the Gemini API key or underlying AI Studio project must invalidate the previous Free Tier confirmation and require re-verification before the flag is enabled. A stronger project/key-bound confirmation could be designed as a separate safety PR, but it must not require printing, exposing or copying raw API keys or adding a paid Google API call. No such code or secret change was made in this turn.

### Current official public Free-tier facts
- Google's official pricing page currently lists free Standard input/output for `gemini-3.8-flash`, `gemini-3.6-flash`, `gemini-3.5-flash-lite` and `gemini-3.1-flash-lite`; the Free tier is limited to eligible models and Google states Free-tier content is used to improve its products. Sources: [Gemini API pricing](https://ai.google.dev/gemini-api/docs/pricing), [Gemini 3.6 Flash pricing row](https://ai.google.dev/gemini-api/docs/pricing?hl=ar), [Gemini 3.5 Flash-Lite pricing row](https://ai.google.dev/gemini-api/docs/pricing.md).
- These public rows describe eligible-model price under Free Tier, not the actual tier/billing configuration of the user's AI Studio project.
- Cloudflare Workers Free remains 10,000 Neurons/day, daily reset 00:00 UTC. Workers Free requests fail closed after allowance exhaustion; Workers Paid is billable above allocation and may require a paid plan for some models. The account-specific Cloudflare plan remains UNVERIFIED. Sources: [Cloudflare pricing](https://developers.cloudflare.com/workers-ai/platform/pricing/), [Cloudflare model eligibility changelog](https://developers.cloudflare.com/changelog/post/2026-07-28-models-require-workers-paid/).

### Result
- Static source review found no bypass requiring an emergency production patch; existing production gates are fail-closed when the required explicit flags/account binding are absent.
- Account-level Cloudflare and Gemini Free eligibility remains unverified. Do not dispatch either provider to "test" whether billing is enabled.
- Do not change provider code, Streamlit Secrets or account billing in response to public pricing alone. A future Gemini project/key-bound attestation is a separate engineering candidate, not a current production failure.

## CURRENT-HEAD CI DEPENDENCY REFRESH — PR #131 (2026-11-30 20:05 UTC)

### Scope
- Current production base at branch creation was `8768e4abcfc133717ff7fe423e05485de8e0bd17`; production remains unchanged.
- Branch: `chore/actions-dependencies-current-8768e4a`.
- PR: [#131 — Pin verified GitHub Actions dependencies from current production](https://github.com/Mamoussa1966/free-chat-app/pull/131), Draft/open at this update.
- Head: `1ac298c30c8022c8f25bfa32e204dfeed9fb3f0d`; base SHA exact production `8768e4abcfc133717ff7fe423e05485de8e0bd17`.
- Exactly 11 workflow files changed; compare result is 11 commits ahead, 0 behind. The changes apply only these three dependency updates:
  1. Nine `actions/upload-artifact` references pinned to verified immutable commit `cf430e030ddbb5b0abf93d22962f4752f3646cd9` (v7.0.2).
  2. Cloudflare canary check's `actions/checkout` moved from v6 to verified immutable commit `3d3c42e5aac5ba805825da76410c181273ba90b1` (v7.0.1).
  3. Supabase RLS workflow's `supabase/setup-cli` moved to verified immutable commit `689adcfb80d947100a1eab127289b97d1fb07b13` (v3.2.0), while the Supabase CLI executable itself remains pinned to `2.122.0`.
- GitHub API reports valid verified signatures for all three upstream release commits. No application code, schema, auth/RLS policy, secrets, provider dispatch, production data or Worker/deployment configuration changed.
- Official upstream release records: [actions/upload-artifact v7.0.2](https://github.com/actions/upload-artifact/releases/tag/v7.0.2), [actions/checkout v7.0.1](https://github.com/actions/checkout/releases/tag/v7.0.1), [supabase/setup-cli v3.2.0](https://github.com/supabase/setup-cli/releases/tag/v3.2.0).

### Exact-head validation at 20:05 UTC
- AI Council core CI [#46501977113](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46501977113): **SUCCESS**; exact suite **1,062 passed, 3 skipped**. Frozen provider identity, HOTFIX164.30 release identity, production core gate and package archive integrity passed. Candidate ZIP SHA-256: `5b1eef904df5691f37049f8d0b98b2172b7e0dd57f7077f127f10f569818bb96`. CI artifact [15417288353](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46501977113/artifacts/15417288353) outer digest SHA-256: `38cb7191e27a6caf6caa3203a54e0c609cb75bfc7467404e744a76bc94c0011f`.
- Cloudflare canary dry-run [#46501977123](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46501977123): **SUCCESS**. Wrangler install and Worker build/check passed with no Cloudflare credentials; no Worker deployment or provider API call occurred.
- Supabase local RLS/two-account isolation [#46501977194](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46501977194): **IN PROGRESS** at the last poll. The pinned Supabase setup action completed successfully; local Supabase stack startup remained active, migrations and SQL tests had not yet begun. Do not call this RLS result PASS until the GitHub run/job concludes SUCCESS.
- Supabase Preview: skipped because preview branches are disabled in the project integration.
- A duplicate push-triggered core run [#46501893448](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46501893448) on the same final PR head was still in progress at the last read. The PR-event core run #46501977113 is already SUCCESS; capture the duplicate run's conclusion when it completes, but do not rerun it manually.

### Superseded dependency PRs
- PR #85 (Streamlit 1.67.0): closed without merge after inspection of failing exact-PR logs. The approved release profile pins `streamlit==1.66.1`; the test `test_candidate_requirements_match_the_approved_streamlit_patch_profile` failed and the release guard reported unauthorized `requirements.txt` modification. See [PR #85 review comment](https://github.com/Mamoussa1966/free-chat-app/pull/85#issuecomment-7290356636). Do not retry the bump without an explicit compatibility/release-profile change and exact-current-head tests.
- Previous PRs #86 (upload-artifact v7.0.2), #87 (Supabase setup-cli v3.2.0), and #113 (checkout v7) were based on old production SHA `76fbd735...`. Their earlier checks passed on those historical heads. PR #131 deliberately reconstructs their minimal changes on exact current production base; do not close the old PRs until #131's RLS and all exact-head checks finish successfully.

### Next action
1. Poll only RLS run #46501977194 and the duplicate push core run #46501893448. Do not rerun the already passing core or Wrangler jobs.
2. If RLS is SUCCESS and final checks are green, mark PR #131 Ready for review, then close superseded PRs #86/#87/#113 with comments pointing to #131.
3. Keep #131 unmerged until explicit authorization. Do not deploy or modify production.

## PR #131 FINAL EXACT-HEAD ACCEPTANCE — 2026-11-30 20:07 UTC

This final note supersedes the earlier 20:05 "RLS still in progress" status above.

### PR #131 final disposition
- [PR #131 — pin verified GitHub Actions dependencies from current production](https://github.com/Mamoussa1966/free-chat-app/pull/131)
- Branch: `chore/actions-dependencies-current-8768e4a`
- Exact base: `8768e4abcfc133717ff7fe423e05485de8e0bd17`
- Final PR head: `1ac298c30c8022c8f25bfa32e204dfeed9fb3f0d`
- GitHub state: **OPEN / READY FOR REVIEW / NOT MERGED**, mergeable=true at last read.
- Exact 11-workflow-file diff, no production files: 9 upload-artifact refs pinned to verified v7.0.2 SHA; one checkout reference pinned to verified v7.0.1 SHA; one Supabase setup-cli reference pinned to verified v3.2.0 SHA. Supabase CLI binary remains exactly 2.122.0.

### Final CI and independent archive check
- Pull-request core CI [#46501977113](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46501977113): **SUCCESS — 1,062 passed, 3 skipped**.
- Duplicate push core CI [#46501893448](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46501893448): **SUCCESS** on the same exact PR head.
- Wrangler canary dry-run [#46501977123](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46501977123): **SUCCESS**, no Cloudflare credentials, no Worker deployment.
- Supabase local RLS/two-account isolation [#46501977194](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46501977194): **SUCCESS**. Supabase setup-cli v3.2.0 step passed; local Supabase startup and migration reset/apply passed; SQL files `cloudflare_worker_admin_gateway.test.sql` (2 checks) and `council_conversations_rls.test.sql` (35 checks) completed **37 tests total, all PASS**; local stack shutdown passed.
- Supabase Preview skipped because Preview branches are disabled in the integration. No setting was changed.
- CI candidate ZIP SHA-256: `5b1eef904df5691f37049f8d0b98b2172b7e0dd57f7077f127f10f569818bb96`.
- CI artifact [15417288353](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46501977113/artifacts/15417288353) size 997,037 bytes; outer SHA-256 `38cb7191e27a6caf6caa3203a54e0c609cb75bfc7467404e744a76bc94c0011f`.
- The artifact was downloaded to the working environment and independently verified: outer hash matches GitHub; inner ZIP SHA-256 matches the detached sidecar; both outer and inner ZIP integrity checks pass; root contains `main.py`, `conversation_store.py`, `VERSION.txt` and `tests/`.
- CI attestation explicitly sets `live_deployment_closure_proven=false`. This is a verified CI package candidate only, not a production deployment and not a new live HOTFIX164.30 closure.

### Superseded PR housekeeping
- PR #85 (Streamlit 1.67.0) closed without merge because the approved requirements/release profile test failed and reported an unauthorized `requirements.txt` change. It remains at 1.66.1 in production to preserve the accepted native composer patch contract.
- PR #86 (upload-artifact), #87 (Supabase setup-cli) and #113 (checkout) closed without merge after PR #131 recreated their narrow changes from the exact current production base and passed all exact-head checks.
- Closure comments point to PR #131. The original branch/PR histories remain available; no source or deployment change was made by closing them.
- PR #126 (stale-base duplicate of #130) remains closed/superseded. PR #130 remains Ready for review/unmerged; its result is separately recorded above.
- PR #127/#128 probes and PR #112/#118 retain their prior Draft/NO-GO boundaries.

### Production and release boundary
- Production branch remains `gitops-v0.4-final` at `8768e4abcfc133717ff7fe423e05485de8e0bd17` at the final read of this update.
- PR #130 and #131 are both Ready for review but unmerged. No PR was merged, no production deployment occurred, and no production database/Auth/RLS/Worker/provider setting was changed.
- No provider API calls, no account billing changes, no external credits, no Firecrawl/TinyFish sessions and no secret disclosure occurred.
- Future work: review PR #130 and #131; do not merge automatically. Continue account-level Gemini/Cloudflare Free eligibility as UNVERIFIED unless there is a free, authorized first-party view proving it. Do not use paid credits or expose secrets to resolve private-account status.

## PR #131 EXPANDED ACTION PINNING — NEW HEAD VALIDATION IN PROGRESS (2026-11-30 20:12 UTC)

This update supersedes the prior PR #131 Ready-for-review state on head `1ac298...`. The PR was deliberately expanded after a repository-wide read-only inventory found additional floating Action tags in release/closure workflows.

### Updated scope
- Production base remains `8768e4abcfc133717ff7fe423e05485de8e0bd17`.
- Branch: `chore/actions-dependencies-current-8768e4a`.
- New PR head: `8a25c74d6d8e5b8dd6d2c62e9e43beae2e31eb45`.
- Compare at new head: 12 commits ahead, 0 behind, 14 workflow files changed.
- PR #131 was converted back to **Draft** while new exact-head checks run; it remains open and unmerged.

### Full action pin set now included
All listed upstream commit references were read from official release tags and GitHub reported valid verified commit signatures:
- `actions/checkout` v7.0.1 — `3d3c42e5aac5ba805825da76410c181273ba90b1`
- `actions/setup-python` v7.1.0 — `6d4fd22b20465ccc0f7354476588e8df7c9ca0e0`
- `actions/upload-artifact` v7.0.2 — `cf430e030ddbb5b0abf93d22962f4752f3646cd9`
- `actions/download-artifact` v4.3.0 — `d3f86a106a0bac45b974a628896c90dbdf5c8093`
- `supabase/setup-cli` v3.2.0 — `689adcfb80d947100a1eab127289b97d1fb07b13`
- Supabase CLI executable remains pinned separately to `2.122.0`.
- Source changes are workflow YAML only; no application code, migrations, Auth/RLS config, production secrets, provider dispatch, Cloudflare Worker deployment, production data or billing changes.

### New exact-head CI started on 8a25c74
- Core pull-request CI [#46503432410](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46503432410): **IN_PROGRESS** at last poll.
- Duplicate push-triggered core CI [#46503421169](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46503421169): **IN_PROGRESS** at last poll.
- Supabase local RLS run [#46503432036](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46503432036): **IN_PROGRESS** at last poll.
- Cloudflare canary Wrangler dry-run [#46503432249](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46503432249): **SUCCESS**, no credentials and no Worker deployment.
- Supabase Preview is not reported yet in this update; prior exact-head integration behavior skipped Preview because project Preview branches are disabled.
- The previous successful checks on head `1ac298...` remain historical evidence only; they do not substitute for checks on the expanded head `8a25c74...`.

### Continuation
1. Poll only the new exact-head runs #46503432410, #46503421169, #46503432036, and verify PR #131 check-run state.
2. If all required checks pass, independently verify the new candidate artifact and hashes; then mark PR #131 Ready for review (not merge).
3. If a check fails, inspect the exact failure and repair only that specific workflow reference.
4. Production remains at `8768e4...`; do not merge or deploy PR #131 without explicit authorization.

## PR #131 FINAL EXPANDED-HEAD ACCEPTANCE — 2026-11-30 20:16 UTC

This section is the controlling status for PR #131 and supersedes the 20:12 "validation in progress" text immediately above.

### Final revision and exact-head checks
- Production branch at final verification: `gitops-v0.4-final`, SHA `8768e4abcfc133717ff7fe423e05485de8e0bd17` (unchanged).
- PR #131 branch: `chore/actions-dependencies-current-8768e4a`; final head `8a25c74d6d8e5b8dd6d2c62e9e43beae2e31eb45`; exact base equals current production SHA; 12 commits ahead / 0 behind / 14 workflow files.
- PR #131 is **OPEN / READY FOR REVIEW / NOT MERGED**, mergeable=true at last read.
- AI Council PR core CI [#46503432410](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46503432410): **SUCCESS**, exact suite **1,062 passed, 3 skipped**. Frozen provider identity, HOTFIX164.30 identity, production core gate, full regression suite, release package build and detached checksum all passed.
- Duplicate push core CI [#46503421169](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46503421169): **SUCCESS** on the same final head.
- Cloudflare canary Wrangler dry-run [#46503432249](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46503432249): **SUCCESS**, no Cloudflare credential used, no Worker deployment.
- Supabase local RLS/two-account isolation [#46503432036](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46503432036): **SUCCESS**, **37 SQL tests passed** (2 files: `cloudflare_worker_admin_gateway.test.sql` and `council_conversations_rls.test.sql`). Local stack startup, versioned migration reset/apply, tests and local stack shutdown all passed.
- Supabase Preview: **SKIPPED** because preview branches are disabled in the project integration; no Preview setting or billing was changed.
- The full inventory of all 24 `.github/workflows/*.yml` files was read at the final PR head. Every `uses:` entry now references an immutable 40-character SHA; no floating v6/v7/v4 action tag remains.
- Pinned verified release commits: checkout v7.0.1 `3d3c42e5aac5ba805825da76410c181273ba90b1`; setup-python v7.1.0 `6d4fd22b20465ccc0f7354476588e8df7c9ca0e0`; upload-artifact v7.0.2 `cf430e030ddbb5b0abf93d22962f4752f3646cd9`; download-artifact v4.3.0 `d3f86a106a0bac45b974a628896c90dbdf5c8093`; supabase/setup-cli v3.2.0 `689adcfb80d947100a1eab127289b97d1fb07b13`. GitHub API verified valid signatures for all five upstream commits. Supabase CLI binary remains independently pinned to `2.122.0`.

### Candidate artifact — downloaded and independently verified
- GitHub artifact: [15417229777 — HOTFIX164.30-automation-foundation-46503432410-1](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46503432410/artifacts/15417229777).
- Outer artifact size: 997,830 bytes.
- Outer artifact SHA-256 from GitHub and independent local re-hash: `497d913779631cb29fc9c1d080504aeaf653ea3bba6349d82a7739d975a4edb8` (exact match).
- Nested release candidate ZIP SHA-256: `57d5801754361d5de9537ff4fa6ec1bd3bb5682a8e20f78589e6c66f2c31c85e`; its detached sidecar verification passed.
- Both outer ZIP and nested ZIP integrity tests passed. Required root entries `main.py`, `conversation_store.py`, `VERSION.txt` and `tests/` are present.
- Attestation `HOTFIX164.30_AUTOMATION_FOUNDATION_CI_ATTESTATION.json` identifies workflow merge ref `131/merge`, commit `dc73246a27cc1396c16b6428ca4f30e60c59e3cd`, `sidecar_verified=true`, `full_release_roundtrip=true`, but explicitly `live_deployment_closure_proven=false`. This remains a verified CI candidate only, not a production deployment or a new HOTFIX164.30 live closure.
- The new artifact is a GitHub Actions artifact and is subject to GitHub's normal retention window. Its IDs and cryptographic hashes are recorded here.

### PR lifecycle and production boundary
- PR #131 was marked Ready for review only after all expanded-head checks passed. Detailed final PR comment: [#7290646651](https://github.com/Mamoussa1966/free-chat-app/pull/131#issuecomment-7290646651).
- PR #130 remains Ready for review/unmerged; it is the UI-only saved Conversation ID caption fix. Its final checks and artifact hashes are recorded in the earlier PR #130 section.
- Superseded PRs #85, #86, #87, #113, and #126 are closed unmerged. Their branch history remains available. PR #112/#118/#127/#128 retain their existing Draft/NO-GO/test-only boundaries.
- Production `gitops-v0.4-final` remains at `8768e4abcfc133717ff7fe423e05485de8e0bd17`. Neither PR #130 nor #131 was merged. No production app deploy, database/Auth/RLS mutation, provider call, Worker deployment, billing change, secret access/change, or credit-consuming service was used.
- Do not rerun successful suites on these exact heads. If a maintainer later merges either PR with authorization, re-read production HEAD, confirm the deployed Streamlit Runtime SHA, then evaluate only the new release gates required by that new SHA.
- Account-level Cloudflare Workers Free and Gemini AI Studio Free Tier billing eligibility remain **UNVERIFIED**; public pricing and app confirmation flags do not prove private account billing state. Keep both provider dispatch paths blocked unless a free, authorized first-party account view independently confirms eligibility.

## FINAL REPOSITORY SUPPLY-CHAIN AND MERGE-GOVERNANCE AUDIT — 2026-11-30 20:18 UTC

### GitHub Actions source inventory
- Read all 24 `.github/workflows/*.yml` files on PR #131's final head `8a25c74d6d8e5b8dd6d2c62e9e43beae2e31eb45`.
- Checked every `uses:` reference. All workflow action references now use immutable 40-character commit SHAs; there are no remaining floating `@v6`, `@v7`, `@v4` action tags in the 24 workflow files.
- The repository's `.github` directory contains only `dependabot.yml`, `rulesets/`, and `workflows/`; no separate `.github/actions/` composite-action directory was present at the production HEAD.
- Dependabot continues weekly pip and GitHub Actions updates. Its proposed updates are subject to exact-current-head CI and code review; a version bump alone is not accepted.
- Workflow trigger/permission review found release-write permissions on release-publishing workflows that use `GITHUB_TOKEN` to create immutable GitHub Releases; read-only CI, test, RLS, status-report and dry-run workflows declare `contents: read` (status report additionally `actions: read`). The production Auth acceptance workflow is `workflow_dispatch` only and includes the exact project-confirmation input gate; no such workflow was run in this review.

### Actual active GitHub repository ruleset — governance finding
- Read the live repository ruleset API, not merely the checked-in JSON file.
- Ruleset ID: `25483477`; name: `AI Council production branch protection`; scope includes `refs/heads/gitops-v0.4-final`; enforcement is `active`.
- Active rules include: deny branch deletion, deny non-fast-forward pushes, require linear history, allow only squash PR merges, require strict successful status check `CI / regression-and-package`, and require review-thread resolution.
- `bypass_actors=[]`; GitHub reports `current_user_can_bypass=never`.
- **Governance gap:** the live ruleset has `required_approving_review_count=0`, `require_code_owner_review=false`, and `require_last_push_approval=false`. This means successful CI is required but a human approval is not technically mandatory by this active ruleset.
- The checked-in copy `.github/rulesets/gitops-v0.4-final.ruleset.json` has the same zero-approval configuration. This repository file is descriptive/configuration history; editing it alone would not mutate the active GitHub-hosted ruleset.
- The connected GitHub tool surface in this session exposes ruleset reads but no ruleset update/write action. No paid browser/credit-consuming route was used to bypass that capability limitation. Therefore the active rule was **not changed**. Preserve this as an open governance hardening item rather than claiming branch protection enforces a human review.
- Operational rule for this project: PR #130 and PR #131 remain unmerged pending explicit maintainer authorization, regardless of their green checks and mergeable status. A future active ruleset write should set at least one approving review, consider CODEOWNERS and last-push approval, and then re-read the live ruleset to prove it took effect.

### Final state at this audit
- Production `gitops-v0.4-final` remains SHA `8768e4abcfc133717ff7fe423e05485de8e0bd17`.
- PR #130: Ready for review, open, unmerged.
- PR #131: Ready for review, open, unmerged; final expanded head `8a25c74d6d8e5b8dd6d2c62e9e43beae2e31eb45`; exact-head core CI SUCCESS (1,062 passed / 3 skipped), duplicate push CI SUCCESS, Wrangler dry-run SUCCESS, local RLS SUCCESS (37 SQL tests), artifact SHA/ZIP validation independently PASS.
- PR #131 verified CI candidate artifact: outer SHA-256 `497d913779631cb29fc9c1d080504aeaf653ea3bba6349d82a7739d975a4edb8`; nested candidate SHA-256 `57d5801754361d5de9537ff4fa6ec1bd3bb5682a8e20f78589e6c66f2c31c85e`. Attestation clearly says `live_deployment_closure_proven=false`; no deployment is implied.
- Current account-level Cloudflare Workers Free and Gemini AI Studio Free/no-billing status remains UNVERIFIED. No provider call, credit-consuming service, billing change, secret access, production data mutation or deployment occurred.
- The next session should read this baseline and Issue #79's latest comment, re-read production SHA and actual ruleset, then proceed from any newly authorized task; do not repeat the completed CI or acceptance suites.

---

# AUTHORITATIVE UPDATE — PR #130 AND PR #131 MERGED (2026-12-01)

**This is the newest controlling status. It supersedes earlier sections that describe PR #130/#131 as Draft, Ready for review, or unmerged, and supersedes earlier statements that production remained at SHA `8768e4...`.** Preserve those earlier entries as historical audit trail only.

## Exact production commits after the authorized merges
- Repository: `Mamoussa1966/free-chat-app`.
- Production branch: `gitops-v0.4-final`.
- Production now independently verified at: `f5ca2a68bba9cef7d9640f85b759cd5ea51d9cbe`.
- PR #130 squash merge: `8cb831f7022102f91012fcf20c517b5fe5a1734d`, merged 2026-12-01T04:25:25Z.
- PR #131 squash merge: `f5ca2a68bba9cef7d9640f85b759cd5ea51d9cbe`, merged 2026-12-01T04:29:27Z.
- Production HEAD read back from GitHub after both merges and confirmed at the PR #131 merge SHA. No direct push to the protected production branch or bypass was used.

## PR #130 — saved conversation identification
- [PR #130](https://github.com/Mamoussa1966/free-chat-app/pull/130) is CLOSED / MERGED.
- Exact reviewed PR head: `69c00ca7250d84f2c618bf105849eb2a93444660`; base: previous production SHA `8768e4abcfc133717ff7fe423e05485de8e0bd17`.
- Squash merge commit / production checkpoint: `8cb831f7022102f91012fcf20c517b5fe5a1734d`.
- Change scope: only `main.py` and `tests/test_conversation_history_caption.py` (2 files; 18 additions, 4 deletions). Saved-history captions now display the first 16 characters of the existing conversation ID while preserving message count, timestamp and blank-draft label. The history loader already uses the same canonical saved conversation identity; no new ID or storage behavior was introduced.
- Exact-head core CI: [#46500129232](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46500129232) SUCCESS — **1,063 passed, 3 skipped**.
- Other exact-head checks: browser phone viewport, Supabase Auth encrypted restore/account switching, local Supabase RLS/two-account isolation, and virtual microphone/audio preview all SUCCESS. RLS run [#46500129166](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46500129166): **37 SQL tests passed**. Browser/Auth [#46500129171](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46500129171). Voice [#46500129288](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46500129288). Supabase Preview and optional Python matrix skips were environmental/workflow skips, not failures.
- Post-merge checks on checkpoint SHA `8cb831f...`: AI Council CI [#46575627356](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46575627356), mobile browser [#46575627347](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46575627347), HOTFIX164.15 [#46575627551](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46575627551), HOTFIX164.16 [#46575627349](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46575627349), HOTFIX164.17 [#46575627360](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46575627360), and voice [#46575627361](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46575627361) all SUCCESS. Full regression counts reported **1,063 passed, 3 skipped**.

## PR #131 — immutable GitHub Actions dependency pins and artifact compatibility
- [PR #131](https://github.com/Mamoussa1966/free-chat-app/pull/131) is CLOSED / MERGED.
- Final exact reviewed head: `22899626e086ced9fc0254287e03c020b4951933`; exact base following PR #130: `8cb831f7022102f91012fcf20c517b5fe5a1734d`.
- Squash merge / current production: `f5ca2a68bba9cef7d9640f85b759cd5ea51d9cbe`.
- Change scope: 14 workflow YAML files only (35 insertions, 35 deletions). All external `uses:` references across the 24 workflow files containing actions were pinned to immutable 40-character commit SHAs; the inventory enumerated all 25 workflow YAML paths. No runtime Python, migration/schema, Auth/RLS policy, secrets, provider, production data, billing, Cloudflare Worker config or deployment code was changed.
- Upstream-verified immutable action versions:
  - `actions/checkout` v7.0.1 — `3d3c42e5aac5ba805825da76410c181273ba90b1`.
  - `actions/setup-python` v7.1.0 — `6d4fd22b20465ccc0f7354476588e8df7c9ca0e0`.
  - `actions/upload-artifact` v7.0.2 — `cf430e030ddbb5b0abf93d22962f4752f3646cd9`.
  - `actions/download-artifact` v8.0.2 — `9000827ccba6bdab643e8b6fd33ac0654aef8333`.
  - `supabase/setup-cli` v3.2.0 — `689adcfb80d947100a1eab127289b97d1fb07b13`; Supabase CLI executable remains pinned at `2.122.0`.
- **Important review finding corrected before merge:** the initial expanded PR paired upload-artifact v7.0.2 with download-artifact v4.3.0 in `.github/workflows/hotfix164-15-release.yml`. We did not merge that state. We verified the upstream v7.0.2 upload and v8.0.2 download release metadata (both use `@actions/artifact v6.3.1`), corrected the download action to v8.0.2 and then revalidated. The correction was committed as `0280500a659ad83f0edaff5327f6fb780013f97c`; after PR #130 changed production base, the final branch was rebuilt on the new base without changing its 14-file diff, resulting in tested head `22899626...`.
- Final exact-head core CI push [#46575697713](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46575697713) and PR event [#46575705095](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46575705095): SUCCESS, **1,063 passed, 3 skipped**, HOTFIX164.30 release identity, production core gate, file preservation, candidate ZIP checksum, detached SHA-256 and archive integrity passed.
- Final exact-head Supabase local RLS [#46575705117](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46575705117): SUCCESS — isolated local stack start, migrations, **37 SQL tests passed**, stack teardown and checkout cleanup passed.
- Final exact-head Wrangler dry-run [#46575705149](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46575705149): SUCCESS; no Cloudflare credentials, API call or Worker deployment.
- Supabase Preview: SKIPPED because Preview branches are disabled in the project integration; no setting was changed. This is a documented integration skip, not a test failure.
- Final PR131 candidate artifact [15452830616](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46575697713/artifacts/15452830616) uploaded after exact-head CI passed. It is a CI candidate, not a production deployment.
- Live GitHub ruleset #25483477 was re-read before merge: active; strict required `CI / regression-and-package`; required thread resolution; squash-only; 0 required approvals; no bypass actors and current user `can_bypass=never`. We left ruleset untouched. Both PRs had no unresolved review threads; formal approving reviews were not required by the active ruleset. The owner explicitly authorized review and merge in this conversation.

## Post-merge checks on the final production SHA `f5ca2a68bba9cef7d9640f85b759cd5ea51d9cbe`
All four triggered production push workflows completed **SUCCESS** on this exact final SHA:
- AI Council CI [#46576104756](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46576104756): SUCCESS — **1,063 passed, 3 skipped**; release identity, production core gate, file preservation, SHA-256 sidecar, ZIP integrity and artifact upload passed.
- HOTFIX164.15 [#46576104758](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46576104758): SUCCESS — **1,063 passed, 3 skipped**; publish job intentionally SKIPPED because the trigger was a push, not a manually dispatched release. No GitHub Release was created.
- HOTFIX164.16 [#46576104742](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46576104742): SUCCESS — **1,063 passed, 3 skipped**, scope guards and candidate archive checks passed.
- HOTFIX164.17 [#46576104815](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46576104815): SUCCESS — **1,063 passed, 3 skipped**, scope guards and candidate archive checks passed.
- The latest production branch read after those runs still points to `f5ca2a68bba9cef7d9640f85b759cd5ea51d9cbe`.
- These are GitHub source/CI checks; they do not independently prove that Streamlit Community Cloud has finished pulling the new commit.

## Deployment binding caveat — do not reuse the previous SHA's closure
- HOTFIX164.30 independent deployed-commit closure remains a valid PASS for the earlier deployed SHA `8768e4abcfc133717ff7fe423e05485de8e0bd17` only (workflow [#46496993439](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46496993439)). That evidence must not be represented as a new closure for `f5ca2a...`.
- The current application source has not changed in PR #131, but the production commit identity did change after both merges. A fresh runtime/source-bundle attestation and independent HOTFIX164.30 closure must be bound to `f5ca2a...` only after the live Streamlit runtime is independently observed on that SHA.
- No Firecrawl, TinyFish, paid browser credits, API keys, provider calls, billing changes, app secrets, production database writes or Worker deployments were used to complete these PR reviews/merges.
- Do not ask the user to repeat PR tests, RLS, mobile, voice, or HOTFIX acceptance that are already green. Do not infer that Streamlit is deployed merely because GitHub merge and CI passed. Check a supported, no-extra-cost first-party runtime/status source first; if no free authorized view exists, report the runtime binding as UNVERIFIED rather than request repeated work or make up an attestation.

## Current continuation after PR #130/#131
- Production HEAD: `f5ca2a68bba9cef7d9640f85b759cd5ea51d9cbe`.
- PR #130 and #131 are closed/merged. Their old Draft/Ready/unmerged statuses above this section are historical only.
- Do not rerun the successful 1,063-test suite, 37 SQL tests, Wrangler dry-run or PR browser checks unless changed source or a concrete regression requires it.
- Keep PR #112 Clerk and PR #118 Gemini automation isolated/Draft/NO-GO. Keep provider dispatch disabled until exact account-level Free/no-billing eligibility is independently proven.
- The next engineering step is to preserve this baseline and Issue #79 with the final merge SHA/checks, then determine the next unfinished work item without repeating acceptance.

## Production status report — latest final-SHA snapshot (2026-12-01 04:30 UTC)
- Read-only report [#46576229755](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46576229755), generated at `2026-12-01T04:30:37.566645Z`, is bound to production branch SHA `f5ca2a68bba9cef7d9640f85b759cd5ea51d9cbe`.
- Report-level `report_status=WARN`; exact current-commit CI is explicitly `PASS` and latest current-commit run #46576104756 is SUCCESS.
- Report says that in the last 30 days the production branch's current-commit run history saw 64 runs, 64 successes, 0 failures, 0 cancellations.
- The repository-wide 1,000-run sample is broader and contains 80 failed and 187 cancelled runs; the displayed latest failure samples point to non-production QA/test branches (for example `qa/mobile-composer-limit-audit-browser-20261130` and `test/production-cloudflare-nonoperator-http-20261130`). Do not present the repository-wide WARN as a failure of current production SHA. Do not hide it either; retain both scopes separately.
- Artifact #15453350121, outer SHA-256 `70c727af2ab0eff6500f6ddce3f500f742cd0c3523aa8166ebbf0240d796b8b0`, contains `AI_COUNCIL_PRODUCTION_STATUS_REPORT.json` and is retained by GitHub for its normal artifact period.
- This workflow is a read-only GitHub/workflow status report; it does not attest that Streamlit Community Cloud is running the new SHA. Runtime/source-bundle commit binding remains UNVERIFIED for `f5ca2a...` until independently observed through a no-extra-cost authorized first-party runtime source.

---

# AUTHORITATIVE UPDATE — PR #132 SUPABASE MIGRATION HISTORY ALIGNMENT (2026-12-01)

This is the newest controlling continuation after PR #130/#131 merged. Earlier baseline entries remain as historical audit trail; use this section for the current migration-sync issue and PR #132.

## Production identity and root cause
- Production branch: `gitops-v0.4-final`.
- Latest verified Production HEAD remains `f5ca2a68bba9cef7d9640f85b759cd5ea51d9cbe`.
- The post-merge Supabase GitHub check on that SHA failed with the exact message: `Remote migration versions not found in local migrations directory.`
- Supabase project read-only metadata: `ai-council-storage-prod`, project ref `wzhsilufajemyqtednie`, region `ap-south-1`, state `ACTIVE_HEALTHY`.
- Read-only remote migration list and read-only `supabase_migrations.schema_migrations` query confirmed five remote migrations. Four already matched the local repository; one same-named migration had a version mismatch:
  - Remote: `20261109133151 / cloudflare_worker_authenticated_gateway`.
  - Production Git tree before fix: `supabase/migrations/20261109100000_cloudflare_worker_authenticated_gateway.sql`.
- The mismatched migration was originally introduced in PR #89 / commit `baee76b792bf95f33c00bfe122a2285ad6c57d7b` on 2026-11-09. Its SQL file contents were unchanged thereafter.

## PR #132 — rename-only correction; reviewed and ready for maintainer review
- [PR #132](https://github.com/Mamoussa1966/free-chat-app/pull/132) — `fix(supabase): align gateway migration version with remote history`.
- Branch: `fix/supabase-preview-migration-version-align-20261201`.
- Exact base: `f5ca2a68bba9cef7d9640f85b759cd5ea51d9cbe`.
- Exact tested head: `a9c6131e9916fc1f5fb190e24ab1bbbfdf9f7fc0`.
- Single-file rename:
  - Old: `supabase/migrations/20261109100000_cloudflare_worker_authenticated_gateway.sql`.
  - New: `supabase/migrations/20261109133151_cloudflare_worker_authenticated_gateway.sql`.
- Exact same Git blob SHA on both names: `76f93ddfc82a9f07f1316a5d70ecf691ea598825`. Git compare reports one `renamed` file, zero additions and zero deletions. No SQL statement/content was modified.
- The new version now aligns exactly with the already-existing remote migration history. No remote `migration repair`, `db push`, `apply_migration`, direct SQL/DDL, production database write, Auth/RLS change, secret, Edge Function or Worker action was performed.

## Exact-head validation — all executable local/CI checks succeeded
- Core PR CI [#46577069688](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46577069688): **SUCCESS — 1,063 passed, 3 skipped**. Frozen HOTFIX164.30 identity, Production Core Gate, file preservation, candidate archive build, detached SHA-256, ZIP integrity and artifact upload all passed.
- Duplicate push core CI [#46577048068](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46577048068): **SUCCESS** on the same exact SHA.
- Supabase local RLS [#46577069704](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46577069704): **SUCCESS — 37 SQL tests passed** across `cloudflare_worker_admin_gateway.test.sql` and `council_conversations_rls.test.sql`.
- The RLS run explicitly booted the isolated local stack, ran `supabase db reset --local`, applied all five migrations in order including `20261109133151_cloudflare_worker_authenticated_gateway.sql`, ran `supabase test db --local` with `All tests successful; Files=2, Tests=37`, then stopped the local stack and completed job cleanup.
- Supabase Preview check on the PR was **SKIPPED**, with explicit reason `Creating a new preview branch per PR is disabled`. This is not a PASS and was not changed; no Preview branch was created or billed.
- PR #132 has one commit ahead, zero behind production; compare confirms a single rename-only file. It was reviewed in GitHub and marked Ready for review. It remains open/unmerged. The prior authorization for PRs #130/#131 did **not** authorize merge of this newly discovered PR #132.

## What remains to prove
- The rename is locally verified against the remote migration version metadata and clean local migrations/RLS passed.
- The only remaining definitive confirmation is the Supabase GitHub integration result after PR #132 is merged into production. The PR Preview workflow cannot provide it because Preview branch creation is disabled.
- Do not attempt to clear the old error by mutating remote migration history. Do not claim hosted integration fixed before a post-merge check succeeds.
- No further code change or repeat of the 1,063-test suite/37 SQL tests is needed unless the code changes or new evidence shows a regression.
- Production remains at `f5ca2a...` while PR #132 is unmerged.

## Streamlit live-runtime verification attempt after PR #131 (2026-12-01)
- The latest production GitHub SHA remains `f5ca2a68bba9cef7d9640f85b759cd5ea51d9cbe`.
- A no-login, read-only probe of the public Streamlit health endpoint `/_stcore/health` was attempted through the available web access, but the host returned an inaccessible/internal-error result. The normal public app URL was also inaccessible through the current runtime network route. No browser session requiring paid credits, Firecrawl, TinyFish, credentials, cookies or other secrets was used.
- GitHub's read-only production status report [#46576229755](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46576229755) is tied to `f5ca2...` and proves source/CI health only; it explicitly does not attest to Streamlit Community Cloud live runtime. The earlier HOTFIX164.30 closure #46496993439 remains tied to `8768e4...` only.
- Therefore live Streamlit runtime commit binding remains **UNVERIFIED**. Do not infer a deployment from green GitHub CI, do not reuse prior-SHA HOTFIX evidence, and do not invent an attestation. Recheck only via a supported, authorized, no-extra-cost first-party source when one is available.
- PR #132 remains Ready for review/unmerged; it is a one-file migration filename correction. Local core CI and local RLS passed (1,063/3 and 37 SQL tests), but no merge was made because the user's earlier explicit authorization covered PRs #130 and #131 only. The hosted Supabase post-merge confirmation remains pending that separate PR #132 merge authorization.

## PR #132 — Squash merge and production-head verification (2026-12-01)

**This section supersedes all earlier statements in this baseline/Issue #79 that PR #132 was open, unmerged, or awaiting authorization.** The repository owner explicitly authorized PR #132 in this conversation.

- PR: https://github.com/Mamoussa1966/free-chat-app/pull/132
- PR state: CLOSED / MERGED at 2026-12-01T04:49:02Z; merge method: Squash.
- GitHub merge response: merged=true; merge commit: 20c0a34ebcead9503d53a93aa54b736aa8acfb3e.
- Immediately after merge, GitHub branch API independently confirmed protected production branch gitops-v0.4-final HEAD exactly 20c0a34ebcead9503d53a93aa54b736aa8acfb3e. PR API independently returned state=closed, merged=true, and matching merge_commit_sha.
- Merge was conditional on expected PR head a9c6131e9916fc1f5fb190e24ab1bbbfdf9f7fc0; GitHub accepted that exact head.
- Parent commit is prior production f5ca2a68bba9cef7d9640f85b759cd5ea51d9cbe.
- PR diff was exactly one rename, 0 additions, 0 deletions, 0 content changes: 20261109100000_cloudflare_worker_authenticated_gateway.sql → 20261109133151_cloudflare_worker_authenticated_gateway.sql. Git blob was preserved byte-for-byte (76f93ddfc82a9f07f1316a5d70ecf691ea598825). No SQL statement/body change was made.
- Before merge, exact PR head core CI succeeded (1,063 passed, 3 skipped) in #46577069688; duplicate push CI succeeded in #46577048068; local Supabase RLS succeeded in #46577069704, replaying all five local migrations and passing 37 SQL tests. Do not repeat without source change or regression.
- PR-time Supabase Preview was SKIPPED because preview branch creation is disabled. This is not a pass.
- Post-merge workflows were triggered on 20c0a34ebcead9503d53a93aa54b736aa8acfb3e: AI Council CI #46578461452, HOTFIX164.17 #46578461500, HOTFIX164.15 #46578461407, HOTFIX164.16 #46578461408. At the time of this baseline update, all four were IN_PROGRESS. Supabase post-merge check #142406757192 was also IN_PROGRESS (Waiting for branch action run to complete). Re-read exact-head checks before claiming final outcomes.
- No manual migration repair, db push, apply_migration, SQL/DDL, schema/data/Auth/RLS/Secrets/Worker change was performed by the assistant. The Supabase GitHub integration may automatically evaluate the corrected migration after merge; inspect its actual result separately.
- Production source HEAD is now 20c0a34ebcead9503d53a93aa54b736aa8acfb3e. This does not prove Streamlit Community Cloud serves that SHA. Live Streamlit runtime binding remains UNVERIFIED until an independently observed first-party, no-extra-cost source attests it. Do not reuse older HOTFIX164.30 evidence from SHA 8768e4....
- Preserve $0-only restrictions: no Firecrawl/TinyFish or other credit-bearing browser, no paid fallback, no Gemini/Cloudflare Workers AI calls until private account eligibility is independently proven, and no manual production DB change.

## PR #132 — final post-merge verification (2026-12-01)

**This section supersedes the immediately preceding IN_PROGRESS status for checks on this same merge SHA.** The production head remains 20c0a34ebcead9503d53a93aa54b736aa8acfb3e.

- Protected branch gitops-v0.4-final was re-read after checks and still points to 20c0a34ebcead9503d53a93aa54b736aa8acfb3e. PR #132 is closed/merged; merge commit is 20c0a34ebcead9503d53a93aa54b736aa8acfb3e.
- Post-merge AI Council CI [#46578461452](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46578461452): SUCCESS. Required check `CI / regression-and-package` completed success on this exact SHA.
- HOTFIX164.15 [#46578461407](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46578461407): SUCCESS. Its release-publish job was SKIPPED because this push did not carry current exact-SHA HOTFIX164.30 closure evidence; no GitHub Release was created.
- HOTFIX164.16 [#46578461408](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46578461408): SUCCESS.
- HOTFIX164.17 [#46578461500](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46578461500): SUCCESS.
- Supabase GitHub App post-merge check `Supabase Preview` [check run #142406981711](https://github.com/Mamoussa1966/free-chat-app/runs/142406981711): SUCCESS on the merge event. This is the hosted integration result after the corrected filename was merged; it supersedes the pre-merge Preview SKIPPED state and supports that the migration-version mismatch is now accepted by the integration. No manual migration repair/db push/apply_migration/SQL/DDL was run.
- Cloudflare Workers Builds check [#142407136169](https://github.com/Mamoussa1966/free-chat-app/runs/142407136169): SUCCESS for script `ai-council-cloudflare-canary`, build ID `cbfdd960-a3d2-4da4-80b0-6c2a8907845e`, version ID `bc4b8c79-ae58-4438-bc8d-089da544bfc8`; its Details URL is a production/builds page. This proves a successful build/version record for the canary. It does NOT by itself prove whether that version became the active deployment or received traffic. Cloudflare docs distinguish created versions from active deployments; inspect the authoritative Deployments view before claiming an active rollout. The push-triggered build behavior is documented at https://developers.cloudflare.com/workers/ci-cd/builds/build-branches/ and https://developers.cloudflare.com/workers/versions-and-deployments/ . No manual Wrangler deploy/rollback or account setting change was performed.
- Read-only Production Status Report [run #46578565151](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46578565151) completed SUCCESS; report artifact ID 15453203788, SHA-256 `62d5f735bf23081dcc493a9828039663f71e3e2a4cf29fe98a194996ae7133f9`. The artifact identifies production branch/head exactly and `current_commit_status=PASS`; 65/65 production-branch workflow runs in the last 30 days succeeded. Overall report_status is WARN because its repository-wide 1,000-run sample included 76 failures and 183 cancelled runs, with latest failures on QA/test branches, not the production HEAD. Treat the WARN as repo-wide hygiene, not a red current-production CI gate.
- The report explicitly sets `this_report_proves_current_live_deployment=false`. Streamlit runtime/source SHA binding remains UNVERIFIED. GitHub merge, GitHub CI, Supabase check and Cloudflare canary build do not prove Streamlit Community Cloud is serving this SHA. Older HOTFIX164.30 evidence on `8768e4...` remains inapplicable.
- Continue with a free, read-only first-party check of Cloudflare canary active deployment/traffic and plan/billing only if an authorized account view is available. Never use paid browser credits, Firecrawl, TinyFish or API secrets. Keep Gemini/Workers AI provider calls blocked until account-level Free/no-billing eligibility is proven.
- The daily engineering automation remains enabled and its prompt has been updated to mark PR #132 as merged, to re-read this baseline/Issue #79 on every run, and to re-check the exact production SHA and post-merge checks.

## PR #133 — Gemini Free-tier project/key attestation binding (2026-12-01, open Draft)

- New independent Draft PR: https://github.com/Mamoussa1966/free-chat-app/pull/133
- Branch: `fix/gemini-free-tier-confirmation-binding-20261201`; base production SHA `20c0a34ebcead9503d53a93aa54b736aa8acfb3e`; current tested head after test-message correction `e178e3da6c1cee5306adc6b7a4b66dde54a18734`.
- Root cause addressed: Gemini zero-cost confirmation had been a single Boolean (`GEMINI_API_ZERO_COST_CONFIRMED`) and did not expire when the selected Google project or API key changed.
- Added project ID match (`GEMINI_PROJECT_ID` vs `GEMINI_API_ZERO_COST_CONFIRMED_PROJECT_ID`) and SHA-256 key fingerprint binding (`GEMINI_API_ZERO_COST_CONFIRMED_KEY_SHA256`) with constant-time comparison. Voice transcription checks the exact credential passed into it. This remains an operator assertion, not a billing API or proof of Free eligibility.
- Added docs/Secrets-example instructions and tests for project switch, key rotation, missing project binding, and mismatched voice credential. Test-only credentials are synthetic; network is mocked. No production secrets were read, displayed or changed; no provider API calls were made.
- Initial run on earlier head `514853845f3e61b7bfc4d1beb29563fb8eed00fb`: 1,066 passed / 3 skipped / 1 failed because an existing test expected the text `Free Tier`; implementation error was not indicated. Wording was corrected on the same branch, producing head `e178e3da6c1cee5306adc6b7a4b66dde54a18734`.
- New push CI run #46579426371 and PR CI run #46579434617 were IN_PROGRESS at the time of this note; verify exact-head check-runs before any PASS claim. Supabase Preview check #142409936971 is SKIPPED because this feature branch has no associated Supabase branch; the PR makes no migration/DB change.
- PR #133 remains Draft, open, unmerged. No merge authorization has been given for it. Do not mark ready or merge until exact-head core CI is green and the change is reviewed. Gemini remains blocked until private account-level Free/no-billing eligibility is independently verified.
- Google Cloud project ID format in code follows official current requirements: 6–30 lowercase letters/digits/hyphens, starts with a letter, no trailing hyphen: https://docs.cloud.google.com/resource-manager/docs/creating-managing-projects.
- The feature branch protects production only if all current entry paths continue to use candidate filtering; continue checking direct dispatch boundaries and fail-closed behavior. Do not send API calls to prove the policy.

## PR #133 — Gemini Free-tier project/key binding: exact-head CI PASS (2026-12-01)

**This section supersedes the earlier note that PR #133 exact-head CI was still IN_PROGRESS.**

- PR #133 remains OPEN / DRAFT / UNMERGED: https://github.com/Mamoussa1966/free-chat-app/pull/133
- Feature branch: `fix/gemini-free-tier-confirmation-binding-20261201`; tested head: `e178e3da6c1cee5306adc6b7a4b66dde54a18734`; base remains production `20c0a34ebcead9503d53a93aa54b736aa8acfb3e`.
- Exact tested-head Push CI [#46579426371](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46579426371): SUCCESS — **1,067 passed / 3 skipped / 0 failed**.
- Exact tested-head PR CI [#46579434617](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46579434617): SUCCESS — **1,067 passed / 3 skipped / 0 failed**.
- One earlier run on superseded head `514853845f3e61b7bfc4d1beb29563fb8eed00fb` had 1,066 pass / 3 skipped / 1 failure from a legacy assertion expecting the literal text `Free Tier`; wording was corrected; both exact latest-head reruns now pass.
- Supabase Preview [check #142409936971](https://github.com/Mamoussa1966/free-chat-app/runs/142409936971): SKIPPED because this branch has no associated Supabase branch. There is no migration, schema, or database change in PR #133; this is not a failed code gate.
- Feature behavior is local/fail-closed only: project ID exact equality plus key SHA-256 fingerprint; voice entry point checks the actual passed credential. Tests use synthetic keys and mocked network. No production secrets or real keys were read or changed, no provider API calls were made, and no Gemini was activated.
- Keep PR #133 Draft/unmerged. The user's explicit merge authorization in this session applied to PR #132 only; it does not authorize #133. The new attestation does not replace account-level Google AI Studio Free/no-billing proof. Do not enable Gemini without that independent proof.
- Current latest production HEAD remains `20c0a34ebcead9503d53a93aa54b736aa8acfb3e`; no change to production from PR #133.

## Follow-up audit candidate — internal provider dispatch boundary (not changed in PR #133)

- Review observed that `providers.call_seat(...)` accepts a caller-supplied `model_candidates` tuple for non-Cloudflare seats; Cloudflare has an additional in-function revalidation path, while other seats may use the supplied tuple. Multiple legacy/internal cascade tests deliberately exercise this low-level function directly with synthetic seats/keys/model IDs.
- Current observed application-side dispatch contract is expected to collect candidates through `get_model_candidates_for_dispatch` / `capture_model_candidates` before invoking the provider, while diagnostics also filter candidates first. No public HTTP/UI entry point calling `call_seat` with arbitrary user-supplied candidates was established in this review; therefore do not characterize this as an externally exploitable vulnerability without a full call-graph/taint review.
- Preserve as a separate hardening task: trace every production caller from the Streamlit request path; establish whether untrusted data can influence `model_candidates`; then add a provider-boundary allowlist/credential revalidation only with an explicit compatibility plan and targeted tests. Do not weaken the $0 provider block and do not dispatch any API calls.
- Not changed in PR #133, which remains narrowly scoped to Gemini project/key attestation; avoid a broad unreviewed rewrite of `call_seat` or its cascade contract.


---

## Authoritative continuation update — 2026-12-01 05:15 UTC

This section supersedes older entries in this file that describe PR #132 as unmerged, or describe the Cloudflare Admin Edge Function/UI as test-only/not deployed/not present. Historical records remain for audit chronology; use this section for current state and always re-read GitHub at the next run.

### 1. Production source identity and merges

- Repository: `Mamoussa1966/free-chat-app`.
- Production branch: `gitops-v0.4-final`.
- Direct GitHub branch API read: HEAD `20c0a34ebcead9503d53a93aa54b736aa8acfb3e`.
- Merge commit is GitHub verified/signed and has parent `f5ca2a68bba9cef7d9640f85b759cd5ea51d9cbe`.
- PR #130, #131 and #132 are MERGED. PR #132 was explicitly authorized by the repository owner, Squash merged at 2026-12-01T04:49:02Z. Supabase post-merge integration check passed; no SQL body change, remote migration repair, DB push, or manual DDL occurred.
- Streamlit Community Cloud live runtime SHA remains **UNVERIFIED**. GitHub merge/CI is not runtime attestation.
- Cloudflare Workers canary Build ID `cbfdd960-a3d2-4da4-80b0-6c2a8907845e` and Version ID `bc4b8c79-ae58-4438-bc8d-089da544bfc8` have a successful GitHub build record. This does not attest active traffic, current Worker deployment, or account billing plan.

### 2. PR #133 — Gemini project/key binding — open, Draft, do not merge

- URL: https://github.com/Mamoussa1966/free-chat-app/pull/133
- Base: production `20c0a34ebcead9503d53a93aa54b736aa8acfb3e`.
- Exact tested head: `e178e3da6c1cee5306adc6b7a4b66dde54a18734`.
- Two exact-head runs passed: Push `46579426371` and PR `46579434617`; each job completed successfully and reported 1,067 passed / 3 skipped / 0 failed in the PR record. Supabase Preview is skipped because no DB preview branch/migration is involved.
- Scope binds the user's Gemini Free confirmation to the Google project ID and a SHA-256 fingerprint of the exact API key; voice dispatch rechecks the actual supplied key. No key value was read, printed, rotated, or created. No Gemini API call was made.
- This binding is a code-level stale-consent safeguard; it does not prove Google account Free/no-billing status.
- PR #133 is OPEN / DRAFT / UNMERGED. No merge authorization exists. The owner authorized only PR #132; do not merge #133 or mark it ready without separate authorization.

### 3. PR #134 — Cloudflare Admin documentation reconciliation — open, Draft, do not merge

- URL: https://github.com/Mamoussa1966/free-chat-app/pull/134
- Branch: `docs/cloudflare-gateway-production-state-20261201`.
- Base: `20c0a34ebcead9503d53a93aa54b736aa8acfb3e`.
- Exact head/commit: `23fde462cd5c8928a20d98f87f77c8ec01aecd41`.
- Diff confirmed exactly one documentation file, `docs/CLOUDFLARE_WORKER_ADMIN_GATEWAY.md`, with no application or SQL code changes.
- AI Council CI run `46581099567`: SUCCESS; the single required job `CI / regression-and-package` completed all steps without failure.
- PR remains OPEN / DRAFT / UNMERGED. It is documentation-only and is not an authorization to deploy, modify Cloudflare, or alter Supabase. No merge authorization exists.

### 4. Cloudflare Worker Admin — production state found by read-only verification

The old statements in `docs/CLOUDFLARE_WORKER_ADMIN_GATEWAY.md` saying that the Edge Function was test-only and no Streamlit page existed are stale. The documentation reconciliation in PR #134 corrects them using the following observations:

**Supabase Edge Functions**
- Production project `wzhsilufajemyqtednie`: `cloudflare-worker-admin` status ACTIVE, version 2, `verify_jwt=true`, updated `2026-12-01T04:49:38.265Z`.
- Test project `pidcepvwsezdrlhxqksg`: same function ACTIVE, version 3, `verify_jwt=true`, updated `2026-11-09T12:05:45.266Z`.
- The deployed `index.ts` contents returned by Supabase for both projects match the GitHub source `supabase/functions/cloudflare-worker-admin/index.ts` byte-for-byte. This proves source parity for the Edge Function only; it does not prove that any Cloudflare Worker is deployed or receiving traffic.

**Streamlit source page**
- Production source contains `pages/10_Cloudflare_Worker_Admin.py`, a multipage administration surface with overview, MFA, Worker registration, policy, versions, deploy/rollback, and metadata tabs.
- The page requires an authenticated Supabase session and uses the publishable/legacy anon key with the user's JWT; non-`list` operations are protected by DB-side AAL2.
- Presence in the Git source does not prove the hosted Streamlit runtime serves the current commit. Runtime SHA is still **UNVERIFIED**.

**Read-only production SQL authorization inspection**
- `public.cloudflare_worker_admin_dispatch(text,text,jsonb,text,uuid)` owner is `postgres`, `SECURITY DEFINER=true`, fixed `search_path=pg_catalog, auth, private_cloudflare`.
- Explicit EXECUTE ACL: `postgres` and `authenticated`. `anon` and `service_role` cannot execute.
- Function validates `auth.uid()`, JWT role/anonymous status, current user state (deleted/banned), enabled operator enrollment, per-operator `allowed_actions`, fixed operations and payload, and requires `aal2` for all operations except read-only `list`. Worker deletion is unsupported.
- Authenticated has no USAGE on `private_cloudflare` and no direct SELECT on operator/audit tables. Private helper functions are `SECURITY INVOKER`, have fixed `search_path=pg_catalog, private_cloudflare`, and no EXECUTE grant to authenticated/anon.
- Aggregate metadata found exactly one enabled Production operator row. Its enabled action set is: `inspect`, `register`, `refresh_versions`, `update_metadata`, `upload_version`, `deploy`, `rollback`, `set_policy`. Delete is absent. No operator UUID or personal data was copied into the record.
- **Open privileged-assignment gate:** the operator UUID/identity was not independently matched to the repository owner or an explicit approval record. Do not assume authorization from the row's existence. Do not disable, amend, re-enroll, or invoke the operator/Worker controls as part of this audit. Keep identity confirmation UNVERIFIED until a trusted approved source exists.

**Security Advisor warning**
- The Security Advisor warning `authenticated_security_definer_function_executable` is caused by this intentional authenticated RPC façade. This is still a warning and is not suppressed.
- The function is constrained as documented above, but a privileged SECURITY DEFINER path remains sensitive. Treat the warning as accepted-but-monitored, not as PASS or as an automatically exploitable vulnerability. Re-review on changes to function body, owner, ACL, search_path, operator records or AAL2 logic. Do not revoke or change the grant without a fully tested replacement path.

### 5. Supabase leaked-password protection / Free-plan boundary

- Production Supabase organization is on the Free plan; project is ACTIVE_HEALTHY.
- The production Auth Advisor reports HaveIBeenPwned leaked-password protection disabled.
- Current official Supabase documentation states leaked-password protection is available on Pro Plan and above: https://supabase.com/docs/guides/auth/password-security
- Do not upgrade or create a paid dependency. Record this as a Free-plan limitation. Maintain the strongest password length/complexity and MFA settings available on Free, without claiming that these fully replace HIBP checks on direct Auth API paths.
- Supabase Security Advisor guidance for authenticated SECURITY DEFINER warnings: https://supabase.com/docs/guides/observability/advisors?lint=0029_authenticated_security_definer_function_executable

### 6. Provider dispatch boundary follow-up (no API calls)

- `main.py` obtains credentials using `capture_credentials()` and candidates using `capture_model_candidates()` on each Streamlit rerun. `capture_model_candidates()` resolves via `get_model_candidates_for_dispatch()`, which enforces configured credential and provider-specific zero-cost/model allow-list guards.
- The observed production call path sends those app-owned candidate snapshots to `call_seat()`; the `_dispatch_gate` checks request identity, round, credential and nonempty candidates. No HTTP/UI path accepting arbitrary user-provided candidate IDs was established in the reviewed call graph.
- Lower-level `providers.call_seat()` still accepts an explicit candidate tuple for non-Cloudflare seats; this is a defense-in-depth/internal API hardening candidate. Do not call it an externally exploitable vulnerability without further taint/call-graph proof. Any future change must preserve cascade compatibility and add narrow tests.
- Cloudflare performs an additional in-function account/plan/credential/model allow-list recheck. PR #133 strengthens Gemini project/key consent at the candidate resolver boundary, but does not independently prove account billing.
- No Gemini, Groq or Workers AI API/provider calls were made. Do not enable a provider without account-level Free/no-billing evidence.

### 7. Persistent automations and next-run state

- Daily engineering automation `Automation_47dfcab693cc819181915f7498af1219` remains enabled, timezone Asia/Riyadh, daily flexible schedule. Prompt updated 2026-12-01 to read this baseline, Issue #79 latest comment and live production HEAD first; it now contains the PR #132/#133/#134 states and new Supabase/Cloudflare security gates.
- Weekly API-free-tier review `Automation_23faf3bbda7081918aff464ea39b3b9a` remains enabled, timezone Asia/Riyadh, next run 2026-12-06 09:00. Prompt updated to require official sources, account-specific proof, no API calls and no paid browser/credits.
- Cloudflare account monitor `Automation_96148afec6088191bafa1fd20e1e32e0` remains enabled through its configured final check on 2026-12-01; it must stop after that date as already specified. No session/credit workaround.
- Historical daily security/public-beta automation remains disabled; no duplicate automation was re-enabled.

### 8. Global constraints reaffirmed

- $0 only. No paid plan, card, credit, AI Gateway, Local Engine, or paid fallback.
- No Firecrawl/TinyFish/credit-consuming browser; no provider calls pending actual account-level Free proof.
- No secret/token/OTP/JWT/password/cookie/private Auth identity exposure.
- No direct Production DB/Auth/RLS/Edge Function/Secrets/operator/Worker mutation, deploy, rollback, or merge without appropriate explicit authorization.
- Do not repeat Android, Auth/RLS, backup/restore, voice, or exact-head test suites that already passed unless a related source change or concrete regression justifies it.
- Keep Streamlit runtime SHA, Cloudflare account billing, Worker active traffic and operator-owner identity as **UNVERIFIED** until first-party evidence is obtained.


---

## Weekly official API free-tier review — 2026-12-01

This report was executed inline from the enabled weekly automation `Automation_23faf3bbda7081918aff464ea39b3b9a` using official provider documentation only. No API request, inference, credential use, dashboard login, account-setting modification or paid tool was used. Account-specific eligibility remains unverified.

### Google Gemini Developer API

Official sources checked:
- Pricing: https://ai.google.dev/gemini-api/docs/pricing
- Rate limits / usage tiers: https://ai.google.dev/gemini-api/docs/rate-limits

Findings:
- The official Standard pricing tables show Free Tier input/output as free of charge for `gemini-3.8-flash`, `gemini-3.6-flash` and `gemini-3.5-flash-lite`. Other model availability must be verified by exact model and current pricing table; don't infer Free eligibility from family or marketing.
- Google's Free tier grants limited access to certain models, free input/output tokens and AI Studio access, but Google explicitly marks Free-tier content as used to improve Google products. Paid tier says content is not used to improve products. This is a data confidentiality concern for private Council conversations and must be considered before use.
- API limits are model/project-dependent and include RPM, TPM and RPD; AI Studio shows actual current limits, which can change by model/account. RPD resets at midnight Pacific time. Exact project limits are not available from public docs alone.
- Usage tier table: Free qualification is an active project/free trial (some projects require verification); Tier 1 requires setup and linking an active billing account. Thus the existence of a valid key or API model config does not prove Free/no-billing. A project linked to active billing moves out of Free eligibility.
- Avoid paid ancillary tools: Google Search/Maps grounding can become billable after allowance; don't enable such tools in the $0-only Council path.
- Account/project-level billing linkage and Free tier status remain **UNVERIFIED**. No Google Cloud/AI Studio dashboard session was used.

### Groq API

Official sources checked:
- Rate limits: https://console.groq.com/docs/rate-limits
- Billing FAQs: https://console.groq.com/docs/billing-faqs
- Data use: https://console.groq.com/docs/your-data

Findings:
- Groq documents Free Plan Limits and Developer Plan Limits as separate tables; exact current limits for an organization are available in its own Console Limits page. Rate-limit dimensions include RPM, RPD, TPM, TPD, and audio seconds; limits are organization-level and model-specific. Do not copy the page's Developer table as Free limits or guess the Council's exact quotas.
- Moving from Free to Developer requires a valid payment method (credit card, US bank account or SEPA debit) and Developer is pay-as-you-go. Developer includes configurable spend limits, but that tier requires payment; do not upgrade or add a payment method.
- By default, Groq says inference customer data is not retained. Usage metadata is retained; inputs/outputs may be temporarily logged for reliability or suspected abuse for up to 30 days. Zero Data Retention is available in Data Controls, but the Council's actual account setting has not been read. Batch files may persist for up to 30 days; fine-tuning datasets/weights until deleted. Do not use those stateful features.
- Actual Groq organization plan, model permissions, exact quota table, and ZDR settings remain **UNVERIFIED**. No console dashboard session or API request was used.

### Cloudflare Workers AI

Official sources checked:
- Pricing: https://developers.cloudflare.com/workers-ai/platform/pricing/
- Model availability change: https://developers.cloudflare.com/changelog/post/2026-07-28-models-require-workers-paid/
- Workers account limits: https://developers.cloudflare.com/workers/platform/limits/
- Data use: https://developers.cloudflare.com/workers-ai/platform/data-usage/

Findings:
- Official pricing currently documents a 10,000 Neurons/day free allocation. On Workers Free, use beyond the included allocation fails rather than charging; on Workers Paid, use above the included allocation is billed at $0.011 per 1,000 Neurons. The limit is documented as resetting daily at 00:00 UTC.
- Cloudflare's July 28, 2026 changelog explicitly lists `@cf/zai-org/glm-4.7-flash` as still available on Workers Free; selected more resource-intensive models (including `@cf/zai-org/glm-5.2` and Kimi K2.6/K2.7-code at that time) require Workers Paid. Keep the Council's explicit model allow-list narrow and recheck model eligibility before changes.
- The general Workers account limit page, last updated Nov 25, 2026, says Workers Free provides 100,000 requests/day and 10 ms CPU; Workers spending limits can reject new invocations at a configured threshold. The user's account plan and actual spending-limit settings were not read; don't rely on an assumed $0 spend threshold.
- Cloudflare states that Workers AI customer content is not used to train the provided AI models or improve Cloudflare/third-party services absent explicit consent; content may be stored when paired with Cloudflare storage products such as R2/KV/DO/Vectorize.
- The Cloudflare account's plan/billing, Neurons usage, spending-limit configuration, exact Worker deployment and active traffic remain **UNVERIFIED**. A CI canary build and an active Supabase Edge Function are not evidence of active Worker AI inference.
- Search index and direct page metadata returned different last-updated labels for the pricing page; record the content check date as 2026-12-01 and don't assert an unambiguous last-updated date for the pricing document.

### Project policy decision — no change to provider activation

| Provider | Public free offering documented? | Account-specific $0/no-billing proof | Council status |
|---|---|---|---|
| Gemini API | Yes, selected models only | Not obtained | BLOCKED / UNVERIFIED |
| Groq API | Yes, Free Plan documented | Not obtained | BLOCKED / UNVERIFIED |
| Cloudflare Workers AI | Yes, 10,000 Neurons/day on Workers Free; GLM-4.7-Flash documented as eligible | Not obtained | BLOCKED / UNVERIFIED |

No provider was activated. No provider API validation call, inference, test prompt or quota probe was sent. Do not add billing methods, upgrade, use paid fallback, enable AI Gateway credits, or rely on README/secret presence as billing proof. Keep official API-only, explicit `*_FREE_MODELS`, no Local Engine, no Dynamic Model Discovery and no automatic model selection.

### Operational implications

1. Gemini Free may involve Google product-improvement use of submitted content; never send sensitive/private Council history until data-use acceptability is explicitly established.
2. Never enable Search/Maps grounding or other separately billed tools within the $0-only path.
3. Groq ZDR status must be account-verified before any confidential content is sent; do not assume the default setting is identical to enabled ZDR.
4. Cloudflare Free plan must be confirmed at account level before relying on the daily hard-stop. If account is Paid, overages can bill.
5. The weekly monitoring automation remains enabled and must compare official published terms/last-updated dates and account-level evidence only. If no verifiable account proof exists, continue to report UNVERIFIED and do not test the provider API.

### Weekly automation result
- Automation `Automation_23faf3bbda7081918aff464ea39b3b9a` was invoked once immediately after its prompt update and executed inline in this turn using the official-source review above.
- The weekly task remains enabled, Asia/Riyadh timezone, next scheduled occurrence `2026-12-06T09:00:00+03:00`.
- Daily engineering automation `Automation_47dfcab693cc819181915f7498af1219` remains enabled and was already updated to reread this baseline and Issue #79 at the start of every run.


---

## Final Cloudflare Observability account-monitor report — 2026-12-01

This is the final report for `Automation_96148afec6088191bafa1fd20e1e32e0`. It was executed inline once on 2026-12-01 and then the automation was disabled as its prompt required stopping after the December 1 report. No Cloudflare dashboard login, API token, browser credit, Firecrawl, TinyFish or billable account operation was used.

### 1. Cloudflare's new pricing effective today

Official Cloudflare Observability pricing says that from **2026-12-01** all standard Cloudflare logs/traces use the new common pricing model. Existing Workers Observability customers on Free/Pro/Business move automatically on that date; ingestion charges apply only to data received on/after the change.

**Shared Observability datasets and allowances**
- Included pooled logs/traces: Cloudflare Traces, Workers Logs, Workers Traces, Containers logs, R2 Data Access Logs, AI Gateway logs, Issues.
- Free plan: 0.5 GB/day ingestion and seven-day retention. At the daily ingestion cap, Cloudflare stops ingesting new data; ingestion resumes at 00:00 UTC. No extra ingestion is available on the Free plan; this is a hard stop, not an automatic paid fallback.
- Paid plan: 50 GB per billing cycle ingestion and 10 GB-month storage included. Additional ingestion costs $0.25/GB; additional storage costs $0.10/GB-month. Paid usage continues automatically after the included allowance is exhausted. Ingestion and storage are separate meters.
- Queries, dashboards, alerts and analytics do not add separate charges under the new shared Observability pricing.
- The new pricing page was last updated Oct 25, 2026; content checked 2026-12-01.

**Log Explorer (Legacy) remains separate**
- Log Explorer datasets do not consume the shared Observability pool.
- Price: $1 per GB ingested, with 30-day retention. Treat enablement and charges independently from Workers Logs/Observability; do not confuse add-on state with Workers plan.
- Standard Observability pooled datasets have seven-day retention.

Official source: https://developers.cloudflare.com/observability/pricing/

### 2. Dataset and ingestion measurement

Cloudflare says ingestion is measured pre-compression and includes event body, default enriched attributes and custom attributes; dropped events are excluded. Sampling before storage reduces ingestion and storage. Dataset documentation reports estimated average event sizes (not a substitute for the actual account's byte metrics): Workers 4.84 KB, Containers 1.88 KB, R2 Data Access Logs 1.55 KB, AI Gateway 2 KB, Issues 2.64 KB. Actual daily consumption cannot be computed from event count alone without measured sizes. Avoid double counting across shared-pool datasets.

Official source: https://developers.cloudflare.com/observability/logs/datasets/

### 3. Prior Workers Logs limits are superseded today

Workers Logs documentation last updated 2026-11-30 previously listed 200,000 daily events / three-day retention for Workers Free and 20 million/month for Paid, and stated that new pricing begins 2026-12-01. Do not reuse those old event-count or retention figures as today's common Observability allowance. Today's shared pricing is GB ingestion + storage as above. New Workers default Observability to enabled, but worker-specific config can override it.

Official source: https://developers.cloudflare.com/workers/observability/logs/workers-logs/

### 4. AI Council canary source-level setting

Production Git source at `20c0a34ebcead9503d53a93aa54b736aa8acfb3e` contains:
- `cloudflare/ai-council-cloudflare-canary/wrangler.jsonc`, blob `ee6e3974e37d66aa87965d8a82cbbf029202647e`, with `"observability": {"enabled": false}`.
- Canary README, blob `c91c6c9094e5534cc03960e92ab66afe7b2d3a08`, explicitly says Observability is initially disabled to avoid unnecessary events; canary is a health-only Worker without user data, secrets, external fetches or database connections.

This is **source configuration evidence only**. It does not prove that the current deployed Worker uses this config, nor that other Cloudflare Workers/datasets are disabled.

### 5. Actual account checks — UNVERIFIED, not zero

No connected, free, authorized Cloudflare account read surface was available in this session. The following must remain **UNVERIFIED**:
- Workers account plan Free vs Paid.
- Observability plan/entitlement and Billable Usage ingestion/storage meters.
- All dataset daily consumption, measured GB/MB, percentage of 0.5 GB daily Free allowance, measurement window and reset timestamp.
- Log Explorer add-on/legacy dataset activation and separate metered ingestion.
- Billing page, invoices and unexpected line items.
- Account-wide list of enabled Workers and per-Worker Observability settings.
- Active deployed canary version and live health/traffic.

No prior report run was present in automation metadata (`last_run=null` before this final run), so no genuine consumption baseline or trend comparison exists. Do not record usage as zero or state that no invoice exists.

### 6. Alert level and safe decision

**Status: AMBER / ACCOUNT BILLING UNVERIFIED.** No paid subscription or unexpected charge is proven, so do not raise a false confirmed-billing incident. But because paid-plan usage continues automatically beyond allowance, an account on Paid with logs enabled could incur charges. Keep the account-level billing/usage gate open until first-party evidence exists. No settings were changed or services enabled/disabled.

For AI Council's canary, Git source explicitly disables Observability; this reduces expected canary log ingestion if that exact config is deployed, but it does not establish overall account usage.

### 7. Monitor automation closed

- `Automation_96148afec6088191bafa1fd20e1e32e0` issued its one final 2026-12-01 report inline.
- It is now disabled to satisfy the instruction to stop after the Dec 1 final report. No further checks are scheduled by this task.
- No historical consumption baseline exists because its prior run record was null.
- Keep daily engineering and weekly official API free-tier reviews enabled.


---

## Final automation and record synchronization — 2026-12-01

This closure metadata is the latest state and supersedes earlier automation/baseline pointers where they differ.

- Production branch `gitops-v0.4-final` was re-read after all work: HEAD remains `20c0a34ebcead9503d53a93aa54b736aa8acfb3e`.
- Latest permanent baseline before this synchronization was `c8d71e4ce79f9573840fc4df6801666e1cbc2513`; this update will supersede it.
- Latest Issue #79 evidence comments:
  - Cloudflare/Supabase deployment and privilege audit: https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-7301535398
  - Weekly Gemini/Groq/Workers AI official Free-tier report: https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-7301582535
  - Final Cloudflare Observability Dec 1 report: https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-7301622416
- PR #133 remains OPEN / DRAFT / UNMERGED; no merge authorization.
- PR #134 remains OPEN / DRAFT / UNMERGED; no merge authorization.
- Daily engineering automation `Automation_47dfcab693cc819181915f7498af1219`: **enabled**, Asia/Riyadh, daily flexible schedule; prompt now includes the final Cloudflare Observability pricing and account-level unknowns; next scheduled occurrence was `2026-12-01T09:00:00+03:00`.
- Weekly official API Free-tier automation `Automation_23faf3bbda7081918aff464ea39b3b9a`: **enabled**, Asia/Riyadh, weekly Sunday; next occurrence `2026-12-06T09:00:00+03:00`; prompt includes provider pricing, limits, privacy and account-specific verification requirements.
- Final Cloudflare account-monitor automation `Automation_96148afec6088191bafa1fd20e1e32e0`: **disabled** after its one final report on 2026-12-01, exactly as its instructions required. Do not recreate it unless separately requested.
- Actual Cloudflare Workers/Observability/Log Explorer plan, Billable Usage and invoice values remain UNVERIFIED. The canary source explicitly disables observability but is not deployment proof.
- A free direct fetch of the Streamlit URL and `/_stcore/health` returned an access/internal error from the web retrieval layer. This is not proof the app is down. Keep Streamlit live runtime SHA **UNVERIFIED**.
- No Production DB/Auth/RLS/Secrets/Edge Function/operator/Worker configuration was modified; no provider API calls or paid services were used.

At the next session start, always reread this latest baseline, Issue #79's newest comment and live GitHub Production HEAD before acting. Historical entries remain for audit chronology; do not treat their stale statuses or SHAs as current.


---

## Supabase Auth settings read-only boundary — 2026-12-01

- A fresh read-only `get_issues(type=security,severity=warning)` returned a complete Security Advisor result with the same two warnings already recorded: `auth_leaked_password_protection` and the intentional monitored `authenticated_security_definer_function_executable` on the Cloudflare admin RPC.
- The currently connected Supabase tool surface does not provide a read-only Auth configuration endpoint for the configured minimum password length/strength. Therefore the exact live value (12 vs 14 characters) remains **UNVERIFIED**; do not infer it from the user's earlier UI report or application-side validation, and do not change it through SQL or another route.
- No Auth setting was changed. HIBP remains disabled under the Free-plan constraint as recorded above.


---

## Engineering continuation checkpoint — 2026-12-01 (fresh verification after 6dbc7c5)

This section supersedes earlier open-PR counts, stale automation pointers, and any older check status that conflicts with the fresh reads below. It does not supersede historical evidence tied to a different commit.

### Production source and exact-head CI

- Production branch: `gitops-v0.4-final`.
- Fresh GitHub branch read: HEAD remains `20c0a34ebcead9503d53a93aa54b736aa8acfb3e`; no production source change was made in this continuation.
- Fresh exact-commit checks on the production SHA:
  - AI Council CI push run [#46580993079](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46580993079): SUCCESS.
  - Publish workflow for this push [#46580994092](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46580994092): SKIPPED; no release was created.
  - A Supabase Preview check observed on this commit was SKIPPED; never count this as PASS. The linked Supabase integration does not have preview branch creation enabled. No DB migration is present in PR #134.
- The prior post-merge production workflows on `20c0a34...` remain PASS: AI Council CI #46578461452, HOTFIX164.15 #46578461407, HOTFIX164.16 #46578461408, HOTFIX164.17 #46578461500, and Supabase integration check #142406981711.
- Repository ruleset [#25483477](https://github.com/Mamoussa1966/free-chat-app/rules/25483477) was read directly and is ACTIVE for the production branch: required strict status `CI / regression-and-package`, Squash-only merge, resolved review threads, no deletion/non-fast-forward, and no bypass actors. Important governance limitation: `required_approving_review_count=0`, so the ruleset does not enforce a human approval. The branch-protection endpoint itself returned 403 to the integration; do not claim more protection details than the readable ruleset exposes.

### Open pull-request inventory — fresh list (six, all Draft/Open/Unmerged)

| PR | Head SHA | Current finding / exact-head evidence | Guard |
|---|---|---|---|
| [#134](https://github.com/Mamoussa1966/free-chat-app/pull/134) | `23fde462cd5c8928a20d98f87f77c8ec01aecd41` | Documentation-only reconciliation of the Cloudflare/Supabase production state. Exact-head CI [#46581099567](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46581099567) SUCCESS; one required CI job completed successfully. No review submissions or review threads. | Keep Draft and unmerged absent separate owner authorization. |
| [#133](https://github.com/Mamoussa1966/free-chat-app/pull/133) | `e178e3da6c1cee5306adc6b7a4b66dde54a18734` | Gemini Free-tier attestation binds exact GCP project ID and API-key SHA-256; voice checks the credential passed. Push CI #46579426371 and PR CI #46579434617 SUCCESS, 1,067 passed / 3 skipped / 0 failed on exact head. No review submissions or threads. | Keep Draft and unmerged; the binding is not account billing proof. Gemini remains blocked pending project-specific Free/no-billing evidence and privacy assessment. |
| [#128](https://github.com/Mamoussa1966/free-chat-app/pull/128) | `88195a335992f549f24d45045bf963403b4376c6` | Production non-operator negative acceptance was already performed with the dedicated non-operator test identity: authenticated RPC denied with `admin_access_denied / operator_not_enrolled`; no Worker helper/deploy was reached. CI run #46478782851 and AI Council CI #46478782865 SUCCESS. | This was a controlled production denial probe with an audit entry. Do not repeat or merge this test-only PR. |
| [#127](https://github.com/Mamoussa1966/free-chat-app/pull/127) | `90e1572974e8dc57751576e8ae55e98abf78e6bd` | Same authorization denial probe is pinned to the isolated Supabase Test project. Supabase Auth live acceptance #46463019938 and AI Council CI #46463019658 SUCCESS. | Test-only, Draft; do not repeat absent regression or merge. |
| [#118](https://github.com/Mamoussa1966/free-chat-app/pull/118) | `f0290f4888474fe2fe6039e99267c49ec4948139` | Autonomous maintenance-agent proposal uses Gemini CLI with an explicit model and restricted file tools; AI Council CI #46397067255 SUCCESS. | Draft/NO-GO. Do not activate scheduler or invoke Gemini until private account Free/no-billing and data-use approval are independently established. |
| [#112](https://github.com/Mamoussa1966/free-chat-app/pull/112) | `f33a0f3a728221ffbe69bd422b462b4aa76e29d0` | Isolated Clerk pilot; prior CI/Auth refresh/PostgREST/RLS/browser/mobile/voice checks succeeded. No production auth migration. | Draft/NO-GO; Native Supabase Auth remains production path. Do not merge or delete pilot records/migrations. |

No PR merge was performed in this continuation. Existing authorization to merge #132 does not authorize any new PR.

### Production Supabase, security and identity gates

- Production project `wzhsilufajemyqtednie` and Test project `pidcepvwsezdrlhxqksg` both report `ACTIVE_HEALTHY`; organization plan is Free.
- Fresh Security Advisor read still returns exactly two warnings:
  1. `auth_leaked_password_protection`: HIBP leaked-password protection is disabled.
  2. `authenticated_security_definer_function_executable`: expected warning for the authenticated-only Cloudflare Admin dispatcher.
- Current official Supabase Password Security documentation [https://supabase.com/docs/guides/auth/password-security](https://supabase.com/docs/guides/auth/password-security) explicitly says leaked-password protection is available on Pro Plan and above. No paid upgrade or workaround is authorized.
- The actual hosted Auth minimum password length/strength remains UNVERIFIED (12 vs 14). Connected Supabase tools do not expose a read-only Auth configuration action. No SQL, secret or write API was used to infer/change it.
- Prior read-only gateway inspection remains current unless source/DB changes: one enabled Production operator row has the full supported action set except delete; identity has not been matched to owner approval. Do not alter or re-enroll it without proper verification and approval.

### Cloudflare gateway source and live-runtime distinction

- Supabase production `cloudflare-worker-admin` Edge Function remains ACTIVE v2 with `verify_jwt=true`; its deployed source previously matched the Git file byte-for-byte. This does not prove Cloudflare Worker canary traffic is active.
- Cloudflare account Workers plan/billing, Observability meter values, Log Explorer entitlement, invoices, and active canary deployment/traffic remain UNVERIFIED.
- Streamlit Community Cloud page and `/_stcore/health` were freshly attempted through the free web fetch path and both returned inaccessible/Internal Error. This is a retrieval failure, not proof the app is down. Runtime SHA remains UNVERIFIED.
- No Firecrawl/TinyFish/browser credits, provider calls, account tokens, production secrets, or private user data were used.

### Daily engineering execution and automation state

- The enabled daily engineering automation `Automation_47dfcab693cc819181915f7498af1219` was explicitly invoked with `run_now`; it returned an inline execution prompt ("Ready to run in this conversation"), not a completed background run record. The current conversation then carried out that saved review instruction against GitHub and Supabase sources. Do not represent the tool response as an independently recorded successful automation run.
- Daily engineering remains ENABLED, Asia/Riyadh, daily target 09:00; weekly API Free-tier review `Automation_23faf3bbda7081918aff464ea39b3b9a` remains ENABLED, next 2026-12-06 09:00 Asia/Riyadh.
- Final Cloudflare account-monitor task `Automation_96148afec6088191bafa1fd20e1e32e0` remains DISABLED after its required final 2026-12-01 report; do not recreate it.
- The prompts must be updated to read this baseline, Issue #79's newest comment, live Production HEAD, all six open PRs and exact-head checks at the start of every future run. Preserve $0/no-secret/no-provider/no-unauthorized-merge constraints.

### Internal provider-boundary hardening review

- `providers.call_seat(..., model_candidates=...)` still accepts an explicit candidate tuple for non-Cloudflare seats; the Cloudflare seat performs an in-function allowlist recheck.
- The observed Streamlit request path captures candidates via `capture_model_candidates()`, which resolves through `get_model_candidates_for_dispatch()`, and passes those app-owned candidates into `call_seat`. No public HTTP/UI path accepting arbitrary user input as `model_candidates` was established.
- Keep this as internal hardening follow-up, not a confirmed externally exploitable vulnerability. Do not change the cascade or force model compatibility without a call-graph/taint review and targeted regression plan. No provider API calls were used.

### Next safe actions

1. Continue fresh read-only inspection of GitHub, Supabase and official docs, and update the permanent baseline/Issue #79 after meaningful results.
2. Keep PR #133/#134 Draft and unmerged absent explicit authorization; keep #127/#128/#112/#118 test/pilot proposals out of production.
3. Pursue no-cost first-party Cloudflare plan/traffic evidence and Streamlit runtime binding only if an authorized free read-only source becomes available. Otherwise preserve UNVERIFIED.
4. Do not repeat successful mobile/Auth/RLS/voice/backup tests or existing controlled production denial probes without a specific regression.
5. Do not activate Gemini/Groq/Workers AI, paid features, or autonomous provider workflows until account-level zero-cost eligibility and privacy are independently proven.


## Final persistence sync — 2026-12-01

- This continuation's detailed report is persisted in Issue #79 comment [#7301735077](https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-7301735077); the Issue body has also been updated as the resumption index.
- The daily engineering automation `Automation_47dfcab693cc819181915f7498af1219` prompt was successfully updated and remains ENABLED, Asia/Riyadh daily at its existing 09:00 target. Its new instructions include the current production SHA, the six-PR inventory, current security gates, and this report/issue as the first references.
- The weekly official API Free-tier automation `Automation_23faf3bbda7081918aff464ea39b3b9a` prompt was successfully updated and remains ENABLED on its existing weekly Sunday schedule, next 2026-12-06 09:00 Asia/Riyadh.
- Neither automation schedule was changed. The Cloudflare final monitor remains DISABLED per its completed one-time final-report instruction.
- The immediate daily automation `run_now` response was an inline task request, not a completed background run. The saved engineering prompt was executed in this conversation with direct GitHub/Supabase reads; do not claim a separately recorded background run.
- No new production source, Auth, RLS, DB, Secret, Edge Function, operator, Worker or conversation-data mutation occurred. No provider API request, Firecrawl/TinyFish/browser credit, or paid action occurred.


---

## Latest continuation — daily engineering and provider review (2026-12-01)
This section is the newest chronological resumption record. It supersedes every older baseline or prompt statement that calls the official API Free-tier review weekly/Sunday, treats an older evidence SHA as current, or claims a Cloudflare monitor is active. Historical test evidence remains valid only for the exact source SHA and run that produced it.

### Production source pointer and limitation

- Production branch: `gitops-v0.4-final`.
- Newest GitHub repository commit search on 2026-12-01 returned `20c0a34ebcead9503d53a93aa54b736aa8acfb3e`, matching the last recorded Production HEAD after PR #132. No newer repository commit was observed.
- The connected GitHub read surface confirms that the production branch exists and that `20c0a34...` is the newest repository commit, but it does not expose a direct branch-ref SHA read action in this session. Therefore this checkpoint describes `20c0a34...` as the latest confirmed/consistent Production pointer, not as a freshly returned branch-ref response.
- Production CI evidence remains AI Council CI #46580993079 SUCCESS; publish run #46580994092 SKIPPED (no release). Do not equate CI/source state with Streamlit deployment.
- Streamlit Community Cloud runtime/source SHA remains UNVERIFIED. Prior endpoint retrieval errors do not prove the app is down.

### Open PR inventory

Fresh Issue reads on 2026-12-01 confirmed all six entries below remain OPEN. The latest exact-head record remains Issue #79 comment #7301735077. Their Draft/Unmerged flags and SHAs below are last recorded in that exact-head inventory; re-read PR detail before any action.

| PR | Last recorded exact head | State / guard |
|---|---|---|
| #134 | `23fde462cd5c8928a20d98f87f77c8ec01aecd41` | Documentation-only Cloudflare gateway reconciliation; CI #46581099567 SUCCESS; Draft/Open/Unmerged. No merge authorization. |
| #133 | `e178e3da6c1cee5306adc6b7a4b66dde54a18734` | Gemini project/key confirmation binding; 1,067 passed / 3 skipped; Draft/Open/Unmerged. Does not prove account Free/no-billing. No merge authorization. |
| #128 | `88195a335992f549f24d45045bf963403b4376c6` | Production non-operator denial probe completed; denied as `admin_access_denied / operator_not_enrolled`; do not repeat. Draft/Open/Unmerged. |
| #127 | `90e1572974e8dc57751576e8ae55e98abf78e6bd` | Isolated Test-project non-operator denial probe completed; do not repeat. Draft/Open/Unmerged. |
| #118 | `f0290f4888474fe2fe6039e99267c49ec4948139` | Gemini autonomous maintenance proposal remains Draft/NO-GO; do not activate or merge. |
| #112 | `f33a0f3a728221ffbe69bd422b462b4aa76e29d0` | Isolated Clerk pilot remains test-only Draft/NO-GO; Native Supabase Auth remains production path. |

No merge, Ready-for-review transition, deployment, rollback, branch-protection change or direct Production write occurred in this continuation.

### Automation state — freshly verified

- Engineering automation `Automation_47dfcab693cc819181915f7498af1219`: ENABLED, Asia/Riyadh, daily. Its prompt was updated successfully with mandatory continuity reads, $0/security constraints, serial evidence writes and correction of the provider-review cadence.
- Official API Free-tier review `Automation_23faf3bbda7081918aff464ea39b3b9a`: ENABLED, Asia/Riyadh, DAILY. Its prompt was updated successfully. This daily schedule supersedes all older prompt/baseline text calling it weekly or Sunday.
- Both tasks were invoked with `run_now`; both returned an inline execution prompt (“Ready to run in this conversation”), not a completed background-run record. Their saved instructions were executed in this conversation. Do not claim an independent completed background run.
- Cloudflare account monitor `Automation_96148afec6088191bafa1fd20e1e32e0`: DISABLED after its final required report on 2026-12-01. Do not recreate without a separate request.

### Daily official-source provider review — 2026-12-01

No provider API request, inference, quota probe, credential use, account login, account setting change or billing action occurred.

- **Gemini API: BLOCKED / account UNVERIFIED.** Public free model pricing is not proof of this project's Free eligibility or no-billing status. Exact quotas/model availability are project-specific. Unpaid-service content may be used by Google to improve products and may be human-reviewed under applicable terms; confidential Council conversation history must not be sent to Gemini Free. PR #133's project ID/key-fingerprint binding is a freshness control, not billing evidence. Official references: [pricing](https://ai.google.dev/gemini-api/docs/pricing), [rate limits](https://ai.google.dev/gemini-api/docs/rate-limits), [terms](https://ai.google.dev/gemini-api/terms).
- **Groq API: BLOCKED / account settings UNVERIFIED.** Official rate-limit documentation says the exact limits are organization-specific and visible in the organization's Limits page; public tables are Developer-plan summaries, not Free-plan limits. Rate dimensions include RPM/RPD/TPM/TPD and audio seconds; exceeded limits return HTTP 429. Developer tier is pay-as-you-go and requires a valid payment method. Inference content may be retained up to 30 days for reliability/abuse monitoring unless Zero Data Retention is enabled; actual ZDR status remains unverified. References: [rate limits](https://console.groq.com/docs/rate-limits), [billing FAQ](https://console.groq.com/docs/billing-faqs), [data use](https://console.groq.com/docs/your-data).
- **Cloudflare Workers AI: public Free allowance documented; account plan UNVERIFIED.** Official pricing currently documents 10,000 Neurons/day on Workers Free, reset at 00:00 UTC, with operations failing after the Free allocation is exhausted. On Workers Paid, usage beyond the allocation is billed at $0.011/1,000 Neurons. Some models require Paid billing; the model catalog/changelog lists `@cf/zai-org/glm-4.7-flash` and `@cf/google/gemma-4-26b-a4b-it` as Free-available. Standard inference is zero-retention after processing and Customer Content is not used to train models, with storage/logging/stateful feature exceptions. Actual account Workers plan, billing, spend control, meter, active canary traffic and invoices remain UNVERIFIED. References: [pricing](https://developers.cloudflare.com/workers-ai/platform/pricing/), [Workers AI limits](https://developers.cloudflare.com/workers-ai/platform/limits/), [account spending limits](https://developers.cloudflare.com/workers/platform/limits/), [data usage](https://developers.cloudflare.com/workers-ai/platform/data-usage/), [model plan notice](https://developers.cloudflare.com/changelog/product/workers-ai/).

**Provider decision unchanged:** Gemini, Groq and Workers AI remain BLOCKED/UNVERIFIED for AI Council dispatch until relevant account/project Free/no-billing, exact model eligibility and no-charge hard-stop behavior are independently confirmed from authorized free first-party read-only account data. No provider calls or model activation.

### Safety and regression preservation

- $0 only; no paid plans, cards, credits, billing, paid fallback, Local Engine, Dynamic Model Discovery, automatic model selection, Firecrawl, TinyFish or credit-consuming browser.
- No Production source, DB, Auth, RLS, Secrets, Edge Function, Worker, operator, or conversation-data mutation; no PR merge.
- No rerun of successful mobile, Auth/refresh, RLS, backup/restore, voice, HOTFIX164.30 closure or controlled denial probes absent a relevant source change or concrete regression.
- Supabase Production/Test state, Security Advisor warnings and Auth password-length boundary remain as previously recorded; actual hosted minimum password strength (12 vs14) is UNVERIFIED.
- Cloudflare account billing/Observability/Log Explorer/active traffic remain UNVERIFIED. The final account-monitor automation is disabled by design.

### Permanent Issue #79 report and next actions

- Detailed 2026-12-01 continuation and provider review: [Issue #79 comment #7302243118](https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-7302243118).
- At every session start, read this baseline, Issue #79 body and its newest comment; then obtain current Production/PR evidence. Never trust a saved SHA pointer alone.
- After meaningful work, append one new dated checkpoint to this baseline and Issue #79; serialize baseline writes. Update both recurring prompt pointers to the exact new baseline commit/blob/comment references.
- Continue seeking Streamlit runtime SHA and Cloudflare account-level billing/traffic proof only via free, authorized, first-party read-only sources. If unavailable, retain UNVERIFIED.


---

## Provider-dispatch boundary trace — 2026-12-01

This is a read-only source-trace result and supersedes earlier wording that described this provider-boundary review as wholly pending.

- Production branch files read: `providers.py` blob `33d9d1ea5d8039be673f3c18241750bba981f70f`; `main.py` blob `e2b8b100cb953e6335d3c01ba0e9bbd77a255dc0`.
- `get_model_candidates_for_dispatch()` in providers.py returns candidates only for the explicitly gated Gemini and Cloudflare Workers AI seats; other provider seats return an empty tuple. `capture_model_candidates()` derives the runtime snapshot from that function.
- Main application startup captures that snapshot server-side. The UI multiselect accepts provider seat keys, not model identifiers. `_run_round()` passes the application-owned snapshot through `_dispatch_gate()` and `_round_model_candidates()` to `call_seat()`. `diagnostic_seat()` separately intersects caller-supplied candidates with the approved candidates.
- `call_seat()` itself still trusts caller-supplied candidates for non-Cloudflare seats; Cloudflare candidates are revalidated inside the function. This is a **confirmed internal defense-in-depth gap**, but the focused trace did **not** establish an externally user-controlled path to arbitrary model candidates. Do not label it an externally exploitable vulnerability.
- No code patch was made because the connected GitHub read surface in this trace did not expose a repository tree/code-search operation to enumerate every test/call site. Compatibility impact on direct provider/cascade tests has not yet been mapped.
- Next safe engineering step: enumerate every production/test call site; add a narrow all-seat boundary intersection with `get_model_candidates_for_dispatch(seat)`; preserve Gemini/Cloudflare identity, order, cascade behavior, zero transport retries and Request determinism; add focused positive/negative injected-candidate tests; run only the affected focused tests and exact-head CI; open a Draft PR from the current Production base. No merge or provider activation without separate authorization.
- Full trace, file links, line ranges, and explicit scope caveat: [Issue #79 comment #7302276759](https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-7302276759).
- No source/DB/Auth/RLS/Secret/Worker/operator/conversation-data mutation and no provider API call occurred in this trace.


---

## Direct ref and provider call-site inventory — 2026-12-01

This section supersedes the earlier temporary limitation statement in the previous continuation report.

### Production branch ref — direct read completed

- GitHub Git Data endpoint `GET /repos/Mamoussa1966/free-chat-app/git/ref/heads/gitops-v0.4-final` returned exact ref `refs/heads/gitops-v0.4-final` and object SHA `20c0a34ebcead9503d53a93aa54b736aa8acfb3e`.
- This is now a direct branch-ref verification, not merely a repository commit-search inference.
- PR #133 and #134 each report the same exact base SHA `20c0a34...`.

### Fresh PR metadata on 2026-12-01

All six PRs individually fetched as OPEN / Draft / Unmerged. Their exact heads and PR-reported base SHAs are:

| PR | Head SHA | Base SHA | Mergeable |
|---|---|---|---|
| #134 | `23fde462cd5c8928a20d98f87f77c8ec01aecd41` | `20c0a34ebcead9503d53a93aa54b736aa8acfb3e` | true |
| #133 | `e178e3da6c1cee5306adc6b7a4b66dde54a18734` | `20c0a34ebcead9503d53a93aa54b736aa8acfb3e` | true |
| #128 | `88195a335992f549f24d45045bf963403b4376c6` | `487fd1d24d8cac2180a76102725ef4c5a8e07569` | true |
| #127 | `90e1572974e8dc57751576e8ae55e98abf78e6bd` | `487fd1d24d8cac2180a76102725ef4c5a8e07569` | true |
| #118 | `f0290f4888474fe2fe6039e99267c49ec4948139` | `9bb006b97fd8e07e8ba55d73e32ae1fb8a8d60e0` | true |
| #112 | `f33a0f3a728221ffbe69bd422b462b4aa76e29d0` | `b4883ff5f33aa721c42909a2b09a2f2baf8325e8` | false |

Mergeability is metadata only, not permission. No PR changed state, was merged, marked Ready, or rebased.

### Expanded provider-boundary call-site/test inventory

- GitHub code search on the current Production commit returned 36 file-level results for `call_seat(` and 15 test files for `providers.call_seat(`.
- The active route remains: `main.py` captures app-owned candidates through `capture_model_candidates()`; UI choice is provider seat keys only; `_dispatch_gate()` and `_round_model_candidates()` pass the approved snapshot; `diagnostic_seat()` separately intersects candidates with `get_model_candidates_for_dispatch()`.
- Direct adapter tests deliberately pass synthetic candidate names to test transport and cascade mechanics across seats, including `tests/test_core.py`, `test_cascade_order.py`, `test_hotfix17_fixes.py`, `test_hotfix62_latency_contract.py`, `test_hotfix64_seat_budget.py`, `test_gemini_latency.py`, `test_gemini_latency_hardening.py`, `test_model_execution_identity.py`, `test_model_identity_attestation.py`, `test_execution_identity.py`, `test_deepseek_integration.py`, `test_grok_integration.py`, `test_claude_integration.py`, `test_provider_runtime.py`, `test_no_response_public_diagnostic.py`, `test_hotfix87_provider_reliability.py`, and Cloudflare-specific policy tests.
- An unconditional all-seat allowlist intersection in `call_seat()` would block those adapter-level tests and requires an explicit safe test-only adaptation. It must not turn fake test candidates into real provider API calls.
- The residual issue remains an internal defense-in-depth concern for direct non-Cloudflare calls, not an established external user-controlled route.
- No code patch and no test rerun was performed. The next safe engineering step is to design a narrow internal dispatcher contract so application/provider calls require the server-owned, policy-approved candidate snapshot while adapter tests use explicit mocked/fake call boundaries; add negative injection tests proving no HTTP request; run only targeted policy/dispatch/cascade/identity suites; open a Draft PR. Do not merge or activate a provider.
- Detailed report: [Issue #79 comment #7302327467](https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-7302327467).

No Production source/DB/Auth/RLS/Secrets/Worker/operator/conversation-data change; no API call, CI run or paid/credit action.



---

## Security and Public Beta daily monitor reactivated — 2026-12-01

- Dedicated Security/Auth/Performance/Public Beta monitoring automation `Automation_6af2e67dd9b481918a6478b70cf1e1b7` was re-enabled and renamed `متابعة الأمن وجاهزية Public Beta`.
- It is ENABLED with a daily Asia/Riyadh schedule target at 10:00, after the 09:00 engineering and provider-review tasks.
- Its prompt was updated with current baseline/Issue #79/Production/PR pointers, all $0 and read-only constraints, explicit Auth settings UNVERIFIED, current Security Advisor warnings, Cloudflare and Streamlit runtime UNVERIFIED, and Public Beta NO-GO until evidence plus owner approval.
- This monitor is explicitly report-only/read-only: it must not write the baseline or Issue #79 body and must not modify other automation prompts. The engineering daily task owns consolidated permanent evidence updates to avoid parallel file-write races.
- The three active daily tasks are now:
  1. Engineering `Automation_47dfcab693cc819181915f7498af1219`: 09:00 Asia/Riyadh.
  2. API Free-tier review `Automation_23faf3bbda7081918aff464ea39b3b9a`: 09:00 Asia/Riyadh.
  3. Security/Auth/Performance/Public Beta `Automation_6af2e67dd9b481918a6478b70cf1e1b7`: 10:00 Asia/Riyadh.
- Cloudflare final account monitor `Automation_96148afec6088191bafa1fd20e1e32e0` and Observability expiry monitor `Automation_6aef6367c42c81918c3c27cfc15f0aec` remain DISABLED after their defined final-report windows ended 2026-12-01. Do not recreate them.
- The three daily automation schedules are enabled; this does not claim an autonomous run has already completed for today. Previous `run_now` results returned inline prompts, and the corresponding work was executed directly in this conversation.
- The current Public Beta decision remains NO-GO/BLOCKED; no launch approval or risk acceptance is inferred.
- Latest supporting Issue #79 comment: [#7302358769](https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-7302358769).
- No Production source, DB/Auth/RLS, Secrets, Edge Function, Worker, operator record, conversation data or provider account changed. No provider API call, inference, paid action or credit-consuming browser was used.


---

## Live security review — 2026-12-01

This is the newest live read-only Security/Auth/Performance/Release-gate review; supporting detail is in [Issue #79 comment #7302453151](https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-7302453151).

### Supabase project and advisors

- Production project `wzhsilufajemyqtednie`, `ai-council-storage-prod`: ACTIVE_HEALTHY; ap-south-1; PostgreSQL 17.11.0.003.
- Organization `pkpwycynhupcycirckog`: Free (`tier_free`). Applied migrations=5; latest `20261110091030_enforce_terminal_request_round_lifecycle`.
- Security: exactly 2 WARN — `authenticated_security_definer_function_executable` on intentional authenticated facade `public.cloudflare_worker_admin_dispatch`, and `auth_leaked_password_protection` disabled.
- Performance: exactly 2 INFO — unindexed `created_by` and `updated_by` FKs on `private_cloudflare.worker_admin_operators`.
- Health: zero lints/issues; check complete.
- Metadata counts only: `public.council_conversations` rows=2; `worker_admin_allowlist`=1; `worker_admin_versions`=4; `worker_admin_audit`=8; `worker_admin_operators`=1. No record content or personal IDs read.

### Worker Admin gateway / private schema authorization

- 14 functions in `private_cloudflare` reference that schema: owner postgres, SECURITY INVOKER, fixed search_path, no EXECUTE to anon/authenticated/service_role/PUBLIC.
- Only public-schema function referencing `private_cloudflare` is `public.cloudflare_worker_admin_dispatch`: owner postgres; SECURITY DEFINER; search_path `pg_catalog, auth, private_cloudflare`; authenticated EXECUTE true; anon/service_role/PUBLIC false.
- It validates authenticated non-anonymous/non-deleted/non-banned user; requires enabled operator and allowed action; enforces AAL2 for all non-list operations; list maps to inspect and requires null worker name/empty object payload; delete is unsupported; register and set_policy reject delete/allow_delete; payload bounded. This accounts for the intentionally remaining Security Advisor warning. Do not revoke or mutate.
- Private schema USAGE false for anon/authenticated/service_role. Four private tables have RLS and FORCE RLS enabled, postgres-only ALL policies, and no SELECT/INSERT/UPDATE/DELETE privileges for those client roles.
- `worker_admin_delete` is non-executable to client roles and requires a test-only unprotected allowlist entry, exact matching delete permission/confirmation, identity reread, empty references, disabled workers.dev and post-delete 404. It was not called.
- `worker_admin_set_policy` includes explicit exact-confirmation demotion from production protection, accessible only via the operator/AAL2 gateway. Continue monitoring it as a privileged path.
- Aggregate-only operator check: 1 row, 1 enabled, creator=owner, updated_by NULL. Allowlist: 1 enabled staging row, 0 production rows, 0 delete-enabled rows.
- Audit: 8 rows; append-only BEFORE UPDATE/DELETE and context triggers active; operator audit and no-delete triggers active.
- `current_setting('pgrst.db_schemas',true)` returned NULL; exposed Data API schemas remain UNVERIFIED.
- Production Edge Function `cloudflare-worker-admin`: ACTIVE v2, verify_jwt=true, source SHA-256 `752108ca1ef1787c06e8872822a14877b9efea57854bce9e2bde3314df5e8044`. Source uses publishable/legacy anon key, validates current user via getUser, forwards user's JWT to RPC; no service-role/secret key read. Source read only, no invocation/deploy.

### Council conversation persistence

- `public.council_conversations`: RLS=ON, FORCE RLS=ON.
- authenticated has SELECT/INSERT/UPDATE/DELETE; anon and service_role have none.
- Four authenticated-only owner policies: SELECT/DELETE use `auth.uid() IS NOT NULL AND owner_id=(SELECT auth.uid())`; INSERT checks owner_id in WITH CHECK; UPDATE enforces owner_id in both USING and WITH CHECK.
- Row count=2 is metadata only; no canonical_record or conversation content queried.

### Performance

- `worker_admin_operators`: 1 row, heap 8192 bytes, total 32768 bytes; cumulative stats seq_scan 272, seq_tup_read 260, idx_scan 17, idx_tup_fetch 9, insert 1, updates/deletes 0. The security review itself ran SELECTs; do not attribute cumulative increases to user workload.
- EXPLAIN ANALYZE of created_by and updated_by filters used Seq Scan, one buffer hit each, execution 0.073ms and 0.075ms. No measured index benefit; no DDL/index change.
- pg_stat_statements filtered metadata only; no actionable slow query established.

### Auth / Password

- Actual hosted Auth settings and minimum password remain UNVERIFIED via connected read-only account surface. Last user-visible Dashboard screenshot/data from 2026-11-12 is historical, not a current API read. Preserve the selected 12-character minimum; do not change to 14 or save settings.
- Current official Supabase password documentation: leaked-password check through HaveIBeenPwned is Pro+; fewer than 8 characters not recommended; reauthentication for a session created within 24h is distinct from requiring current password. Organization is Free; no upgrade. Reference: [Supabase Password Security](https://supabase.com/docs/guides/auth/password-security).
- MFA enrollment/enforcement for all users is not proven by provider availability/configuration alone.

### GitHub / Release

- Direct branch ref confirms `gitops-v0.4-final` HEAD=`20c0a34ebcead9503d53a93aa54b736aa8acfb3e`.
- Active ruleset #25483477 covers default branch and `gitops-v0.4-final`; strict required `CI / regression-and-package`, linear history, deletion/non-fast-forward prohibited, no bypass actors and current_user_can_bypass=never. However required approval count=0 and code-owner review=false; retain as release-governance WARN.
- Production CI #46580993079 completed SUCCESS on exact SHA.
- Publish #46580994092 completed SKIPPED; no release produced.
- All six PRs #134/#133/#128/#127/#118/#112 remain OPEN/Draft/Unmerged per the fresh inventory in comment #7302327467. No merge/ready transition.
- Streamlit runtime SHA remains UNVERIFIED. Cloudflare account plan/billing, Observability/Log Explorer usage and active canary traffic remain UNVERIFIED.

### Decision

- Security remains WARN (2) with bounded gateway/RLS controls; performance INFO (2) without measured indexing benefit; Health PASS (0 lints).
- Auth settings, Cloudflare account billing/traffic and Streamlit runtime remain UNVERIFIED.
- Public Beta remains **NO-GO / BLOCKED** until outstanding gates are proven and owner explicitly accepts any residual risks.
- No source/DB/Auth/RLS/secret/Worker/operator/conversation write, no provider call, no tests, CI, merge, release or paid/credit service used in this review.
- Next bounded engineering work remains a safe internal provider dispatch contract preserving mocked adapter tests, described in comment #7302327467; no patch until design/tests are ready.



---

## Daily automation single-writer protocol — 2026-12-01

The automation prompts have been adjusted to prevent parallel writes to the same evidence file or Issue.

- Provider API review `Automation_23faf3bbda7081918aff464ea39b3b9a`: ENABLED, daily target 08:00 Asia/Riyadh beginning 2026-12-02; explicitly report-only. It may not write the repository, baseline, Issue #79, or automation prompts.
- Engineering `Automation_47dfcab693cc819181915f7498af1219`: ENABLED, daily target 09:00 Asia/Riyadh; the sole recurring writer for baseline file, consolidated Issue #79 comment/body, and all three task pointers.
- Security/Public Beta `Automation_6af2e67dd9b481918a6478b70cf1e1b7`: ENABLED, daily target 10:00 Asia/Riyadh; explicitly report-only.
- Daily targets are flexible recurring targets, not guaranteed exact times. The intended order is provider report, engineering consolidation, security/Public Beta report.
- Engineering must read same-day reports when completed; when unavailable, retain prior evidence and report the missing input rather than inventing results.
- Both Cloudflare final-report monitors remain disabled.
- No production source/database/Auth/RLS/secrets/Worker/operator/provider-account mutation occurred with these schedule/prompt changes.
- Supporting Issue #79 comment: [#7302485487](https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-7302485487).


---

## Authoritative daily engineering continuation — 2026-12-01 08:10 UTC (supersedes prior PR inventory and current-run pointers)

This addendum is the newest status record. Historical sections above remain useful for chronology but must not override the exact-head verification and automation order below.

### Production source and checks

- Production branch: `gitops-v0.4-final`.
- Direct GitHub branch ref remains `20c0a34ebcead9503d53a93aa54b736aa8acfb3e`.
- Production required CI remains SUCCESS; publish workflow is SKIPPED (no release). Supabase Preview is SKIPPED and is not a passing check.
- Production runtime SHA in Streamlit Community Cloud remains UNVERIFIED. Cloudflare account plan/billing, Observability/Log Explorer meters/invoices, and active canary traffic remain UNVERIFIED.
- No production code, deployment, DB, Auth, RLS, Secret, operator, Worker or account setting was changed.

### New Draft PR #135 — runtime dispatch allowlist revalidation

- URL: https://github.com/Mamoussa1966/free-chat-app/pull/135
- Branch: `fix/verified-free-model-dispatch-gate-20261201`
- Current exact head: `514bcc34ec9de12146177f33c7a90d153fafbabf`
- Base: `gitops-v0.4-final` at `20c0a34ebcead9503d53a93aa54b736aa8acfb3e`
- Exactly two files: `main.py`, `tests/test_hotfix132_dispatch_gate.py`.
- The actual Streamlit user-submission route and the HOTFIX141 A/B/C runtime harness opt into an application-owned, fresh `get_model_candidates_for_dispatch(seat)` snapshot immediately before dispatch. All supplied candidates are compared against the allowlist. Any unapproved or mixed list fails closed. This is a local check and does not contact a provider.
- Internal offline adapter/harness call signatures are preserved when the explicit live-runtime enforcement flag is absent. This maintains test isolation and synthetic-model compatibility.
- Current exact-head required CI push and PR runs both SUCCESS: [#46604250723](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46604250723) and [#46604257241](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46604257241). The regression suite reports **1,065 passed, 3 skipped**; release ZIP integrity and SHA-256 sidecar checks succeeded.
- Exact-head Python matrix and Supabase Preview jobs are SKIPPED (not PASS). At the time of this addendum, dedicated phone-browser, Auth/restore/account-switching, Supabase RLS two-account and virtual-microphone jobs are still IN_PROGRESS; append a follow-up only after exact-head completion.
- Two intermediate code heads were rejected and superseded: `bf4f762d...` produced 20 offline harness failures because the resolver was invoked in synthetic tests; `384a393c...` produced one observer-signature failure because an optional argument was passed even when not enforcing. The call path was corrected. Do not attribute these intermediate failures to current head `514bcc34...`.
- PR #135 is OPEN / DRAFT / UNMERGED. No merge, Ready-for-review transition or deployment is authorized.

### Current open PR inventory — seven, all open Draft/unmerged

- #135 — dispatch allowlist revalidation, current head `514bcc34ec9de12146177f33c7a90d153fafbabf`, exact-head required CI PASS; separate browser/Auth/RLS/voice checks pending.
- #134 — Cloudflare gateway documentation reconciliation, head `23fde462cd5c8928a20d98f87f77c8ec01aecd41`, exact-head CI passed.
- #133 — Gemini Free confirmation project/key binding, head `e178e3da6c1cee5306adc6b7a4b66dde54a18734`, exact-head CI passed; not proof of account billing tier.
- #128 — production non-operator denial probe already completed; do not repeat.
- #127 — isolated Test-project non-operator denial probe already completed; do not repeat.
- #118 — autonomous Gemini maintenance agent, Draft/NO-GO; do not activate without account-specific Free/no-billing and privacy approval.
- #112 — isolated Clerk pilot, Draft/NO-GO; Native Supabase Auth remains production path.

No PR is authorized for merge. Existing #132 merge authorization does not extend to any other PR.

### Daily provider review — official-source check on 2026-12-01

No API test, inference, credential, billing or account-login action was performed.

- Gemini Developer API pricing lists selected Standard models including `gemini-3.8-flash`, `gemini-3.6-flash`, `gemini-3.5-flash` and `gemini-3.5-flash-lite` with Free input/output. The Free tier explicitly permits using content to improve Google products. Rate limits (RPM/TPM/RPD) are project-specific and RPD resets at midnight Pacific. Account/project Free tier and no-billing linkage remain UNVERIFIED. Paid per-token prices on the official page change on 2027-01-01 for listed models; this does not change the project decision.
  - Official references: https://ai.google.dev/gemini-api/docs/pricing and https://ai.google.dev/gemini-api/docs/rate-limits
- Groq Free limits are organization/model-specific and visible in the org Console; the public rate-limit table is Developer-tier baseline and must not be used as Free limits. Developer tier is pay-as-you-go and requires a valid payment method. Inference data is not retained by default, but reliability/abuse logs may retain customer inputs/outputs up to 30 days unless ZDR is enabled. Project tier, exact quotas and ZDR configuration remain UNVERIFIED.
  - Official references: https://console.groq.com/docs/rate-limits, https://console.groq.com/docs/billing-faqs, https://console.groq.com/docs/your-data
- Cloudflare Workers AI Workers Free allowance is 10,000 Neurons/day, resets 00:00 UTC, and Free requests fail when the allowance is exhausted; Workers Paid usage over the allowance is charged at $0.011 per 1,000 Neurons. `@cf/zai-org/glm-4.7-flash` remains a Free-listed candidate. The account plan, spending-limit configuration and active Worker traffic remain UNVERIFIED. Standard inference content is not retained after processing and is not used to train models, subject to storage/logging/stateful-feature exceptions.
  - Official references: https://developers.cloudflare.com/workers-ai/platform/pricing/, https://developers.cloudflare.com/workers/platform/limits/, https://developers.cloudflare.com/workers-ai/platform/data-usage/
- Decision: Gemini, Groq and Cloudflare Workers AI remain BLOCKED / UNVERIFIED for Council dispatch until exact account-level Free/no-billing and stop behavior are independently proven. Gemini Free is unsuitable for confidential Council history unless its data-use implications are assessed and explicitly accepted. No provider call was made.

### Security and Public Beta status

- Production and Test Supabase remain ACTIVE_HEALTHY; Production organization plan remains Free.
- Latest Security Advisor: two WARNs — authenticated-only SECURITY DEFINER Cloudflare gateway facade (intentional, monitored), and HIBP leaked-password protection disabled (Free-plan limitation). No paid upgrade.
- Performance Advisor: two INFO notices for unindexed operator metadata fields; Health Advisor: zero warnings. No index/DDL change is justified by current measurement.
- Private helper functions/tables remain restricted, RLS/FORCE RLS is enabled on private data, and public conversation access policies are owner-bound through `auth.uid()`.
- One enabled production operator row remains; an independent match to an owner-authorized identity/approval record is still UNVERIFIED. Do not change or re-enroll the operator.
- Actual hosted Auth password minimum/strength remains UNVERIFIED. Do not infer 12/14 or change the setting through secrets/SQL/paid browser.
- Public Beta remains NO-GO/BLOCKED pending Streamlit runtime/source identity, Cloudflare plan/billing/traffic evidence, operator-owner authorization and final release-governance closure.

### Automation schedule and write ownership — authoritative

- Provider review `Automation_23faf3bbda7081918aff464ea39b3b9a`: ENABLED, daily, Asia/Riyadh target 08:00, first next run 2026-12-02. Today's report was executed in this conversation from the stored instruction; `run_now` returned an inline prompt, not an independent completed background run.
- Engineering `Automation_47dfcab693cc819181915f7498af1219`: ENABLED, daily, Asia/Riyadh target 09:00. This is the sole writer of the permanent baseline and Issue #79.
- Security/Public Beta `6af2e67dd9b481918a6478b70cf1e1b7`: ENABLED, daily, Asia/Riyadh target 10:00, report-only. Today's recorded read-only report completed at approximately 10:56 Riyadh time.
- Cloudflare final-monitor automations remain disabled after their required Dec 1 final report; do not recreate.
- Single-writer protocol: engineering reads baseline + Issue #79 newest comment + live Production branch/PRs/checks; publishes one chronological Issue #79 report; appends one dated superseding baseline addendum; then refreshes Issue #79 and automation pointers. Provider/security tasks are report-only and never write the baseline. Serialize all writes to this file.
- Preserve $0, no paid/credit-consuming services, no provider calls, no secrets, no unauthorized merges, no production mutations, and no repetition of successful tests absent relevant code/config change or concrete regression.

### Latest report pointer

- This continuation's issue report: https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-7304964638
- Latest permanent baseline branch remains `evidence/acceptance/20261130-8768e4a-mobile-fix`; refresh its exact Commit and Blob SHA in Issue #79 immediately after this append operation.


---

## PR #135 exact-head acceptance closure — 2026-12-01 08:11 UTC (supersedes previous IN_PROGRESS state)

All previously pending workflow checks have now completed against exact PR head `514bcc34ec9de12146177f33c7a90d153fafbabf`.

| Gate | Exact run | Result |
|---|---:|---|
| Required core CI — push | #46604250723 | PASS |
| Required core CI — PR | #46604257241 | PASS |
| Python regression suite | Included in core CI | 1,065 passed / 3 skipped |
| Release ZIP and SHA-256 sidecar | Included in core CI | PASS |
| Real Council phone viewport | #46604257289 | PASS |
| Supabase Auth login / encrypted restore / account switching | #46604257289 | PASS |
| Supabase RLS two-account isolation | #46604257298 | PASS |
| Virtual microphone and audio preview | #46604257333 | PASS |
| Python version matrix | #46604257311 | SKIPPED — not PASS |
| Supabase Preview | #46604257241 | SKIPPED — not PASS |

- PR #135 remains Draft / Open / Unmerged: https://github.com/Mamoussa1966/free-chat-app/pull/135.
- Current PR head: `514bcc34ec9de12146177f33c7a90d153fafbabf`; base Production SHA: `20c0a34ebcead9503d53a93aa54b736aa8acfb3e`.
- Changed files remain only `main.py` and `tests/test_hotfix132_dispatch_gate.py`.
- The change scopes fresh zero-cost allowlist revalidation to the actual Streamlit user-submission path and the HOTFIX141 A/B/C runtime harness. Offline adapter/test callers retain their historic synthetic-model call contracts.
- No provider API/inference call, production write, DB/Auth/RLS/Secret/Worker/operator mutation, deploy, merge or billing action occurred.
- Production branch remains directly verified at `20c0a34ebcead9503d53a93aa54b736aa8acfb3e`.
- Python matrix and Supabase Preview are intentionally recorded as SKIPPED, never PASS.
- Streamlit runtime SHA, Cloudflare account billing/plan/active traffic, actual hosted Auth settings, and independent owner approval for the enabled Worker operator remain UNVERIFIED. Public Beta remains NO-GO/BLOCKED.

### Newest Issue #79 evidence
- Initial engineering continuation: https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-7304964638
- Exact-head test closure: https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-7305038316
- The newest Issue #79 body resume pointer and all three automation prompts must point to the baseline commit/blob produced by this addendum.


---

## Formal Public Beta governance decision — owner-provided criteria (2026-12-01)

### Decision

**PUBLIC BETA: NO-GO / BLOCKED.** This is the current governing release decision. Do not soften, infer, or override it because unrelated tests pass. No Public Beta launch recommendation is authorized until the release gates below are independently evidenced and the owner explicitly accepts any remaining residual risks.

### Mandatory release gates (all nine remain open until evidence closes them)

1. **Security Advisor warnings:** both current warnings remain open. Record each warning's current finding, severity, affected object/control, remediation or documented compensating control, and a fresh post-change Advisor result. Do not describe a warning as closed merely because it is understood or accepted.
2. **Leaked-password protection:** unavailable on the current Supabase Free plan. Do not recommend a paid upgrade under the $0 constraint. Treat as an explicit residual risk; document compensating controls and obtain explicit owner risk acceptance before any GO decision. Acceptance does not mean the Advisor finding is technically fixed.
3. **Live Auth configuration:** read the actual hosted Auth settings through an authorized, read-only first-party interface. Record password minimum/strength, providers, email/OTP settings, session/refresh and relevant security controls. Current values remain UNVERIFIED; do not infer 12/14 or change settings.
4. **Worker Admin operator authorization:** independently prove the enabled operator's identity matches an owner-authorized approval/identity record and permitted actions. A database row or successful denial test alone is not proof of owner approval. No re-enrollment or privilege change without authorization.
5. **Exposed schemas:** independently inspect the actual Supabase API exposed-schema configuration and compare it with the intended minimal schema set and private-schema isolation. Current setting remains UNVERIFIED; do not infer from SQL grants/RLS alone.
6. **GitHub branch protection / rulesets:** verify the effective rules on the production branch and required PR paths. Current state does not prove mandatory human review by an authorized reviewer. Establish and verify required human approval and dismissal/stale-review protections where supported; no self-approval or bypass assumption.
7. **Live Runtime SHA:** independently read the running Streamlit runtime's deployed commit SHA and compare it exactly with the intended production branch commit. Runtime identity remains UNVERIFIED; do not infer from GitHub HEAD or a successful CI run.
8. **HOTFIX164.30 production binding:** revalidate the HOTFIX164.30 closure evidence against the exact current production HEAD and prove the closure artifacts/requests/rounds/bridge evidence are bound to that deployed commit. Historical PASS is not current-production proof. Do not create new Requests/Rounds/Bridges merely to repeat a read-only audit.
9. **Cloudflare plan, billing and traffic:** verify the actual account plan, billing/payment status, spend limits/hard stops, Workers AI billing exposure, Observability/Log Explorer usage and invoices, active Worker deployment/version and real traffic from authorized first-party account evidence. Public documentation and a successful canary build are not account-level proof.

### GO decision rule

- All nine gates must have an evidence record with source, timestamp, exact project/account/commit/object scope, verifier, and PASS/FAIL/UNVERIFIED status.
- Any technically unresolved control must remain explicitly residual; only the owner can provide explicit written risk acceptance. No agent, automation, CI run, PR author or assistant may infer owner consent.
- No GO recommendation until the evidence is current, cross-checked, and the owner has explicitly approved the remaining risk profile.
- Until then: NO-GO / BLOCKED. No launch, public announcement, production deployment, account/plan upgrade, billing enablement, security setting change, operator privilege change, or PR merge on the basis of this decision alone.

### Automation and continuity requirements

- At every engineering start, read this decision before choosing work. Preserve all nine gates verbatim in the daily engineering prompt and current Issue #79 resume pointer.
- Engineering automation is the sole writer of the permanent baseline and Issue #79. Provider/security automations are report-only.
- Work may proceed in parallel only where operations are read-only or isolated and do not conflict. Serialize writes to this baseline file.
- Keep the $0 constraint, no paid credits/tools, no provider inference, no secrets in logs, no unauthorized production mutations, no unapproved PR merge, and no unnecessary retesting.



---

## Authoritative engineering continuation — 2026-12-01 09:13 UTC (supersedes earlier PR #135 exact-head pointers)

### Production identity and PR #132 closure
- Production branch: `gitops-v0.4-final`.
- Direct GitHub ref read at this checkpoint: `20c0a34ebcead9503d53a93aa54b736aa8acfb3e`.
- PR #132 is CLOSED/MERGED by Squash at that exact production HEAD. No subsequent production commit has been made in this continuation.
- Supabase production project `wzhsilufajemyqtednie` is `ACTIVE_HEALTHY`, PostgreSQL 17.11, region `ap-south-1`.
- Remote migration ledger contains five versions and the five local migration filenames on production exactly match versions/names:
  - `20261024180631 / 20261023000000_council_conversations`
  - `20261024180641 / 20261024134656_restrict_rls_auto_enable_execute`
  - `20261109050950 / cloudflare_worker_admin_allowlist_release_rollback`
  - `20261109133151 / cloudflare_worker_authenticated_gateway`
  - `20261110091030 / enforce_terminal_request_round_lifecycle`
- PR #132 therefore fixed the recorded remote/local filename-version mismatch. This was verified read-only; no `db push`, `apply_migration`, production SQL/DDL, Auth/RLS/Secrets or Edge Function mutation occurred.

### PR #135 current exact-head and work completed
- PR: https://github.com/Mamoussa1966/free-chat-app/pull/135
- State: OPEN / DRAFT / UNMERGED. Merge authorization: NOT GRANTED.
- Base: production HEAD `20c0a34ebcead9503d53a93aa54b736aa8acfb3e`.
- Exact head at this checkpoint: `9151ca35dc7b2451b718c4953adb2a1d327de9e6`.
- Branch: `fix/verified-free-model-dispatch-gate-20261201`.
- Scope includes the previously reviewed application-level revalidation of the current zero-cost model allow-list immediately before dispatch on the live user-submission path, plus two behavioral regression tests in `tests/test_hotfix132_dispatch_gate.py`:
  1. empty freshly-approved candidate set must block provider invocation;
  2. requested candidates outside the fresh allow-list must block provider invocation.
- Both tests intercept `call_seat`; no real external provider/API request is made.
- The mobile browser check exposed a timing race in the test: it read the submitted textarea value immediately after the user message became visible, before the completed-request persistence rerun increments `input_nonce` and presents a fresh composer. The app's send logic was not changed. `tests/browser/test_mobile_acceptance.py` now waits for the post-submit rerun to render an empty composer (15-second bounded wait), then asserts the new composer is empty.
- An earlier exact-head mobile attempt at `46db13c663bda8817ae2ca6c9c8769559e63881e` failed only at the immediate stale-widget-value assertion. The corrected exact-head mobile run below passed.

### Exact-head verification — head 9151ca35
- AI Council CI PR run #46613707681: SUCCESS. Full regression suite: **1,067 passed, 3 skipped, 0 failed**. Release ZIP validation and SHA-256 sidecar verification passed.
- AI Council CI push run #46613697774: SUCCESS.
- Candidate artifact for PR run: `HOTFIX164.30-automation-foundation-46613707681-1`, artifact ID `15469084513`, size 999,317 bytes, SHA-256 `52e7c8bc72a4de57299076ea30fc0aacac650bdbfa46980d682bd66a94ab6d83`.
- Mobile UI/phone viewport run #46613707634: SUCCESS; test log: 1 passed.
- Supabase Auth login / encrypted restore / account-switching run #46613707634: SUCCESS; test log: 2 passed.
- Virtual microphone / audio preview run #46613707823: SUCCESS; test log: 2 passed.
- Supabase RLS/two-account isolation run #46613707586: SUCCESS; isolated local Supabase stack started, all five versioned migrations applied by `supabase db reset --local`, `supabase test db --local` returned `All tests successful`, `Files=2, Tests=37`; `supabase stop --no-backup` and cleanup completed successfully. No production database was modified.
- Python compatibility matrix run #46613707848: SKIPPED (not PASS).
- Supabase Preview check #142525142345: SKIPPED because preview branch creation is disabled in the Supabase GitHub integration (not PASS, not a database test failure).
- Required production ruleset check `CI / regression-and-package` is green on the exact PR head. PR #135 remains DRAFT pending review/owner authorization; do not mark Ready, merge or deploy without a separate explicit instruction.
- Workflow links: https://github.com/Mamoussa1966/free-chat-app/actions/runs/46613707681 ; https://github.com/Mamoussa1966/free-chat-app/actions/runs/46613697774 ; https://github.com/Mamoussa1966/free-chat-app/actions/runs/46613707634 ; https://github.com/Mamoussa1966/free-chat-app/actions/runs/46613707823 ; https://github.com/Mamoussa1966/free-chat-app/actions/runs/46613707586 .

### Current read-only security and governance snapshot
- Supabase Security Advisor still reports exactly two WARN findings:
  1. `auth_leaked_password_protection`: leaked-password protection disabled; Supabase Free plan limitation remains. No upgrade/paid plan.
  2. `authenticated_security_definer_function_executable`: signed-in users may execute `public.cloudflare_worker_admin_dispatch(...)`, a monitored `SECURITY DEFINER` RPC. Keep the documented guardrails and monitoring; no ACL/function mutation was made.
- Official remediation references:
  - https://supabase.com/docs/guides/auth/password-security#password-strength-and-leaked-password-protection
  - https://supabase.com/docs/guides/database/database-linter?lint=0029_authenticated_security_definer_function_executable
- GitHub production ruleset #25483477 is ACTIVE and strict on required `CI / regression-and-package`, requires review-thread resolution, allows Squash only, and has no bypass actors. However `required_approving_review_count=0`; therefore the human-approval gate is NOT satisfied (do not describe the ruleset as requiring an authorized human reviewer).
- Actual hosted Supabase Auth settings (password length/strength, providers, OTP/email, sessions) remain UNVERIFIED because no authorized read-only Auth settings interface is exposed through available connected actions.
- Supabase API exposed-schema configuration remains UNVERIFIED. Read-only SELECT probes for `pgrst.db_schemas` and `pgrst.db_extra_search_path` in `pg_db_role_setting` and `pg_settings` returned no rows; this does not prove that no custom schema is exposed. The official [Supabase custom-schema guide](https://supabase.com/docs/guides/api/using-custom-schemas) locates custom-schema exposure in Dashboard → API Settings, and no authorized read-only Dashboard/API setting reader is available here. No setting was changed.
- Streamlit Community Cloud live runtime SHA remains UNVERIFIED. Production branch HEAD and green CI are not deployment proof.
- Cloudflare account plan/billing/payment/spend limits, active Worker version and real traffic, Observability/Log Explorer usage/invoices remain UNVERIFIED.
- Worker Admin operator identity/permission-to-owner-approval independent match remains UNVERIFIED.
- HOTFIX164.30 historical evidence has not been revalidated against the current production SHA in this continuation.

### Open PRs and decision
- PR #133 remains Draft/open/unmerged; Gemini Free-tier project/key binding is an operator attestation bound to current GCP project and API-key fingerprint, not an authoritative billing-state lookup. Do not merge or enable Gemini from this evidence alone.
- PR #134 remains Draft/open/unmerged; documentation-only Cloudflare status reconciliation.
- Existing PRs #112/#118/#127/#128 remain open Drafts/isolated work; do not merge without explicit instruction.
- PR #135 is the only actively updated code candidate in this continuation, but remains Draft/open/unmerged. No PR #135 merge authorization.
- Seven open PRs at this checkpoint: #135, #134, #133, #128, #127, #118, #112.
- Public Beta remains **NO-GO / BLOCKED** under the existing nine-gate decision in Issue #79 comment #7305996771. The current checks above do not close hosted Auth, actual API exposure, operator owner proof, human-review enforcement, live Streamlit identity, current-SHA HOTFIX164.30 evidence or Cloudflare account/traffic gates.

### Recurring continuity protocol
- Daily Provider Free-tier review: enabled, next 2026-12-02 around 08:00 Asia/Riyadh; report-only; never perform provider inference/API tests.
- Daily Engineering evidence writer: enabled, next 2026-12-02 around 09:00 Asia/Riyadh; sole writer of this baseline and Issue #79.
- Daily Security/Public Beta review: enabled, next 2026-12-02 around 10:00 Asia/Riyadh; report-only; do not write the baseline or Issue #79.
- Cloudflare final monitor tasks remain disabled; do not recreate them.
- Preserve strict $0/no credits/no paid fallback/no Local Engine/no secrets/no provider calls/no production mutations/no unauthorized PR merge. Re-read this newest checkpoint, Issue #79 newest comment, direct production branch ref and exact PR heads/checks at each start. Older PR #135 head/check statements above are historical; the latest exact head/check block in this file and newest Issue #79 comment are authoritative.


---

## Engineering and deployment continuation — 2026-12-01 09:30 UTC (latest verified checkpoint)

### 1. Production identity and automated report
- Direct GitHub production branch ref `gitops-v0.4-final` remains `20c0a34ebcead9503d53a93aa54b736aa8acfb3e`.
- Exact production CI run #46578461452 on this SHA is SUCCESS.
- Read-only production report run #46578565151 generated `2026-12-01T04:50:08Z`; report status WARN. It confirms:
  - exact production commit `20c0a34...`;
  - current commit CI PASS;
  - 65/65 production-branch runs succeeded in its 30-day window;
  - repository-wide sample: 594 successes, 76 failures, 183 cancelled among 1,000 sampled runs; listed recent failures are QA/test branches, not the production branch's current commit;
  - `deployment_closure.this_report_proves_current_live_deployment = false`.
- The report artifact `AI_COUNCIL_PRODUCTION_STATUS_REPORT-46578565151-1` was downloaded read-only and parsed. It is source/CI status, not Streamlit runtime proof.
- Latest HOTFIX164.30 workflow recorded by that report remains old successful run #46496993439 on historical SHA `8768e4a...`; it does not close current production HEAD `20c0a34...`.

### 2. Streamlit Community Cloud — exact live SHA is still UNVERIFIED
- Production source contains `build_runtime_deployment_attestation()`, which reads actual checkout HEAD using `git rev-parse --verify HEAD`, computes deterministic hashes for the required source files, and derives process start time from Linux `/proc`. `_runtime_commit_summary` refuses to display proof unless a valid 40-hex SHA and source are present.
- This is a suitable in-app attestation design, but reading the source function does not prove what the hosted process is serving.
- Current read-only attempt to open the Streamlit app and `/_stcore/health` failed at the network/DNS access boundary (temporary name-resolution failure; web open returned Internal Error). This is not evidence that the service is down.
- Official Streamlit Community Cloud documentation describes opening the app while signed in and using **Manage app → Cloud logs** as the primary live troubleshooting view; workspace management also exposes app settings and analytics. See:
  - https://docs.streamlit.io/deploy/streamlit-community-cloud/manage-your-app
  - https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app
- No connected Streamlit account/session or authenticated workspace reader is available to this automation, and no unauthenticated API/endpoint documented by Streamlit has been identified for reading the deployed Git SHA. Do not infer runtime SHA from GitHub branch head, CI, or a successful public login-page response.
- Status remains **UNVERIFIED**. No Streamlit reboot, deploy, settings change, or secrets access was performed.

### 3. Cloudflare — distinguish source, dry-run, Supabase gateway, and real Worker deployment
- Production repo workflow `.github/workflows/cloudflare-canary-check.yml` is explicitly titled `Wrangler dry-run (no Cloudflare credentials)`. Its job runs `npm run check`; logs show `wrangler deploy --dry-run` followed by `--dry-run: exiting now.` It does not deploy a Worker or query account billing/traffic.
- Latest observed dry-run #46575705149 passed on CI dependency branch commit `22899626e086ced9fc0254287e03c020b4951933`; it is a build-only result, not active Worker proof.
- Supabase Production Edge Function `cloudflare-worker-admin` is currently ACTIVE v2 and `verify_jwt=true`. A read-only fetch of the deployed Edge Function source returned 6,513 characters and compared byte-for-byte (after normalizing CRLF/LF) with the Git file `supabase/functions/cloudflare-worker-admin/index.ts`, blob `b6464b3383e94dd9243b43077905b3b59fb65d82`. This verifies the Supabase gateway source/version, **not** the separately managed Cloudflare Worker deployment or traffic.
- Current official Cloudflare Workers documentation (updated 2026-11-25) lists a `Metadata Read-Only` role that can view Workers metadata, settings, and observability data/metrics/logs/traces without viewing source or secrets. The current connected tool inventory has no Cloudflare account connector or authorized Cloudflare dashboard session; no read-only Cloudflare credential was available. See https://developers.cloudflare.com/workers/authorization/workers/ and https://developers.cloudflare.com/workers/observability/metrics-and-analytics/.
- Cloudflare account plan, payment/billing exposure, spend caps, Workers AI usage, active Worker version/requests, Observability/Log Explorer usage, and invoices remain **UNVERIFIED**. No Cloudflare token, paid browser service, API request, deployment, or account mutation was used.

### 4. Supabase — refreshed live read-only state
- Organization `AI Council` plan: `free`; production project `wzhsilufajemyqtednie`: `ACTIVE_HEALTHY`, PostgreSQL 17.11, region `ap-south-1`.
- Security Advisor remains complete with two WARN findings:
  - `auth_leaked_password_protection`: disabled, Free-plan limitation.
  - `authenticated_security_definer_function_executable`: `authenticated` can execute `public.cloudflare_worker_admin_dispatch(...)`, which remains SECURITY DEFINER.
- Production gateway Edge Function metadata/source facts are recorded in section 3 above; no DDL, SQL write, grant, Auth change, RLS change, Edge Function deployment, secret update, or database mutation occurred.
- Hosted Auth controls (password policy, providers, OTP/email, MFA/session policy), and the hosted Data API exposed-schema setting remain UNVERIFIED. Earlier SELECT probes of `pgrst.db_schemas` / `db_extra_search_path` returned no rows and do not prove the hosted schema allowlist.
- The production GitHub repo ruleset #25483477 is active, strict required CI, review-thread resolution, Squash-only and no bypass actors, but required approving review count remains **0**. Human independent approval is not enforced.

### 5. PR #135 — application dispatch revalidation exact-head review
- PR #135: https://github.com/Mamoussa1966/free-chat-app/pull/135
- State OPEN / DRAFT / UNMERGED; no merge authorization. Base `20c0a34...`; exact head `9151ca35dc7b2451b718c4953adb2a1d327de9e6`.
- The PR description was refreshed to include its exact tested head, all final verification results, artifact ID and checksum; no source files changed in that metadata update.
- Exact-head checks remain green:
  - PR CI #46613707681 and push CI #46613697774: SUCCESS; **1,067 passed, 3 skipped, 0 failed**; ZIP and SHA-256 sidecar valid.
  - Phone viewport #46613707634: PASS (1 test).
  - Supabase Auth/encrypted restore/account switch #46613707634: PASS (2 tests).
  - Virtual mic/audio #46613707823: PASS (2 tests).
  - Local Supabase RLS #46613707586: PASS, 2 SQL files / 37 tests, migrations replayed locally and stack stopped.
  - Python compatibility matrix and Supabase Preview: SKIPPED, not PASS.
- The model dispatch fix validates the live user-submission candidate tuple against a fresh application-owned `get_model_candidates_for_dispatch(seat)` allowlist immediately before provider execution; it fails closed on empty or mismatched model lists. Focused regression tests prove rejection occurs before `call_seat`. No actual inference/provider API call occurred.
- No PR #135 review submission exists yet. Keep it Draft/unmerged. No branch or production code changed after the tested head.

### 6. PR #133 — remaining Gemini confirmation dependency
- Current production `providers.py` still has a boolean-only `gemini_free_tier_is_confirmed()` that checks the confirmation setting but does not bind it to the active GCP project ID and API-key fingerprint.
- PR #133 remains OPEN / DRAFT / UNMERGED, base current production SHA `20c0a34...`, exact head `e178e3da6c1cee5306adc6b7a4b66dde54a18734`.
- Its proposed change binds the operator Free-tier attestation to the exact configured project ID and SHA-256 fingerprint of the active key, including the key passed to voice transcription; a project switch or key rotation invalidates stale confirmation. Its README explicitly says this is **not** a Google billing-state API.
- Exact-head PR CI #46579434617 and push CI #46579426371: SUCCESS, 1,067 passed / 3 skipped, ZIP integrity passed. Python matrix and Supabase Preview SKIPPED.
- PR #133 is not merged and has no merge authorization. Even if merged, the project/account billing status still requires independent account-level Free/no-billing evidence before enabling Gemini sends.

### 7. PR #136 — new documentation handoff candidate
- PR #136: https://github.com/Mamoussa1966/free-chat-app/pull/136
- OPEN / READY FOR REVIEW (not Draft) / UNMERGED; base `20c0a34...`; exact head `712d89fe8acf13d2ea36ad5145063068069d19f6`; one file only: `PROJECT_HANDOFF_CURRENT.md` (208 additions, 0 deletions).
- Its PR CI push #46615180064 and PR run #46615189402: SUCCESS; Supabase Preview SKIPPED. It does not change application source or perform deployment.
- The file contains no detected secret/API key/bearer token or personal Auth identifiers. It does document detailed privileged gateway/RPC behavior, allow-listed Worker admin actions, and current security architecture. Because the repository is public, treat that level of detail as a disclosure-review item before any merge. No formal review exists, and no merge authorization was granted.
- Merging any docs PR into `gitops-v0.4-final` can trigger Streamlit source redeployment even though only Markdown changes. Keep PR #136 unmerged until reviewed and a post-merge runtime SHA/HOTFIX164.30 re-attestation can be completed.

### 8. Current open PR inventory and governance
- Eight open PRs currently observed: #136, #135, #134, #133, #128, #127, #118, #112.
- #136 ready-for-review documentation; #135/#134/#133/#128/#127/#118/#112 remain Draft. PRs #128/#127/#118/#112 target older base SHAs and should not be treated as current-ready candidates without revalidation/rebase and exact-head CI.
- No PR was merged in this continuation. No GitHub ruleset, branch protection, release, deployment or production setting changed.
- Keep the formal Public Beta decision **NO-GO / BLOCKED** under all nine gates in Issue #79 comment #7305996771. Current CI, source checks and gateway Edge Function parity do not close hosted Auth, Data API schema exposure, operator owner approval, human review requirement, Streamlit live SHA, current-HEAD HOTFIX164.30 closure, or Cloudflare account/billing/traffic gates.

### 9. Automation and resumption
- Daily provider review (08:00), engineering single evidence writer (09:00), Security/Public Beta report-only (10:00), all Asia/Riyadh, remain enabled. Cloudflare final monitors remain disabled.
- Provider and Security/Public Beta tasks must remain report-only and must never write this baseline or Issue #79. Engineering is the only persistent evidence writer.
- Latest baseline/issue pointers must be copied into all three automation prompts after this commit; re-read exact live production ref, all open PR heads and statuses at each start.
- Preserve $0, no paid/credit-consuming browser/agent services, no provider inference, no secrets in logs/chat/artifacts, no production mutations, and no unapproved PR merge.


---

## Daily provider-plan review and security refresh — 2026-12-01

### Scope and method
- Executed the saved report-only provider review instruction inline in this conversation after `run_now` returned an `inline_run` prompt. It is not an independently completed background automation run; task run history remains unchanged.
- Read current first-party documentation for Gemini API pricing/model transition, Groq rate limits/billing/data use, and Cloudflare Workers AI pricing/data use/model availability. No API requests, model inference, credentials, keys, billing/plan actions, or account mutations were performed.
- Read Supabase production metadata and Security Advisor again, plus live GitHub production ref/ruleset and PR #135 exact-head checks.

### Google Gemini API
- First-party pricing page read on 2026-12-01:
  - Gemini 3.8 Flash Standard: Free Tier text input/output marked free; the page states Free-tier content is used to improve Google products. Paid-tier listed rates rise on 2027-01-01 (input $0.75→$1.50 and output $3.75→$7.50 per 1M tokens); this is not a Free Tier price change but is relevant if an account has inadvertently moved to Paid.
  - Gemini 3.6 Flash Standard: Free Tier input/output marked free; Free content improves Google products.
  - Gemini 3.5 Flash-Lite Standard: Free Tier input/output marked free; Free content improves Google products.
  - Gemini 3.1 Flash-Lite Standard: Free Tier input/output marked free; the same Free-tier data-use warning applies.
  - Grounding tools are not available in Free Tier for the listed current models in their pricing tables. Avoid tool/grounding additions that can create paid charges.
- The same official pricing page now carries explicit deprecation warnings effective 2026-12-01:
  - Requests to `gemini-2.5-pro` are automatically redirected to Gemini 3.8 Flash and billed at the target model rate.
  - Requests to `gemini-2.5-flash` are automatically redirected to Gemini 3.5 Flash-Lite and billed at the target model rate.
  - Current Council explicit approved Gemini model IDs are in the 3.x family and do not include these two legacy IDs. Preserve the explicit allowlist; do not add legacy names or rely on redirects to preserve free usage.
- The public Free Tier exists, but account/project linkage to billing and account quota are private/account-specific and remain **UNVERIFIED**. PR #133 binds an operator attestation to project ID and API-key fingerprint; that mechanism is not a billing-state API and PR #133 remains Draft/unmerged.
- Privacy assessment: Free Gemini is not acceptable for confidential/private Council history without an explicit owner decision, because its official pricing page marks Free-tier content as used to improve Google products. No prompt or conversation content was sent.

Official sources:
- https://ai.google.dev/gemini-api/docs/pricing
- https://ai.google.dev/gemini-api/docs/deprecations

### Groq API
- First-party rate-limits documentation says rate limits are organization-level and the exact current values are available from the signed-in organization's Limits page. It distinguishes RPM/RPD/TPM/TPD and audio-second limits; the public table labels its listed rates as Developer-plan base limits, not Free-tier limits. Do not quote Developer table limits as Free quota.
- First-party Billing FAQ says upgrading from Free to Developer requires a valid payment method (credit card, US bank account, or SEPA debit) and is pay-as-you-go, with threshold/month-end billing and optional spend limits. No payment method or upgrade is authorized for AI Council.
- First-party data-use documentation says usage metadata is always collected but does not contain customer inputs/outputs. Inference content is not retained by default, but may be temporarily logged for reliability/abuse for up to 30 days; account administrators can opt in to Zero Data Retention in Data Controls. Actual Council organization Free status, exact quotas and ZDR configuration remain **UNVERIFIED**.
- No provider API request was made. Groq remains disabled under the Council's current allowlist/policy; no change to provider settings.

Official sources:
- https://console.groq.com/docs/rate-limits
- https://console.groq.com/docs/billing-faqs
- https://console.groq.com/docs/your-data

### Cloudflare Workers AI
- First-party pricing page last updated 2026-11-18:
  - Workers Free includes 10,000 Neurons per day at no charge; limits reset 00:00 UTC.
  - Further operations fail when the Free plan allocation is exceeded.
  - On Workers Paid, the same first 10,000 Neurons/day allocation applies and usage above it is billed at $0.011 per 1,000 Neurons.
  - Some models require paid billing or prepaid AI Gateway credits; these remain excluded by Council policy.
- First-party Workers AI changelog confirms `@cf/zai-org/glm-4.7-flash` remains among models available on Workers Free. The current Council reserved model remains this exact model; no dynamic model discovery or substitution is allowed.
- Official data-use page last updated 2026-10-16 states standard non-stateful inference inputs/outputs are not retained after processing and are not used to train AI models. Stateful combinations/features can retain content when Workers AI is combined with R2/KV/DO/Vectorize, Gateway logging/caching, or batch/stateful features; these conditions must be separately reviewed before enabling.
- Account plan/billing/payment/spend limits, actual Neuron meter, active Worker version and request traffic, and Observability/Log Explorer/invoices remain **UNVERIFIED**; the prior CI canary is a `wrangler deploy --dry-run` without Cloudflare credentials, not a deployed Worker test.
- Official documentation shows that a Workers `Metadata Read-Only` role can view Workers metadata/settings and observability metrics/logs/traces without code or secrets. No connected Cloudflare account session/connector or authorized read-only token exists in this execution environment. No paid browser credits were used.

Official sources:
- https://developers.cloudflare.com/workers-ai/platform/pricing/
- https://developers.cloudflare.com/workers-ai/platform/data-usage/
- https://developers.cloudflare.com/changelog/product/workers-ai/
- https://developers.cloudflare.com/workers/authorization/workers/

### Daily provider decision
| Provider | Public price docs | Account-level Free / no-billing | Privacy / account config | Council dispatch |
|---|---|---|---|---|
| Gemini API | Selected 3.x Standard models publicly Free | UNVERIFIED | Free-tier training/data improvement use; account billing and quotas unverified | BLOCKED |
| Groq API | Free→Developer plan path documented; exact Free organization caps require Console | UNVERIFIED | ZDR/account settings unverified; default inference no retention except limited reliability/abuse exceptions | BLOCKED |
| Cloudflare Workers AI | 10,000 Neurons/day Free allocation; approved GLM-4.7 Flash listed Free-available | UNVERIFIED | account plan/usage/traffic/observability unverified; standard inference no-retention/no-training per docs, exceptions for stateful/logging | BLOCKED |

No confirmed account-specific change was found. Keep all three disabled pending independent, free, authorized, first-party account-level proof and (for Gemini) explicit acceptance of Free-tier data use. No card, upgrade, AI Gateway credits or paid overage can be enabled under the $0 rule.

### Security refresh — 2026-12-01
- Supabase Production project `wzhsilufajemyqtednie` remains `ACTIVE_HEALTHY`, PostgreSQL 17.11, region `ap-south-1`.
- Security Advisor remains complete with the same two WARN findings:
  1. `auth_leaked_password_protection` — leaked-password protection disabled (Free-plan constraint).
  2. `authenticated_security_definer_function_executable` — authenticated role can execute `public.cloudflare_worker_admin_dispatch(...)`, a SECURITY DEFINER RPC.
- Active GitHub ruleset #25483477 remains strict CI, review-thread resolution, Squash-only and no bypass actor, but `required_approving_review_count=0`; independent human approval is not enforced.
- Hosted Auth password/provider/MFA/session controls; actual Data API exposed-schema allowlist; independent Worker Admin operator-to-owner-approval match; Streamlit live runtime SHA; current-production-SHA HOTFIX164.30 evidence; Cloudflare account plan/billing/traffic are still **UNVERIFIED**.
- No production DDL/SQL/grant/Auth/RLS/Data API/Edge Function/Secret/Worker/operator/ruleset change was made. No provider request or inference was made.

### Automation execution boundary
- Provider `run_now` returned an inline prompt ready for this conversation; no new independently completed background run was recorded. This conversation executed the saved official-source report-only review.
- Security/Public Beta `run_now` likewise returned an inline prompt; the fresh direct Supabase Advisor/project read and GitHub ruleset/PR inspection above were executed in this conversation. No new background-run completion is claimed.
- Both tasks remain report-only. The Engineering automation alone writes this baseline and Issue #79.
- Enabled schedules remain unchanged: Provider 08:00, Engineering 09:00, Security/Public Beta 10:00 Asia/Riyadh. Cloudflare final monitor automations remain disabled.
- Public Beta remains **NO-GO / BLOCKED** under the nine-gate decision. Strict $0/no provider calls/no paid credits/no secrets/no production mutations/no unapproved PR merges.


---

## Engineering continuation — exact production deployment, PR #135 and live security checks (2026-12-01)

This addendum is newer than the preceding provider/security report. It supersedes older Streamlit/Cloudflare statements where noted. All checks below were read-only. No production settings, source, database, identity, provider, Worker, billing, deployment or merge state was changed.

### 1. Exact production source and workflow status
- Direct live GitHub ref: `gitops-v0.4-final` = `20c0a34ebcead9503d53a93aa54b736aa8acfb3e`.
- Latest production CI run #46614594151 completed SUCCESS on this exact SHA.
- Publish workflow #46614594346 is SKIPPED; no Public Beta release was published.
- Production branch ruleset #25483477 is active, but requires zero approving reviews; `require_code_owner_review=false` and `require_last_push_approval=false`. Review-thread resolution and Squash-only remain active; no bypass actors. Human approval is not enforced by the current ruleset.

### 2. PR #135 exact-head review
- PR #135 is OPEN / DRAFT / UNMERGED, base `20c0a34ebcead9503d53a93aa54b736aa8acfb3e`, head `9151ca35dc7b2451b718c4953adb2a1d327de9e6`, three files changed, six commits. No submitted PR review exists.
- In the real Streamlit submission path, `run_app` passes `enforce_zero_cost_model_policy=True`. Immediately before dispatch, `_run_round` re-reads `get_model_candidates_for_dispatch(seat)`; `_dispatch_gate` rejects an empty allow-list or any requested candidate outside the fresh allow-list before `call_seat`.
- The HOTFIX141 A/B/C harness also opts into the strict policy. The flag defaults false for isolated adapter/harness compatibility; future production call paths must explicitly enable it. Current `main.py` live submission and harness call sites were inspected.
- Provider allow-list logic permits only explicitly configured models from exact Gemini/Cloudflare Workers AI model allow-lists when the provider policy and credentials pass. Gemini requires a code-level project/key confirmation; Cloudflare requires matching code-level account confirmation. These code/config checks are not proof of actual account billing or Free plan.
- Streamlit Secrets remain authoritative over environment variables for matching settings.
- Exact-head CI run #46613707681: SUCCESS; full suite `1,067 passed, 3 skipped`; release ZIP integrity and SHA-256 sidecar verified. Push CI #46613697774: SUCCESS. Phone viewport #46613707634: SUCCESS (1 test); Auth/encrypted restore/account switch in the same run: SUCCESS (2 tests); isolated local Supabase RLS #46613707586: SUCCESS (37 SQL assertions across two SQL files; five migrations replayed locally and stack stopped); virtual microphone/audio #46613707823: SUCCESS (2 tests).
- Python compatibility matrix #46613707848 and Supabase Preview #142525142345 are SKIPPED, not PASS.
- New dispatch tests use mocked adapter calls and prove that an empty or mismatched model allow-list produces zero provider invocations. No real provider request or inference was made.
- Keep PR #135 Draft and unmerged. Passing tests do not authorize merge.

### 3. Current open PR inventory
Eight PRs remain OPEN / UNMERGED:
- #135 — head `9151ca35dc7b2451b718c4953adb2a1d327de9e6`, Draft, dispatch allow-list hardening.
- #136 — head `712d89fe8acf13d2ea36ad5145063068069d19f6`, open documentation-only handoff, not merged.
- #134 — head `23fde462cd5c8928a20d98f87f77c8ec01aecd41`, Draft, Cloudflare gateway documentation correction.
- #133 — head `e178e3da6c1cee5306adc6b7a4b66dde54a18734`, Draft, Gemini project/key fingerprint confirmation (not billing verification).
- #128 — head `88195a335992f549f24d45045bf963403b4376c6`, Draft, based on historical production SHA `487fd1d...`.
- #127 — head `90e1572974e8dc57751576e8ae55e98abf78e6bd`, Draft, based on historical production SHA `487fd1d...`.
- #118 — head `f0290f4888474fe2fe6039e99267c49ec4948139`, Draft, guarded AI maintenance proposal.
- #112 — head `f33a0f3a728221ffbe69bd422b462b4aa76e29d0`, Draft isolated historical Clerk pilot; mergeability false.
No merge authorization exists for any open PR.

### 4. Streamlit Community Cloud
- Official Streamlit documentation describes the configured GitHub repository/branch/entrypoint as the app source and says pushes are reflected automatically; dependency changes trigger a full redeploy. This general platform behavior does not prove the actual configured coordinates or runtime identity of this app.
- No authenticated Community Cloud runtime diagnostic, deployed process SHA, source-bundle hash or process start time was available in this read-only execution. Public URL/CI/branch HEAD must not be substituted for process identity.
- Streamlit live runtime SHA/source bundle = **UNVERIFIED**. No reboot or deployment was triggered.

### 5. Cloudflare Workers — corrected deployment evidence
- **Correction to earlier dry-run-only notes:** there is a separate native Cloudflare Workers Builds check on the exact current production SHA, not merely the repository's Wrangler dry-run workflow.
- Check-run #142407136169, named `Workers Builds: ai-council-cloudflare-canary`, is SUCCESS, emitted by the official Cloudflare Workers and Pages GitHub App, head SHA `20c0a34ebcead9503d53a93aa54b736aa8acfb3e`, completed `2026-12-01T04:50:03Z`.
- Cloudflare production build ID: `cbfdd960-a3d2-4da4-80b0-6c2a8907845e`; Worker: `ai-council-cloudflare-canary`; returned Version ID: `bc4b8c79-ae58-4438-bc8d-089da544bfc8`.
- Official build details: https://dash.cloudflare.com/1171975142d29fc55425b752629bb8bd/workers/services/view/ai-council-cloudflare-canary/production/builds/cbfdd960-a3d2-4da4-80b0-6c2a8907845e
- The separate `.github/workflows/cloudflare-canary-check.yml` remains a no-credentials Wrangler dry-run/build workflow only; it does not deploy.
- Wrangler configuration does not store the Cloudflare Workers Builds Git connection, selected production branch, build/deploy commands, root directory, trigger paths or build token. Those settings are owned by Cloudflare Workers Builds Dashboard/API. A successful native production build check and returned Version ID do not by themselves prove the active deployment currently serves requests, successful external `/health` response, real traffic, account billing/limits or Observability/Log Explorer usage.
- Cloudflare account plan, payment/billing, spend controls, Workers AI billable exposure, active Worker runtime/health/traffic, Observability ingestion/retention, Log Explorer subscription and invoices remain **UNVERIFIED**. No Cloudflare account session or authorized free read-only account connector was available; no paid browser/credits were used.
- Production `docs/CLOUDFLARE_WORKER_ADMIN_GATEWAY.md` remains stale about the Production Edge Function state; open PR #134 is documentation-only and not merged.

### 6. Production Supabase — fresh read-only verification
- Project `wzhsilufajemyqtednie`: `ACTIVE_HEALTHY`, PostgreSQL 17.11.0.003, region `ap-south-1`. Organization plan = Free.
- Security Advisor: exactly two WARN findings: `auth_leaked_password_protection`; `authenticated_security_definer_function_executable` on `public.cloudflare_worker_admin_dispatch(...)`.
- Performance Advisor: two INFO findings for unindexed `created_by` and `updated_by` foreign keys on `private_cloudflare.worker_admin_operators`. Health Advisor: zero findings.
- Fresh read-only SQL: public dispatcher SECURITY DEFINER, owner `postgres`, fixed search_path `pg_catalog, auth, private_cloudflare`; EXECUTE privileges: anon=false, authenticated=true, service_role=false. Schema USAGE on `private_cloudflare`: anon=false, authenticated=false, service_role=false.
- Production Edge Function `cloudflare-worker-admin`: ACTIVE v2, `verify_jwt=true`, deployed source SHA-256 `752108ca1ef1787c06e8872822a14877b9efea57854bce9e2bde3314df5e8044`. Retrieved deployed `index.ts` matches byte-for-byte the current production Git source (Git blob `b6464b3383e94dd9243b43077905b3b59fb65d82`).
- Hosted Data API exposed-schema setting remains NOT VERIFIED. Earlier empty/no-row PostgREST settings probes do not prove which schemas are enabled in the hosted dashboard. Do not grant schema usage, relocate the RPC, or change the public dispatcher until the exposed-schema setting is independently read and a reversible migration/test plan is reviewed.
- Hosted Auth password/provider/MFA/session controls and independent owner approval for the enabled Worker Admin operator remain NOT VERIFIED. HIBP remains disabled on the Free plan; no upgrade or workaround attempted.

### 7. Release gates — all nine retained
1. Two Security Advisor WARN findings remain open.
2. Leaked-password protection unavailable on Free; explicit owner risk acceptance/compensating control decision remains outstanding.
3. Hosted Auth settings are NOT VERIFIED.
4. Independent owner approval for the enabled Worker Admin operator/actions is NOT PROVEN.
5. Hosted Data API exposed-schema allow-list is NOT VERIFIED.
6. Active Ruleset #25483477 requires zero approving reviews; mandatory human-review gate remains BLOCKED.
7. Streamlit live runtime SHA/source bundle is NOT VERIFIED.
8. HOTFIX164.30 report is not freshly bound to current production SHA `20c0a34...`; current-SHA final closure is NOT PROVEN.
9. Cloudflare actual plan/billing/spend caps, Workers AI exposure, active Worker health/traffic, Observability usage and Log Explorer/invoices remain NOT VERIFIED.

**PUBLIC BETA = NO-GO / BLOCKED.** No current evidence supports GO.

### 8. Automation continuity and side effects
- Provider review `Automation_23faf3bbda7081918aff464ea39b3b9a`: enabled, daily flexible 08:00 Asia/Riyadh, report-only.
- Engineering writer `Automation_47dfcab693cc819181915f7498af1219`: enabled, daily flexible 09:00 Asia/Riyadh, sole persistent baseline/Issue #79 writer.
- Security/Public Beta `6af2e67dd9b481918a6478b70cf1e1b7`: enabled, daily flexible 10:00 Asia/Riyadh, report-only.
- Cloudflare final-monitor automations remain disabled. No duplicate automation was created.
- This continuation made no production SQL/DDL/Auth/RLS/Secrets/Edge Function/Worker/operator/ruleset change, no Git merge or deployment, no provider API call or inference, no new Message/Request/Round/Bridge, and used no paid tool/credit.
- Preserve $0, no credentials in logs/chat, no paid browser, no unapproved merge, and all nine NO-GO gates.


---

## PR #135 latest exact-head test checkpoint — 2026-12-01 (supersedes prior PR #135 SHA above)

A subsequent commit was pushed to PR #135 during this continuation. All PR #135 status/testing claims in the immediately preceding addendum that name head `9151ca35dc7b2451b718c4953adb2a1d327de9e6` are historical and are superseded for current status by this checkpoint.

- Current PR #135 exact head: `2aebe9728a7f588d7c62bb2df8281cc35e5a4279`; base remains current production `20c0a34ebcead9503d53a93aa54b736aa8acfb3e`; PR remains OPEN / DRAFT / UNMERGED.
- The source changes are unchanged from the reviewed dispatch-boundary hardening. The new test specifically rejects legacy Gemini IDs `gemini-2.5-flash` and `gemini-2.5-pro` when the current application allow-list contains only `gemini-3.5-flash-lite`, protecting against the documented Dec 1 redirects that could lead to billable target models.
- Exact-head PR CI #46617466487: SUCCESS; full pytest `1,068 passed, 3 skipped`; ZIP integrity and SHA-256 verification passed. Candidate archive SHA-256: `565c19fdb566cb636b653660ccf2228a02931c30a6809a6770fda2f9bb2ae139`.
- Exact-head push CI #46617456952: SUCCESS; full pytest `1,068 passed, 3 skipped`; ZIP integrity and SHA-256 verification passed. The two CI artifacts were built independently; their archive digests differ as expected for separate builds.
- Phone viewport #46617466604: SUCCESS, 1 test passed. Supabase Auth/encrypted restore/account switching #46617466604: SUCCESS, 2 tests passed. Isolated Supabase RLS #46617466607: SUCCESS; job log states all tests successful. Virtual microphone/audio preview #46617466461: SUCCESS, 2 tests passed.
- Python compatibility matrix #46617466614 and Supabase Preview #142538140787: SKIPPED, not PASS.
- No external provider request/inference was made. No production data or configuration changed.
- This exact-head update is a CI evidence refresh for PR #135 only. Keep Draft/unmerged; no review or merge authorization is implied.


---

## Authoritative engineering continuation — nine-gate review and exact PR #135 verification (2026-12-01)

This addendum supersedes earlier status statements for the checks and timestamps recorded below. It does not declare Public Beta GO: all nine release gates remain mandatory and several require account-specific or owner-controlled evidence unavailable through the connected read-only tools.

### A. Start-of-run sequence completed
1. Read this permanent acceptance baseline first (prior blob `667df5de2c4a14e63aad82d959f949d5ed76da6e`, branch head `b7f447507e77a24b5a089e307823bbecb893733a`).
2. Read newest Issue #79 comment `7306921116`.
3. Directly re-fetched Production branch ref, current PR inventory, exact PR #135 check-runs and job logs, Ruleset, Supabase project/plan/Advisors, Edge Function state, HOTFIX evidence, and automation definitions.
4. Current direct Production ref is still `gitops-v0.4-final = 20c0a34ebcead9503d53a93aa54b736aa8acfb3e`.

### B. PR #135 — exact current state and detailed evidence
- PR #135 remains OPEN / DRAFT / UNMERGED; base SHA `20c0a34ebcead9503d53a93aa54b736aa8acfb3e`; exact head `2aebe9728a7f588d7c62bb2df8281cc35e5a4279`; 3 files changed, 7 commits; no submitted PR review and no merge authorization.
- Current-head PR CI run #46617466487 SUCCESS, exact head verified in job metadata. Full pytest result from the job log: `1,068 passed, 3 skipped`; release ZIP integrity passed and candidate SHA-256 is `565c19fdb566cb636b653660ccf2228a02931c30a6809a6770fda2f9bb2ae139`.
- Current-head push CI run #46617456952 SUCCESS.
- Phone viewport run #46617466604: 1 passed. Auth login/encrypted restore/account switching in the same workflow: 2 passed. Isolated local Supabase RLS run #46617466607: job log reports all tests successful, 2 SQL files / 37 tests. Virtual microphone/audio run #46617466461: 2 passed.
- Python compatibility matrix #46617466614 and Supabase Preview #142538140787 are SKIPPED, not PASS.
- The new `test_dispatch_gate_rejects_legacy_gemini_models_with_billable_redirects` rejects `gemini-2.5-flash` and `gemini-2.5-pro` when they are not in the explicit current allow-list. No provider API call/inference occurs in this test.
- Source review confirms the actual Streamlit user-submission path enables `enforce_zero_cost_model_policy=True`; immediately before provider dispatch, it re-reads the application-owned `get_model_candidates_for_dispatch(seat)` list and rejects empty or mismatched candidates before `call_seat`. Existing adapter/harness defaults remain backward compatible.
- Production `providers.py` and PR #135 contain the same explicit Gemini 3.x allow-list: `gemini-3.8-flash`, `gemini-3.6-flash`, `gemini-3.5-flash-lite`, `gemini-3.1-flash-lite`; neither legacy 2.5 ID is included. Cloudflare Workers AI allow-list is only `@cf/zai-org/glm-4.7-flash`.
- No external provider request/inference, Secret, billing, account, DB, Auth/RLS, deployment or production source change occurred. Preserve PR #135 as Draft/unmerged. Do not rerun successful jobs without a relevant diff or regression.

### C. All currently open PRs — directly re-read
Eight PRs are OPEN / UNMERGED:
- #135 — head `2aebe9728a7f588d7c62bb2df8281cc35e5a4279`, Draft; dispatch allow-list enforcement.
- #136 — head `712d89fe8acf13d2ea36ad5145063068069d19f6`, documentation-only handoff; Open, not merged.
- #134 — head `23fde462cd5c8928a20d98f87f77c8ec01aecd41`, Draft; Cloudflare gateway documentation.
- #133 — head `e178e3da6c1cee5306adc6b7a4b66dde54a18734`, Draft; project/key fingerprint binding, not account billing proof.
- #128 — head `88195a335992f549f24d45045bf963403b4376c6`, Draft; base SHA is historical `487fd1d24d8cac2180a76102725ef4c5a8e07569`.
- #127 — head `90e1572974e8dc57751576e8ae55e98abf78e6bd`, Draft; base SHA is historical `487fd1d24d8cac2180a76102725ef4c5a8e07569`.
- #118 — head `f0290f4888474fe2fe6039e99267c49ec4948139`, Draft; guarded AI engineering agent.
- #112 — head `f33a0f3a728221ffbe69bd422b462b4aa76e29d0`, Draft; isolated Clerk pilot, superseded by native Supabase Auth; mergeability false.
No PR was merged or made Ready as part of this review.

### D. Production CI, Cloudflare canary and source-only safety review
- Production CI run #46614594151: SUCCESS on exact Production SHA `20c0a34...`. Publish run #46614594346: SKIPPED; no Public Beta release.
- Cloudflare Workers Builds check #142407136169 is SUCCESS on exact Production SHA `20c0a34...`, issued by Cloudflare Workers and Pages GitHub App; Build ID `cbfdd960-a3d2-4da4-80b0-6c2a8907845e`; Worker `ai-council-cloudflare-canary`; reported Version ID `bc4b8c79-ae58-4438-bc8d-089da544bfc8`.
- The current canary Worker source is a deliberately health-only handler: GET/HEAD at `/` and `/health`; unrelated paths return 404; non-GET/HEAD methods return 405; it returns a small `ok/service/release` JSON response. It uses no secrets, data store, external fetch, database or user data. Wrangler config has `workers_dev=true` and `observability.enabled=false`. These are source/config facts, not proof of live traffic or account-wide settings.
- Cloudflare documentation expressly warns that the most recent successful build need not equal the version receiving live traffic; the active deployment and all version traffic percentages must be read from the deployments endpoint, then mapped back to builds. This live-deployment/traffic evidence is not yet available here. A scoped Workers `Metadata Read-Only` permission is documented to expose metadata/settings/observability metrics/logs/traces without script source or secrets. No connected Cloudflare account integration/session or free first-party metadata read is available in this session. Cloudflare billing, plan, spend caps, Workers AI exposure, Observability/Log Explorer usage and invoices remain UNVERIFIED.
- The separate GitHub Wrangler dry-run remains non-deploying; do not confuse it with the successful native Workers Builds check.
- Streamlit Community Cloud documentation says app source follows its configured GitHub repo/branch/entrypoint, but that does not reveal the live process SHA. Community Cloud workspace/logs were not accessible through the connected read-only app tools; no running process SHA, source-bundle hash or start time was obtained. No app reboot/deploy was triggered. Streamlit live identity remains UNVERIFIED.

### E. Supabase Production — freshly re-read
- Project `wzhsilufajemyqtednie`: ACTIVE_HEALTHY, PostgreSQL 17.11.0.003, region `ap-south-1`; organization plan Free.
- Security Advisor: exactly two WARN findings:
  1. `auth_leaked_password_protection` — native leaked-password check disabled.
  2. `authenticated_security_definer_function_executable` — authenticated EXECUTE on `public.cloudflare_worker_admin_dispatch(...)` SECURITY DEFINER.
- Performance Advisor: two INFO findings for missing covering indexes on foreign keys `worker_admin_operators.created_by` and `updated_by`. Health Advisor: zero findings.
- Fresh production SQL read again confirms dispatcher SECURITY DEFINER; owner `postgres`; fixed search_path `pg_catalog, auth, private_cloudflare`; EXECUTE: anon=false, authenticated=true, service_role=false. Schema USAGE on `private_cloudflare`: anon=false, authenticated=false, service_role=false.
- Production Edge Function `cloudflare-worker-admin` is ACTIVE v2, `verify_jwt=true`; deployed source hash `752108ca1ef1787c06e8872822a14877b9efea57854bce9e2bde3314df5e8044`; retrieved deployed `index.ts` matches the Git source byte-for-byte.
- Actual hosted Auth configuration and actual Data API exposed-schema allow-list are NOT VERIFIED. The connected Supabase actions do not expose the read-only Management API configuration endpoint. Official Supabase docs identify `GET /v1/projects/{ref}/config/auth` with `auth_config_read` as the direct Auth-config read, and an experimental `GET /v2/projects/{ref}/config` that includes Auth and Data API configuration but needs multiple read scopes. SQL `current_setting('pgrst.db_schemas',true)` returning NULL or no `pg_settings` row is not proof of hosted Exposed Schemas.
- The enabled Production Worker Admin operator identity/actions still lack an independently verified owner approval record. A database row, `created_by=user_id`, or a successful non-operator denial does not substitute for owner authorization. No operator identity or personal data was exported.

### F. Nine Public Beta gates — explicit status, do not imply closure
1. **Security Advisor warnings — OPEN / FAIL:** two current WARN findings remain.
2. **Leaked-password residual risk — OPEN / OWNER DECISION REQUIRED:** native HIBP protection is Pro+ only per current Supabase documentation; project is Free. No paid upgrade. A compensating-control and explicit written owner residual-risk acceptance remain required; acceptance would not erase the technical Advisor warning.
3. **Hosted Auth settings — UNVERIFIED:** use the documented first-party Auth-config read endpoint; actual live minimum password length/complexity, providers, confirmation/recovery, MFA and session settings were not available from connected actions.
4. **Worker Admin operator authorization — NOT PROVEN:** independently match active operator/action grants to a separate owner approval record without exposing UUID/email. No authorization mutation.
5. **Hosted API Exposed Schemas — UNVERIFIED:** obtain the actual hosted Data API configuration; PostgreSQL GUC absence is insufficient. Do not change grants/schema/RPC first.
6. **GitHub human review — BLOCKED:** Ruleset #25483477 is active and protects Production, but required approving reviews=0, code-owner review=false, last-push approval=false. CI is required and strict; thread resolution, squash-only, no bypass actors remain. No Ruleset edit was performed.
7. **Streamlit runtime identity — UNVERIFIED:** no live process SHA/source-bundle/start-time attestation. GitHub HEAD and CI are not runtime evidence.
8. **HOTFIX164.30 current-Production closure — NOT PROVEN:** Production branch evidence JSON remains generated `2026-11-10T05:15:29Z`, says `status=NOT_PROVEN`, and records deployed Git SHA `a8011cd7b8747840ea3039af13dbc16e3ceb933b`, which differs from current Production SHA `20c0a34...`. Its two selected target Request IDs and strict live bridge proof are internally PASS, but that does not close the overall deployed-commit attestation. No new Request/Round/Bridge was created; no app report from current runtime was available.
9. **Cloudflare account/deployment/usage — PARTIAL / UNVERIFIED:** exact Production Workers Builds check succeeded and returned a Version ID; active deployment traffic percentages/health response, actual plan/billing/payment/spend controls, Workers AI meter, Observability and Log Explorer usage/invoices remain unavailable. Do not infer zero usage or Free plan from missing data.

**Decision: PUBLIC BETA = NO-GO / BLOCKED.** All nine gate statuses are retained explicitly. Do not declare GO until every gate has current scoped evidence and the owner explicitly accepts any residual risk in writing.

### G. Official read paths identified (no account settings changed)
- Supabase Auth config: `GET /v1/projects/{ref}/config/auth`, scope `auth:read` / fine-grained permission `auth_config_read`.
- Supabase effective project config (experimental/Alpha): `GET /v2/projects/{ref}/config`, which includes Auth and Data API; requires multiple read scopes including `auth_config_read` and `data_api_config_read`.
- Cloudflare live Worker deployment: list active deployments and version traffic percentages before mapping the active Version ID to a build/commit. Cloudflare docs specify a user-owned token for Builds API; the Workers role `Metadata Read-Only` is the least-privilege member role for metadata and observability. No token was requested, created or pasted.
- Streamlit: live app diagnostics/logs belong to the Community Cloud workspace; repo SHA alone does not attest a deployed process.
- No Cloudflare or Streamlit connector was present in the available plugin search results. Do not use paid TinyFish/Firecrawl/browser credits.

### H. Existing automations and side effects
- Provider review: enabled, daily flexible 08:00 Asia/Riyadh, report-only.
- Engineering: enabled, daily flexible 09:00 Asia/Riyadh, sole writer of the permanent baseline and Issue #79.
- Security/Public Beta: enabled, daily flexible 10:00 Asia/Riyadh, report-only.
- Cloudflare final monitors remain disabled; no duplicate automation created.
- No PR merged; no production branch/source/DB/DDL/Auth/RLS/Data API/Edge Function/Worker/operator/ruleset change; no provider API call/inference; no Secrets or credentials read/exported; no new Request/Round/Bridge; no paid credits used.


---

## Authoritative engineering continuation — 2026-12-01 (fresh read-only revalidation)

This addendum supersedes earlier status pointers in this file where they conflict. Read this section only after the baseline body and the newest Issue #79 comment; re-read all live sources at the next session.

### 1. Source of truth and current branch state
- Permanent acceptance baseline before this addendum: commit `026f21da1af76c9febea5361850564e6cc8e4c0a`; blob `85029845a7aeaba3df50bab77aabb7a247be1960`.
- Latest Issue #79 comment read first after the baseline: `#7307160530`.
- Direct GitHub read of `gitops-v0.4-final`: Production HEAD remains `20c0a34ebcead9503d53a93aa54b736aa8acfb3e`. No production branch movement observed.
- Current open PR inventory: eight — #135, #136, #134, #133, #128, #127, #118, #112. No PR was merged in this continuation.
- PR #136 is now OPEN / READY FOR REVIEW (not Draft), exact head `712d89fe8acf13d2ea36ad5145063068069d19f6`, base current Production SHA, documentation-only `PROJECT_HANDOFF_CURRENT.md`. It remains unmerged. The public file contains detailed privileged Worker Admin gateway/operator architecture; conduct a public-disclosure review before any merge. No merge authorization.
- PR #135 remains OPEN / DRAFT / UNMERGED, exact head `2aebe9728a7f588d7c62bb2df8281cc35e5a4279`, base current Production SHA, three changed files. GitHub review list is empty. No review, Ready conversion, merge or deploy was performed.
- Older-base PRs requiring rebase/revalidation before any future merge review: #128 and #127 (base `487fd1d...`), #118 (base `9bb006b...`), #112 (base `b4883ff...`; mergeable=false). Treat these as stale relative to Production HEAD.

### 2. PR #135 exact-head and source review
- Existing exact-head results were re-read from GitHub for `2aebe972...`; no test rerun was performed.
- AI Council CI #46617466487: SUCCESS, 1,068 passed / 3 skipped / 0 failed; release ZIP and SHA-256 sidecar passed.
- Push CI #46617456952: SUCCESS.
- Phone/Auth browser run #46617466604: SUCCESS (phone 1 test; Auth/encrypted restore/account switch 2 tests).
- Voice virtual-microphone run #46617466461: SUCCESS (2 tests).
- Isolated local Supabase RLS #46617466607: SUCCESS (2 SQL files / 37 tests); this is local isolated validation, not a production write/test.
- Python compatibility #46617466614: SKIPPED. Supabase Preview #142538140787: SKIPPED. Do not report either as PASS.
- Code patch review confirms the real Streamlit user-submission path enables `enforce_zero_cost_model_policy=True`; immediately before dispatch it obtains a fresh application-owned `get_model_candidates_for_dispatch(seat)` snapshot and rejects empty or non-allowlisted/mixed candidates before `call_seat`. The exact-head regression tests prove legacy `gemini-2.5-flash` and `gemini-2.5-pro` identifiers are rejected before provider execution. No provider HTTP/API call or inference occurred.
- Adapter/harness compatibility remains intentionally preserved for non-production fake-candidate tests. No code change or test rerun was required in this continuation.

### 3. Supabase Production fresh reread
- Project `wzhsilufajemyqtednie`: `ACTIVE_HEALTHY`; PostgreSQL `17.11.0.003`; region `ap-south-1`. Organization `pkpwycynhupcycirckog` remains Free.
- Fresh Security Advisor observation at `2026-12-01T10:17Z`: exactly two WARN findings — `auth_leaked_password_protection` and `authenticated_security_definer_function_executable` on `public.cloudflare_worker_admin_dispatch(...)`.
- Fresh Performance Advisor: two INFO findings for unindexed FKs `worker_admin_operators.created_by` and `updated_by`. Health Advisor: zero lint findings.
- No change to Auth, database, grants, RLS, Data API, functions, secrets, operator records, or production deployment was made.
- The first warning remains a Free-plan feature limitation (HIBP protection Pro+ according to current Supabase docs). No upgrade or billing change. The second warning concerns the intentional authenticated RPC boundary; no privilege revocation was attempted without a replacement design and impact test.
- Hosted Auth configuration remains UNVERIFIED: the connected Supabase actions have no read-only Management API config reader. Official read endpoint is `GET /v1/projects/{ref}/config/auth`, permission `auth_config_read` / scope `auth:read`.
- Hosted Data API Exposed Schemas remains UNVERIFIED: the current SQL setting probe returning NULL is not authoritative. The experimental `GET /v2/projects/{ref}/config` includes `api.db_schema`, but requires `data_api_config_read` plus other read scopes and is not exposed by the connected tools.
- Worker Admin operator owner approval remains NOT PROVEN; an enabled row or created_by/user_id match is not a separate consent record.

### 4. Current provider/API policy review — official documentation only
No Gemini, Groq or Cloudflare Workers AI requests, inference, credential tests, plan changes or secrets access occurred. Keep all API dispatch blocked until account-specific Free/no-billing, quotas/hard-stop and privacy eligibility are verified.
- Gemini: current public pricing lists Free input/output for selected models, but explicitly states Free-tier content may be used to improve Google products; Paid says content is not used for product improvement. The project-specific tier, rate limits and billing linkage remain UNVERIFIED. Official Google AI Developers Forum staff statement dated 2026-11-19 says from 2026-12-01 requests using legacy `gemini-2.5-pro` and `gemini-2.5-flash` are automatically routed to `gemini-3.8-flash` and `gemini-3.5-flash-lite`, respectively, and billed at target rates. PR #135's allowlist rejection is therefore an essential defense; do not allow old IDs or redirects.
- Groq: rate limits are organization-level and the Free quota is account/Console specific; public docs do not provide this project's exact cap. Upgrading to Developer requires a valid payment method and pay-as-you-go billing. Inference data is not retained by default, but reliability/abuse logs can retain customer content up to 30 days; ZDR is an account Data Controls setting and the project's actual state is UNVERIFIED.
- Cloudflare Workers AI: official pricing lists 10,000 Neurons/day for Workers Free, with requests stopping when the free allocation is exhausted; Workers Paid bills usage above the allocation at $0.011 per 1,000 Neurons. Account plan/payment/spend controls and live usage remain UNVERIFIED. Cloudflare's Workers AI data-usage docs say standard inference content is processed only as needed, not retained afterwards, and not used to train models; stateful storage/logging/caching features are exceptions.
- Cloudflare Observability pricing effective 2026-12-01: shared Free allowance 0.5 GB/day and seven-day retention; Paid includes 50 GB ingestion per billing cycle and 10 GB-month storage then charges $0.25/GB ingestion and $0.10/GB-month storage; Log Explorer remains separate at $1/GB ingested with 30-day retention. Actual plan, eligible datasets, usage meters, Log Explorer entitlement, billing and invoices are UNVERIFIED; never record usage as zero without a first-party reading.

### 5. Streamlit and Cloudflare deploy/read verification boundaries
- Streamlit Community Cloud deployed process SHA, source-bundle digest and process start-time remain UNVERIFIED. No authenticated Community Cloud workspace/log connector is available. No reboot, deployment or app wake-up was triggered.
- Cloudflare native Workers Builds check #142407136169 remains SUCCESS on Production SHA `20c0a34...`, Build ID `cbfdd960-a3d2-4da4-80b0-6c2a8907845e`, Worker `ai-council-cloudflare-canary`, emitted Version ID `bc4b8c79-ae58-4438-bc8d-089da544bfc8`. A successful build/version emission is not proof that this version is currently serving traffic.
- Cloudflare documentation says the first active deployment record is the currently-serving deployment and contains version IDs plus traffic percentages. The read-only endpoint is `GET /accounts/{account_id}/workers/scripts/{script_name}/deployments`; every serving version must be mapped back to its build commit. No Cloudflare account reader/token/tool is connected here, so active traffic/health, plan/billing/payment/spend controls, Workers AI usage, Observability/Log Explorer usage and invoices remain UNVERIFIED. The health-only canary source's `observability.enabled=false` is source config, not account-wide proof.
- A documented Cloudflare Workers `Metadata Read-Only` role can read metadata/settings/metrics/logs/traces without source/secrets; it is the least-privilege first-party route for future account verification. No credential/token was requested or created.

### 6. Automation status and execution boundary
- Provider review task `Automation_23faf3bbda7081918aff464ea39b3b9a`: ENABLED, flexible DAILY 08:00 Asia/Riyadh (first scheduled run 2026-12-02). Its `run_now` returned an inline prompt, not a completed background run; its saved last completed run is still 2026-11-29. This continuation performed the official-source review in the current conversation only. Provider task remains report-only.
- Engineering task `Automation_47dfcab693cc819181915f7498af1219`: ENABLED, flexible DAILY 09:00 Asia/Riyadh (sole permanent baseline/Issue #79 writer). Its `run_now` likewise returned an inline prompt; this continuation is the inline execution, not a new background run.
- Security/Public Beta task `6af2e67dd9b481918a6478b70cf1e1b7`: ENABLED, flexible DAILY 10:00 Asia/Riyadh. It has a recorded completed read-only run on 2026-12-01; Security and Beta checks described above remain report-only.
- Cloudflare final-monitor task `Automation_96148afec6088191bafa1fd20e1e32e0` remains DISABLED after its Dec 1 final report; do not recreate or re-enable it.
- No paid services/credits, provider API calls/inference, secrets, production writes, PR merges/deploys, or new Requests/Rounds/Bridges occurred.

### 7. Nine Public Beta release gates — current disposition
1. Security Advisor warnings: **OPEN / FAIL** — two WARN remain.
2. Leaked-password residual risk: **OWNER DECISION REQUIRED** — HIBP control is Pro+; preserve Free/$0. Explicit written residual-risk acceptance is missing and would not remove the Advisor warning.
3. Hosted Auth settings: **UNVERIFIED** — missing authorized first-party read of actual hosted config.
4. Worker Admin operator owner approval: **NOT PROVEN** — no independent authorization record verified.
5. Hosted Data API Exposed Schemas: **UNVERIFIED** — actual hosted API config unavailable.
6. GitHub required human review: **BLOCKED** — active ruleset #25483477 still requires 0 approving reviews; code-owner review and last-push approval false.
7. Streamlit runtime identity: **UNVERIFIED** — live process SHA/source bundle/start time unavailable.
8. HOTFIX164.30 current-Production closure: **NOT PROVEN** — existing evidence generated 2026-11-10 references old deployed SHA `a8011cd7b8747840ea3039af13dbc16e3ceb933b`, not current Production `20c0a34...`; no new Request/Round/Bridge created.
9. Cloudflare deployment/account: **PARTIAL / UNVERIFIED** — build succeeded but active serving version/traffic/health and plan/billing/usage/invoices not read.

**Final decision remains PUBLIC BETA = NO-GO / BLOCKED.** No gate may be relabelled PASS without the scoped evidence above and any required explicit owner consent. Preserve all strict $0 and no-production-change constraints.


---

## Owner access and authorization matrix — 2026-12-01 (least privilege; no credentials in chat)

This section records the exact owner-controlled access required to close the remaining account-read and approval gates. It is not an authorization to perform production writes, merge PRs, deploy or change billing.

### 1. Current source revalidation
- Read this baseline first, then newest Issue #79 comment `7308001691`, then direct production ref and open PRs.
- Production `gitops-v0.4-final` remains `20c0a34ebcead9503d53a93aa54b736aa8acfb3e`.
- PR #135 remains OPEN / DRAFT / UNMERGED at exact head `2aebe9728a7f588d7c62bb2df8281cc35e5a4279`; exact-head core checks remain SUCCESS with `1,068 passed / 3 skipped`. Python Compatibility and Supabase Preview are SKIPPED. The other open PRs remain #136, #134, #133, #128, #127, #118, #112. No merge occurred.
- Supabase catalog-only reread of Worker Admin tables shows no separate approval field/table. The active operator row is enabled, has eight allowed actions, `created_by` matches `user_id`, and `updated_by` is null. These facts are not independent owner consent; do not expose UUIDs or infer approval.

### 2. Supabase — two separate, project-scoped Management API reads
Connected Supabase database/advisor reads already work. Only hosted Auth and hosted PostgREST config are unavailable through the current connected actions. The least-privilege Management API reads are:

**Auth configuration (Gate 3)**
- Endpoint: `GET /v1/projects/wzhsilufajemyqtednie/config/auth`
- Fine-grained permission: `auth_config_read`; OAuth scope: `auth:read`.
- Restrict the token to project `wzhsilufajemyqtednie`. No Auth write permission is needed.
- The response may contain provider secret/config fields. A repository workflow must filter and redact all secret/key/token/password/JWT/SMTP values before logs or artifacts; retain only non-secret effective settings needed for acceptance.

**PostgREST / Data API exposed schemas (Gate 5)**
- Preferred narrow endpoint: `GET /v1/projects/wzhsilufajemyqtednie/postgrest`
- Fine-grained permission: `data_api_config_read`; OAuth scope: `rest:read`.
- Do **not** grant `data_api_config_secret_read`; no JWT secret is needed to read `db_schema`, `db_extra_search_path` and safe numeric limits. The workflow must still redact any field named `jwt_secret`.
- Do not use the broader Alpha `GET /v2/projects/{ref}/config` unless the narrow endpoint is unavailable; the Alpha endpoint requires eight read permissions across database, Auth, Data API, Realtime and Storage, far more than these two gates need.

**Delivery mechanism**
- Create one fine-grained read-only token restricted to this project with only `auth_config_read` and `data_api_config_read`.
- Store it only as a GitHub Actions Environment secret named `SUPABASE_MGMT_READ_TOKEN` in an environment dedicated to acceptance evidence. Never paste it into ChatGPT, Issue #79, a commit, a log or a workflow variable. Do not grant `database_read`, `database_config_write`, `auth_config_write`, `data_api_config_write`, service-role or organization-wide management access.

### 3. Cloudflare — one scoped read-only token
For Worker/account evidence (Gate 9), create a custom API token limited to the AI Council account. Use only:
- `Workers Metadata Read-Only`, scoped to the single Worker `ai-council-cloudflare-canary`: deployment/version assignments, Worker settings, metrics/logs/traces without source code or secret values.
- `Workers AI Read`, account-scoped: Workers AI metadata/usage visibility; no inference or model run.
- `Account Analytics Read`, account-scoped: account analytics and usage queries.
- `Billing Read`, account-scoped: plan/subscriptions, billing history, billable usage and invoices.

Store the token only as GitHub Actions Environment secret `CLOUDFLARE_READONLY_API_TOKEN`; put the account ID in a protected Actions variable/secret `CLOUDFLARE_ACCOUNT_ID`. The Worker name is a non-secret constant. No global API key is allowed.

Explicitly exclude: `Workers Scripts Write`, `Workers AI Write`, `Billing Write`, `Account Settings Write`, `Workers Admin`, `Editor`, `Observability Write`, deploy/rollback/purge or any provider inference. A successful build is not a live deployment; evidence must read actual deployment versions and traffic percentages, Worker settings/observability and billing/usage. Raw logs and billing PII must be filtered; persist only redacted aggregates and exact version/traffic/health facts.

### 4. Streamlit Community Cloud — no new account credential requested
- Community Cloud logs can be viewed by the signed-in app manager; Streamlit documents that logs are only visible to people with GitHub write access to the app repository. Do not grant ChatGPT or any automation a GitHub write/admin role merely to obtain logs.
- The owner can use `Manage app → Cloud logs → Download log`, but raw logs must not be shared because they may contain secrets or private request material.
- Preferred evidence is the app's existing read-only runtime/deployment attestation report containing observed Git SHA, source-bundle digest and process start time. The owner exports only the sanitized JSON/report from the live app; no prompt, Request, Round, Bridge, provider send or runtime mutation is needed. The report then supports Gate 7 and the current-SHA HOTFIX164.30 closure (Gate 8).

### 5. GitHub human-review rule (Gate 6)
- The current Ruleset #25483477 is ACTIVE but has `required_approving_review_count=0`, `require_code_owner_review=false`, and `require_last_push_approval=false`.
- To make an independent review enforceable, the owner should change the Ruleset in GitHub Settings → Rules → Rulesets to require **at least one approving review** and **approval of the most recent reviewable push by someone other than the last pusher**. Use a trusted independent collaborator with repository Write (or higher) access as reviewer; the PR author cannot be the independent reviewer.
- The ChatGPT GitHub connection currently provides read-only Ruleset retrieval, not Ruleset editing. Do not create a broad GitHub `Administration: write` PAT or store it as a workflow secret. The owner can make this narrow change in the GitHub UI; afterward the existing read surface can independently verify it.
- CODEOWNERS review may be enabled only after a reviewed `CODEOWNERS` file is present and maps the protected paths to a genuine independent code owner.

### 6. Explicit owner decisions — separate from read tokens
These approvals must never be implied from the general project goal:

1. **Worker Admin operator approval (Gate 4):** after a privacy-preserving read reveals a masked operator fingerprint and the exact eight configured actions, the owner must explicitly approve or reject that precise identity/action set. Store only a non-reversible pseudonymous binding and the decision in a private owner-controlled evidence location; do not put operator UUID/email or sensitive admin detail in this public repository/Issue.
2. **HIBP residual risk (Gate 2):** Supabase native leaked-password protection is not available on the current Free plan. The owner may explicitly accept a documented compensating-control/residual-risk exception for a no-cost beta, but that does not make the technical HIBP Advisor finding disappear. No paid upgrade is permitted.
3. **SECURITY DEFINER Advisor warning (Gate 1):** a code/migration redesign may be proposed in a Draft PR and verified in an isolated environment. No production SQL/DDL/grant/function change until a specific reviewed migration, rollback plan and separate production authorization are presented. Do not revoke `authenticated EXECUTE` or change the function to `SECURITY INVOKER` blindly; the current Edge Function calls this authenticated RPC.
4. **Ruleset change (Gate 6):** owner authorization is required for the new review settings; actual independent approval must then come from a different trusted reviewer.
5. **PR #135:** it remains Draft/unmerged. A separate explicit merge authorization is required after independent review and exact-head checks. No current approval exists.
6. **Any production deploy, migration, Auth/RLS/Secrets, operator, Worker, billing or plan change:** separate explicit authorization per named operation. No blanket authorization.

### 7. Proposed repository-only automation (not yet created or run)
After the owner creates the two read-only token secrets above and approves repository-only work, create a dedicated workflow on the evidence branch that:
- runs only on an explicit owner-triggered evidence event;
- uses only GitHub `contents: read` permissions and a restricted Actions Environment;
- performs the Supabase and Cloudflare GET/analytics reads only;
- never invokes AI APIs or changes database/account/Worker/Ruleset configuration;
- redacts secret-shaped fields, raw logs, PII and UUIDs before artifacts;
- writes a sanitized JSON report with timestamp, endpoint names, status codes, masked project/Worker identity and evidence hashes;
- fails closed if any token scope is wider than the stated read-only set or if the response contains unredacted sensitive fields.

No new workflow, Actions secret, deploy, provider call, production write or merge was created in this continuation. This matrix is the current owner-access request; all nine gate statuses remain as in the preceding acceptance addendum until the relevant evidence or explicit decision exists.

### 8. Official reference links
- Supabase Auth read: https://supabase.com/docs/reference/api/v1-get-auth-service-config
- Supabase PostgREST read: https://supabase.com/docs/reference/api/v1-get-postgrest-service-config
- Supabase broad Alpha config (avoid if narrow routes work): https://supabase.com/docs/reference/api/v2-get-project-config
- Cloudflare Worker deployment read: https://developers.cloudflare.com/api/resources/workers/subresources/scripts/subresources/deployments/methods/list/
- Cloudflare Worker metadata/observability role: https://developers.cloudflare.com/workers/authorization/workers/
- Cloudflare token permission groups: https://developers.cloudflare.com/fundamentals/api/reference/permissions/
- Cloudflare Billing Read: https://developers.cloudflare.com/billing/understand/billing-permissions/
- Streamlit app logs: https://docs.streamlit.io/deploy/streamlit-community-cloud/manage-your-app
- Streamlit repository permissions: https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy
- GitHub ruleset update permissions: https://docs.github.com/en/rest/repos/rules



---

## AUTHORITATIVE UPDATE — Controlled Account Evidence and Production Promotion Workflows (2026-12-01)

### Owner authorization and bounded execution
- On 2026-12-01 the owner explicitly authorized creation of repository automation with read, write, modification and production-promotion capabilities.
- The authorization was implemented as two bounded workflows, not as unrestricted standing credentials or an instruction to bypass review:
  1. A GET-only Supabase/Cloudflare acceptance workflow using narrowly scoped read-only tokens and a sanitized artifact.
  2. An owner-triggered, exact-SHA production promotion workflow requiring independent human approval, exact-head CI, no active changes-requested review, stable production base, protected Environment approval, and a second full pre-merge revalidation.
- The promotion workflow is blocked from automated changes to all `.github/`, all Supabase infrastructure, Cloudflare Worker infrastructure, SQL, secrets and environment files. The bootstrap PR adding the privileged workflow code is excluded from automated promotion and requires a separate independent review and manual merge.
- The $0 provider policy remains intact: no inference, paid fallback, provider API test, credit spend or billing change is part of these workflows.

### Durable implementation
- New branch: `automation/controlled-production-workflows-20261201`.
- Final branch head: `05ab7880e52224b63a0826f69d89e8cf4ad6e052`.
- Base Production SHA: `20c0a34ebcead9503d53a93aa54b736aa8acfb3e`.
- Comparison: 13 commits ahead, 0 behind; exactly three new files, 891 additions, 0 deletions.
- Pull request: [#137 — Add guarded account acceptance and controlled production promotion workflows](https://github.com/Mamoussa1966/free-chat-app/pull/137). It is OPEN, ready for review, not merged; current PR metadata reports mergeable after GitHub recalculation.
- Added files:
  - `.github/workflows/controlled-account-acceptance.yml`
  - `.github/workflows/controlled-production-promotion.yml`
  - `docs/CONTROLLED_PRODUCTION_AUTOMATION_2026-12-01.md`
- The account workflow uses fixed allowlisted endpoints, GET only, no redirects, response size caps, strict field allowlists, no raw config/logs/PII/credential material, and a 90-day sanitized JSON artifact. It is scheduled daily at 10:15 Asia/Riyadh after the workflow is merged to the default branch, but schedule execution remains disabled until the owner sets `CONTROLLED_ACCOUNT_READS_ENABLED=I_ENABLED_READ_ONLY_ACCOUNT_CHECKS` in the `acceptance-readonly` Environment. Manual and push-triggered account runs require the repository owner actor.
- The production promotion workflow verifies PR state, exact full SHA, current production base, latest independent reviewer approval on the exact SHA, no active changes-requested review, GitHub Actions CI check from app ID 15368, no pending or failing checks, and app-only changed-file scope. It repeats critical checks immediately before merge and refuses if Production advanced while an Environment approval was pending. If post-merge CI fails, it records failure and stops; it does not make an unreviewed automatic rollback.
- Production Environment requires a reviewer other than the dispatcher, prevention of self-review and branch restriction to `gitops-v0.4-final`. Repository Ruleset #25483477 still currently requires zero approvals globally and must be changed separately by the owner; this connected GitHub action surface has no Ruleset write operation.

### Validation and exact evidence
- Exact final-head CI push: [run #46632227053](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46632227053) — SUCCESS on `05ab7880e52224b63a0826f69d89e8cf4ad6e052`.
- Exact final-head PR CI: [run #46632240274](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46632240274) — SUCCESS on the same SHA.
- Latest read-only account workflow run: [#46632227111](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46632227111) — BLOCKED/FAIL-CLOSED because the owner-controlled Environment inputs are not configured. Missing input names: `SUPABASE_MGMT_READ_TOKEN`, `CLOUDFLARE_READONLY_API_TOKEN`, and `CLOUDFLARE_ACCOUNT_ID`; no credential value was read, received or logged.
- Sanitized account artifact: [artifact ID 15478798395](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46632227111/artifacts/15478798395), SHA-256 `b88b0db15836254cd6be2b9595e97f0b2a4a96a54bf2f64789dd9d1d4c4f2f85`, uploaded 2026-12-01; 90-day retention. Sanitized report SHA-256: `067fe4cb188b0da7caa0925d08743df9209f483f4ce15a99db49b751c1abf44c`. 
- The first workflow run had an incorrect checkout pin. The pin was corrected to the same full immutable SHA already used by existing workflows; subsequent run passed checkout and executed the report code. This earlier setup defect is not the current blocker.
- Workflow files are source-reviewed; the account workflow's actual script executed under Actions and demonstrated fail-closed behavior. The promotion workflow itself has not been executed because it does not exist on Production until PR #137 is separately reviewed and merged.

### Explicit non-actions / unchanged state
- Production branch remains `20c0a34ebcead9503d53a93aa54b736aa8acfb3e`; PR #137 and all existing PRs remain unmerged.
- No GitHub Actions secrets or variables were created by ChatGPT.
- No Supabase Management API token or Cloudflare API token was created, read, or stored.
- No Supabase database/Auth/RLS/Data API/function/secret/operator changes, Cloudflare Worker deploy/settings/traffic changes, billing/plan changes or Streamlit reboot/deploy occurred.
- No new conversation Message, Request, Round or Bridge records were created.
- Supabase remains Free / ACTIVE_HEALTHY. Security Advisor remains at two WARN findings (`auth_leaked_password_protection` and `authenticated_security_definer_function_executable`); no warning was hidden or altered.
- Public Beta remains **NO-GO / BLOCKED**. PR #137 implements workflow capability, not evidence that the nine beta release gates have passed.

### Owner setup required before the workflows can perform account reads or production promotion
1. Create the GitHub Actions Environment `acceptance-readonly`; add only the project-scoped Supabase token with Auth config read + Data API config read, a Cloudflare token with **Individual Workers Metadata Read-Only** scoped only to `ai-council-cloudflare-canary` plus account-level **Billing Read**, and protected `CLOUDFLARE_ACCOUNT_ID`. The workflow does not query Workers AI usage or account analytics, so it does not request Workers AI Read or Account Analytics Read. Set `CONTROLLED_ACCOUNT_READS_ENABLED=I_ENABLED_READ_ONLY_ACCOUNT_CHECKS` only after all three account inputs are in place. Restrict branches to the evidence/automation branch and Production branch. Never paste values into chat or repository.
2. Create the GitHub Actions Environment `production`; require a trusted reviewer other than the dispatcher, enable prevention of self-review, and restrict it to `gitops-v0.4-final`. Only then set `PRODUCTION_DEPLOYMENT_ENABLED=I_CONFIGURED_PRODUCTION_REVIEWERS`.
3. Update Ruleset #25483477 in GitHub UI to require at least one approving review and approval of the latest reviewable push by a person other than the last pusher.
4. Have a trusted independent collaborator review PR #137. Since it changes privileged workflow definitions under `.github/`, it intentionally cannot be merged by the automated promotion workflow.
5. After PR #137 merges, a later application-only PR can use the controlled promotion workflow with the exact SHA, independent approval and successful exact-head checks.

**Current decision:** workflow implementation is committed to a non-production branch and PR #137 is open for independent review. Production source, database, Auth, Worker and billing state are unchanged.


### Final implementation recheck — 2026-12-01
- Final workflow branch SHA: `05ab7880e52224b63a0826f69d89e8cf4ad6e052`; comparison against Production `20c0a34ebcead9503d53a93aa54b736aa8acfb3e`: 13 ahead, 0 behind.
- PR #137 latest source SHA matches the final branch SHA; PR is OPEN / not merged / base is Production / mergeable=true at the latest check.
- Both exact-head checks are PASS: push CI [#46632227053](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46632227053) and PR CI [#46632240274](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46632240274).
- Account workflow latest fail-closed run #46632227111 produced artifact #15478798395; report SHA `067fe4cb188b0da7caa0925d08743df9209f483f4ce15a99db49b751c1abf44c`; artifact SHA `b88b0db15836254cd6be2b9595e97f0b2a4a96a54bf2f64789dd9d1d4c4f2f85`.
- Cloudflare API contract validation was completed against current official documentation: deployment-list payload has `result.deployments`; script-level settings endpoint is `/script-settings`; account subscriptions return a result list; billing history returns an array and supports `Billing Read`. The workflow summarizes only allowlisted plan/billing indicators and discards subscription, invoice and URL identifiers. Official references: [Worker deployments](https://developers.cloudflare.com/api/resources/workers/subresources/scripts/subresources/deployments/), [Worker script settings](https://developers.cloudflare.com/api/resources/workers/subresources/scripts/subresources/settings/), [account subscriptions](https://developers.cloudflare.com/api/resources/accounts/subresources/subscriptions/), [billing history](https://developers.cloudflare.com/api/resources/billing/subresources/history/).
- Daily account monitor schedule is 10:15 Asia/Riyadh, only activated by the explicit environment latch after tokens/ID configuration; no account reads have succeeded yet.- The Cloudflare account-read credential is intentionally least privilege: Individual Workers Metadata Read-Only scoped to the single canary Worker plus Billing Read. Workers AI neuron usage and analytics remain explicitly UNVERIFIED.


---

## Owner-authorized account-read expansion and exact-head verification — 2026-12-01

This addendum is the newest authoritative continuation and supersedes older workflow scope, PR-head, CI-run and account-read statements where they conflict. No evidence has been fabricated and no Production mutation was performed.

### 1. Owner authorization and operating boundary
- The owner explicitly authorized controlled workflows for account-level reading, repository write/update, and reviewed Production promotion on 2026-12-01.
- This authorization permits the engineering path to be built and run; it does not create external access tokens, GitHub Environment variables, required reviewers, or independent human reviews.
- The connected GitHub action surface supports repository file/PR/issue operations, but does not expose repository Environment secrets/variables, Environment reviewer administration, Ruleset write operations, or Actions workflow dispatch. No credential was requested or pasted into chat.
- Keep all credential values out of chat, commits, artifacts and logs. Add them only in the GitHub Actions Environment `acceptance-readonly`.

### 2. PR #137 — controlled account acceptance and production promotion
- PR: https://github.com/Mamoussa1966/free-chat-app/pull/137
- Status: OPEN / READY FOR REVIEW / UNMERGED; no review submissions are present.
- Current exact head: `befc58652d4a7f125d39f0b98bf3a7742daaf1a9`.
- Base: current Production `20c0a34ebcead9503d53a93aa54b736aa8acfb3e`.
- The three files remain limited to:
  - `.github/workflows/controlled-account-acceptance.yml`
  - `.github/workflows/controlled-production-promotion.yml`
  - `docs/CONTROLLED_PRODUCTION_AUTOMATION_2026-12-01.md`
- Exact-head checks:
  - AI Council CI push #46636894627: SUCCESS.
  - AI Council CI PR #46636901910: SUCCESS.
  - Full regression suite: **1,063 passed / 3 skipped / 0 failed**.
  - Release candidate ZIP, detached SHA-256 sidecar and package verification succeeded. Candidate SHA-256: `d22687ff1f99e68324d5d42482d23e6b58826a1154a966441cc0e834672d41ce`.
  - CI evidence artifact #15480454436; artifact SHA-256 `9faa3d75bcba8f883b24cf884cff44264b14b0f9c6dd13521aaf6ccaca719992`.
- The Account Acceptance workflow was executed on current branch SHA and failed closed exactly as designed:
  - Run #46636894618: FAILURE because the protected Environment inputs were empty.
  - Missing values by variable name only: `SUPABASE_MGMT_READ_TOKEN`, `CLOUDFLARE_READONLY_API_TOKEN`, `CLOUDFLARE_ACCOUNT_ID`; `CLOUDFLARE_WORKER_HEALTH_URL` is also unset.
  - Sanitized artifact #15483210085; artifact SHA-256 `71ae2f53bd2c2f7279077d48dc152cccd9023ed8f9d372b00c3bec179dac437a`.
  - Report SHA-256 `bc97439e68e4e7b1bbd922df45b08d6e79a717055143ec461eb72e808e81ea02`.
  - The Python source compiled and ran, emitted the fail-closed report, and uploaded the artifact. Because inputs were empty, no Supabase or Cloudflare account API request was issued. This is a workflow/input validation result, **not** account evidence.
- PR #137 changes privileged workflow definitions. The independent review list remains empty. The promotion workflow deliberately excludes `.github/` changes, so this bootstrap PR requires an independent trusted human review and manual owner merge; do not use the later app-only promotion workflow to merge it.
- User authorization does not replace an independent reviewer, and the PR remains unmerged.

### 3. Updated read-only account workflow contract
The account workflow now has the following bounded queries:
- Supabase Auth config: `GET /v1/projects/{ref}/config/auth`, scoped to `auth_config_read`.
- Supabase PostgREST config: `GET /v1/projects/{ref}/postgrest`, scoped to `data_api_config_read`.
- Cloudflare deployment list and script settings for the single canary Worker; records deployment version traffic percentages but deliberately omits raw version IDs from the public artifact.
- Cloudflare subscription and billing-history GETs under `Billing Read`.
- Public canary health GET to the owner-configured `CLOUDFLARE_WORKER_HEALTH_URL`, constrained to the exact `ai-council-cloudflare-canary.<account-subdomain>.workers.dev/health` form and expected service/release response.
- One fixed Cloudflare GraphQL Analytics POST query, using `workersInvocationsAdaptive` for the prior 24 hours. Cloudflare Analytics GraphQL supports queries only and does not support mutations. Requires account-level `Account Analytics Read`. It stores sums of returned adaptive rows with an explicit completeness/sampling caveat; it does not read Worker logs or payloads.
- Optional Cloudflare Alpha/restricted `GET /billable/usage` over a maximum 31-day window. Requires the chosen Billing Read credential to be accepted by that API; a permission or plan restriction yields `UNVERIFIED`. The documented endpoint returns metered quantities (including free-tier usage) but currently has no rated cost fields. The public artifact stores counts/units only; it does not infer zero cost or no billing.
- Report artifact is intentionally reduced to allowlisted booleans and aggregates; it excludes raw Auth config, exact password length, schema names, account IDs, Worker version IDs, health URL/body, raw invoice rows, raw logs and secrets. This matters because GitHub states that anyone with repository read access can download workflow artifacts.
- The required token profile is:
  - Supabase: project-scoped `auth_config_read` + `data_api_config_read` only.
  - Cloudflare: `Individual Workers Metadata Read-Only` for `ai-council-cloudflare-canary`; account-level `Account Analytics Read`; account-level `Billing Read`.
  - GitHub Environment variables: `CLOUDFLARE_ACCOUNT_ID` (32 hex chars), `CLOUDFLARE_WORKER_HEALTH_URL` (validated exact canary health URL), and the scheduled-run latch `CONTROLLED_ACCOUNT_READS_ENABLED=I_ENABLED_READ_ONLY_ACCOUNT_CHECKS`.
- No Workers AI inference permission, Worker script write, billing write, Supabase service_role token, or secret-reading scope is requested.
- Cloudflare version-to-build commit mapping remains `UNVERIFIED`: Cloudflare's documented Builds-by-version workflow requires a Builds configuration permission stronger than the selected read-only profile. Do not request edit-capable access merely to fill this gap.
- Streamlit runtime SHA/start time still require a sanitized attestation emitted by the actual running app.

### 4. Supabase Production and account facts — latest direct read
- Production project `wzhsilufajemyqtednie`: ACTIVE_HEALTHY / PostgreSQL 17.11.0.003; organization `pkpwycynhupcycirckog`: Free.
- Security Advisor: 2 WARN — `auth_leaked_password_protection` and `authenticated_security_definer_function_executable` for `public.cloudflare_worker_admin_dispatch(...)`.
- Performance Advisor: 2 INFO — unindexed foreign keys `worker_admin_operators.created_by` and `updated_by`.
- Health Advisor: zero findings.
- Hosted Auth config and hosted Data API Exposed Schemas are not yet verified through their first-party Management API endpoints because the protected read token is not configured. A SQL GUC returning NULL is not evidence of the dashboard's Exposed Schemas list.
- Active Worker Admin operator owner consent remains NOT PROVEN. The database row and created_by/user_id match are not a separate approval record.

### 5. Current nine Public Beta gates
1. Security Advisor warnings: **OPEN / FAIL** — two WARN remain.
2. Leaked-password residual risk: **OWNER DECISION REQUIRED** — native HIBP control is not available on Free according to current Supabase docs. No upgrade or billing change. Explicit written residual-risk acceptance is still absent and would not erase the Advisor warning.
3. Hosted Auth config: **UNVERIFIED** — waiting for the project-scoped Auth config read token and successful current report.
4. Worker Admin operator owner approval: **NOT PROVEN** — no independent consent record matched to the active operator.
5. Hosted Data API Exposed Schemas: **UNVERIFIED** — waiting for the project-scoped Data API config read token and successful current report.
6. GitHub independent review enforcement: **BLOCKED** — Ruleset #25483477 remains active with approving review count 0, code-owner review false and latest-push approval false. The connected GitHub tool does not offer Ruleset write access.
7. Streamlit runtime identity: **UNVERIFIED** — live process SHA/source-bundle/start-time still not obtained from the deployed app.
8. HOTFIX164.30 current-production closure: **NOT PROVEN** — evidence file on Production still carries an old deployed SHA `a8011cd7b8747840ea3039af13dbc16e3ceb933b` and 2026-11-10 timestamp. No new Message/Request/Round/Bridge was created.
9. Cloudflare deployment/account: **PARTIAL / UNVERIFIED** — the workflow now supports active deployment/traffic, script settings, a direct health GET, Analytics query and optional usage meter, but the account read token/ID/health URL are not configured. Version-to-source commit, actual plan/billing, Workers AI metered usage and Observability/Log Explorer remain unverified until current first-party reads.

**Public Beta decision remains NO-GO / BLOCKED.** CI PASS on PR #137 is software verification only and is not an account-read result or Production deployment.

### 6. Unchanged Production and safeguards
- Direct Production branch `gitops-v0.4-final` remains `20c0a34ebcead9503d53a93aa54b736aa8acfb3e`.
- PR #135 remains OPEN / DRAFT / UNMERGED at `2aebe9728a7f588d7c62bb2df8281cc35e5a4279`; its last exact-head results remain 1,068 passed / 3 skipped, with phone/Auth/RLS/voice PASS and Python/Supabase Preview SKIPPED.
- No PR was merged, no Production deploy/reboot occurred, no Supabase DB/Auth/RLS/Edge Function/secret/operator change occurred, no Cloudflare Worker/settings/traffic/billing change occurred, and no provider API inference was sent.
- No new conversation Message, Request, Round or Bridge records were created.
- All PR merges and promotion remain fail-closed pending exact-head independent human review and protected Environment approval.
- Strict $0 and no paid/credit-consuming tools remain in force.

### 7. Official API references for this addendum
- Supabase Auth config read: https://supabase.com/docs/reference/api/v1-get-auth-service-config
- Supabase PostgREST config read: https://supabase.com/docs/reference/api/v1-get-postgrest-service-config
- Cloudflare Worker deployments and traffic percentages: https://developers.cloudflare.com/api/resources/workers/subresources/scripts/subresources/deployments/methods/list/
- Cloudflare Workers Analytics GraphQL: https://developers.cloudflare.com/analytics/graphql-api/tutorials/querying-workers-metrics/
- Cloudflare GraphQL supports Queries only (no Mutations): https://github.com/cloudflare/skills/blob/main/skills/cloudflare/references/graphql-api/api.md
- Cloudflare account billable usage Alpha/restricted: https://developers.cloudflare.com/api/resources/billing/subresources/usage/methods/get_account_usage_v2/
- GitHub Actions artifacts are downloadable by repository readers: https://docs.github.com/en/actions/how-tos/manage-workflow-runs/download-workflow-artifacts


---

## Authoritative continuation — production-only account-secret boundary and final PR #137 verification (2026-12-01)

This section supersedes older PR #137 head/check and account-workflow trigger statements above. It does not change Production.

### 1. Live references checked before this addendum
- Previous permanent baseline commit: `5a19cc3e70facdff36769f89cd4550c2120500db`; blob `a9ac0bfdcfd1f1f8fe715f4933fd03292db7f61c`.
- Newest Issue #79 comment read before refreshing live GitHub refs: `#7309800992`.
- Production branch direct read: `gitops-v0.4-final = 20c0a34ebcead9503d53a93aa54b736aa8acfb3e`.
- Open PR inventory remains eight: #137, #135, #136, #134, #133, #128, #127, #118, #112. No PR merged.

### 2. PR #137 — latest exact head and required CI
- PR: https://github.com/Mamoussa1966/free-chat-app/pull/137
- Current exact head: `ce47122c75d52a2cbdd9b52ad0f4ac6447642fa1`; current base remains Production `20c0a34...`.
- State: OPEN / READY FOR REVIEW / UNMERGED / mergeable. Review list remains empty.
- Exact-head push CI #46637985602: SUCCESS.
- Exact-head PR CI #46637996709: SUCCESS.
- Both runs execute the required `CI / regression-and-package` job.
- Full suite: **1,063 passed / 3 skipped / 0 failed**.
- Verified production-core gate, release identity, file-preservation contract, ZIP build/checksum and compressed archive integrity all PASS.
- Candidate SHA-256: `35f04a0a0ad5aead2268834112a7cc5ae80c96fc76698e6c896fb6b26bc685f6`.
- CI artifact #15483246296; artifact archive SHA-256 `31f430418f6d7a74051cc38049630280b5d78cdc229369d12dcc823b33a95ac1`.
- PR description updated with the final exact-head evidence. No review submitted, no Ready conversion needed, no merge and no deployment.

### 3. Security correction: account secrets are now Production-branch-only
- The account-read Workflow no longer has a `push` trigger. It supports only owner-only `workflow_dispatch` and the daily schedule.
- The repository default branch was directly verified as `gitops-v0.4-final`; therefore the daily schedule executes on the intended Production branch after bootstrap merge.
- The `acceptance-readonly` GitHub Environment must restrict deployment branches to `gitops-v0.4-final` only. Do not permit the feature/automation branch.
- This avoids granting a long-lived read-only account token to workflow code that can be altered on a PR branch before independent review. The manual dispatch condition also requires the repository owner, and the scheduled job requires the exact environment enable latch.
- The PR #137 account workflow files were not deployed to Production and the account-read workflow was not re-run after this security change; the account Environment is not configured.
- The last account run #46636894618 occurred before push-trigger removal. It failed closed because the protected Environment inputs were empty. No account API request was sent.

### 4. Account read workflow safeguards — final design
- Supabase Auth and PostgREST config reads are project-scoped to `auth_config_read` and `data_api_config_read`.
- Cloudflare account read token requires Individual Workers Metadata Read-Only for only `ai-council-cloudflare-canary`, Account Analytics Read for a fixed GraphQL Query, and Billing Read for subscription/billing history and optional billable usage.
- `CLOUDFLARE_ACCOUNT_ID` is validated as 32 hex characters.
- Optional `CLOUDFLARE_WORKER_HEALTH_URL` is validated as exact HTTPS canary hostname and `/health` path. No auth token is sent to the public health endpoint, and the URL/raw response body is not persisted.
- Cloudflare deployments report traffic percentages and serving-version count. An empty deployment list or missing serving-version breakdown is UNVERIFIED, not PASS.
- Cloudflare Analytics does not convert omitted metrics to zero. Each of requests/errors/subrequests is separately marked present/omitted; no rows, missing fields, or the 1,000-row cap keep the totals UNVERIFIED/partial.
- The only POST is a hard-coded GraphQL Analytics **query**; the endpoint supports Query operations and no Mutations. No provider inference or database/resource write.
- Billable usage is Alpha/restricted. If it returns a permission/account error, Workers AI usage remains UNVERIFIED. If available, only aggregate records/units and product-family names are reported; exact quantities and rated costs are omitted.
- Public Actions artifacts are downloadable by repository readers, so the JSON report stores only minimal booleans/aggregates, no raw Auth configuration, actual password length, schema names, account ID, Worker version IDs, health URL/body, raw billing rows, usage quantities/costs or secrets.
- Active Worker Version-to-build commit mapping remains UNVERIFIED because the dedicated Builds-by-version lookup requires stronger Builds permission than the read-only profile. Do not request an edit-capable token solely to close this mapping.
- Streamlit live process SHA/start time remains UNVERIFIED until the actual running app emits a fresh redacted runtime attestation.

### 5. Missing first-party inputs — account reads have not yet succeeded
The account workflow's last read attempt #46636894618 failed closed and uploaded artifact #15483210085 (SHA-256 `71ae2f53bd2c2f7279077d48dc152cccd9023ed8f9d372b00c3bec179dac437a`). The three mandatory values were empty:
- `SUPABASE_MGMT_READ_TOKEN`
- `CLOUDFLARE_READONLY_API_TOKEN`
- `CLOUDFLARE_ACCOUNT_ID`

The health URL was also unset:
- `CLOUDFLARE_WORKER_HEALTH_URL`

No value was read from an actual account and no account API request was sent. This run is workflow/input fail-closed evidence only.

### 6. Nine Public Beta gates — unchanged disposition
1. Security Advisor warnings: **OPEN / FAIL** (two WARN).
2. Leaked-password residual risk: **OWNER DECISION REQUIRED** (HIBP Pro+; project remains Free; no upgrade). No explicit written residual-risk acceptance was present.
3. Hosted Auth settings: **UNVERIFIED** (wait for protected first-party config read).
4. Worker Admin operator owner approval: **NOT PROVEN** (active operator identity/action list still not independently matched with a separate consent record).
5. Hosted Data API Exposed Schemas: **UNVERIFIED** (wait for first-party PostgREST config read).
6. GitHub independent approval enforcement: **BLOCKED** (Ruleset #25483477 still requires zero approvals; CODEOWNERS and latest-push approval false).
7. Streamlit live runtime identity: **UNVERIFIED** (no live SHA/source-bundle/start-time attestation).
8. HOTFIX164.30 current-production closure: **NOT PROVEN** (existing 2026-11-10 evidence identifies old deployed SHA `a8011cd7b8747840ea3039af13dbc16e3ceb933b`, not current Production). No new Message/Request/Round/Bridge created.
9. Cloudflare account/deployment/usage: **PARTIAL / UNVERIFIED** (account token/env not configured; active Worker, traffic/health, account plan/billing/meter, Observability and version-to-build mapping remain unread).

**Decision remains PUBLIC BETA = NO-GO / BLOCKED.** PR CI PASS is not account-read evidence, Production deployment proof, or closure of any account/runtime gate.

### 7. Unchanged production and constraints
- Production direct HEAD remains `20c0a34ebcead9503d53a93aa54b736aa8acfb3e`.
- PR #135 remains OPEN / DRAFT / UNMERGED at exact head `2aebe9728a7f588d7c62bb2df8281cc35e5a4279`; previous exact-head suite was 1,068 passed / 3 skipped, with phone/Auth/RLS/voice PASS and Python/Supabase Preview SKIPPED. No unnecessary rerun.
- PR #137 remains OPEN / READY FOR REVIEW / UNMERGED. A trusted independent collaborator review is required before manual owner merge because this bootstrap PR modifies `.github/workflows`; no review can be fabricated.
- No production source merge/deploy/reboot; no Supabase DB/Auth/RLS/Data API/Edge Function/secret/operator changes; no Cloudflare Worker/settings/traffic/billing mutation; no provider inference; no paid tools/credits; no new conversation Message/Request/Round/Bridge.
- Automation duties stay: Engineering task sole baseline/Issue #79 writer; Provider and Security tasks report-only; Cloudflare final monitor remains disabled. Existing daily schedules and enabled state are unchanged.


---

## ENGINEERING CONTINUATION — 2026-12-01 (live account, deployment-path, and exact-head revalidation)

This addendum records a new read-only engineering pass. It supersedes prior open-PR counts, exact-head pointers, and account-read status statements where they conflict. It does **not** authorize a merge, production deployment, or account-setting mutation.

### 1. Ordered source-of-truth re-read

- Permanent acceptance baseline read first from evidence branch \`evidence/acceptance/20261130-8768e4a-mobile-fix\`, prior HEAD \`ac656a25ce6307dea3ae0419aa4a5fb3b06ccaeb\`, blob \`c4085f8fd47fc034116d5f32421961e31ab078d1\`.
- Issue #79 and latest comment read second. Previous latest comment: [#7309938145](https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-7309938145).
- Production ref independently read from GitHub: \`gitops-v0.4-final = 20c0a34ebcead9503d53a93aa54b736aa8acfb3e\`.
- Repository default branch is \`gitops-v0.4-final\`.
- Current open PR inventory: **9** (not 8). The direct inventory and per-PR metadata were fetched on this pass.

### 2. Current open PRs and exact-head CI evidence

| PR | State / base | Exact head | Current evidence |
|---|---|---|---|
| [#137](https://github.com/Mamoussa1966/free-chat-app/pull/137) | OPEN / READY FOR REVIEW / UNMERGED; base is current Production | \`ce47122c75d52a2cbdd9b52ad0f4ac6447642fa1\` | Push CI [#46637985602](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46637985602) and PR CI [#46637996709](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46637996709) SUCCESS; 1,063 passed / 3 skipped / 0 failed; release ZIP/checksum validation and artifact upload succeeded. GitHub review list is empty. |
| [#135](https://github.com/Mamoussa1966/free-chat-app/pull/135) | OPEN / DRAFT / UNMERGED; base is current Production | \`2aebe9728a7f588d7c62bb2df8281cc35e5a4279\` | CI [#46617466487](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46617466487), mobile [#46617466604](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46617466604), voice [#46617466461](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46617466461), and isolated RLS [#46617466607](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46617466607) SUCCESS; 1,068 passed / 3 skipped. Dependabot Python compatibility #46617466614 SKIPPED. |
| [#136](https://github.com/Mamoussa1966/free-chat-app/pull/136) | OPEN / READY / UNMERGED; base is current Production | \`712d89fe8acf13d2ea36ad5145063068069d19f6\` | Push #46615180064 and PR #46615189402 SUCCESS. |
| [#134](https://github.com/Mamoussa1966/free-chat-app/pull/134) | OPEN / DRAFT / UNMERGED; base is current Production | \`23fde462cd5c8928a20d98f87f77c8ec01aecd41\` | Push #46581073427 and PR #46581099567 SUCCESS. |
| [#133](https://github.com/Mamoussa1966/free-chat-app/pull/133) | OPEN / DRAFT / UNMERGED; base is current Production | \`e178e3da6c1cee5306adc6b7a4b66dde54a18734\` | Push #46579426371 and PR #46579434617 SUCCESS; Dependabot compatibility #46579434673 SKIPPED. |
| [#128](https://github.com/Mamoussa1966/free-chat-app/pull/128) | OPEN / DRAFT / UNMERGED; stale base \`487fd1d24d8cac2180a76102725ef4c5a8e07569\` | \`88195a335992f549f24d45045bf963403b4376c6\` | CI #46478782865 SUCCESS; production non-operator denial probe #46478782851 SUCCESS on that historical PR head. Rebase/current-head review required before treating it as mergeable work. |
| [#127](https://github.com/Mamoussa1966/free-chat-app/pull/127) | OPEN / DRAFT / UNMERGED; stale base \`487fd1d24d8cac2180a76102725ef4c5a8e07569\` | \`90e1572974e8dc57751576e8ae55e98abf78e6bd\` | CI #46463019658 SUCCESS; isolated PostgREST denial probe #46463019938 SUCCESS on that historical PR head. Rebase/current-head review required. |
| [#118](https://github.com/Mamoussa1966/free-chat-app/pull/118) | OPEN / DRAFT / UNMERGED; stale base \`9bb006b97fd8e07e8ba55d73e32ae1fb8a8d60e0\` | \`f0290f4888474fe2fe6039e99267c49ec4948139\` | CI #46397067255 SUCCESS on the old base/head. Keep paused/Draft; no activation. |
| [#112](https://github.com/Mamoussa1966/free-chat-app/pull/112) | OPEN / DRAFT / UNMERGED; stale base \`b4883ff5f33aa721c42909a2b09a2f2baf8325e8\`; GitHub currently reports not mergeable | \`f33a0f3a728221ffbe69bd422b462b4aa76e29d0\` | Historical RLS/Auth/refresh/voice/mobile checks succeeded on this old head. Keep the Clerk pilot isolated and Draft; do not merge. |

The current-head baseline is therefore nine open PRs. Green historical checks on stale bases are not current-production evidence. No PR was approved, marked ready, merged, rebased, or deployed in this pass.

### 3. Production-head regression and status report

- Direct Production SHA remains \`20c0a34ebcead9503d53a93aa54b736aa8acfb3e\`.
- Exact-head AI Council CI [#46578461452](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46578461452): SUCCESS; job log records **1,063 passed / 3 skipped**.
- Existing production release/closure-related checks #46578461407, #46578461408, and #46578461500 also completed SUCCESS. No test was re-run merely to refresh a timestamp.
- Read-only Production Status Report [#46578565151](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46578565151) completed as a GitHub Actions workflow, but its internal \`report_status=WARN\`. It independently bound the report to Production SHA \`20c0a34...\`, recorded current-commit CI PASS, 65 production-branch CI runs and 0 CI failures in the last 30 days, and 1,000 repository workflow runs with 76 workflow failures across the repository. The sampled recent failures include QA/test branches and an old evidence-branch run; they are not evidence that current Production CI failed. The report recorded \`provider_api_calls=0\` and \`repository_mutations=0\`.
- This status workflow is repository/CI reporting, not a live Streamlit process attestation.

### 4. Supabase — fresh first-party read-only results

Read directly through the connected Supabase project integration; all SQL in this pass was SELECT/catalog inspection only.

- Project \`ai-council-storage-prod\`: \`ACTIVE_HEALTHY\`; PostgreSQL \`17.11.0.003\`; organization plan \`Free\`.
- Migration history: five migrations; latest version \`20261110091030\` (\`enforce_terminal_request_round_lifecycle\`).
- Current Advisors: Security **2 WARN**; Performance **2 INFO** (two unindexed foreign keys on \`private_cloudflare.worker_admin_operators.created_by/updated_by\`); Health **0**.
- Current catalog inspection found 14 \`private_cloudflare\` functions, all owned by \`postgres\`, \`SECURITY INVOKER\`, with explicit search paths. None grants \`EXECUTE\` to \`PUBLIC\`, \`anon\`, \`authenticated\`, or \`service_role\`.
- The only public-schema routine in this gateway path is \`public.cloudflare_worker_admin_dispatch\`: owner \`postgres\`, \`SECURITY DEFINER\`, fixed search path \`pg_catalog, auth, private_cloudflare\`; \`EXECUTE\` is true only for \`authenticated\`, false for \`PUBLIC\`, \`anon\`, and \`service_role\`.
- Read-only source inspection of the current function confirms checks for \`auth.uid()\`, authenticated/non-anonymous/active user, enabled operator enrollment, per-operation allowlist, and AAL2 on every non-list operation. The list operation requires inspect and rejects worker name/payload. Delete is not in the public dispatch operation allowlist. These checks mitigate exposure but do **not** erase the live Security Advisor warning: the public \`SECURITY DEFINER\` endpoint remains **WARN / open** pending an explicit security disposition.
- \`worker_admin_operators\`, \`worker_admin_allowlist\`, and \`worker_admin_audit\` each have RLS and FORCE RLS enabled. Each has one policy. \`anon\`, \`authenticated\`, and \`service_role\` have no schema USAGE on \`private_cloudflare\` and no SELECT privilege on these three tables.
- \`current_setting('pgrst.db_schemas', true)\` returned NULL. This is **not evidence** of the hosted Data API Exposed Schemas setting; that gate remains UNVERIFIED.
- The Security Advisor's leaked-password finding remains open. Project/organization plan is Free. There is no first-party hosted Auth config read in this pass; do not infer dashboard settings from SQL/Advisor data.
- Active Worker Admin operator enrollment is not a separate owner-consent record. Owner approval remains NOT PROVEN.

### 5. Cloudflare and Streamlit deployment evidence

**Cloudflare**
- The GitHub commit check \`Workers Builds: ai-council-cloudflare-canary\` [check #142407136169](https://github.com/Mamoussa1966/free-chat-app/commit/20c0a34ebcead9503d53a93aa54b736aa8acfb3e/checks) completed SUCCESS for Production SHA \`20c0a34...\`; it reports build \`cbfdd960-a3d2-4da4-80b0-6c2a8907845e\` and version \`bc4b8c79-ae58-4438-bc8d-089da544bfc8\`.
- This proves a Cloudflare Workers Build emitted a version. It does **not** prove that version is currently receiving traffic, that the health endpoint is live, the version-to-source mapping, the account plan/billing, Workers AI usage, or Observability/Log Explorer consumption.
- The bounded account-read workflow is present in PR #137, has no push trigger, and is owner-manual/schedule gated. Its prior read attempt #46636894618 failed closed on empty protected Environment inputs; no Cloudflare/Supabase account API request was sent. No successful account read is recorded. Cloudflare account/deployment/usage is **PARTIAL / UNVERIFIED**.
- No Cloudflare API credential or account ID/health URL is available to this session through an authorized read-only account connection. Do not use paid browser credits or ask for tokens in chat.

**Streamlit**
- The production status report did not query the Streamlit Community Cloud live process. No authenticated app-generated attestation bound to current SHA \`20c0a34...\` and process start time was generated in this pass.
- The in-production \`evidence/HOTFIX164.30_DEPLOYMENT_BRIDGE_EVIDENCE.json\` remains dated \`2026-11-10T05:15:29Z\`, observes old SHA \`a8011cd7b8747840ea3039af13dbc16e3ceb933b\`, and has top-level status \`NOT_PROVEN\`. This artifact is not current-deployment proof.
- \`HOTFIX164.30_FINAL_CLOSURE_STATUS.md\` on current Production explicitly says NOT_PROVEN until fresh deployed-app evidence passes the independent workflow. Current-production HOTFIX164.30 closure remains **NOT PROVEN**.
- Do not wake/restart a sleeping Streamlit app merely to obtain a newer timestamp. Obtain a fresh read-only app-generated attestation only in a known active session, then bind it to this exact production SHA and run the existing independent closure workflow.

### 6. GitHub branch protection and human review

- Direct read of active Ruleset #25483477, \`AI Council production branch protection\`, confirms required status check \`CI / regression-and-package\`, strict checks, required thread resolution, linear history, deletion/non-fast-forward restrictions, and squash-only merge.
- Its pull-request rule currently has \`required_approving_review_count=0\`, \`require_code_owner_review=false\`, and \`require_last_push_approval=false\`. Repository-wide independent-review enforcement is therefore **BLOCKED**.
- The connector exposes no Ruleset write or Environment-secret/reviewer-administration operation. Do not request broad GitHub Administration credentials just to bypass this limitation.
- PR #137 changes privileged \`.github/workflows\` and remains unmerged with an empty review list. It requires an independent trusted review and manual owner merge; the later promotion workflow intentionally excludes \`.github/\` changes.

### 7. Current nine Public Beta gates

1. Security Advisor: **OPEN / WARN** — two live warnings remain; the gateway warning is understood but not suppressed or revoked.
2. Leaked-password residual risk: **OWNER DECISION REQUIRED** — Free-plan limitation; no written residual-risk acceptance; no upgrade.
3. Hosted Auth settings: **UNVERIFIED** — no project-scoped Management API read token configured.
4. Worker Admin operator owner approval: **NOT PROVEN** — no independent consent record matching the active operator.
5. Hosted Data API Exposed Schemas: **UNVERIFIED** — database GUC returned NULL; no first-party config API read.
6. GitHub independent review enforcement: **BLOCKED** — Ruleset #25483477 has zero required approvals.
7. Streamlit live runtime identity: **UNVERIFIED** — no current process SHA/source-bundle/start-time attestation.
8. HOTFIX164.30 current-Production closure: **NOT PROVEN** — only evidence is old (2026-11-10, SHA \`a8011cd...\`).
9. Cloudflare account/deployment/usage: **PARTIAL / UNVERIFIED** — build record exists; traffic/health/account/billing/usage/observability/source mapping not proven.

**Decision: PUBLIC BETA = NO-GO / BLOCKED.** Green CI and a successful Workers Build check do not close these account/runtime/security gates.

### 8. Automation continuity and safe next actions

- Existing recurring tasks remain enabled and unchanged in schedule: Engineering daily 09:00, Provider review daily 08:00 (next scheduled from 2026-12-02), Security/Public Beta daily 10:00, all Asia/Riyadh.
- Engineering remains the sole writer of this baseline and Issue #79. Provider and Security tasks remain report-only. Cloudflare final-monitor tasks remain disabled; do not re-enable them.
- Next session must repeat the ordered read: this permanent baseline → newest Issue #79 comment → direct production ref → current open PRs/reviews → exact-head CI and existing reports.
- Next safe engineering order:
  1. Obtain an independent trusted approval of exact PR #137 head \`ce47122...\`; do not fabricate or self-approve a review.
  2. Complete owner-side GitHub Environment setup for \`acceptance-readonly\` and \`production\` with least-privilege secrets/variables, exact Production-only branch restrictions, a separate required production reviewer, and prevention of self-review. Never paste tokens into chat or repository.
  3. Only after #137 has an independent review and is manually merged by its owner, use the bounded read-only workflow to obtain real Supabase/Cloudflare settings evidence. Do not dispatch it while secrets remain absent.
  4. Obtain a fresh Streamlit attestation from an active deployed session without forcing a wake/restart; then run the current-SHA HOTFIX164.30 closure.
  5. Keep the nine-gate decision NO-GO until each gate has its own evidence or the user explicitly accepts a residual risk.
- No production branch/source change, PR merge, deployment, Supabase DB/Auth/RLS/Edge Function/secret/operator mutation, Cloudflare Worker/settings/traffic/billing change, provider API request/inference, or new Message/Request/Round/Bridge record was performed in this pass. Only read-only GitHub/Supabase inspection was used before this evidence-ledger update.


---

## SESSION RESUMPTION — 2026-12-01 (ordered reread, PR revalidation, and safe account-read review)

This checkpoint supersedes earlier session pointers and exact-head summaries where they conflict. It does not authorize or perform a Production merge, deployment, or account-setting mutation.

### 1. Required source order completed

1. Read the permanent acceptance baseline first from \`evidence/acceptance/20261130-8768e4a-mobile-fix\`: prior commit \`a044478458109a141a81ae36f834347073d11ca1\`, prior file blob \`44ba09b487c90c8d03bd78266ad1d36573dd7279\`.
2. Read the raw GitHub comments for Issue #79 second. The newest comment at this checkpoint was [#7311733527](https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-7311733527), created \`2026-12-01T12:50:53Z\`. A normalized comments connector returned stale data; the raw GitHub issue-comments endpoint was used to select the newest comment by \`created_at\`.
3. Re-read the direct Production branch ref, PR inventory, each PR's head/base/state, key review submissions, current exact-head workflow runs, and live Supabase evidence.

### 2. Current Production ref and open PRs

- Direct Production ref: \`gitops-v0.4-final = 20c0a34ebcead9503d53a93aa54b736aa8acfb3e\`.
- Nine PRs remain open and unmerged:
  - #137: READY FOR REVIEW, exact head \`ce47122c75d52a2cbdd9b52ad0f4ac6447642fa1\`, base is current Production, mergeable. Review list remains empty. This PR contains privileged workflow definitions.
  - #135: DRAFT, exact head \`2aebe9728a7f588d7c62bb2df8281cc35e5a4279\`, base current Production.
  - #136: READY FOR REVIEW, exact head \`712d89fe8acf13d2ea36ad5145063068069d19f6\`, base current Production.
  - #134: DRAFT, exact head \`23fde462cd5c8928a20d98f87f77c8ec01aecd41\`, base current Production.
  - #133: DRAFT, exact head \`e178e3da6c1cee5306adc6b7a4b66dde54a18734\`, base current Production.
  - #128: DRAFT, head \`88195a335992f549f24d45045bf963403b4376c6\`, stale base \`487fd1d24d8cac2180a76102725ef4c5a8e07569\`.
  - #127: DRAFT, head \`90e1572974e8dc57751576e8ae55e98abf78e6bd\`, stale base \`487fd1d24d8cac2180a76102725ef4c5a8e07569\`.
  - #118: DRAFT, head \`f0290f4888474fe2fe6039e99267c49ec4948139\`, stale base \`9bb006b97fd8e07e8ba55d73e32ae1fb8a8d60e0\`; keep paused.
  - #112: DRAFT, head \`f33a0f3a728221ffbe69bd422b462b4aa76e29d0\`, stale base \`b4883ff5f33aa721c42909a2b09a2f2baf8325e8\`, GitHub currently reports not mergeable; keep isolated.
- Review submissions were checked for PRs #137, #135, and #136; all three review lists were empty. In particular, PR #137 has **no independent trusted approval**. No review was fabricated or submitted by the automation.

### 3. Exact-head CI and existing checks — no unnecessary reruns

- Production HEAD \`20c0a34...\`: AI Council CI push run [#46630017701](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46630017701) SUCCESS. Earlier exact-head regression job [#46578461452](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46578461452) recorded **1,063 passed / 3 skipped**; release/closure checks #46578461407, #46578461408 and #46578461500 were also successful.
- PR #137 exact head: push #46637985602 and PR #46637996709 SUCCESS; full suite **1,063 passed / 3 skipped / 0 failed**, release archive/checksum verification passed.
- PR #135 exact head: CI #46617456952 and #46617466487 SUCCESS; mobile #46617466604, voice #46617466461, and isolated RLS #46617466607 SUCCESS; **1,068 passed / 3 skipped**. Dependabot compatibility #46617466614 SKIPPED (not PASS).
- PR #136: push #46615180064 and PR #46615189402 SUCCESS.
- PR #134: push #46581073427 and PR #46581099567 SUCCESS.
- PR #133: push #46579426371 and PR #46579434617 SUCCESS; Dependabot compatibility #46579434673 SKIPPED.
- PR #128 historical head: CI #46478782865 and Supabase Auth live acceptance #46478782851 SUCCESS, but the PR base is stale.
- PR #127 historical head: CI #46463019658 and Auth probe #46463019938 SUCCESS, but the PR base is stale.
- PR #118 historical head: CI #46397056234 and #46397067255 SUCCESS, but keep paused/Draft and stale-base.
- PR #112 historical head: CI #46269204525 and #46269210071, Auth/refresh/RLS/voice/mobile checks SUCCESS, but stale-base and currently not mergeable.
- Production Status Report [#46578565151](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46578565151) workflow completed SUCCESS, while the report's internal status was WARN. It recorded 65 Production-branch CI runs / 0 CI failures and 76 workflow failures across 1,000 repository workflow runs; recent sampled failures included QA/test branches, not the current Production SHA. It recorded zero provider API calls and zero repository mutations.
- No tests were re-run just to refresh timestamps.

### 4. PR #137 controlled-workflow code and documentation review

- Re-read the exact workflow sources on PR #137's branch:
  - \`.github/workflows/controlled-account-acceptance.yml\` blob \`848d3382889713ace17d4664e7cdd288ed183723\`.
  - \`.github/workflows/controlled-production-promotion.yml\` blob \`c741fdb95223873c87a03a4b0a3acd50f75cff33\`.
  - \`docs/CONTROLLED_PRODUCTION_AUTOMATION_2026-12-01.md\` blob \`5a246f8f507072cbf262ada029b3011fbfd4d8d7\`.
- Account workflow currently uses only owner-only manual dispatch and daily schedule; **no push trigger**. The required \`acceptance-readonly\` Environment must permit Production branch only. The account-read job has an owner/schedule latch and uses bounded fixed API paths, response limits, no redirects, allowlisted/sanitized output, and no account write/inference operation.
- Required account permissions are exact and least-privilege:
  - Supabase project token: \`auth_config_read\` and \`data_api_config_read\`.
  - Cloudflare token: Individual Workers Metadata Read-Only for the single canary Worker, Account Analytics Read for the fixed GraphQL Query, and Billing Read for subscriptions/billing history and optional restricted billable usage.
  - Required non-secret variables: Cloudflare 32-hex account ID, exact canary \`workers.dev/health\` URL, and the schedule enable latch.
- Cloudflare GraphQL uses POST transport but fixed GraphQL Query only; it performs no mutation. Analytics omissions/sampling caps and unavailable Alpha usage remain UNVERIFIED. The workflow explicitly does not map Cloudflare Worker version to source commit or claim Streamlit runtime identity.
- Promotion workflow requires owner dispatch, full expected SHA and confirmation phrase, exact-head independent human approval, current Production base, successful required exact-head CI, no pending/failed checks, app-only file scope, a protected Production Environment reviewer and a second verification immediately before normal squash merge. It excludes \`.github/\`, Supabase, Cloudflare, SQL and secret/config changes. It cannot bypass branch protection.
- Neither connected GitHub tools nor the available GitHub actions expose Environment secret/variable/reviewer administration, Ruleset mutation, or direct workflow_dispatch. The Environment endpoint could not be read through the connected fetch surface. No account secrets were configured or accessed, and no privileged workflow was dispatched.
- The PR #137 description contained stale historical statements that conflicted with the final workflow (notably the former push-trigger wording and earlier Cloudflare scope). I replaced the PR description with one concise authoritative current summary; the source head did not change and no CI rerun was needed. PR remains open and unreviewed.

### 5. Fresh Supabase first-party read-only evidence

Observed through the connected Supabase integration on \`2026-12-01\`; SQL remained SELECT/catalog inspection only.

- Project \`ai-council-storage-prod\`: \`ACTIVE_HEALTHY\`, PostgreSQL \`17.11.0.003\`; organization plan \`Free\`; five migrations; latest \`20261110091030\`.
- Advisor snapshot (finding timestamps around \`2026-12-01T13:10:22Z\`): Security **2 WARN**, Performance **2 INFO**, Health **0**.
  - Security: \`authenticated_security_definer_function_executable\` for the public authenticated Worker Admin dispatch SECURITY DEFINER function; \`auth_leaked_password_protection\`.
  - Performance: two unindexed foreign keys on \`private_cloudflare.worker_admin_operators.created_by\` and \`updated_by\`.
- The 14 internal \`private_cloudflare\` functions remain \`SECURITY INVOKER\` with no EXECUTE to PUBLIC/anon/authenticated/service_role. The public dispatch function has fixed search_path and EXECUTE only for authenticated, with user/active-account/operator/allowlist/AAL2 checks; this does not erase the Advisor warning.
- Three private gateway tables have RLS and FORCE RLS. anon/authenticated/service_role have no schema USAGE and no SELECT on those tables. \`pgrst.db_schemas\` returned NULL, not the hosted Data API Exposed Schemas configuration.
- Read-only aggregate operator checks: 1 operator row / 1 enabled; created_by matches user_id; no missing actor links; 1 enabled allowlist row; 0 production-protected allowlist rows; 8 audit rows. No consent-related column exists in these three tables; this is **not** a separate owner-consent record. Operator owner approval remains NOT PROVEN.
- Audit triggers are enabled: append-only BEFORE UPDATE/DELETE on worker_admin_audit, context-setting BEFORE INSERT, operator audit AFTER INSERT/UPDATE, and operator no-delete trigger. No operator/audit write was made.
- Hosted Auth configuration still lacks a Management API read; Supabase's connected project tool exposes project/database operations but not the required Auth/PostgREST Management API settings read. Do not infer hosted Auth from SQL or Advisors.

### 6. Streamlit and Cloudflare — verified limits

- Cloudflare native Workers Builds check [#142407136169](https://github.com/Mamoussa1966/free-chat-app/commit/20c0a34ebcead9503d53a93aa54b736aa8acfb3e/checks) succeeded and emitted a build/version. It does not prove live traffic, health, account plan/billing, Workers AI usage or Observability.
- The repo's current canary README documents GET \`/health\` and expected release \`canary-2026-11-09.2\`, but does not contain the full public \`workers.dev\` URL. The protected account Environment still lacks the exact health URL and tokens; do not invent the hostname or send a guessed request.
- No Cloudflare account-read credential is connected. The latest account-read attempt [#46636894618](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46636894618) failed closed on empty Environment values and sent no account API request.
- Streamlit's deployed process was not queried. Do not open a sleeping app merely to generate evidence. Runtime SHA/start time and current-SHA HOTFIX164.30 closure remain UNVERIFIED / NOT PROVEN. Existing evidence remains dated 2026-11-10 and observes old SHA \`a8011cd7b8747840ea3039af13dbc16e3ceb933b\`.

### 7. Nine gates and release decision

1. Security Advisor warnings: **OPEN / WARN** (two).
2. Leaked-password residual risk: **OWNER DECISION REQUIRED**; no paid upgrade and no written acceptance.
3. Hosted Auth settings: **UNVERIFIED**.
4. Worker Admin operator owner approval: **NOT PROVEN**.
5. Hosted Data API Exposed Schemas: **UNVERIFIED**.
6. GitHub independent review enforcement: **BLOCKED** (Ruleset #25483477 has 0 required approvals; CODEOWNERS and latest-push approval false).
7. Streamlit live runtime identity: **UNVERIFIED**.
8. HOTFIX164.30 current Production closure: **NOT PROVEN**.
9. Cloudflare active account/deployment/usage/health/observability: **PARTIAL / UNVERIFIED**.

**Public Beta remains NO-GO / BLOCKED.** No production source merge/deployment, Supabase Auth/DB/RLS/operator mutation, Cloudflare worker/settings/traffic/billing mutation, provider inference, paid action, or Message/Request/Round/Bridge creation occurred in this pass.

### 8. Automation and continuity

- Engineering daily task: enabled, 09:00 Asia/Riyadh; sole durable baseline and Issue #79 writer.
- Provider review: enabled, 08:00 Asia/Riyadh from 2026-12-02; strictly report-only, no provider calls/inference and no GitHub writes.
- Security/Public Beta review: enabled, 10:00 Asia/Riyadh; strictly read-only/report-only.
- Cloudflare final monitoring tasks remain disabled; do not re-enable without the previously defined free/no-credits access condition.
- Existing three automation prompts currently point to this baseline and Issue #79 checkpoint #7311733527. They must be refreshed after the next authoritative baseline/Issue comment write while preserving their schedules and enabled state.
- ChatGPT internal Memory could not be written through the available session capability. Do not claim an internal Memory update. The authoritative durable sources remain this GitHub baseline, Issue #79, and the scheduled task prompts; at every new session read them in the required order.
- Next safe action: obtain a trusted independent reviewer for exact PR #137 head and owner-configure the two GitHub Environments/Ruleset through GitHub Settings. Then, after bootstrap merge, run the account-read workflow on Production only. Separately obtain a fresh app-generated Streamlit attestation from a naturally active app session and run the existing independent HOTFIX164.30 closure. No guessed credentials or addresses, no fabricated approval, and no automatic NO-GO→GO transition.


---

## SESSION RESUMPTION — 2026-12-01 (second verification pass: protected account-read prerequisites)

This addendum supersedes the prior session's current-status pointers wherever a newer timestamp or exact live read below is available. It records a read-only verification pass and does not authorize or perform production changes.

### 1. Required read order and current identity

- Read this permanent baseline first from evidence branch `evidence/acceptance/20261130-8768e4a-mobile-fix`, at prior commit `fc306f20e20edeab844b18065f8138c39fdbc1cb`, blob `97b61a75e5b9b5117944f32124141185bdca1a74`.
- Read the raw GitHub Issue #79 comments endpoint second and sort by `created_at`. Latest comment at this checkpoint: [#7312299248](https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-7312299248), created `2026-12-01T13:13:50Z`.
- Directly re-read `refs/heads/gitops-v0.4-final`: Production HEAD remains `20c0a34ebcead9503d53a93aa54b736aa8acfb3e`.
- Re-read all nine open PR records, current bases/heads, check-runs and review submissions. This pass does not assume a previously stored SHA remains current.

### 2. Current PR inventory, exact-head checks and reviews

Nine PRs remain open/unmerged:
- #137 READY FOR REVIEW, exact head `ce47122c75d52a2cbdd9b52ad0f4ac6447642fa1`, base current Production `20c0a34...`; privileged `.github/workflows` bootstrap code.
- #136 READY FOR REVIEW, exact head `712d89fe8acf13d2ea36ad5145063068069d19f6`, base current Production.
- #135 DRAFT, exact head `2aebe9728a7f588d7c62bb2df8281cc35e5a4279`, base current Production.
- #134 DRAFT, exact head `23fde462cd5c8928a20d98f87f77c8ec01aecd41`, base current Production.
- #133 DRAFT, exact head `e178e3da6c1cee5306adc6b7a4b66dde54a18734`, base current Production.
- #128 DRAFT, exact head `88195a335992f549f24d45045bf963403b4376c6`, stale base `487fd1d24d8cac2180a76102725ef4c5a8e07569`.
- #127 DRAFT, exact head `90e1572974e8dc57751576e8ae55e98abf78e6bd`, stale base `487fd1d24d8cac2180a76102725ef4c5a8e07569`.
- #118 DRAFT, exact head `f0290f4888474fe2fe6039e99267c49ec4948139`, stale base `9bb006b97fd8e07e8ba55d73e32ae1fb8a8d60e0`.
- #112 DRAFT, exact head `f33a0f3a728221ffbe69bd422b462b4aa76e29d0`, stale base `b4883ff5f33aa721c42909a2b09a2f2baf8325e8`; GitHub reports not mergeable.

Exact-head check reads:
- Production HEAD `20c0a34...`: latest `CI / regression-and-package` check [#46630017701](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46630017701) SUCCESS. Existing exact-head regression/release checks #46578461452, #46578461407, #46578461408 and #46578461500 remain SUCCESS; full regression is recorded as 1,063 passed / 3 skipped. No rerun was triggered for timestamps.
- PR #137 exact head: push/PR CI #46637985602 and #46637996709 SUCCESS; recorded full suite 1,063 passed / 3 skipped; release archive/checksum checks passed.
- PR #136 exact head: #46615180064 and #46615189402 SUCCESS.
- PR #135 exact head: #46617456952 and #46617466487 SUCCESS; browser/mobile #46617466604, voice #46617466461 and isolated RLS #46617466607 SUCCESS; recorded full suite 1,068 passed / 3 skipped. Python compatibility check #46617466614 was SKIPPED, not PASS.
- PR #134 exact-head CI #46581073427 and #46581099567 SUCCESS.
- PR #133 exact-head CI #46579426371 and #46579434617 SUCCESS; Python compatibility check #46579434673 SKIPPED.
- PR #128 historical-base CI #46478772053/#46478782865 SUCCESS, plus Auth and production non-operator denial checks #46478782851 SUCCESS; stale base.
- PR #127 historical-base CI #46462941640/#46463019658 SUCCESS, plus Auth probe #46463019938 SUCCESS; stale base.
- PR #118 historical-base CI #46397056234/#46397067255 SUCCESS; paused/stale base.
- PR #112 historical-base CI and Auth/refresh/RLS/mobile/voice checks #46269204525/#46269210071 and associated jobs SUCCESS; stale base and not mergeable.
- Review submissions: #137, #136, #135, #134, #133, #128, #127 and #112 have no reviews. #118 only has an owner COMMENTED review, not an approval. **PR #137 has no independent trusted reviewer approval.** Do not manufacture a review, self-approve, or treat owner authorization as independent review.

### 3. Active Ruleset and promotion boundary

- Direct read of active repository Ruleset #25483477 confirms required check `CI / regression-and-package` with strict checks, required review-thread resolution, linear history, deletion/non-fast-forward restrictions, and squash-only merge.
- Its pull-request parameters still have `required_approving_review_count=0`, `require_code_owner_review=false`, and `require_last_push_approval=false`. Therefore independent review is not yet enforced by the active ruleset.
- `current_user_can_bypass=never`; no bypass actor is configured.
- Available connected GitHub actions expose no Ruleset write, Environment secret/variable/reviewer administration, or workflow-dispatch operation. Do not use broad admin credentials or an alternate path to bypass protections.
- PR #137 account/promotion workflows were read on their exact head. The account reader is manual-owner/schedule gated, has no push trigger, uses fixed account endpoints and bounded read-only methods, sanitizes public artifacts, and treats unavailable metrics as UNVERIFIED. The promotion workflow requires an independent exact-head approval, current base, successful exact-head CI, no pending/failed checks, app-only change scope, and protected production Environment review before a normal squash merge. PR #137 remains unmerged and cannot be completed safely until the trusted review and owner-side bootstrap prerequisites exist.

### 4. Supabase production — fresh first-party read-only check

- Project `ai-council-storage-prod` (`wzhsilufajemyqtednie`) remains `ACTIVE_HEALTHY`, PostgreSQL `17.11.0.003`; organization plan remains Free.
- Fresh `get_issues(type=all, severity=info)`: Security **2 WARN**, Performance **2 INFO**, Health **0 issues**. Security findings remain:
  1. `auth_leaked_password_protection`: leaked-password protection disabled. Current Supabase documentation lists this feature as Pro+; no upgrade or paid action is allowed.
  2. `authenticated_security_definer_function_executable`: authenticated role can execute the public Worker Admin SECURITY DEFINER RPC.
- Two INFO findings remain unindexed foreign keys on `private_cloudflare.worker_admin_operators.created_by` and `updated_by`.
- Fresh SELECT/catalog-only SQL reconfirmed:
  - `current_setting('pgrst.db_schemas', true)` and `pgrst.db_extra_search_path` both return NULL; this is not the hosted Data API Exposed Schemas setting.
  - `public.cloudflare_worker_admin_dispatch(text,text,jsonb,text,uuid)` is SECURITY DEFINER, owned by postgres, with fixed `search_path=pg_catalog, auth, private_cloudflare`.
  - anon/authenticated/service_role have no USAGE on `private_cloudflare`.
  - Four internal `private_cloudflare` tables have RLS and FORCE RLS; anon/authenticated/service_role have no SELECT privilege. Earlier catalog verification found 14 internal helper routines SECURITY INVOKER without EXECUTE to PUBLIC/anon/authenticated/service_role.
  - These controls help constrain the public dispatch surface but do not suppress or close the Advisor warning. Do not remove its authenticated EXECUTE grant blindly because it is the intended gateway; any redesign needs a separate tested security plan.
- Hosted Auth settings and hosted Data API Exposed Schemas remain **UNVERIFIED** because the connected Supabase project tools do not provide those Management API/Studio configuration reads. Do not infer them from database GUCs or catalog state.
- No DB/Auth/RLS/function/operator write was performed.

### 5. Protected account-read workflow — precise failure reason

- Owner-only/schedule account-read workflow run [#46636894618](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46636894618) was inspected down to the job logs.
- The protected `acceptance-readonly` Environment supplied empty values for all of:
  - `SUPABASE_MGMT_READ_TOKEN`
  - `CLOUDFLARE_READONLY_API_TOKEN`
  - `CLOUDFLARE_ACCOUNT_ID`
  - `CLOUDFLARE_WORKER_HEALTH_URL`
- The workflow stopped with `BLOCKED_OR_FAILED` on `SUPABASE_MGMT_READ_TOKEN`, `CLOUDFLARE_READONLY_API_TOKEN`, and `CLOUDFLARE_ACCOUNT_ID`. The health URL was also empty. The log proves no Supabase or Cloudflare account API request was sent.
- A sanitized fail-closed artifact was uploaded (artifact ID `15483210085`, SHA-256 `71ae2f53bd2c2f7279077d48dc152cccd9023ed8f9d372b00c3bec179dac437a`). This is evidence of safe blocking only, not successful account acceptance.
- **Do not rerun** while those protected values are absent. Do not request/paste tokens in chat, code or issue. The necessary setup is via GitHub Settings by an owner/admin with least-privilege scopes and Production-only Environment branch restrictions:
  - Supabase project-only Management API read scope: `auth_config_read` and `data_api_config_read`.
  - Cloudflare: single-Worker Metadata Read-Only, Account Analytics Read, and Billing Read (plus account ID and the exact known health URL).
  - Store credentials only as restricted `acceptance-readonly` Environment secrets; set non-secret variables there. Do not grant broad Admin or deployment rights to the read-only job.

### 6. Cloudflare and Streamlit evidence boundary

- Native Cloudflare Workers Builds check [#142407136169](https://github.com/Mamoussa1966/free-chat-app/commit/20c0a34ebcead9503d53a93aa54b736aa8acfb3e/checks) remains SUCCESS and records build `cbfdd960-a3d2-4da4-80b0-6c2a8907845e` and version `bc4b8c79-ae58-4438-bc8d-089da544bfc8`. This establishes that a build/version was emitted only; it does not prove active traffic, live health, plan/billing, Workers AI usage, Observability, or version-to-source mapping.
- Production canary README documents GET `/health` and expected release `canary-2026-11-09.2`, but the exact public `workers.dev` hostname is not present in the repository. No guessed health URL was requested.
- Production `wrangler.jsonc` sets source-level `observability.enabled=false`; that is not proof of deployed or account-wide Observability state.
- No Cloudflare account token/API connection is available through the current tool set. Account plan, billing, metered usage, active deployment traffic and live health remain **PARTIAL / UNVERIFIED**.
- Streamlit live process SHA/start time is still **UNVERIFIED**. The current-production HOTFIX164.30 closure is **NOT PROVEN** until a fresh in-app read-only runtime attestation is bound to the exact current Production SHA and passes the independent closure workflow. Do not wake a sleeping app merely to produce a timestamp.

### 7. Current nine Public Beta gates

1. Security Advisor warnings: **OPEN / WARN (2)**.
2. Leaked-password protection: **OWNER DECISION REQUIRED**; Free plan does not provide the Pro+ protection feature; no paid upgrade and no explicit residual-risk acceptance recorded.
3. Hosted Auth configuration: **UNVERIFIED**.
4. Worker Admin operator owner approval/consent: **NOT PROVEN**; operator enrollment is not an independent consent record.
5. Hosted Data API Exposed Schemas: **UNVERIFIED**.
6. GitHub independent review enforcement: **BLOCKED**; Ruleset #25483477 requires 0 approvals and does not require code-owner/latest-push approval.
7. Streamlit live runtime identity: **UNVERIFIED**.
8. HOTFIX164.30 current-Production closure: **NOT PROVEN**.
9. Cloudflare account/deployment/health/usage/Observability: **PARTIAL / UNVERIFIED**.

**PUBLIC BETA = NO-GO / BLOCKED.** Green CI and a successful Worker build do not close runtime, account, or independent-review gates.

### 8. Automation and change accounting

- The three existing task automations were re-peeked after the prior baseline and Issue update; all are enabled with unchanged schedules:
  - Engineering daily 09:00 Asia/Riyadh.
  - Provider review daily 08:00 Asia/Riyadh (next scheduled 2026-12-02).
  - Security/Public Beta review daily 10:00 Asia/Riyadh.
- Engineering remains the sole baseline/Issue #79 writer. Provider and Security remain strictly report-only. Cloudflare final-monitor tasks remain disabled; do not recreate them.
- No production branch/source change, PR merge, deployment, Supabase mutation, Cloudflare account/Worker mutation, provider API call/inference, paid action, secret disclosure, or Message/Request/Round/Bridge write occurred in this pass.
- The only intended durable mutations from this session are this evidence-branch baseline update, a dated Issue #79 checkpoint, and refreshing the three existing task prompts to point to the resulting checkpoint. Do not claim an internal ChatGPT Memory write; that capability is unavailable in this session.

### 9. Mandatory next-session sequence

1. Read this baseline FIRST.
2. Read the raw newest Issue #79 comment SECOND (sort comments by `created_at`; do not rely on stale normalized ordering).
3. Re-fetch `gitops-v0.4-final` HEAD, all open PR heads/bases/reviews, and exact-head CI.
4. Do not merge PR #137 until a trusted independent reviewer approves its exact current head. Do not self-review.
5. Only after owner configures the protected `acceptance-readonly` secrets/variables with least privilege, run the existing account-read workflow from Production; do not rerun while inputs are absent.
6. Obtain Cloudflare live health/account/deployment/usage and Streamlit runtime attestation only with supported, exact first-party data. No guessed hostname and no sleeping-app wake.
7. Reassess all nine gates from evidence; keep Public Beta NO-GO until all pass or an explicit, scoped owner residual-risk decision is documented.



---

## SESSION RESUMPTION — 2026-12-01 (owner-controlled secondary-account review policy)

This addendum supersedes earlier references in this baseline that made an **independent human reviewer** a mandatory condition for continuing the owner-managed project. The repository owner explicitly stated that he is the best-qualified person to review his own project and that he controls a second GitHub account selected as the production Environment reviewer. The review policy is therefore recorded as **owner-controlled two-account approval**, not independent human assurance.

### Owner decision and rationale

- The primary PR author/account is `Mamoussa1966`.
- The repository owner selected a separate GitHub account under his control for the required review and production Environment approval.
- GitHub and the workflow can distinguish GitHub login identities but cannot establish whether two logins belong to the same human.
- The owner accepts responsibility for reviewing the exact candidate and accepts the residual risk of controlling both GitHub accounts. Do not describe this as an independent human review.
- GitHub does not allow the PR author to approve their own PR. A different GitHub login is therefore still needed to satisfy the Ruleset's one-approval and latest-push approval requirements; for the approval to count, the second account must have repository Write or Admin permission. The second account must also be the required reviewer in the protected `production` Environment; keep Prevent self-review enabled so the primary dispatching login cannot approve its own deployment.

### Changes made on PR #137

- PR: [#137](https://github.com/Mamoussa1966/free-chat-app/pull/137), still OPEN / READY FOR REVIEW / UNMERGED.
- Author: `Mamoussa1966`.
- Production base SHA remains `20c0a34ebcead9503d53a93aa54b736aa8acfb3e`.
- Updated PR head: `e2940a8e3a96bf3fbebdbcc99081224a23c446b2`.
- Updated `.github/workflows/controlled-production-promotion.yml` to describe and report approval from a **non-author GitHub user account**, rather than claim an independent human approval. The preflight and pre-merge revalidation still require that approval to be on the exact current 40-character PR head SHA.
- Updated `docs/CONTROLLED_PRODUCTION_AUTOMATION_2026-12-01.md` and PR description to state the owner-controlled two-account model and its limitations.
- The workflow's actual authorization boundary remains: PR open/non-Draft/same-repository/current production base/mergeable; approval by a GitHub User login different from the author, on the exact head; successful exact-head `CI / regression-and-package`; no pending/failed checks; app-only file scope; owner-only dispatch; exact-SHA confirmation; protected `production` Environment; normal squash merge with no bypass; exact post-merge CI.
- PR #137 contains `.github/workflows/` files and is intentionally excluded from the automatic app-only promotion workflow. It must be merged manually through GitHub after account-level approval and exact-head CI are complete.

### Verified Ruleset state after the owner's update

Ruleset #25483477, `AI Council production branch protection`, is active and directly re-read after the owner saved the update:
- `required_approving_review_count=1`.
- `require_last_push_approval=true`.
- `dismiss_stale_reviews_on_push=true`.
- `required_review_thread_resolution=true`.
- Required check `CI / regression-and-package` retained.
- Linear history, squash-only, deletion and non-fast-forward protections retained.
- `current_user_can_bypass=never`; no bypass actors.

### Current exact-head CI and review state

- New exact PR head `e2940a8e3a96bf3fbebdbcc99081224a23c446b2`.
- Push CI [#46693985881](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46693985881): IN_PROGRESS at latest check.
- PR CI [#46694004929](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46694004929): IN_PROGRESS at latest check.
- Supabase Preview check skipped because this PR is not linked to a Supabase preview branch; this is not a CI failure.
- No PR review submission is present yet.
- The second account's exact GitHub username and its repository Write/Admin permission were not independently established in this pass. Verify its permission before relying on its approval.
- No workflow_dispatch, account-read, production merge, deployment, or privileged action was executed.

### Next actions

1. Let exact-head CI on `e2940a8e3a96bf3fbebdbcc99081224a23c446b2` complete and verify success; do not reuse earlier checks from the prior head.
2. Ensure the owner's second GitHub account has Write or Admin permission on the repository.
3. Sign in using that secondary account, review PR #137's **current exact diff**, then submit an **Approve** review on the exact head SHA. Do not approve an older commit.
4. Keep the same secondary account as required reviewer of the `production` Environment; keep Prevent self-review enabled. The primary owner account remains the only authorized dispatcher for the promotion workflow.
5. Because PR #137 modifies `.github/workflows/`, do not use the app-only automated promotion workflow for it. After exact-head CI and the required account-level approval pass, the repository owner may perform the normal squash merge without bypass. Re-read PR state and production ref immediately before merging.
6. Do not run account acceptance until the owner confirms all four protected `acceptance-readonly` inputs are saved. Secret values remain private and must never be copied into chat.
7. Public Beta remains **NO-GO / BLOCKED** until all remaining technical acceptance gates have evidence or the owner records narrowly scoped residual-risk decisions.

This addendum records a governance choice, not proof of independent oversight. Production HEAD was not changed by these changes; no production deployment, Supabase/Cloudflare mutation, provider inference, paid action, or Message/Request/Round/Bridge creation occurred.


### Follow-up verification — exact-head CI complete (2026-12-01 16:42 UTC)

- Latest PR #137 head remains `e2940a8e3a96bf3fbebdbcc99081224a23c446b2`.
- Push CI [#46693985881](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46693985881): **SUCCESS**.
- PR CI [#46694004929](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46694004929): **SUCCESS**.
- PR #137 remains OPEN / READY FOR REVIEW / UNMERGED; no review submission has been recorded.
- The owner-controlled secondary GitHub account must still submit an APPROVE review against the current exact head; confirm it has Write or Admin permission, since GitHub only counts approvals from authorized collaborators.
- Do not dispatch the promotion workflow or merge until that exact-head account approval is present and `production` Environment requirements are configured. The primary account remains the authorized workflow dispatcher; the selected secondary account is the required Environment reviewer with Prevent self-review enabled.
- Production branch remains `20c0a34ebcead9503d53a93aa54b736aa8acfb3e`; no merge or deployment occurred.


---

## SESSION RESUMPTION — 2026-12-01 (single-account owner authorization and PR #137 bootstrap merge)

This section supersedes the prior secondary-account / independent-review prerequisites and older PR #137 status paragraphs. It records the actual one-account owner decision and exact GitHub state. It does **not** claim independent human review or Public Beta readiness.

### 1. Owner governance decision — one GitHub account

- The repository owner stated that only one GitHub account is available and that attempts to register/use another account were unsuccessful.
- The owner rejects blocking project continuity on a separate-person reviewer requirement and accepts responsibility for reviewing and authorizing their own project changes.
- The selected operating model is **owner self-review / self-authorization**, not independent human review and not owner-controlled two-account approval.
- The repository-owner account is `Mamoussa1966`. No second account is present or assumed.
- `Prevent self-review` and the Environment setting requiring a different approver were disabled by the owner for the single-account model.
- Do not describe this model as independent assurance. Preserve the residual risk in reports and release decisions.

### 2. Ruleset #25483477 — live post-save verification

Directly re-read from GitHub after the owner saved the update at approximately 2026-12-01 20:01 Asia/Riyadh:

- `required_approving_review_count=0`.
- `require_last_push_approval=false`.
- `dismiss_stale_reviews_on_push=true`.
- `required_review_thread_resolution=true`.
- Required status check `CI / regression-and-package` retained with strict policy.
- Linear history, squash-only merge, deletion and non-fast-forward protections retained.
- `current_user_can_bypass=never`; no bypass actors.
- The zero-approval configuration is required because GitHub does not permit the author to approve their own PR. It is a conscious one-account owner-authorization model, not a replacement for independent review.

### 3. PR #137 — exact merge record

- PR: [#137](https://github.com/Mamoussa1966/free-chat-app/pull/137), title “Add guarded account acceptance and controlled production promotion”.
- Author: `Mamoussa1966`.
- Final PR head before merge: `2424114fafc33fd6fa90101d65c796938a059256`.
- Base immediately before merge: `gitops-v0.4-final` at `20c0a34ebcead9503d53a93aa54b736aa8acfb3e`.
- Changed files were exactly:
  1. `.github/workflows/controlled-account-acceptance.yml` (read-only account acceptance; no push trigger).
  2. `.github/workflows/controlled-production-promotion.yml` (owner-only manual workflow; exact 40-character SHA, explicit `OWNER-SELF-REVIEW <full SHA>` input, exact-head CI/current-base/file-scope revalidation, normal squash merge without bypass, and exact post-merge CI dispatch).
  3. `docs/CONTROLLED_PRODUCTION_AUTOMATION_2026-12-01.md` (single-account owner self-authorization policy and limitations).
- No application Python, SQL/migration, Supabase configuration, Cloudflare Worker source/settings, provider configuration, or conversation data changed.
- Exact-head checks before merge: Push CI [#46696981855](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46696981855) SUCCESS; PR CI [#46696991908](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46696991908) SUCCESS; Supabase Preview was SKIPPED because no preview branch was linked.
- PR review threads were empty. The PR bootstrap contains `.github/workflows/` changes and is excluded by its own app-only promotion workflow; it was therefore merged by the normal GitHub squash-merge path, not through that workflow.
- GitHub returned `merged=true`; merge commit: `abfaad8b001ce979686db4a9f7d52c7b0b1a0de1`, merged at `2026-12-01T17:04:35Z`.
- Direct re-read of `refs/heads/gitops-v0.4-final` immediately after merge confirmed Production HEAD equals `abfaad8b001ce979686db4a9f7d52c7b0b1a0de1`.
- No branch-protection bypass was used.

### 4. Post-merge checks — do not mark PASS prematurely

At the first post-merge check read, the following exact-merge-SHA runs were **IN_PROGRESS**, not PASS or FAIL:

- AI Council CI [#46698847209](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46698847209).
- HOTFIX164.15 Regression and Final Closure Gate [#46698847093](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46698847093).
- HOTFIX164.16 Bridge Runtime Evidence Closure [#46698847040](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46698847040).
- HOTFIX164.17 Per-Request Bridge Runtime Proof [#46698847096](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46698847096).
- Supabase Preview job/check was also IN_PROGRESS on the merge SHA and is expected to be treated according to its actual final conclusion.

Re-read these exact run IDs and the production ref before making any post-merge status claim. Do not rerun successful checks merely to obtain a newer timestamp.

### 5. Account acceptance and protected Environments

- The owner reported saving the two secrets in `acceptance-readonly`: `SUPABASE_MGMT_READ_TOKEN` and `CLOUDFLARE_READONLY_API_TOKEN`; and the Cloudflare variables `CLOUDFLARE_ACCOUNT_ID` and `CLOUDFLARE_WORKER_HEALTH_URL`.
- Token values were not requested, read, displayed, logged, or committed.
- The connected GitHub tool surface does not expose Environment secret/variable/reviewer administration, so the existence and values of these inputs cannot be independently confirmed from this session.
- The prior account-read run [#46636894618](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46636894618) failed closed on empty Environment inputs and sent no Supabase or Cloudflare account API requests. It is historical blocking evidence only.
- No new account-read `workflow_dispatch` was run in this pass. The available GitHub tools do not expose workflow dispatch. The user must not assume that saving the inputs alone proves that credentials/scopes/health URL work.
- The daily schedule latch `CONTROLLED_ACCOUNT_READS_ENABLED=I_ENABLED_READ_ONLY_ACCOUNT_CHECKS` must remain unset until the first manual read succeeds; only then may the owner deliberately enable the schedule.
- Production Environment variable `PRODUCTION_DEPLOYMENT_ENABLED=I_CONFIGURED_PRODUCTION_REVIEWERS` and its current reviewer/branch restrictions were not independently readable through the connected GitHub tool surface. Do not claim they are verified.
- The one-account promotion workflow's exact-SHA owner attestation is an explicit self-authorization input. It must not be described as independent review.

### 6. Current Public Beta decision and remaining gates

**PUBLIC BETA = NO-GO / BLOCKED.** PR #137 merged only the guarded workflows; it did not close the acceptance gates.

1. Supabase Security Advisor: two warnings remain (Free-plan leaked-password protection disabled; authenticated execution of the monitored SECURITY DEFINER Worker Admin gateway). Two performance INFO findings remain.
2. Leaked-password protection is a Free-plan limitation; no paid upgrade is allowed. Owner residual-risk acceptance is not recorded as a distinct gate decision.
3. Hosted Supabase Auth configuration remains UNVERIFIED until a successful bounded Management API read.
4. Worker Admin operator owner consent remains NOT PROVEN by a distinct owner-consent record.
5. Hosted Data API Exposed Schemas remain UNVERIFIED until a successful Management API read.
6. GitHub governance now allows owner self-authorization with zero required PR approvals; independent human review is **not** present. The owner accepts this governance risk.
7. Streamlit live process SHA/start time remains UNVERIFIED.
8. HOTFIX164.30 deployed-commit closure for the current Production SHA `abfaad8b001ce979686db4a9f7d52c7b0b1a0de1` remains NOT PROVEN until a fresh in-app runtime attestation is bound to this exact SHA and the independent closure workflow passes.
9. Cloudflare active deployment/health, account plan/billing, usage, Observability and exact active-version/source mapping remain PARTIAL / UNVERIFIED.

### 7. No-side-effect accounting

- The merge changed only the two GitHub workflow files and one documentation file.
- No Supabase SQL/DDL/Auth/RLS/Edge Function/secret/operator write was made.
- No Cloudflare Worker source/settings/traffic/billing change was made.
- No provider API request or inference occurred.
- No paid plan, credit, or browser automation service was used.
- No Message/Request/Round/Bridge record was created or changed.
- Post-merge CI/HOTFIX workflows were triggered by the normal GitHub push event and were observed in progress; inspect their actual final states.

### 8. Resume sequence

1. Read this baseline, then the newest Issue #79 comment.
2. Re-read Production HEAD and the four exact post-merge run IDs above, plus any additional checks attached to the exact SHA.
3. Verify whether the account-read workflow can be dispatched from GitHub Actions UI by the owner; do not enable the schedule latch yet. Its first run must be on `gitops-v0.4-final`, use the saved least-privilege values, and report sanitized outcomes only.
4. Verify the production Environment configuration separately; the connected API does not expose those settings.
5. Obtain a fresh Streamlit runtime attestation only from a naturally active session; do not wake a sleeping application solely to manufacture evidence.
6. Reassess all nine gates. Keep Public Beta NO-GO until every gate has independent evidence or an explicit scoped owner decision allowed by policy.



---

## FOLLOW-UP — exact Production merge checks completed (2026-12-01)

This follow-up supersedes the earlier "post-merge checks in progress" statement above.

### Exact merge-SHA checks

Production remains at `abfaad8b001ce979686db4a9f7d52c7b0b1a0de1`. The following runs all completed **SUCCESS** on that exact SHA:

- AI Council CI [#46698847209](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46698847209): SUCCESS. Full pytest suite **1,063 passed / 3 skipped / 0 failed**; both recorded full-suite summaries show that count. Release candidate ZIP integrity check passed. The workflow explicitly recorded `live_deployment_closure_proven=false`; this is an archive/automation-foundation proof, not deployed-runtime closure. Artifact [#15513989590](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46698847209/artifacts/15513989590); candidate ZIP SHA-256 `4e4735c06017993c8b3be09ff23dc772c38dfafa9ae68f1be49f974941803bb4`.
- HOTFIX164.15 Regression and Final Closure Gate [#46698847093](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46698847093): SUCCESS. Full pytest suite **1,063 passed / 3 skipped**; version contract PASS; release ZIP and SHA-256 sidecar created and artifact uploaded. The separate "Publish only after explicit final-closure evidence" job was **SKIPPED**, consistent with current live closure not being proven. Artifact [#15513649724](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46698847093/artifacts/15513649724).
- HOTFIX164.16 Bridge Runtime Evidence Closure [#46698847040](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46698847040): SUCCESS. Full pytest suite **1,063 passed / 3 skipped**; version contract and HOTFIX164.16 scope guards PASS; ZIP/SHA sidecar and artifact upload completed. Artifact [#15514649560](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46698847040/artifacts/15514649560).
- HOTFIX164.17 Per-Request Bridge Runtime Proof [#46698847096](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46698847096): SUCCESS. Full pytest suite **1,063 passed / 3 skipped**; version contract and per-request scope guards PASS; ZIP/SHA sidecar and artifact upload completed. Artifact [#15513889606](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46698847096/artifacts/15513889606).
- Supabase Preview check on the exact merge SHA completed SUCCESS [check #142826831087](https://github.com/Mamoussa1966/free-chat-app/runs/142826831087).
- Cloudflare Workers Builds app check on the exact merge SHA completed SUCCESS [check #142826883893](https://github.com/Mamoussa1966/free-chat-app/runs/142826883893). This proves a build emitted, not active traffic, account billing/usage, live health, or source-version binding.

### Read-only Production Status Report

- [Production Status Report run #46699060599](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46699060599) and its job completed SUCCESS; its **internal report status is WARN**, not PASS.
- The report bound to Production SHA `abfaad8b001ce979686db4a9f7d52c7b0b1a0de1` and recorded `current_commit_ci_status=PASS`, 66 Production CI runs / 0 CI failures in the last 30 days, and 83 workflow failures among the 1,000 recent repository workflow runs sampled.
- Its recent failure sample included earlier account-acceptance attempts on the automation feature branch (including #46636894618), not the current Production merge SHA. The earlier account attempt was confirmed to fail closed on missing Environment inputs and issued no account API request.
- It reported zero provider API calls and zero repository mutations. The sanitized artifact is [#15513154970](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46699060599/artifacts/15513154970).

### Current disposition

- Production HEAD remains `abfaad8b001ce979686db4a9f7d52c7b0b1a0de1`.
- PR #137 is CLOSED/MERGED by squash; no further merge action is required for this bootstrap.
- **HOTFIX164.30 live deployed-commit closure remains NOT PROVEN** for this Production SHA. Candidate packaging and offline regression passing do not substitute for a fresh app-generated runtime attestation plus exact-SHA closure proof.
- No new controlled account acceptance workflow dispatch was performed. The connected GitHub tools still lack a workflow-dispatch operation and cannot inspect protected Environment secrets/variables. The owner reports that the two read-only secrets and Cloudflare account/health variables were saved, but their actual presence/scopes remain unverified until the read-only workflow runs successfully.
- The account-read schedule latch remains intentionally disabled; do not enable it before a successful manual Production-branch run.
- **Public Beta remains NO-GO / BLOCKED**. The remaining gates include Supabase Auth/Exposed Schemas and Advisor residuals, separate Worker Admin owner-consent evidence, Streamlit runtime SHA, current-SHA HOTFIX164.30 closure, Cloudflare active health/traffic/plan/billing/usage/Observability, and the accepted owner self-authorization governance risk.

No Supabase/Cloudflare account write, Worker deployment/config change, provider inference, paid action, or Message/Request/Round/Bridge record creation occurred in these post-merge workflow checks.


---

## FOLLOW-UP — controlled account acceptance run #46701977512 (2026-12-01 17:20 UTC)

### Execution identity

- Owner manually dispatched **AI Council Controlled Account Acceptance (read-only)** on `gitops-v0.4-final`.
- GitHub Actions run [#46701977512](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46701977512): workflow and the single read-only account-evidence job **completed SUCCESS**.
- Exact checked source SHA: `abfaad8b001ce979686db4a9f7d52c7b0b1a0de1`. A fresh branch read after execution confirmed `gitops-v0.4-final` still points to this SHA.
- Sanitized artifact [#15516032299](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46701977512/artifacts/15516032299); archive digest `sha256:ee2952b0ef2b23122d7ea95d7c0b7486d8c21ceb9d6303513bda5b73e1183113`. Embedded report SHA-256: `c301dfa0ec01853ccc50ab73008315aeaf0b06f30e77b4521bbf3820304d14ca`.
- **Important distinction:** workflow/job conclusion SUCCESS; sanitized report's `overall_status=PARTIAL_UNVERIFIED`. A successful Actions job is not full account acceptance.

### Verified read results

- Supabase Auth endpoint HTTP 200 / PASS. Signup is not disabled; email autoconfirm is off. Password minimum is at least 12 characters but not 14. Leaked-password protection is disabled; CAPTCHA is disabled. Lowercase, uppercase, digits and symbols are required. TOTP enrollment and verification are enabled. Password-change reauthentication is not required.
- Supabase PostgREST HTTP 200 / PASS. Two exposed schemas were reported; `public` is exposed, while the private Cloudflare schema is not exposed and is not in the extra search path. Max rows is 1,000. DB pool value was not returned.
- Cloudflare Deployments HTTP 200 / PASS. Latest deployment was present; one serving version carried 100% of reported traffic at query time.
- Cloudflare Worker script settings HTTP 200 / PASS; Logpush reported false. Observability-enabled state was not returned and remains UNVERIFIED.
- Cloudflare subscriptions and billing-history endpoints each returned HTTP 200 / PASS with zero records returned. This is not proof of a Free plan, no future charges, or absence of all billing arrangements.
- Configured Worker health endpoint returned HTTP 200 / PASS; `ok`, service identity and release identity checks matched.
- All account read methods were bounded to GET and a fixed GraphQL query-only POST. No GraphQL mutation, provider inference, database write, Auth/RLS write, Worker deployment/settings write, or raw-log/secret persistence occurred.

### Outstanding / UNVERIFIED

- Cloudflare Workers Analytics returned HTTP 200 but zero adaptive rows and none of the requests/errors/subrequests metrics. This is missing telemetry, not zero usage; full-window request totals are not proven.
- Cloudflare billable-usage endpoint returned HTTP 403. Workers AI usage remains UNVERIFIED; no zero-usage or zero-cost conclusion is permitted.
- Exact active Worker version-to-source-commit mapping was not queried and remains UNVERIFIED.
- Cloudflare Observability-enabled state was not returned.
- Streamlit live process SHA and process start time remain UNVERIFIED; an application runtime attestation is still required.
- Report status is **PARTIAL_UNVERIFIED**, with zero optional failures and four explicit unverified-item groups (Analytics completeness, billable usage/Workers AI, Worker source mapping, Streamlit runtime attestation; Observability is also not returned in script settings).

### Operating decision

- Keep `CONTROLLED_ACCOUNT_READS_ENABLED=I_ENABLED_READ_ONLY_ACCOUNT_CHECKS` **unset**. The first run completed technically, but the report is partial and must not be promoted to full acceptance or used to enable recurring monitoring as a green gate.
- Do not change token scopes or grant write permissions to address HTTP 403 without first confirming the exact official endpoint permission/availability requirement.
- **HOTFIX164.30 deployed-commit closure remains NOT PROVEN; Public Beta remains NO-GO / BLOCKED.** This account-read workflow does not attest the Streamlit runtime or close the deployed-commit gate.
- No application, database, Auth/RLS, Cloudflare Worker, provider, billing, or conversation-state write was performed by this run.


---

## FOLLOW-UP — PR #138 merged: production-only daily account-read automation (2026-12-01 17:33 UTC)

### Repository change and identity

- PR [#138](https://github.com/Mamoussa1966/free-chat-app/pull/138) **MERGED by normal Squash merge**, expected exact head `07b7326a7fd94a633ef9f6cd98e4c37e878fd9e4`; merge commit `6e9edd8be729efdca3e287dc58ac906af64c00e6`.
- Direct branch re-read after merge confirms `gitops-v0.4-final` now equals `6e9edd8be729efdca3e287dc58ac906af64c00e6`.
- Exact PR-head validation: both required `CI / regression-and-package` check runs [#46704285702](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46704285702) and [#46704202137](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46704202137) completed SUCCESS. Supabase Preview was SKIPPED because there is no preview branch; not a failure.
- The PR changed exactly two files: `.github/workflows/controlled-account-acceptance.yml` and `docs/CONTROLLED_PRODUCTION_AUTOMATION_2026-12-01.md` (23 additions / 7 deletions). No application Python, database, Auth/RLS, Cloudflare Worker source/settings, provider configuration, secrets, or conversation data changed.
- No branch-protection bypass was used. This repository has the explicit one-account owner-authorization model (zero required approvals), not independent human review.

### Account-read workflow behavior now active in Production

- The existing daily schedule is now enabled without the obsolete `CONTROLLED_ACCOUNT_READS_ENABLED` latch. The workflow still requires the exact ref `refs/heads/gitops-v0.4-final`; manual dispatch additionally requires actor `Mamoussa1966`.
- The `acceptance-readonly` Environment and existing least-privilege secrets/variables were retained. No token scope was widened and no credential value was read or exposed.
- The fixed Cloudflare Workers Analytics GraphQL query now selects `dimensions { datetime scriptName status }` plus aggregate `requests/errors/subrequests`; no raw rows are persisted.
- Schedule: daily at 10:15 Asia/Riyadh (07:15 UTC). Because PR #138 merged after today's scheduled time, first expected run under this revision is the next scheduled occurrence, 2026-12-02 10:15 Asia/Riyadh. This is scheduled, not yet an observed execution.
- The former schedule variable is no longer used by the workflow. Keep it unset/remove only through a separate environment cleanup review if desired; it is harmless when unused.

### Post-merge CI state at this checkpoint

The following exact merge-SHA runs were created and still IN_PROGRESS at this checkpoint; re-read their final conclusions before describing them as passed:
- AI Council CI #46704569550 — job #142847021340.
- HOTFIX164.15 / Full regression suite and fresh ZIP round-trip #46704569331 — job #142847021001.
- HOTFIX164.16 / Full regression, production core, and ZIP round-trip #46704569377 — job #142847020395.
- HOTFIX164.17 / Release validator, full tests, and ZIP round-trip #46704569366 — job #142847019649.
- Supabase Preview check #142847012793 was IN_PROGRESS at the last observation.

### Explicit limitations and launch status

- Latest account-read report remains run #46701977512, internal status `PARTIAL_UNVERIFIED`; the merged query shape has not yet been rerun. Do not mark Analytics/billable usage/Observability/Worker source mapping solved until a later artifact proves it.
- Cloudflare billable-usage HTTP 403 means Workers AI usage remains UNVERIFIED, not zero. Empty subscriptions/billing records do not prove Free plan or absence of charges. Worker version-to-source mapping remains UNVERIFIED because the endpoint uses a user-owned Workers CI Read credential path; do not grant Edit permission or reuse the account-owned token.
- The app already contains the HOTFIX164.30 runtime attestation generator (real git HEAD + Linux procfs process start time + source bundle SHA). It is emitted only by the live app's read-only HOTFIX164.30 gate. It requires an active Streamlit session and two explicitly selected existing canonical Request IDs; the app deliberately does not auto-select IDs. The separate projection-repair control is mutating and must not be used as part of the read-only audit.
- No current GitHub connector action can dispatch a workflow. Do not claim an immediate post-merge account-read execution. The next daily scheduled run is the automatic production read path.
- **HOTFIX164.30 current-production live closure remains NOT PROVEN. PUBLIC BETA remains NO-GO / BLOCKED.** This PR activates monitoring only; it does not close any of the nine Public Beta gates or attest Streamlit's live runtime.
- This merge caused no provider inference, paid action, Supabase/Cloudflare account mutation, Worker deployment/settings change, or Message/Request/Round/Bridge creation.


---

## FOLLOW-UP — exact merge-SHA regression and deployment checks completed (2026-12-01 17:36 UTC)

Production remains at `6e9edd8be729efdca3e287dc58ac906af64c00e6`.

### Exact merge-SHA validation

All core checks listed below completed SUCCESS on the exact production merge SHA:
- AI Council CI [#46704569550](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46704569550): **SUCCESS**, full suite **1,063 passed / 3 skipped / 0 failed**. Release candidate archive round-trip passed; SHA sidecar verified; artifact [#15516514103](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46704569550/artifacts/15516514103), SHA-256 `ab2836e707ffd1c14a2d6233fa8fe74c850d6718ca136dd98632804cab6c37c8`. CI attestation explicitly says `live_deployment_closure_proven=false`.
- HOTFIX164.15 [#46704569366](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46704569366): **SUCCESS**, full suite **1,063 passed / 3 skipped**; release ZIP and detached SHA sidecar passed. The separate publish-only-after-final-closure job was **SKIPPED** because live closure remains unproven. Artifact [#15516644153](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46704569366/artifacts/15516644153).
- HOTFIX164.16 [#46704569331](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46704569331): **SUCCESS**, full suite **1,063 passed / 3 skipped**, ZIP round-trip and SHA validation passed. Artifact [#15518021882](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46704569331/artifacts/15518021882).
- HOTFIX164.17 [#46704569377](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46704569377): **SUCCESS**, full suite **1,063 passed / 3 skipped**, ZIP round-trip and SHA validation passed. Artifact [#15517966682](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46704569377/artifacts/15517966682).
- Supabase Preview check [#142847415431](https://github.com/Mamoussa1966/free-chat-app/runs/142847415431): **SUCCESS**.
- Cloudflare Workers Builds check [#142847414100](https://github.com/Mamoussa1966/free-chat-app/runs/142847414100): **SUCCESS**; emitted Build ID `053a8276-812d-442b-8ce1-ab99987cf7da`, Version ID `55785667-26c3-4ed0-a36f-0337e86961a2`. This proves build/version emission only; it is not proof of live traffic health, billing, or the version's source commit mapping.

### Current read-only production status job

- Production/workflow status job [#46705041646](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46705041646) was still **IN_PROGRESS** at the time of this update. No artifact/report had been uploaded yet. Re-read its final status later; do not label this report PASS or WARN before its artifact is inspected.

### Live runtime and acceptance disposition

- The scheduled account-read workflow has not yet run on the new merge SHA. Its next expected schedule is 2026-12-02 10:15 Asia/Riyadh. The previous account-read artifact remains #15516032299 / run #46701977512 with `PARTIAL_UNVERIFIED`; do not attribute its data to the new query revision.
- Cloudflare Workers Analytics completeness, billable usage/Workers AI, Observability state, and exact active version-to-source mapping remain UNVERIFIED. The Builds check does not close these gaps.
- Streamlit live process SHA/start time and the fresh HOTFIX164.30 two-Request Bridge closure remain UNVERIFIED / NOT PROVEN. The release-candidate attestation explicitly reports `live_deployment_closure_proven=false`.
- **Public Beta remains NO-GO / BLOCKED.** Do not publish or launch based on CI/build passes. No provider inference, paid action, Supabase or Cloudflare account mutation, Worker deployment/settings write, or conversation Message/Request/Round/Bridge creation occurred in these checks.


---

## FOLLOW-UP — Production Status Report #46705041646 inspected; current gate inventory (2026-12-01 17:36 UTC)

### Production status report

- Read-only Production Status Report [#46705041646](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46705041646) completed SUCCESS, but the artifact's internal `report_status=WARN`. Artifact [#15516269634](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46705041646/artifacts/15516269634), SHA-256 `0565e63d451d570505a6c20614b0252923661d51982e60598933f9bb21bdec1c`.
- It binds directly to Production SHA `6e9edd8be729efdca3e287dc58ac906af64c00e6`; current-commit CI is PASS.
- In the last 30 days: **67/67 Production CI runs succeeded, zero failed**.
- In a sample of 1,000 repository-wide workflow runs from the same period: 632 succeeded, 80 failed, 158 cancelled. The failure sample contains historical feature-branch controlled-account-acceptance attempts (#46636894618, etc.); those occurred on `automation/controlled-production-workflows-20261201`, not Production. The report remains WARN; do not infer production instability from all repository failures or claim all repository workflows are green.
- The report's prior successful HOTFIX164.30 live-closure run is [#46496993439](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46496993439), based on old evidence branch SHA `de7d984c797535ba6978e9369223dfce61f557a5`. The report explicitly says `this_report_proves_current_live_deployment=false`; do not treat that as closure for current Production SHA.

### Current ruleset and open PR inventory

- Ruleset #25483477 is ACTIVE, no bypass actors; required CI `CI / regression-and-package` remains strict; squash-only, linear history, required review-thread resolution, stale-review dismissal, deletion and non-fast-forward protections retained.
- Required PR approvals = 0; latest-push approval = false; code-owner review = false. This is the recorded one-account owner self-authorization model, not independent human review.
- Eight PRs remain open and unmerged; re-fetch exact heads/bases/checks before any action:
  - #136 docs handoff, head `712d89fe8acf13d2ea36ad5145063068069d19f6`, base still `20c0a34...`.
  - #135 free-model dispatch guard (Draft), head `2aebe9728a7f588d7c62bb2df8281cc35e5a4279`, base still `20c0a34...`.
  - #134 Cloudflare gateway docs (Draft), head `23fde462cd5c8928a20d98f87f77c8ec01aecd41`, base still `20c0a34...`.
  - #133 Gemini project/key binding (Draft), head `e178e3da6c1cee5306adc6b7a4b66dde54a18734`, base still `20c0a34...`.
  - #128/#127 Worker Admin non-operator probes (Draft), both base `487fd1d...`.
  - #118 guarded free-tier agent (Draft), base `9bb006b...`.
  - #112 isolated Clerk pilot (Draft), base `b4883ff...`.
- The open PR bases above predate current Production; none was rebased or merged in this pass. No stale PR is treated as merge-ready without current-base review and exact-head checks.

### Final current state

- Production: `6e9edd8be729efdca3e287dc58ac906af64c00e6`.
- Production CI and HOTFIX164.15/16/17 exact-SHA checks PASS, 1,063 passed / 3 skipped. HOTFIX164.15 publish remains SKIPPED because `live_deployment_closure_proven=false`.
- PR #138 merged and enabled the production-ref-guarded daily read-only account workflow (10:15 Asia/Riyadh); next scheduled occurrence is 2026-12-02. No new account-read artifact has run on the merge SHA yet.
- Last account-read report #46701977512 remains PARTIAL_UNVERIFIED. Cloudflare analytics completeness, billable usage/Workers AI, Observability setting, Worker version/source mapping remain UNVERIFIED. Streamlit live SHA/start time remains UNVERIFIED.
- HOTFIX164.30 current-Production closure NOT PROVEN; **Public Beta NO-GO / BLOCKED**.
- No account mutations, database/Auth/RLS changes, Worker deployment/settings changes, provider inference, paid actions, or conversation lifecycle creation occurred.


---

## FOLLOW-UP — exact-head review of all eight open PRs (2026-12-01 17:40 UTC)

Production remains `6e9edd8be729efdca3e287dc58ac906af64c00e6`. All eight open PRs were re-read against their current head SHA; all remain unmerged and all have stale base SHAs.

- **#136** — required CI / regression-and-package PASS on head `712d89fe8acf13d2ea36ad5145063068069d19f6`; Supabase Preview SKIPPED; zero submitted reviews.
- **#135** — required CI PASS; Browser Auth login/encrypted restore/account switching PASS; mobile viewport PASS; Supabase RLS/two-account isolation PASS; voice virtual microphone/audio preview PASS. Python matrix and Supabase Preview SKIPPED; zero submitted reviews.
- **#134** — required CI PASS on head `23fde462cd5c8928a20d98f87f77c8ec01aecd41`; Supabase Preview SKIPPED; zero submitted reviews.
- **#133** — required CI PASS; Python regression matrix and Supabase Preview SKIPPED; zero submitted reviews.
- **#128** — required CI PASS; real Auth sessions/refresh/PostgREST RLS PASS; real production Worker Admin non-operator HTTP denial PASS; boolean gate flag PASS. Python matrix and Supabase Preview SKIPPED; zero submitted reviews.
- **#127** — required CI PASS; real Auth sessions/refresh/PostgREST RLS PASS. Python matrix and Supabase Preview SKIPPED; zero submitted reviews.
- **#118** — Draft, base stale. The PR API still returns head `f0290f4888474ffe2fe6039e99267c49ec4948139`, but the check-runs endpoint returned HTTP 422 “No commit found for SHA”, and querying Actions runs for that head returned no runs. One OWNER COMMENTED review exists on an earlier SHA; no approval. Treat exact-head CI as **UNVERIFIED**, not PASS.
- **#112** — required CI PASS; browser Auth login/encrypted restore/account switching PASS; live Auth refresh/two-account renewal PASS; real Auth sessions/refresh/PostgREST RLS PASS; mobile viewport PASS; voice preview PASS. Python matrix and Supabase Preview SKIPPED; zero submitted reviews.

### Merge / rebase decision

- No PR above was merged, approved, or rebased in this review. Their base SHAs are stale relative to current production: #136/#135/#134/#133 based on `20c0a34...`; #128/#127 on `487fd1d...`; #118 on `9bb006b...`; #112 on `b4883ff...`.
- Green exact-head CI on an old base is not a merge authorization and does not guarantee compatibility with current Production. Before considering any of them, refresh the base, inspect the new diff, and re-run exact-head checks. Preserve each PR's existing draft/review status and task-specific authorization boundaries.
- The current one-account ruleset still has zero approval requirements; an OWNER COMMENTED review is not an approval and owner self-authorization is not independent review.

No PR source, branch head, production source, account setting, or test data was changed in this review.


---

## FOLLOW-UP — PR #139 merged: Cloudflare version/source attestation and Observability read hardening (2026-12-01 17:55 UTC)

### Merge identity and validation

- PR [#139](https://github.com/Mamoussa1966/free-chat-app/pull/139) merged by normal Squash at `2026-12-01T17:55:58Z`; PR head `49cc56b99b8682fb0545b0125b91cd246ad28f44`; merge SHA `127128600a5862bb33856db3e94d0fc6b0b3ecf9`.
- A direct post-merge read confirmed `gitops-v0.4-final` = `127128600a5862bb33856db3e94d0fc6b0b3ecf9`.
- Exact-head CI before merge: both AI Council Push and PR checks succeeded; full suite **1,076 passed / 3 skipped / 0 failed**, up from 1,063 due to 13 new focused tests. Release candidate ZIP round-trip and SHA-256 sidecar passed. Artifact [#15520676239](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46708143059/artifacts/15520676239), SHA-256 `35121c237348ed92fce2eeca5b904321a97db5cfcde36571b0081bf7b09ed31d`. CI attestation continued to report `live_deployment_closure_proven=false`.
- Supabase Preview and Python compatibility matrix were skipped (no Supabase preview branch / matrix not run), not failures.
- Four files changed only: `.github/workflows/controlled-account-acceptance.yml`, `cloudflare_build_attestation.py`, `docs/CONTROLLED_PRODUCTION_AUTOMATION_2026-12-01.md`, and `tests/test_cloudflare_build_attestation.py`. No Worker source/settings/deployment/routes/traffic, Supabase/Auth/RLS, provider config, billing, token, conversation record or production account settings changed.
- PR exact base was the then-current Production SHA `6e9edd8...`; no bypass was used. Owner self-authorization is not independent review.

### Cloudflare Builds source mapping

- The workflow now reads all active version IDs from the latest deployment, capped at Cloudflare's documented maximum of 20. It calls the Get Builds-by-Worker-Version API only when a dedicated optional `CLOUDFLARE_BUILDS_USER_READ_TOKEN` secret exists.
- Critical token boundary: Cloudflare's Builds API guide requires a **user-owned token**; account-owned tokens are rejected as `Invalid token` even when the endpoint's permission is adequate. The existing `CLOUDFLARE_READONLY_API_TOKEN` is never reused for Builds.
- The optional token is intended to have only Worker Metadata Read-Only scoped to the target account/Worker. No Workers CI Write/Edit permission is requested. If the secret is absent, the workflow does not call the endpoint and emits `UNVERIFIED_USER_OWNED_READ_TOKEN_REQUIRED`. If denied or incomplete, it remains UNVERIFIED.
- A `PASS` requires every active version to have a unique valid UUID, a successful build, exact `gitops-v0.4-final` branch + `GITHUB_SHA`, and valid serving traffic percentages totaling 100%. More than 20 versions, invalid/duplicate IDs, missing metadata, non-success builds, branch/SHA mismatch, or incomplete traffic split cannot pass.
- The artifact retains only a redacted summary (traffic percentage, build outcome, public source branch and commit SHA); raw API payload, version IDs, tokens and logs are not persisted.
- Thirteen focused tests cover exact matches, mismatch, missing data, identity/traffic caps, duplicates and redaction.

### Observability configuration read

- Script-settings parsing now recognizes only correctly typed fields and separately records root `observability.enabled`, logs enabled/invocation-logs/persist/sampling rate, traces enabled/persist/sampling rate, and Issues enabled.
- Missing values remain `not_returned` and are recorded as UNVERIFIED, never inferred to be disabled. This is a script-level setting read, not account-wide Observability/Log Explorer entitlement, ingestion volume, or billing proof.

### Post-merge exact SHA checks

At the first post-merge check, all five checks were still queued/in progress on `127128600a5862bb33856db3e94d0fc6b0b3ecf9` and must be re-read before reporting final conclusions:
- AI Council CI #46708872766 / job #142862521030.
- HOTFIX164.16 #46708872713 / job #142862520269.
- HOTFIX164.17 #46708872654 / job #142862519540.
- HOTFIX164.15 #46708872711 / job #142862519406.
- Supabase Preview #142862516831.

The next scheduled read-only account acceptance run remains 2026-12-02 10:15 Asia/Riyadh. This merge occurred after the day's scheduled time; no account-read result from the new version has yet been observed.

### Streamlit runtime identity — unchanged limitation

- Production `main.py` computes a current runtime attestation on the active Streamlit process using actual `git rev-parse HEAD`, Linux `/proc/self/stat` + `/proc/uptime` for process start time, and SHA-256 for the nine-file source bundle.
- The UI shows the actual runtime checkout SHA, source method and process start timestamp/PID, and has a separate **HOTFIX164.30 — Deployed Commit Closure Gate**.
- The closure gate is read-only and requires two explicit, distinct Request IDs already present in the user's active canonical conversation. Defaults are blank; the app deliberately does not select targets automatically. The projection-repair control is a separate mutating action and was not used.
- The connected GitHub/Cloudflare read tools cannot impersonate the user's authenticated Streamlit session. Direct public Streamlit fetch attempts were unavailable from the current read tools; that is an access-tool limitation, not proof the app is down. Runtime SHA/process-start and the fresh two-Request HOTFIX164.30 closure remain **UNVERIFIED / NOT PROVEN**.
- Do not create test Requests/Rounds/Bridges to manufacture this proof. The existing UI-generated report must come from the live application process and two existing canonical IDs.

### Current disposition

- Production HEAD: `127128600a5862bb33856db3e94d0fc6b0b3ecf9`.
- The prior account-read report #46701977512 remains `PARTIAL_UNVERIFIED`; new read-only workflow code has not yet been exercised on the latest merge SHA.
- Cloudflare active build/source mapping, Observability settings, account-wide plan/entitlements, Log Explorer status, billable usage/Workers AI usage remain UNVERIFIED pending future scheduled read and (for Builds API) the optional user-owned read token.
- HOTFIX164.30 live deployment closure remains NOT PROVEN. **Public Beta remains NO-GO / BLOCKED.**
- No paid action, provider inference, Cloudflare/Supabase account mutation, Worker deployment, secret write, or conversation lifecycle write occurred.



## Engineering continuation — PR #139 merged / PR #140 Observability completeness (2026-12-01 18:04 UTC)

### Current production identity
- Directly fetched `gitops-v0.4-final` = `127128600a5862bb33856db3e94d0fc6b0b3ecf9` (merge of PR #139 by normal Squash at 17:55:58 UTC). This supersedes older Production SHA `6e9edd8...` in preceding historical sections.
- Latest exact-Production run #46710214568 completed SUCCESS on the same SHA; job `CI / regression-and-package` completed SUCCESS. The publish job #46710217500 was SKIPPED and Supabase Preview #142867294680 was SKIPPED; these are not production deployment evidence.
- Post-merge checks on this SHA: Workers Builds #142863284592 SUCCESS; HOTFIX164.15 #46708872711 SUCCESS; HOTFIX164.16 #46708872713 SUCCESS; HOTFIX164.17 #46708872654 SUCCESS; Supabase Preview #142862891696 SUCCESS. The publish-only-after-final-closure step was SKIPPED because `live_deployment_closure_proven=false`.
- Production Status Report run #46709282877 completed SUCCESS with internal `report_status=WARN`, artifact #15520760623 (SHA-256 `2006389f7433aa97ba161c4d5ec0b3f72f6cbb7bc6f351068fa7deb86796e0c5`). It binds to current SHA, states current-commit CI PASS, 68/68 Production CI runs succeeded and zero Production CI failures in the prior 30 days; a 1,000-run repository-wide sample includes 75 failures, mostly historical controlled-account workflow failures on a feature branch. The report must remain WARN; do not infer that all repository workflows are green.

### PR #139 — Cloudflare active version to source binding (merged)
- PR #139 merged by ordinary Squash; source head `49cc56b99b8682fb0545b0125b91cd246ad28f44`; merge SHA `127128600a5862bb33856db3e94d0fc6b0b3ecf9`. Normal branch/ruleset path; no bypass.
- Exact PR head suite: 1,076 passed / 3 skipped / 0 failed; release ZIP and detached SHA-256 sidecar verified. Artifact #15520676239, SHA-256 `35121c237348ed92fce2eeca5b904321a97db5cfcde36571b0081bf7b09ed31d`.
- Bounded Builds-by-version GET reads the active deployment's serving version IDs (max 20) then checks each build's success, branch, exact commit, and complete 100% traffic split. The separate optional `CLOUDFLARE_BUILDS_USER_READ_TOKEN` remains distinct from account-owned `CLOUDFLARE_READONLY_API_TOKEN`. Cloudflare Builds API guide requires user-owned identity and account-owned tokens can be rejected: https://developers.cloudflare.com/workers/ci-cd/builds/api-reference/
- Endpoint-specific GET accepts `Workers Metadata Read-Only` and up to 20 version IDs: https://developers.cloudflare.com/api/resources/workers_builds/methods/get_builds_by_version/
- The optional secret's presence/configuration was not independently verified and no successful Builds-by-version account read has yet been observed. Active version/source mapping therefore remains **UNVERIFIED**, despite the GitHub Cloudflare Workers Builds check PASS (build-check success is not account-level source mapping or active traffic proof).

### PR #140 — nested Observability evidence completeness (open Draft)
- PR [#140](https://github.com/Mamoussa1966/free-chat-app/pull/140) is Draft/open/unmerged, base = exact Production SHA `127128600a5862bb33856db3e94d0fc6b0b3ecf9`, head `7375b37c87812d26d3677d18e9fff5024669e696`. Three files changed: workflow projection, pure helper `cloudflare_observability_attestation.py`, and focused tests.
- Two exact-head `CI / regression-and-package` runs (#46709933720 and #46709991446) completed SUCCESS. The inspected complete test log recorded **1,088 passed / 3 skipped / 0 failed** and completed release ZIP/SHA verification. Python compatibility #46709991409 and Supabase Preview #142866521555 were SKIPPED, not failures and not PASS. No submitted PR review exists; do not merge without a final code review and the applicable explicit merge authorization.
- Static review against Cloudflare's current Get Worker Script Settings schema confirms the helper covers root observability, Agents, Issues, Logs, Traces, sampling/persistence, query-string redaction, destinations and trace propagation. Official schema: https://developers.cloudflare.com/api/resources/workers/subresources/scripts/subresources/settings/methods/get/ and https://developers.cloudflare.com/api/typescript/resources/workers/subresources/scripts/subresources/settings/methods/get/
- The helper treats absent/malformed typed values as `not_returned` and raises `UNVERIFIED_INCOMPLETE_OBSERVABILITY_SETTINGS`; nullable sampling rates remain explicit API defaults, null trace propagation policy is represented as not enabled for the account, and destination names are not exported (counts only). This is a static source/CI finding, not a live Cloudflare account read.
- PR #140 is evidence completeness hardening only. It does not establish Cloudflare account plan, subscription, Log Explorer status, account-wide Observability entitlement, billable ingestion/retention, Workers AI usage, or invoice status.

### Scheduled next read and Streamlit boundary
- The production-ref-guarded, read-only account workflow enabled by PR #138 is next expected around 2026-12-02 10:15 Asia/Riyadh. It must be observed as a real run and its artifact inspected before claiming any account read. Since PR #139 is now on Production, the new account read can exercise Builds mapping; it still skips that query if the dedicated user-owned token is unavailable.
- The last actual account read before PR #139 remains #46701977512 with internal `PARTIAL_UNVERIFIED`: Analytics had no metrics, billable usage returned 403, Workers AI usage/Observability and active version/source binding remained UNVERIFIED. Missing rows and 403 do not imply zero usage, Free plan or zero billing.
- Streamlit live process SHA, process start time, source bundle attestation and fresh current-SHA HOTFIX164.30 two-Request closure are **UNVERIFIED / NOT PROVEN**. The app source does implement the read-only report, but GitHub CI and account workflows cannot impersonate an authenticated active Streamlit session. Never wake/restart a sleeping app. The only acceptable app-side evidence is a fresh report from the already active app with two manually selected existing canonical Request IDs. Never fabricate IDs or use the separate mutating Bridge projection-repair action.

### Immediate next engineering sequence
1. Review PR #140's exact head and preserve Draft until code review/merge authorization; it is the current small code-quality follow-up.
2. Inspect the actual scheduled account-read artifact after 2026-12-02 10:15 Asia/Riyadh; verify Cloudflare active version/build/source mapping, nested Observability flags, Analytics completeness, billable usage, Workers AI usage, subscriptions and billing separately. Do not interpret missing metrics or 403 as zero.
3. Obtain a fresh Streamlit process attestation and current-SHA HOTFIX164.30 report only from an already active authenticated session; no message/provider call or projection repair.
4. Reconcile the nine release gates from current evidence. Public Beta remains **NO-GO / BLOCKED** until all gates are independently proven or an explicitly documented residual-risk decision is made.

### Side effects
- PR #139 was merged normally as the already-reviewed bounded read-only implementation. PR #140 remains Draft; no production setting, Worker deployment/traffic, token, secret, billing, Supabase/Auth/RLS, provider, or conversation state was changed by this continuation.
- No provider inference, paid service, paid browser credits, Worker Logs/Traces/Observability activation, app wake/restart, or HOTFIX164.30 projection repair occurred.


---

## FOLLOW-UP — PR #140 merged: Cloudflare Observability schema-faithful evidence (2026-12-01 18:10 UTC)

### Merge identity and validation

- PR [#140](https://github.com/Mamoussa1966/free-chat-app/pull/140) merged normally via Squash at `2026-12-01T18:10:16Z`.
- PR head `4e722a58a7b10531893d13c2727adaf28bd918f4`; merge commit `9dc2e49ca8dd86294a44b579253306dd9fad01bc`.
- Direct post-merge read confirmed `gitops-v0.4-final` equals `9dc2e49ca8dd86294a44b579253306dd9fad01bc`.
- Exact PR-head Push and PR CI both succeeded on the same SHA: full suite **1,092 passed / 3 skipped / 0 failed**, ZIP round-trip and SHA-256 sidecar PASS. The three browser-based tests were intentionally skipped because this CI job does not install Playwright Chromium. PR #140 changed four files: controlled-account workflow, pure Observability summary helper, tests, and docs.
- The first CI attempt #46711140112 had one **test assertion bug** (membership test attempted to hash a dict). That assertion was corrected in the test-only file; the final exact-head run #46711323570 and PR run #46711336680 both passed. No application behavior defect or account mutation was identified.
- Artifact [#15521516434](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46711323570/artifacts/15521516434), digest `sha256:be6e22d51099e8ab58a0c18978e99ed0e25809eb69cca870f7d006f926b5627f`.
- No branch bypass, no Cloudflare account API write, no Worker configuration/deployment/traffic change, no DB/Auth/RLS mutation, no provider call, no billing action, no secret/token scope change, and no conversation lifecycle write.

### Cloudflare Observability schema semantics

- Verified against current Cloudflare Worker Script Settings API schema (official documentation):
  - `observability.enabled` is the required root boolean when the Observability object is present.
  - `agents`, `issues`, `logs`, and `traces` objects are optional.
  - Most nested sampling/persistence/destination/redaction/propagation controls are optional; sampling fields may be nullable. Trace `propagation_policy=null` explicitly means the propagation feature is not enabled for the account.
  - If a `logs` object is returned, its `enabled` and `invocation_logs` booleans are required in the settings schema.
- Helper `cloudflare_observability_attestation.py` now separates:
  - `missing_fields`: missing/malformed required controls or malformed present values; yields `UNVERIFIED_INCOMPLETE_OBSERVABILITY_SETTINGS`.
  - `optional_fields_not_returned`: schema-optional fields omitted/null. These remain `not_returned` or `api_default_not_explicit`; never converted to false.
  - explicit null trace propagation: `not_enabled_for_account`, distinct from an omitted field.
- Destination names remain redacted. Only bounded counts and Cloudflare-vs-other destination counts are stored.
- The account report records both the per-Worker `observability_settings_status` and optional-field paths. This is script-level configuration evidence only; it does not establish account-wide plan, Observability entitlement, Log Explorer subscription, actual ingestion volume, or billing.

Official references:- [Cloudflare Get Worker Script Settings](https://developers.cloudflare.com/api/resources/workers/subresources/scripts/subresources/settings/methods/get/)
- [Cloudflare Workers API TypeScript schema](https://developers.cloudflare.com/api/typescript/resources/workers/subresources/scripts/)

### Post-merge validation at checkpoint

The four post-merge exact-SHA runs had been queued/in progress at initial inspection; re-read final conclusions before further status updates:
- AI Council CI #46711608335 / job #142872315521.
- HOTFIX164.15 #46711608391 / job #142872314085.
- HOTFIX164.16 #46711608199 / job #142872313912.
- HOTFIX164.17 #46711608551 / job #142872315697.
- Supabase Preview #142872307648.

### Current Production / release disposition

- Production SHA: `9dc2e49ca8dd86294a44b579253306dd9fad01bc`.
- Previous exact-head validation on prior SHA `1271286...`: AI Council + HOTFIX164.15/16/17 all SUCCESS with **1,076 passed / 3 skipped**; HOTFIX164.15 publish skipped as `live_deployment_closure_proven=false`.
- Cloudflare official Workers Builds check on the prior SHA `1271286...` was SUCCESS, official app `cloudflare-workers-and-pages` owned by `cloudflare`, Build ID `61745f5e-1c2e-471e-9032-539dd2382cc7`, Version ID `f088fa32-4826-4d66-9332-08d1b541cf66`. This is a useful first-party build attestation bound to that old SHA; the active-deployment version ID still must be compared before claiming live traffic/source binding. Do not claim this proves the new SHA `9dc2e49...`.
- New daily account read remains scheduled 10:15 Asia/Riyadh, next expected 2026-12-02. No new account-read report yet exists for SHA `9dc2e49...`.
- Streamlit live runtime SHA/process start time and fresh HOTFIX164.30 two-Request closure remain **UNVERIFIED / NOT PROVEN**. The audit requires two explicitly selected existing canonical Request IDs; never auto-select or create IDs.
- Cloudflare plan, Observability/Log Explorer entitlements, actual ingestion, billable usage/Workers AI and live source/traffic mapping remain UNVERIFIED until a fresh account read.
- **HOTFIX164.30 live deployment closure remains NOT PROVEN; PUBLIC BETA remains NO-GO / BLOCKED.**



---

## AUTHORITATIVE CONTINUATION — PR #140 merged; Production SHA 9dc2e49 (2026-12-01)

This section is the newest controlling checkpoint and supersedes earlier statements in this file that PR #140 is Draft/unmerged or that Production is still at 127128600a5862bb33856db3e94d0fc6b0b3ecf9.

### Current Production identity

- Repository: `Mamoussa1966/free-chat-app`.
- Protected Production branch: `gitops-v0.4-final`.
- Direct GitHub branch read after merge: `9dc2e49ca8dd86294a44b579253306dd9fad01bc`.
- PR [#140](https://github.com/Mamoussa1966/free-chat-app/pull/140), “fix(cloudflare): fail closed on missing Observability controls”, is CLOSED/MERGED at `2026-12-01T18:10:16Z`.
- PR #140 source head: `4e722a58a7b10531893d13c2727adaf28bd918f4`; merge commit and current Production HEAD: `9dc2e49ca8dd86294a44b579253306dd9fad01bc`. Base was the then-current Production SHA `127128600a5862bb33856db3e94d0fc6b0b3ecf9`.
- PR review-submission endpoint returned zero reviews. CI success is test evidence, not an independent human review. The active ruleset still has zero required approving reviews under the recorded one-account owner model; never describe this as independent review.

### PR #140 exact-head and post-merge validation

- Exact PR-head AI Council CI run [#46711336680](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46711336680): SUCCESS. Full suite: **1,092 passed / 3 skipped / 0 failed**; release candidate ZIP round-trip and integrity checks completed. Dependabot Python Compatibility run #46711336707 was SKIPPED, not PASS.
- Post-merge exact-Production workflows on SHA `9dc2e49ca8dd86294a44b579253306dd9fad01bc`:
  - [AI Council CI #46711608335](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46711608335): SUCCESS.
  - [HOTFIX164.15 #46711608391](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46711608391): SUCCESS; full suite **1,092 passed / 3 skipped**; final publish-only-after-live-closure job SKIPPED.
  - [HOTFIX164.16 #46711608199](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46711608199): SUCCESS; full suite **1,092 passed / 3 skipped**; artifact #15521817169 uploaded.
  - [HOTFIX164.17 #46711608551](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46711608551): SUCCESS; full suite **1,092 passed / 3 skipped**.
- These are source/CI/release-package checks. They do not prove Streamlit Community Cloud deployed this SHA, do not prove Cloudflare Worker traffic runs this SHA, and do not establish HOTFIX164.30 live closure.
- AI Council CI candidate attestation continues to report `live_deployment_closure_proven=false`. Do not publish or claim deployment from these green CI runs.

### Cloudflare Observability code change

- PR #140 adds `cloudflare_observability_attestation.py` and focused regression tests, and replaces ad hoc workflow projection with a typed, privacy-preserving helper.
- It records required/malformed fields separately from schema-optional controls not returned by Cloudflare. Optional fields remain `not_returned` / `api_default_not_explicit`; they are never converted to `false`. Destination names are not exported (counts only).
- If the root Observability object is absent, this acceptance policy keeps per-Worker state UNVERIFIED rather than asserting disabled. If the object is returned, its `enabled` control must be boolean. Optional Agents/Issues/Logs/Traces remain unknown when absent; when Logs is present, its schema-required `enabled` and `invocation_logs` booleans must be present and typed.
- This is a code/static/test improvement, not a Cloudflare account read, entitlement finding or proof that any Observability feature is enabled/disabled. No Workers Logs/Traces/Observability, Logpush, routes, traffic, billing or settings were activated or changed by the PR.
- Official Cloudflare schema: https://developers.cloudflare.com/api/resources/workers/subresources/scripts/subresources/settings/methods/get/ and https://developers.cloudflare.com/api/typescript/resources/workers/subresources/scripts/

### Latest actual Cloudflare account evidence — still pre-merge

- Last captured account read remains run [#46701977512](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46701977512), artifact #15516032299, report timestamp `2026-12-01T17:20:34.863876Z`, source SHA `abfaad8b001ce979686db4a9f7d52c7b0b1a0de1`. It predates PR #139 and PR #140 and must NOT be attributed to current Production SHA.
- Sanitized report SHA-256: `c301dfa0ec01853ccc50ab73008315aeaf0b06f30e77b4521bbf3820304d14ca`; overall status `PARTIAL_UNVERIFIED`.
- What this prior account read did establish at that time: latest Worker deployment endpoint HTTP 200; one serving Worker version carrying 100% traffic; health endpoint HTTP 200 with expected service and release identity; script-settings HTTP 200; subscriptions and billing-history endpoints HTTP 200 but zero rows returned.
- What it did NOT establish: the report returned no Analytics rows and no requests/errors/subrequests metrics (Analytics `PARTIAL_UNVERIFIED`); billable usage returned HTTP 403 (`UNVERIFIED_ALPHA_OR_PERMISSION`); Workers AI usage remained UNVERIFIED; Worker active-version-to-build/source mapping had not yet been queried; root Observability was `not_returned` in the old projection. Empty subscriptions or billing rows do not prove Free plan, no charge, or no invoice.
- Current Production workflow now has the bounded active-version Builds-by-version read. It calls that endpoint only if a separate optional user-owned `CLOUDFLARE_BUILDS_USER_READ_TOKEN` is configured. It never reuses `CLOUDFLARE_READONLY_API_TOKEN`. The read must map every active serving version (maximum 20) to a successful build on exact `gitops-v0.4-final` + current `GITHUB_SHA`, with serving traffic totaling 100%, before source binding can PASS. Presence of the optional secret has not been independently verified; do not claim the new query was exercised.
- The production-ref-guarded read-only account workflow remains scheduled daily at 07:15 UTC / 10:15 Asia/Riyadh. The next expected run is **2026-12-02 10:15 Asia/Riyadh**. Inspect its actual run ID and sanitized artifact; do not infer it ran from the schedule. This continuation did not dispatch or rerun a stale account workflow.
- The connector has no Cloudflare account-read action and GitHub fetch access is GET-only; no secret values are visible or to be copied. No account token, permission, account setting or billable service was modified.

### Current PR inventory — re-read after PR #140 merge

The following remain OPEN/UNMERGED with bases older than Production SHA `9dc2e49ca8dd86294a44b579253306dd9fad01bc`. Exact-head workflow reads returned successes on their old heads, but their CI must be repeated after any rebase/update to current Production. Do not treat green old-base CI as merge readiness.

- #135 Draft; base `20c0a34ebcead9503d53a93aa54b736aa8acfb3e`; head `2aebe9728a7f588d7c62bb2df8281cc35e5a4279`. AI Council CI, mobile browser, voice browser and Supabase RLS runs succeeded; Python compatibility skipped.
- #136 non-Draft; base `20c0a34ebcead9503d53a93aa54b736aa8acfb3e`; head `712d89fe8acf13d2ea36ad5145063068069d19f6`. AI Council CI succeeded.
- #134 Draft; base `20c0a34ebcead9503d53a93aa54b736aa8acfb3e`; head `23fde462cd5c8928a20d98f87f77c8ec01aecd41`. AI Council CI succeeded.
- #133 Draft; base `20c0a34ebcead9503d53a93aa54b736aa8acfb3e`; head `e178e3da6c1cee5306adc6b7a4b66dde54a18734`. AI Council CI succeeded; Python compatibility skipped.
- #128 Draft; base `487fd1d24d8cac2180a76102725ef4c5a8e07569`; head `88195a335992f549f24d45045bf963403b4376c6`. AI Council CI and production Auth/PostgREST non-operator denial succeeded; Python compatibility skipped.
- #127 Draft; base `487fd1d24d8cac2180a76102725ef4c5a8e07569`; head `90e1572974e8dc57751576e8ae55e98abf78e6bd`. AI Council CI and isolated Auth/PostgREST checks succeeded; Python compatibility skipped.
- #118 Draft; base `9bb006b97fd8e07e8ba55d73e32ae1fb8a8d60e0`; head `f0290f4888474fe2fe6039e99267c49ec4948139`. The available run listing returns a CI success record but exact-head commit/check metadata has historically been inconsistent; do not upgrade the gate without a direct check-run proof.
- #112 Draft; base `b4883ff5f33aa721c42909a2b09a2f2baf8325e8`; head `f33a0f3a728221ffbe69bd422b462b4aa76e29d0`. AI Council CI, Auth, RLS, mobile and voice runs succeeded; Python compatibility skipped. This remains a superseded isolated Clerk pilot; do not merge or delete its test artifacts.

No listed PR was rebased, changed, approved or merged in this continuation. No PR #140 review submissions were returned; do not claim independent review.

### Streamlit runtime identity and HOTFIX164.30 — unchanged blocker

- Runtime SHA, actual Streamlit process start timestamp/PID, nine-file source-bundle SHA and fresh HOTFIX164.30 closure on current Production SHA remain **UNVERIFIED / NOT PROVEN**.
- Existing source generates these values from the active Streamlit process using actual Git HEAD and Linux process metadata. The HOTFIX164.30 gate is read-only and requires two explicit, distinct Request IDs already in the user's canonical history. The app UI session is authenticated and cannot be impersonated by GitHub/Cloudflare GET connectors.
- Never wake/restart a sleeping app, manufacture an attestation, invent IDs, create Message/Request/Round/Bridge records, send a message/provider call, or use the separate mutating Bridge projection-repair control.
- Previous successful HOTFIX164.30 closure on old source/evidence SHA is historical and does not close this new Production SHA.

### Nine Public Beta gates — current disposition

1. Security Advisor: still a monitored authenticated SECURITY DEFINER gateway warning; inspect exact current advisor output before treating it as changed.
2. Leaked-password protection: residual limitation on Free plan; no paid upgrade. Record owner's risk disposition separately; do not infer the protection can be enabled on Free.
3. Hosted Auth settings: not fully verifiable via supported project-scoped read action; no inference from source code.
4. Worker Admin operator owner-approval: active operator record exists historically, but separate owner-consent/identity binding remains NOT PROVEN. Do not modify operator enrollment.
5. Hosted Data API exposed schemas: remains UNVERIFIED; missing PostgREST setting from the available SQL interface does not prove actual hosted settings.
6. GitHub independent review: one-account owner model; zero required approval count is not independent human review. Keep code protections, do not weaken them.
7. Streamlit live runtime SHA/process start/source bundle: UNVERIFIED.
8. HOTFIX164.30 current-Production deployed-commit closure with two existing canonical Requests: NOT PROVEN.
9. Cloudflare active Worker/source/traffic, plan/entitlement, Observability/Log Explorer, Analytics completeness, billable/Workers AI usage, subscriptions/invoices: PARTIAL/UNVERIFIED as detailed above.

**Public Beta remains NO-GO / BLOCKED.** CI success, source merge, one Worker version serving 100%, a successful health response, or empty billing rows cannot substitute for all nine gates.

### Side effects and resumption order

- This continuation changed no Production source beyond the previously merged PR #140; no Cloudflare/Supabase/Auth/RLS/DB/secret/token/Worker setting/traffic/deployment/billing change, no provider inference, and no conversation lifecycle record was created.
- At the next engineering session: read this permanent baseline first; then fetch Issue #79 and its newest comment; then directly fetch current Production branch SHA, all open PR exact heads/bases/reviews/checks, and any new scheduled account-read artifact. Do not trust any static SHA or date in historical text.
- Engineering is the sole writer of this baseline and Issue #79. Provider/security automation results are report-only. The daily engineering automation should be updated to this current Production SHA and constraints, while retaining its existing Asia/Riyadh daily schedule.


---

## CORRECTION — direct exact-head check-run verification for open PR #118 (2026-12-01)

The preceding inventory's caution about inconsistent check metadata is superseded by a direct GitHub check-runs GET made against PR #118's exact head SHA `f0290f4888474fe2fe6039e99267c49ec4948139`.

- AI Council CI / regression-and-package run [#46397056234](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46397056234): SUCCESS.
- A later exact-head AI Council CI run [#46397067255](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46397067255): SUCCESS.
- Dependabot Python Compatibility [#46397067253](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46397067253): SKIPPED.
- Supabase Preview: SKIPPED.
- Submitted PR review inventory: one OWNER COMMENTED review dated 2026-11-30T10:00:05Z; no APPROVED review. COMMENTED is not approval.
- PR #118 remains Draft/OPEN/UNMERGED and based on stale SHA `9bb006b97fd8e07e8ba55d73e32ae1fb8a8d60e0`, which is an ancestor older than current Production `9dc2e49ca8dd86294a44b579253306dd9fad01bc`. Its CI success does not prove compatibility after rebase and does not authorize merge.

No PR branch or source was changed. The open PR inventory and no-stale-base-merge rule remain in force.


---

## FOLLOW-UP — PR #141 merged: no-extra-token Cloudflare active Version/source binding (2026-12-01 18:19 UTC)

### Merge identity and checks before merge

- PR [#141](https://github.com/Mamoussa1966/free-chat-app/pull/141) merged normally via Squash at `2026-12-01T18:19:39Z`.
- PR head `788c5363f4373e5d779f0623134ae1d6ad4fcbc4`; merge SHA `f055100b5d8dc07f0e5c50e8a809c9b39fcd6b22`.
- Direct Production ref read after merge confirmed `gitops-v0.4-final` = `f055100b5d8dc07f0e5c50e8a809c9b39fcd6b22`.
- Exact PR-head Push run [#46712991075](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46712991075) and PR run [#46713137563](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46713137563) both completed SUCCESS: **1,111 passed / 3 skipped / 0 failed**, ZIP round-trip and SHA-256 sidecar PASS. The three skipped items were the existing browser tests in the non-Playwright regression job. Supabase Preview was skipped because no preview branch exists.
- PR #141 changed exactly four files: `.github/workflows/controlled-account-acceptance.yml`, `cloudflare_build_attestation.py`, `tests/test_cloudflare_build_check_attestation.py`, and `docs/CONTROLLED_PRODUCTION_AUTOMATION_2026-12-01.md`.
- No Cloudflare Builds API, new Cloudflare credential, token scope change, Cloudflare setting/deployment/traffic mutation, Supabase/Auth/RLS change, provider inference, billing action or conversation lifecycle write occurred.
- Ruleset bypass was not used; this is owner single-account authorization, not independent human review.

### Active Cloudflare source binding in Production

- The former `CLOUDFLARE_BUILDS_USER_READ_TOKEN` / Cloudflare Builds API path has been removed from the active workflow. The workflow now uses GitHub's built-in `GITHUB_TOKEN` with only the additional `checks: read` repository permission and calls the Check Runs endpoint for the **exact current `GITHUB_SHA`**.
- The checker accepts only a completed/success run named `Workers Builds: ai-council-cloudflare-canary`, from official GitHub App `cloudflare-workers-and-pages` owned by `cloudflare`, on the exact same SHA.
- It validates that both the Script and Build dashboard URLs carry the exact configured Cloudflare account ID and exact Worker name, Build ID in the URL equals the check's `external_id`, and a valid Version ID is present.
- Every active Cloudflare deployment Version ID must match one of those exact-SHA Cloudflare build checks. All Version IDs must be unique and all deployment traffic percentages must be numeric and sum to 100%. A mismatch yields MISMATCH; missing/malformed/incomplete data, too many versions/checks, or no successful exact-SHA check yields UNVERIFIED.
- Public artifact output is allowlisted: aggregate counts, traffic percentages, source SHA and branch context only. Build IDs, Version IDs, raw check summaries and tokens are not exported.
- A prior first-party example of the Cloudflare check on SHA `9dc2e49...` emitted Version ID `d661d1f7-5b29-428b-b0ac-929898993088`, but this is not proof of the active deployment. The new scheduled read must compare the active Cloudflare deployment Version ID to that build check before mapping is PASS.

### Post-merge validation status at this checkpoint

The following exact merge-SHA jobs had started and were **IN_PROGRESS** at the last poll; their final conclusions must be re-read:
- AI Council CI #46713421074 / job #142878862865.
- HOTFIX164.16 #46713421073 / job #142878862502.
- HOTFIX164.17 #46713421076 / job #142878863117.
- HOTFIX164.15 #46713421008 / job #142878862241.
- Supabase Preview check #142878855309 was also IN_PROGRESS.

The pre-merge exact-head full suite is 1,111 passed / 3 skipped. Do not claim post-merge PASS until all four jobs complete. HOTFIX164.15 publish must remain SKIPPED unless its independent live-closure gate is proven.

### Streamlit and release disposition

- Production HEAD: `f055100b5d8dc07f0e5c50e8a809c9b39fcd6b22`.
- The account-read workflow is daily at 10:15 Asia/Riyadh, exact Production-ref guarded, and still read-only. No new scheduled account-read artifact has yet been observed on SHA `f055100...`; the next scheduled occurrence after the 2026-12-01 merge is 2026-12-02 10:15 Asia/Riyadh.
- Streamlit runtime SHA/process start time and the fresh HOTFIX164.30 two-existing-Request closure remain **UNVERIFIED / NOT PROVEN**. Live runtime proof must come from the active Streamlit process, not from Cloudflare/GitHub source metadata.
- Cloudflare account plan, Observability/Log Explorer entitlements, ingestion totals, billable usage/Workers AI remain UNVERIFIED. PR141 closes only the method for correlating active Worker Versions to the current Git commit once the next account read runs.
- **HOTFIX164.30 current-Production live closure remains NOT PROVEN; PUBLIC BETA remains NO-GO / BLOCKED.**



---

## FOLLOW-UP — PR #141 post-merge exact-SHA checks and Cloudflare Build completed (2026-12-01 18:21 UTC)

### Exact Production SHA

- Production `gitops-v0.4-final` is `f055100b5d8dc07f0e5c50e8a809c9b39fcd6b22`; direct branch read and PR #141 merge record match exactly.
- PR #141 [merged normally via Squash](https://github.com/Mamoussa1966/free-chat-app/pull/141), merge SHA `f055100...`.

### Post-merge tests — all PASS

All four post-merge full validation jobs completed SUCCESS on the exact current Production SHA:
- AI Council CI [#46713421074](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46713421074): **1,111 passed / 3 skipped / 0 failed**; release candidate ZIP round-trip and SHA-256 sidecar PASS. Artifact [#15522433112](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46713421074/artifacts/15522433112), digest `sha256:8b620dead4c65bafe2eb1bf0433219f7d54226e8273b9a7cc9d43061551f7457`.
- HOTFIX164.15 [#46713421008](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46713421008): SUCCESS, **1,111 passed / 3 skipped**; artifact [#15522903277](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46713421008/artifacts/15522903277). Its separate publish job [#142879420547](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46713421008/job/142879420547) remains **SKIPPED** because the live-closure gate is not proven.
- HOTFIX164.16 [#46713421073](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46713421073): SUCCESS, **1,111 passed / 3 skipped**.
- HOTFIX164.17 [#46713421076](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46713421076): SUCCESS, **1,111 passed / 3 skipped**.
- Supabase Preview [#142879236442](https://github.com/Mamoussa1966/free-chat-app/runs/142879236442): SUCCESS.

### Cloudflare exact-commit build check

- Cloudflare Workers Builds check [#142880087993](https://github.com/Mamoussa1966/free-chat-app/runs/142880087993) completed SUCCESS on exact SHA `f055100...`.
- GitHub App identity verified: `cloudflare-workers-and-pages`, owner `cloudflare`.
- Build ID `5fd505ea-212c-4755-a14a-8bd40d453824`; Version ID `cf7ec155-3cf5-4e10-8146-f45364ff0cb8`; Worker `ai-council-cloudflare-canary`; Cloudflare account link matches the configured account identity.
- **Important:** this is a first-party build/version attestation for SHA `f055100...`. It does **not yet prove** that the active Cloudflare Deployment currently routes traffic to Version `cf7ec155...`; the next account-read workflow must compare its live deployment list with this check's Version ID and traffic split.
- No Cloudflare Builds API, extra Cloudflare secret/token, or new Cloudflare write permission is used. Source binding runs via GitHub `checks: read` on the exact commit.

### Production Status Report

- Read-only Production Status Report [#46713622611](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46713622611) completed SUCCESS; artifact [#15521489754](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46713622611/artifacts/15521489754), digest `sha256:88aec1b645b53ae26642b9f6d99ea677f1e3f63e05796acc5789af6387767bfe`.
- Internal `report_status=WARN`, bound to exact SHA `f055100...`; current commit CI PASS.
- Last 30 days: **70/70 Production CI runs succeeded, zero production CI failures/cancellations**.
- Repository-wide sample of 1,000 workflow runs: 646 succeeded, 76 failed, 148 cancelled. This includes prior intermediate/feature branch workflow failures; it is not a Production CI failure count.
- The report records prior HOTFIX164.30 closure run #46496993439 on old SHA `de7d984...` and explicitly says it does not prove the current live deployment.

### Account read / Streamlit runtime still outstanding

- Daily read-only account acceptance is scheduled for **2026-12-02 10:15 Asia/Riyadh** (workflow cron `15 7 * * *` UTC) and is restricted to exact `gitops-v0.4-final`. No post-PR141 account-read artifact has run yet.
- The next account read will compare active Cloudflare Deployment Version IDs and percentages against check run #142880087993; only all-version exact match + 100% traffic sum can produce source mapping PASS. Otherwise it stays UNVERIFIED/MISMATCH.
- Cloudflare account plan, Observability/Log Explorer entitlements, actual ingestion, billable usage and Workers AI usage remain UNVERIFIED.
- Streamlit live process SHA/start time and fresh HOTFIX164.30 two-existing-Request closure remain **UNVERIFIED / NOT PROVEN**. The UI audit is read-only but requires two explicit existing canonical Request IDs; never auto-select or create them. Its projection-repair control is separate and must not be used.
- **HOTFIX164.30 current-Production live closure remains NOT PROVEN; PUBLIC BETA remains NO-GO / BLOCKED.**



---

## IMMEDIATE CONTINUATION — live Cloudflare/Streamlit evidence attempt (2026-12-01)

### Exact Production and Cloudflare GitHub Build proof

- Re-read of protected `gitops-v0.4-final`: `f055100b5d8dc07f0e5c50e8a809c9b39fcd6b22`; PR #141 is merged at this exact SHA.
- GitHub Check Runs endpoint for this exact commit returned `Workers Builds: ai-council-cloudflare-canary`: completed SUCCESS, head SHA exactly `f055100b5d8dc07f0e5c50e8a809c9b39fcd6b22`, App `cloudflare-workers-and-pages` owned by `cloudflare`, Build ID `5fd505ea-212c-4755-a14a-8bd40d453824`, Version ID `cf7ec155-3cf5-4e10-8146-f45364ff0cb8`, exact account and Worker dashboard links. Check run: [#142880087993](https://github.com/Mamoussa1966/free-chat-app/runs/142880087993).
- This is valid build/source evidence for current Production SHA. It is **not yet evidence that the active Cloudflare deployment currently serves that Version ID**; that requires the account-read workflow's deployment API response and version-to-check correlation.

### Attempt to obtain a fresh Cloudflare account report immediately

- Current account workflow: `.github/workflows/controlled-account-acceptance.yml`; Workflow ID `436857046`; it supports `workflow_dispatch` and the daily cron `15 7 * * *` (10:15 Asia/Riyadh). Its job is restricted to `refs/heads/gitops-v0.4-final`; a manual run additionally requires actor `Mamoussa1966`. Permissions are `contents:read`, `actions:read`, `checks:read`; the script performs allowlisted Cloudflare GETs and one fixed GraphQL query-only POST. No mutations are allowed.
- The only existing account-read run currently visible is [#46701977512](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46701977512), event `workflow_dispatch`, but it ran on stale source SHA `abfaad8b001ce979686db4a9f7d52c7b0b1a0de1` at `2026-12-01T17:20:26Z`; it predates PR #139/#140/#141 and cannot prove current Production.
- Its exact sanitized artifact #15516032299, created `2026-12-01T17:20:34.863876Z`, SHA-256 `c301dfa0ec01853ccc50ab73008315aeaf0b06f30e77b4521bbf3820304d14ca`, reports:
  - Deployment list HTTP 200; latest deployment present; one serving version; 100% traffic.
  - Script settings HTTP 200, but old parser returned Observability `not_returned`; do not infer disabled.
  - Worker health HTTP 200; `ok`, service identity and release identity all matched.
  - Analytics HTTP 200 but 0 rows; requests/errors/subrequests metrics all absent; `PARTIAL_UNVERIFIED`.
  - Billable usage HTTP 403; Workers AI usage UNVERIFIED.
  - Subscriptions and billing history HTTP 200 but zero records; not evidence of Free plan, no bill or no charge.
  - Overall `PARTIAL_UNVERIFIED`.
- The connected GitHub tools in this execution expose GET-only `fetch` for GitHub API reads, and no workflow-dispatch action. The existing successful stale run cannot safely be rerun as a substitute: it would retain its old source SHA and its successful job is not eligible for the failed/cancelled-job rerun path. No new current-SHA account-read run has been created. Do not claim it ran.
- Do not bypass the actor/ref guard, modify Production solely to manufacture a trigger, broaden tokens, reuse a token, or change the workflow's safety boundary to work around this connector limitation. The next valid report must be a genuine `workflow_dispatch` by repository owner on `gitops-v0.4-final`, or the next scheduled Production run, then be validated by its `source_sha`, `run_id`, `created_at_utc` and artifact digest.

### Streamlit runtime and HOTFIX164.30 source contract

- Direct public page retrieval of the Streamlit app was inaccessible from the current read interface; it is not evidence that the app is down. GitHub cannot impersonate the authenticated active Streamlit session.
- Read-only source inspection on current Production confirms:
  - Runtime report calls `build_runtime_deployment_attestation()`, which uses actual local `git rev-parse HEAD` when available, Linux `/proc/self/stat` + `/proc/uptime` for actual process start time, and nine-file source SHA-256 bundle.
  - `HOTFIX16420_DEFAULT_TARGET_REQUEST_IDS = ("", "")`; target defaults are explicitly blank.
  - The page shows existing canonical Request IDs for manual selection only. It does not auto-select candidates.
  - Read-only form submit label is `🔎 تدقيق معرّف/معرّفي الطلب الصريحين`.
  - Downloaded live report filename is `HOTFIX164.30_DEPLOYMENT_BRIDGE_EVIDENCE.json`.
  - The separate `🛠️ إصلاح إسقاط Bridge من الدليل القانوني الموجود فقط` control is mutating and must not be pressed for closure.
- Streamlit runtime SHA/PID/process-start/source-bundle and HOTFIX164.30 closure on `f055100...` remain **UNVERIFIED / NOT PROVEN** until the fresh report is generated inside the already-authenticated active app session and independently checked against this exact Production SHA. No synthetic Request/Round/Bridge was created; no provider was called; no projection repair occurred.

### Current disposition and next precise actions

- Current source build evidence: PASS for `f055100...`; active deployment/source/traffic mapping: UNVERIFIED pending a current account-read artifact.
- Current live Streamlit attestation and HOTFIX164.30 closure: NOT PROVEN.
- Public Beta: **NO-GO / BLOCKED**.
- Immediate account execution remains constrained by the available integration: no workflow_dispatch action is exposed. A valid owner-triggered production workflow run is the only immediate path without changing repository security policy. For the Streamlit evidence, the authenticated app must generate and download its own report; source/CI artifacts cannot substitute for process evidence.
- No Cloudflare/Supabase/Worker/Auth/RLS/DB/Secrets/token/billing change, no production source mutation, no model inference, and no conversation lifecycle write occurred in this attempt.


---

## FOLLOW-UP — immediate-run limitation and daily engineering prompt hardened (2026-12-01)

- Daily Engineering automation `Automation_47dfcab693cc819181915f7498af1219` was successfully updated at `2026-12-01T18:28:09Z`; it remains enabled with next run `2026-12-02T09:00:00+03:00`. Its final prompt section now records the exact Production SHA `f055100b5d8dc07f0e5c50e8a809c9b39fcd6b22`, current Cloudflare Build check evidence, stale account run #46701977512, the account workflow's owner/ref guard, and the absence of a workflow-dispatch action in this GitHub integration. It explicitly forbids rerunning the stale successful account job, bypassing guardrails, or manufacturing a Production trigger.
- The automation now directs future runs to use an actual owner-triggered `workflow_dispatch` on `gitops-v0.4-final` only when an invocation capability is present; otherwise to report the connector limitation accurately and inspect only real scheduled artifacts. Streamlit proof remains restricted to the authenticated live app's read-only audit/export; no synthetic Request/Round/Bridge or projection repair.
- This changes only the saved automation instructions, not repository source, the workflow schedule, GitHub Actions secrets, Cloudflare settings, Worker traffic, Streamlit runtime, or any account.
- Latest supporting Issue #79 continuation: [comment #7320987317](https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-7320987317).


---

## AUTHORITATIVE ADDENDUM — current Production HOTFIX164.30 report, Cloudflare boundary, and security read (2026-12-01)

This addendum supersedes only the earlier gate-7 and gate-8 status text for the exact Production SHA below. Historical evidence and historical blockers are retained. It does not close Cloudflare account/plan/usage or the overall Public Beta decision.

### Production identity and exact-head CI — re-read 2026-12-01

- Protected Production ref: `gitops-v0.4-final`.
- Direct GitHub ref read: `f055100b5d8dc07f0e5c50e8a809c9b39fcd6b22`.
- The branch remained at that SHA after the fresh application report was independently checked.
- All eight open PRs were re-read; their bases are stale relative to current Production. None was rebased, approved, merged, or otherwise changed.
- The four exact-Production validation runs are already complete and must not be repeated absent a relevant change/regression:
  - [AI Council CI #46713421074](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46713421074) — SUCCESS; 1,111 passed / 3 skipped / 0 failed; release ZIP round-trip and detached SHA-256 passed.
  - [HOTFIX164.15 #46713421008](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46713421008) — validation SUCCESS; 1,111 passed / 3 skipped; its distinct publish-only-after-closure job #142879420547 is SKIPPED (not executed).
  - [HOTFIX164.16 #46713421073](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46713421073) — SUCCESS; 1,111 passed / 3 skipped.
  - [HOTFIX164.17 #46713421076](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46713421076) — SUCCESS; 1,111 passed / 3 skipped.
  - Supabase Preview check #142879236442 — SUCCESS.
- Exact-SHA Cloudflare build check [#142880087993](https://github.com/Mamoussa1966/free-chat-app/runs/142880087993) — SUCCESS on `f055100...`, official Cloudflare GitHub App identity `cloudflare-workers-and-pages` (owner `cloudflare`), Worker `ai-council-cloudflare-canary`, Build ID `5fd505ea-212c-4755-a14a-8bd40d453824`, Version ID `cf7ec155-3cf5-4e10-8146-f45364ff0cb8`. This is source-build attestation only; it is NOT evidence that current active traffic is serving that Version ID.

### Fresh Streamlit live runtime evidence — gate 7 PASS

- Application-owned, authenticated, read-only report generated at `2026-12-01T18:31:18+00:00`.
- `deployment_attestation.observed_git_commit_sha` = `f055100b5d8dc07f0e5c50e8a809c9b39fcd6b22`, source `git_rev_parse_HEAD`.
- Runtime process PID = `291`; Linux procfs process start time = `2026-11-30T19:30:27.607Z`; process uptime at attestation = `82850` seconds.
- Exact nine-file source bundle was complete, with no missing files. Bundle SHA-256: `b57f633cbe383dfd5d3c24fa61bbe2036a254083c32b6facfd5adea7dd9c4d7d`.
- Each of the nine source-file SHA-256 entries in the report was independently fetched from `gitops-v0.4-final` and matched byte-for-byte after SHA-256 recomputation.
- Read-only flags: provider API calls 0; raw payload/secrets exported false; new Requests/Rounds/Bridges 0; provider execution 0; cascade execution 0.
- Result: **Public Beta gate 7 — PASS** for this exact Production SHA/report. This is application process evidence, not merely source/CI evidence.

### Independent HOTFIX164.30 closure — gate 8 PASS, with execution-mode qualification

- The independent gate script from exact Production source was run locally against the fresh app-exported report and the release candidate ZIP retrieved from exact-Production CI artifact #15522433112 (run #46713421074).
- Result JSON: `HOTFIX164.30_INDEPENDENT_CLOSURE_RESULT.json`; generated `2026-12-01T18:42:15+00:00`.
- `status=PASS`, `live_final_closure_proven=true`, `targeted_scope_status=PASS`, `historical_scope_status=PASS`, `production_head_binding_status=PASS`, `deployment_commit_binding_method=EXACT_GIT_COMMIT_AND_SOURCE_BUNDLE`, `target_request_count=2`, and `errors=[]`.
- Evidence SHA-256: `d60a7c3cf73e3fdf56dfa689d864ca67d8038d020dd08fd3609b335daca1f571`.
- Release manifest SHA-256: `dd36ee8b60f164c055ba9c8ddaa41e0e48d95524a6b74829f723c5e1b0b4fa2e`.
- Release archive SHA-256: `00d5f4a02e60a48f2764f9a2941fb9aa999166b1d50075a38a99de05bea9a4a3`.
- Two explicitly selected, already-existing canonical Request IDs both passed: `025b74c0d0e044ac9a54cb56d4bd85f8` and `947c8cd69e0c4349892423af4751a426`. Each has the required artifacts, strict Bridge evidence, request/round/response binding, prepared-body integrity, nine-phase runtime sequence, and no identity leak. Bridge hashes are distinct.
- Complete canonical history remains 16 Messages / 16 Requests / 16 Rounds; execution starts = 31 with the independent event count consistent. Audit history hash and read-only state remained stable.
- Two non-target historic records remain individually `NOT_PROVEN`, explicitly and without being promoted to PASS: `58f1dba1a5164b8caa12eb00be111b4c` and `6758325c035a492680030ed83a6368a7`, each missing historical `EXECUTED_MODELS` and `CASCADE_SUMMARIES`. The gate verified that these are exactly scoped, identity-consistent non-target historical blockers; they do not invalidate the two explicitly targeted closure rows.
- **Execution-mode qualification:** this independent gate result was produced locally by running the exact current-Production verifier with the exact-Production CI artifact and fresh app report. The GitHub Actions `workflow_dispatch` wrapper was not invoked and no new GitHub closure workflow run is claimed. Existing CI runs were not repeated. This status is sufficient for the independent verifier's result but must not be described as a new Actions run.

### Cloudflare account, active deployment, plan and usage — gate 9 remains PARTIAL / UNVERIFIED

- The only actual account-read artifact still available is old run [#46701977512](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46701977512), artifact #15516032299, source SHA `abfaad8b001ce979686db4a9f7d52c7b0b1a0de1`; it predates current Production and cannot be used to assert current deployment/plan/usage.
- That stale read had deployment HTTP 200 and one serving version at 100%, health HTTP 200 with identity match, settings HTTP 200, Analytics with no returned rows/metrics, billable usage HTTP 403, Workers AI UNVERIFIED, and empty subscription/billing-history rows. These are historical observations only. Missing/403/empty is not zero use, Free plan, or no charge.
- Current source now correlates every active serving Version ID with Cloudflare's official successful GitHub build check on exact Production SHA, and validates account/Worker/Build ID, unique versions and traffic total. However, no current-SHA account-read artifact has yet executed this correlation. Build check #142880087993 alone is not active traffic evidence.
- Cloudflare script-settings/Observability is typed and privacy preserving. Optional missing fields remain `not_returned`; absent root Observability is not false/disabled. No logging or Observability service was enabled.
- Account subscription and billing history reads are designed to report rate-plan IDs, prices, amounts due and unpaid states in sanitized form, but the previous empty rows are not a plan/charge attestation. Billable usage endpoint is Alpha/restricted and previously 403; Workers AI consumption remains UNVERIFIED. No broader token scopes were requested or configured.
- The workflow is exact Production-ref guarded and scheduled daily for 07:15 UTC / 10:15 Asia/Riyadh. The next genuine scheduled account run is expected **2026-12-02 10:15 Asia/Riyadh**. Inspect actual run ID, source SHA and artifact digest; do not infer execution from schedule. The current GitHub connector offers GET-only API reads and does not expose workflow dispatch; do not bypass the guard or manufacture a Production commit.
- No Cloudflare, Worker, traffic, billing, credential, token, environment or Supabase setting was changed in this continuation.

### Fresh Supabase Security Advisor and Worker Admin review — read-only

- Current Security Advisor returned two warnings:
  1. `auth_leaked_password_protection`: leaked-password protection disabled (Free-plan residual limitation).
  2. `authenticated_security_definer_function_executable`: authenticated users can execute `public.cloudflare_worker_admin_dispatch(text,text,jsonb,text,uuid)`.
- Read-only database inspection confirmed the dispatch function is `SECURITY DEFINER`, owned by `postgres`, has a pinned `search_path=pg_catalog, auth, private_cloudflare`, allows `authenticated` but not `anon`, and checks the current authenticated non-anonymous, non-deleted, non-banned user; operator enrollment; allowed action; AAL2 for non-list actions; and bounded per-operation payload/confirmation rules. It records denials in the restricted audit table. This inspection is a control review, not a waiver of the Security Advisor warning.
- The `private_cloudflare.worker_admin_operators` table has RLS enabled and only a `postgres` ALL policy/grants. Aggregate-only query: 1 operator row, 1 enabled, 1 allowed deploy, 1 allowed inspect, 1 row has `created_by=user_id`, 0 missing creator, 0 self-updater. No user IDs or emails were exported.
- The operator table has no owner-approval/consent field. `created_by=user_id` is not independent owner approval or a binding to the GitHub account owner. Operator owner-consent gate remains **NOT PROVEN**. No enrollment, database, policy, function, or Auth change was made.
- Security Advisor remains OPEN; no warning was suppressed.

### Nine Public Beta gates — corrected current state

1. Security Advisor warning / SECURITY DEFINER review: **OPEN — warning persists; code guard reviewed read-only, no risk waiver recorded**.
2. Leaked-password protection: **OPEN — disabled on Free plan; residual risk not yet explicitly accepted**.
3. Hosted Auth settings: **UNVERIFIED — awaiting genuine current-SHA scoped account read**.
4. Worker Admin operator owner-consent / identity binding: **NOT PROVEN — only postgres may manage enrollment; no explicit owner-approval record or identity binding found**.
5. Hosted Data API exposed schemas: **UNVERIFIED — awaiting current scoped PostgREST configuration read**.
6. Independent GitHub review: **NOT SATISFIED — one-account owner model; no independent human approval. Existing branch protection retained**.
7. Streamlit live runtime SHA/PID/process start/source bundle: **PASS** for report at 2026-12-01 18:31:18 UTC and Production SHA `f055100...`.
8. HOTFIX164.30 current-Production two-existing-Request deployed-commit closure: **PASS** from independent local gate; no new GitHub Actions closure run was invoked.
9. Cloudflare active Worker/source/traffic/plan/Observability/Analytics/billable usage/Workers AI/subscriptions/invoices: **PARTIAL / UNVERIFIED** pending a genuine current-SHA account report and documented plan/usage visibility.

**Overall release disposition: PUBLIC BETA = NO-GO / BLOCKED.** Gates 7 and 8 are now closed; the other gates listed as open/unverified must not be silently promoted. No source code, Production setting, Worker, route, traffic split, Auth/RLS/DB, secret, token, billing state, conversation lifecycle entity, or provider was changed. No successful CI or browser/handset test was rerun.

### Re-entry rule for the next engineering session

Read this baseline first, then the newest Issue #79 comment, then directly re-fetch Production HEAD, all open PR exact heads/bases/reviews/checks, and the newest actual scheduled Cloudflare account-read run/artifact. Do not repeat completed tests. The immediate unresolved engineering evidence is the real Cloudflare account report on `f055100...`; Streamlit runtime evidence and HOTFIX164.30 closure on this SHA are no longer outstanding. Engineering remains the sole writer of this baseline and Issue #79; Provider and Security automations remain report-only.


---

## SECURITY REVIEW SUPPLEMENT — private Worker-admin schema is not directly executable by API roles (2026-12-01)

A second strictly read-only privilege inspection was performed after the first SECURITY DEFINER review:

- Schema `private_cloudflare`: `anon_has_usage=false`; `authenticated_has_usage=false`.
- Schema contains 14 functions; 0 are SECURITY DEFINER; 0 are executable by `anon`; 0 are executable by `authenticated`; 0 authenticated-executable SECURITY DEFINER helpers.
- This supports the intended boundary: PostgREST-visible public gateway is the only observed authenticated entrypoint; internal helper routines in `private_cloudflare` are not directly exposed to either API role.
- This reduces the risk surface of the public `SECURITY DEFINER` gateway but does **not** clear the current Supabase Security Advisor warning. The public gateway remains executable by authenticated users and must remain reviewed, monitored and fail-closed. No policy/function/grant/schema change was made.
- Combined with the prior check: `anon` cannot execute the gateway; authenticated caller identity is validated, operator enrollment/action allowlisted, AAL2 required for non-list actions, and helper schema usage is denied to API roles. This is a control assessment, not a waiver or formal risk acceptance.


---

## CURRENT GOVERNANCE / POSTGREST CONFIG READ — 2026-12-01

- Direct GitHub read of active repository Ruleset `25483477` confirms: enforcement active; no bypass actors; production refs include the default branch and `refs/heads/gitops-v0.4-final`; required status check `CI / regression-and-package` is strict; deletion, non-fast-forward and non-linear history are prohibited; squash is the only merge method; review-thread resolution is required; stale reviews are dismissed.
- The ruleset explicitly has `required_approving_review_count=0` and `require_last_push_approval=false`. With the single-owner account model, this is not independent human review and gate 6 remains **NOT SATISFIED**. No ruleset change was made.
- A second read-only SQL check of current Postgres session settings returned `NULL` for `pgrst.db_schemas`, `pgrst.db_extra_search_path`, `pgrst.db_max_rows`, `pgrst.db_pre_request`, and `pgrst.server_port`. This interface does not expose the hosted PostgREST runtime configuration through these settings; it does not prove the hosted exposed-schema allowlist. Gate 5 remains **UNVERIFIED** pending the protected account-read workflow's Management API `/postgrest` read on the exact current Production SHA.
- No branch protection, PostgREST, database, Auth or other production configuration was changed.


---

## SUPABASE ALL-ADVISOR READ — low-severity performance findings (2026-12-01)

- Production Supabase `get_issues(type=all, severity=info)` completed security, performance and health checks.
- It returned the same two OPEN security warnings already recorded above: leaked-password protection disabled and authenticated execution of the SECURITY DEFINER Worker Admin gateway.
- It additionally returned two INFO-level unindexed foreign-key findings on `private_cloudflare.worker_admin_operators`: `created_by` and `updated_by` reference constraints lack covering indexes.
- This table currently has one row. The index observations are a low-priority scale/performance item, not an observed availability or integrity failure. No index/migration was added or applied; preserve schema stability until a measured workload or migration plan justifies it.
- No health-category issue was returned. The advisor read made no database writes.


---

## DAILY ENGINEERING CONTINUATION — 2026-12-02 06:46 UTC (09:46 Asia/Riyadh)

### Re-entry identity and durable evidence
- Read this evidence-only baseline first, then Issue #79 body and all 104 comments. The latest comment before this continuation was [#7322282844](https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-7322282844).
- Evidence branch: `evidence/acceptance/20261201-f055100-live-streamlit-cloudflare`; its direct branch commit was `7d32d8108d6bd63373cf9d37889c36ae4d7aad50`. The fetched baseline blob was `eeb93dae1bf3feaadf9a1625c6c6b535ebd3fec9`.
- Direct protected Production branch read: `gitops-v0.4-final = f055100b5d8dc07f0e5c50e8a809c9b39fcd6b22`. No Production ref changed during this continuation.

### Production release and exact-SHA evidence
- PR [#141](https://github.com/Mamoussa1966/free-chat-app/pull/141) is merged (2026-12-01 18:19:39Z); merge SHA is the current Production HEAD `f055100b5d8dc07f0e5c50e8a809c9b39fcd6b22`.
- Exact merge-SHA post-merge workflows were re-fetched and each completed SUCCESS on `f055100...`:
  - [AI Council CI #46713421074](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46713421074)
  - [HOTFIX164.15 #46713421008](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46713421008)
  - [HOTFIX164.16 #46713421073](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46713421073)
  - [HOTFIX164.17 #46713421076](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46713421076)
  - Each exact-SHA core suite: **1,111 passed / 3 skipped / 0 failed**; ZIP round-trip and detached SHA-256 checks passed. The HOTFIX164.15 publish-only-after-live-closure job [#142879420547](https://github.com/Mamoussa1966/free-chat-app/runs/142879420547) is SKIPPED, not a release/publish PASS.
  - Supabase Preview [#142879236442](https://github.com/Mamoussa1966/free-chat-app/runs/142879236442) completed SUCCESS.
- Cloudflare's official Workers Builds check [#142880087993](https://github.com/Mamoussa1966/free-chat-app/runs/142880087993) is SUCCESS for exact source SHA `f055100...`, Worker `ai-council-cloudflare-canary`, Build ID `5fd505ea-212c-4755-a14a-8bd40d453824`, Version ID `cf7ec155-3cf5-4e10-8146-f45364ff0cb8`. This is source-build evidence only; it does not prove that active traffic serves this version.

### Current open PR inventory — exact heads re-fetched
All eight open PRs below are based on older Production SHAs than `f055100...`. No PR was rebased, edited, approved, merged, or closed in this continuation. Review endpoints returned no unresolved review threads; no independent approval was recorded. CI counts are from logs for the exact listed head SHA, not current Production.

| PR | State / mergeability | Base SHA → exact head SHA | Exact-head CI evidence |
|---|---|---|---|
| [#135](https://github.com/Mamoussa1966/free-chat-app/pull/135) | OPEN / Draft / mergeable | `20c0a34ebcead9503d53a93aa54b736aa8acfb3e` → `2aebe9728a7f588d7c62bb2df8281cc35e5a4279` | [#46617466487](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46617466487): 1,068 passed / 3 skipped; browser, Auth, voice and 37 local RLS tests PASS; Python compatibility and Supabase Preview SKIPPED |
| [#136](https://github.com/Mamoussa1966/free-chat-app/pull/136) | OPEN / Ready for Review / mergeable | `20c0a34ebcead9503d53a93aa54b736aa8acfb3e` → `712d89fe8acf13d2ea36ad5145063068069d19f6` | [#46615189402](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46615189402): 1,063 passed / 3 skipped |
| [#134](https://github.com/Mamoussa1966/free-chat-app/pull/134) | OPEN / Draft / mergeable | `20c0a34ebcead9503d53a93aa54b736aa8acfb3e` → `23fde462cd5c8928a20d98f87f77c8ec01aecd41` | [#46581099567](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46581099567): 1,063 passed / 3 skipped |
| [#133](https://github.com/Mamoussa1966/free-chat-app/pull/133) | OPEN / Draft / mergeable | `20c0a34ebcead9503d53a93aa54b736aa8acfb3e` → `e178e3da6c1cee5306adc6b7a4b66dde54a18734` | [#46579434617](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46579434617): 1,067 passed / 3 skipped; Python compatibility SKIPPED |
| [#128](https://github.com/Mamoussa1966/free-chat-app/pull/128) | OPEN / Draft / mergeable | `487fd1d24d8cac2180a76102725ef4c5a8e07569` → `88195a335992f549f24d45045bf963403b4376c6` | [#46478782865](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46478782865): 1,062 passed / 3 skipped; historical production Auth/PostgREST denial workflow [#46478782851](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46478782851) SUCCESS |
| [#127](https://github.com/Mamoussa1966/free-chat-app/pull/127) | OPEN / Draft / mergeable | `487fd1d24d8cac2180a76102725ef4c5a8e07569` → `90e1572974e8dc57751576e8ae55e98abf78e6bd` | [#46463019658](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46463019658): 1,062 passed / 3 skipped; isolated Supabase Auth/PostgREST run [#46463019938](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46463019938) SUCCESS |
| [#118](https://github.com/Mamoussa1966/free-chat-app/pull/118) | OPEN / Draft / mergeable; only COMMENTED self-review, no approval | `9bb006b97fd8e07e8ba55d73e32ae1fb8a8d60e0` → `f0290f4888474fe2fe6039e99267c49ec4948139` | [#46397067255](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46397067255): 1,032 passed / 3 skipped; Python compatibility SKIPPED; Gemini agent remains paused |
| [#112](https://github.com/Mamoussa1966/free-chat-app/pull/112) | OPEN / Draft / **not mergeable**; superseded Clerk pilot | `b4883ff5f33aa721c42909a2b09a2f2baf8325e8` → `f33a0f3a728221ffbe69bd422b462b4aa76e29d0` | [#46269210071](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46269210071): 1,064 passed / 3 skipped; Auth, refresh, RLS, mobile and voice runs PASS; Python compatibility SKIPPED |

- PR #135 is the existing zero-cost dispatch revalidation proposal; its live submission path opts into an application-owned allowlist snapshot, but the PR remains Draft and is not in Production. Do not duplicate it or rebase it automatically.
- PR #133 binds the Gemini confirmation to project ID and API-key fingerprint; this is an operator assertion, not proof of account billing state. Do not enable Gemini.
- PR #112 remains test-only and superseded by native Supabase Auth. Do not merge it or delete its test artifacts.
- Dependabot PRs #85 (Streamlit 1.67.0), #86 (upload-artifact 7.0.2) and #87 (Supabase CLI 3.2.0) are CLOSED / UNMERGED. PR #110 is merged. PR #114 is CLOSED / UNMERGED and its own comment says it was superseded by merged PR [#116](https://github.com/Mamoussa1966/free-chat-app/pull/116), merged at `e75f787f106dea41129d052451e97d5ee93bbf8b`. No action was taken on these historical PRs.

### Streamlit runtime and HOTFIX164.30
- Current-SHA application-owned read-only report at `2026-12-01T18:31:18Z` bound `git_rev_parse_HEAD` exactly to `f055100...`; process PID 291; process start `2026-11-30T19:30:27.607Z`; nine-file source bundle complete; bundle SHA-256 `b57f633cbe383dfd5d3c24fa61bbe2036a254083c32b6facfd5adea7dd9c4d7d`. Each of the nine source hashes matched current Production files. Provider calls, cascade execution, raw prompt/secret export and new Request/Round/Bridge creation were all zero/false. **Gate 7 PASS**.
- Independent exact-source verifier at `2026-12-01T18:42:15Z` returned `status=PASS`, `live_final_closure_proven=true`, `targeted_scope_status=PASS`, `historical_scope_status=PASS`, `production_head_binding_status=PASS`, two explicit pre-existing Request targets, and no errors. **Gate 8 PASS**. This was a local verifier execution against the exact Production source, exact-Production CI release artifact and fresh app report; it was not a new GitHub Actions workflow_dispatch.
- Canonical history: 16 Messages / 16 Requests / 16 Rounds; execution starts 31; counters and history hash stable. The two explicitly selected existing Requests `025b74c0d0e044ac9a54cb56d4bd85f8` and `947c8cd69e0c4349892423af4751a426` passed. Two non-target historical Requests remain individually NOT_PROVEN for missing historical `EXECUTED_MODELS` and `CASCADE_SUMMARIES`; they were not promoted to PASS.
- No synthetic lifecycle records, provider calls, Bridge repair, or Production writes occurred.

### Round persistence, mobile and backup
- PR #110 remains merged at `b4883ff5f33aa721c42909a2b09a2f2baf8325e8`; its durable Round checkpoints are ancestors of current Production. Migration `20261110091030` remains applied; terminal-state monotonicity and canonical hash checks were previously verified. No Production SQL update or persistence write was made.
- Physical Android Chrome evidence remains a historical PASS on SHA `8768e4abcfc133717ff7fe423e05485de8e0bd17`: live character counter, 20,000-character boundary, attempted 20,001st character rejection, multiline composer, audit panels collapsed by default and no horizontal overflow. Since then, the only post-8768 application-source change found in `main.py` was merged PR #130's sidebar history caption adding a short conversation ID; it did not modify the composer or audit-panel code. No new physical handset session was run against `f055100...`; do not label this a new current-SHA handset run.
- Encrypted backup/restore roundtrip remains historical PASS [#42460521449](https://github.com/Mamoussa1966/free-chat-app/actions/runs/42460521449); encrypted off-site Dropbox copy remains recorded. No backup file was opened, copied or restored.

### Supabase Production/Test — fresh read-only metadata and security checks
- Production project `wzhsilufajemyqtednie` and Test project `pidcepvwsezdrlhxqksg` both report ACTIVE_HEALTHY, Postgres 17.11.0.003, region ap-south-1.
- Production migrations returned five applied versions, including gateway migration `20261109133151_cloudflare_worker_authenticated_gateway` and terminal lifecycle migration `20261110091030_enforce_terminal_request_round_lifecycle`. The earlier requested filename `20261109100000_cloudflare_worker_authenticated_gateway.sql` is now a 100%-similarity rename; the current repository path is `supabase/migrations/20261109133151_cloudflare_worker_authenticated_gateway.sql`.
- `public.council_conversations` has RLS and FORCE RLS enabled. Its SELECT/INSERT/UPDATE/DELETE policies scope `owner_id` to `auth.uid()`; no conversation rows or contents were read.
- Full Production Advisor read completed: 2 Security WARN, 2 Performance INFO, 0 Health findings. Security warnings remain `auth_leaked_password_protection` and `authenticated_security_definer_function_executable`. INFO findings are missing covering indexes for `created_by` and `updated_by` foreign keys on `private_cloudflare.worker_admin_operators`. No index, migration or database write occurred.
- Current read-only function metadata: `public.cloudflare_worker_admin_dispatch` is SECURITY DEFINER, owned by postgres, pinned `search_path=pg_catalog, auth, private_cloudflare`, EXECUTE false for anon and true for authenticated. `private_cloudflare` schema USAGE is false for anon/authenticated; its 14 internal helper functions include zero SECURITY DEFINER and zero EXECUTE grants to anon/authenticated.
- Operator table has RLS and FORCE RLS; aggregate-only read returned one row and one enabled row, and no owner-approval columns. `created_by=user_id` does not establish independent owner consent. Owner-approval/identity binding remains NOT PROVEN.
- Historical non-operator denial proof remains valid as historical evidence: real authenticated test identity, `/auth/v1/user` verification, PostgREST RPC denial with `operator_not_enrolled`, and audit status 403 in [run #46478782851](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46478782851). No new JWT was created, no gateway was called, and no operator enrollment was changed.

### Cloudflare account-read artifact — actual latest run inspected
- Latest actual account-read run available at this report time: [#46701977512](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46701977512), event `workflow_dispatch`, created `2026-12-01T17:20:26Z`, source SHA `abfaad8b001ce979686db4a9f7d52c7b0b1a0de1` (not current Production). Artifact [#15516032299](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46701977512/artifacts/15516032299), created `2026-12-01T17:20:39Z`, digest `sha256:ee2952b0ef2b23122d7ea95d7c0b7486d8c21ceb9d6303513bda5b73e1183113`; report `created_at_utc=2026-12-01T17:20:34.863876+00:00`, report SHA-256 `c301dfa0ec01853ccc50ab73008315aeaf0b06f30e77b4521bbf3820304d14ca`.
- Stale-run observations only: deployment HTTP 200, one serving version at 100%, health HTTP 200 with service/release identity match; script settings HTTP 200 with `logpush=false` but Observability fields not returned; Analytics HTTP 200 with zero returned rows and requests/errors/subrequests omitted; billable usage HTTP 403; Workers AI usage UNVERIFIED; subscriptions and billing-history endpoints HTTP 200 with zero rows. Empty rows/403/not_returned do not prove zero traffic, zero use, Free plan, or no billing.
- This pre-PR139/140/141 run did not perform active-version-to-current-source mapping. The current workflow code now correlates every active version to Cloudflare's official successful GitHub Workers Builds check on exact Production SHA, but that correlation has not yet been exercised by a fresh current-SHA account artifact.
- The daily account-read workflow is scheduled for 07:15 UTC / 10:15 Asia/Riyadh. At 06:46 UTC this day's scheduled execution had not yet occurred. The available GitHub integration is GET-only for workflow runs and exposes no safe workflow-dispatch action; no guard was bypassed and no dummy Production commit was created.

### Hosted Auth / exposed-schema last-observed values
- The stale account artifact above returned Auth HTTP 200 / status PASS at its own observation time: signup enabled, email autoconfirm disabled, minimum password at least 12 characters, not at least 14, leaked-password protection disabled, CAPTCHA disabled, TOTP enrollment/verification enabled. It returned PostgREST HTTP 200 / status PASS: two exposed schemas, `public` exposed, `private_cloudflare` not exposed and not in extra search path, max rows 1000. These are last-observed values for source SHA `abfaad8...`, not a current `f055100...` account attestation. Current hosted Auth and Data API exposed-schema gates remain UNVERIFIED.
- Supabase's current official documentation states leaked-password protection is available on Pro and above; no paid upgrade is proposed. The built-in Auth email service sends only to organization team-member addresses and is currently limited to two messages per hour; it is not suitable for Public Beta. Confirm Email must remain enabled. No SMTP/Auth setting was changed and no signup/confirmation email was sent.

### Official provider eligibility — public documentation only; no account inference
- Google’s current Gemini API pricing page shows Free Tier availability for certain models, while explicitly stating Free-tier content may be used to improve Google products. Public model pricing does not prove this project's private billing attachment, quota or account eligibility. Gemini remains blocked pending exact-project/account proof; no Gemini API call occurred.
- Cloudflare Workers AI documentation states Workers Free includes 10,000 Neurons/day; exceeding that on Workers Free stops requests, while Workers Paid charges $0.011 per 1,000 Neurons above the allocation. This public rule does not prove the actual Cloudflare account plan or usage. Workers AI remains blocked.
- Groq documents that exact rate limits are organization-specific and visible in the account Limits page; Developer tier requires a payment method. No account-specific quota/privacy proof was available and no upgrade or API call was made.

### Nine Public Beta gates — disposition after this continuation
1. Security Advisor / authenticated SECURITY DEFINER gateway: **OPEN** — two warnings remain; controls inspected, no risk waiver.
2. Leaked-password protection: **OPEN** — unavailable on current Free plan; residual risk not accepted.
3. Hosted Auth settings: **UNVERIFIED** — latest read is from older source SHA `abfaad8...`.
4. Worker Admin operator owner-consent / owner identity binding: **NOT PROVEN** — no approval field/record; historical non-operator denial does not prove owner consent.
5. Hosted Data API exposed schemas: **UNVERIFIED** — latest read is from older source SHA `abfaad8...`.
6. Independent GitHub human review: **NOT SATISFIED** — one-account model and ruleset required approving reviews = 0; no independent reviewer can be claimed.
7. Streamlit runtime SHA/PID/process start/source bundle: **PASS** for exact Production SHA `f055100...`.
8. HOTFIX164.30 two-existing-Request deployed-commit closure: **PASS** for exact Production SHA `f055100...`.
9. Cloudflare active Worker/source/traffic/plan/Observability/Analytics/billable usage/Workers AI/subscription/invoices: **PARTIAL / UNVERIFIED** — current-SHA account artifact missing; old artifact has Analytics omissions and billable usage 403.

**Overall disposition: PUBLIC BETA = NO-GO / BLOCKED.** Pilot GO is also not authorized: native Auth hosted signup/confirmation/recovery/account-switching acceptance and current hosted settings are not fully proven.

### Work performed and next engineering action
- Completed direct GitHub baseline/Issue/Production/PR/review/thread/CI reads; inspected the actual latest Cloudflare artifact and job logs; performed read-only Supabase project/migration/Advisor/RLS/function/privilege queries; reviewed the current gateway migration and deployed Edge Function; reviewed the open PR #135 dispatch guard and current PR inventory.
- No application code, PR branch, Production branch, Supabase data/schema/Auth/RLS, Edge Function, Cloudflare Worker/traffic/billing, credentials, provider configuration or conversation lifecycle record was changed. No provider inference/API call, signup email, gateway call, synthetic Request/Round/Bridge or backup restore was performed.
- No code patch was made because the only clear dispatch hardening proposal is already present as Draft PR #135 on a stale base; automatically rebasing or duplicating it would violate the current no-stale-PR-rebase/no-duplicate rule. Keep it isolated pending an owner-authorized current-base integration plan.
- Next exact step: after the scheduled account-read time, inspect only the actual new run/artifact and verify its `run_id`, `created_at_utc`, `source_sha`, artifact digest, active Worker version-to-check binding, traffic split, Observability, Analytics, billable usage, Workers AI, subscription and billing outputs. Do not rerun old jobs or infer results from the schedule.

---

## 2026-12-02 ENGINEERING CONTINUATION — Cloudflare read-only evidence expansion, latest production CI, and remaining launch blockers

### Current Production and scheduled validation
- Direct protected branch read at 2026-12-02T10:02:07+03:00: gitops-v0.4-final = f055100b5d8dc07f0e5c50e8a809c9b39fcd6b22.
- Scheduled exact-SHA AI Council CI [#46796094382](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46796094382) completed SUCCESS on current Production at 2026-12-02T02:34:33Z; log confirms 1,111 passed / 3 skipped / 0 failed, release ZIP round-trip PASS, SHA-256 f3025dc7b5b37a9cde23672906a94c6f33e4883e2fcf24b249feb1cc1ba8b86c; uploaded artifact digest sha256:f421a4f44f7a577b6e24f3f351707e02d5783dbd5bf43052186fd16d51d66de2. This is the scheduled current-head CI run; no additional manual replay was started.
- Read-only Production Status Report [#46796227261](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46796227261) completed SUCCESS as a workflow on the same SHA, but its internal report status is WARN. Artifact #15563787198 digest sha256:75a0f4db5479aef768ae030cfaa56c300c0e264e84f7f2b7a38204c48dffd6bf. It reports 70/70 Production CI success over 30 days. Its repository-wide 1,000-run sample (654 success / 76 failure / 141 cancelled) includes feature/non-production runs and is not a Production failure count. It explicitly does not prove the current live deployment; an old runtime closure record on stale SHA is not current runtime evidence.
- Previous successful Production CI runs #46713421074, #46713421008, #46713421073 and #46713421076 remain valid and were not manually repeated in this continuation. HOTFIX164.15 publish-only-after-closure is still SKIPPED; CI success is not permission or proof to publish.
- The open PR inventory now includes PR #142 in addition to #136, #135, #134, #133, #128, #127, #118 and #112. The eight earlier PRs remain open on stale bases; none was rebased or merged. The protected production ref was not changed.

### PR #142 — privacy-preserving Cloudflare account/usage read expansion
- Draft PR [#142](https://github.com/Mamoussa1966/free-chat-app/pull/142), branch automation/cloudflare-account-billing-usage-readonly-20261202, exact base gitops-v0.4-final at f055100b5d8dc07f0e5c50e8a809c9b39fcd6b22; latest head 48e198b081e503ec93d3e5da95c0240436668eec; 3 changed files; 6 commits; 351 additions / 0 deletions. PR remains DRAFT / OPEN / UNMERGED, no submitted review or approval.
- Changed files: .github/workflows/controlled-account-acceptance.yml, cloudflare_account_billing_attestation.py, and tests/test_cloudflare_account_billing_attestation.py.
- Adds only fixed GET reads to the existing exact-Production-ref-guarded account workflow:
  - Worker /settings: retains only the enum usage_model and clearly identifies it as a Worker execution mode, not the account-level Workers Free/Paid plan.
  - /billing/profile: retains a privacy-filtered account/billing status summary; no names, emails, addresses, payment instrument data or exact balances are exported.
  - /billing/credits: retains only record/eligibility flags, percent consumed, expiry days and currency; exact credit balances are not exported.
  - /billing/unpaid-invoice: retains count/status/currency and whether an amount due is nonzero; invoice IDs, hosted URLs, descriptions and exact amounts are not exported.
- Uses the existing Cloudflare Workers Metadata Read-Only and Billing Read permissions only; no token/scope/environment change. Official Cloudflare docs confirm Billing Read covers billing profile/credits/invoices and Workers Metadata Read-Only covers Worker metadata/settings. usage_model is not the account plan. No Account Read permission was added.
- Fail-closed projection logic distinguishes malformed/missing fields as UNVERIFIED or PARTIAL_UNVERIFIED; missing values are not silently treated as zero or Free. Focused tests include PII/URL/identifier non-export cases.
- Exact-head CI on PR #142 head 48e198b...: [run #46829089108](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46829089108) and [run #46829077465](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46829077465) both completed SUCCESS; log #143281452699 confirms 1,122 passed / 3 skipped / 0 failed, ZIP round-trip and SHA-256 PASS. Supabase Preview skipped (no preview branch); Python compatibility skipped by workflow conditions. These are PR branch validations, not Production runs. The CI workflow ran the complete regression suite as configured; no separate manual test replay was performed.
- No PR merge, dispatch, deployment, Cloudflare account read, traffic change or production mutation occurred. Keep PR #142 Draft until its exact diff is reviewed and its scope/permissions remain accepted.

### Cloudflare actual account read — gate 9 remains PARTIAL / UNVERIFIED
- The last actual account-read run remains [#46701977512](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46701977512), artifact #15516032299, source SHA abfaad8b001ce979686db4a9f7d52c7b0b1a0de1. It is stale and cannot prove current Production.
- Historical artifact details only: active deployment endpoint HTTP 200 / one serving version at 100%; health HTTP 200 with identity match; script settings HTTP 200; Analytics HTTP 200 but zero rows and absent request/error/subrequest metrics; billable usage HTTP 403; Workers AI UNVERIFIED; subscriptions and billing history returned empty arrays. Empty rows are not proof of Free plan, zero use, or no charges.
- Current Cloudflare exact-source build check [#142880087993](https://github.com/Mamoussa1966/free-chat-app/runs/142880087993) still proves the official Cloudflare Build on current SHA f055100... with Build ID 5fd505ea-212c-4755-a14a-8bd40d453824 and Version ID cf7ec155-3cf5-4e10-8146-f45364ff0cb8. It remains build/source evidence only. No fresh account report yet proves the active deployment traffic percentages map to that exact Version ID.
- Account workflow #436857046 remains daily at 10:15 Asia/Riyadh, exact protected Production branch guarded. At the time of this continuation (10:02:07+03:00) the 10:15 scheduled run was still in the future; do not infer that it has run. The GitHub connector exposes GET reads but no workflow-dispatch action. No bypass, dummy Production commit, widened token or stale-run replay was attempted.
- Once a genuine current-SHA artifact exists, its run_id, created_at_utc, source_sha, artifact digest and every endpoint result must be checked. Active serving Version ID match + percentages summing to 100% are required; then independently evaluate health, Observability, Analytics completeness, billable usage, Workers AI, subscriptions/profile/credits/unpaid invoices. A 403/missing/empty response stays UNVERIFIED, not zero or Free.

### Fresh Supabase/Worker Admin security read — no changes
- Supabase Production project ai-council-storage-prod remains ACTIVE_HEALTHY.
- Security Advisor returned the same two warnings again: auth_leaked_password_protection disabled; authenticated_security_definer_function_executable on public.cloudflare_worker_admin_dispatch(...). Both remain OPEN; no waiver or warning suppression.
- Read-only aggregate of private_cloudflare.worker_admin_operators: one row, one enabled row, one enabled operator with deploy and inspect; created_by=user_id; no missing creator. There is still no explicit owner-consent field or external identity binding. Owner approval gate remains NOT PROVEN. No SQL, policy, function, operator enrollment, Auth/RLS, Data API or database write occurred.

### Nine Public Beta gates — disposition at this checkpoint
1. Security Advisor / SECURITY DEFINER warning: OPEN (controls reviewed but warning remains; no risk acceptance recorded).
2. Leaked-password protection: OPEN (disabled; do not imply it can be enabled on Free).
3. Hosted Auth settings: UNVERIFIED until a current scoped account read.
4. Worker Admin owner-consent / owner identity binding: NOT PROVEN.
5. Hosted Data API exposed schemas: UNVERIFIED until current Management API PostgREST evidence.
6. Independent human GitHub review: NOT SATISFIED (one-account model; Ruleset #25483477 is active/no-bypass/strict CI, but required approvals are zero).
7. Streamlit live runtime SHA/PID/process start/nine-file source bundle: PASS for current Production SHA based on the 2026-12-01 application-generated report already recorded above.
8. HOTFIX164.30 current-Production two-existing-Request closure: PASS from the independent local verifier already recorded above; no new GitHub Actions closure run is claimed.
9. Cloudflare active serving-version/source mapping, plan, billable/Workers AI usage, Observability/Analytics, subscriptions, billing profile, credits and unpaid invoices: PARTIAL / UNVERIFIED pending genuine current-SHA account report.

PUBLIC BETA remains NO-GO / BLOCKED. Gates 7 and 8 are closed; other gates remain OPEN/UNVERIFIED/NOT PROVEN and must not be promoted to PASS. No Production/Cloudflare/Supabase/Auth/RLS/DB/traffic/billing/secret/token setting changed. No provider inference or conversation lifecycle writes occurred.

### Re-entry
Read this baseline first, newest Issue #79 comment second, then re-fetch Production SHA, every open PR/base/head/review/exact-head CI and the newest real controlled-account-acceptance run/artifact. Do not repeat successful Production checks. Engineering remains the sole writer of this baseline and Issue #79; Security and Provider automations are report-only.


---

## AUTOMATION STATUS SUPPLEMENT — 2026-12-02

- Daily Engineering automation `Automation_47dfcab693cc819181915f7498af1219` remains enabled; latest scheduled run `0b9ac29d-2178-8330-bd1a-88eff6595ece` completed on 2026-12-02 at 07:00:22Z. Its report was produced before the 10:15 Riyadh Cloudflare account-read schedule and correctly states that no current account artifact existed at its execution time. Updated instructions now point to this baseline and Issue #79 comment #7337734564; next run 2026-12-03 09:00 Asia/Riyadh.
- Security automation `6af2e67dd9b481918a6478b70cf1e1b7` remains enabled, report-only; next run 2026-12-03 10:00 Asia/Riyadh. Its instructions now preserve the current gate-7/8 PASS and gate-9 PARTIAL status. No security setting was changed.
- Provider monitoring automation `Automation_23faf3bbda7081918aff464ea39b3b9a` remains enabled, report-only; its 2026-12-02 scheduled attempt `2a09426c-5a8c-8327-b97a-dba76523c495` is recorded FAILED with a generic task execution error. This is not a successful provider check and no API inference occurred. The next scheduled target is 2026-12-03 08:00 Asia/Riyadh; its instructions now require reporting execution failures explicitly rather than implying checks passed.
- All three automation prompts were updated successfully on 2026-12-02; schedules and enabled state were preserved. No automation was manually re-run.
- Latest durable Issue #79 continuation before this supplement: [comment #7337734564](https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-7337734564). PR #142 exact-head CI details are also recorded in its PR thread [comment #7337754888](https://github.com/Mamoussa1966/free-chat-app/pull/142#issuecomment-7337754888).



---

## AUTHORITATIVE CONTINUATION — 2026-12-02 10:55 Asia/Riyadh

### Re-entry and production identity
- This checkpoint follows the mandatory read order: this permanent baseline, latest Issue #79 comment #7337789233, then direct Production/PR/CI reads.
- Repository default branch and protected Production branch: `gitops-v0.4-final`.
- Direct branch read still returns Production SHA `f055100b5d8dc07f0e5c50e8a809c9b39fcd6b22`; no Production commit or deployment was created in this continuation.
- Production CI scheduled run [#46796094382](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46796094382) remains SUCCESS on this exact SHA: 1,111 passed / 3 skipped / 0 failed; ZIP round-trip and SHA-256 validation passed. It was not re-run.
- Production Status Report [#46796227261](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46796227261) completed as a successful workflow but carries internal WARN; it does not establish a current live deployment or Cloudflare account read.
- Cloudflare's official exact-SHA Worker build check [#142880087993](https://github.com/Mamoussa1966/free-chat-app/runs/142880087993) remains SUCCESS for Worker `ai-council-cloudflare-canary`, Build ID `5fd505ea-212c-4755-a14a-8bd40d453824`, Version ID `cf7ec155-3cf5-4e10-8146-f45364ff0cb8`. It proves build/source identity only, not that this version is the active serving version receiving the 100% traffic split.

### Cloudflare controlled account read — still missing current run
- Workflow `AI Council Controlled Account Acceptance (read-only)`, ID `436857046`, path `.github/workflows/controlled-account-acceptance.yml`, has a daily Cron `15 7 * * *` (= 10:15 Asia/Riyadh) and a strict exact-production-ref guard. The default branch is Production and the workflow source on the current SHA contains the schedule.
- At 10:55 Asia/Riyadh on Dec 2, direct GitHub Actions run-list reads returned no Dec 2 scheduled run for workflow ID 436857046. The only observed account read remains [#46701977512](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46701977512), a Dec 1 manual dispatch on stale SHA `abfaad8b001ce979686db4a9f7d52c7b0b1a0de1`, with artifact [#15516032299](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46701977512/artifacts/15516032299). It must not be represented as current.
- The current GitHub connector supports only GET reads and has no workflow_dispatch action. No trigger was submitted. Do not bypass the actor/ref guard, relax the environment, push a dummy Production commit, widen token scopes, or relabel the stale artifact. A missing run record does not reveal why the scheduled execution did not appear; do not guess whether Actions scheduling is disabled, delayed or blocked.
- Consequently, current Cloudflare serving-version → exact build/SHA → traffic split, Analytics/Observability completeness, billable usage, Workers AI usage and account plan remain PARTIAL/UNVERIFIED. Empty analytics rows, HTTP 403, empty billing/subscription arrays and absent fields are not zero usage, no bill, Free plan, disabled Observability or evidence of no traffic.
- Account plan boundary: Worker `usage_model` is an execution pricing mode, not the account's Workers Free/Paid plan. The specific account entitlements API requires Account Read; that permission is not in the existing read-only token scope and was not added. Billing profile/credits/unpaid invoices can add account billing context but cannot alone prove the account-level Workers plan.
- Official references: Cloudflare Billing Profile GET and Billing Read permission (https://developers.cloudflare.com/api/resources/billing/subresources/profiles/methods/get/); Credits (https://developers.cloudflare.com/api/resources/billing/subresources/credits/); Unpaid Invoice (https://developers.cloudflare.com/api/resources/billing/subresources/unpaid_invoice/); Account Entitlements GET and Account Read permission (https://developers.cloudflare.com/api/resources/accounts/subresources/entitlements/methods/list/); Workers Observability metrics (https://developers.cloudflare.com/workers/observability/metrics-and-analytics/).

### PR #142 — branch-only billing projection correction
- PR [#142](https://github.com/Mamoussa1966/free-chat-app/pull/142) remains Draft / Open / Unmerged; exact base is current Production `f055100b5d8dc07f0e5c50e8a809c9b39fcd6b22`; latest head after the projection hardening is `6e52554d5ff44faf63353b13f02bf932af00115e`.
- The projection code was corrected because earlier Billing Profile and Credits summaries could return `PASS` with only one allowlisted field present. On the PR branch only:
  - Billing Profile requires both valid `account_type` and `state` for `PASS`; otherwise an observed partial response is explicitly `PARTIAL_UNVERIFIED`.
  - Credits requires a typed `has_record`; when true, eligibility, valid percentage, remaining days and currency must be present for `PASS`. An explicit `has_record=false` is separately reported and is not interpreted as a Free account plan.
  - Missing date/balance values remain `not_returned`; no PII, payment details, exact credit amounts or invoice identifiers/URLs are exported.
- Exact PR validation [run #46836443586](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46836443586) SUCCESS: 1,124 passed / 3 skipped / 0 failed; Release ZIP round-trip and SHA-256 sidecar validation PASS. Artifact [#15582266547](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46836443586/artifacts/15582266547), uploaded digest `sha256:709e59f78be8d551cc3d23b2207a9747a86836867143afa93c3609da461af81c`.
- PR discussion comment [#7338768423](https://github.com/Mamoussa1966/free-chat-app/pull/142#issuecomment-7338768423) records the correction and checks. PR #142 still has no submitted review and no review threads. The CI result is PR branch validation only, not an account read or Production deployment. Do not merge or mark ready solely because CI is green.

### All open PRs — exact heads and review state
Nine PRs are open at this checkpoint:
| PR | State | Base SHA | Head SHA | Exact-head checks | Review state |
|---|---|---|---|---|---|
| #142 | Draft | `f055100b5d8d` | `6e52554d5ff4` | new CI PASS, 1,124/3 | no reviews; no threads |
| #136 | Ready for review | `20c0a34ebce` | `712d89fe8acf` | CI PASS; preview skipped | no reviews; no threads |
| #135 | Draft | `20c0a34ebce` | `2aebe9728a7f` | CI/browser/Auth/RLS/voice checks PASS; preview/Python compatibility skipped | no reviews; no threads |
| #134 | Draft | `20c0a34ebce` | `23fde462cd5c` | CI PASS; preview skipped | no reviews; no threads |
| #133 | Draft | `20c0a34ebce` | `e178e3da6c1c` | CI PASS; preview/Python compatibility skipped | no reviews; no threads |
| #128 | Draft | `487fd1d24d8c` | `88195a335992` | CI/Auth/RLS/non-operator HTTP checks PASS; preview/compatibility skipped | no reviews; no threads |
| #127 | Draft | `487fd1d24d8c` | `90e1572974e8` | CI/Auth/RLS checks PASS; preview/compatibility skipped | no reviews; no threads |
| #118 | Draft | `9bb006b97fd8` | `f0290f488847` | CI PASS; preview/Python compatibility skipped | one COMMENTED review only, not APPROVED; no threads |
| #112 | Draft | `b4883ff5f33a` | `f33a0f3a7282` | CI/browser/Auth/RLS/voice checks PASS; preview/Python compatibility skipped | no reviews; no threads |
- Only PR #142 is based on the current Production SHA; other PRs have stale bases. No rebase, approval, merge or promotion was done. All nine PRs have zero review threads; no PR has independent approval. PR #118's COMMENTED review is not an approval.
- Ruleset #25483477 remains active with no bypass actors and strict required CI, but required approvals are zero in this one-account repository; independent human review gate remains NOT SATISFIED.

### Streamlit / HOTFIX closure and security gates
- Gate 7 Streamlit runtime remains PASS for Production SHA `f055100...` from the application-generated Dec 1 report: actual git SHA, PID 291, process start `2026-11-30T19:30:27.607Z`, nine-file source bundle SHA-256 `b57f633cbe383dfd5d3c24fa61bbe2036a254083c32b6facfd5adea7dd9c4d7d`. The app report remains current with respect to source SHA because Production has not advanced. Do not re-run successful runtime/closure tests merely for a newer timestamp.
- Gate 8 HOTFIX164.30 remains PASS for the two explicit pre-existing canonical Request IDs recorded above, from the independent verifier. No new workflow closure dispatch is claimed.
- Gates 1–6 remain as last read: Security Advisor two warnings OPEN; leaked-password protection disabled on Free and unresolved; hosted Auth settings UNVERIFIED until fresh scoped account data; Worker Admin owner consent NOT PROVEN; PostgREST exposed schemas UNVERIFIED until fresh management settings; independent human review NOT SATISFIED with a single account and zero required approvals.
- Gate 9 remains PARTIAL/UNVERIFIED because no current-SHA Cloudflare account artifact was generated/found. Overall Public Beta is **NO-GO / BLOCKED**.

### Automation state at 10:55 Asia/Riyadh
- Engineering automation `Automation_47dfcab693cc819181915f7498af1219`: enabled; Dec 2 run `0b9ac29d-2178-8330-bd1a-88eff6595ece` completed at 07:00:22Z, before the Cloudflare read schedule; next Dec 3 09:00 Asia/Riyadh.
- Security automation `6af2e67dd9b481918a6478b70cf1e1b7`: enabled, report-only; next Dec 3 10:00 Asia/Riyadh.
- Provider automation `Automation_23faf3bbda7081918aff464ea39b3b9a`: enabled, report-only; Dec 2 run `2a09426c-5a8c-8327-b97a-dba76523c495` FAILED with a generic task error and did not complete a provider eligibility check; next Dec 3 08:00 Asia/Riyadh.
- No provider inference, account setting change, credential change, billing change, Auth/RLS/DB change, Cloudflare Worker/traffic change, conversation lifecycle write or Production deploy occurred.

### Mandatory re-entry rule
At every continuation: read this branch's latest permanent baseline first, then fetch every Issue #79 comment and read the newest one, then re-fetch exact Production HEAD, all open PRs/base/head/reviews/threads/exact-head checks, and the newest genuine account-read run/artifact. Treat the absence of a scheduled run as missing evidence, not PASS. Engineering is the only writer of this baseline and Issue #79; Security/Provider automations are report-only. Keep the $0, read-only-by-default policy and do not repeat successful tests without a relevant source change or regression.


---

## AUTOMATION INSTRUCTION REFRESH — 2026-12-02 10:55 Asia/Riyadh

The three existing daily automations were updated successfully and re-read after update. No schedules or enabled states were changed:
- Engineering `Automation_47dfcab693cc819181915f7498af1219`: enabled; next run 2026-12-03 09:00 Asia/Riyadh. The new top-priority override enforces baseline → newest Issue #79 comment → live Production HEAD/open PRs/reviews/exact-head checks → newest genuine Cloudflare account artifact; stale account reports cannot be reused and no trigger is invented.
- Security `6af2e67dd9b481918a6478b70cf1e1b7`: enabled and report-only; next run 2026-12-03 10:00 Asia/Riyadh. The override preserves current gate 7/8 PASS, gate 9 PARTIAL/UNVERIFIED and prohibits baseline/Issue writes or security mutations.
- Provider `Automation_23faf3bbda7081918aff464ea39b3b9a`: enabled and report-only; next run 2026-12-03 08:00 Asia/Riyadh. The override starts with the current acceptance baseline and Issue #79, requires reporting the Dec 2 task failure, and forbids provider API/inference calls or paid activity.
- The prompt overrides point to current acceptance evidence at commit `3db62e55fb3370529363733887127f55dbb47b2a` and Issue #79 comment `#7338797417`; the Engineering task remains sole writer of the durable baseline and Issue #79. Security and Provider remain report-only.
- Daily Engineering/ Security/Provider next run times were verified via the automation service after the successful updates. No automation was manually run.


---

## AUTHORITATIVE CONTINUATION — 2026-12-02 11:05 Asia/Riyadh

### Current production and exact-head evidence
- Direct GitHub branch read confirms protected Production `gitops-v0.4-final` remains `f055100b5d8dc07f0e5c50e8a809c9b39fcd6b22`. No Production commit was created.
- Current exact-head regression/package check [#46828770424](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46828770424) completed SUCCESS on this SHA on 2026-12-02. This is a recent CI result; it does not replace or require repeating the already successful full release/acceptance tests.
- Streamlit gate 7 remains PASS based on the existing application-generated runtime fingerprint and nine-file source bundle recorded above. HOTFIX164.30 gate 8 remains PASS for its two pre-existing canonical Request targets. Neither was rerun; no new Request/Round/Bridge or provider call was created.

### Cloudflare — build proof is not traffic proof
- The official Cloudflare Workers Builds check [#142880087993](https://github.com/Mamoussa1966/free-chat-app/runs/142880087993) is completed SUCCESS on the exact current Production SHA. Its sanitized check summary identifies Worker `ai-council-cloudflare-canary`, Build ID `5fd505ea-212c-4755-a14a-8bd40d453824`, and Version ID `cf7ec155-3cf5-4e10-8146-f45364ff0cb8`.
- This proves that Cloudflare produced a successful build tied to the current Production source SHA. It does **not** prove that this Version ID is the currently active serving version or that it currently receives 100% (or any percentage) of live traffic.
- The controlled account workflow run inventory (workflow ID `436857046`, read from its GitHub Actions API run-list endpoint) returned 15 runs; the newest is still [#46701977512](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46701977512), a manual run created 2026-12-01 17:20:26Z on stale SHA `abfaad8b001ce979686db4a9f7d52c7b0b1a0de1`. No 2026-12-02 scheduled/manual current-SHA account-read run was present in that inventory at this checkpoint.
- The stale report/artifact [#15516032299](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46701977512/artifacts/15516032299) is not current production evidence. Historical 403, empty rows, absent metrics or empty arrays remain UNVERIFIED, not zero use, no charges, or Free plan.
- The existing account-read workflow remains GET/GraphQL-query-only with `contents:read`, `actions:read`, and `checks:read`; its exact-Production-ref guard remains intact. The GitHub connector used in this continuation exposes reads but no workflow-dispatch action. No workflow was triggered, no guard bypassed, no dummy commit pushed, and no token/permission scope widened.
- PR #142 adds sanitized fixed GET reads for Worker `usage_model`, billing profile, credits and unpaid invoices, using existing Worker Metadata Read-Only / Billing Read permissions. It expressly treats Worker `usage_model` as an execution mode, not an account-level Workers Free/Paid plan. Account entitlements require Account Read, which is not in the current token scope and was not requested or added. Even a successful PR #142 CI or a billing-profile read cannot establish the account-level plan by itself.

### Open PR inventory and review status
The live PR census still contains nine open PRs. Exact heads/bases and check state at this checkpoint:
| PR | State | Base SHA (short) | Head SHA (short) | Latest exact-head checks |
|---|---|---|---|---|
| #142 | Draft / Open / Unmerged | `f055100b5d8d` | `6e52554d5ff4` | CI #46836443586 SUCCESS; 1,124 passed / 3 skipped / 0 failed; ZIP/SHA PASS |
| #136 | Ready for review / Open | `20c0a34ebcea` | `712d89fe8acf` | CI #46615189402 SUCCESS |
| #135 | Draft / Open | `20c0a34ebcea` | `2aebe9728a7f` | CI, mobile, voice, Supabase RLS SUCCESS; compatibility skipped |
| #134 | Draft / Open | `20c0a34ebcea` | `23fde462cd5c` | CI #46581099567 SUCCESS |
| #133 | Draft / Open | `20c0a34ebcea` | `e178e3da6c1c` | CI #46579434617 SUCCESS; compatibility skipped |
| #128 | Draft / Open | `487fd1d24d8c` | `88195a335992` | CI #46478782865 and live Auth #46478782851 SUCCESS |
| #127 | Draft / Open | `487fd1d24d8c` | `90e1572974e8` | CI #46463019658 and Auth/RLS #46463019938 SUCCESS |
| #118 | Draft / Open | `9bb006b97fd8` | `f0290f488847` | CI #46397067255 SUCCESS |
| #112 | Draft / Open | `b4883ff5f33a` | `f33a0f3a7282` | CI, Auth, refresh, RLS, voice and mobile checks SUCCESS |
- Only PR #142 is based on current Production SHA. It remains Draft, with no review or approval and no review threads. The other eight have stale bases; none was rebased, merged or promoted. All PRs have no independent APPROVED review; PR #118 has only an author COMMENTED review, not an approval.
- Do not merge PR #142 merely because CI is green. Preserve the human-review release gate, single-account limitation and the documented Account Read plan-entitlement gap.

### Nine Public Beta gates — unchanged decision
1. Security Advisor / authenticated SECURITY DEFINER warning: OPEN.
2. Leaked-password protection: OPEN / unavailable on current Free plan.
3. Hosted Auth settings: UNVERIFIED pending current scoped evidence.
4. Worker Admin owner-consent / owner identity binding: NOT PROVEN.
5. Hosted PostgREST exposed schemas: UNVERIFIED pending current Management API read.
6. Independent human GitHub review: NOT SATISFIED (one-account model; no independent APPROVED review).
7. Streamlit runtime SHA/PID/process start/nine-file source bundle: PASS; preserved from prior application-generated evidence.
8. HOTFIX164.30 deployed-commit closure for two existing Requests: PASS; preserved from prior independent evidence.
9. Cloudflare active serving-version ↔ exact-SHA source mapping, traffic percentage, account plan, billable/Workers AI usage, Observability/Analytics completeness, subscriptions and billing details: PARTIAL / UNVERIFIED.

**PUBLIC BETA = NO-GO / BLOCKED.** Do not promote any OPEN, PARTIAL, UNVERIFIED or NOT PROVEN gate to PASS.

### Automation and action boundary
- Engineering automation `Automation_47dfcab693cc819181915f7498af1219` remains enabled; next scheduled run 2026-12-03 09:00 Asia/Riyadh. It is the sole writer of this baseline and Issue #79.
- Security automation `6af2e67dd9b481918a6478b70cf1e1b7` remains enabled/report-only; next run 2026-12-03 10:00 Asia/Riyadh.
- Provider automation `Automation_23faf3bbda7081918aff464ea39b3b9a` remains enabled/report-only; its Dec 2 result was a generic task failure, not a successful provider eligibility check; next run 2026-12-03 08:00 Asia/Riyadh.
- No automation was manually run or rescheduled during this continuation. No paid browser operation was started; a browser dispatch path was unavailable without a paid-credit balance, so no top-up was requested or performed.
- No Cloudflare account setting, Worker, route, traffic split, billing, credential, token, secret or permission was modified. No Supabase Auth/RLS/DB/ACL/operator change, provider API/inference, conversation lifecycle write, production deploy or source merge occurred.

### Re-entry instructions
At every continuation, read this file from the current evidence branch first; fetch the actual newest Issue #79 comment second; then re-read exact Production HEAD, all open PR heads/bases/reviews/threads and exact-head CI; finally inspect the newest genuine run/artifact for account workflow #436857046. The current build check is not a substitute for the account artifact. Do not rerun successful Streamlit/HOTFIX closure/regression acceptance without a relevant source change or concrete regression. Preserve $0/no-paid-fallback and report-only provider/security automations.


---

## AUTHORITATIVE CONTINUATION — 2026-12-02 11:32 Asia/Riyadh — Cloudflare run 16 + Supabase live config + Observability parser repair

This section is the newest controlling evidence supplement. It supersedes the earlier Dec 2 statements that a current-SHA Cloudflare account read did not exist, but does not erase older evidence/history. It records only verified reads and a branch-only code change. Production source/configuration remains unchanged.

### Production identity and checks
- Protected Production branch `gitops-v0.4-final` was re-read after the latest work: `f055100b5d8dc07f0e5c50e8a809c9b39fcd6b22`.
- Production CI `#46828770424` remains SUCCESS on this exact SHA; it was not re-run.
- Official Cloudflare Workers Builds check `#142880087993` remains successful on this exact SHA; this is the source-build attestation correlated by the new account read below.
- No Production commit, deployment, merge, Worker setting, route, traffic split, token, secret, API scope, Supabase Auth, RLS, DB, ACL or operator setting was changed.

### Current Cloudflare controlled account read — genuine exact-SHA evidence
- Owner-triggered workflow: [AI Council Controlled Account Acceptance — run #46839546423](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46839546423), workflow ID `436857046`, run number 16.
- Run: `workflow_dispatch`, completed SUCCESS, created `2026-12-02T08:14:57Z`, branch `gitops-v0.4-final`, exact source SHA `f055100b5d8dc07f0e5c50e8a809c9b39fcd6b22`.
- Sanitized report artifact [#15584765029](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46839546423/artifacts/15584765029), ZIP size 2,414 bytes, artifact SHA-256 `bf5c3e77f13beef31386ccb53641364d3d7aaf7fb0bdf4c42adecd862b053e81`. Downloaded archive SHA-256 independently matched GitHub's digest. Inner report created `2026-12-02T08:15:07.493505Z`, source SHA and run ID matched, and canonical report SHA-256 recomputation matched `7d15894e926f33c1d8de568574a5bb41d99ef5e68553366ab0a329975c63744d`.
- Active Worker: `ai-council-cloudflare-canary`. Deployment endpoint HTTP 200. Latest deployment created `2026-12-01T18:21:23.801026Z`, one serving version, traffic strategy percentage, reported serving percentage total 100%.
- Exact active-version → Cloudflare official Workers Builds check → Production source mapping: **PASS**. Active versions 1; mapped versions 1; official matching Cloudflare build checks 1; matching Production branch 1; matching Production commit 1; total serving traffic 100.0%; mismatches 0. The matched build outcome is success and matched source SHA/branch are `f055100...` / `gitops-v0.4-final`.
- Worker health endpoint HTTP 200; `ok=true`, service identity and release identity both match: **PASS**.
- Worker Analytics last 24 hours: HTTP 200, one returned adaptive row, all three metrics returned; totals across returned rows: requests 1, errors 0, subrequests 0. This is a measured Analytics result for the returned rows, not a billing meter or completeness guarantee.
- Subscriptions API HTTP 200, zero records returned. Billing history HTTP 200, zero records returned. These mean only that the endpoints returned empty records; they do **not** prove a Free account plan, no charges, or no future usage.
- Billable Usage API HTTP 403: `UNVERIFIED_ALPHA_OR_PERMISSION`. Workers AI usage: `UNVERIFIED`. No Workers AI inference was submitted. The current evidence cannot certify Cloudflare account-level Free/Paid plan, zero cost, or zero Workers AI usage.
- Cloudflare account entitlement API `GET /accounts/{account_id}/entitlements` requires the `Account Read` permission. The existing read token was not widened. Cloudflare's Billable Usage documentation describes this report as available only to Pay-as-you-go accounts and requiring Billing Read; a 403 still does not establish which entitlement/permission caused denial or prove the account's plan. See:
  - https://developers.cloudflare.com/api/resources/accounts/subresources/entitlements/methods/list/
  - https://developers.cloudflare.com/billing/billing-history/billable-usage/
- The Supabase organization plan was separately read through the connected Supabase management integration and is `free / tier_free`. This is the Supabase organization plan only, not Cloudflare's account plan.

### Current Supabase Auth and PostgREST read — exact Production project
- Supabase project `ai-council-storage-prod` remains `ACTIVE_HEALTHY`; organization `AI Council` reports plan `free / tier_free`.
- Auth Management API returned HTTP 200; `auth_status=PASS`, meaning the current configuration is now actually read rather than inferred:
  - signup enabled (`signup_disabled=false`);
  - email auto-confirm disabled (email confirmation remains required);
  - minimum password length is at least 12, but not at least 14;
  - lowercase, uppercase, digit and symbol requirements all enabled;
  - TOTP enrollment and verification enabled;
  - leaked-password/HIBP protection disabled;
  - Captcha disabled;
  - phone MFA and WebAuthn enrollment disabled;
  - password-change reauthentication requirement disabled;
  - positive email and verification rate limits configured.
- The read closes the *configuration visibility* gap; it does not waive the explicitly reported security limitations. HIBP remains unavailable on the current Supabase Free plan; Captcha and password-change reauthentication are currently false. No Auth setting was modified.
- PostgREST Management API returned HTTP 200; `postgrest_status=PASS`. Two schemas are exposed; `public` is exposed; `private_cloudflare` is neither exposed nor present in the extra search path; `max_rows=1000`; pool field not returned; pool acquisition timeout 10. Thus the private Worker Admin schema exposure gap is now **PASS by live configuration evidence**.

### Security Advisor / Worker Admin gate — direct read-only verification
- Supabase Security Advisor still reports two warnings:
  1. `auth_leaked_password_protection` — OPEN (disabled on Free).
  2. `authenticated_security_definer_function_executable` on `public.cloudflare_worker_admin_dispatch(...)` — OPEN.
- Direct Postgres privilege inspection of that exact function found: owner `postgres`; `SECURITY DEFINER=true`; fixed search path `pg_catalog, auth, private_cloudflare`; `authenticated EXECUTE=true`; `anon EXECUTE=false`; `PUBLIC EXECUTE=false`; `service_role EXECUTE=false`. It is a deliberately narrow RPC boundary with live identity/non-anonymous-user validation, explicit operator allow-list/action checks, and AAL2 required for non-list operations. The Advisor warning remains genuine because authenticated users can reach an owner-privileged function through the public RPC; do not relabel it PASS or revoke the grant blindly, as the current Edge Function forwards the user's JWT to this RPC and would be broken by a careless revoke.
- Read-only operator inventory returned one enabled row. The row's user and creator fields matched; its action list includes inspect/register/refresh_versions/update_metadata/upload_version/deploy/rollback/set_policy; `updated_by` is null. No separate immutable owner-consent record or independently verified owner/operator identity binding was found. Owner consent / identity gate remains **NOT PROVEN**. No operator enrollment or privileges were changed.
- Current Supabase documentation for lint 0029 describes the risks/options for authenticated-callable SECURITY DEFINER functions: https://supabase.com/docs/guides/observability/advisors?queryGroups=lint&lint=0029_authenticated_security_definer_function_executable

### Cloudflare Observability parser correction — isolated Draft PR #142
- Current account artifact's old `/script-settings` response omitted the `observability` object. Official Cloudflare API documentation identifies the newer Worker Script and Version `GET /settings` endpoint as returning the Worker Observability object, including root enablement, logs/traces controls, invocation logging, persistence and sampling fields:
  - https://developers.cloudflare.com/api/typescript/resources/workers/subresources/scripts/subresources/script_and_version_settings/methods/get/
  - https://developers.cloudflare.com/workers/observability/traces/
- Safely updated PR [#142](https://github.com/Mamoussa1966/free-chat-app/pull/142) on its isolated automation branch only:
  - Branch: `automation/cloudflare-account-billing-usage-readonly-20261202`.
  - New head SHA: `84f9e672ec1880756c9f695dc5eec621cdccfacf`.
  - Base remains exact Production SHA `f055100...`.
  - `cloudflare_account_billing_attestation.py` now separately projects the documented `observability` object returned by `/settings`, with fail-closed field validation; it reports enabled state, sampling rates, booleans and destination counts but does not export destination URLs/names. Explicitly disabled settings remain reported as disabled rather than being promoted to enabled.
  - Workflow no longer treats missing fields from the older `/script-settings` endpoint as conclusive; it records that endpoint as diagnostic and uses `/settings` projection for the typed Observability evidence.
  - Four additional tests cover fully returned controls, missing root object, partial/missing log fields and explicit disabled settings.
- Exact-head CI [#46841634162](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46841634162): SUCCESS; **1,128 passed / 3 skipped / 0 failed**. Release candidate ZIP and detached SHA-256 verified; ZIP integrity check passed. Artifact [#15584342667](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46841634162/artifacts/15584342667), size 1,036,675 bytes, GitHub SHA-256 `d43bc26d0ad5d5e7f324db4ef1c30696a3d5b47af71eac4d0d7d686526bbe9f7`.
- PR #142 remains Draft/Open/Unmerged, based on exact current Production SHA; review list 0 and inline review threads 0. CI success is not a human review and does not deploy or execute the account read. The new Observability projection is **code/test validated only**, not a new Cloudflare account result yet.
- PR #142 was not merged or promoted. No Cloudflare Worker settings were changed.

### Streamlit runtime fingerprint and current closure status
- Production SHA remains identical to the SHA bound by the latest recorded Streamlit runtime attestation. Existing Streamlit gate 7 remains **PASS** from the prior app-generated report: runtime SHA/PID/process start/nine-file source bundle evidence; source-bundle SHA-256 `b57f633cbe383dfd5d3c24fa61bbe2036a254083c32b6facfd5adea7dd9c4d7d`. No successful runtime/closure test was repeated. The current turn did not create a fresh PID/start-time attestation because there is no connected live Streamlit-session read channel; do not invent a new process timestamp.
- Existing HOTFIX164.30 deployed-commit two-existing-Request closure gate 8 remains **PASS** from the prior independent verifier for this unchanged Production SHA; no new closure run or provider call is claimed.

### Nine Public Beta gates — updated disposition
1. Security Advisor / authenticated SECURITY DEFINER warning: **OPEN**. Mitigations and exact ACL are documented; warning remains, no waiver or code/ACL alteration.
2. Leaked-password protection: **OPEN**. HIBP disabled and unavailable on Supabase Free; no upgrade. Captcha is also currently disabled and remains an Auth residual risk.
3. Hosted Auth configuration: **PASS_READ / CONFIGURATION CAPTURED**, with explicit residuals: signup enabled, email confirmation required, minimum 12, complexity requirements true, TOTP enrollment/verification true, HIBP/Captcha/password-change reauthentication false, phone/WebAuthn false. Do not describe residual controls as enabled.
4. Worker Admin owner-consent / owner identity binding: **NOT PROVEN**. Same-user creator/operator fields do not constitute an independent approval record; no operator update was made.
5. Hosted PostgREST exposed schemas: **PASS**. Live Management API read confirms `private_cloudflare` is not exposed or in extra search path.
6. Independent human GitHub review: **NOT SATISFIED**. PR #142 has no review/threads; no independent APPROVED review exists. Owner-only self-review, if used under the single-account model, is not an independent review and must never be described as such.
7. Streamlit live runtime SHA/PID/process start/nine-file source bundle: **PASS** from existing app-generated evidence on this unchanged Production SHA; not rerun.
8. HOTFIX164.30 deployed-commit closure for the two existing Requests: **PASS** from existing independent evidence on this unchanged Production SHA; not rerun.
9. Cloudflare deployment/source/traffic/health evidence: **PASS** for active version ↔ exact-SHA mapping, 100% traffic and health; Analytics returned one row with 1 request / 0 errors / 0 subrequests. Cloudflare account-level plan, Billable Usage, Workers AI and Observability remain **PARTIAL / UNVERIFIED**. The improved Observability code is on PR #142 only and awaits review/merge plus a later genuine account report.

**PUBLIC BETA = NO-GO / BLOCKED.** Gates 1, 2, 4, 6 and the incomplete sub-items of gate 9 remain unresolved. A workflow success, empty billing records, an HTTP 403, a Free Supabase plan, a successful code test, or owner self-review cannot be substituted for missing Cloudflare account entitlements, billable/AI usage, separate owner consent, independent review, or complete Observability evidence.

### Safety / changes actually made
- Read-only account actions only for Cloudflare and Supabase. No database writes, Auth/RLS changes, ACL/operator changes, Cloudflare account or Worker changes, billing changes, token/secret/scope changes, worker deploys, traffic changes or provider inference.
- Only code changes are on PR #142's isolated branch; exact-head CI is green. Production source and CI remain unchanged.
- $0 policy preserved; no paid browser, paid API, upgrade or top-up.
- Daily automations remain enabled and on their existing schedules; this supplement is the new handoff checkpoint. Engineering remains the only writer of this baseline and Issue #79; Provider and Security remain report-only.


---

## OWNER GOVERNANCE CLARIFICATION — 2026-12-02 11:35 Asia/Riyadh

This clarification supersedes only the earlier treatment of Gate 6 as a mandatory independent-review blocker. It does not change technical security gates.

- The owner has explicitly stated that this is a single-account project and that the owner himself is the designated reviewer; the repository's self-review / different-approver restrictions were changed by the owner for that model.
- Therefore, do **not** ask for a second GitHub account, and do not block the project solely because a second independent reviewer is unavailable.
- Gate 6 is now classified as **OWNER-REVIEW-ONLY / INDEPENDENT REVIEW WAIVED BY OWNER**. This is a documented governance exception, not an independent approval and not a claim that an APPROVED review exists on PR #142.
- Continue to inspect diffs and exact-head CI before any merge. An owner-only process does not bypass branch protection, CI, production identity, security gates or explicit risk disclosure.
- For Gate 4, the owner has explicitly authorized this delegated project work in the current conversation. That constitutes owner consent for the current delegated scope, but it does not independently prove that the Supabase Auth identity recorded as operator/creator is bound to the verified project-owner identity in a persistent database approval record. Gate 4 therefore remains **PARTIAL — current delegated owner consent given; durable account-identity binding NOT PROVEN**. No production operator or database row was altered.
- The remaining Public Beta NO-GO items are the real technical/evidence gaps: Security Advisor SECURITY DEFINER risk acceptance/remediation, HIBP/Captcha residual controls, durable Worker Admin identity binding, and Cloudflare plan/billable/Workers AI/Observability evidence. Do not keep the waived independent-review criterion as a blocker, and do not erase the technical blockers.

---

## AUTHORITATIVE ENGINEERING CONTINUATION — 2026-12-02 11:52 Asia/Riyadh

This newest addendum supersedes older PR #142 / PR #143 and Cloudflare parser status below. It does not alter older historical evidence.

### Re-entry and current Production identity
- This continuation began by reading this permanent baseline first, then the actual latest Issue #79 comment #7339628506, then re-reading the live Production branch, open PR metadata, reviews/threads, and exact-head CI.
- Protected Production branch gitops-v0.4-final remains f055100b5d8dc07f0e5c50e8a809c9b39fcd6b22.
- Current exact-head Production CI #46828770424 remains SUCCESS; it was not repeated. No Production commit, release, merge or deploy occurred.
- Streamlit runtime gate 7 and HOTFIX164.30 closure gate 8 remain PASS from previously captured application-side/independent evidence bound to this unchanged Production SHA. No runtime/closure re-test was run; no fresh PID/start timestamp is claimed.

### Cloudflare controlled account read — verified evidence retained
- Owner-triggered controlled account read workflow #436857046: run #46839546423, completed SUCCESS, exact Production SHA f055100..., run #16.
- Sanitized report artifact #15584765029; archive SHA-256 bf5c3e77f13beef31386ccb53641364d3d7aaf7fb0bdf4c42adecd862b053e81; report SHA-256 7d15894e926f33c1d8de568574a5bb41d99ef5e68553366ab0a329975c63744d. Run ID and source SHA match; hashes independently recomputed.
- Active Worker ai-council-cloudflare-canary maps to the official successful Cloudflare Workers Builds check for exact current Production SHA/branch. One active serving version; mapping one-to-one; traffic total 100%; mismatches 0. Worker health HTTP 200 and service/release identity match.
- Last-24h Worker Analytics: HTTP 200, 1 returned row, totals for those returned rows: 1 request / 0 errors / 0 subrequests. This is not a billing meter or exhaustive account-level usage proof.
- Subscriptions and billing history returned 0 rows. Billable Usage remained HTTP 403 (UNVERIFIED_ALPHA_OR_PERMISSION). Workers AI usage remains UNVERIFIED. Empty rows and 403 do not mean Free plan, zero use or no charges.
- Account-level Workers entitlements require Account Read. Existing read token was not widened and no new scope/token was requested. Supabase org plan free/tier_free was read independently; it is not the Cloudflare plan.
- Workers AI official docs direct users to monitor Neuron use in the Workers AI dashboard; Workers Free includes 10,000 Neurons/day, but usage above that can incur Workers Paid charges at $0.011 / 1,000 Neurons. Actual Cloudflare account plan/usage remains unverified, so no inference/API test was made and the app adapter remains gated. Official references: https://developers.cloudflare.com/workers-ai/platform/pricing/ ; https://developers.cloudflare.com/api/resources/accounts/subresources/entitlements/methods/list/
- The canary source remains deliberately health-only; cloudflare/ai-council-cloudflare-canary/wrangler.jsonc explicitly sets root observability.enabled=false. The canary README says Observability was initially disabled to avoid unnecessary events. No setting was enabled or altered.

### PR #142 — Cloudflare settings/Observability and billing evidence
- PR #142 is Ready for Review / OPEN / UNMERGED, based on exact Production SHA f055100...; latest head 8d7723a62fa74f0b81ce34f3d9fdf91a301a9c7b.
- Branch-only code reads Cloudflare Worker /settings for documented usage_model and Observability settings, plus Billing Profile/Credits/Unpaid Invoice fixed GET endpoints. It retains typed booleans/rates/counts only; it does not export destination URLs/names, PII, payment instruments, invoice IDs/URLs/descriptions or exact amounts.
- Explicit root observability.enabled=false is represented as a fully observed disabled state (nested logging/tracing marked not configured while root is off); missing/malformed root data remains UNVERIFIED. This avoids treating optional nested fields as malformed when the root feature is explicitly off.
- Exact-head CI #46845100549: 1,131 passed / 3 skipped / 0 failed. Release ZIP sidecar matched; ZIP integrity PASS; uploaded artifact #15587165062, digest sha256:b47020c1de2fac823f6d896e51e2a1e04c484beeddb6ccfbb9e065c0907efdf7.
- No review/threads/approvals are claimed. Ready for Review is not an approval. The parser is not merged/deployed and no new Cloudflare account report has run using it. Thus actual account Observability remains UNVERIFIED until a genuine account report from this code reads /settings. The source declaration says disabled; actual Cloudflare response has not yet been captured by the updated parser.
- Existing token scope remains unchanged; Account Read not added. No Cloudflare Worker or account settings, deployment, traffic, billing, secret or token was altered.

### PR #143 — SECURITY DEFINER finding remediation validated in test only
- PR #143 is Ready for Review / OPEN / UNMERGED, based on exact Production SHA f055100...; head d01c0a1fa2c8582007f89dd44ddab07ae57ffebf.
- Proposed migration places the original privileged dispatcher behind private_cloudflare.worker_admin_dispatch_internal (still SECURITY DEFINER with fixed search_path), while preserving the public PostgREST function name/signature as a SECURITY INVOKER wrapper with pg_catalog search_path. Identity, non-anonymous user, operator/action allow-list, AAL2, payload, confirmation and audit checks remain in the internal implementation. authenticated receives private-schema USAGE and EXECUTE on only that one private function; no table privileges or lower-level function grants are added. anon, PUBLIC and service_role cannot EXECUTE the private function.
- Applied only to isolated Supabase test project ai-council-storage-test (pidcepvwsezdrlhxqksg), not Production. Updated manual pgTAP execution completed 27 assertions, final ok 27. Direct ACL verification: public wrapper SECURITY DEFINER=false; private dispatcher SECURITY DEFINER=true; authenticated wrapper/internal EXECUTE=true; anon/service_role/PUBLIC private EXECUTE=false; authenticated private-schema USAGE=true.
- Test-project Security Advisor after migration reports only auth_leaked_password_protection; the authenticated SECURITY DEFINER warning is no longer present in that test project.
- Exact-head GitHub AI Council CI #46844334124: 1,111 passed / 3 skipped / 0 failed, ZIP/SHA integrity PASS.
- Exact-head GitHub Supabase RLS database workflow #46844334098: 43 database assertions passed across 2 SQL test files, Result PASS.
- No Production database migration or ACL change was applied; no Edge Function was redeployed. Production Security Advisor finding therefore remains OPEN until a separately reviewed production migration is applied and read back. PR #143 has no submitted review or inline review threads; owner-only review governance is in effect, but no approval is claimed.
- No Cloudflare request was made from the private dispatcher, no operator enrollment was performed, no token/secret/permission was changed, and no provider inference or Worker operation was executed.

### Current nine-gate disposition
1. Security Advisor SECURITY DEFINER — OPEN in Production. A tested remediation exists on Ready-for-Review PR #143; it is not applied to Production.
2. HIBP/leaked-password protection — OPEN. Disabled on current Supabase Free plan; Captcha also disabled. No upgrade/paid action proposed. Password minimum remains 12, with lowercase/uppercase/digits/symbols required; TOTP enrollment/verification on; phone MFA/WebAuthn/password-change reauthentication off. No Auth setting was changed.
3. Hosted Auth configuration — PASS_READ. Live Management API read on the exact Production project captured actual values; residual controls above remain explicitly off.
4. Worker Admin owner consent / identity binding — PARTIAL / NOT PROVEN. The owner explicitly consented to the currently delegated project scope in chat; existing operator row creator/user values match, but there is no separate durable owner approval/verified owner-identity binding in Supabase. No operator row was altered.
5. Hosted PostgREST exposed schemas — PASS. Live Management API read confirms private_cloudflare is not exposed or in extra search path.
6. GitHub review governance — OWNER-REVIEW-ONLY / INDEPENDENT REVIEW WAIVED BY OWNER. No second account requested; no independent APPROVED review claimed. Diffs/exact-head CI still required before merge.
7. Streamlit runtime SHA/PID/process-start/source bundle — PASS from the previously captured app-generated report tied to unchanged Production SHA. No new PID/start timestamp or fresh app-side attestation is claimed in this continuation; existing report's process timestamp is historical, not a fresh process observation.
8. HOTFIX164.30 two-existing-Request deployed-commit closure — PASS from previous independent app-side verifier on this unchanged Production SHA. No tests repeated and no synthetic Request/Round/Bridge/provider call made.
9. Cloudflare — PARTIAL / UNVERIFIED. Active Version ↔ official build ↔ exact Production SHA mapping, 100% traffic and health are PASS; returned Analytics rows show 1 request / 0 errors / 0 subrequests. Account-level plan/entitlements, Billable Usage (403), Workers AI usage, and actual account Observability remain UNVERIFIED. PR #142 adds the privacy-safe parser but awaits Production merge and a subsequent genuine account report.

PUBLIC BETA = NO-GO / BLOCKED. Technical blockers are gate 1 in Production, gate 2/HIBP residual (plus Captcha off), gate 4 durable owner identity binding, and unresolved Cloudflare plan/billable/Workers AI/actual Observability. Gate 6 is not a blocker under the owner's explicit single-account governance exception; gates 7/8 remain preserved PASS.

### Engineering execution boundary and persistence
- Only two isolated, reviewable PRs changed code. Production branch remains at f055100...; no Production commit, merge, deploy, database/Auth/RLS/ACL/operator change, Cloudflare setting/traffic/billing/secret/token/scope change, or provider API call/inference occurred.
- Strict $0 policy preserved: no paid browser/credit use, upgrades, paid API or Cloudflare Workers AI inference.
- Engineering remains the sole writer of this acceptance baseline and Issue #79. Provider and Security automations remain report-only, schedules and enabled states unchanged. Updated prompt pointers are recorded in the subsequent Issue #79 checkpoint.
- Do not repeat existing successful Streamlit/HOTFIX164.30/Production CI checks without a relevant source change or regression.

### Next engineering action
- Preserve both Ready-for-Review PRs on the exact Production base; do not merge until the owner has inspected the combined scope/order. Do not deploy the proposed database migration to Production without its final reviewed migration plan and read-back/rollback path.
- After PR #142 is merged through the owner-approved process, run the existing controlled-account workflow once on the new exact Production SHA (or use its next genuine scheduled run) to capture /settings Observability plus billing/credits/unpaid-invoice reads. No account entitlement claim without Account Read. Workers AI usage must be read from the authenticated Cloudflare dashboard; never execute inference as a usage test.
- Streamlit PID/process-start refresh can only come from an app-generated attestation in a genuinely live Streamlit process. Do not manufacture a timestamp from GitHub CI, a static file, or a different container. Existing gate remains PASS only while Production SHA is unchanged.


---

## ENGINEERING CONTINUATION — 2026-12-02 (Asia/Riyadh)

This checkpoint records a new read-only continuation. It supersedes earlier references to PR #142's prior CI run and earlier account-read summaries where they conflict. It does not change Production.

### Mandatory re-entry order and source identity
- Followed the required order: this authoritative baseline first, then the latest actual Issue #79 comment (#7340087594), then live Production HEAD, open PR inventory, PR reviews/threads, and exact-head CI evidence.
- Protected Production branch `gitops-v0.4-final` remains exactly `f055100b5d8dc07f0e5c50e8a809c9b39fcd6b22`.
- Production exact-head CI #46828770424 remains SUCCESS (1,111 passed / 3 skipped / 0 failed; release ZIP and SHA checks passed). Its existing run was inspected, not repeated.
- No Production merge, commit, deploy, restart, database migration, Auth/RLS/ACL/operator change, token/secret/scope change, Cloudflare setting/traffic/billing change, or provider inference occurred.

### Current PR and exact-head CI census
- PR #142 is OPEN / READY FOR REVIEW / UNMERGED, based on exact Production SHA `f055100b5d8dc07f0e5c50e8a809c9b39fcd6b22`; head `8d7723a62fa74f0b81ce34f3d9fdf91a301a9c7b`. No submitted review or inline review thread exists.
- Its latest exact-head AI Council CI is newer than the previously recorded run: [#46845111200](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46845111200), SUCCESS; **1,131 passed / 3 skipped / 0 failed**. The log confirms release candidate SHA-256 sidecar verification and ZIP integrity. Artifact [#15586575896](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46845111200/artifacts/15586575896), GitHub digest `sha256:01d8927b7fec060edefc5f935aea8b1a958cd07585ef9627a7ec5c1f7631958e`; candidate ZIP SHA-256 reported by the workflow: `c8c6a97acb7d8611b9bc2a704e06cc4e8f344c7c815592e4e0d712092c5f8e19`.
- PR #142 code adds read-only Cloudflare Worker `/settings` and privacy-preserving Observability/billing projections. Parser unit tests prove that an explicit `observability.enabled=false` is represented as a known disabled state; missing/malformed settings remain UNVERIFIED. These are code/tests only. **No genuine account report has yet executed this updated parser**, since PR #142 is not merged/deployed.
- PR #143 is OPEN / READY FOR REVIEW / UNMERGED, based on the same exact Production SHA; head `d01c0a1fa2c8582007f89dd44ddab07ae57ffebf`. No submitted review or inline review thread exists.
- PR #143 exact-head AI Council CI [#46844334124](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46844334124): SUCCESS; **1,111 passed / 3 skipped / 0 failed**, release ZIP/SHA and ZIP integrity checks passed. Artifact #15586170983 digest `sha256:e5484edc15991164bfe54ad62c50a695e793ea4240f22483f7c0fbbe88fa6614`.
- PR #143 isolated local Supabase RLS workflow [#46844334098](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46844334098): SUCCESS; 43 database assertions across 2 SQL test files. Its migration/27 pgTAP checks remain test-project-only; Production SECURITY DEFINER finding remains OPEN.
- Other open PRs were re-fetched. Older items based on stale Production commits or expressly test-only/draft are not Production evidence and were not merged. Do not promote them as part of this checkpoint.

### Cloudflare actual account evidence — latest genuine report
- Current-SHA controlled account workflow run [#46839546423](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46839546423), source SHA exactly `f055100b5d8dc07f0e5c50e8a809c9b39fcd6b22`, completed SUCCESS. Sanitized report artifact [#15584765029](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46839546423/artifacts/15584765029); archive SHA-256 `bf5c3e77f13beef31386ccb53641364d3d7aaf7fb0bdf4c42adecd862b053e81`; report SHA-256 `7d15894e926f33c1d8de568574a5bb41d99ef5e68553366ab0a329975c63744d`.
- Worker `ai-council-cloudflare-canary`: one active serving version mapped one-to-one to the official Cloudflare Workers Builds check on the exact Production branch/SHA; active traffic split 100%; mismatches 0. Public `/health` HTTP 200 and service/release identity matched.
- Workers Analytics last-24h response returned one row; sums for returned rows: 1 request / 0 errors / 0 subrequests. This is a limited Analytics sample, not a complete account meter or Workers AI usage proof.
- Subscriptions and Billing History returned zero rows. This does **not** establish Free plan or no charges. Billable Usage endpoint returned HTTP 403 (`UNVERIFIED_ALPHA_OR_PERMISSION`). Cloudflare Account Entitlements requires Account Read, which was not present in the connected read token. No token scope was widened.
- Workers AI usage remains UNVERIFIED. No inference/API call was made as a usage test.
- Account-level plan, billable usage and actual Observability are still UNVERIFIED. The source `wrangler.jsonc` declares Observability disabled, but source configuration is not a substitute for a fresh account `/settings` response. PR #142's improved parser has not yet been run against the live account.
- No Cloudflare subscription/plan, account setting, Worker setting, traffic, billing, token, secret or permission was changed.

### Streamlit deployed-process fingerprint
- Gate 7 remains **PASS from the existing app-generated runtime report** tied to the unchanged Production SHA `f055100b5d8dc07f0e5c50e8a809c9b39fcd6b22`, including the prior PID/process-start/nine-file source-bundle evidence.
- No fresh PID/process-start attestation was generated in this continuation. The connected tools provide GitHub repository/workflow reads but no authenticated live Streamlit process-session read channel. A GitHub CI run, static source file or unrelated container cannot prove a live Streamlit PID/start timestamp; do not fabricate or relabel any such timestamp as fresh.
- Because the Production SHA did not change, the existing Streamlit gate and HOTFIX164.30 two-existing-Request closure gate 8 remain preserved PASS. Neither was rerun; no synthetic Request/Round/Bridge or provider activity was created.

### Security and nine-gate disposition
1. Production SECURITY DEFINER Advisor warning: **OPEN**. PR #143 is test-validated but unmerged; no Production migration applied.
2. Supabase HIBP/leaked-password protection and Captcha: **OPEN / disabled** on current Free plan; password minimum remains 12 with required character classes and TOTP enabled. No Auth setting changed.
3. Hosted Auth config read: **PASS_READ**, with explicit residuals (signup enabled, email confirmation required; HIBP/Captcha/password-change reauthentication disabled; phone MFA/WebAuthn disabled).
4. Worker Admin owner-consent to Auth-identity binding: **PARTIAL / NOT PROVEN**. Chat consent exists but no durable independently verified owner-identity binding in the operator record; no operator/DB write.
5. PostgREST schema exposure: **PASS**; private schema not exposed or in extra search path.
6. Review governance: **OWNER-REVIEW-ONLY / INDEPENDENT REVIEW WAIVED BY OWNER**. Do not request a second GitHub account; do not claim an independent APPROVED review exists.
7. Streamlit live runtime SHA/PID/process-start/nine-file bundle: **PASS from existing evidence on unchanged SHA**; no fresh process timestamp this turn.
8. HOTFIX164.30 two-existing-Request closure: **PASS from prior independent verifier on unchanged SHA**; no retest or new conversation lifecycle records.
9. Cloudflare: **PARTIAL / UNVERIFIED**. Active version/source/100%-traffic/health PASS; account plan/entitlements, Billable Usage, Workers AI and actual Observability remain UNVERIFIED.

**PUBLIC BETA = NO-GO / BLOCKED.** Gate 6 is waived under the owner's single-account governance. No other technical uncertainty is waived by that choice.

### Tool access and next safe sequence
- The connected GitHub integration exposes repository/file/PR/workflow GET reads but no GitHub Actions workflow-dispatch operation. There is no connected Cloudflare API action or authenticated live Streamlit process-read action.
- Do not use TinyFish, Firecrawl, paid browser sessions, wallet credits, dummy Production commits, or a bypass of the workflow's exact Production-ref/environment guard to force a new run.
- The existing controlled account workflow remains scheduled on the exact Production ref; inspect its next genuine run/artifact only after GitHub reports an actual run ID and exact source SHA. If a future workflow run reads the updated `/settings` parser after an owner-approved merge, record its actual response, including explicit disabled state. Do not claim it already occurred.
- To verify Account Entitlements, a supported read path with Account Read is required; do not widen token scopes or create credentials automatically. Workers AI usage must be read from the official account/dashboard or a supported read API; never call inference to generate usage.
- Fresh Streamlit PID/process-start requires a read-only application-generated attestation from the genuinely live Streamlit process. Do not restart/redeploy Production merely to obtain a timestamp.
- Preserve PR #142 and #143 open and unmerged until owner-reviewed scope/order and post-deployment evidence path are ready. A merge changes Production SHA and requires a new runtime fingerprint plus deployed-commit closure on the new SHA. PR #143 additionally requires a reviewed Production migration, exact ACL read-back and rollback path before apply.

### Daily automation and cost policy
- Engineering, Provider and Security automations were re-read and remain enabled on their existing daily schedules. Engineering remains the sole writer of this baseline and Issue #79; Provider and Security remain report-only.
- The previous Cloudflare dashboard-only monitoring task had expired on 2026-12-01 and was disabled. It is being replaced with a daily free-only evidence monitor restricted to existing GitHub/Cloudflare read results; it must not use paid browser/credits or mutate the account.
- Strict $0 policy preserved: no paid tools, paid fallback, upgrades, API inference, token/scope/secret or billing changes. No successful Production CI, Streamlit or HOTFIX closure tests were repeated.



---

## AUTOMATION CAPACITY CORRECTION — 2026-12-02 (Asia/Riyadh)

This correction supersedes only the sentence in the preceding checkpoint that implied a separate Cloudflare monitor had been re-enabled.

- The platform enforces a maximum of **three scheduled tasks** on this account. The attempt to re-enable the expired standalone Cloudflare automation returned `Your current plan allows only 3 scheduled tasks`; no fourth task was created and no active task was disabled to make room.
- The three existing automations remain enabled and their daily schedules are unchanged: Provider 08:00, Engineering 09:00, Security 10:00 (Asia/Riyadh).
- To preserve the daily Cloudflare check without exceeding the task limit, a dedicated Cloudflare read-only monitoring section was added and verified at the top of the existing Engineering automation. It checks the latest genuine controlled-account workflow/artifact and separately reports plan, billing, Billable Usage, Workers AI, Observability, Log Explorer, active version/source/traffic/health and Analytics.
- The separate expired Cloudflare dashboard task `Automation_96148afec6088191bafa1fd20e1e32e0` remains disabled; the older overlapping Observability task remains disabled. Neither is represented as active.
- Engineering remains the sole writer of this baseline and Issue #79. Provider and Security remain report-only. No schedules were changed, no paid tool/credit used, and no Production/account setting changed.


---

## AUTHORITATIVE ENGINEERING CHECKPOINT — 2026-12-02 (Cloudflare Analytics and Production Security)

This checkpoint supersedes older status notes only where they conflict with the latest evidence below. It is stored on the evidence-only branch; it does not change the protected Production application branch.

### Mandatory re-entry and source identity
- Read order was followed: current baseline first, then actual latest Issue #79 comment (#7340328602), then live Production branch, open PR inventory, exact-head CI and reviews.
- Production `gitops-v0.4-final` remains `f055100b5d8dc07f0e5c50e8a809c9b39fcd6b22`.
- Production app CI #46828770424 remains SUCCESS; it was not repeated. No Production application commit, merge, or Streamlit redeploy occurred.
- PR #142 and #143 remain OPEN / READY FOR REVIEW / UNMERGED on the exact current Production base. Neither has a submitted review nor inline review threads. Gate 6 remains OWNER-REVIEW-ONLY / INDEPENDENT REVIEW WAIVED BY OWNER.

### Production Supabase SECURITY DEFINER remediation — applied and read back
- The existing, isolated-test-validated PR #143 migration was applied to Production Supabase project `wzhsilufajemyqtednie` using the existing Supabase migration capability. Supabase remote migration history records version `20261202091508`, name `20261202084448_worker_admin_dispatch_invoker_wrapper`.
- The source migration is retained in PR #143 as `supabase/migrations/20261202091508_worker_admin_dispatch_invoker_wrapper.sql`; the filename timestamp matches the remote migration version so that a later source merge will not report a local/remote version mismatch.
- Read-after-write SQL verification:
  - Public `public.cloudflare_worker_admin_dispatch` is now SECURITY INVOKER (`prosecdef=false`), owned by postgres, fixed `search_path=pg_catalog`.
  - Internal `private_cloudflare.worker_admin_dispatch_internal` remains SECURITY DEFINER, postgres-owned, fixed `search_path=pg_catalog, auth, private_cloudflare`.
  - `authenticated` has EXECUTE only on the public wrapper and the single internal dispatcher required by it, and private-schema USAGE as required.
  - `anon`, `service_role` and PUBLIC have no EXECUTE on the internal dispatcher; anon/service_role have no private-schema USAGE.
  - No API role has SELECT on `private_cloudflare.worker_admin_operators`, `worker_admin_audit` or `worker_admin_allowlist`.
- Production project state: ACTIVE_HEALTHY. Production Security Advisor now reports only `auth_leaked_password_protection`; the prior `authenticated_security_definer_function_executable` warning is no longer present.
- This closes Gate 1 in Production. The migration changed Supabase DB security state, not the Streamlit application source/commit. No Worker API operation, operator enrollment, provider inference or Auth setting change was performed.
- PR #143 remains open and unmerged on base `f055100...`, head `51f49418935dfcef9065165d3a21b782bc647c82`. Exact-head AI Council CI #46849684489: 1,111 passed / 3 skipped / 0 failed; ZIP/SHA integrity PASS. Supabase RLS workflow #46849684638: SUCCESS. Isolated test project pgTAP 27 assertions and previous RLS run 43 assertions remain test-only evidence; Production readback above is the actual production closure.

### Production Supabase Auth / performance / ownership residuals
- Security Advisor has one remaining security finding: `auth_leaked_password_protection`. Native HIBP protection and CAPTCHA remain disabled on Supabase Free; no upgrade or paid action was taken. Signup remains enabled, email confirmation required, password minimum 12, lower/upper/digit/symbol complexity required, and TOTP enrollment/verification enabled. Password-change reauthentication, phone MFA and WebAuthn remain disabled. No Auth configuration was changed.
- Hosted Auth API read remains PASS_READ with those residuals explicitly listed. Supabase organization plan Free/tier_free applies to Supabase only, not Cloudflare.
- Security/Performance/Health Advisor coverage was complete. Health Advisor has no issues. Performance Advisor has two INFO foreign-key-index suggestions for `worker_admin_operators.created_by` and `.updated_by`; table has one row, heap 8 KiB / total 32 KiB, estimated live rows 1 / dead 0, no updates/deletes, and no measured reason to add indexes. No DDL/index was added.
- Worker Admin operator consent: the owner's chat authorization is explicit, but current Supabase Auth operator identity still has no GitHub identity link matching the GitHub owner account. A separate cryptographically verified cross-account binding has not been established. Gate 4 remains PARTIAL / NOT PROVEN; no operator row or owner-approval record was fabricated or altered.
- PostgREST private-schema exposure remains PASS; `private_cloudflare` is not exposed nor in the extra search path.

### PR #142 — privacy-safe Cloudflare account/billing/usage evidence
- PR #142 remains OPEN / READY FOR REVIEW / UNMERGED, exact base `f055100b5d8dc07f0e5c50e8a809c9b39fcd6b22`, current head `15d071b5b6a1e6495183ddfa6d70e513b8953ed1`.
- Current exact-head AI Council CI [#46852638257](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46852638257): **1,138 passed / 3 skipped / 0 failed**. Release archive and detached SHA sidecar passed; ZIP integrity passed. Candidate ZIP SHA-256 `27685809dc118536d964677c099d9404ca919820414254450c35e1d71edcb323`. Artifact #15589841541 digest `sha256:20e383ff2b8d3d8f0220ec2c67700e6ffd7f19af99cec75275b0499ca7b0aecd`.
- Exact-head push CI [#46852628559](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46852628559) also passed 1,138 / 3 / 0, with ZIP/SHA integrity. Artifact #15589517525 digest `sha256:6ca7712f0acc9915e45446e77b5fdd41da5400ceb7bbbd0e81d481855d4cc28b`.
- Fixed GET reads now include Worker `/settings` (typed usage_model and Observability), billing profile, billing credits, unpaid invoice, and account spend policies. The spend-policy helper exports counts, enabled Workers/Durable Objects usage-block/notification flags and coarse state labels; it excludes policy IDs/names, emails, exact threshold values and balances. Empty policy list does not imply zero charges or Free plan.
- Added account-level Workers AI daily Analytics read via Cloudflare GraphQL `aiInferenceAdaptiveGroups`, using the existing Account Analytics Read permission and a query-only POST for current UTC date. The projection keeps returned group count, totalNeurons estimate and optional count only. Empty groups are `NO_ROWS_RETURNED_NOT_ZERO_USAGE`; missing/malformed/error states fail closed. Model IDs, request sources and raw result are not exported. This is adaptive Analytics estimate, **not** the official billable-usage meter/invoice.
- The workflow resolves the live protected Production SHA independently and binds active Cloudflare Worker versions to the official Cloudflare Workers Builds check on that exact SHA; the diagnostic code SHA is never substituted for Worker source identity.
- The experimental owner-only diagnostic push route was attempted once as run #46850062031, but the job failed before runner assignment (`runner_id=0`), with no steps, logs or artifact. The exact pre-run blocker was not exposed; no environment rule was changed. The experimental push route was removed. The account workflow remains restricted to the protected Production branch for schedule/manual runs.
- **No genuine account workflow run has yet executed this latest PR #142 head.** Therefore the updated /settings, spend-policy and Workers AI GraphQL results remain code/test validated only, not live account readings. No current account plan/AI/Observability PASS is inferred from PR CI.

### Latest genuine Cloudflare account report and current pricing
- The last actual account read remains [run #46839546423](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46839546423) on the exact Production SHA, artifact [#15584765029](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46839546423/artifacts/15584765029). It proves the canary active Version ↔ official Cloudflare build ↔ exact Production SHA mapping, one serving Version, 100% traffic, /health HTTP 200 and identity match.
- Workers Analytics last 24h returned one row; sums for returned rows: 1 request / 0 errors / 0 subrequests. This is limited adaptive Analytics, not a billing meter or account-wide Workers AI result.
- Subscriptions and Billing History returned zero rows. This is not proof of no charges or of a Free plan. Billable Usage remains HTTP 403. Account Entitlements requires Account Read; current token was not widened. Cloudflare account plan remains UNVERIFIED.
- Workers AI account usage remains UNVERIFIED pending the new daily `aiInferenceAdaptiveGroups` query's first real Production account read. Independently, the canary Worker source itself has only GET/HEAD health responses and no Workers AI binding/inference call path; this establishes only that this specific canary does not invoke Workers AI, not that the whole Cloudflare account has zero AI usage.
- Actual canary `/settings` Observability state remains UNVERIFIED. Production source `wrangler.jsonc` declares root Observability disabled, but source config is not a live account read. PR #142 adds a root-disabled-aware parser; no account output from it exists yet.
- Cloudflare's pricing documentation changed effective **2026-12-01**: Free Observability includes 0.5 GB ingestion/day and seven-day retention; Paid includes 50 GB ingestion and 10 GB-month storage per billing cycle, with overage $0.25/GB ingestion and $0.10/GB-month storage. Legacy Log Explorer remains separate at $1/GB ingestion and 30-day retention. These are published plan terms, not evidence of this specific account's selected plan or usage. The workflow cannot verify account entitlement, ingest/storage usage or Log Explorer subscription from the prior 403/empty records.
- The account-wide Beta List Workers endpoint exposes observability settings but requires Workers Tail Read, Workers Scripts Read or Workers Scripts Write; these permissions are not part of the current read-only token and were not added. This endpoint was not called. The existing Worker Metadata Read-Only route remains scoped to the specific canary `/settings` read.

### Streamlit and HOTFIX164.30
- Streamlit runtime gate 7 remains PASS from prior app-generated live runtime evidence tied to unchanged Production SHA `f055100...`, including PID/process-start and nine-file source bundle fingerprint. No fresh PID/time was claimed in this checkpoint; there is no connected live Streamlit-session read action. Do not fabricate a new process timestamp.
- HOTFIX164.30 gate 8 remains PASS from prior independent exact-source verifier of the two existing explicit Requests on this unchanged Production SHA. No re-test, provider call, or synthetic Message/Request/Round/Bridge occurred.
- Because no Production application commit was made, the prior Streamlit and HOTFIX gates remain tied to the current unchanged app SHA. If PR #142 or #143 is later merged, a new runtime fingerprint and deployed-commit closure will be required for the resulting SHA; this is not grounds to rerun now.

### Nine-gate disposition
1. Production SECURITY DEFINER Advisor finding: **PASS — remediated in Production and read back**.
2. HIBP/CAPTCHA: **OPEN** — HIBP protection unavailable on current Supabase Free plan, CAPTCHA off; no paid upgrade or Auth change.
3. Hosted Auth config: **PASS_READ**, with residual controls listed above.
4. Worker Admin owner consent / verified Auth identity binding: **PARTIAL / NOT PROVEN**.
5. PostgREST private-schema exposure: **PASS**.
6. GitHub review model: **OWNER-REVIEW-ONLY / INDEPENDENT REVIEW WAIVED BY OWNER**; no second account required and no independent approval claimed.
7. Streamlit live runtime SHA/PID/process-start/source bundle: **PASS from existing app-generated evidence on unchanged Production SHA**; no fresh attestation in this checkpoint.
8. HOTFIX164.30 two-existing-Request deployed-commit closure: **PASS from prior independent evidence on unchanged Production SHA**; no rerun.
9. Cloudflare: **PARTIAL / UNVERIFIED** — active version/source/traffic/health PASS; plan, entitlements, Billable Usage, actual Workers AI daily analytics, complete account Observability usage and Log Explorer status remain unverified.

**PUBLIC BETA = NO-GO / BLOCKED.** Gate 6 is waived by owner governance; gates 7/8 remain PASS. The live SECURITY DEFINER risk is closed. Remaining blockers are HIBP/CAPTCHA residual security, durable owner identity binding, and Cloudflare account plan/billing/actual AI/Observability/Log Explorer evidence.

### Persistence and safety
- This is an evidence-only baseline update. Production application branch `gitops-v0.4-final` remains unchanged at `f055100...`.
- Production Supabase DB security migration described above is the only Production write in this checkpoint. No Auth setting, RLS policy, table/data, operator row, Cloudflare setting/deployment/traffic/billing, API token/secret/scope or provider configuration was changed.
- No inference/API test, paid service, Firecrawl/TinyFish browser credit, or paid subscription was used.
- The three active daily automations remain on their existing 08:00 Provider, 09:00 Engineering and 10:00 Security schedules (Asia/Riyadh); Engineering is the only writer of this baseline and Issue #79. Provider and Security remain report-only.

---

## AUTHORITATIVE ENGINEERING CONTINUATION — 2026-12-02 (post-12:28 verification)

This update records the latest read-only continuation after the prior 12:28 checkpoint. It supersedes earlier status only where current evidence below differs. The protected Production application branch and external service configuration were not changed.

### Mandatory source order and live references
- Read this current evidence-only baseline first at its head `0b5794e0b0fb325fd3d93f5e853f330529aaf2cd`, then the actual latest Issue #79 comment `#7341285355`, then Production `gitops-v0.4-final`, open PRs, reviews/threads, exact-head CI and the latest controlled-account run inventory.
- Production ref re-read: `f055100b5d8dc07f0e5c50e8a809c9b39fcd6b22`; it has not moved.
- Evidence branch before this update: `evidence/acceptance/20261201-f055100-live-streamlit-cloudflare` at `0b5794e0b0fb325fd3d93f5e853f330529aaf2cd`.
- No newer genuine controlled-account account-read exists after run [#46839546423](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46839546423). The only later run associated with that workflow is experimental diagnostic run [#46850062031](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46850062031), which failed before runner allocation and generated no job steps, account GETs, log or artifact. It is not a Cloudflare account report.

### Current open PRs and verification
- PR #142: OPEN / Ready for Review / UNMERGED, base `f055100b5d8dc07f0e5c50e8a809c9b39fcd6b22`, head `15d071b5b6a1e6495183ddfa6d70e513b8953ed1`. Exact-head AI Council CI [#46852638257](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46852638257) SUCCESS (1,138 passed / 3 skipped / 0 failed); exact-head push CI #46852628559 SUCCESS. Current reviews = 0; inline review threads = 0. It contains read-only Worker `/settings`, billing/profile/credits/unpaid invoice/spend-policy summaries and an Analytics-based daily Workers AI Neuron estimate. **None of those new readers has yet run against the actual Cloudflare account.** Its Analytics estimate is not a billable meter. Account plan/entitlement remains UNVERIFIED; Billable Usage remains 403.
- PR #143: OPEN / Ready for Review / UNMERGED, base exact Production SHA, head `51f49418935dfcef9065165d3a21b782bc647c82`. Exact-head AI Council CI #46849684489 SUCCESS (1,111 passed / 3 skipped / 0 failed); Supabase RLS workflow #46849684638 SUCCESS. Reviews = 0; inline review threads = 0. Its migration version `20261202091508` is ALREADY applied and live-verified in Production; do not apply it again.
- Other open PRs #136, #135, #134, #133, #128, #127, #118 and #112 remain on older base SHAs, not the current Production head. Do not promote/rebase/merge them as part of the Cloudflare evidence task; their historical green checks do not substitute for current-head acceptance.
- No production merge was performed in this continuation. PR #142 would advance the Streamlit source commit and may cause an app restart; without a direct application-generated runtime attestation channel available here, merging it now would invalidate the current source-bound Streamlit proof without a way to refresh PID/process-start safely. Keep it unmerged until a safe, genuine runtime-attestation path is available or the owner explicitly chooses the trade-off.

### Cloudflare latest proven and still-unverified fields
- Retain run #46839546423 / artifact #15584765029 as the latest genuine account evidence, exact source SHA `f055100...`: one active Worker serving version, one-to-one mapping to the official successful Cloudflare Workers Builds check for the exact Production SHA/branch, traffic split 100%, zero mismatches, and `/health` HTTP 200 with service/release identity matched.
- Analytics returned one adaptive row only (1 request / 0 errors / 0 subrequests for the returned rows). Do not call this an exhaustive traffic total, billing result, or Workers AI usage total.
- Subscriptions and Billing History each returned zero records; this does not prove Free plan/no charge. Billable Usage returned HTTP 403. Account Entitlements requires Account Read, which is not available in the current read token. No scope/token was widened. Cloudflare account Free/Paid status remains UNVERIFIED.
- Workers AI actual account usage remains UNVERIFIED. No inference was made. PR #142's `aiInferenceAdaptiveGroups` output is only an Analytics estimate, not official usage metering, and has not been run against the account.
- Actual Worker Observability and Log Explorer account state remain UNVERIFIED. The canary's checked-in root Observability setting is disabled, but source configuration is not a live account setting/usage read. The new PR #142 `/settings` parser has not executed on the account.
- Keep the existing Worker and account read-only; no additional permission, paid dashboard, API token, billing plan, Worker setting, traffic split or Log Explorer activation was changed.

### Streamlit and Production security
- Streamlit gate 7 remains PASS **only from the pre-existing application-generated attestation** tied to unchanged Production SHA `f055100...`: prior PID 291, process start `2026-11-30T19:30:27.607Z`, nine-file source bundle SHA-256 `b57f633cbe383dfd5d3c24fa61bbe2036a254083c32b6facfd5adea7dd9c4d7d`. This continuation did not observe a new live PID or process-start timestamp. No direct authenticated Streamlit process-read channel was available; a public page fetch did not expose a readable runtime report. Do not invent or claim a refreshed fingerprint.
- Because Production SHA is still unchanged, retain the existing Gate 7 PASS; if Production source changes, the prior attestation must not be carried forward to the new SHA.
- HOTFIX164.30 gate 8 remains PASS from the prior independent verifier on the same unchanged Production SHA; no retest or synthetic Request/Round/Bridge was generated.
- Supabase Production project `wzhsilufajemyqtednie` was read as ACTIVE_HEALTHY, Postgres 17.11. Migration history includes `20261202091508`.
- Current Security Advisor has only `auth_leaked_password_protection` WARN; the public authenticated SECURITY DEFINER finding remains CLOSED after readback. Direct privilege read: public `cloudflare_worker_admin_dispatch` is SECURITY INVOKER with fixed `search_path=pg_catalog`; private `worker_admin_dispatch_internal` remains SECURITY DEFINER with fixed `search_path=pg_catalog, auth, private_cloudflare`; anon/service_role/PUBLIC cannot execute the internal function; authenticated has only the specifically required execution rights.
- Performance Advisor has two INFO unindexed foreign-key suggestions on `private_cloudflare.worker_admin_operators`; Health Advisor returned no lints. No index/DDL change was made.
- Auth residuals remain: signup enabled, email confirmation required, minimum password length 12, complexity requirements true, HIBP false, Captcha false, TOTP enrollment/verification true, password-change reauthentication/phone MFA/WebAuthn false. No Auth setting was modified.
- Durable Worker Admin owner/Auth identity binding remains PARTIAL / NOT PROVEN; delegated consent in chat is not a persistent cryptographically verified link between GitHub owner and Supabase Auth operator identity.

### Current nine-gate decision
1. Production SECURITY DEFINER public Advisor finding: PASS / CLOSED by live read.
2. Leaked-password/HIBP and Captcha: OPEN / disabled.
3. Hosted Auth configuration visibility: PASS_READ with residual settings recorded above.
4. Durable Worker Admin owner/Auth identity binding: PARTIAL / NOT PROVEN.
5. PostgREST private-schema exposure: PASS.
6. Governance: OWNER-REVIEW-ONLY / INDEPENDENT REVIEW WAIVED BY OWNER; no independent approval is claimed.
7. Streamlit runtime fingerprint: PASS from prior application-generated evidence on unchanged Production SHA; no new PID/start attestation claimed.
8. HOTFIX164.30 closure: PASS from prior independent evidence on unchanged Production SHA; not rerun.
9. Cloudflare: PARTIAL / UNVERIFIED; active version/source/100%-traffic/health PASS, while account plan/entitlements, billable usage, actual Workers AI usage, actual Observability and Log Explorer remain unverified.

**PUBLIC BETA = NO-GO / BLOCKED.** Do not promote any UNVERIFIED or PARTIAL item to PASS.

### Automation and cost constraints
- Verified active daily tasks remain exactly three: Provider 08:00, Engineering 09:00, Security 10:00 Asia/Riyadh. Engineering is the sole writer of this baseline and Issue #79; Provider/Security are report-only. Cloudflare daily read-only check remains embedded in Engineering. The separate expired Cloudflare tasks remain disabled; do not create a fourth task.
- The existing Engineering task's first-priority instructions already direct the next run to fetch the current branch-relative baseline first, then newest Issue #79 comment, then Production/PRs/CI and newest genuine Cloudflare account artifact. Its next run remains 2026-12-03 09:00 Asia/Riyadh.
- Strict $0 preserved. No paid credits/tools, provider inference/API tests, scope/secret/token changes, Cloudflare account/Worker/traffic/billing/Observability/Log Explorer mutations, Supabase Auth/RLS/DB/operator changes, Production merge/deploy/restart, repeated successful tests, or synthetic conversation lifecycle writes occurred.


---

## CHATGPT PERSONAL MEMORY CAPABILITY CHECK — 2026-12-02

### Request and verification result
- The owner requested a direct, immediate, verifiable write of the AI Council project context into ChatGPT's personal Memory, while preserving this repository as the permanent authoritative record.
- The available connected-tool inventory was inspected for Memory, Saved Memories, Personalization and account-memory actions. **No ChatGPT Memory write or read/verification action is exposed to this assistant in this session.**
- The available `user_settings` actions only read/update accent color, appearance and personality; they do not expose Memory switches, Memory Summary contents, Saved Memories or a memory-write endpoint.
- Therefore a synchronous forced save and an independent read-back verification from this assistant are **NOT AVAILABLE**. Do not claim that a ChatGPT personal Memory item was successfully written, do not report it as PASS, and do not confuse conversation context or this GitHub commit with account Memory.
- OpenAI's current Memory help describes Memory as automatically updated and managed, with controls under **Settings → Personalization → Memory**. Where the Memory Summary editor is available, the account owner can type a correction/update in its text box; saved-memory behavior and controls vary by plan, region, platform and rollout. The summary is a high-level view and may not expose every remembered detail. Official documentation: https://help.openai.com/en/articles/8590148-memory-in-chatgpt
- The agent cannot inspect this account's live Memory toggle, open its Memory Summary UI, or read back the account's saved-memory database through any available connected action. User-side review/edit is the only supported path found for a direct visible check in this session.
 
### Durable repository record
- **GitHub persistence: VERIFIED** independently from ChatGPT Memory.
- Evidence-only branch: `evidence/acceptance/20261201-f055100-live-streamlit-cloudflare`.
- Pre-update baseline commit: `7d7c48d2ccc9991975cd56edacbb316842e8e28b`; pre-update file blob: `9b4a92f2abe95b44fb911dcb9ed49540ebd31dc9`.
- Production `gitops-v0.4-final` was directly re-read and remains `f055100b5d8dc07f0e5c50e8a809c9b39fcd6b22`; no production source change was made.
- The newest actual Issue #79 comment before this update was `#7341626374` (2026-12-02 09:52:50Z); it was re-fetched from the paginated comments collection and confirmed as the latest comment.
- This is a documentation-only evidence-branch update. No production code, account setting, Memory toggle, token, secret, automation schedule, provider, Cloudflare, Supabase, Streamlit or billing configuration was modified. No paid tool or external credits were used.
- Acceptance state for this request: **ChatGPT Personal Memory direct write/read-back = NOT AVAILABLE FROM CURRENT AGENT TOOLING**; **GitHub authoritative baseline persistence = VERIFIED**.
- At each continuation, re-read the latest baseline branch/file and actual newest Issue #79 comment before relying on prior checkpoint data. The repository remains the authoritative project source if ChatGPT Memory is unavailable or omits details.


---

## ENGINEERING CONTINUATION — 2026-12-02 14:13 Asia/Riyadh

This is an evidence-only checkpoint. It records fresh read-only GitHub state and an inspection of the existing Cloudflare account artifact. It does not supersede any field as PASS unless the evidence below explicitly supports that status.

### Mandatory source refresh
- Read this current baseline from evidence branch `evidence/acceptance/20261201-f055100-live-streamlit-cloudflare` first (pre-update head `0d636f59ba8a79bbe011a4d68d4ba733fda3c646`).
- Re-fetched all Issue #79 comments. Newest comment before this checkpoint: `#7341846571` (Personal Memory capability note).
- Protected Production branch `gitops-v0.4-final` was directly re-read: `f055100b5d8dc07f0e5c50e8a809c9b39fcd6b22`; commit and branch are unchanged.
- Production branch API response reports protected=true. No Production ref update, app deployment, Streamlit restart or merge occurred.

### Current open PR inventory
- PR #142 OPEN / Ready for Review / UNMERGED. Base = current Production SHA `f055100...`; head = `15d071b5b6a1e6495183ddfa6d70e513b8953ed1`. Exact-head AI Council CI run [#46852638257](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46852638257) SUCCESS; exact-head push CI [#46852628559](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46852628559) SUCCESS. The baseline records 1,138 passed / 3 skipped / 0 failed for the PR CI. Reviews = 0; inline review threads = 0.
- PR #143 OPEN / Ready for Review / UNMERGED. Base = current Production SHA `f055100...`; head = `51f49418935dfcef9065165d3a21b782bc647c82`. Exact-head AI Council CI [#46849684489](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46849684489) SUCCESS; Supabase RLS workflow [#46849684638](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46849684638) SUCCESS. Reviews = 0; inline review threads = 0. The Production migration version `20261202091508` was already applied/read back; do not apply it again.
- Other open PRs #136, #135, #134, #133, #128, #127, #118 and #112 remain on older base SHAs (`20c0a34...`, `487fd1d...`, `9bb006b...`, or `b4883ff...`), not the current Production head. Do not rebase, merge, promote or retest them as part of this Cloudflare evidence task.
- Do not merge #142 or #143 in this checkpoint. A Production SHA advance would invalidate the existing source-bound Streamlit PID/process-start evidence unless a genuine new application runtime attestation is available. The GitHub connector in this session exposes read actions for Actions and no workflow-dispatch action.

### Latest genuine Cloudflare account evidence — artifact inspection
- Re-read controlled-account run [#46839546423](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46839546423): event `workflow_dispatch`, conclusion SUCCESS, head branch `gitops-v0.4-final`, exact source SHA `f055100...`, created `2026-12-02T08:14:57Z`.
- Downloaded and inspected artifact [#15584765029](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46839546423/artifacts/15584765029); its GitHub digest is `sha256:bf5c3e77f13beef31386ccb53641364d3d7aaf7fb0bdf4c42adecd862b053e81`. It contains only the sanitized `AI_COUNCIL_CONTROLLED_ACCOUNT_ACCEPTANCE.json` report.
- Proven for the specific canary Worker: one active serving Version, 100% traffic, one-to-one mapping to the successful official Cloudflare Workers Builds check for Production branch/SHA `f055100...`, no mismatch, and `/health` HTTP 200 with service/release identity match. This is current active-version-to-live-traffic/source evidence for this canary, not a statement about every Worker in the account.
- Cloudflare adaptive Analytics returned one row in the 24-hour window: returned-row sums = 1 request / 0 errors / 0 subrequests. It is not an exhaustive traffic total or billing meter.
- Worker script settings endpoint returned HTTP 200, but did not return the root `observability` object or `observability.enabled`. Status remains `UNVERIFIED_INCOMPLETE_OBSERVABILITY_SETTINGS`; do not infer disabled from absent fields or from checked-in `wrangler.jsonc`.
- Subscriptions and Billing History each returned HTTP 200 with zero records. These empty lists do not prove Free plan, no bill, no charges or no future liability. Billable Usage returned HTTP 403 (`UNVERIFIED_ALPHA_OR_PERMISSION`). Cloudflare account plan/entitlements remain UNVERIFIED.
- Workers AI account usage remains UNVERIFIED in this artifact. No Workers AI inference or provider inference was executed.
- The later diagnostic workflow run [#46850062031](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46850062031) failed before runner allocation (`runner_id=0`), with no steps, account GETs, log or artifact. Do not retry it or bypass the environment/branch guard.
- PR #142 adds a query-only daily `aiInferenceAdaptiveGroups` Neuron estimate plus fixed GET readers for Worker settings and billing/spend-policy summaries under existing scopes. Its exact-head CI is green, but those new readers have not run against the actual account. Adaptive Analytics is an estimate, not the official billable meter. Account Read was not added; no token/scope was widened.
- The Production controlled-account workflow still has `workflow_dispatch` and a daily schedule at `15 7 * * *` (10:15 Asia/Riyadh), with a job guard requiring `refs/heads/gitops-v0.4-final` and the existing `acceptance-readonly` environment. This session's GitHub connector exposes GET/read operations but no workflow-dispatch operation. No guard/environment bypass or alternate trigger was attempted.

### Security, Auth, Streamlit and governance gates
1. Public Production SECURITY DEFINER Advisor finding: **PASS / CLOSED** by the existing Production migration/readback; do not treat the private restricted internal implementation as an exposed public finding.
2. HIBP leaked-password protection and CAPTCHA: **OPEN / disabled** on the current Supabase Free configuration. No paid upgrade or Auth mutation.
3. Hosted Auth settings: **PASS_READ with residuals**. The latest real report shows signup enabled, email confirmation required, password minimum 12 (not 14), lowercase/uppercase/digit/symbol required, HIBP false, CAPTCHA false, TOTP enrollment/verification enabled, and phone MFA/WebAuthn/password-change reauthentication disabled. No Auth changes.
4. Durable Worker Admin owner ↔ Supabase Auth identity binding: **PARTIAL / NOT PROVEN**. Chat consent is not a persistent cryptographically verified identity binding; no operator row was fabricated or changed.
5. PostgREST private schema exposure: **PASS** in the retained read evidence; private schema is not exposed or included in extra search path.
6. Governance: **OWNER-REVIEW-ONLY / INDEPENDENT REVIEW WAIVED BY OWNER**. PRs #142/#143 have no submitted reviews or inline threads. No independent approval is claimed.
7. Streamlit runtime fingerprint: **PASS only from prior app-generated attestation on unchanged SHA `f055100...`** (PID/process-start/nine-source bundle previously recorded). This checkpoint did not observe a new PID/start time and does not claim a refreshed attestation.
8. HOTFIX164.30 deployed-commit closure: **PASS from the prior independent evidence on unchanged SHA `f055100...`**. No repeat test or synthetic lifecycle record.
9. Cloudflare: **PARTIAL / UNVERIFIED**. Specific canary active Version/source/100%-traffic/health mapping = PASS; plan/entitlements, official billable usage, Workers AI actual usage, complete live Observability settings/usage and Log Explorer entitlement/status remain UNVERIFIED.

**PUBLIC BETA = NO-GO / BLOCKED.** Do not relabel any partial or unverified item as PASS.

### Automation state and no-duplicate policy
- Current task inventory is exactly three enabled daily tasks: API Provider monitoring (next 2026-12-03 08:00 Asia/Riyadh), AI Council Engineering (next 2026-12-03 09:00), and Security/Public Beta (next 2026-12-03 10:00). The two historic standalone Cloudflare monitoring tasks are disabled/expired. Cloudflare daily inspection remains embedded in the Engineering task. Do not create a fourth automation or alter schedules.
- Engineering remains the only automation authorized to write this baseline and Issue #79; Provider and Security remain report-only.
- This turn recorded the evidence directly and did not launch a parallel Engineering automation run, avoiding competing writers. No successful unit/browser/voice/provider test was repeated.

### ChatGPT personal Memory — this session's update
- The `bio.update` Memory tool accepted a project-continuity update in this session; the tool returned `Model set context updated`.
- No separate account Memory read-back action is exposed, so the update is recorded as **WRITE ACCEPTED / READ-BACK NOT AVAILABLE**, not as independently read-back verified. GitHub remains the authoritative project record.

### Safety and cost
- Strict $0 preserved. No paid service/credits, provider inference, Workers AI inference, Cloudflare/Supabase setting write, token/scope/secret change, billing change, operator enrollment, Worker deploy/traffic mutation, Production merge/deploy/restart, or application lifecycle write occurred.
- This checkpoint is evidence-only and is committed to the evidence branch, never to `gitops-v0.4-final`.


---

## ENGINEERING CONTINUATION — 2026-12-02 (post-14:13 Riyadh verification)

This is an evidence-only follow-up to Issue #79 comment #7343703158. It records the additional exact PR/automation census and a fresh inspection of the GitHub Actions inventory. It does not change the protected Production branch.

### Source order and source identity
- Read the evidence-only baseline at commit `723068ff60023db3f122b0108bb9aba18a29e71a` (blob `eb7995c48b89cf71ab6275f29acc96c58c80c68d`) before reading the actual newest Issue #79 comment `#7343703158`.
- Re-read the current protected Production branch `gitops-v0.4-final`: `f055100b5d8dc07f0e5c50e8a809c9b39fcd6b22`. It remains unchanged.
- The newest actual Issue #79 comment at the start of this follow-up was `#7343703158` (2026-12-02T11:17:28Z / 14:17:28 Asia/Riyadh).
- The evidence branch and file are the only intended write targets for this checkpoint. Do not infer a Production change from an evidence-branch commit or CI run.

### Current open PR inventory — exact bases/heads
- Ten PRs remain open and unmerged.
- PR #142: OPEN / READY FOR REVIEW; base Production SHA `f055100b5d8dc07f0e5c50e8a809c9b39fcd6b22`; head `15d071b5b6a1e6495183ddfa6d70e513b8953ed1`. Exact-head AI Council CI #46852638257 and push CI #46852628559 SUCCESS; the recorded exact-head regression count is 1,138 passed / 3 skipped / 0 failed, with ZIP/SHA integrity PASS. Reviews = 0; inline review threads = 0. This verifies code and tests only, not account execution.
- PR #143: OPEN / READY FOR REVIEW; base Production SHA `f055100b5d8dc07f0e5c50e8a809c9b39fcd6b22`; head `51f49418935dfcef9065165d3a21b782bc647c82`. Exact-head AI Council CI #46849684489 SUCCESS (1,111 passed / 3 skipped / 0 failed); Supabase RLS workflow #46849684638 SUCCESS. Reviews = 0; inline review threads = 0. Its Production migration `20261202091508` is already applied and read back. Do not reapply it.
- The other eight open PRs are based on older Production SHAs and are not current-head evidence: #135 (base `20c0a34...`, head `2aebe972...`), #136 (base `20c0a34...`, head `712d89fe...`), #134 (base `20c0a34...`, head `23fde462...`), #133 (base `20c0a34...`, head `e178e3da...`), #128 (base `487fd1d...`, head `88195a33...`), #127 (base `487fd1d...`, head `90e15729...`), #118 (base `9bb006b...`, head `f0290f48...`), and #112 (base `b4883ff...`, head `f33a0f3a...`). Keep them open/unmerged; do not automatically rebase, merge, promote or rerun their historical checks.
- No review submissions or inline threads were found for PR #142 or #143. The current owner-only review model remains as recorded; do not claim an independent approval.

### Cloudflare controlled-account workflow — no newer genuine account report
- The last genuine controlled-account run remains #46839546423: workflow `AI Council Controlled Account Acceptance (read-only)`, run 16, event `workflow_dispatch`, SUCCESS, created `2026-12-02T08:14:57Z`, exact Production source SHA `f055100b5d8dc07f0e5c50e8a809c9b39fcd6b22`.
- Its sanitized artifact #15584765029 is present and unexpired; size 2,414 bytes; SHA-256 `bf5c3e77f13beef31386ccb53641364d3d7aaf7fb0bdf4c42adecd862b053e81`.
- For the specific canary Worker only, the report proves one active serving Version mapped to the successful official Cloudflare build for exact Production branch/SHA, traffic split 100%, no mapping mismatch, and `/health` HTTP 200 with matching release/service identity.
- The same report did **not** return the root `observability` object or `observability.enabled`; actual account Observability remains UNVERIFIED. The Worker script settings endpoint's HTTP 200 does not close the missing-fields gap.
- Cloudflare Subscriptions and Billing History each returned zero records; this is not proof of Free plan, no bill, no charge or no future liability. Billable Usage returned HTTP 403. Account Entitlements requires Account Read, which was not granted. Account plan/entitlements and official billable usage therefore remain UNVERIFIED.
- Workers AI account usage remains UNVERIFIED. The 24-hour adaptive Analytics sample contained one returned row (1 request / 0 errors / 0 subrequests); this is neither an exhaustive traffic count nor a Workers AI billable meter.
- PR #142's new Worker `/settings`, billing/spend-policy and daily `aiInferenceAdaptiveGroups` readers remain code/test evidence only; no genuine account workflow has consumed that head yet. The Analytics projection is an estimate, not an invoice or official billable meter.
- Diagnostic run #46850062031 failed before runner allocation; its job has no usable account evidence, and no account GET result/artifact was produced. Do not retry the diagnostic push route or bypass the exact Production-ref/environment guard.
- The account workflow remains protected to run on `gitops-v0.4-final` by schedule/manual dispatch. The connected GitHub actions available in this session expose read operations, not a workflow-dispatch operation. Do not use dummy commits, alternate triggers, branch/environment bypass, broader credentials or extra token scopes to force a read.

### Streamlit runtime fingerprint and HOTFIX164.30
- Production SHA remains `f055100...`, so preserve Gate 7 PASS only from the existing app-generated attestation: runtime SHA matched Production; PID 291; process start `2026-11-30T19:30:27.607Z`; nine-source bundle SHA-256 `b57f633cbe383dfd5d3c24fa61bbe2036a254083c32b6facfd5adea7dd9c4d7d`.
- No new live PID/process-start attestation was obtained here. Do not claim a refreshed runtime observation. If Production source changes, this old fingerprint cannot be carried to the new SHA.
- HOTFIX164.30 Gate 8 remains PASS from prior independent verification on the same unchanged Production SHA; do not rerun or generate synthetic Message/Request/Round/Bridge records.

### Automation inventory and permissions
- Five saved automations exist; exactly three are enabled and two expired standalone Cloudflare tasks remain disabled.
- Enabled tasks remain unchanged: Provider monitoring at 08:00, Engineering at 09:00, Security/Public Beta at 10:00, all Asia/Riyadh. Their next runs are 2026-12-03 at those same times.
- Engineering task `Automation_47dfcab693cc819181915f7498af1219` remains the sole writer of the permanent baseline and Issue #79. Provider task `Automation_23faf3bbda7081918aff464ea39b3b9a` and Security task `6af2e67dd9b481918a6478b70cf1e1b7` remain report-only.
- Cloudflare monitoring remains embedded in Engineering; do not create a fourth task or enable either expired standalone Cloudflare task.
- This follow-up did not start a parallel Engineering automation run, to avoid a competing writer. The existing schedule and roles are preserved.

### Nine-gate decision
1. Production public SECURITY DEFINER Advisor finding: PASS / CLOSED by Production migration/read-back. Do not reapply the migration.
2. HIBP leaked-password protection and CAPTCHA: OPEN / disabled on the current Supabase Free configuration; no upgrade or Auth mutation.
3. Hosted Auth settings: PASS_READ with residual settings recorded in the preceding authoritative checkpoint.
4. Durable Worker Admin owner ↔ Supabase Auth identity binding: PARTIAL / NOT PROVEN.
5. PostgREST private-schema exposure: PASS.
6. Governance: OWNER-REVIEW-ONLY / INDEPENDENT REVIEW WAIVED BY OWNER; no independent approval is claimed.
7. Streamlit runtime fingerprint: PASS from prior exact-SHA app evidence only; no fresh PID/process start.
8. HOTFIX164.30 deployed-commit closure: PASS from prior exact-SHA evidence; not repeated.
9. Cloudflare: PARTIAL / UNVERIFIED. The specific canary's active version/source/100%-traffic/health mapping is PASS; account plan/entitlements, Billable Usage, Workers AI actual usage, live Observability fields/usage, and Log Explorer status remain UNVERIFIED.

**PUBLIC BETA = NO-GO / BLOCKED.** Do not promote partial or unverified evidence to PASS.

### Cost, privacy and non-mutation record
- Strict $0 maintained. No paid tool/credit, provider API/inference, Workers AI inference, Cloudflare account/Worker/settings/traffic/billing mutation, token/scope/secret change, Supabase Auth/RLS/DB/ACL/operator mutation, Production merge/deploy/restart, or repeated successful test occurred.
- No production application branch update was made. This checkpoint is documentation-only on the evidence branch.


---

## DAILY AUTOMATION INSTRUCTION REFRESH — 2026-12-02

- Refreshed the instruction prompts of the three existing enabled daily tasks with a new highest-priority pointer block: read the current branch-relative baseline first, then the actual newest Issue #79 comment, then Production/PR/review/exact-head CI/latest genuine Cloudflare account evidence.
- Updated task IDs:
  - Engineering sole writer: `Automation_47dfcab693cc819181915f7498af1219`.
  - Provider report-only: `Automation_23faf3bbda7081918aff464ea39b3b9a`.
  - Security/Public Beta report-only: `6af2e67dd9b481918a6478b70cf1e1b7`.
- Verified all three update operations succeeded. Enabled states, recurrence rules and next-run times were preserved: Provider 2026-12-03 08:00, Engineering 2026-12-03 09:00, Security 2026-12-03 10:00 (Asia/Riyadh).
- Two expired standalone Cloudflare tasks remain disabled. Cloudflare read-only monitoring remains embedded in Engineering; no fourth task was created.
- Role boundaries remain unchanged: Engineering is the only task allowed to write the baseline and Issue #79; Provider and Security remain report-only.
- No immediate parallel Engineering automation run was started because this continuation itself completed the Engineering write; this avoids competing writers and duplicate checkpoints.
- This is an automation-instruction update only. No schedule, workflow, Production branch, Cloudflare/Supabase account, secret, token, permission, billing, provider or application setting was changed.


---

## AUTHORITATIVE ENGINEERING CONTINUATION — 2026-12-02 (post-Production PR #142 merge and fresh evidence)

This checkpoint supersedes stale Production/PR/runtime/Cloudflare statements above wherever the exact evidence below differs. It is written only to evidence branch evidence/acceptance/20261202-f2d0fd3-live-beta-gates, which is based on exact current Production SHA f2d0fd3ac77d0d9f2c80576997f025fcd3e5af3d. It does not change the protected Production branch.

### Mandatory source refresh and current source identity
- The previous current Baseline was read first at evidence branch commit 1b11787e5dcec4407d2184811af9ce6b40e21914.
- The actual newest Issue #79 comment before this checkpoint was #7343802170; it was re-fetched live. This checkpoint supersedes its old PR/account/runtime state.
- Protected Production gitops-v0.4-final now points to f2d0fd3ac77d0d9f2c80576997f025fcd3e5af3d; branch reports protected=true. This is the squash merge of PR #142 only. PR #142 was explicitly authorized by the owner in this conversation and merged at 2026-12-02T11:33:47Z. No other PR was merged.
- PR #143 remains OPEN / unmerged, base SHA f055100b5d8dc07f0e5c50e8a809c9b39fcd6b22, head 51f49418935dfcef9065165d3a21b782bc647c82, with zero reviews and zero inline review threads. Other open PRs #136/#135/#134/#133/#128/#127/#118/#112 remain based on older Production SHAs and are not current-head evidence. Do not merge, retarget or rebase them without a new specific authorization.
- PR #142 is CLOSED/MERGED; merge SHA exactly equals Production HEAD. This confirms production source identity, not successful account billing or a full deployment closure.

### Fresh Streamlit runtime attestation — Gate 7
- Owner supplied a fresh live screenshot from the production Streamlit app.
- Runtime checkout SHA: f2d0fd3ac77d0d9f2c80576997f025fcd3e5af3d, source git_rev_parse_HEAD; equals the protected Production HEAD.
- Application displays Runtime Match=True.
- Process identifier: PID 287.
- Process creation time: 2026-12-02T11:42:21Z (14:42:21 Asia/Riyadh), source linux_procfs.
- Gate 7 = PASS for exact Production SHA f2d0fd3... based on application-generated live evidence.
- The screenshot did not include the nine-source source-bundle SHA-256 or complete deployment-attestation JSON. Do not claim that the complete HOTFIX164.30 source-bundle closure is proven from this screenshot alone.

### Exact-head CI and workflow inventory
All of the following completed on exact SHA f2d0fd3...:
- AI Council CI run #46872448642: SUCCESS; 1,138 passed / 3 skipped / 0 failed; release candidate ZIP and detached SHA-256 sidecar passed. Its own attestation explicitly says live_deployment_closure_proven=false.
- HOTFIX164.15 run #46872448442: SUCCESS for its regression/package job; the job Publish only after explicit final-closure evidence was SKIPPED.
- HOTFIX164.16 run #46872448655: SUCCESS.
- HOTFIX164.17 run #46872448583: SUCCESS.
- Production Status Report #46872607215: workflow SUCCESS; its report recorded zero provider API calls and zero repository mutations.
- No successful regression/browser/voice test was repeated beyond the exact-head CI workflows triggered by the already-authorized PR #142 merge.

### Fresh Cloudflare and Supabase controlled-account report — run #46872678704
- Workflow: AI Council Controlled Account Acceptance (read-only), run #46872678704; event workflow_dispatch; exact source ref refs/heads/gitops-v0.4-final; source SHA f2d0fd3...; job SUCCESS.
- Sanitized artifact: #15599091450, 3,165 bytes, SHA-256 75ce1964547c19119da9e190c1bac98d6545d3f1618d8412dcb934828303931a.
- Internal account report: overall_status=PARTIAL_UNVERIFIED, report SHA-256 11b65feed7b4466817b07399e1c1210a4259b7add86e4b6e8ac5629c9e79f825. Do not describe this workflow's green conclusion as a full Cloudflare acceptance PASS.

#### Cloudflare deployment/source/traffic — verified for the specific canary only
- One active serving Version, 100% traffic split, exact mapping to a successful GitHub Cloudflare Builds check attached to Production branch gitops-v0.4-final and exact SHA f2d0fd3...; active-version/source mapping PASS.
- Canary /health: HTTP 200; ok=true; service and release identities match.
- 24-hour Workers adaptive Analytics: 3 returned rows, returned-row sums 3 requests / 0 errors / 0 subrequests. This is not an exhaustive account traffic total or a billing meter.
- Worker usage_model=standard is a Worker execution mode, not an account Free/Paid plan.
- The app UI's text Verified zero-cost Free #1 is based on the local manual attestation flags CLOUDFLARE_WORKERS_FREE_PLAN_CONFIRMED and exact account-ID equality. It is an operator-provided assertion, not an independent account-plan API result. The account report does not verify Workers Free plan status. Do not relabel the account Free-plan gate PASS from this UI text.
- The selected model @cf/zai-org/glm-4.7-flash is listed by Cloudflare as available on Workers Free; model eligibility does not prove the account itself is on Workers Free. Cloudflare's published Workers AI Free allowance is 10,000 Neurons/day; overage on a Paid plan can incur charges. Official references: https://developers.cloudflare.com/workers-ai/platform/pricing/ and https://developers.cloudflare.com/workers-ai/models/

#### Cloudflare billing, Workers AI and Observability — still not proven
- Subscriptions GET 200 / 0 records and Billing History GET 200 / 0 records. Empty arrays do not establish Free plan, no charges, or no future liability.
- Billing Profile GET 404; unpaid-invoice GET 404; both UNVERIFIED.
- Credits GET 200 but has_record=false; exact balance not returned.
- Spend Policies GET 200; zero policy rows and no Workers/Durable Objects usage-block or notification policies. This does not establish absence of charges or Free status.
- Official Billable Usage GET 403; billable_usage_status=UNVERIFIED_ALPHA_OR_PERMISSION. Workers AI metered usage remains UNVERIFIED.
- Workers AI adaptive Analytics GraphQL HTTP 200 but zero rows for UTC date 2026-12-02; status NO_ROWS_RETURNED_NOT_ZERO_USAGE; no Neuron or inference count returned. Zero rows are not proof of zero use.
- The official Worker script-settings GET returned HTTP 200, but its result omitted the root observability object and observability.enabled; both remain UNVERIFIED. The alternate Worker settings GET returned usage_model=standard and no Observability configuration. Missing fields cannot be interpreted as disabled.
- Observability plan, account entitlement, daily ingestion/storage quantity, 7-day retention, Log Explorer entitlement/subscription and actual usage remain UNVERIFIED. Cloudflare documents the script-settings response as containing optional observability; the actual response did not return it: https://developers.cloudflare.com/api/resources/workers/subresources/scripts/subresources/settings/methods/get/
- Cloudflare's Observability datasets and plan limits are documented separately from Log Explorer. Effective 2026-12-01 Cloudflare documents Free Observability allowance as 0.5 GB/day and 7-day retention; Log Explorer Legacy is a separate paid add-on at $1/GB ingested with 30-day retention. These are published terms, not proof of this account's entitlement or usage. Official references: https://developers.cloudflare.com/observability/logs/datasets/ and https://developers.cloudflare.com/workers/observability/pricing/

#### Supabase Auth/PostgREST and security — fresh reads
- Production project ai-council-storage-prod remains ACTIVE_HEALTHY, Postgres 17.11. Migration version 20261202091508 is applied/read back; do not reapply it.
- Auth configuration GET 200: signup enabled (signup_disabled=false), email confirmation required, minimum password length 12 (not 14), lower/upper/digit/symbol requirements true, HIBP leaked-password protection false, CAPTCHA false, TOTP enrollment/verification true, phone MFA/WebAuthn/password-change reauthentication false. Auth configuration read itself = PASS_READ, with these residuals.
- Production Security Advisor now reports only auth_leaked_password_protection. The prior public authenticated SECURITY DEFINER warning is CLOSED. Direct live SQL verified public cloudflare_worker_admin_dispatch is SECURITY INVOKER with fixed search_path=pg_catalog; private worker_admin_dispatch_internal remains SECURITY DEFINER with fixed search_path=pg_catalog, auth, private_cloudflare, and anon/service_role cannot execute it. Do not report the SECURITY DEFINER warning as still open or reapply the migration.
- PostgREST GET 200: public exposed as expected, private_cloudflare not exposed and not in the extra search path. Gate 5 = PASS.
- Operator aggregate (no secrets or personal profile values): exactly one enabled operator record; one email identity, no GitHub identity; zero GitHub identities matching the repository owner account ID. worker_admin_operators has user_id, created_by, updated_by, but no durable GitHub subject/consent field. Existing row was self-created. Gate 4 remains PARTIAL / NOT PROVEN. Do not manufacture a row or identity association.
- Supabase documentation states native leaked-password protection is available on Pro plan and above. That is incompatible with the strict $0 policy unless Supabase changes plan availability. Do not upgrade or pay. Official reference: https://supabase.com/docs/guides/auth/password-security
- Supabase CAPTCHA supports hCaptcha and Cloudflare Turnstile; Turnstile itself is free but enabling it for Supabase Auth requires a widget Sitekey/Secret and an Auth config write, plus frontend token integration. Those credentials/settings are not available through current read-only tooling. No Auth mutation, token creation, or secret write was attempted. Official reference: https://supabase.com/docs/guides/auth/auth-captcha

### HOTFIX164.30 — Gate 8 status on new Production SHA
- Gate 8 = NOT_PROVEN on SHA f2d0fd3... CI run #46872448642 explicitly says live_deployment_closure_proven=false; the publish step in #46872448442 was skipped. The historical Gate 8 PASS from earlier SHA f055100 must not be carried forward to f2d0fd3.
- Read-only Supabase inspection confirmed the previous canonical conversation 78dd9a16c6f5403eaa51a1fd0c70ca3a belongs to the current operator and contains 16 Messages / 16 Requests / 16 Rounds. The two existing target Requests still exist and are COMPLETED:
  - 025b74c0d0e044ac9a54cb56d4bd85f8
  - 947c8cd69e0c4349892423af4751a426
- For both existing targets, persisted Bridge evidence v3 reports: Bridge gate PASS; target dispatch/response PASS; source execution PASS; runtime sequence valid; prepared HTTP payload attested; payload hash integrity PASS; request/round/response bindings PASS; no control-plane identity leak; sanitized Bridge representation PASS; source DeepSeek seat 7 → target Gemini seat 2; executed model gemini-3.6-flash. Payload contents/hashes and private prompts were not read or exported in this SQL check.
- No new Message/Request/Round/Bridge was created and no provider/Workers AI inference was executed.
- Final closure nevertheless requires a fresh application-exported HOTFIX164.30_DEPLOYMENT_BRIDGE_EVIDENCE.json from the currently deployed app, including the new live deployment attestation and complete nine-source hash map, followed by the independent commit-bound workflow on an evidence-only branch. The owner's screenshot supplies SHA/PID/process-start, but not the complete source-bundle hash map or full two-target audit envelope. Do not synthesize that report from SQL or reuse old evidence.
- Required release procedure is documented in HOTFIX164.30_RELEASE_NOTES.md: select two existing proven canonical Requests in the historical conversation, run the app's read-only HOTFIX164.30 — Deployed Commit Closure Gate, export the report, place only that file on a new evidence branch based exactly on current Production HEAD, then let .github/workflows/hotfix164-30-deployment-commit-closure.yml verify freshness, source hashes, exact SHA, full regression/package integrity and stable Production HEAD. No lifecycle record is to be created by the audit.

### Nine-gate acceptance state (authoritative as of this checkpoint)
1. Production SECURITY DEFINER public Advisor finding: PASS / CLOSED.
2. HIBP/CAPTCHA: OPEN — HIBP disabled and Pro-only in current Supabase docs (no paid upgrade allowed); CAPTCHA disabled pending Turnstile widget/secret and Auth/frontend configuration.
3. Hosted Auth configuration: PASS_READ WITH RESIDUALS — signup enabled, email confirmation required, password min 12, composition rules true, HIBP/CAPTCHA false.
4. Durable Worker Admin GitHub-owner ↔ Supabase Auth identity binding: PARTIAL / NOT PROVEN.
5. PostgREST private-schema exposure: PASS.
6. Governance: OWNER-REVIEW-ONLY / INDEPENDENT REVIEW WAIVED BY OWNER. Do not claim an independent approval exists.
7. Streamlit runtime Git SHA/PID/procfs start: PASS on exact SHA f2d0fd3.
8. HOTFIX164.30 deployed-commit-bound closure: NOT_PROVEN on exact SHA f2d0fd3; fresh app-exported report and independent workflow still required.
9. Cloudflare: PARTIAL / UNVERIFIED — specific canary active version/source/100%-traffic/health PASS; account Free/Paid plan, official Billable Usage, billing profile/unpaid invoice, Workers AI actual use, root Observability, ingestion/storage/retention, Log Explorer remain unverified.

PUBLIC BETA = NO-GO / BLOCKED. Gate 6 is waived by owner governance; it is not a technical PASS. Do not announce GO until all required evidence gates are closed by genuine, complete evidence or a separately recorded explicit risk acceptance that changes the acceptance policy.

### Automation and memory persistence
- Three enabled daily automations remain unchanged: Provider 08:00, Engineering 09:00, Security/Public Beta 10:00 Asia/Riyadh. Two expired standalone Cloudflare automations remain disabled; do not create a fourth task or alter schedules.
- Engineering task remains the sole writer of the permanent baseline and Issue #79; Provider and Security remain report-only. This checkpoint is a direct Engineering write; do not launch a competing Engineering run.
- The user's request to write ChatGPT Personal Memory is recorded as requested, but this agent has no exposed direct Memory write/read-back action in the current session. Do not claim a personal Memory write or read-back PASS. GitHub is the durable authoritative project record.
- Strict $0 maintained. No paid credits/tools, provider inference, Workers AI inference, Cloudflare/Supabase/Auth/RLS/DB/ACL/operator/billing writes, token/scope/secret change, Worker deployment/traffic mutation, Production source change, extra PR merge, or repeated successful test occurred.

### Exact next safe engineering actions
1. Obtain the fresh current-runtime HOTFIX164.30 report through the app's read-only gate using the two existing canonical Request IDs above; no new conversation event or provider call.
2. Run the independent hotfix164-30-deployment-commit-closure.yml only with that report on an evidence-only branch based exactly on f2d0fd3; accept closure only from its literal PASS output.
3. Keep Cloudflare read-only. Do not widen API token scopes or bypass guards. Use only an existing authorized account-read mechanism; if Billable Usage/plan entitlement/Observability fields remain unavailable, retain UNVERIFIED and keep Workers AI disabled until true Free eligibility can be established.
4. Keep HIBP disabled under $0; use no Pro upgrade. Plan a free Turnstile integration only after the required widget keys and Auth setting path are available; do not create/rotate secrets automatically.
5. Keep the Worker Admin operator row unchanged. Durable owner/Auth identity binding needs a legitimate verified GitHub identity/session mechanism; do not insert a guessed UUID or equate an email address with a GitHub account.
6. Reassess Public Beta only after all applicable evidence is recorded. Do not merge PR #143 or any other PR absent a separate PR-specific authorization.



---

## DAILY AUTOMATION PROMPT REFRESH — 2026-12-02 (after f2d0fd3 checkpoint)

The three existing enabled daily automation prompts were refreshed to put the current authoritative evidence and gate corrections ahead of all preserved historical prompt text.

- Engineering sole writer: Automation_47dfcab693cc819181915f7498af1219.
- Provider report-only: Automation_23faf3bbda7081918aff464ea39b3b9a.
- Security/Public Beta report-only: 6af2e67dd9b481918a6478b70cf1e1b7.
- Each update returned success. Enabled states and schedules were preserved:
  - Provider: next 2026-12-03 08:00 Asia/Riyadh.
  - Engineering: next 2026-12-03 09:00 Asia/Riyadh.
  - Security: next 2026-12-03 10:00 Asia/Riyadh.
- Two expired standalone Cloudflare monitor automations remain disabled. No fourth task was created or enabled.
- Engineering remains sole writer of this baseline and Issue #79. Provider and Security remain report-only.
- The refreshed prompt prefix contains the evidence-only baseline branch, the current Issue #79 pointer, Production SHA f2d0fd3, current gate states, the latest account report #46872678704 and the non-mutation/$0 constraints. Older prompt history is preserved below the override.
- No automation was run as part of this prompt update; no competing Engineering run was started. No automation schedule or account/Production setting was modified.



---

## ADDITIONAL DIRECT READ-ONLY CONFIRMATIONS — 2026-12-02 (exact source f2d0fd3)

These are supplementary exact-source/read-only findings. They refine, but do not change, the current nine-gate disposition above.

### HIBP implementation scope (distinguish application screening from hosted Auth)
- Fetched `supabase_auth.py` at Production SHA `f2d0fd3ac77d0d9f2c80576997f025fcd3e5af3d`; blob `f485acfd4676bbc5b842ac457ae157a813fa1005`.
- `_check_pwned_passwords_range` uses the Pwned Passwords k-anonymity range API: only the first five SHA-1 characters are sent, response shape/padding is validated, and any network/parse error fails closed.
- `SupabaseAuthClient.sign_up` and `update_password` call `_reject_compromised_password` before posting to Auth. Existing-password `sign_in` does not run the check, so a user with a breached existing password can still sign in and change it.
- This is an existing application-layer mitigation; it is not equivalent to Supabase's managed leaked-password setting and does not clear the hosted Auth Advisor residual. No code/test or auth call was changed/repeated in this checkpoint.

### CAPTCHA integration gap
- Fetched production `main.py` at exact SHA. Current sign-in form calls `client.sign_in(email, password)`; sign-up calls `client.sign_up(new_email, new_password)`; password recovery calls `client.send_password_recovery(...)`. None renders Turnstile or carries a `captchaToken`.
- Official Supabase guide updated 2026-11-18 states CAPTCHA requires creating an hCaptcha or Turnstile widget, configuring the provider Secret in Auth > Bot and Abuse Protection, and passing the generated `captchaToken` in relevant Auth requests: https://supabase.com/docs/guides/auth/auth-captcha
- Cloudflare Turnstile is documented as a free provider, but the project still needs a real widget Sitekey/Secret and a trusted Auth configuration write. No valid site key/secret or connected Turnstile/Auth settings writer is present. Test keys or guessed/dummy tokens must never be used in Production. CAPTCHA remains OPEN.

### Worker Admin identity binding: direct database confirmation
- Current connected GitHub principal is login `Mamoussa1966`, ID `319539287`.
- Supabase Production organization `AI Council` is directly read as `plan=free`, `tier=tier_free`; Production project remains `ACTIVE_HEALTHY`.
- Production `private_cloudflare.worker_admin_operators` schema (read-only table listing) has columns `user_id`, `enabled`, `allowed_actions`, timestamps, `created_by`, `updated_by`; it has no durable GitHub login/subject/ID/consent field.
- A privacy-preserving SQL aggregate over the one enabled operator and its linked Auth user returned: enabled GitHub-provider rows = 0; GitHub provider entries in app metadata = 0; explicit `github_id`/`github_login` claims in app/user metadata = 0. No Auth UUID, email, raw metadata or secret was exported.
- Therefore the one enabled operator is not durably linked to GitHub principal `Mamoussa1966` by current database evidence. The operator row and Auth account were not changed.

### Worker Observability: source configuration vs live control plane
- Fetched `cloudflare/ai-council-cloudflare-canary/wrangler.jsonc` at exact Production SHA `f2d0fd3...`; it declares `observability.enabled=false`.
- The same exact commit is mapped by current Cloudflare Build evidence to the one active canary version serving 100% traffic. Thus the deployed source configuration explicitly declares Observability disabled.
- HOWEVER, the official live script-settings GET at run #46872678704 returned HTTP 200 without the `observability` object or `observability.enabled`. Cloudflare documents this object as optional in the GET response: https://developers.cloudflare.com/api/resources/workers/subresources/scripts/subresources/settings/methods/get/
- Record the distinction as `SOURCE_CONFIG_DISABLED / LIVE_CONTROL_PLANE_FIELD_NOT_RETURNED`; do not mark live account Observability settings/logs/ingestion/retention as fully verified or infer account-wide Log Explorer state from this source file.

### Account-level plan entitlement read boundary
- Cloudflare's official Entitlements endpoint `GET /accounts/{account_id}/entitlements` explicitly requires `Account Read`: https://developers.cloudflare.com/api/resources/accounts/subresources/entitlements/methods/list/
- Current report has no entitlement/Account Read evidence. No scope expansion or secret replacement was performed.
- The Supabase organization Free read above does not establish the separate Cloudflare account's plan.

### Decision remains unchanged
- HIBP application check = existing mitigation only; hosted HIBP remains unavailable on Supabase Free.
- CAPTCHA = OPEN until real Turnstile widget, trusted sitekey/secret configuration, and frontend captchaToken flow exist and are verified.
- Owner↔operator binding = NOT PROVEN until a genuine identity proof binds the current GitHub subject to the operator's Supabase Auth UID.
- Cloudflare source-config Observability=false is recorded separately from the missing live control-plane property; account plan/billing/Workers AI usage remain unverified.
- Public Beta remains **NO-GO / BLOCKED**. No Production, account, Auth, Worker, token, secret, scope, permissions, billing, operator or automation schedule was modified.


---

## LIVE ACCEPTANCE UPDATE — 2026-12-02 (fresh HOTFIX164.30 report + direct Supabase reads)

### Authoritative source refresh
- Evidence-only branch: `evidence/acceptance/20261202-f2d0fd3-live-beta-gates`. This update is documentation/evidence only; it does not move Production.
- Production `gitops-v0.4-final` was re-read and remains `f2d0fd3ac77d0d9f2c80576997f025fcd3e5af3d` (protected).
- The fresh app-exported report supplied in this conversation was located and inspected; do not ask the owner to upload it again. Its generation timestamp is `2026-12-02T12:19:40+00:00`, its observed runtime HEAD is the exact Production SHA, PID `289`, procfs process start `2026-12-02T12:18:17.295Z`.
- Source bundle is complete with exactly nine source-file SHA-256 entries and no missing files. Bundle SHA-256: `b57f633cbe383dfd5d3c24fa61bbe2036a254083c32b6facfd5adea7dd9c4d7d`. Report SHA-256: `276f5b2ceb4722c5434a319a64953d9733f4e7591e7cb2882905875c815114ae`.
- The read-only audit reports 16 Messages / 16 Requests / 16 Rounds; unchanged canonical history and live state; zero new Requests, Rounds or Bridges; zero provider execution, cascade execution and provider API calls. Both explicitly selected target Requests remain PASS:
  - `025b74c0d0e044ac9a54cb56d4bd85f8`
  - `947c8cd69e0c4349892423af4751a426`
  Strict live Bridge proof is PASS for exactly those two target records; the executed model in the per-target attestations is `gemini-3.6-flash`.
- Two non-target historical records remain individually NOT_PROVEN and are not relabelled: `58f1dba1a5164b8caa12eb00be111b4c` and `6758325c035a492680030ed83a6368a7`. Their missing `CASCADE_SUMMARIES` and `EXECUTED_MODELS` plus zero recorded executions are exactly scoped blockers; they are not either of the selected bridge targets.

### HOTFIX164.30 independent closure — exact-source local verifier
- Existing Production-SHA CI run [#46879529144](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46879529144) is SUCCESS on exact SHA `f2d0fd3...`; its existing full suite reported 1,138 passed / 3 skipped, and the release ZIP round-trip plus detached SHA-256 check passed. This successful suite was not rerun.
- The original CI artifact is [#15600094674](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46879529144/artifacts/15600094674), outer artifact SHA-256 `731719430fa55953d44f8c4661472fbec9759da7fcdb74429efa79e52e233ad3`. Its candidate ZIP SHA-256 is `ceadf59c9ad97f6cd3a0a748ec5610fccef90a6f8f98a5f771b7ee359faea2c8`; archive integrity was checked with `unzip -t`.
- The exact verifier source shipped in that exact-SHA candidate was run locally against the fresh application report and existing candidate archive. Independent result: `status=PASS`, `errors=[]`, `live_final_closure_proven=true`, `production_head_binding_status=PASS`, `targeted_scope_status=PASS`, `historical_scope_status=PASS`, `verified_manifest_status=WRITTEN_AFTER_PASS`; exact binding method `EXACT_GIT_COMMIT_AND_SOURCE_BUNDLE`; zero verifier provider calls. Independent result SHA-256: `5b3447dea68dbfc4193ff71d65b8c00b79770427012e30db05d74136bcf6bf2e`. Verified manifest SHA-256: `36951d82f2805edeb9b78b30660ab6e4d885f4ae97204e5d673bb6a5ec2a7ac0`.
- IMPORTANT ORCHESTRATION DISTINCTION: the GitHub Actions workflow `.github/workflows/hotfix164-30-deployment-commit-closure.yml` itself was NOT dispatched in this session. The connected GitHub operations expose no workflow-dispatch action; pushing to its special trigger branch would rerun the already-successful full regression, contrary to the no-duplicate-test instruction. Therefore record the exact-source local independent verifier as PASS, but record the GitHub Actions orchestration run as NOT RUN; do not claim a new Actions final-closure run. The original CI run's own attestation still correctly says `live_deployment_closure_proven=false`.
- Gate 7 (Streamlit current runtime SHA/PID/procfs/source bundle) = PASS on exact current Production SHA. Gate 8 = exact-source independent verifier PASS / GitHub Actions orchestration NOT RUN; retain this distinction in any final beta decision until the required orchestration evidence is available or an explicit governance disposition accepts the local verifier.

### Fresh Supabase read-only evidence
- Connected Supabase organization `AI Council` reads `plan=free`, `tier=tier_free`; Production project `ai-council-storage-prod` is `ACTIVE_HEALTHY` on PostgreSQL 17.11. This is Supabase plan evidence only; it says nothing about Cloudflare billing.
- Production Security Advisor now returns only `auth_leaked_password_protection`; the former public SECURITY DEFINER finding is absent. Gate 1 = PASS / CLOSED. Keep the HIBP warning OPEN; do not describe it as fixed.
- The current issues read also returns two INFO-level unindexed foreign keys on `private_cloudflare.worker_admin_operators` (`created_by`, `updated_by`), not security findings. No index, schema or database change was made.
- The private operator table schema has `user_id`, `enabled`, `allowed_actions`, timestamps, `created_by`, `updated_by`, but no GitHub subject/login/id or owner-consent field. Gate 4 owner↔operator identity binding remains NOT PROVEN; no operator/Auth row was modified.
- Gate 2 remains OPEN: Supabase hosted leaked-password protection is Pro+ (no upgrade under $0); CAPTCHA still requires a real Turnstile/hCaptcha widget, trusted Auth-side secret, and frontend `captchaToken` flow. No sitekey/secret exists in the connected scope and no Auth write occurred.
- Gate 3 remains PASS_READ_WITH_RESIDUALS: signup remains enabled, email confirmation is required, password minimum 12 and character-composition constraints remain, hosted HIBP and CAPTCHA remain disabled, TOTP enabled; do not alter settings under this evidence-only task.

### Cloudflare account / Workers AI / Observability — unchanged PARTIAL
- Latest genuine controlled account report remains run [#46872678704](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46872678704), artifact `#15599091450`, on exact source SHA `f2d0fd3...`; workflow success does not erase the report's internal `PARTIAL_UNVERIFIED` status.
- That report proves the specific canary's one active serving version, 100% traffic allocation, official Cloudflare Build→Production SHA mapping and `/health=200`. It does NOT prove account plan or charges: subscriptions/history arrays were empty; Billing Profile and unpaid-invoice reads returned 404; Billable Usage returned 403.
- Workers AI analytics returned no rows, classified `NO_ROWS_RETURNED_NOT_ZERO_USAGE`; actual Neurons/inference usage is NOT VERIFIED. Worker `usage_model=standard` is not an account Free/Paid plan.
- Exact deployed Worker source declares `observability.enabled=false`; the live script-settings response omitted the root Observability object. Record `SOURCE_CONFIG_DISABLED / LIVE_CONTROL_PLANE_FIELD_NOT_RETURNED`; account-level Observability ingestion/storage/retention and Log Explorer entitlement/usage remain UNVERIFIED.
- Current Cloudflare docs describe Workers AI Free allowance as 10,000 Neurons/day and a Paid-plan overage rate; current Observability pricing describes 0.5 GB/day and 7-day retention on Free, while Log Explorer has a separate paid ingestion price. These are published plan terms, NOT evidence of this account's actual plan, entitlement, usage or charges. Never infer zero usage/zero billing from no analytics rows or empty arrays. No Cloudflare API token, scope, Worker setting, traffic split, billing or account setting was changed.
- Official references: https://developers.cloudflare.com/workers-ai/platform/pricing/ ; https://developers.cloudflare.com/workers/observability/pricing/ ; https://developers.cloudflare.com/observability/logs/datasets/ ; https://developers.cloudflare.com/api/resources/accounts/subresources/entitlements/methods/list/

### Governance and automation
- Gate 5 (PostgREST private schema exposure) remains PASS from the existing exact-scope evidence; no re-test or mutation was performed.
- Gate 6 remains OWNER-REVIEW-ONLY / INDEPENDENT REVIEW WAIVED BY OWNER. This is a governance waiver, not proof of independent review.
- Existing daily automations remain exactly three enabled tasks: Provider 08:00, Engineering 09:00, Security/Public Beta 10:00 Asia/Riyadh. Engineering is the sole writer of this baseline and Issue #79; Provider and Security remain report-only. Provider task's 2026-12-02 run failed with a generic task error and is not a provider eligibility PASS. The two legacy Cloudflare monitors remain disabled. No new task or schedule change.
- Open PR #143 remains open/unmerged, has no reviews or inline review threads, and is based on the older Production SHA `f055100...`; do not merge/rebase/retarget without PR-specific authorization. Other open PRs remain on stale bases and were not changed.
- No Production source, DB, Auth, RLS, operator, secret, token, scope, permission, Cloudflare, Worker, billing, traffic, deployment or PR merge change occurred. No paid tools/credits or provider/Workers AI inference occurred.

### Nine-gate decision after this update
1. SECURITY DEFINER Advisor finding: PASS / CLOSED.
2. HIBP / CAPTCHA: OPEN.
3. Auth configuration: PASS_READ_WITH_RESIDUALS.
4. Worker Admin owner↔GitHub identity binding: NOT PROVEN.
5. PostgREST private schema exposure: PASS (existing exact evidence).
6. Governance: OWNER-REVIEW-ONLY / INDEPENDENT REVIEW WAIVED.
7. Streamlit runtime: PASS on `f2d0fd3...` (fresh PID 289 / procfs / nine-source bundle).
8. HOTFIX164.30: exact-source independent verifier PASS; GitHub Actions orchestration NOT RUN.
9. Cloudflare: PARTIAL / UNVERIFIED (canary traffic/source/health proven; account plan/billing, Workers AI usage and live Observability/Log Explorer remain unverified).

**PUBLIC BETA = NO-GO / BLOCKED.** Do not announce GO until gates 2, 4 and 9, the independent-review governance disposition, and the required Gate 8 orchestration/equivalent acceptance condition have been explicitly resolved or accepted through a documented policy decision. The user's blanket execution authorization does not justify fabricating missing account evidence, widening permissions, spending money or changing protected Production state.


---

## ENGINEERING REVALIDATION — 2026-12-02 (read-only; evidence-only branch)

### Ordered source refresh
- Re-read this branch-relative authoritative baseline first, then the actual newest Issue #79 comment currently observed: #7345866450.
- Re-fetched protected Production branch `gitops-v0.4-final`: exact HEAD remains `f2d0fd3ac77d0d9f2c80576997f025fcd3e5af3d`; parent is `f055100b5d8dc07f0e5c50e8a809c9b39fcd6b22`. No Production write was made in this session.
- Baseline and this checkpoint remain on `evidence/acceptance/20261202-f2d0fd3-live-beta-gates`, not Production.

### Production CI — existing evidence, no rerun
- Exact Production-SHA AI Council CI [#46879529144](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46879529144): SUCCESS, 1,138 passed / 3 skipped / 0 failed; release ZIP round-trip and detached SHA-256 validation passed. No repeat was triggered.
- Exact-merge-SHA AI Council CI [#46872448642](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46872448642): SUCCESS.
- HOTFIX164.15 [#46872448442](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46872448442): SUCCESS; its conditional publish stage was skipped behind the live-closure gate.
- HOTFIX164.16 [#46872448655](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46872448655): SUCCESS.
- HOTFIX164.17 [#46872448583](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46872448583): SUCCESS.
- No failed check was hidden by this summary; the known Supabase Preview check on the preceding Production update was a failure, and the current exact-SHA push-run list above contains the six enumerated runs.

### Open PR inventory — direct current-head reads
All nine PRs remain OPEN / UNMERGED. Their current bases are older than Production HEAD; none was rebased, retargeted, approved or merged:
- #143: base `f055100b5d8dc07f0e5c50e8a809c9b39fcd6b22`, head `51f49418935dfcef9065165d3a21b782bc647c82`, ready for review. Its migration version `20261202091508` is already applied/read back in Production; **do not reapply**.
- #135: base `20c0a34ebcead9503d53a93aa54b736aa8acfb3e`, head `2aebe9728a7f588d7c62bb2df8281cc35e5a4279`, Draft.
- #136: base `20c0a34ebcead9503d53a93aa54b736aa8acfb3e`, head `712d89fe8acf13d2ea36ad5145063068069d19f6`, open, not Draft.
- #134: base `20c0a34ebcead9503d53a93aa54b736aa8acfb3e`, head `23fde462cd5c8928a20d98f87f77c8ec01aecd41`, Draft.
- #133: base `20c0a34ebcead9503d53a93aa54b736aa8acfb3e`, head `e178e3da6c1cee5306adc6b7a4b66dde54a18734`, Draft.
- #128: base `487fd1d24d8cac2180a76102725ef4c5a8e07569`, head `88195a335992f549f24d45045bf963403b4376c6`, Draft.
- #127: base `487fd1d24d8cac2180a76102725ef4c5a8e07569`, head `90e1572974e8dc57751576e8ae55e98abf78e6bd`, Draft.
- #118: base `9bb006b97fd8e07e8ba55d73e32ae1fb8a8d60e0`, head `f0290f4888474fe2fe6039e99267c49ec4948139`, Draft.
- #112: base `b4883ff5f33aa721c42909a2b09a2f2baf8325e8`, head `f33a0f3a728221ffbe69bd422b462b4aa76e29d0`, Draft; superseded Clerk pilot, keep isolated.

Exact-head Actions reads show successful CI for the tested PR heads as recorded in the linked runs already in the preceding ledger; PR #143 has AI Council CI #46849684489 and Supabase RLS #46849684638 SUCCESS. PR #135 has regression/package, mobile, voice and RLS PASS; PR #136 and #134 documentation CI PASS; PR #133 AI Council CI PASS; PR #127/#128 live negative-probe and core CI PASS; PR #118 CI PASS; PR #112 isolated Auth/RLS/mobile/voice suites PASS. These are branch-specific test results, not evidence that stale-base PRs are safe to merge into the current Production head.

### Reviews and threads — fresh read
- Submitted reviews: PRs #143, #135, #136, #134, #133, #128, #127 and #112 each have zero reviews. PR #118 has one old owner-authored COMMENTED review (not APPROVE).
- Inline review threads: zero on all nine PRs. No independent approval is evidenced. Existing governance disposition remains OWNER-REVIEW-ONLY / INDEPENDENT REVIEW WAIVED BY OWNER; this is not an independent-review PASS.

### Fresh Supabase read-only verification
- Organization `AI Council` (`pkpwycynhupcycirckog`) directly reports `plan=free`, `tier_free`.
- Production project `ai-council-storage-prod` (`wzhsilufajemyqtednie`) reports `ACTIVE_HEALTHY`, PostgreSQL 17.11.
- Current Security Advisor security coverage is COMPLETE and returns only `auth_leaked_password_protection`; the prior public SECURITY DEFINER finding is absent. No Auth/DB/RLS/operator setting was changed.
- Existing residuals remain: hosted HIBP is disabled on the Free plan; CAPTCHA is not configured/integrated; Auth settings retain signup enabled, email confirmation required and minimum password 12; durable GitHub-owner ↔ Supabase Auth operator identity binding remains NOT PROVEN. Supabase Free evidence does not establish Cloudflare's account plan.

### Cloudflare and Streamlit — evidence boundary
- Latest genuine Cloudflare controlled-account report remains [run #46872678704](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46872678704), artifact #15599091450, artifact SHA-256 `75ce1964547c19119da9e190c1bac98d6545d3f1618d8412dcb934828303931a`; artifact is present and unexpired. The run's account-evidence job completed SUCCESS, but its internal report remains `PARTIAL_UNVERIFIED`.
- For the specific `ai-council-cloudflare-canary`, one active version, 100% traffic allocation, exact active-version → official Cloudflare Build → Production SHA mapping and health HTTP 200 are proven. The returned 24-hour adaptive analytics rows summed 3 requests / 0 errors / 0 subrequests; this is not an exhaustive account or billing meter.
- Cloudflare account plan/entitlements, official Billable Usage, invoice state and charges remain UNVERIFIED: subscriptions/Billing History empty arrays are not proof of Free/no charges; Billing Profile and unpaid-invoice reads returned 404; Billable Usage returned 403. Workers AI analytics returned no rows, classified `NO_ROWS_RETURNED_NOT_ZERO_USAGE`. Live Worker settings omitted the root Observability object and `observability.enabled`; exact Worker source says `observability.enabled=false`, which is source configuration evidence only. Account Observability ingestion/storage/retention and Log Explorer entitlement remain unverified.
- No connected Cloudflare account-read action or safe workflow-dispatch action is exposed in this session. No new account run was forced; no dummy commit, environment/branch guard bypass, token-scope expansion, secret change, Worker mutation, traffic change or paid browser credit was used.
- Streamlit Gate 7 remains PASS on exact SHA `f2d0fd3...`: runtime SHA match, PID 289, procfs start `2026-12-02T12:18:17.295Z`, complete nine-source map; source bundle SHA-256 `b57f633cbe383dfd5d3c24fa61bbe2036a254083c32b6facfd5adea7dd9c4d7d`; report SHA-256 `276f5b2ceb4722c5434a319a64953d9733f4e7591e7cb2882905875c815114ae`.
- HOTFIX164.30 Gate 8: exact-source local independent verifier PASS (result SHA-256 `5b3447dea68dbfc4193ff71d65b8c00b79770427012e30db05d74136bcf6bf2e)); GitHub Actions orchestration was NOT RUN because no workflow_dispatch action is exposed and its special push route would repeat the successful full suite. Do not label that orchestration as PASS.

### Automation continuity
- The three existing daily tasks remain enabled with no schedule changes: Provider 08:00, Engineering 09:00, Security/Public Beta 10:00 Asia/Riyadh.
- Engineering remains the sole writer of this baseline and Issue #79. Provider and Security tasks remain report-only. Their prompts already point to the current evidence branch, Production SHA and latest acceptance comment.
- The two expired standalone Cloudflare monitoring tasks remain disabled; Cloudflare read-only monitoring is embedded in Engineering. No fourth automation was created or enabled.

### Nine-gate decision after this revalidation
1. Public SECURITY DEFINER Advisor finding: PASS / CLOSED.
2. Hosted HIBP / CAPTCHA: OPEN.
3. Auth configuration: PASS_READ_WITH_RESIDUALS.
4. Worker Admin GitHub-owner ↔ Supabase Auth identity binding: NOT PROVEN.
5. PostgREST private schema exposure: PASS (existing exact evidence).
6. Governance: OWNER-REVIEW-ONLY / INDEPENDENT REVIEW WAIVED; no independent review claimed.
7. Streamlit runtime fingerprint: PASS on exact Production SHA `f2d0fd3...`.
8. HOTFIX164.30: local exact-source verifier PASS; GitHub Actions orchestration NOT RUN.
9. Cloudflare: PARTIAL / UNVERIFIED (canary deployment/source/traffic/health PASS; account plan/billing, Workers AI usage, live Observability and Log Explorer unverified).

**PUBLIC BETA = NO-GO / BLOCKED.** Preserve strict $0; do not manufacture missing account data, infer zero usage/free billing from missing/empty responses, alter production/security/account settings, widen scopes, change secrets/billing, create provider inference, deploy or merge any PR, or rerun successful tests without a concrete trigger.


---

## ENGINEERING FIX — COUNCIL SEND / STALLED PROVIDER EXECUTION (2026-12-02)

### Exact source and root cause
- Production base read at the start of this continuation: `gitops-v0.4-final` = `f2d0fd3ac77d0d9f2c80576997f025fcd3e5af3d` (protected); this checkpoint does not modify it.
- Source inspection of `main.py` on that exact commit found the per-message provider multiselect defaulted to an empty list while the Send button remained enabled. The request path could therefore persist the user's Message/Request/Round while the provider seats were all `NOT_SELECTED`; no model was dispatched and the user could experience it as “sent, but no Council answer”.
- Source inspection of `providers.py` and the whole-request entry point found no default HTTP attempt timeout, no per-seat cascade deadline and no default full-request deadline (`None`). A stalled provider could keep the Streamlit request open indefinitely. This is a real code-path explanation for a spinner/hang; it is distinct from the Public Beta release decision.

### Isolated remediation proposal — PR #144 (DRAFT / NOT MERGED)
- PR: https://github.com/Mamoussa1966/free-chat-app/pull/144
- Branch: `fix/council-chat-reliability-20261202`
- Latest exact PR head at this checkpoint: `7a6657d6ffed642593d6113a17fc91718cd19e43`
- Base SHA is exactly current Production `f2d0fd3ac77d0d9f2c80576997f025fcd3e5af3d`.
- Keep per-message provider consent explicit: do not automatically call a provider simply because a user typed a message. Disable Send if no provider is selected, except when the user explicitly chooses “save message only without AI”. Explain selected, empty and no-free-seat states in Arabic.
- Selected candidates remain exactly the seats/models already admitted by the existing zero-cost eligibility gate. No provider allowlist, fallback, secret, billing flag or policy was widened.
- Use finite timing limits while preserving the ten-model Free cascade: 25 seconds per provider HTTP attempt, 300 seconds per seat cascade, and 300 seconds for the whole Council request. Optional overrides remain bounded; missing or malformed values do not restore an infinite wait.
- Updated legacy timeout contract tests and focused coverage for no-provider submission guard, user-only explicit save mode, override bounds and remaining seat-budget behavior.
- Changed files: `main.py`, `providers.py`, and 12 targeted tests. No new runtime dependency.

### Exact-head verification
- Push AI Council CI [#46893036617](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46893036617): SUCCESS; complete offline suite **1,142 passed / 3 skipped**; Production Core PASS; release candidate ZIP and SHA-256 verification passed and CI artifact upload completed.
- PR AI Council CI [#46893048461](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46893048461): SUCCESS; **1,142 passed / 3 skipped**; exact PR head `7a6657d6ffed642593d6113a17fc91718cd19e43`.
- Virtual microphone / audio preview [#46893048761](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46893048761): SUCCESS.
- Isolated local Supabase RLS / two-account isolation [#46893048503](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46893048503): SUCCESS. It started an isolated local Supabase stack, reset/applied versioned migrations, ran PostgreSQL RLS tests and stopped the local stack; no Production database was modified.
- Browser / real Council phone viewport [#46893048782]: still IN_PROGRESS at the time of this checkpoint (job was installing Playwright dependencies); no PASS is claimed.
- Supabase Preview was SKIPPED because Preview branch creation is disabled in the current Supabase GitHub integration; this is not a pass.
- Earlier intermediate PR heads had test failures while old tests still asserted unlimited timeout semantics and one deterministic seat-budget simulation was incorrect. Those were corrected on the final head above; only the final exact-head CI result is controlling.

### Production, automation and release decision
- PR #144 remains OPEN / DRAFT / UNMERGED. No Production source write, merge, deployment or Streamlit restart was performed. Current Production HEAD remains `f2d0fd3ac77d0d9f2c80576997f025fcd3e5af3d`.
- The code fix is therefore validated as a branch candidate, **not yet live in Production**. Do not tell the user that live chat is repaired until the PR is separately authorized, merged and the runtime is bound to the new SHA.
- No provider API/inference, Workers AI inference, test model call, paid tool/credit, secret/token/scope change, account mutation, Auth/DB/RLS/operator write, Cloudflare setting/traffic/billing mutation occurred.
- Keep the three existing daily automations and roles unchanged: Provider report-only 08:00, Engineering sole writer 09:00, Security/Public Beta report-only 10:00 Asia/Riyadh. The expired standalone Cloudflare tasks remain disabled.
- The fix addresses chat submission and stalled execution; it does **not** close the separate account-acceptance blockers. HIBP/CAPTCHA remains OPEN, owner↔Worker Admin identity binding remains NOT PROVEN, independent review remains owner-waived (not PASS), and Cloudflare account plan/billing, Billable Usage, Workers AI actual usage and live Observability/Log Explorer remain PARTIAL/UNVERIFIED. Gate 8 still distinguishes the local exact-source verifier from GitHub Actions orchestration NOT RUN.
- **PUBLIC BETA = NO-GO / BLOCKED** until the authoritative nine-gate acceptance is resolved. This release gate is not a global application disable and was not the root cause of the silent no-provider send or indefinite provider wait.


---

## ENGINEERING UPDATE — PR #144 PHONE ACCEPTANCE CORRECTION (2026-12-02)

### Current exact code candidate
- Production `gitops-v0.4-final` was freshly re-read and remains protected at `f2d0fd3ac77d0d9f2c80576997f025fcd3e5af3d`.
- Draft PR #144: https://github.com/Mamoussa1966/free-chat-app/pull/144
- Branch: `fix/council-chat-reliability-20261202`
- Current exact head: `d4cd150717a93b412f1d08678cef708dd0212480`
- Exact base: current Production `f2d0fd3...`
- 15 changed files: `main.py`, `providers.py`, the phone-browser test, and 12 focused provider/composer/latency tests.
- PR remains OPEN / DRAFT / UNMERGED. No Production update or merge/deploy happened.

### Corrected phone-test contract
The prior phone browser smoke removed all provider credentials, then attempted to send as though a provider were available. Once the code correctly disabled Send without an eligible seat, that old test timed out on the disabled button. An intermediate test revision tried to toggle the save-only checkbox programmatically; Streamlit's custom mobile label/Expander DOM made that an unreliable browser interaction. The final phone test no longer bypasses consent or assumes an AI provider exists: in a no-credentials fixture it verifies that the user can type, that the zero-eligible-provider warning appears, that Send remains disabled and that the unsent text remains in the composer. Explicit save-only behavior is separately covered by unit/source tests. No provider API call or synthetic lifecycle record is created.

### Latest exact-head evidence on `d4cd150...`
- Push AI Council CI [#46895058596](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46895058596): SUCCESS; complete suite **1,142 passed / 3 skipped**; Production Core PASS; release ZIP/SHA verification and artifact upload PASS.
- PR AI Council CI [#46895067978](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46895067978): SUCCESS; **1,142 passed / 3 skipped**.
- Phone viewport / Mobile UI [#46895067979](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46895067979): SUCCESS on exact PR head.
- Supabase Auth browser / encrypted restore / account switching [#46895067979](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46895067979): SUCCESS on exact PR head.
- Voice virtual microphone / audio preview [#46895068333](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46895068333): SUCCESS on exact PR head.
- Supabase Preview: SKIPPED because preview branch creation is disabled in the connected integration; not a PASS.
- Current-head Supabase RLS run [#46895068377](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46895068377) is still IN_PROGRESS and is not claimed PASS. The identical isolated local Supabase RLS workflow previously passed at PR head `7a6657d6ffed642593d6113a17fc91718cd19e43` in run [#46893048503](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46893048503). Since that exact RLS pass, only `tests/browser/test_mobile_acceptance.py` changed; application source, SQL, migrations and RLS test files did not change. Earlier superseded RLS run #46894377317 was cancelled when another PR update started; it is not a failure. Keep these distinctions visible.

### Root-cause and release disposition remain unchanged
- Confirmed production cause: per-message provider selection defaulted to empty while Send was enabled, allowing a request to persist with all seats `NOT_SELECTED`; separately, provider HTTP/seat/full-request timeouts defaulted to `None`, allowing indefinite waits.
- PR #144 proposes explicit per-message consent, blocks Send without a selected eligible seat unless save-only is explicitly selected, and applies 25-second per-provider HTTP attempts / 300-second per-seat cascade / 300-second whole-request budget. The existing Free model allowlist and no-paid dispatch gates remain unchanged.
- This fix is a validated branch candidate only; it is **not live** in Streamlit Production until a separately authorized merge/deployment and fresh runtime SHA attestation. Production remains unchanged at f2d0fd3.
- No paid API/tool/credit, provider or Workers AI inference, test AI call, secret/token/scope/permission change, account/billing/Auth/DB/RLS/operator/Cloudflare/Worker setting or traffic change occurred.
- Public Beta remains **NO-GO / BLOCKED** on the independent account/governance gates. That release gate is not a global application disable and was not the source of the silent no-provider send or unbounded wait.


---

## FINAL PR #144 EXACT-HEAD ACCEPTANCE — 2026-12-02

This addendum supersedes the immediately preceding statement that current-head RLS was still running.

- Exact PR #144 head remains `d4cd150717a93b412f1d08678cef708dd0212480`, base exact Production SHA `f2d0fd3ac77d0d9f2c80576997f025fcd3e5af3d`.
- Current-head push AI Council CI #46895058596: SUCCESS; 1,142 passed / 3 skipped; Production Core PASS; release ZIP/SHA PASS.
- Current-head PR AI Council CI #46895067978: SUCCESS; 1,142 passed / 3 skipped.
- Current-head Mobile UI/phone viewport #46895067979: SUCCESS.
- Current-head Supabase Auth browser / encrypted restore / account switching #46895067979: SUCCESS.
- Current-head virtual microphone / audio preview #46895068333: SUCCESS.
- Current-head isolated Supabase RLS / two-account isolation #46895068377: SUCCESS. All steps completed: local Supabase stack startup PASS; local DB reset and versioned migrations PASS; PostgreSQL RLS tests PASS; local stack cleanup completed. Log confirms `All tests successful` and `Result: PASS`. No Production database was modified.
- Supabase Preview remains SKIPPED because the integration has Preview branch creation disabled; not a PASS.

**Final exact-head CI disposition: all executed code/core/mobile/Auth/voice/RLS checks PASS; Python compatibility matrix and Supabase Preview SKIPPED.** Existing Production green tests were not repeated to create newer timestamps.

PR #144 remains Draft / Open / Unmerged. Production is still protected and unchanged at `f2d0fd3ac77d0d9f2c80576997f025fcd3e5af3d`. The fix is verified in a branch candidate, not deployed. No production mutation, merge, deployment, restart, API inference, paid service, secret/token/scope/billing/Auth/DB/RLS/Worker/Cloudflare setting change occurred.


---

## CONTROLLED ACCOUNT READ FRESHNESS — 2026-12-02 15:46 UTC

A fresh GitHub Actions history read was performed against the protected Production ref `gitops-v0.4-final` at exact SHA `f2d0fd3ac77d0d9f2c80576997f025fcd3e5af3d`.

- Latest exact-Production controlled-account workflow run remains `#46872678704` (workflow_dispatch, created `2026-12-02T11:35:17Z`), artifact `#15599091450`, internal report `PARTIAL_UNVERIFIED`.
- The immediately prior exact-Production account run is `#46872470251` (workflow_dispatch, created `2026-12-02T11:34:01Z`).
- The branch-filtered Actions history returned no newer scheduled controlled-account run on this Production ref as of `2026-12-02T15:46:00Z`. No substitute account report exists in this check.
- Therefore Gate 9 remains PARTIAL / UNVERIFIED. Previously established canary active-version/source mapping, 100% traffic allocation and health HTTP 200 remain proven; plan/entitlements, Billable Usage (403), invoices/billing, Workers AI actual usage, live Observability and Log Explorer remain unverified.
- Do not infer Free plan, zero usage or no charges from missing/empty/403/404/no-row responses. No token/scope/secret, permission, billing, account, Worker, deployment, traffic or Production change was made.
- Machine-readable freshness record: `evidence/CLOUDFLARE_ACCOUNT_READ_FRESHNESS_20261202.json`.

### PR #144 current-head review snapshot
- PR #144 remains Draft / Open / Unmerged, head `d4cd150717a93b412f1d08678cef708dd0212480`, based on exact Production SHA `f2d0fd3...`; zero submitted reviews and zero inline review threads.
- Existing exact-head CI, mobile/browser/Auth/voice and isolated Supabase RLS checks are all PASS; Python compatibility matrix and Supabase Preview are SKIPPED. The successful results remain candidate-branch evidence only and do not change live Production.
- PR #143 remains open/unmerged, based on the older Production SHA `f055100...`, with no submitted reviews or inline review threads. No PR was merged, rebased, retargeted or promoted.


---

## PR #144 MERGED — POST-MERGE PRODUCTION DEPLOYMENT VERIFICATION PENDING (2026-12-02 15:57 UTC)

### Merge and protected Production identity
- The owner explicitly authorized merging PR #144 and publishing it to `gitops-v0.4-final`, followed by a fresh Streamlit runtime fingerprint check.
- PR #144 was marked Ready for Review and squash-merged successfully. GitHub reports CLOSED / MERGED at 1a9af6d76a43a5f4d82411f89fd79432d0a2809e.
- Direct GitHub branch read confirms protected Production `gitops-v0.4-final` now points to exactly `1a9af6d76a43a5f4d82411f89fd79432d0a2809e`; its parent is the prior Production SHA `f2d0fd3ac77d0d9f2c80576997f025fcd3e5af3d`.
- PR head merged: `d4cd150717a93b412f1d08678cef708dd0212480`; 15 files changed (200 additions / 97 deletions). PR had zero submitted reviews and zero inline review threads; governance remains OWNER-REVIEW-ONLY / independent review waived by owner, not independent approval.

### Pre-merge exact-head evidence
- PR AI Council CI #46895067978: SUCCESS; complete suite 1,142 passed / 3 skipped; Production Core and release ZIP/SHA checks passed.
- Mobile viewport and Supabase Auth browser/encrypted restore/account switching #46895067979: SUCCESS.
- Virtual microphone/audio preview #46895068333: SUCCESS.
- Isolated local Supabase RLS/two-account isolation #46895068377: SUCCESS; local stack/migrations/tests/cleanup completed; no Production DB mutation.
- Python compatibility matrix and Supabase Preview were SKIPPED; not PASS. Existing completed tests were not rerun manually.

### Post-merge checks and deployment boundary
- GitHub automatically triggered six push workflows on exact merge SHA `1a9af6d76a43a5f4d82411f89fd79432d0a2809e` at 2026-12-02T15:56:38Z: AI Council CI #46920760757; HOTFIX164.15 #46920760833; HOTFIX164.17 #46920760798; HOTFIX164.16 #46920760699; Voice #46920760617; Mobile #46920760832. At checkpoint creation all six were IN_PROGRESS; do not claim post-merge PASS until each completes.
- GitHub push to the configured Streamlit production branch is the deployment trigger; no separate Streamlit deployment API/action is available through the connected tools in this session. The repository push is confirmed, but Streamlit runtime deployment is NOT YET VERIFIED.
- The prior Streamlit attestation was tied to old Production SHA `f2d0fd3...` (PID 289 / proc start 2026-12-02T12:18:17.295Z / nine-source bundle SHA-256 `b57f633cbe383dfd5d3c24fa61bbe2036a254083c32b6facfd5adea7dd9c4d7d`) and MUST NOT be carried forward to the new merge SHA.
- Public app page could not be fetched through the available read-only web interface; no new live PID, process-start time, runtime git SHA, or source-bundle fingerprint was observed. Do not assert Streamlit has completed rollout or label Gate 7 PASS on the new SHA until a fresh application-generated attestation is read.
- No provider API/inference or Workers AI inference was called; no paid tool/credit was used; no secrets, tokens/scopes, billing, Auth, DB/RLS, Cloudflare account/Worker settings, traffic, or account permissions were changed. Strict $0 remains intact.

### Current disposition
- PR #144 is merged and Production GitHub HEAD is the new SHA above.
- Code remediation is now on the Production branch. Runtime availability and live fingerprint are still awaiting direct Streamlit evidence.
- Public Beta remains NO-GO / BLOCKED on the separate nine-gate residuals (HIBP/CAPTCHA, owner↔Worker Admin identity binding, independent review waiver, Cloudflare billing/usage/observability, and HOTFIX164.30 orchestration status). PR #144 does not close those gates.


---

## POST-MERGE WORKFLOW REVALIDATION — 2026-12-02 15:58 UTC

All six automatic push workflows triggered by the PR #144 merge have now completed on exact Production merge SHA `1a9af6d76a43a5f4d82411f89fd79432d0a2809e`:
- AI Council CI #46920760757: SUCCESS; frozen HOTFIX164.30 identity, full regression/release candidate build, ZIP/SHA-256 verification and artifact upload all succeeded.
- HOTFIX164.15 #46920760833: SUCCESS for release validator/full tests/ZIP round-trip; conditional publish job SKIPPED because the independent final-closure publish gate did not authorize it. Do not treat this as a publish/deploy action.
- HOTFIX164.16 #46920760699: SUCCESS; full regression, ZIP round-trip, frozen core identity and evidence-export scope.
- HOTFIX164.17 #46920760798: SUCCESS; full regression, Production Core, ZIP round-trip and frozen provider identity.
- Voice #46920760617: SUCCESS.
- Mobile #46920760832: SUCCESS for phone viewport; its separate Auth browser job was SKIPPED on this push workflow. Auth browser was already PASS on exact pre-merge PR head #46895067979.
- These are post-merge GitHub workflow results; they do not prove the Streamlit Community Cloud process has restarted or loaded the new SHA.

A separate AI Council Production Status Report #46920907671 was still IN_PROGRESS at 15:58 UTC; re-fetch before reporting its conclusion. It is not a Streamlit runtime fingerprint unless it returns a genuine app-generated runtime attestation.

**Streamlit Gate 7 remains PENDING for new SHA `1a9af6d...`**. Direct app-page fetch remains inaccessible through the available web read channel. No fresh runtime SHA, PID, procfs process-start time, or nine-source bundle SHA-256 was observed. Previous Gate 7 evidence on f2d0fd3 is stale for the new commit and must not be reused. The GitHub production branch update is confirmed and is the configured Streamlit deployment trigger, but rollout/runtime identity remains unverified. No paid browser credits or alternate paid fetch tools were used.

Public Beta remains NO-GO/BLOCKED on separate nine-gate residuals. Strict $0 maintained; no provider inference or production account/security/secret/billing/Cloudflare/Supabase mutation occurred.


---

## PRODUCTION STATUS REPORT AFTER PR #144 MERGE — 2026-12-02 15:58 UTC

- Read-only Production Status Report workflow #46920907671 completed SUCCESS on exact merge SHA `1a9af6d76a43a5f4d82411f89fd79432d0a2809e`; its job collected branch, exact-commit CI, recent failures and closure metadata, then uploaded JSON artifact #15627891482 (3,002 bytes; SHA-256 `e7ac445e52d0eb75e4d67089fd397fa378d43ebb69c064490707e0884017c4a4`).
- This workflow is GitHub/CI status evidence, not a live Streamlit runtime fingerprint. It does not observe Streamlit PID, procfs process start, app-reported git SHA or nine-source source-bundle hash.
- Production GitHub HEAD remains `1a9af6d76a43a5f4d82411f89fd79432d0a2809e`.
- Runtime Gate 7 remains PENDING / UNVERIFIED for this new SHA. Public app fetch via the available read-only web interface returned inaccessible/internal error. No paid browser credits or alternative paid scraping were used. A genuine runtime attestation must be obtained from the authenticated live Streamlit app (or a free, authorized read-only channel) before marking the deployment complete.
- Do not infer runtime rollout from a successful GitHub workflow or from the branch SHA alone. Do not reuse the previous f2d0fd3 runtime attestation.
- All six post-merge push workflows remain SUCCESS as recorded in the preceding section; HOTFIX164.15 conditional publish remained SKIPPED; mobile Auth subjob on push remained SKIPPED (pre-merge Auth browser test passed).
- Strict $0 and all security/account boundaries remain unchanged. Public Beta remains NO-GO / BLOCKED on separate acceptance gates.


---

## CURRENT SESSION VERIFICATION — 2026-12-02 (production SHA 1a9af6d)

This checkpoint supersedes earlier conflicting statuses only where it records a fresh read below. It is evidence-only and does not change `gitops-v0.4-final`.

### 1. PR #144 — merged code and exact post-merge CI

- Production branch `gitops-v0.4-final` was re-read from GitHub and points to `1a9af6d76a43a5f4d82411f89fd79432d0a2809e`.
- PR #144 is CLOSED / MERGED (Squash); merge parent is prior Production SHA `f2d0fd3ac77d0d9f2c80576997f025fcd3e5af3d`. No second merge or additional Production write was attempted.
- All six automatic push workflows on exact merge SHA completed SUCCESS: AI Council CI #46920760757; HOTFIX164.15 #46920760833 (conditional final-closure publish job SKIPPED, not a publish pass); HOTFIX164.16 #46920760699; HOTFIX164.17 #46920760798; Voice #46920760617; Mobile #46920760832 (Auth browser subjob SKIPPED on push; exact pre-merge Auth browser #46895067979 passed).
- Read-only Production Status Report #46920907671 completed SUCCESS and uploaded artifact #15627891482, SHA-256 `e7ac445e52d0eb75e4d67089fd397fa378d43ebb69c064490707e0884017c4a4`. This is GitHub/CI metadata only, not Streamlit process attestation.

### 2. Council send availability — code-level cause of the disabled composer

- Production source `main.py` now builds the per-message eligible-seat list only from seats with a configured credential, at least one dispatch-eligible model, and no `provider_zero_cost_policy_block_reason`.
- The per-message multiselect starts empty. The Send button is disabled unless the user explicitly selects an eligible seat or explicitly selects “save message only without AI”.
- `providers.py` sets `ZERO_COST_API_PROVIDER_KEYS = {"gemini", "cloudflare_workers_ai"}`. Other provider APIs and dynamic agents remain blocked from production dispatch. Gemini requires its project Free-tier confirmation and a model in the explicit Gemini allowlist. Cloudflare Workers AI requires a valid account ID, a Workers Free confirmation bound to the exact same account ID, and its explicit one-model allowlist.
- Consequently, when neither Gemini nor Cloudflare Workers AI has both a usable credential and a valid account-specific Free confirmation, the app correctly presents no eligible model and disables AI sending. This is a fail-closed zero-cost control, not evidence that the UI button itself is defective. Do not bypass it or enable Claude/Grok/Kimi/DeepSeek/API paid routes to make the button active.
- PR #144 also applies bounded waits: 25 seconds per provider HTTP attempt, 300 seconds per seat cascade, and 300 seconds per whole Council request. This addresses indefinite waits; successful pre/post-merge tests were not repeated in this checkpoint.
- No provider API call or Workers AI inference was made during this verification.

### 3. Streamlit deployment fingerprint — still NOT PROVEN

- New expected runtime SHA: `1a9af6d76a43a5f4d82411f89fd79432d0a2809e`.
- Direct read-only page retrieval of the production Streamlit URL returned an Internal Error / inaccessible response. No currently connected free, authorized browser session or Streamlit management connector exposed the authenticated runtime page.
- No fresh app-generated attestation for the new SHA was observed: runtime `git rev-parse HEAD`, PID, Linux procfs process-start timestamp, and complete nine-source bundle SHA-256 are all still NOT PROVEN for this SHA.
- Old fingerprints tied to `f2d0fd3...` are stale and must not be reused. The GitHub branch push is the configured Streamlit deployment trigger but does not by itself prove that the new Streamlit process loaded the commit.
- Gate 7 remains PENDING / UNVERIFIED. Do not claim the council fix is live at runtime until the app-generated attestation matches the exact SHA and complete source bundle.

### 4. Production Supabase SECURITY DEFINER finding — resolved at database level

Fresh read-only checks against Production Supabase project `wzhsilufajemyqtednie` (project status ACTIVE_HEALTHY) returned:
- Migration history includes `20261202091508` / `20261202084448_worker_admin_dispatch_invoker_wrapper`.
- Supabase Security Advisor's complete security check now reports exactly one warning: `auth_leaked_password_protection`. The earlier `authenticated_security_definer_function_executable` finding is no longer present.
- `public.cloudflare_worker_admin_dispatch`: `SECURITY INVOKER` (`prosecdef=false`), fixed `search_path=pg_catalog`; EXECUTE allowed to authenticated, denied to anon and service_role.
- `private_cloudflare.worker_admin_dispatch_internal`: `SECURITY DEFINER` remains intentionally in the non-exposed private schema, fixed `search_path=pg_catalog, auth, private_cloudflare`; its body retains JWT/authenticated-user, operator allow-list, action allow-list, AAL2, payload and audit checks. Authenticated has private-schema USAGE and EXECUTE for this internal dispatcher; anon and service_role have neither.
- Read-only privilege checks found no SELECT grants on `worker_admin_operators`, `worker_admin_audit`, or `worker_admin_allowlist` to anon, authenticated or service_role.
- This verifies the database-level finding is closed. PR #143 remains OPEN / unmerged and its migration file is not yet committed to Production Git history. The PR base is stale (`f055100b5d8dc07f0e5c50e8a809c9b39fcd6b22`, not current `1a9af6d...`); it has zero submitted reviews and zero inline review threads. Its prior exact-head CI #46849684489 and isolated Supabase RLS #46849684638 succeeded, but these are not current-Production-head checks. Do not reapply the already-recorded migration or merge the stale PR without reconciling it onto current Production and obtaining exact-current-head evidence.
- A read-only inventory found one enabled Worker Admin operator with the actions inspect/register/refresh_versions/update_metadata/upload_version/deploy/rollback/set_policy. No standalone table named for owner/approval was found; the current evidence still does not bind that operator row to a verified owner identity/approval. Keep owner↔Worker Admin identity gate NOT PROVEN. No operator row was changed.

### 5. Auth residuals

- The connected Supabase project/organization metadata reports the Supabase organization plan as Free. This does not establish Cloudflare plan or billing.
- Security Advisor still reports `auth_leaked_password_protection` disabled. Official Supabase password-security documentation identifies leaked-password protection as a Pro+ capability; do not upgrade under the strict $0 policy.
- The connected Supabase tool surface has no read-only Auth configuration endpoint for signup, CAPTCHA, or hosted minimum password length. Their exact live settings remain UNVERIFIED; do not infer current values from historical screenshots or application-side code and do not change them through SQL.

### 6. Cloudflare account, usage and active-worker evidence

- Free provider discovery found no Cloudflare account-data provider, and the currently connected tool surface exposes no Cloudflare account connector. No Firecrawl scrape, TinyFish browser run, paid credit or Cloudflare credential was used.
- Latest recorded controlled-account read remains run #46872678704 (2026-12-02T11:35:17Z), artifact #15599091450, status PARTIAL_UNVERIFIED. The Billable Usage endpoint returned HTTP 403. Zero subscription/invoice rows are not proof of Free plan, zero usage or no charges.
- Prior evidence recorded for the canary's active-version/source mapping, 100% traffic allocation and HTTP 200 health remains scoped to that canary report; it is not proof of account Free/Paid status, account-wide Workers AI usage, or all deployed Worker traffic.
- Cloudflare Workers plan, billing/invoice completeness, Billable Usage, actual Workers AI usage, Observability entitlement/ingestion/storage, Log Explorer status and live account-wide Observability settings remain UNVERIFIED. Source-level `observability.enabled=false` in the canary config is not proof of deployed account-wide state.
- The previous account monitor was intentionally disabled after its final report on 2026-12-01. Do not infer account state from missing telemetry and do not recreate a paid/browser-based monitor. Only use a free, authorized first-party read-only account surface if one becomes available.

### 7. PR inventory and release decision

Fresh open-PR inventory after PR #144 merge:
- #143 Worker Admin invoker boundary — OPEN, unmerged, stale base; production migration already applied, but source PR needs safe current-head reconciliation.
- #135 dispatch allowlist revalidation — DRAFT / OPEN / UNMERGED.
- #136 Public Beta handoff documentation — OPEN / UNMERGED.
- #134 Cloudflare gateway documentation — DRAFT / OPEN / UNMERGED.
- #133 Gemini Free confirmation binding — DRAFT / OPEN / UNMERGED.
- #128 and #127 historical Worker Admin negative probes — DRAFT / OPEN / UNMERGED test/evidence PRs.
- #118 autonomous Gemini agent — DRAFT / OPEN / UNMERGED and must remain paused pending Free-tier/no-billing confirmation.
- #112 Clerk pilot — DRAFT / OPEN / UNMERGED and remains isolated/superseded.
- No additional PR was merged, retargeted, or deployed during this checkpoint.

**PUBLIC BETA = NO-GO / BLOCKED.** Confirmed improvement: PR #144 merged and all six post-merge workflows succeeded; the database-level SECURITY DEFINER warning is closed. Outstanding gates still include Streamlit Gate 7 runtime fingerprint, Cloudflare plan/billing/usage/Workers AI/Observability/Log Explorer, current Auth signup/CAPTCHA/minimum-password settings, HIBP limitation, owner↔Worker Admin identity binding, and independent review/approval. The independent review requirement remains waived/not satisfied; CI success and owner authorization are not independent approval.

### 8. Safety and next session

- Strict $0 maintained. No paid provider/API, model inference, browser/scrape credit, secret/token/scope/permission, billing, Auth, DB/RLS, operator, Worker, Cloudflare account, traffic or production source mutation was performed in this checkpoint.
- Do not rerun successful exact-head CI, mobile, Auth, voice, RLS, restore, or backup tests without a relevant source change or concrete regression.
- Next step for runtime proof is a fresh redacted app-generated HOTFIX164.30 deployment attestation from the authenticated Streamlit app, bound to `1a9af6d...`. It must include runtime SHA, current PID, procfs process-start timestamp and complete source-bundle SHA-256. No secrets, cookies, tokens, raw prompts, or user data may be exported.
- Continue to read this acceptance file first, then the newest actual Issue #79 comment, then live Production HEAD, open PRs/reviews/threads, exact-SHA CI and latest Cloudflare evidence.


---

## LATEST EXACT-HEAD DELTA — 2026-12-02 (supersedes older Gate 7/9 and Preview status above)

This delta was produced after re-reading this branch-relative Baseline, then the actual newest Issue #79 comment (#7351526946 at the start of this verification), followed by fresh Production, PR, check-run and Supabase reads. It supersedes older "Supabase Preview skipped" statements for the current Production push only. Evidence-only: no Production source change was made by this update.

### Production and CI

- Protected `gitops-v0.4-final` remains at `1a9af6d76a43a5f4d82411f89fd79432d0a2809e`; PR #144 is CLOSED / MERGED. No second merge occurred.
- Six post-merge push workflows completed SUCCESS on the exact SHA: #46920760757, #46920760833, #46920760699, #46920760798, #46920760617, #46920760832. Conditional HOTFIX164.15 publish remained SKIPPED; Mobile Auth job on push remained SKIPPED (the pre-merge Auth browser test had passed).
- Current exact-SHA Cloudflare Workers & Pages check `Workers Builds: ai-council-cloudflare-canary` is SUCCESS (check run #143601843584; Build ID `80292947-1a1e-4a67-b03b-bd9dc78a2d48`). This is source-build evidence only; it is not an active serving-version/traffic observation.
- Current exact-SHA Supabase App check `Supabase Preview` is FAILURE (check run #143601631271), with the exact output: `Remote migration versions not found in local migrations directory.`
- Direct GitHub Contents reads confirm the file `supabase/migrations/20261202091508_worker_admin_dispatch_invoker_wrapper.sql` is absent from current Production but exists on PR #143's branch. Direct Supabase migration-history read confirms version `20261202091508` is already applied in Production. Do not re-apply the migration.
- PR #143 remains OPEN / UNMERGED, base SHA `f055100b5d8dc07f0e5c50e8a809c9b39fcd6b22`, head `51f49418935dfcef9065165d3a21b782bc647c82`; comparison with current Production is diverged (+7 / behind 2 from merge base) and reviews/inline threads are both zero. Its CI/RLS success was on its own PR head, not current Production. No PR #143 merge or retarget was performed: the explicit merge authorization in this session named PR #144 only.
- Therefore do not state that all exact-head checks are green. The Supabase Preview failure is a real source-migration reconciliation blocker; it is not evidence the already-applied database migration should be run again.

### Direct Supabase confirmation

- Project `ai-council-storage-prod` remains `ACTIVE_HEALTHY`, PostgreSQL 17.11. Migration version `20261202091508` is present.
- Current Security Advisor coverage is COMPLETE; the only security finding is `auth_leaked_password_protection`. The former public SECURITY DEFINER finding is absent.
- Direct read-only SQL verifies public `cloudflare_worker_admin_dispatch` is SECURITY INVOKER with fixed `search_path=pg_catalog`; private `worker_admin_dispatch_internal` remains SECURITY DEFINER in non-exposed `private_cloudflare`, fixed `search_path=pg_catalog, auth, private_cloudflare`. Anon/service_role/PUBLIC cannot execute the internal function; authenticated has the needed private-schema usage/function execute only. No anon/authenticated/service_role SELECT on `worker_admin_operators`.
- Operator table has no GitHub subject/login/id/owner-consent column; Gate 4 remains NOT PROVEN. No operator row or grant changed.
- Performance Advisor has two INFO-level unindexed FK findings on `created_by` and `updated_by`; Health Advisor has no lints.
- Auth settings were not freshly readable from the connected direct Supabase surface in this verification. Keep the last captured Auth configuration as historical/pre-merge evidence only; signup/HIBP/CAPTCHA/minimum-password state is not promoted to fresh current-SHA proof.

### Runtime and Cloudflare

- Streamlit Gate 7 remains NOT VERIFIED for SHA `1a9af6d76a43a5f4d82411f89fd79432d0a2809e`: no fresh app-generated SHA/PID/procfs start-time/nine-source bundle hash. Public app read failed through the read-only web channel; a separate free GET attempt failed DNS resolution. Old `f2d0fd3` fingerprint is stale.
- HOTFIX164.30 Gate 8 remains NOT PROVEN for the new SHA; no fresh app-exported deployment-closure report or independent current-SHA closure result exists.
- Current-SHA Cloudflare Build check passed, but newest controlled account report remains #46872678704 / artifact #15599091450 on old SHA `f2d0fd3...`, internal status `PARTIAL_UNVERIFIED`. The old 100%-traffic/version mapping and /health 200 cannot be carried forward to current SHA.
- Account Workers Free/Paid entitlement, billable usage (previous 403), billing profile/invoices (previous 404/empty), charges, Workers AI actual usage, live Observability/ingestion/retention and Log Explorer remain UNVERIFIED. No account read was available on the new SHA; no paid tool, account token, scope change or inference was used.

### Gate disposition (current)

1. SECURITY DEFINER public Advisor finding: PASS / CLOSED.
2. Hosted HIBP/CAPTCHA: OPEN.
3. Auth settings: PASS_READ_WITH_RESIDUALS only on the earlier captured read; not freshly re-read here.
4. Owner↔Worker Admin GitHub identity: NOT PROVEN.
5. PostgREST private-schema exposure: PASS on existing evidence.
6. Governance: owner-review-only / independent review waived, not an independent PASS.
7. Streamlit new runtime fingerprint: NOT VERIFIED.
8. HOTFIX164.30 current-SHA closure: NOT PROVEN.
9. Cloudflare: PARTIAL / UNVERIFIED; current-SHA build PASS does not prove active traffic or account plan/billing/usage/Observability.

**PUBLIC BETA = NO-GO / BLOCKED.** Current blockers include runtime/closure evidence, Cloudflare active account/traffic/billing/usage proof, HIBP/CAPTCHA, durable owner identity binding, and Supabase Preview's missing local migration file. Do not reapply the migration, widen account scopes, fabricate evidence, or merge PR #143 without its own explicit authorization and current-head reconciliation.

### Persistence and operating continuity

- This evidence addendum is committed only to the evidence branch; Production remains unchanged.
- The newest Issue #79 comment was updated after the baseline write; the next automation prompt refresh must point to that newest actual comment and this evidence branch.
- Existing three daily automations remain enabled at Provider 08:00, Engineering 09:00 and Security/Public Beta 10:00 Asia/Riyadh. Engineering is the sole writer; Provider and Security remain report-only. Two expired standalone Cloudflare monitors remain disabled.
- Strict $0 maintained: no paid credits, provider/Workers AI inference, secrets/tokens/scopes/permissions/billing/Auth/DB/RLS/operator/Cloudflare/Worker/traffic mutations, extra PR merge, production restart or unnecessary successful-test repeat.


---

## OWNER-SUPPLIED LIVE STREAMLIT ATTESTATION AND TARGET-SELECTION DIAGNOSIS — 2026-12-02

This update records the owner-uploaded HOTFIX164.30_DEPLOYMENT_BRIDGE_EVIDENCE.json generated by the live Production Streamlit application at 2026-12-02T16:40:23Z. It is evidence-only and does not change Production.

### Runtime/source identity

- Expected and app-observed Production SHA: 1a9af6d76a43a5f4d82411f89fd79432d0a2809e.
- Runtime source: git_rev_parse_HEAD; expected branch: gitops-v0.4-final.
- Process PID: 289; Linux procfs process start: 2026-12-02T12:18:17.293Z; attestation generated at 16:40:23Z; reported uptime: 15,726 seconds.
- All nine required source files were reported present. Their per-file SHA-256 values were independently recomputed from the exact Production GitHub commit and all nine matched the uploaded attestation:
  - main.py: 19cc665fc02241d3eac1cee45bebf2907b8fca565b67a12b3a0a95eddb5410c4
  - providers.py: 58be9c8c02b39957fe94bd07b50827be4b055806412691eac63e2e58805c1483
  - release_identity.py: 3e7802075490aea3567bd0bc2fb6918e4e01fb7e8aa767f3decaf2785c878466
  - conversation_store.py: 4ce3ca10c8d8e09ce2d2e6bcbaeedc52bda967e8d6531c3ac6f0f387b01d5d8c
  - conversation_v25_runtime.py: a9d92224bb4f5f32633f49ca823559902d07efd6e9a914b4498eddd0041fc78a
  - hotfix16430_deployment_attestation.py: 616758faad5d5136760ea4e0872f6a59c3f9cdc047b893b010bc935e1fdeec6c
  - HOTFIX164.30_DEPLOYMENT_COMMIT_GATE.py: 0f82f6d5b847a16c6d1364fa8eb515064c4f2ed4278d5ec906383174030b04a3
  - HOTFIX164.30_RELEASE_MANIFEST.json: dd36ee8b60f164c055ba9c8ddaa41e0e48d95524a6b74829f723c5e1b0b4fa2e
  - .github/workflows/hotfix164-30-deployment-commit-closure.yml: 577762bb0ae6698f0d3b160717efb4b3521e9deb29200fc3d33259916bf22609
- Independently recomputed canonical nine-file bundle SHA-256: 8b82c33e061ae216576fa30a61dbed42f24f11523c64adb4ca28722cb9fda916, identical to the app report.
- Runtime source identity is now PASS for Production SHA 1a9af6d. The procfs process-start timestamp predates PR #144's merge at approximately 15:56:38Z; therefore this evidence establishes the current source tree and the live process PID/start metadata, but does not establish that the process was restarted after the merge. Preserve this distinction; do not claim a post-merge restart.

### Read-only audit side effects and canonical state

- read_only=true; provider API calls = 0; provider execution = 0; cascade execution = 0.
- New Messages/Requests/Rounds/Bridges: no additions reported; new_requests=0, new_rounds=0, new_bridges=0.
- Canonical counts remained 16 Messages / 16 Requests / 16 Rounds; identity chain and counter consistency PASS; history hash remained stable; no audit side effects observed.
- Overall report status is NOT_PROVEN, not because runtime identity failed, but because the two selected target IDs were the wrong historical records.

### HOTFIX164.30 target-selection correction

The uploaded report selected:
- 58f1dba1a5164b8caa12eb00be111b4c
- 6758325c035a492680030ed83a6368a7

Both are historical NOT_PROVEN records missing CASCADE_SUMMARIES and EXECUTED_MODELS, as well as the application-owned Bridge evidence and projection records needed for closure. Do not attempt to manufacture or reconstruct those missing historical artifacts.

Importantly, the same report independently shows strict live Bridge proof = PASS for these two existing canonical Requests:
- 025b74c0d0e044ac9a54cb56d4bd85f8 (Round 1).
- 947c8cd69e0c4349892423af4751a426 (Round 2).

Each has all ten required artifact categories, Request/Round/Message binding, execution identity and strict live Bridge proof PASS. The next audit should manually select these exact two IDs in the two HOTFIX164.30 target fields, then download a fresh read-only report. Do not press the separate Bridge projection-repair button. No new Request or provider call is needed.

### Council UI / provider eligibility observed in the owner screenshot

- Runtime UI reports 2/7 API seats eligible for the zero-cost dispatch policy: Gemini (seat 2) and Cloudflare Workers AI (seat 8).
- Gemini's explicit configured cascade is gemini-3.8-flash, gemini-3.6-flash, gemini-3.5-flash-lite, gemini-3.1-flash-lite; Cloudflare's configured cascade is only @cf/zai-org/glm-4.7-flash.
- The per-message provider multiselect was empty and the page explicitly stated that no provider was selected. This is the intentional explicit-consent dispatch gate, not proof of a broken Send button. No provider was called in this evidence.
- Configured Free confirmation flags and model allowlists are not independent proof of the real Google/Cloudflare account plan, billing state, or remaining quota. Do not send an inference request until those account facts are established from authorized read-only account evidence.

### Updated release-gate disposition

1. Public SECURITY DEFINER Advisor finding: PASS / CLOSED at the Production database layer; private internal SECURITY DEFINER remains isolated.
2. HIBP leaked-password protection: unresolved on the current Supabase Free plan; do not upgrade.
3. Hosted Auth signup/CAPTCHA/minimum-password live settings: UNVERIFIED.
4. Worker Admin operator-to-owner/GitHub identity binding: NOT PROVEN.
5. PostgREST private-schema exposure: PASS on existing live evidence.
6. Independent review/governance: NOT SATISFIED; owner-only review waiver is not an independent approval.
7. Streamlit runtime source identity: PASS for exact Production SHA and independently matched nine-file bundle; process-start predates merge, so no post-merge restart is claimed.
8. HOTFIX164.30 current-SHA final closure: NOT PROVEN until the audit is re-exported with the two correct existing target IDs and the independent current-SHA closure is confirmed.
9. Cloudflare plan/entitlements, complete billing and billable usage, actual Workers AI usage, current active serving-version/traffic mapping, Observability ingestion/retention and Log Explorer: PARTIAL / UNVERIFIED. The previous Billable Usage 403 is not proof of Free or zero charges.

The exact-Production Supabase Preview failure also remains open: migration version 20261202091508 is already applied in the database, but its local migration file is absent from Production Git and remains only on stale, unmerged PR #143. Do not reapply the migration or merge/retarget #143 without a current-head reconciliation and separate authorization.

PUBLIC BETA remains NO-GO / BLOCKED. Strict $0 maintained. No Production source, Supabase/Auth/RLS, Worker, Cloudflare account, billing, secret, permission, traffic or deployment mutation occurred. No provider inference or successful test rerun occurred in this update.


---

## CURRENT-SHA LIVE ACCEPTANCE UPDATE — 2026-12-02 17:09 UTC

This section supersedes earlier statements in this file that HOTFIX164.30 Gate 8 was still NOT PROVEN or that the current-SHA Cloudflare active-version/traffic mapping had not been established. It does **not** supersede the remaining account-billing, Workers AI usage, Observability, Auth, owner-binding, governance, or Supabase migration residuals below.

### Immutable production identity and evidence locations

- Protected Production branch: `gitops-v0.4-final`.
- Current Production HEAD re-read from GitHub: `1a9af6d76a43a5f4d82411f89fd79432d0a2809e`.
- Production branch remains unchanged in this update.
- Fresh HOTFIX164.30 application report: generated at `2026-12-02T16:54:07Z`; app-observed `git_rev_parse_HEAD` equals the current Production SHA; PID 289; procfs process start `2026-12-02T12:18:17.293Z`.
- Nine source-file SHA-256 values independently recomputed from the exact Production source match 9/9. Canonical source-bundle SHA-256: `8b82c33e061ae216576fa30a61dbed42f24f11523c64adb4ca28722cb9fda916`.
- Preserve the timing caveat: PID 289 started before PR #144 merged at approximately 15:56:38Z. This proves the live application reported the current source tree and complete matching bundle; it does **not** prove a post-merge process restart. No restart was performed or forced.
- The latest application report is stored on evidence-only branch `evidence/hotfix16430/live-closure-20261202`, commit `14c5baedcc5dcfc8172937814079a9d042a233ff`, at `evidence/HOTFIX164.30_DEPLOYMENT_BRIDGE_EVIDENCE.json`. This branch descends directly from current Production and contains only that report file. The report hash independently recorded by the verifier is `fe6dee25e3c2145f7ada296dc7fe20cc850b03b6cdcdeb401ea6af889d425186`.
- The evidence-only acceptance branch and this baseline remain separate from Production.

### HOTFIX164.30 Gate 8 — PASS

- Explicit targets are the existing canonical Requests:
  - Round 1: `025b74c0d0e044ac9a54cb56d4bd85f8`
  - Round 2: `947c8cd69e0c4349892423af4751a426`
- Both target diagnostics have all ten required artifact categories PASS, request/message/round identity bindings PASS, actual executed-model attestations, and strict live Bridge proof PASS. The two bridge hashes are distinct.
- An independent run of the exact Production `HOTFIX164.30_DEPLOYMENT_COMMIT_GATE.py` completed at `2026-12-02T17:09:26Z` using the fresh app report, exact Production source snapshot, release manifest, and a candidate package artifact produced by successful exact-SHA AI Council CI run [#46920760757](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46920760757), artifact ID `15625387928`.
- The CI package attestation is bound to Production SHA `1a9af6d...`, verifies its own package SHA-256 `61d3f8247411b243434622ccc74a18daa3b34ac23d37897dc58f9a2adce7eccb`, and reports `full_release_roundtrip=true`. The nine-file source bundle independently recomputed from that package equals the app report's bundle hash.
- Independent verifier output: `status=PASS`; `live_final_closure_proven=true`; `targeted_scope_status=PASS`; `historical_scope_status=PASS`; `production_head_binding_status=PASS`; `verified_deployed_commit_sha=1a9af6d76a43a5f4d82411f89fd79432d0a2809e`; `errors=[]`; `gate_is_read_only=true`; `provider_api_calls_made_by_gate=0`.
- The original app report's top-level status remains `NOT_PROVEN` because two non-target historical rows lack Cascade Summaries and Executed Models. The independent gate classified those rows under its explicit historical-scope contract: exact two non-target IDs, zero execution events, no identity/counter conflicts, and precisely the two missing artifact types. Their records were not edited, repaired, or claimed as executed. Historical scope therefore passes while preserving their individual `NOT_PROVEN` statuses.
- The GitHub evidence-only push did not start the GitHub Actions closure workflow in this session. The same checked-in independent gate script was instead executed locally against the exact 1a9af6d source snapshot and the successful CI candidate artifact; Production was not changed. Do not mislabel this as a GitHub Actions closure run.
- No new Message, Request, Round, or Bridge was created; no provider API call or cascade execution occurred. Canonical counts and history remained stable at 16/16/16.
- **Gate 8 = PASS for exact current Production SHA and the two explicitly scoped target Requests.**

### Cloudflare — current active source/traffic mapping PASS; account cost and Observability remain unresolved

Fresh controlled read-only account report [run #46928526808](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46928526808), artifact ID `15633355754`, created at `2026-12-02T16:46:37.341488Z`, is bound to exact Production SHA `1a9af6d...`. Its report SHA-256 is `999975e3f36c381e76a00c6ada3c4962accb70f834f0d1df4487fc476e248b79`.

Verified on this exact SHA:
- Worker: `ai-council-cloudflare-canary`.
- Latest deployment: `2026-12-02T15:57:24.880976Z`; exactly one serving version; serving traffic percentage `100`.
- Official Cloudflare Workers Builds check correlated the serving version with Production branch `gitops-v0.4-final` and exact commit `1a9af6d...`: one active version, one mapped version, one matching build, one matching branch, one matching commit, 100% summed deployment traffic, no mismatch reasons. Active source mapping = `PASS`.
- Worker health endpoint HTTP 200; `ok=true`; service and release identities match.
- Returned 24-hour adaptive analytics: 4 requests, 0 errors, 0 subrequests across 4 returned rows. This is only the returned analytics scope, not a billing meter or complete account-wide traffic/usage proof.

Still UNVERIFIED / PARTIAL:
- `/settings` returned `usage_model=standard`, but explicitly `is_account_plan=false`; this is an execution mode, not account Workers Free/Paid entitlement.
- Subscriptions and billing-history reads returned zero rows. This is **not** proof of no charges or Free plan.
- Billing-profile and unpaid-invoice reads returned HTTP 404; billable-usage endpoint returned HTTP 403 and was classified `UNVERIFIED_ALPHA_OR_PERMISSION`. No account-level plan, complete invoices, or billable-usage total can be inferred.
- Credits endpoint returned no record and no exact balance/currency. Empty results are not interpreted as zero balance.
- Workers AI adaptive analytics returned no rows and no neuron/inference estimate; status is `NO_ROWS_RETURNED_NOT_ZERO_USAGE`, not zero usage. Workers AI actual usage remains UNVERIFIED.
- Script settings endpoint returned HTTP 200 but omitted the Observability object and its enabled field. The Worker settings endpoint also omitted Observability. Observability configuration, ingestion, retention, and Log Explorer entitlement/status remain UNVERIFIED.
- This proves one Worker’s active version and 100% of that Worker’s deployment traffic mapping; it does not prove every application request uses that Worker.

### Current Supabase Auth and PostgREST read

The same exact-SHA controlled account report read Auth successfully (HTTP 200; `auth_status=PASS` means the report could read settings, not that every setting satisfies Beta policy):
- Signup remains enabled; email autoconfirm is off.
- Minimum password is 12 characters, matching the project's previously selected setting. The earlier acceptance record explicitly says preserve 12 and do not change it to 14.
- CAPTCHA is disabled; leaked-password protection is disabled.
- Lowercase, uppercase, digits, and symbols are required.
- TOTP enrollment and verification are enabled; phone and WebAuthn enrollment are disabled.
- Password-change reauthentication is disabled; email and verification rate limits are present.
- No Auth setting was changed. HIBP protection remains unavailable under the project's Free plan; do not upgrade under the $0 policy.
- PostgREST read HTTP 200: private schema `private_cloudflare` is not exposed and is not in the extra search path; PostgREST read gate PASS.
- The public SECURITY DEFINER Advisor warning had already been closed by the public SECURITY INVOKER wrapper and private isolated SECURITY DEFINER implementation. Do not continue listing Gate 1 as open.

### Council sending behavior — clarify 2/7

- Production UI's `2/7` counts the two API seats currently eligible under configured credentials, explicit model allowlists, and zero-cost policy: Gemini (seat 2) and Cloudflare Workers AI (seat 8). It does not count model IDs and does not prove current quota or live availability.
- Per-message provider selection intentionally starts empty after PR #144. The operator must explicitly select the desired seat(s) before Send becomes enabled, or explicitly choose save-without-AI. No provider is auto-selected and no implicit inference is allowed. This is intended consent/cost behavior, not a broken Send control.
- Gemini Free Tier public pricing is zero-cost for eligible models within the applicable quota and eligibility rules; the model list/credential count remains separate from proof of this specific project's billing linkage or quota. No Gemini or Cloudflare inference test was performed in this update.
- Do not change default provider selection or dispatch to a provider without explicit per-message user selection.

### Updated nine-gate disposition

1. Public SECURITY DEFINER Advisor finding: **PASS / CLOSED**.
2. HIBP leaked-password protection: **OPEN / UNAVAILABLE on current Supabase Free plan**; do not upgrade. CAPTCHA is separately disabled in current Auth settings.
3. Hosted Auth settings: **READ / RESIDUALS OPEN** — signup enabled, CAPTCHA off, HIBP off, minimum password 12 rather than 14; no change made.
4. Worker Admin operator-to-owner/GitHub identity binding: **NOT PROVEN**.
5. PostgREST private-schema exposure: **PASS**.
6. Independent governance review: **NOT SATISFIED**; owner-only review/waiver is not independent approval. Relevant current PRs #133, #135 and #143 have no submitted reviews or inline review threads; PR #118's owner COMMENTED review is not independent.
7. Streamlit runtime source identity: **PASS** for exact current SHA and all nine source-file hashes; do not claim a post-merge process restart.
8. HOTFIX164.30 deployed-commit and two-target live Bridge closure: **PASS** by the independent gate output above.
9. Cloudflare: **PARTIAL / UNVERIFIED** — active serving version/source/traffic mapping and Worker health pass, but account plan/entitlements, complete billing, Workers AI usage, Observability and Log Explorer remain unverified.

Additional repository residual:
- Supabase Preview exact-current-SHA check still fails because migration version `20261202091508` is already in the Production database history but its local migration file is absent from Production Git and remains in open stale PR #143. Do not reapply it, merge, rebase, or retarget that PR without current-head reconciliation and separate specific approval.
- PR #133 (Gemini project/key-bound confirmation) and PR #135 (dispatch-time fresh zero-cost allowlist revalidation) are also stale-base proposals, without independent reviews; do not merge them as-is. PR #143 is open with zero reviews/threads and must be reconciled separately.
- No Production source, account, Auth/RLS, secret, permission, billing, Worker, deployment, traffic or settings mutation occurred in this update. No provider inference or paid-credit/tool use occurred.

**PUBLIC BETA = NO-GO / BLOCKED.** Gates 1, 5, 7 and 8 are PASS. Gates 2, 3, 4, 6 and 9 still prevent a truthful GO decision. Do not change this decision until these residuals have evidence-based closure and the required independent review.


---

## LIVE CONTINUATION UPDATE — 2026-12-02 20:30 Asia/Riyadh

This evidence-only update records the current review after the previously published baseline commit `245852a6320278f8a2d14fe7b1bedbea25c34568`. It does not change Production.

### Revalidated Production and PR #144

- Protected Production branch `gitops-v0.4-final` remains at `1a9af6d76a43a5f4d82411f89fd79432d0a2809e`.
- PR #144 remains CLOSED / MERGED at that exact SHA.
- All six post-merge push workflows remain SUCCESS on the exact SHA: AI Council CI #46920760757; HOTFIX164.15 #46920760833 (conditional publish step SKIPPED); HOTFIX164.16 #46920760699; HOTFIX164.17 #46920760798; Voice #46920760617; Mobile #46920760832 (Auth subjob SKIPPED on the push event; exact pre-merge Auth browser #46895067979 passed).
- No successful check was rerun in this continuation.

### Current open PR inventory and governance

- PR #143: OPEN / UNMERGED; head `51f49418935dfcef9065165d3a21b782bc647c82`; base points to stale Production ancestor `f055100b5d8dc07f0e5c50e8a809c9b39fcd6b22`; compare against current Production is DIVERGED (7 ahead / 2 behind; merge base f055100). It contains the local source file for migration `20261202091508`, the revised 27-assertion gateway test, and docs. It has zero submitted reviews and zero inline review threads.
- PRs #136, #135, #134, #133, #128, #127, #118 and #112 remain OPEN / UNMERGED with stale base SHAs. None has an independent approval; #118 has only an owner-authored COMMENTED review. All nine open PRs have zero inline review threads.
- Do not merge/rebase/retarget stale PR #143 or merge stale provider/security proposals directly. The migration is already applied to the Production database; never reapply it. Any source synchronization must be prepared from current Production in a separate isolated branch and must not alter Production until its own acceptance checks and required review pass.

### Supabase live reads — fresh delta

- Production project `ai-council-storage-prod` is ACTIVE_HEALTHY.
- Current Supabase Security/Performance/Health checks are complete. The only warning returned is `auth_leaked_password_protection`; the public SECURITY DEFINER Advisor finding remains CLOSED. Do not report the public SECURITY DEFINER warning as open.
- Production migration history includes `20261202091508` / `20261202084448_worker_admin_dispatch_invoker_wrapper`. Its SQL source file is still absent from the current Production Git tree and exists on stale PR #143. This is repository migration-source drift and explains why Supabase Preview reports that the remote migration version is missing locally. No migration was reapplied.
- Private `private_cloudflare` schema and Worker Admin tables remain private; the existing PostgREST/private-schema acceptance remains PASS.
- A new read-only identity diagnostic found exactly one enabled Worker Admin operator row and one active Auth user, but zero operator rows with a matching GitHub OAuth identity whose login is `Mamoussa1966`. Therefore owner-to-operator identity binding remains NOT PROVEN. No user/operator rows or privileges were changed. Do not enroll, disable, or modify any operator to manufacture a match.
- Previously read hosted Auth settings remain: sign-up enabled, CAPTCHA disabled, HIBP disabled, minimum password length 12. The 12-character minimum is the selected project policy, not a 12-vs-14 defect. HIBP is the remaining Supabase warning and is unavailable under the current Free-plan constraint; do not upgrade.

### Current Cloudflare evidence status

- The latest controlled read is still run #46928526808, exact-SHA-bound to Production `1a9af6d...`, artifact #15633355754. It reports Worker `ai-council-cloudflare-canary` with one serving version, 100% of that Worker's deployment traffic mapped to the current Production branch/SHA, official Workers Builds source mapping PASS, and health HTTP 200.
- Its adaptive Workers analytics returned 4 requests, 0 errors and 0 subrequests across the returned rows only. This is not a billing meter, does not prove all application traffic, and does not establish a complete account-wide total.
- Cloudflare account Workers Free/Paid plan and entitlements remain UNVERIFIED. Subscription/billing-history empty results, profile/invoice HTTP 404, and Billable Usage HTTP 403 do not prove Free status or zero charges.
- Workers AI exact usage remains UNVERIFIED. Empty adaptive analytics rows are `NO_ROWS_RETURNED_NOT_ZERO_USAGE`, not zero.
- Worker Observability configuration, ingestion, retention and Log Explorer entitlement remain UNVERIFIED because the required root Observability fields were omitted from the returned settings.
- No new Cloudflare account read was available during this continuation. No Cloudflare settings, traffic, Worker deployment, token or account permission was changed.

### Council send behavior — distinguish explicit consent from an outage

- Production UI's `2/7` means Gemini seat 2 and Cloudflare Workers AI seat 8 meet the local configured eligibility/allowlist rules. It does not prove current account entitlement, quota or zero-charge status.
- PR #144 intentionally leaves per-message provider selection empty by default. Send is disabled until a user explicitly selects an eligible seat, or explicitly chooses the no-AI save-only path. This is an explicit-consent/cost guard, not a global application outage and not permission to auto-select a provider.
- Do not dispatch Gemini or Workers AI until the relevant account-level zero-cost entitlement/quota is supported by current authorized account evidence. No provider inference or Workers AI call occurred in this continuation.

### Nine-gate decision

1. Public SECURITY DEFINER Advisor finding: PASS / CLOSED.
2. HIBP: OPEN / unavailable on current Supabase Free plan.
3. Auth settings: READ / configuration captured; signup enabled and CAPTCHA disabled remain residuals; password minimum 12 matches selected policy.
4. Worker Admin owner-to-operator identity: NOT PROVEN (fresh diagnostic found no matching GitHub identity).
5. PostgREST private-schema exposure: PASS.
6. Independent review/governance: NOT SATISFIED; owner-only waiver/comment is not independent approval.
7. Streamlit runtime source identity: PASS for exact Production SHA and matching nine-file source bundle. PID 289 process-start `2026-12-02T12:18:17.293Z` predates the PR #144 merge; no post-merge restart is claimed.
8. HOTFIX164.30 targeted live Bridge/deployed-commit closure: PASS for existing Requests `025b74c0d0e044ac9a54cb56d4bd85f8` and `947c8cd69e0c4349892423af4751a426`, read-only and zero provider calls.
9. Cloudflare: PARTIAL / UNVERIFIED for plan, billing/Billable Usage, exact Workers AI usage, Observability and Log Explorer. Active Worker source/traffic mapping and health pass, but this does not close account entitlement/cost evidence.

**PUBLIC BETA = NO-GO / BLOCKED.** Gates 2, 3 (residual settings), 4, 6 and 9 are not closed. Do not change the release decision without authentic, current account evidence and the required independent governance approval.

### Side effects and cost boundary

This continuation used read-only GitHub and Supabase queries only. No Production source ref, migration, Auth setting, RLS policy, operator, secret, API token, scope, permission, billing, Cloudflare Worker, traffic allocation or deployment was changed. No provider inference, paid API, paid browser, scraping credit or monitoring plan was used. No successful test was repeated.


---

## LIVE CONTINUATION UPDATE 2 — 2026-12-02 20:42 Asia/Riyadh

### Isolated correction for Production migration source drift

- Created replacement branch `fix/production-worker-admin-migration-source-sync-20261202` directly from exact current Production HEAD `1a9af6d76a43a5f4d82411f89fd79432d0a2809e`.
- Opened PR #145: https://github.com/Mamoussa1966/free-chat-app/pull/145
- Current PR head: `4707563d0ba80c11d761accbac1cea3ec26896b2`; base exact Production SHA `1a9af6d...`; GitHub currently reports OPEN / UNMERGED / MERGEABLE, 3 files changed, 340 additions / 3 deletions.
- PR #145 restores already-applied migration source `supabase/migrations/20261202091508_worker_admin_dispatch_invoker_wrapper.sql`, updates the gateway pgTAP test from the stale 21-assertion SECURITY DEFINER expectation to the 27-assertion SECURITY INVOKER/private-boundary suite, and adds a reconciliation note.
- The SQL was copied from the existing stale PR #143 source branch; it is not a new migration design. Supabase Production history already records version `20261202091508`. **No migration was run or reapplied on Production.**
- Current status checks on the new PR: zero combined commit statuses; GitHub Actions run history returned no push or pull_request workflows yet; branch-filtered Actions run list returned total_count=0. Therefore CI and Supabase migration test status are PENDING / NOT RUN, not PASS. Do not merge until exact-head validation actually appears and passes.
- PR #145 has zero submitted reviews and zero inline threads at creation. Independent review is still unsatisfied.
- PR #143 remains open on its stale base and must not be merged or retargeted directly. PR #145 is the current-base replacement for source synchronization; it is not an authorization to modify Production.

### Safety boundary for PR #145

No Production branch update, database migration execution, Auth/RLS/operator mutation, secret/token/scope/permission change, billing action, Worker deployment, traffic change, provider inference, Workers AI inference, paid service or paid credit occurred. The source-only branch/PR is isolated. The Public Beta decision remains NO-GO until every required gate and independent approval is satisfied.


---

## OFFICIAL CLOUDFLARE COST / API REFERENCE UPDATE — 2026-12-02

These official references were checked against Cloudflare documentation current on 2026-12-02. They clarify product rules; **they do not prove this account's actual plan, usage or charges**.

### Observability cost boundary (pricing effective 2026-12-01)

Official pricing: https://developers.cloudflare.com/observability/pricing/

- Observability Free includes 0.5 GB/day ingestion and seven-day retention. When the daily Free allowance is reached, Cloudflare stops ingesting new data until the next 00:00 UTC reset.
- Observability Paid includes 50 GB per billing cycle and 10 GB-month storage; additional ingestion is $0.25/GB and additional storage $0.10/GB-month.
- These are published general rates, not an account-specific entitlement read. Do not enable or change Observability until the account plan/usage controls are verified and the intended configuration is confirmed to remain within the zero-dollar policy.

### Log Explorer is not a free substitute

Official Log Explorer (Legacy) pricing, updated 2026-12-01: https://developers.cloudflare.com/observability/logs/log-explorer/pricing/

- Log Explorer is a paid add-on; it has no free version or trial.
- Do not enable Log Explorer or ingest its legacy datasets under the hard $0 constraint. Its paid add-on status remains a blocker to using it as a free substitute for ordinary Workers Observability.

### Billable Usage API access limitation

Official Cloudflare API reference: https://developers.cloudflare.com/api/resources/billing/subresources/usage/methods/get_account_usage_v2/

- `GET /accounts/{account_id}/billable/usage` is documented as **Alpha / Restricted**.
- It returns usage records, including metered usage within free-tier allowances; it does not return cost/pricing fields. Cloudflare documents a separate `POST` with `Metric: cost` for rated costs.
- The endpoint's 403 in our account read therefore remains an access/eligibility blocker, not proof of no usage or no billing.
- The legacy V1 billable-usage endpoints are also Alpha and deprecated. Do not rely on an unverified fallback or infer zero charges.

### Workers plan reference

Official limits: https://developers.cloudflare.com/workers/platform/limits/ (updated 2026-11-25)

- Workers Free has a published limit of 100,000 requests/day and 10 ms CPU time per request.
- Workers Paid has no request limit and a five-minute CPU limit. These general plan definitions do not identify the user's account plan.
- Keep the account Workers plan, billing status and actual use UNVERIFIED until the account-specific official read succeeds.

### Traffic evidence interpretation

The current Cloudflare run #46928526808 proves a serving Worker version with 100% of that Worker's **deployment-version traffic allocation** on the version mapped to the current Production SHA, plus a health HTTP 200 and four requests in the returned adaptive Analytics rows. It does not prove that 100% of end-user AI Council application traffic traverses that Worker, that every request in the full 24-hour window was returned, or that all returned requests were user traffic rather than health/other invocations. Preserve this narrow interpretation until complete, account-authorized Analytics establishes the user-traffic path and scope.

No Cloudflare setting, plan, ingestion, Log Explorer dataset, token, Worker, deployment, traffic or billing configuration was changed by this documentation check.


---

## WORKERS AI FREE-ALLOCATION REFERENCE — 2026-12-02

Official Cloudflare Workers AI pricing (updated 2026-11-18): https://developers.cloudflare.com/workers-ai/platform/pricing/

- Workers AI publishes a free allocation of 10,000 Neurons per day. The daily limit resets at 00:00 UTC.
- On Workers Free, requests above the allocation fail rather than accrue overage. On Workers Paid, usage above the daily free allocation is billed at $0.011 per 1,000 Neurons; the Paid Workers plan also has its own minimum account charge.
- Cloudflare explicitly lists `@cf/zai-org/glm-4.7-flash` as a model available on Workers Free, while several other resource-intensive models require Workers Paid / paid billing.
- Current Production source `providers.py` (blob `021c62402684b184aaa99bdda79a6e39bb14e7e7`) allowlists only `@cf/zai-org/glm-4.7-flash` for Workers AI. Its allowlist is therefore consistent with Cloudflare's published Free-model list as of this check.
- **This does not prove the user's Cloudflare account is on Workers Free, that the account has no paid Workers subscription, or that today's neuron usage is within 10,000.** The controlled account report still returned no Workers AI analytics rows, which remains `NO_ROWS_RETURNED_NOT_ZERO_USAGE`. Do not dispatch this model until the account plan and daily neuron usage are verified through an authorized account read.
- No Workers AI inference request was made as part of this documentation/model-allowlist verification.


---

## STALE PR #143 — SUPERSESSION NOTICE RECORDED

- Added a PR-thread warning comment #7353497559 to PR #143: https://github.com/Mamoussa1966/free-chat-app/pull/143#issuecomment-7353497559
- The notice states that PR #143 is based on stale/diverged Production ancestry, must not be merged or retargeted directly, and that PR #145 is the current-base replacement for source synchronization.
- PR #143 remains open/unmerged; it was not closed, merged, rebased or retargeted. The notice is a preventive governance comment only.
- PR #145 remains open/unmerged and CI has not yet run; no validation or release claim is upgraded by this comment.


---

## LIVE CONTINUATION UPDATE 3 — 2026-12-02 21:04 Asia/Riyadh

This update records a fresh read-only repository/CI/review/automation inspection. It supersedes older status statements where they conflict. It does not authorize or perform production mutations.

### Production identity and Council send reliability

- Direct GitHub branch read confirms protected Production `gitops-v0.4-final` HEAD remains `1a9af6d76a43a5f4d82411f89fd79432d0a2809e`.
- PR #144 is CLOSED / MERGED at that exact SHA. The commit signature is verified by GitHub.
- Six exact-head push workflows are completed SUCCESS: AI Council CI (#2244); HOTFIX164.15 (#242; conditional publish remains SKIPPED, not a publish); HOTFIX164.16 (#225); HOTFIX164.17 (#221); Mobile UI (#100); Voice (#236). No successful workflow was rerun in this continuation.
- The production Send guard is deliberate: the user must explicitly select an eligible seat before Send, or explicitly choose the save-without-AI path. An empty provider selection disables Send; this is not an outage and must not be bypassed with automatic provider selection.
- Provider execution waits are bounded (25 seconds per provider HTTP attempt; 300 seconds per seat cascade and whole request). The existing ten-model Free cascade and zero-cost eligibility guards remain preserved. No provider or Workers AI inference was performed.

### Streamlit runtime identity — Gate 7 PASS, with restart caveat

- The app-generated read-only attestation reports runtime `git_rev_parse_HEAD=1a9af6d76a43a5f4d82411f89fd79432d0a2809e`, matching Production.
- PID 289; procfs process start `2026-12-02T12:18:17.293Z`.
- All nine runtime source-file SHA-256 values were independently recomputed from the exact Production source and match 9/9. Canonical source-bundle SHA-256: `8b82c33e061ae216576fa30a61dbed42f24f11523c64adb4ca28722cb9fda916`.
- Gate 7 is PASS for current source identity and bundle equality. The PID start predates PR #144's merge at approximately 15:56 UTC; do not claim a post-merge process restart. No restart/redeploy was performed or required to refresh this evidence.

### HOTFIX164.30 — Gate 8 PASS

- Independent read-only deployed-commit verifier on exact Production SHA `1a9af6d76a43a5f4d82411f89fd79432d0a2809e` returned `status=PASS`, `live_final_closure_proven=true`, target/historical scope PASS, production-head binding PASS and `errors=[]`.
- The two explicitly selected existing Requests are `025b74c0d0e044ac9a54cb56d4bd85f8` (Round 1) and `947c8cd69e0c4349892423af4751a426` (Round 2). Both passed all ten evidence categories, message/request/round identity bindings, executed-model attestation and strict Bridge proof.
- This verifier ran locally at `2026-12-02T17:09:26Z` using the exact Production source and successful exact-SHA CI package. It was NOT a newly executed GitHub Actions closure run; do not label it as one.
- Two unrelated historical Requests `58f1dba1a5164b8caa12eb00be111b4c` and `6758325c035a492680030ed83a6368a7` remain individually NOT_PROVEN for missing historical Cascade Summaries / Executed Models. They were not changed or relabeled.
- No Message, Request, Round or Bridge was created; no provider call/cascade was invoked; canonical counts remained 16/16/16.

### Cloudflare — Gate 9 PARTIAL / UNVERIFIED

- Latest controlled account report remains run #46928526808, artifact #15633355754, exact-SHA-bound to Production `1a9af6d...`.
- Worker `ai-council-cloudflare-canary` reports one serving version; 100% of that Worker's deployment-version traffic allocation maps to the exact current Production SHA; official Workers Builds source mapping PASS; health endpoint HTTP 200 with matching service/release identity.
- Returned adaptive 24-hour analytics show 4 requests, 0 errors and 0 subrequests across returned rows only. This does not prove complete account-wide totals or that all end-user AI Council traffic passes through this Worker.
- Account Workers Free/Paid plan and entitlements remain UNVERIFIED. `usage_model=standard` with `is_account_plan=false` is not a plan entitlement. Empty subscription/billing-history results, invoice/profile HTTP 404, credits with no exact balance, and Billable Usage HTTP 403 are not proof of Free status or zero charges.
- Workers AI actual Neurons/inference usage remains UNVERIFIED; no returned rows means `NO_ROWS_RETURNED_NOT_ZERO_USAGE`, not zero.
- Observability settings omitted the required Observability object/enabled field. Configuration, ingestion, retention and Log Explorer entitlement/status remain UNVERIFIED. Do not enable paid Log Explorer or change any account setting under the $0 policy.
- The controlled account workflow `.github/workflows/controlled-account-acceptance.yml` is read-only and gated to the protected Production ref / `acceptance-readonly` environment. It supports `workflow_dispatch` and schedule, but the connected GitHub tools in this session expose GET/read operations only and no workflow-dispatch action; no new run was fabricated or triggered. No direct Cloudflare account connector is available here. Do not use paid browser/scraping credits or widen token scopes to work around this limitation.

### Supabase security, Auth and identity gates

1. Public SECURITY DEFINER Advisor finding: PASS / CLOSED. The public wrapper is SECURITY INVOKER; the isolated private implementation remains SECURITY DEFINER with fixed search path and scoped privileges. Do not reopen the closed public finding.
2. Leaked-password protection (HIBP): OPEN / unavailable on the current Supabase Free plan; do not upgrade.
3. Hosted Auth: READ / RESIDUALS OPEN. Last exact-SHA read: signup enabled, CAPTCHA disabled, HIBP disabled, password minimum 12. Twelve characters is the selected policy and is not a 12-versus-14 defect. No Auth setting changed.
4. Worker Admin operator-to-owner GitHub identity binding: NOT PROVEN. The read-only diagnostic found no operator row with a matching GitHub OAuth identity for the owner. Do not manufacture identity links or change operator enrollment.
5. PostgREST private-schema exposure: PASS.
6. Independent governance review: NOT SATISFIED. Owner-only review/waiver is not independent approval.
7. Streamlit source identity: PASS with the process-start caveat above.
8. HOTFIX164.30 deployed-commit/two-target closure: PASS with the scope limitations above.
9. Cloudflare: PARTIAL / UNVERIFIED as described above.

### Migration-source reconciliation and open PRs

- Production database migration version `20261202091508` is already applied. Never reapply it.
- PR #145 is the current-base, source-only reconciliation on base SHA `1a9af6d...`, head `4707563d0ba80c11d761accbac1cea3ec26896b2`. It restores the already-applied migration file, updates the gateway test to the 27-assertion SECURITY INVOKER/private-boundary contract, and adds reconciliation documentation. Current inspection found no commit statuses, no pull_request/push workflow runs, no submitted reviews and no review threads. CI is PENDING / NOT RUN. Do not merge it before exact-head checks and required independent governance review.
- PR #143 is stale/diverged (base `f055100...`); Issue #79 comment #7353497559 marks it superseded by #145. It remains open/unmerged. Do not merge, retarget, rebase or reapply its migration.
- Ten PRs are currently OPEN / UNMERGED: #145, #143, #136, #135, #134, #133, #128, #127, #118 and #112. Their current heads/bases were re-read. #136/#135/#134/#133/#128/#127/#118/#112 are on old Production bases; prior successful CI on their current heads does not establish current-base readiness or independent approval. #118 has only an owner-authored COMMENTED review, not an independent approval. No open PR has a new independent approval; no review-thread closure is claimed.
- Exact-head run inspection found PR #145 has no runs/statuses yet. Other PRs have prior successful runs on their listed heads, plus intentional Python Compatibility skips where shown. No CI was repeated.

### Daily automation state

- The three existing daily tasks remain enabled: provider monitoring at 08:00, Engineering (sole Baseline/Issue #79 writer) at 09:00, and Security/Public Beta report-only at 10:00, all Asia/Riyadh.
- The two standalone Cloudflare monitoring tasks remain paused/expired after 2026-12-01. They were not resumed because no free, authorized account-session path is available; the account workflow cannot be manually dispatched via the connected GET-only GitHub tool.
- Preserve the existing roles, schedules, zero-cost limits and no-duplicate automation policy.

### Release decision and non-actions

**PUBLIC BETA = NO-GO / BLOCKED.** Gates 1, 5, 7 and 8 pass. Gates 2, 3 residuals, 4, 6 and 9 prevent a truthful GO. Do not announce GO, auto-select providers, or bypass any gate.

This continuation used read-only GitHub repository/workflow/review inspection and existing recorded acceptance evidence. No Production branch or database mutation, migration execution, Auth/RLS/operator change, secret/token/scope/permission change, billing action, Cloudflare settings/deployment/traffic change, Streamlit restart, provider inference, Workers AI inference, paid tool/credit use, PR merge, or successful-test rerun occurred.

**Next safe action:** continue read-only tracking of PR #145 exact-head validation and collect a new controlled Cloudflare/Supabase account report only through the already-protected read-only workflow when a free authorized trigger is genuinely available. Reassess Public Beta only after all nine gates and required independent governance are evidenced.


---

## DAILY AUTOMATION PROMPT REFRESH — 2026-12-02 21:10 Asia/Riyadh

After the live verification recorded above, the three existing active daily automation prompts were updated successfully to point to the current authoritative Baseline and newest Issue #79 comment. Their schedules and enabled states were preserved:

- Provider report-only: 08:00 Asia/Riyadh; enabled/active.
- Engineering sole durable Baseline/Issue #79 writer: 09:00 Asia/Riyadh; enabled/active.
- Security / Public Beta report-only: 10:00 Asia/Riyadh; enabled/active.

Role boundaries remain unchanged. Engineering alone may update the permanent acceptance record after verified material evidence. Provider and Security tasks remain report-only and must not write the Baseline/Issue #79 or perform provider calls / production mutations.

The two standalone Cloudflare monitoring tasks remain paused/expired after 2026-12-01. No duplicate task was created and neither task was resumed. No free, authorized direct Cloudflare account session or GitHub workflow-dispatch action is available in the current connected toolset. The protected read-only workflow remains the intended evidence path; use it only when its existing schedule or a genuinely authorized free trigger runs. Do not bypass the gate, widen token scopes, or use paid browser/scraping credits.

The three updated prompts preserve strict $0, read-only account evidence, stop-on-quota, no secrets/tokens/scope/permission/billing/Auth/RLS/operator/Worker/traffic/Production writes, no automatic provider selection, and no repeating successful tests without material reason.


---

## WORKFLOW DISPATCH / READ-ONLY ACCESS REQUIREMENTS — 2026-12-02

### PR #145 latest state

- PR #145 remains OPEN / UNMERGED, based on current Production `1a9af6d76a43a5f4d82411f89fd79432d0a2809e`, with head `4707563d0ba80c11d761accbac1cea3ec26896b2`.
- Latest branch-scoped Actions query for `fix/production-worker-admin-migration-source-sync-20261202` returned `total_count=0`. No exact-head test pass or failure is available.
- No Production migration was executed; the restored migration file reproduces the already-applied version `20261202091508`.

### Workflow trigger routing confirmed from current workflow source

- `.github/workflows/ci.yml`: `pull_request`, `push`, `schedule`, `workflow_dispatch`.
- `.github/workflows/supabase-rls-tests.yml`: `pull_request` with `supabase/**` path filters and `workflow_dispatch`; it creates an isolated local Supabase stack, resets the local DB only, runs pgTAP, and stops the local stack.
- `.github/workflows/controlled-account-acceptance.yml`: `schedule` and `workflow_dispatch`; its job guard explicitly permits manual dispatch only on `refs/heads/gitops-v0.4-final` and actor `Mamoussa1966`. The Cloudflare account read must therefore target Production, not PR #145.

### Current GitHub connection limitation

- All available GitHub tool operations were inspected. The connector supports GET/read operations, repository-content writes, PR creation/review management, and existing workflow-run inspection/re-run where applicable; it exposes no POST action to create a workflow-dispatch event.
- The generic GitHub `fetch` tool is GET-only. Therefore it cannot invoke `POST /repos/Mamoussa1966/free-chat-app/actions/workflows/{workflow_id}/dispatches`.
- Repository metadata reports admin-level user permission, but the available connection still lacks an exposed workflow-dispatch operation. Do not equate repository admin metadata with an actual callable POST method.
- GitHub's official workflow-dispatch endpoint requires repository `Actions: write` for fine-grained tokens. It accepts a branch/tag `ref` and optional inputs.
- No dispatch was sent in this continuation. No check is claimed as PASS.
- Required dispatches once the capability is connected:
  1. `ci.yml` on `fix/production-worker-admin-migration-source-sync-20261202`, exact PR #145 head.
  2. `supabase-rls-tests.yml` on the same PR branch, to apply migrations only in local isolated Supabase and execute the 27 pgTAP assertions.
  3. `controlled-account-acceptance.yml` on `gitops-v0.4-final` only, to get fresh exact-Production-SHA Cloudflare account evidence.
- Do not alter Production or create meaningless commits merely to manufacture a workflow event. Do not merge PR #145 before exact-head tests and independent review.

### Cloudflare's minimal read-only scope set, cross-checked against official documentation

The existing `CLOUDFLARE_READONLY_API_TOKEN` secret value and its scope list are not readable via the current connector. No token has been created, rotated, modified or copied into chat. For the planned reads, verify that the existing token has only the following read access where needed:
- `Billing Read` (Account): billing profile, subscriptions, invoices and entitlements.
- `Account Analytics Read` (Account): account-level analytics datasets.
- `Workers AI Read` (Account): Workers AI resource read access.
- `Account Settings Read` (Account): account-level features and resource metadata.
- `Workers Metadata Read-Only`, scoped only to `ai-council-cloudflare-canary`: Worker observability metadata, metrics, logs and traces without script source content or secret values.
- `Workers CI Read` or `Workers Scripts Read` only if a specific documented read endpoint in the workflow requires it. No Write/Edit/Admin scope is justified for this acceptance read.
- Even with Billing Read, a Billable Usage Alpha/restricted endpoint may return 403; this must remain UNVERIFIED and must never be converted to zero usage.

### Independent review

- PR #145 has zero submitted reviews and zero inline review threads.
- The repository owner cannot satisfy the independent-review requirement by reviewing their own PR. A second real GitHub identity with write/collaborator access must inspect the exact head plus CI evidence and submit an approving review.
- No reviewer username is currently recorded. Do not invent a reviewer or count owner-only comments/waivers as independent approval.

### Actual prerequisites (not further blanket authority)

1. A connected GitHub Actions dispatch operation backed by a token with repository `Actions: write`, or an owner-side dispatch through the GitHub UI.
2. Confirmation that the existing Cloudflare read-only token has the minimum scopes listed above. If it does not, any replacement/rotation must be separately handled securely; never paste a token into chat.
3. The GitHub login of a trusted independent reviewer who can submit an approving review on PR #145.

Until these are available, PR #145 validation remains NOT RUN, Cloudflare plan/billing/Workers AI/Observability reads remain at their latest evidenced states, and PUBLIC BETA remains NO-GO. No Production, Auth, RLS, operator, secret, token, permission, billing, Worker, traffic, or deployment setting was changed here. No provider/Workers AI inference or paid tools/credits were used.


---

## USER-CONFIRMED EXECUTION PREFERENCES — 2026-12-02

The user explicitly confirmed:
- Test execution mode: **MANUAL**.
- Independent reviewer GitHub login: **not yet identified**.
- Cloudflare access: **use existing permissions only**.
- Hard cost limit: **$0**.
- Do not request, expose, paste, or transmit any Secret in chat.

### Fresh repository / PR #145 revalidation

- Production `gitops-v0.4-final` HEAD remains `1a9af6d76a43a5f4d82411f89fd79432d0a2809e`.
- PR #145 remains OPEN / UNMERGED / mergeable, base exactly current Production SHA `1a9af6d...`, head `4707563d0ba80c11d761accbac1cea3ec26896b2`.
- PR #145 currently has zero submitted reviews and zero inline review threads.
- No push or pull_request workflow run exists for the exact PR #145 head; exact-head validation remains NOT RUN.
- Current open PR inventory: #145, #143, #136, #135, #134, #133, #128, #127, #118, #112. PR #145 is the only one based on current Production SHA. The other nine use stale base SHAs; PR #143 is explicitly superseded by #145 and must not be merged/rebased/retargeted directly.
- Current Production workflow sources confirm:
  - `.github/workflows/ci.yml`: pull_request, push, schedule and workflow_dispatch.
  - `.github/workflows/supabase-rls-tests.yml`: pull_request path-filtered to `supabase/**`, and workflow_dispatch. Its validation is local-only (local Supabase reset + pgTAP), not a Production DB migration.
  - `.github/workflows/controlled-account-acceptance.yml`: schedule and workflow_dispatch, with an explicit guard that manual dispatch is accepted only on `gitops-v0.4-final` by actor `Mamoussa1966`; Cloudflare/Supabase account reads must not run from PR #145.
- The connected GitHub toolset exposes no workflow-dispatch POST action. Generic GitHub fetch is GET-only. It cannot invoke GitHub's `POST /actions/workflows/{workflow_id}/dispatches`; no dispatch has been sent. This is a connector capability limitation, not lack of user authorization.
- Manual run routing when an owner-side GitHub UI dispatch is available:
  1. `ci.yml` on branch `fix/production-worker-admin-migration-source-sync-20261202`.
  2. `supabase-rls-tests.yml` on the same PR branch (local-only tests).
  3. `controlled-account-acceptance.yml` on `gitops-v0.4-final` only (read-only account evidence).
  Never run the controlled account workflow on PR #145 or a feature branch; its guard is intentional.
- Cloudflare permissions are user-confirmed as existing, but the actual token scopes cannot be read by the current GitHub connector. Do not request the token/Secret in chat. The controlled account workflow should validate the existing token at runtime; if an endpoint rejects it, record the exact HTTP status and keep the affected field UNVERIFIED. Do not broaden scopes or rotate credentials automatically.
- Cloudflare evidence required from the controlled report remains Billing Read/profile/subscriptions/invoices/credits/spend policy, Account Analytics, Workers AI daily neuron estimate, Worker metadata/observability, active deployment mapping, health and request analytics. Billable Usage 403 or Alpha restriction remains UNVERIFIED, not zero.
- Independent review is still blocked only by the missing reviewer identity: a real second GitHub user with repository write/collaborator access must review exact PR #145 head `4707563...` and its passing exact-head checks, then submit APPROVE. Do not count owner self-review or an owner comment as independent approval.
- No Secrets are requested from the user in chat. No PR merge, Production update, migration execution, Auth/RLS/operator/permission/billing/Worker/traffic mutation, provider inference, paid tool/credit use, or successful test rerun occurred during this verification.

**Status:** PR #145 tests NOT RUN pending manual GitHub UI dispatch; independent review PENDING reviewer identity; Cloudflare account evidence PENDING controlled Production-ref read. PUBLIC BETA remains NO-GO until these and the other outstanding gates are genuinely closed.


---

## INTEGRATION MODE / REVIEWER IDENTITY CLARIFICATION — 2026-12-02 21:35 Asia/Riyadh

### User's latest execution preferences

- Preferred workflow execution method: **INTEGRATION** (supersedes the earlier MANUAL preference).
- Proposed independent reviewer identity: `Mamoussa1966`, display name `Mohamed Ahmed Moussa`.
- Cloudflare access: use existing permissions only; do not request or expose Secrets in chat.
- Cost cap: strict $0.

### Identity conflict: selected reviewer is the PR author

- PR #145 metadata identifies its author/login as `Mamoussa1966`; this is also the repository owner/admin account.
- Therefore `Mamoussa1966` cannot provide an independent approval on PR #145. No review request was sent to the PR author and no self-approval was recorded.
- The earlier different login `mamoussa966` was queried: GitHub collaborator-permission lookup reported `read`; the attempt to request that login as PR reviewer returned HTTP 422 ("Reviews may only be requested from collaborators"). No reviewer request was created.
- Do not treat display name, a second session, or another alias of the same owner account as independent review. A different real human GitHub account must review the exact PR head and submit APPROVE.

### Integration dispatch capability — revalidated

- The active GitHub toolset has no workflow-dispatch create/POST action. Its generic fetch method is explicitly GET-only. PR/run inspection, review request, and other exposed GitHub operations do not include `POST /repos/{owner}/{repo}/actions/workflows/{workflow_id}/dispatches`.
- This is an integration action-surface limitation, not a missing owner repository role: repository metadata reports the connected `Mamoussa1966` user as `admin=true`.
- The current ChatGPT GitHub app documentation describes repository access as read-only. ChatGPT app permission preferences control when supported actions ask for approval; they do not create new provider capabilities/scopes. Therefore changing the ChatGPT GitHub app approval mode cannot add a workflow-dispatch operation.
- GitHub's workflow-dispatch REST endpoint requires `Actions: write` for a fine-grained token / GitHub App installation token. The present ChatGPT integration does not expose such a dispatch call. Do not ask the user to paste a PAT or Secret into chat.
- The CI, Supabase RLS and controlled-account workflows still declare `workflow_dispatch`. Exact PR #145 head `4707563d0ba80c11d761accbac1cea3ec26896b2` still has no push or pull_request workflow runs. No manual/integration dispatch was sent.
- Controlled account acceptance remains restricted by its own workflow condition to actor `Mamoussa1966` and ref `gitops-v0.4-final`; it must not be run from PR #145 or any feature branch.

### Cloudflare access

- User reaffirmed existing Cloudflare permissions only. No token/Secret was requested, pasted, read, rotated, widened, or replaced.
- This ChatGPT/GitHub integration cannot initiate the guarded controlled-account workflow. No direct Cloudflare account integration is present in the available toolset. Consequently no newer Cloudflare plan, billing, Workers AI usage or Observability read was performed in this continuation; retain the latest verified run #46928526808 and its partial/unverified limitations until a new controlled Production-ref report is generated.
- If triggered later, the existing workflow must use only the already-stored `CLOUDFLARE_READONLY_API_TOKEN` and report field-level HTTP statuses. Any missing/403/Alpha-restricted value remains UNVERIFIED, never zero.

### Next integration requirement — without secrets in chat

A separate connected integration must explicitly expose a workflow-dispatch action and be authorized only for this repository with Actions: write. The current ChatGPT GitHub app cannot be upgraded to that action merely by changing its app-approval preference. Any integration setup must occur through a supported secure OAuth/App installation flow; never paste a token/private key into conversation.

Independent reviewer remains unresolved. The owner may add a genuinely separate reviewer through GitHub repository access settings, then request a review after the PR head has passing exact-head CI. Do not grant admin; use the narrowest permission consistent with the review/branch protection policy.

**Status:** PR #145 checks NOT RUN; reviewer approval NOT SATISFIED; fresh Cloudflare account evidence NOT RUN in this turn. Production unchanged at `1a9af6d76a43a5f4d82411f89fd79432d0a2809e`. Strict $0 maintained. PUBLIC BETA = NO-GO.


---

## GOVERNANCE CORRECTION — OWNER-REVIEW-ONLY ACCEPTED; NO SECOND REVIEWER REQUIRED — 2026-12-02 21:40 Asia/Riyadh

### Superseding the incorrect 21:35 note

The prior continuation incorrectly re-opened the independent-reviewer requirement and incorrectly described the user's selected owner account as an unresolved reviewer. That contradicted an earlier explicit owner decision already recorded in Issue #79 comment #7339628506.

The controlling owner decision is:
- Gate 6 was accepted as `OWNER-REVIEW-ONLY / INDEPENDENT REVIEW WAIVED BY OWNER`.
- The project owner has one available GitHub account and explicitly chose the single-owner authorization model.
- Do **not** ask the owner to supply another account or a second human reviewer again.
- This is an explicit owner acceptance of the residual governance risk. It must not be mislabeled as independent human assurance or as a non-author GitHub approval.

Supporting authoritative records:
- Issue #79 comment #7339628506 (2026-12-02): explicitly states the owner model, "لن أطلب حسابًا ثانيًا"، Gate 6 = `OWNER-REVIEW-ONLY / INDEPENDENT REVIEW WAIVED BY OWNER`; owner decision closes the *requirement* for a second reviewer, while technical diff/CI checks remain required before a merge.
- Issue #79 comment #7318761967 records the earlier owner-authorized single-account model and that ruleset approving-review count was set to zero.
- Current live Ruleset #25483477 re-read: active; `required_approving_review_count=0`, `require_last_push_approval=false`, `require_code_owner_review=false`, required thread resolution remains true, exact status check `CI / regression-and-package` remains required, squash-only, deletion/linear-history/non-fast-forward protections remain active, and bypass actors are empty. No ruleset modification was made in this continuation.

### Correct current Gate 6 classification

`OWNER-REVIEW-ONLY / INDEPENDENT REVIEW WAIVED BY OWNER` — **CLOSED BY EXPLICIT OWNER DECISION**, with residual risk transparently accepted. A second reviewer username is neither required nor to be requested again.

The exact PR #145 head still has zero review submissions and zero threads. This factual state is not itself a blocker under the accepted owner-waiver policy. The owner remains responsible for inspecting the diff and verifying passing exact-head checks before deciding whether to merge. The required CI status check and all other technical release gates are unaffected.

### PR #145 identity clarification

- PR #145 author is `Mamoussa1966`, display name `Mohamed Ahmed Moussa`, same repository owner identity.
- The user explicitly chose this owner account to act under the accepted owner-review-only model. No claim of independent review/second-person assurance is made.
- The earlier separate login `mamoussa966` is not part of this accepted model and must not be raised again as a prerequisite.
- The mistaken comment #7354695302 stated a second human reviewer was required. This correction supersedes that statement; retain comment #7339628506 as the authoritative owner decision.

### Preserve other execution constraints

- User's preferred method remains `INTEGRATION`.
- ChatGPT GitHub connector still has no workflow-dispatch POST action; no dispatch has occurred and no PR #145 CI result exists.
- Cloudflare access remains existing permissions only; token/Secret must never be requested or pasted in chat.
- Hard $0; no paid tools/credits or provider/Workers AI inference.
- Production remains `1a9af6d76a43a5f4d82411f89fd79432d0a2809e`; PR #145 remains unmerged and exact-head CI NOT RUN. Do not merge without exact-head technical checks passing.
- Public Beta remains NO-GO due remaining technical/account evidence gates (Cloudflare billing/plan/Workers AI/Observability, HIBP/Auth residuals, Worker Admin identity and other gate evidence); Gate 6 is no longer a second-reviewer blocker.

No Production, database, Auth/RLS, operator, token/secret, permission, billing, Worker, traffic, deployment, or ruleset change occurred in this correction.


---

## ENGINEERING CONTINUATION — 2026-12-02 (verified CI/RLS, Cloudflare account evidence, Supabase security)

This section is the newest evidence-only continuation and supersedes earlier statements in this file that PR #145 exact-head checks were NOT RUN or that a second reviewer is still required. Production remains unchanged.

### Ordered source refresh and exact refs
- Read this Baseline from evidence branch `evidence/acceptance/20261202-1a9af6d-live-gate-review` first, then read Issue #79 newest comment `#7354753199`, then re-read both Git branch refs and open PRs.
- Evidence branch head before this append: `016fcbd911704ceb11d913f6e8cdff41dc4eed03`.
- Production `gitops-v0.4-final` remains `1a9af6d76a43a5f4d82411f89fd79432d0a2809e`.
- PR #145 head remains `4707563d0ba80c11d761accbac1cea3ec26896b2`, base is exactly the current Production SHA, and the PR is OPEN / UNMERGED / mergeable.
- PR #145 files: the already-applied migration source `20261202091508_worker_admin_dispatch_invoker_wrapper.sql`, its gateway pgTAP suite, and reconciliation documentation. The Production migration version `20261202091508` is already applied. Never reapply it to Production.
- PR #143 is stale/diverged on base `f055100...` and remains superseded by #145. Do not merge, rebase or retarget it.

### PR #145 exact-head validation — now PASS
The exact head SHA `4707563d0ba80c11d761accbac1cea3ec26896b2` now has successful checks:
- AI Council CI / `CI / regression-and-package`, workflow_dispatch run [#46939292176](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46939292176): SUCCESS. Full regression/release package build, ZIP and checksum steps completed successfully.
- AI Council CI / `CI / regression-and-package`, push run [#46933665275](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46933665275): SUCCESS.
- Supabase RLS / two-account isolation, workflow_dispatch run [#46939507194](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46939507194): SUCCESS. It started an isolated local Supabase stack, reset the local database, applied migrations locally (including the restored migration version), ran `supabase test db --local`, then stopped the local stack. The log reports 2 SQL files, 43 tests, all successful, Result PASS. This is not a Production database migration.
- Supabase Preview status is SKIPPED because no Preview branch is provisioned. SKIPPED is not PASS and is not represented as one.
- The exact PR head has no review submissions and no inline review threads. This is not a Gate 6 blocker under the accepted owner waiver below.
- PR #145 remains OPEN / UNMERGED. No merge was performed; the current continuation did not authorize or perform a Production merge. The owner waiver closes the second-reviewer requirement but does not waive technical checks or automatically merge the PR.

### Governance — owner waiver remains CLOSED
- Gate 6 remains `OWNER-REVIEW-ONLY / INDEPENDENT REVIEW WAIVED BY OWNER`, closed by explicit owner decision already recorded in Issue #79 comment #7339628506 and corrected by #7354753199.
- Do not ask for a second account or another reviewer. Do not describe the owner waiver as independent human assurance.
- Zero review submissions on PR #145 are not a Gate 6 failure under this accepted policy. Exact-head technical validation remains mandatory.

### Supabase live security and Auth read
- Project `ai-council-storage-prod` is `ACTIVE_HEALTHY`.
- Current Supabase Security Issues query is complete and returns one warning only: `auth_leaked_password_protection`. The Security Advisors query returns the same HIBP warning only.
- A fresh read-only catalog query found no `SECURITY DEFINER` function in schema `public`. The only SECURITY DEFINER function returned is `private_cloudflare.worker_admin_dispatch_internal`, and its effective ACL has no `PUBLIC EXECUTE` grant. This closes the public SECURITY DEFINER warning; keep the private, non-publicly executable implementation isolated.
- Controlled account evidence run [#46928526808](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46928526808), artifact [#15633355754](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46928526808/artifacts/15633355754), is exact-SHA-bound to Production `1a9af6d...`. Artifact SHA-256: `8a67c93a43b1962dea1a16bdc6b7bdfef7a51ccdbb7146d364dd499f1ea9c062`; report SHA-256: `999975e3f36c381e76a00c6ada3c4962accb70f834f0d1df4487fc476e248b79`.
- Latest Auth read (HTTP 200): signup is enabled; CAPTCHA disabled; leaked-password protection disabled; minimum password length is at least 12 (not 14); lowercase, uppercase, digits and symbol requirements are enabled; TOTP enrollment and verification are enabled. No Auth setting was changed.
- HIBP leaked-password screening is not included on Supabase Free and is documented as available on Pro and above. Source: [Supabase Password Security](https://supabase.com/docs/guides/auth/password-security) (updated 2026-10-01), [Supabase Pricing](https://supabase.com/pricing). No upgrade is permitted by the $0 policy.
- PostgREST read: HTTP 200; `public` remains exposed, `private_cloudflare` is not exposed and is not in extra search_path. Gate 5 remains PASS.
- Worker Admin owner-to-GitHub identity binding remains NOT PROVEN. Do not manufacture an identity link, enroll an operator, or change privileges.

### Cloudflare latest account evidence — Gate 9 PARTIAL / UNVERIFIED
From controlled account run #46928526808, bound to exact Production SHA `1a9af6d...`:
- Worker `ai-council-cloudflare-canary`: deployment GET 200; one serving version; allocation 100%; the only serving version maps to a successful official Cloudflare Workers Builds check on the exact current Production SHA; mapping PASS.
- Worker health endpoint: HTTP 200 and `ok`, service identity, release identity all match.
- Adaptive 24-hour analytics returned 4 requests, 0 errors and 0 subrequests across returned rows only. This is not proof that all application/user traffic traverses the canary, nor a complete billing meter.
- Account plan and $0 entitlement remain UNVERIFIED. Subscription and billing-history endpoints returned 200 with zero rows, but billing profile and unpaid-invoice endpoints returned 404; these do not prove Free plan or absence of charges.
- Billable Usage returned HTTP 403. No zero-usage/no-billing inference is allowed.
- Workers AI adaptive analytics returned HTTP 200 but no rows: `NO_ROWS_RETURNED_NOT_ZERO_USAGE`; the Billable Usage denial leaves actual Workers AI use UNVERIFIED. No inference request was made.
- Observability settings omitted the root `observability` object and `observability.enabled`; configuration, ingestion, retention and Log Explorer status remain UNVERIFIED. No paid Log Explorer and no configuration changes.
- Spend policies returned zero policies. This does not prove free entitlement or zero billing.
- No Cloudflare account, token, permission, billing, Worker, deployment or traffic setting was changed.

### Streamlit / Council runtime and send behavior
- The latest app-specific sanitized runtime attestation remains Issue #79 comment [#7354028753](https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-7354028753): runtime Git SHA matches Production `1a9af6d...`; all nine source-file hashes match; source-bundle SHA-256 is `8b82c33e061ae216576fa30a61dbed42f24f11523c64adb4ca28722cb9fda916`; PID 289/process-start metadata was recorded.
- The process-start timestamp predates PR #144's merge. Therefore source identity is PASS, but a post-merge Streamlit process restart is NOT proven and must not be claimed. No Streamlit restart was performed.
- Current account-read artifact does not attest Streamlit process metadata; it flags runtime SHA/start evidence as requiring the app-generated attestation. The app URL was not accessible through the current web read path in this continuation; no new runtime report was fabricated.
- Production `main.py` intentionally opens the `🎛️ اختيار المشاركين في هذه الرسالة` expander, defaults the per-message provider selection to empty, and disables Send unless at least one eligible provider is explicitly selected or `حفظ الرسالة فقط دون استدعاء أي نموذج` is checked. Eligible choices are filtered by present credentials, configured model candidates and the zero-cost policy. This is an explicit cost/consent guard, not a provider outage. If the eligible list is empty, the UI correctly blocks AI dispatch. Do not auto-select a model or bypass the zero-cost/quota gate.
- No provider inference/cascade occurred, and no Message/Request/Round/Bridge was created during this continuation.

### Current nine-gate classification
1. Public SECURITY DEFINER finding — PASS / CLOSED (fresh catalog + Advisor read).
2. HIBP/CAPTCHA — OPEN / Free-plan limitation and CAPTCHA disabled.
3. Hosted Auth — READ / RESIDUALS OPEN (signup enabled; minimum 12 is intentional; CAPTCHA and HIBP remain disabled).
4. Worker Admin owner↔GitHub identity binding — NOT PROVEN.
5. PostgREST private schema isolation — PASS.
6. Governance — CLOSED by owner waiver: `OWNER-REVIEW-ONLY / INDEPENDENT REVIEW WAIVED BY OWNER`. Never ask for a second reviewer.
7. Streamlit source identity — PASS with process-start caveat; no post-merge restart claim.
8. HOTFIX164.30 target closure — PASS for the two explicitly selected existing Requests, read-only and zero provider calls; previous local independent verifier, not a new Actions orchestration run. Two unrelated historical Requests remain individually NOT_PROVEN and unchanged.
9. Cloudflare — PARTIAL / UNVERIFIED (exact build-to-serving-version mapping and health PASS; user-traffic completeness, plan/billing, Workers AI usage and Observability remain unverified).

**PUBLIC BETA = NO-GO / BLOCKED.** The remaining release blockers are gates 2, 3 residuals, 4 and 9. Gate 6 is not a blocker. Do not announce GO, auto-select a provider, or infer Free/no-billing/zero usage from missing rows or HTTP 403/404.

### Automation, privacy and non-actions
- Preserve the three existing daily tasks and roles: Provider report-only at 08:00, Engineering sole Baseline/Issue #79 writer at 09:00, Security/Public Beta report-only at 10:00, Asia/Riyadh. No duplicate tasks and no schedule changes.
- Future automations must use this newest Baseline first and the newest Issue #79 comment second; update prompts only after the latest evidence/comment refs exist.
- The ChatGPT GitHub connector still has no workflow-dispatch POST operation. Do not claim an integration dispatch from this session; the successful PR #145 workflow_dispatch runs are real GitHub Actions records and their execution origin is recorded by GitHub.
- No Production, database, Auth/RLS, operator, Cloudflare account, Worker, traffic, deployment, billing, secret, token, scope, permission or ruleset mutation; no PR merge; no provider/Workers AI inference; no paid tool or credit usage.


---

## CLOUDFLARE OBSERVABILITY API CONTRACT REVIEW — 2026-12-02

A follow-up read of the current official Cloudflare API reference was performed after the latest controlled account report.

- The workflow correctly calls the official Worker Script Settings read endpoint: `GET /accounts/{account_id}/workers/scripts/{script_name}/script-settings`. The documented response has an optional `observability` object containing a required boolean `enabled` when that object is returned, plus optional nested agents/issues/logs/traces settings. Official docs: https://developers.cloudflare.com/api/resources/workers/subresources/scripts/subresources/settings/methods/get/
- The workflow also calls the distinct Script-and-Version Settings read endpoint: `GET /accounts/{account_id}/workers/scripts/{script_name}/settings`. The official schema also documents an optional `observability` field in its response. Official docs: https://developers.cloudflare.com/api/resources/workers/subresources/scripts/subresources/script_and_version_settings/
- Both calls already exist in the current Production workflow source. The current controlled artifact reports the root `observability` object and `observability.enabled` absent from both returned response projections. The existing parser intentionally preserves omission as UNVERIFIED, not false/disabled. The code path is consistent with the published API contract; there is currently no evidence of an endpoint-path or parser defect to justify code changes.
- Do not call PATCH, upload a Worker version, alter Observability, enable Logpush, change sampling, or configure a paid Log Explorer. The observed omission must remain `UNVERIFIED` until the existing read-only endpoint returns the typed object or a safe, authorized source provides equivalent evidence.
- This finding was read-only; no Cloudflare account, token, scope, Worker settings, deployment or traffic was changed.

### Supabase plan confirmation
A direct read-only Supabase organization lookup confirms the AI Council organization is on `tier_free` / `free`. This is consistent with the official Supabase HIBP limitation (Pro+ only) and does not prove the separate Cloudflare account's plan. No Supabase plan change or paid upgrade occurred.

The active Cloudflare evidence remains unchanged: exact Production source-to-serving-Version mapping PASS, health PASS, user-traffic completeness and account plan/billing still UNVERIFIED, Workers AI use UNVERIFIED, Observability UNVERIFIED.

---

## ENGINEERING CONTINUATION — 2026-12-02 (post-22:20 read-only revalidation and automation recovery)

This addendum records a fresh read-only source review and restoration of two existing daily automations. It does not change Production or any provider/account configuration.

### Authoritative starting point and current refs
- Evidence branch at the start: evidence/acceptance/20261202-1a9af6d-live-gate-review, HEAD 383858ccd5ba389a79fd994bae5c37e568dc40d6.
- Baseline file blob before this update: 4e97c1114d5930408839d13f02c73fb0be3c7d4b.
- Actual latest Issue #79 comment read before this update: #7355808078 (Cloudflare Observability API contract / Supabase plan clarification).
- Protected Production branch re-read: gitops-v0.4-final = 1a9af6d76a43a5f4d82411f89fd79432d0a2809e. No Production commit was created.
- Open PR inventory re-read: #145, #143, #136, #135, #134, #133, #128, #127, #118 and #112 (nine open PRs).
- PR #145 remains OPEN / UNMERGED / non-draft, head 4707563d0ba80c11d761accbac1cea3ec26896b2, based exactly on current Production 1a9af6d76a43a5f4d82411f89fd79432d0a2809e; submitted reviews = 0 and inline review threads = 0. Gate 6 remains CLOSED under OWNER-REVIEW-ONLY / INDEPENDENT REVIEW WAIVED BY OWNER; this is not independent assurance.
- PR #145 exact-head AI Council CI #46939292176 and push CI #46933665275 are recorded SUCCESS; local-only Supabase RLS #46939507194 is SUCCESS (2 SQL files / 43 tests). Supabase Preview is SKIPPED, not PASS. No successful check was rerun in this continuation.
- PR #143 remains stale-base and superseded (base f055100...). Do not merge, rebase or retarget it. The other open PRs are not based on the current Production SHA. No PR was merged.

### Cloudflare evidence — unchanged; no new account read claimed
- Latest recorded genuine controlled-account report remains run #46928526808, created 2026-12-02T16:46:27Z, exact Production SHA 1a9af6d..., artifact #15633355754.
- The canary Worker has one active serving Version allocated 100%; that exact Version maps to the successful official Cloudflare Workers Builds check for the current Production SHA. Worker health returned HTTP 200 and matching service/release identity. The 100% value describes allocation among this Worker's deployment versions; it does not prove that 100% of end-user application traffic traverses this Worker.
- Returned adaptive 24-hour Analytics showed 4 requests / 0 errors / 0 subrequests across returned rows only; it is not a complete account-wide or end-user traffic total.
- Cloudflare account plan and zero billing remain UNVERIFIED: subscription and billing-history arrays were empty, billing-profile and unpaid-invoice reads returned 404, and Billable Usage returned 403. None proves Free entitlement or zero charges.
- Workers AI Analytics returned no rows (NO_ROWS_RETURNED_NOT_ZERO_USAGE); actual account usage remains UNVERIFIED. No inference was made.
- Observability root object and observability.enabled were omitted from both documented read endpoints; actual configuration, ingestion, retention and Log Explorer status remain UNVERIFIED. The current Production workflow already calls the two documented GET endpoints, and the parser preserves omitted fields as UNVERIFIED. No code defect was evidenced; no speculative parser change was made.
- This continuation did not perform a fresh Cloudflare account read. The connected GitHub surface exposes no workflow-dispatch POST action, and no direct Cloudflare account connector is available in this session. No token/Secret or scope was requested or changed.

### Streamlit runtime and Council send-path diagnosis
- Latest genuine app-generated runtime attestation remains Issue #79 comment #7352440387, generated 2026-12-02T16:40:23Z.
- App-observed runtime Git SHA equals current Production 1a9af6d...; all 9/9 source-file hashes independently matched that Production commit; source-bundle SHA-256 = 8b82c33e061ae216576fa30a61dbed42f24f11523c64adb4ca28722cb9fda916.
- Attested PID = 289; procfs process-start = 2026-12-02T12:18:17.293Z, which predates PR #144 merge. Therefore runtime source identity is PASS, but a post-merge process restart is NOT PROVEN. No restart or new PID timestamp was fabricated.
- Current Production main.py read confirms the explicit per-message selection guard: _provider_selection_preflight rejects empty selection unless explicit save-only is selected (around lines 2050–2064); the UI multiselect has default=[] (around lines 6483–6493). The earlier live UI observation in comment #7352440387 showed 2/7 candidates (Gemini seat 2 and Cloudflare Workers AI seat 8), but selected seats were empty. Thus Send being disabled with no selected seat is intentional fail-closed behavior, not evidence of a broken button.
- Candidate visibility/configuration is not proof of account Free entitlement, billing linkage or remaining quota. No provider or Workers AI inference is authorized until account-specific $0 eligibility is evidenced. Do not auto-select seats or bypass stop-on-quota. Save-only remains the deliberate no-inference path.

### Nine-gate disposition
1. Public SECURITY DEFINER Advisor finding: PASS / CLOSED.
2. HIBP and CAPTCHA: OPEN / residual limitation on Supabase Free; no paid upgrade.
3. Hosted Auth residuals: OPEN / read-only values remain signup enabled, CAPTCHA off and HIBP off; minimum password 12 is intentional.
4. Durable Worker Admin owner-to-GitHub/Auth identity binding: NOT PROVEN.
5. PostgREST private-schema exposure: PASS.
6. Governance: CLOSED by explicit owner waiver; do not request a second reviewer.
7. Streamlit source identity: PASS with the process-restart caveat above.
8. HOTFIX164.30 selected existing-Request closure: PASS; no rerun.
9. Cloudflare: PARTIAL / UNVERIFIED (active source/version mapping and health PASS; complete user-traffic proof, plan/billing, Workers AI account usage, Observability and Log Explorer remain unverified).

PUBLIC BETA = NO-GO / BLOCKED. Gate 6 is closed; gates 2, 3 residuals, 4 and 9 remain blockers. Do not announce GO or treat omitted data, empty rows, HTTP 403 or 404 as zero.

### Existing daily automations — actual status correction
- Existing Engineering task Automation_47dfcab693cc819181915f7498af1219 was found PAUSED and has now been re-enabled without changing its daily schedule or report-writing role. Next run: 2026-12-03 09:00 Asia/Riyadh. Engineering remains the sole writer of this Baseline and Issue #79.
- Existing Provider monitoring task Automation_23faf3bbda7081918aff464ea39b3b9a was found PAUSED after its prior scheduled run recorded a failure message. It has now been re-enabled without changing its daily schedule or report-only role. Next run: 2026-12-03 08:00 Asia/Riyadh. It must not call inference endpoints, consume quota, or write the Baseline/Issue.
- Existing Security/Public Beta task 6af2e67dd9b481918a6478b70cf1e1b7 remains enabled, daily report-only at 10:00 Asia/Riyadh.
- The two standalone Cloudflare monitors remain expired/paused at their 1 December 2026 end dates; no new Cloudflare monitor was created because no free authorized direct account-reader exists and the prior tasks are expired.
- Re-enabling the two existing tasks did not execute them immediately; it restored their next scheduled occurrences. No immediate-run command or duplicate task was created.

### Safety and non-actions
- Strict $0 preserved. No API/provider/Workers AI inference, paid search/browser credits, secret/token/scope changes, Auth/RLS/operator changes, Cloudflare configuration/billing/deployment/traffic changes, Production restart, PR merge or external account write occurred.
- No previous successful tests were repeated. This was a read-only revalidation plus two existing automation enablement changes.

---

## LIVE CONTINUATION — 2026-12-02 23:03 Asia/Riyadh (read-only Cloudflare artifact, Streamlit send-path, PR and automation revalidation)

This continuation is evidence-only. It does not modify Production or external account configuration.

### Exact refs and current repository state
- Read the evidence-only Baseline from `evidence/acceptance/20261202-1a9af6d-live-gate-review`, then the newest actual Issue #79 comment `#7356763394`.
- Evidence branch head at review start: `0c5e5a97f8f53e907c48d722e277b005d77192cb`.
- Protected Production `gitops-v0.4-final`: `1a9af6d76a43a5f4d82411f89fd79432d0a2809e`.
- Exact Production push CI run [#46933657626](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46933657626): SUCCESS on the exact Production SHA. No successful test was repeated.
- Current open PR inventory returned ten PRs: #143, #145, #135, #136, #134, #133, #128, #127, #118 and #112. PR #145 alone is based on the current Production SHA; it remains OPEN/UNMERGED, head `4707563d0ba80c11d761accbac1cea3ec26896b2`. PR #143 is stale on base `f055100b5d8dc07f0e5c50e8a809c9b39fcd6b22`; the other proposals also target older bases. Do not merge/rebase/retarget stale PRs.
- PR #145 exact-head AI Council CI workflow_dispatch [#46939292176](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46939292176), push CI [#46933665275](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46933665275), and isolated local Supabase RLS [#46939507194](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46939507194; 2 SQL files / 43 assertions) are SUCCESS. Supabase Preview is SKIPPED, not PASS. PR #145 has zero submitted reviews and zero inline review threads; this does not reopen Gate 6 under the owner's already accepted OWNER-REVIEW-ONLY / INDEPENDENT REVIEW WAIVED BY OWNER policy. PR #145 remains unmerged. Migration `20261202091508` is already applied in Production; never reapply it.
- The GitHub controlled-account workflow is read-only, scheduled at 07:15 UTC / 10:15 Asia/Riyadh, and manually dispatchable only on `gitops-v0.4-final` by repository owner `Mamoussa1966`. The connected GitHub tool surface in this session exposes GET/read operations but no workflow-dispatch POST. No new controlled-account read was triggered or claimed.

### Cloudflare controlled-account artifact — original ZIP inspected
- Latest genuine controlled-account report remains run [#46928526808](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46928526808), artifact [#15633355754](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46928526808/artifacts/15633355754), source SHA `1a9af6d76a43a5f4d82411f89fd79432d0a2809e`, created `2026-12-02T16:46:37Z`.
- The artifact ZIP was downloaded and inspected read-only. ZIP SHA-256 independently recomputed: `8a67c93a43b1962dea1a16bdc6b7bdfef7a51ccdbb7146d364dd499f1ea9c062` (matches GitHub artifact digest). Canonical report SHA-256 recorded inside JSON: `999975e3f36c381e76a00c6ada3c4962accb70f834f0d1df4487fc476e248b79`.
- Active canary Worker `ai-council-cloudflare-canary`: one serving version at 100% of that Worker's version allocation; active Version maps exactly to successful Cloudflare Workers Builds check for Production SHA. Source mapping PASS. Health endpoint HTTP 200 with matching service/release identity.
- Returned 24-hour adaptive Analytics: 4 rows / 4 requests / 0 errors / 0 subrequests across returned rows only. This does not establish complete end-user/application traffic or account-wide usage.
- Cloudflare account plan and zero billing remain UNVERIFIED. Subscription/billing-history endpoints returned zero rows; billing profile and unpaid invoices returned HTTP 404; Billable Usage returned HTTP 403. These responses do not establish Free entitlement or no charges. Worker `usage_model=standard` is not an account-plan result. Spend-policy read returned zero policies, not a zero-billing proof.
- Workers AI adaptive Analytics returned HTTP 200 with zero rows and status `NO_ROWS_RETURNED_NOT_ZERO_USAGE`; daily neurons/inference totals and actual use remain UNVERIFIED. Billable Usage is 403. No inference was made.
- Both documented Worker settings reads returned HTTP 200 but omitted the `observability` root object and `observability.enabled`; Observability configuration, ingestion, retention and Log Explorer remain UNVERIFIED. Existing Production workflow already reads both documented endpoints and deliberately treats omitted fields as UNVERIFIED. No demonstrated parser defect or safe evidence-based code correction exists.
- Artifact safety metadata confirms GET plus GraphQL query-only POST; no GraphQL mutations, provider inference, database writes, Auth/RLS writes, Worker deployment/settings writes, or raw logs/secrets persisted.

### Streamlit runtime identity and council send-path diagnosis
- Latest genuine app-generated attestation remains Issue #79 comment [#7352440387](https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-7352440387): app-observed runtime Git SHA equals Production `1a9af6d76a43a5f4d82411f89fd79432d0a2809e`; 9/9 source-file hashes match; source-bundle SHA-256 `8b82c33e061ae216576fa30a61dbed42f24f11523c64adb4ca28722cb9fda916`.
- PID 289 process start is `2026-12-02T12:18:17.293Z`, before PR #144 merged at approximately `15:56Z`. Thus source checkout/bundle identity PASS, but a post-merge process restart and the code currently resident in that process are NOT PROVEN. No restart was forced and no new timestamp was fabricated.
- Current Production `main.py` confirms `selected_provider_keys` multiselect defaults to `[]`; the Send form button is disabled exactly when there is no explicit provider selection and `save_without_ai` is false. The preflight rejects empty selection before Message/Request/Round allocation and says no provider was invoked. This is an intentional per-message consent and zero-cost safeguard, not a proven broken button.
- The interface filters candidates by configured credentials, model candidates and the application's zero-cost policy. Candidate visibility or manual Free confirmation does not establish account-level plan, billing linkage, or remaining quota. Do not auto-select Gemini or Cloudflare Workers AI and do not dispatch inference until account-specific $0 eligibility is evidenced. Save-only is the currently available no-inference path.

### Automation and nine-gate disposition
- Existing daily tasks are enabled/active; next scheduled occurrences (Asia/Riyadh): Provider report-only 2026-12-03 08:00; Engineering sole Baseline/Issue writer 09:00; Security/Public Beta report-only 10:00. No schedule change or duplicate task was made.
- Standalone Cloudflare monitor automations remain expired/paused. The repository controlled-account read workflow remains scheduled at 10:15 Asia/Riyadh; no immediate dispatch occurred.
- Gate 1 public SECURITY DEFINER finding: PASS/CLOSED. Gate 2 HIBP/CAPTCHA: OPEN (HIBP unavailable on Supabase Free; CAPTCHA disabled). Gate 3 hosted Auth residuals: OPEN (signup enabled, CAPTCHA/HIBP disabled; minimum password 12 is intentional). Gate 4 Worker Admin owner↔GitHub/Auth identity mapping: NOT PROVEN. Gate 5 PostgREST private schema exposure: PASS. Gate 6 owner-only review waiver: CLOSED by owner decision, not independent assurance. Gate 7 Streamlit source identity: PASS with the process-start/restart caveat above. Gate 8 selected existing-request HOTFIX164.30 read-only closure: PASS; do not rerun. Gate 9 Cloudflare: PARTIAL/UNVERIFIED as detailed above.
- PUBLIC BETA remains NO-GO/BLOCKED. Remaining technical/account blockers are gates 2, 3 residuals, 4 and 9. Do not announce GO or infer zero cost/usage from empty rows, 403 or 404.

### Non-actions
No Production source/deployment/restart, Auth/RLS/operator, database, Cloudflare account/Worker/traffic/Observability, billing, secret/token/scope/permission/ruleset change; no PR merge; no provider or Workers AI inference; no paid tool/credit use; no successful-test rerun.


---

## GATE 4 — focused Worker Admin owner identity audit (2026-12-02; read-only)

This focused production audit distinguishes Supabase operator enrollment from proof that the enrolled Supabase identity is the GitHub repository owner. No identity, Auth setting, operator permission, secret, token or database row was changed.

### Verified independent identity anchors
- GitHub repository metadata confirms the canonical repository owner is `Mamoussa1966`, immutable GitHub numeric account ID `319539287`; repository owner and linked GitHub identity must be matched by this numeric ID, not display name or email.
- Production Supabase project `ai-council-storage-prod` (`wzhsilufajemyqtednie`) is ACTIVE_HEALTHY.
- Read-only aggregate SQL against Production `auth.identities` found four `email` identity rows and **zero GitHub provider identity rows**. No identity with GitHub provider ID `319539287` or login `Mamoussa1966` is linked to a Supabase Auth user.
- Read-only aggregate checks found one enabled row in `private_cloudflare.worker_admin_operators`, attached to one active, non-anonymous, non-deleted and non-banned Auth user. The Auth user's UUID equals the operator row's `created_by`; `updated_by` is null.
- The enabled operator has the following eight allowed actions: `inspect`, `register`, `refresh_versions`, `update_metadata`, `upload_version`, `deploy`, `rollback`, `set_policy`. Delete is not in the set.
- Exactly one `operator_enrolled` audit event was found (2026-11-09 17:53:49.820553 UTC); its `actor_user_id` equals the operator user ID, its interface is `operator_management`, and a request ID is present. This proves an Auth-user-scoped enrollment audit record, not a cryptographic link to the external GitHub owner.
- The trigger `worker_admin_operator_audit` requires a non-null `created_by` and records it; it does not verify that `created_by=user_id` or that the actor has a GitHub identity. The observed row happens to have `created_by=user_id`, but this alone is not independent owner verification.

### Actual authorization boundary
- `private_cloudflare.worker_admin_operators` has RLS enabled and FORCE RLS. Its only policy is `worker_admin_operators_postgres_only` for `postgres`; anon and authenticated have no direct SELECT/INSERT/UPDATE/DELETE privileges. The table owner is `postgres`.
- Production `private_cloudflare.worker_admin_dispatch_internal` derives the caller from `auth.uid()` and verifies an enabled operator row with the same `user_id`, then checks its action list and AAL2 for non-list operations.
- The deployed dispatcher does **not** query `auth.identities`, does not validate a GitHub `provider_id`, and does not bind the caller to repository owner ID `319539287`. The operator audit trigger likewise has no external identity check.
- Therefore current controls prove: “this active Supabase Auth user is enrolled as an operator.” They do not prove: “this Supabase Auth user is the GitHub repository owner.” This is an identity-assurance gap, not evidence of an unauthorized person or a compromised account.

### Gate 4 result
**NOT PROVEN / OPEN.** The one enabled operator currently has broad administrative actions, while the external GitHub-owner binding is absent. No change to the existing operator row or action set was made. Do not infer that the assignment is malicious; equally, do not treat it as owner-verified.

### Safe resolution design
1. Confirm via the supported Supabase Auth configuration whether the GitHub OAuth provider is configured and manual identity linking is available. Current production `auth.identities` has no GitHub identity, so provider configuration/manual-linking state is not inferred from that absence.
2. If supported and explicitly approved, the owner must sign into the existing Supabase Auth account first and complete the GitHub OAuth identity-linking flow in their own authenticated browser session. Supabase documents `supabase.auth.linkIdentity({ provider: 'github' })`; manual linking is marked Beta and must be enabled in project Auth settings. No password, provider token, OAuth client secret or bearer token is to be pasted into ChatGPT or GitHub.
3. Re-read the authenticated `/auth/v1/user` identity response and Production catalog. Require exactly one trusted `provider='github'` identity whose provider-side ID equals `319539287`, attached to the exact same Supabase Auth user ID as the enabled operator row. Do not use email equality, display name, mutable `user_metadata`, or an owner assertion as a substitute.
4. Prepare a separate, new versioned migration (not a modification/replay of already-applied `20261202091508`) that makes the private dispatcher fail closed unless the current `auth.uid()` has that exact linked GitHub owner identity. Add isolated pgTAP cases: exact owner provider ID + same operator user passes; missing GitHub identity, wrong provider ID, different Auth user and mutable user-metadata-only claims all deny.
5. Run local RLS/pgTAP and exact-head CI on a reviewable branch/PR. Keep it unmerged and un-deployed until the verified identity exists and a separate scoped Production authorization is recorded.

### Explicit non-actions and limitation
- No Supabase Auth provider/manual-linking settings, OAuth clients, secrets, operator rows, allowed actions, RLS, DB functions, grants, Worker settings, Cloudflare tokens, production deployments or billing were changed.
- Current connected Supabase tools do not expose the owner’s browser OAuth consent session or a safe action to create/link that identity on the owner’s behalf. The external OAuth consent must be completed by the authenticated owner; it cannot be fabricated by SQL or by setting user metadata.
- Strict $0 preserved. No external API inference, provider calls or paid tools used.


---

## GATE 4 FOLLOW-UP — OAuth configuration access boundary (2026-12-02; read-only)

This follow-up was performed after re-reading the current Baseline and newest Issue #79 comment. Production and Auth settings remain untouched.

### Current references and health
- Evidence-only Baseline before this addendum: blob `a07dd7e034aee287ff61871608d3447c102e5f6f` on `evidence/acceptance/20261202-1a9af6d-live-gate-review`.
- Newest actual Issue #79 comment read: #7357514139.
- Production `gitops-v0.4-final` remains `1a9af6d76a43a5f4d82411f89fd79432d0a2809e`.
- Supabase project `ai-council-storage-prod` remains `ACTIVE_HEALTHY`; organization plan remains `tier_free`.

### What was verifiably checked
- Reconfirmed the existing Production identity query from the immediately preceding Gate 4 audit: `auth.identities` has zero GitHub identity rows; this is evidence that no GitHub identity is currently linked, **not** evidence that GitHub OAuth provider configuration is disabled.
- Re-read Supabase project metadata using the connected Supabase integration. That operation returns project identity/status/database metadata; it does not return Auth provider configuration.
- Inspected the available connected Supabase operations. This connection exposes SQL, project metadata, migrations, functions, logs and advisors, but no Management API `GET /v1/projects/{ref}/config/auth` action. SQL access to `auth.identities` does not reveal the Auth service's external provider configuration.
- Inspected the existing controlled-account workflow. It already makes a read-only Management API GET of `/config/auth` using its protected secret, but its sanitized artifact currently emits only selected signup/password/CAPTCHA/HIBP/MFA fields. It does not emit `external_github_enabled`, `external_github_client_id` presence, or `security_manual_linking_enabled`. The report deliberately does not persist provider secrets.
- Current official Management API schema documents these safe boolean/presence fields: `external_github_enabled`, `external_github_client_id`, and `security_manual_linking_enabled`. It also returns secret fields, which must never be exposed or copied into reports. Official refs: https://supabase.com/docs/reference/api/v1-get-auth-service-config and https://supabase.com/docs/reference/api/v1-update-auth-service-config.
- Current official Identity Linking docs (updated Nov 24, 2026) say Manual Linking is Beta, requires a currently signed-in user, and sends that user through the provider's OAuth consent flow; the user returns to the app after successful linking. Official refs: https://supabase.com/docs/guides/auth/auth-identity-linking and https://supabase.com/docs/reference/javascript/auth-linkidentity.
- Current GitHub provider docs (updated Nov 23, 2026) require a GitHub OAuth App and its Client ID/Secret configured in Supabase; the callback uses the project's `/auth/v1/callback`. Official ref: https://supabase.com/docs/guides/auth/social-sign-in/auth-github.
- The official Supabase Auth changelog search for current 2026 entries showed no relevant breaking change to this manual identity-link flow; recent identity-link changes concern notification templates. Manual linking remains documented as Beta.

### What remains unknown — do not infer
- Actual Production `external_github_enabled` value: **NOT READ / UNKNOWN**.
- Whether a GitHub OAuth client ID is configured: **NOT READ / UNKNOWN**.
- Actual Production `security_manual_linking_enabled` value: **NOT READ / UNKNOWN**.
- GitHub OAuth client secret: intentionally neither read into this chat nor exposed; only protected server-side presence may be reported.
- Current account has no linked GitHub Auth identity, but provider enablement/configuration cannot be concluded from `auth.identities` alone.

### Capability boundary
- The connected integration cannot open an authenticated browser session as the project owner, retrieve the owner's private GitHub session, or complete an OAuth consent page on the owner's behalf.
- Owner's broad project authorization is not a substitute for a live authentication ceremony at GitHub. Do not request or accept passwords, OTPs, recovery codes, personal access tokens, OAuth client secrets or bearer tokens in chat.
- Do not toggle manual linking or GitHub OAuth provider settings based on unknown current values. Do not change provider credentials or redirect URLs.

### Safe next engineering step
- Extend the protected, read-only controlled-account report to emit only `external_github_enabled`, `external_github_client_id_configured` (boolean presence only), and `security_manual_linking_enabled`, preserving missing/unexpected fields as `UNVERIFIED`; never serialize `external_github_secret` or raw `/config/auth` responses.
- This read-only report enhancement is not yet merged or deployed; the existing GitHub integration did not expose a workflow-dispatch operation in this session, so no fresh Management API read using the protected workflow credential was triggered.
- Once configuration is proven ready, add a user-initiated GitHub identity-link entry point using the existing signed-in Supabase Auth session, PKCE and an allowlisted redirect. The owner completes GitHub consent in their own browser.
- After OAuth returns, require exactly one `provider='github'` identity with provider ID `319539287`, tied to the same Auth user ID as the existing Worker Admin operator. Then separately prepare/test a fail-closed DB guard. Gate 4 remains **NOT PROVEN / OPEN** until both identity proof and authorization enforcement pass.

No Auth configuration, OAuth provider, secret, database row, operator permission, RLS, function, Worker, deployment, billing or Production state was changed. Strict $0 maintained.

---

## GATE 4 CONTINUATION — sanitized OAuth configuration report PR #146 (2026-12-02)

This update records isolated engineering work only. It does not claim that the owner identity has been linked or that Gate 4 is closed.

### Production and review refs
- Re-read the authoritative Baseline and newest Issue #79 comment before continuing.
- Production `gitops-v0.4-final` remains `1a9af6d76a43a5f4d82411f89fd79432d0a2809e`.
- Opened [PR #146 — sanitized GitHub identity-linking configuration report](https://github.com/Mamoussa1966/free-chat-app/pull/146).
- PR base SHA is exactly Production `1a9af6d76a43a5f4d82411f89fd79432d0a2809e`; latest PR head is `37bae317b3f2e9b348ebf1947f380feb60085e97` on `security/report-github-identity-linking-config-20261202`.
- PR #146 is OPEN / UNMERGED. No review submissions or inline threads were present at the latest inspection. No merge is authorized by this update.

### Code-only change
- Extend the existing protected read-only Management API GET `/v1/projects/{ref}/config/auth` report to emit only:
  - `external_github_enabled` — strict boolean or an explicit unverified marker.
  - `external_github_client_id_configured` — presence boolean only; never the Client ID value.
  - `security_manual_linking_enabled` — strict boolean or an explicit unverified marker.
- Missing fields and unexpected types remain `UNVERIFIED`; explicit false is classified `NOT_READY`; all three explicit true/present values are classified `READY_FOR_OWNER_OAUTH`. That status means configuration readiness only, not identity proof.
- The new helper is allowlist-based; it does not copy the raw Auth configuration object or any provider secret into the artifact. A local `scripts/__init__.py` makes the helper import deterministic.
- New unit coverage verifies ready, explicitly disabled, missing, unexpected-type, empty Client ID, non-mapping and no-value-leakage cases.
- The GitHub source checks confirmed that the workflow does not reference or serialize `external_github_secret`.

### Exact-head CI
- An earlier run on the previous code head `26b6b8e30ded8e69ad35cd6486ddb6d7ecd88b85`, workflow run [#46963953372](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46963953372), completed SUCCESS. This run predates the final `scripts/__init__.py` package-marker commit and is not substituted for final-head evidence.
- Latest head `37bae317b3f2e9b348ebf1947f380feb60085e97` has exact-head AI Council CI push run [#46964325761](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46964325761) and pull-request run [#46964338933](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46964338933). Both were IN_PROGRESS at this baseline update. Final-head CI is therefore NOT YET PROVEN PASS.
- Production push CI on the previously confirmed Production SHA had completed SUCCESS in run [#46933657626](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46933657626). That historical result does not validate PR #146.

### Gate 4 status and required sequence
- GitHub OAuth provider configuration, Client ID presence and Supabase Manual Linking enablement remain NOT READ / UNKNOWN until the sanitized report is merged and a protected read-only Production-ref workflow run emits those fields.
- Production `auth.identities` previously showed zero GitHub identity rows. This establishes that no GitHub identity was linked at that prior read; it does not establish whether the OAuth provider itself is enabled.
- Gate 4 remains **NOT PROVEN / OPEN**. A future `READY_FOR_OWNER_OAUTH` report will still not close it.
- After final-head CI PASS and a separately authorized merge, run the existing protected read-only account workflow against Production and inspect the sanitized artifact. The owner then completes the GitHub OAuth consent in their own authenticated Supabase session using the supported manual identity-link flow. Re-verify that exactly one `provider='github'` identity with provider ID `319539287` belongs to the exact same Supabase Auth user ID as the enabled Worker Admin operator.
- Only after that verified identity exists, prepare a separate new versioned migration and negative/positive pgTAP coverage making the private dispatcher fail closed without that exact identity. Do not modify or replay already-applied migration `20261202091508`.
- Keep PR #146 unmerged until final-head CI is PASS and a specific Production merge authorization is recorded. Keep any subsequent DB migration isolated and unmerged until the identity proof and a separate scoped Production authorization exist.

### Non-actions
No Supabase Auth provider/manual-linking setting, OAuth credential, secret, database row, operator action, RLS policy, function, Worker, Cloudflare setting, billing, permission, Production deployment/restart or merge was changed. No OAuth login or consent was attempted on behalf of the owner. Strict $0 remains enforced.

---

## GATE 4 — PR #146 exact-head validation closure (2026-12-02)

### Final reviewed refs
- Production branch `gitops-v0.4-final` is still exactly `1a9af6d76a43a5f4d82411f89fd79432d0a2809e`; a fresh repository commit search returned this as the latest Production commit.
- PR #146 remains OPEN / UNMERGED, `mergeable=true`, base SHA `1a9af6d76a43a5f4d82411f89fd79432d0a2809e`, final head SHA `37bae317b3f2e9b348ebf1947f380feb60085e97`.
- PR #146 review submissions: zero. Inline review threads: zero. The existing owner-review waiver remains the accepted policy; this is not independent assurance.
- Final PR metadata and exact-head CI were re-read after the last commit. No production branch movement occurred.

### Exact-head CI — PASS
- Push CI: [run #46964325761](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46964325761) SUCCESS on final head `37bae317b3f2e9b348ebf1947f380feb60085e97`.
- Pull-request CI: [run #46964338933](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46964338933) SUCCESS on the same exact head.
- The job completed all steps: Python 3.11 setup, dependency installation, frozen HOTFIX164.30 identity-contract verification, isolated release candidate build/full regression suite, ZIP/SHA-256 verification and candidate upload.
- Full pytest suite: **1,149 passed, 3 skipped**. No failed tests.
- The CI log listed the new `test_controlled_account_auth_summary.py` in the full test suite and verified inclusion of `scripts/controlled_account_auth_summary.py` and the changed controlled-account workflow in the release ZIP.
- No successful test is to be repeated absent a relevant source change/regression.

### Decision
PR #146 is technically validated and mergeable, but remains unmerged because the standing project instruction requires specific authorization for production merges. The PR changes only source/report code; it does not itself change production Auth configuration or link an identity.

**Gate 4 remains NOT PROVEN / OPEN.** Its sequence is now:
1. Obtain the owner's explicit authorization to merge PR #146 only.
2. After that merge, execute the existing protected read-only `workflow_dispatch` on `gitops-v0.4-final` as repository owner and inspect the artifact's three allowlisted identity-linking values. The connected GitHub tool surface has no workflow-dispatch action; the owner can invoke the protected manual run from GitHub Actions UI. Do not treat a PR-branch run as Production configuration evidence.
3. If the report says `NOT_READY`, stop. Any provider or manual-linking settings change requires its own specific authorization; do not infer or toggle settings.
4. If the report says `READY_FOR_OWNER_OAUTH`, this confirms only that configuration is ready. The owner must sign in to the existing Supabase Auth user and complete GitHub OAuth consent in their own session. Supabase's current docs mark manual linking Beta and require a signed-in user to initiate `link_identity()` / `linkIdentity()` and return from provider OAuth.
5. Verify a single `provider='github'` identity with provider-side ID `319539287` attached to the exact same Supabase Auth user ID as the enabled Worker Admin operator. Only then prepare a separate versioned, fail-closed dispatcher migration and positive/negative pgTAP tests. Do not edit/replay `20261202091508`; keep new DB work unmerged/un-deployed pending separate Production authorization.

### Strictly unchanged
No Supabase Auth config, OAuth credentials/secrets, Auth identities, DB/operator row/actions, RLS, function, Worker, billing, token/scope, permissions, Production deployment/restart, or merge changed. No owner login/consent was performed. Strict $0 remains enforced.

---

## GATE 4 — PR #146 owner-authorized merge (2026-12-02)

### Merge confirmation
- The user explicitly authorized merging PR #146 only.
- PR #146 was squash-merged successfully: [PR #146](https://github.com/Mamoussa1966/free-chat-app/pull/146).
- Merge commit: `6765185346f7c27609241e95908baab6ee94ad7a`.
- Production `gitops-v0.4-final` was re-read after merge and its latest commit equals that exact SHA.
- PR state is CLOSED / MERGED. Merge commit diff contains only:
  - `.github/workflows/controlled-account-acceptance.yml`
  - `scripts/__init__.py`
  - `scripts/controlled_account_auth_summary.py`
  - `tests/test_controlled_account_auth_summary.py`
- No other PR was merged.

### Post-merge checks
- The protected controlled-account workflow is present on Production and includes the new allowlisted GitHub identity-linking summary.
- The existing Workflow remains read-only: Supabase Management API GET for `/config/auth`; no Auth config mutation, no database writes and no provider secret output. It still permits manual dispatch only when the workflow runs on `gitops-v0.4-final` and the actor is `Mamoussa1966`; its daily schedule remains 07:15 UTC (10:15 Asia/Riyadh).
- Production commit triggered standard CI and associated regression evidence runs:
  - AI Council CI #46965041235 — IN PROGRESS at the time of this update.
  - HOTFIX164.15 #46965041240 — IN PROGRESS.
  - HOTFIX164.16 #46965041330 — IN PROGRESS.
  - HOTFIX164.17 #46965041248 — IN PROGRESS.
- No completion is inferred while these runs are in progress.
- No scheduled `controlled-account-acceptance` run was returned for merge SHA `6765185346f7c27609241e95908baab6ee94ad7a` at the time of this update.
- The connected GitHub action surface exposes listing and reading workflow runs/jobs/artifacts and rerun of existing jobs, but no action to dispatch a new workflow. No fabricated run or alternate API was used.

### Gate 4 is still OPEN — precise next external step
- The new safe report has not yet been run against Production Auth settings; therefore:
  - `external_github_enabled` = NOT READ / UNKNOWN.
  - `external_github_client_id_configured` = NOT READ / UNKNOWN.
  - `security_manual_linking_enabled` = NOT READ / UNKNOWN.
- The user must start the existing protected manual workflow run from the GitHub Actions UI:
  `https://github.com/Mamoussa1966/free-chat-app/actions/workflows/controlled-account-acceptance.yml`
  Select branch `gitops-v0.4-final`, then click `Run workflow`. The workflow's `if` guard also checks the triggering account is repository owner `Mamoussa1966`.
- The artifact must show `github_identity_linking.identity_linking_config_status=READY_FOR_OWNER_OAUTH` before the OAuth step. `NOT_READY` or `UNVERIFIED` means stop; do not change Auth settings without separate specific authorization. The normal daily schedule remains active for the next scheduled run, but this is not represented as a current result.
- Once READY, the owner must sign in to the existing Supabase Auth user and complete GitHub OAuth consent in that user's own browser session. No AI or connector may impersonate the owner or perform consent on their behalf.
- Then verify exactly one `provider='github'` identity with provider-side ID `319539287` attached to the same Auth user ID as the enabled Worker Admin operator.
- Only after the same-user/provider-ID proof may a separate versioned fail-closed dispatcher migration and positive/negative pgTAP tests be created. Never edit/replay `20261202091508`; never deploy that migration without a separate scoped Production authorization.

### Strict non-actions
No Supabase Auth settings/provider toggle, OAuth credential/secret, Auth identity, database/operator row/action, RLS/function, Cloudflare setting, billing, token/scope/permission, or Worker deployment change occurred. No production restart, no PR other than #146 merged, no owner login/consent, no provider inference, no paid tools, and no $0 policy deviation.

### Post-merge Production CI closure — merge SHA 6765185 (2026-12-02)
- Exact Production push workflow runs are now completed SUCCESS on merge commit `6765185346f7c27609241e95908baab6ee94ad7a`:
  - AI Council CI [#46965041235](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46965041235) — SUCCESS.
  - HOTFIX164.15 [#46965041240](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46965041240) — SUCCESS; its downstream “publish only after explicit final-closure evidence” job was SKIPPED (not counted as pass or release).
  - HOTFIX164.16 [#46965041330](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46965041330) — SUCCESS.
  - HOTFIX164.17 [#46965041248](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46965041248) — SUCCESS.
- These are CI/regression checks only. They do not execute the protected controlled-account workflow and do not reveal Production Auth provider settings.
- The protected controlled-account workflow has not yet returned a Production-ref run/artifact for merge SHA `6765185...`; no config values are inferred.

### GATE 4 — authenticated app OAuth-linking entry-point source inspection (read-only)
- Inspected Production `pages/10_Cloudflare_Worker_Admin.py` (blob `1c73067d2c8ae8334b3468782e690977499efd49`) and `supabase_streamlit_auth.py` (blob `f005293b76fd1872c09f64569d9ee6cc1363f729`).
- The Worker Admin page already gates on `ensure_supabase_auth(st)`, obtains the current server-side `AUTH_SESSION_KEY` and validates the user's Auth session before displaying admin operations. The Auth module currently implements email/password sign-in, encrypted session persistence and a password-recovery callback.
- Neither current file contains a GitHub `linkIdentity` / `link_identity` initiation or GitHub OAuth provider callback. No link button, OAuth redirect, state/PKCE flow or callback handler exists in the inspected Production source.
- Therefore, a `READY_FOR_OWNER_OAUTH` configuration report will not mean the user can immediately complete linking through the current Worker Admin UI. The next isolated code change after the report must add a user-initiated GitHub link action using the exact existing authenticated Supabase user session, one-time OAuth state/PKCE validation and an allowlisted app redirect/callback. It must not put access/refresh tokens in URLs, logs or browser localStorage, and must reject a callback that authenticates a different Supabase user.
- That UI/flow is not implemented or merged. It needs its own code review, negative/positive tests and specific merge authorization. No Auth, DB, operator, secret, OAuth config, Production setting or account change was made during this inspection.


## 2026-12-02 — Current Production re-audit: Gate 4 and security boundary

### Authority and exact heads
- Re-read this Baseline from evidence branch `evidence/acceptance/20261202-1a9af6d-live-gate-review`, branch HEAD `b65aeee1804cc0a37bb9a943e0edcc7af5efa8f7`; the pre-append file blob was `576c5477477d793919ef753452b10e61cef03f1a`.
- Re-read the latest actual Issue #79 comment before this update: comment `7358084356`. This entry supersedes it with direct current-head and live database checks.
- Production branch `gitops-v0.4-final` is still exactly `6765185346f7c27609241e95908baab6ee94ad7a`. No Production ref, deployment, secret, Auth setting, database row, permission, billing configuration, or Cloudflare setting was changed in this review.

### Gate 4 — still OPEN; owner identity link is absent
Direct read-only SQL against Supabase project `wzhsilufajemyqtednie` (ACTIVE_HEALTHY) returned:
- GitHub identity rows in `auth.identities`: `0`.
- Users with provider `github` and exact GitHub owner provider ID `319539287`: `0`.
- Enabled `private_cloudflare.worker_admin_operators` rows: `1`.
- Enabled operator rows matching that exact GitHub owner identity's Auth user: `0`.

The current Production app sources are:
- `pages/10_Cloudflare_Worker_Admin.py` blob `1c73067d2c8ae8334b3468782e690977499efd49`.
- `supabase_streamlit_auth.py` blob `f005293b76fd1872c09f64569d9ee6cc1363f729`.
- `supabase_auth.py` blob `f485acfd4676bbc5b842ac457ae157a813fa1005`.

The app has verified email/password Supabase Auth, but no dedicated GitHub identity-link entry point or callback. Supabase documents manual identity linking as Beta; the signed-in user must initiate it and complete the provider consent redirect. The protected, sanitized account-settings report has not yet supplied current-head proof that GitHub OAuth is enabled and manual identity linking is enabled. Therefore do not create a speculative OAuth callback, alter Auth configuration, or claim the Owner identity has been linked.

A source-only implementation may proceed only after the read-only config report confirms the provider and linking configuration and the exact app redirect is allowlisted. The flow must use PKCE, bind the callback to the original verified Supabase user, consume the transaction once, scrub the callback URL, and never persist access/refresh tokens in URLs, logs, or plaintext browser storage. The Owner must perform the actual GitHub consent in their own authenticated browser session; this cannot be impersonated by an automation or assistant. After consent, require the exact provider ID `319539287` to be attached to the same Auth user UUID as the enabled Worker Admin operator, then enforce the condition in the dispatcher (fail closed) and prove positive and negative cases before Gate 4 can pass.

References:
- Supabase Identity Linking (manual linking is Beta): https://supabase.com/docs/guides/auth/auth-identity-linking
- Supabase PKCE flow (single-use, five-minute auth code; verifier must be present on the same browser/device): https://supabase.com/docs/guides/auth/sessions/pkce-flow

### Security-definer boundary — current Production database evidence
A direct read-only catalog inspection found:
- No `SECURITY DEFINER` functions in the `public` schema.
- One internal function, `private_cloudflare.worker_admin_dispatch_internal(text,text,jsonb,text,uuid)`, with fixed `search_path = pg_catalog, auth, private_cloudflare`.
- The internal function checks `auth.uid()`, authenticated/non-anonymous status, non-deleted and non-banned Auth user, an enabled Worker Admin operator row, allowed action, and AAL2 for non-list operations; denials are audited.
- The internal function is not executable by `anon` or `PUBLIC`; it is executable by `authenticated` for the guarded internal gateway.
- Public entry point `public.cloudflare_worker_admin_dispatch` is `SECURITY INVOKER`; `anon` and `PUBLIC` cannot execute it, while `authenticated` can.
- `anon` has no `USAGE` on `private_cloudflare`; authenticated users are still subject to the internal operator/AAL2 guards.

This supports closing the former generic SECURITY DEFINER warning as a controlled, guarded internal boundary—not removing the function. The independent owner-identity check remains Gate 4 and is not satisfied by the internal operator guard alone.

Supabase Security Advisor was read with all warning categories; the checks reported security/performance/health as complete and only one current warning: `auth_leaked_password_protection` (HIBP leaked-password protection disabled). This does not change the prior no-mutation decision: HIBP/CAPTCHA and hosted Auth settings remain open until separately evidenced and explicitly authorized.

### Current exact-head CI and remaining evidence drift
Production merge commit `6765185346f7c27609241e95908baab6ee94ad7a` (PR #146) has these exact-head push runs completed successfully:
- AI Council CI `46965041235`.
- HOTFIX164.15 `46965041240`.
- HOTFIX164.16 `46965041330`.
- HOTFIX164.17 `46965041248`.

PR #146 merged at `2026-12-02T20:35:32Z`. PR #145 remains OPEN/UNMERGED and is based on older Production SHA `1a9af6d76a43a5f4d82411f89fd79432d0a2809e`; do not merge or retarget it without a separate review. Other open PRs at this audit: #143, #136, #135, #134, #133, #128, #127, #118, #112. No unrelated PR was merged or modified.

The most recent Streamlit runtime attestation and Cloudflare account artifact still correspond to older Production SHA `1a9af6d76a43a5f4d82411f89fd79432d0a2809e`, not current SHA `6765185346f7c27609241e95908baab6ee94ad7a`. They cannot prove the current live Streamlit process/bundle or current Cloudflare source mapping. Cloudflare billable usage remained 403, subscription/invoice lists were empty, Workers AI use was unverified, and required Observability fields were absent; none of these imply zero billable usage or prove Free-plan billing.

### Acceptance disposition
- Gate 1 (SECURITY DEFINER boundary): PASS on the current database evidence above.
- Gate 2 (CAPTCHA / leaked-password protection): OPEN.
- Gate 3 (hosted Auth posture): OPEN; previous observed signup/CAPTCHA/HIBP state remains unclosed.
- Gate 4 (GitHub owner identity ↔ enabled Worker Admin operator, owner consent, fail-closed mapping): OPEN.
- Gate 5 (PostgREST/private-schema isolation): retain previously accepted evidence; do not re-run successful tests without a material change.
- Gate 6 (independent review): owner-selected self-review waiver is recorded; do not represent it as independent assurance.
- Gate 7 (current Streamlit live runtime identity): OPEN until a new, real attestation binds current SHA `6765185346f7c27609241e95908baab6ee94ad7a` to the running process.
- Gate 8 (current-head HOTFIX164.30 closure): OPEN pending exact-current-head proof; prior SHA evidence is not silently carried forward.
- Gate 9 (Cloudflare live deployment/traffic, plan/billing, Workers AI and Observability): OPEN; current proof is stale/partial and billing remains unverified.

**PUBLIC BETA = NO-GO.** This review did not alter Production or rerun successful tests. No claim of $0 billing, zero Workers AI use, fully verified traffic, or completed owner identity is permitted until the missing evidence is obtained.


## GATE 4 — Production controlled-account OAuth configuration report (2026-12-02 20:41 UTC)

### Fresh protected run and integrity
- Protected read-only workflow `AI Council Controlled Account Acceptance (read-only)` run [#46966089516](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46966089516) completed SUCCESS on branch `gitops-v0.4-final` and exact source SHA `6765185346f7c27609241e95908baab6ee94ad7a`.
- The workflow job completed both the read-only account report and sanitized-artifact upload successfully.
- Artifact [#15653165527](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46966089516/artifacts/15653165527) ZIP SHA-256 independently recomputed locally: `2a8cb61efc416058aa6b111cc6b82252b43fe675f77dccef38996c27f532c3ab` (matches GitHub artifact digest).
- Canonical JSON report SHA-256 recorded in artifact: `8df1c10b808b0900261ebf0fe7cb4008603ef690ed4a21319644151bd61e80ab`.
- Report created at `2026-12-02T20:41:24.569892Z`; `source_sha` matches the current Production head. Artifact expires `2027-03-02T20:41:16Z`.

### Gate 4 — definite NOT_READY; owner approval is received but configuration prerequisites are absent
The report's authenticated Supabase Management API read returned HTTP 200 and the sanitized allowlist contained:
- `external_github_enabled = false`.
- `external_github_client_id_configured = false`.
- `security_manual_linking_enabled = false`.
- `identity_linking_config_status = NOT_READY`.

This is explicit `false`, not missing data. The GitHub provider is disabled, no Client ID is configured, and manual identity linking is disabled. The user has now explicitly consented in chat to linking the real GitHub owner identity to the existing Supabase Auth user; that consent does not create a GitHub OAuth App, supply its Client ID/secret, or enable Supabase Auth provider settings. No OAuth ceremony can start until those prerequisites are configured. Do not silently create a provider app, toggle Auth settings, or write credentials using this report as authorization.

Supabase official GitHub setup requires a GitHub OAuth App, Homepage URL, and provider callback URL. The production callback is:
`https://wzhsilufajemyqtednie.supabase.co/auth/v1/callback`.
The Client ID and generated Client Secret must be entered directly in the Supabase Dashboard GitHub provider configuration; neither value is to be pasted into ChatGPT, GitHub issue comments, or artifacts. Official documentation: https://supabase.com/docs/guides/auth/social-login/auth-github and https://supabase.com/docs/guides/auth/auth-identity-linking.

### Direct live database recheck following the artifact
Read-only SQL against Production `wzhsilufajemyqtednie` returned:
- GitHub identity rows in `auth.identities`: `0`.
- Exact owner provider ID `319539287` linked Auth users: `0`.
- Enabled Worker Admin operators: `1`.
- Exact owner-identity/operator matches: `0`.
- GitHub identities attached to enabled operators: `0`.

Therefore Gate 4 remains **BLOCKED / NOT_READY**, with no identity link completed. The exact same-user/provider-ID proof and the fail-closed dispatcher guard are still required after the owner completes OAuth.

### Current Production and Cloudflare evidence from the same run
- Production remains exactly `6765185346f7c27609241e95908baab6ee94ad7a`; no ref or deployment changed.
- The active canary Worker has one serving version at 100% traffic. Its active version maps to the current Production SHA through one successful official Cloudflare Builds check: `active_version_source_mapping.status=PASS`, 1/1 mapping, 100% traffic. This closes the *source-mapping subcheck only*; it does not prove end-user app traffic or account Free plan.
- Health endpoint: HTTP 200, service and release identity matched.
- Returned Cloudflare adaptive 24-hour Analytics: four rows, four requests, zero errors, zero subrequests across returned rows only. Not a billing meter or complete end-user traffic proof.
- Cloudflare Observability remains `UNVERIFIED_INCOMPLETE_OBSERVABILITY_SETTINGS`; the `observability` root and `observability.enabled` were omitted.
- Subscriptions and billing history returned HTTP 200 with zero records; billing profile and unpaid-invoice endpoints returned 404; billable usage returned 403; spend-policy count was zero; Workers AI inference Analytics returned no rows with explicit `NO_ROWS_RETURNED_NOT_ZERO_USAGE`. None of these proves zero charges, zero Workers AI usage, or Free plan.
- The artifact records no database/Auth/RLS writes, no Worker deploy/settings writes, no provider inference, no GraphQL mutations, and no raw logs/secrets persisted.

### Updated gate disposition
- G1 SECURITY DEFINER boundary: PASS on prior live catalog proof.
- G2 CAPTCHA/HIBP: OPEN.
- G3 hosted Auth posture: OPEN (signup remains enabled, CAPTCHA/HIBP disabled, password min 12).
- G4 owner identity link: **BLOCKED / NOT_READY** — explicit provider/client-ID/manual-linking false; no linked GitHub identity; owner consent received but OAuth app/configuration prerequisites remain.
- G5 PostgREST/private schema isolation: PASS on existing evidence.
- G6 independent review: owner-approved self-review waiver is not independent assurance.
- G7 current Streamlit running process identity/restart: OPEN.
- G8 exact-current-head HOTFIX164.30 evidence: OPEN pending new exact-head proof.
- G9 Cloudflare: PARTIAL — current SHA source mapping and health PASS; Observability, plan/billing, Workers AI usage and complete traffic proof remain UNVERIFIED.

**PUBLIC BETA remains NO-GO.** No production Auth configuration, GitHub OAuth App, OAuth secret, identity, database/operator row, Worker, token, billing or permission was changed. No successful test was repeated.

### Precise prerequisite handoff for Gate 4
1. In the GitHub account owner session, create a GitHub OAuth App at https://github.com/settings/developers. Use the existing Streamlit app as Homepage URL and the exact Supabase callback above as Authorization callback URL.
2. In the Supabase Production Dashboard for `wzhsilufajemyqtednie`, Authentication → Sign In / Providers → GitHub: enable GitHub, enter the Client ID and Client Secret directly from GitHub, and enable Manual Linking. Do not place the Client Secret in GitHub Actions, Streamlit Secrets, repo files or chat; Supabase Auth stores and uses it for the provider exchange. Preserve existing email/password login and all other Auth policies.
3. Re-run the existing protected `controlled-account-acceptance.yml` against `gitops-v0.4-final`. Proceed only if the sanitized artifact says `READY_FOR_OWNER_OAUTH`.
4. Only then implement/review the app's user-initiated linkIdentity/PKCE UI, with original-session binding and same-Auth-user check. The owner completes GitHub consent in their own browser. Verify exactly one `provider='github'` identity with provider ID `319539287` on the same Auth UUID as the existing enabled operator.
5. Prepare a separate, versioned fail-closed dispatcher migration and positive/negative tests. Never edit/replay applied migration `20261202091508`. Keep the migration unmerged/unapplied until separately authorized and validated.


---

## OWNER-CORRECTED ACCEPTANCE MATRIX — ONLY G2, G4 AND G9 REMAIN OPEN (2026-12-03)

This addendum records the owner's explicit acceptance correction and supersedes all conflicting gate-status labels in older historical addenda. It does not delete or conceal historical evidence or residual-risk notes. **Exactly three release gates remain open: G2, G4 and G9.** Do not reopen an accepted gate merely because older copied rows or caveats say OPEN.

| Gate | Accepted status | Disposition |
|---|---|---|
| G1 — SECURITY INVOKER / private dispatcher boundary | CLOSED / PASS | Current Production catalog/ACL evidence supports the public invoker wrapper and guarded private implementation. |
| G2 — HIBP / CAPTCHA | OPEN | HIBP remains unavailable/disabled on the Supabase Free plan; CAPTCHA is disabled. Keep this single gate open for these controls. |
| G3 — Hosted Auth posture | ACCEPTED / PASS WITH RECORDED RESIDUALS | Auth configuration is read and its residuals are recorded. These residuals do not create a fourth open gate; the CAPTCHA/HIBP items are tracked under G2. |
| G4 — Owner GitHub identity ↔ Supabase Auth ↔ enabled Worker Admin operator | OPEN / BLOCKED | OAuth provider configuration is NOT_READY; no GitHub identity is linked to the enabled operator. |
| G5 — PostgREST / private-schema / RLS isolation | CLOSED / PASS | Current controlled-account report confirms private_cloudflare is not exposed or in extra search_path; existing accepted RLS evidence stands. Do not repeat successful tests absent material change. |
| G6 — Governance | CLOSED — OWNER-REVIEW-ONLY / INDEPENDENT REVIEW WAIVED BY OWNER | Explicit owner waiver is controlling. It is not independent assurance, but no second account/reviewer is required. Do not reopen or ask again. |
| G7 — Streamlit runtime acceptance | ACCEPTED / PASS WITH RECORDED PROCESS CAVEAT | Preserve the previously accepted runtime evidence and caveat. Do not reopen absent a changed Production SHA or concrete regression. |
| G8 — HOTFIX164.30 targeted closure | ACCEPTED / PASS | Existing selected-request, read-only closure evidence remains accepted. Do not repeat successful tests absent a changed Production SHA or concrete regression. |
| G9 — Cloudflare account / billing / Workers AI / Observability | OPEN / PARTIAL | Current source mapping and health subchecks pass, but account plan/billing, billable usage, Workers AI usage and Observability/Log Explorer are not fully proven. |

**PUBLIC BETA remains NO-GO while G2, G4 and G9 are open.** No other gate is an open release blocker under the accepted owner classification. G3 residuals, G7 process caveat and G6 owner waiver must remain visible in the record without being counted as additional open gates.

### Fresh controlled-account evidence — 2026-12-03

- Protected scheduled Production read-only workflow: [run #47072239426](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47072239426), completed SUCCESS on `gitops-v0.4-final` and exact source SHA `6765185346f7c27609241e95908baab6ee94ad7a`.
- Sanitized artifact: [artifact #15702701066](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47072239426/artifacts/15702701066), created `2026-12-03T09:03:35Z`. ZIP SHA-256 independently recomputed locally and matched GitHub digest: `560623e0ec83119b6a6dd07d2a8485cee4abeb58d4c99eba604f3edea71c8a5c`.
- Report creation timestamp: `2026-12-03T09:03:29.307931+00:00`; `source_sha` equals Production HEAD.
- Auth summary: `signup_disabled=false`, `email_autoconfirm_enabled=false`, password minimum >=12=true / >=14=false, HIBP=false, CAPTCHA=false, lowercase/uppercase/digits/symbols=true, TOTP enrollment/verification=true, phone MFA=false, WebAuthn=false, password-change reauthentication=false. Preserve these as recorded Auth posture/residual facts; the accepted matrix above still counts only G2/G4/G9 as open.
- PostgREST returned HTTP 200: two exposed schemas, public exposed=true, `private_cloudflare_exposed=false`, `private_cloudflare_in_extra_search_path=false`, status PASS. This is consistent with G5 CLOSED.
- Cloudflare canary deployment: one serving version at 100% traffic; active version mapped to the current Production SHA through one successful official Build check; active source mapping PASS; health endpoint HTTP 200 with service/release identity matched.
- Cloudflare evidence still incomplete: Observability root and `observability.enabled` not returned; subscription/history rows are empty (not proof of zero charges); billing profile and unpaid-invoice reads returned 404; billable-usage returned 403; Workers AI Analytics returned no rows with explicit `NO_ROWS_RETURNED_NOT_ZERO_USAGE`. Account plan, complete billing, Workers AI actual usage and Observability/Log Explorer remain UNVERIFIED. G9 therefore remains OPEN / PARTIAL.
- Artifact safety projection: GraphQL mutations=false, provider inference=false, database writes=false, Auth/RLS writes=false, Worker deploy/settings writes=false, raw logs/secrets persisted=false. Overall artifact status is `PARTIAL_UNVERIFIED`, not a claim that all Cloudflare account checks passed.

### Gate 4 — fresh configuration and same-user proof, 2026-12-03

The sanitized Production report above continues to return explicit values:
- `external_github_enabled=false`
- `external_github_client_id_configured=false`
- `security_manual_linking_enabled=false`
- `identity_linking_config_status=NOT_READY`

A fresh read-only Production SQL aggregate returned:
- GitHub identity rows: `0`
- Exact owner provider ID `319539287` matches: `0`
- Enabled Worker Admin operators: `1`
- Same-user owner-identity/operator matches: `0`

Therefore G4 remains OPEN / BLOCKED. The new report does not authorize any Auth configuration or identity writes. The Production app also still needs an owner-initiated identity-link UI/callback using PKCE and one-time state; after configuration is READY, it must bind the callback to the original authenticated Supabase user and fail closed on any different user.

**Owner-controlled prerequisite before further code work:** create the GitHub OAuth App in the owner account and register callback exactly `https://wzhsilufajemyqtednie.supabase.co/auth/v1/callback`; in the Production Supabase Dashboard, enable the GitHub provider, enter Client ID and Client Secret directly in that dashboard, and enable Manual Linking. Never paste the Client Secret into ChatGPT, GitHub, artifacts, code, logs or this record. Then run the protected `controlled-account-acceptance.yml` workflow on `gitops-v0.4-final` and proceed only if its sanitized report says `READY_FOR_OWNER_OAUTH`. The current GitHub connector has no workflow_dispatch POST action; do not claim a dispatch was made by this assistant.

After READY, implement an isolated user-initiated link flow with original-user binding, PKCE, one-time state, allowlisted redirect, callback scrubbing and no tokens in URLs/logs/plaintext browser storage. The owner must personally complete OAuth consent in their authenticated browser. Then prove exactly one `provider='github'` identity with `provider_id=319539287` attached to the exact same Auth UUID as the enabled Worker Admin operator. Only then prepare a separate, versioned fail-closed dispatcher migration and positive/negative pgTAP tests. Never edit or reapply already-applied migration `20261202091508`. Any Auth/secret/DB/operator/RLS/dispatcher/Production change or merge remains separately scoped and authorized.

### Current Production / PR record

- Direct GitHub branch read: Production `gitops-v0.4-final` = `6765185346f7c27609241e95908baab6ee94ad7a`.
- PR #146 is CLOSED / MERGED at this exact Production SHA. Exact Production push runs: AI Council CI #46965041235, HOTFIX164.15 #46965041240, HOTFIX164.16 #46965041330 and HOTFIX164.17 #46965041248 all SUCCESS. HOTFIX164.15's publish-only downstream job was SKIPPED, not PASS.
- PR #145 remains OPEN / UNMERGED at head `4707563d0ba80c11d761accbac1cea3ec26896b2`, based on older Production SHA `1a9af6d76a43a5f4d82411f89fd79432d0a2809e`; it is one Production commit behind after PR #146. Its push AI Council CI #46933665275, workflow-dispatch AI Council CI #46939292176 and isolated local RLS tests #46939507194 are SUCCESS; PR #145 has zero submitted reviews and zero review threads. These earlier passes do not rebase it onto the new Production SHA. Do not merge it, rebase it, or reapply migration `20261202091508` without separate review/authorization.
- PR #143 remains OPEN / UNMERGED on older base `f055100b5d8dc07f0e5c50e8a809c9b39fcd6b22`; superseded by #145 for migration-source reconciliation. Do not merge it.
- Other older-base proposals remain separate and are not Public Beta blockers under this corrected nine-gate acceptance matrix.

### Governance correction — controlling references

- G6 is CLOSED by the explicit owner decision documented in [Issue #79 correction #7354753199](https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-7354753199), reaffirmed in [#7355734252](https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-7355734252) and [#7357246217](https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-7357246217).
- No second GitHub account or independent reviewer is required under the accepted owner-only waiver. Do not describe the waiver as independent assurance.

### Cost and mutation boundary

Strict $0 remains mandatory. No paid API/tool/credit, provider or Workers AI inference, secret/token disclosure, unapproved Production deployment/restart, Auth setting change, database/operator/RLS mutation, Cloudflare setting/billing/permission change, or unapproved PR merge is authorized by this addendum. Do not repeat successful tests without a material source/configuration change or concrete regression.


---

## GATE 4 — Supabase Dashboard account-access identity observation (2026-12-03)

### Owner-reported successful access and account-selection behavior

The owner has confirmed completion of Gate 4 prerequisite task 1: a GitHub OAuth App was created in the GitHub owner account. This is owner-reported and has not been independently inspected by this workflow. No Client ID value or Client Secret is recorded here.

The owner then tested Supabase Dashboard sign-in using two different sign-in choices:
- **Continue with ChatGPT:** the existing Supabase organization **AI Council** became visible in the organization list, and the owner could access the existing organization/project context.
- **Continue with GitHub:** the existing **AI Council** organization did not appear. The Dashboard instead displayed the "Your organizations / Create an organization" landing page.

This is a direct owner-reported UI observation about Dashboard access. It strongly suggests that the two sign-in choices are resolving to different Supabase account identities or account memberships in this browser context, but the underlying Supabase user IDs and account-linking state have not been independently verified. Do not claim that the two identities are proven different until an authoritative account-identity read establishes that fact.

### Operational interpretation and safe instruction

- For access to the already-existing Production organization and project, the owner successfully used **Continue with ChatGPT**. Continue using that sign-in route to reach the existing **AI Council** organization and Production project `ai-council-storage-prod` (project ref `wzhsilufajemyqtednie`).
- Do not create a second Supabase organization, do not move/create a replacement project, and do not attempt to merge/link Dashboard login identities as an incidental workaround.
- The GitHub OAuth App used by the application as a Supabase Auth provider is separate from the choice used to sign in to the Supabase Dashboard. Creating the GitHub OAuth App does not itself enable the GitHub provider in the Production Supabase Auth configuration and does not establish the end-user/Worker Admin identity link.
- The owner should open the Production Supabase Dashboard while signed in through **Continue with ChatGPT**, navigate to Authentication → Sign In / Providers → GitHub, enable the provider, enter the OAuth App Client ID and Client Secret directly in that Dashboard, and enable Manual Identity Linking. Preserve all other Auth settings. Never copy the Client Secret into ChatGPT, GitHub issues, repository files, workflow artifacts, logs or this Baseline.
- The previous controlled-account report [run #47072239426 / artifact #15702701066](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47072239426) was captured before the owner-reported OAuth App creation and before any confirmed Supabase provider configuration. Its `false / false / false` values are a **pre-setup snapshot**, not a post-creation/post-configuration verification. A new protected Production-ref controlled-account report is required after the owner saves the provider settings.
- After the new report says `READY_FOR_OWNER_OAUTH`, continue with the isolated application-side PKCE/single-use-state/original-Auth-user-bound linking flow, owner-completed OAuth consent, exact provider ID `319539287` to enabled Worker Admin same-Auth-UUID proof, and separately reviewed fail-closed dispatcher enforcement. Do not infer closure from Dashboard visibility or from OAuth App creation alone.

### Current acceptance and mutation boundaries

Gate 4 remains **OPEN / BLOCKED pending post-configuration evidence and the complete same-user/dispatcher proof**. The user-reported Dashboard access success is recorded as a useful prerequisite resolution, not as Gate 4 PASS. Only G2, G4 and G9 remain open under the controlling owner-corrected matrix; G1/G3/G5/G6/G7/G8 retain their previously accepted dispositions.

This addendum is evidence/documentation-only. It does not change Production, Supabase Auth configuration, credentials, database rows, operator enrollment, RLS, dispatcher, Worker settings, billing, permissions, branches or deployments. Strict $0 remains mandatory. No secret values or tokens are included.


---

## GATE 4 — Owner confirmation: Production GitHub Auth provider settings completed (2026-12-03)

### Owner-reported completion

After the previously recorded Dashboard account-access observation, the owner has now explicitly confirmed successful completion of the Supabase Production Auth setup task:
- GitHub provider enabled for the existing Production project.
- GitHub OAuth App Client ID and Client Secret entered directly in the Supabase Dashboard.
- Manual Identity Linking enabled.
- Other Auth settings preserved, per the requested scope.

This completion is **owner-reported** at this point. No Client ID or Client Secret is retained in this record. The owner must never paste either credential, especially the Client Secret, into ChatGPT, GitHub issues, repository files, automation prompts, CI variables/artifacts or logs.

The owner reached the existing Supabase organization **AI Council** by signing into the Dashboard with **Continue with ChatGPT**. The alternative **Continue with GitHub** Dashboard sign-in showed the “Your organizations / Create an organization” page and did not expose AI Council. This remains an account-access UI observation only; no underlying Dashboard identity IDs were read or merged. Continue using the ChatGPT sign-in route to access the existing Production organization. Do not create duplicate organizations/projects or perform unrelated account linking.

### Evidence freshness — old false values are pre-configuration only

- Latest available controlled-account run when this addendum was authored: [run #47072239426](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47072239426), artifact [#15702701066](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47072239426/artifacts/15702701066), Production SHA `6765185346f7c27609241e95908baab6ee94ad7a`, created `2026-12-03T09:03:29Z`.
- That run occurred **before** the owner's current completion confirmation. Its provider/client-ID/manual-linking `false / false / false` and `NOT_READY` values are a pre-configuration snapshot. They must not be presented as a current post-configuration result.
- No post-configuration protected Production account report has yet been observed. Therefore the expected configured state is not independently verified, and `READY_FOR_OWNER_OAUTH` must not be claimed yet.

### Required next verification

1. The owner opens the protected workflow:
   https://github.com/Mamoussa1966/free-chat-app/actions/workflows/controlled-account-acceptance.yml
2. Select branch `gitops-v0.4-final` and run the workflow. It is a read-only report; do not select another branch or change workflow inputs.
3. Inspect the resulting run and sanitized artifact, verify its source SHA against the direct Production branch HEAD, and require:
   - `external_github_enabled=true`
   - `external_github_client_id_configured=true`
   - `security_manual_linking_enabled=true`
   - `identity_linking_config_status=READY_FOR_OWNER_OAUTH`
4. Do not proceed to the OAuth ceremony if any field is false, absent, wrong-typed or unverified. The current connected GitHub tool surface has no workflow-dispatch POST operation; the assistant must not claim to have started this manual workflow.
5. After a fresh `READY_FOR_OWNER_OAUTH` report, the next separate work is an isolated app-side, user-initiated identity-link flow using PKCE, one-time state, allowlisted redirect, callback scrubbing, original authenticated Supabase user binding and fail-closed account-swap rejection. The owner personally completes the GitHub consent in the original signed-in Supabase session.
6. Prove exactly one `provider='github'` identity with `provider_id=319539287` belongs to the same Auth UUID as the enabled Worker Admin operator. Prepare any new fail-closed dispatcher migration and positive/negative pgTAP tests separately; never edit or replay applied migration `20261202091508`.

### Current gate status and boundaries

Gate 4 remains **OPEN / PENDING POST-CONFIGURATION VERIFICATION**. This is an updated state: the owner reports the dashboard settings are now complete, but the protected report, owner OAuth consent, same-user identity match and fail-closed dispatcher proof remain outstanding. This update does not close Gate 4.

The controlling acceptance matrix remains exactly **G2, G4 and G9 OPEN**. G1 CLOSED/PASS; G3 ACCEPTED/PASS WITH RECORDED RESIDUALS; G5 CLOSED/PASS; G6 CLOSED under OWNER-REVIEW-ONLY / INDEPENDENT REVIEW WAIVED BY OWNER; G7 ACCEPTED/PASS with process caveat; G8 ACCEPTED/PASS. Do not reopen accepted gates.

This addendum is documentation-only. No Production Auth settings were changed by the assistant; no credential values were collected; no database/operator/RLS/dispatcher/Worker/billing/permission changes, deployment/restart or PR merge occurred. Strict $0, no paid tools/credits, and no rerun of successful tests remain mandatory.


---

## GATE 4 — Post-configuration Production report: READY_FOR_OWNER_OAUTH (2026-12-03)

### Exact Production workflow and artifact integrity

Following the owner's confirmation that the Production Auth GitHub provider settings had been saved, a new protected controlled-account workflow was manually dispatched on the protected Production ref:

- Workflow run [#47082315063](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47082315063), event `workflow_dispatch`, conclusion SUCCESS.
- Workflow ref: `refs/heads/gitops-v0.4-final`.
- Exact source SHA: `6765185346f7c27609241e95908baab6ee94ad7a`, matching the directly re-read Production HEAD.
- Artifact [#15706967508](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47082315063/artifacts/15706967508), name `AI-COUNCIL-CONTROLLED-ACCOUNT-ACCEPTANCE-47082315063-1`, created `2026-12-03T10:04:20Z`, not expired at review time.
- GitHub artifact digest: `sha256:4a9f04399d97439949d2fcdc2a3d7fe328f9e59b34cf1b82ccef5acc649579c5`. Downloaded archive was independently hashed locally and exactly matched.
- Archive contains only sanitized JSON `AI_COUNCIL_CONTROLLED_ACCOUNT_ACCEPTANCE.json` (11,467 bytes).
- Report `created_at_utc=2026-12-03T10:04:13.443576+00:00`; report `report_sha256=cdfcce7b40e6045d23b022cf30d2eb7ba48bf961775fb39b9a42f245bf2edf66`; overall report status `PARTIAL_UNVERIFIED` because of unrelated Cloudflare/Streamlit omissions below.

### Production Supabase Auth — all OAuth configuration prerequisites PASS

The sanitized Production Auth report returned HTTP 200 and the following exact values:
- `external_github_enabled=true`
- `external_github_client_id_configured=true`
- `security_manual_linking_enabled=true`
- `identity_linking_config_status=READY_FOR_OWNER_OAUTH`
- `auth_status=PASS`

This is the first post-owner-setup protected report and supersedes the pre-configuration `false / false / false / NOT_READY` snapshot in run #47072239426. It independently verifies that the provider is enabled, the Client ID is configured, and Manual Identity Linking is enabled. The report deliberately does not export Client ID or Client Secret values. No credential values are recorded in this Baseline.

**Scope limitation explicitly returned by the report:** this is configuration-only; it does not prove that a GitHub identity is linked to the existing Worker Admin operator. No owner OAuth consent, identity creation/link, database/operator mutation or dispatcher change occurred in this run.

### Cloudflare and other report findings — do not overclaim

The same report is `PARTIAL_UNVERIFIED` for separate Cloudflare and Streamlit evidence:
- Worker source mapping to Production SHA: PASS; one serving version, 100% traffic; health HTTP 200.
- Cloudflare Observability configuration remains incomplete/unreturned.
- Billable usage returned HTTP 403; Workers AI adaptive analytics returned no rows with explicit `NO_ROWS_RETURNED_NOT_ZERO_USAGE`.
- Billing profile and unpaid invoice endpoints returned HTTP 404; subscription and billing-history lists were empty. These are not proof of zero charges or Free-plan eligibility.
- Streamlit live process SHA/start time remains unverified by this report.

These G9/Streamlit caveats do not negate the distinct Auth OAuth configuration PASS above and do not reopen accepted gates. The controlling release matrix remains exactly G2/G4/G9 OPEN.

### Next controlled G4 stage — identity-link flow and same-user proof

Now that the provider configuration is READY, continue with the separate application-side implementation/review of an owner-initiated GitHub identity-link flow. It must:
1. Begin only from the already-authenticated existing Supabase Auth user session in Worker Admin; do not create a second Supabase user or use sign-in as a substitute for identity linking.
2. Use the supported Supabase manual `linkIdentity` operation, PKCE where supported, an unpredictable one-time state/nonce, a strict allowlisted callback/redirect and short-lived transaction binding to the original Auth user ID.
3. Reject callback/session/account swaps and expired/replayed state; never trust an Auth user ID supplied by the browser.
4. Scrub the callback URL immediately and keep access/refresh tokens, authorization codes and secrets out of URLs, logs, analytics, GitHub artifacts and plaintext browser storage.
5. Preserve the original authenticated session. Abort without changing account identity if the original session is absent, changed or no longer valid.
6. Have the owner complete GitHub OAuth consent interactively in their own authenticated browser session. The assistant must not impersonate the owner or receive session cookies/passwords/tokens.
7. Prove exactly one `provider='github'` identity with `provider_id=319539287` attached to the exact same Supabase Auth UUID as the existing enabled Worker Admin operator. Do not create/add an operator row to force a match.

After the same-user identity proof, prepare a separate versioned fail-closed dispatcher enforcement migration and positive/negative pgTAP coverage. Keep implementation and migration in a separate PR, unmerged and unapplied until exact-head review/CI and a separate explicit owner authorization. Never edit or replay already-applied migration `20261202091508`.

### Current disposition

G4 is now **READY_FOR_OWNER_OAUTH — configuration PASS; identity linking and dispatcher proof OPEN**. Do not mark G4 closed until the same-user provider-ID/operator mapping and fail-closed dispatcher behavior are independently proven.

Current Production HEAD remains `6765185346f7c27609241e95908baab6ee94ad7a`. Exact push checks AI Council CI #46965041235, HOTFIX164.15 #46965041240, HOTFIX164.16 #46965041330 and HOTFIX164.17 #46965041248 remain SUCCESS (HOTFIX164.15 publish-only downstream job is SKIPPED, not PASS). PR #145 remains OPEN/UNMERGED with stale base `1a9af6d76a43a5f4d82411f89fd79432d0a2809e`; do not merge/rebase or reapply migration `20261202091508` absent separate authorization.

This record is evidence/documentation-only. It did not modify Production Auth, identities, database/operator/RLS/dispatcher, Worker settings, billing, permissions, Production deployments or secrets. Strict $0, no paid tools/credits, no provider inference, and no rerun of successful tests remain mandatory.


---

## GATE 4 — Identity-linking implementation, dispatcher guard and isolated acceptance (2026-12-03; PR #147)

### Current authoritative disposition

Gate 4 remains **OPEN — Production Auth provider configuration PASS / owner OAuth and Production identity-to-operator proof NOT YET PERFORMED**.

The previously recorded protected Production read-only report #47082315063 established:
- `external_github_enabled=true`
- `external_github_client_id_configured=true`
- `security_manual_linking_enabled=true`
- `identity_linking_config_status=READY_FOR_OWNER_OAUTH`

The application and database-side implementation is now proposed in draft PR [#147](https://github.com/Mamoussa1966/free-chat-app/pull/147), based exactly on Production HEAD `6765185346f7c27609241e95908baab6ee94ad7a`.

- PR #147 is OPEN, DRAFT, UNMERGED and NOT DEPLOYED.
- Exact PR head: `2a7641f8eb9a5de12b1aee59bf9049244617a9cf`.
- No review submissions or inline review threads were present at the last check.
- No Production Auth, Auth identity, operator, DB/RLS/dispatcher, Worker, billing, permission, deployment or secret changes occurred.

### Owner-initiated Supabase manual identity-linking flow

The PR contains `supabase_identity_linking.py`, Worker Admin UI integration, and Auth callback/session changes:

1. OAuth starts only from the already authenticated Supabase Auth user. Before the UI exposes the link action, a read-only PostgREST preflight confirms that the current `auth.uid()` is the sole enabled Worker Admin operator. The RPC accepts no caller-supplied UUID and returns only a boolean; it cannot enumerate operators or users.
2. The flow uses Supabase Manual Identity Linking via `user/identities/authorize`, PKCE S256, and the Supabase Auth one-time flow state.
3. Pending PKCE verifier, authorization URL and transaction are persisted only inside the existing Fernet-encrypted session envelope. Browser storage receives ciphertext only.
4. The pending transaction is bound to the original Auth UUID, project issuer, expiry and SHA-256 fingerprint of the original session access token. The callback is rejected if the session changes or the transaction expires.
5. The top-level OAuth callback scrubs code/error/state from query and fragment with `history.replaceState` before forwarding a one-time code to server-side Streamlit state. If URL scrubbing fails, the callback is not passed to Python.
6. The PKCE exchange must return the same Auth UUID; `/auth/v1/user` is re-read and must show exactly one GitHub identity with provider ID `319539287`.
7. If the owner accidentally authorizes a different GitHub account and precisely one newly created GitHub identity is present, the callback attempts to delete only that new identity by its Auth identity UUID and verifies its removal. If state is ambiguous or cleanup cannot be verified, the flow fails closed. No operator permission is granted by OAuth.

### New versioned Worker Admin database enforcement

PR #147 adds `supabase/migrations/20261203103400_worker_admin_owner_github_identity_gate.sql`.

- Adds a fixed-search-path private guard requiring the current authenticated Auth UUID to own exactly one GitHub identity whose provider ID is `319539287`.
- The public Worker Admin dispatcher is a SECURITY INVOKER wrapper. It calls the new owner identity guard before forwarding to the private dispatcher.
- The private dispatcher retains the existing enabled-operator allow-list, per-action policy, AAL2, user status and audit controls.
- Adds a read-only current-operator preflight, returning only whether the current Auth UUID is the sole enabled operator.
- Adds positive/negative pgTAP coverage for owner identity match/mismatch, another authenticated UUID, database grants/security modes and the preflight.

**Migration boundary:** this is a new migration, not an edit or replay of already applied Production migration `20261202091508`. It has been applied only by the isolated local Supabase test stack in CI. It has NOT been applied to Production.

PR #145 remains OPEN/UNMERGED and contains source reconciliation for already-applied migration `20261202091508`; its base is stale. Do not merge, rebase, retarget or replay it without separate scope authorization. Before any future Production migration deployment, the already-applied `20261202091508` source must be reconciled into the governed Production migration tree, then the new `20261203103400` migration needs its own review and separate explicit deployment authorization.

### Exact-head CI and isolated acceptance evidence

All runs below checked PR head `2a7641f8eb9a5de12b1aee59bf9049244617a9cf` and completed SUCCESS:

- [AI Council CI PR run #47088299507](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47088299507): full regression/release candidate completed; **1,171 passed, 3 skipped**; package, ZIP integrity and SHA-256 sidecar verification succeeded. Attestation reports `full_release_roundtrip=true` and `live_deployment_closure_proven=false` (correctly, because this is an unmerged PR).
- [Supabase RLS run #47088299544](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47088299544): isolated local Supabase stack start and full `supabase db reset` succeeded; tracked migrations, including `20261203103400_worker_admin_owner_github_identity_gate.sql`, applied locally; pgTAP reported **2 files, 50 assertions, all successful; Result: PASS**; local stack was stopped. No Production database was addressed.
- [Mobile/Auth browser acceptance #47088299610](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47088299610): SUCCESS for real Supabase Auth login, encrypted session restore, account switching and the real Council phone viewport.
- [Supabase Auth live acceptance #47088299614](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47088299614): SUCCESS against the dedicated pinned test project; the signup phase was intentionally skipped; real Auth sign-in/refresh and two-owner PostgREST isolation passed.
- [Supabase Auth refresh-token acceptance #47088299638](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47088299638): SUCCESS for the existing two-account refresh/rotated-token chain.
- Push AI Council CI [#47088295712](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47088295712) on the same source SHA also completed SUCCESS.

These checks prove code behavior in local and pinned test environments only. They do **not** prove that the actual Production owner GitHub identity has been linked, nor do they prove the Production dispatcher guard has been deployed.

### Remaining G4 closure sequence

1. Complete exact-head PR #147 review; retain DRAFT/UNMERGED until the owner explicitly authorizes the merge and deployment scope. No automatic merge.
2. Respect PR #145's already-applied migration source-reconciliation dependency. Never rerun `20261202091508`.
3. Only after separate explicit authorization, merge/deploy the reviewed changes and new migration under the controlled production procedure; no migration or deployment is authorized by the current evidence.
4. In the live Production Worker Admin page, owner signs into the existing Auth account that is confirmed as the sole enabled Worker Admin operator. The UI preflight must return true; otherwise it blocks linking, and the account/operator discrepancy must be resolved through a separately authorized procedure (never create a new operator automatically).
5. Owner personally starts GitHub linking and verifies GitHub displays account `Mamoussa1966` before approving. Do not send Client Secret, password, OAuth code, browser cookie or tokens to ChatGPT.
6. After callback, run a new protected read-only Production acceptance. It must prove exactly one `auth.identities` GitHub row with `provider_id='319539287'` attached to the same Supabase Auth UUID as the existing enabled operator; the dispatcher positive and negative checks must then prove that only this identity-bound owner can proceed.
7. Close G4 only after this live same-UUID mapping and the deployed fail-closed dispatcher behavior are independently verified.

### Gate matrix — unchanged

Only **G2 HIBP/CAPTCHA**, **G4 owner GitHub identity / Worker Admin binding**, and **G9 Cloudflare** remain OPEN. G1, G3, G5, G6 (owner waiver), G7 and G8 retain their previously accepted/closed dispositions. This implementation does not reopen any of them.

Strict $0, no paid tools/credits/inference, no secrets in chat, no unauthorized Production writes/deployments/merges, and no unnecessary reruns remain mandatory.

---

## LATEST G4 REVALIDATION — exact PR head and Production proof (2026-12-03)

This section supersedes earlier PR #147 head/test snapshots above. It does **not** close G4.

- Durable detail note: [AI_COUNCIL_GATE4_CLOSURE_PROGRESS_2026-12-03.md](docs/AI_COUNCIL_GATE4_CLOSURE_PROGRESS_2026-12-03.md).
- Evidence note commit: `f3830fc6cb3445275094f442de07576ef86c7b4c`.
- Production `gitops-v0.4-final` HEAD re-read: `6765185346f7c27609241e95908baab6ee94ad7a`.
- PR #147 remains OPEN / DRAFT / UNMERGED, exact current head `fa01c80ada3c917ca29770ceb1c602487a093d89`, with exact Production base `6765185346f7c27609241e95908baab6ee94ad7a`. There are no submitted reviews or inline review threads at this checkpoint.
- Exact-head push AI Council CI #47089899660 SUCCESS; exact-head PR AI Council CI #47089910442 SUCCESS (**1,172 passed / 3 skipped**, release ZIP and SHA-256 sidecar verified).
- Exact-head Supabase RLS #47089910413 SUCCESS: isolated local Supabase reset applied migration `20261203103400`; pgTAP **2 files / 50 tests / all successful**; local stack stopped.
- Exact-head Supabase Auth #47089910390 SUCCESS (signup phase skipped); Auth refresh #47089910479 SUCCESS; mobile/Auth browser #47089910409 SUCCESS. Dependabot compatibility #47089910496 SKIPPED, not PASS.
- Older failed CI #47089725732 was on the previous PR head and is superseded by the newer exact-head successful run; do not repeat current successful tests without a source change or regression.

### Fresh Production read-only result

A new read-only SQL query against Production returned: one enabled Worker Admin operator; zero GitHub `auth.identities` rows with provider ID `319539287`; zero same-Auth-UUID matches; new migration `20261203103400` not applied; public preflight and private identity guard functions absent. Production migration history still ends at the already-applied `20261202091508`. The protected Auth configuration report #47082315063 remains `READY_FOR_OWNER_OAUTH`, but it proves configuration only, not an actual identity link.

PR #145 remains OPEN / UNMERGED with head `4707563d0ba80c11d761accbac1cea3ec26896b2`, based on stale commit `1a9af6d76a43a5f4d82411f89fd79432d0a2809e`; comparison to current Production is 3 commits ahead / 1 behind. It restores the source for already-applied migration `20261202091508`; reconcile that source against current Production before the new migration deployment. Never edit or replay `20261202091508`.

### Current G4 disposition

**G4 = OPEN — implementation and isolated validation PASS; Production owner identity and deployed dispatcher proof NOT YET SATISFIED.**

The remaining controlled sequence is: reconcile PR #145 source on current Production base; complete review/authorization and deploy the PR #147 app plus new versioned migration under a coordinated procedure; owner personally completes OAuth in the already-authenticated sole-operator Supabase session and confirms GitHub account `Mamoussa1966`; then a fresh protected Production report proves exactly one provider ID `319539287` on that same Auth UUID and live positive/negative dispatcher allow/deny behavior.

No Production change, migration application, Auth identity/operator mutation, deployment, secret/permission/billing change or PR merge occurred in this checkpoint. All Production checks were read-only. Strict $0 remains mandatory. G2/G4/G9 remain the only open release gates; Public Beta remains NO-GO.

---

## LATEST G4 CHECKPOINT — PR merges and Production migration applied (2026-12-03)

This section supersedes prior PR/migration state snapshots above. It does **not** close G4.

### GitHub Production branch and merged PRs

- Production branch: `gitops-v0.4-final`
- Current Production HEAD: `84ffb37c803b61ae571e361848de3a83caf3a78d`.
- PR #145 merged at `4b56757c543a9cb340b700df2dd5c74357821617`. Restores the source for already-applied migration `20261202091508` and its gateway tests. The existing migration was not re-applied.
- PR #147 merged at `65f9b7c56e81232acc8f920d789fbe263ceb069e`. Adds the owner-bound Supabase Manual Identity Linking / PKCE flow and new dispatcher identity gate.
- PR #148 merged at `84ffb37c803b61ae571e361848de3a83caf3a78d`. Tracks the second Supabase-managed migration timestamp under its matching local filename; the file is byte-identical to the first G4 migration source and is intentionally idempotent.
- PR links: https://github.com/Mamoussa1966/free-chat-app/pull/145, https://github.com/Mamoussa1966/free-chat-app/pull/147, https://github.com/Mamoussa1966/free-chat-app/pull/148.

### Exact-head CI and post-merge Production push checks

PR #147 exact head `8a77940879ebe1394785d45c8b2ad910b1c3f085`:
- AI Council CI #47093303344: SUCCESS.
- Supabase RLS #47093303169: SUCCESS; isolated local DB reset, pgTAP tests and local stack stop all passed.
- Supabase Auth live acceptance #47093303176: SUCCESS.
- Auth refresh-token acceptance #47093303431: SUCCESS.
- Mobile/Auth browser smoke #47093303403: SUCCESS.
- Dependabot compatibility #47093303422: SKIPPED (not counted as PASS).

PR #148 exact head `11b152ffb1fbca16be2065e490a594478c6b87b2`:
- AI Council CI #47094600860: SUCCESS.
- Supabase RLS #47094600876: SUCCESS. Fresh isolated local `supabase db reset` applied both G4 migration filenames in timestamp order, pgTAP completed successfully, and the local Supabase stack was stopped.
- This verifies that replaying the idempotent SQL under both recorded version identifiers succeeds from a clean local stack.

Post-merge Production HEAD `84ffb37c803b61ae571e361848de3a83caf3a78d`:
- AI Council CI #47095076077: SUCCESS.
- HOTFIX164.15 regression/release validator #47095076031: SUCCESS; its separate “Publish only after explicit final-closure evidence” job was SKIPPED, not deployed.
- HOTFIX164.16 bridge evidence #47095076038: SUCCESS.
- HOTFIX164.17 per-request bridge proof #47095076207: SUCCESS.

### Supabase Production migration and dispatcher state

Production project: `ai-council-storage-prod`, ref `wzhsilufajemyqtednie`, ACTIVE_HEALTHY.

The migration history now records:
- `20261202091508` — the pre-existing Worker Admin invoker wrapper (preserved; not replayed).
- `20261203103400` — `worker_admin_owner_github_identity_gate`.
- `20261203111618` — `worker_admin_owner_github_identity_gate`, server timestamp generated by the managed `apply_migration` call.

The Supabase MCP migration tool assigns its own timestamp; upstream issue #241 documents that this can differ from the repository filename. PR #148 added the identical, idempotent SQL at the second recorded timestamp so both Production history entries have a matching source file. No migration repair or direct edits to `schema_migrations` were performed.

Fresh Production reads after application:
- Enabled Worker Admin operators: **1**.
- GitHub identity rows with provider `github` and provider ID `319539287`: **0**.
- Same-Auth-UUID match to the enabled operator: **0**.
- Private owner identity guard exists: **true**.
- Private sole-operator preflight and public identity preflight exist: **true**.
- Public dispatcher is SECURITY INVOKER (`prosecdef=false`); private dispatcher implementation remains SECURITY DEFINER.
- Anonymous execute on public dispatcher: **false**.
- Service-role execute on private dispatcher: **false**.
- The owner GitHub identity has not been inserted manually; no operator row was created or modified.

The private dispatcher requires authenticated execute and `private_cloudflare` schema USAGE for the SECURITY INVOKER call chain. Supabase defaults the exposed Data API schema to `public`; custom schemas must be explicitly added in API settings. Confirm `private_cloudflare` remains absent from Settings → API → Exposed schemas before treating the external PostgREST surface as fully verified. See https://supabase.com/docs/guides/api/using-custom-schemas.

### Remaining G4 conditions

**G4 remains OPEN.** Production guard and preflight are installed; the real owner identity binding is not.

A fresh read-only Production query still returns:
- Enabled operators: 1.
- Owner GitHub identities (`provider_id='319539287'`): 0.
- Same-Auth-UUID match: 0.

The application source is merged into the Production branch. However, the app's live Streamlit runtime SHA is still UNVERIFIED: the Production release workflow's publish-only job was skipped, and the Streamlit page/health URL could not be fetched by the available external verification. Do not claim the browser is serving commit `84ffb37...` until an app runtime attestation proves it.

Required owner action:
1. Open the existing Production Streamlit app: https://free-chat-app-qmqyxzh2oe2n3qwcvqvpdh.streamlit.app/
2. Sign into the **existing Supabase Auth account** that is the sole enabled Worker Admin operator. The app preflight must confirm the current account is that operator. If the preflight blocks, stop; do not create another operator.
3. In Worker Admin, start GitHub linking. On GitHub's consent screen, verify the account displayed is **Mamoussa1966** before authorizing.
4. Complete consent in the owner's own browser. Never send password, OAuth Client Secret, authorization code, access/refresh tokens or cookies to ChatGPT.
5. After callback, run fresh protected/read-only Production acceptance proving exactly one GitHub identity with provider ID `319539287` is attached to the same Auth UUID as the enabled operator.
6. Verify actual deployed Dispatcher positive and negative behavior through the authenticated app/API path; a wrong/missing identity or different Auth UUID must be denied and audited. No synthetic Production identity rows.
7. Verify `private_cloudflare` is not an exposed PostgREST schema. Only when these runtime, same-UUID, schema-exposure and Dispatcher proofs are all accepted may G4 be marked CLOSED.

No claim is made that owner OAuth consent or Production Dispatcher positive-path acceptance has occurred. Public Beta remains NO-GO. G2, G4 and G9 remain OPEN. Strict $0, no paid calls/credits, no secrets in chat, and no unauthorized changes remain mandatory.


## LATEST G4 UPDATE — Production dispatcher negative probe (2026-12-03)

This update supplements the merged PR / Production migration checkpoint and supersedes no prior accepted scope. **G4 remains OPEN.**

- Evidence-only branch: `evidence/acceptance/20261202-1a9af6d-live-gate-review`.
- Detail note updated in commit `37175c922f2b9cd3cb808e29b625dee6a8b55484`: [AI_COUNCIL_GATE4_CLOSURE_PROGRESS_2026-12-03.md](docs/AI_COUNCIL_GATE4_CLOSURE_PROGRESS_2026-12-03.md).
- Production branch HEAD remains `84ffb37c803b61ae571e361848de3a83caf3a78d`.
- The sole-enabled-operator preflight was exercised under `authenticated` role and returned `true`.
- The actual Production database dispatcher function was invoked as `authenticated` using claims bound to the current enabled operator. It returned `admin_access_denied / owner_github_identity_required`, request ID `b74e3c3a-4cf2-49b6-9d40-000000000147`.
- The probe was enclosed in a transaction and rolled back. A read-only follow-up found zero persisted audit rows for that request ID. No Worker action, external provider call, user identity insert or operator mutation occurred.
- Scope: SQL-role/function-level Production denial proof only. It is not PostgREST HTTP, not Streamlit runtime proof, and not the positive owner allow-path.
- Production Auth identity remains incomplete: one enabled operator; zero GitHub identities for provider ID `319539287`; zero same-Auth-UUID matches.
- Post-merge Streamlit runtime SHA remains UNVERIFIED because the release workflow's publish-only job was SKIPPED and the public page/health endpoint could not be fetched from the available verification environment.

The next required action is the owner's own GitHub consent from the existing authenticated sole-operator Worker Admin session, confirming `Mamoussa1966` on GitHub's consent screen. Then obtain protected read-only same-UUID identity evidence, confirm `private_cloudflare` is absent from exposed PostgREST schemas, and run positive/negative checks through the deployed authenticated dispatcher. Never fabricate an identity row or change operator enrollment to satisfy the gate. **Do not mark G4 CLOSED until all of those independent proofs are present.** G2/G4/G9 remain OPEN; Public Beta remains NO-GO; strict $0 and secret-handling rules continue unchanged.


## LATEST G4 REVALIDATION — 2026-12-03 direct Production confirmation

The detailed revalidation is recorded in [AI_COUNCIL_GATE4_CLOSURE_PROGRESS_2026-12-03.md](docs/AI_COUNCIL_GATE4_CLOSURE_PROGRESS_2026-12-03.md). This checkpoint does **not** close G4.

- Evidence branch before this checkpoint: `f0c82ecad6c746298b61a71d3b113ed7f0e7b1dd`.
- Production `gitops-v0.4-final` direct branch ref: `84ffb37c803b61ae571e361848de3a83caf3a78d`.
- PR #145, #147 and #148 are independently confirmed CLOSED/MERGED at `4b56757c543a9cb340b700df2dd5c74357821617`, `65f9b7c56e81232acc8f920d789fbe263ceb069e`, and `84ffb37c803b61ae571e361848de3a83caf3a78d`, respectively. Existing migration `20261202091508` was not replayed.
- Supabase Production is ACTIVE_HEALTHY; migration history lists `20261202091508`, `20261203103400`, and `20261203111618`.
- Fresh read-only SQL: enabled Worker Admin operators = 1; owner GitHub identities for provider ID `319539287` = 0; same-Auth-UUID match = 0.
- Production function catalog confirms the public dispatcher exists as SECURITY INVOKER with authenticated EXECUTE only (not anon/service_role); the public sole-operator preflight and private identity guard also exist with the expected role-level EXECUTE boundary.
- The earlier authenticated SQL-role negative probe remains valid evidence for `admin_access_denied / owner_github_identity_required`. It is not PostgREST/HTTP proof and there is no owner positive path yet.
- Production CI and release validation passed, but workflow #47095076031's publish-only job was SKIPPED. Streamlit runtime SHA is therefore UNVERIFIED. The `pgrst.db_schemas` database setting was NULL and does not prove the Dashboard's exposed-schema allowlist; `private_cloudflare` exposure remains UNVERIFIED.
- Owner must complete GitHub OAuth in their own authenticated sole-operator session and verify consent for `Mamoussa1966`; then protected read-only checks must prove exactly one provider ID `319539287` on the same Auth UUID, and deployed authenticated HTTP/PostgREST allow/deny behavior must pass. Also confirm `private_cloudflare` is absent from Exposed schemas and obtain a live runtime attestation for `84ffb37c803b61ae571e361848de3a83caf3a78d`.
- No deployment, OAuth, identity/operator write or further dispatcher probe occurred in this read-only revalidation. No paid browser credits were used. G2/G4/G9 remain OPEN; Public Beta remains NO-GO; strict $0 and no-secrets rules continue.

**G4 = OPEN — do not mark CLOSED until every owner-link, runtime, exposed-schema and deployed HTTP dispatcher proof above is present.**


## LATEST AUTHORITATIVE UPDATE — G4 owner-link and live dispatcher acceptance (2026-12-03)

This update supersedes the preceding G4 owner-action and zero-identity statements. The detailed evidence is in [AI_COUNCIL_GATE4_CLOSURE_PROGRESS_2026-12-03.md](docs/AI_COUNCIL_GATE4_CLOSURE_PROGRESS_2026-12-03.md), detail commit `966f146ee5cff8e358de553fb142b6c851be13ac`.

### Fresh Production evidence
- Production `gitops-v0.4-final` HEAD remains `84ffb37c803b61ae571e361848de3a83caf3a78d`; owner-supplied app runtime screen after reload displays the identical checkout SHA.
- Supabase Auth audit log records the owner's GitHub `identity_linked` event at `2026-12-03T12:02:01Z`, provider `github`, provider ID `319539287`, username `Mamoussa1966`, actor bound to the existing Worker Admin operator UUID.
- Fresh read-only Production SQL proves one enabled operator, one owner GitHub identity globally, one exact identity on the same Auth UUID, and one GitHub identity total on that UUID. Sole-operator preflight returns true.
- Owner supplied a real Worker Admin `list` success: `ok=true`, request ID `ae62bdca-59ff-4db9-8270-98564eb95a65`, returning exactly one allowlisted staging Worker `ai-council-cloudflare-canary`. This is read-only; no Worker state changed.
- Supabase logs confirm the deployed authenticated Edge Function → PostgREST `cloudflare_worker_admin_dispatch` request returned HTTP 200 for the same Auth UUID after linking.
- The prior authenticated request before identity linking returned HTTP 403. A durable Production audit row records `gateway_denied:owner_github_identity_required`, status 403, `api_success=false`, against the same operator UUID. Auth audit records the identity link two minutes later; the subsequent list call succeeds. A separate rollback-only SQL denial probe with a different/non-enrolled UUID claim also fails closed.
- Deployed Supabase Edge Function `cloudflare-worker-admin` is ACTIVE v2 / `verify_jwt=true`; its deployed source is byte-identical to Production Git source (blob `b6464b3383e94dd9243b43077905b3b59fb65d82`). It uses the caller's own JWT and publishable key, not a service-role key.
- Permission check: `anon` and `service_role` have no `private_cloudflare` schema USAGE or private-dispatcher EXECUTE; `authenticated` has only the required schema USAGE / private dispatcher EXECUTE for the SECURITY INVOKER wrapper. No direct table privileges were added.

### G4 gate matrix
- Owner OAuth and exact same-Auth-UUID identity: **PASS**.
- Live Streamlit checkout SHA matches Production HEAD: **PASS**.
- Deployed authenticated positive dispatcher/list path: **PASS**.
- Deployed authenticated missing-owner-identity HTTP denial plus durable audit: **PASS**.
- Different/non-enrolled identity denial: **PASS** (separate rollback-only SQL probe).
- Edge Function active/version/JWT/source parity: **PASS**.
- Supabase Dashboard Data API → Exposed schemas confirmation that `private_cloudflare` is absent: **UNVERIFIED — sole remaining G4 blocker**.

The database session setting `pgrst.db_schemas` is NULL and cannot prove the Dashboard allowlist. Since `authenticated` has USAGE and EXECUTE on the guarded private implementation as required by the invoker wrapper, `private_cloudflare` must remain absent from Exposed schemas; otherwise direct RPC access could bypass the public owner guard. The owner must inspect this setting read-only and confirm the schema is not listed. Do not add it and do not change the configuration.

**G4 remains OPEN** until that one Dashboard setting is verified absent. After owner confirmation, perform a fresh read-only verification and only then update G4 to CLOSED. **G2 and G9 remain OPEN; Public Beta remains NO-GO.**

### Production safety and PR boundary
- PR #145/#147/#148 remain merged as documented above; no further production code or migration change was made.
- Current open PRs were re-read; older PRs remain unmerged, including #143 on stale base `f055100...`; #136/#135/#134/#133 on prior base `20c0a34...`; #128/#127/#118/#112 on historical bases. No unrelated PR was merged or updated.
- This checkpoint made documentation-only commits on the evidence branch. No production DB write, identity/operator mutation, Edge Function deploy, Worker operation, policy change, Auth/API settings change, migration, secret or billing change, provider inference, paid tool/credit, or production deployment occurred.
- Strict $0 and no-secrets rules remain unchanged.


## FINAL GATE UPDATE — G4 CLOSED / PASS (2026-12-03)

This section supersedes all previous G4 OPEN / BLOCKED statements in this Baseline. The full evidence is recorded in [AI_COUNCIL_GATE4_CLOSURE_PROGRESS_2026-12-03.md](docs/AI_COUNCIL_GATE4_CLOSURE_PROGRESS_2026-12-03.md), final evidence commit `a39272d784283b9fb9e3e9afbf7f4de70baf5880`.

### Final missing item — Supabase Data API exposed-schema allowlist
- Owner supplied the Production Supabase Dashboard page: Integrations → Data API → Settings.
- Dashboard reports `2 of 3 schemas exposed`; the displayed selected schemas are exactly `public` and `extensions`.
- `private_cloudflare` is not present in the exposed-schema list. This is direct Dashboard evidence, not an inference from `pgrst.db_schemas`.
- Owner did not edit the setting, press Save or Harden Data API. No production configuration change occurred.

### Fresh read-only Production revalidation
- Production `gitops-v0.4-final` HEAD remains `84ffb37c803b61ae571e361848de3a83caf3a78d`; owner-supplied Streamlit runtime SHA on the reloaded app matches exactly.
- Exactly one enabled Worker Admin operator exists.
- Exactly one GitHub identity with provider ID `319539287` exists globally; exactly one is attached to the same Auth UUID as the enabled operator; no second GitHub identity is attached to that UUID.
- Database permissions remain as intended: `anon` and `service_role` have no `private_cloudflare` schema USAGE or private dispatcher EXECUTE; `authenticated` has only the required schema USAGE and private dispatcher EXECUTE for the public SECURITY INVOKER wrapper.
- Production migrations remain `20261202091508`, `20261203103400`, `20261203111618`; no migration was applied during final closure.
- The owner-provided authenticated Worker Admin read-only `list` returned `ok=true` and only the allowlisted staging canary. Supabase logs confirm the deployed Edge Function → PostgREST dispatcher returned HTTP 200 after owner link. A pre-link request from the same account returned HTTP 403 with durable `owner_github_identity_required` audit. A different/non-enrolled identity was denied in a rollback-only SQL probe.
- Supabase Edge Function `cloudflare-worker-admin` is ACTIVE v2, `verify_jwt=true`, with deployed source byte-identical to the Production Git source.
- No Worker mutation, deployment, policy change, identity/operator mutation, secret change, billing change, API settings change or production SQL write occurred.

### Gate decision
**G4 = CLOSED / PASS (2026-12-03).** Identity binding, runtime SHA, deployed positive and negative dispatcher behavior, durable denial audit, Edge Function source parity, role grants, and Supabase Dashboard exposed-schema restriction are all evidenced.

**Only G2 and G9 remain OPEN. PUBLIC BETA remains NO-GO / BLOCKED.** G4 closure does not authorize public beta, paid features, provider calls, production changes, or merging unrelated open PRs. Strict $0, no secrets in chat, and no unapproved production mutations remain mandatory.


---

## DAILY ENGINEERING REVALIDATION — 2026-12-03 (current session; evidence-only)

This checkpoint follows the mandatory order: latest live Baseline, newest actual Issue #79 comment, then Production ref, open PRs/reviews, exact-head CI and available Cloudflare/Streamlit evidence. It supersedes any stale status snapshot below where the exact current references differ, while preserving prior history.

### Authoritative refs at revalidation
- Repository: `Mamoussa1966/free-chat-app`.
- Evidence-only branch: `evidence/acceptance/20261202-1a9af6d-live-gate-review`; branch HEAD before this append: `26934a4673bb2c0dfdcd2833089544dcfff540dd`.
- Baseline file blob before this append: `5085ade1298caf4b1006687133a63e52e35720bb`.
- Newest actual Issue #79 comment read before this append: [#7378212467](https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-7378212467).
- Production branch: `gitops-v0.4-final`.
- Direct Production HEAD: `84ffb37c803b61ae571e361848de3a83caf3a78d`, commit timestamp `2026-12-03T11:21:00Z`; commit message: align tracked G4 migration history with Supabase remote.

### Current production CI and PR boundary
- Exact-head AI Council CI / regression-and-package run [#47107551359](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47107551359) completed **SUCCESS** on `84ffb37c803b61ae571e361848de3a83caf3a78d`. This closes the in-progress observation from the earlier checkpoint; it is not a deployment attestation.
- Exact-head production runs #47095076038 (HOTFIX164.16) and #47095076207 (HOTFIX164.17) are SUCCESS. Run #47095076031 (HOTFIX164.15) is SUCCESS at workflow level, but its separate publish-only job was SKIPPED; do not describe it as a deployment.
- Current open PR review/status read: #143 and #136 are non-draft but unmerged and based on stale Production SHAs `f055100...` and `20c0a34...` respectively; #135/#134/#133 are drafts on `20c0a34...`; #128/#127 are drafts on `487fd1d...`; #118 is draft on `9bb006b...`; #112 is draft on `b4883ff...`. No open PR is based on current HEAD `84ffb37...`. No review submissions were returned for #143/#136/#135/#134/#133/#128/#127/#112; #118 has only an owner-authored COMMENTED review, not an independent approval. Do not merge, retarget or close any of these as part of this checkpoint.
- PRs #145, #147 and #148 remain merged at the already-recorded commits. No PR merge, deployment, restart, source migration, branch protection or permissions change occurred in this checkpoint.

### Gate status — G4 stays closed; only G2 and G9 are open
- **G4 = CLOSED / PASS** remains controlling from the newest Issue #79 comment and the final Baseline section above. The owner identity / exact Auth UUID binding, authenticated Worker Admin allow/deny path and denial audit, active Edge Function source parity, and Data API Exposed Schemas restriction are evidenced. Do not reopen or repeat accepted G4 checks.
- **G2 = OPEN**: Supabase-hosted HIBP leaked-password screening is not available on the current Supabase Free plan; CAPTCHA was disabled in the latest protected Auth report. Password minimum 12 is the accepted policy; it is not a release defect and must not be raised solely to appear stricter. Other Auth posture items remain G3 accepted residuals, not separate release gates.
- **G9 = OPEN / PARTIAL**: account plan/entitlement, complete billing/charges, billable usage, actual Workers AI use, current Observability/Log Explorer and complete real end-user traffic proof are not all established.
- Public Beta remains **NO-GO / BLOCKED** while G2 and G9 are open. G1/G3/G5/G6/G7/G8 retain their already accepted dispositions. G6 remains OWNER-REVIEW-ONLY / INDEPENDENT REVIEW WAIVED BY OWNER; do not request a second reviewer.

### Streamlit and Council send behavior
- The owner-provided post-reload Streamlit runtime screen recorded in the newest G4 closure evidence displays the exact current Production checkout SHA `84ffb37c803b61ae571e361848de3a83caf3a78d`. Preserve this as owner-supplied runtime evidence; G7 remains accepted with its recorded process caveat. No restart or repeat browser acceptance was performed or required.
- Current Production `main.py` makes provider selection explicit per message. Eligible provider seats require credentials, configured model candidates and a passing zero-cost policy. The default selected provider list is empty; Send does not dispatch unless the user selects eligible seats or explicitly selects “حفظ الرسالة فقط دون استدعاء أي نموذج”. When no eligible free seat exists, the UI warns and blocks model dispatch. This is a cost/consent fail-closed behavior, not proof that the entire application is globally disabled. Do not auto-select a seat, bypass allowlists, invoke a provider, or weaken the guard to make the button active.

### Cloudflare freshness and account evidence
- Latest available protected Cloudflare account report at this revalidation remains run [#47072239426](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47072239426), artifact [#15702701066](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47072239426/artifacts/15702701066), exact source SHA `6765185346f7c27609241e95908baab6ee94ad7a`. It is **stale for current Production HEAD `84ffb37...`**. No current-SHA report/artifact was available in the connected read-only GitHub surface during this session.
- That older report proves only for its own SHA: the canary had one serving version / 100% allocation, active version-to-build source mapping PASS, and health HTTP 200. Its four returned 24-hour analytics rows (4 requests, 0 errors, 0 subrequests) do not prove complete end-user application traffic or billing usage.
- The same report still had subscriptions/history as empty arrays (not zero-charge proof), billing profile/unpaid invoice reads HTTP 404, Billable Usage HTTP 403, Workers AI analytics no rows (`NO_ROWS_RETURNED_NOT_ZERO_USAGE`), and missing `observability` root / `observability.enabled`. Therefore account Free/Paid plan, complete charges, actual Workers AI usage, current observability ingestion/retention and Log Explorer remain **UNVERIFIED**. Do not infer zero usage or zero charges.
- No direct Cloudflare account connector or authorized GitHub workflow-dispatch action is available in this session. The protected `controlled-account-acceptance.yml` workflow remains read-only and scheduled at 10:15 Asia/Riyadh; no dispatch, dummy commit, scope expansion, paid browser, Worker/API mutation or provider/Workers AI inference was attempted.
- Existing isolated candidate branch `automation/cloudflare-account-billing-usage-readonly-20261202`, commit `15d071b5b6a1e6495183ddfa6d70e513b8953ed1`, changes the Workers AI Analytics date filter from `date` equality to inclusive `date_geq/date_leq`. Candidate CI [#46852638257](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46852638257) is SUCCESS and the only changed file is the controlled-account workflow. The Cloudflare GraphQL schema documents both date equality and date range operators; the change is an isolated candidate, not proven to be a production defect or a fresh account-data result. It is not merged, not deployed and not a substitute for a current-SHA protected report. Do not cherry-pick/merge automatically.

### G2 free remediation research (design evidence only; no implementation or configuration change)
- Supabase Auth official CAPTCHA docs updated 2026-11-18 document support for Cloudflare Turnstile and hCaptcha, including a frontend `captchaToken` passed to Auth flows: https://supabase.com/docs/guides/auth/auth-captcha.
- Cloudflare Turnstile official plan docs updated 2026-08-14 list a Free plan for most production applications, up to 20 widgets and unlimited challenges/verifications: https://developers.cloudflare.com/turnstile/plans/. Turnstile is a viable zero-subscription CAPTCHA candidate, but closure still requires an approved widget, secret set only in the authorized Dashboard, frontend integration and Supabase Auth server-side validation; do not enter secrets or change production settings in this checkpoint.
- HIBP's official Pwned Passwords range API is free and requires no API key; it uses k-anonymity by sending only the first five SHA-1 characters and comparing returned suffixes locally: https://haveibeenpwned.com/API/v3. This is not the same as enabling Supabase-hosted HIBP enforcement. An application-side compensating check must cover every password creation/change/recovery path and fail safely; never transmit or log a plaintext password or complete hash.
- Supabase's existing hosted HIBP feature remains unavailable on the Free plan; no upgrade is permitted. G2 remains OPEN until CAPTCHA is fully enforced and the accepted password-compromise control is implemented and evidenced, or a documented policy disposition is made by the owner.

### Automation instruction/state maintenance
- Updated the existing daily Engineering task instructions to the current mandatory read order, current Production/Gate state, Cloudflare freshness requirements and strict safety rules; re-enabled that existing task at its original daily 09:00 Asia/Riyadh schedule. No duplicate task was created and no schedule/timezone was changed.
- Refreshed the existing Security/Public Beta report-only task instructions; it remains enabled at its original daily 10:00 Asia/Riyadh schedule.
- Refreshed the existing Free-provider monitor instructions; it remains paused/disabled (no provider API probing). The two legacy standalone Cloudflare monitor tasks remain paused/expired; do not reactivate them or create duplicates. Cloudflare evidence review remains part of Engineering's daily run.

### Non-actions / final decision
- Evidence-only Baseline update; no Production code, database, Auth/RLS, operator, secret, token/scope, Cloudflare account/Worker/settings/traffic/billing, permission, branch protection, deployment, restart or PR merge changed.
- No provider API or Workers AI inference was made; no paid tool/credit was used; no successful test was repeated.
- **Gate decision: G2 OPEN; G9 OPEN / PARTIAL; G4 CLOSED / PASS; PUBLIC BETA NO-GO.** Exact current Production CI is green, and owner-supplied Streamlit SHA matches Production; neither fact substitutes for the missing Cloudflare and G2 acceptance evidence.



---

## G2 ENGINEERING CHECKPOINT — Turnstile Auth integration, exact-head CI (2026-12-03)

This checkpoint records the isolated implementation and exact-head results. It does **not** close G2.

### Source and branch boundaries

- Detailed evidence note: [AI_COUNCIL_G2_TURNSTILE_PROGRESS_2026-12-03.md](docs/AI_COUNCIL_G2_TURNSTILE_PROGRESS_2026-12-03.md), added to this evidence-only branch in commit `05c1b9cb28a4b6047ee088bea5cac3959f0c30b5`.
- Draft implementation PR: [#149 — Turnstile CAPTCHA for Supabase Auth](https://github.com/Mamoussa1966/free-chat-app/pull/149).
- Feature branch: `security/g2-turnstile-captcha`.
- Latest verified PR head at this checkpoint: `0205477903c1aaa6057493c8c155032b650519be`.
- Production `gitops-v0.4-final` remains `84ffb37c803b61ae571e361848de3a83caf3a78d`.
- PR #149 is Draft / OPEN / UNMERGED, with no submitted reviews or inline review threads. It is not deployed.

### What the isolated implementation does

- Adds optional `captcha_token` forwarding in Supabase Auth metadata `gotrue_meta_security.captcha_token` for email/password sign-in, sign-up and password-recovery request.
- Adds a Streamlit Components v2 Cloudflare Turnstile widget. The public Sitekey is read from `SUPABASE_AUTH_CAPTCHA_SITE_KEY`; the widget's Secret is never read by application code.
- Challenge tokens stay in transient component state, are not persisted to localStorage/session envelopes/URLs/logs, are checked against the current generation, and are invalidated after every attempted Auth request.
- If a Sitekey is configured but the widget, token or challenge fails, the UI blocks the Auth request.
- Deterministic fake-transport and component tests were added. No live Turnstile/Supabase CAPTCHA request is included in these tests.

### Exact-head evidence — all tied to `0205477903c1aaa6057493c8c155032b650519be`

- AI Council CI / regression and release package [#47109127978](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47109127978): **SUCCESS**, **1,187 passed / 3 skipped**, release ZIP validation passed.
- Isolated Supabase Auth sessions, refresh and PostgREST RLS [#47109136978](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47109136978): **SUCCESS**. These tests do not enable or exercise hosted CAPTCHA.
- Browser login, encrypted-session restore, account switching and Council phone viewport [#47109136752](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47109136752): **SUCCESS**. These tests do not solve a live Turnstile challenge.
- Two earlier failures on previous heads were corrected: Streamlit v2 component CSS was changed from file-backed CSS to inline HTML styling; one test double was corrected to return a genuinely stale generation. The final exact-head suite is green.

### HIBP limitation — still a residual

- The existing Production app performs HIBP Pwned Passwords range screening before signup and password-recovery password update, using k-anonymity (only the first five SHA-1 characters leave the app) and fail-closed response validation.
- This does not equal hosted Supabase Auth breached-password protection: direct Auth API callers can bypass an application-only pre-check.
- Supabase native HIBP protection is documented as Pro+; upgrading is prohibited by the $0 policy.
- Supabase Password Verification Attempt Hook is Teams/Enterprise only, not Free. It is not a no-cost hosted way to reproduce native HIBP enforcement.
- Do not mark the HIBP portion of G2 PASS and do not buy/upgrade a plan.

### Remaining G2 acceptance

- The owner has not yet completed the Cloudflare account sign-in/save handoff. No Turnstile widget has been created.
- The isolated Supabase test project's Auth CAPTCHA Secret has not been configured; no public Sitekey has been stored in test-app configuration.
- No live hosted Auth missing/invalid/expired/replayed-token denial or valid-token acceptance has yet been demonstrated for sign-in, sign-up and recovery request.
- After the test-only account setup is available, perform those tests against the isolated project first. Only after complete test acceptance may a separate Production configuration window be proposed. Do not change Production Auth settings or Streamlit Secrets in this checkpoint.

**Disposition: G2 = OPEN / IMPLEMENTED-UNVERIFIED. G9 remains OPEN / PARTIAL. G4 remains CLOSED / PASS. PUBLIC BETA remains NO-GO / BLOCKED.**

No Production source, Auth configuration, Streamlit Secret, Cloudflare widget/Worker, billing, permission, migration, deployment or provider call was changed. No paid tools/credits were used.


## G2 CI FOLLOW-ON — additional PR-triggered exact-head suites (2026-12-03)

This supplement adds the PR-triggered workflows that completed after the preceding G2 checkpoint. All runs below use the same exact feature SHA `0205477903c1aaa6057493c8c155032b650519be`; none is a Production deployment or live Turnstile verification.

- AI Council CI PR run [#47109136955](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47109136955): **SUCCESS**, full regression suite **1,187 passed / 3 skipped**, release package and ZIP integrity passed.
- Supabase Auth refresh / two-account session renewal [#47109137518](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47109137518): **SUCCESS**, both test identities' refresh and renewal acceptance passed.
- Backup restore / two-account isolation [#47109136990](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47109136990): **SUCCESS**, pinned isolated test-project acceptance passed.
- Supabase RLS / two-account isolation [#47109137171](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47109137171): **SUCCESS**, isolated local RLS suite returned `Result: PASS`.

These additional results strengthen the exact-head general Auth/session/isolation regression evidence. They do not exercise a real Turnstile browser challenge or the hosted Supabase CAPTCHA Secret; G2 remains **OPEN / IMPLEMENTED-UNVERIFIED**. PR #149 remains Draft/open/unmerged; Production remains at `84ffb37c803b61ae571e361848de3a83caf3a78d`.


## LATEST G2 UPDATE — OWNER-REPORTED TURNSTILE WIDGET CREATION (2026-12-03)

The owner reported successful Cloudflare Turnstile Spin setup: the dashboard displayed **“Turnstile is ready”** and the Site key section. This is recorded as owner-reported widget creation; no raw Sitekey or Secret was provided to chat or committed.

- Intended hostname supplied during setup: `free-chat-app-qmqyxzh2oe2n3qwcvqvpdh.streamlit.app`. Actual Cloudflare widget ID, configured hostname allowlist, mode and account-side details are not independently verified yet.
- Isolated Supabase test project independently identified as `ai-council-storage-test` / `pidcepvwsezdrlhxqksg` / `ACTIVE_HEALTHY`. Production project is distinct: `ai-council-storage-prod` / `wzhsilufajemyqtednie`.
- Test Supabase Auth CAPTCHA Secret configuration and isolated test-app public Sitekey configuration remain pending. No live hosted Auth CAPTCHA accept/deny flow has yet been tested.
- Store the Secret only in the isolated test project's Supabase Auth CAPTCHA provider settings; never store it in GitHub, source files, Streamlit Secrets, logs, CI, or chat. The public Sitekey belongs in `SUPABASE_AUTH_CAPTCHA_SITE_KEY` only in an isolated test app.
- PR #149 remains Draft/open/unmerged, head `0205477903c1aaa6057493c8c155032b650519be`; exact-head CI does not substitute for a real hosted Turnstile check.
- Detailed record: [AI_COUNCIL_G2_TURNSTILE_PROGRESS_2026-12-03.md](docs/AI_COUNCIL_G2_TURNSTILE_PROGRESS_2026-12-03.md).

**Gate status remains:** G2 = OPEN / IMPLEMENTED-UNVERIFIED; G4 = CLOSED / PASS; G9 = OPEN / PARTIAL; PUBLIC BETA = NO-GO / BLOCKED. Production HEAD remains `84ffb37c803b61ae571e361848de3a83caf3a78d`. No Production Auth, Streamlit Secret, Cloudflare Worker, deployment, billing, permission, or provider configuration was changed.


## LATEST G2 CHECKPOINT — TEST PROJECT AUTH CAPTCHA CONFIGURATION REPORTED SAVED (2026-12-03)

The owner reports that in isolated Supabase project `ai-council-storage-test` (`pidcepvwsezdrlhxqksg`), they selected **Turnstile by Cloudflare**, entered the Secret in the Supabase Auth Captcha secret field, enabled **Enable Captcha protection**, and clicked **Save changes**. No Secret was sent to chat or committed. The Supabase connector independently confirms the test project remains ACTIVE_HEALTHY but cannot read back the Auth CAPTCHA toggle/provider state; record the setting as **OWNER-REPORTED / NOT INDEPENDENTLY VERIFIED** until real hosted Auth acceptance proves it.

Important isolation correction: the hostname used during initial widget creation, `free-chat-app-qmqyxzh2oe2n3qwcvqvpdh.streamlit.app`, is the existing application hostname. Do not configure the test Sitekey in the current Production Streamlit app's Secrets. A separate Streamlit test deployment on an isolated feature branch/hostname is required, connected only to the test Supabase project. Once that hostname exists, verify/add it to a dedicated test widget, then place only the public Sitekey in that test app's `SUPABASE_AUTH_CAPTCHA_SITE_KEY` setting. Never place the Secret in Streamlit, GitHub, repository files, CI or chat.

Next: create/verify an isolated Streamlit test deployment for PR #149, configure its public Sitekey only, and prove live missing/invalid/replayed-token denial plus valid-token acceptance against the test Supabase Auth endpoints for sign-in, signup and password-recovery request. No Production setting/code/secret/deployment changes.

Detailed status: [AI_COUNCIL_G2_TURNSTILE_PROGRESS_2026-12-03.md](docs/AI_COUNCIL_G2_TURNSTILE_PROGRESS_2026-12-03.md).

**G2 = OPEN / IMPLEMENTED-UNVERIFIED; G4 = CLOSED / PASS; G9 = OPEN / PARTIAL; PUBLIC BETA = NO-GO / BLOCKED.** Production HEAD remains `84ffb37c803b61ae571e361848de3a83caf3a78d`. Strict $0 and no-secret rules remain in force.


## G2 TEST APP INSTRUCTIONS — ENTRYPOINT CORRECTION (2026-12-03)

Correct the isolated Streamlit Community Cloud test-app setup instructions: use **Main file path = `app.py`**, not `main.py`. The feature branch source confirms `app.py` is the Streamlit entrypoint and imports/calls `main.run_app()`; `main.py` is the implementation module. No deployment has been performed. See [G2 progress note](docs/AI_COUNCIL_G2_TURNSTILE_PROGRESS_2026-12-03.md).


## G2 TEST APP SUBDOMAIN VALIDATION CORRECTION — 2026-12-03

Streamlit Community Cloud rejected the earlier candidate `free-chat-app-g2-auth-test` with the message that custom subdomains cannot include the term `auth`. Do not use that value. Preferred replacement candidate: `free-chat-app-g2-check`. Availability is not yet confirmed by Streamlit; if unavailable, try `ai-council-g2-check-2026`. This is only a proposed isolated test app subdomain, not a Production app URL. Once Streamlit accepts the final hostname, ensure the separate test Turnstile widget allowlist includes that exact hostname before hosted Auth testing. Keep Production app and Cloudflare widget settings unchanged.

Detailed status: [G2 progress note](docs/AI_COUNCIL_G2_TURNSTILE_PROGRESS_2026-12-03.md).


## G2 ISOLATED STREAMLIT TEST APP — DEPLOYMENT OBSERVED / PRIVACY NOT YET VERIFIED (2026-12-03)

Owner-supplied loaded-app screen shows `https://free-chat-app-9nu2lshqohmun5cuxenr2c.streamlit.app` running runtime checkout SHA `0205477903c1aaa6057493c8c155032b650519be`, exactly matching PR #149's feature head `security/g2-turnstile-captcha` and not Production HEAD `84ffb37c803b61ae571e361848de3a83caf3a78d`. The app page is loaded, but privacy, test Supabase Auth binding and CAPTCHA validation are unverified. No Sitekey or Secret is present in the app configuration based on current evidence.

The actual hostname differs from the earlier automatically suggested App URL. Treat the loaded-app URL above as the actual test hostname until the Streamlit workspace settings confirm it. The original Turnstile widget was initially configured with the Production app hostname `free-chat-app-qmqyxzh2oe2n3qwcvqvpdh.streamlit.app`; the test hostname `free-chat-app-9nu2lshqohmun5cuxenr2c.streamlit.app` must be added/verified in the widget allowed-domain list before testing, or a dedicated test widget must be created and its matching Secret saved to the test Supabase Auth configuration.

**Security gate before any Streamlit secret:** because the GitHub repository is public, Community Cloud apps are public by default unless changed in App settings → Sharing. Set and verify **Only specific people can view this app** first. Streamlit documents a one-private-app-at-a-time workspace limit; if that limit blocks the change, stop and do not enter secrets. Next owner step: app → Manage app → Settings → Sharing → Only specific people can view this app → Save, then show the resulting privacy state. No test-app Sitekey or any other secret may be added before the privacy state is confirmed.

Detailed evidence: [AI_COUNCIL_G2_TURNSTILE_PROGRESS_2026-12-03.md](docs/AI_COUNCIL_G2_TURNSTILE_PROGRESS_2026-12-03.md).

**G2 = OPEN / IMPLEMENTED-UNVERIFIED; G4 = CLOSED / PASS; G9 = OPEN / PARTIAL; PUBLIC BETA = NO-GO / BLOCKED.** Production remains unchanged at `84ffb37c803b61ae571e361848de3a83caf3a78d`.


## G2 STREAMLIT TEST APP SHARING STEP — OWNER-REPORTED, PRIVATE STATE UNVERIFIED (2026-12-03)

The owner reports completing the requested Streamlit app Sharing step. No screenshot/read-only state confirming `Only specific people can view this app` was supplied. Record the action as OWNER-REPORTED only; the private state itself remains **UNVERIFIED**. Do not add the Turnstile Sitekey or any other secret until the current test app's Sharing setting visibly confirms private access. If the workspace's private-app limit blocks this setting, stop without changing the Production app or exposing any credentials.

Detailed record: [G2 progress note](docs/AI_COUNCIL_G2_TURNSTILE_PROGRESS_2026-12-03.md).


## G2 TEST APP PRIVATE SHARING SAVED + ISOLATION REVIEW (2026-12-03)

The owner confirms that the isolated Streamlit test app `https://free-chat-app-9nu2lshqohmun5cuxenr2c.streamlit.app` on `security/g2-turnstile-captcha` / `app.py` has **Only specific people can view this app** selected and Save completed successfully. Record **OWNER-REPORTED / SAVED / NOT INDEPENDENTLY VERIFIED**. At the owner's request, no additional screenshots are requested. This newer report supersedes the prior pending-save note, but it is not independent platform readback. No Sitekey or app secret has been entered yet.

Read-only review of PR #149 source confirms the isolated app obtains its Supabase project exclusively from `SUPABASE_URL`, `SUPABASE_PUBLISHABLE_KEY`, and `SUPABASE_AUTH_ENABLED`; the public Turnstile Sitekey is `SUPABASE_AUTH_CAPTCHA_SITE_KEY`; the provider Secret is never read by app code. The test Supabase project `ai-council-storage-test` / `pidcepvwsezdrlhxqksg` is independently `ACTIVE_HEALTHY`, and its API URL and enabled publishable key are confirmed.

**Mandatory redirect isolation:** PR #149 currently defaults `SUPABASE_AUTH_RECOVERY_REDIRECT_URL` to the existing Production app hostname when the variable is absent. Before testing recovery, set it in the isolated test app to `https://free-chat-app-9nu2lshqohmun5cuxenr2c.streamlit.app/` and add that exact URL under the isolated test project's Auth URL Configuration → Additional Redirect URLs. Do not alter Production URL configuration. Add/verify the exact test hostname in the existing Turnstile widget allowed-hostname list. Keep the widget Secret only in the isolated test Supabase Auth configuration; place only the public Sitekey in the private test app. Do not copy Production or provider Secrets to the test app.

No live Auth/CAPTCHA request, app Sitekey configuration, Production mutation, deployment, Worker, billing or permissions change occurred. **G2 remains OPEN / IMPLEMENTED-UNVERIFIED; G4 CLOSED / PASS; G9 OPEN / PARTIAL; PUBLIC BETA NO-GO / BLOCKED.** Production HEAD remains `84ffb37c803b61ae571e361848de3a83caf3a78d`; strict $0 remains mandatory.


---

## G2 OWNER RISK ACCEPTANCE AND CURRENT CI CHECKPOINT — 2026-12-03

The owner explicitly accepts the limited residual risk that Supabase native Auth leaked-password protection (HIBP) is unavailable on the current Free plan, provided the existing application-side HIBP k-anonymity range check remains in place on signup and password-recovery password update. The owner acknowledges that this app-side check is not equivalent to native hosted Auth protection and can be bypassed by direct clients of Supabase Auth. No paid upgrade or billing change is accepted or authorized.

This is a bounded risk acceptance only. It does not waive CAPTCHA/Turnstile verification, does not accept missing/invalid/expired/replayed-token outcomes, and does not close G2. It does not authorize Production Auth/Secrets/Cloudflare/permission/billing changes, merge of PR #149, or Production deployment.

Exact-head CI revalidation after token-boundary hardening:
- Feature head: `e7ff8f97aeab77cdcea46205aaf7501872fe45b7`.
- GitHub Actions [run #47132032193](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47132032193): SUCCESS for frozen HOTFIX164.30 identity, full regression/release package, ZIP and SHA-256 verification.
- Artifact #15737521069: 1,073,038 bytes; SHA-256 `c05c60156b660f345ad869fa652b32da34c4f37454e8072b06a2907fca432fd3`.
- Turnstile app-side token bound now matches the documented 2,048-character maximum; tests cover boundary acceptance/rejection.
- PR #149 remains Draft / OPEN / UNMERGED, with zero submitted reviews and zero inline review threads.
- Production `gitops-v0.4-final` remains unchanged at `84ffb37c803b61ae571e361848de3a83caf3a78d`.

**Current gate decision:** HIBP Free-plan residual risk = OWNER-ACCEPTED; CAPTCHA hosted isolated-test proof = OPEN; therefore G2 = OPEN / PARTIAL, not CLOSED. Public Beta remains NO-GO / BLOCKED.

---

## PR #149 MERGED — POST-MERGE CI PASS; PRODUCTION CAPTCHA CONFIGURATION PENDING — 2026-12-03

The owner explicitly authorized (1) merging PR #149, (2) enabling Production CAPTCHA, and (3) publishing the change. The owner separately accepted the Supabase Free-plan native HIBP residual while retaining the existing app-side HIBP k-anonymity check and acknowledging that it is not equivalent to hosted native protection.

### Code merge and post-merge CI
- PR [#149](https://github.com/Mamoussa1966/free-chat-app/pull/149) was marked Ready for Review and squash-merged with the expected exact head `e7ff8f97aeab77cdcea46205aaf7501872fe45b7`.
- Merge commit: `324a077c150fa56c06486942bd3be512442b30fb`.
- Protected Production branch `gitops-v0.4-final` was read back at exactly that SHA.
- All four automatic post-merge Production workflows completed SUCCESS on that exact SHA: AI Council CI #47133768842; HOTFIX164.15 #47133768821; HOTFIX164.16 #47133768883; HOTFIX164.17 #47133768815.
- PR #149 had zero submitted reviews and zero inline review threads. It was merged under the owner's explicit authorization and the recorded OWNER-REVIEW-ONLY / independent-review-waived governance; no independent approval is claimed.
- The application code now contains the Turnstile component and sends the Supabase GoTrue `gotrue_meta_security.captcha_token` field for password sign-in, signup and password-recovery request. The token length bound is 2,048 characters, aligned to current Cloudflare documentation.

### Deployment and configuration status — do not overstate
- The Production GitHub branch push is the configured Streamlit Community Cloud deployment trigger. Code publication/trigger is confirmed by the Production branch SHA and successful post-merge workflows.
- The deployed Streamlit process has NOT been independently verified on this new SHA. The public Streamlit app could not be fetched through the available web channel, and a direct read-only HTTP attempt failed at DNS resolution in the current environment. No live runtime checkout SHA, PID, process start time or source-bundle fingerprint was captured. Do not label Streamlit runtime rollout PASS until an app-generated attestation is obtained.
- Production Streamlit Secret `SUPABASE_AUTH_CAPTCHA_SITE_KEY` has NOT been added/read back. Production Supabase Auth Turnstile provider Secret and Enable CAPTCHA toggle have NOT been changed/read back. These are dashboard settings and no connected no-cost write/read action for Streamlit Community Cloud app Secrets or Supabase Auth CAPTCHA settings is exposed in this session. Do not place the widget Secret in code, GitHub, Streamlit Secrets, CI or chat.
- Production CAPTCHA must remain OFF until the public Sitekey is saved in the Production Streamlit app Secrets and verified to render on the current Production hostname; then the matching Cloudflare Secret must be entered directly into Production Supabase Auth → Bot and Abuse Protection, Turnstile selected and CAPTCHA enabled. Validate existing-account password sign-in before declaring the rollout complete. Do not enable Supabase Auth CAPTCHA before the frontend Sitekey is available, because sign-in, signup and recovery would be rejected without a valid token.
- Cloudflare's initially created widget was recorded as intended for the Production hostname `free-chat-app-qmqyxzh2oe2n3qwcvqvpdh.streamlit.app`, but the widget's current allowlist, widget ID, Sitekey/Secret matching and Managed mode have not been independently read back in this continuation.

### Current G2 disposition
- HIBP Free-plan residual: OWNER-ACCEPTED, with the app-side k-anonymity checks retained.
- Turnstile application implementation: MERGED; pre-merge exact-head CI and all four post-merge CI workflows PASS.
- Production Auth enforcement and Streamlit Sitekey configuration: NOT YET ENABLED / NOT VERIFIED.
- Live Production runtime fingerprint and real hosted Auth CAPTCHA acceptance: NOT VERIFIED.
- **G2 = PARTIAL / NOT CLOSED. PUBLIC BETA = NO-GO / BLOCKED** pending Production configuration, runtime verification and a successful live password sign-in using a fresh Turnstile challenge.

### Safety and cost boundary
No paid tools or credit-consuming browser actions, provider inference, Workers AI inference, plan upgrade, billing change, Production database/RLS migration, Cloudflare token/permissions mutation or credential transfer occurred. Production CAPTCHA/Auth settings were deliberately left unchanged rather than risk locking out users before the Production frontend Sitekey is configured. No test or Production Secret was placed in GitHub or chat.


## OWNER-REPORTED PRODUCTION TURNSTILE DASHBOARD CONFIGURATION — 2026-12-03

The owner reports that both Production dashboard steps were completed and saved successfully:

1. Production Streamlit Community Cloud app Secrets now contains the public `SUPABASE_AUTH_CAPTCHA_SITE_KEY` value.
2. Production Supabase project `wzhsilufajemyqtednie` → Authentication → Bot and Abuse Protection is set to Cloudflare Turnstile, the matching widget Secret was entered directly in Supabase, **Enable CAPTCHA protection** was enabled, and the settings were saved.

Classify both dashboard actions as **OWNER-REPORTED / SAVED / NOT INDEPENDENTLY VERIFIED**. No raw Sitekey or Secret was provided in chat or committed. The connected Supabase project metadata read confirms `ACTIVE_HEALTHY`, but the available connector does not expose the hosted Auth CAPTCHA provider/toggle for readback. The production Streamlit URL could not be fetched by the current read-only verification environment; therefore runtime checkout SHA, widget rendering and loaded Sitekey are still UNVERIFIED.

### Required live acceptance before G2 closure
- Open the Production app on its exact allowed hostname and confirm that a Turnstile challenge is rendered on the Auth form.
- Complete a fresh challenge and successfully sign in with an existing account; verify the normal post-login session/redirect.
- Prove hosted Supabase Auth rejects missing, malformed/invalid, expired and replayed tokens, and accepts a fresh valid token for the relevant sign-in, signup and password-recovery request flows. Do not create a production test account or initiate a real password reset unless needed and explicitly controlled; prefer isolated test identities for negative-path probes.
- Capture a current runtime/source identity bound to Production HEAD `324a077c150fa56c06486942bd3be512442b30fb`.

**Disposition:** PR #149 remains MERGED; four post-merge workflows remain PASS; HIBP Free-plan residual is OWNER-ACCEPTED; Production Streamlit/Supabase dashboard configuration is OWNER-REPORTED / SAVED; runtime and hosted CAPTCHA behavior are UNVERIFIED. **G2 remains PARTIAL / NOT CLOSED. PUBLIC BETA remains NO-GO / BLOCKED.** Strict $0 and no-secrets-in-chat rules remain mandatory.


---

## OWNER CORRECTION — G7/G8 REMAIN ACCEPTED / PASS (2026-12-03)

This append-only correction resolves the conflicting G7/G8 disposition copied into the later live-revalidation note and Issue #79 comment #7386156873.

The repository owner has explicitly reaffirmed in the current continuation that **G7 and G8 are already closed** and must not be sent back through the same verification steps. This matches the prior owner-corrected gate decision in Issue #79 comment [#7373597686](https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-7373597686), which states:
- **G7 — Streamlit runtime acceptance: ACCEPTED / PASS**, retaining its documented process caveat.
- **G8 — HOTFIX164.30 targeted closure: ACCEPTED / PASS**.
- Do not reopen G3/G6/G7/G8 from stale copied rows or repeat successful read-only closure checks absent a material, evidenced regression.

The later sentence “G7/G8 — NOT PROVEN on this HEAD” in comment #7386156873 is superseded for gate disposition by this owner correction. Its historical existence is retained; this correction does not erase history or claim that new tests were run.

### Current gate matrix after owner correction

| Gate | Accepted status |
|---|---|
| G1 — SECURITY INVOKER / private dispatcher boundary | CLOSED / PASS |
| G2 — HIBP / hosted CAPTCHA acceptance | PARTIAL / OPEN |
| G3 — Hosted Auth posture | ACCEPTED / PASS WITH RECORDED RESIDUALS |
| G4 — Owner GitHub ↔ Supabase Auth ↔ Worker Admin identity | CLOSED / PASS |
| G5 — PostgREST / private schema / RLS isolation | CLOSED / PASS |
| G6 — Governance | CLOSED — OWNER-REVIEW-ONLY / INDEPENDENT REVIEW WAIVED BY OWNER |
| G7 — Streamlit runtime acceptance | ACCEPTED / PASS WITH RECORDED PROCESS CAVEAT |
| G8 — HOTFIX164.30 targeted closure | ACCEPTED / PASS |
| G9 — Cloudflare account / billing / Workers AI / Observability | OPEN / PARTIAL |

Therefore, **only G2 and G9 remain open** in the accepted gate matrix. G7/G8 are not current blockers and must not be included in future “remaining work” lists or repeated-test plans.

### Scope check against PR #149

The GitHub changed-file list for merged PR #149 contains only:
- `docs/AI_COUNCIL_G2_TURNSTILE_CLOSURE_2026-12-03.md`
- `supabase_auth.py`
- `supabase_streamlit_auth.py`
- `tests/test_supabase_captcha.py`
- `tests/test_supabase_streamlit_auth_captcha.py`

It does not change the HOTFIX164.30 closure workflow, its verifier, or its bridge runtime evidence artifacts. The exact-HEAD post-merge workflows already recorded for Production SHA `324a077c150fa56c06486942bd3be512442b30fb` remain SUCCESS; they were not rerun for this correction.

This is a documentation-only acceptance correction on the evidence branch. No Production source/configuration, deployment, Worker, traffic, database, Auth setting, secret, permission, billing, PR merge, or workflow dispatch was changed. No successful test was repeated. Strict $0 and no-secrets-in-chat rules remain in force.

---

## G2 LIVE AUTH REVALIDATION — 2026-12-03 (READ-ONLY)

Detailed evidence: [AI_COUNCIL_G2_LIVE_AUTH_REVALIDATION_2026-12-03.md](docs/AI_COUNCIL_G2_LIVE_AUTH_REVALIDATION_2026-12-03.md), evidence note commit fd6338fc0188bfae49a44ac836540cdb6c08f14f.

Direct read-only Supabase project metadata confirms both ai-council-storage-test (pidcepvwsezdrlhxqksg) and ai-council-storage-prod (wzhsilufajemyqtednie) are ACTIVE_HEALTHY.

For the test project's Auth logs over 2026-12-03T13:30:00Z–2026-12-03T17:04:00Z, a sanitized aggregate shows six POST password-grant requests rejected with HTTP 400 / captcha_failed. This is partial hosted negative-path evidence only; it does not distinguish missing, invalid, expired or replayed tokens, nor does it prove that a fresh valid Turnstile token is accepted. In the Production project, the same interval yielded no classifiable password-grant or CAPTCHA event, so a successful Production sign-in after the owner-reported setting save remains unobserved.

Static read-only source inspection confirms the merged app forwards one-use CAPTCHA metadata for sign-in/signup/recovery request and invalidates the token after each attempted Auth request. Deterministic CI/fake-transport tests are not a substitute for hosted browser acceptance. The owner-reported test and Production CAPTCHA dashboard saves remain OWNER-REPORTED / SAVED / NOT INDEPENDENTLY READ BACK. The owner-accepted native HIBP Free-plan residual remains explicitly bounded and is not represented as equivalent to hosted HIBP.

G2 = PARTIAL / OPEN. Remaining work is limited to the private isolated app's public Sitekey/allowed-hostname wiring and real hosted acceptance/rejection cases, then one normal Production sign-in with a fresh challenge. The available no-cost connectors cannot write/read Streamlit Cloud Secrets or hosted Auth CAPTCHA settings, and the public Streamlit hosts could not be fetched. No paid browser credits were used, no Auth requests or recovery emails were sent, and no secret was touched.

G7/G8 remain ACCEPTED / PASS and are frozen closed. Do not reopen or repeat them because of stale historical text; only a changed Production SHA or concrete independently evidenced regression may justify review. Only G2 and G9 remain open. This is an append-only evidence-branch update; no Production mutation occurred.
---

## OWNER CORRECTION — G2 TEST-APP SETUP ALREADY COMPLETED (2026-12-03)

Detailed correction: [AI_COUNCIL_G2_OWNER_SETUP_CORRECTION_2026-12-03.md](docs/AI_COUNCIL_G2_OWNER_SETUP_CORRECTION_2026-12-03.md), commit be642186ac677ae4ab29137b3faa62a77543a258.

The owner explicitly confirms in the current conversation that all previously listed isolated test setup steps are already complete: exact test hostname is allowlisted in the Turnstile widget; matching Sitekey/Secret pair exists; only the public Sitekey is saved as SUPABASE_AUTH_CAPTCHA_SITE_KEY in the private isolated Streamlit test app; matching Secret and Enable CAPTCHA are saved in isolated test Supabase Auth; and the app Sharing setting remains Only specific people can view this app. Classify these as OWNER-REPORTED / SAVED / NOT INDEPENDENTLY READ BACK, but do not ask the owner to repeat these steps and do not list them as remaining G2 tasks. This correction supersedes older TODO instructions asking for the same setup.

Remaining G2 tasks are acceptance evidence only: render a real fresh Turnstile challenge on the isolated app; prove hosted Auth acceptance of a fresh valid token and rejection of missing/invalid/expired/replayed tokens across test sign-in/signup/recovery; then capture one successful Production password sign-in after the owner-reported Production setup, using a fresh challenge and sanitized outcome only.

Fresh read-only aggregate logs for 2026-12-02T17:41:52Z–2026-12-03T17:41:52Z: test project password-grant 200 responses numbered 115 at 10:00 UTC, 6 at 11:00 UTC, 22 at 12:00 UTC; six password-grant HTTP 400 captcha_failed responses at 14:00 UTC. Earlier successes cannot be attributed to the final widget/app setup or a fresh valid token, so they are not hosted CAPTCHA acceptance proof. Production showed a refresh_token 200 and PKCE 200 but no classified post-save password-grant or CAPTCHA event; these are not sign-in acceptance proof. Queries selected aggregate fields only and no sensitive values.

Strict $0 remains in force. No paid browser credits were used. The current connected tools cannot operate the authenticated Streamlit Secrets/hosted Auth dashboards or solve Turnstile; no fake token, bypass or speculative Auth request is permitted. If no free authorized challenge-execution path is available, report this exact blocker instead of repeating setup instructions.

G7/G8 remain ACCEPTED / PASS and frozen closed. Only G2 and G9 remain open. No Production changes or successful CI/test reruns occurred.
---

## G2 LOG HOST CORRECTION — HISTORICAL PILOT TRAFFIC IS NOT CURRENT PRIVATE TEST APP PROOF (2026-12-03)

New detail appended to [G2 owner setup correction](docs/AI_COUNCIL_G2_OWNER_SETUP_CORRECTION_2026-12-03.md), commit 7dff3d27ab495d609837c9a3d05b3b3b26164d65.

A sanitized aggregate grouped old test-project Auth logs by Referer hostname. The previously reported 10:00–12:00 UTC password-grant HTTP 200 requests and 14:00 UTC six captcha_failed requests all came from ai-council-supabase-pilot-test.streamlit.app. The separately recorded isolated private test app hostname is free-chat-app-9nu2lshqohmun5cuxenr2c.streamlit.app (Issue #79 #7381563096). Its privacy/redirect-isolation owner-save commits are timestamped 14:46:46Z and 14:46:52Z (commits 135b2a28ddab93181752f2eaab22984a5936f78b and d6522c4b3c49a89d45294ec0f276562f26d4185a). Thus earlier logs predate the documented private test app setup and are from a different hostname; neither the successes nor failures count as current private-app hosted acceptance evidence.

Do not attribute those old records to the configured private test app. Do not repeat completed setup instructions. G2 remains open only for fresh hosted acceptance evidence bound to the already configured current private test app and then a normal Production fresh-challenge sign-in. Strict $0: no paid browser automation or credits. No Auth request or Production change was made.

---

## G2 AUTH LOG REVALIDATION — 2026-12-03 17:50 UTC (READ-ONLY; PRIVATE HOST STILL UNOBSERVED)

Detailed evidence: [AI_COUNCIL_G2_LIVE_AUTH_REVALIDATION_2026-12-03T1750Z.md](docs/AI_COUNCIL_G2_LIVE_AUTH_REVALIDATION_2026-12-03T1750Z.md), commit 60adc71a866b8b82ab5ef23d08e2dbde536e8cca.

Exact read-only 24-hour log window: 2026-12-02T17:50:04.335Z through 2026-12-03T17:50:04.335Z. Both test and Production Supabase projects returned ACTIVE_HEALTHY.

- Test project: all classified password-grant events still belong to the old pilot host `ai-council-supabase-pilot-test.streamlit.app`: HTTP 200 at 10:00 UTC (115), 11:00 UTC (6), and 12:00 UTC (22); HTTP 400 / `captcha_failed` at 14:00 UTC (6). **Zero classified Auth events came from the current private test host** `free-chat-app-9nu2lshqohmun5cuxenr2c.streamlit.app`. Old-pilot traffic is not evidence for the current app.
- Production host `free-chat-app-qmqyxzh2oe2n3qwcvqvpdh.streamlit.app`: one `refresh_token` HTTP 200 at 11:00 UTC, one `pkce` HTTP 200 at 12:00 UTC, and one `refresh_token` HTTP 200 at 13:00 UTC. No classifiable password-grant or CAPTCHA event. These session events do not prove a Production password sign-in after the owner-reported CAPTCHA save.
- Query returned only timestamp-hour, host, component, method, grant_type, status, error_code and grouped counts. No user identifiers, email, IP, request body, token, Sitekey or Secret was selected.

The exact Production HEAD remains `324a077c150fa56c06486942bd3be512442b30fb`; the four recorded post-merge workflows remain SUCCESS and were not rerun. Public retrieval of both Streamlit URLs remains inaccessible via the available web channel. Connected Supabase tools cannot read Streamlit Secrets or hosted Auth CAPTCHA settings and no free authenticated Turnstile browser is exposed. No Auth request, signup, recovery email, Production mutation, deployment, paid browser/credit use or CI rerun occurred.

Current official provider constraints are documented in the detail note: Supabase CAPTCHA applies to sign-in/sign-up/password reset; Cloudflare tokens are single-use and expire after 300 seconds, with replay detection eventually consistent (Cloudflare targets at least 99% rejection for repeat validations received five seconds or more after initial success). Replay probes must be sequential and delayed at least five seconds.

**Disposition unchanged: G2 PARTIAL/OPEN.** Owner-reported setup remains complete and must not be repeated. Remaining work is real fresh-token acceptance on the exact private test host; controlled isolated negative-path proof (missing/invalid/expired/replayed); then one normal Production password sign-in with a fresh challenge. HIBP Free-plan residual remains OWNER-ACCEPTED. G7/G8 remain ACCEPTED/PASS and frozen closed. Only G2 and G9 remain open; Public Beta remains NO-GO.


---

## G2 continuation checkpoint — 2026-12-03 18:00 UTC (READ-ONLY; STILL OPEN)

- Detailed evidence-only note: [AI_COUNCIL_G2_LIVE_AUTH_REVALIDATION_2026-12-03T1800Z.md](docs/AI_COUNCIL_G2_LIVE_AUTH_REVALIDATION_2026-12-03T1800Z.md), commit `506edf601699c00822eb615ed3f7dbd5735005e5`.
- Direct project metadata: test `pidcepvwsezdrlhxqksg` and Production `wzhsilufajemyqtednie` both `ACTIVE_HEALTHY`, PostgreSQL 17.11.0.003.
- Fresh read-only unified-log counts returned zero rows in both projects for 17:50:04Z–17:58:30Z and 17:58:30Z–18:00:30Z. No new Auth evidence was produced; zero logs is not a CAPTCHA pass.
- Static read-only review of Production source confirms the Turnstile UI/token lifecycle and `gotrue_meta_security.captcha_token` on password sign-in, signup and recovery request. This is implementation evidence only, not live hosted acceptance.
- Exact Production commit recorded by the latest authoritative continuation remains `324a077c150fa56c06486942bd3be512442b30fb`; its four recorded post-merge push workflows remain SUCCESS (#47133768821, #47133768842, #47133768883, #47133768815). No tests/workflows were rerun. This checkpoint did not claim a fresh branch-ref SHA read.
- Owner-reported isolated test-app and Production settings remain saved but not independently read back. Do not repeat setup instructions.
- Remaining G2 evidence: fresh valid-token hosted acceptance on exact private test hostname; controlled isolated missing/invalid/expired/replayed negative cases on the agreed Auth flows; then one normal Production password sign-in with a fresh challenge. Existing older-pilot events are not evidence for the current private app.
- The connected free Supabase/GitHub tools cannot operate authenticated Streamlit or complete a real Turnstile challenge; the available authenticated browser automation would violate the $0/no-paid-credit boundary. No Auth request, signup, recovery email, screenshot, secret/token access, Production mutation, deploy or paid action occurred.
- **G2 remains PARTIAL / OPEN.** Native HIBP Free-plan limitation remains owner-accepted as a bounded residual. G7/G8 remain ACCEPTED / PASS and frozen closed. Only G2 and G9 remain open; Public Beta remains NO-GO / BLOCKED.


---

## G2 test-app Auth gate observation — 2026-12-03 (owner-supplied runtime page)

- Detail: [AI_COUNCIL_G2_TEST_APP_AUTH_GATE_OBSERVATION_2026-12-03.md](docs/AI_COUNCIL_G2_TEST_APP_AUTH_GATE_OBSERVATION_2026-12-03.md), evidence commit `c906595de347b4280dfe0c7382643659faaf5930`.
- The owner-supplied isolated test-app page rendered the normal AI Council UI at runtime checkout SHA `e7ff8f97aeab77cdcea46205aaf7501872fe45b7` (process start 2026-12-03 20:38:13 AST / 17:38:13 UTC) but showed no login/sign-up/recovery form, no Turnstile status/challenge and no authenticated account/logout control.
- Read-only source inspection confirms the Auth gate is opt-in: it requires `SUPABASE_AUTH_ENABLED` to be one of `1/true/yes/on`, plus `SUPABASE_URL` and `SUPABASE_PUBLISHABLE_KEY`. An unauthenticated enabled app renders the login page and Turnstile; a disabled gate permits the normal council page to load.
- This strongly suggests the isolated app is not loading the expected Auth-gate configuration (likely `SUPABASE_AUTH_ENABLED` absent/false), but the app Secrets are not visible to connected tools. This is not an independent readback and no secret value was read.
- Next owner-side check is only the test app's Streamlit Secrets: verify `SUPABASE_AUTH_ENABLED = "true"` and confirm the already-present `SUPABASE_URL` / `SUPABASE_PUBLISHABLE_KEY` point to test project `pidcepvwsezdrlhxqksg`. Do not post key/secret values; preserve all existing secrets; do not touch Production. Do not repeat the already owner-reported Turnstile widget/Sitekey/Secret/privacy setup.
- No Auth request, signup, recovery email, sign-in, Production mutation, CI rerun, deployment, paid action or provider API call occurred.
- **G2 remains PARTIAL / OPEN.** This likely configuration gate must be resolved in the isolated test app before a live Turnstile challenge can be accepted. G7/G8 remain ACCEPTED / PASS and frozen closed; G9 remains OPEN / PARTIAL; Public Beta remains NO-GO / BLOCKED.


---

## G2 test-app missing Supabase URL/key — verified test-project values (2026-12-03)

- Detail evidence: [AI_COUNCIL_G2_TEST_APP_SUPABASE_CONFIG_VALUES_2026-12-03.md](docs/AI_COUNCIL_G2_TEST_APP_SUPABASE_CONFIG_VALUES_2026-12-03.md), commit `be91f1b11cb3f1dba85c29d5592f0d18a941098c`.
- Fresh read-only Supabase metadata confirms isolated test project `ai-council-storage-test` / `pidcepvwsezdrlhxqksg` is `ACTIVE_HEALTHY`; exact project URL is `https://pidcepvwsezdrlhxqksg.supabase.co`.
- Supabase key inventory contains an enabled modern `publishable` key (`sb_publishable_...`) and a legacy `anon` key. The modern publishable key was selected for `SUPABASE_PUBLISHABLE_KEY`; the key value is omitted from Git evidence.
- Production source `supabase_streamlit_auth.py:get_supabase_config()` reads exact Secret names `SUPABASE_URL`, `SUPABASE_PUBLISHABLE_KEY`, `SUPABASE_AUTH_ENABLED`. The live error means the enable flag is being read but URL and/or publishable key is missing/empty/misnamed.
- Owner instruction is to add/update only those exact three values in the isolated test app's Streamlit Secrets, using the verified test URL, the returned modern public publishable key, and `"true"`; preserve other secrets and never use a service-role/secret key or Production key.
- No Streamlit Secret was accessed/changed by the assistant; no Auth request, sign-in, signup, recovery email, Production mutation, deployment, CI rerun, paid action or provider call occurred.
- **G2 remains PARTIAL / OPEN** until the test app renders the Auth/Turnstile form and hosted acceptance/negative tests pass, then a normal Production fresh-challenge sign-in is recorded. G7/G8 remain ACCEPTED/PASS and frozen closed; G9 remains OPEN/PARTIAL; Public Beta remains NO-GO/BLOCKED.


---

## G2 isolated test-app Auth form visible — owner-supplied page text (2026-12-03)

- Detail evidence: [AI_COUNCIL_G2_TEST_APP_AUTH_FORM_VISIBLE_2026-12-03.md](docs/AI_COUNCIL_G2_TEST_APP_AUTH_FORM_VISIBLE_2026-12-03.md), commit `5e5a4024c4cd4b01f6e355d14729fbb1ed64912a`.
- The owner now reports the isolated test app displays the Supabase Auth entry heading, sign-in/signup tabs, email/password and recovery-request fields, and the Turnstile loading message. This is a positive change from the prior normal Council UI with no Auth gate and is consistent with the test Auth settings now being read by the app, though Streamlit Secrets were not independently read.
- The widget status remains "جارٍ تحميل التحقق الأمني…" and the supplied text does not show a rendered/completed challenge or hosted Auth result. Do not submit credentials while the widget remains loading. First confirm the actual challenge appears.
- The `SUPABASE_SESSION_ENCRYPTION_KEY` warning is separate: app text says current-session login remains available; that key concerns encrypted session persistence across new connections, not CAPTCHA, and is not a prerequisite for G2. Do not change it as part of this CAPTCHA step.
- No credentials entered, no challenge token obtained/submitted, no Auth request, signup, recovery email, Production secret/config change, deploy, CI rerun, or paid action occurred.
- **G2 remains PARTIAL / OPEN.** Next: rendered Turnstile challenge, controlled isolated hosted valid-token acceptance and negative cases; then one normal Production password sign-in with fresh challenge. HIBP native Free residual remains owner-accepted. G7/G8 remain ACCEPTED/PASS and frozen closed; G9 remains OPEN/PARTIAL; Public Beta remains NO-GO/BLOCKED.


---

## G2 diagnostics continuation — PR #150 CI PASS (2026-12-03 18:38 UTC)

- User authorized a diagnostics-only Draft PR; no merge, production deploy, Supabase/Cloudflare setting change, or secret access was authorized or performed.
- Current protected Production branch `gitops-v0.4-final` was re-read directly and remains at `324a077c150fa56c06486942bd3be512442b30fb`.
- Draft PR [#150 — sanitized Turnstile failure reason](https://github.com/Mamoussa1966/free-chat-app/pull/150) is OPEN / DRAFT / UNMERGED, based exactly on Production HEAD `324a077c150fa56c06486942bd3be512442b30fb`, head `cc55c79536f7744d4da1012dd762008a58285e94`.
- The isolated diagnostic changes distinguish invalid Sitekey formatting, missing component root, component mount failure, Cloudflare script-load failure, unavailable Turnstile API, widget render failure, and Cloudflare `error-callback(errorCode)`. Only sanitized numeric error codes are surfaced; no token, Sitekey, Secret, credentials, or browser error detail is logged. Fail-closed Auth behavior is preserved.
- Targeted tests were included in the exact-head full CI run [#47175802944](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47175802944): **SUCCESS**; full suite **1,194 passed, 3 skipped**. Release candidate ZIP passed integrity validation; detached checksum sidecar verified. Artifact [#15761600523](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47175802944/artifacts/15761600523), SHA-256 `1e429e38b5dc48d022868317cf90be6e7bb620c6753d320dc24cae79f23b3a59`. CI attestation reports `live_deployment_closure_proven=false`, correctly distinguishing source/tests from hosted acceptance.
- The PR has no submitted reviews or review threads. It remains a Draft and is not merged. Its own CI pass does not authorize merge/deployment.
- Cloudflare's official client-side error callback provides the error code and supports a truthy return to indicate handled errors; the documented codes include `110100` invalid Sitekey, `110110` Sitekey not found, `110200` unauthorized hostname, `200500` iframe load failure. Sources: https://developers.cloudflare.com/turnstile/troubleshooting/client-side-errors/ and https://developers.cloudflare.com/turnstile/troubleshooting/client-side-errors/error-codes/.
- **Hosted acceptance remains unproven:** the diagnostics branch is not yet running on the isolated private Streamlit test app. The last owner-supplied test-app observation reported the Turnstile loading/initialization error on the pre-diagnostics runtime. No current private-app browser challenge, valid-token Auth acceptance, missing/invalid/expired/replay denial, or post-save Production password sign-in is evidenced.
- Therefore **G2 = PARTIAL / OPEN; G9 = OPEN / PARTIAL; PUBLIC BETA = NO-GO / BLOCKED**. No successful Production Auth sign-in is inferred from refresh-token/PKCE log events. Do not repeat successful CI or completed test-app setup; do not request any key/secret/token in chat.
- Next controlled acceptance step: deploy/point only the already-private isolated Streamlit test app to the diagnostics branch, keeping its existing private visibility and test Supabase binding; verify the actual rendered challenge and read only the sanitized status/code. This is a test-app runtime action, not Production. Do not change Production until isolated hosted positive/negative acceptance is complete and a separate Production configuration/verification action is specifically authorized.


---

## G2 isolated test-app diagnostic branch update — 2026-12-03 18:44 UTC

- The existing isolated private Streamlit test app was previously observed at runtime SHA `e7ff8f97aeab77cdcea46205aaf7501872fe45b7`, matching its source branch `security/g2-turnstile-captcha`.
- To avoid asking the owner to change app settings or secrets, the sanitized diagnostic implementation from PR #150 was copied to the already-used isolated test branch `security/g2-turnstile-captcha` by one source-file update. New branch commit: `a5c3fa1f30c893b4a9f7863191c25dfbe226e3dc`; `supabase_streamlit_auth.py` blob exactly matches PR #150 diagnostic source `30f61aa8e9dde7ff67ca5e72ac2885648a1fbca1`.
- This changes only the isolated test branch. Production `gitops-v0.4-final` was re-read after the update and remains exactly `324a077c150fa56c06486942bd3be512442b30fb`, protected and unchanged. No Streamlit Secrets, app privacy, Supabase Auth settings, Cloudflare widget settings, billing, permissions, or production files were changed.
- The test branch push automatically triggered AI Council CI run [#47177139418](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47177139418); result was still IN_PROGRESS at this checkpoint. The exact same diagnostic source already passed full CI on PR head `cc55c79536f7744d4da1012dd762008a58285e94` in run #47175802944 (**1,194 passed, 3 skipped**).
- **Deployment/runtime status is not independently read back:** the test app is expected to auto-redeploy because its observed runtime previously matched this branch, but no authenticated free app-runtime read is available. Do not claim the diagnostics are live until a user opens the private test app and sees the new sanitized diagnostic text or challenge.
- G2 remains PARTIAL/OPEN pending actual isolated-host challenge rendering and hosted positive/negative Auth proof; then one normal Production password sign-in with a fresh challenge. No login/signup/recovery request was submitted by this update. G9 remains OPEN/PARTIAL; Public Beta remains NO-GO.


---

## G2 test-branch CI compatibility correction — 2026-12-03 18:45 UTC

- The first automatic push CI on the test branch diagnostic source, run [#47177139418](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47177139418), failed with one stale test expectation: the older test-branch test still expected `configuration_error`, while the new validated state is `sitekey_invalid`. The run reported 1,188 passed, 1 failed, 3 skipped. No application/runtime/Auth test failed.
- Corrective action: copied the updated diagnostic test file from the already green PR #150 branch into the isolated test branch. New test-branch head is `d9c59f9810e82520f6bfd6f85273836b03ea6ff6`; its test file blob exactly matches the PR #150 tested file `067068a7f3afedf3236711453fb8c4f561871675`.
- The follow-up automatic AI Council CI run [#47177315478](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47177315478) was IN_PROGRESS at this checkpoint; do not call it PASS until GitHub reports completion.
- The original PR #150 diagnostic head remains CI PASS: run #47175802944, 1,194 passed / 3 skipped. No manual rerun was issued.
- Production remains protected and unchanged at `324a077c150fa56c06486942bd3be512442b30fb`. Only the unprotected isolated test branch was updated; no secrets, Auth/Cloudflare settings, app privacy, permissions, billing, or Production data changed.
- Hosted test-app runtime identity is still not independently readable. No real challenge or Auth request was submitted. G2 remains PARTIAL/OPEN until actual private-host challenge + hosted positive/negative Auth evidence and one Production password sign-in with a fresh challenge. G9 remains OPEN/PARTIAL; Public Beta remains NO-GO.


---

## G2 isolated test-branch exact-head CI PASS — 2026-12-03 18:46 UTC

- The follow-up isolated test-branch run [#47177315478](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47177315478) completed **SUCCESS** on exact head `d9c59f9810e82520f6bfd6f85273836b03ea6ff6`.
- Full regression: **1,194 passed, 3 skipped**. Candidate ZIP inspection passed; detached SHA-256 sidecar verified; attestation identifies the exact test-branch commit and records `live_deployment_closure_proven=false`.
- Artifact [#15759529927](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47177315478/artifacts/15759529927), SHA-256 `0c23539262d3a23ded487ec749778e0de5554c221bc99575faf0c44e8fac1b6a`.
- Isolated test branch head remains `d9c59f9810e82520f6bfd6f85273836b03ea6ff6`; it contains the diagnostic app source and the matching updated test file. PR #150 remains OPEN / DRAFT / UNMERGED.
- Protected Production branch was re-read after the test-branch changes and remains exactly `324a077c150fa56c06486942bd3be512442b30fb`. No Production change, merge, Auth/Cloudflare setting mutation, secret access, app privacy change, permission or billing change occurred.
- CI and package closure are now green for both the diagnostic PR branch (#47175802944) and isolated app branch (#47177315478), each 1,194 passed / 3 skipped. The earlier branch CI failure #47177139418 was the stale assertion corrected in commit `d9c59f9...`; it is superseded by the follow-up successful exact-head run.
- **Still not independently established:** current private Streamlit runtime has loaded the updated test-branch commit; the real Turnstile challenge renders; hosted Auth accepts a fresh token and rejects missing/invalid/expired/replayed tokens; and Production completes one normal fresh-challenge password sign-in. These are runtime/provider acceptance facts, not inferable from CI.
- **G2 remains PARTIAL / OPEN. G9 remains OPEN / PARTIAL. PUBLIC BETA remains NO-GO / BLOCKED.** The one remaining immediate owner check is to open the same private test-app URL and report only the visible Turnstile result (actual challenge, or the new sanitized diagnostic/code); no screenshot, password, token, or secret is needed.


---

## G2 hosted test-app positive sign-in observed — 2026-12-04 (owner-reported)

- The owner reports opening the existing isolated Streamlit test deployment `https://free-chat-app-9nu2lshqohmun5cuxenr2c.streamlit.app/`, completing the Cloudflare Turnstile challenge, submitting sign-in with an existing account, and reaching the authenticated AI Council settings and conversation UI. The supplied page displays an authenticated account label, the settings panel, the conversation workspace, and session/conversation identifiers. No password, CAPTCHA token, Sitekey, Secret, or other credential is recorded here.
- The supplied runtime panel reports checkout SHA `d9c59f9810e82520f6bfd6f85273836b03ea6ff6`, source `git_rev_parse_HEAD`, and `Runtime Match=True` for the app's frozen provider identity. This is owner-supplied runtime evidence, not an independent Streamlit runtime readback.
- GitHub independently reports exact-head push CI run [#47177315478](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47177315478) completed SUCCESS on `d9c59f9810e82520f6bfd6f85273836b03ea6ff6`; full suite 1,194 passed / 3 skipped; release ZIP and detached SHA-256 verification passed. This CI result was already recorded and was not rerun.
- PR [#150](https://github.com/Mamoussa1966/free-chat-app/pull/150) remains OPEN / DRAFT / UNMERGED; review list currently returns no submitted reviews. Its diagnostics have not been merged to Production. No code, Streamlit settings, Secrets, Supabase Auth settings, Cloudflare widget settings, privacy, permissions, billing, or Production data were changed in this continuation.
- Production pointer in the latest prior acceptance checkpoint is `324a077c150fa56c06486942bd3be512442b30fb`. This turn's combined-status query returned no status rows, so no fresh Production CI conclusion or current branch-ref SHA is asserted here.
- **G2 status: PARTIAL / OPEN — positive hosted test-app sign-in is now owner-reported, but not full G2 closure.** Still required: controlled hosted Auth denials for missing, malformed/invalid, expired, and replayed tokens against the isolated test project; and one normal Production password sign-in with a fresh Turnstile challenge after confirming the Production configuration. The negative cases must not risk the owner's account or Production data. Do not create an account, send recovery email, alter passwords, or use a paid browser tool. A safe isolated test identity and a supported no-cost method are prerequisites for the negative cases.
- G9 remains OPEN / PARTIAL; PUBLIC BETA remains NO-GO / BLOCKED. Preserve the strict $0 policy and fail-closed behavior.


## G2 Supabase Auth log correlation — 2026-12-04 (read-only; hostname mismatch)

- Read-only Supabase project inventory confirms only the known projects are present: Test `pidcepvwsezdrlhxqksg` (`ai-council-storage-test`, ACTIVE_HEALTHY) and Production `wzhsilufajemyqtednie` (`ai-council-storage-prod`, ACTIVE_HEALTHY).
- Test-project Auth log aggregation for 2026-12-03 09:00 UTC through 2026-12-04 09:00 UTC shows `/token` and `/user` HTTP 200 events, plus `/logout` HTTP 204 and `/token` HTTP 400 events, but **all identifiable request referers are `https://ai-council-supabase-pilot-test.streamlit.app/`**. No request referer for the current isolated app hostname `free-chat-app-9nu2lshqohmun5cuxenr2c.streamlit.app` appears in this aggregation.
- Production-project Auth log aggregation for the same window shows requests from the Production app hostname `https://free-chat-app-qmqyxzh2oe2n3qwcvqvpdh.streamlit.app`; no request from the isolated test hostname appears.
- A successful password login and subsequent `/user` verification (HTTP 200) were visible in Test-project logs at 2026-12-04 08:55:47–08:55:48 UTC, but their referer is the separate pilot-test app. These events **must not be attributed to the owner's current isolated test-app session** without correlation. No email, user ID, IP, token, or credential is copied into this record.
- The owner-supplied current test-app page still reports account UI and runtime commit `d9c59f9810e82520f6bfd6f85273836b03ea6ff6`; that remains owner-reported UI evidence. The discrepancy between the page and Auth log referer is unresolved. No Streamlit Secrets were read, no app settings were changed, and no Auth request was generated by this investigation.
- **G2 remains PARTIAL / OPEN.** Do not claim hosted Auth acceptance for the current isolated app until a fresh Auth request from that exact hostname is correlated to the Test project and a successful challenge/token is shown to have been accepted. Next safe action is to verify the isolated app's non-secret project binding (project ref/hostname only) and correlate a single owner-initiated test-app sign-in with Test-project logs; do not disclose or request any key, password, CAPTCHA token, or Secret. Negative token tests and one fresh-challenge Production sign-in remain outstanding. G9 OPEN/PARTIAL; PUBLIC BETA NO-GO/BLOCKED.


## G2 isolated test-app Supabase URL binding — owner-confirmed (2026-12-04)

- The owner inspected the existing Streamlit Secrets for isolated app `free-chat-app-9nu2lshqohmun5cuxenr2c.streamlit.app` and supplied the `SUPABASE_URL` project hostname. It exactly matches the dedicated Test project `pidcepvwsezdrlhxqksg` (`ai-council-storage-test`, previously read-only verified ACTIVE_HEALTHY): `https://pidcepvwsezdrlhxqksg.supabase.co`.
- The owner also confirmed the `SUPABASE_PUBLISHABLE_KEY` entry is present and uses the modern `sb_publishable_` key format. The key value is intentionally excluded from this record; no service-role/secret key was requested or used.
- This closes the narrow non-secret URL/project-ref check and is owner-supplied evidence, not an independent read of Streamlit Secrets. It does not yet correlate a live Auth event from the current app hostname.
- GitHub re-read: Production branch `gitops-v0.4-final` remains at `324a077c150fa56c06486942bd3be512442b30fb`. PR #150 remains OPEN / DRAFT / UNMERGED, head `cc55c79536f7744d4da1012dd762008a58285e94`, with no submitted reviews. Existing isolated test-head CI #47177315478 remains SUCCESS; it was not rerun.
- No Secret was changed, no Auth request was generated by this verification, no production or Cloudflare/Supabase setting was changed, and no merge, deployment, paid action, or provider call occurred.
- **G2 remains PARTIAL / OPEN.** Next: one owner-initiated sign-in from the exact isolated test hostname, followed by read-only Test-project Auth-log correlation showing that hostname and successful `/token` + `/user` events. Then safe isolated negative-token cases (missing, invalid/malformed, expired, replayed) and one normal Production fresh-challenge sign-in remain outstanding. G9 remains OPEN / PARTIAL; Public Beta remains NO-GO / BLOCKED.


## G2 test-app refresh observation — existing authenticated UI retained (owner-reported; 2026-12-04)

- After the owner confirmed the isolated test app's `SUPABASE_URL` points to the Test project and the publishable-key setting is present, the owner refreshed the current test-app page. The normal authenticated AI Council interface remained visible after refresh.
- This establishes only that the existing browser/app session continued to render after a page refresh. It does **not** establish a new password sign-in, a fresh Turnstile challenge, or a new Auth request; a persisted Streamlit/Supabase session can survive refresh.
- A fresh read-only query of Test-project `auth_logs` still returns the latest successful `/token` and `/user` events from `ai-council-supabase-pilot-test.streamlit.app`, not the current isolated hostname `free-chat-app-9nu2lshqohmun5cuxenr2c.streamlit.app`. No correlated Auth event from the current hostname is established by the refresh observation.
- No sign-out button was visible/reported by the owner, and no logout was attempted. No credentials, tokens, or secrets were requested or recorded. No Auth request, setting change, deployment, production mutation, merge, billing change, or paid action occurred.
- **G2 remains PARTIAL / OPEN.** To produce a fresh isolated Auth event without needing a logout control, the next safe owner-side check is a new private/incognito browser session opened directly to the isolated test-app URL, then one normal sign-in after the Turnstile challenge appears. Do not use Production for this step. G9 remains OPEN / PARTIAL; Public Beta remains NO-GO / BLOCKED.


---

## G2 isolated test-app Incognito access denial — 2026-12-04 (owner-reported)

- The owner confirmed that, after opening the isolated test deployment URL in a fresh Chrome Incognito/private session and completing Streamlit Community Cloud's email-verification step, Streamlit displayed **“You do not have access to this app or it does not exist”** and identified the signed-in Streamlit account as `eng.electroplating@gmail.com`.
- This is an access-control failure at the Streamlit Community Cloud hosting layer, before the application UI/runtime is loaded. This attempt therefore generated no evidence of a Turnstile challenge, Supabase Auth request, CAPTCHA acceptance/rejection, or G2 hosted behavior. It must not be classified as a Supabase/Cloudflare failure or as a successful G2 test.
- The preceding owner-reported authenticated app view/runtime SHA `d9c59f9810e82520f6bfd6f85273836b03ea6ff6` remains historical owner-supplied evidence; it does not override the current Incognito access denial. No independent Streamlit runtime readback is available.
- Likely hosting-layer items for the app owner to inspect, without changing them blindly: the private-app viewer allowlist must include the intended Streamlit account, and the app's source-control binding must remain associated with the intended GitHub owner `mamoussa1966`. The owner previously reported saving the app as “Only specific people can view this app”; that setting alone does not prove this email is on the allowlist.
- No sign-out, account switch, new OTP request, password/recovery action, app visibility change, allowlist edit, source-control rebinding, Secret access/change, Supabase/Cloudflare setting change, Production mutation, merge, deployment, billing change, paid browser action, or provider API call was performed. The transient verification code disclosed in chat is deliberately excluded from this ledger and must never be repeated or reused.
- **G2 remains PARTIAL / OPEN.** The immediate blocker is restoring authorized access to the isolated private Streamlit test app through its owner-controlled sharing/source-control settings. Only after the app loads in the intended account can the controlled test-host challenge and Auth-log correlation continue. Negative-token tests and the separately authorized normal Production sign-in remain outstanding. G9 remains OPEN / PARTIAL; PUBLIC BETA remains NO-GO / BLOCKED. Preserve the $0-only policy.


## G2 isolated test-app Streamlit allowlist updated — 2026-12-04 (owner-reported)

- The owner reports that `eng.electroplating@gmail.com` has now been added to the viewer allowlist for the isolated test deployment `free-chat-app` on branch `security/g2-turnstile-captcha`.
- This is an owner-reported change to the test app's Streamlit sharing permission only. It is not an independent Streamlit settings readback. No Production app sharing/access setting was changed or reported changed.
- The prior Incognito denial was at the Streamlit hosting layer, before app runtime. The allowlist update is intended to remove that access blocker; it does not itself prove that the app now loads, that Turnstile renders, or that Supabase accepts a CAPTCHA-backed Auth request.
- Next safe acceptance step: retry the isolated test hostname in a fresh Incognito session using the authorized account, then perform one ordinary sign-in only if the app loads and a fresh Turnstile challenge is displayed. Correlate that event read-only against the dedicated Test project's Auth logs.
- No secrets, OTPs, passwords, CAPTCHA tokens, or credentials are recorded. No Supabase/Cloudflare configuration, Production setting, source-control binding, deployment, merge, billing, paid action, or provider API call was changed or performed as part of this report.
- **G2 remains PARTIAL / OPEN** pending current-hostname Auth correlation, controlled isolated negative-token cases, and the separately authorized normal Production fresh-challenge sign-in. G9 remains OPEN / PARTIAL; PUBLIC BETA remains NO-GO / BLOCKED. The $0-only policy remains in force.


## G2 isolated test-app Turnstile client error 600010 — 2026-12-04 (owner-reported)

- After the owner reported adding the authorized Streamlit account to the isolated test app's viewer allowlist, the owner reported that the test app displayed Cloudflare Turnstile client error `600010`.
- Cloudflare's current client-side error reference groups this under `600*`, a generic challenge failure with retry permitted; the trailing digits are internal and do not identify a specific root cause. This is not evidence by itself of an invalid sitekey, unauthorized hostname, Supabase CAPTCHA rejection, or an incorrect Secret.
- The owner was instructed to refresh the isolated test app once and retry one fresh Turnstile challenge. If it recurs, investigate browser compatibility/JavaScript/extensions, VPN or proxy interference, and network path in a controlled sequence. No configuration changes are authorized by this observation.
- No Turnstile token, Secret, password, OTP, or credential is recorded. No Supabase/Cloudflare configuration, Production setting, deployment, merge, billing, paid action, or provider API call was changed or performed.
- **G2 remains PARTIAL / OPEN**: current-hostname Auth correlation, controlled isolated negative-token cases, and the separately authorized normal Production fresh-challenge sign-in remain outstanding. G9 remains OPEN / PARTIAL; PUBLIC BETA remains NO-GO / BLOCKED. $0-only policy preserved.


## G2 post-Turnstile test-app sign-in UI and Auth-log correlation — 2026-12-04

- Owner supplied the isolated test-app UI after reporting that Turnstile displayed its successful-verification message and the subsequent authentication flow was submitted. The rendered AI Council page shows account `eng.electroplating@gmail.com`, the test runtime checkout `d9c59f9810e82520f6bfd6f85273836b03ea6ff6`, source `git_rev_parse_HEAD`, and `Runtime Match=True`. It also shows zero configured provider credentials and zero eligible free API agents, consistent with the $0-only no-paid-fallback policy.
- This is useful owner-provided UI/runtime evidence that the app page rendered in the authenticated account context. It is not, by itself, independent proof that the fresh sign-in request originated from the current isolated hostname.
- Read-only Test-project log query for 2026-12-04 09:40–10:10 UTC returned successful password `POST /token` (HTTP 200), `GET /user` (HTTP 200), and login audit event for the same account at 09:59:02–09:59:03 UTC, but their referer is `https://ai-council-supabase-pilot-test.streamlit.app/`, not the current isolated test hostname `https://free-chat-app-9nu2lshqohmun5cuxenr2c.streamlit.app/`. A second read-only filter for the current isolated hostname returned no matching rows in that window. The successful pilot-app events therefore cannot be attributed to this isolated test-app attempt.
- No credentials, OTPs, CAPTCHA tokens, Sitekeys, Secrets, or IP addresses are recorded in this acceptance entry. No app settings, Supabase/Cloudflare configuration, Production deployment, branch merge, billing, paid action, or provider API call was changed or performed. No CI rerun was performed.
- **G2 remains PARTIAL / OPEN.** Current isolated-hostname Auth correlation is still missing. The next diagnostic should establish the exact test app's live Supabase request target/referer without exposing tokens or secrets; do not ask the owner to repeat sign-in blindly. Controlled hosted negative cases (missing, malformed/invalid, expired, replayed token) and the separately authorized normal Production fresh-challenge sign-in remain outstanding. G9 remains OPEN / PARTIAL; PUBLIC BETA remains NO-GO / BLOCKED. The $0-only policy remains in force.


## G2 isolated Auth log-correlation instrumentation — 2026-12-04

- Code inspection confirmed SupabaseAuthClient._request() did not set an explicit Referer header. Therefore, absence of the current Streamlit hostname in Supabase Auth logs is not conclusive evidence that the isolated app made no Auth request. Existing log entries with the old pilot hostname cannot be attributed to the current app, but the prior interpretation that referer alone was a sufficient correlation key is narrowed accordingly.
- To provide deterministic, non-secret attribution without touching Production, the owner-authorized isolated test branch security/g2-turnstile-captcha was updated only for requests whose configured project origin is exactly https://pidcepvwsezdrlhxqksg.supabase.co: it now sends User-Agent: ai-council-g2-test-auth/1. All other Supabase project origins retain the existing default requests User-Agent. No Referer spoofing, email, token, key, Secret, or other user data is added to the marker.
- Added two unit tests proving the marker is present for the exact G2 Test project and absent for other project URLs. Commits: 2c5fea8531100861fedd3e09c00055788a2e9730 (instrumentation) and 515ebaad9c39e88cd53c6cbaa41e6f23747f1d30 (scope tests). Current isolated test branch HEAD: 515ebaad9c39e88cd53c6cbaa41e6f23747f1d30.
- Exact-head CI run 47312412500 was created automatically and was still pending at the time of this entry. No rerun was initiated. Streamlit deployment of the new branch head and live runtime SHA have not yet been independently confirmed.
- Production branch remains at 324a077c150fa56c06486942bd3be512442b30fb; no Production files, settings, secrets, or deployment were changed. PR #150 remains OPEN / DRAFT / UNMERGED. No billing, paid API, provider API, real Auth request, or CAPTCHA token was used by this instrumentation change.
- **G2 remains PARTIAL / OPEN.** Next: wait for CI #47312412500; then verify the isolated app runtime SHA is exactly 515ebaad9c39e88cd53c6cbaa41e6f23747f1d30; then perform one ordinary Test-project sign-in with a fresh Turnstile challenge and verify the new marker plus successful /token and /user events in read-only Auth logs. Only after positive correlation proceed to controlled hosted negative cases (missing, invalid/malformed, expired, replayed token). The separately authorized normal Production fresh-challenge sign-in remains the final G2 step. G9 remains OPEN / PARTIAL; PUBLIC BETA remains NO-GO / BLOCKED. $0-only policy preserved.


## G2 isolated Auth-correlation CI result — 2026-12-04 (read-only follow-up)

- Exact test-branch commit: `515ebaad9c39e88cd53c6cbaa41e6f23747f1d30`.
- GitHub Actions push workflow run [#47312412500](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47312412500) completed **SUCCESS** (AI Council CI, run 2472). Its only job, `CI / regression-and-package`, completed successfully; checkout, Python setup, dependency installation, frozen HOTFIX164.30 identity verification, full regression/package build, release ZIP/SHA-256 verification and artifact upload all completed successfully. No rerun was initiated.
- Read-only Supabase Test project log query for `pidcepvwsezdrlhxqksg` searched the recent 24-hour window for the exact non-secret marker `ai-council-g2-test-auth/1` and returned no matching rows. This means no correlated request using the new marker is evidenced yet; it does not establish that a login failed or that CAPTCHA was rejected.
- Streamlit test-app runtime checkout SHA for the isolated deployment has not yet been independently confirmed as `515ebaad9c39e88cd53c6cbaa41e6f23747f1d30`. No new live Auth request was made during this verification.
- Production remains protected from this test: the last verified production pointer remains `324a077c150fa56c06486942bd3be512442b30fb`; no production source/configuration/secrets/permissions/billing were changed. PR #150 remains OPEN / DRAFT / UNMERGED; its review list and inline review threads are empty. No merge, deployment, provider API call, paid action, or CI rerun occurred.
- **G2 remains PARTIAL / OPEN.** Next: confirm the isolated Streamlit app's runtime checkout SHA. Only if it exactly matches the test commit should one ordinary Test-project sign-in with a fresh Turnstile challenge be performed, followed by read-only verification of the marker and successful `POST /token` plus `GET /user` events. Hosted negative cases and the separately authorized Production fresh-challenge sign-in remain outstanding. G9 remains OPEN / PARTIAL; PUBLIC BETA remains NO-GO / BLOCKED. $0-only policy preserved.


## G2 isolated test-app runtime SHA confirmed in owner-supplied UI — 2026-12-04

- The owner supplied the current rendered UI from the isolated Streamlit test deployment `https://free-chat-app-9nu2lshqohmun5cuxenr2c.streamlit.app/`. The app displays account label `eng.electroplating@gmail.com`, the AI Council settings/conversation interface, and runtime checkout commit `515ebaad9c39e88cd53c6cbaa41e6f23747f1d30` with source `git_rev_parse_HEAD`.
- The displayed runtime SHA exactly matches the isolated G2 test-branch commit whose exact-head AI Council CI run `#47312412500` completed SUCCESS. This closes the narrow runtime-checkout identity item as **OWNER-SUPPLIED UI EVIDENCE**. It is not an independent Streamlit runtime readback.
- This screen is an authenticated application view, but it does not by itself prove that a new password sign-in or a fresh Turnstile challenge occurred after the marker instrumentation was deployed. No fresh Auth event is inferred from the screen.
- The displayed app URL is the isolated test deployment, not Production. The Test project's previously owner-confirmed non-secret Supabase URL binding remains `https://pidcepvwsezdrlhxqksg.supabase.co`. Production branch `gitops-v0.4-final` remains at `324a077c150fa56c06486942bd3be512442b30fb`; no Production code or configuration is changed.
- PR #150 remains OPEN / DRAFT / UNMERGED. No merge, deploy, Secret/configuration/permission/billing change, provider API request, paid action, or CI rerun was performed as part of this observation.
- **G2 remains PARTIAL / OPEN.** Next: generate one new ordinary sign-in from a fresh browser session on this exact isolated app, complete a fresh Turnstile challenge, then correlate the non-secret User-Agent marker `ai-council-g2-test-auth/1` with successful Test-project `POST /token` and `GET /user` Auth-log events. Do not submit a Council message or trigger any model. After positive correlation, controlled isolated missing/invalid/expired/replayed-token denials and a separately authorized Production fresh-challenge sign-in remain outstanding. G9 remains OPEN / PARTIAL; PUBLIC BETA remains NO-GO / BLOCKED. Preserve the strict $0-only policy.


## G2 Streamlit workspace dashboard observation — 2026-12-04 (owner-supplied)

- The owner supplied the Streamlit Community Cloud workspace page showing **“Your apps — Create your first app now”** and the GDP dashboard / Chatbot / Support tickets / Blank app templates. This is the workspace/dashboard at `share.streamlit.io`, not the isolated AI Council app page.
- The observation proves only that the current Streamlit account reached its workspace dashboard. The empty “Your apps” section does **not** by itself prove that the isolated app was deleted, nor does it prove whether the viewer invitation is effective. It must not be misclassified as a Turnstile, Supabase Auth, or application-runtime failure.
- Do not select a template, create a new app, redeploy, change app visibility, edit the viewer list, or alter GitHub/source-control bindings in response to this dashboard.
- Safe next action: in the same signed-in browser session, navigate directly to the already-existing isolated test app URL `https://free-chat-app-9nu2lshqohmun5cuxenr2c.streamlit.app/`. Record whether the app page opens or whether Streamlit displays an access-denied page. If it opens, continue only with the separately specified fresh-session sign-in/Turnstile/Auth-log correlation. If access is denied, stop at the hosting/viewer-permission layer; do not create a replacement app.
- Streamlit's official sharing documentation states that invited viewers sign in and open the direct app link, while invited viewers do not receive developer/share controls. This explains why an empty personal app list is not a valid test of whether a shared app URL works.
- No app, template, deployment, setting, Secret, access permission, Supabase/Cloudflare configuration, Production data, billing, or provider request was changed or created by this observation.
- Production branch remains `gitops-v0.4-final` at `324a077c150fa56c06486942bd3be512442b30fb`; PR #150 remains OPEN / DRAFT / UNMERGED. **G2 remains PARTIAL / OPEN** pending fresh isolated Auth correlation, controlled negative-token tests, and separately authorized Production fresh-challenge sign-in. G9 remains OPEN / PARTIAL; PUBLIC BETA remains NO-GO / BLOCKED. Strict $0-only policy preserved.


## G2 Streamlit workspace access after GitHub unfamiliar-device verification — 2026-12-04 (owner-reported)

- The owner supplied a GitHub security notification stating that sign-in from an unrecognized Chrome-on-Android device required a one-time verification code. The owner then explicitly reported: **"تم الوصول إلي تطبيقاتي"** (access to “My apps” was achieved).
- Treat this as owner-reported successful completion of the GitHub device-verification step and subsequent access to the Streamlit apps/workspace area. The one-time code itself is intentionally excluded from this record and must not be repeated, stored, or used again.
- This narrows the prior blocker: the owner can now reach the apps area. It does **not yet identify which app entries are visible**, prove that the existing isolated deployment is listed under the current Streamlit account, or prove that its direct URL opens. It also does not establish a new Turnstile challenge or any Supabase Auth request.
- Safe next action: inspect the existing app entries only and report the exact displayed app name/branch for the existing AI Council test deployment. Do not create an app, choose a template, redeploy, or modify sharing/source-control/Secrets settings. If the direct app is listed, open that existing entry; if not, do not create a replacement.
- Security note: never paste GitHub verification codes, OTPs, passwords, recovery codes, or tokens into chat. Because the one-time code was disclosed in chat, do not reuse it; enable GitHub two-factor authentication and retain recovery methods through GitHub's own account security settings.
- Production remains `gitops-v0.4-final` at `324a077c150fa56c06486942bd3be512442b30fb`; PR #150 remains OPEN / DRAFT / UNMERGED. No source merge/deployment, production or Supabase/Cloudflare change, Secret edit, billing change, app creation, paid action, or provider request occurred.
- **G2 remains PARTIAL / OPEN.** Streamlit workspace access is owner-reported, while exact test-app entry/URL access, fresh isolated Auth correlation, safe negative-token cases, and separately authorized Production fresh-challenge sign-in remain outstanding. G9 remains OPEN / PARTIAL; PUBLIC BETA remains NO-GO / BLOCKED. Strict $0-only policy preserved.


## G2 Streamlit workspace lists existing free-chat-app — owner-confirmed — 2026-12-04

- The owner explicitly confirms that `free-chat-app` is visible in the Streamlit Community Cloud **Your apps** workspace list after completing GitHub's unfamiliar-device verification.
- This supersedes the earlier uncertainty about whether the owner could reach the Streamlit workspace or see an app entry. Record workspace/app-list visibility as **OWNER-CONFIRMED PASS**; do not ask the owner again to prove that the app appears in the list.
- This observation alone does not identify which deployment branch the visible row represents, nor does it prove a fresh Turnstile-backed Supabase Auth request. The isolated G2 deployment remains the one tied to branch `security/g2-turnstile-captcha`, app entrypoint `app.py`, URL `https://free-chat-app-9nu2lshqohmun5cuxenr2c.streamlit.app/`, and expected runtime SHA `515ebaad9c39e88cd53c6cbaa41e6f23747f1d30`. Production is the separate `gitops-v0.4-final` deployment; do not select it for the isolated Auth test.
- Next single action: open the existing `free-chat-app` deployment row corresponding to branch `security/g2-turnstile-captcha` (tap the app name/link, not the overflow menu). Verify the browser opens the isolated test URL above. Do not click Reboot, Delete, deploy, create app, or change Settings/Secrets. If the row shows a different branch, stop rather than selecting Production.
- No app was created, no deployment/reboot or configuration change was made, and no Supabase/Cloudflare/Production setting, Secret, permission, billing, or model/provider request was changed or triggered.
- Production remains at `324a077c150fa56c06486942bd3be512442b30fb`; PR #150 remains OPEN / DRAFT / UNMERGED. **G2 remains PARTIAL / OPEN** pending fresh Test-project Auth correlation, safe hosted negative-token tests, and separately authorized Production fresh-challenge sign-in. G9 remains OPEN / PARTIAL; PUBLIC BETA remains NO-GO / BLOCKED; strict $0-only policy preserved.


## G2 exact Streamlit test deployment identified in owner workspace list — 2026-12-04

- The owner supplied the full Streamlit Community Cloud workspace listing. It explicitly contains the isolated G2 deployment as the fifth app row: **`free-chat-app ∙ security/g2-turnstile-captcha ∙ app.py`**, linking to `https://free-chat-app-9nu2lshqohmun5cuxenr2c.streamlit.app/`.
- The same list separately identifies Production as **`free-chat-app ∙ gitops-v0.4-final ∙ app.py`**, linking to `https://free-chat-app-qmqyxzh2oe2n3qwcvqvpdh.streamlit.app/`. The isolated Test and Production deployments are therefore distinguished by their explicit branch names and hostnames; do not confuse or substitute them.
- Workspace metadata in the supplied page shows Streamlit email identity `electroplating.engineer@gmail.com` and GitHub source-control account `mamoussa1966`. This is distinct from the previously displayed AI Council in-app account label `eng.electroplating@gmail.com`; do not conflate these identities.
- Record exact isolated deployment discovery as **OWNER-SUPPLIED WORKSPACE EVIDENCE / PASS**. The app's presence in the workspace confirms that the intended test deployment exists and is listed. It does not itself prove a fresh Turnstile challenge or a new Supabase Auth request.
- Exact test checkout expected and previously owner-displayed: `515ebaad9c39e88cd53c6cbaa41e6f23747f1d30`; exact-head CI `#47312412500` remains SUCCESS. No rerun is needed.
- Next action is to open only the fifth row (the `security/g2-turnstile-captcha` app) using its direct link. Do not select the third row (`gitops-v0.4-final`) for the isolated test, and do not select a template, create/redeploy an app, reboot, delete, or change Settings/Secrets.
- Production branch remains `gitops-v0.4-final` at `324a077c150fa56c06486942bd3be512442b30fb`; PR #150 remains OPEN / DRAFT / UNMERGED at head `cc55c79536f7744d4da1012dd762008a58285e94`. No production/configuration/Secret/permission/billing change, merge, deployment, provider API request, or paid action occurred.
- **G2 remains PARTIAL / OPEN** pending current isolated app fresh Auth correlation, controlled hosted negative-token tests, and separately authorized Production fresh-challenge sign-in. G9 remains OPEN / PARTIAL; PUBLIC BETA remains NO-GO / BLOCKED. Preserve strict $0-only policy.


## G2 direct Supabase Test Auth-log check after Streamlit workspace access — 2026-12-04

- The owner confirmed successful access to the Streamlit Community Cloud workspace and supplied its app list, including the exact isolated row `free-chat-app ∙ security/g2-turnstile-captcha ∙ app.py` and separate Production row `free-chat-app ∙ gitops-v0.4-final ∙ app.py`.
- This proves Streamlit workspace authentication and discovery of the intended deployment. The workspace identity shown is `electroplating.engineer@gmail.com`; the in-app Supabase account label previously shown was `eng.electroplating@gmail.com`. These are separate authentication layers and must not be conflated.
- Independently queried unified Auth logs read-only in Test project `pidcepvwsezdrlhxqksg` (`ACTIVE_HEALTHY`). The exact marker search for `ai-council-g2-test-auth/1` returned **zero rows**.
- The latest visible successful Auth API events in the queried window were from `https://ai-council-supabase-pilot-test.streamlit.app/`: password `POST /token` HTTP 200 and `GET /user` HTTP 200 at `2026-12-04T11:55:55Z`. The aggregate query returned no event attributable to `free-chat-app-9nu2lshqohmun5cuxenr2c.streamlit.app` or the test marker. These successful events belong to the old pilot app and cannot close G2 for the current `security/g2-turnstile-captcha` deployment.
- No new Auth request was generated by this read-only verification; no password, token, Sitekey, Secret, user identifier, or IP address was used or recorded. No provider inference, message submission, production setting, permission, Secret, billing, deployment, or merge occurred.
- **G2 remains PARTIAL / OPEN — not closed.** The missing evidence is a single fresh CAPTCHA-backed sign-in through the isolated `security/g2-turnstile-captcha` app that generates Test-project Auth logs with the marker `ai-council-g2-test-auth/1`, successful `POST /token` and `GET /user`. The separately required controlled missing/invalid/expired/replayed-token denials and the separately authorized Production fresh-challenge sign-in also remain open. A Streamlit workspace login is not a substitute for those application Auth checks.
- Do not ask the owner to redo Streamlit workspace login, repeat app-list discovery, re-run successful CI `#47312412500`, or send a Council prompt. Next action is only the actual in-app authentication proof on the already identified isolated test deployment; if no fresh sign-in is initiated, no new Auth proof can exist.
- Production branch remains `gitops-v0.4-final` at `324a077c150fa56c06486942bd3be512442b30fb`; PR #150 remains OPEN / DRAFT / UNMERGED. G9 remains OPEN / PARTIAL; PUBLIC BETA remains NO-GO / BLOCKED. Strict $0-only policy preserved.


## G2 corrected Auth-log correlation and CAPTCHA enforcement results — 2026-12-04

This entry supersedes the immediately preceding statement that the marker had zero Auth-log rows. That earlier query searched only `auth_logs`; the marker is recorded in the separate `auth_audit_logs` source.

### Isolated Test positive login — PASS
- Read-only Test-project query (`pidcepvwsezdrlhxqksg`) found two Auth Audit login events with exact user-agent marker `ai-council-g2-test-auth/1`:
  - `2026-12-04T11:19:42Z`, request ID `01a240c8-056e-71d8-a7da-c2cbfbb05427`.
  - `2026-12-04T11:55:55Z`, request ID `01a240e9-2e78-747f-a0bd-31341a675edc`.
- The latest marker event is an Auth Audit `login` for the existing Test account. Its request ID exactly matches a Test Auth API `POST /token` completed HTTP 200 at `11:55:55Z`. A `GET /user` request also completed HTTP 200 at `11:55:55Z` for the same account/time window. The owner-supplied isolated app runtime SHA `515ebaad9c39e88cd53c6cbaa41e6f23747f1d30` and exact-head CI `#47312412500` SUCCESS bind this marker to the tested G2 branch code.
- The Auth API request's recorded Referer still shows the legacy pilot hostname `ai-council-supabase-pilot-test.streamlit.app`; this is a stale/mismatched Referer and is not used as the branch identity. The branch-specific User-Agent marker in the Auth Audit record plus the runtime SHA is the deterministic correlation evidence. Do not treat Referer alone as authoritative.
- **Conclusion: hosted positive Test login with CAPTCHA token accepted — PASS**, subject to the owner-supplied runtime SHA evidence qualifier.

### Test-project CAPTCHA missing-token enforcement — PASS
- Read-only Test-project Auth logs show multiple password `POST /token` requests rejected with HTTP 400 and `error_code=captcha_failed`, explicit error `captcha protection: request disallowed (no captcha_token found)`. Observed examples include `2026-12-03T18:37:28Z`, `18:37:29Z` and `18:38:16Z`.
- This proves server-side Test-project CAPTCHA enforcement rejects a missing token. These denials were logged with the legacy pilot-app Referer and are recorded as project-level enforcement evidence, not as proof of four separate token modes.
- **Conclusion: missing-token denial — PASS** for the isolated Test project.

### Remaining G2 acceptance gaps — OPEN
- No hosted evidence yet proves rejection of malformed/invalid, expired, or replayed tokens. The missing-token failures above must not be relabeled as those cases.
- Production project `wzhsilufajemyqtednie` is ACTIVE_HEALTHY. Its latest observed `POST /token` and `GET /user` pair is `2026-12-03T13:10:24–13:10:25Z`, but its grant type is `refresh_token`; Auth Audit shows token refresh/revocation, not a fresh password login. This predates PR #149 merge at `2026-12-03T15:02:34Z`. No post-rollout Production password `grant_type=password` plus fresh Turnstile challenge is evidenced.
- Production Auth CAPTCHA configuration was owner-reported as completed; this is not substituted for a live post-rollout login verification.
- HIBP native leaked-password protection remains unavailable on the existing Supabase Free plan and is retained as an explicit owner-accepted residual; the app-side k-anonymity screening is not claimed as native Supabase HIBP.

### Current gate decision
- G2 is **PARTIAL / OPEN**, with Test positive sign-in and missing-token denial now proven. Do not repeat either successful test.
- The only remaining G2 work is hosted Test denials for malformed/invalid, expired and replayed tokens, plus one normal post-rollout Production password sign-in using a fresh Turnstile challenge. Use a safe isolated test identity and no-cost method; do not risk the owner account, send recovery email, change passwords, use paid tooling, trigger any model/provider request, or modify Production settings.
- Production branch remains `gitops-v0.4-final` at `324a077c150fa56c06486942bd3be512442b30fb`; PR #150 remains OPEN / DRAFT / UNMERGED. No Production write/configuration/Secret/permission/billing change, deployment or merge occurred in this verification. G9 remains OPEN / PARTIAL; PUBLIC BETA remains NO-GO / BLOCKED. Strict $0-only policy preserved.


---

## Temporal revalidation — PR #150 merged; G2 remains open — 2026-12-04

This section supersedes the earlier PR #150 OPEN / DRAFT / UNMERGED and Production HEAD statements above. Historical statements are retained as the state at the time they were written.

### PR #150 merge and Production HEAD
- Owner explicitly authorized merging PR #150. The PR was marked ready for review and Squash-merged at 2026-12-04T14:11:04Z.
- PR #150 is CLOSED / MERGED: https://github.com/Mamoussa1966/free-chat-app/pull/150
- Merge commit and verified Production branch `gitops-v0.4-final` HEAD: `3c0da534c77477a90c8c26dbd0877269c719beea`; parent: `324a077c150fa56c06486942bd3be512442b30fb`.
- The merge adds sanitized Turnstile client diagnostics while preserving fail-closed behavior. It does not itself prove hosted invalid/expired/replay token rejection or a fresh Production password sign-in.

### Pre-merge and post-merge CI evidence
- Exact PR-head checks before merge: regression/package SUCCESS; Supabase RLS SUCCESS; phone viewport SUCCESS; Browser Auth login/restore/account-switching FAILURE; Live Auth refresh FAILURE; Real Auth sessions/refresh/PostgREST RLS FAILURE. These failed checks were not rerun.
- Exact merge-commit checks observed after merge: Supabase Preview SUCCESS; Full regression suite and fresh ZIP round-trip SUCCESS; CI regression/package SUCCESS; Full regression/production core/ZIP round-trip SUCCESS; Release validator/full tests/ZIP round-trip SUCCESS.
- The Publish-only-after-explicit-final-closure-evidence job was SKIPPED. The read-only production/workflow status job was still IN_PROGRESS at the time of the last observation. No result is inferred for that running job.
- These post-merge successes do not retroactively convert the failed live Auth acceptance checks into PASS.

### Current G2 disposition
- Existing hosted Test positive CAPTCHA-backed login and missing-token denial remain PASS. Do not repeat them.
- The owner has reported completion of hosted rejection for malformed/invalid, expired, and replayed tokens, and a fresh Production password sign-in after a fresh challenge (Issue #79 comment #7413466664). The owner-reported five-minute expiry/rechallenge behavior is also recorded (comments #7413578625 and #7413822408).
- These cases remain OWNER-REPORTED / NOT INDEPENDENTLY VERIFIED: prior read-only Test/Production log windows did not provide correlated hosted denial records or a matching Production fresh password-grant event. No additional login/challenge is requested.
- G2 remains PARTIAL / OPEN. The remaining non-repetitive path is to correlate already-existing hosted logs/request identifiers or workflow evidence and independently verify the production runtime SHA. Do not repeat positive login or missing-token tests.
- PR #150 is merged; Production HEAD is `3c0da534c77477a90c8c26dbd0877269c719beea`. G9 remains OPEN / PARTIAL; PUBLIC BETA remains NO-GO / BLOCKED pending its independent acceptance gates.
- Strict $0-only policy preserved. No Secrets, hosted settings, permissions, billing, or data were changed; no provider/model API calls were made. The only production source change was the owner-authorized PR #150 merge.


### Read-only production status report artifact — 2026-12-04
- Workflow run [#47351401277](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47351401277) completed SUCCESS; report artifact ID `15848573716`, generated `2026-12-04T14:12:09Z`, report status **WARN**, read-only=true.
- It confirms current Production commit `3c0da534c77477a90c8c26dbd0877269c719beea`, current-commit CI PASS, and the latest AI Council CI run #47351246025 SUCCESS. AI Council CI reports 79/79 successes over its 30-day window.
- Repository-wide last-30-day workflow summary: 1,000 runs seen, 598 successes, 87 failures, 198 cancelled. The report lists the PR #150 Mobile UI/Auth live/Auth refresh failures among recent failures.
- Critically, `deployment_closure.this_report_proves_current_live_deployment=false`; the latest HOTFIX164.30 closure run #46931615211 was on evidence branch SHA `14c5baedcc5dcfc8172937814079a9d042a233ff`, not the current Production HEAD. Therefore the report does not prove the served Streamlit runtime SHA.
- The publish gate remained SKIPPED because final closure evidence was not present. This report does not close G2 or authorize Public Beta.


### Full-window Supabase Auth log correlation — 2026-12-04
- Read-only unified-log queries covered `2026-12-04T00:00:00Z–14:12:00Z` on both Test `pidcepvwsezdrlhxqksg` and Production `wzhsilufajemyqtednie`; no login/challenge or other Auth test was initiated.
- Test source-wide search for CAPTCHA / expired / replay / already-used / invalid-token terms returned zero events. Test Auth HTTP 400+ aggregation returned one `invalid_credentials` password event at `12:23:29Z`; this is not a CAPTCHA denial. Existing positive Test password-grant HTTP 200 at `13:47:59Z` (request ID `01a2414f-c727-732f-aba8-597b4d2cdf81`) remains positive-path evidence only.
- Production source-wide search returned six `captcha_failed` HTTP 400 Auth events with exact reason `no captcha_token found`, between `12:50:41Z` and `12:54:35Z`; these prove missing-token denial only. Production successful `grant_type=password` HTTP 200 aggregation returned zero rows. The observed HTTP 200 at `12:46:49Z` was `grant_type=refresh_token`.
- Consequently, the owner's invalid/expired/replayed denials and fresh Production password login remain OWNER-REPORTED / NOT INDEPENDENTLY VERIFIED. G2 remains PARTIAL / OPEN; no repeat challenge/login is requested.


## G2 post-report read-only Auth window — 2026-12-04 (14:12:10Z–15:06:00Z)

- Follow-up was limited to existing unified logs; no Auth request, CAPTCHA challenge, user login, CI rerun, deployment, or configuration change was initiated.
- Production project `wzhsilufajemyqtednie`: read-only count across `auth_logs` and `auth_audit_logs` returned **0 events** in this new window. The source inventory showed only `pgbouncer_logs` in the window; no Auth event was available to correlate.
- Isolated Test project `pidcepvwsezdrlhxqksg`: read-only count across `auth_logs` and `auth_audit_logs` returned **0 events**; source inventory returned no rows in this window.
- Therefore this new window adds no hosted evidence for malformed/invalid, expired, or replayed-token denial, and no fresh Production password-grant success. It neither disproves nor upgrades the owner's earlier report.
- GitHub's latest repository commit search still places merge commit `3c0da534c77477a90c8c26dbd0877269c719beea` at the head of the recent commit list. Exact-commit push workflows re-read: AI Council CI #47351246025, HOTFIX164.15 #47351246002, HOTFIX164.16 #47351245966, and HOTFIX164.17 #47351245905 are all SUCCESS. These are code/CI results, not a live Streamlit runtime attestation.
- **Disposition unchanged: G2 PARTIAL / OPEN; PUBLIC BETA NO-GO / BLOCKED.** Remaining independent proof is (1) hosted rejection records for invalid/malformed, expired, and replayed tokens, (2) a correlated fresh Production `grant_type=password` success after CAPTCHA, and (3) independently verified served Production runtime SHA equal to the current Production HEAD. No repeat login/challenge is requested from the owner.
- No production source, secrets, Supabase/Cloudflare settings, permissions, billing, or data were changed. No provider/model API was called. Strict $0-only policy preserved.


## G2 execution — project-scoped Auth trace and isolated CAPTCHA probe PR #151 — 2026-12-04

### Change boundary and GitHub references
- Work began only after re-reading this Baseline and the latest Issue #79 comment. Production HEAD was verified as `3c0da534c77477a90c8c26dbd0877269c719beea`.
- A separate Draft PR was opened: [PR #151 — Add G2 Production Auth trace marker and isolated CAPTCHA probe](https://github.com/Mamoussa1966/free-chat-app/pull/151).
- Current PR head after its documentation-only follow-up: `12b2d6ec434530b1a535eaab51c1247dfb2083c5`; base is exactly Production HEAD `3c0da534c77477a90c8c26dbd0877269c719beea`.
- PR #151 is OPEN / DRAFT / UNMERGED. It is not authorized for merge or Production deployment by this work.
- Production branch remained unchanged. No production code, deployment, Supabase/Cloudflare setting, Secret, permission, billing plan, or data was changed.

### PR #151 changes
- `supabase_auth.py`: added project-scoped non-secret Auth User-Agent markers:
  - Test: retained `ai-council-g2-test-auth/1`.
  - Production: added `ai-council-g2-production-auth/1`.
  - Unrelated Supabase projects keep the default Requests User-Agent.
- `tests/test_supabase_auth.py`: unit tests prove the Test marker remains on Auth calls, the Production marker is attached to `POST /token` and `GET /user`, and no password or Authorization credential is added to the password-grant request headers.
- `g2_captcha_probe.py`: new helper is fail-closed and restricted to Test URL `https://pidcepvwsezdrlhxqksg.supabase.co` and its already-pinned publishable-key SHA-256 fingerprint. It permits one request per explicit call and returns only a sanitized, allowlisted result.
- `tests/test_g2_captcha_probe.py`: tests cover target/key pinning, CAPTCHA rejection classification, accepted-CAPTCHA/invalid-credentials classification, malformed local token block, redaction, and rate-limit-as-inconclusive.
- `docs/AI_COUNCIL_G2_AUTH_TRACE_AND_NEGATIVE_PROBE_2026-12-04.md`: documents the evidence and privacy contract.

### Isolated Streamlit Test branch
- The existing branch `security/g2-turnstile-captcha` was updated separately, never through Production.
- Current Test branch HEAD: `17be70f03bb6dd99eac6a2def3be098b2f6a5f26`.
- Added the same `g2_captcha_probe.py` helper (blob SHA `5e1175c4f350b5580832698f1a46984558cac399`) plus Test-only Streamlit page `pages/98_G2_Turnstile_Diagnostics.py` (blob SHA `5a73f54b4ae87906f824a77afeaea2f4947d17ae`).
- The page refuses to run unless the configured project URL and publishable-key fingerprint exactly match the allowlisted Test project. It has explicit buttons for invalid token, expired-token after 310 seconds, and token replay.
- Replay path: the first real token use must yield `CAPTCHA_ACCEPTED_CREDENTIALS_REJECTED` using a random `example.invalid` identity; the page then waits at least 6 seconds before allowing one replay attempt. The delay accommodates Cloudflare's documented eventual replay-detection convergence.
- CAPTCHA tokens are held only in transient server-side Streamlit session state; never shown, saved to disk, copied to a report, or posted to GitHub/chat. No signup, Auth user creation, authenticated session, app data write, Request/Round/Bridge, or model/provider call is part of the probe.
- The Test page was added to the source branch; the served Streamlit Test runtime has not yet been independently attested to this latest branch HEAD. Do not claim a live page/runtime PASS until that is checked.

### CI and automatic live-workflow results
- Test branch exact-head AI Council CI run [#47365385828](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47365385828): SUCCESS. Its full regression/package build, frozen release identity check, ZIP and SHA-256 checks, and artifact upload all succeeded.
- PR initial head `305bb4472ca40aa9496e209ce806cbe6ca0adf15`:
  - Push AI Council CI #47364714242: SUCCESS.
  - PR AI Council CI #47364937185: SUCCESS.
  - Supabase local RLS workflow #47364937021: SUCCESS.
  - Mobile phone viewport browser job within #47364936804: SUCCESS.
  - Live Auth refresh #47364936913: FAILURE; both controlled accounts returned HTTP 400. The job's safe summary did not emit the canonical provider error code.
  - Supabase Auth live acceptance #47364936875: FAILURE with sanitized `SupabaseAuthError`.
  - Backup/restore live acceptance #47364936961: FAILURE; both controlled accounts were rejected with `captcha_failed`.
  - Browser Auth login/restore/account-switch job within #47364936804: FAILURE; UI remained on the login screen and displayed a generic authentication error, with no Streamlit exception. The phone viewport job itself remained PASS.
- Read-only Test Supabase logs for `2026-12-04T15:25:00Z–15:35:00Z` returned six Auth API `POST /token`, `grant_type=password`, HTTP 400 events with `error_code=captcha_failed` and exact reason `no captcha_token found`, at 15:27:05Z, 15:27:07Z, 15:27:14Z, 15:27:15Z and 15:27:43Z. Request IDs:
  - `01a241aa-87a5-7325-8eb8-896ea2a5b5c1`
  - `01a241aa-8c5e-7202-bcbd-7d446def4037`
  - `01a241aa-8e7d-71c9-8be1-87164fdf78c6`
  - `01a241aa-abf4-76af-989e-74fccd90350e`
  - `01a241aa-af78-7ec0-ac42-363a6b267bd9`
  - `01a241ab-1d52-7e25-aece-1d50d8fad151`
- These six events prove missing-token fail-closed behavior only. They do NOT prove invalid, expired, or replayed-token rejection. The events show the legacy pilot-app Referer and did not expose the User-Agent marker in their returned log attributes; they must not be used as proof that the new marker was logged.
- On the follow-up documentation-only PR head `12b2d6e...`, push AI Council CI #47365523918 was in progress at the last check; PR backup/restore run #47365544197 failed again on its real live Auth phase. Browser run #47365543948 was in progress. No workflow was manually rerun; these were automatically triggered by GitHub.
- The local RLS workflow #47364937021 is confirmed SUCCESS. The latest automated live failures are not converted to PASS or hidden.

### G2 disposition after this execution
- **Prepared:** Test and Production Auth trace markers; unit tests; isolated fail-closed probe helper; Test-only diagnostics page; evidence schema and documentation; Draft PR #151.
- **Proven in this execution:** offline regression/package CI on both PR initial head and latest Test branch; local Supabase RLS; phone viewport; six new missing-token Auth denials in Test.
- **Not yet executed / not proven:** hosted invalid-token rejection using the new probe; hosted expired-token rejection after 310 seconds; hosted replay rejection after the first accepted use; hosted positive Test challenge-backed login via the new page; authenticated marker visibility in a successful Auth Audit event; fresh Production password grant + matching `GET /user` after reviewed deployment; live Test/Production Streamlit runtime SHA matching their intended branch/Production HEAD.
- The automatic CI failures confirm that older live-auth automation does not submit `captcha_token` while CAPTCHA is enforced. They are not evidence of a defect in the new User-Agent marker and are not relabeled as passing Auth acceptance. No reruns were initiated.
- **G2 remains PARTIAL / OPEN; PUBLIC BETA remains NO-GO / BLOCKED.** PR #151 remains Draft / unmerged pending review. No request to repeat successful login/challenge was made; no secrets were requested or exposed.
- Strict $0-only policy preserved. No paid service, paid runner, model provider API, Production deployment, Secret, permission, Supabase/Cloudflare setting, billing action, or Production data mutation was performed.



## G2 Test navigation correction — 2026-12-04

- The owner reported that the previously shared URL opened in the Google app's embedded browser rather than Chrome, and the `G2 Turnstile Diagnostics` item was not visible.
- Correction: the prior reply linked `free-chat-app-9nu2lshqohmun5cuxenr2c.streamlit.app` as the Test app without evidence tying that hostname to the current branch `security/g2-turnstile-captcha`. That link must not be treated as a verified Test deployment URL.
- Read-only GitHub inspection confirms the page exists on the Test source branch at `pages/98_G2_Turnstile_Diagnostics.py` (blob `5a73f54b4ae87906f824a77afeaea2f4947d17ae`), and the root `app.py` invokes `main.run_app()`. There is no explicit custom navigation control in the prior sidebar implementation.
- Added an explicit Test-only sidebar entry in `main.py`: `G2 — تشخيص CAPTCHA (Test فقط)`. It appears only when `get_supabase_config` returns enabled and the helper validates the exact allowlisted Test Supabase URL and publishable-key fingerprint; the button navigates to `pages/98_G2_Turnstile_Diagnostics.py`. It cannot appear in the unchanged Production source tree.
- Current Test branch HEAD: `e25c56624b282b8eb01b56b38bf106d712a2449e`. The exact-head AI Council CI run `#47370184485` was PENDING at the last check. No claim of a successful new CI run or live Streamlit deployment is made.
- The Supabase Test Auth logs seen earlier contained the Referer host `ai-council-supabase-pilot-test.streamlit.app`. This proves that some prior Test Auth requests originated from that hostname, but does **not** independently prove which Git branch the Streamlit app is currently configured to deploy.
- Production HEAD remains `3c0da534c77477a90c8c26dbd0877269c719beea`; no Production change/deploy occurred. PR #151 remains Draft / Open / Unmerged.
- To expose the new page, the Streamlit Community Cloud app must be configured for repository `Mamoussa1966/free-chat-app`, branch `security/g2-turnstile-captcha`, entrypoint `app.py`, then finish deployment. This is a Test-app deployment setting, not a Production change. Until the app-to-branch mapping and served runtime are read back, user-facing Test URL remains **NOT VERIFIED**.
- Browser shell is a separate issue: on Android, open the verified Test app URL in Chrome itself; on the mobile app, expand Streamlit's collapsed sidebar using its top-left menu control. Neither action can make an app served from the wrong branch display the page.
- **G2 remains PARTIAL / OPEN; Public Beta NO-GO / BLOCKED.** No Auth/CAPTCHA request or test was triggered by this navigation correction; no settings, secrets, billing, production code, or permissions changed. $0-only policy preserved.



### G2 Test navigation CI follow-up — 2026-12-04
- Exact Test-branch head `e25c56624b282b8eb01b56b38bf106d712a2449e` AI Council CI run [#47370184485](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47370184485) completed **SUCCESS** after adding the direct sidebar navigation guard.
- The navigation code is confirmed present at `main.py` lines 3372–3386, and the destination diagnostic page is present at `pages/98_G2_Turnstile_Diagnostics.py`.
- This CI result validates source/package regression only. It does not confirm Streamlit Community Cloud has deployed that Test branch, nor that the page has appeared in the served app.
- Previously shared URL correction and deployment caveat remain applicable. The only Test hostname evidenced in Supabase Auth Referer is `ai-council-supabase-pilot-test.streamlit.app`; its current branch binding remains UNVERIFIED.


## G2 runtime branch attribution and Auth log revalidation — 2026-12-04

### Runtime-to-source attribution (read-only)
- The owner-provided Streamlit runtime report showed checkout SHA `d5da4256d1481d757e3c8f66711505c440aeb45b` and process start `2026-12-04T16:01:27Z`.
- GitHub confirms that exact SHA is the current HEAD of `test/supabase-auth-isolated-pilot`, not `security/g2-turnstile-captcha`.
- Current diagnostics/Test branch `security/g2-turnstile-captcha` is at `e25c56624b282b8eb01b56b38bf106d712a2449e`; its page `pages/98_G2_Turnstile_Diagnostics.py`, probe helper `g2_captcha_probe.py`, and sidebar control are present. Exact-head AI Council CI run [#47370184485](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47370184485) is SUCCESS.
- The two branches have diverged (common ancestor `b4883ff5f33aa721c42909a2b09a2f2baf8325e8`; compare reports 49 commits ahead and 1 behind). The deployed runtime SHA is not the diagnostics branch head.
- Read-only source inspection at `d5da425...` confirms: (1) `main.py` has no G2 diagnostics navigation; (2) `pages/98_G2_Turnstile_Diagnostics.py` is absent; and (3) `supabase_auth.py::sign_in` sends only email/password and does not attach `gotrue_meta_security.captcha_token`. This old branch cannot run the new isolated CAPTCHA diagnostics flow.
- Root cause of the missing G2 button is now attributed: the Streamlit Test hostname is running old branch `test/supabase-auth-isolated-pilot`, while the new diagnostics implementation is on `security/g2-turnstile-captcha`. The Streamlit Community Cloud repository/branch/entrypoint mapping must be changed to repo `Mamoussa1966/free-chat-app`, branch `security/g2-turnstile-captcha`, entrypoint `app.py` before the new page can appear. This mapping is not changed by this evidence update.

### Supabase Auth logs — read-only, 2026-12-04
- Confirmed project list: Test `pidcepvwsezdrlhxqksg` (`ai-council-storage-test`) and Production `wzhsilufajemyqtednie` (`ai-council-storage-prod`), both reported ACTIVE_HEALTHY.
- Test positive Auth trace: at `2026-12-04T15:51:20Z`, `POST /token?grant_type=password` returned HTTP 200 from Referer host `ai-council-supabase-pilot-test.streamlit.app`; a matching Auth Audit `login` event carried User-Agent marker `ai-council-g2-test-auth/1`. A subsequent `GET /user` returned HTTP 200 at `15:51:21Z`. This is a PASS for a marked Test password-login trace and user revalidation. Supabase logs do not expose the CAPTCHA token itself; given the previously recorded server-side CAPTCHA enforcement/missing-token denials, the successful trace is consistent with a valid challenge-backed login, but the token is not retained as evidence.
- Later session activity on the same Test Referer host at `16:03:42Z` showed `POST /token?grant_type=refresh_token` HTTP 200 and `GET /user` HTTP 200, but Auth Audit User-Agent was the default `python-requests/2.34.2`, not the G2 marker. This is a session refresh, not a fresh password-grant login and not proof that the current runtime uses the diagnostics branch.
- Test password-grant denials previously recorded at `15:27Z` remain missing-token fail-closed evidence only; they do not prove invalid/expired/replay behavior. Additional Test password-grant HTTP 400 events occurred around `15:30Z–15:31Z`; no stronger outcome is inferred from status alone.
- Production 24-hour Auth log review found no successful password-grant HTTP 200. The observed Production password-grant attempts to `free-chat-app-qmqyxzh2oe2n3qwcvqvpdh.streamlit.app` between `12:50Z–12:54Z` returned HTTP 400; an earlier refresh-token request at `12:46:49Z` returned HTTP 200 and a `GET /user` at `12:46:50Z` returned HTTP 200. Refresh/revalidation does not satisfy the required fresh Production password-grant acceptance. The Production Auth marker from PR #151 is not independently present in these logs.
- No email addresses, IP addresses, tokens, passwords, keys, or raw Auth payloads are retained in this record.

### PR / Production snapshot
- Production `gitops-v0.4-final` HEAD remains `3c0da534c77477a90c8c26dbd0877269c719beea`. Existing exact-HEAD push AI Council CI #47364417030 is SUCCESS; prior successful HOTFIX164.15/.16/.17 jobs remain unchanged and were not repeated.
- PR #151 remains OPEN / DRAFT / UNMERGED, head `12b2d6ec434530b1a535eaab51c1247dfb2083c5`, based on Production HEAD `3c0da534...`; no submitted review is recorded. Push and PR AI Council CI runs #47365523918 and #47365543930 are SUCCESS; Supabase RLS #47365544323 is SUCCESS. Automatic live Auth, refresh-token, backup/restore and browser-auth jobs #47365544297, #47365543907, #47365544197 and #47365543948 are FAILURE because the workflows do not provide the CAPTCHA token / could not complete the current live-auth acceptance. They remain failures; no rerun was initiated.
- No Production deployment, branch change, merge, Secret, permission, Supabase/Cloudflare setting, billing change, model-provider request, or data mutation was performed.

### G2 disposition after runtime attribution
- Test positive marked login trace: PASS (token value itself is not logged).
- Missing-token denial: PASS (previously recorded).
- Hosted invalid-token denial: NOT PROVEN.
- Hosted expired-token denial: NOT PROVEN.
- Hosted replay denial: NOT PROVEN.
- Fresh Production password-grant login + matching GET /user under reviewed marker: NOT PROVEN.
- Served Production runtime SHA matching current Production HEAD: NOT PROVEN.
- Test app deployment mapping to diagnostics branch: NOT MATCHED; runtime is the old `test/supabase-auth-isolated-pilot` branch.
- **G2 remains PARTIAL / OPEN. PUBLIC BETA remains NO-GO / BLOCKED.** No acceptance gate is closed by inference.


## G2 continuation — owner authorization and zero-cost browser-session gate — 2026-12-04

### Owner authorization
- The owner explicitly authorized, if necessary, a secure Streamlit Community Cloud session to configure a separate Test app from branch `security/g2-turnstile-captcha`, while retaining the existing application and not deleting it.
- This authorization is limited to isolated Test-app setup. It does not authorize Production changes, Secret changes, Supabase/Cloudflare Production settings, billing/permissions changes, PR merge, or Production deployment.
- Existing Production app must remain intact. The Test app must use repository `Mamoussa1966/free-chat-app`, branch `security/g2-turnstile-captcha`, entrypoint `app.py`.

### Read-only repository revalidation in this continuation
- Re-read this authoritative Baseline from evidence branch `evidence/acceptance/20261202-1a9af6d-live-gate-review`; fetched file blob SHA: `552ccd59bb3d1ba5a65b0ecb7a6369d4e982353d`.
- Re-read Issue #79 and all comments. Latest controlling G2 comment at time of review: [comment 7417291538](https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-7417291538).
- Production `gitops-v0.4-final` remains at `3c0da534c77477a90c8c26dbd0877269c719beea` per latest Baseline/Issue evidence.
- Test source branch `security/g2-turnstile-captcha` remains at `e25c56624b282b8eb01b56b38bf106d712a2449e` per latest Baseline evidence. Exact-head CI #47370184485 is SUCCESS; this is source/CI evidence, not proof of a currently served Streamlit runtime.
- PR #151 remains OPEN / DRAFT / UNMERGED, head `12b2d6ec434530b1a535eaab51c1247dfb2083c5`, based on Production HEAD `3c0da534...`. No review, merge, or deployment was performed.
- PR #150 is confirmed by current GitHub PR metadata as CLOSED / MERGED, merge commit `3c0da534c77477a90c8c26dbd0877269c719beea`; older PR-body wording that says “not merged” is stale and must not override the merged metadata or current branch HEAD.

### Secure browser-session execution constraint
- Read-only TinyFish wallet inspection reported balance `-0.104 USD`, no pending top-up, and a metered Browser rate of `0.002 USD/minute` (Agent steps, if used, are also metered).
- Under the owner's strict $0-only policy, no browser automation or Streamlit session setup was started; no wallet top-up or paid action was requested or performed.
- Therefore the Streamlit Community Cloud app mapping was NOT changed or verified in this continuation. No Test app was created, deleted, or modified. The prior runtime attribution remains: the reported runtime SHA `d5da4256d1481d757e3c8f66711505c440aeb45b` belongs to old branch `test/supabase-auth-isolated-pilot`, not the diagnostics branch.
- A zero-cost route is required before browser setup can proceed. The owner may use their own existing Streamlit Community Cloud session to set up a separate Test app, without deleting or editing the current Production app; report the resulting Test app URL and runtime SHA for read-only verification. Do not ask for passwords, cookies, or secrets in chat.

### Current G2 disposition
- G2 remains PARTIAL / OPEN; Public Beta remains NO-GO / BLOCKED.
- Hosted invalid-token, expired-token, and replay rejection cases remain NOT PROVEN; fresh Production password-grant success plus matching `GET /user` remains NOT PROVEN; served Production runtime SHA binding remains NOT PROVEN.
- No production code/configuration/secrets, Supabase/Cloudflare settings, permissions, billing, application data, or provider APIs were changed. No successful tests were repeated.


## G2 continuation — non-TinyFish execution route review — 2026-12-04

### Owner instruction
- The owner instructed that available work should be executed without repeatedly asking for permission and explicitly required an alternative to TinyFish.
- The earlier authorization for an isolated Streamlit Community Cloud Test app remains in force: repository `Mamoussa1966/free-chat-app`, branch `security/g2-turnstile-captcha`, entrypoint `app.py`; preserve the existing app and do not delete it.
- This does not override the standing $0-only policy or authorize Production changes, secrets, permissions, billing changes, PR merge, or Production deployment.

### Revalidation
- Authoritative Baseline re-read from `evidence/acceptance/20261202-1a9af6d-live-gate-review`; current file blob before this append: `37b7765948840f29fa54f6ebc998e0bcc25a7121`.
- Latest Issue #79 comment re-read: [7417621898](https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-7417621898).
- Production branch `gitops-v0.4-final` remains reported at `3c0da534c77477a90c8c26dbd0877269c719beea` by the latest controlling evidence; no production ref update was performed.
- Test branch `security/g2-turnstile-captcha` remains at `e25c56624b282b8eb01b56b38bf106d712a2449e`; exact-head CI #47370184485 is SUCCESS.
- PR #151 remains OPEN / DRAFT / UNMERGED, head `12b2d6ec434530b1a535eaab51c1247dfb2083c5`; no review, merge, or deployment was performed.

### Non-TinyFish alternative assessment
- TinyFish was not used.
- The available non-TinyFish connected actions in this session provide GitHub repository/issue/CI access, but do not provide an authenticated Streamlit Community Cloud browser session or an API action to create/read back Streamlit app deployment settings.
- Firecrawl/browser automation is not an approved zero-cost substitute: its usage/cost is not established as $0 in this session. It was not invoked. No other supported free authenticated browser-control action was available.
- Therefore no Streamlit Community Cloud app was created or reconfigured in this turn. The Test app mapping and served Runtime SHA remain UNVERIFIED. This is a tooling/cost boundary, not a claim that the owner must perform the work manually.
- No credentials, cookies, OTPs, secrets, or tokens were requested or exposed.

### G2 disposition
- Source branch and CI: PASS.
- Test app configured to the intended branch/entrypoint: NOT VERIFIED.
- Hosted invalid-token, expired-token, and replay denials: NOT PROVEN.
- Fresh Production password-grant login plus matching `GET /user`: NOT PROVEN.
- Served Production Runtime SHA binding: NOT PROVEN.
- **G2 remains PARTIAL / OPEN. PUBLIC BETA remains NO-GO / BLOCKED.**
- No production code/configuration/secrets, Supabase/Cloudflare settings, permissions, billing, application data, or provider APIs were changed. No successful tests were repeated.


## G2 correction — free GitHub Actions + Playwright route identified — 2026-12-04

### Correction to prior execution notes
- The earlier statement that no free non-TinyFish browser route existed was incomplete. The repository already contains a free GitHub Actions + Playwright browser-test route and it has been used repeatedly.
- Repository visibility was independently read as `public`; the relevant existing browser workflow uses standard `ubuntu-latest` GitHub-hosted runners. GitHub's official billing documentation states that standard GitHub-hosted runners for public repositories are free (and the standard labels are free/unlimited). This supports the $0 cost classification for this repo's existing standard-runner jobs; do not use larger billed runners.
- Existing workflow: `.github/workflows/mobile-ui-browser.yml` on the isolated Test branch. It installs Playwright/Chromium, launches a temporary local Streamlit process on `127.0.0.1`, and runs browser acceptance. This is the previously used no-cost browser automation route; it does not rely on TinyFish or Firecrawl.
- Existing live Auth workflow: `.github/workflows/supabase-auth-live-acceptance.yml` offers a manually dispatched, Test-project-pinned Auth/PostgREST check using already-configured GitHub Actions secrets. The current connected GitHub action surface in this session supports reading Actions runs/jobs/logs but has no workflow-dispatch call. No dispatch was attempted.
- The Playwright browser workflow launches the local repository checkout; it is not an authenticated browser session into Streamlit Community Cloud and cannot read or alter the Cloud app's repository/branch/entrypoint settings or its Secrets. It must not be described as having configured the hosted Test app.
- Latest relevant observed PR #151 run `47365543948`: phone-viewport browser job succeeded, while the Auth UI job failed at the generic Auth error on the local app; prior evidence attributes the Auth failures to CAPTCHA-token delivery not being present in that workflow. This failed result is preserved; it was not rerun.
- The existing isolated G2 Test app remains the previously owner-identified Streamlit deployment at `https://free-chat-app-9nu2lshqohmun5cuxenr2c.streamlit.app/` (Issue #79 comment [7411036431](https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-7411036431)); its current live branch/runtime mapping is still not independently reconciled because later runtime evidence conflicts. Do not create another app or confuse it with Production.
- The owner explicitly authorized a Test-only Streamlit setup action while preserving Production. That permission remains limited to Test. No production or Streamlit settings were changed in this turn.

### Route disposition
- Free local browser automation through standard GitHub Actions/Playwright: AVAILABLE and already established.
- Browser interaction against the authenticated Streamlit Community Cloud dashboard: NOT provided by that local workflow.
- Local Playwright Auth outcome is not a substitute for a hosted real Turnstile challenge, token delivery, hosted invalid/expired/replay rejection, or a fresh Production password-grant plus GET /user.
- No workflow was rerun, no browser credits consumed, no new credential/session captured, no Auth request, no provider call, no app creation/deletion/redeploy, no Secret or dashboard setting read/write, no Production change and no billing action occurred.
- G2 remains PARTIAL / OPEN; Public Beta remains NO-GO / BLOCKED.


## G2 continuation — latest 24-hour Supabase Auth correlation and Playwright root-cause review — 2026-12-04

### Governing-state revalidation
- Re-read this authoritative Baseline from `evidence/acceptance/20261202-1a9af6d-live-gate-review`; blob before this append: `af5e687ee4792e8b144e2a6acd760f17508731ac`.
- Re-read Issue #79. Latest actual comment before this update: [#7418018545](https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-7418018545).
- Production branch `gitops-v0.4-final` HEAD independently re-read from the branch commits page: `3c0da534c77477a90c8c26dbd0877269c719beea`.
- Test branch `security/g2-turnstile-captcha` HEAD independently re-read: `e25c56624b282b8eb01b56b38bf106d712a2449e`; exact-head AI Council CI #47370184485 is SUCCESS.
- PR #151 remains OPEN / DRAFT / UNMERGED, head `12b2d6ec434530b1a535eaab51c1247dfb2083c5`, based on Production HEAD `3c0da534...`; current review list is empty. No merge/deployment was performed.
- Repository is public. Standard `ubuntu-latest` Actions + Playwright remains the already verified no-cost local-browser route; it does not confer authenticated access to Streamlit Community Cloud settings or secrets.

### Fresh read-only Supabase Test Auth evidence — rolling 24 hours
- Test project `pidcepvwsezdrlhxqksg` has six Auth Audit `login` events with User-Agent `ai-council-g2-test-auth/1`. Each correlated with a password-grant `POST /auth/v1/token` HTTP 200 and a subsequent `GET /auth/v1/user` HTTP 200.
- These six marked successful password-grant traces occurred at approximately 11:55:55Z, 12:18:02Z, 12:26:23Z, 12:32:17Z, 13:47:59Z and 15:51:20Z on 2026-12-04. The corresponding Auth API records and Audit records correlate by request ID; no token, password, email, user UUID or IP was retained here.
- Critical hostname attribution: all six marked successful password grants and their matching Auth API records carry Referer `https://ai-council-supabase-pilot-test.streamlit.app/`. This is the legacy Pilot hostname, not the owner-identified G2 app hostname `https://free-chat-app-9nu2lshqohmun5cuxenr2c.streamlit.app/`.
- An exact-host query against the owner-identified G2 hostname for the same 24-hour window returned **zero Auth API rows**. Do not count the six successful Pilot traces as acceptance evidence for the current G2 Test deployment.
- The Test project showed 16 password-grant HTTP 400 `captcha_failed` records on the legacy Pilot Referer, plus nine HTTP 200 password-grant records overall. The six marker-bearing successes above are a subset of those nine. The 400 records are not independently classified as invalid/expired/replay-token test cases; the previously proven missing-token denial remains missing-token evidence only.
- A later refresh-token HTTP 200 / `GET /user` HTTP 200 on the same legacy Pilot host had the default `python-requests/2.34.2` audit marker and is session refresh, not a new marked password sign-in.

### Fresh read-only Production Auth evidence — rolling 24 hours
- Production project `wzhsilufajemyqtednie` showed six password-grant `POST /auth/v1/token` HTTP 400 records on Referer `https://free-chat-app-qmqyxzh2oe2n3qwcvqvpdh.streamlit.app`.
- The only successful Production Auth activity in this window was one refresh-token HTTP 200 and one `GET /auth/v1/user` HTTP 200. No fresh Production password-grant HTTP 200 was observed.
- No Production marker `ai-council-g2-production-auth/1` was present. PR #151, which adds that marker, is still Draft/unmerged; no Production change/deploy is implied by the log query.

### Local Playwright Auth job — source-level root cause
- Existing PR #151 browser run #47365543948 remains FAILED for its Auth UI job; its phone-viewport job is SUCCESS. It was not rerun.
- Read-only inspection of `tests/browser/test_supabase_auth_ui.py` shows the temporary local `.streamlit/secrets.toml` includes Test URL, publishable key, `SUPABASE_AUTH_ENABLED`, and a disposable session-encryption key, but does **not** include `SUPABASE_AUTH_CAPTCHA_SITE_KEY`.
- Read-only inspection of `supabase_streamlit_auth.py::_render_auth_captcha` shows that when the Sitekey is absent it returns `captcha_enabled=False` and status `not_configured`. The local UI flow therefore submits the password grant without `gotrue_meta_security.captcha_token`; the Test Supabase Auth project correctly rejects that request when hosted CAPTCHA enforcement is enabled. The browser log's generic Auth error is consistent with this configuration mismatch.
- This explains the local browser job's failure as an incomplete local test harness, not a failed/accepted real Turnstile challenge. It is not evidence of hosted Test acceptance, token expiry, replay rejection, or Production login. A real production Sitekey/Secret pair must not be replaced by Cloudflare dummy keys for acceptance evidence.
- No workflow was rerun. The failed run remains recorded as failure; successful phone viewport and exact-head CI were not repeated.

### Runtime / hostname reconciliation
- Earlier owner-supplied runtime snapshot in Issue #79 comment #7413414206 reported SHA `515ebaad9c39e88cd53c6cbaa41e6f23747f1d30` on the isolated app URL. A later runtime attestation `d5da4256d1481d757e3c8f66711505c440aeb45b` was independently attributed to legacy branch `test/supabase-auth-isolated-pilot`, which lacks the G2 diagnostic page and CAPTCHA token attachment.
- These deployment observations conflict and cannot be reconciled from GitHub source metadata alone. The exact G2 hostname currently has no correlated Auth events in the latest 24-hour Test log query. Current served branch/runtime SHA for the isolated G2 hostname remains **UNVERIFIED**.
- Owner previously reported a green Turnstile verification widget in Chrome (Issue #79 comment #7413154986). This remains owner-reported browser challenge completion only; it does not independently prove token handoff, Auth verification, or app-to-branch binding.

### G2 disposition and next controlled steps
- Source branch + exact-head CI: PASS.
- Legacy Pilot marked password login + matching `GET /user`: PASS for the legacy Pilot hostname only; NOT transferable to current G2 deployment.
- Current G2 hostname fresh valid-token password login + matching `GET /user`: NOT PROVEN (zero exact-host Auth rows in the reviewed window).
- Current G2 hosted invalid / expired / replay token denials: NOT PROVEN.
- Production fresh password-grant + matching `GET /user` with Production marker: NOT PROVEN.
- Test app branch/entrypoint/runtime SHA: CONFLICTING / UNVERIFIED; must be reconciled on the existing Test deployment, not by creating another app.
- The free GitHub Actions/Playwright path is available for local browser testing only; it cannot authenticate to or change Streamlit Community Cloud dashboard state. No connected free authenticated Streamlit session/API is available in this tool session. Public HTTP retrieval of the Test and Production Streamlit health URLs was inaccessible.
- G2 remains **PARTIAL / OPEN**; Public Beta remains **NO-GO / BLOCKED**. No false closure by inference.
- No Production source/ref/deployment, Streamlit app settings/secrets, Supabase/Cloudflare configuration, permissions, billing, application data, or provider APIs were changed. No Auth request was sent by this review. No paid browser/credit service was used.


## G2 continuation — fresh read-only Auth evidence and current blockers — 2026-12-04

### Governing references and branch state
- Re-read the authoritative Baseline; blob before this append: `a7db12946e6419579bf27eab7eca00ff2ac43303`.
- Latest Issue #79 comment before this append: [#7418458416](https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-7418458416).
- Production `gitops-v0.4-final` remains `3c0da534c77477a90c8c26dbd0877269c719beea`.
- Test `security/g2-turnstile-captcha` remains `e25c56624b282b8eb01b56b38bf106d712a2449e`; exact-head AI Council CI #47370184485 SUCCESS.
- PR #151 remains OPEN / DRAFT / UNMERGED at `12b2d6ec434530b1a535eaab51c1247dfb2083c5`, based on Production HEAD. No review or merge was performed.
- Both Supabase projects are currently ACTIVE_HEALTHY: Test `pidcepvwsezdrlhxqksg`; Production `wzhsilufajemyqtednie`.

### Fresh read-only Supabase log correlation (rolling 24 hours)
- Test project: marker `ai-council-g2-test-auth/1` correlated by Auth Audit request ID to **7** password-grant `POST /token` HTTP 200 login events. All seven are attributed to legacy Pilot Referer `https://ai-council-supabase-pilot-test.streamlit.app/`.
- Exact owner-identified G2 Test app Referer `https://free-chat-app-9nu2lshqohmun5cuxenr2c.streamlit.app/`: **zero** Auth API rows in the current 24-hour Test query. The seven Pilot successes are not G2-host acceptance evidence.
- Production app Referer `https://free-chat-app-qmqyxzh2oe2n3qwcvqvpdh.streamlit.app`: six password-grant `POST /token` HTTP 400 `captcha_failed`; one `GET /user` HTTP 200; one POST HTTP 204; one refresh-token HTTP 200. There is no fresh successful password grant in this evidence set.
- Production marker `ai-council-g2-production-auth/1`: zero correlated Audit/API rows because PR #151 is still unmerged. The successful `GET /user` and refresh event do not substitute for a fresh password-grant login.
- No passwords, access/refresh tokens, publishable keys, user IDs, emails, IP addresses, or raw provider response bodies were retained in this report.

### Existing workflow failures — read-only diagnosis, no rerun
- Run #47365543948: mobile viewport job SUCCESS; Auth UI Playwright job FAILURE. Its fixture omits `SUPABASE_AUTH_CAPTCHA_SITE_KEY`; source inspection confirms the local app therefore reports `not_configured` and submits no CAPTCHA token. This is a harness/configuration gap, not evidence of a real hosted Turnstile pass/fail.
- Run #47365544297: Test Auth/PostgREST config pinning PASS, then live Auth failed with `SupabaseAuthError`.
- Run #47365543907: Test project/secret-name validation PASS, then both refresh-token test identities returned HTTP 400.
- Run #47365544197: Test project/secret-name validation PASS, then both password-grant identities returned HTTP 400 `captcha_failed`.
- These failures are consistent with the Test project requiring CAPTCHA while the workflow requests do not carry a real Turnstile token. They were not rerun. The successful phone viewport and exact-head CI were not repeated.
- The Test branch contains `pages/98_G2_Turnstile_Diagnostics.py` and `g2_captcha_probe.py` logic for invalid, expired (310-second wait), first-use and replay-second-use cases. The page enforces the Test project URL/key fingerprint and keeps tokens in transient server session state. Presence in Git does not prove the Streamlit deployment is serving that branch.

### Remaining acceptance blockers
1. Reconcile the existing Test app's actual branch, entrypoint and served runtime SHA; do not create a duplicate app. The current G2 hostname has zero correlated Test Auth API events.
2. Execute and correlate the three hosted negative cases (invalid, expired, replay) against the Test project. Missing-token denials and legacy Pilot traffic are not substitutes.
3. Prove a successful valid-token Test login on the exact G2 hostname with password-grant HTTP 200, matching `GET /user` HTTP 200 and the Test marker.
4. Prove a fresh Production password-grant HTTP 200, matching `GET /user` HTTP 200 and Production marker after an independently authorized Production code review/deployment. PR #151 is not authorized for merge by this record.
5. Independently attest the served Production runtime SHA and source bundle against current Production HEAD `3c0da534...`.

### Execution boundary and disposition
- The free GitHub Actions + Playwright route remains the approved alternative to TinyFish for local browser tests on standard runners in this public repository. It does not authenticate to Streamlit Community Cloud or expose app settings/Secrets.
- The connected GitHub Actions interface available in this session is read-only for workflow runs and does not expose workflow_dispatch. No workflow dispatch, rerun, hosted Auth request, browser-credit action, app creation/deletion/redeploy, Secret/config change, Production mutation, merge, billing change, or provider API call was made.
- **G2 remains PARTIAL / OPEN. Public Beta remains NO-GO / BLOCKED.** No evidence has been promoted across hostnames or environments.


## G2 continuation — PR #151 merged and post-merge verification — 2026-12-04

### Authorized merge and production source identity
- The owner explicitly authorized merging PR #151 in this conversation. The Draft was marked Ready for Review, then squash-merged successfully at 2026-12-04 17:18:38Z.
- PR: https://github.com/Mamoussa1966/free-chat-app/pull/151
- Merge commit: `d1750b81006d06c01e3b1380a09faf5057d81c5f`.
- Production branch `gitops-v0.4-final` now resolves to that merge commit: comparing from prior Production HEAD `3c0da534c77477a90c8c26dbd0877269c719beea` reports ahead_by=1, behind_by=0, total_commits=1.
- The merge contains five files: scoped Auth User-Agent markers in `supabase_auth.py`, Test-only pinned probe `g2_captcha_probe.py`, two test updates/additions, and the G2 acceptance contract. No Supabase/Cloudflare settings or secrets were changed. No manual Streamlit deployment was triggered; served runtime identity remains independently unverified.

### Exact merge-commit CI
- AI Council CI #47385605800: SUCCESS.
- HOTFIX164.17 Per-Request Bridge Runtime Proof #47385605773: SUCCESS.
- HOTFIX164.16 Bridge Runtime Evidence Closure #47385605764: SUCCESS.
- HOTFIX164.15 Regression and Final Closure Gate #47385606824: release validator/full regression/ZIP round-trip job SUCCESS; conditional publish-after-final-closure job SKIPPED (not a failure and not a publication).
- No workflow was manually rerun. These code/release checks do not substitute for live CAPTCHA/Auth acceptance.

### Existing PR-head integration results retained without relabeling
- Exact PR-head AI Council CI #47365543930: SUCCESS; local Supabase RLS tests #47365544323: SUCCESS.
- Live Test Auth #47365544297, refresh-token acceptance #47365543907, backup/restore acceptance #47365544197, and mobile Auth UI job in #47365543948 remain recorded as FAILURE. The mobile viewport job in #47365543948 was SUCCESS.
- The previously documented Auth UI fixture omission of `SUPABASE_AUTH_CAPTCHA_SITE_KEY` explains the no-token CAPTCHA failure in the local browser harness. Do not count these failed live integration runs as proof of hosted Turnstile outcomes; none was rerun.

### Post-merge read-only Supabase log check
- Read-only log window began at merge time `2026-12-04T17:18:38Z` and ended at query time.
- Production project `wzhsilufajemyqtednie`: zero `ai-council-g2-production-auth/1` matches in `auth_logs` and `auth_audit_logs`; no post-merge Production password-grant success is proven.
- Test project `pidcepvwsezdrlhxqksg`: zero post-merge Auth API/Auth Audit rows correlated to `ai-council-g2-test-auth/1`.
- Earlier successful Test events from the legacy Pilot hostname remain non-transferable to the owner-identified G2 hostname. No credentials, tokens, email addresses, account IDs, IPs, or raw Auth response bodies were retained.

### G2 decision after merge
- Auth trace code and redacted Test-only probe are merged; exact merge-commit regression and Bridge gates are green.
- Still NOT PROVEN: actual existing Test Streamlit app branch/entrypoint/served SHA; hosted invalid-token, expired-token and replay-token denials; successful valid-token Auth password grant plus matching `GET /user` on the exact G2 Test hostname; fresh Production password grant HTTP 200 plus matching `GET /user` with the Production marker; served Production runtime SHA/source bundle matching this merge SHA.
- No post-merge Auth request, provider API call, workflow rerun/dispatch, Streamlit dashboard/configuration/Secret change, Supabase/Cloudflare setting change, billing/permission action, or manual deployment was performed.
- **G2 remains PARTIAL / OPEN. Public Beta remains NO-GO / BLOCKED.** This merge is an instrumentation milestone, not G2 closure.


## G2 continuation — Test diagnostics navigation correction and exact-head CI — 2026-12-04

### Test-only source correction
- Owner explicitly authorized a correction limited to the existing Test branch `security/g2-turnstile-captcha`; no Production change, deployment, merge, Secret/configuration mutation, billing/permission action, or provider API call was authorized or performed.
- Initial attempt to change the frozen `app.py` entrypoint was rejected by the repository's release-identity guard. That attempt was reverted; `app.py` was restored to its original blob `c1bc6b6edde5b7edd3eaed54cb339e3e06c51206`.
- Final correction is only in `main.py`, before `ensure_supabase_auth(st)` can return for an unauthenticated session. It renders a `st.page_link` to `pages/98_G2_Turnstile_Diagnostics.py` only when Auth is explicitly enabled and both the exact Test project URL and pinned publishable-key fingerprint validate. All other/missing/mismatched configurations fail closed and show no diagnostics link.
- Final Test branch HEAD: `2d8670a0e133145d24d65323a50fad15693397b5`. The `app.py` entrypoint remains unchanged.
- Exact-head AI Council CI run [#47409329878](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47409329878): SUCCESS; regression suite **1,196 passed / 3 skipped / 0 failed**; ZIP/package step completed in the same successful job.
- Production `gitops-v0.4-final` remains `d1750b81006d06c01e3b1380a09faf5057d81c5f`; this correction was not merged or applied to Production.

### Remaining live verification
- GitHub source and exact-head CI now PASS for the navigation correction. The existing Streamlit Test deployment's actual branch/entrypoint/served SHA has not been independently read back. Do not claim the link is visible until the owner confirms the existing Test app has picked up the branch commit.
- After the link is visible, use only the existing Test app and Test project to run the hosted invalid-token, expired-token (310+ seconds), and replay cases from the diagnostics page. Do not copy or expose CAPTCHA tokens. Correlate each redacted outcome to Test Auth/API logs and the exact G2 hostname.
- Production hosted Auth sub-gate was previously recorded PASS in the latest Issue #79 evidence; no further Production login is requested. Overall G2 remains PARTIAL / OPEN pending Test hosted identity and Test-only CAPTCHA cases. Public Beta remains NO-GO / BLOCKED.
- No Auth request, app redeploy action, Streamlit setting/Secret change, Supabase/Cloudflare configuration change, Production mutation, workflow rerun/dispatch, paid browser action, or model-provider API call occurred during this correction.


## G2 continuation — owner-provided CAPTCHA probe report correlated to Supabase logs — 2026-12-04 20:23–20:29 UTC

### Redacted probe report (owner-provided)
- The owner supplied a report with schema `ai-council-g2-captcha-probe-report/v1`, target `isolated-test-project`, six results, and all six self-reported `acceptance=PASS`.
- Three invalid-token attempts returned HTTP 400 `captcha_failed` / `CAPTCHA_REJECTED`.
- Replay first-use returned HTTP 400 `invalid_credentials` / `CAPTCHA_ACCEPTED_CREDENTIALS_REJECTED`, consistent with the intentionally invalid credentials being rejected after CAPTCHA acceptance.
- Replay second-use returned HTTP 400 `captcha_failed` / `CAPTCHA_REJECTED`; report records a 94-second replay delay.
- Expired-token attempt returned HTTP 400 `captcha_failed` / `CAPTCHA_REJECTED` at token age 336 seconds (greater than the 310-second wait requirement).
- The report states no Auth users or application data were created, no raw responses/tokens/credentials were exported, and provider API calls were zero.

### Independent Test-project log correlation
- Read-only Supabase Test unified logs were queried for the six exact request IDs in the report during 2026-12-04 20:20–20:32 UTC. All six correlated to Test project `pidcepvwsezdrlhxqksg`, Auth password-grant `POST /auth/v1/token`, and User-Agent `ai-council-g2-test-auth/1`.
- The invalid-token requests were rejected with Cloudflare/Supabase error detail `invalid-input-response`.
- The replay-second request was rejected with `timeout-or-duplicate`; the expired-token request was also rejected with `timeout-or-duplicate`.
- The replay-first request returned `invalid_credentials`, confirming the request passed CAPTCHA verification before the deliberately invalid credentials were rejected.
- **Critical hostname mismatch:** all six matching Auth log entries have Referer `https://ai-council-supabase-pilot-test.streamlit.app/`, the legacy Pilot hostname. None is attributed to the owner-identified current G2 Test hostname `https://free-chat-app-9nu2lshqohmun5cuxenr2c.streamlit.app/`.

### Acceptance disposition
- Supabase Test CAPTCHA behavior for the six supplied probes: **PASS, independently correlated to Auth API logs**.
- Current G2 Test hosted CAPTCHA cases: **NOT PROVEN** because the correlated requests came from the legacy Pilot hostname, not the current G2 hostname.
- This report does not prove the current G2 Streamlit app's served branch/entrypoint/runtime SHA or its valid-token login plus matching `GET /auth/v1/user`.
- Do not repeat these six tests. First reconcile the existing G2 app's actual branch/entrypoint/runtime and ensure subsequent evidence is generated on the exact G2 hostname.
- No production code/ref/deployment, Supabase settings/secrets, Cloudflare configuration, billing, permissions, Auth users, application data, or provider APIs were changed by this review.
