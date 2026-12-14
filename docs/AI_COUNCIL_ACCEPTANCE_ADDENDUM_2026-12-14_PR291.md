# Acceptance Baseline Addendum — PR #291 / Android v1.0.26

**Date:** 2026-12-14 AST  
**Production:** `gitops-v0.4-final` = `8a9c39ad153bb9245b452691934f11d3a9b78f90`  
**PR:** #291 merged (`d39ab29425e8447318c0d447cfd8b6cef1c30c16` → `8a9c39ad153bb9245b452691934f11d3a9b78f90`).

PR #291 fixes three false blockers in PR #288's foreground WebView refresh: empty focused composer, paused server-hosted media, and one-shot WebView JavaScript safety probing. It protects actual drafts, selected files, pending voice previews, live media and active playback; retries transient renderer-not-ready results up to eight times at 350 ms while preserving trusted-origin and foreground checks. It also adds `app_script_execution_started_at_utc` to authenticated runtime identity on every `run_app()` script execution, separate from Linux process birth time.

The exact PR head passed AI Council CI (1,337 passed / 3 skipped), Mobile/Auth, Voice, Catalog, isolated local RLS, and Android 15 foreground-refresh acceptance. Production then published immutable owner-signed Android `v1.0.26` / versionCode 26 from merge SHA `8a9c39ad...`; owner certificate match, non-debuggable Release, zipalign and checksum all PASS. APK SHA-256: `c43f4630e4cb7bcdc21b8e399f3eea114b1c9ba04399d8bc63149be7c4e7bf15`. Release: https://github.com/Mamoussa1966/free-chat-app/releases/tag/android-v1.0.26.

Production Android 15 emulator acceptance #151781746226 installed owner-signed v1.0.25 then upgraded in place to v1.0.26; foreground refresh, fresh network load and Streamlit DOM PASS. Post-release catalog acceptance #49326626865 PASS. API23 updater acceptance #49326626691 PASS.

The physical phone was last owner-reported on v1.0.25; it still needs an owner-consented update to v1.0.26 and authenticated main-UI confirmation. Anonymous runtime identity acceptance #49325610210 timed out at the existing Streamlit Community Cloud hosting-login boundary; live runtime SHA and source-bundle remain NOT_PROVEN, not mismatched. The API29 follow-up #49326626647 failed before MainActivity launch because TCG emulator `adb install` of the previous v1.0.25 exceeded the harness's 120-second timeout. PR #292 extends this harness timeout to 300 seconds and adds a post-merge trigger; API29 PackageInstaller E2E remains OPEN pending that corrected run.

Strict $0. No paid API/provider/browser operation, Cloudflare/Worker/access-policy change, production DB/Auth/RLS write, secrets, permissions, billing, DNS/TLS or user-data mutation. Owner decision `PUBLIC BETA — GO` and G9 `CLOSED — PASS WITH RECORDED RESIDUALS` remain unchanged.

Standalone evidence report: `evidence/continuation/20261214-pr291-production-closeout.md` (SHA-256 `d03c86133d968c28b38785e3b2751c6f0f5b3f889385db05f295382ca1f7e150`).

Issue #79 checkpoint: https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-7705272404.
