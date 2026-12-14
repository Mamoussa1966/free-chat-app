# Visible main-room redesign — owner runtime proof and PR #298 (2026-12-14)

## Owner-provided live runtime evidence

The owner supplied a current Streamlit process/runtime block at 2026-12-14 23:20:18 AST (20:20:18 UTC), PID 247. It reports:

- Production branch: `gitops-v0.4-final`
- Runtime checkout SHA: `a07cd820384cc726b560e8e6b43647cb6c286520`
- `observed_git_commit_from_git=true`
- `runtime_commit_display_matches_attestation=true`
- `main_room_ui_revision=council-main-room-v2-20261214`
- `source_bundle_complete=true`
- `source_bundle_sha256=e39b6b0f5a13cff29702332826b5cfb7af5b892d26529ebb7d33bad25eac2cbc`
- App script execution timestamp: `2026-12-14T20:20:29.880Z`

The startup log identifies repository `free-chat-app`, branch `gitops-v0.4-final`, and entrypoint `app.py`, and reports a fresh clone and dependency installation. This is owner-provided runtime evidence, not independent observation of the handset screen.

## Root cause

The current production `app.py` calls `main.run_app()`. In `run_app()`, after the Auth gate and normal application initialization, the app calls `_render_main_room_shell()` and then renders the existing Streamlit room components.

PRs #277/#281 improved component order and responsive layout, but retained the default Streamlit title/caption, expanders, selection controls, textarea, and form styling. PR #297 added a hidden revision marker and runtime source identity; it did not add a visible design treatment. Therefore an authenticated runtime can correctly report the new source revision while the room still looks substantially like the previous default Streamlit interface. The latest owner runtime block rules out the stale-hosted-checkout hypothesis for this observation.

## PR #298 — focused visible correction

- PR: https://github.com/Mamoussa1966/free-chat-app/pull/298
- Branch: `ux/main-room-visible-redesign-20261214`
- Base: Production SHA `a07cd820384cc726b560e8e6b43647cb6c286520`
- PR head: `46febee6938bcaf2338654a8730edab11ec0b66c`
- Files changed: `main.py`; `tests/browser/test_mobile_acceptance.py`

The change adds a visible RTL introduction card, visual grouping for participant selection and advanced controls, and a distinct composer panel while preserving the approved logo, Streamlit widget labels and keys, session state, authentication, persistence, dispatch, and voice flow. The mobile browser test now checks computed styles and visible DOM elements for the new treatment rather than relying on a hidden revision marker.

## Verification status at report time

PR #298 is open as a Draft and is not merged. Its base comparison reports exactly two changed files and two commits, ahead by 2 with no base-behind commits. The following PR checks were running when recorded:

- AI Council CI: run `49385858751`
- Mobile UI acceptance browser smoke: run `49385858787`
- Supabase RLS database tests (isolated CI stack): run `49385858832`
- Voice virtual-microphone browser smoke: run `49385858741`
- Live runtime identity workflow: run `49385858754`; the runtime verification job was skipped on PR, while the public shell check was in progress.
- A push-triggered AI Council CI run for the same head was also in progress: `49385650230`.

No check is represented as PASS until its exact run completes successfully.

## Safety / release boundary

No Production merge or deployment was performed. No APK was rebuilt or published; Android v1.0.28 remains unchanged. No provider/API call, database/Auth/RLS production write, Cloudflare/Worker operation, secret, permission, billing, DNS/TLS, or user-data mutation was made. Strict $0 was preserved.
