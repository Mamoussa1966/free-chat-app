# AI Council — Chairman v3 Live Acceptance Prompt

Use this as the **single user message** in the deployed AI Council room. It is deliberately participant-only. The Chairman's comparison rules, JSON schema, source IDs, quote verification and quality rubric are application-owned instructions and must not be pasted into the participant message.

## Participant prompt

Independently analyze coastal erosion. Address each of the four themes below in a substantive, technically coherent response. Use clear headings for the four themes, distinguish established mechanisms from uncertainty, and state any important limitation or missing evidence. Do not compare your response with another participant, do not claim access to another participant's current response, and do not invent citations, measurements or quotations. Treat this as an independent analysis of the subject only.

1. **Physical causes:** Explain wave action, hydraulic pressure, abrasion, sediment transport and longshore drift, currents/tides, and the role of shoreline geology and sediment budgets.
2. **Environmental impacts:** Analyze effects on coastal ecosystems, biodiversity, wetlands, mangroves, salt marshes, dunes, habitats and coastal water quality.
3. **Economic and infrastructure impacts:** Evaluate risks to coastal communities, buildings, roads, ports, utilities, tourism, property and public expenditure, including managed retreat where relevant.
4. **Mitigation and adaptation:** Compare practical hard-engineering and nature-based approaches. Explain their effectiveness, limits, environmental trade-offs, maintenance needs and long-term sustainability.

Keep the analysis focused on the requested themes. Do not include a comparison matrix, Chairman evaluation, source-quality scores, JSON schema, or instructions about how another model should evaluate you.

## Room configuration for the one controlled acceptance request

- Ordinary participants: **Gemini** and **Cloudflare Workers AI** only.
- Chairman engine: **Groq Cloud — `openai/gpt-oss-20b`** only; do not select Groq as an ordinary participant.
- Rounds: **1**.
- Chairman final synthesis: **enabled**.
- Advanced Bridge / provider-to-provider context transfer: **OFF**.
- Keep the existing $0 Free-tier gates unchanged. Do not enable billing or use paid fallbacks.

## Acceptance evidence to inspect

The result is accepted only when the same Request ID and final Round show both ordinary participant responses as SUCCESS, Gemini's provider-reported `modelVersion` validated, and the single Groq Chairman call succeeds using both application-issued source IDs. Chairman's parsed result must be `READY`, with source-complete comparison rows, source-grounded excerpts, exactly one quality assessment per source, and a synthesis that distinguishes evidence from uncertainty.

A synthesis container or `council-synthesis/v23 = READY` alone is not proof that Chairman succeeded. Check the Chairman status and parser status independently. Do not count participant-authored comparison prose as a Chairman result.

Only retain the Request ID, participant statuses/model identities, Chairman status, parser status, source manifest metadata and safe allowlisted provider diagnostics. Never copy raw provider error bodies, prompts, payloads, headers or credentials.
