# AI Council — Isolated Worker deployment and Android API 23 evidence

Date: 2026-12-12
Repository: \`Mamoussa1966/free-chat-app\`
Production branch: \`gitops-v0.4-final\`
Production HEAD observed: \`5c6d90382ae364255fec519d0078c7fc982f57bc\`

## Completed

- PR #252, \`feat(cloudflare): add isolated Streamlit compatibility Worker for Android API 23\`, merged at \`0691b876bcf01bffc5fa5769cb8c94ded7c68bfd\`.
- PR #254, \`ops: make account reads manual-only and trigger isolated Worker deploy on exact branch\`, merged at \`5c6d90382ae364255fec519d0078c7fc982f57bc\`.
- The dedicated deployment workflow ran successfully: [run #48997329032](https://github.com/Mamoussa1966/free-chat-app/actions/runs/48997329032), source head \`22531b45e9e6334aab8752f69f493258f0398f31\`.
- The deployment job passed all eight isolated Worker contract tests, Wrangler dry-run, and deployment of only \`ai-council-streamlit-compat\`.
- Deployed endpoint: \`https://ai-council-streamlit-compat.electroplating-engineer.workers.dev\`.
- Deployed Cloudflare Version ID: \`f66f7371-5a7c-46de-8ffc-6a99bf9b7ede\`.
- Existing \`ai-council-cloudflare-canary\`, production app URL, DNS/routes, Android APK, signing keys, and production traffic configuration were not changed by this deployment.
- Android API 23 platform TLS probe completed successfully: [run #48997329031](https://github.com/Mamoussa1966/free-chat-app/actions/runs/48997329031), artifact #16627054368, artifact SHA-256 \`841d6698dfbc67c72ce0de634cb95d3a7401ad3f5900ad2001326aafeae9e916\`.
- The API 23 probe confirmed TLS 1.2 handshake, default platform trust validation, default HTTPS hostname verification, and a three-certificate peer chain for the new \`workers.dev\` host. No HTTP request was sent by this TLS-only probe; no custom trust manager, custom CA, or TLS bypass was used.
- AI Council CI for the follow-up WebView test PR completed successfully: run #48999981587.

## Current in-progress verification

- PR #255, \`test(android): verify API 23 WebView through isolated compatibility Worker\`, is open at head \`e6d4bd138a001002772e0c244a1c6db82f6722fc\`.
- It extends the isolated test APK to perform synthetic unauthenticated WebView GETs to \`/__compat_health\` and \`/\`, then confirms the Streamlit root element is ready.
- API 23 WebView workflow run #48999981566 is still in progress at the Android 6 emulator test step. It has not yet produced a terminal PASS/FAIL or final artifact. PR #255 must not be merged until this check is terminal and reviewed.
- This WebView smoke test is not yet full end-to-end acceptance of Streamlit sessions, WebSockets, cookies, XSRF, uploads, or the actual signed AI Council APK.

## Safety and non-regression

- Strict \`$0\` scope remains. No paid API/provider call, Workers AI inference, paid upgrade, billing change, or paid fallback was used.
- Owner attestation \`OWNER_ATTESTED_ZERO_COST_NO_PAYMENT_OR_BANK_CARD\` remains accepted. The repeated billing/card auto-read is \`CLOSED_NOT_REQUIRED_DO_NOT_REPEAT\`; do not rerun it or ask the owner to restate it.
- Historical account telemetry \`PARTIAL_UNVERIFIED\` remains historical and does not override the owner attestation or reopen G9.
- No APK release, app URL switch, signer/key change, existing Worker mutation, DNS/route/traffic mutation, secrets change, or permission change occurred.
- Previously successful API 26/API 35 acceptance evidence remains closed and was not repeated.

## Next action

Wait for workflow #48999981566 to finish. If WebView health and Streamlit-root checks pass, proceed with a separate, isolated Android app integration change and real API 23 app acceptance before considering any APK release. If it fails, classify the exact WebView/network/upstream cause and fix only that proven failure. Do not claim full Android app compatibility from TLS handshake or root-page smoke alone.

Report SHA-256: \`f210e09c79842ca775f2a2f6aa139668874d597c68e626cdea7adac210cd093a\`.
