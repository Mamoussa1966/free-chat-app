# AI Council — Provider Diagnostics Visibility Fix

Date: 2026-12-17

## Production result

PR #323 (`fix(ui): expose provider attempt and handoff diagnostics`) was squash-merged to protected Production branch `gitops-v0.4-final`.

- Production merge SHA: `99298315c5c762060a5816862b390007524e4700`
- PR: https://github.com/Mamoussa1966/free-chat-app/pull/323
- Previous Production SHA: `7d03c8defba1e5ffdbc22d4178b830e85b595777`

## Root cause and merged-PR interaction

The relevant merged PR history was reviewed:

- PR #156 intentionally moved broad provider diagnostics into a collapsed advanced sidebar expander to reduce main-room clutter.
- PR #300 consolidated advanced result/evidence panels in the sidebar.
- PR #317 introduced Groq Cloud as a dedicated provider seat and adjusted dynamic Cloudflare seat placement. No conflict was found between seat identity binding and the handoff receipt target binding.
- PR #318 removed the Cloudflare source-level release hold; it did not change the diagnostics presentation path.
- PR #319 added saved safe provider-attempt telemetry to per-seat execution details.
- PR #321 added request-scoped shared-context handoff receipts and a UI renderer, but placed both telemetry and receipt rendering inside the pre-existing per-seat `تفاصيل آخر تنفيذ` expander, still configured `expanded=False`.
- The existing mobile UX test explicitly required that expander to remain collapsed. The newer diagnostics feature did not add a visibility acceptance test or revise that old assertion.
- PR #322 hardened the handoff PASS condition (complete shared-context snapshot plus exact validated source output in the verified prepared target request and successful target response); it did not change UI visibility.
- The handoff receipt renderer also failed to display `target_prepared_payload_verified` and `target_transport_attempt_status`, despite both being retained in the safe receipt projection.

This is an integration/visibility regression, not evidence of a provider transport regression. The source/target receipt is attached to the target provider's result row; the source provider card shows its own attempt telemetry.

## Fix in PR #323

- `تفاصيل آخر تنفيذ` now opens automatically only when safe attempt telemetry or a context handoff receipt exists; cards without diagnostics remain collapsed.
- Attempt diagnostics explicitly display Classification, HTTP Status, Execution Time, Cascade Action, and Retryable.
- Handoff receipts explicitly display `source_output_available`, `source_output_in_target_payload`, `target_shared_context_in_prepared_payload`, `target_prepared_payload_verified`, `target_transport_attempt_status`, `target_http_status_code`, and `handoff_status`.
- Rendering remains allowlisted. Raw provider errors, credentials, prompt text, and HTTP bodies are not exposed.
- Added regression tests for the real per-seat render path, automatic expansion when diagnostics exist, and completeness of all requested fields. Updated the old mobile UX assertion so it keeps no-diagnostic cards collapsed without hiding diagnostic-bearing cards.

## Acceptance evidence

PR-head:
- AI Council CI run #50025468362: SUCCESS, 1,376 passed / 3 skipped.
- Mobile phone viewport run #50025468224: SUCCESS.
- Voice run #50025468240: SUCCESS.
- Public Streamlit shell run #50025468257: SUCCESS.
- Supabase Auth browser acceptance run #50025468224: SUCCESS.
- The isolated local RLS run #50025468241 completed SUCCESS after merge; no database, Auth, or RLS source was changed by this UI-only PR.

Exact Production merge SHA:
- AI Council CI run #50025818827: SUCCESS, 1,376 passed / 3 skipped; release ZIP and SHA-256 validation succeeded.
- HOTFIX164.15 run #50025818753: SUCCESS.
- HOTFIX164.16 run #50025818841: SUCCESS.
- Mobile phone viewport run #50025818839: SUCCESS.
- Voice run #50025818757: SUCCESS.
- Exact deployed Streamlit runtime SHA/source-bundle verification run #50025819597 was still IN_PROGRESS at report creation; no live runtime PASS is claimed until that run completes.

## Historical request and safety boundary

The owner-supplied request `aceb580feba1465c8ff65908f9fd176d` remains NOT_VERIFIABLE for a successful Cloudflare-to-Groq output handoff: Cloudflare returned `NO_RESPONSE`, so no validated source output was available to pass. The request was performed before PR #319/#321/#322 and their receipt/telemetry implementation were merged and deployed; therefore those diagnostics could not have been persisted on that historical request. PR #323 cannot retroactively reconstruct them, and no replay is authorized or needed for this UI fix. New requests after deployment will show the safe attempt telemetry and handoff receipt automatically when available.

Strict $0 preserved. No assistant provider API calls, no new provider test requests, no secret/configuration changes, no Worker/account/traffic changes, no billing or permission changes, and no Production database/Auth/RLS mutations.
