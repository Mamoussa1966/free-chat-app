# AI Council — Sidebar relocation final verification

Date: 2026-12-15 (Asia/Riyadh)
Repository: Mamoussa1966/free-chat-app
Production branch: `gitops-v0.4-final`
Production HEAD verified from GitHub branch ref: `6d0f648a0fc9d13f8a9dff932582ac763058ba28`

## Executive result

The requested sidebar cleanup is merged in Production through PR #300. The owner clarification is preserved: the sidebar starts collapsed in the owner's actual app session and was opened manually only to expose the previously relocated sections. PR #299, which proposed changing startup sidebar state, was closed without merge.

PR #300 extended the existing successful relocation pattern from PRs #169, #173, #184 and #246. It moved the remaining technical/analytical output panels into collapsed sidebar expanders. It did not move the main conversation or its answer-rendering path into the sidebar.

## What moved to the sidebar

- Provider diagnostic output.
- Transactional Bridge proof audit and round diagnostic counters.
- Machine-readable Council Synthesis JSON and export.
- Evidence matrix and source-attributed text comparison.
- Existing-request history, cross-round comparison, safe decision export, evidence dossier, automated classification and source traceability.
- Production Core and HOTFIX141 A/B/C audit reports.

These sections use `st.sidebar` and expanders with `expanded=False`.

## What remains in the main room

- Actual conversation answers and response cards (`_render_agent_rooms` remains on the main-room path).
- Conversation timeline.
- Council participant selection.
- Multiline message composer and Send action.
- Attachments and voice capture.
- Existing explicit provider opt-in / empty-default gate.

No provider routing, dispatch, persistence, authentication, or business logic was changed by PR #300.

## Merge and exact-head acceptance

PR #300:
- URL: https://github.com/Mamoussa1966/free-chat-app/pull/300
- Feature head: `27849c066ab1f21415dfc190a2471c29c1f6fb96`
- Base Production SHA: `bddda14fb2c5651685ec5fe98a148a8cb9e307a0`
- Squash merge / resulting Production parent: `c6083139eb8c5cc97e1e68a0178b416f3fcebd4f`
- Changed files: `main.py`, `tests/browser/test_mobile_acceptance.py`, `tests/test_council_mobile_ux.py`.

Acceptance on the exact PR #300 head:
- AI Council CI #49462641163: SUCCESS.
- Mobile UI #49462641115: SUCCESS (both Auth/account-switching and real Council phone viewport jobs).
- Voice #49462641149: SUCCESS.
- Isolated RLS #49462641120: SUCCESS.
- Public app shell #49462641100: SUCCESS.
- The deployed-runtime identity job was SKIPPED on the PR event; shell success is not deployed-source proof.

## Later Production commit and regression checks

PR #301 changed only the live-runtime verifier:
- URL: https://github.com/Mamoussa1966/free-chat-app/pull/301
- It uses the workflow-provided short-lived `GITHUB_TOKEN` with the already-declared `contents: read` permission for read-only `api.github.com` requests.
- The token is not sent to the Streamlit health or runtime-probe URLs.
- Merge SHA: `6d0f648a0fc9d13f8a9dff932582ac763058ba28`.
- Current Production branch ref was independently read and points to this exact SHA.

Post-merge checks on Production SHA `6d0f648a0fc9d13f8a9dff932582ac763058ba28`:
- AI Council CI #49466712092: SUCCESS.
- HOTFIX164.15 #49466712066: SUCCESS.
- HOTFIX164.16 #49466712031: SUCCESS.
- HOTFIX164.17 #49466712072: SUCCESS.

## Live Streamlit identity — NOT PROVEN

Live Runtime Identity run #49466712039 completed FAILURE. Its sanitized output reports:
- Streamlit health endpoint: HTTP 200 / `ok`.
- Probe attempts: 19.
- Final failure: `TimeoutError` while waiting for the runtime identity marker.
- `production_head_before`: `6d0f648a0fc9d13f8a9dff932582ac763058ba28`.
- `production_head_after`: `NOT_READ`.
- Runtime commit, UI revision, source-bundle hash, and public probe-module hash: `NOT_PROVEN`.
- `source_bundle_complete`: false.

This result means the anonymous live probe did not produce an identity payload. It does **not** prove that an older or incorrect commit is deployed. Health HTTP 200 is not source-identity proof. No Auth/sharing/privacy change or paid browser automation was used to bypass the limit.

The remaining gap is strictly live-source attestation. It does not invalidate the passing PR #300 UI acceptance tests or the merge record.

## Scope and safeguards

Strict $0 preserved. No model/provider/API call, APK build or release, Production database/Auth/RLS write, Cloudflare/Worker change, secret or permission change, billing change, DNS/TLS change, or user-data mutation was performed for this UI cleanup or this verification checkpoint.

No additional application-code change is justified by the live-probe timeout alone. Preserve the current Production state; investigate only the anonymous probe visibility/hosting boundary without weakening Auth or privacy.

## References

- PR #300: https://github.com/Mamoussa1966/free-chat-app/pull/300
- PR #301: https://github.com/Mamoussa1966/free-chat-app/pull/301
- Issue #79: https://github.com/Mamoussa1966/free-chat-app/issues/79
- Production commit: https://github.com/Mamoussa1966/free-chat-app/commit/6d0f648a0fc9d13f8a9dff932582ac763058ba28
