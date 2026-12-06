# PR #172 — Status frame footprint correction and Production merge
Date: 2026-12-06 (UTC)

## Owner clarification and corrected UI interpretation
The owner clarified that the requested reduction applies to the enclosing frame, not the text inside it. The font-size reduction from PR #171 was therefore the wrong interpretation. PR #172 supersedes that visual choice by removing all scoped font-size/font-weight overrides and restoring default Streamlit typography.

Actual frame-only changes:
- Keyed frame: `council-status-frame`.
- Width: `80%` of its available parent width (20% reduction in width), max-width `42rem`, centered with `margin: 0 auto`.
- Bordered wrapper padding: `0.15rem 0.3rem`.
- Internal vertical/horizontal gaps reduced to `0.25rem`; metric gap `0.15rem`; metric/caption margins and padding removed.
- All three metric labels/values and the complete qualification caption are retained. No scoped `font-size` or `font-weight` CSS remains.

## Source promotion
- PR [#172](https://github.com/Mamoussa1966/free-chat-app/pull/172).
- Feature head: `6e69fbcd8c0b4880fbffb5450ae0b2c66c269e29`.
- Squash merge: `901dfb99ab1a6d646673c13ef27ee673533e9267`, merged at `2026-12-06T18:53:56Z`.
- Protected `gitops-v0.4-final` was independently re-read at exact merge SHA `901dfb...`.
- PR is CLOSED / MERGED.

## Exact feature-head acceptance (`6e69fbcd...`)
- AI Council CI PR [#47687794217](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47687794217): SUCCESS.
- AI Council CI push [#47687778708](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47687778708): SUCCESS.
- Real 390×844 phone UI [#47687794358](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47687794358): SUCCESS. Frame bounding-box <=81% viewport width and centered; metric typography lower bounds passed (labels >=12px, values >=16px, caption >=12px); existing zero-gap logo and scroll-stability checks passed.
- Voice smoke [#47687794258](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47687794258): SUCCESS.
- Supabase Auth login/encrypted restore/account switching: SUCCESS.
- Isolated local Supabase RLS [#47687794272](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47687794272): SUCCESS; local stack startup, migrations, RLS tests, shutdown and cleanup all passed.
- Dependabot compatibility and PR Supabase Preview were SKIPPED as configured.

## Exact Production post-merge acceptance (`901dfb...`)
All completed successfully:
- AI Council CI [#47688057969](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47688057969): SUCCESS.
- Mobile UI [#47688058041](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47688058041): SUCCESS.
- Voice smoke [#47688058086](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47688058086): SUCCESS.
- HOTFIX164.15 [#47688057970](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47688057970): SUCCESS.
- HOTFIX164.16 [#47688057911](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47688057911): SUCCESS.
- HOTFIX164.17 [#47688058000](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47688058000): SUCCESS.
- Controlled Account Acceptance read-only [#47688058024](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47688058024): workflow SUCCESS, report PARTIAL_UNVERIFIED.
- Supabase Preview: SUCCESS.
- Cloudflare Workers Builds: SUCCESS; Build ID `5c79f8f8-9b49-4dad-a36d-1a268569f00a`.
- Production Status Report [#47688135448](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47688135448): workflow SUCCESS, report_status WARN; current-commit CI PASS and last-30-day AI Council CI 91/91 success. Repository-wide 30-day aggregate: 1,000 runs, 641 successes, 95 failures, 152 cancellations, including historical/feature-branch activity. This WARN does not represent failure of current Production SHA CI.
- Post-merge Auth browser job and publish-after-final-closure gate were SKIPPED.

## Owner-supplied Streamlit Runtime attestation
Before PR #172 was merged, the owner supplied the following exact runtime block:
- Runtime checkout SHA: `79e5ca3659ef151404249bce6ce3eb4c0967554a`.
- Source: `git_rev_parse_HEAD`; branch: `gitops-v0.4-final`.
- Streamlit process start: `2026-12-06 21:45:00 AST` (Riyadh) / `2026-12-06 18:45:00 UTC`; PID `290`; source `linux_procfs`.
- HOTFIX123 Release Identity Gate: PASS; frozen Provider `V22.1-HOTFIX123.2-SINGLE-REQUEST-DETERMINISM-LIVE-CASCADE`; Runtime Match=True.
- V26.3 authoritative Conversation Persistence and Message→Request→Round chain, HOTFIX145 Core preserved.
This is accepted as owner-supplied evidence that the process matched the pre-correction Production SHA `79e5ca...` at that reported time. It predates the later merge at `18:53:56Z`; it is not proof that the same live process has since restarted/reloaded onto `901dfb...`.

The post-merge Production Status Report explicitly says `this_report_proves_current_live_deployment=false`. The new live Streamlit process SHA/start time/PID on `901dfb...` therefore remains unverified pending a post-merge owner runtime attestation.

## Controlled Account evidence and Cloudflare residuals
- Report source SHA: `901dfb99ab1a6d646673c13ef27ee673533e9267`.
- Controlled Account report SHA-256: `babf357b94809474219d748ef65701d1d7c069dabd3b3199bdee531b43e6e4d2`.
- Artifact [#16003307962](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47688058024), archive SHA-256 `bd8ce1e37130c4ab64d37dea0a0bd54f0e8dc21d33ff9cc8984b79fc98b6324c`.
- Overall remains `PARTIAL_UNVERIFIED`. Billable Usage v2 and Cost v2 returned HTTP 403; billing profile and unpaid-invoice reads returned HTTP 404. Workers AI metered usage/cost remain UNVERIFIED; absolute zero cost is not proven.
- Cloudflare subscriptions and billing history returned empty sets, which do not establish zero charges. Workers AI analytics estimate 10 inference calls and 181.7674 neurons for the returned row; it is not a billing meter.
- Worker health, settings, and analytics read checks passed, but active source mapping remains `MISMATCH_ACTIVE_VERSION_NOT_BUILT_FROM_CURRENT_PRODUCTION_SHA`: one active serving version at 100% traffic, 0/1 mapped to current Worker-source build. Worker source commit remains `56d17132a15305ed9a6af592c0e5d23458f162fb`. The successful Cloudflare build check does not establish that this active version serves that build. No Worker deployment/settings write occurred.
- Read-only account workflow performed no provider inference, Production Supabase writes, Auth/RLS writes, Worker deployment/settings write, secret/permission change, or billing mutation.

## Safety and owner decisions
- Strict $0 remains mandatory; no paid fallback or dispatch-policy change.
- Owner release decision remains `PUBLIC BETA — GO`.
- G9 remains `CLOSED — PASS WITH RECORDED RESIDUALS`.
- Do not overwrite these owner decisions because account billing evidence remains PARTIAL_UNVERIFIED or because post-merge runtime identity is pending.

## Issue checkpoint
- Issue #79: https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-7462926923
