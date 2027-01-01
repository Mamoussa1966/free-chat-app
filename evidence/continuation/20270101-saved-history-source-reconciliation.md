# Saved History performance reconciliation — 2027-01-01

## Production binding and governance

- Current protected Production `gitops-v0.4-final`: `7fb29953f1b63255b2b23cd9973900a25702337d`.
- Immutable Acceptance Baseline: commit `0d636f59ba8a79bbe011a4d68d4ba733fda3c646`, blob `0c2958a4c6886a5a169c68c131cd087067b50284`; unchanged.
- Owner in-app Runtime Identity for this Production SHA remains exact-match PASS; HOTFIX123 PASS, Runtime Match=True, complete source bundle and Public Runtime Probe PASS.
- Latest Issue #79 reconciliation comment: [#8285952400](https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-8285952400).

## Last owner-supplied History timing

The performance diagnostic record created after PR #576 records an explicit owner-triggered History load:

| Phase | Duration |
|---|---:|
| Total server load | 12.428 s |
| Owner-scoped ID listing | 1.7262 s |
| Four full snapshot batches | 7.7240 s |
| Four chat hydration batches | 2.9742 s |
| Session merge | 0.0004 s |
| Subsequent visible list renders | 58.6 ms and 75.4 ms |

The four snapshot batch times were 2.8593, 1.7608, 2.1998 and 0.9041 seconds. The four hydration batch times were 0.7056, 0.5565, 0.4111 and 1.3010 seconds. The initiating Streamlit script was classified `RERUN_OR_ABORT_UNCLASSIFIED` because the explicit-load handler invokes `st.rerun()`; the server load itself recorded COMPLETED. The two later list-render measurements show that drawing the list is not the main cost in that sample.

## Current Production source-equivalence check

I fetched source at the PR #576 merge SHA `5b1c3b2bfb19e83bc690b70f2f95a1c1ec0b1da2` and current Production `7fb29953f1b63255b2b23cd9973900a25702337d`. The complete function bodies match byte-for-byte:

- `main.py::_supabase_load_saved_chats()`: 6,114 characters.
- `main.py::_render_sidebar_conversation_history()`: 5,514 characters.
- `supabase_conversation_repository.py::list_ids()`: 3,694 characters.
- `supabase_conversation_repository.py::load_many()`: 4,620 characters.

The repository adapter file itself is unchanged at blob `ade318058b19625f30cb6456847eb3df71c91379`. This proves the same measured code path remains in Production; it does **not** convert the historical owner measurement into a new live test.

## Dependency audit and integrity boundary

The read-only History dependency audit blob `3d8689d22561bda596c06bd97707e1c384995005` documents that full `st.session_state.chats` objects are consumed by:
- Active-room and canonical hydration, including the encrypted active pointer.
- History navigation and selection.
- Voice-media retention and cleanup.
- Durable single-chat and clear-all deletion.
- Backup/export and restore/import.
- Security/platform audits and context compaction.
- Council execution and the canonical Message→Request→Round lifecycle.

The current loader fetches all owner-visible IDs in stable pagination, then loads batches capped at 32; every snapshot is owner/schema/checksum validated before canonical and runtime projections are rebuilt. The dependency audit expressly rejects summary-only or partial `chats` as a quick refactor. Any future split requires explicit Summary and SelectedSnapshot types, a complete ownership/identity handoff, and dedicated regression coverage across every consumer.

## Decision

No History or application source change is justified by the current evidence. The main measured cost is full snapshot transfer plus canonical hydration, while the list-render portion is negligible. Do not increase batch size, parallelize use of the existing repository session, bypass checksum verification, trust unverified titles as canonical content, or change `st.session_state.chats` into summary objects based on this evidence.

PR #584 remains a separate OPEN / DRAFT / UNMERGED test-only Resource Timing diagnostic. It is not a production fix and does not justify modifying the composer or Streamlit.

No production app or repository source changed. No Supabase data/schema/Auth/RLS, encrypted pointer, voice media, backup, delete, provider, Chairman, Send, secrets, billing, Cloudflare, permission or hosting setting was modified. No provider/API inference, paid operation, database write, manual workflow dispatch, or Streamlit reboot occurred. Strict $0 preserved.
