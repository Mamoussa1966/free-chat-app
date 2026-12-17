# AI Council — Groq Free Account Owner Attestation and Live Test Scope

**Recorded:** 2026-12-17 (Asia/Riyadh)  
**Repository:** `Mamoussa1966/free-chat-app`  
**Evidence branch:** `evidence/acceptance/20261216-pr314-runtime-dom-closure`  
**Production branch:** `gitops-v0.4-final`  
**Production SHA inspected:** `c881b31a7d5ea858b2e73988e933d4710eb54f94`

## 1. Owner-confirmed account facts

The owner supplied the current Groq Console Billing → Plans page content from:

`https://console.groq.com/settings/billing/plans`

The displayed account context is Personal / Default Project and the selected plan is **Free — $0 — Current Plan**.

The owner separately and explicitly confirms all of the following:

- No bank card or other payment method has been registered with Groq.
- No bank/payment details have been entered for Groq billing.
- No money has ever been paid to Groq.
- The owner has not upgraded to the paid Developer tier; the Console currently shows Free as the Current Plan.

These are accepted as **OWNER-CONFIRMED facts** for AI Council operations. They must not be re-labelled as unresolved, questioned again, or used to request card details, bank statements, receipts, invoices, or repeated screenshots. Provenance is owner-supplied Console content plus explicit owner attestation; no claim is made that the assistant independently accessed the authenticated Groq account.

Controlling status:

`GROQ_ACCOUNT_FREE = PASS_OWNER_CONFIRMED`  
`GROQ_PAYMENT_METHOD_REGISTERED = NO_OWNER_CONFIRMED`  
`GROQ_PAYMENTS_MADE = NO_OWNER_CONFIRMED`  
`GROQ_PAID_DEVELOPER_TIER = NO_OWNER_CONFIRMED`

## 2. Existing Production integration

- PR #317 is CLOSED / MERGED.
- Protected Production `gitops-v0.4-final` was directly read at `c881b31a7d5ea858b2e73988e933d4710eb54f94`.
- The owner-supplied public runtime identity probe for that exact SHA is recorded as PASS.
- Exact-Production-SHA AI Council CI, HOTFIX164.15, HOTFIX164.16, and HOTFIX164.17 already passed with `1,361 passed / 3 skipped` each; do not repeat those successful runs.
- Groq Cloud is distinct from xAI Grok, uses the official endpoint `https://api.groq.com/openai/v1/chat/completions`, and is allowlisted to exactly `openai/gpt-oss-20b`.
- Groq occupies the conditional seat 8. A quota/rate-limit response is terminal; no second model, paid tier, or cross-provider fallback is permitted.

## 3. Owner-authorized live acceptance target

The owner now authorizes the bounded live acceptance test, strictly within the existing Free plan and `$0` policy:

1. Send exactly one small, non-sensitive test request to Groq Cloud using `openai/gpt-oss-20b`.
2. Use Groq Cloud as the only selected provider for that request; no other provider is selected or invoked.
3. Use a harmless fixed prompt such as `Reply with exactly: GROQ_LIVE_ACCEPTED` and no attachments or private content.
4. Require a genuine Groq response and verify the actual executed model identity.
5. Verify that the canonical lifecycle is durably recorded as `Message → Request → Round`, with the exact request/round identifiers and completed persistence checkpoint.
6. Preserve the current API key and all account configuration. Never place a key in chat, code, GitHub, logs, or reports.
7. On any missing credential/configuration, failed attestation, quota/rate-limit response, timeout, or ambiguous outcome, stop. Do not retry, change models, invoke another provider, upgrade, enable billing, or incur a paid fallback.

## 4. Current execution status at the time of this record

The Production source integration and runtime source identity are accepted. The owner's Free/no-payment account facts are now **PASS — OWNER-CONFIRMED** and are no longer an open evidence request.

A real Groq inference response and its canonical `Message → Request → Round` persistence have **not yet been produced**. The current source requires the already-protected application secret/configuration to contain:

- `GROQ_API_KEY`
- `GROQ_FREE_MODELS` including only `openai/gpt-oss-20b`
- `GROQ_API_ZERO_COST_CONFIRMED=true`
- `GROQ_API_ZERO_COST_CONFIRMED_KEY_SHA256` equal to SHA-256 of the exact active key
- `GROQ_API_ZERO_COST_CONFIRMED_BILLING_TIER=FREE`
- `GROQ_API_ZERO_COST_CONFIRMED_NO_PAID_BILLING=true`

The assistant must not read, request, disclose, or commit the secret value. The key-fingerprint check remains a security binding, not a request to re-prove the owner's account facts. No secret-store write is authorized by this record.

The existing Council composer supports explicit per-message provider selection. The live test must select Groq Cloud alone and submit the fixed prompt above. The assistant's available GitHub connector and public web fetch do not provide authenticated, non-paid control of the owner's Streamlit session or protected secret store; therefore this record does not falsely claim that an app submission or provider API call was performed by the assistant.

## 5. No-change declaration for this attestation transaction

No Groq API request, provider inference, paid operation, account or billing mutation, secret mutation, permission mutation, Production source/configuration change, database write, workflow dispatch/rerun, or CI rerun occurred while recording this attestation. The exact prior successful CI evidence is reused.

This report supersedes only the previous Groq account-plan/payment uncertainty. It does not mark live inference or lifecycle persistence as PASS before those events are observed. It does not reopen or modify any unrelated closed gate.
