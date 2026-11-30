# AI Council — Authoritative Acceptance Baseline (2026-11-30)

> This is the current durable engineering baseline. It supersedes earlier progress summaries and older status text where those conflict. Verify the linked exact-run evidence before changing a completed item. Do not repeat successful tests unless source/configuration changes or a real regression occurs.

## Source of truth
- Repository: `Mamoussa1966/free-chat-app`
- Production branch: `gitops-v0.4-final`
- Production HEAD (verified 2026-11-30): `487fd1d24d8cac2180a76102725ef4c5a8e07569`
- Branch is protected.
- Frozen provider/core identity: `V22.1-HOTFIX123.2-SINGLE-REQUEST-DETERMINISM-LIVE-CASCADE`.
- Application release identity: `HOTFIX164.30 — DEPLOYED-COMMIT-BOUND LIVE CLOSURE`.
- This ledger is stored on evidence-only branch `evidence/hotfix16430/20261130-487fd1d-live`; it is not a production commit.

## Non-negotiable engineering constraints
- $0 only. No paid API/provider, paid fallback, local engine, dynamic model discovery, billing change, paid runner top-up or project upgrade.
- Official provider APIs only, explicit Free-model allowlists, no implicit dispatch to unselected providers.
- Production writes, Auth/RLS changes, operator enrollment changes, secrets changes and Worker deployment require a specific verified defect and a safe isolated plan; none is authorized by this ledger.
- Never place secrets, passwords, OTPs, API tokens, JWTs, refresh tokens or cookies in chat, logs, commits or reports.
- Read-only diagnostics must not create Message/Request/Round/Bridge records or trigger provider calls.
- Never repeat a successful live test only to generate a newer timestamp.

## Verified complete — production deployment closure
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
- PR #129 (live 20,000-character mobile composer boundary and collapsed-audit browser acceptance) was explicitly reviewed and squash-merged into `gitops-v0.4-final` on 2026-11-30 as production commit `8768e4abcfc133717ff7fe423e05485de8e0bd17`; it is included in production. It uses Streamlit 1.66.1 native `max_chars=MAX_PROMPT_CHARS` inside the form, with the existing independent server-side guard retained. Exact-head acceptance results: Mobile UI browser run [#46482384351](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46482384351) SUCCESS; `pytest -q tests/browser/test_mobile_acceptance.py` reports `1 passed in 5.91s` at simulated viewport 390×844. The test validated the built-in live `20000/20000` counter, rejection of an extra character, all three technical audit `<details>` panels closed by default, harmless local send, composer clearing and no horizontal overflow. Auth UI/login/restore/account-switching in the same run also SUCCESS. Virtual-microphone browser run [#46482384377](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46482384377) SUCCESS. Isolated local Supabase RLS/two-account tests [#46482384435](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46482384435) SUCCESS, including local stack teardown. Exact-head AI Council CI [#46482384595](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46482384595) SUCCESS, including the full regression suite, frozen HOTFIX164.30 identity, release ZIP integrity, SHA-256 sidecar and artifact upload. Dependabot compatibility was skipped by workflow conditions and is not a required acceptance gate. Earlier failures were from preceding attempts/heads and are superseded for current-head acceptance. These results prove simulated browser/device-viewport acceptance only; physical Android Chrome acceptance remains separately NOT_PROVEN. Do not merge or deploy PR #129 without deliberate review/release decision and physical-device acceptance.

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

## Physical Android Chrome acceptance — live production verification (2026-11-30)
- User confirmed the existing production Supabase Auth sign-in succeeded and prior conversations were restored; do not repeat account-creation, password-reset or history-restoration work.
- After the Streamlit Community Cloud reboot, the live app displayed `git_rev_parse_HEAD=8768e4abcfc133717ff7fe423e05485de8e0bd17`, matching the exact protected production branch HEAD for `gitops-v0.4-final`.
- On the physical Android Chrome session, the native Streamlit character counter is now visible and changes while the user types. The user further confirmed the counter turns red when it reaches 20,000. This closes the previously failing physical live-counter visibility/update check and confirms the deployed frontend is behaving differently from the stale Python caption on the prior SHA.
- The production fix is PR #129, squash-merged as `8768e4abcfc133717ff7fe423e05485de8e0bd17`. It adds Streamlit's native `max_chars=MAX_PROMPT_CHARS` (20,000) and explanatory help text; the independent server-side `len(prompt) > MAX_PROMPT_CHARS` guard remains before continuation lookup, Request allocation, Round/Bridge creation and provider dispatch.
- Post-merge checks succeeded: AI Council CI [#46488759161](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46488759161), mobile UI acceptance [#46488759567](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46488759567), HOTFIX164.15 [#46488759184](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46488759184), HOTFIX164.16 [#46488759213](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46488759213), HOTFIX164.17 [#46488759281](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46488759281), and voice smoke [#46488759175](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46488759175).
- Exact-head automated mobile browser check at simulated viewport 390×844 verifies `20000/20000`, refuses an additional character, keeps all three technical audit panels collapsed by default, and checks no horizontal overflow. This is automated browser proof, not physical-handset proof for those remaining interactions.
- The user's physical observation confirms the live counter updates and shows the red boundary state at 20,000. It does not by itself prove that a physical keystroke at position 20,001 is rejected. Do not describe that specific handset check as completed until separately reported.
- No AI Council provider call is needed for these checks. No production Auth/RLS, conversation data, provider policy, Cloudflare Worker, secrets or billing configuration was changed by PR #129.

## The only remaining tracked acceptance gate
- [ ] Complete the remaining physical Android Chrome smoke: verify one extra keystroke after 20,000 is refused, multiline composer/touch interaction, all three technical audit panels collapsed by default, and no horizontal overflow. Authentication/history restoration, deployed SHA match, and live counter visibility/update/red boundary at 20,000 are now user-reported PASS. No AI provider call or production conversation-data mutation is necessary.
- The current automated phone-viewport browser and unit tests are useful evidence but are not a substitute for physical handset testing. This cannot be truthfully marked PASS by a server-side test alone.

## Resume instructions for future sessions
1. Read this file first, then [Issue #79](https://github.com/Mamoussa1966/free-chat-app/issues/79), then inspect only newer evidence tied to the current production SHA.
2. Treat the exact production HEAD above as authoritative until GitHub reports a newer `gitops-v0.4-final` commit.
3. Do not ask the user to repeat completed Supabase credentials, password reset, backup, restore, Gemini, Cloudflare, Auth refresh, RLS, Worker Admin denial or HOTFIX164.30 closure tasks.
4. Continue from the one remaining physical Android acceptance gate and any new exact-head regressions. Do not merge or deploy unrelated Draft PRs.
