# AI Council — Continuity Rules and Runtime Evidence Record

**Recorded:** 2026-12-16 (Asia/Riyadh)  
**Repository:** `Mamoussa1966/free-chat-app`  
**Evidence branch:** `evidence/acceptance/20261215-android-v1.0.30-packageinstaller-closure`  
**Inspected Production branch:** `gitops-v0.4-final`  
**Inspected Production HEAD:** `0561942854ba3e3944c9ff895deaf87763936018`

## 1. Purpose and synchronization result

This record synchronizes the owner's permanent continuation rules with the current accepted production/runtime checkpoint. It is documentation-only. No Production source, deployment, APK release, account, secret, permission, billing, Cloudflare/Worker, Auth/RLS, database, DNS/TLS, provider, or user-data mutation was performed.

The repository's prior `AI_COUNCIL_CURRENT_STATE.json` was stale at snapshot `2026-12-14.15` and still named Production `a07cd820384cc726b560e8e6b43647cb6c286520` / PR #297, while the authoritative Baseline and latest Issue #79 comment already recorded PR #311 and Production `0561942854ba3e3944c9ff895deaf87763936018`. This mismatch is corrected by the synchronized Current State update accompanying this report.

## 2. Mandatory continuation rules

At every continuation, follow this exact read order:

1. `evidence/continuation/AI_COUNCIL_CONTINUITY_PROTOCOL.md`.
2. `evidence/continuation/AI_COUNCIL_CURRENT_STATE.json` — extract the latest scoped task, action ledger, closed gates, and all `do_not_request_again` rules.
3. `docs/AI_COUNCIL_AUTHORITATIVE_ACCEPTANCE_BASELINE_2026-11-30.md`.
4. The newest actual owner/project comment on Issue #79.
5. Live protected Production HEAD and only the exact-SHA evidence relevant to the current request.

Enforce all of the following:

- Never reopen a CLOSED/PASS gate unless new authoritative evidence demonstrates a relevant, scope-matching regression, or the owner explicitly asks for that review.
- Never ask again for information, screenshots, reports, account/project details, run IDs, SHAs, or decisions already supplied for the same scope.
- Never rerun successful tests, CI, emulator, mobile, RLS, Auth, voice, Bridge, or runtime checks without a concrete technical reason: a relevant source/configuration/input change, a failed check requiring a correction, or a reproducible regression.
- Never turn historical, superseded, or unrelated items into current pending work.
- Never mutate Production, merge, deploy, dispatch/rerun workflows, or change secrets, permissions, billing, Worker/Cloudflare, Auth/RLS, database, DNS/TLS, or user data without explicit authorization for that exact bounded operation.
- Never treat broad prior delegation as authorization for a new operation. Documentation-only synchronization does not authorize a release, rebuild, deployment, merge, or other Production write.
- Present only material deltas from the newest synchronized checkpoint. Do not retell the project history or publish a generic backlog.
- Preserve exact Production/feature/merge commit SHAs, PR numbers, workflow run IDs, job IDs, artifact IDs, release tags/versionCodes, report paths, and SHA-256 digests.
- Distinguish owner-attested diagnostics from independently read GitHub refs and workflow evidence. Do not overstate provenance.
- Keep the owner's release decision separate from technical evidence status. Do not infer PASS, zero usage/cost, Free entitlement, deployment, or independent verification from missing data, HTTP 403/404, empty records, or a workflow's overall SUCCESS alone.
- Keep strict $0. No paid APIs/providers, inference, paid browser credits, paid fallback, Local Engine, or unapproved service.

## 3. Latest Production and PR #311 record

- Live protected branch `gitops-v0.4-final` resolves to `0561942854ba3e3944c9ff895deaf87763936018`.
- PR #311 is CLOSED / MERGED; exact feature head `5768050525638d63f9e88ac25dacb53540a7ee3b`; merge commit equals Production HEAD.
- PR #311 implements bounded horizontal/vertical drag for the Android refresh pill, persists its position across process restart, preserves normal tap-to-refresh, and matches the hosted version badge styling.
- Post-merge CI/checks recorded on the exact merge SHA: AI Council CI #49670851357; HOTFIX164.15 #49670851314; HOTFIX164.16 #49670851213; HOTFIX164.17 #49670851042; Catalog #49670851134; Voice #49670851231; Mobile UI #49670851221 — all SUCCESS. HOTFIX164.17 recorded 1,347 passed / 3 skipped.
- Android production workflow #49670851209 succeeded. Android 15 production upgrade/drag/position-persistence/refresh job #152995470622 passed; artifact #16942410811 SHA-256 `c879f9283dff70ca16cebeac0d6ef2c42a285f1e1fafb4475932078258d62d1b`.
- Android v1.0.33 / versionCode 33 is publicly released: https://github.com/Mamoussa1966/free-chat-app/releases/tag/android-v1.0.33
- APK SHA-256: `f75f06ebc43e99292fb7e3b2bca274d1fb8b7c76bd7bd75faa1ddf3c5a357ccd`.
- Owner signing certificate SHA-256: `D5CB909317ABA249FA3C64BE5D219E795E9A2288CE5C3345619344279C2E54D8`.

