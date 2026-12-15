# AI Council — PR #300 sidebar relocation and production checkpoint

Date: 2026-12-15 (Asia/Riyadh)
Repository: Mamoussa1966/free-chat-app
Production branch: gitops-v0.4-final

## Corrected interpretation of the owner's screenshot

The owner clarified that the app already opens with the sidebar collapsed. He opened it manually only to expose headings and controls previously moved out of the main Council room. The screenshot is therefore not evidence of an expanded startup-state defect.

PR #299 (fix(ui): collapse mobile sidebar on initial app load) was closed without merge. No app.py startup-state change was merged or required.

## Root cause and historical pattern

This was not a Git merge-conflict or Android APK problem. The main room still rendered several technical/analytical result panels even though earlier PRs had successfully moved other advanced material to collapsed sidebar sections.

Reviewed relevant merged UX changes:
- PR #169: HOTFIX118, Conversation Runtime / Provenance and V23 audit panels moved into the sidebar.
- PR #173: operational evidence and release information moved into the sidebar.
- PR #184: advanced runtime/process diagnostics moved into the sidebar.
- PR #246: provider eligibility, zero-cost and privacy details moved away from the conversation surface.
- PR #247: heading/logo overlap correction retained.
- PR #277 and #281: compact first-use layout, response cards, composer and voice flow retained.
- PR #298: visible RTL main-room design merged at bddda14fb2c5651685ec5fe98a148a8cb9e307a0.

## PR #300 — merged

PR: https://github.com/Mamoussa1966/free-chat-app/pull/300

Feature head: 27849c066ab1f21415dfc190a2471c29c1f6fb96
Production base: bddda14fb2c5651685ec5fe98a148a8cb9e307a0
Compare: 4 commits ahead / 0 behind.
Changed files: main.py, tests/browser/test_mobile_acceptance.py, tests/test_council_mobile_ux.py (3 files).

Squash merge / current Production HEAD: c6083139eb8c5cc97e1e68a0178b416f3fcebd4f.

The change moves provider diagnostic output, Bridge/round diagnostics, machine-readable synthesis, evidence matrix, request history and cross-round comparison/export, evidence dossier/source traceability, and Production Core/HOTFIX141 reports into collapsed Sidebar sections.

The main room retains actual user-facing answers and response cards (_render_agent_rooms remains in the main-room path), conversation timeline, participant choice, multiline composer, attachments, voice capture, Send action, and explicit empty-default provider opt-in. Existing widget keys and read-only export actions are retained.

## Exact-head PR acceptance

All the following workflows completed successfully on PR head 27849c066ab1f21415dfc190a2471c29c1f6fb96:
- AI Council CI: run 49462641163 — SUCCESS.
- Mobile UI acceptance: run 49462641115 — SUCCESS.
- Voice browser smoke: run 49462641149 — SUCCESS.
- Isolated Supabase RLS tests: run 49462641120 — SUCCESS.
- Live app shell check: run 49462641100 — SUCCESS for the public Streamlit shell only.

Important limitation: in the PR workflow, the job that verifies the deployed Streamlit SHA was SKIPPED. Shell success is not deployed-source identity proof.

## Live runtime boundary

The earlier production live-identity run 49390559471 completed FAILURE after 19 attempts / TimeoutError. Its sanitized output showed app health HTTP 200, but runtime_commit, UI revision and complete source bundle were NOT_PROVEN; it did not prove that the wrong SHA was deployed.

A new post-merge live identity workflow was triggered for Production SHA c6083139eb8c5cc97e1e68a0178b416f3fcebd4f:
- 49465932314 — IN_PROGRESS at this checkpoint.

The following post-merge checks were also IN_PROGRESS at this checkpoint on the same SHA:
- AI Council CI: 49465932171.
- Mobile UI acceptance: 49465932239.
- HOTFIX164.15: 49465932224.
- HOTFIX164.16: 49465932275.
- HOTFIX164.17: 49465932232.

No final post-merge PASS is claimed while those runs remain in progress.

## Safety and scope

Strict $0. No API/provider invocation, provider routing or dispatch-policy change, Production database/Auth/RLS write, Android APK rebuild/release, Cloudflare/Worker operation, secrets/permissions/billing/DNS/TLS change, or user-data mutation was part of PR #300. The Production change is limited to Streamlit UI placement and tests.

## Links

- PR #300: https://github.com/Mamoussa1966/free-chat-app/pull/300
- Production merge: https://github.com/Mamoussa1966/free-chat-app/commit/c6083139eb8c5cc97e1e68a0178b416f3fcebd4f
- Issue #79: https://github.com/Mamoussa1966/free-chat-app/issues/79
- Post-merge CI: https://github.com/Mamoussa1966/free-chat-app/actions/runs/49465932171
- Post-merge mobile: https://github.com/Mamoussa1966/free-chat-app/actions/runs/49465932239
- Post-merge live runtime identity: https://github.com/Mamoussa1966/free-chat-app/actions/runs/49465932314
- Post-merge HOTFIX164.15: https://github.com/Mamoussa1966/free-chat-app/actions/runs/49465932224
- Post-merge HOTFIX164.16: https://github.com/Mamoussa1966/free-chat-app/actions/runs/49465932275
- Post-merge HOTFIX164.17: https://github.com/Mamoussa1966/free-chat-app/actions/runs/49465932232
