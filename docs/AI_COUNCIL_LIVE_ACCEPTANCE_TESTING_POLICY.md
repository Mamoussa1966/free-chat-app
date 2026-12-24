# AI Council — Live Acceptance Testing Policy

## Purpose

Acceptance must represent ordinary user behavior, not one rehearsed prompt. A single fixed prompt can verify one path, but it cannot establish that the Council handles the range of topics, wording, constraints, and input quality that users will submit.

## Live test design

For each meaningful live acceptance cycle, use several naturally phrased prompts from different task families. Do not require exact wording or exact model prose. Select the prompts at test time from realistic user needs, and vary them between cycles.

At minimum, cover a mix of:
- Technical or engineering analysis with explicit assumptions and calculations.
- General explanation or learning request with a requested level of detail.
- Comparison or decision support with competing criteria.
- A request based only on supplied text/data, where unsupported assumptions must be identified.
- A source-grounded request that explicitly asks for references, when that path is in scope.

Vary language, length, output format, ambiguity, and the amount of source material. Do not make every prompt a performance question or ask the models to describe their own timing. Do not use a single canned phrase as the benchmark for general behavior.

## What each live request must prove

Evaluate each prompt independently against its own requested deliverables. For every request, verify:
- One canonical Request and one completed Round, with the Message → Request → Round chain intact.
- Only the selected, currently eligible Free participants were called; no Local Engine or Paid fallback.
- One logical Chairman invocation, correct Gemini Chairman identity, normal provider termination, and a durable READY checkpoint/final save.
- Participant outputs are actually present and complete enough for the task; HTTP 200 alone is not completion.
- Chairman coverage reflects the actual user prompt, source manifest and requested deliverables. Agreement between participants is not independent proof.
- Per-model attempt order, HTTP/transport result, actual attempt timeout, attempt duration, and total Chairman cascade duration are separately visible.
- Any unsupported facts, missing inputs, truncation, or uncertainty are disclosed rather than silently filled.

## Performance interpretation

Record prompt family, input/source size, selected participants, Chairman candidate order, attempt-level durations and total cascade duration. Compare like with like; a short explanation and a source-heavy engineering analysis are not equivalent workloads. Report the measured run and environment, not an assumed universal latency.

Unit tests and mocked provider tests validate orchestration and invariants without spending provider quota. They do not substitute for a live, owner-authenticated acceptance request. Live requests must use the app's normal Send path and the current Free-only gate; never simulate a live result by calling providers directly from CI.

## Cost and safety boundary

Strict $0 remains mandatory: no paid APIs, Paid fallback, Local Engine, billing changes, or metered browser automation. Do not expose credentials or tokens. Read-only diagnostics must not create lifecycle records or call providers. Preserve Auth/session encryption/recovery/account switching, RLS, and Message → Request → Round persistence.
