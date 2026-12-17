# AI Council Chairman v2 — Universal Structured Output Contract

## Goal

Chairman v2 provides one stable, domain-neutral output contract for every Council task. The domain changes the analysis method and content, not the JSON envelope. The same schema is used for engineering, science, medicine, law, finance, business, software, operations, education and general questions.

## Operator and execution contract

- The feature remains opt-in and off by default.
- The original Council request still requires at least two selected, successful provider seats.
- Chairman engine selection is independent of ordinary Council participant selection. The Chairman may synthesize successful responses from any two or more explicitly selected participant seats; the engine itself need not be one of those participants.
- Current strict-schema engine registry contains only the owner-confirmed zero-cost Groq Cloud model `openai/gpt-oss-20b`, because that exact provider/model pair has a tested `json_schema` strict adapter. This is a current capability allowlist, not a permanent identity for the Chairman role.
- Other providers/models may be added to the engine registry only after their exact Free-tier model, adapter request format, strict-schema behavior and response validation are independently tested. Cloudflare remains a normal Council participant and is not treated as strict-schema capable merely because it can return JSON text.
- The Chairman receives only the already-selected successful responses from the exact Request. Its output uses the same Request ID and final Round and is persisted in the existing synthesis.chairman record.
- Exactly one selected model and one provider adapter invocation are allowed. The provider transport has zero retries. No second model, provider fallback, paid fallback, hidden Request or extra Round is introduced.
- Groq response_format.type=json_schema, strict=true, the application-owned schema, a 4096-token response ceiling and low reasoning effort are applied only to the Chairman call. Normal participant calls are unchanged.
- After the participant rounds complete, Chairman receives an independent 45-second maximum deadline and matching per-call HTTP timeout. This prevents an exhausted participant/request deadline from starving the single final synthesis call; it adds at most 45 seconds to the enabled request, and still permits exactly one allowlisted Groq invocation with zero retries/fallbacks.
- The adapter records only safe finish_reason and bounded token-usage counts needed to diagnose completion. Raw HTTP bodies, credentials and prompts are not persisted as Chairman diagnostics.

## Universal schema fields

1. domain and task_type.
2. executive_summary and assumptions_and_method.
3. key_findings, each with finding, application-issued source_ids and a constrained evidence_status.
4. consensus_points and disagreements.
5. evidence_assessment, risks_and_limitations and uncertainties.
6. recommendations and next_steps.
7. Qualitative confidence_level and confidence_rationale.

All top-level and nested keys are required by the strict JSON Schema. additionalProperties=false prevents ad-hoc output keys. Empty arrays are permitted where no consensus, disagreement, risk, uncertainty, recommendation or next step is justified. An empty key_findings array is valid when no discrete finding is sufficiently supported by the supplied responses.

## Evidence semantics

- source_ids identify application-owned provider responses, not independently verified publications.
- The allowed finding evidence states are SOURCE_REFERENCED_NOT_VERIFIED, PROVIDER_AGREEMENT_ONLY, REASONED_INFERENCE, CONFLICTING_PROVIDER_INPUTS and NOT_ESTABLISHED.
- Provider agreement is not proof. Provider links remain unverified until the separate explicit source-content verification workflow checks them.
- The Chairman cannot browse, execute tools/code, access accounts or perform external actions.
- Domain-aware instructions require assumptions, units, scope, jurisdiction/time, professional-review caveats or testable next steps when materially relevant; they do not change the required envelope.

## Application acceptance

- Non-JSON and truncated responses remain UNSTRUCTURED.
- JSON with missing/extra fields, wrong types, empty mandatory strings, malformed key findings, invalid evidence states, unissued source IDs, or an unrecognized confidence level is PARTIAL, never READY.
- READY additionally requires a normal provider finish_reason=stop. length, missing or other finish reasons prevent READY even if the body happens to parse.
- Only application-issued source IDs are accepted in key findings and narrative references.
- The UI displays the domain, task type, assumptions/method, every key finding, its evidence state/source IDs and all remaining sections.
- Tests use mocked adapters only; they make zero provider calls.

## Preserved controls

Strict $0, the current Groq Free owner attestation, exact credential/model revalidation, same-Request/final-Round persistence, idempotent completed-Request cache, no-retry/no-fallback, untrusted-input boundaries, raw-secret redaction and historical acceptance records remain unchanged.

This contract guarantees a validated structured envelope when Chairman status is READY; it does not guarantee that the included provider statements are true or independently researched.
