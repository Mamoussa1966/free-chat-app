# 2026-12-08 — PR #199 branded mobile icon and exact-Production evidence

## Production change

- PR [#199](https://github.com/Mamoussa1966/free-chat-app/pull/199) was squash-merged at `2026-12-08T13:51:24Z`.
- Previous Production SHA: `f45d844b8344c2e851cb8ced5d3083fa7f6e987f`.
- Merge SHA and independently re-read protected Production branch HEAD: `4d06256882372d5d382f00f3fd69c11b573296e6`.
- Production branch `gitops-v0.4-final` remains protected.
- Exactly three paths changed: `app.py`, `build_release.py`, and `tests/test_streamlit_app_icon.py`.
- `app.py` now sets Streamlit `page_icon="ai_council_brand.png"` and reuses the existing root logo (PNG 1536×1024; original blob SHA `9dfd4cbcbe09d4077c048dd9443fc9142d2803fe`). No new image or runtime dependency was added.
- `build_release.py` received a byte-exact exception for this one branded `app.py` entrypoint. Any other `app.py` content remains blocked by the Golden baseline validator. Regression tests verify the icon path, PNG signature and image dimensions, plus rejection of modified/unrelated entrypoint content.
- This is a branded browser favicon/page icon and supports Android Chrome's home-screen shortcut behavior. It is not a standalone PWA: no root-scoped web manifest or service worker was added.

## CI and post-merge verification

- PR CI run [#48074474615](https://github.com/Mamoussa1966/free-chat-app/actions/runs/48074474615) and same-head Push CI [#48074465273](https://github.com/Mamoussa1966/free-chat-app/actions/runs/48074465273): both SUCCESS.
- Both full-suite passes reported **1,284 passed, 3 skipped**. The full isolated build, ZIP round-trip and sidecar checksum validation succeeded.
- Release candidate ZIP SHA-256: `3b2e6b232e7effaa3b46630a0100ac674764d5e7cd03fee941c6903abb8d273b`. Uploaded artifact digest reported by CI: `d2d0fb12757dc699a4e7f972c7e178ebe39fe8dfa8b3991aa210fa96a55d2a90`.
- Exact-merge-SHA post-merge checks: AI Council CI [#48074721646](https://github.com/Mamoussa1966/free-chat-app/actions/runs/48074721646) SUCCESS; HOTFIX164.15 [#48074721742](https://github.com/Mamoussa1966/free-chat-app/actions/runs/48074721742) SUCCESS (optional final-closure publication remained SKIPPED); HOTFIX164.16 [#48074721738](https://github.com/Mamoussa1966/free-chat-app/actions/runs/48074721738) SUCCESS; HOTFIX164.17 [#48074721675](https://github.com/Mamoussa1966/free-chat-app/actions/runs/48074721675) SUCCESS; Supabase Preview SUCCESS; official Cloudflare Workers Builds check SUCCESS; Production Status Report [#48074895917](https://github.com/Mamoussa1966/free-chat-app/actions/runs/48074895917) SUCCESS.
- The Cloudflare Builds check and active-version mapping were produced by the repository's existing integration. That integration also reported a current production Worker deployment/version created at `2026-12-08T13:52:25Z`, with one serving version at 100% traffic and exact-Production source mapping. No Worker source file changed in PR #199, and no manual Worker deployment command or Worker setting/traffic control was issued by this PR. This is recorded as an automatic side effect of the pre-existing repository-to-Cloudflare integration.

## Exact-head controlled account evidence

- Existing protected read-only workflow [#48074721689](https://github.com/Mamoussa1966/free-chat-app/actions/runs/48074721689) ran automatically on the owner-originated Production push, as configured by the previously accepted PR #168. The workflow completed SUCCESS as a collection process; its internal account report remains **`PARTIAL_UNVERIFIED`**.
- Artifact ID: `16173208687`, name `AI-COUNCIL-CONTROLLED-ACCOUNT-ACCEPTANCE-48074721689-1`.
- Artifact ZIP SHA-256: `be1380b16814506ba9574bc6ae64caba7a08faadb0af85d5f71f8f19c4fe1fe8`.
- Extracted JSON SHA-256: `04a13d938cdc8cd759d1084b3de117cf871cd93e94a08639f817c89d944950d6`; embedded report digest: `4c9b7d4d68ecacde4bcd032016244127051181a9d7d8b04c0ea653676177ab10`.
- Report binds the exact Production SHA `4d06256882372d5d382f00f3fd69c11b573296e6`. Worker subtree latest commit remains `56d17132a15305ed9a6af592c0e5d23458f162fb`.
- Cloudflare active source mapping: **PASS**, 1 of 1 active serving versions mapped, 100% traffic; Worker health HTTP 200 and service/release identity matched. Existing Cloudflare GitHub Builds integration reported a current deployment/version at `2026-12-08T13:52:25Z`. This is integration-generated evidence, not a manual Worker operation by this PR.
- Cloudflare observability settings read returned `observability_enabled=false`; the configured endpoint/allowlist check itself passed, with optional fields not returned. This is not evidence that observability is enabled.
- Cloudflare Billable Usage V2 Metric=usage and Metric=cost each returned HTTP 403 / code 1171. V1 dataset coverage is false. Workers AI metered usage and cost remain **UNVERIFIED**. Subscription and billing-history endpoints returned zero records; billing profile and unpaid-invoice detail endpoints returned 404. None of these results proves a Free plan or zero charges.
- Workers AI Analytics returned an estimate of 6 inferences and 135.4278 Neurons across the 31-day adaptive window. This is not a billing meter. Worker `usage_model=standard` is a Worker execution setting, not account plan evidence.
- The workflow's Billable Usage V2 calls were documented read-only POST queries; no billing/configuration mutation, secret/scope change, or paid inference was made. Preserve the Cloudflare Workers AI source-level hard hold.
- Supabase Auth and PostgREST reads passed. CAPTCHA is enabled; signup remains enabled (`signup_disabled=false`); leaked-password protection remains disabled; password minimum is at least 12 but not 14; TOTP enrollment/verification are enabled; password-change reauthentication is disabled. GitHub provider/manual-linking configuration is `READY_FOR_OWNER_OAUTH`, which does not prove an identity is linked. PostgREST exposes `public`; `private_cloudflare` is neither exposed nor in the extra search path. No Supabase setting or data was changed.

## Runtime and release interpretation

- The prior owner-supplied Runtime diagnostic is bound to previous Production SHA `f45d844...` only. No new owner-attested Streamlit process SHA/start-time/PID for `4d062568...` is recorded yet; do not claim the hosted Streamlit process has been independently verified on the new SHA.
- GitHub Production source is merged and its exact-head CI is green. Streamlit Community Cloud is expected to refresh from its configured Production branch, but the live process/icon on a physical handset remains unverified until the owner checks the refreshed app.
- After the refreshed page loads, Android Chrome can create a home-screen shortcut from the page icon: open the app, use Chrome ⋮ → Add to Home screen (or Install app if offered) → Add. If an older shortcut still shows the prior icon, remove that shortcut and recreate it after refresh. This step creates a browser shortcut; it does not turn the Streamlit app into a full standalone PWA.

## Guardrails and dispositions

- No model-provider inference request or paid provider action, billing/configuration write, secret change, permission/scope change, Supabase Auth/RLS/database write, manual Worker operation, or production conversation-data write was performed by PR #199. The existing Cloudflare GitHub integration's automatic build/deployment side effect is recorded above.
- The automatic read-only account workflow did make its documented account reads, including Billable Usage V2 read-only queries; its outcome remains partial/unverified and must not be described as a zero-cost/Free entitlement proof.
- Owner release decision remains **PUBLIC BETA — GO**. G9 remains **CLOSED — PASS WITH RECORDED RESIDUALS**. Neither is reopened or overwritten.
- Separate runtime owner attestation on SHA `4d062568...` is the next exact-SHA evidence needed to confirm the refreshed hosted app and the handset shortcut. Do not request already supplied Gemini keys, secrets, or screenshots.
