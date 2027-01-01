# AI Council — Live Independent Auditor Seat (2027-01-02)

## Owner direction

The owner requested a new logical room seat named **Auditor**. It must receive participant answers as they complete, summarize the answers continuously, and use an execution architecture distinct from Chairman. This request explicitly supersedes the previous decision to retire the old post-Request Auditor sidecar, but does not restore that sidecar: the new feature is a live, streaming, independent seat with a different lifecycle.

## Architecture

- Auditor is an application-owned logical seat, not an additional entry in `providers.get_seats()`. It uses the already configured Gemini seat as its model backend and does not add a new provider credential, secret, provider dispatch seat, or paid model.
- Auditor is started independently of the Chairman option. It observes selected participant results for ordinary Council Requests, including when Chairman is disabled.
- A participant result is delivered to Auditor only after the existing owner-scoped `PARTICIPANT_RESULT_SAVED` checkpoint succeeds. The Auditor consumes a separate queue and runs in a separate bounded background executor.
- Each new participant result triggers one fresh Gemini Interactions request with the full set of participant answers received so far. The request is stateless: `store=false`, no `previous_interaction_id`, no server-managed conversation chain, no structured-output schema, and no JSON/READY parser.
- The response is ordinary prose and is streamed to a separate Auditor panel. A failed update does not erase the last good summary; the next participant update supplies a fresh full snapshot.
- The last participant event itself produces the final Auditor refresh. There is no extra finalization call after the last answer.
- Auditor does not wait for Chairman, cannot edit participant output, cannot change the Request/Round state, cannot inject text into the Chairman prompt, and cannot determine whether Chairman passes or fails.
- Auditor's final summary is stored separately as `request_record.synthesis.auditor`; `synthesis.chairman` and all saved participant results remain unchanged. Existing canonical request persistence is reused; no database schema or migration is introduced.
- The UI tracks the Auditor independently of the Request watcher, so Auditor can finish and display its summary after the main Request has already completed.

## Cost and safety contract

- Gemini Free is the only Auditor backend. Every run requires the existing exact-key/project Free-tier attestation and the configured current Free model allowlist at dispatch.
- No DeepSeek, Groq, Cloudflare inference, other paid provider, Local Engine, paid fallback, or new provider API is used by Auditor.
- If Gemini Free attestation or the allowed model configuration is unavailable, Auditor reports an unavailable/blocked state and the Council Request continues unchanged.
- Only sanitized copies of user task and participant responses are sent to Gemini; the participant records themselves are never rewritten.
- The Interactions requests use `store=false` and never carry a previous interaction ID. This requests stateless processing rather than a stored Gemini Interaction chain. It is not a claim that provider transport or service processing is outside Google's ordinary service data handling.
- The number of normal Auditor inference calls equals the number of participant result events. This increases Free-tier Gemini usage and can consume Free quota; no quota exemption is claimed. A model-level pre-generation failure may move to another configured Free Gemini model only under the existing conservative cascade rules. Ambiguous requests are never replayed.
- Special Bridge/strict-Bridge diagnostic Requests do not start the Auditor, preserving their isolated evidence contract.

## Explicit non-changes

No participant prompt, model, cascade, timeout, retry, output limit, parallel scheduler, Request/Round lifecycle, Chairman prompt, Chairman model, Chairman stateful chain, Chairman validation, participant content, Auth/session/recovery, RLS, secrets, billing, Cloudflare settings, database schema, user data, permissions, or hosting configuration is changed.

## Acceptance evidence required

1. Exact-head CI must verify stateless transport behavior, cumulative snapshot delivery, one refresh per participant, no extra final call, Free-tier fail-closed behavior, no ambiguous replay, exact Request/session scoping, and no mutation of participant/Chairman records.
2. After merge, the production branch and all exact-merge release/CI workflows must be independently verified.
3. The owner must provide a fresh in-app Runtime Identity matching the resulting merge SHA before the new live Auditor UI or production execution is declared active.
4. A live owner test must confirm that each saved participant answer triggers an Auditor update, the last answer produces the final update, and the Auditor summary is saved separately from Chairman without delaying Request completion.

## Source reference

The stateless `store=false` mode and streamed Interactions step events are documented in Google's official Gemini API guides:
- https://ai.google.dev/gemini-api/docs/get-started
- https://ai.google.dev/gemini-api/docs/streaming
