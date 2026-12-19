# AI Council Chairman v3 — Source-Grounded Comparison Contract

## Goal

Chairman v3 provides one stable, domain-neutral output contract for every Council task. The domain changes the analysis method and content, not the JSON envelope. The same schema is used for engineering, science, medicine, law, finance, business, software, operations, education and general questions.

## Operator and execution contract

- The feature remains opt-in and off by default.
- The original Council request still requires at least two selected, successful provider seats.
- Chairman engine selection is independent of ordinary Council participant selection. The Chairman may synthesize successful responses from any two or more explicitly selected participant seats; the engine itself need not be one of those participants.
- Current strict-schema engine registry contains only the owner-confirmed zero-cost Groq Cloud model `openai/gpt-oss-20b`, because that exact provider/model pair has a tested `json_schema` strict adapter. This is a current capability allowlist, not a permanent identity for the Chairman role.
- Other providers/models may be added to the engine registry only after their exact Free-tier model, adapter request format, strict-schema behavior and response validation are independently tested. Cloudflare remains a normal Council participant and is not treated as strict-schema capable merely because it can return JSON text.
- The Chairman receives only the already-selected successful responses from the exact Request. Its output uses the same Request ID and final Round and is persisted in the existing synthesis.chairman record.
- Exactly one selected model and one provider adapter invocation are allowed. The provider transport has zero retries. No second model, provider fallback, paid fallback, hidden Request or extra Round is introduced.
- Groq response_format.type=json_schema, strict=true, the application-owned schema, a 4096-token response ceiling and medium reasoning effort are applied only to the Chairman call. Normal participant calls are unchanged.
- After the participant rounds complete, Chairman receives an independent 45-second maximum deadline and matching per-call HTTP timeout. This prevents an exhausted participant/request deadline from starving the single final synthesis call; it adds at most 45 seconds to the enabled request, and still permits exactly one allowlisted Groq invocation with zero retries/fallbacks.
- The adapter records only safe finish_reason and bounded token-usage counts needed to diagnose completion. Raw HTTP bodies, credentials and prompts are not persisted as Chairman diagnostics.

## Universal schema fields

1. domain and task_type.
2. executive_summary and assumptions_and_method.
3. key_findings, each with finding, exact source excerpts, application-issued source_ids and a constrained evidence_status.
4. consensus_points and disagreements.
5. evidence_assessment, risks_and_limitations and uncertainties.
6. recommendations and next_steps.
7. comparison_matrix: every comparison aspect records every participant as ADDRESSED, NOT_ADDRESSED or UNCLEAR, a structured accuracy_assessment (CORRECT, PARTIALLY_CORRECT, INCORRECT or UNVERIFIED), a structured language_compliance result (COMPLIANT, NON_COMPLIANT, NOT_SPECIFIED or UNCLEAR), a note and exact excerpts for addressed positions.
8. source_quality: one quality assessment per participant; incoherence labels require an exact supporting excerpt.
9. Qualitative confidence_level and confidence_rationale.

All top-level and nested keys are required by the strict JSON Schema. additionalProperties=false prevents ad-hoc output keys. Empty arrays are permitted where no consensus, disagreement, risk, uncertainty, recommendation or next step is justified. An empty key_findings array is valid when no discrete finding is sufficiently supported by the supplied responses.

## Evidence semantics

- source_ids identify application-owned provider responses, not independently verified publications.
- The allowed finding evidence states are SOURCE_REFERENCED_NOT_VERIFIED, PROVIDER_AGREEMENT_ONLY, REASONED_INFERENCE, CONFLICTING_PROVIDER_INPUTS and NOT_ESTABLISHED.
- Provider agreement is not proof. Provider links remain unverified until the separate explicit source-content verification workflow checks them.
- Every evidence excerpt is validated locally as a contiguous, normalized substring of the exact response text. This proves attribution to a provider response, not truth.
- Every comparison row covers all participating sources. NOT_ADDRESSED is distinct from agreement/disagreement and contains no excerpt.
- Every consensus/disagreement narrative item cites at least two issued source IDs.
- Source quality assesses response coherence, not factual correctness; PARTLY_INCOHERENT and INCOHERENT require exact excerpts.
- Accuracy and requested-language statuses are explicit Chairman assessments per source and comparison aspect. They are model judgments, not external verification: exact quote attribution still proves only what the participant wrote. When coverage is NOT_ADDRESSED or UNCLEAR, accuracy must be UNVERIFIED.
- The Chairman cannot browse, execute tools/code, access accounts or perform external actions.
- Domain-aware instructions require assumptions, units, scope, jurisdiction/time, professional-review caveats or testable next steps when materially relevant; they do not change the required envelope.

## Application acceptance

- Non-JSON and truncated responses remain UNSTRUCTURED.
- JSON with missing/extra fields, wrong types, empty mandatory strings, malformed findings, unsupported/non-verbatim excerpts, incomplete participant coverage, absent per-source quality assessments, invalid evidence states, unissued source IDs, or unrecognized confidence is PARTIAL, never READY.
- READY additionally requires a normal provider finish_reason=stop. length, missing or other finish reasons prevent READY even if the body happens to parse.
- Only application-issued source IDs are accepted in key findings and narrative references.
- The UI displays the domain, task type, assumptions/method, every key finding, its evidence state/source IDs and all remaining sections.
- A PARTIAL result is never rendered as READY: the executive summary and method may appear only under an explicit unverified-draft warning; key findings, comparisons, source-quality assessments and consensus/disagreement items appear only when their own local field-validation flag passes. Invalid fields, raw provider text and unsupported evidence remain withheld. Exact quote attribution does not establish factual correctness.
- Comparison rows are validated independently. In a PARTIAL matrix, only rows whose complete participant coverage, source ownership, exact excerpts, aspect relevance and classification pass local checks may be rendered; rejected rows remain withheld and the matrix stays incomplete. This does not upgrade PARTIAL to READY or establish that a quoted answer is factually correct. Source quote handles are sampled across the full bounded response so a long preamble or early sections cannot monopolize the fixed candidate cap.
- Missing or unrecognized accuracy/language assessments make that comparison row invalid. The UI labels these as Chairman's non-independent judgments; a quote does not substantiate the truth of an accuracy assessment.
- Tests use mocked adapters only; they make zero provider calls.

## Preserved controls

Strict $0, the current Groq Free owner attestation, exact credential/model revalidation, same-Request/final-Round persistence, idempotent completed-Request cache, no-retry/no-fallback, untrusted-input boundaries, raw-secret redaction and historical acceptance records remain unchanged.

This contract guarantees a validated structured envelope and source-text attribution when Chairman status is READY; it does not guarantee that provider statements are true, semantic classification is correct, or statements are independently researched.
