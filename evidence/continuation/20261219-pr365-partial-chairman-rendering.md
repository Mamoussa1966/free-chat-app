# PR #365 — Safe partial Chairman report rendering

Date: 2026-12-19

## Root cause
The production UI rendered the Chairman report only when status was READY. For PARTIAL, it withheld the executive summary, assumptions, and every other report section, even where individual sections had passed local validation. This created a total blackout and concealed the diagnostics needed to understand the specific failing field.

The actual validation reason for the owner's saved Request `02a30547c3b74de5bff958b1875b8c89` remains unconfirmed until the new UI is live and its persisted diagnostics can be inspected.

## Change
PR #365: https://github.com/Mamoussa1966/free-chat-app/pull/365

- Feature head: `2e390074907c1a19a2fd2eec16b7d3bc050c4f81`.
- Merge SHA / Production HEAD: `4390986bb693fad7876c783c3db9014bf05452f8`.
- Per-field validation outcomes are now recorded locally.
- PARTIAL executive summary and assumptions are displayed only as an explicitly unverified draft.
- Key findings, comparison matrix, source quality, consensus and disagreements are displayed only if their individual validation succeeds.
- Invalid sections, raw provider output and unsupported evidence remain withheld.
- Legacy PARTIAL records without the new metadata use conservative diagnostics/limitations fallback.
- Exact source quote validation, source ownership, READY contract and zero-cost policy are unchanged.

## Validation
PR-head AI Council CI run `50475615002`: 1,487 passed / 3 skipped / 0 failed in both full-suite executions. Supabase RLS, Mobile and Voice workflows all SUCCESS.

Post-merge exact Production CI run `50475963911`: 1,487 passed / 3 skipped / 0 failed in both full-suite executions. HOTFIX164.30 Production Core Gate and ZIP/SHA round-trip PASS. Candidate ZIP SHA-256: `d57a05add43dd2511e26398dadb6957ba78ad639be6ead8e21fc58631a4ca205`; artifact ID `17305121522`. HOTFIX164.15/.16/.17, Mobile and Voice all SUCCESS.

Direct read of `gitops-v0.4-final` equals `4390986bb693fad7876c783c3db9014bf05452f8`.

## Remaining runtime gate
Post-merge Runtime Identity workflow `50475963854` is still waiting for the hosted Streamlit runtime. Do not claim deployed Runtime Match until an owner-authenticated in-app report confirms exact SHA, source `git_rev_parse_HEAD`, observed SHA match, complete source bundle, public probe PASS/match and valid digests.

After runtime confirmation, reload the existing conversation and inspect the already-saved Request `02a30547c3b74de5bff958b1875b8c89`. No new provider Request is required to render it.

Strict $0 preserved. No provider calls from CI, no paid fallback, no Local Engine, no secrets/billing/permission changes, no Cloudflare Worker/account or Supabase Production mutation, no Android/APK or Streamlit hosting/reboot changes. G9 remains CLOSED — PASS WITH RECORDED RESIDUALS; owner PUBLIC BETA — GO.


## Owner-authenticated live Runtime Identity PASS

The owner supplied an in-app report for exact Production SHA `4390986bb693fad7876c783c3db9014bf05452f8`:
- Source `git_rev_parse_HEAD`; observed Git SHA exact match; `Runtime Match=True`.
- HOTFIX123 identity PASS; source bundle complete; V26.3 persistence chain and HOTFIX145 core preserved.
- Streamlit process started 2026-12-19 13:30:29 AST / 10:30:29 UTC, PID 245.
- Source bundle SHA-256: `bf3b74b1049aba337eef86a3a39af4e61a51441c06fe184bc452a57e8cfd2360`.
- Public probe PASS/match; module SHA-256 `72cf2f8381dd60ff3465922ab4420a148a5993b42afef145d496f1ebe7d8cbb1`; probe bundle SHA-256 `8553786ee9a5c4b7b63e87e128b13e373f6761f4e898ade2b8d02825075798ca`.
- UI revision `council-main-room-v4-20261216`.

The exact Production Runtime Identity gate is now CLOSED / PASS based on the owner-authenticated live report. The previously in-progress anonymous probe is not needed to repeat this proof.

Next: reload the existing conversation and inspect saved Request `02a30547c3b74de5bff958b1875b8c89` in the Chairman panel. No new provider Request is required. Strict $0 and no-mutation boundaries remain unchanged.
