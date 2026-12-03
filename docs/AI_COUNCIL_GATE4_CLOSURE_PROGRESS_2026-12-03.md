# Gate 4 closure progress — 2026-12-03

## Current decision

**G4 remains OPEN.** The implementation and isolated CI are ready, but Production does not yet contain the new identity guard and the owner's GitHub OAuth identity is not linked to the existing enabled Worker Admin Auth UUID. A passing PR is not Production identity proof.

## Exact current identities

- Production branch: `gitops-v0.4-final`
- Production HEAD re-read: `6765185346f7c27609241e95908baab6ee94ad7a`
- Evidence branch: `evidence/acceptance/20261202-1a9af6d-live-gate-review`
- PR #147: OPEN / DRAFT / UNMERGED; exact current head `fa01c80ada3c917ca29770ceb1c602487a093d89`; base is exact current Production HEAD `6765185346f7c27609241e95908baab6ee94ad7a`.
- PR #147 has no submitted reviews or inline review threads at this checkpoint.

## Exact-head isolated acceptance — PR #147

All completed runs below target PR head `fa01c80ada3c917ca29770ceb1c602487a093d89`:

- Push AI Council CI [#47089899660](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47089899660): SUCCESS.
- Pull-request AI Council CI [#47089910442](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47089910442): SUCCESS; **1,172 passed / 3 skipped**; release candidate ZIP and SHA-256 sidecar validated.
- Supabase RLS [#47089910413](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47089910413): SUCCESS. The isolated local Supabase stack started, `supabase db reset` applied the tracked migrations including `20261203103400_worker_admin_owner_github_identity_gate.sql`, and pgTAP completed **2 files / 50 tests / all successful**. The local stack was stopped. This is local CI evidence only.
- Supabase Auth live acceptance [#47089910390](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47089910390): SUCCESS against the dedicated test project; signup phase skipped.
- Supabase Auth refresh-token acceptance [#47089910479](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47089910479): SUCCESS.
- Mobile/Auth browser smoke [#47089910409](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47089910409): SUCCESS.
- Dependabot Python compatibility [#47089910496](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47089910496): SKIPPED, not PASS.

Earlier failed run #47089725732 targeted an older PR head and was superseded by the later exact-head SUCCESS runs above. No need to rerun successful current-head tests unless code changes or a regression occurs.

## Production read-only verification

The latest connected Supabase Production reads remain strictly read-only:

- Enabled Worker Admin operators: **1**.
- GitHub identities with `provider_id='319539287'`: **0**.
- Same-Auth-UUID match between the enabled operator and the owner's GitHub identity: **0**.
- New owner identity migration `20261203103400`: **NOT APPLIED**.
- `public.cloudflare_worker_admin_identity_preflight()`: absent.
- `private_cloudflare.worker_admin_owner_identity_guard(uuid)`: absent.
- Production migration history still ends at already-applied `20261202091508`.

The protected Auth configuration report #47082315063 previously proved GitHub Provider enabled, Client ID configured, Manual Identity Linking enabled and `READY_FOR_OWNER_OAUTH`. That remains configuration-only proof and is not an identity-link event.

## Required dependency and deployment boundary

PR #145 is still OPEN / UNMERGED. Its source-reconciliation branch head is `4707563d0ba80c11d761accbac1cea3ec26896b2`, based on stale commit `1a9af6d76a43a5f4d82411f89fd79432d0a2809e`. Compared with current Production it is 3 commits ahead and 1 behind. It restores source for migration `20261202091508`, already applied in Production. That migration must never be re-applied. Reconcile this source on the current Production base before preparing the new migration deployment.

PR #147 adds the new migration `20261203103400_worker_admin_owner_github_identity_gate.sql` and the owner-bound PKCE flow. It is not deployed and the new migration is not applied to Production. The merge/deployment sequence must be controlled so the old Worker Admin UI is not left calling a newly guarded dispatcher without the linking UI. The migration enforces the owner identity check before the existing private dispatcher; until the correct GitHub identity is linked, Worker Admin dispatch is expected to fail closed.

## Exact remaining G4 closure criteria

1. Reconcile the already-applied `20261202091508` migration source into the current governed Production migration tree; do not edit or replay that migration.
2. Complete review and separately authorized controlled merge/deployment of the PR #147 app code and new migration. Do not bypass migration history or use direct SQL as a substitute.
3. The owner must sign into the existing Supabase Auth account proven by the sole-operator preflight, start the link from the deployed Worker Admin page, confirm GitHub shows account `Mamoussa1966`, and personally approve.
4. Run a fresh protected Production read-only acceptance proving exactly one `auth.identities` GitHub row with provider ID `319539287` and the same Auth UUID as the existing enabled operator.
5. Verify the deployed dispatcher positive and negative paths: the linked owner is allowed subject to the existing operator/AAL2/action restrictions; a different Auth UUID or wrong/missing GitHub identity is denied and audited. Only then close G4.

No provider identity or operator row may be inserted manually to simulate OAuth. The Client Secret, passwords, OAuth code, access/refresh tokens and cookies must never be shared in chat or logs.

## Safety and release status

This checkpoint made no Production Auth, identity, database, operator, RLS, dispatcher, Worker, billing, permissions, secret, deployment or migration changes. No PR was merged. The connected read-only Production SQL queries made no changes. Strict $0 and no provider inference remain mandatory.

The controlling release matrix remains G2, G4 and G9 OPEN. G4 is **implementation/isolated-validation PASS; Production owner identity and deployed dispatcher proof OPEN**. Public Beta remains NO-GO until all remaining gates satisfy their recorded acceptance evidence.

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


## ADDITIONAL PRODUCTION DISPATCHER NEGATIVE-PATH PROBE (2026-12-03)

This probe was performed after the merged G4 migration and guard were confirmed in Production. It does **not** close G4.

- Using a transaction with `SET LOCAL ROLE authenticated` and JWT claim settings bound from the existing sole enabled Worker Admin operator, `public.cloudflare_worker_admin_identity_preflight()` returned **true**. This confirms the current Auth UUID is the sole enabled operator for the preflight contract.
- In the same authenticated-role context, the actual Production database function `public.cloudflare_worker_admin_dispatch('list', NULL, '{}', NULL, ...)` returned:
  `{"ok":false,"code":"admin_access_denied","reason":"owner_github_identity_required","request_id":"b74e3c3a-4cf2-49b6-9d40-000000000147"}`.
- This is a Production SQL/function-level negative-path result under the `authenticated` database role. It is **not** an external PostgREST HTTP call, not a Streamlit browser test, and not a positive owner-identity allow-path test.
- The transaction was rolled back intentionally. A subsequent read-only lookup found **zero** persisted audit rows for the probe request ID; no durable test audit row or other data mutation remains.
- The Production identity query still returns one enabled operator, zero GitHub identities with provider ID `319539287`, and zero same-Auth-UUID matches. No identity was inserted or operator changed.
- The positive dispatcher path remains untested until the owner completes GitHub OAuth in the existing authenticated sole-operator session. The Streamlit runtime SHA also remains UNVERIFIED; the post-merge publish-only job was SKIPPED and the public app URL could not be fetched from this verification environment.

**G4 remains OPEN.** Do not substitute the SQL-role denial result for owner OAuth, same-UUID evidence, the deployed HTTP allow/deny checks, or the live app runtime attestation.


## LATEST G4 REVALIDATION — direct GitHub + Supabase read-only confirmation (2026-12-03)

This checkpoint re-reads Production after the PR merges and migration application recorded above. It does **not** close G4.

### GitHub merge and production source
- Evidence-only branch at start of this revalidation: `f0c82ecad6c746298b61a71d3b113ed7f0e7b1dd`.
- Production branch `gitops-v0.4-final` was fetched directly from GitHub and still points to `84ffb37c803b61ae571e361848de3a83caf3a78d`.
- GitHub PR API independently confirms PR #145 CLOSED/MERGED at `4b56757c543a9cb340b700df2dd5c74357821617`, PR #147 CLOSED/MERGED at `65f9b7c56e81232acc8f920d789fbe263ceb069e`, and PR #148 CLOSED/MERGED at `84ffb37c803b61ae571e361848de3a83caf3a78d`.
- PR #145 source reconciliation is complete. The historical migration `20261202091508` was not re-applied.
- The production push workflow `#47095076031` completed SUCCESS for validator/regression and release ZIP round-trip; its separate job `Publish only after explicit final-closure evidence` completed as **SKIPPED**. Post-merge AI Council CI `#47095076077`, HOTFIX164.16 `#47095076038`, and HOTFIX164.17 `#47095076207` completed SUCCESS.
- Accordingly, GitHub source is merged, but the live Streamlit runtime SHA and publish step remain **UNVERIFIED**. Do not equate a successful release validator or source HEAD with a live application deployment.

### Supabase Production — fresh read-only state
- Project `wzhsilufajemyqtednie` is `ACTIVE_HEALTHY`.
- Current migration history lists `20261202091508`, `20261203103400`, and `20261203111618`. Both G4 migration versions are present; no migration was applied during this revalidation.
- Fresh SQL returned exactly one enabled Worker Admin operator, zero GitHub identities for provider `github` / provider ID `319539287`, and zero same-Auth-UUID matches.
- The catalog confirms `public.cloudflare_worker_admin_dispatch(p_operation text, p_worker_name text, p_payload jsonb, p_confirmation text, p_request_id uuid)` exists as SECURITY INVOKER; execute is granted to `authenticated`, not `anon` or `service_role`.
- `public.cloudflare_worker_admin_identity_preflight()` exists as SECURITY INVOKER; execute is granted to `authenticated`, not `anon` or `service_role`.
- `private_cloudflare.worker_admin_owner_identity_guard(p_request_id uuid)` exists as SECURITY DEFINER; execute is granted to `authenticated`, not `anon` or `service_role`.
- The public dispatcher negative path remains evidenced by the earlier transactionally rolled-back SQL-role probe returning `admin_access_denied / owner_github_identity_required`; this is not external PostgREST or browser evidence and does not prove the owner positive path.
- The database-session setting `pgrst.db_schemas` was NULL and is not a reliable substitute for Supabase Dashboard's exposed-schema setting. Whether `private_cloudflare` is absent from Settings → API → Exposed schemas remains **UNVERIFIED**.

### Closure blockers and owner action
- Owner OAuth consent has not been observed in this checkpoint. The owner GitHub identity count remains zero, so there is no valid same-Auth-UUID link to accept.
- The owner must open the live app in their own browser: https://free-chat-app-qmqyxzh2oe2n3qwcvqvpdh.streamlit.app/
- Sign into the existing Supabase Auth account that the sole-operator preflight confirms. Start Worker Admin → Link GitHub. On GitHub consent, verify the account is exactly `Mamoussa1966` before authorizing.
- Never send password, OAuth Client Secret, authorization code, access/refresh token or browser cookie to ChatGPT. Do not insert a synthetic Auth identity, manually adjust the operator table, or bypass the application linking flow.
- After the owner completes consent, obtain a fresh protected/read-only query proving exactly one GitHub identity with provider ID `319539287` on the same Auth UUID as the enabled operator; then complete deployed authenticated HTTP/PostgREST positive and negative Dispatcher acceptance.
- Verify in Supabase Dashboard that `private_cloudflare` is not an exposed PostgREST schema. Obtain a Streamlit runtime attestation binding the served app to Production commit `84ffb37c803b61ae571e361848de3a83caf3a78d`.
- No GitHub Actions dispatch control or Streamlit publish control is available in the connected tools in this session; the workflow's publish-only job was skipped. No paid browser credits were used. No production writes, identity/operator changes, new migration, deployment, secret change, or new dispatcher probe occurred during this revalidation.

**Disposition: G4 = OPEN.** Source reconciliation, PR merges, migration application, dispatcher enforcement, and SQL-role denial behavior are evidenced. Owner OAuth, same-UUID identity binding, external dispatcher allow-path, exposed-schema setting, and live Streamlit runtime SHA remain unproven. G2/G4/G9 remain OPEN; Public Beta remains NO-GO; strict $0 and no-secrets rules remain in force.


## LATEST OWNER-LINK + PRODUCTION DISPATCHER ACCEPTANCE — 2026-12-03 (after owner consent)

This checkpoint supersedes the prior owner-action statements above. The owner completed the GitHub consent flow personally in the existing Worker Admin browser session. Production was only read; no operator, Worker, policy, version, deployment, secret, billing or Auth configuration was changed by this verification.

### Owner identity binding — Production PASS
- Supabase Auth audit log records `identity_linked` at `2026-12-03T12:02:01Z`, provider `github`, provider ID `319539287`, actor equal to the existing operator Auth UUID.
- The linked identity data reports GitHub username `Mamoussa1966`.
- Fresh read-only Production SQL: exactly one enabled Worker Admin operator; exactly one owner GitHub identity globally for provider ID `319539287`; exactly one such identity on the enabled operator's same Auth UUID; exactly one GitHub identity total on that Auth UUID. No UUID value is copied into this public evidence note.
- The public sole-operator preflight returns true for that same current Auth session.
- The Production app page supplied by the owner after reload displays runtime checkout SHA `84ffb37c803b61ae571e361848de3a83caf3a78d`, exactly matching the direct GitHub Production branch ref `gitops-v0.4-final`.

### Deployed dispatcher positive path — PASS
- Owner supplied the successful Worker Admin `list` response: `ok=true`, request ID `ae62bdca-59ff-4db9-8270-98564eb95a65`.
- The response listed exactly one allowlisted Worker: `ai-council-cloudflare-canary`, environment `staging`; it is an inspection/list operation only.
- Supabase logs independently show a POST to `/functions/v1/cloudflare-worker-admin` followed by the deployed PostgREST RPC `/rest/v1/rpc/cloudflare_worker_admin_dispatch`, HTTP 200, for the same authenticated operator UUID after the identity-link event.
- Supabase Edge Function `cloudflare-worker-admin` is ACTIVE version 2 with `verify_jwt=true`. Its deployed `index.ts` is byte-identical to Production Git source (Git blob `b6464b3383e94dd9243b43077905b3b59fb65d82`). The function uses only a publishable/anon key and forwards the caller's own user JWT to the RPC; no service-role key is used.

### Deployed dispatcher negative path — PASS
- Before GitHub identity linking, the existing authenticated operator's real Edge Function request received HTTP 403 at `2026-12-03T12:00:18Z`. The matching durable Production audit entry is `gateway_denied:owner_github_identity_required`, internal status 403, `api_success=false`, actor = the same enabled operator.
- The Auth audit `identity_linked` event occurred at `12:02:01Z`; the later positive call succeeded at approximately `12:13:01Z`. This demonstrates the intended fail-closed transition: no owner identity → deny; exact owner identity linked → allow list.
- A separate read-only SQL-role probe after linking, using a different/non-enrolled UUID claim, returned `operator_preflight=false` and `admin_access_denied / owner_github_identity_required`; transaction rolled back and no probe audit row persisted. No synthetic Auth identity was created.

### Role boundary — Production PASS; exposed-schema setting still needs owner confirmation
- `anon`: no USAGE on `private_cloudflare`, no EXECUTE on the private dispatcher.
- `authenticated`: USAGE and EXECUTE on the single private dispatcher are granted as required by the SECURITY INVOKER public wrapper.
- `service_role`: no USAGE on `private_cloudflare`, no EXECUTE on the private dispatcher.
- This grant check does **not** prove the Supabase Dashboard's Data API → Exposed schemas value. The PostgreSQL session setting `pgrst.db_schemas` is not a substitute.
- Because authenticated has schema USAGE and EXECUTE on the private implementation, `private_cloudflare` must remain absent from the Data API Exposed schemas. The direct project setting remains **UNVERIFIED** until the owner checks the setting in the Supabase Dashboard. No config change is requested or authorized by this checkpoint.

### Current G4 disposition
- Owner OAuth + exact same-Auth-UUID link: PASS.
- Live Streamlit runtime SHA match: PASS (owner-supplied post-reload runtime screen + direct Production ref).
- Deployed authenticated dispatcher positive list: PASS.
- Deployed authenticated dispatcher missing-owner-identity denial and audit: PASS.
- Different/non-enrolled identity SQL denial: PASS (transaction rolled back).
- Production Edge Function version/JWT/source parity: PASS.
- `private_cloudflare` absent from Supabase Data API Exposed schemas: **UNVERIFIED — final blocker**.

**G4 remains OPEN** until the owner confirms, read-only, that `private_cloudflare` is not listed in Supabase Dashboard → Settings → API → Exposed schemas. Do not add it. Once confirmed absent, perform a fresh read-only recheck and then update the acceptance baseline and Issue #79 to G4 CLOSED. G2 and G9 remain OPEN; Public Beta remains NO-GO. Strict $0, no secrets in chat, and no production configuration mutations remain mandatory.

### Source and release continuity
- Production HEAD remains `84ffb37c803b61ae571e361848de3a83caf3a78d`; PR #145/#147/#148 remain merged, with the post-merge CI results in the preceding section.
- Open PRs were re-read. PR #143 is still open on stale Production base `f055100b...`; #136/#135/#134/#133 are based on prior Production `20c0a34...`; #128/#127/#118/#112 also remain unmerged on historical bases. None was changed or merged during this checkpoint.
- No Workers API action, deploy, rollback, upload, policy change, Auth setting change, migration, production SQL write, provider inference, billing change, paid tool/credit, or production secret change was performed.


## FINAL G4 CLOSURE — owner-confirmed Data API schema boundary (2026-12-03)

This section supersedes every earlier statement in this note that G4 remains open or that exposed-schema confirmation is unverified.

### Supabase Dashboard evidence — PASS
- The owner opened the Production project's Data API → Settings page at `/project/wzhsilufajemyqtednie/integrations/data_api/settings`.
- The page reports `2 of 3 schemas exposed`.
- The displayed Exposed schemas are exactly `public` and `extensions`. `private_cloudflare` is not listed or selected.
- The owner supplied the rendered page content directly in this conversation on 2026-12-03. This is the requested Dashboard-level evidence; the database-session `pgrst.db_schemas` value was not used as a substitute.
- No setting was edited. The owner did not press Save or Harden Data API. No production API configuration change occurred.

### Fresh read-only Production revalidation after owner confirmation
- Production project `ai-council-storage-prod` remains ACTIVE_HEALTHY.
- Production branch `gitops-v0.4-final` remains at `84ffb37c803b61ae571e361848de3a83caf3a78d`.
- Enabled Worker Admin operators = 1.
- Enabled operator UUID matches the owner-linked session = 1.
- GitHub identity rows for provider ID `319539287` = 1.
- Exact GitHub identity on the enabled operator's same Auth UUID = 1.
- GitHub identities total on that Auth UUID = 1.
- Role boundary remains unchanged: `anon` and `service_role` have no USAGE on `private_cloudflare` and no EXECUTE on the private dispatcher; `authenticated` has the required private schema USAGE and private dispatcher EXECUTE for the guarded SECURITY INVOKER call chain.
- Production migration history still includes `20261202091508`, `20261203103400`, and `20261203111618`; no migration was applied during this closure check.
- Existing positive/negative dispatcher evidence remains as recorded in the preceding owner-link section: deployed owner list call returned `ok=true`; pre-link missing-owner request returned HTTP 403 with durable `owner_github_identity_required` audit; post-link owner request returned HTTP 200. Different/non-enrolled UUID SQL probe was denied and rolled back.
- Supabase Edge Function `cloudflare-worker-admin` remains ACTIVE v2 with `verify_jwt=true`; deployed source remains byte-identical to the Production Git source.

### G4 disposition — CLOSED
All required G4 proof categories are now present:
1. Owner GitHub OAuth identity `Mamoussa1966 / 319539287` linked exactly once to the existing enabled Supabase Auth operator UUID.
2. Live Streamlit runtime reports Production SHA `84ffb37c803b61ae571e361848de3a83caf3a78d`, matching direct GitHub Production HEAD.
3. Deployed authenticated positive Dispatcher path succeeds using read-only `list`.
4. Deployed authenticated missing-owner-identity path denies with HTTP 403 and a durable audit event; the independent different/non-enrolled identity probe also denies.
5. Supabase Dashboard Data API exposed schema list shows only `public` and `extensions`; `private_cloudflare` is absent.
6. Role grants and Edge Function deployment/JWT/source parity are revalidated.

**G4 = CLOSED / PASS as of 2026-12-03.** No Production code, schema, Auth, Worker, billing, permissions, secrets, exposed-schema settings or deployment was changed during this closure. The only new durable writes were documentation/evidence updates on this evidence-only branch and Issue #79.

**Release decision remains PUBLIC BETA = NO-GO / BLOCKED**, because G2 and G9 remain open. Do not infer overall beta approval from G4 closure. Strict $0 and no-secrets policies remain mandatory.
