# Owner Mandate — Council Moderation, Performance Safeguards, and External Access Requests

**Record date:** 2027-01-01 (Asia/Riyadh)  
**Production checkpoint reviewed:** fa678fbf9a16b9b5ca81f70d7481ad070a439ef7 on protected branch gitops-v0.4-final  
**Immutable Acceptance Baseline:** 0d636f59ba8a79bbe011a4d68d4ba733fda3c646  
**Latest Issue #79 continuity comment retained:** 8263787509

This is a continuity record, not an application feature specification or authorization to alter providers, secrets, billing, or production configuration.

## 1. Owner-approved ChatGPT moderator role

The owner reiterates a prior request for ChatGPT, in the ongoing ChatGPT conversation, to act as an external moderator of AI Council outputs: receive the answers produced by the selected models, examine them, and prepare an evidence-grounded synthesis/summary for the owner's approval.

Operating contract:

1. Use only participant answers, model/provider metadata, Chairman output, source material, and other evidence actually supplied or made available in the current task. Do not imply access to the private Streamlit room, its database, other users' chats, or this personal ChatGPT thread from inside AI Council.
2. Preserve original participant answers and attribute statements to the correct provider/model. Do not silently rewrite an answer or merge two participants' words into a fabricated quotation.
3. Produce a structured synthesis that separates: (a) claims made by each participant, (b) agreement between participants, (c) disagreement, (d) independently verified facts with traceable sources, (e) unverified or unsupported claims, (f) assumptions, confidence limits, and unresolved questions.
4. Agreement between models is not proof. An excerpt establishes that a participant wrote those words; it does not establish that the claim or external reference is true.
5. Use external sources or calculations only where appropriate to the user's specific task. Cite each material external factual claim. Distinguish documentary verification, reproducible calculation, and participant opinion.
6. Do not invent source references, exact quotations, model actions, or verification status. If the original transcript or source evidence is missing, request only the specific missing evidence needed.
7. The final evidence-grounded synthesis is submitted for the owner's review/approval; do not label it owner-approved before that approval occurs.

**Scope distinction:** This ChatGPT moderator role is an interaction in this ongoing ChatGPT conversation. It is not an existing in-app AI Council seat, not an extra Chairman invocation, and not an automatic integration with the user's personal ChatGPT session. A transcript/export or answer text must be supplied to this conversation unless a separately approved, supported integration is later established.

## 2. Distinction from the in-app Decision Evidence Ledger and retired Auditor

- The in-app section **«كيف بُني هذا الحكم؟»** is a local, read-only provenance display below the completed Chairman answer. It reports Chairman-linked participant/source names, saved excerpts, Chairman-stated disagreements, and stated limitations/open questions.
- That ledger does not independently validate the truth of engineering/scientific claims and does not itself make ChatGPT this external moderator.
- The Independent Auditor sidecar remains retired from the live path as recorded by PR #572. Do not re-enable it, repurpose it, or treat its historical fields as the moderator function.
- No participant follow-up/revision rounds, additional Chairman call, second participant pass, extra Request/Round, or additional provider/network call is authorized by this role clarification.

## 3. External product-access request — unresolved recipient and evidence

The owner recalls previously asking about enabling AI Council to use ChatGPT/Google-related capabilities and says the requested party had not replied. The owner supplied historical assistant text describing two materially different topics:

- A possible official **Sign in with ChatGPT / ChatGPT plan usage** route for a third-party open-source application, which is not a way to connect AI Council directly to this personal ChatGPT conversation. Any remote-hosted application access was described as requiring separate OpenAI eligibility/approval.
- A separate reference to a request being sent to **Google**. However, the pasted assistant's alleged acknowledgement explicitly says **OpenAI**, not Google.

These must not be merged into one support case. The target company, exact form/request, submission date, case ID, and raw receipt message are **NOT ESTABLISHED** from the evidence available in this review.

### Read-only mailbox check performed 2027-01-01

The two Gmail accounts currently connected to ChatGPT were searched for:
- messages from Google/OpenAI support addresses;
- sent messages mentioning AI Council or the repository;
- request/receipt phrases;
- Google AI Studio / Gemini and OpenAI / ChatGPT product-access phrases.

No matching official support acknowledgement, approval, or outbound request email was returned. Results that did appear included Google Developer Program/newsletter or Google AI Studio product notices and automated ChatGPT-generated AI Council progress reports; these are not support-case evidence. This mailbox search does not rule out a web-form submission, a ticket in a vendor portal, an email in another mailbox, or a message that was archived/otherwise unavailable.

### Status — do not overstate

| Stage | Recorded status |
|---|---|
| Owner recollection that a request was submitted | Owner-reported; exact destination/evidence unresolved |
| OpenAI acknowledgement | Mentioned in historical assistant text only; not independently located in connected mailboxes |
| Google acknowledgement | Not located |
| Approval for AI Council remote hosting | NOT CONFIRMED |
| OAuth / ChatGPT account connection in AI Council | NOT STARTED; blocked pending explicit official eligibility/approval |
| ChatGPT Responses API calls or use of user plan allocations | NOT ENABLED |
| Production/provider/secret/billing changes | NONE made |

A receipt, if later verified, means only that the request was received. It is not approval, eligibility confirmation, or activation. Previous assistant statements about plan tiers, remote-hosted eligibility, and commercial availability are historical assessments, not a current product entitlement. Re-check official OpenAI documentation and the exact written response before implementation.

