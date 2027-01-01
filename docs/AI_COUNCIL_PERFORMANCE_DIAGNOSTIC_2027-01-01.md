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

## Owner live measurement after PR #576 merge — 2027-01-01

### Runtime identity and report-builder timing

- Owner supplied live Runtime Identity for exact Production `5b1c3b2bfb19e83bc690b70f2f95a1c1ec0b1da2`, source `git_rev_parse_HEAD`, branch `gitops-v0.4-final`: HOTFIX123 PASS, Runtime Match=True, complete HOTFIX164.30 source bundle, Public Runtime Probe PASS and probe/attestation match=true.
- Source bundle SHA-256: `0050a9fa237f739f22320b6b1cdeaa79bbfe7aad344ffd8125e7a93fdb94a0c3`; probe module SHA-256: `a990f2af935c31556598c39d0838def90b4bbdd43e918ddf392bf6e54baf8e29`.
- Advanced report builder total: `0.0173s`; `build_public_runtime_identity()` including full hash work: `0.0164s`; identity validation reported `0.0000s` at four-decimal precision with status PASS; payload assembly `0.0009s`; `integrity_checks_skipped=false`. This rules out source identity hashing/report construction as the source of the previously perceived ~15-second panel delay.

### Browser panel timing

- One click-gated browser attempt measured click→expander-open `31.9ms` and click→generation-tagged copy control visible `1,962.9ms` (`CONTROL_VISIBLE`). The former is the expander state transition; the latter includes Streamlit rerun/render to the new report control. Clipboard-write duration itself is not measured.
- Navigation context: FCP `1,868ms`; app shell `2,290.1ms`; room title `4,962.2ms`; advanced panel marker was observed `6,918.3ms` after navigation during initial page load (not a click-open duration); composer visible `8,098.4ms`. Nine browser long tasks totalled `2,088ms`, max `384ms`; three composer-wait overlaps totalled `693ms`, max `277ms`. No script URL/module attribution was captured.
- The measured click path is approximately 1.96s to the report-copy control becoming visible, not 15s. Do not infer full clipboard completion or every sub-element's paint from this one marker. Do not implement another Runtime Identity/hash optimization without new contrary timing evidence.

### Saved History timing — server and visible list

- Explicit saved-history load: `12.428s` total. Owner-scoped ID listing `1.7262s`; four full snapshot batches `7.7240s` total (`2.8593`, `1.7608`, `2.1998`, `0.9041s`); four chat hydration batches `2.9742s` total (`0.7056`, `0.5565`, `0.4111`, `1.3010s`); session merge `0.0004s`.
- Load function status is COMPLETED, while the initiating script run is `RERUN_OR_ABORT_UNCLASSIFIED` because the existing explicit-load handler calls `st.rerun()`. Subsequent runs record visible `saved_history_list_render` at `58.6ms` and `75.4ms` (two attempts, total `0.134s`). The list-render cost is therefore negligible beside full snapshot transfer and canonical hydration.
- This report closes the earlier missing list-render measurement. It does not justify partial chat records: the dependency audit remains authoritative for current consumers of complete chats (active selection/hydration, voice cleanup, delete, export/backup, restore/import, security audit and Council execution). Keep current full owner-scoped snapshots and owner/schema/checksum validation unchanged.

### Startup/restore qualification and automated anonymous probe

- Process started at `2027-01-01 02:15:21 AST` (PID 243). Process→main import start `25.564s`; import duration `0.4435s`; module definition `0.0098s`; module-ready→first app script `6.976s`; process→first app script `32.993s`. These startup durations are distinct from the 17.3ms Runtime diagnostics build.
- `latest_saved_conversation_restore` had one observed ERROR with max `1.3335s`; later runs were SKIPPED. Do not classify saved latest-conversation restoration as PASS based on this report. Supabase recovery readiness wait was `1.0974s`, saved-session revalidation max `1.0642s` (one REFRESHED status, later SESSION_VALID).
- Post-merge anonymous Live Runtime workflow #53053749469 completed FAILURE after 15 attempts with `RUNTIME_PROBE_CODE_BLOCK_TIMEOUT`; `/healthz` returned HTTP 200 / `ok`, but the anonymous Playwright browser did not observe the expected `<pre>` probe block. It left the anonymous workflow's runtime SHA/source bundle NOT_PROVEN. This is a separate known access/render-boundary residual and does not override the owner's authenticated in-app Runtime Identity above, which reports exact Production SHA and Public Runtime Probe PASS. Record the anonymous check as FAILURE, never silently as PASS.

