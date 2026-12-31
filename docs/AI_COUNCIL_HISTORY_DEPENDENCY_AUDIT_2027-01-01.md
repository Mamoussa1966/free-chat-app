# AI Council — Saved History dependency audit (2027-01-01)

## Scope and source state

- Audited production application source at `01a9173ac16e11741f70e320890b01e2f49eee8b` (application-source parent: `1609413e93c9a81ddbdb5a66b40137b7dc6a36e9`).
- Reviewed `main.py`, `conversation_history.py`, `conversation_store.py`, `supabase_conversation_repository.py`, the existing history and telemetry tests, and the saved-history loading, export/backup, import/restore, deletion, active-selection, voice-media, and security-audit code paths.
- This document records a read-only dependency audit. It does not propose changing how saved History is loaded in this PR.

## Dependency map for `st.session_state.chats`

1. **New conversation and identity continuity.** `_start_new_chat_session_state()` retains existing chats while inserting a new empty chat and checking chat/conversation/session identity collisions. `_init_state()` reconstructs the active room from the authenticated encrypted active pointer only after matching the current Auth user. `_active_chat()` expects the selected chat object and rebuilds canonical/runtime identity and indexes.
2. **History navigation.** `_render_sidebar_conversation_history()` derives the full saved list from chat objects, renders each title/caption, and changes `active_chat_id` on selection. It persists the active pointer through `_active_chat_without_initialization()`.
3. **Voice data retention.** `_cleanup_voice_media_after_chat_delete()` scans retained chat messages for voice references before pruning in-memory audio blobs and rotating the recorder widget nonce. Partial chat projections could orphan or prematurely discard audio.
4. **Deletion.** Individual deletion first confirms the owner-scoped remote delete; only then does it remove the local chat, persist the replacement active pointer and clean associated voice media. Clear-all iterates the chats and preserves the local list if durable deletion cannot be confirmed.
5. **Backup and export.** `_collect_conversation_backup_source()` in Supabase mode lists owner-scoped IDs and loads each full snapshot, checking ownership. In local-cache mode it deep-copies full chat objects and attaches a sanitized presentation projection. The JSON backup/export path consumes canonical and presentation state.
6. **Restore/import.** Restore validates the backup contract, checksums and Message→Request→Round references, inserts only missing owner records, reloads and revalidates each restored snapshot, then merges the restored chat projections into the existing `chats` list without replacing pre-existing conversations.
7. **Security and platform audits.** `security_audit()` receives the complete chat list; context compaction and technical/platform audits consume the selected chat and related canonical projections.
8. **Council execution.** The message-send and request-render paths obtain the active full chat object. The canonical Message→Request→Round lifecycle, participant outputs, Chairman output and timeline/render projections all depend on the same active chat identity.

## Current History loading contract

- Room startup does not hydrate the full saved-history collection. The owner opens **📚 سجل المحادثات** and explicitly clicks **تحميل سجل المحادثات المحفوظة**.
- The repository lists every owner-visible ID using stable pagination, then loads bounded batches of at most 32 full canonical snapshots.
- Each snapshot is owner/schema/checksum validated before canonical and compatibility/runtime projections are rebuilt and merged into the session.
- A completed server load is followed by `st.rerun()`; the subsequent visible list render is a distinct phase. The owner-supplied telemetry recorded the server load at 10.8679 seconds, including ID listing (1.2014 seconds), snapshot batches (6.6120 seconds), hydration (3.0507 seconds) and merge (0.0004 seconds). The enclosing run was classified `RERUN_OR_ABORT_UNCLASSIFIED`, and the report did not include `saved_history_list_render`; therefore it is not evidence of a completed visible list render.
- The existing test `test_saved_history_startup_batches_ids_and_never_loads_each_conversation` asserts full owner-scoped hydration in bounded batches and identity preservation. Existing repository tests assert owner isolation and checksum integrity.

## Decision

**Do not replace `st.session_state.chats` with lightweight summary records or load selected snapshots only in this change.** The active execution, deletion, voice cleanup, security, backup/export and restore paths demonstrably expect complete chat objects. A partial-history refactor requires a separate architecture with explicit summary and selected-snapshot types, an audited ownership/identity handoff, and dedicated regression coverage for all consumers above. It must not be mixed into the Runtime Identity instrumentation PR.

No conversation records, IDs, messages, Requests, Rounds, checksums, ownership/RLS rules, Auth/session recovery, encrypted active pointer, voice data, provider behavior, Chairman call count or Send behavior were changed during this audit. Strict $0 remains mandatory.