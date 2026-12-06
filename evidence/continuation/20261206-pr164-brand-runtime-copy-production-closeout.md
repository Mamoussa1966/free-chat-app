# PR #164 — approved Council logo and full runtime diagnostic copy — 2026-12-06

## Owner authorization and promotion
- The owner explicitly authorized the scoped implementation, merge, and deployment in the current conversation.
- PR [#164](https://github.com/Mamoussa1966/free-chat-app/pull/164) was based on Production `gitops-v0.4-final` SHA `2784666b540ba8c929cc63a640602e52e54fbbca`.
- Final PR head: `20bf12c65fdc3faa618d1152be28af3ede535a1e`.
- PR #164 was Squash-merged at `2026-12-06T11:58:52Z`; merge commit and current Production branch HEAD: `df4e7e5a5a1fd43f95833800e53f8b09dd771152`.
- Final source scope: `main.py`, `tests/test_council_mobile_ux.py`, `tests/browser/test_mobile_acceptance.py`, and `tests/browser/test_supabase_auth_ui.py`.
- Repository ruleset required `CI / regression-and-package`, allowed Squash only, and required zero approving reviews. The exact required check passed before the merge; no review submissions or review threads were present.
- The Production branch was re-read after merge and matched the merge commit exactly.

## Corrected logo-rendering defect
- The approved visual identity remains **مجلس العقول — AI Council**, tagline **عقول متعددة، قرار أذكى.**, with the existing cyan/violet neural-brain and connected council-table mark.
- The first implementation attempt on PR head `c02543a54750d9dd5b4aefca129b78eac98fa306` exposed the actual defect: the mobile browser screenshot showed the bilingual wordmark and tagline but no logo mark. The mobile check failed while waiting for the inline SVG.
- The cause was the sanitized `st.html` path: inline SVG was removed from the rendered DOM while adjacent text remained. That head was not merged.
- The correction renders the same approved SVG through Streamlit's native `st.image(council_logo_svg, width=68)` component inside a keyed native Streamlit brand container. The wordmark and tagline remain in the same top-of-room brand block.
- The final mobile browser assertion checks the visible brand container, all three approved text strings, a decoded image, nonzero natural dimensions of at least 60×60, visible bounding dimensions, and visible CSS state. The exact final PR-head phone test passed.

## Complete runtime diagnostic clipboard
- The old SHA-only clipboard payload was replaced with a complete five-line runtime diagnostic payload:
  1. Runtime checkout commit SHA.
  2. Source and reference branch.
  3. Streamlit process start time in Riyadh and UTC, PID, and `linux_procfs` source; or an explicit `NOT_PROVEN` status when unavailable.
  4. HOTFIX123 Release Identity Gate, frozen Provider, and Runtime Match.
  5. V26.3 authoritative persistence / Message→Request→Round chain and HOTFIX145 Core Preserved status.
- The exact full payload is constructed from the same values used by the visible diagnostic fields. The button prefers Clipboard API and falls back to a temporary textarea plus `document.execCommand('copy')` if Clipboard API is unavailable or rejects the write.
- The UI exposes the button as `نسخ تقرير التشغيل كاملًا` / `📋 نسخ التقرير`, with a success/failure status.
- Unit tests assert the payload contains all expected diagnostic fragments and exactly five lines. The phone browser test clicks the actual embedded control, reads the actual browser clipboard, and verifies all five diagnostic categories. This passed on the final PR head.
- The separate Auth UI browser test was updated to use the new native Streamlit brand container. An earlier Auth UI attempt on head `aaeddfe7588cfd22fafd5a77dba92d4a55b74e6b` had actually logged in (the diagnostic found the logout button) but failed because it still queried the obsolete `.council-brand` CSS selector. This was a stale test locator, not an Auth rejection. The selector and diagnostic DOM probe were corrected; final-head Auth UI acceptance passed.

## Final PR-head acceptance — exact head `20bf12c65fdc3faa618d1152be28af3ede535a1e`
- AI Council CI, run [#47646516094](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47646516094): **SUCCESS**.
- Mobile UI browser acceptance, run [#47646515988](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47646515988): **SUCCESS**; both the real 390×844 Council phone viewport and the Auth login / encrypted restore / account-switching jobs passed.
- Supabase RLS tests, run [#47646516104](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47646516104): **SUCCESS**.
- Supabase Auth refresh-token acceptance, run [#47646515989](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47646515989): **SUCCESS**.
- Voice virtual-microphone browser acceptance, run [#47646516012](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47646516012): **SUCCESS**.
- Additional push-triggered CI run [#47646512031](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47646512031): **SUCCESS**.
- The CI log reports **1,217 passed, 3 skipped** in both the source and extracted release-ZIP test passes; frozen HOTFIX164.30 identity protection passed, release ZIP integrity passed, and its detached SHA-256 sidecar was verified. No test failure remained on the final PR head.

## Post-merge Production verification — exact merge SHA `df4e7e5a5a1fd43f95833800e53f8b09dd771152`
All six automatic push workflows on the exact Production merge SHA completed **SUCCESS**:
- AI Council CI: [#47646669992](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47646669992).
- Mobile UI acceptance: [#47646669958](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47646669958). The real phone-viewport job passed; the Auth UI subjob was skipped by the normal push-event condition. The Auth UI job had already passed on the exact PR head as recorded above.
- Voice virtual-microphone browser smoke: [#47646669962](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47646669962).
- HOTFIX164.16 Bridge Runtime Evidence Closure: [#47646669974](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47646669974).
- HOTFIX164.15 Regression and Final Closure Gate: [#47646670046](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47646670046).
- HOTFIX164.17 Per-Request Bridge Runtime Proof: [#47646669979](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47646669979).
- The HOTFIX164.15/.16/.17 jobs each completed full regression/package checks and recorded their relevant frozen identity / production-core / scope guard results as PASS.
- These workflows do **not** constitute a new dedicated HOTFIX164.30 deployed-commit final closure on `df4e7e5a5a1fd43f95833800e53f8b09dd771152`. The previously accepted independent HOTFIX164.30 result remains bound to its recorded SHA only; no new .30 closure is claimed here.

## Deployment/runtime verification boundary
- Production GitHub source promotion is **PASS**: the live `gitops-v0.4-final` branch equals `df4e7e5a5a1fd43f95833800e53f8b09dd771152`, and all six post-merge workflows passed.
- The Streamlit app's read-only page and `/_stcore/health` endpoint were inaccessible through the available external read-only fetch surface. Therefore this record does **not** claim an independently observed hosted process SHA, process restart, or physical-handset clipboard inspection after the merge.
- The new source commit is on the configured Production branch and the host's automatic deployment trigger is expected; actual hosted activation remains **AWAITING OWNER RUNTIME OBSERVATION**. The owner should confirm the app has reloaded and that its runtime diagnostic reports `df4e7e5a5a1fd43f95833800e53f8b09dd771152`; the browser CI already verifies logo rendering and full clipboard content in the isolated phone viewport.
- Keep current live Streamlit process/module attestation UNVERIFIED until the owner supplies a fresh diagnostic generated by the new running process. Do not reuse the old PID 292 / SHA `2784666...` record as evidence for this new commit.

## Scope / invariants
- Four UI/test files only. No provider dispatch/API call, inference, paid fallback, Local Engine, new dependency, DB write, Auth/RLS setting change, production secret/permission/billing modification, Cloudflare/Worker action, or customer-data mutation occurred.
- Strict $0 preserved. No deployment to Cloudflare was required because no Worker source/configuration changed.
- Owner release decision remains **PUBLIC BETA — GO**; it is separate from hosted runtime evidence.
- Production Persistence CLOSED/PASS, G9 CLOSED/PASS with its previously recorded Cloudflare residual caveats, and Auth Refresh PASS remain unchanged.
- Current-HEAD Cloudflare account/active traffic/billing/billable-usage/Workers AI details remain **UNVERIFIED**. Empty or inaccessible account data is not evidence of zero usage.
- Historical HOTFIX164.30 selected Bridge targets and historical non-target NOT_PROVEN classification remain bound to their recorded source/report; do not backfill or relabel them.
