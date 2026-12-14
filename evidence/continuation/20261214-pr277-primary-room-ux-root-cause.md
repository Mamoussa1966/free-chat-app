# AI Council — primary-room UX root cause and production promotion

**Date:** 2026-12-14  
**Repository:** Mamoussa1966/free-chat-app  
**Production branch:** gitops-v0.4-final  
**Scope:** Main-room layout only; no provider, dispatch, data, Android package, Worker, secret, permission, or billing changes.

## Owner decision and bounded authorization

The owner requested a root-cause review of the primary AI Council experience and expressly authorized creating, merging, and deploying the bounded changes needed for that UX objective. The change was limited to main.py, tests/browser/test_mobile_acceptance.py, and tests/test_council_mobile_ux.py. The strict $0 policy and existing provider allow/block rules remained unchanged.

## Production baseline and merge

- Pre-change Production HEAD: 1c608133288e23b55ff4f22313339097a1a0f587 (after PR #275).
- Feature PR: #277 — https://github.com/Mamoussa1966/free-chat-app/pull/277.
- Feature branch: ux/compact-council-room-first-use-20261214.
- Final PR head: 6f027661184c86b0a628b3cf286e773d28c13498.
- Merge method: Squash; merged 2026-12-14.
- Production merge commit and verified branch HEAD: e2df2273d889453c834d34652af7b00e25fdc1c6.
- PR #277 is CLOSED / MERGED. The Production branch ref was reread after merge and matched the merge commit exactly.
- Changed files: main.py, tests/browser/test_mobile_acceptance.py, tests/test_council_mobile_ux.py (3 files; 174 additions / 67 deletions in the merged PR).

## Root cause established from source, history, and failure artifact

This was a behavioral ordering/layout defect, not a Git textual merge conflict.

1. PR #120 introduced explicit per-message provider selection and placed _render_agent_rooms() before the multiline st.form composer in run_app(). _render_agent_rooms() renders the user's room first, so the optional voice recorder appeared before the main text textarea.
2. The first-use renderer created a card for each configured provider seat even when that seat had neither saved messages nor a latest execution result. The empty provider room used a fixed 500px container and displayed only a waiting placeholder. The empty user's voice room also reserved 500px.
3. The changes in PRs #156, #169, #173, and #184 moved diagnostics/audit content out of the main room but did not change the room-before-composer order.
4. PRs #166, #167, #246, and #247 were artwork/positioning changes. PR #247 corrected the heading being hidden by the logo by restoring normal document flow. The current fix retains that correction; the screenshot showed the logo and heading were not the current failure.
5. The first PR #277 mobile run failed at tests/browser/test_mobile_acceptance.py:504 because the assertion still expected the previous Arabic no-provider message. The screenshot artifact from run #49188892310 / artifact #16707163262 showed a second real layout residual: the voice recorder and folder picker still preceded the textarea after empty AI cards had been hidden.

The historical PR review therefore identified two separate defects: unnecessary empty seat allocation and the call order that placed secondary voice controls ahead of the primary text composer. Later sidebar and artwork PRs were not conflicting code changes for this defect.

## Corrective changes merged

- Render provider response cards only for seats that have saved messages or a persisted latest execution result; show the “إجابات أعضاء المجلس” section only when actual seat content exists.
- Use content-based height for the initial empty user room and result-only warning cards; retain bounded scrolling for populated histories.
- Keep participant selection and its safety gates before the form, but move _render_agent_rooms() after the primary text composer and Send action. Voice capture and stored seat response rooms are now secondary to writing a message.
- Update the no-provider mobile expectation to the current Arabic copy and add a browser DOM-order assertion that the composer precedes the voice-room heading.
- Add source-contract coverage that protects the order: participant selection → form/composer → optional voice/result rooms.
- Preserve the approved artwork and PR #247 normal-flow layout, Android version badge 1.0.24, 20,000-character limit, attachment/voice logic, explicit provider selection, save-only behavior, free-only dispatch gates, request/round identity, and operational diagnostics.

The move does not change the selection set, dispatch preflight, provider routing, model identifiers used internally, request identity, or API invocation rules. No call to a model/provider API was made during this work.

## Exact-head feature verification

Final PR head 6f027661184c86b0a628b3cf286e773d28c13498, based on Production 1c608133288e23b55ff4f22313339097a1a0f587:

- AI Council CI run #49237042510: SUCCESS.
- Mobile UI acceptance run #49237042489: SUCCESS; phone viewport and Auth browser jobs passed.
- Voice virtual-microphone run #49237042507: SUCCESS.
- Isolated local Supabase RLS run #49237042645: SUCCESS; local stack only, no Production DB mutation.
- Push AI Council CI run #49237036063: SUCCESS.
- Dependabot compatibility run #49237042600: SKIPPED by workflow conditions.
- No submitted PR review or unresolved review thread was present. All required feature-head checks were green before the authorized merge.

## Exact Production post-merge verification

All listed runs were triggered on merge commit e2df2273d889453c834d34652af7b00e25fdc1c6 and completed SUCCESS:

| Workflow | Run ID | Job ID | Result |
|---|---:|---:|---|
| AI Council CI | 49237487424 | 151475747716 | 1,327 passed / 3 skipped; release ZIP round-trip and SHA check passed |
| Mobile UI acceptance | 49237487364 | 151475747277 | 1 passed; 390×844 phone viewport, no horizontal overflow |
| Voice virtual-microphone browser smoke | 49237487354 | 151475747525 | 2 passed |
| HOTFIX164.15 Regression and Final Closure Gate | 49237487317 | 151475747990 | 1,327 passed / 3 skipped; Production Core Gate PASS |
| HOTFIX164.16 Bridge Runtime Evidence Closure | 49237487416 | 151475748005 | 1,327 passed / 3 skipped; scope guards PASS |
| HOTFIX164.17 Per-Request Bridge Runtime Proof | 49237487302 | 151475747529 | 1,327 passed / 3 skipped; version and scope guards PASS |

Selected GitHub Actions artifact provenance:

- AI Council CI: artifact #16728316233, HOTFIX164.30-automation-foundation-49237487424-1, digest sha256:d5e4ed3547fa91259e1db5581fb84129fb7f74ef93cde94e43d21501a248a59d; generated candidate ZIP SHA-256 973876a77f94e33ec79e14192ff347aafa36fe9178b0e5bd3889188eec4e25e9.
- HOTFIX164.15: artifact #16726873518, digest sha256:52f983b5dea0b561b52e713629f0d16707a69cb9a9ed3b8823762d6632c39594.
- HOTFIX164.16: artifact #16726429559, digest sha256:287fce5abfe0a51c71b821d6ed3247982c4d4de36a87a5a1de128430ff4fee11.
- HOTFIX164.17: artifact #16726439651, digest sha256:27a53e6f9560cf8dfce0b353b8adb7df9c04d8bc795cc1d80c0f5ff2e59fd8ba.

No production RLS, Auth, or database test was dispatched; the exact PR-head RLS evidence was the isolated local test above. No existing closed gate was reopened.

## Deployment and release boundary

- The Python main-room source is now on the protected Production branch at e2df2273d889453c834d34652af7b00e25fdc1c6; the Streamlit host is configured to follow that repository branch.
- Automated CI and the local Playwright browser acceptance prove the merged source behavior in the tested environment. They do not independently attest that the currently serving hosted Streamlit process has loaded this SHA, nor do they substitute for an owner-visible physical-handset screenshot. No such hosted-runtime SHA or handset observation was captured in this transaction; do not overstate it.
- No Android source, version.properties, signing material, tag, or APK-release file changed. No APK was rebuilt, republished, or renumbered; the existing Android v1.0.24 remains unchanged. The WebView continues to display the hosted main-room UI when its host refreshes.
- No Cloudflare Worker, traffic binding, DNS/TLS, Supabase Production DB/Auth/RLS, secrets, permissions, provider settings, account settings, billing, or user data were changed.
- No paid model/API call or metered browser automation was used. Strict $0 scope preserved.

## Closure

PR #277 is merged; the exact Production branch SHA matches the merge commit; all six Production post-merge workflows listed above are SUCCESS. The technical fix and automated acceptance are complete. Hosted process activation and physical-device observation remain distinct, unclaimed evidence scopes. The owner release decision PUBLIC BETA — GO and G9 CLOSED — PASS WITH RECORDED RESIDUALS are unchanged.