### Decision

- No further application source change is justified by these timings. Runtime report builder/hash is fast; click-to-report control is ~1.96s; full History loading is dominated by ID listing + snapshot batch reads + hydration, while visible list rendering is ~0.06–0.08s.
- Any future History performance architecture must retain complete, owner-validated canonical records for every action requiring them or explicitly redesign and regression-test those consumers. Do not mutate `st.session_state.chats` into summary-only records as a quick optimization.
- The Council room, provider calls, prompts, participant response bytes, Message→Request→Round, Chairman/Auditor behavior, Send, attachments and voice remain unchanged. Strict $0; no secrets, billing, permissions, Cloudflare, Supabase data/schema/Auth/RLS, or hosting settings changed. Immutable Acceptance Baseline unchanged.
 
## Owner Runtime Identity update — PID 246 — 2027-01-01

### Exact live source and deployment

- The owner supplied a fresh in-app Runtime Identity for protected Production `f0147564c8f4b4885a132e54bd4a15bb973c3dc8`, source `git_rev_parse_HEAD`, branch `gitops-v0.4-final`.
- HOTFIX123 Release Identity Gate = PASS; Frozen Provider remains `V22.1-HOTFIX123.2-SINGLE-REQUEST-DETERMINISM-LIVE-CASCADE`; Runtime Match=True.
- V26.3 authoritative persistence, Message→Request→Round and HOTFIX145 core remain present. Source bundle is complete; Public Runtime Probe PASS and matches the runtime attestation.
- Runtime diagnostics construction took `0.0142s`; full public Runtime Identity build `0.0138s`; identity validation PASS; payload assembly `0.0003s`; integrity checks were not skipped.
- Protected Production post-merge checks on `f0147564...` are green. This is a documentation-only successor to the application source SHA proven by the prior report; the owner’s current PID 246 identity directly closes the new runtime SHA.

### Startup interval interpretation

- Process start: `2027-01-01T02:26:05Z`; import start `02:26:10.849Z`; import completion `02:26:11.237Z`; module-ready `02:26:11.248Z`; first script entry `02:26:55.419Z`.
- Main module import duration is `0.3883s`; module definition duration is `0.011s`; module-ready → first app-script entry is `44.1707s` (reported rounded as `44.171s`).
- The source places `_MAIN_MODULE_READY_MONOTONIC` and its UTC timestamp at the module tail immediately before the `if __name__ == "__main__": run_app()` call. Thus this interval is **not** main-module import duration, and it is not one of the measured in-app phases. The supplied report does not distinguish thread scheduling / Streamlit runner handoff from CPU work occurring between the two timestamps.
- The first script contained three auth-related/intermediate runs (AUTH_BLOCKED, RERUN_OR_ABORT_UNCLASSIFIED, AUTH_BLOCKED) before the first completed room run. The first room run completed in `1.5727s`; it included one `latest_saved_conversation_restore=ERROR` (`1.3665s`). A later run completed in `0.0752s`; restore was SKIPPED. Do not call that earlier restore PASS or infer its exact underlying failure from the generic status.
- History remained `DEFERRED`; no full-history load was triggered. Runtime identity build remains fast. The user should not be asked to extract Browser telemetry fields that were not part of the Runtime Identity report they supplied.

### Narrow diagnostic candidate

- Candidate branch: `perf/startup-runner-handoff-diagnostics-20270101`, exact Production base `f0147564c8f4b4885a132e54bd4a15bb973c3dc8`.
- Measurement-only addition records the module-ready → `run_app()` entry wall-clock interval, same-thread CPU interval (only if both timestamps are from the same thread), process CPU interval, and a boolean same-thread indicator. Raw thread IDs are not exported.
- The new fixed-schema projection is attached to the existing Runtime diagnostics build telemetry JSON; legacy Runtime source identity JSON remains final, and the existing report format / identity hashing / fail-closed checks remain intact.
- Three focused tests cover same-thread measurement, thread change without comparing different thread CPU clocks, and unavailable/reversed clock inputs. No UI, rendering, lifecycle, provider dispatch, Auth, restore, persistence, History, voice, Send or Council behavior is altered.
- The measurements do not label a 44-second interval as a fault or automatically infer CPU saturation. They provide enough independent clock evidence to classify the next owner report without requesting unavailable browser-only fields.


