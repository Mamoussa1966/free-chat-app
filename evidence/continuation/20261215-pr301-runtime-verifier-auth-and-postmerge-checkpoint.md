# AI Council — PR #301 verifier correction and post-merge checkpoint

Date: 2026-12-15 (Asia/Riyadh)
Repository: Mamoussa1966/free-chat-app
Production branch: gitops-v0.4-final

## PR #301 merged

PR: https://github.com/Mamoussa1966/free-chat-app/pull/301
Title: fix(ci): avoid anonymous GitHub API rate limits in live runtime verification
Branch: fix/live-runtime-github-api-auth-20261215
Verified feature head: 56fa2a4bb8c8c8e69c6e45fef7ede69e22ff4a16
Base before merge: c6083139eb8c5cc97e1e68a0178b416f3fcebd4f
Merge SHA / Production HEAD: 6d0f648a0fc9d13f8a9dff932582ac763058ba28

Exactly three changed files:
- .github/scripts/verify_hosted_streamlit_runtime_sha.py
- .github/workflows/android-native-streamlit-origin.yml
- tests/test_runtime_script_execution_evidence.py

## Corrected verifier behavior

The prior live-runtime check failed before any Streamlit request because the public GitHub REST branch lookup returned HTTP 403 rate limit exceeded (attempts=0). The verifier now reads the short-lived workflow-provided GITHUB_TOKEN only for URLs under api.github.com, with the existing contents: read permission. The workflow passes the workflow token to the exact verifier step. No token is sent to Streamlit health/probe endpoints. A regression test locks down this URL-specific authorization boundary.

PR-head tests passed:
- AI Council CI PR event: #49466469879 — SUCCESS.
- AI Council CI push event / required branch check: #49466464354 — SUCCESS.
- Public Streamlit shell: #49466469905 — SUCCESS.
- The live-runtime deployed-SHA job was SKIPPED on the PR event, as expected.

## Post-merge verification checkpoint

Production HEAD was re-read as 6d0f648a0fc9d13f8a9dff932582ac763058ba28. The following push workflows were triggered on this exact SHA:
- Live Runtime Identity: #49466712039 — IN_PROGRESS at this checkpoint. Browser installation completed; the step that reads current Production HEAD and probes the live Streamlit deployment was in progress. No runtime SHA PASS is claimed yet.
- AI Council CI: #49466712092 — IN_PROGRESS.
- HOTFIX164.15: #49466712066 — IN_PROGRESS.
- HOTFIX164.16: #49466712031 — IN_PROGRESS.

The expected decisive result is the live identity verifier proving, from the public read-only probe, that runtime_commit equals Production HEAD, main_room_ui_revision equals council-main-room-v2-20261214, and the source bundle/module hashes are complete. Until that run completes successfully, live deployed-source identity remains NOT_PROVEN.

Previous relevant live-identity failures were distinct:
- #49390559471: 19 attempts, TimeoutError after health status HTTP 200; runtime source remained NOT_PROVEN.
- #49465932314: HTTP 403 rate limit at the initial anonymous GitHub API lookup; attempts=0; no Streamlit request was reached.
Neither proves the deployed SHA was wrong.

## Scope

Strict $0. The verifier change uses the built-in workflow token with read-only contents scope, without adding repository secrets or permissions. No app UI, provider routing/API, Auth/session, database/RLS, Android APK, Cloudflare/Worker, billing, DNS/TLS, or user data changes. No provider call or user-data action is performed by the public runtime identity probe.

## Links

- PR #301: https://github.com/Mamoussa1966/free-chat-app/pull/301
- Merge commit: https://github.com/Mamoussa1966/free-chat-app/commit/6d0f648a0fc9d13f8a9dff932582ac763058ba28
- AI Council CI PR run: https://github.com/Mamoussa1966/free-chat-app/actions/runs/49466469879
- AI Council CI push / required check: https://github.com/Mamoussa1966/free-chat-app/actions/runs/49466464354
- Public Streamlit shell: https://github.com/Mamoussa1966/free-chat-app/actions/runs/49466469905
- Post-merge live runtime identity: https://github.com/Mamoussa1966/free-chat-app/actions/runs/49466712039
- Post-merge AI Council CI: https://github.com/Mamoussa1966/free-chat-app/actions/runs/49466712092
- Post-merge HOTFIX164.15: https://github.com/Mamoussa1966/free-chat-app/actions/runs/49466712066
- Post-merge HOTFIX164.16: https://github.com/Mamoussa1966/free-chat-app/actions/runs/49466712031

