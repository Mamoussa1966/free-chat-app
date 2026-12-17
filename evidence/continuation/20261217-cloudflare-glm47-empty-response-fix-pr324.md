# AI Council — Cloudflare GLM-4.7 Empty-Output Fix (PR #324)

**Checkpoint:** 2026-12-17  
**Disposition:** PR #324 merged to Production; CI/release/mobile/HOTFIX acceptance passed. Hosted Streamlit identity workflow #50046278945 completed FAIL after 540 seconds/19 attempts because the anonymous browser could not retrieve the runtime marker; live runtime SHA/source bundle remain NOT_PROVEN. Live Cloudflare→Groq handoff is also NOT_PROVEN.

## 1. Triggering production evidence

Request ID: `516be5e32b484a4fa2074ab9db8b9a57`

The application-owned request record shows:
- Cloudflare Workers AI selected model `@cf/zai-org/glm-4.7-flash`, dispatch accepted, one attempt, no retry, no fallback; execution failed with `API_ERROR`, no usable assistant text, and no reported model identity.
- Groq Cloud selected `openai/gpt-oss-20b`, returned HTTP 200 and `SUCCESS`, but its content was `NO_CONTEXT`.
- The handoff receipt classified the source as unavailable; Bridge commit was rejected because the source result was not successful. The independent Bridge evidence export was `NOT_PROVEN` with zero records.

This historical request remains a failed test. It has not been replayed or rewritten.

## 2. Root-cause assessment

The record proves that Cloudflare produced no usable source output, but its historical telemetry did not preserve a safe failure code or the original transport HTTP status. Therefore it does not distinguish conclusively between an empty completion after an HTTP response, model-identity validation failure, or an earlier transport/API failure.

The strongest code-and-model-documentation hypothesis is GLM-4.7's default reasoning behavior: hidden reasoning can consume a bounded completion budget before a user-facing response is emitted. This is a plausible mechanism for an empty completion in this short five-word generation test, not a claim that the historical request's precise internal failure has been recovered.

The prior Streamlit log export was reviewed; it contains startup/environment information and repeated Streamlit component deprecation warnings, but no provider traceback or Cloudflare error detail for this request.

## 3. Merged-PR interaction and conflict analysis

The relevant merged sequence was inspected as a dependency chain, not as isolated PR titles:

- **PR #317 — Groq seat and dynamic Cloudflare seat allocation.** Groq takes reserved seat 8 when configured; Cloudflare remains a dynamic seat and is allocated seat 9. The triggering request confirms source Cloudflare seat 9 and target Groq seat 8. There is no observed seat-key collision or seat renumbering defect in this request.
- **PR #318 — Cloudflare release-hold removal.** This enabled dispatch under the existing account-bound Workers Free gate and one-model allowlist. It did not introduce the model's generation parameters. The failed request shows `DISPATCH_ACCEPTED` and `execution_started=true`, so the failure occurred after the release/dispatch gate.
- **PR #319 — safe attempt telemetry.** It introduced application-owned attempt diagnostics, but the failure record still lacked a safe `failure_code` and the HTTP status when a provider response passed transport but failed semantic output validation. PR #324 fills that diagnostic gap.
- **PR #321 — shared-context handoff receipts.** This records whether source output was available and whether the exact output was carried to the target. In the triggering request, `SOURCE_OUTPUT_UNAVAILABLE` is the expected consequence of Cloudflare producing no usable result; it is not the origin of Cloudflare's failure.
- **PR #322 — fail-closed Bridge acceptance.** It rejects Bridge PASS when the source result is not successful (`RESULT_NOT_SUCCESS`). The rejected Bridge commit is correct behavior and prevents a false positive; it did not cause the provider failure.
- **PR #323 — diagnostic visibility.** It exposes saved attempt and handoff details in the UI when present. This is a visibility correction and does not change provider dispatch or request payloads.
- **PR #156/#300 — collapsed advanced diagnostics UI.** These intentionally reduced default visual clutter. PR #323 later ensured new evidence becomes visible when present. This UI history is not a Cloudflare execution conflict.
- **PR #320 was closed unmerged as superseded by #321; PR #325 was closed unmerged because its token-field change was incorrect.**

**Conclusion of the integration review:** the inspected merged PRs do not show a Groq/Cloudflare seat-binding collision, a handoff ordering conflict, or an incorrect Bridge PASS guard. The source-side Cloudflare execution produced no usable text; PR #321/#322 then correctly prevented that absence from being represented as a successful handoff. The actionable model-specific correction is the GLM-4.7 thinking-budget control in PR #324, while the missing HTTP/failure-code evidence is corrected for future diagnosis. The exact historical provider-side failure subtype remains unproven.

## 4. Corrected implementation

PR #324: https://github.com/Mamoussa1966/free-chat-app/pull/324  
Feature head: `3369d980031f6a7c2d72b39a83b2c238850f948a`  
Production merge SHA: `4b6525aa65c6bd415f80e630f1e3c930276738ae`  
Merged at: `2026-12-17T11:51:27Z`

