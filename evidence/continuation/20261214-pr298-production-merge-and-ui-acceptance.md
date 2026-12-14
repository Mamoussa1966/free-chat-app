# AI Council — PR #298 Production Merge and UI Acceptance Checkpoint

Date: 2026-12-14 (Asia/Riyadh)

## Outcome

PR #298 (`ux: visibly redesign the authenticated main room`) was squash-merged into the protected Production branch `gitops-v0.4-final`.

- Production HEAD after merge: `bddda14fb2c5651685ec5fe98a148a8cb9e307a0`
- PR #298 feature head: `0dd17005767605faea8a379a357b0038dfea89a5`
- PR base before merge: `a07cd820384cc726b560e8e6b43647cb6c286520`
- Exact changed files: `main.py`, `tests/browser/test_mobile_acceptance.py`, `tests/test_council_mobile_ux.py`
- Aggregate PR change: 318 additions / 116 deletions.

## Root cause

The owner-authenticated runtime attestation captured before this merge showed that the deployed Streamlit process was already running the correct pre-merge Production checkout `a07cd820...`, with a complete source bundle and `main_room_ui_revision=council-main-room-v2-20261214`. The screen remained visually similar because PR #297 only inserted a hidden revision marker and runtime identity; it did not style the visible Streamlit title, expanders, participant controls, or composer. The issue was a missing visible design layer, not a stale checkout in that authenticated runtime sample.

Relevant merged history:
- PR #247 (`dbc95fc1...`) moved the approved logo into normal document flow and reserved Streamlit header clearance so the artwork could not cover the heading.
- PR #277 (`e2df2273...`) removed fixed-height empty provider-seat placeholders and placed the primary text composer/Send before optional voice capture.
- PR #281 (`6513e455...`) added responsive first-fold and desktop-layout acceptance, collapsed secondary details, and retained the 20,000-character limit.
- PR #297 (`a07cd820...`) verified runtime source identity but did not change visible room styling.
- PR #298 adds the visible RTL room intro, grouped participant/advanced panels, and styled composer, while preserving approved logo flow, widget keys/labels, state, Auth/session, persistence, provider opt-in, dispatch, voice and cost gates.

There was no merge conflict. PR #298 was based on the exact Production SHA, eight commits ahead and zero behind; GitHub reported it mergeable before the head-locked squash merge.

## Exact-head acceptance before merge

On PR head `0dd17005767605faea8a379a357b0038dfea89a5`:
- AI Council CI #49387817718 — SUCCESS.
- Mobile/Auth #49387817703 — SUCCESS, including actual 390×844 phone viewport, visible computed-style checks, first-fold composer/Send, and Auth login/encrypted restore/account switching.
- Voice #49387817710 — SUCCESS.
- Isolated local Supabase RLS #49387817693 — SUCCESS. No Production database writes.
- Public Streamlit shell #49387817784 — SUCCESS. Its deployed-runtime SHA sub-job was skipped on a PR and is not claimed as PASS.
- Push CI #49387805087 — SUCCESS.

## Exact Production-head checks after merge

On Production SHA `bddda14fb2c5651685ec5fe98a148a8cb9e307a0`:
- AI Council CI #49390559468 — SUCCESS.
- Mobile UI acceptance #49390559708 — SUCCESS. Job log: `2 passed in 16.17s`; real phone viewport.
- Voice browser smoke #49390559674 — SUCCESS. Job log: `2 passed in 4.85s`.
- HOTFIX164.15 #49390559520 — SUCCESS; its conditional publish job was SKIPPED, appropriately, because this UI change does not create an APK/release.
- HOTFIX164.16 #49390559601 — SUCCESS.
- HOTFIX164.17 #49390559636 — SUCCESS.
- HOTFIX164.15/16/17 produced only their existing CI evidence artifacts; no release publication took place.
- Live Streamlit deployed-runtime SHA/source-bundle acceptance #49390559471 remained IN_PROGRESS at this checkpoint. Do not claim that the authenticated running Streamlit process serves the new SHA until this exact post-merge run completes successfully.

## Scope and safety

No Android APK rebuild or release publication. No provider/API inference, paid tool, Production Supabase/Auth/RLS/database write, Cloudflare/Worker/account operation, secret, permission, billing, DNS/TLS, or user-data mutation. Strict $0 preserved. Owner decision `PUBLIC BETA — GO` and G9 `CLOSED — PASS WITH RECORDED RESIDUALS` were not changed.

## Evidence references

- PR #298: https://github.com/Mamoussa1966/free-chat-app/pull/298
- Production merge: https://github.com/Mamoussa1966/free-chat-app/commit/bddda14fb2c5651685ec5fe98a148a8cb9e307a0
- Issue #79 checkpoint comment: https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-7713651109
- Post-merge live runtime verification: https://github.com/Mamoussa1966/free-chat-app/actions/runs/49390559471
- Post-merge Mobile UI: https://github.com/Mamoussa1966/free-chat-app/actions/runs/49390559708
