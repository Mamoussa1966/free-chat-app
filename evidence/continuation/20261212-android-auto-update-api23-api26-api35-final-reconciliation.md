# Android automatic-update acceptance — 2026-12-12 reconciliation

## Scope and production identity
- Production branch: `gitops-v0.4-final`
- Verified Production HEAD: `4b0311ba75a5d4e30ca80a45c0c1a6962b1fc405`
- Immutable public release: `android-v1.0.17`, package `com.mamoussa.aicouncil`, versionCode 17.
- No APK rebuild, re-sign, release replacement, app-source change, TLS-policy change, or user-device change was made in this reconciliation.

## Exact Production acceptance
Workflow [#48897610783](https://github.com/Mamoussa1966/free-chat-app/actions/runs/48897610783) ran against the exact Production merge SHA above and completed FAILURE because API 23 was blocked. The individual job outcomes are:

| Platform | Result | Evidence |
|---|---|---|
| Android API 23 | BLOCKED_PLATFORM_TLS_TRUST_ANCHOR | TCG emulator booted; public v1.0.16 installed; MainActivity launched and resumed. Chromium/WebView recorded `Trust anchor for certification path not found`. No PackageInstaller activity appeared within the bounded 60-second TLS classification window. Artifact [#16580648581](https://github.com/Mamoussa1966/free-chat-app/actions/runs/48897610783/artifacts/16580648581), SHA-256 `eab663897c8b1d5cb9abcaa1a5844291eb00a7ac47e12487b1491262374de501`. |
| Android API 26 | PASS | Full v1.0.16 → v1.0.17 update path passed, including installer consent, versionCode 17, updated-app relaunch and WorkManager scheduling. Artifact [#16582640668](https://github.com/Mamoussa1966/free-chat-app/actions/runs/48897610783/artifacts/16582640668), artifact digest `sha256:55c79a189e6ed1cfc29b2bf98241645797b10174ce900f7500b221c814882ee4`. |
| Android API 35 | PASS | Full v1.0.16 → v1.0.17 update acceptance passed. API 35 was already passing on the earlier exact Production run as well; it was not re-run separately outside this matrix. Artifacts [#16582370433](https://github.com/Mamoussa1966/free-chat-app/actions/runs/48897610783/artifacts/16582370433) and [#16582578640](https://github.com/Mamoussa1966/free-chat-app/actions/runs/48897610783/artifacts/16582578640). |

The exact Production AI Council CI run [#48897610696](https://github.com/Mamoussa1966/free-chat-app/actions/runs/48897610696) is SUCCESS. Exact Production HOTFIX164.15 [#48897610796](https://github.com/Mamoussa1966/free-chat-app/actions/runs/48897610796), HOTFIX164.16 [#48897610687](https://github.com/Mamoussa1966/free-chat-app/actions/runs/48897610687), and HOTFIX164.17 [#48897610825](https://github.com/Mamoussa1966/free-chat-app/actions/runs/48897610825) are SUCCESS.

## PR #250 experiment — not merged
- PR [#250](https://github.com/Mamoussa1966/free-chat-app/pull/250) remains OPEN and unmerged; latest head `6fed533af806d4e9f72358245eaad583c1bd3a88`.
- Exact-head AI Council CI [#48894903474](https://github.com/Mamoussa1966/free-chat-app/actions/runs/48894903474): SUCCESS.
- Exact-head Android matrix [#48894903576](https://github.com/Mamoussa1966/free-chat-app/actions/runs/48894903576): FAILURE only because API 23 remained blocked by the same platform TLS trust-anchor condition. API 26 and API 35 passed on that PR head.
- The experiment used Google APIs images and KVM for the three API levels, plus API 26 system-service stabilization and a longer APK install timeout. It did not establish an API 23 CA-trust correction. No reviews or review comments were present at inspection.
- Keep PR #250 unmerged. Its API 23 test does not justify a TLS bypass, custom unverified CA, permissive TrustManager, or hostname-verification bypass. The earlier API 23 `workers.dev` TLS-only probe is a different hostname/scope and does not prove that the hosted Streamlit WebView origin is trusted.

## Current disposition and next safe action
- API 26 and API 35 are accepted PASS on exact Production evidence. Do not repeat them absent a relevant source/configuration change or concrete regression.
- API 23 remains BLOCKED_PLATFORM_TLS_TRUST_ANCHOR. The current Android app loads `https://free-chat-app-qmqyxzh2oe2n3qwcvqvpdh.streamlit.app` in WebView; the separate `workers.dev` canary is intentionally health-only. Converting that Worker into a public reverse proxy would materially expand its production security, traffic and cost surface and is not included in this acceptance change. No such Worker change or deployment was made.
- A legitimate, independently verifiable CA-chain solution or a separately reviewed architecture/compatibility decision is required before API 23 can be called PASS. Keep certificate validation and hostname verification enforced.
- Do not merge PR #250 as a side effect. Do not rebuild or republish the immutable v1.0.17 APK until an actual application/release change is justified and accepted.
- Owner release decision remains **PUBLIC BETA — GO**, distinct from technical evidence. G9 remains CLOSED — PASS WITH RECORDED RESIDUALS.

## Account evidence and cost boundary
- Read-only Controlled Account Acceptance [#48897610793](https://github.com/Mamoussa1966/free-chat-app/actions/runs/48897610793) completed workflow SUCCESS; its internal classification is **PARTIAL_UNVERIFIED**, report SHA-256 `b2d18d7ebe6bb2e8d1e45345b4e7fbf7c378364e07dbc269fb3ff382a42b4e13`, artifact [#16581041856](https://github.com/Mamoussa1966/free-chat-app/actions/runs/48897610793/artifacts/16581041856), digest `sha256:9ea8e230a210386cd6dc69639de4c38533307744c0ba717bbc46c200e419e9ad`.
- Workflow SUCCESS is not a zero-cost or Free-plan attestation. Workers AI usage/cost and account-wide billing remain UNVERIFIED where the read-only report says so. Do not infer zero from missing rows, HTTP 403/404, or estimate-only analytics.
- No production Worker code/settings/traffic, Cloudflare billing, Supabase/Auth/RLS/database, secrets, permissions, signing material, user data, or account settings were changed. No provider inference, paid API, paid runner, or paid service was used. Strict $0 preserved.