Changes:
1. Cloudflare's approved GLM-4.7-Flash payload explicitly sets `chat_template_kwargs: {"enable_thinking": false}`, so the bounded output budget is allocated to the user-facing answer rather than hidden reasoning.
2. The adapter preserves the current prepared request's HTTP status when an empty output or provider-reported model identity validation fails.
3. Safe attempt diagnostics now retain an allowlisted failure code, transport outcome, and validated HTTP status. Raw provider bodies, prompts, credentials, raw error text, and prepared payloads are not persisted or exposed.
4. No-network regression tests cover HTTP-200/empty-output, HTTP-200/model-identity mismatch, and the explicit GLM reasoning parameter.

Unchanged controls: `max_completion_tokens` remains the correct field for this model contract; `options.rejectIfBusy=true`, exact model allowlist, pinned official endpoint, account-bound Workers Free gate, bounded timeout, no retry, no alternate model, and no paid fallback remain intact.

## 5. Superseded incorrect proposal

PR #325 proposed replacing `max_completion_tokens` with `max_tokens`. That proposal was incorrect for the targeted Cloudflare GLM-4.7-Flash contract; Cloudflare's model documentation marks `max_tokens` deprecated in favor of `max_completion_tokens`. PR #325 was closed without merge and annotated as superseded by PR #324.

PR #325: https://github.com/Mamoussa1966/free-chat-app/pull/325

## 6. Acceptance evidence

PR #324 exact-head checks:
- AI Council CI #50044385993: SUCCESS (full regression and release candidate/ZIP/SHA verification).
- Mobile UI acceptance #50044386068: SUCCESS.
- Voice #50044385983: SUCCESS.
- Supabase RLS #50044386053: SUCCESS.
- Public Streamlit shell #50044386195: SUCCESS; its live Production SHA subjob was correctly skipped on a non-Production PR head.

Exact Production merge SHA `4b6525aa65c6bd415f80e630f1e3c930276738ae`:
- AI Council CI #50046278853: SUCCESS; candidate ZIP SHA-256 `4d12530850d96d4931c1f356f88f8cb22c631e6e242d0d42aae6287bab074b8a`.
- HOTFIX164.15 #50046278925: SUCCESS.
- HOTFIX164.16 #50046278962: SUCCESS.
- HOTFIX164.17 #50046278983: SUCCESS.
- Mobile UI #50046278956: SUCCESS.
- Voice virtual-microphone #50046278870: SUCCESS.
- Hosted Streamlit runtime identity #50046278945: FAILURE after 540 seconds / 19 attempts; `/healthz` returned HTTP 200, but `runtime_probe` marker was not retrieved (`TimeoutError`). Runtime SHA, commit source, and source-bundle hash remain NOT_PROVEN.

## 8. Remaining functional acceptance boundary

No new Cloudflare or Groq provider inference request was made by this PR, CI, or the production acceptance workflows. The actual post-fix Cloudflare generation and Cloudflare→Groq handoff therefore remain `NOT_PROVEN`. A future controlled request must show:
- Cloudflare returns non-empty text and the exact expected model identity.
- The exact source output is validated and included in Groq's verified prepared request body for the same Request/round.
- Groq repeats the exact token.
- The application-owned handoff receipt and Bridge evidence both pass.

The original request remains a historical failure and cannot be retroactively converted to PASS.

## 7. Hosted Streamlit runtime identity — anonymous access boundary

Post-merge runtime identity workflow #50046278945 completed with `failure` at `2026-12-17T12:01:30Z` on Production SHA `4b6525aa65c6bd415f80e630f1e3c930276738ae`. Its read-only result was:
- `/healthz`: HTTP 200, status `ok`.
- 19 anonymous Chromium attempts over the bounded 540-second deployment window.
- `failure_code=TimeoutError`; `runtime_commit=NOT_PROVEN`; `source_bundle_complete=false`; `source_bundle_sha256=NOT_PROVEN`.
- `production_head_before` matched the exact merge SHA; `production_head_after` was not read because the probe never returned.

This does **not** prove that Production source is wrong or that the GLM provider fix failed. It proves only that this anonymous browser workflow could not obtain the public runtime identity marker.

Historical precedent: closed-unmerged diagnostic PR #285 recorded an earlier exact anonymous-browser access boundary (2026-12-14): the initial root and `?runtime_probe=1` navigation redirected through `share.streamlit.io/-/auth/app`, `/-/login`, and back to `/`; the query parameter remained present, HTTP/CSS resources were available, but the page had no Streamlit app container and no runtime schema marker. PR #285 was intentionally closed without merge because this was a Streamlit Community Cloud anonymous-host access boundary, not a production-source defect; its conclusion was that an authenticated owner in-app runtime report is the authoritative available path. The current run did not retain detailed page-state diagnostics, so the exact same redirect is not claimed for this run; the timeout is consistent with the previously documented access boundary.

No sharing/privacy/auth setting was changed, no login was attempted, no user session or conversation was read, and no provider was invoked. Do not repeatedly rerun this anonymous probe or change account access merely to force a PASS. Keep hosted runtime SHA/source-bundle as NOT_PROVEN until existing authenticated in-app evidence or a new supported read-only proof becomes available.

## 9. Safety and scope

Strict $0 preserved. No provider API calls, paid operations, retries, model fallback, secret/credential edits, Cloudflare account or Worker setting changes, billing/permission changes, DNS/TLS changes, traffic changes, or production database/Auth/RLS mutations were performed. Production code changed only through the owner-authorized PR #324 merge. G9 remains CLOSED — PASS WITH RECORDED RESIDUALS; PUBLIC BETA — GO is unchanged.
