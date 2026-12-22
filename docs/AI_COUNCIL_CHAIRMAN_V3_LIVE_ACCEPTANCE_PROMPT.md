# AI Council — Chairman v3 Live Acceptance Prompt

This document contains the **single user message** for the live acceptance test. It is participant-only. Do not append Chairman instructions, comparison rules, source IDs, JSON requirements, source-quality scores or acceptance verdicts to the user message. Those instructions are generated internally by the application after participant results are saved.

## Participant prompt — engineering mass balance

Analyze the following mass-balance problem independently. Do not refer to the Chairman, do not compare your answer with another participant, and do not issue an acceptance certificate or evaluate another model.

A tank contains 1,000 L of solution with an initial active-material concentration of 5.0 g/L. Pure active material is added at 2.0 kg/h for 3.0 h.

Assumptions:
- The solution volume remains exactly 1,000 L throughout the calculation.
- There is no withdrawal, leakage or loss of active material.
- No chemical reaction occurs.
- The solution is perfectly mixed and all quantities are constant as stated.

Calculate and show the equations, substitutions, units and results for:
1. Initial active-material mass.
2. Added active-material mass.
3. Final active-material mass.
4. Final active-material concentration.

State the assumptions and identify the mass-balance boundary. Do not browse or invent external measurements or citations.

## Room configuration for the one controlled acceptance request

- Ordinary participants: **Gemini** and **Cloudflare Workers AI** only.
- Chairman engine: **Groq Cloud — `openai/gpt-oss-20b`** only; do not select Groq as an ordinary participant.
- Rounds: **1**.
- Chairman final synthesis: **enabled**.
- Advanced Bridge / provider-to-provider context transfer: **OFF**.
- Keep the existing $0 Free-tier gates unchanged. Do not enable billing or use paid fallbacks.

## Acceptance evidence to inspect

The result is accepted only when the same Request ID and final Round show both ordinary participant responses as SUCCESS, Gemini's provider-reported `modelVersion` validated, and the single Groq Chairman call succeeds using both application-issued source IDs. Chairman's parsed result must be `READY`, with source-complete comparison rows, source-grounded excerpts, exactly one quality assessment per source, and a synthesis that distinguishes evidence from uncertainty.

A synthesis container or `council-synthesis/v23 = READY` alone is not proof that Chairman succeeded. Check the Chairman status and parser status independently. Do not count participant-authored comparison prose or acceptance certificates as a Chairman result.

Only retain the Request ID, participant statuses/model identities, Chairman status, parser status, source manifest metadata and safe allowlisted provider diagnostics. Never copy raw provider error bodies, prompts, payloads, headers or credentials.