Successful Android/CI acceptance remains closed. Do not repeat it without a relevant technical cause.

## 4. New owner-supplied Streamlit runtime attestation

The owner supplied the following runtime diagnostic in the 2026-12-16 continuation:

- Runtime checkout SHA: `0561942854ba3e3944c9ff895deaf87763936018`.
- Reference branch: `gitops-v0.4-final`.
- Streamlit process start: `2026-12-15 19:00:51 AST` / `2026-12-15 16:00:51 UTC`.
- PID: `247`; process metadata source: `linux_procfs`.
- App script execution timestamp: `2026-12-15T23:48:59.637Z`.
- Git identity source: `git_rev_parse_HEAD`; `observed_git_commit_from_git=true`.
- `runtime_commit_display_matches_attestation=true`.
- HOTFIX123 Release Identity Gate: PASS.
- Frozen Provider: `V22.1-HOTFIX123.2-SINGLE-REQUEST-DETERMINISM-LIVE-CASCADE`; Runtime Match=True.
- V26.3 authoritative Message→Request→Round persistence chain and HOTFIX145 Core Preserved.
- Main-room UI revision: `council-main-room-v3-20261215`.
- Source bundle contract: `hotfix164.30-deployment-source-attestation/v1`.
- `source_bundle_complete=true`.
- Source bundle SHA-256: `2959ddcfc1fa1933910ac8624170378ecaa424c2da5500e0c1fc82e3cb2dff85`.

**Classification:** `PASS_OWNER_ATTESTED_RUNTIME_SHA_AND_SOURCE_BUNDLE_MATCH`. The runtime diagnostic was supplied by the owner; process/PID and in-app bundle fields remain owner-attested, not independently read from the hosted process by the assistant. The protected GitHub branch was separately read in this session and independently resolves to the same Production SHA.

The earlier anonymous Live Runtime Identity workflow #49670851280 / job #152994267915 remains FAILURE / TimeoutError after 19 attempts, with HTTP 200 health but no runtime identity from that anonymous probe. Do not rewrite that workflow's conclusion as PASS. The new owner-supplied authenticated runtime attestation is a separate and stronger evidence source for the owner-serving process.

The source identity is now owner-attested against exact Production HEAD. This does **not** by itself constitute an independent visual/browser confirmation that the live version badge rendered exactly as designed. Keep visual rendering evidence separate; do not request a screenshot or repeat a completed action unless the owner resumes that exact verification or new evidence is necessary.

## 5. Evidence and change boundary

- Owner supplied the runtime block; no additional identity data is required for this same SHA and scope.
- Live Production HEAD independently read from GitHub: `0561942854ba3e3944c9ff895deaf87763936018`.
- No workflow was dispatched or rerun.
- No successful test was repeated.
- No PR was created, merged, or modified.
- No APK was rebuilt or republished.
- No provider API call or inference occurred.
- No secrets, permissions, billing, Cloudflare/Worker, Auth/RLS, database, DNS/TLS, or user data was changed.
- Only evidence-branch documentation and the existing report-only daily automation instructions are in scope for this synchronization.

## 6. Personal-memory boundary

The user requests that the durable decisions and rules be retained in personal memory as well as GitHub. The personal-memory write function is unavailable in this session. No manual personal-memory write is claimed. The canonical durable copies are therefore the Continuity Protocol, Current State JSON, Authoritative Baseline, Issue #79 comment, and this SHA-256-sealed report. Future sessions must read these repository files first and must not rely on a stale personal summary.

## 7. Next-session operational rule

Begin at the mandatory read order in Section 2. Compare the current Production HEAD with this checkpoint. Reuse existing test/release evidence. Continue only the specific objective the owner raises now; do not revive historical issues as work items.
