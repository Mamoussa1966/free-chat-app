# AI Council — Safe provider-attempt diagnostics UI closure

**Date:** 2026-12-17 (Asia/Riyadh)  
**Repository:** `Mamoussa1966/free-chat-app`  
**Production branch:** `gitops-v0.4-final`  
**Production base SHA:** `2b63712a69c53698ebe60d42a1e66ffbf6042e58`  
**Feature branch:** `fix/safe-provider-attempt-diagnostics-20261217`  
**Feature head SHA:** `d41b88e853568f1e16aed9220db7c22427958833`  
**Pull request:** [#319](https://github.com/Mamoussa1966/free-chat-app/pull/319)  
**Scope:** expose persisted, non-sensitive provider-attempt diagnostics in the existing seat execution-details expander.

## Result

**IMPLEMENTED; ALL PR ACCEPTANCE WORKFLOWS SUCCESSFUL; PR OPEN / NOT MERGED.**

The UI previously projected the latest canonical per-seat result into a compact object containing status, Request ID, round, and model identity, but omitted its already-persisted safe `attempt_telemetry`. As a result, the existing aأتنويبيانيـ تننجنويبيانيـ expander could not show the classification, HTTP code, execution duration, or cascade decision for a failed provider attempt.

The change now carries a strictly allowlisted projection into that UI expander and renders, per attempt:
- normalized public classification (a timeout remains the neutral `NO_RESPONSE`);
- HTTP status code only when a valid 100–599 code was recorded;
- execution duration only when a bounded numeric duration was recorded;
- cascade action and retryability;
- attempted model identity.

Absent HTTP status or duration is shown as unavailable; neither is inferred. The display is read-only and creates no request, retry, provider call, or dispatch path.

## Data minimization and safety

The new projection keeps only `attempt`, `model`, `status_code`, `classification`, `execution_time`, `cascade_action`, `retryable`, and `final_result`. It does not copy or render raw provider error text, `cascade_reason`, API credentials, authorization headers, or raw provider payloads. Model identifiers are constrained to the expected identifier character set and bounded in length. Invalid classifications/actions/status codes/durations are normalized or withheld.

No provider/API/inference request was made by this implementation or by the assistant. No diagnostic button, retry, Cloudflare/Groq call, secret/configuration edit, account/permission change, billing change, Worker/traffic change, DNS/TLS change, database/Auth/RLS production mutation, APK build/publication, workflow dispatch, or workflow rerun was performed. The CI RLS workflow used an isolated local Supabase stack and completed its own cleanup.

## Changed files

- `main.py`
- `tests/test_agent_execution_status_visibility.py`

Three tests were added for safe telemetry projection, status propagation, and UI rendering with raw error/authorization fields suppressed.

## PR checks — exact head `d41b88e853568f1e16aed9220db7c22427958833`

| Workflow | Run ID | Job ID | Result |
|---|---:|---:|---|
| AI Council CI | `50004961742` | `154140060353` | SUCCESS — 1,364 passed / 3 skipped |
| Mobile UI acceptance browser smoke | `50004961489` | `154140060127` | SUCCESS — phone viewport |
| Mobile UI acceptance browser smoke | `50004961489` | `154140060799` | SUCCESS — Auth, encrypted restore, account switching |
| Supabase RLS database tests | `50004961546` | `154140060386` | SUCCESS — isolated stack, migrations, RLS tests, cleanup |
| Voice virtual-microphone browser smoke | `50004961417` | `154140059909` | SUCCESS |
| AI Council Live Runtime Identity Acceptance | `50004961374` | `154140059896` | SUCCESS — public app shell |
| AI council live Runtime Identity Acceptance | `50004961374` | `154140062747` | SKIPPED — deployed Runtime SHA subjob not run for PR |

The CI job also passed the frozen HOTFIX164.30 identity contract, candidate ZIP verification, and SHA-256 sidecar verification. The PR runtime-identity workflow's public-shell job success is not a claim that the deployed Production Runtime SHA was checked; that separate subjob was skipped as shown above.

## Production and governance boundary

- Production `gitops-v0.4-final` was independently re-read after CI and remained exactly `2b63712a69c53698ebe60d42a1e66ffbf6042e58`.
- PR #319 is OPEN, mergeable, and NOT MERGED. No reviews or review threads had been submitted at the final read.
- Only the two files above are changed in the PR.
- No live multi-provider acceptance test was repeated, and no previously closed Groq single-request acceptance gate was reopened.
- Strict `$0` policy preserved; no paid API or paid fallback used.
- Owner release decision remains `PUBLIC BETA — GO`; G9 remains `CLOSED — PASS WITH RECORDED RESIDUALS`.

## Disposition

The diagnostics-display implementation is complete and all associated PR CI/acceptance workflows finished successfully. The code remains isolated in PR #319 for owner review. No merge, Production deployment, provider request, or further app-side action is performed by this record.
