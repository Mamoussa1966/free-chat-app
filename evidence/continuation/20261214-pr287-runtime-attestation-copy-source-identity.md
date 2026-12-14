# AI Council — PR #287 runtime attestation copy completeness

**Date:** 2026-12-14  
**Repository:** Mamoussa1966/free-chat-app  
**Production branch:** `gitops-v0.4-final`  
**Scope:** Complete the existing authenticated runtime-report copy payload. This change does not itself prove what commit Streamlit Community Cloud has loaded.

## Root cause

PR #282 corrected the session-state freshness predicate. The application now retains a runtime attestation only while the current PID/process-start evidence, Git HEAD/source, complete nine-file source bundle and source-bundle SHA-256 all match.

The later PR #284 added the anonymous `?runtime_probe=1` route. Its anonymous browser acceptance reaches the Streamlit hosting shell but is redirected through the Community Cloud hosting login layer before the Python app mounts. That is an anonymous access boundary, not a proven runtime mismatch.

A further inspection of the authenticated advanced panel found a separate evidence-export defect: the in-session `_hotfix16430_runtime_attestation` already held `observed_git_commit_sha`, `observed_git_commit_source`, `source_bundle_sha256` and `source_bundle_complete`, but `_build_runtime_diagnostics_payload()` copied only the human-readable commit/process/release lines. The clipboard control named “نسخ التقرير كاملًا” therefore omitted the aggregate source-bundle digest needed for a complete comparison.

## Bounded correction — PR #287

- PR #287: https://github.com/Mamoussa1966/free-chat-app/pull/287
- Feature head: `2ea270810d84e106953e8d35d57c6ae655855ad0`
- Squash merge / verified Production HEAD: `e03dd75b3c5037ec3b69e7271a84022a2f3c3d98`
- Previous Production HEAD: `6302a5343612be05c8176b1d28e3d7f48d93373f`
- Changed files only: `main.py`, `tests/test_council_mobile_ux.py` (2 files).

The existing copy control now appends one compact JSON identity record containing only:
- `observed_git_commit_sha`
- `observed_git_commit_source` and a boolean indicating exact `git_rev_parse_HEAD` provenance
- whether the displayed runtime commit matches the attested commit
- `source_bundle_sha256`
- `source_bundle_complete`
- the frozen HOTFIX164.30 source-bundle contract identifier.

The exporter fails closed: an incomplete source bundle or malformed digest is emitted as `NOT_PROVEN`. It does **not** export per-file hashes or source paths, PID/process details, Auth/session state, secrets, or user data. Existing human-readable report lines remain intact.

## PR-head acceptance

All relevant PR-head checks completed:
- AI Council CI run #49261643704: **SUCCESS**, 1,335 passed / 3 skipped; candidate artifact #16737648471, digest `sha256:3256b3a4c555a5c3afa654ca2fe732132f0a74fc70527a9beb55df8d8077edc8`.
- Mobile/Auth browser acceptance #49261643700: **SUCCESS** (phone viewport and Auth/restore/account-switching jobs).
- Voice browser acceptance #49261643658: **SUCCESS**, 2 passed.
- Isolated local Supabase RLS #49261643902: **SUCCESS**; migrations and PostgreSQL RLS tests completed and the local stack was stopped.
- PR event runtime workflow #49261643799: **SUCCESS**, but its live deployed-runtime step was correctly skipped because PR events do not attest a post-merge deployment. It is not live SHA evidence.

## Exact Production post-merge acceptance

All completed workflows on exact Production SHA `e03dd75b3c5037ec3b69e7271a84022a2f3c3d98` are **SUCCESS**:
- AI Council CI #49262002049 SUCCESS — 1,335 passed / 3 skipped; artifact #16738047118, digest `sha256:3256b3a4c555a5c3afa654ca2fe732132f0a74fc70527a9beb55df8d8077edc8`.
- HOTFIX164.15 #49262002171 SUCCESS — 1,335 passed / 3 skipped; artifact #16738692475, digest `sha256:092075de73476966364b392dc0a2bd47f28012e3bd0c257cb661ca5df9a39f83`. The publication-only job was skipped by its final-closure condition.
- HOTFIX164.16 #49262002032 SUCCESS — 1,335 passed / 3 skipped; artifact #16737899911, digest `sha256:41af2c9daebf859fa9219734cafb4542a55e7b543635e9ba3bed82f44b99ebab`.
- HOTFIX164.17 #49262002080 SUCCESS — 1,335 passed / 3 skipped; artifact #16736684822, digest `sha256:ed475f65010ba5933ed6586ad277964c82f7d20243728a756616e94882d87389`.
- Mobile UI #49262002181: **SUCCESS**, phone viewport passed; its Auth sub-job was skipped by the post-merge workflow condition.
- Voice #49262002149: **SUCCESS**.

