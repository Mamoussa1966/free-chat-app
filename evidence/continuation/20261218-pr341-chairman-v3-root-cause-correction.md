# AI Council — 48-hour integration root-cause review and PR #341 correction

Date: 2026-12-18 (AST, UTC+03)
Repository: `Mamoussa1966/free-chat-app`
Production branch: `gitops-v0.4-final`

## Executive disposition

PR #341 was squash-merged to Production. Merge SHA: `ac7f81e6df3159f67c8a8899fff0b5fa403f3d88`. Direct branch read after merge confirmed that exact HEAD. Production CI and all post-merge regression/closure workflows inspected for this SHA passed. The latest live Runtime Identity check is still in progress at this evidence cutoff; the running hosted Streamlit process has not yet been proven to match the new SHA. No new live provider inference was made by the assistant, PR, or CI. The owner's failed Request `c5993d1a11b04dcda30d9b0ba7d5c9f0` remains historical and is not rewritten.

## 48-hour PR inventory

The reviewed window was 2026-12-16 14:49 UTC through 2026-12-18 14:49 UTC. Twenty-four PRs (#317–#340) were created in the repository during that window; 21 were merged and three were closed without merge. All 24 review-submission lists were empty; no submitted PR reviews were recorded.

| PR | Change | Disposition |
|---|---|---|
| #317 | Add Groq Cloud Free-gated seat | Merged |
| #318 | Remove Cloudflare Workers AI release hold | Merged |
| #319 | Expose safe provider-attempt diagnostics | Merged |
| #320 | Duplicate shared-context handoff proposal | Closed, unmerged; superseded by #321 |
| #321 | Attest normal provider shared-context handoff | Merged |
| #322 | Require complete context snapshot for handoff proof | Merged |
| #323 | Expose provider and handoff diagnostics in UI | Merged |
| #324 | Prevent empty Cloudflare completions and expose transport cause | Merged |
| #325 | Change Cloudflare completion-token payload field | Closed, unmerged; deprecated `max_tokens` proposal was not shipped |
| #326 | Preserve handoff receipts through UI projection | Merged |
| #327 | Introduce opt-in Chairman v1 | Merged |
| #328 | Restore ordinary shared-context delivery to Gemini | Merged |
| #329 | Introduce strict JSON Schema Chairman v2 on Groq | Merged |
| #330 | Add bounded Chairman execution and telemetry/Phase 6 corrections | Merged |
| #331 | Duplicate Bridge prompt isolation proposal | Closed, unmerged; superseded by #332 |
| #332 | Isolate Bridge protocol prompts from ordinary provider prompts | Merged |
| #333 | Give Groq an independent seat deadline | Merged |
| #334 | Decouple Chairman engine from ordinary participant seats | Merged |
| #335 | Preserve Gemini execution identity across projections | Merged |
| #336 | Upgrade Chairman v2 to v3 with source quotes, comparison matrix and source-quality rows | Merged |
| #337 | Preserve safe Chairman provider-error diagnostics | Merged |
| #338 | Extract Groq error identifiers before truncation | Merged |
| #339 | Set a bounded 90-second Cloudflare single-attempt timeout | Merged |
| #340 | Detect participant token-limit truncation | Merged |

## Historical fixes that were not to be reintroduced

PR #332 already fixed a separate, previously confirmed defect: the Bridge control-plane contract and `NO_TEST_ACTION` instruction had been appended to ordinary provider prompts. That defect contaminated ordinary requests and was closed by #332 with regression tests proving the ordinary Gemini/Cloudflare/Groq prompt path contains no Bridge control-plane instruction. PR #341 does not revert that fix.

PR #328 restored ordinary peer-output sharing into Gemini's context; that behavior was deliberately retained for normal Council requests and had owner-attested live handoff evidence in Request `c5f1025ed93b485bad9d31aafce933a4`. It was not itself incorrect for ordinary multi-seat conversation.

## Confirmed integration conflict

PR #336's Chairman v3 contract assumes participant responses can be compared as independent sources. PR #328, however, makes earlier provider output available to later seats in the ordinary shared-context path. In Request `c5993d1a11b04dcda30d9b0ba7d5c9f0`, the UI's Cloudflare→Gemini receipt explicitly proved that Cloudflare output was present in Gemini's prepared target payload and that the target payload was verified and returned HTTP 200. Consequently, two successful distinct seats in that Request did not represent two fully independent analyses. Seat identity alone was insufficient provenance.

A second, separate weakness was in the Chairman's strict Groq wire contract. PR #329 introduced a strict JSON Schema v2. PR #336 expanded it into nested evidence-quote objects, nested participant arrays for each comparison row, and per-source quality structures. The local parser and mocked tests validated the application-side contract, but they did not prove that the provider accepted and generated against the full input-specific v3 schema. The live Request received two successful participant responses and then Groq Chairman returned HTTP 400 with `invalid_request_error` / `json_validate_failed`. Because the then-current diagnostics did not safely retain failed-generation metadata, the exact provider-internal reason for this particular rejection cannot be reconstructed. The code evidence supports the v3 strict-generation path as the fault boundary, but it does not justify claiming that the provider error has already been conclusively reproduced or that a particular nested keyword was the exact trigger.

PRs #337 and #338 had already fixed loss of safe Chairman error diagnostics and truncation of `error.code/type/param`. They did not yet retain a privacy-safe discriminator for Groq's failed-generation sample. PR #341 adds only presence, bounded character count, SHA-256 digest and validated request ID; it never stores or displays the raw sample.

## PR #341 correction merged

PR: https://github.com/Mamoussa1966/free-chat-app/pull/341
Merge SHA: `ac7f81e6df3159f67c8a8899fff0b5fa403f3d88`

1. **Chairman-only source isolation.** For a Chairman-enabled Request, both historical assistant outputs and current-round peer outputs are excluded from participant context. User conversation context remains. Normal Council requests without Chairman preserve their prior shared-context behavior. The Request/result records carry `ISOLATED_PEER_OUTPUTS`; Chairman fails closed if that provenance is absent.
2. **Shallower strict Groq wire schema.** The persisted application contract stays `ai-council-chairman/v3`. A source-count-specific flat JSON Schema is generated for 2–8 source slots and locally checked before the Groq call. The flat response is normalized back into the existing v3 representation, where the parser continues validating application-issued source IDs, exact source excerpts, complete comparison coverage and one quality assessment per source. Strict mode, all-required fields, `additionalProperties:false`, approved `openai/gpt-oss-20b` model, one call, no retry, no provider fallback and the existing Free gate are preserved.
3. **Conventional text content for Chairman calls.** Groq strict Chairman requests send a single text string in `messages[0].content`; the normal provider adapter and normal multi-seat path remain unchanged.
4. **Safe rejection fingerprint.** Groq strict-schema failures preserve allowlisted error code/type/param, request ID, failed-generation presence/length/digest only. Raw failed-generation text and provider prose are not placed in the exception text or projected UI diagnostics.

## Exact verification

PR-head final CI and related checks on feature head `329b101cebc93b42ca5277f76a03c8a7dd904a54`:

- AI Council CI #50325203355: SUCCESS; 1,446 passed / 3 skipped / 0 failed; Production Core PASS; release ZIP and SHA-256 sidecar verified.
- Candidate ZIP SHA-256: `7001545d53a275bbc71a978226882255a3492e921c67691bae487e653b25cb83`.
- Artifact #17238827368 (`HOTFIX164.30-automation-foundation-50325203355-1`): 4,568,933 bytes; uploaded artifact digest `037e2d2a0216d23cf890771e3172d66badab7c7ef1170363bc7b1c37e24390c8`.
- Mobile viewport/Auth #50325203237: SUCCESS.
- Voice virtual-microphone #50325203326: SUCCESS.
- Supabase RLS/two-account isolation #50325203316: SUCCESS using an isolated local Supabase stack; no Production database mutation.
- PR event Runtime Identity browser-shell check passed, but the deployed-SHA subjob was skipped by its push-only condition; it is not a live Runtime Identity PASS.

Post-merge Production checks on exact SHA `ac7f81e6df3159f67c8a8899fff0b5fa403f3d88`:

- AI Council CI #50325831970: SUCCESS; 1,446 passed / 3 skipped / 0 failed; Production Core PASS; ZIP/SHA sidecar PASS. Post-merge candidate SHA-256: `1183a2dd813f9fd847d19ab7ca932670680ffc769f024bc886a62805c174414a`.
- HOTFIX164.15 #50325832070: SUCCESS; its optional publish subjob was SKIPPED by the workflow condition. No external release publication is claimed.
- HOTFIX164.16 #50325832155: SUCCESS; full regression and ZIP round-trip.
- HOTFIX164.17 #50325832054: SUCCESS; 1,446 passed / 3 skipped, Production Core PASS, ZIP round-trip.
- Mobile #50325832028: SUCCESS.
- Voice #50325832082: SUCCESS.
- Read-only production/workflow status #50326070179: SUCCESS.
- Direct Production branch read matched the merge SHA exactly.

## Remaining acceptance boundary at this report cutoff

The push-triggered read-only live Runtime Identity workflow #50325832071 is still in progress, waiting for the hosted Streamlit runtime Git HEAD and complete source-bundle proof. Until it reports success, the hosted Streamlit process identity for `ac7f81e6df3159f67c8a8899fff0b5fa403f3d88` is NOT PROVEN. This is not evidence that the app is down. The check uses an anonymous browser, reads public-safe runtime identity and health only, and does not log in, read conversations, submit prompts, or call an AI provider. No manual probe retry, app restart, access-policy change, or secret change has been made.

The live Chairman functional gate also remains NOT ACCEPTED until one new owner-initiated Request on the exact deployed Runtime proves, within the same Request/final Round: isolated Gemini and Cloudflare participant SUCCESS; Google `modelVersion` validation; one Groq `openai/gpt-oss-20b` Chairman call; and parser `READY` with full source-complete comparisons, exact-source excerpts, and exactly one quality row per source. Generation `COMPLETED` or `council-synthesis/v23 = READY` alone does not establish Chairman parser READY. No assistant/CI live provider inference was made.

Strict $0 remains. No paid API/fallback, secrets, Cloudflare account settings, Worker routes/traffic, billing, permissions, Supabase Production data/Auth/RLS, Android package, or account configuration was changed. G9 remains CLOSED — PASS WITH RECORDED RESIDUALS; owner PUBLIC BETA — GO unchanged.


---

## Addendum — post-merge anonymous Runtime Identity result

The post-merge read-only Runtime Identity workflow #50325832071 has now completed **FAIL** after 19 anonymous browser attempts with `TimeoutError`. The same run recorded `/healthz` HTTP 200 and status `ok`. Production HEAD before the probe was exactly `ac7f81e6df3159f67c8a8899fff0b5fa403f3d88`, but runtime commit, UI revision, runtime source, complete source bundle, source-bundle SHA-256 and public probe-module SHA-256 all remained `NOT_PROVEN`.

This result is **not evidence that Streamlit is down or that deployment failed**. It establishes only that the anonymous public probe could not obtain the attestation within its bounded wait. No retry, restart, access-policy change, secret change or manual deployment was made. The prior owner-authenticated Runtime Identity block is tied to the pre-merge SHA `ff86684c267a6ab8b287fc2090cc283b819f31dc`; it cannot attest the new Production SHA. A fresh authenticated in-app Runtime Identity block is the remaining proof source for this release.

The failed run URL is https://github.com/Mamoussa1966/free-chat-app/actions/runs/50325832071. The live Chairman functional gate remains NOT ACCEPTED until the authenticated Runtime Identity matches Production and one new same-Request/final-Round provider result proves isolated participant success and Groq Chairman parser READY. The previous failed Request `c5993d1a11b04dcda30d9b0ba7d5c9f0` remains historical.
