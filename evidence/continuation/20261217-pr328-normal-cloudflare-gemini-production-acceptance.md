# AI Council — PR #328 normal Cloudflare → Gemini shared-context handoff: Production acceptance

**Date:** 2026-12-17  
**Repository:** `Mamoussa1966/free-chat-app`  
**Production branch:** `gitops-v0.4-final`  
**Production HEAD verified:** `7a158286221cf6c2bc8b4325519e6e9dffbdc359`

## Executive result

PR #328 is squash-merged to protected Production. The verified Production branch ref points to the exact merge SHA above. The remediation narrows the legacy Gemini Bridge-isolation projection so normal provider outputs are retained as untrusted shared context for later seats, while transactional Bridge state and explicit/malformed Bridge write attempts remain fail-closed and redacted.

**Code and CI acceptance: PASS. Live hosted runtime identity: NOT_PROVEN. Live Cloudflare → Gemini handoff: NOT_RUN.** CI and the public Streamlit shell do not prove that the authenticated Streamlit process has loaded this commit or that a real provider request carried the source output in Gemini's actual prepared HTTP body.

## Root cause and fix

In `SharedContextBridge.prompt_snapshot()`, normal prior-agent output had been subjected to a capability-only Bridge projection intended for private transactional Bridge state. The Gemini branch then removed the prior `BRIDGE AGENT OUTPUT` block. As a result, a validated source output could be available in the normal round while absent from Gemini's target request body.

PR #328 restricts that capability-only projection to strict/application-owned transactional Bridge mode, committed Bridge values, or detected Bridge write-shaped content. Normal provider output remains explicitly untrusted reference data and is preserved for the next seat. Bridge key/value patterns are redacted; strict Bridge isolation and fail-closed handling remain intact.

The normal round execution order in Production schedules Cloudflare Workers AI before Gemini. The request-scoped handoff receipt builder evaluates exact prepared-body content and is generic across source/target seats; a successful receipt must bind to the same Request/Round and show the complete shared-context snapshot plus exact validated source output in the target `requests.PreparedRequest.body`.

## Merge identity

- PR: https://github.com/Mamoussa1966/free-chat-app/pull/328
- Feature head: `59b26bcaae34979b6fb8ba5370b054f7d6d50431`
- Previous Production base: `dcce6a056a9115ed7b68c7bf7f5319dc95c2fe37`
- Production squash merge and current `gitops-v0.4-final` HEAD: `7a158286221cf6c2bc8b4325519e6e9dffbdc359`
- Changed files: `main.py`; `tests/test_gemini_normal_context_handoff.py`.
- The merge was performed with an expected-head SHA guard. No other PR was merged.

## Exact-head acceptance

### PR head `59b26bcaae34979b6fb8ba5370b054f7d6d50431`

- AI Council CI #50098781963: **SUCCESS**; full regression **1,394 passed / 3 skipped**; release ZIP and SHA-256 sidecar validated. Candidate ZIP SHA-256: `6b1fadb0cd84a7438a85aa637f12e4e75c946d2c2fdd4b03739babe08e4f0a99`; artifact #17135749094 digest `c592ce068dc3030c6bcbf3b1b30330ef9c3722b1ae96b8220d49eb633c10166f`.
- Mobile/Auth and phone viewport #50098781996: **SUCCESS**.
- Voice virtual microphone #50098781947: **SUCCESS**.
- Public Streamlit shell #50098781953: **SUCCESS**; its deployed-runtime SHA subjob was skipped.
- Isolated local Supabase RLS #50098781912: **SUCCESS**, including local stack teardown. No Production RLS/database mutation.

### Exact Production merge SHA `7a158286221cf6c2bc8b4325519e6e9dffbdc359`

- AI Council CI #50099727870: **SUCCESS**; **1,394 passed / 3 skipped**; candidate ZIP SHA-256 `b517428bd164c4778bc1d106d779456024b55d5a904f5b0eb7f571c0ad028a7c`.
- HOTFIX164.15 #50099727988: **SUCCESS**; **1,394 passed / 3 skipped**.
- HOTFIX164.16 #50099727890: **SUCCESS**; **1,394 passed / 3 skipped**.
- HOTFIX164.17 #50099727985: **SUCCESS**; **1,394 passed / 3 skipped**.
- Mobile UI #50099727811: **SUCCESS**.
- Voice virtual microphone #50099727822: **SUCCESS**.
- Live Runtime Identity #50099727897: **SKIPPED** by the existing one-commit owner-directed marker for the known anonymous Streamlit access boundary. This is not a runtime PASS and is not an application test failure.

## Required proof still outstanding

1. Obtain one authenticated in-app Runtime Identity block after the hosted app refresh/redeploy. It must report runtime checkout SHA exactly `7a158286221cf6c2bc8b4325519e6e9dffbdc359` and matching source-bundle identity. Do not repeat the known anonymous probe.
2. Only after the runtime SHA matches, perform one fresh normal in-app Request with Cloudflare Workers AI selected before Gemini, using the already-approved free-policy gates and models. Do not reuse or replay a historical Request.
3. Accept the live handoff only if the same Request/Round receipt proves:
   - `source_output_available = YES`
   - `source_output_in_target_payload = YES`
   - `target_shared_context_in_prepared_payload = YES`
   - `target_prepared_payload_verified = true`
   - target transport response HTTP 200 and target execution SUCCESS
   - `handoff_status = PASS`
4. Keep the receipt's hash/identity projection only. Do not copy or persist raw provider prompts, raw payloads, provider outputs, credentials, or authorization headers.

No authenticated runtime identity or live Cloudflare → Gemini provider inference was performed by PR/CI or the assistant. No provider API/inference calls or paid operations occurred in this acceptance work. No secrets, credentials, Cloudflare account/Worker/traffic, billing, permissions, DNS/TLS, Production Auth/RLS/database/data, or Android APK/release settings were changed. Only the authorized source merge changed Production code.

Owner release decision remains **PUBLIC BETA — GO**. G9 remains **CLOSED — PASS WITH RECORDED RESIDUALS**. Neither gate is reopened or changed by the remaining live functional proof.
