# PR #407 — batched saved-history startup hydration and Production merge

Date: 2026-12-21
Repository: `Mamoussa1966/free-chat-app`
Production branch: `gitops-v0.4-final`

## Owner-supplied exact-Production measurement

The authenticated Runtime Identity report for predecessor Production SHA `c39d1ff8f627df176687ff6d8704562746f32aa9` matched `git_rev_parse_HEAD`, HOTFIX123, Runtime Match, complete source bundle and public runtime probe. Its populated telemetry isolated the measurable in-app delay:
- `saved_conversation_load`: 25.7222 seconds.
- `first_room_shell_to_title`: 25.8575 seconds from `run_app()` entry.
- Auth gate: 0.0019 seconds; ALLOWED.
- Saved-session revalidation: 0.0 seconds; SESSION_VALID.
- Recovery listener: 0.0005 seconds; READY.
- Browser-session bridge: 0.0003 seconds; RETURNED.
- Module ready to `run_app()`: 53.897 seconds, a separate pre-app boundary not addressed by this patch.

This disproved the idea that the in-app Auth/recovery checks caused the 25.7-second saved-history delay.

## Root cause

At Production `c39d1ff...`, `_supabase_load_saved_chats()` fetched all owner-scoped conversation IDs, then issued a serial `repository.load(owner, conversation_id)` GET for each full canonical snapshot. That was an N+1 network pattern, adding one round trip per saved conversation.

## Implemented correction

PR [#407](https://github.com/Mamoussa1966/free-chat-app/pull/407) adds bounded canonical snapshot batch loading:
- Existing paginated owner-scoped ID listing remains unchanged, with no total-history cap.
- `SupabaseConversationRepository.load_many(owner, ids)` limits each batch to 10 IDs.
- Standard application IDs are fetched in one owner-filtered PostgREST `in.(...)` GET per batch.
- Returned snapshots are re-ordered to the caller's original ID order.
- Existing canonical schema, exact-ID, authenticated-owner and SHA-256 checksum checks remain in force.
- Unusual legacy IDs use the exact-ID path; IDs omitted by a compound response are confirmed with exact-ID reads so server caps/concurrent deletion do not silently omit rows.
- Startup processes one batch at a time, keeping temporary full-snapshot memory bounded.
- Regression coverage checks bounded batching `[10, 10, 1]`, ordering, owner scope, legacy IDs, server page-cap fallback, invalid duplicate/oversized batches and absence of per-ID startup reads.

No Auth gate, recovery listener, encrypted-session, RLS, canonical persistence schema, provider, Chairman, Request/Round, or security control was weakened.

## PR and merge provenance

- PR #407 exact reviewed head: `769afbd971726d72645f433b02ddbbc9ce969868`.
- Exact base before merge: `c39d1ff8f627df176687ff6d8704562746f32aa9`.
- Changed files: `main.py`, `supabase_conversation_repository.py`, `tests/test_startup_phase_telemetry.py`, `tests/test_supabase_conversation_repository.py`, `scripts/test_backup_restore_live.py`.
- No unresolved review threads; no submitted reviews; active Production ruleset required `CI / regression-and-package`, squash-only, no bypass actors.
- PR #407 squash-merged with exact-head guard; merge commit: `6754efed7e2d08c48318b27a79f7cd7657abfad8`.
- Direct GitHub Production branch read-back equals `6754efed7e2d08c48318b27a79f7cd7657abfad8`; PR is CLOSED / MERGED.

## Exact PR-head tests

On `769afbd...`:
- AI Council CI / regression-and-package: SUCCESS.
- Isolated live backup/restore two-account acceptance: SUCCESS.
- Supabase Auth live acceptance: SUCCESS.
- Supabase RLS database tests: SUCCESS.
- Mobile phone viewport: SUCCESS.
- Voice virtual-microphone: SUCCESS.
- Public Streamlit shell: SUCCESS.
- The initial earlier-head test-project CAPTCHA attempt failed closed before synthetic writes. A follow-up used the existing official deterministic Turnstile Test widget token flow; final exact-head backup/restore passed. CAPTCHA was never disabled or bypassed.

## Post-merge Production verification

On exact Production SHA `6754efed7e2d08c48318b27a79f7cd7657abfad8`:
- AI Council CI run `50866083424`: SUCCESS; 1,583 passed / 3 skipped; production core PASS; release ZIP/SHA verified; artifact `17466581574`, digest `sha256:323097de6b8b5c41d6c926bb7f5bc5a41433b0b2c137aa4ebf536ef9408e89c2`. Candidate ZIP SHA-256 `5ea7b5ccdd3e149093db19afd749ca01f038991e3568a67cd653acf0a8c73f08`.
- HOTFIX164.17 run `50866083208`: SUCCESS; 1,583 passed / 3 skipped; version contract, scope guards and ZIP round-trip PASS; artifact `17464574494`.
- HOTFIX164.15 run `50866083190`: validator SUCCESS; 1,583 passed / 3 skipped. Its conditional publication child remains SKIPPED by the strict Bridge final-closure gate.
- Mobile run `50866083235`: SUCCESS.
- Voice run `50866083270`: SUCCESS.
- Supabase Preview: SUCCESS.
- Existing Workers Builds integration `ai-council-cloudflare-canary`: SUCCESS.
- Read-only Production Status Report: SUCCESS.

The separate automatic anonymous runtime-SHA observer run `50866083255` is still in progress waiting for Streamlit deployment verification. It was triggered automatically by the Production push; no manual dispatch or retry was issued. Its result is not assumed to be PASS. This is the known anonymous public observer, not an owner-authenticated report and not an authorization to repeat it.

## Safety / cost

Strict $0 / verified-Free-only. No provider API calls, inference, paid service, secrets, billing, permission, Production Supabase data/Auth/RLS, hosting setting, or manual Cloudflare configuration/traffic changes. No Streamlit reboot. G9 remains CLOSED — PASS WITH RECORDED RESIDUALS; PUBLIC BETA — GO unchanged.

## Issue #79

Continuation comment: https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-7921979632

## Acceptance interpretation

The N+1 saved-history source bottleneck is corrected and all core post-merge regression/package, Auth/RLS, mobile, voice, release, Supabase Preview and Workers Builds checks pass. The measured 25.7222-second phase should be re-measured only from an owner-authenticated report or another already authorized trusted source. The 53.897-second pre-`run_app()` interval remains a separate boundary and is not addressed by PR #407. Do not claim a numerical latency reduction until a fresh measurement proves it.
