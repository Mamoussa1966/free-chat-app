# PR #173 — Restore status frame and relocate operational evidence

Date: 2026-12-06

## Owner request
The owner rejected PR #172's 80%-width status frame as visually poor and requested restoration of the prior full-width frame, with its information presented in one or two readable lines. The owner also requested moving the operational evidence cockpit (Runtime, Production CI, Cloudflare account evidence, owner release decision, G9 and raw JSON) out of the main conversation room and into the sidebar.

## Implementation
- PR: https://github.com/Mamoussa1966/free-chat-app/pull/173
- Branch: `ux/status-summary-and-evidence-sidebar-20261206`
- Base Production SHA: `901dfb99ab1a6d646673c13ef27ee673533e9267`
- Current candidate head: `60a5e6a602e0c7429a881560092e46eac72993d1`
- Restored the status container to normal full-width Streamlit layout by removing the 80% width, 42rem cap, centering and frame-specific spacing overrides.
- Replaced three stacked metric widgets with a single readable summary line containing readiness, conversation message count and latest-round success, followed by one short qualification line. Font sizes remain at Streamlit defaults.
- Moved the operational evidence cockpit into a collapsed sidebar section. Retained Runtime, exact-SHA Production CI, Cloudflare classification and evidence age, owner PUBLIC BETA decision, G9 state and the safety qualification. Moved the full JSON report into a nested collapsed expander.
- Updated unit and 390x844 mobile browser assertions. The mobile test compares the frame width with the available content width, rather than the full viewport, to avoid false failures from Streamlit page gutters.

## CI state at checkpoint
Required exact-head runs were still in progress when this checkpoint was written:
- AI Council CI PR #47690225793
- Mobile UI acceptance #47690225697
- Voice browser smoke #47690225782
- Supabase RLS #47690225749
- Dependabot #47690225778 was skipped by its configured condition.
An earlier push-triggered AI Council CI run #47690221458 was also in progress. Do not treat pending/in-progress checks as PASS. Recheck exact head `60a5e6a602e0c7429a881560092e46eac72993d1` before any disposition.

## Safety and deployment boundary
- PR #173 remains Draft / OPEN / UNMERGED. No production merge or hosted Streamlit rollout is claimed.
- No provider API/inference calls, Cloudflare API calls, database writes, paid operations, secret/permission/billing changes, Worker source/deployment/configuration changes, or production configuration changes were performed.
- Strict $0 remains binding.
- Owner decision remains PUBLIC BETA — GO; G9 remains CLOSED — PASS WITH RECORDED RESIDUALS.
- This UI source change does not establish the current hosted Streamlit runtime SHA. A fresh owner-visible runtime attestation is still required after any later promotion.

## Follow-up — mobile width assertion calibration

- First mobile run [#47690225697](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47690225697) failed only because the new assertion incorrectly compared the full-width status frame to the viewport's full 390px width. The measured frame was 358px (91.79%), reflecting the normal 16px page gutters on both sides; the failure did not indicate an 80%-width frame.
- The browser assertion was corrected to require at least 90% of viewport width, which distinguishes the normal full-width content area (~91.8%) from the former 80% frame (~73%). No application code changed in this correction.
- Updated candidate head: `60a5e6a602e0c7429a881560092e46eac72993d1`.
- Exact-head reruns were started: AI Council CI [#47690448898](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47690448898), Mobile UI [#47690448895](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47690448895), Voice [#47690448920](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47690448920), and Supabase RLS [#47690448987](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47690448987). They were still in progress at this update. Dependabot [#47690448961](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47690448961) was skipped by condition.

## Exact-head verification update — `60a5e6a602e0c7429a881560092e46eac72993d1`

- AI Council CI PR [#47690448898](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47690448898): SUCCESS.
- AI Council CI push [#47690443431](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47690443431): SUCCESS.
- Mobile UI acceptance [#47690448895](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47690448895): SUCCESS. Real 390×844 phone viewport job PASS; Supabase Auth login/encrypted restore/account switching job PASS. The full-width status frame measurement assertion passed.
- Voice smoke [#47690448920](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47690448920): SUCCESS.
- Supabase RLS [#47690448987](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47690448987): still IN_PROGRESS at this update; do not mark PASS until terminal.
- Dependabot [#47690448961](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47690448961): SKIPPED by condition.
- PR #173 remains Draft / OPEN / UNMERGED. Production remains at base SHA `901dfb99ab1a6d646673c13ef27ee673533e9267`; no live deployment has occurred.
