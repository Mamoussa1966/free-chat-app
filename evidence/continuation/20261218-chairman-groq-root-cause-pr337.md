# AI Council — Chairman / Groq root-cause review and PR #337 production correction

Date: 2026-12-18
Production branch: `gitops-v0.4-final`
Previous Production HEAD: `d8c9502a829bbd3a95986b288db68e98cf9512d6`
Merged Production HEAD: `86476c2aca552cbecb49a828e1ff558a4b49bfc2`

## Executive disposition

The observed inverse pattern is not a deterministic Gemini↔Chairman dependency. Reviewed records contain counterexamples in both directions:
- Request `64b0cd6e8bf54c748216d1e45f985ab6`: Gemini's final result was unsuccessful after its cascade, while Groq Chairman generation completed.
- Request `0b89edc9f398465aa646f8ac6311875d`: Gemini returned SUCCESS and Groq Chairman generation also completed, although the v3 semantic result was not accepted because comparison/quality evidence was incomplete.
- Request `6c70cd70dd7940b6b48f7a5b103a9e03`: Gemini and Cloudflare both returned SUCCESS while Groq Chairman failed with `INVALID_REQUEST`.

Participant success/failure therefore does not, by itself, determine Chairman success/failure. The last request reached the Chairman API path and was rejected there; it was not the earlier Groq starvation/NO_RESPONSE condition.

## Historical merged-PR review

The relevant merged sequence was checked against Issue #79 and exact Production source:
1. **PR #317** established Groq Cloud as a distinct fail-closed Free-tier seat, pinned to `openai/gpt-oss-20b` and the official Groq Chat Completions route, with no paid tier/model/fallback.
2. **PRs #319/#323** introduced and corrected safe provider-attempt telemetry projection and visibility for ordinary provider seats.
3. **PR #324** corrected Cloudflare GLM-4.7 empty-output handling and added safe failure-code/transport/HTTP diagnostics. PR #325's deprecated `max_tokens` variant was closed unmerged and superseded.
4. **PR #326** fixed a non-idempotent receipt sanitizer: the first UI projection dropped the receipt schema marker and a second projection rejected it. This is a separate confirmed cross-layer projection defect in the same diagnostics/handoff area.
5. **PR #327** introduced opt-in Chairman synthesis.
6. **PR #328** restored ordinary Cloudflare→Gemini context after a legacy Bridge-isolation projection had stripped prior output from normal Gemini requests.
7. **PR #329** introduced strict Groq JSON Schema output for Chairman.
8. **PR #330** gave Chairman a fresh bounded 45-second execution window so an exhausted participant/request deadline could not starve final synthesis.
9. **PR #332** isolated Bridge control-plane prompt instructions from ordinary inference; Bridge-only directives had previously leaked into normal provider prompts.
10. **PR #333** fixed the earlier Groq ordinary-seat starvation defect. `_provider_execution_deadline()` previously exempted Cloudflare and Gemini, but not Groq; after a long Gemini cascade, ordinary Groq could inherit an expired whole-request deadline before its first attempt. Groq now receives its own bounded seat budget and `NO_RESPONSE` is preserved as a distinct public classification.
11. **PR #334** decoupled Chairman engine selection from ordinary participant-seat selection, allowing Groq to remain Chairman-only.
12. **PR #335** fixed Gemini execution-identity classification projection.
13. **PR #336** advanced Chairman to v3: exact source excerpts, complete per-source comparison coverage, `NOT_ADDRESSED`, and one source-quality assessment per participant.

At the previous Production SHA, both timeout fixes were still present: Groq's ordinary seat had an independent bounded budget, and Chairman had a fresh 45-second deadline plus matching per-call timeout. The current `INVALID_REQUEST` is not the old starvation failure.

## Current live Request

Owner-supplied evidence for Request `6c70cd70dd7940b6b48f7a5b103a9e03`, Round 1:
- Gemini seat 2: SUCCESS on `gemini-3.5-flash-lite` after earlier cascade attempts; HTTP 200, substantive answer, usage 1,683 input / 1,891 output / 3,574 total tokens.
- Cloudflare Workers AI seat 9: SUCCESS on `@cf/zai-org/glm-4.7-flash`, HTTP 200, but its visible response contains incoherent technical strings and is truncated before completing the requested axes.
- Groq ordinary participant: `NOT_EXECUTED`, expected because Groq was configured as Chairman-only.
- Groq Chairman `openai/gpt-oss-20b`: `FAILED` / `INVALID_REQUEST`; no structured synthesis was produced.

The optional Cloudflare→Gemini handoff was active; its receipt confirms source output was available, present in target payload, prepared payload verified, and target HTTP 200. This means the transfer itself was not a failed-transport event. Chairman also receives the successful same-Request participant responses independently from that optional Bridge path.

### Ruled out / unresolved