### First-run evidence retention correction

- Code-order review found that the initial report contained AUTH_BLOCKED script runs before the first run that builds Runtime Attestation. Storing the handoff metric only in the Runtime Attestation would therefore risk losing the exact first-run measurement or replacing it with a later, faster rerun.
- The candidate now writes the first handoff projection immediately after startup-phase run registration into the existing startup phase metrics report. This is the existing telemetry object explicitly preserved across Auth session clearing; it is not a new independent session key or persistent record.
- Later Streamlit reruns return the retained first-run measurement and cannot overwrite it. If first-run evidence is absent, later runs report NOT_PROVEN rather than substituting their own timing.
- Two additional regressions verify retention across an AUTH_BLOCKED rerun and fail-closed behavior when the first-run measurement is missing. Total new focused tests in this candidate: five.

 
## Owner PID 247 startup report and active-restore classification candidate — 2027-01-01

- Owner supplied a fresh Runtime Identity for exact Production `03e8607c274aa0ac6a761a3402b55d39e3ef0732`, branch `gitops-v0.4-final`: HOTFIX123 PASS, Runtime Match=True, complete source bundle, and Public Runtime Probe PASS. Production code SHA is independently confirmed.
- Process start `2027-01-01T02:56:46Z`; module import `0.4469s`; module definition `0.0074s`; module ready `02:56:52.049Z`; first app script entry `02:57:49.179Z`. The measured `57.1305s` handoff decomposes into `38.441s` from module-ready to browser navigation and `18.688s` from navigation to first script entry. It is not a continuous Python import or CPU stall; same-thread CPU was unavailable because the thread changed, while process CPU was `2.4777s`.
- The browser sample recorded FCP `18.808s` after navigation, 17 long tasks totaling `2.960s` (max `0.511s`), 70 scripts (`891,959B` transferred), and composer visible at `28.4576s`. Existing long-task data is aggregate and does not identify a responsible script/package; no UI or dependency change is justified by these metrics alone.
- One `latest_saved_conversation_restore=ERROR` was observed (`0.9921s`); the following run skipped the restore phase. Do not infer that restoration passed. The current code remains fail-closed: a failed exact owner-scoped active restore blocks Send on the incomplete room and offers an exact-pointer retry.
- Candidate branch `perf/classify-active-restore-failure-20270101` starts from the exact Production SHA above. Its only application change is measurement metadata: classify the exception chain into a fixed allowlist (`TRANSPORT_TIMEOUT`, `TRANSPORT_CONNECTION`, `AUTH_TRANSIENT_FAILURE`, `AUTH_FAILURE`, `REPOSITORY_FAILURE`, `LOCAL_VALIDATION_FAILURE`, `UNCLASSIFIED`). Only the category is exported; no exception message, traceback, ID, prompt, token, URL or browser storage is recorded.
- The restore outcome, exact owner scope, canonical validation/checksum, encrypted pointer, retry target, fail-closed Send block, Auth/recovery gate, full History behavior, Message→Request→Round, providers, Chairman, voice and Send flow remain unchanged. The category is diagnostic only and is added to the existing bounded runtime phase telemetry.
- Candidate validation is pending at this document checkpoint. No Production merge/deployment, provider call, database write, Auth/RLS, secret, billing, Cloudflare, permission or hosting setting change occurred. Strict $0 and the immutable Acceptance Baseline remain unchanged.

 
## Owner PID 246 — post-PR #579 Runtime Identity and startup report — 2027-01-01

