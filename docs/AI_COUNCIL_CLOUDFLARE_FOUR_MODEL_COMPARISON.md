# Cloudflare Workers AI — four-model comparison diagnostic

## Purpose and order

This is an optional, isolated comparison tool. It sends the same owner-entered prompt, unchanged, to these Cloudflare-hosted models in this exact order:

1. Gemma 4 — `@cf/google/gemma-4-26b-a4b-it`
2. GPT-OSS 120B — `@cf/openai/gpt-oss-120b`
3. Qwen 3.8 27B — `@cf/qwen/qwen3.8-27b`
4. IBM Granite 4.0 H-Micro — `@cf/ibm-granite/granite-4.0-h-micro`

## Lifecycle isolation

- The comparison helper calls the reserved Cloudflare provider adapter directly, one selected model at a time.
- It does not create or update a Message, Request, Round, Bridge, saved conversation, Chairman call, participant call, or Independent Auditor job.
- It does not modify the normal Cloudflare Council seat, which remains allowlisted to `@cf/zai-org/glm-4.7-flash` and continues to expose at most one dispatch candidate.
- It is not a fallback chain. Every row is a separately selected comparison candidate; no candidate is substituted for another.
- If a specific model is reported unavailable, the diagnostic proceeds to the next explicitly listed model. Any other failure (including quota/rate limits, billing/paid-plan indication, authentication, timeout, network, or busy/capacity failure) stops the sequence; remaining rows are recorded as `NOT_EXECUTED`.

## Zero-cost and resource bounds

- The path requires the existing account-bound owner attestation `CLOUDFLARE_WORKERS_FREE_PLAN_CONFIRMED=true`, a valid 32-hex account ID, and an exact matching `CLOUDFLARE_WORKERS_FREE_CONFIRMED_ACCOUNT_ID`.
- It uses only the official Cloudflare Workers AI endpoint; no other provider, local engine, paid API, paid fallback, billing configuration, or account setting is accessed or changed.
- User prompt cap: 4,000 characters. No attachments are sent.
- Each model call has a 60-second timeout, a maximum completion limit of 384 tokens, and Cloudflare `rejectIfBusy=true`. The transport adapter is invoked with zero retries.
- The shared Workers AI Free daily allocation is 10,000 Neurons for the account, not 10,000 per model. The tool does not try to bypass the provider-enforced Free quota. A quota/capacity/auth/billing failure stops further comparison calls.
- This source-level owner attestation is not an independent live Cloudflare dashboard/billing read. The comparison remains unavailable unless the app's existing account-bound Free confirmation is present.

## Result record

Each row retains model identity, status/classification, unmodified response text, latency, and provider token usage metadata when Cloudflare supplies it. Missing usage is left empty; it is never estimated and never described as exact Neurons usage.
