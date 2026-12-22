# PR #418 — hosted badge observer optimization and composer startup measurement

Date: 2026-12-22  
Production branch: `gitops-v0.4-final`  
Previous Production SHA: `d5bcb82e974443a62c68111e55d7d2392a2d1e5d`  
PR: https://github.com/Mamoussa1966/free-chat-app/pull/418  
Validated PR head: `7db24c89be4c981c4c0b7ad1e0df81100a3ed6b8`  
Merge SHA / verified Production HEAD: **`9748d911f2a1c823ebd475494d7726b6b7b684ab`**

## 1. Owner-supplied predecessor Runtime Identity and timing

The owner supplied the complete read-only Runtime Identity report for the exact predecessor Production SHA `d5bcb82e974443a62c68111e55d7d2392a2d1e5d`. It identified the checkout through `git_rev_parse_HEAD`, branch `gitops-v0.4-final`, HOTFIX123 Release Identity Gate PASS, Runtime Match=True, complete source bundle, and Public Runtime Probe PASS/match.

The report's live browser telemetry was:

| Milestone | Measured value |
|---|---:|
| Navigation response start | 341.3 ms |
| DOMContentLoaded | 1,039.1 ms |
| Load event end | 1,039.3 ms |
| First Contentful Paint | 2,688.0 ms |
| Observer started after navigation | 3,469.2 ms |
| App-shell marker observed | 3,641.8 ms |
| Room-title marker observed | 6,835.7 ms |

The interval between shell marker and room title was about 3.194 seconds. This is the first authenticated browser evidence that separates shell from title appearance. It is a predecessor measurement only and must not be reused as proof of the new merge SHA.

The same report showed process/module timestamps: process start 00:33:11 UTC, module import start 00:33:18.306 UTC, module import completed/module-ready 00:33:18.749–00:33:18.751 UTC, first browser navigation time-origin at 00:34:37.615 UTC, and first app script entry at 00:34:40.124 UTC. The reported 81.373-second module-ready→run_app interval therefore represents a long-lived Streamlit process idle before the first page request; the browser navigation began about 2.509 seconds before the app script entry. It is **not** an 81-second browser open latency and is not attributable to Auth, recovery, or database loading.

Server phase timings on that predecessor: room shell 0.0857 s; title render call 0.109 s (the former metric boundary was later corrected); Supabase Auth gate aggregate 0.025 s; recovery readiness wait 1.4942 s; active conversation hydration 0.0002 s; canonical reconciliation 0; saved history DEFERRED. Auth/session checks and saved-history retrieval are therefore not justified targets for weakening or bypassing.

## 2. PR #418 implementation

PR #418 was opened as a draft against the exact Production base `d5bcb82...`, reviewed on its final tested head, then marked Ready and squash-merged with an expected-head guard. It changed exactly four files:

- `main.py`
- `tests/browser/test_mobile_acceptance.py`
- `tests/test_council_mobile_ux.py`
- `tests/test_startup_phase_telemetry.py`

### Hosted badge observer

The previous callback repeatedly queried every `a[href]` in the whole document after DOM mutations. The replacement performs one initial document scan and subsequently inspects only newly inserted element subtrees or the specific element whose `href` changed. It continues hiding both `streamlit.io` and `www.streamlit.io` links using the same important display rule.

A versioned migration guard disconnects the old observer on already-open tabs before installing the targeted observer. This prevents an old client-side observer from continuing its expensive full-document scan after the new version is loaded. It is a browser-side workload reduction; no content, access, or routing behavior is changed.

### Read-only composer readiness telemetry

The existing `ai-council-browser-startup-telemetry/v1` payload now also records `composer_visible_status` and `composer_visible_after_navigation_ms`. It detects only the presence and visible geometry of the known composer panel, textarea widget wrapper, and form submit control. It never reads a draft, input value, prompt, chat text, label text, session, token, cookie, or provider payload.

The observer ends as soon as the shell marker, room title, and composer are all observed. On login/recovery views where the authenticated composer is intentionally absent, a bounded 15-second timeout records `NOT_OBSERVED` for any remaining milestones and disconnects. The runtime diagnostic copy projection allows these new timing fields and status.

### Server-side startup phase measurement

Three separate timings were added: `conversation_timeline_render`, `participant_controls_render`, and `composer_server_render`. The first-room-title render-call timer now starts immediately after room-shell rendering; script-entry elapsed time remains separately anchored to the first app script entry. No UI element was reordered or removed.

## 3. Exact PR-head acceptance — all required checks SUCCESS

Exact validated PR head: `7db24c89be4c981c4c0b7ad1e0df81100a3ed6b8`.