- The owner supplied a fresh in-app Runtime Identity from process PID 246, started at `2027-01-01T04:04:22Z`, and confirms exact protected Production `f754e7ed290fae48dda733eed8b82cffa04035b9` via `git_rev_parse_HEAD`. HOTFIX123 PASS; Runtime Match=True; V26.3 Message→Request→Round and HOTFIX145 preserved; Public Runtime Probe PASS and matches the attestation; source bundle complete; integrity checks not skipped. Source bundle SHA-256: `161e2b641848d3eb020d878b3229efaa830efc6c6b1f4056fa2e9942d4bc5f30`.
- Runtime diagnostics build = `0.0154s`; full public identity build = `0.0150s`; payload assembly = `0.0004s`; identity validation = PASS. Import started `04:04:28.299Z`, finished `04:04:28.697Z` (`0.3983s)); module ready `04:04:28.705Z`; first app-script entry `04:05:13.299Z`. Module-ready→first app script = `44.5941s`; process-start→import start = `5.843s`; process-start→first app script = `50.843s`. Process CPU across the module handoff = `3.6272s`, thread changed; thread CPU is intentionally unavailable. This is not a Python import stall.
- Browser: page response start `358.9ms`; DOMContentLoaded `1.5628s`; First Contentful Paint `3.476s`; app shell observed `4.5456s`; room title observed `5.550s`; composer panel inserted `7.1746s`; native textarea inserted `8.985s` and visible `8.9935s` (insertion→visible `8.5ms`). The first room therefore reaches its composer much earlier than the previous owner sample (FCP `18.808s`, composer `28.4576s`). The shell/title markers are observer observations, not exact DOM insertion timestamps.
- Browser recorded 18 long tasks totaling `5.356s`, maximum `0.858s`; the observer began `4.176s` after navigation. During composer wait, 3 long tasks totaled `1.168s` (max `0.450s`). Network resources: 70 scripts / `891,959B` transfer, max duration `1.0769s`; two images / `308,121B`; four stylesheets / `27,689B`. No responsible script/package is identified by this aggregate evidence.
- Runtime diagnostics control: click→expander `13.9ms`; click→copy control visible `2.1365s`. Identity generation is not the bottleneck.
- Auth/recovery remains intact: recovery readiness `1.7642s`, recovery listener READY, saved session revalidated, Auth gate ALLOWED. Do not bypass this security gate.
- Restore remains unresolved: run 1 AUTH_BLOCKED; run 2 ROOM_COMPLETED with one `latest_saved_conversation_restore=ERROR` (`0.9051s)); run 3 IN_PROGRESS with restore SKIPPED. The run-2 event does not contain `failure_category`, despite the PR #579 allowlisted classifier. The later SKIPPED aggregate state is not a restore PASS and must not erase the prior per-run event.
- PR #579 is merged at exact Production SHA above and its CI/ZIP, Mobile/Auth, Voice, RLS and HOTFIX164.15/.16/.17 checks passed. The owner’s in-app Runtime Identity independently proves the live process is on the merge SHA.
- Anonymous post-merge workflow `#53084276525` failed after 15 probe attempts with `RUNTIME_PROBE_CODE_BLOCK_TIMEOUT`, although health returned HTTP 200/ok. Its report never read the runtime SHA or source bundle. This is a known anonymous probe render/access residual, **not** a mismatch against the owner-authenticated Runtime Identity.
- Narrow follow-up candidate `perf/return-restore-diagnostic-outcome-20270101` replaces the transient SessionState-key handoff with an explicit local diagnostics result passed from the restore function to the existing phase recorder. It retains the fixed category allowlist and exports no exception text, traceback, IDs, prompts, tokens, URLs or storage values. Restore result, owner scope, canonical checksums, encrypted pointer, fail-closed Send, retry target, Auth gate and user-visible behavior are unchanged.
- Strict $0. No provider calls, inference, database writes, Auth/RLS/schema changes, secrets, billing, Cloudflare, permissions or hosting changes. Immutable Acceptance Baseline remains `0d636f59ba8a79bbe011a4d68d4ba733fda3c646` / `0c2958a4c6886a5a169c68c131cd087067b50284`.


## PR #580 first CI attempt — test expectation correction — 2027-01-01

