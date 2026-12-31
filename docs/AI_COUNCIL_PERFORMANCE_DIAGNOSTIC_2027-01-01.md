# AI Council Performance Diagnostic — 2027-01-01

## Scope and method

This record captures the owner-supplied in-app Runtime Identity and browser/server startup telemetry for the protected Production application source commit `1609413e93c9a81ddbdb5a66b40137b7dc6a36e9`. It is diagnostic evidence only. No application code, database rows, schema, authentication settings, secrets, provider configuration, billing, Cloudflare configuration, or permissions were changed while collecting or recording it.

The three performance tracks remain independent:
1. First Council room opening.
2. Saved History listing, selection and complete snapshot loading.
3. Runtime Identity generation, payload construction and clipboard action.

## Live Runtime Identity — PASS

Owner report: PID 244; process start `2026-12-31T22:16:22Z` (2027-01-01 01:16:22 AST).

- Protected Production branch `gitops-v0.4-final` was independently read at `1609413e93c9a81ddbdb5a66b40137b7dc6a36e9`.
- The app reports the exact same checkout SHA from `git_rev_parse_HEAD`; `observed_git_commit_from_git=true`; display matches attestation.
- HOTFIX123 Release Identity Gate = PASS; frozen provider = `V22.1-HOTFIX123.2-SINGLE-REQUEST-DETERMINISM-LIVE-CASCADE`; Runtime Match=True.
- V26.3 authoritative persistence / Message→Request→Round and HOTFIX145 core are present.
- Source attestation contract = `hotfix164.30-deployment-source-attestation/v1`; `source_bundle_complete=true`; runtime source-bundle SHA-256 = `227de938a320b288a8f3c85ddaeb518d04a10daadd5815e14909f3b3681a6340`.
- Public Runtime Probe = PASS; `public_runtime_probe_matches_runtime_attestation=true`; schema = `ai-council-public-runtime-identity/v1`; probe-module SHA-256 = `a990f2af935c31556598c39d0838def90b4bbdd43e918ddf392bf6e54baf8e29`; probe source-bundle SHA-256 = `d23dc511e68d99b9ebcf013f566f927afe88e059ea7c5f5aab916676d5b9263f`.

The anonymous post-merge Runtime Identity workflow #53045401369 remains recorded as FAILURE. The owner in-app report above was generated later, binds the same exact Production SHA, and independently closes the current runtime-identity acceptance. Do not relabel or erase the workflow failure.

## Browser room-opening measurements

Copied browser telemetry schema: `ai-council-browser-startup-telemetry/v5`.

| Milestone | Time after navigation |
|---|---:|
| First Contentful Paint | 2,004 ms |
| App-shell marker / observer start | 2,430.3 ms |
| Room title | 5,265.6 ms |
| Composer panel and Send | 8,156.4 ms |
| Textarea widget/native textarea DOM insertion | 11,602.2 ms |
| Textarea/native textarea visible | 11,610.6 ms |
| DOM insertion → visible | 8.4 ms |

Browser main-thread long-task summary:
- 14 entries, total duration 5,569 ms, maximum duration 714 ms.
- Six entries overlapped the composer-panel-to-native-textarea wait; total overlap 2,835 ms, maximum overlap 559 ms.
- The collected telemetry is aggregate timing. It does not yet attribute these long tasks to a specific script, package, component or callback. No particular library or UI component is therefore declared the cause.
- The long tasks materially overlap the pre-insertion wait. Post-insertion layout/visibility is only 8.4 ms in this sample; CSS sizing is not the demonstrated bottleneck.

## Server/process startup and first-room script

Process and app-script timestamps:
- Process start: `2026-12-31T22:16:22Z`.
- Main module import began: `2026-12-31T22:16:32.325Z`.
- Main module import completed: `2026-12-31T22:16:32.727Z`; import duration = 0.4016 s.
- Process → module-import start = 9.828 s.
- Module-ready → first app-script entry = 7.0406 s.
- Process → first app-script entry = 17.278 s.

These process/session intervals are not browser navigation durations and must not be added to FCP or browser milestones as though they shared a clock.

Startup telemetry captured nine script runs. Relevant observed phases:
- The first completed normal room script (run 4) completed in 2.2875 s.
- `latest_saved_conversation_restore` took 1.9329 s during that first completed room script.
- Later completed room scripts (runs 7 and 8) completed in 0.0675 s and 0.0863 s.
- `supabase_recovery_readiness_wait` reached 1.129 s and `supabase_saved_session_revalidation` reached 1.1331 s in the observed startup sequence.
- Runs also included AUTH_BLOCKED and RERUN_OR_ABORT_UNCLASSIFIED states before the completed room script. Preserve those classifications; do not reinterpret every intermediate run as a completed room open or as a regression.
- Run 9 was IN_PROGRESS when the report was copied.

This establishes a first-run restore/session path as a measurable contributor in this particular startup sample. It does not establish that every room open incurs 1.93 s or that the restore path explains the browser's separate 5.57 s long-task total.

## Saved History — not measured in this sample

