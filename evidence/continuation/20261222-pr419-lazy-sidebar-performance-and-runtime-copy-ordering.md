# PR #419 — lazy advanced sidebar rendering and complete Runtime Identity startup snapshot

Date: 2026-12-22  
Production branch: `gitops-v0.4-final`  
Previous Production SHA: `9748d911f2a1c823ebd475494d7726b6b7b684ab`  
PR: https://github.com/Mamoussa1966/free-chat-app/pull/419  
Validated PR head: `15786e41cb3038d7f26014933bb3f893c7f825ce`  
Squash merge SHA / verified Production HEAD: **`2373fc5d54b8d9fbbaf3a8c45e638dfb7ec76980`**

## 1. Exact predecessor runtime evidence and root cause

The owner supplied an authenticated Runtime Identity report for the exact predecessor Production SHA `9748d911f2a1c823ebd475494d7726b6b7b684ab`:
- Git checkout provenance: `git_rev_parse_HEAD`, branch `gitops-v0.4-final`; HOTFIX123 PASS; Runtime Match=True; complete source bundle; Public Runtime Probe PASS and attestation match.
- Browser milestones from navigation: FCP 2,732 ms; app-shell 3,597.9 ms; room title 7,497.2 ms; primary composer input and Send control visible at 9,525.9 ms.
- Thus the sampled navigation-to-ready-to-type interval was about 9.53 seconds. Shell→title was about 3.90 s; title→composer was about 2.03 s.
- Auth gate aggregate 22.2 ms; saved session revalidation 0; active-conversation hydration 0.2 ms; canonical reconciliation 0; history remained DEFERRED; recovery readiness wait 1.4593 s; room shell server render 77.8 ms; global shell policy 4.6 ms; sidebar 23.1 ms.
- Process start 01:02:11 UTC; module ready 01:02:18.613 UTC; first browser navigation time origin 01:03:06.941 UTC; first app script entry 01:03:09.532 UTC; script count 4. The 50.919 s module-ready→first-script interval was process idle before browser navigation, not browser-open latency; the browser navigation preceded script entry by about 2.59 s.

**Confirmed measurement defect:** the Runtime Identity copy payload was snapshotted before `conversation_timeline_render`, `participant_controls_render`, and `composer_server_render` were recorded later in the same app script. The values existed in the source but were absent from the copied report. We therefore could not attribute the remaining roughly 2 seconds between title and composer to the server-side participant/composer code, browser rerender, or widget mounting.

**Confirmed optimization opportunity:** several collapsed advanced sidebar panels still eagerly ran heavyweight read-only report/audit builders on every normal app run. These included operational evidence and source-bundle projection, Runtime Identity copy payload, historical/provenance/V23 audit construction, provider/bridge diagnostics, synthesis/evidence matrix, Request history indexing/comparison, and Production Core/A-B/C report rendering. Core startup identity, session validation, conversation hydration, canonical reconciliation and the primary composer are not optional and were not moved.

## 2. PR #419 implementation

PR #419 was opened as a draft against the exact Production base `9748d911...`, revised through test failures found before merge, marked Ready only after the final exact-head workflow set succeeded, and squash-merged with an expected-head guard.

Exactly seven files changed:
- `main.py`
- `tests/browser/test_mobile_acceptance.py`
- `tests/test_council_mobile_ux.py`
- `tests/test_hotfix151_2_full_audit_action_bar.py`
- `tests/test_hotfix151_4_single_audit_heading.py`
- `tests/test_hotfix156_mobile_ui.py`
- `tests/test_startup_phase_telemetry.py`

### Lazy advanced sidebar projections

Streamlit 1.66.1's `st.expander(on_change="rerun", key=...)` and `.open` interface is used to defer content computation until the owner explicitly opens a panel. Stable keys are assigned to the existing operational evidence, runtime diagnostics, HOTFIX118, Conversation Runtime/Provenance, V23, provider diagnostics, bridge diagnostics, synthesis details, source-evidence matrix, Request history, and Production Core/A-B/C panels.

The heavy read-only builders now execute only inside their corresponding open panel. The existing headings, buttons, copy/print/download/export actions, audit payload schemas, comparisons and content remain available when opened. Unit tests fail if a collapsed operational panel calls the report builders or if a collapsed technical audit invokes the audit functions.

Request-history indexing, cross-round comparisons and evidence dossier creation are deferred until its panel is open. Existing Request records remain the only authoritative source. No conversation data is discarded, truncated, rewritten or re-keyed.

### Runtime Identity report now includes the same-run phases

The advanced Runtime Identity cockpit is rendered after the initial conversation timeline, participant controls and primary composer render durations have been recorded. The report receives a fresh caller-owned `_startup_phase_snapshot(st.session_state)`; the helper continues to preserve that caller-supplied snapshot rather than replacing it with a stale session-state copy.

The browser runtime-copy element remains in the app's main document. It is mounted only when the owner opens the Runtime diagnostics panel. The Playwright phone test confirms the copy widget is absent while the panel is collapsed, then waits for the Streamlit rerun to mount it after the owner opens the panel before reading the report.

### Preservation boundary

No code changes were made to Supabase Auth, recovery, Turnstile, browser session bridge, account switching, RLS policies, database schema/migrations, saved-history access policy, canonical Message→Request→Round persistence, provider dispatch/allowlists, Chairman execution, release identity gates or zero-cost model rules. Core startup identity, Auth/session checks, active conversation hydration and canonical reconciliation remain in their existing startup order.

No provider API calls, Production data writes, paid operations, secrets/billing/permissions changes, Cloudflare account/Worker changes or manual Streamlit reboot occurred.

## 3. Intermediate failures found and corrected before merge