- First push CI run `#53086552216` completed the full regression attempt with `1,891 passed, 3 skipped, 1 failed`. The only failure was the source-order assertion `test_latest_restore_runs_after_first_room_title_but_before_sidebar_and_active_chat`, which still searched for the former direct restore-function call after the candidate intentionally routed it through `_restore_latest_saved_conversation_with_diagnostics()`.
- This was a stale test expectation, not an observed application/runtime regression. The follow-up commit changes only that source-level assertion to verify the wrapper remains between the room title and sidebar; the restore execution semantics remain unchanged. Exact-head CI must rerun on the corrected SHA; the failed attempt is retained, not relabelled PASS.
- No Production source, hosting, Auth/session, Supabase data, secrets, billing, Cloudflare or provider configuration was changed.
## 2027-01-01 — Optional Long Animation Frames (LoAF) diagnostic

- Added as a browser-only, measurement-only extension to the existing startup timing report. The existing ai-council-browser-startup-telemetry/v5 contract remains unchanged; the new nested record is separately versioned as ai-council-long-animation-frame-telemetry/v1.
- The observer is feature-detected through PerformanceObserver.supportedEntryTypes, observes only for a bounded 15-second window, processes at most 64 script-attribution entries per frame, and retains aggregate durations/counts only.
- The copied report exposes only numeric aggregates plus fixed, allowlisted invokerType and windowAttribution enum buckets. It does not expose sourceURL, function names, the raw invoker string, Window references, script objects, prompts, text, form values, conversations, URLs, browser storage, credentials or Auth/session state.
- The observer is optional: unsupported or failed feature detection is recorded as UNSUPPORTED; no Council or UI function depends on the API. The full existing Long Tasks observer remains unchanged.
- Interpretation limit: the enum buckets identify the browser callback category and execution-window relationship, not a specific JavaScript package or source file. MDN marks LoAF script attribution as limited availability/experimental; cross-origin frames and worker execution may not provide script attribution. Do not claim a unique root cause when the API reports no attribution.
- This change does not alter room rendering order, Auth/recovery, restore, History, persistence, Send, participants, Chairman, voice, provider dispatch, Message->Request->Round, secrets, Cloudflare, Supabase or billing. Strict $0 remains.
- References: https://developer.mozilla.org/en-US/docs/Web/API/Performance_API/Long_animation_frame_timing ; https://developer.mozilla.org/en-US/docs/Web/API/PerformanceScriptTiming ; https://www.w3.org/TR/long-animation-frames/.

## PR #582 — mobile acceptance integration

- The first PR-head phone browser attempt exposed a stale exact-key assertion that listed only the original v5 telemetry fields. The application layout, brand, release badge and spacer assertions passed before the test failed only because the additive `long_animation_frame_telemetry` field was not yet in the expected set.
- The mobile acceptance test is updated to include the nested record and validate its exact allowlisted keys, schema, status, numeric aggregates, boolean truncation flag, and the fixed invoker/window enum buckets.
- The failed attempt remains recorded as FAILURE; only a new final-head run can establish acceptance. The test permits `UNSUPPORTED` so LoAF remains optional across browser versions.

## PR #582 — monotonic LoAF comparison in phone acceptance

- The first nested-record phone check exposed a second expected behavior: the observer's aggregate values advance between the initial browser snapshot and the later Runtime Diagnostics clipboard copy. A byte-for-byte comparison was therefore invalid.
- The test now requires exact schema/keys and legal observer state progression, while checking monotonic frame/script counts, duration aggregates, callback/window buckets and truncation state. It allows 0.051 ms only for the one-decimal serialization precision used by the copy projection.
- This is a test/diagnostic consistency correction only; the application observer and Council behavior remain unchanged.


## Owner Runtime Identity and LoAF zero-renderStart correction candidate — 2027-01-01

