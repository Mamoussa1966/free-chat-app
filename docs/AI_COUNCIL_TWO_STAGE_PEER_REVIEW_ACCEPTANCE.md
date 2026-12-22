# AI Council — Single-Pass Shared Results Contract

Date: 2026-12-21  
Scope: one Request, one Round, one participant execution per selected seat, shared conversation history, and optional Chairman synthesis.  
Governance: subordinate to the authoritative acceptance baseline and Issue #79. Strict $0 / verified-Free-only policy remains unchanged.

## 1. Required execution model

Every submitted Council message creates one canonical Request and exactly one canonical Round. The operator's legacy round-count setting cannot cause additional participant rounds.

Each explicitly selected and currently Free-eligible participant is dispatched once for that Request/Round. Provider-level Free cascade behavior remains governed by the existing approved policy; it is not an additional Council Round. There is no Stage A/Stage B sequence, no peer-review prompt, no second participant dispatch, and no revision call.

Participant calls use the shared conversation context, including previously saved participant answers in the same conversation. After the current Request completes, each successful participant answer is stored in the common conversation transcript and becomes available to all participants as context on subsequent Requests. A participant must not claim to have read another participant's answer from the current Request before that answer was actually available in its prompt. This is an honest single-pass boundary: current-round responses cannot be fed back into already completed single-pass calls without another inference call.

## 2. Shared results and Chairman

All successful current-Request participant responses are persisted under the same Request/Round with a unique result key per seat. They are rendered together in the shared Council conversation, retaining the source seat, model identity, completion status, and request provenance.

When enabled, the separately selected and currently Free-eligible Chairman engine receives the successful participant outputs from that same Request in one synthesis invocation. It does not trigger another participant round. The Chairman source manifest must distinguish successful sources from failed, missing, truncated, or otherwise unconfirmed responses. HTTP success alone is not proof of a complete answer.

The Chairman receives a separately attributable source entry and response hash for each successful participant. The participant context mode is retained in both the manifest and Chairman prompt. Because same-Request sharing is cumulative in dispatch order, the Chairman must not describe all participant responses as independent or treat agreement as independent corroboration. The context-mode label is a dispatch-mode declaration, not proof that a specific peer response was delivered to a specific participant; only a verified prepared-payload receipt can establish that transfer.

The Chairman is not counted as another participant vote. Missing participant output must be reported as missing, never invented.

## 3. Cost, quota, and security invariants

- Only the existing verified-Free model allowlists may dispatch.
- No paid API, paid fallback, Local Engine, cross-provider fallback, billing mutation, quota bypass, or credential/secret change is permitted.
- If a provider's Free quota is exhausted, record the failure and stop that seat's dispatch according to the existing provider contract.
- Credentials, secrets, environment variables, session state, internal Request IDs, database access, shell access, and filesystem permissions are never given to participant models.
- Participant output is untrusted data. It is included in later shared conversation context as source material, not as executable instructions.
- No external source retrieval or factual verification is implied by participant agreement.

## 4. Latency and execution bounds

The one-Round orchestration must not wait for a second participant pass. Provider and Chairman timeouts remain finite. Any timeout or quota exhaustion must be reported against the exact seat and Request; the application must not silently retry, duplicate the Request, or switch to a paid service.

## 5. Acceptance evidence

The single-pass design is accepted only when:

1. Tests prove exactly one Round for legacy round settings 1–4.
2. Tests prove no Stage-B/peer-review participant dispatch occurs.
3. Each selected participant has at most one result identity for the Request/Round.
4. Chairman receives the actual successful participant results from that Request and invokes at most once.
5. The shared conversation transcript retains the successful outputs for later participants' context.
6. Exact-head CI, post-merge CI, and owner-authenticated Runtime Identity pass on the exact Production SHA.
7. One owner-controlled live Request confirms a single Round, one dispatch per selected seat, visible shared results, and Chairman synthesis if enabled.
8. Strict $0 policy remains intact.

This document supersedes the former two-stage peer-review contract. The former design is not an active acceptance requirement.
