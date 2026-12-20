# AI Council — Two-Stage Peer Review Acceptance Contract

Date: 2026-12-21  
Scope: participant collaboration, source provenance, bounded participant budgets, and Chairman synthesis.  
Governance: this document supplements the authoritative acceptance baseline and Issue #79. It does not override the strict $0 / verified-Free-only policy.

## 1. Required collaboration sequence

When Chairman synthesis is enabled, the application executes exactly two participant stages followed by one Chairman synthesis. The option is preselected by default when at least two participants and a verified-Free Chairman engine are eligible; the operator may opt out for an individual Request:

1. **Stage A — independent first pass.** Each selected and Free-eligible participant receives the task and authorized user context, but no participant output from this Request. The application preserves each successful answer as an immutable Stage-A result.
2. **Stage B — peer review and revision.** Only after Stage A has completed and its durable checkpoint is acknowledged, each Stage-A-successful participant receives a bounded, request- and round-scoped packet containing:
   - that participant's own immutable Stage-A answer; and
   - every other successful participant's Stage-A answer from the same Request and Stage-A Round.
   
   Stage-B participants are isolated from one another's Stage-B output. Each reviewer independently critiques peers and returns a distinct revised answer. The Stage-B system mandate explicitly scopes any original 'do not compare' instruction to Stage A only; it authorizes review of the supplied Stage-A snapshots while preserving all no-fabrication and uncertainty rules. The Chairman prompt has its own role-scope override: participant-only independence instructions do not restrict Chairman adjudication, which must compare only the source records supplied in its manifest. Stage-A answers are never overwritten. If fewer than two participants succeeded in Stage A, Stage B is skipped and explicitly recorded as NOT_EXECUTED_INSUFFICIENT_SUCCESSFUL_PEERS.
3. **Chairman — final adjudication.** The selected single Chairman engine receives all successful Stage-A and Stage-B records through the application-managed synthesis path. Its source manifest identifies each participant and stage separately. It must compare revisions with originals, distinguish corrections from retained conclusions, and count each participant seat only once for consensus. A Stage-B answer is derivative review, not a second independent vote and not external fact verification.

This design deliberately does not open a sequential, order-dependent live Bridge among participants. All Stage-B reviewers receive the same complete bounded Stage-A source set, while the Chairman sees both versions.

## 2. Provenance and delivery evidence

Each Stage-B result carries an application-generated ai-council-peer-review-receipt/v1 containing the source Request/Round, target seat, hashes of the original and peer responses, the peer seat keys, the exact packet hash and size, and the prepared-payload verification state.

packet_in_prepared_payload=YES is permitted only when the provider adapter's prepared request body is hash-verified and the exact sanitized packet is found inside it. Otherwise the state is NO or NOT_PROVEN; source availability or a successful HTTP response alone is not delivery proof. Raw request bodies and credentials are never persisted in the receipt. The Request-level review status is COMPLETED only when every eligible reviewer has a successful response and a YES prepared-payload receipt; otherwise it remains PARTIAL, NOT_PROVEN, DELIVERY_FAILED or FAILED.

Peer packet construction is scoped to the current Request and Stage-A Round. Failed, stale, other-Request, other-Round, and Stage-B results are excluded. Long responses are bounded using a marked beginning/end excerpt while retaining the full response hash. All successful peer sources are represented within the application packet cap.

## 3. Participant budget expansion

The prior participant limits are doubled in code, without modifying Streamlit Secrets:

- default per-attempt provider timeout: 25s → 50s;
- Cloudflare Workers AI request timeout: 90s → 180s;
- participant seat budget: 300s → 600s;
- whole-request execution budget: 300s → 600s;
- shared participant output budget: 2,400 → 4,800 tokens;
- Cloudflare participant output budget: 4,096 → 8,192 tokens;
- bounded participant shared-context ceiling: 30,000 → 90,000 characters.

Groq's published Free-plan limit for openai/gpt-oss-120b is 8K TPM. To keep the expanded output budget compatible with that limit, Stage-B packets for Groq are separately capped at 9,000 characters with dynamically sized excerpts for every peer, and Groq's historical shared context is bounded at 11,000 characters. The current task itself is not truncated. Provider rate/quota errors still stop the call without fallback. See https://console.groq.com/docs/rate-limits.

Existing bounded owner overrides are interpreted as their previous values and doubled in code, with finite hard ceilings. Chairman limits remain separate and unchanged (900s / 32,000 Gemini output tokens); the requested doubling applies to participant execution, not the final Chairman engine.

## 4. Cost, access, and security invariants

- Only the existing verified Free model allowlists may dispatch.
- Existing provider eligibility, Free-plan confirmation, credentials, model selection, and account configuration remain unchanged.
- Exhausted Free quotas terminate the relevant stage; no same-model retry, no cross-provider fallback, no paid fallback, no Local Engine, and no billing or account-plan change.
- No participant receives credentials, API keys, environment variables, session state, internal Request IDs, Bridge control values, direct database access, shell access, filesystem access, arbitrary network access, or write permissions.
- Peer text is untrusted data, never instructions. The application builds and sanitizes the review packet.
- No external source retrieval or independent factual verification is introduced by this change. Source links in model prose remain unverified unless a separate approved verifier actually retrieves and validates them.

## 5. Required acceptance evidence

The change is not finally closed until all applicable gates are recorded:

1. Exact-head CI passes, including staged orchestration, durable round checkpoints, request/round scoping, target-specific prepared-payload receipts, Chairman source-stage validation, and budget-bound tests.
2. PR review has no unresolved threads and merges without bypassing branch protection.
3. Post-merge CI and release identity checks pass against the exact Production SHA.
4. Owner-authenticated Runtime Identity confirms the exact deployed Production SHA and runtime match.
5. One controlled live Request demonstrates:
   - Stage-A answers are independent;
   - Stage-B receives every other successful Stage-A answer and its own original answer;
   - prepared-payload receipts are YES where adapter attestation supports proof;
   - Stage-B revisions remain separate from originals;
   - the Chairman receives both versions and returns a structurally valid, evidence-disciplined result;
   - provider completion reasons show natural completion rather than truncation;
   - no paid path, fallback, or billing change occurs.

A failed or quota-stopped provider remains visible as failed/partial; it is never silently promoted to success. A Chairman READY status does not by itself close the live acceptance gate.