- AI Council CI #50938737744: **1,592 passed / 3 skipped**; frozen HOTFIX164.30/HOTFIX123 identity PASS; Production Core PASS; ZIP/SHA sidecar and extracted-archive round trip PASS. Candidate SHA-256: `91b58c84478846a370c084e8882e3d16b394d1616482ad742ed375b5c874d034`.
- Push CI #50938730819: **1,592 passed / 3 skipped**; Production Core PASS; ZIP/SHA sidecar and full round trip PASS. Candidate SHA-256: `d416975e7b0bf559014e0ab33dbdab44ef5f8debc55508642dd5e9685ebc930b`. Artifact: [17497465918](https://github.com/Mamoussa1966/free-chat-app/actions/runs/50938730819/artifacts/17497465918).
- Supabase local migrations and PostgreSQL RLS/two-account isolation #50938737793: SUCCESS; reset/migrations, RLS test and local stack cleanup all completed.
- Browser mobile Council acceptance #50938737785: **2 passed**. It checked visible shell/title/composer ordering and inserted/nested/changed-href hosted links.
- Supabase Auth login/encrypted restore/account switching #50938737785: **2 passed**.
- Virtual microphone/audio preview #50938737741: **2 passed**.
- Public Streamlit shell #50938737768: SUCCESS.
- PR reviews, unresolved review threads and PR comments: none at merge time.

Two intermediate test-only issues were caught and corrected before merge: strict source-contract assertions required preserving `const doc = window.document`, and the installed Playwright signature required `arg=badge_probe` for `wait_for_function`. Both were corrected on the PR branch and the final exact-head CI/browser suite passed. Neither intermediate state was merged or deployed.

## 4. Exact Production post-merge acceptance

PR #418 is CLOSED/MERGED. Production branch `gitops-v0.4-final` was directly re-read and compared with the merge SHA; compare result was **identical**, ahead=0, behind=0.

Production merge SHA: `9748d911f2a1c823ebd475494d7726b6b7b684ab`.

- AI Council CI #50939273615: **1,592 passed / 3 skipped**; HOTFIX123 identity and Production Core PASS; candidate archive SHA-256 `9898d7fc8947f9fb427f8abd554d88566d4afa556f5ade90d96cee2d3cbfa9ca`; sidecar, ZIP integrity and full release round trip PASS.
- HOTFIX164.15 #50939273513: SUCCESS, **1,592 passed / 3 skipped**, frozen identity PASS. Its conditional publish child #157251458340 remains SKIPPED by the existing strict final-closure evidence condition; this was not bypassed.
- HOTFIX164.16 #50939273507: SUCCESS, **1,592 passed / 3 skipped**, ZIP round trip PASS.
- HOTFIX164.17 #50939273582: SUCCESS, **1,592 passed / 3 skipped**, ZIP round trip and frozen identity PASS.
- Mobile UI / real Council phone viewport #50939273825: SUCCESS, **2 passed**.
- Voice virtual microphone/audio preview #50939274107: SUCCESS, **2 passed**.
- The isolated RLS/two-account check was completed successfully on the exact tested PR head; no RLS/schema file changed in this PR, so no production database operation was needed.
- The automated post-merge Live Runtime Identity workflow #50939273341, job #157250999507, is still **IN_PROGRESS** at its wait-for-deployment / live Git HEAD and source-bundle probe as of this report. The automatic public-shell subjob was skipped on the push event as expected. This report does not claim a live runtime identity PASS for the new SHA.

## 5. Security, data integrity and cost boundary

No Auth, Turnstile, recovery callback, session bridge, account switching, RLS, database schema/migration, saved-history retrieval, conversation persistence, Message→Request→Round chain, provider dispatch, Chairman, provider allowlist, or release identity gate was altered. No conversation record was created, read or written for this work. No provider inference/API call was made by the assistant or CI. No secret, credential, billing, permission, DNS/TLS, hosting, Cloudflare account or Worker configuration was changed. No paid operation or manual Streamlit reboot occurred. Cost policy remains strict **$0**.

The new telemetry contains only page timing values, fixed DOM-milestone statuses, and render phase durations; it does not inspect or export user content.

## 6. Remaining performance evidence and next action

The owner-supplied predecessor report resolves the meaning of the 81.373-second interval and shows the actual authenticated browser milestones for SHA `d5bcb82...`. PR #418 addresses the repeated observer work and improves observability of the actual Send-ready composer, but **no quantified speed gain is claimed yet**.

The one remaining action is a new owner-authenticated, read-only Runtime Identity → Copy report from the already signed-in app after it is serving exact Production SHA `9748d911f2a1c823ebd475494d7726b6b7b684ab`. It should show `git_rev_parse_HEAD`, HOTFIX123 PASS, Runtime Match=True, complete source bundle and matching Public Runtime Probe, positive script-run count, real browser shell/title/composer milestones and the three new server render timings. Do not send a prompt, press Send, run provider inference, disclose credentials, reboot Streamlit, or repeat the anonymous probe. The automated run #50939273341 remains the only automatic post-merge observer; no second observer was dispatched.

Until that exact-SHA report is available, GitHub Production source and post-merge CI are verified, while the hosted process identity and new browser timings remain pending. Do not weaken any security or persistence gate to pursue speed.
