# PR #173 — Restore status frame and relocate operational evidence

Date: 2026-12-06

## Owner request
The owner rejected PR #172's 80%-width status frame as visually poor and requested restoration of the prior full-width frame, with its information presented in one or two readable lines. The owner also requested moving the operational evidence cockpit (Runtime, Production CI, Cloudflare account evidence, owner release decision, G9 and raw JSON) out of the main conversation room and into the sidebar.

## Implementation
- PR: https://github.com/Mamoussa1966/free-chat-app/pull/173
- Branch: `ux/status-summary-and-evidence-sidebar-20261206`
- Base Production SHA: `901dfb99ab1a6d646673c13ef27ee673533e9267`
- Current candidate head: `ebf05d74d0d44643f23103df4f0060d7d23bf842`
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
An earlier push-triggered AI Council CI run #47690221458 was also in progress. Do not treat pending/in-progress checks as PASS. Recheck exact head `ebf05d74d0d44643f23103df4f0060d7d23bf842` before any disposition.

## Safety and deployment boundary
- PR #173 remains Draft / OPEN / UNMERGED. No production merge or hosted Streamlit rollout is claimed.
- No provider API/inference calls, Cloudflare API calls, database writes, paid operations, secret/permission/billing changes, Worker source/deployment/configuration changes, or production configuration changes were performed.
- Strict $0 remains binding.
- Owner decision remains PUBLIC BETA — GO; G9 remains CLOSED — PASS WITH RECORDED RESIDUALS.
- This UI source change does not establish the current hosted Streamlit runtime SHA. A fresh owner-visible runtime attestation is still required after any later promotion.