**Next evidence needed:** the original submitted request, case/ticket number, vendor portal, or the original acknowledgement email (including sender, recipient, date, and full message). Until the target and response are established, do not submit a duplicate request or send a follow-up on the owner's behalf.

## 4. Mandatory commercial, privacy, and integration guardrails

- Strict project cost policy remains **$0**: no paid API, paid fallback, local engine, billing change, unapproved quota consumption, or hidden use of an account's paid allocations.
- Do not implement OAuth, token storage, user-consent screens, provider routing, or Responses API requests based solely on a receipt or historical assistant explanation.
- Any future integration requires current official documentation, written approval for the remote-hosted app where required, verified account eligibility, user-by-user consent, secure isolated credential handling, no cross-account token exposure, explicit user-set limits, and a hard stop when free/authorized use is unavailable.
- No provider key, OAuth token, refresh token, cookie, password, or other secret may be pasted into chat or committed to the repository.
- This record creates no new provider seat or API call and does not authorize changes to secrets, permissions, billing, Cloudflare, Supabase Auth/RLS, schemas, or production data.

## 5. Performance objective — separate, protected workstream

The owner has explicitly authorized the work necessary to diagnose and implement performance improvements for the three reported paths, provided the work does not damage Council behavior or persisted history:

1. **Opening the Council room.** Preserve the first room shell, participant controls, composer, voice controls, authentication, and normal Send flow.
2. **Loading saved conversation history.** Preserve every conversation, complete canonical content, checksums, account ownership, encrypted active-conversation pointer, restore semantics, RLS, and Message→Request→Round integrity. Never obtain apparent speed by omitting, deleting, or truncating conversations or answers.
3. **Opening/copying Runtime Identity.** Measure report-generation time separately from clipboard-copy action. Preserve current-SHA verification, complete source bundle, attestation integrity, and accurate runtime identity; never serve a stale cached identity as current.

The supplied browser telemetry recorded FCP 1,992 ms, shell marker 2,397 ms, room title 4,108.5 ms, composer/Send 6,280.2 ms, native textarea 7,140.6 ms, and 14 long tasks totaling 3,540 ms (maximum 627 ms). The textarea became visible 5.4 ms after DOM insertion. These observations identify where delay is visible, not a single proven root cause.

Read-only source inspection found:
- Initial room navigation defers full Saved History loading until the user asks for History; therefore, history hydration is not established as the cause of the initial 7.14-second composer appearance.
- The History action currently performs full owner-scoped snapshot fetches, checksum validation, hydration/index rebuild, and renders a control for each saved conversation. This is a plausible, source-identified cost centre; investigate summary listing plus selected-ID full load without weakening integrity.
- Runtime Identity opening rebuilds public runtime identity/source hashes before exposing the copy control. Report-build and clipboard-action durations have not yet been measured separately.

Safe sequence: instrument each of the three paths independently, establish baselines, identify the specific blocking phase, then make one isolated change per PR with targeted regressions and mandatory project gates. Avoid global UI or orchestration changes until their effect is established. Do not rerun already-green suites without a code change or concrete regression. The owner's merge/deploy delegation applies to necessary fixes within this performance scope and does not waive the protected-branch preflight or acceptance gates.

## 6. Production/runtime checkpoint

At this record's creation:
- Protected Production branch: gitops-v0.4-final.
- GitHub branch SHA independently read: fa678fbf9a16b9b5ca81f70d7481ad070a439ef7.
- Owner-provided live Runtime Identity for the same SHA: HOTFIX123 Release Identity PASS; Frozen Provider V22.1-HOTFIX123.2-SINGLE-REQUEST-DETERMINISM-LIVE-CASCADE; Runtime Match=True; source_bundle_complete=true; Public Runtime Probe PASS; runtime source-bundle SHA-256 26bb912110784bf1f93f8a261bc7d7460816eeb957b7cebb41055a2cbdecf1bc; process PID 245.
- This closes the post-PR #572 live identity proof gap. The earlier anonymous probe timeout remains historical and must not be relabeled or rerun without cause.
- Immutable Acceptance Baseline remains unchanged.

## 7. Continuity requirements for the next session

1. Read the immutable Acceptance Baseline first, then the newest Issue #79 comment and current state/continuity records.
2. Independently read current protected Production HEAD, relevant open PRs, reviews/threads, exact-head CI and newest owner Runtime Identity before any production PR.
3. Treat external provider approval as unresolved until the original ticket/response is located and independently verified.
4. Continue the three performance paths as separate measurements and implementation scopes. Do not sacrifice Council function, persisted history, authentication/security, or evidence integrity for speed.
5. When the owner supplies Council participant answers, act as the external evidence-grounded moderator described in section 1; preserve source attribution and clearly label what is and is not independently verified.
6. Do not change the immutable Baseline, re-open accepted topics without regression evidence, or repeat successful tests merely to generate fresh timestamps.

---


## Documentation PR preflight record

The initial pull_request CI run for PR #573 on head 80200e0c31c177b7025cd1709418d7f028e3bd55 stopped at the mandatory continuity preflight because the pull-request body used paraphrased field labels instead of the validator's exact required labels. The job failed before dependencies, application tests, packaging, or source checks ran. This is recorded as a continuity-metadata failure, not as an application regression or failed test suite. The PR description is being corrected to use the exact repository validator labels before a fresh synchronize event. The original failed run remains historical and is not relabeled.
