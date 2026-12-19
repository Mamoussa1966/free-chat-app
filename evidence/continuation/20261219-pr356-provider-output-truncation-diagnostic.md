# PR #356 — Distinguish provider output truncation from oversized response

Date: 2026-12-19 (Asia/Riyadh)
Repository: `Mamoussa1966/free-chat-app`
Production branch: `gitops-v0.4-final`

## Triggering live Request

Owner-supplied Request `419e37f853c242598e9ab89bb1dafcba`, Round 1, used Gemini and Cloudflare Workers AI as ordinary participants with Groq Cloud available only as Chairman.

- Gemini ultimately returned `SUCCESS` using `gemini-3.5-flash-lite` after cascade outcomes HTTP 429, HTTP 429, HTTP 503, then HTTP 200. These earlier failures were quota/transient outcomes and did not account for the Cloudflare failure.
- Cloudflare Workers AI (`@cf/zai-org/glm-4.7-flash`) received HTTP 200, but the saved result was `API_ERROR` / `response_too_large`; transport was `HTTP_RESPONSE_RECEIVED`, HTTP status 200.
- Groq Chairman was `NOT_EXECUTED`; final synthesis was correctly blocked with `BLOCKED_INSUFFICIENT_COUNCIL_SOURCES` because the source set contained only one successful ordinary participant. This gate was not a defect and was not weakened.
- The old saved record did not retain the exact provider `finish_reason`; therefore it cannot prove retrospectively whether the Cloudflare failure was a token-limit finish or the independent application character cap. Given the long four-scenario prompt and the normal participant output budget default, provider output truncation is the likely cause, but it is not represented as proven historical fact. The effective output budget may be overridden by runtime configuration and no secrets/config values were read.

## Root cause in code

At Production base SHA `dbf3ae5b5ae6c7a95206cdd416e3c7738c45224d`, the provider layer used the same internal failure code `response_too_large` for two different conditions:

1. Provider-reported generation termination at the configured output-token limit (`Gemini MAX_TOKENS`; Cloudflare `length` / `max_tokens`).
2. The application's independent normalized-text safety cap (`MAX_RESPONSE_CHARS = 40,000`).

The safe diagnostic could therefore not distinguish a truncated HTTP-200 generation from an application response that exceeded the character safety cap.

PR #355 did not introduce this provider behavior; its diff was limited to the authenticated Runtime Identity copy report and its tests. PR #356 corrects the diagnostic classification without changing provider request budgets or accepting partial output.

## Correction — PR #356 MERGED

- PR: https://github.com/Mamoussa1966/free-chat-app/pull/356
- Feature head: `461a1e077f201826c1c4b631d981c9e10fc2802d`
- Production merge SHA: `610044488739a1e6b228f98ea9ad8157f146dd83`
- Changed files: `providers.py`, `tests/test_cloudflare_workers_ai_policy.py`, `tests/test_gemini_latency_hardening.py`.
- Provider finish-reason termination now uses the distinct internal/safe diagnostic `provider_output_truncated` while preserving the public `API_ERROR` classification and existing fail-closed result behavior.
- The independent application character cap remains `response_too_large`.
- Regression tests cover Cloudflare and Gemini finish-reason classification and verify that the >40,000-character safety cap retains its distinct classification.

No max-output-token increase, retry, extra model candidate, paid fallback, provider request, API call, credential/secret, billing, permission, Cloudflare, database, or access-control change was made. The strict `$0` policy and existing one-call Cloudflare behavior remain unchanged.

## Verification

Exact PR head `461a1e077f201826c1c4b631d981c9e10fc2802d`:
- AI Council CI run `50454961734`: SUCCESS — **1,473 passed / 3 skipped / 0 failed**, frozen HOTFIX164.30 identity PASS, release ZIP/SHA and round-trip PASS; artifact `17296840361`.
- Public Streamlit shell check in run `50454961709`: SUCCESS.
- PR-context deployed Runtime subjob was SKIPPED by policy and is not deployment evidence.

Exact post-merge Production SHA `610044488739a1e6b228f98ea9ad8157f146dd83`:
- AI Council CI run `50455088921`: SUCCESS — **1,473 passed / 3 skipped / 0 failed**; HOTFIX164.30 release identity PASS; candidate ZIP SHA-256 `cb52a64090b850f9c9724d31cca6df721418b3aca15ede4a7dbd85c2ee54277e`; artifact `17296545999`, uploaded artifact digest `cc22f02a668ce59bf09701a1f4948f9fff9c744eaa00db948a0fe6043072d98a`.
- HOTFIX164.15 run `50455088922`: SUCCESS — 1,473 passed / 3 skipped; publication-after-final-closure subjob skipped by the normal gate.
- HOTFIX164.16 run `50455088965`: SUCCESS — 1,473 passed / 3 skipped; artifact digest `ff094c5d61a19e74eeb2cb3447ea0dd0dd2ddf4607c4cfedb3d60cd22ea5d1e1`.
- HOTFIX164.17 run `50455088931`: SUCCESS — 1,473 passed / 3 skipped; artifact digest `73bfdf9db9324d9cb2a8e0c5aea96997e331d19d0ce9e3f727995dc452f30eff`.
- Production branch direct ref verified equal to merge SHA.
- Post-merge live Runtime Identity run `50455088887` was still IN_PROGRESS at the evidence cutoff, waiting for hosted Streamlit deployment and exact Git HEAD/source-bundle verification. Do not claim Runtime Match until a fresh exact-SHA attestation is obtained.

## Acceptance boundary and next action

Request `419e37f853c242598e9ab89bb1dafcba` remains a failed/partial functional request and is not retroactively promoted. Its Chairman block was correct. Do not repeat it or run another provider request before exact current Runtime Identity is proven.

Once the current Runtime is proven at `610044488739a1e6b228f98ea9ad8157f146dd83`, perform one new bounded live test with Gemini and Cloudflare as ordinary participants, Groq `openai/gpt-oss-20b` Chairman-only, one round, final synthesis ON, Advanced Bridge OFF, and existing Free-only gates. Keep participant answers compact (explicitly bound each scenario's answer length) so the test does not ask for unnecessarily verbose multi-domain essays. Acceptance still requires two successful distinct source IDs, successful Groq Chairman execution, and local parser `READY`; `PARTIAL` remains a non-accepted outcome.

Strict `$0` maintained. No provider inference/API calls by assistant or CI, no paid operations, no secrets/billing/permissions, Cloudflare account/Worker settings, Supabase Production data/Auth/RLS, Android/APK, or Streamlit access/reboot changes.
