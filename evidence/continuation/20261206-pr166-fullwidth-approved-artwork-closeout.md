# 2026-12-06 — PR #166: owner-approved full-width AI Council artwork

## Accepted source image

PR #165 was merged into `gitops-v0.4-final` at `268c864f454044fa60e641e7557311f2810bb2f8`, adding one file at the repository root: `ai_council_brand.png`. No `assets/` directory was required.

- GitHub blob SHA: `9dfd4cbcbe09d4077c048dd9443fc9142d2803fe`
- Format and IHDR dimensions verified from the repository object: PNG, 1536 × 1024 (3:2 landscape)
- The artwork remains the uploaded image; the app does not redraw, fade, recolor, crop, or overlay it.

## PR #166 implementation and review

PR: https://github.com/Mamoussa1966/free-chat-app/pull/166

- Base: `268c864f454044fa60e641e7557311f2810bb2f8`
- Final PR head after the Auth UI test adjustment: `627425f14553fcb30000442c4bd7532930524e05`
- Squash merge / Production HEAD: `2e8f07214fcfea72a4ff1df8035fa0bf13cce022`
- Merged at: `2026-12-06T13:11:58Z`
- Exactly four files changed: `main.py`, `tests/test_council_mobile_ux.py`, `tests/browser/test_mobile_acceptance.py`, and `tests/browser/test_supabase_auth_ui.py`.

The previous 68px generated SVG mark and separate adjacent wordmark were removed from the header. `main.py` now resolves `ai_council_brand.png` relative to `__file__` and renders it through native Streamlit `st.image(..., width="stretch")`.

The logo container is borderless and transparent. On mobile widths (≤768px), CSS expands only this container to the viewport edges. The image uses automatic height, `object-fit: contain`, full opacity, and no CSS filter. Its source aspect ratio is preserved; no fixed-height crop is used. The existing runtime diagnostic copy behavior is untouched.

### Acceptance and test correction

The mobile browser acceptance at 390 × 844 verifies that the repository image is decoded, has the expected high-resolution landscape dimensions, fills the viewport edge-to-edge (within a 4px tolerance on each edge), preserves its 3:2 aspect ratio, has opacity ≥0.99, and has no CSS filter.

The static UX test verifies the exact repository image path and stretch rendering and rejects the removed generated SVG mark.

The first PR head `9ffc06c73d0b3eb52b2788b641ceea425fe7eb83` exposed a stale Auth UI selector that waited for the brand name as DOM text. The image embeds its wording, so that text is not exposed as separate DOM text. The browser evidence showed `hasLogoutButton=true`, `hasLoginButton=false`, and no invalid-credential or generic Auth error; this was a locator failure after successful sign-in, not an Auth rejection. The follow-up commit `627425f14553fcb30000442c4bd7532930524e05` changed sign-in and encrypted-restore checks to wait for the decoded brand image. No Auth implementation or settings were changed.

### Exact final PR-head checks — all SUCCESS

- AI Council CI: run `47653222769`
- Push AI Council CI for final PR head: run `47653215979`
- Mobile UI acceptance (phone viewport and Auth UI): run `47653222771`
- Voice virtual-microphone browser smoke: run `47653222825`
- Supabase RLS database tests: run `47653222796` — isolated local stack started, migrations reset, RLS tests passed, and the local stack stopped successfully
- Supabase Auth refresh-token acceptance: run `47653222885`

The Dependabot compatibility matrix and Supabase Preview checks were skipped by their workflow conditions; they are not reported as passed.

### Exact Production merge SHA checks — all six SUCCESS

- AI Council CI: `47653566995`
- Mobile UI acceptance: `47653567005` — phone viewport passed; Auth subjob was skipped on push by its normal event condition and had passed on the exact PR head
- Voice virtual-microphone browser smoke: `47653567010`
- HOTFIX164.15 Regression and Final Closure Gate: `47653566989`
- HOTFIX164.16 Bridge Runtime Evidence Closure: `47653567043`
- HOTFIX164.17 Per-Request Bridge Runtime Proof: `47653567045`