We did not treat the first green-looking result as sufficient. Two rounds of pre-merge test failures were diagnosed and corrected on the feature branch; neither failing state was merged.

1. The first exact PR CI run showed **5 failed, 1,590 passed, 3 skipped**. The failures were existing V23 source-contract tests that expected the former literal `with st.expander(...)` layout and indent-specific download snippets. The implementation retained the V23 panel and its Run Audit, Copy, Download, Print and A/B/C controls under the new lazy-expander contract. The five tests were updated to assert the stable panel key, `.open` gating, container membership and the continued presence of all actions. The tests no longer rely on the old source formatting.
2. The next phone browser run showed **1 failed, 1 passed** because Playwright read the expander's text immediately after clicking its summary, before Streamlit completed the rerun that mounts lazy content. The test now waits for the actual main-document Runtime copy widget to become visible after opening the panel, then validates the runtime content. This fixes the test's synchronization with the documented rerun behavior; it does not weaken a product assertion.

The final exact tested head passed all required workflows below.

## 4. Exact PR-head acceptance — all required workflows SUCCESS

Exact tested source head: `15786e41cb3038d7f26014933bb3f893c7f825ce`.

- AI Council CI #50943384881: **1,595 passed / 3 skipped**; HOTFIX123 frozen identity and Production Core PASS; release ZIP integrity, SHA sidecar and full extracted-archive round trip PASS. Candidate SHA-256: `53cd0828e59676a05de41bcccf285202ca73cfe8be94ccd20f8e6d1acc594d0f`. The PR workflow ran on GitHub's synthetic `419/merge` ref; its generated attestation commit is the synthetic merge ref, while the PR head checked out was the exact SHA above.
- Push-triggered CI for the exact branch source run #50943376959: SUCCESS; full regression/package and ZIP sidecar/round trip completed.
- Mobile browser acceptance #50943384919: **2 passed**, including collapsed runtime-copy absence and post-open lazy runtime panel mounting.
- Supabase Auth login/encrypted restore/account switching #50943384919: **2 passed**.
- Voice virtual microphone/audio preview #50943384939: **2 passed**.
- Isolated local Supabase RLS/two-account #50943384851: SUCCESS; versioned migrations applied; `cloudflare_worker_admin_gateway.test.sql` and `council_conversations_rls.test.sql` completed with `Result: PASS`; `supabase stop --no-backup` stopped the local stack.
- Public Streamlit shell #50943384878: SUCCESS. Its anonymous deployed-SHA subcheck was skipped on the PR event as expected; this is not a runtime identity PASS.
- Zero review threads, zero review requests for changes, and no PR conversation comments at merge time.

## 5. Exact Production post-merge acceptance

PR #419 is CLOSED/MERGED. Production branch `gitops-v0.4-final` was directly re-read and compared to the squash merge SHA; compare result **IDENTICAL**, ahead 0 / behind 0.

Production merge SHA: `2373fc5d54b8d9fbbaf3a8c45e638dfb7ec76980`.

- AI Council CI #50944085425: SUCCESS, **1,595 passed / 3 skipped**, HOTFIX123/Production Core PASS; archive SHA-256 `4a93c695a7a7d45bf1bc2d67765f6b9d89458984f1f087a0061204a44d80b84b`; sidecar and ZIP round trip PASS.
- HOTFIX164.15 #50944085410: SUCCESS, **1,595 passed / 3 skipped**, frozen release identity PASS. Its conditional final-closure publication child #157267637347 remains SKIPPED under the existing strict evidence gate; it was not bypassed.
- HOTFIX164.16 #50944085419: SUCCESS, **1,595 passed / 3 skipped**, full archive round trip PASS.
- HOTFIX164.17 #50944085363: SUCCESS, **1,595 passed / 3 skipped**, Production Core and version contract PASS.
- Mobile phone acceptance #50944084856: SUCCESS, **2 passed**.
- Voice virtual microphone/audio preview #50944085369: SUCCESS, **2 passed**.
- The PR-head isolated local RLS/two-account suite passed and the local Supabase stack was stopped; this PR made no production DB/RLS change.

### Remaining hosted-runtime identity

Automatic post-merge Runtime Identity run #50944085407 / job #157267123565 is still **IN_PROGRESS** at the deployment wait / live Git HEAD + source-bundle probe in this checkpoint. This is a single automatically triggered observer; it was not manually dispatched or retried. The GitHub Production branch itself is confirmed identical to the merge SHA, but that does not independently prove which commit the hosted Streamlit process has loaded.

No numeric startup-speed gain is claimed yet. PR #419 reduces eager work for collapsed optional panels and ensures the next owner-copied report contains the current script's timeline, participant and composer server phase timings. The preceding owner report for `9748d911...` remains the baseline (composer ready at 9,525.9 ms); it must not be reused as runtime evidence for the new SHA.

The only remaining owner delta is one authenticated, read-only Runtime Identity → Copy report from the already signed-in app after exact SHA `2373fc5d54b8d9fbbaf3a8c45e638dfb7ec76980` is loaded. It should show `git_rev_parse_HEAD`, HOTFIX123 PASS, Runtime Match=True, complete source bundle, matching Public Runtime Probe, positive script count, the browser app-shell/title/composer timings and same-run `conversation_timeline_render`, `participant_controls_render`, `composer_server_render` and corrected title render durations. No prompt, Send, provider request, secret, credential or manual reboot. Do not repeat the already supplied reports for `d5bcb82...` or `9748d911...`.

Strict $0. No provider API calls, Production conversation/Auth/RLS/schema mutations, secrets, billing, permission, Cloudflare or hosting changes. Canonical Message→Request→Round and all security gates remain intact.

