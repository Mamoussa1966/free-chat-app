# Production persistence — read-only database reconciliation

Date: 2026-12-06 (Asia/Riyadh)
Repository: `Mamoussa1966/free-chat-app`
Production branch: `gitops-v0.4-final`
Verified Production HEAD: `2784666b540ba8c929cc63a640602e52e54fbbca`

## Production source state

- PR #163 is already CLOSED / MERGED at `2784666b540ba8c929cc63a640602e52e54fbbca`.
- PR #163 scope is limited to `main.py` and `tests/test_council_mobile_ux.py`; the compact Arabic runtime-commit copy control and its regression test are already in Production.
- All six automatic post-merge push workflows on the exact merge commit completed SUCCESS: AI Council CI run `47637960252`; HOTFIX164.15 run `47637960420`; HOTFIX164.16 run `47637960131`; HOTFIX164.17 run `47637960140`; Mobile UI run `47637960057`; Voice virtual-microphone run `47637960086`.
- No repeat merge or duplicate release action was necessary.

## Read-only Production database observations

Project: `ai-council-storage-prod`
Project ref: `wzhsilufajemyqtednie`
Supabase status: `ACTIVE_HEALTHY`
Table: `public.council_conversations`

Read-only metadata confirmed:
- Row-level security is enabled.
- The table has two existing rows; these were not selected or modified.
- Columns include `conversation_id`, `owner_id`, `canonical_record` (jsonb), and `checksum`.
- Owner-scoped RLS policies exist for SELECT, INSERT, UPDATE and DELETE. Their policy expressions bind `owner_id` to `auth.uid()`.
- The `council_conversations_guard_row` trigger runs before INSERT/UPDATE.
- The `council_conversations_terminal_lifecycle_guard` trigger runs before UPDATE.

Aggregate inspection returned counts only; it did not return conversation content, owner IDs, or row identifiers:
- Conversation rows: 2
- Total canonical messages: 34 (17 user messages, 17 assistant messages)
- Total canonical requests: 17
- Total canonical rounds: 17
- User messages without a matching Request: 0
- Requests without a matching user Message: 0
- Rounds without the complete matching Message→Request parent chain: 0
- Conversation rows with at least one Message→Request→Round chain and no broken expected parent links: 2 of 2

The assistant-message records have no `request_id`; these were correctly excluded from the user-message-to-Request orphan test. No content or personal identifiers were exposed.

## Acceptance interpretation

**PASS — production database contains durable canonical Message/Request/Round records with valid expected parent linkage in both existing conversation rows.**

**NOT YET PROVEN — an independently authenticated second session can read back the same newly persisted canary snapshot.** The SQL metadata/aggregate inspection does not establish Auth-session continuity or PostgREST owner-scoped readback from a second signed-in session. Therefore the overall Production distinct-session persistence gate remains **PARTIAL / NOT CLOSED**, not FAIL.

## Why the current live workflow was not dispatched

The existing `.github/workflows/supabase-production-auth-acceptance.yml` routes its `auth-postgrest` phase to `scripts/test_supabase_auth_postgrest_live.py`. That shared script creates a temporary canonical conversation row and deletes it in a `finally` cleanup. Its docstring expressly says not to run it against a Production project containing customer data. The current Production table has two rows, so the old temporary-row workflow is not an acceptable Production probe.

The shared script also imports `TEST_TURNSTILE_SITE_KEY` from `scripts/test_auth_refresh_live.py`; that key is explicitly documented as being for the isolated Test project only. It must not be used to authenticate against Production CAPTCHA. No Production workflow was dispatched.

## Safe next canary design (not executed)

A dedicated Production canary must be append-only:
1. Use an owner-confirmed, dedicated Production canary Auth identity with no customer conversations.
2. Acquire fresh CAPTCHA tokens using the Production public Turnstile site key through an approved protected Actions variable/secret; never use the Test site key.
3. Sign into the same canary identity independently in two separate Auth sessions; separately sign in the second preapproved owner identity for the negative isolation check.
4. Generate one unique `prod-persistence-canary-<UUID>` conversation ID and confirm it is absent before insertion.
5. Use the existing insert-only `restore_if_absent()` path, not `save()`/upsert. Persist a synthetic user Message, its Request, and its Round. Do not invoke a model/provider.
6. Read the same canary ID through the second authenticated session; assert the complete Message→Request→Round linkage, stable checksum, and identical canonical payload. Verify the second owner cannot read or list it.
7. Never UPDATE or DELETE the canary row. Keep its synthetic marker permanently and export only sanitized evidence (canary ID, checksum, timestamps, boolean outcomes); never export tokens, passwords, emails, owner UUIDs, or conversation content.

Preconditions still required before a Production write: confirmation that the configured Production identity is a dedicated canary account, and secure availability of the Production Turnstile site key to the protected workflow. The current repository workflow does not yet pass that Production site key to the script. This note does not claim owner authorization for a permanent synthetic row or for secret/workflow configuration changes.

## Safety and project status

- This reconciliation used read-only Supabase project/table/migration/SQL metadata.
- No production database row was inserted, updated, or deleted.
- No Auth/RLS setting, secret, permission, Worker, billing, or provider configuration changed.
- No provider API call, paid operation, deployment, workflow dispatch, or test rerun occurred.
- G9 CLOSED — PASS and Auth Refresh PASS remain preserved.
- Owner release decision remains **PUBLIC BETA — GO**. Technical evidence for distinct-session Production readback remains partial / unverified.
