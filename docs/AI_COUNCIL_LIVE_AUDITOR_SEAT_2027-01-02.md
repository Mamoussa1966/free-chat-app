# AI Council — Independent Live Auditor Seat (2027-01-02)

## Owner direction and precedence

On 2027-01-02 the owner explicitly requested a new in-room seat named **Auditor**. It must receive participant answers as they are saved, observe them in parallel with the Council, and continuously produce a useful summary. The owner explicitly rejected reusing the Chairman architecture, rules, interaction chain, or output contract.

This new instruction supersedes the historical 2026-12-29 decision that retired the old post-Request Auditor sidecar. It does **not** restore that sidecar. This is a new live observer seat with a different, simpler execution path.

## Design

- Auditor is an application-owned logical room seat, not a new provider entry in `providers.get_seats()`.
- It starts independently of the Chairman toggle and Chairman engine. It does not wait for Chairman and does not inspect Chairman progress or results.
- The existing parallel participant execution remains unchanged. Only after the existing `PARTICIPANT_RESULT_SAVED` checkpoint succeeds does the participant callback enqueue a detached copy of that result for Auditor.
- Auditor runs in its own background executor and consumes participant-result events as they arrive. The queue is non-blocking for participant execution.
- Every new saved participant result triggers one fresh, stateless Gemini `generateContent` request. The prompt contains the user's task and all participant responses received so far, so each update is a complete new summary rather than a continuation of previous Auditor output.
- The response is ordinary prose. There is no JSON response format, schema parser, Chairman-specific prompt, interaction ID, `previous_interaction_id`, stateful interaction chain, or progressive-Chairman helper.
- No output-token cap or structured-output requirement is added by Auditor. A finite transport timeout prevents a stalled HTTP request from holding a worker indefinitely.
- One configured Gemini Free model is selected for each Auditor run. Each participant update makes one request only; no same-update retry, model cascade, Paid fallback, or Local Engine is used. A failed update preserves the last successful summary; the next newly saved participant result can produce a fresh cumulative update.
- The final participant event itself produces the final summary update. Auditor does not issue an extra finalization call.
- Auditor findings are advisory only. It cannot gate, delay, filter, rewrite, or replace participant answers; it cannot change Request/Round state; it cannot alter Chairman input, prompt, execution, or decision.
- The UI renders Auditor as a separate panel in the answer room, including after the Request has completed if the independent Auditor worker is still finishing.

## Cost and provider boundary

- Gemini is used only through the existing owner-configured credential and the existing Free-project/key/model attestation.
- Model dispatch is intersected with `GEMINI_ZERO_COST_MODEL_ALLOWLIST`. If the existing Gemini Free attestation or approved model is unavailable, Auditor reports unavailable and the Council Request continues unchanged.
- No DeepSeek, paid API, paid fallback, Local Engine, new credential, new provider seat, secret change, billing change, or quota upgrade is introduced.
- This feature makes additional Gemini Free inference requests: normally one per saved participant result. These requests consume the existing Free quota; no quota exemption is claimed.
- Participant response text is redacted for sensitive values before being sent to the Auditor. Original saved participant records and answer bytes are not modified.

## Persistence and lifecycle

- The participant answers and canonical Message→Request→Round records continue to use the existing persistence path unchanged.
- The live Auditor preview/final summary is currently held in the process-local background job registry. It is not written to Supabase or merged into the canonical Request snapshot in this slice. This is intentional: writing a stale detached background snapshot could overwrite newer conversation state. A safe owner-scoped targeted persistence design would require a separate reviewed change.
- The UI watcher is bound to exact Request, conversation, and session IDs. It cannot display progress from another conversation or session.
- Special Bridge/strict-Bridge diagnostic Requests do not start Auditor, preserving their separate evidence contracts.

## Explicit non-changes

No participant prompts, models, provider cascade, participant output limits, participant timeout budgets, parallel scheduler, Request/Round lifecycle, Chairman prompt/model/interaction count/stateful chain/final validation, Auth/session/recovery, RLS, secrets, billing, Cloudflare settings, database schema, persistent user data, permissions, or hosting configuration are changed.

## Acceptance evidence required

1. Unit tests verify one stateless plain-text summary update per saved participant, cumulative snapshots, no schema/JSON/interaction chain, no retry or model fallback, Free-tier fail-closed behavior, and preservation of the last successful summary after an update failure.
2. Integration tests verify the event is enqueued only after the participant's durable save succeeds, Auditor starts without depending on the Chairman toggle, and the Request worker never waits for Auditor completion.
3. Exact-head CI and the mandatory continuity/release gates must pass.
4. After merge, independently verify Production HEAD and exact-merge workflows. A fresh owner in-app Runtime Identity matching the merge SHA is required before claiming the live application has the new Auditor.
5. The owner must confirm the separate Auditor panel receives and summarizes answers as they arrive, including when Chairman is disabled, without delaying or changing participant/Chairman results.

## Source boundary

- Starting protected Production SHA: `f5591978f35b15bf83e63b1f7148162f4350d405`.
- Immutable Acceptance Baseline remains `0d636f59ba8a79bbe011a4d68d4ba733fda3c646` / blob `0c2958a4c6886a5a169c68c131cd087067b50284`; it is not edited or re-anchored.
- This document records a candidate design only; it does not claim merge or deployment.
