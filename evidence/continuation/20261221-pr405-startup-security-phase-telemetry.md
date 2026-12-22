# PR #405 — Startup and pre-room security-gate phase telemetry

Date: 2026-12-21
Production branch: `gitops-v0.4-final`
Prior authenticated runtime SHA: `7ad648b4390a1d21f333d7c29bed6f9138bcc368`
Merged production SHA: `a91f187e8ea1c25e619ae1aa2bbdfb631f4215a6`

## Owner runtime evidence received

The owner supplied an authenticated Runtime Identity report for the prior Production SHA `7ad648b4390a1d21f333d7c29bed6f9138bcc368`:
- Source: `git_rev_parse_HEAD`; Runtime Match true.
- Source bundle complete; public runtime probe PASS/match.
- Module import: 0.2928 s.
- Module definition: 0.0011 s.
- Module ready → `run_app()` entry: 280.367 s.
- Process birth → `run_app()` entry: 285.351 s.

The `app_script_execution_started_at_utc` timestamp is set at the first line of `run_app()`, before `_render_global_shell_policy()` and `ensure_supabase_auth(st)`. Consequently, the measured 280.367-second interval is **before the in-app Auth/security gate starts**. It must not be attributed to Supabase Auth, recovery callback verification, saved-session refresh, or Turnstile. Imports are not the cause in this sample. The actual time from Python script entry to normal room rendering had not previously been measured.

## Source review

On the prior Production SHA, `run_app()` renders the global shell, then calls `ensure_supabase_auth(st)`; the normal room shell is withheld while the recovery callback listener reports `recovery_checked=False`. With Auth enabled, the flow can also mount the GitHub callback listener and encrypted browser-session bridge and revalidate/refresh a stored session through Supabase Auth. Turnstile is mounted on the login path. These gates remain fail-closed.

The actual duration of those phases was not established by the owner's 280.367-second measurement. No security bypass or order change was justified.

## PR #405 implementation and merge

PR: https://github.com/Mamoussa1966/free-chat-app/pull/405
Feature branch: `diagnostics/startup-security-gate-phase-timing-20261221`
Final PR head: `d525d6d03feb5438f4dbebc8b9da0e8d002cceb2`
Merge method: squash
Production merge commit: `a91f187e8ea1c25e619ae1aa2bbdfb631f4215a6`

Only three paths changed:
- `main.py`: read-only timing for the global shell, Auth gate, runtime-attestation check/rebuild, state initialization, saved-conversation load, frozen release identity assertion, provider configuration capture, sidebar render, active conversation hydration, canonical reconciliation, room-shell call, first title call, and completion of the normal room script.
- `supabase_streamlit_auth.py`: timing for Auth configuration, recovery listener invocation, recovery-listener readiness wait accumulated across Streamlit reruns, GitHub callback listener, encrypted browser-session bridge, saved-session restore/revalidation/refresh and Turnstile mount.
- `tests/test_startup_phase_telemetry.py`: redaction, bounded/allowlisted output, shared phase schema, and assertions that security/session gates remain in their original fail-closed order.

The report exports only phase names, durations, counts, process/run metadata and fixed allowlisted status codes. It does not export tokens, secrets, email addresses, callback query values, prompts, conversation content, model outputs or provider payloads. Instrumentation failures are non-fatal and cannot change Auth allow/deny decisions. Corrupt recovery-wait markers are handled without interrupting Auth. The saved session is serialized once, as before.

## Acceptance evidence

Final PR head `d525d6d03feb5438f4dbebc8b9da0e8d002cceb2`:
- AI Council CI: SUCCESS; **1,577 passed / 3 skipped / 0 failed**.
- Supabase Auth live acceptance on the pinned test project: SUCCESS.
- Auth refresh/two-account test-project acceptance: SUCCESS.
- Local Supabase RLS/two-account isolation: SUCCESS.
- Phone viewport/mobile UI: SUCCESS.
- Voice virtual microphone: SUCCESS.
- Public Streamlit shell: SUCCESS.
- No unresolved PR review threads; no submitted PR reviews.

Post-merge Production SHA `a91f187e8ea1c25e619ae1aa2bbdfb631f4215a6`:
- Verified `gitops-v0.4-final` compares IDENTICAL to the merge SHA.
- AI Council CI run `50843415865`: SUCCESS; **1,577 passed / 3 skipped**; frozen provider identity PASS; production-core gate PASS; ZIP round-trip PASS.
- HOTFIX164.15 validator run `50843415869`: SUCCESS; full regression and ZIP round-trip PASS. Its conditional final-closure publication child job remains SKIPPED under the existing strict evidence gate.
- HOTFIX164.16 run `50843415868`: SUCCESS; full regression and ZIP round-trip PASS.
- HOTFIX164.17 run `50843415804`: SUCCESS; full regression and ZIP round-trip PASS.
- Mobile UI run `50843415734`: SUCCESS.
- Voice run `50843416912`: SUCCESS.
- Runtime Identity push workflow `50843415692`: both jobs SKIPPED by the existing exact one-commit exception marker `[OWNER_SKIP_KNOWN_ANONYMOUS_RUNTIME_PROBE]`. This deliberately avoids repeating the known anonymous observer timeout; it is not a runtime identity PASS for the new SHA.

## Remaining owner action — one authenticated, read-only report

From the already signed-in AI Council app, use the existing advanced **Runtime Identity / Copy report** control. Send the complete report only after its runtime checkout line shows:
`a91f187e8ea1c25e619ae1aa2bbdfb631f4215a6`.

The JSON should show Runtime Match true, source bundle complete, public runtime probe PASS/match, and include `startup_phase_metrics` with schema `ai-council-startup-phase-telemetry/v1`. Relevant phase keys include `supabase_auth_gate`, `supabase_recovery_listener`, `supabase_recovery_readiness_wait`, `supabase_browser_session_bridge`, `supabase_saved_session_revalidation`, `supabase_turnstile_mount`, `saved_conversation_load`, `runtime_attestation_match`, `release_identity_assertion`, `first_room_shell_to_title`, and `normal_room_script_completion`.

No prompt, Send, Council Request, provider call, reboot, keep-warm request, credential, secret or account mutation is needed. Once this one report is available, determine whether the long wait is inside application Auth/session checks or whether those are fast and the dominant delay remains before `run_app()` (Streamlit/script-runner/hosting boundary). Do not optimize or weaken any gate until the measured dominant phase is known.

Strict $0 / verified-Free-only maintained. No paid API, paid fallback, Local Engine, secret, billing, permission, hosting, Cloudflare or Supabase production data changes. G9 remains CLOSED — PASS WITH RECORDED RESIDUALS.
