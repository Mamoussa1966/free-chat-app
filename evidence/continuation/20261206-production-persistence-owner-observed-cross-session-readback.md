# Production Persistence — owner-observed cross-session readback

Date: 2026-12-06 (Asia/Riyadh)
Production branch: `gitops-v0.4-final`
Production HEAD rechecked before recording: `2784666b540ba8c929cc63a640602e52e54fbbca`
Verification mode: owner-performed, read-only browser observation on existing Production conversation data.

## Owner-reported result

The owner submitted the following explicit result in ChatGPT:

- Session 1: **PASS**
- Independent session 2: **PASS**
- Message/transcript match: **PASS**
- No message was sent.
- No deletion or modification was performed.

This is recorded as an **owner-attested read-only cross-session readback PASS**. The assistant did not access the owner's browser, inspect browser network traffic, or independently witness the two sessions; the evidence provenance is the owner's explicit report. No screenshot, conversation content, account identifier, cookie, token, or personal data was requested or retained.

## Combined evidence

Prior read-only Production database inspection of `public.council_conversations` in Supabase project `wzhsilufajemyqtednie` found:
- Two existing conversation rows under one owner group.
- 34 canonical Messages (17 user + 17 assistant), 17 Requests, 17 Rounds.
- Zero user Messages without a matching Request.
- Zero Requests without a matching user Message.
- Zero Rounds without the complete Message→Request parent chain.
- All 17 Requests `COMPLETED`; all 17 Rounds `COMPLETED`.
- Zero nonterminal Requests, zero `STARTED`/`RUNNING` Rounds, and zero missing `finished_at`.
- RLS enabled with owner-scoped policies; read-only source review found saved-history loading uses authenticated GET/list/load operations.

Together with the owner's explicit two-session result, this closes the requested Production persistence acceptance criterion for existing saved data: canonical Message→Request→Round linkage is present in Production, and the same existing conversation was reported visible and matching in two independent authenticated sessions.

## Acceptance status

**Production Persistence — PASS / CLOSED (owner-attested cross-session readback).**

Scope is limited to the existing records and the observed owner-scoped readback. This does not assert a fresh canary insert, a newly created conversation's save lifecycle, or an independently captured browser/network trace.

## Safety and cost

- No Production row was inserted, updated, or deleted by this verification.
- No message was sent.
- No Auth/RLS/secret/permission/Worker/billing/provider configuration changed.
- No workflow was dispatched; no deployment or paid action occurred.
- No AI provider API was called.
- Production HEAD remained `2784666b540ba8c929cc63a640602e52e54fbbca`.
- G9 CLOSED — PASS, Auth Refresh PASS, and owner release decision **PUBLIC BETA — GO** remain preserved.
