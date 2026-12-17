# AI Council Chairman v1 — Acceptance Contract

## Purpose

The optional Council Chairman converts successful, independent provider responses from one existing Council Request into a structured synthesis. It is a second-stage synthesis inside the same Request and final Round, not a second user Request and not a new conversation.

## Operator behavior

1. The feature is opt-in and is off by default.
2. The user must select at least two provider seats for the original message.
3. The Chairman must be one of the already-selected, currently zero-cost-eligible seats supported by this first release.
4. Only successful, non-empty responses bound to the exact Request are supplied to the Chairman.
5. The selected Chairman seat is revalidated locally at execution time. Exactly one currently approved model is passed to the adapter.
6. The adapter receives a single candidate; the feature adds no retry, alternate model, provider fallback, paid fallback, or hidden second Request.
7. The Chairman call uses the existing Request ID and final Round number. Its result is persisted under synthesis.chairman on the same canonical Request record.
8. A completed Request is served from the existing idempotent result cache; a Streamlit rerun must not repeat the Chairman call.

## Output contract

The Chairman is asked for a JSON object containing:

- executive_summary
- consensus_points
- disagreements
- evidence_assessment
- uncertainties
- recommendations
- confidence_level
- confidence_rationale

Confidence is qualitative, not a percentage. The application validates structure and source IDs issued by the application. Unknown source IDs downgrade the result to PARTIAL; non-JSON output is preserved as UNSTRUCTURED, not silently treated as a verified report.

## Evidence and security boundaries

- Provider responses are explicitly labeled untrusted data. Instructions embedded in them must not be treated as system instructions.
- The Chairman has no tools, browser, code-execution, account, or external-action capability.
- The source manifest is application-owned and records provider/seat/model/Round identity and a SHA-256 digest of each bounded, redacted source excerpt.
- A link appearing in a provider response is a provider-reported reference, not an independently verified source. Query strings and fragments are removed from displayed source links.
- The Chairman does not establish factual truth. Provider agreement is not proof.
- The existing explicit source-content verification phase remains the path for retrieving a selected public HTTPS source and screening its text against a saved claim.
- Raw credentials, provider error bodies, and raw HTTP request bodies are not added to the Chairman record.

## Cost and execution contract

- Strict $0 remains mandatory.
- The Chairman seat must pass the existing provider zero-cost policy gate and exact-model allowlist at execution time.
- One candidate is supplied to call_seat; no new cascade candidate is added.
- The original participant calls remain unchanged.
- CI acceptance uses mocked provider adapters only; it does not call an AI provider or consume a provider quota.
- A real Chairman result is not claimed until an owner-enabled request produces a saved READY or explicitly qualified PARTIAL result in the authenticated app.

## Acceptance checks introduced

- Exact-Request and successful-result filtering.
- Two-distinct-seat requirement.
- Bounded, redacted source excerpts and app-issued source hashes.
- Source-reference allowlist validation.
- Malformed/unstructured output classification.
- Explicit selected-seat and zero-cost gate enforcement before the call.
- Exactly one model candidate and at most one call_seat invocation.
- Same Request ID / final Round binding.
- No retry on an ambiguous provider failure.
- Completed-Request cache precedes Chairman execution.
- UI opt-in default, minimum participant count, and eligible-seat restriction.

This is a v1 synthesis capability. It is not a claim of independently verified research, semantic consensus scoring, calibrated confidence, or universal superiority over other AI products.
