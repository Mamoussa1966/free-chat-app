# AI Council — PR #188 Gemini engine gate and current live-readiness checkpoint

Date: 2026-12-07 (Asia/Riyadh)
Production branch: gitops-v0.4-final
Exact Production HEAD: 3e1ac52f1bc0467e8c20abe9bc8009bfa489be45
Evidence branch: evidence/acceptance/20261202-1a9af6d-live-gate-review

## 1. Merge and exact Production acceptance

- PR #188, fix(gemini): bind zero-cost project and attest real provider responses, was squash-merged by the owner account at 2026-12-07T18:53:02Z.
- Merged PR head: 8efe74b085e0cb77945b24b8cbc35ed18b70b4cc; previous Production base: 1e05566382c54d7fbd7800e3573ba61d23901768; merge commit/current protected Production HEAD: 3e1ac52f1bc0467e8c20abe9bc8009bfa489be45.
- Exact PR-head AI Council CI #47895198169: SUCCESS, 1,278 passed / 3 skipped, Production Core Gate PASS, frozen Provider identity PASS, HOTFIX164.30 identity PASS, release ZIP round-trip and SHA-256 sidecar verification PASS. PR-head push AI Council CI #47895192206: SUCCESS, same 1,278 / 3 result and package verification.
- PR-head Supabase RLS #47895198303, Voice browser #47895198311, and Mobile UI #47895198290: SUCCESS. Python compatibility #47895198083 was SKIPPED by its configured condition.
- Exact merge-SHA AI Council CI #47895864336: SUCCESS, 1,278 passed / 3 skipped, Production Core Gate PASS, frozen Provider and HOTFIX164.30 identity PASS, ZIP round-trip PASS, candidate archive SHA-256 a3536740eb313a1a18ddfb8613c10461e35512cf770d8a62b95cde5ee469c903. Artifact #16095240248 digest sha256:501ef578e7e50afeb70aff59916365bcbdbcd5605d7b815ef948d17b4da8d5b8.
- Exact merge-SHA HOTFIX164.15 #47895864298, HOTFIX164.16 #47895864286, HOTFIX164.17 #47895864339, Voice browser #47895864323, and Mobile real-phone viewport #47895864359 all SUCCESS. HOTFIX164.15's optional post-closure publication job was SKIPPED by the existing evidence gate; no release publication was done.
- Exact Production Controlled Account read-only #47895864278: workflow SUCCESS, internal report PARTIAL_UNVERIFIED. Artifact #16093253165 digest sha256:fce106a2a10d1ae8c254d61d40fd591c12fb173ddcfa89103ff1fda44568fe2; embedded report SHA-256 2c005497175591d0d5706911e525f5bdf3beaf564bb9c3f63bf8194783f40440. This workflow did not change account/Worker/billing/secret settings.

## 2. Gemini zero-cost binding now enforced in Production

PR #188 changes Gemini dispatch from the older flag-plus-key compatibility path to a stronger exact binding. Dispatch now requires all of these settings to match the current configuration:

1. GEMINI_API_ZERO_COST_CONFIRMED=true.
2. Existing active GEMINI_API_KEY or GOOGLE_API_KEY.
3. GEMINI_PROJECT_ID equals GEMINI_API_ZERO_COST_CONFIRMED_PROJECT_ID.
4. GEMINI_API_ZERO_COST_CONFIRMED_KEY_SHA256 exactly matches SHA-256 of the active configured key.
5. GEMINI_API_ZERO_COST_CONFIRMED_BILLING_TIER=FREE.
6. GEMINI_API_ZERO_COST_CONFIRMED_KEY_TYPE=AUTH.

A missing, partial or mismatched field fails closed. The app does not read Google's billing account or AI Studio project state. FREE and AUTH are owner attestations which must be checked against the exact project in AI Studio; they are not independent billing evidence. No key was created, printed, read out by the assistant, rotated or changed.

The eligible model allowlist is now narrowed to:
- gemini-3.6-flash
- gemini-3.5-flash-lite
- gemini-3.1-flash-lite

The suggested first smoke-test candidate is exactly gemini-3.1-flash-lite, configured alone to prevent intra-Gemini candidate fallback during that run. The app requires Google's returned modelVersion to match the requested model/revision; absence or mismatch is terminal. It captures Google responseId and allowlisted usage token metadata and stores those fields with the canonical assistant Message. UI labels provider-returned identity separately from requested/executed identity.

## 3. What is proved, and what is not

Proved by code and CI: provider/model response identity is fail-closed; selected-seat dispatch remains explicit; no unselected seat is automatically called; real provider response metadata has a canonical Message persistence path; the request/round canonical lifecycle remains covered by existing tests.

