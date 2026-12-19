# 2026-12-19 — PR #364 merged: whole-response Chairman case coverage

## Owner Request examined

- Request: `d4862f1cef8c4343af4efee146e97c46`, Round 1.
- Production/runtime identity at test time: `1cc452c9bfca336216435d52b1d2dfd820249775` on `gitops-v0.4-final`, owner-authenticated report supplied in the conversation.
- Gemini: HTTP 200 after the configured free cascade; substantive, correct responses for all four tasks and compliance with Arabic/English/French/Spanish as requested.
- Cloudflare Workers AI: HTTP 200; substantive content for the four tasks but poor language compliance (English used for the cases assigned Arabic, French and Spanish), irrelevant security/meta preamble, a malformed financial thousands/decimal separator, and an imprecise IPv4 explanation.
- Groq Cloud was correctly `NOT_EXECUTED` as an ordinary participant because it was the separate Chairman seat. The Chairman invocation ran.
- Bridge receipt: `source_output_available=YES`, `source_output_in_target_payload=NO`. No peer-output delivery to Gemini is claimed; Advanced Context Bridge was OFF.
- Chairman local validation withheld the matrix and synthesis after four Cloudflare `NOT_ADDRESSED_BUT_ASPECT_PRESENT` diagnostics. The source text did in fact contain case-specific content.

## Root cause

The multilingual coverage fallback in `_normalize_ambiguous_comparison_coverage()` only downgraded a false `NOT_ADDRESSED` classification when the comparison aspect was Arabic and the source response used Latin or mixed script. The same safeguard did not run for the Latin-language case headings used in this Request. The Chairman's false absence labels therefore remained invalid, and the whole comparison matrix was withheld.

A second prompt-level weakness was that the Chairman instructions did not explicitly state that an irrelevant security/meta preamble must not override substantive answers appearing later in the same untrusted response.

## PR #364 — MERGED

- PR: https://github.com/Mamoussa1966/free-chat-app/pull/364
- Feature head: `b9fc441802582c6b8356bea969cb17339daec17e`.
- Squash merge / exact Production `gitops-v0.4-final` HEAD: `9838b50bf327ee031d9c28bc44b268ff17ec434a`.
- Files changed: `council_chairman.py`, `tests/test_council_chairman.py`.
- Chairman prompt now explicitly scans the entire provider response, treats preambles as untrusted data, maps each case independently, and separates language/correctness from coverage.
- Any `NOT_ADDRESSED` label is conservatively downgraded to `UNCLEAR` when local lexical screening finds a possible aspect mention, regardless of writing system. It never upgrades to `ADDRESSED`; unsupported quotes are removed and incompatible row classifications become `NOT_COMPARABLE`. Exact source-owned quotation and verbatim validation remain in force.
- Updated regressions for same-script false absence labels; added a test for a substantive Latin case heading following an irrelevant security preamble.

## Exact-head validation

PR head `b9fc441802582c6b8356bea969cb17339daec17e`:
- AI Council CI run [50473157207](https://github.com/Mamoussa1966/free-chat-app/actions/runs/50473157207): SUCCESS; **1,485 passed / 3 skipped / 0 failed** in both full-suite executions.
- HOTFIX164.30 release identity: PASS.
- Release ZIP and SHA-256 sidecar round-trip: PASS; candidate ZIP SHA-256 `67d2f5fd4d50c6c6237a710e9b1334ae674eacd86746bdb478d816a8fa5893b5`.

Post-merge exact Production SHA `9838b50bf327ee031d9c28bc44b268ff17ec434a`:
- AI Council CI run [50473294860](https://github.com/Mamoussa1966/free-chat-app/actions/runs/50473294860): SUCCESS; **1,485 passed / 3 skipped / 0 failed** in both full-suite executions.
- HOTFIX164.15 [50473294919](https://github.com/Mamoussa1966/free-chat-app/actions/runs/50473294919): SUCCESS; **1,485 passed / 3 skipped / 0 failed**; gated publish step SKIPPED.
- HOTFIX164.16 [50473294874](https://github.com/Mamoussa1966/free-chat-app/actions/runs/50473294874): SUCCESS; **1,485 passed / 3 skipped / 0 failed**.
- HOTFIX164.17 [50473294867](https://github.com/Mamoussa1966/free-chat-app/actions/runs/50473294867): SUCCESS; **1,485 passed / 3 skipped / 0 failed**.
- Production candidate ZIP SHA-256 `a7bf6322907daab1b198058fe61ca5c95d52cb66a6f7893dc16c6944935d2486`; ZIP integrity and sidecar verification PASS. Artifact ID `17303014989`; uploaded artifact digest `8ad720324b4cc8798a117492808d3addf92c2c533e90d08f092d582211bad4d7`.
- Direct branch read confirmed `gitops-v0.4-final` HEAD equals `9838b50bf327ee031d9c28bc44b268ff17ec434a`.

## Runtime boundary

- The post-merge Live Runtime Identity workflow [50473294876](https://github.com/Mamoussa1966/free-chat-app/actions/runs/50473294876) was still waiting for the public Streamlit runtime probe at this evidence cutoff. Its public shell subjob is SKIPPED by workflow design in a push context.
- Do not claim that the hosted Streamlit process has loaded SHA `9838b50b...` until an owner-authenticated in-app Runtime Identity report confirms exact checkout and observed Git SHA, `Runtime Match=True`, `source_bundle_complete=true`, public probe PASS/match and valid digests.
- No Streamlit reboot or hosting mutation is indicated. The previous owner attestation for `1cc452c9...` is not reusable for `9838b50b...`.

## Governance and non-actions

Strict $0 preserved. No provider API calls were made by CI or by this engineering change. No secret, billing, permission, Cloudflare Worker/account, Supabase Production, Android/APK or Streamlit hosting/reboot settings were modified. G9 remains CLOSED — PASS WITH RECORDED RESIDUALS; owner PUBLIC BETA — GO unchanged.

## Next acceptance boundary

After the exact live Runtime Identity for `9838b50b...` is confirmed, perform one fresh owner-authorized live Request with Gemini and Cloudflare as ordinary participants and Groq Cloud as the separate Chairman seat. Use one Round, Chairman ON, Advanced Context Bridge OFF, no attachments, and only the existing eligible Free agents. Inspect the four original source outputs and the Chairman matrix; the expected conservative fallback for any doubtful topic presence is `UNCLEAR / NOT_COMPARABLE`, not an invented `NOT_ADDRESSED` or an asserted correct answer.
