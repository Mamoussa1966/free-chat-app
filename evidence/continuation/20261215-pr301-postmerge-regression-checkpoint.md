# AI Council — post-PR #301 production regression checkpoint

Date: 2026-12-15 (Asia/Riyadh)
Production branch: gitops-v0.4-final
Production HEAD: 6d0f648a0fc9d13f8a9dff932582ac763058ba28

PR #301 is merged and fixes the live-runtime verifier's unauthenticated GitHub branch lookup by using the pre-existing workflow token with contents:read only for api.github.com calls. No token is sent to Streamlit.

Post-merge runs on the exact current Production SHA:
- AI Council CI #49466712092: SUCCESS.
- HOTFIX164.15 #49466712066: SUCCESS.
- HOTFIX164.16 #49466712031: SUCCESS.
- Live Runtime Identity #49466712039: IN_PROGRESS at this checkpoint. Browser installation is complete and the live deployment/source probe step is running. Its outcome is not yet known and no source-identity PASS is claimed.

The earlier PR #300 merge remains:
- Production Streamlit UI relocation commit c6083139eb8c5cc97e1e68a0178b416f3fcebd4f.
- PR #300 exact-head acceptance and post-merge UI/voice/hotfix checks passed.
- The current app room retains actual responses, response cards, timeline, participants, composer, attachments, voice and Send; advanced diagnostics/evidence are in collapsed sidebar sections.

The live identity run must prove runtime_commit equals current Production HEAD 6d0f648a0fc9d13f8a9dff932582ac763058ba28, main_room_ui_revision equals council-main-room-v2-20261214, and the complete source-bundle and runtime-probe module hashes. Until then, deployed source identity remains NOT_PROVEN.

Links:
- PR #300: https://github.com/Mamoussa1966/free-chat-app/pull/300
- PR #301: https://github.com/Mamoussa1966/free-chat-app/pull/301
- Production commit: https://github.com/Mamoussa1966/free-chat-app/commit/6d0f648a0fc9d13f8a9dff932582ac763058ba28
- AI Council CI: https://github.com/Mamoussa1966/free-chat-app/actions/runs/49466712092
- HOTFIX164.15: https://github.com/Mamoussa1966/free-chat-app/actions/runs/49466712066
- HOTFIX164.16: https://github.com/Mamoussa1966/free-chat-app/actions/runs/49466712031
- Live Runtime Identity: https://github.com/Mamoussa1966/free-chat-app/actions/runs/49466712039

Scope remains strict $0; no paid APIs, app provider logic, database/Auth/RLS, Android APK, Cloudflare/Worker, secrets, billing, DNS/TLS or user data changes.
