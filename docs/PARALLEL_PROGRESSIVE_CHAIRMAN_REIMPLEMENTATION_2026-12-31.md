# Parallel Participants and Progressive Chairman — Reimplementation (2026-12-31)

## Purpose

Restore the core behavior of PR #556 on the current Production baseline without reverting PR #557's transient-auth/session fix, PR #558's rollback boundary, or later production changes.

## Execution contract

1. The operator explicitly selects the participants. The Chairman is assigned separately.
2. Eligible participant requests run concurrently. Every worker receives an isolated copy of the same frozen pre-Round conversation context. No same-Round peer answer is injected into another participant's prompt.
3. When a worker returns its result, the orchestrator serializes the result callback and confirms the exact PARTICIPANT_RESULT_SAVED durable checkpoint before it publishes the result to the room or sends the answer to the progressive Chairman queue.
4. The Gemini Chairman starts its stateful session after the first usable participant answer is durably saved. It receives each subsequent usable participant response exactly once, in completion order, through the same previous_interaction_id chain.
5. The Chairman's live panel contains provisional supervisory updates only. It identifies interim observations, contradictions, and items to verify; it must not declare final consensus or final accuracy before all participants have arrived.
6. After the participant workers finish, the coordinator sends a finalization event. Gemini performs one final structured synthesis call; the existing local Chairman parser validates source identities, quotes, schema and evidence rules. Only then can the single canonical Round finish and the single Request continue to terminal commit.

## Eligibility and fallback

Progressive Chairman eligibility is deliberately narrow: ordinary text-only request; 2–8 explicitly selected participant seats other than Gemini; Gemini separately assigned as Chairman; no image attachment; no Bridge or strict Bridge test; no peer-review revision context. Unsupported paths keep the existing ordered/one-shot behavior. The ordinary parallel runner itself only activates for an explicit participant selection, at least two seats, the normal provider-policy enforcement path and no image/Bridge/peer-review case.

This is an orchestration capability, not an expansion of provider eligibility. Each participant still passes the current dispatch gate, captured credential/model snapshot, key/model identity checks and provider budget rules. DeepSeek is eligible only under the separately owner-authorized prepaid Seat 7 policy; other blocked paid providers remain blocked. Gemini Chairman models still require the exact existing Free-tier attestation and current allowlist. There is no paid fallback, no Local Engine, no implicit provider/model selection, and no change to Secrets or billing.

## Request, Round and persistence invariants

- One user submission remains one Request.
- One ordinary response remains one canonical Round.
- The existing Message → Request → Round chain is created and acknowledged before provider dispatch.
- Each selected seat is claimed at most once in that Round; model fallback attempts remain inside that seat's provider cascade.
- Every participant result must be durably confirmed before it is offered to Gemini.
- The progressive Chairman has no write path to participant output text/bytes.
- The final Chairman result has its own checkpoint before Round completion.
- A checkpoint failure aborts the progressive finalization. The app must not replay any participant API request or ambiguous Chairman interaction automatically.
- The optional Independent Auditor stays a separate post-Request sidecar and is not part of participant execution or Chairman decision-making.

## Limits

The Chairman progressive session supports at most 8 participant source turns, plus one final structured synthesis turn, in its bounded session window. The first eligible Gemini model is pinned for that Request's stateful session; cascade selection may advance only before the stateful chain is established, under the existing safe pre-generation error rules. Ambiguous transport failure stops without replay.

The Interactions API stateful mode is required for previous_interaction_id. Google documents that stateful interactions retain user input, intermediate steps and outputs on the server for 7 days; terminal interactions may be deleted earlier. The application attempts to delete every interaction ID it created when the session ends. If deletion fails or the process is interrupted, data may remain at the provider until its 7-day TTL expires. The live progress UI shows only model_output text; thought, tool-call and other intermediate steps are not sent to the UI.

Progress messages are provisional and are not independent factual verification. The final Chairman synthesizes and compares the submitted participant sources; external fact-checking remains the responsibility of the separate, unchanged audit/evidence paths.

## Relationship to PR #556 and incident recovery

PR #556 introduced parallel participants and progressive Chairman supervision. PR #557 separately fixed transient Supabase Auth restoration errors so network/service failures no longer masquerade as definitive credential rejection and clear the encrypted session. PR #558 removed the old feature after the recovery incident while retaining the Auth fix and correcting the Android host. This reimplementation restores only the Council execution feature on the current Production source; it does not revert or modify the later Auth, Android, persistence, DeepSeek or independent-auditor changes. The repository's preserved causal analysis remains authoritative: timing alone did not prove PR #556 changed or deleted Auth/session data.

## Acceptance focus

- Parallel participant completion is proven with a synchronization barrier and deterministic mocks.
- Frozen context isolation is verified; no selected seat sees same-Round peer output.
- DeepSeek can participate only as its already-authorized paid seat, using its current deepseek-flash / deepseek-v4-pro cascade and no extra provider unlocks.
- Participant results are enqueued only after successful durable checkpoints.
- Gemini receives each valid response once, streams only model-output deltas, and produces one final structured result after STOP with allow_final=true.
- Aborted Request STOP with allow_final=false cannot synthesize a final Chairman answer.
- Stateful Interaction IDs are deleted best-effort, and cleanup failures are disclosed without turning an uncertain request into a replay.
- Request/Round persistence, Auth/session, existing mobile acceptance and frozen release identity remain intact.