- Browser field `history_panel_status=NOT_RENDERED`; `saved_history_deferred_until_requested=DEFERRED`.
- No timings for `saved_history_id_listing`, `saved_history_snapshot_batch_load`, `saved_history_chat_hydration`, `saved_history_session_merge`, or `saved_history_list_render` were emitted by this sample.
- The existing loader still enumerates all owner-scoped conversation IDs, loads every full canonical snapshot in batches of 32, verifies owner/schema/checksum, hydrates/indexes every conversation, and merges them into the session. PR #574 reduced collapsed-history widget rendering and a redundant hydration pass, but did not reduce full snapshot transfer/hydration.
- Do not implement a summary-only history list until a deliberate owner-triggered measurement is captured, and all active pointer, current draft, deletion, backup/export, account switching and restore consumers are mapped and regression-tested.

## Runtime Identity generation and clipboard — not yet separately measured

- The same report's `runtime_attestation_match` and `runtime_attestation_rebuild=CACHED` phases measure application startup identity comparison/rebuild state, not the full advanced-panel report generation or clipboard operation.
- The advanced-panel path calls `_build_runtime_diagnostics_payload()`, which invokes `build_public_runtime_identity()`; the browser then composes telemetry and calls `navigator.clipboard.writeText()` with a fallback.
- Separate durations for source-hash computation, report construction/rendering, and clipboard interaction have not yet been captured. Do not cache or skip hash verification to optimize an unmeasured operation.

## Safe next sequence

1. Capture the explicit History load timings using the existing phase instrumentation; do not modify the saved data or existing owner/checksum validation.
2. Determine whether bounded, privacy-safe browser long-task attribution is possible. Record categories and durations only; never export script URLs, user content, tokens, conversation IDs or credentials.
3. Add separate measurement-only Runtime Identity payload/build and clipboard timing; preserve complete identity hashes and fail-closed behavior.
4. Only after each cause is isolated, implement one narrow application change per PR with exact-head relevant regression gates and current Production/Runtime Identity preflight.

## Preserved constraints

- Preserve every conversation ID, message, Request, Round, full canonical record and checksum.
- Preserve owner scope, Supabase RLS, Auth/session recovery, encrypted active pointer, active-room restore, current unsaved draft, backup/export and delete semantics.
- Preserve participant response bytes, Chairman answer/call count, one-Request/one-Round behavior, Send, attachments, voice and all existing room controls.
- No data deletion/truncation, auth bypass, skipped validation, hidden features, new provider/model calls, paid APIs, Paid fallback, Local Engine, secrets, billing, permission, Cloudflare or Supabase schema/data change.
- Strict $0 / Free-only policy remains.
- Immutable Acceptance Baseline remains commit `0d636f59ba8a79bbe011a4d68d4ba733fda3c646`, blob `0c2958a4c6886a5a169c68c131cd087067b50284`.


## Runtime diagnostics instrumentation and saved-History dependency audit — 2027-01-01

- Candidate branch: `perf/runtime-diagnostics-history-map-20270101`, created directly from protected Production `01a9173ac16e11741f70e320890b01e2f49eee8b`. This is a diagnostic/test/documentation candidate only; no merge or deployment has occurred at this point.
- The existing report body and Runtime source identity JSON remain unchanged. An additional `Runtime diagnostics build telemetry JSON` line records total builder duration, `build_public_runtime_identity()` duration/status, identity-validation duration/status, payload assembly duration, and `integrity_checks_skipped=false`. No hash, source-file verification, commit assertion, or fail-closed check was removed or cached.
- A click-gated browser observer records the elapsed time to expander-open and to the generation-tagged Runtime copy control becoming visible. It is active only after the owner opens the Runtime expander and disconnects after the render marker or a 30-second timeout. The copied projection exposes only a fixed schema, numeric durations, attempt count, and allowlisted statuses; it does not read report text, inputs, URLs, tokens, cookies, or browser storage.
- The render generation is a data attribute on the existing copy-control container; no visible controls, labels, sizing, render order, or Council room behavior were changed.
- Saved-History dependency review found that the complete `chats` objects are consumed by active-room/canonical hydration, encrypted active pointer selection, History navigation, voice-media retention/cleanup, durable deletion, backup/export, restore/import, security audits, context compaction and Council execution. The dependency map is in `docs/AI_COUNCIL_HISTORY_DEPENDENCY_AUDIT_2027-01-01.md`.
- Decision: no summary-only History records, selected-snapshot partial hydration, new paging UX, or changes to `st.session_state.chats` in this PR. Current owner-scoped paginated ID listing, full bounded snapshot batches, owner/schema/checksum validation and complete hydration remain intact.
- Existing owner timings are unchanged: full history server load 10.8679s (ID listing 1.2014s, snapshot batches 6.6120s, hydration 3.0507s, merge 0.0004s); visible list render remains unmeasured. The advanced panel's Python and browser timings are now instrumented but still need a post-deployment owner report.
- No providers, model calls, prompts, Message→Request→Round, Chairman/Auditor behavior, voice, attachments, Send, Auth/session, RLS, database/schema/data, secrets, billing, Cloudflare, permissions or hosting settings were changed. Strict $0 remains. Immutable Acceptance Baseline is unchanged.