- Owner supplied a fresh in-app Runtime Identity for exact protected Production `gitops-v0.4-final` SHA `567883c6ee46b7b0876e119e3bcf7b0bcdc3219b`, PID 247, process start 2027-01-01 18:18:40 AST. HOTFIX123 PASS; Runtime Match=True; V26.3 Message→Request→Round and HOTFIX145 preserved; complete source bundle and Public Runtime Probe PASS; integrity checks were not skipped.
- Runtime source-bundle SHA-256: `4760a0aaad303c4de9cf9cba707e1aacbcabdc35351fb7dadce1d2d86f539703`; probe source-bundle SHA-256: `c919632bdf7347204e1541276bb1cc2fd82b04e48e17fffcda34913b94492de5`.
- Browser opening: FCP 3.064s; app shell 3.836s; room title 4.965s; composer panel inserted 6.294s; native textarea inserted 7.067s and visible at 7.072s (5.1ms after insertion). Long Tasks: 13 entries / 4.061s total / 875ms maximum. JavaScript resources: 70 entries / 891,959 bytes transferred. The one LoAF script entry is classified only as `module_script` with 874.4ms duration; its source file/package is not identified.
- The LoAF entry duration is 875.4ms and blocking duration 825.3ms. Its `renderStart` value was zero (inferred from the reported phase aggregates and confirmed by the source calculation below); W3C specifies zero to mean no rendering update occurred. In that case the work duration is the full frame duration and render duration is zero. References: https://w3c.github.io/long-animation-frames/ and https://developer.chrome.com/docs/web-platform/long-animation-frames.
- **Telemetry defect identified:** the deployed code treated numeric zero as a valid render timestamp because its finite-value guard accepts zero. It consequently computed `frameEnd - 0` and reported `render_phase_total_ms=18068.5`, an absolute navigation-relative timestamp, not 18 seconds of rendering. This was not actual UI render latency and must not be used to target CSS/layout changes.
- Isolated candidate branch `perf/fix-loaf-zero-renderstart-20270101` starts exactly from the Production SHA above. The proposed correction treats `renderStart === 0` as a non-rendering frame: full `frameDuration` is counted as pre-render work, render phase remains zero; non-zero render timestamps are accepted only within the frame interval. A focused regression test protects the zero sentinel and valid timestamp bounds.
- This is browser diagnostics math only. It does not change the UI, render order, Streamlit widgets, room startup flow, Auth/recovery, restore, Saved History, persistence, Send, attachments, Voice, providers, models, participants, Chairman, the retired Auditor, Message→Request→Round, data, secrets, Cloudflare, billing, or permissions. Strict $0 remains.
- Process timing qualification: main import was 0.4564s. The 285.9404s module-ready-to-first-script interval spans the Streamlit worker's module-ready point to the first session script and is not a browser navigation/load duration. Do not treat it as user-visible app loading time or an import bottleneck.
- Saved History was deferred and not measured in this sample. The empty-draft restore completed in 0.899s; a later skipped restore reflects the one-time marker being consumed. Runtime Identity diagnostics build took 0.015s; click-to-copy-control-visible was 2.3721s; clipboard-write completion remains unmeasured.


## PR #583 first CI attempt — regression-assertion correction — 2027-01-01

- Exact PR-head AI Council CI run #53159353359 passed the continuity preflight and frozen HOTFIX164.30 identity contract, then ended FAILURE in the regression suite: `1,894 passed, 3 skipped, 1 failed`.
- The only failure was the newly added source regression assertion. It searched for the substring `render_phase_total_ms`, which also appears inside the valid field name `pre_render_phase_total_ms`. The application calculation itself was not the failing assertion; no runtime or functional regression was reported.
- The test is narrowed to reject only a call to `addDuration("render_phase_total_ms", ...)` inside the `renderStart === 0` branch. The first CI failure remains recorded and is not relabelled. A new exact-head CI run is required on the corrected commit.
- No production source, UI, Auth/session, restore, History, Send, Voice, provider, database, secrets, billing, Cloudflare, permission or hosting change was made to address this test-only failure.


## Owner live Council execution-speed observation — Request a6ea80e5 — 2027-01-01

### Runtime identity and request binding

- Owner supplied the in-app Runtime Identity for PID 247, process start `2027-01-01 22:52:42 AST` / `2027-01-01T19:52:42Z`, on protected Production `gitops-v0.4-final`.
- App-observed checkout SHA from `git_rev_parse_HEAD`: `aa2bc4374083b704678b734871afe2aed2daddf6`; HOTFIX123 Release Identity Gate PASS; Frozen Provider `V22.1-HOTFIX123.2-SINGLE-REQUEST-DETERMINISM-LIVE-CASCADE`; Runtime Match=True.
- V26.3 authoritative Conversation Persistence / Message→Request→Round chain and HOTFIX145 core are present. Source bundle is complete; Public Runtime Probe PASS and matches runtime attestation; integrity checks were not skipped.
- Runtime diagnostics build completed in `0.0176s`; identity validation PASS in `0.0000s`; public Runtime Identity build `0.017s`; payload assembly `0.0005s`.
- Browser telemetry reports FCP `3,456ms`, room title `5,538ms`, composer visible `10,380.7ms`, and native textarea visible `10,380.7ms`. Browser long tasks: 21 entries, `5,445ms` total, maximum `792ms`. These are room-startup observations, not message-send or provider-generation durations.

