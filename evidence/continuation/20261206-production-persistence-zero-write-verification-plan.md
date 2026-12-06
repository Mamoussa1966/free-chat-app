# Production persistence — zero-write, existing-record verification plan

Date: 2026-12-06 (Asia/Riyadh)
Production branch: `gitops-v0.4-final`
Verified Production HEAD: `2784666b540ba8c929cc63a640602e52e54fbbca`
Evidence-only branch: `evidence/acceptance/20261202-1a9af6d-live-gate-review`

## Owner condition

The owner agreed to a Production persistence probe only if it is necessary, expected to return a positive result, and carries no risk. This is conditional authorization, not an unconditional authorization to create permanent Production data.

A permanent synthetic row is not zero-risk: even append-only insertion changes the live database and leaves a durable object behind. Therefore no synthetic row will be inserted under this condition. No update/delete probe, cleanup, migration, secret/variable change, Auth/RLS change, or provider call is authorized by this note.

## Additional read-only Production findings

Read-only aggregate SQL on `public.council_conversations` returned:
- Two stored conversation rows belong to one distinct owner group (two rows for that owner); no owner identifiers were selected or exported.
- All 17 stored Requests have state `COMPLETED`.
- All 17 stored Rounds have status `COMPLETED`.
- Zero Requests are nonterminal.
- Zero Rounds are `STARTED` or `RUNNING`.
- Zero Rounds lack `finished_at`.

The earlier aggregate reconciliation remains valid: 34 canonical Messages (17 user + 17 assistant), 17 Requests, 17 Rounds; zero user Messages missing a matching Request; zero Requests missing a matching user Message; zero Rounds missing the full Message→Request parent chain. Both conversation rows contain linked canonical history.

## Read-only application path reviewed

On current Production source `2784666b540ba8c929cc63a640602e52e54fbbca`:
- `_supabase_load_saved_chats()` uses authenticated `repository.list_ids()` and `repository.load()` to retrieve owner-visible history, then hydrates Streamlit session state. It does not call remote save/delete.
- `SupabaseConversationRepository.list_ids()` and `load()` issue PostgREST `GET` requests.
- Startup reconciliation only remotely saves when stale `STARTED` Round records are eligible for repair. Current Production aggregate results show zero `STARTED`/nonterminal Requests or Rounds and no missing `finished_at`; therefore the inspected existing records do not meet the stated repair condition.
- Selecting an already loaded conversation changes local Streamlit session selection and reruns the app. Do not press send, delete, clear, restore, projection repair, or any other mutating control during this verification.

This supports a lower-risk verification path: open the same existing owner-owned conversation in two independent browser sessions, both signed into the account that owns the existing Production rows, and confirm that the same existing conversation and transcript load in both sessions. No synthetic row or content mutation is necessary. This does not by itself prove the historical moment at which the original records were first saved; it proves current owner-scoped readback from two independent authenticated sessions.

## Exact read-only verification procedure

1. In the normal browser session, sign in using the same account that owns the existing two saved Production conversations. Open the conversation-history list and select one of the existing conversations. Do not send a message.
2. Open a separate Chrome Incognito window (or another independent browser profile) and sign in to the same account using the ordinary app CAPTCHA. This creates a separate authenticated browser session; no credentials or CAPTCHA tokens should be copied into chat.
3. Wait for the saved history list to load. Open the same already-existing conversation. Confirm the transcript is visible and the message count matches the first session.
4. Do not use Send, Delete, Clear, Restore, Repair Bridge Projection, or any provider/model action. Simply viewing the saved conversation is the test.
5. Record only sanitized booleans and counts: two independent sessions used; same existing conversation visible; same transcript/message count; no Send/action; no row created/updated/deleted. Do not share conversation content, owner UUIDs, access/refresh tokens, passwords, email addresses, or cookies.

## Result classification

- Current Production database structure, durable canonical records and expected Message→Request→Round parent linkage: **PASS**.
- Current Production final Request/Round lifecycle states: **PASS**.
- Automated authenticated independent-session Production readback: **NOT YET RUN**. This assistant has no access to the owner's signed-in browser sessions; no claim of that test's success is made.
- The remaining verification can be performed by reading only the existing records in two independent sessions. It avoids a permanent synthetic row and all database writes/deletes.
- The previous append-only canary proposal is superseded as the preferred next step under the owner's zero-risk condition. It must not be used unless the owner explicitly changes the risk condition after seeing the exact residual risk.

## Safety / cost

No Production row was inserted, updated or deleted. No Auth sign-in was performed by this assistant. No Auth/RLS/secret/workflow variable/permission/Cloudflare/billing/provider setting was changed. No workflow was dispatched or rerun. No provider call or paid operation occurred. Production HEAD remains `2784666b540ba8c929cc63a640602e52e54fbbca`; all code in this note is documentation on the evidence-only branch. Owner release decision remains **PUBLIC BETA — GO**; technical evidence is PASS for existing database linkage and PARTIAL for independent-session readback.
