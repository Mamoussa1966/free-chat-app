# PR #416 — startup telemetry integrity and app-document observer merge

Date: 2026-12-22 (Asia/Riyadh)
Repository: `Mamoussa1966/free-chat-app`
Production branch: `gitops-v0.4-final`

## Production result

PR [#416](https://github.com/Mamoussa1966/free-chat-app/pull/416) was squash-merged.
- Exact tested PR head: `ce6ba15a2f9d9de553b46a9400150b60db27a1d2`.
- Previous Production/base SHA: `00d3eb515867c7d2064694a2ea7e0438231d8129`.
- Merge SHA: `d277244ec935f53d085ac826ec5110df29fe9668`.
- Direct GitHub read-back of protected `gitops-v0.4-final`: exact match to merge SHA.
- Four changed files: `main.py`, `supabase_streamlit_auth.py`, `tests/test_android_update_contract.py`, `tests/test_startup_phase_telemetry.py`.

## Why this was needed

The owner-provided read-only runtime evidence for predecessor SHA `00d3eb5...` reported:
- HOTFIX123 PASS / frozen Provider V22.1; Runtime Match true.
- Supabase Auth gate: 0.0028s / ALLOWED.
- Runtime attestation match: 0.0000s; rebuild: 0.0481s.
- Module import: 0.4295s; module definitions: 0.0015s.
- Room shell render: 0.0977s; first room shell→title call emitted in 0.1541s.
- Saved-history load was DEFERRED; saved-history phase was not a 10-second/25-second synchronous blocker in this report.
- Browser navigation responseStart 542.2ms, DOMContentLoaded 1,499ms, load event 2,905.5ms, first contentful paint 4,204ms; observer was first started at 7,491.6ms. Both app-shell and room-title markers remained PENDING.
- Process birth→module import: 34.797s. This process-age measurement is not equal to browser navigation→first rendered room.
- Script-run count was 0 and first-script timestamp was NOT_PROVEN. The 30-second interval between module-ready and the recorded script-start cannot be assigned to the Auth gate or a real user-visible wait from that report alone.

The separate latest Issue #79 comments record prior root-cause work: PR #412 deferred all saved-history hydration until explicitly requested while retaining full history access and safeguards; PR #407 replaced serial N+1 snapshot reads with owner-scoped batches of at most 10. Those changes were already in Production before #416; no duplicate history-loading change was made here.

## PR #416 correction

1. In `supabase_streamlit_auth.py::_clear_session_data`, preserve only the internal schema-tagged startup timing aggregate across account restore/account switch/logout. All prior-account conversations, prompt state, saved-history state, widgets and old Auth state are still cleared. Only the new Auth state/subject and this non-user diagnostic aggregate survive.
2. In `main.py`, replace the iframe-backed `st.components.v1.html` observer with trusted literal-source `st.html(..., unsafe_allow_javascript=True)` in the app document. This removes the cross-context observer lifetime dependency during Streamlit reruns and allows the same two fixed DOM markers to be observed in the parent app document.
3. Add regression/contract tests for the metrics-preservation/account-clearing behavior and for the app-document observer contract.

The script reads only page navigation/paint clocks, fixed DOM markers and anchor hostnames needed to hide the hosted badge. It does not read or export tokens, cookies, Auth/session data, callback values, email, user input, prompts, conversation content, saved records, or provider payloads. No user/LLM-generated HTML is passed to `st.html`. Streamlit's official docs state that `st.html` is not iframed, ignores JavaScript by default, and executes it only with `unsafe_allow_javascript=True`; the old `st.components.v1.html` API is deprecated:
- https://docs.streamlit.io/develop/api-reference/text/st.html
- https://docs.streamlit.io/develop/api-reference/custom-components/st.components.v1.html

No Auth gate order, Turnstile/recovery readiness, HOTFIX123, runtime release identity, RLS, Supabase schema/migrations, owner scoping, canonical persistence schema, Message→Request→Round, model dispatch or Chairman path was changed.

## Exact-head PR validation

On exact PR head `ce6ba15...`:
- AI Council CI #50925846264: SUCCESS — 1,590 passed / 3 skipped; frozen identity and ZIP/SHA sidecar round-trip PASS.
- Auth sign-in/refresh and PostgREST two-owner isolation #50925846251: SUCCESS — 2 passed.
- Browser Auth login/encrypted restore/account switching + real phone viewport #50925846445: SUCCESS.
- Auth refresh/two-account session renewal #50925846348: SUCCESS.
- Isolated Supabase RLS/two-account isolation #50925846259: SUCCESS.
- Voice browser smoke #50925846319: SUCCESS.
- Android 10 / API 29 signer compatibility #50925846243: SUCCESS.
- The PR-head live deployment-SHA child was skipped as expected for a PR; no hosted Runtime Identity pass was inferred.

## Exact Production post-merge checks

On merge SHA `d277244...`:
- AI Council CI #50928958087: SUCCESS — 1,590 passed / 3 skipped; HOTFIX123 frozen identity and Production Core PASS. Candidate archive SHA-256: `36922701df4c9db74321d2e1331c5ae7cdef492988cdfcf18284e3c9acb3b8be`; sidecar verified and ZIP integrity PASS.
- HOTFIX164.15 validator #50928958102: SUCCESS — 1,590 passed / 3 skipped. Its separate conditional publication child is SKIPPED by its pre-existing strict Bridge final-closure evidence condition; this condition was not bypassed.
- HOTFIX164.16 #50928958218: SUCCESS — full regression and ZIP round-trip.
- HOTFIX164.17 #50928958040: SUCCESS — full regression, Production Core, frozen identity and ZIP/SHA.
- Mobile UI #50928958018: SUCCESS.
- Voice virtual microphone #50928958075: SUCCESS — 2 passed.
- Supabase Preview check #157216458702: SUCCESS.
- Existing Cloudflare Workers Builds check #157216268211: SUCCESS. No Worker file, config, secret, account, billing, route, permission or traffic changed.
- Read-only Production Status Report #50929123794: workflow SUCCESS. Its report label is WARN due historical workflow failures in the report window; it records current-commit CI PASS and zero AI Council CI failures in the last 30 days. This is not a failure of the current Production SHA.

## Hosted runtime / performance remains intentionally open

- Automatic Live Runtime Identity run #50928958064 was still IN_PROGRESS at its wait-for-deployment / live Git HEAD and source-bundle step at this evidence snapshot. Production branch HEAD is verified, but the running Streamlit process is not yet attested to the merge SHA.
- Do not repeat the known anonymous observer, manually reboot Streamlit, send a provider Request, submit a Council prompt, or weaken a security gate.
- A fresh owner-authenticated, read-only advanced Runtime Identity / Copy report from the already signed-in application is the remaining evidence. Require exact checkout `d277244ec935f53d085ac826ec5110df29fe9668`, source `git_rev_parse_HEAD`, Runtime Match=true, complete source bundle, public probe PASS/match, positive `startup_phase_metrics.script_run_count`, and both browser markers no longer PENDING. Then compare navigation→first shell/title with the safe phase metrics to locate the remaining actual bottleneck.
- PR #416 repairs measurement fidelity; it does not prove a numeric startup-speed improvement. Do not equate the 34.797-second process age to user-visible UI delay, and do not attribute any pre-`run_app()` wait to the measured 0.0028-second Auth gate.

## Cost, data and governance

Strict $0 / verified-Free-only, no paid fallback and no provider inference by CI/assistant remain controlling. No provider API calls, paid operation, secret/token/billing/permission change, Production data write, Auth/RLS/database schema change, Cloudflare account/Worker mutation, or manual hosting restart occurred. G9 remains CLOSED — PASS WITH RECORDED RESIDUALS; the owner release decision PUBLIC BETA — GO is unchanged.

Issue #79 continuation comment: https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-7930823807
