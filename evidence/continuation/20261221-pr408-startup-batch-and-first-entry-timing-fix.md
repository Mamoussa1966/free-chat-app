# PR #408 — bounded saved-history startup batch and first-entry timing correction

Date: 2026-12-21 (Asia/Riyadh)
Repository: `Mamoussa1966/free-chat-app`
Production branch: `gitops-v0.4-final`

## Production evidence and interpretation

Owner-authenticated Runtime Identity report on Production predecessor `6754efed7e2d08c48318b27a79f7cd7657abfad8` confirmed HOTFIX123 PASS, Runtime Match true, `git_rev_parse_HEAD`, complete source bundle and public runtime probe PASS/match.

Measured saved-history load improved after PR #407 from 25.7222s to 13.8993s, and first room shell to title from 25.8575s to 14.0776s (approximately 46% in both measurements). Auth/revalidation/recovery gates remained near-zero.

The same report had `script_run_count=2`, while `app_script_execution_started_at_utc` was written at each `run_app()` entry. Therefore `startup_module_ready_to_run_app_seconds=79.174` used the last recorded script-entry timestamp, not demonstrably the first app entry. It cannot be treated as the initial cold-start delay. PR #408 corrects this ambiguity by capturing first and last script-entry timestamps separately, the first module-ready-to-app monotonic duration, and the per-phase breakdown. Legacy multi-run telemetry lacking a recorded first entry fails closed as NOT_PROVEN instead of substituting the latest rerun time.

## PR #408 implementation

PR: https://github.com/Mamoussa1966/free-chat-app/pull/408
Reviewed exact PR head: `f7f98878dda49424a5f77eb0296e3b80fd0ee61c`
Base Production SHA: `6754efed7e2d08c48318b27a79f7cd7657abfad8`
Merge SHA / Production HEAD: `f104ed7a648caf612b735eb8920062d7552ea875`
Merge time: `2026-12-21T18:33:46Z`.

Changes:
- Increase owner-scoped canonical conversation snapshot batch limit from 10 to 25. The ceiling remains fixed, batches are processed one at a time, and total history remains paginated and uncapped.
- Add allowlisted/redacted timings for owner-scoped ID listing, batched snapshot fetch/validation, local chat hydration and session merge.
- Preserve exact owner binding, RLS, schema/checksum validation, requested ordering, legacy exact-ID fallback, omitted-row exact-ID confirmation and bounded temporary snapshot memory.
- Preserve the first app script-entry timestamp across Streamlit reruns, retaining last-entry separately. Capture first module-ready-to-entry elapsed time on the monotonic clock. Do not infer a missing historical first entry.

Only five files changed: `main.py`, `supabase_conversation_repository.py`, `tests/test_startup_phase_telemetry.py`, `tests/test_supabase_conversation_repository.py`, `tests/test_runtime_script_execution_evidence.py`.

## Pre-merge verification on exact PR head

PR #408 merged only after exact final head `f7f98878...` was verified. PR base remained `6754efed...`, branch protection remained active with required `CI / regression-and-package`, squash-only merge, no bypass actors; mergeability true; no unresolved review threads or reviews.

- Required `CI / regression-and-package`: SUCCESS; 1,586 passed / 3 skipped; ZIP round-trip and SHA sidecar verified. Run `50869949259`; artifact `17467092748`; candidate ZIP SHA-256 `7d5bcbc60f292d18b6572a166b40114ee21bb71f488e830ab3cbb273a2494e17`; uploaded artifact digest `sha256:2ffe908e6b0d262d01933189f09aa74b7373d4f7698bd61162ab1b2e75766163`.
- Live backup/restore two-account isolation: SUCCESS, run `50869949343`.
- Supabase Auth sign-in/refresh/PostgREST two-owner isolation: SUCCESS, run `50869949264`.
- Supabase local PostgreSQL RLS/two-account isolation: SUCCESS, run `50869949353`.
- Auth UI login/encrypted restore/account switching: SUCCESS, run `50869949552`.
- Real Council phone viewport: SUCCESS, run `50869949552`.
- Voice virtual microphone/audio preview: SUCCESS, run `50869949347`.
- Existing public Streamlit shell: SUCCESS, job `157013933952` in run `50869949342`.
- The anonymous deployed-runtime observer child was skipped by the existing owner marker; it is not represented as an owner-authenticated hosted Runtime PASS.

Squash merge: `f104ed7a648caf612b735eb8920062d7552ea875`. Production branch ref was read back and matched exactly.

## Post-merge checks on exact Production SHA

- AI Council CI run `50870519136`: SUCCESS; 1,586 passed / 3 skipped; ZIP/SHA round-trip PASS. Candidate SHA-256 `a9da23470f5044aed20cc0db463aaba9cc849eb1bbe590745f060173269501f3`; artifact `17467976843`; uploaded artifact digest `sha256:1a5c1b04548b940d8ef4dd066bae16c8689a60b1c305054711e930f901ba5926`.
- HOTFIX164.15 run `50870519144`: validator SUCCESS; 1,586 passed / 3 skipped; conditional `Publish only after explicit final-closure evidence` remains SKIPPED by the strict final-closure gate. No bypass.
- HOTFIX164.16 run `50870519097`: SUCCESS; 1,586 passed / 3 skipped; artifact `17468975285`, digest `sha256:c29704e7a0870af4949990c655af82f366f5a566f7f754fe1d8765fe0aff7713`.
- HOTFIX164.17 run `50870519140`: SUCCESS; 1,586 passed / 3 skipped; artifact `17468200965`, digest `sha256:ced4b97b18731e3b71f67a348db5912a02342294a0e717c7b92bb66af7fb165a`.
- Mobile run `50870519087`: SUCCESS.
- Voice run `50870519121`: SUCCESS.
- Read-only Production Status run `50870731327`: SUCCESS.
- Supabase Preview: SUCCESS.
- Existing Workers Builds integration `ai-council-cloudflare-canary`: SUCCESS.
- Automatic Runtime Identity observer run `50870518936`, job `157015845678`: IN PROGRESS at the evidence checkpoint. Do not claim hosted Streamlit Git HEAD/source bundle PASS until that check completes or the owner supplies the exact-SHA authenticated read-only report.
- Auth UI and public shell child checks in the post-merge workflows were SKIPPED by their workflow conditions; their exact PR-head acceptance passed before merge. No claim that these specific post-merge child jobs passed.

## Safety and governance

Strict zero-dollar / verified-Free-only retained. No provider inference/API requests from the assistant or CI, paid APIs, Production Supabase data/Auth/RLS changes, secrets, billing, permissions, DNS/TLS/routes, hosting configuration or manual Cloudflare mutations. No Streamlit reboot, keep-warm request, anonymous observer retry or production data mutation. G9 remains CLOSED — PASS WITH RECORDED RESIDUALS; PUBLIC BETA — GO unchanged.

Issue #79 comment: https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-7922740548