The exact Production live-runtime workflow #49262002129 was still running at the time this report was first written. Its runtime identity job is evaluated separately; no pass is inferred from the shell or health check.

## Expected live source identity for Production SHA

The expected digest below was calculated from the exact nine GitHub source blobs at Production SHA `e03dd75b3c5037ec3b69e7271a84022a2f3c3d98`, using the same sorted-key compact JSON aggregation contract in `compute_source_bundle()`:
- Contract: `hotfix164.30-deployment-source-attestation/v1`
- Expected `source_bundle_sha256`: `23ad552de4193385d71eb05ef7979c8ff688cad32d798d6fdacf0032f6a89341`
- Required source files: 9; bundle must report `source_bundle_complete=true`.

The live runtime identity is **NOT_PROVEN** until a fresh report from the authenticated in-app `🛠️ معلومات الإصدار والتشغيل (متقدم)` panel shows all of the following:
1. `observed_git_commit_sha=e03dd75b3c5037ec3b69e7271a84022a2f3c3d98`
2. `observed_git_commit_source=git_rev_parse_HEAD`
3. `source_bundle_sha256=23ad552de4193385d71eb05ef7979c8ff688cad32d798d6fdacf0032f6a89341`
4. `source_bundle_complete=true`
5. `runtime_commit_display_matches_attestation=true`.

Do not compare this new report to the superseded pre-PR #282 SHA `6513e455...`, or to the pre-PR #287 SHA `6302a534...`. Do not confuse this frozen nine-file bundle digest with PR #284's separate public-probe digest, which also fingerprints `public_runtime_identity.py`.

## Safety and release boundaries

- Strict $0; no paid API, provider inference, paid automation, or billing operation.
- No Cloudflare/Worker, Streamlit sharing/privacy, DNS/TLS, secret, permission, billing, Auth/RLS/Production database, user-data, provider-routing, or model-configuration changes.
- The RLS job was local and isolated; its stack was stopped after success.
- Android remains v1.0.24; no APK build or release.
- Owner decision remains `PUBLIC BETA — GO`; G9 remains `CLOSED — PASS WITH RECORDED RESIDUALS`. No closed gate was reopened.

The sole remaining proof boundary is obtaining the existing advanced report from an authenticated owner app session after Streamlit has loaded this Production commit. This report-copy fix now supplies the missing aggregate hash without requiring a screenshot, Cloudflare dashboard access, or a hosting-policy change.


## Post-merge live-runtime workflow result — 2026-12-14

The exact-Production runtime workflow #49262002129 has now completed with **FAIL / TimeoutError** after 19 attempts over its 540-second deployment-wait window.

Sanitized report values in the job log:
- `production_head_before=e03dd75b3c5037ec3b69e7271a84022a2f3c3d98`
- `app_health.http_status=200`, `app_health.status=ok`
- `production_head_after=NOT_READ` (the final read did not run after probe timeout)
- `runtime_commit=NOT_PROVEN`
- `runtime_commit_source=NOT_PROVEN`
- `source_bundle_sha256=NOT_PROVEN`
- `source_bundle_complete=false`
- `public_runtime_probe_module_sha256=NOT_PROVEN`
- `failure_type=RuntimeError`, `failure_code=TimeoutError`
- `privacy_scope=fresh anonymous browser; public source identity only; no login, saved-chat access, prompt submission, Send action, or provider inference`.

The deployed workflow script explicitly launches a fresh anonymous Playwright context and waits for the public `?runtime_probe=1` schema marker. Its 19 timeouts are consistent with the already documented Streamlit Community Cloud login boundary before Python mounts. They do **not** establish a stale runtime SHA, a source-bundle mismatch, or a regression in the authenticated owner UI. The successful `/healthz` response is a separate health signal and is not runtime identity evidence.

A saved browser context named for Streamlit Cloud exists in the connected browser tooling, but its metadata does not list a confirmed signed-in site. Even accepting the owner's confirmation that the session is signed in, the only available interactive browser action that can load/reuse that context is explicitly metered against the TinyFish wallet. It was **not** invoked because the project instruction and the owner's current direction prohibit paid automation. The GitHub connection provides repository/Actions access; it does not expose Streamlit browser cookies or transfer an authenticated browser session into GitHub Actions.

**Current classification:** `HOSTED_STREAMLIT_RUNTIME_SHA_AND_BUNDLE_NOT_PROVEN`. The exact source expected on Production remains SHA `e03dd75b3c5037ec3b69e7271a84022a2f3c3d98` and nine-file bundle `23ad552de4193385d71eb05ef7979c8ff688cad32d798d6fdacf0032f6a89341`. Do not rerun already-successful CI, mobile, voice or local RLS suites. Do not change Streamlit sharing/auth settings, Cloudflare, secrets, permissions, billing or production data.

No paid browser automation, provider/API call, workflow rerun, Cloudflare mutation, or production configuration change was performed for this follow-up.