The automated Cloudflare GitHub integration also reported a successful build check for its existing `ai-council-cloudflare-canary` worker:
- Build ID: `a8bf2a36-10fd-42dd-b2ae-8e9ffc935f17`
- Version ID: `117d6b4e-c7b5-4414-977c-0f970098caf2`

This is recorded as an automated build/version observation only. It does not prove current traffic routing, account billing, billable usage, or Workers AI usage. No Worker source/configuration or traffic-routing setting was edited in PR #166.

## Production and acceptance disposition

- Re-read GitHub branch `gitops-v0.4-final`: exact HEAD is `2e8f07214fcfea72a4ff1df8035fa0bf13cce022`, equal to PR #166's merge commit.
- Production source promotion and all six exact-merge push workflows: PASS.
- Approved original image rendering and automated 390 × 844 phone acceptance: PASS.
- Full five-line runtime diagnostic copy implementation from PR #164 remains unchanged.
- Hosted Streamlit process activation/current process SHA and physical-handset observation after PR #166 remain **AWAITING OWNER OBSERVATION**. The prior owner-supplied runtime SHA `df4e7e5a5a1fd43f95833800e53f8b09dd771152` belongs to the pre-PR166 process and must not be reused as current. External read-only access to the Streamlit app URL was unsuccessful.
- Owner release decision **PUBLIC BETA — GO** remains unchanged and separate from technical evidence.
- Production Persistence CLOSED/PASS, G9 CLOSED/PASS with its previously recorded Cloudflare evidence caveats, and Auth Refresh PASS remain unchanged.
- Strict $0/provider restrictions remain in force. No paid provider inference, database/Auth/RLS configuration change, secret/permission/billing change, or Cloudflare Worker source/config/traffic mutation was performed by this PR.

The next and only user-side verification for this UI closeout is a freshly loaded hosted app reporting Runtime checkout commit `2e8f07214fcfea72a4ff1df8035fa0bf13cce022`, plus visual confirmation that the uploaded artwork appears edge-to-edge on the handset.


---

## 2026-12-06 — owner-attested hosted runtime identity after PR #166

Owner-supplied runtime diagnostic received 2026-12-06 at 16:23:34 AST (13:23:34 UTC):
- Runtime checkout SHA: `2e8f07214fcfea72a4ff1df8035fa0bf13cce022`; source: `git_rev_parse_HEAD`; reference branch: `gitops-v0.4-final`.
- Streamlit process start: `2026-12-06 16:23:34 AST / 13:23:34 UTC`; PID `286`; process metadata source: `linux_procfs`.
- HOTFIX123 Release Identity Gate: `PASS`; frozen Provider: `V22.1-HOTFIX123.2-SINGLE-REQUEST-DETERMINISM-LIVE-CASCADE`; Runtime Match: `True`.
- V26.3 reports `Authoritative Conversation Persistence · Message→Request→Round Chain`; HOTFIX145 Core Preserved.
- Read-only GitHub comparison of `gitops-v0.4-final` against this SHA returned `identical` (0 ahead / 0 behind); PR #166 is CLOSED / MERGED at this SHA. All six exact-merge push workflows remain SUCCESS.
- Classification: current hosted Streamlit runtime identity is `PASS — OWNER-ATTESTED` after PR #166. This is not an assistant-observed process inspection.
- The supplied message contains the complete five-line diagnostic categories. The message does not explicitly state whether it was copied using the physical handset copy control, so do not claim a new handset clipboard interaction from this report alone.
- The report does not explicitly confirm that the approved artwork is visually edge-to-edge on the physical handset; that narrow visual confirmation remains pending.
- No CI was rerun and no Production source, DB, Auth/RLS, Cloudflare, Worker, billing, permission, secret, provider, or deployment state was changed. Strict $0 remains in force.

This supersedes the earlier statement above that the hosted process SHA itself was still awaiting owner observation. The only remaining owner-side handset observation for the PR #166 visual change is whether the approved artwork is actually visible edge-to-edge on the physical phone. The browser clipboard acceptance recorded above remains PASS; this runtime message alone is not treated as proof of a physical copy-button click.