- **Ruled out as the present cause:** the historical shared-deadline starvation fixed in #330/#333. Current Chairman uses its own bounded call and Groq's ordinary seat no longer inherits the Gemini cascade deadline.
- **No static schema defect found:** the v3 JSON Schema was parsed and recursively checked. All object properties are required, each object has `additionalProperties: false`, and no unsupported schema keyword was found. Current Groq docs list `openai/gpt-oss-20b` as supporting strict JSON Schema, `reasoning_effort=low`, and `max_completion_tokens`. A previous same-release Chairman request also completed generation using the v3 route. This argues against universal static incompatibility, but does not exclude an input-specific rejection.
- **Historical provider reason is not recoverable:** the captured Chairman UI did not include Groq HTTP status or safe machine fields (`error.code`, `error.type`, `error.param`). `providers.call_seat()` already returned safe attempt telemetry, but `_run_council_chairman()` discarded it on failure. Therefore the exact reason for Request `6c70...` cannot be reconstructed. It would be unsupported to claim the old rejection was definitely a schema, context-size, token-limit, or other specific error.

## Confirmed integration defect and PR #337 correction

**Confirmed defect:** the shared adapter returned safe per-attempt metadata, but the distinct Chairman wrapper kept only `FAILED` and a broad classification such as `INVALID_REQUEST`. It bypassed the diagnostics added in #319/#323/#324 and erased the evidence needed to distinguish HTTP rejection from transport failure, timeout, or model/configuration failure.

**PR #337**, merged to Production, makes a bounded safe projection of the one Chairman attempt:
- selected model, HTTP status, transport state, normalized classification, allowlisted failure code, bounded elapsed time, and retryability;
- only `error.code`, `error.type`, and `error.param`, when each passes a restrictive character/length allowlist;
- visible safe fields below the Chairman failure state.

It never exposes/persists the provider error message/body, request prompt, authorization headers, raw request payload, credential, or environment values. The one-call Groq route, one approved model, zero retries, zero fallback, Free-tier gate and 45-second bound are unchanged.

Regression `test_chairman_failed_call_preserves_only_safe_provider_rejection_diagnostics` simulates an HTTP-400 rejection and verifies the safe fields survive while the raw provider message and test credential do not.

- PR: https://github.com/Mamoussa1966/free-chat-app/pull/337
- Exact tested PR head: `10e61629efbfb870fbba778d0582f396a067effa`
- Squash merge / Production SHA: `86476c2aca552cbecb49a828e1ff558a4b49bfc2`
- Production comparison: 1 ahead / 0 behind; only `main.py` and `tests/test_council_chairman.py` changed.

## Verification

### PR #337 head
- AI Council CI: SUCCESS — 1,427 passed / 3 skipped / 0 failed.
- Mobile UI: SUCCESS — real phone viewport and Auth/restore/account switching.
- Supabase RLS: SUCCESS — isolated local stack, migrations, RLS tests and shutdown.
- Voice: SUCCESS.
- Runtime check on the PR event: deployed-SHA step SKIPPED by its push-only condition; not treated as runtime proof.

### Post-merge Production SHA `86476c2...`
- AI Council CI #50295144188: SUCCESS — 1,427 passed / 3 skipped; Production Core, frozen provider identity, ZIP integrity and SHA-256 sidecar passed. Artifact digest: `0a74057e6b5159ade44b741d43a789be49cc40e7f6a02ed74e3a01a621051266`.
- HOTFIX164.15 #50295144363: SUCCESS — 1,427 passed / 3 skipped; separate publication subjob SKIPPED by its normal condition; no publication is claimed.
- HOTFIX164.16 #50295144271: SUCCESS — 1,427 passed / 3 skipped.
- HOTFIX164.17 #50295144301: SUCCESS — 1,427 passed / 3 skipped.
- Mobile UI #50295144349: SUCCESS — real Council phone viewport; Auth subjob SKIPPED by configured condition.
- Voice #50295144108: SUCCESS.
- Live Runtime Identity #50295144250: deployed Streamlit SHA/source-bundle verification was still IN_PROGRESS at the evidence cutoff and is not claimed as PASS.

## Final conclusion

The root cause proven and corrected from the existing records is a **Chairman failure-diagnostics integration gap**: safe Groq rejection metadata existed below the Chairman layer but was discarded at the Chairman result boundary. PR #337 closes that defect and is merged/tested in Production.

The deeper provider-side reason for the historical `INVALID_REQUEST` remains **unidentifiable from the saved Request** because the needed machine metadata was not retained. The deployed correction makes the next naturally occurring Chairman rejection diagnosable without raw logs or secret exposure. No additional live provider request was sent during this investigation.

Strict $0 preserved. No paid provider/model, paid fallback, provider/account setting, secret, credential, billing, permission, Cloudflare resource, Supabase Production data, Auth/RLS, or Android setting was changed. G9 remains CLOSED — PASS WITH RECORDED RESIDUALS; owner PUBLIC BETA — GO.