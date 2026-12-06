# PR #171 — Production merge and live evidence checkpoint
Date: 2026-12-06 (UTC)

## Production source promotion
- PR: https://github.com/Mamoussa1966/free-chat-app/pull/171
- Final tested feature head: `ada2e9732540c22e77bd46a884ca357a7c538718`
- Squash merge commit: `79e5ca3659ef151404249bce6ce3eb4c0967554a`, merged at `2026-12-06T18:34:03Z`.
- Protected `gitops-v0.4-final` was independently verified at the exact merge SHA.
- Changed files: `build_release.py`, `council_evidence_tools.py`, `main.py`, `tests/browser/test_mobile_acceptance.py`, `tests/test_council_evidence_tools.py`, `tests/test_council_mobile_ux.py`. No Cloudflare Worker source file was part of this PR.

## Owner-requested compact status panel
The three-metric status panel is scoped to `council-status-compact`; labels, values, and caption are substantially smaller while preserving all three metrics and the qualification caption. CSS values: labels `0.55rem`, values `0.68rem`, caption `0.5rem`, with reduced metric/caption spacing. A real phone-browser acceptance assertion checks computed sizes (labels <=9.5px, values <=11.5px, caption <=8.5px). The exact-head mobile test passed; the panel did not modify eligibility, provider selection, dispatch or billing logic.

## Exact feature-head acceptance — `ada2e9732540c22e77bd46a884ca357a7c538718`
- AI Council CI PR run [47685767402](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47685767402): SUCCESS.
- AI Council CI push run [47685759724](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47685759724): SUCCESS.
- Phone UI [47685767391](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47685767391): SUCCESS; the compact metric bounds, fixed logo, exact zero-gap and scroll-stability checks passed.
- Voice smoke [47685767622](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47685767622): SUCCESS.
- Supabase Auth login/encrypted restore/account switching: SUCCESS.
- Isolated Supabase RLS [47685767466](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47685767466): SUCCESS; local stack startup, migrations, PostgreSQL RLS tests and full shutdown passed.
- Dependabot Python compatibility and PR Supabase Preview were skipped by workflow configuration.

## Exact Production post-merge acceptance — `79e5ca3659ef151404249bce6ce3eb4c0967554a`
- AI Council CI [47686061503](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47686061503): SUCCESS.
- Mobile UI [47686061527](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47686061527): SUCCESS.
- Voice smoke [47686061351](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47686061351): SUCCESS.
- HOTFIX164.15 [47686061416](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47686061416), HOTFIX164.16 [47686061344](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47686061344), and HOTFIX164.17 [47686061409](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47686061409): all SUCCESS.
- Read-only Controlled Account Acceptance [47686061568](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47686061568): workflow SUCCESS; report classification remains PARTIAL_UNVERIFIED.
- Production Status Report [47686163600](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47686163600): workflow SUCCESS; report_status WARN. Its current-commit CI is PASS and the last-30-day AI Council CI series is 90/90 success. Repository-wide historical workflow totals include failures/cancellations and are not attributed to this merge.
- Supabase Preview: SUCCESS. The publish-after-final-closure-evidence gate was SKIPPED.
- Official Cloudflare Workers Builds check for `ai-council-cloudflare-canary`, Build ID `c016ae06-b64d-423d-a48a-9a5dad3b6ff0`: SUCCESS. This build result alone does not prove the active serving version changed or maps to the current Worker source.

## Controlled Account evidence and residuals
- Report source SHA: `79e5ca3659ef151404249bce6ce3eb4c0967554a`.
- Report SHA-256: `160d015705871c4f65f1505a8617557a477dcbd11ca95c8e8c8bab0866ac791a`.
- Artifact: [16003246135](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47686061568); archive SHA-256 `78754f4aa381e070032a074ccffa69bdafc7c6a970b64d2e41d62dd8f9d61a23`.
- Overall remains `PARTIAL_UNVERIFIED`. Billable Usage v2 returned HTTP 403; billable Cost v2 returned HTTP 403; billing profile and unpaid-invoice reads returned HTTP 404. Workers AI metered usage/cost remain UNVERIFIED. Empty subscription or billing-history result sets are not proof of zero cost.
- Cloudflare read-only report shows the latest existing active Worker deployment at `2026-12-06T17:38:17Z`, one serving version at 100% traffic, and source mapping `MISMATCH_ACTIVE_VERSION_NOT_BUILT_FROM_CURRENT_PRODUCTION_SHA` (0 of 1 versions mapped). The report explicitly states it performed no Worker deploy or settings writes. The successful post-merge Workers Builds check is not a verified active rollout.
- Worker health/settings reads returned, but the usage execution model `standard` does not establish the account Free/Paid plan. Workers AI analytics are estimates, not a billing meter.
- Streamlit live process SHA, process start time and PID still require owner-visible runtime attestation. The read-only Production Status Report says it does not prove the currently served app matches Production HEAD. Therefore source promotion to the protected Production branch is confirmed; live Streamlit runtime deployment to the exact SHA is NOT YET PROVEN.

## Safety and release decisions
- No provider inference/API calls, Production Supabase DB/Auth/RLS writes, secret/permission changes, billing mutations, or Worker settings/deployment writes were made by the read-only evidence workflow.
- No paid fallback or dispatch-policy change was introduced. Strict $0 policy remains mandatory; evidence does not establish absolute zero billing while the account report remains PARTIAL_UNVERIFIED.
- Preserve owner decision `PUBLIC BETA — GO` and G9 `CLOSED — PASS WITH RECORDED RESIDUALS` independently from unresolved billing/active-runtime evidence.

## Issue checkpoint
- Issue #79 latest checkpoint: https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-7462646981
