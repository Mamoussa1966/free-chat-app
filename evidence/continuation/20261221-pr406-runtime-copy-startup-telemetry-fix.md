# PR #406 — Runtime Copy startup telemetry handoff fix

**Date:** 2026-12-21  
**Production branch:** `gitops-v0.4-final`  
**PR:** [#406](https://github.com/Mamoussa1966/free-chat-app/pull/406)  
**Evidence scope:** source merge, exact-head checks and post-merge checks only; hosted-runtime report remains owner-authenticated follow-up.

## Accepted root cause

PR #405 introduced per-phase startup instrumentation and made `run_app()` add the current-run `startup_phase_metrics` snapshot to `runtime_attestation_for_report`. The report renderer then re-read `st.session_state["_hotfix16430_runtime_attestation"]`, overwriting the caller's fresh mapping and silently discarding the measured phases before the Copy-report payload was built. The owner's report for PR #405 SHA `a91f187e8ea1c25e619ae1aa2bbdfb631f4215a6` consequently contained the correct schema but `script_run_count=0` and an empty `phases` object.

## Change merged

- Reviewed feature head: `a39670a41638a2475347ee2610a632bc9652659b`.
- Exact base before merge: `a91f187e8ea1c25e619ae1aa2bbdfb631f4215a6`.
- Merge method: squash; Production merge SHA: `c39d1ff8f627df176687ff6d8704562746f32aa9`.
- Production branch was read back at the exact merge SHA; GitHub compare returned `identical`.
- Exactly two files changed: `main.py` and `tests/test_startup_phase_telemetry.py`.
- `_render_operational_evidence_cockpit()` now keeps a defensive copy of the caller-provided runtime attestation and no longer replaces it with stale session state.
- The new renderer-level regression test deliberately supplies fresh phase data while session state contains an empty stale snapshot. It parses the generated Copy-report JavaScript payload and checks that the exported Runtime Identity JSON contains the exact fresh phase data and correct source identity.

This corrects telemetry delivery. It is **not** a startup performance fix and does not prove that the security gates are slow or that the visible delay is resolved. The new owner report must be inspected before attributing latency to any phase.

## Pre-merge acceptance

PR #406 was based on the exact then-current Production SHA and reviewed again immediately before merge.

| Check | Result |
|---|---|
| Required `CI / regression-and-package` | SUCCESS |
| Complete regression suite | 1,578 passed / 3 skipped / 0 failed |
| Release candidate ZIP and SHA-256 sidecar | PASS |
| Public Streamlit shell | SUCCESS |
| Supabase Auth login, encrypted session restore and account switching | SUCCESS |
| Real Council phone viewport | SUCCESS |
| Voice virtual microphone and audio preview | SUCCESS |
| Isolated local Supabase migrations and PostgreSQL RLS/two-account isolation | SUCCESS |
| Unresolved review threads | 0 |
| Changed files | 2; both inspected after final push |
| Production base drift | None; behind-by 0 |
| Branch-protection bypass | None |

PR-only Runtime Identity observer and Python-matrix checks were skipped by their event/path conditions; they are not described as passes. The anonymous Runtime Identity observer was not repeated.

## Post-merge Production verification

Merge: `c39d1ff8f627df176687ff6d8704562746f32aa9`  
Merge time: `2026-12-21T17:35:50Z`

The live Production branch ref `gitops-v0.4-final` equals the merge SHA. The post-merge exact-commit runs completed:

| Workflow | Run | Result |
|---|---:|---|
| AI Council CI / regression and package | `50859561107` | SUCCESS |
| Mobile phone viewport | `50859561023` | SUCCESS |
| Voice virtual microphone | `50859561106` | SUCCESS |
| HOTFIX164.15 regression/release validator | `50859561165` | SUCCESS |
| HOTFIX164.16 Bridge Runtime Evidence Closure | `50859561146` | SUCCESS |
| HOTFIX164.17 Per-Request Bridge Runtime Proof | `50859561102` | SUCCESS |
| Read-only Production Status Report | `50859746550` | SUCCESS |
| Supabase Preview | check on exact SHA | SUCCESS |
| Workers Builds: `ai-council-cloudflare-canary` | check on exact SHA | SUCCESS |

The full production CI, HOTFIX164.16 and HOTFIX164.17 logs each record **1,578 passed / 3 skipped**. ZIP round-trip checks and artifact uploads completed. Production Status Report artifact `17463363252` has digest `sha256:49d3bd3e0f7f049730c6cd5558e74e126bef6eecec242ba21ae17a8efc059567`.

The separate HOTFIX164.15 conditional publication child remains **SKIPPED** under the existing strict Bridge final-closure gate. It was not manually dispatched or bypassed.

### Runtime identity boundary

Post-merge Runtime Identity workflow `50859561085` was skipped by the exact commit marker `[OWNER_SKIP_KNOWN_ANONYMOUS_RUNTIME_PROBE]`. This intentionally avoids the known anonymous-browser timeout and is not a hosted Runtime Identity PASS. Production branch HEAD plus CI success do not prove which source SHA the signed-in Streamlit process currently runs.

### Existing Cloudflare Git integration

The external `Workers Builds: ai-council-cloudflare-canary` check reported SUCCESS on the Production push. PR #406 changed no file under `cloudflare/` and contained no Worker source/configuration change. No Cloudflare API call or manual Worker/account/route/secret/billing/traffic operation was performed as part of this task. The repository's pre-existing Workers Builds Git integration is configured for the Production branch; its automatic check is recorded here separately from any manual Cloudflare operation.

## Cost, security and non-mutations

- Strict $0 / verified-Free-only retained; no paid provider, paid fallback or Local Engine.
- No assistant or CI provider inference; no Council Request or Round was created.
- No secret, API key, credential, permission, billing or plan mutation.
- No Supabase Production schema/data/Auth/RLS mutation.
- No manual Cloudflare Worker/configuration/route/secret/traffic change.
- No manual Streamlit reboot or keep-warm request.
- G9 remains CLOSED — PASS WITH RECORDED RESIDUALS; owner release decision remains PUBLIC BETA — GO.
- Existing security, recovery, encrypted-session and Turnstile behavior remains unchanged.

## One outstanding owner-authenticated proof

The prior owner Runtime Identity report applies only to predecessor SHA `a91f187...`; its telemetry payload was empty because of the confirmed renderer overwrite. It is now stale for Production source identity.

From the already signed-in app, use the existing advanced **Runtime Identity → Copy report** control and supply the complete read-only report for:

```
c39d1ff8f627df176687ff6d8704562746f32aa9
```

Accept only when the copied report shows:
- checkout and observed SHA exactly `c39d1ff8f627df176687ff6d8704562746f32aa9`;
- source `git_rev_parse_HEAD`, Runtime Match true and complete source bundle;
- public runtime probe PASS and matching the attestation;
- `startup_phase_metrics.schema = ai-council-startup-phase-telemetry/v1`;
- positive `script_run_count` and populated `phases`, including the available Auth/recovery/session, saved-chat, runtime-attestation and room-render phases.

No prompt, Send action, provider request, secrets, reboot or keep-warm traffic. Once received, compare each phase duration and its status to isolate the actual bottleneck; do not weaken or remove fail-closed security gates based on an unsegmented timing value.

**Issue #79 continuation:** https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-7921050862
