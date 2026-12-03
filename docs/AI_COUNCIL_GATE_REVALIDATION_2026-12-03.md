# AI Council — Gate revalidation and launch disposition (2026-12-03)

## Authority and exact refs

- Governing acceptance baseline read from `evidence/acceptance/20261202-1a9af6d-live-gate-review`; baseline commit before this evidence note: `339127258219bd96fed82b960d8456da6c31f543`.
- Latest Issue #79 comment before this note: [#7374774988](https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-7374774988).
- Production branch: `gitops-v0.4-final`.
- Direct Production HEAD: `6765185346f7c27609241e95908baab6ee94ad7a`.
- Exact-Production CI: [run #47083892198](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47083892198), SUCCESS.
- This note is evidence/documentation-only. It does not change Production, application secrets, Supabase Auth, DB/RLS/operator records, Cloudflare settings, permissions, billing or deployment.

## Release decision

**PUBLIC BETA = NO-GO / BLOCKED.** The controlling owner-corrected matrix continues to have only G2, G4 and G9 OPEN. A request to announce GO does not change the factual state of these gates and is not recorded as acceptance of the named residual risks.

G1 (SECURITY INVOKER/private dispatcher), G3 (hosted Auth posture with recorded residuals), G5 (PostgREST/private-schema/RLS isolation), G6 (owner-only review governance waiver), G7 (Streamlit runtime acceptance with process caveat) and G8 (HOTFIX164.30 targeted closure) retain the accepted dispositions in the governing baseline. Do not reopen those gates absent new contrary evidence. G6 is CLOSED under the explicit owner-only waiver; no separate independent reviewer is required by the accepted matrix.

## G2 — HIBP / CAPTCHA: OPEN

### Current Production evidence

- Supabase organization `AI Council` was directly read as `plan=free`, `tier=tier_free`; Production project `ai-council-storage-prod` remains `ACTIVE_HEALTHY`.
- Production Security Advisor currently returns one security warning only: `auth_leaked_password_protection`.
- Production source at HEAD `6765185346f7c27609241e95908baab6ee94ad7a` contains the application-side Pwned Passwords k-anonymity range check before `sign_up` and `update_password`. This is a compensating application check, not Supabase's managed leaked-password setting; the Auth Advisor warning therefore remains.
- The same Production source has no CAPTCHA widget/token handling in its sign-in, sign-up or password-recovery flow, and the Auth requests do not pass a CAPTCHA token.
- Existing hosted Auth evidence records HIBP disabled and CAPTCHA disabled. Signup remains enabled; the 12-character minimum is retained as the recorded owner-accepted Auth posture, not a newly opened gate.

### Free-tier path and unresolved prerequisites

- Supabase's current password-security documentation says managed leaked-password protection is available on Pro and above: https://supabase.com/docs/guides/auth/password-security . Under the $0 policy this hosted feature cannot be enabled without a paid upgrade. The existing app-side Pwned Passwords screening must not be described as equivalent to the hosted setting.
- Supabase's CAPTCHA guide supports Cloudflare Turnstile and requires a real widget Sitekey/Secret, enabling CAPTCHA in Auth > Bot and Abuse Protection, and passing the generated token from the frontend: https://supabase.com/docs/guides/auth/auth-captcha .
- Cloudflare lists Turnstile on its Free plan (up to 20 widgets): https://developers.cloudflare.com/turnstile/plans/ . No genuine Turnstile Sitekey/Secret or live Supabase CAPTCHA configuration proof is available in this session. Test keys, dummy tokens and guessed values are prohibited.
- Do not upgrade Supabase or claim G2 closed. G2 remains OPEN until a real free Turnstile widget is configured, the application safely supplies tokens, and the production configuration is independently verified; the hosted HIBP limitation remains a residual that must stay explicit.

## G4 — owner GitHub identity ↔ Supabase Auth ↔ Worker Admin: OPEN

### Configuration stage PASS

- Protected Production controlled-account run [#47082315063](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47082315063), event `workflow_dispatch`, SUCCESS, ran on `gitops-v0.4-final` at exact source SHA `6765185346f7c27609241e95908baab6ee94ad7a`.
- Sanitized artifact [#15706967508](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47082315063/artifacts/15706967508) confirms:
  - `external_github_enabled=true`
  - `external_github_client_id_configured=true`
  - `security_manual_linking_enabled=true`
  - `identity_linking_config_status=READY_FOR_OWNER_OAUTH`
  - `auth_status=PASS`
- The report proves OAuth provider configuration only. It does not prove identity linking or owner consent.

### Same-user proof remains absent

- Read-only Production aggregate: one enabled Worker Admin operator; zero GitHub identities with provider ID `319539287`; zero exact same-Auth-UUID matches.
- No operator row was changed, no extra operator was enrolled, and no user/Auth identity was created or linked by the assistant.
- PR [#147](https://github.com/Mamoussa1966/free-chat-app/pull/147), head `2a7641f8eb9a5de12b1aee59bf9049244617a9cf`, base exact Production HEAD `6765185346f7c27609241e95908baab6ee94ad7a`, is still OPEN / DRAFT / UNMERGED.
- Exact-head validation for PR #147:
  - AI Council CI [#47088299507](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47088299507): SUCCESS, 1,171 passed / 3 skipped; release ZIP and SHA-256 sidecar passed.
  - Supabase Auth live acceptance [#47088299614](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47088299614): SUCCESS.
  - Auth refresh-token acceptance [#47088299638](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47088299638): SUCCESS.
  - Mobile UI browser smoke [#47088299610](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47088299610): SUCCESS.
  - Supabase RLS database tests [#47088299544](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47088299544): SUCCESS, 50 assertions across two SQL files.
  - Dependabot Python Compatibility was SKIPPED, not PASS.
- PR #147 has no submitted reviews or review threads. No claim of independent review is made. Its implementation is still only on the PR branch and is not in Production.
- The owner must personally complete the interactive GitHub consent in the already-authenticated Supabase Worker Admin session. The assistant must not impersonate the owner or receive cookies, passwords, OAuth codes, API tokens or refresh tokens.
- Only after read-only proof of exactly one GitHub identity `provider='github'`, `provider_id='319539287'`, attached to the same Auth UUID as the existing enabled operator, may a separate versioned fail-closed dispatcher migration be prepared. Do not edit/reapply migration `20261202091508`. No dispatcher migration has been applied.

## G9 — Cloudflare account / billing / Workers AI / Observability: OPEN / PARTIAL

### Active Worker deployment subcheck PASS

- The fresh protected controlled-account report [#47082315063](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47082315063) is bound to the exact current Production SHA `6765185346f7c27609241e95908baab6ee94ad7a`.
- It proves the canary's active source mapping, one serving Worker version, 100% traffic allocation and health HTTP 200 with the expected service/release identity. This is a source/build/traffic subcheck, not proof of account Free plan or zero cost.

### Account billing and usage remain unverified

- Billable Usage returned HTTP 403.
- Billing profile and unpaid-invoice reads returned HTTP 404.
- Subscription and billing-history endpoints returned empty lists. Empty lists do not prove a Free plan, zero charges, or no future liability.
- Workers AI adaptive Analytics returned no rows with explicit status `NO_ROWS_RETURNED_NOT_ZERO_USAGE`; this is not zero usage and not a billable usage meter.
- Cloudflare account Entitlements / plan proof is missing because the required Account Read evidence is not available. Cloudflare documents Billable Usage as available to Pay-as-you-go accounts and requiring Billing Read: https://developers.cloudflare.com/billing/manage/billable-usage/ . The HTTP 403 does not establish which condition caused the denial.
- Therefore Cloudflare plan, account entitlements, invoice/charge state, billable usage and actual Workers AI metering remain UNVERIFIED.

### Observability state and cost boundary

- The exact current Production file `cloudflare/ai-council-cloudflare-canary/wrangler.jsonc` explicitly sets `observability.enabled=false`.
- The live Worker settings GET returned HTTP 200 but did not return the root `observability` object or `observability.enabled`. Record `SOURCE_CONFIG_DISABLED / LIVE_CONTROL_PLANE_FIELD_NOT_RETURNED`; do not claim live account-level Observability is enabled or verified.
- Cloudflare's Observability pricing changed effective 2026-12-01; logs/traces consume account-level ingestion/storage. The Free plan has a bounded included ingestion allowance; additional ingestion is not available on Free: https://developers.cloudflare.com/observability/pricing/ and https://developers.cloudflare.com/workers/platform/pricing/ .
- Keep Observability disabled until the account plan/entitlement and spend controls are verified. Do not deploy a telemetry change that could create an unverified cost.

## Streamlit runtime and Council send-path

- The last genuine app-generated Streamlit attestation remains Issue #79 comment [#7352440387](https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-7352440387): app-observed SHA `1a9af6d76a43a5f4d82411f89fd79432d0a2809e`, with 9/9 source-file hashes matching and source-bundle SHA-256 `8b82c33e061ae216576fa30a61dbed42f24f11523c64adb4ca28722cb9fda916`.
- The only commit from that attested SHA to current Production HEAD `6765185346f7c27609241e95908baab6ee94ad7a` changes only `.github/workflows/controlled-account-acceptance.yml`, `scripts/__init__.py`, `scripts/controlled_account_auth_summary.py` and `tests/test_controlled_account_auth_summary.py`. No application runtime source file changed in that one-commit transition. This preserves the app source bundle continuity from the prior attestation.
- However, no post-merge live Streamlit process read has returned the current process SHA/PID/start time. Retain G7's previously accepted PASS with its process-restart caveat; do not claim that a live process restart or an app-observed SHA of `6765185...` was newly proven.
- Production `main.py` uses an explicitly empty provider selection by default. Only `eligible_provider_keys` are selectable; if none passes the zero-cost/model eligibility guard, the app states no agent is currently eligible and blocks provider dispatch. Save-only mode remains available. This is the deliberate $0 consent gate, not a broken send button. Do not auto-select Gemini or Cloudflare Workers AI while account/model Free eligibility is unverified.

## Non-actions and cost policy

No Production source change, deployment/restart, Supabase Auth/DB/RLS/operator mutation, Cloudflare Worker/traffic/Observability/billing/permission change, secret update, PR merge, provider inference, Workers AI inference, paid tool, browser credit or repeat of an already-successful test occurred during this revalidation.

**Next valid completion order:** (1) real Turnstile plus hosted Auth CAPTCHA config and application token proof (G2); (2) owner-completed OAuth and exact same-Auth-UUID/provider-ID proof, then isolated fail-closed dispatcher proof (G4); (3) Account Read/Billing Read evidence for Cloudflare plan/billing/Workers AI and live Observability fields (G9). Until all three gates are proven or explicitly dispositioned under the governing acceptance policy, Public Beta remains NO-GO.
