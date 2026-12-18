# AI Council — PR #338 Groq error-envelope diagnostic correction

Date: 2026-12-18 (Asia/Riyadh)
Repository: `Mamoussa1966/free-chat-app`

## Disposition

**PR #338 MERGED / exact Production HEAD verified / post-merge CI and ancillary checks PASS / hosted Runtime Identity IN_PROGRESS at evidence cutoff / Chairman v3 functional acceptance remains NOT ACCEPTED pending one owner-initiated live request.**

## Production identity

- Branch `gitops-v0.4-final`; new Production HEAD `fbedeb5e3a8d3017684394dc9ce7abd2ef125428`.
- Previous HEAD `86476c2aca552cbecb49a828e1ff558a4b49bfc2`.
- [PR #338](https://github.com/Mamoussa1966/free-chat-app/pull/338) CLOSED / MERGED by Squash; tested head `5bd51cfb82c63cd681a8841630cbaea8c5d763cc`.
- Compare: 1 commit ahead / 0 behind; four files changed: `providers.py`, `main.py`, `tests/test_chairman_provider_error_diagnostics.py`, and `docs/AI_COUNCIL_CHAIRMAN_V3_LIVE_ACCEPTANCE_PROMPT.md`.

## Root cause and fix

`providers.py` truncated sanitized HTTP error text at `MAX_ERROR_CHARS=700` before the Chairman projection attempted to parse the JSON envelope. A long Groq `error.message` could push `error.code/type/param` and closing braces past the truncation boundary. PR #337 restored telemetry but its short mock did not cover this case.

PR #338 extracts bounded identifier-like `error.code/type/param` from the structured HTTP JSON at the transport boundary **before** prose truncation. Only those allowlisted values pass through `ProviderError`, attempt diagnostics, telemetry and Chairman projection; token/secret-shaped values are rejected. Raw messages/bodies, prompts, payloads, headers and credentials are not projected. Three focused regression tests cover long-body extraction, telemetry propagation and Chairman projection.

The old HTTP 400 remains `INVALID_REQUEST`; its exact error code is not recoverable historically. The repair does not relabel the old Request. The existing Chairman contract is unchanged: Groq Cloud / `openai/gpt-oss-20b` only, one invocation, no retry/fallback, strict JSON Schema, Free gate and execution bound. A participant-only acceptance prompt was added; Chairman rules remain app-owned, Gemini + Cloudflare participate, Groq chairs, one round, Bridge OFF, strict $0.

## Verification

- PR AI Council CI #50306015317: **SUCCESS — 1,430 passed / 3 skipped / 0 failed**; ZIP/SHA verification PASS. Artifact `17230559231`; digest `0d57df5b5d6674c6470dedc2c1bf6c904b7f81a667e83950648693dd7401c54`.
- Production AI Council CI #50306422408: **SUCCESS — 1,430 passed / 3 skipped / 0 failed**; Production Core PASS; ZIP round-trip/SHA sidecar PASS. Candidate SHA-256 `6f334fc2a2695cdf0a513e686cb9b02e56332376d6812814579e141745e2a67f`; artifact `17231030903`.
- HOTFIX164.15 #50306422138, HOTFIX164.16 #50306422087, HOTFIX164.17 #50306422117: SUCCESS, each 1,430 passed / 3 skipped; core/version/scope gates PASS. HOTFIX164.15 publication subjob SKIPPED; no publication claimed.
- Voice #50306422185: SUCCESS, 2 passed. Mobile #50306422283: SUCCESS, 2 passed; Auth/restore conditional job SKIPPED.
- Isolated local Supabase RLS #50306015279: SUCCESS, 53 SQL tests; no Production mutation.

## Hosted Runtime Identity — pending

[Post-merge Runtime Identity workflow #50306422146](https://github.com/Mamoussa1966/free-chat-app/actions/runs/50306422146) was `IN_PROGRESS` at this evidence cutoff. Its read-only job was waiting for the public Streamlit runtime probe to attest the exact Production SHA and complete source bundle. No PASS/FAIL was emitted. It uses public `/healthz`, anonymous `?runtime_probe=1`, and read-only GitHub reads; no login, chats, Request/Round creation, prompt send or provider call. Bounded wait is 540 seconds. This is the automatic new-push check, not a manual retry.

Until completion, deployed Streamlit SHA/source bundle is **NOT PROVEN**. This does not establish that the app is down. Do not rerun the probe, change access policy, restart Production or change secrets. If it finishes without exact match, request an authenticated in-app Runtime Identity for `fbedeb5e3a8d3017684394dc9ce7abd2ef125428`.

## Chairman v3 acceptance boundary

Owner Request `4adc6c3d1fca4e9f84fa9f0aec5dc3c1` remains **NOT ACCEPTED**: Gemini and Cloudflare SUCCESS in the same Request/Round, Groq Chairman `HTTP 400 / INVALID_REQUEST` with one invocation. `council-synthesis/v23 = READY` does not override `chairman.status = FAILED`; exact error fields are unavailable historically. Participant text also included Chairman-only instructions and optional Cloudflare→Gemini Bridge was enabled.

After Runtime Identity is proven, exactly one owner-initiated controlled Request remains: Gemini + Cloudflare participants; Groq `openai/gpt-oss-20b` Chairman only; one round; Bridge OFF; validated Gemini `modelVersion`; both participants SUCCESS; single Chairman call from both same-Request/final-Round sources; parser `READY`, source-complete rows, verbatim quotes, one quality assessment per source. V23 READY alone is insufficient. Retain only Request ID and safe diagnostics.

## Governance

Strict `$0` remains. No live provider inference by the assistant, paid fallback/credit, billing/secret/permission change, Cloudflare resource change, Supabase Production mutation or Android change occurred. G9 remains `CLOSED — PASS WITH RECORDED RESIDUALS`; owner `PUBLIC BETA — GO` unchanged.

Evidence-only report; no additional Production mutation.
