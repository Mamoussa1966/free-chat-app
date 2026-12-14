# AI Council — Streamlit runtime identity access-boundary diagnosis

**Date:** 2026-12-14  
**Repository:** `Mamoussa1966/free-chat-app`  
**Production branch:** `gitops-v0.4-final`  
**Scope:** Read-only hosted runtime identity diagnosis; no Production application change.

## 1. Production source identity

- PR #282 (runtime-attestation freshness correction) merged at `0bdf017bf38fd16da09b7290473f431d42c407c7`.
- PR #284 (public-safe runtime identity probe) merged at `6302a5343612be05c8176b1d28e3d7f48d93373f`.
- Live GitHub `gitops-v0.4-final` branch ref was reread at `6302a5343612be05c8176b1d28e3d7f48d93373f`.
- PR #284 feature head: `5be0cdd975db16581989b664203b20160ecf1e7c`.
- PR #284 changed `main.py`, `public_runtime_identity.py`, `tests/test_public_runtime_identity.py`, and `.github/workflows/android-native-streamlit-origin.yml`.
- PR #284 adds an exact `?runtime_probe=1` route before Supabase Auth. It emits only repository/branch, Git HEAD and source-bundle hashes/completeness; it does not read session/conversation data or secrets and does not call a provider.

## 2. Diagnostic chronology

- Initial post-merge run #49254015298: `/healthz` returned HTTP 200, but 19 anonymous browser attempts timed out waiting for the public identity schema.
- First PR #285 diagnostic run #49256262874: stopped before Chromium because anonymous GitHub REST returned HTTP 403 rate-limit exceeded. This was a diagnostic harness failure, not an app result.
- Follow-up PR #285 diagnostic used public `git ls-remote` to read the Production ref and completed the anonymous browser probe.
- PR #285 was closed unmerged by the owner at 2026-12-14 09:49:31 UTC. Duplicate PR #286 was also closed unmerged. PR #284 remains the only production change in this runtime-probe sequence.

## 3. Final anonymous-host evidence

Final PR #285 run: [#49257729720](https://github.com/Mamoussa1966/free-chat-app/actions/runs/49257729720).

- Production HEAD before and after the probe: `6302a5343612be05c8176b1d28e3d7f48d93373f` (stable).
- App `/healthz`: HTTP 200, `status=ok`.
- Anonymous root preflight: HTTP 200, final path `/`.
- Runtime probe request: HTTP 200, final path `/`; `runtime_probe_query_preserved_after_redirect=true`.
- Document title: `AI Council — Free Cascade · Streamlit`.
- `#root` was present, but the Streamlit app-container selector and `ai-council-public-runtime-identity/v1` marker were absent.
- Page classification: `STREAMLIT_SHELL_WITHOUT_RUNTIME_PROBE`.
- Twelve observed CSS responses returned HTTP 200; no failed stylesheet requests.
- JavaScript page-error count: 0; browser console-error count: 9.
- Page-text SHA-256 (the text itself was not exported): `5bf27e74a9b1c80af9d496985d8d3593e7ae19b4ee3a74c6b838c1027b0c8a8f`.
- Sanitized runtime report artifact: #16736516870; GitHub artifact digest `sha256:c31b6318a8feaa872a9fc1c19d3473e3660fb518945607f9f6bc73730de40302`.
- Exact PR-head AI Council CI: #49257729508 SUCCESS.
- Anonymous Streamlit shell acceptance within run #49257729720: SUCCESS.
- Runtime SHA/source-bundle result: `NOT_PROVEN`.

The owner's PR #285 closure note records the observed anonymous redirect chain as `/` → `share.streamlit.io/-/auth/app` → `/-/login` → `/`, ending at the Streamlit hosting shell. The query flag survives the final redirect, so loss of `runtime_probe=1` is not the cause.

## 4. Root-cause conclusion and limits

The anonymous request reaches the Streamlit Community Cloud hosting shell but does not reach the Python runtime identity handler. This is an anonymous hosting/authentication boundary before Python execution in that browser context. The evidence does **not** establish that the deployed Python source is stale, that the runtime SHA differs, or that the user-visible app UI is broken for an authenticated owner session.

Therefore:
- Do not create another UI/runtime code PR based only on this anonymous shell result.
- Do not change Streamlit sharing/privacy/auth settings to bypass the boundary.
- Do not use Cloudflare for this verification; Cloudflare Worker is not the control plane for the Streamlit-hosted app.
- The independent live runtime SHA and source-bundle match remain `NOT_PROVEN`.

The only remaining authoritative evidence source is the existing in-app `معلومات الإصدار والتشغيل (متقدم)` report from an authenticated app session. No screenshot or Cloudflare dashboard operation is required. This session/tool path cannot access that authenticated runtime report, and no login state or credentials were used.

## 5. Safety and release boundary

- No provider/API calls, inference, prompts, Send actions, saved conversation access, Production database/Auth/RLS writes, Worker deployment, Cloudflare account/traffic setting, secrets, permissions, billing, DNS/TLS, or Android release changes.
- The diagnostic used an anonymous browser and exported only allowlisted status fields, booleans, hashes, paths, and CSS status records; no raw page text, cookies, storage, response bodies or credentials were retained.
- Strict `$0` preserved.
- Android remains v1.0.24; no APK build or release.
- Owner release decision remains `PUBLIC BETA — GO`; G9 remains `CLOSED — PASS WITH RECORDED RESIDUALS`. No closed gate was reopened.

## 6. Provenance and state transitions

- Production HEAD: `6302a5343612be05c8176b1d28e3d7f48d93373f`.
- PR #282 merge: `0bdf017bf38fd16da09b7290473f431d42c407c7`.
- PR #284 merge: `6302a5343612be05c8176b1d28e3d7f48d93373f`.
- PR #285: CLOSED / NOT MERGED; final PR head `9684fb4f4801e6490b72ba88d8f95a8649a2e57f`.
- PR #286: CLOSED / NOT MERGED; duplicate diagnostic only.
- The diagnostic feature branch was advanced by later diagnostic-only commits after PR #285 closed; those commits are not part of Production and were not merged.