A follow-up regression test, commit 5cf55300cc21ff6271aab288c947b7145c26397d, was pushed to the feature branch after PR #188 had already merged. Its push AI Council CI #47895922988 succeeded. It asserts that with Gemini selected alone and a terminal Gemini identity failure, call_seat is invoked only for Gemini and all other seats remain NOT_SELECTED / DISPATCH_SUPPRESSED. This test-only commit is NOT part of Production merge SHA 3e1ac52... and is not represented as deployed.

Not yet proved: no live Gemini inference/provider response has been sent after PR #188. No fresh current-SHA owner Runtime diagnostic or fresh current-SHA preflight has been supplied after this merge. The old Runtime diagnostic/PID 294 belongs only to previous Production SHA 1e055663... and must not be reused.

Shared Context Bridge: the current strict live Bridge path is designed around a distinct DeepSeek source seat followed by Gemini target seat. DeepSeek remains blocked by the permanent-free provider policy. A one-seat Gemini-only smoke test therefore cannot prove the live two-provider Bridge. The Bridge must remain unclaimed as live PASS until there is a second independent provider with verified zero-cost entitlement and a supported source/target contract. Cloudflare Workers AI is not enabled.

## 4. Exact first live Gemini test contract — not yet dispatched

Proceed only after the owner verifies the exact AI Studio project:
- Project ID copied from the AI Studio Projects page.
- Billing Tier explicitly displays Free; project is not linked to a paid Cloud Billing account or paid tier.
- API Keys page confirms the existing key belongs to that exact project and has Key Type Auth.
- Configure the new project/key/tier/type attestation fields in Streamlit Secrets without changing or sharing the existing key. Calculate the SHA-256 fingerprint locally/offline or via a safe owner-controlled display; never send the key to ChatGPT or place it in a GitHub file.

Then refresh the app's local preflight on the current Production SHA and verify Gemini seat 2 is eligible with exactly one candidate gemini-3.1-flash-lite, selected-provider set only to Gemini, one round, no Bridge test, and no attachment. A generic, non-sensitive prompt such as “Reply with exactly GEMINI_OK and nothing else.” is suitable.

The real request must be submitted by the owner in the hosted application. On success, verify Google modelVersion, responseId, usage metadata, Message→Request→Round references, and the owner-scoped Supabase save/readback. On a missing/mismatched identity or provider error, the seat must stop; no other provider is selected or called. Do not create/delete canary rows.

## 5. Independent-provider and Cloudflare gate

Cloudflare Workers AI stays disabled. The latest exact-SHA Controlled Account report remains PARTIAL_UNVERIFIED. The prior usage_model=standard value is a Worker usage-mode risk signal, not a verified account-plan result; the latest read-only report does not independently prove the account is Free or total spend is zero. No Worker deployment, billing, plan, token scope or account setting was changed.

No second independent provider is currently approved under the no-paid-call policy. Do not re-enable DeepSeek, ChatGPT, Claude, Grok or Kimi by changing the free-only guard. Once a second independent provider's free entitlement is supported by current evidence, choose a Bridge source/target contract and test actual source/target identity, transaction barrier/read, and no-fallback behavior.

## 6. Privacy and zero-cost constraints

Google's official pricing page lists standard input and output for gemini-3.1-flash-lite as Free of charge under Free Tier, but Free Tier usage may be used to improve Google products. This model-level price row does not prove this owner's project is on Free Tier. No customer data, business-confidential information, secrets or private documents belong in the first live prompt.

Strict $0 remains in force. No actual provider call, billing probe, account-setting write, secret operation, Worker change or Supabase/Auth/RLS mutation was performed by this acceptance work.

## Final disposition

- Owner decision: PUBLIC BETA — GO (unchanged).
- G9: CLOSED — PASS WITH RECORDED RESIDUALS (unchanged).
- Production PR #188: MERGED at 3e1ac52f1bc0467e8c20abe9bc8009bfa489be45; exact post-merge checks listed above pass.
- Gemini local dispatch: requires new project/key binding; actual live inference NOT YET RUN.
- Hosted Runtime exact SHA after PR #188: NOT YET OWNER-ATTESTED.
- Cloudflare Free/$0 and account-wide no-charge evidence: NOT INDEPENDENTLY VERIFIED.
- Live two-provider Bridge: DEFERRED until a second provider is independently approved as zero-cost.

Next required owner-side evidence is one fresh Sidebar Runtime diagnostic for Production SHA 3e1ac52f1bc0467e8c20abe9bc8009bfa489be45, plus a fresh local preflight snapshot after the AI Studio/Secrets binding has been verified. No chat prompt should be sent until that binding is complete.