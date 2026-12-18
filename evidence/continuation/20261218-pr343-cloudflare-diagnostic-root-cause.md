# AI Council — PR #343 Cloudflare post-response diagnostics root-cause correction

Date: 2026-12-18 (Asia/Riyadh)
Repository: `Mamoussa1966/free-chat-app`
Production branch: `gitops-v0.4-final`

## Disposition

PR #343 was squash-merged after all required PR checks passed. Exact Production merge / latest repository commit: `825cd09a2c77c69795db3e097df9c78754db2180`.

This change corrects two confirmed diagnostic-loss defects. It does **not** retroactively prove the hidden subtype of the owner's earlier Cloudflare `API_ERROR`; that Request's saved UI projection had already lost the machine fields needed to establish it.

## Cross-PR integration review

- PR #321/#322 established shared-context request receipts and complete payload evidence.
- PR #324 added safe Cloudflare failure/transport fields (`failure_code`, `transport_attempt_status`, `transport_http_status_code`) and empty-response diagnostics.
- PR #326 repaired a second UI projection that had dropped handoff receipts.
- PR #328 restored ordinary peer-output context for normal Council requests; PR #332 kept Bridge protocol instructions isolated from ordinary inference. PR #341 separately isolates peer outputs only for Chairman-enabled requests.
- PR #339 fixed the actual Cloudflare per-attempt timeout defect: the prior generic 25-second HTTP timeout was replaced by a bounded Cloudflare-specific 90-second timeout unless an explicit owner-wide timeout overrides it. It remains a single approved model and one attempt, with no transport retry, model fallback, paid fallback or provider switch.
- PR #340 raised the participant output limit and began rejecting Cloudflare `finish_reason=length|max_tokens` as incomplete rather than accepting truncated source material.
- PR #337/#338 preserve safe Groq Chairman failure diagnostics; PR #341 retained Chairman v3 source-completeness requirements and flattened the Groq strict wire schema. Those changes were not reverted.

## Confirmed root cause A — response attestation drained before post-response validation

`call_official()` normalizes the provider response and drains the thread-local transport attestation before returning. The later `call_seat()` output-validation branch for Cloudflare `finish_reason=length|max_tokens` previously called `_current_transport_http_status_code()` with no response-scoped evidence. Because thread-local state had already been drained, that lookup could return `None` despite a real HTTP response. `_failed_runtime_attestation()` then attempted to drain the same empty thread-local state again.

Consequently, a response such as HTTP 200 with `finish_reason=length` could become `response_too_large` / public `API_ERROR` without the actual HTTP status or transport receipt surviving. This is a confirmed code-path defect. It is a plausible explanation for the latest 55.650-second Cloudflare `API_ERROR`, but the historical Request did not retain enough evidence to assert that this exact subtype occurred.

## Confirmed root cause B — second UI projection discarded safe diagnostics

PR #324's failure telemetry carried the safe `failure_code`, `transport_attempt_status` and `transport_http_status_code` fields. The later `_safe_saved_attempt_telemetry()` projection in `main.py` retained only the base attempt fields, silently removing those diagnostics before rendering the latest seat result. This recreated a projection-loss pattern similar to the earlier handoff-receipt defect fixed by PR #326.

## PR #343 correction

- `_current_transport_http_status_code()` now accepts the response-scoped attestation and uses it after `call_official()` has drained thread-local state.
- Each candidate attempt retains its transient response attestation long enough for post-response validation and failure projection; it remains stripped/redacted before persistence.
- `_safe_saved_attempt_telemetry()` now preserves the same allowlisted failure/transport fields through the second UI projection.
- Raw provider error text, prompts, payloads, credentials, headers and cascade prose remain excluded.
- The approved Cloudflare model, 90-second bounded per-attempt timeout, one-attempt/no-retry contract, Free gate, paid-path blocking, Groq Chairman behavior and frozen V22.1/V26.3/HOTFIX145 contracts are unchanged.

## Regression coverage and verification

PR #343 added:
- A real mocked `requests.post → _post → call_official → call_seat` regression for Cloudflare HTTP 200 with `finish_reason=length`, asserting `response_too_large`, HTTP 200 and `HTTP_RESPONSE_RECEIVED`.
- A persisted-result → latest-result → seat-status → renderer regression proving safe diagnostic fields survive while raw error and cascade text remain absent.

PR-head AI Council CI #50339816163: SUCCESS — 1,448 passed / 3 skipped; Production Core PASS; release candidate ZIP and SHA-256 sidecar verified.
PR-head RLS #50339816168: SUCCESS — isolated local PostgreSQL RLS suite, 53 tests; no Production Supabase mutation.
PR-head Mobile #50339816192, Voice #50339816265 and Runtime Identity workflow's PR browser-shell job #50339816132: SUCCESS. The PR Runtime Identity's push-only deployed-SHA job was skipped as configured and is not treated as deployment evidence.

Post-merge on exact Production SHA `825cd09a2c77c69795db3e097df9c78754db2180`:
- AI Council CI #50340419265: SUCCESS — 1,448 passed / 3 skipped; Production Core PASS; release ZIP round-trip and SHA-256 sidecar verified. Candidate SHA-256: `d52ea3aa6d7509630ba909d9bae334ac98aa735f050e001fae59ae688e374b91`.
- HOTFIX164.15 #50340418944: SUCCESS; optional publication step SKIPPED by its configured condition. No external release publication is claimed.
- HOTFIX164.16 #50340419063: SUCCESS — 1,448 passed / 3 skipped; Production Core PASS; release archive SHA-256 verified.
- HOTFIX164.17 #50340418907: SUCCESS — 1,448 passed / 3 skipped; Production Core PASS; release archive SHA-256 verified.
- Mobile #50340419054: SUCCESS.
- Voice #50340418974: SUCCESS — 2 passed.
- PR-head isolated local RLS #50339816168: SUCCESS — 53 tests; no Production Supabase mutation.

## Hosted runtime identity and remaining live acceptance

At report creation, push-triggered Runtime Identity workflow #50340418922 on exact merge SHA `825cd09a2c77c69795db3e097df9c78754db2180` remained IN_PROGRESS in its bounded step “Wait for Streamlit deployment and verify live Git HEAD plus source bundle.” Do not infer the hosted runtime SHA from GitHub Production HEAD alone. The earlier anonymous runtime probe on SHA `ac7f81e...` timed out after 19 attempts while `/healthz` returned HTTP 200; that did not prove the app down. Do not repeat anonymous probing, restart/redeploy manually, alter access policy or change secrets to obtain a timestamp.

The live Chairman v3 functional acceptance also remains NOT ACCEPTED until one naturally owner-initiated Request on an authenticated runtime matching the exact deployed SHA proves isolated Gemini and Cloudflare participant SUCCESS, validated Google `modelVersion`, Groq `openai/gpt-oss-20b` Chairman SUCCESS and parser READY with complete source comparisons, exact excerpts and one quality assessment per source. No live provider inference was issued by the assistant or CI.

## Safety / governance

Strict `$0` preserved. No paid APIs, fallback, browser credits, live provider inference, secrets, credentials, account settings, Cloudflare account/Worker/route/traffic, billing, permissions, Production Supabase data/Auth/RLS, Android or production configuration were changed. No Bridge toggle was requested from the owner. G9 remains CLOSED — PASS WITH RECORDED RESIDUALS; owner PUBLIC BETA — GO unchanged.
