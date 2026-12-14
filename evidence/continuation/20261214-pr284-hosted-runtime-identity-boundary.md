# AI Council — hosted Streamlit runtime identity: access-boundary diagnosis

**Date:** 2026-12-14  
**Repository:** \`Mamoussa1966/free-chat-app\`  
**Production branch:** \`gitops-v0.4-final\`  
**Production HEAD:** \`6302a5343612be05c8176b1d28e3d7f48d93373f\`  
**Scope:** Read-only verification of the hosted Streamlit runtime identity after PR #284.

## Executive result

The hosted Streamlit runtime SHA is **NOT_PROVEN**. The anonymous browser does not reach the Python app runtime: Streamlit Community Cloud redirects the root through its hosting authentication route and returns only a Streamlit shell/login-or-not-found frontend. The new \`?runtime_probe=1\` parameter survives the redirect, but the runtime identity marker never appears and the Streamlit app container is not mounted.

This is not evidence that the runtime SHA differs from Production, and it is not proof that the authenticated owner experience is broken. It is an access boundary before the Python application code is executed for an anonymous browser. \`/healthz\` returning HTTP 200 and the static CSS assets loading do not establish which Git commit the hosted Streamlit process has loaded.

## Production source and implementation

- PR #284 is CLOSED / MERGED by Squash at \`6302a5343612be05c8176b1d28e3d7f48d93373f\`.
- A fresh read of the protected \`gitops-v0.4-final\` branch returned the same SHA before and after the final diagnostic.
- PR #284 added a narrowly scoped public-safe runtime identity path at \`?runtime_probe=1\`, before the app's normal Supabase Auth gate. Its allowlisted response contains only repository/branch identity, Git HEAD SHA and source, generated UTC time, a source-bundle digest/completeness flag, and a digest for the new probe module. It does not expose process identifiers, secrets, Auth/session state, conversation data, provider configuration, or per-file source details.
- The ordinary application route and normal Auth behavior were not changed by the probe path.

## Exact live diagnostic evidence

### Initial post-merge attempt

- Run #49254015298: the first 9-minute attempt timed out while waiting for the public runtime marker. It made 19 browser attempts but obtained no runtime SHA. It did not prove either a match or mismatch.

### Anonymous shell and hosting redirect

- Run #49251818964: native Streamlit shell acceptance passed; root returned HTTP 200, page title \`AI Council — Free Cascade · Streamlit\`, and \`#root\` was present. This proves the shell is reachable, not that the Python runtime identity is available.
- Run #49257729720 / live diagnostic artifact #16736516870: final diagnostic report was uploaded and inspected.
  - Production HEAD before and after: \`6302a5343612be05c8176b1d28e3d7f48d93373f\`.
  - \`/healthz\`: HTTP 200, status \`ok\`.
  - Root preflight: HTTP 200, final path \`/\`.
  - Probe navigation: HTTP 200, final path \`/\`.
  - \`runtime_probe_query_preserved_after_redirect=true\`.
  - \`#root\` present; Streamlit app container absent; runtime schema marker absent.
  - All 12 observed stylesheet requests returned HTTP 200; no stylesheet request failures.
  - \`page_error_count=0\`; \`console_error_count=9\`.
  - Page-text digest: \`5bf27e74a9b1c80af9d496985d8d3593e7ae19b4ee3a74c6b838c1027b0c8a8f\`.
  - Result: \`NOT_PROVEN\`; classification: \`STREAMLIT_SHELL_WITHOUT_RUNTIME_PROBE\`.
- Run #49257729720 native-shell artifact #16735573167 independently recorded the hosting redirect chain:
  - app root \`/\` → \`share.streamlit.io/-/auth/app\` (HTTP 303)
  - \`share.streamlit.io/-/auth/app\` → app \`/-/login\` (HTTP 303)
  - app \`/-/login\` → app root \`/\` (HTTP 303)
  - final app root \`/\` (HTTP 200)
  - result \`PASS_NATIVE_STREAMLIT_SHELL\`.
- The diagnostic retained no raw page text, cookies, browser storage, request/response bodies, credentials, or user session data.

### Corrected test harness and PR #285

- PR #285 was used only to improve the read-only diagnostic after two concrete harness defects were found: anonymous GitHub REST rate limiting and missing page-state evidence.
- It switched Production ref lookup to public \`git ls-remote\`, added a root-first then probe navigation in the same anonymous browser context, and added a bounded sanitized page-state report.
- Final PR-head regression/package CI run #49257729508 completed SUCCESS. The native Streamlit shell browser check in #49257729720 completed PASS.
- The runtime diagnostic correctly remained NOT_PROVEN. PR #285 was **closed without merge** after its diagnostic purpose was completed; no application or Production changes from PR #285 were promoted.

## Root-cause classification and limits

The evidence rules out the specific hypothesis that the query parameter was lost by the initial Streamlit redirect: the parameter remained present after navigation. However, the browser did not receive the runtime identity response and did not mount the Streamlit app container. The observed \`/-/auth/app\` → \`/-/login\` hosting route indicates that the request is being handled by Streamlit Community Cloud's hosting access/login layer before the app's Python code is reached in an anonymous session.

Accordingly:

- \`observed_git_commit_sha\`: **NOT_PROVEN**.
- \`source_bundle_sha256\`: **NOT_PROVEN**.
- No runtime mismatch is claimed.
- No claim is made that the authenticated owner's app session is broken.
- A fresh owner-authenticated in-app runtime report remains the only already-supported proof path available without changing the hosting access policy. The report must be read from the existing advanced runtime section and compared with Production SHA \`6302a534...\` and the corresponding source-bundle digest.

## Safety and release boundaries

- No Cloudflare account, Worker, deployment, route, traffic, or permission action was performed or required.
- No Streamlit sharing/privacy setting or hosting access policy was changed.
- No credentials, cookies, secrets, tokens, API keys, or user sessions were accessed or requested.
- No Supabase Production Auth/RLS/database write, user-data access, provider/API call, model inference, or message/Request/Round/Bridge creation occurred.
- No APK rebuild, signing change, release publication, or Android update occurred; Android remains v1.0.24.
- Strict $0 preserved. All verification used public, read-only HTTP/Git lookups and standard GitHub-hosted runners.
- Owner release decision remains \`PUBLIC BETA — GO\`; G9 remains \`CLOSED — PASS WITH RECORDED RESIDUALS\`. No closed gate was reopened.

## Evidence references

- PR #284 (merged): https://github.com/Mamoussa1966/free-chat-app/pull/284
- PR #285 (closed without merge): https://github.com/Mamoussa1966/free-chat-app/pull/285
- Production commit: https://github.com/Mamoussa1966/free-chat-app/commit/6302a5343612be05c8176b1d28e3d7f48d93373f
- Initial runtime identity run #49254015298: https://github.com/Mamoussa1966/free-chat-app/actions/runs/49254015298
- Native Streamlit shell run #49251818964: https://github.com/Mamoussa1966/free-chat-app/actions/runs/49251818964
- Final PR #285 diagnostic run #49257729720: https://github.com/Mamoussa1966/free-chat-app/actions/runs/49257729720
- Final PR #285 CI run #49257729508: https://github.com/Mamoussa1966/free-chat-app/actions/runs/49257729508
- Live diagnostic artifact #16736516870; native shell artifact #16735573167.
