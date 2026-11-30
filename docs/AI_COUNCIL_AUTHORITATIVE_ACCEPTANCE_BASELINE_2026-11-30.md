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
- HOTFIX164.30 deployed-commit closure for SHA `8768e4abcfc133717ff7fe423e05485de8e0bd17` remains **NOT_PROVEN** until fresh, read-only app-generated evidence is bound to this exact SHA and the independent closure workflow passes. Do not reuse the evidence JSON or closure result from prior SHA `487fd1d...`.

## The remaining tracked acceptance gates
- [x] Production runtime displays merge SHA `8768e4abcfc133717ff7fe423e05485de8e0bd17` and the native Streamlit counter is loaded after the app reboot.
- [x] On physical Android Chrome, the native counter updates while typing, turns red at 20,000 characters, and rejects the attempted 20,001st character without sending the message.
- [x] On physical Android Chrome, verify multiline composer behavior: user entered four lines and confirmed that moving to the next line works.
- [x] On physical Android Chrome, verify all three technical audit panels (HOTFIX118, Conversation Runtime / Provenance, V23 Security / Context / Platform Audit) are collapsed by default on page load without interaction.
- [x] On physical Android Chrome, verify the page fits within the phone viewport and scrolls vertically only, with no horizontal overflow.
- [ ] Generate fresh read-only HOTFIX164.30 deployment evidence JSON from the restarted app using the two existing canonical strict-live Bridge Requests. Do not create Requests/Rounds/Bridges or call providers. A dedicated evidence-only branch has already been created from exact production SHA `8768e4abcfc133717ff7fe423e05485de8e0bd17`: `evidence/hotfix16430/8768e4a-20261130-android-acceptance`. The remaining action is to export the JSON from the authenticated app session and provide the file; committing that single file to this branch triggers the independent closure workflow.

## Resume instructions for future sessions
1. Read this file first, then [Issue #79](https://github.com/Mamoussa1966/free-chat-app/issues/79), then inspect only newer evidence tied to the current production SHA.
2. Treat `8768e4abcfc133717ff7fe423e05485de8e0bd17` as the current production HEAD until GitHub reports a newer `gitops-v0.4-final` commit.
3. Do not ask the user to repeat completed Supabase credentials, password reset, backup, restore, Gemini, Cloudflare, Auth refresh, RLS, Worker Admin denial or the historical HOTFIX164.30 closure on SHA `487fd1d...`.
4. Continue from the live deployment/runtime SHA check, physical Android counter check and fresh HOTFIX164.30 evidence gate. Do not merge or deploy unrelated Draft PRs.
