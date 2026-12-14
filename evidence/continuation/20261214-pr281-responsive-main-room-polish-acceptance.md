# AI Council — phase 2 responsive main-room UX polish

**Date:** 2026-12-14  
**Repository:** Mamoussa1966/free-chat-app  
**Production branch:** gitops-v0.4-final  
**Scope:** Main-room presentation and automated browser acceptance only.

## Production promotion

- Pre-change Production HEAD: `e2df2273d889453c834d34652af7b00e25fdc1c6` (PR #277).
- Feature PR: #281 — https://github.com/Mamoussa1966/free-chat-app/pull/281.
- Feature branch: `ux/final-main-room-polish-desktop-20261214`.
- Final feature head: `6552d28dc700479d88c9d6b1b03f852377c66ca0`.
- Squash merge / verified Production HEAD: `6513e455f73e3cca05dd6a2f9bba335c3cc8dd30`.
- PR #281 is CLOSED / MERGED. A post-merge read of `gitops-v0.4-final` returned exactly the squash merge SHA above.
- Changed files only: `main.py`, `tests/browser/test_mobile_acceptance.py`, `tests/test_council_mobile_ux.py` (3 files; 383 additions / 194 deletions).

## Why phase 2 was necessary

PR #277 corrected the large blank provider-seat panels and moved optional voice/results after the text composer. Its browser acceptance proved the composer existed, was ordered before voice controls, and the phone page had no horizontal overflow. It did not prove that the Send action was visible in the initial phone viewport, and there was no real desktop viewport test.

The first phase-2 browser run made two actual geometry issues visible:

1. At 390×844, the textarea was visible at y=696, but the Send button was at y=929.7 because the direct file uploader still occupied about another screen segment in the primary form.
2. At 1365×900, a 680px artwork was centered in the Streamlit main-content pane (which excludes the sidebar), not the full browser viewport. The initial test incorrectly compared it with the viewport's global center. The 680px artwork also left the Send button below the 900px viewport.

The correction therefore changed the actual content geometry, and corrected the desktop centering assertion to measure the main-content pane rather than the entire browser window.

## Corrective changes

- Preserve the original approved artwork and its uncropped full-width behavior on phones; cap and center the same artwork at **520px** on desktop within the main-content pane.
- Keep the main text textarea and Send action as the primary controls. Place direct file/photo upload inside a collapsed `📎 إرفاق ملفات أو صور (اختياري)` expander within the form. Attachments remain available and are still submitted with the message.
- Keep whole-folder selection and the advanced two-provider context-sharing test together in the collapsed `⚙️ خيارات إضافية (اختياري)` section.
- Collapse the optional audio recorder by default. Audio capture, preview, deletion, transcription, explicit Gemini selection and explicit Send remain intact.
- Remove internal seat numbers from participant-facing headings.
- Keep normal answer text/status visible, but move Request IDs, model identifiers, cascade attempts, provider response IDs, and usage metadata into collapsed per-result execution details. Canonical Request identity and official execution/provider-identity checks remain in the source and are still asserted before rendering.
- Reduce the composer textarea to 104px while retaining Streamlit's native live character counter and the 20,000-character limit.

No conversation data was deleted or rewritten. No dispatch, routing, model-selection, free-only preflight, request/round identity, response persistence, or zero-cost policy was changed.

## Exact feature-head acceptance

Final feature head `6552d28dc700479d88e9eec1b03f852377c66ca0` is recorded below as `6552d28dc700479d88e9eec1b03f852377c66ca0` only if independently verified. The required PR checks on the actual final head completed successfully:

- AI Council CI #49242026644: SUCCESS — 1,329 passed / 3 skipped.
- Mobile UI acceptance #49242026665: SUCCESS — 2 passed. This run includes the real phone test at 390×844 and the desktop test at 1365×900. The phone assertion proves the composer and Send button are both inside the initial viewport; direct attachments are collapsed but can be opened. The desktop test proves the artwork is centered within the main content pane, the heading follows the image, the composer and Send action are visible, and there is no horizontal overflow.
- Supabase Auth browser acceptance (within #49242026665): SUCCESS — 2 passed.
- Voice virtual-microphone browser smoke #49242026632: SUCCESS — 2 passed.
- Isolated local Supabase RLS test #49242026603: SUCCESS — database reset/migrations passed and `supabase/tests/council_conversations_rls.test.sql` returned “All tests successful”. The local stack was stopped. No Production database was used or modified.
- Dependabot Python Compatibility #49242026725: SKIPPED by workflow conditions.

## Exact Production post-merge checks

All six required post-merge workflows completed SUCCESS on the exact Production merge SHA `6513e455f73e3cca05dd6a2f9bba335c3cc8dd30`:

| Workflow | Run / job | Result |
|---|---|---|
| AI Council CI | #49242630697 / #151492619037 | 1,329 passed / 3 skipped; Production Core PASS |
| Mobile UI acceptance | #49242630774 / #151492618863 | 2 passed; phone first-fold and desktop viewport |
| Voice virtual-microphone | #49242630669 / #151492618902 | 2 passed |
| HOTFIX164.15 | #49242630668 / #151492619427 | 1,329 passed / 3 skipped; Production Core PASS |
| HOTFIX164.16 | #49242630718 / #151492619359 | 1,329 passed / 3 skipped; scope guards PASS |
| HOTFIX164.17 | #49242630671 / #151492618497 | 1,329 passed / 3 skipped; scope guards PASS |

Artifact provenance:
- AI Council CI artifact #16730520254; digest `sha256:5d89ee7774c9b723039a1675f7580309924568b995c9046df71efac451969261`; candidate ZIP SHA-256 `cbcdae4fb17f39e8717eb414dfb8c27f0d216fdec5959d3a742dd88b6444c546`.
- HOTFIX164.15 artifact #16730086883; digest `sha256:ac671360deb82f58ac49eff0ff2af68b4ec2deb400ac5d72067990b0e6e27f9d`.
- HOTFIX164.16 artifact #16730126698; digest `sha256:dcfd40459771ea6745c13fcf9ea3eb351d18e016b1ecda701790246eb2139acd`.
- HOTFIX164.17 artifact #16730272267; digest `sha256:badce0eec12a6fe3c0cac71a1053332136de587ba018f81a35dd3f55a6f9a462`.

## Preserved scope and proof boundary

- Production source promotion is verified by the exact branch-ref read and all post-merge checks.
- These are automated CI and Playwright browser proofs using a local Streamlit instance. They do **not** independently prove that the hosted Streamlit process has loaded this commit, nor do they substitute for a new owner-observed physical-handset session. No hosted runtime SHA or physical device observation is claimed.
- Android remains **v1.0.24**. No Android source, signing material, release tag, APK build, or APK publication changed.
- No provider/API request was sent. No Worker/Cloudflare, DNS/TLS, Production Supabase/Auth/RLS, secrets, permissions, billing, account settings or user data were changed.
- The RLS check used an isolated local stack and test identities only.
- Strict **$0** preserved. No closed acceptance gate was reopened.

Owner release decision remains `PUBLIC BETA — GO`; G9 remains `CLOSED — PASS WITH RECORDED RESIDUALS`.

## Closure

PR #281 is merged, Production HEAD equals the squash merge, all six exact Production post-merge workflows are SUCCESS, and the added mobile/desktop assertions pass. The second-stage main-room presentation work is closed at the source/automated-acceptance level. Hosted process activation and physical-handset observation remain separate and unclaimed evidence scopes.
