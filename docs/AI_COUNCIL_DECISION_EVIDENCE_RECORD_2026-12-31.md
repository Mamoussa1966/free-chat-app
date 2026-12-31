# Chairman Decision Evidence Record — 2026-12-31

## Purpose
Improve inspection of the final Chairman judgment without another model call, participant retry, external lookup, or change to the saved Chairman answer.

## Runtime contract
- The authoritative answer remains the existing persisted `synthesis.chairman` result. This feature does not rewrite its summary, findings, recommendations, or participant response bytes.
- `build_council_chairman_decision_evidence_record` is a deterministic local projection of a `READY` Chairman result reconstructed when the saved Request is rendered. No database field, write, migration, or persistence path is introduced.
- Each finding links to application-issued source IDs, parser-validated source-local excerpts, provider/model identity, context classification, and the source response SHA-256 already captured by Chairman synthesis.
- The record SHA-256 fingerprints the projection; it is not a scientific correctness certificate.
- A quote establishes only that the text appeared in a participant response. Participant citations/URLs remain unverified unless the separate explicit manual source-verification workflow retrieves and checks the source.

## Context and corroboration
- `SAME_ROUND_PEER_ISOLATED`: participant received frozen pre-Round context without other participant answers from this Request. This supports comparison of blind first-pass analyses, not independent external corroboration.
- `PEER_REVIEW_INFORMED`: response was revised after peer material was supplied. It is useful review, not blind confirmation.
- `SHARED_CONTEXT_POSSIBLE`: prior participant material may have been present; agreement is qualified.
- `INDEPENDENCE_NOT_PROVEN`: dispatch evidence is insufficient.
These labels come from application-owned dispatch metadata and the application-generated peer-review receipt. Agreement between model outputs never becomes external factual verification.

## Independent Auditor retirement
The post-Request Independent Auditor worker, process-local panel, one-second poll fragment, and optional Crossref metadata lookup attached to that sidecar are removed from the live request/answer-room path. The report did not influence the Chairman result and was process-local rather than authoritative Request evidence.

The historical `council_independent_auditor.py` source and its standalone unit tests remain for frozen-release and historical compatibility; production `main.py` no longer imports, schedules, renders, or polls them. Historical `independent_auditor` fields already in saved Requests are left untouched. The separate explicit Phase 6 manual source-verification workflow remains unchanged. The Crossref discovery module and pure safety tests remain in the repository but are not invoked by the live app.

## Preserved invariants
- No new provider calls; the existing single Chairman final synthesis remains unchanged.
- No participant follow-up, re-answer, retry, or extra Round.
- No network request, Crossref lookup, paid API, paid fallback, Local Engine, secret, key, billing, or account change.
- No Request/Round schema, persistence lifecycle, participant text, or Chairman result mutation.
- Existing Chairman parser checks, exact quote validation, source fingerprints and manual source-verification safeguards remain.

## Acceptance tests
1. Parallel frozen context is classified as same-Round peer-isolated.
2. Shared prior context is never described as isolated convergence.
3. Peer-review revisions require a matching application-generated receipt and are marked peer-informed.
4. Decision evidence records bind findings and quotes to known source IDs and 64-hex response fingerprints.
5. Unbound source references downgrade only the evidence record to PARTIAL and suppress invalid quotes.
6. Record generation is deterministic with no provider/network dispatch.
7. Auditor and Crossref sidecar are absent from the live request/answer-room path.
8. Manual explicit source verification remains available.

## Owner-approved product objective and explicit non-goals

The user-approved objective is a separate, collapsible section immediately below the final Chairman answer, titled **"كيف بُني هذا الحكم؟"**. It may display only:
1. The participant/source names the Chairman actually relied on.
2. Verbatim excerpts from those participants' original saved responses, without paraphrase.
3. Disagreements the Chairman explicitly identified.
4. Limitations, unresolved questions, or points the Chairman explicitly left open.

The evidence section is a read-only explanation of provenance, not a second judgment. It must never rewrite, append to, summarize over, or otherwise alter the canonical final Chairman answer. Every displayed excerpt must remain bound to the exact application-issued source ID and parser-validated source text. Missing, ambiguous, unbound, or invalid provenance must be omitted or explicitly marked unavailable; never synthesize a quote or infer that a participant supported a finding when the Chairman did not link that source.

**Hard non-goals (explicit owner rejection):**
- No Chairman-generated participant review requests, participant follow-up calls, re-answering, peer-review revision pass, extra round, retry, or new dispatch mode.
- No changes to participant prompts, model selection, concurrency, progressive Chairman execution, Chairman call count, token/time budgets, provider cascades, or participant answer bytes.
- No extra Gemini/provider calls, external lookups, Crossref calls, cost, quota use, paid API/fallback, or Local Engine.
- No new DB schema, migration, persistence writes, secrets, account, Auth/session, RLS, Cloudflare, billing, or permission changes.
- The Independent Auditor sidecar is retired from the live path because it does not serve this approved evidence-ledger objective. Historical source modules and saved historical fields may remain for compatibility; do not erase historical records or repurpose the Auditor as the evidence ledger.

The user explicitly delegated creation, merge, and deployment for this objective, subject to all project governance and exact-head acceptance gates. Delegation is not permission to broaden the objective or reintroduce previously rejected participant-review behavior.


## Owner clarification — how the evidence ledger relates to ChatGPT moderation (2027-01-01)

The owner reiterates a separate workflow: ChatGPT, in the owner's ongoing ChatGPT conversation, is to act as an **external moderator** when the owner supplies participant answers, preparing an evidence-grounded synthesis for review. The assistant must preserve original answers and attribution, separate participant claims/agreement/disagreement from independently verified facts, cite material external findings, and label uncertainty. It cannot claim automatic access to the Streamlit room or the personal ChatGPT conversation.

This external moderator role is distinct from the in-app Decision Evidence Ledger implemented by PR #572:
- the in-app ledger is read-only provenance for the Chairman's already completed judgment;
- the external moderator's evidence review is a separate conversation workflow;
- neither one should re-enable the retired Independent Auditor, alter participant answers, modify the canonical Chairman answer, or create participant follow-up rounds/extra model calls.

The potential Sign in with ChatGPT / remote-hosted access request remains unresolved and is not a prerequisite to the external moderator workflow. No OAuth, Responses API, paid API, paid fallback or user-plan quota consumption is enabled. See AI_COUNCIL_OWNER_MODERATOR_AND_EXTERNAL_ACCESS_2027-01-01.md.
