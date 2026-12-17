# AI Council — Cloudflare → Groq handoff receipt projection root-cause fix

Date: 2026-12-17  
Production branch: `gitops-v0.4-final`  
Production merge SHA: `3f495e3edb309812a779637c0c1435e32c7d4a01`  
PR: [#326](https://github.com/Mamoussa1966/free-chat-app/pull/326) — MERGED

## Authority and preserved decisions

- Authoritative acceptance baseline: `docs/AI_COUNCIL_AUTHORITATIVE_ACCEPTANCE_BASELINE_2026-11-30.md`.
- Previous Production HEAD: `4b6525aa65c6bd415f80e630f1e3c930276738ae`.
- Owner release decision remains `PUBLIC BETA — GO`.
- G9 remains `CLOSED — PASS WITH RECORDED RESIDUALS`; this work did not reopen it.
- The previous hosted anonymous runtime identity result remains `NOT_PROVEN`. No Streamlit sharing, Auth, account permission, Worker, billing, or secret changes were made.

## Merged-PR integration review

The review focused on every merged change touching this execution/receipt path, rather than reopening unrelated historical gates:

- PR #317 introduced Groq Cloud as seat 8 while Cloudflare Workers AI remained dynamic seat 9. Normal round execution order puts Cloudflare before Groq when both are selected; there is no seat-number collision in the handoff path.
- PR #318 removed the Cloudflare source-level release hold while retaining the explicit Workers Free/account gate and allowlist.
- PR #319 added safe provider-attempt telemetry; its `Classification: UNKNOWN` display is not an execution failure when the result status is SUCCESS and HTTP is 200.
- PR #321 added normal provider shared-context receipt generation and exact prepared-body attestation for Cloudflare and Groq. It corrected the earlier Groq/Cloudflare adapter path that returned no transient runtime attestation.
- PR #322 tightened receipt PASS so both the complete shared-context snapshot and the exact source output must be present in the verified target request body.
- PR #323 exposed the safe receipt fields in the provider execution details panel and expanded the panel when diagnostics exist.
- PR #324 fixed the Cloudflare GLM-4.7 empty-output path by disabling hidden reasoning for the approved model and preserving safe transport diagnostics. Its correct `max_completion_tokens` contract remains unchanged.
- PR #325's `max_tokens` proposal remains CLOSED/UNMERGED and was not revived. PRs #156/#300 were reviewed as UI-collapse history, not the root cause of this receipt loss.

No conflict was found in seat selection, CF-before-Groq execution order, the prepared-body attestation source, the Free gates, or the Bridge PASS rules.

## Confirmed root cause

The receipt was created on the normal round path and retained in the successful Groq result. It was then silently discarded by two consecutive application-owned safe projections:

1. `_latest_seat_execution_result()` called `_safe_saved_context_handoff_receipts()`.
2. That sanitizer validated `schema == provider-context-handoff/v1`, returned the allowlisted fields, but dropped the schema marker from its output.
3. `_seat_execution_status()` called the same sanitizer again on that already-sanitized object.
4. The second pass rejected the row because its required schema marker had been stripped, returning an empty receipt list.
5. The UI renderer returned silently for an empty list, so the mobile Groq card did not show the receipt even though a receipt could have been generated and stored.

The initial full-round regression suite reproduced the failure at the second UI projection: 2 new integration tests failed with an empty receipt list while the other 1,379 tests passed. This isolated the fault to a non-idempotent safe-projection contract, not a provider request or model identity failure.

## Fix merged in PR #326

- Preserve the allowlisted `provider-context-handoff/v1` marker in safe projections so repeated sanitization is idempotent.
- Add a full mocked normal Cloudflare→Groq `_run_round` integration test covering exact prepared-body verification, safe RequestRecord projection, and a second sanitizer pass.
- Cover missing target attestation as `NOT_PROVEN`, never PASS.
- Detect a same-Request/Round Cloudflare SUCCESS + Groq SUCCESS pair with no saved receipt and display an explicit `NOT_PROVEN` warning instead of silently hiding the evidence gap.
- Preserve all prior provider gates, execution order, request/round identity rules, transport contracts, retry/fallback behavior, and strict $0 policy.

The historical Request `812ac0fb156746c9abef6f1a38fa12ab` was not replayed, backfilled, or modified.

## Acceptance evidence

PR head: `9ff51cb872b03059c83bc34a1803c8b47c88f137`  
PR base: `4b6525aa65c6bd415f80e630f1e3c930276738ae`  
Merge commit: `3f495e3edb309812a779637c0c1435e32c7d4a01`

Pre-merge exact-head checks:
- AI Council CI, push run #50062390999: SUCCESS.
- AI Council CI, pull-request run #50062402655: SUCCESS.
- Mobile UI run #50062402790: SUCCESS.
- Voice run #50062402700: SUCCESS.
- Public Streamlit shell run #50062402674: SUCCESS.
- Isolated local Supabase RLS run #50062402726: SUCCESS.
- Anonymous runtime SHA job was skipped on the PR event; it did not probe Production.

Post-merge exact Production SHA:
- AI Council CI run #50062927607: SUCCESS, 1,381 passed / 3 skipped; candidate ZIP SHA-256 `adfab1dd565b2713866241118c9de16b93eca141b7dfa17ba0914a52860d6c53`.
- HOTFIX164.15 run #50062929420: SUCCESS, 1,381 passed / 3 skipped.
- HOTFIX164.16 run #50062921027: SUCCESS, 1,381 passed / 3 skipped.
- HOTFIX164.17 run #50062925885: SUCCESS, 1,381 passed / 3 skipped.
- Mobile UI run #50062920995: SUCCESS.
- Voice run #50062921114: SUCCESS.
- Live Runtime Identity workflow #50062920994: SKIPPED by the one-commit owner-directed marker; the anonymous probe was not rerun.
- The exact Production branch HEAD is verified as `3f495e3edb309812a779637c0c1435e32c7d4a01`.

## Live-evidence boundary

The owner-observed Request `812ac0fb156746c9abef6f1a38fa12ab` records Cloudflare SUCCESS / HTTP 200 and Groq SUCCESS / HTTP 200, both returning the exact token `X9K2M5P1Q8R4`. This is positive functional evidence, but token equality alone is not prepared-body proof.

This fix makes the saved receipt survive the UI projection path and makes missing evidence visible as `NOT_PROVEN`. The historical Request was not rerun. Whether the hosted Streamlit process is already serving this Production SHA remains `NOT_PROVEN` because the prior anonymous runtime probe failed at the known access boundary and was intentionally skipped here. The code is merged to the Production branch; no claim of independently observed hosted process SHA is made.

## Safety record

- Provider API/inference requests during this work: 0.
- Paid operations: 0.
- Secret or credential mutations: 0.
- Cloudflare account/Worker/traffic mutations: 0.
- Billing or permission mutations: 0.
- Production data/Auth/RLS/DNS/TLS mutations: 0.
- Manual workflow dispatches or reruns: 0.
- No historical Request replay or synthetic receipt backfill.