### Owner-reported fast Send and participant responses

The owner explicitly reports that after the latest PR, the Send interaction felt markedly faster and all three participant answers arrived very quickly. The live Request shown in the room was `a6ea80e5319c4e83a9a91fdd2ea3c996` (Round 1). The displayed provider execution timings were:

| Participant | Executed model | Provider execution time | Transport / completion |
|---|---|---:|---|
| DeepSeek | `deepseek-flash` | `3.167s` | HTTP 200; SUCCESS; STOP |
| Groq Cloud | `openai/gpt-oss-120b` | `1.475s` | HTTP 200; SUCCESS; STOP |
| Cloudflare Workers AI | `@cf/google/gemma-4-26b-a4b-it` | `8.574s` | HTTP 200; SUCCESS; STOP |

All three participant responses selected C) 16% and independently showed the correct mass-balance calculation: initial solute mass `40 × 0.20 = 8 kg`; final solution mass `40 + 10 = 50 kg`; final mass fraction `8 / 50 × 100 = 16%`. This is a positive owner-observed live functional/performance signal for this one Request.

### Important qualifications — do not overstate causality or completion

- PR #587 (`fix(deepseek): preserve completion and transport evidence`) changes DeepSeek completion/transport evidence handling; it does not change Send widget topology, provider concurrency, model selection, prompts, time/token budgets, or execution scheduling. The speed observation occurred after its merge, but these timings alone do **not** prove PR #587 caused faster Send or faster generation. Preserve this as temporal correlation and an owner-reported improvement, not a proven causal performance regression/fix.
- The provider execution durations are per-attempt provider timings, not an end-to-end Send click-to-first-response or Send click-to-all-responses measurement. No prior comparable baseline for this exact prompt/seat set is supplied, so do not calculate a percentage improvement or claim a general speedup.
- Three participant answers succeeded, but the Chairman/Gemini final summary did **not** complete: `FAILED / PROGRESSIVE_CHAIRMAN_WORKER_EXCEPTION`; no final synthesis was produced. Therefore this Request is not an end-to-end Council PASS. Do not conceal or relabel the Chairman failure.
- The displayed result says Cloudflare and Groq shared the same Request/Round but their context-transfer receipt is `NOT_PROVEN`. Matching answers do not prove the exact destination request body. Keep the transfer-evidence limitation explicit.
- DeepSeek is an explicitly owner-authorized **paid/prepaid** API seat, not a Free-tier provider. The owner initiated this live test. Its `3.167s` result is not evidence of compliance with the strict $0-only policy. No claim is made about the exact charge because no billing evidence was supplied. Keep all other provider/infrastructure cost restrictions unchanged; do not initiate further DeepSeek calls absent explicit authorization.

### Interpretation and next measurement boundary

- Positive evidence: one owner-observed Send/response cycle with three fast successful participant outputs, correct independent calculations, and preserved HTTP/finish-reason diagnostics.
- Not established: a repeatable population-level latency improvement, causality attributable to PR #587, end-to-end Council completion, Chairman performance, or verified Groq/Cloudflare context-body transfer.
- Do not repeat the successful live request merely to obtain another timestamp. If a future code-relevant change or real regression justifies performance comparison, compare a separately instrumented click-to-accepted-Request, click-to-first-participant, per-provider execution, click-to-all-participants, and Chairman-finalization durations on matched Free-only test conditions. Do not use DeepSeek for a $0 benchmark.
- Preserve Message→Request→Round identity, participant answer bytes, single Chairman invocation, independent Auditor isolation, provider allowlists/cascades, Send duplicate protection, Auth/session, persistence, and strict $0 / no paid fallback / no Local Engine. No secrets, billing, account, DB, Auth/RLS, Cloudflare or permissions changes are authorized by this observation.
