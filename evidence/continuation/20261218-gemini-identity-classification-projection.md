# AI Council — Gemini execution-identity classification projection correction

**Date:** 2026-12-18 (Asia/Riyadh)  
**Disposition:** PR implementation and exact-head CI PASS; PR remains OPEN / UNMERGED; Production unchanged.

## Authoritative context

- Repository: `Mamoussa1966/free-chat-app`.
- Production branch: `gitops-v0.4-final`.
- Production HEAD at review and after CI: `4df9c15c6613a556912eb64293947f2b6565b309`.
- Authoritative baseline was read from evidence branch `evidence/acceptance/20261217-pr327-chairman-production-acceptance`, commit `aeefd82f69928a22af5211516b820e14e9c06a9a`.
- Latest Issue #79 checkpoint before this work: comment `7821996009` (PR #334 Chairman engine/participant decoupling).
- Frozen provider identity remains `V22.1-HOTFIX123.2-SINGLE-REQUEST-DETERMINISM-LIVE-CASCADE`; HOTFIX123 release identity and V26.3 / HOTFIX145 contracts remain unchanged.

## Owner-supplied live Request evidence reviewed

Request `64b0cd6e8bf54c748216d1e45f985ab6`, Round 1:

- Cloudflare Workers AI: `SUCCESS`, HTTP 200, 17.744 seconds; substantive response present.
- Groq Cloud (`openai/gpt-oss-20b`): `SUCCESS`, HTTP 200, 1.511 seconds; its Cloudflare → Groq prepared-body handoff receipt was `PASS`.
- Gemini: first model attempt `NO_RESPONSE` after 25.053 seconds; second model attempt returned HTTP 200 after 14.319 seconds but was displayed as `UNKNOWN`.
- Chairman: synthesis result `COMPLETED` using `GROQ_STRICT_JSON_SCHEMA`.

This live record proves the successful Cloudflare and Groq executions and Groq's recorded handoff. It does **not** prove a successful Gemini output. The supplied safe UI record does not reveal Google's raw response or the exact `modelVersion` field, so the precise provider-side reason for Gemini's failed second attempt remains unverified.

## Source-level diagnosis

Production `providers.py` applies a strict Gemini identity contract. The Gemini adapter rejects a response whose `modelVersion` is missing or does not match the configured model, even when the HTTP transport status is 200. The dedicated internal error `gemini_execution_identity_mismatch` is mapped once to the public category `EXECUTION_IDENTITY_MISMATCH`.

The public result is then projected more than once through the history/telemetry/UI sanitizers. Before this correction, a second call to `_canonical_error_classification("EXECUTION_IDENTITY_MISMATCH")` did not recognize the already-canonical uppercase public value and returned `UNKNOWN`. This explains the diagnostic downgrade where an identity-validation failure passed through a successful HTTP transport but surfaced as `UNKNOWN`; it does not establish whether the historical Google response omitted or mismatched `modelVersion`.

An initial implementation that put the public category into the shared `ERROR_CLASSES` tuple was rejected by exact-head CI: it also changed the separate lowercase internal `execution_identity_mismatch` mapping used by existing DeepSeek/provider paths from `API_ERROR` to `EXECUTION_IDENTITY_MISMATCH`, breaking three legacy assertions. That implementation was corrected before acceptance.

## Accepted code change — PR #335

- PR: https://github.com/Mamoussa1966/free-chat-app/pull/335
- Branch: `fix/gemini-identity-classification-idempotence-20261218`
- Final feature head: `cc997b554eadb24132147e3a2ad04a0dc150bf4f`
- Base Production SHA: `4df9c15c6613a556912eb64293947f2b6565b309`
- Changed files only:
  - `providers.py`
  - `tests/test_provider_runtime.py`
  - `tests/test_hotfix120_3_provider_response_path.py`

The final correction recognizes the exact uppercase canonical public category before normalizing internal classifications. It preserves repeated safe/history/UI projections while leaving the lowercase internal `execution_identity_mismatch` mapping as `API_ERROR`. The strict Gemini `modelVersion` check remains intact; HTTP 200 alone is never accepted as provider success. The identity mismatch remains terminal and cannot fall through to another Gemini model.

## Exact-head verification

GitHub Actions PR CI run `50171540947` on final feature head `cc997b554eadb24132147e3a2ad04a0dc150bf4f`:

- AI Council CI: `SUCCESS`.
- Full regression suite: **1,420 passed / 3 skipped / 0 failed**.
- Frozen provider identity: `PASS`.
- HOTFIX164.30 release identity contract: `PASS`.
- Production Core gate: `PASS`.
- Request lifecycle, Free Cascade #1–#10, actual-model reporting, false-success protection, context/transaction guard, and secret redaction: `PASS`.
- Release candidate build, ZIP integrity, and SHA-256 sidecar verification: `PASS`.
- Workflow artifact: `HOTFIX164.30-automation-foundation-50171540947-1`, artifact ID `17171471735`, size 4,552,435 bytes, SHA-256 `c7fe970df41d5c513643b078ed0482bff4de760c84e0f18ea6e2f02adae15839`.

## Governance and remaining acceptance boundary

- PR #335 is OPEN, mergeable, UNMERGED, and has no submitted reviews at this evidence cutoff.
- Production `gitops-v0.4-final` remains exactly `4df9c15c6613a556912eb64293947f2b6565b309`.
- No Production merge/deployment, Streamlit setting, provider secret, credential, model allowlist, Cloudflare account/Worker/route/traffic, billing, permission, Supabase Production data/Auth/RLS, or Android setting was changed.
- No live Gemini/Groq/Cloudflare provider API request was made during this correction or its CI.
- Strict `$0`, no paid API, no paid fallback, no additional provider retry, and no Local Engine remain enforced.
- G9 remains `CLOSED — PASS WITH RECORDED RESIDUALS`; owner release decision `PUBLIC BETA — GO` is unchanged.

**Next acceptance boundary:** PR #335 requires ordinary review and explicit owner authorization before merge. Only after an authorized merge and hosted app refresh can one owner-initiated live Council request validate Gemini output and the separate Chairman configuration. This PR closes the diagnostic projection defect and its regression tests; it does not claim Gemini live inference success or close the remaining live Chairman acceptance.
