# Durable storage and mobile acceptance gate

## Durable lifecycle checkpoints — deployed
Application-side Message → Request → Round checkpoints are merged and present in the current production source.

- Implementation PR: [#110 — Add durable Round checkpoints and real phone UI acceptance](https://github.com/Mamoussa1966/free-chat-app/pull/110), merged on 2026-11-11.
- Merge commit: `b4883ff5f33aa721c42909a2b09f2b2f2baf8325e8`.
- Current production HEAD: `487fd1d24d8cac2180a76102725ef4c5a8e07569`, independently confirmed as a descendant of that merge commit (9 commits ahead, 0 behind).
- The runtime persists the validated canonical Message/Request/Round chain as STARTED before provider dispatch, and persists completed Round state/results before another Round begins.
- When authenticated Supabase persistence is enabled, missing owner-scoped checkpoint acknowledgement fails closed. It prevents provider dispatch or the next Round and records a failed canonical Request checkpoint on a best-effort basis.
- Session-only behavior remains unchanged when authenticated Supabase storage is not enabled.

## PostgreSQL terminal-state monotonicity — deployed
Migration `20261110091030_enforce_terminal_request_round_lifecycle.sql` is applied to production project `wzhsilufajemyqtednie` and recorded as migration `20261110091030`.

- Terminal Request.state and Round.status cannot be removed, downgraded to RUNNING, or rewritten to another terminal state.
- Non-terminal → terminal transitions are allowed; idempotent re-saving of the same terminal state is allowed.
- The trigger function uses an empty search path, schema-qualified built-ins, and no SECURITY DEFINER escalation. Direct EXECUTE is revoked from PUBLIC, anon and authenticated.
- Existing owner/RLS/identity validation remains active.

## Database validation
- Local isolated Supabase migration reset and pgTAP suite: 37 tests passed.
- Production metadata confirms both row-guard and terminal-lifecycle triggers are enabled.
- Transaction-scoped production downgrade probes for one terminal Request and one terminal Round were rejected with SQLSTATE `23514`; canonical JSON hash was unchanged.
- Production row totals were unchanged after the probes: one conversation, 32 messages, 16 Requests and 16 Rounds.

## Phone-viewport browser acceptance — PASS
The real Streamlit `main.py` entrypoint was exercised locally by Playwright at 390 × 844 with no Supabase Auth configuration, provider credentials, voice permissions, or outbound AI calls.

The acceptance covers:
- History / clear / backup control ordering.
- Independent new-chat action and success notice.
- Visible multiline composer batching text, attachments and submit event in one Streamlit form.
- Harmless local text submission displayed in the user-message transcript, followed by composer clearing.
- No document/body horizontal overflow.

Evidence:
- PR #110 exact-head mobile workflow: [run #42788914829](https://github.com/Mamoussa1966/free-chat-app/actions/runs/42788914829).
- Follow-up UI-only conversation-history PR mobile smoke: [run #46446641797](https://github.com/Mamoussa1966/free-chat-app/actions/runs/46446641797).

## Composer limit and collapsed audit defaults — code/unit coverage
Current production source defines `MAX_PROMPT_CHARS=20,000`, computes live character count and remaining characters, marks text above the limit as not submittable, and rejects over-limit text before continuation/Request allocation or provider dispatch.

Automated unit/source tests in `tests/test_council_mobile_ux.py` cover:
- Exact 20,000-character input is accepted by the composer readiness function.
- 20,001 characters is over limit and not submittable.
- Character count and remaining-count presentation exists.
- Heavy technical audit panels default to collapsed (`expanded=False`).

Important qualification: these checks are automated code/unit assertions. The 390 × 844 Playwright smoke is a simulated phone viewport; it is **not a physical Android Chrome acceptance** and does not independently prove touch behavior on the user's handset.

## Remaining physical-device acceptance
- [ ] Actual Android Chrome smoke: confirm the deployed app opens, the composer accepts multiline text and the 20,000-character counter/limit behaves as expected, and heavy audit panels start collapsed. No provider call or production-data mutation is required for this check.
- Do not repeat the already-passing Auth, backup/restore, voice, provider or HOTFIX164.30 closure tests merely to create new logs.
