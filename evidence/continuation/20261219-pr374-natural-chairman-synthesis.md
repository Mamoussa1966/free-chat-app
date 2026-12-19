# PR #374 — Natural Gemini Chairman synthesis
Date: 2026-12-19
Production branch: `gitops-v0.4-final`
Production merge SHA: `00a361c3413a447d9f34d7fbeecc887908fe1225`

## Problem observed
Owner live Request `e0ebc634ccff410ea495e3bce57dc189` on the preceding Production SHA `4ce3eeca7af5731afe57e884c04ab21da644f4fb` returned successful participant results from Groq Cloud and Cloudflare Workers AI, but Gemini Chairman `gemini-3.8-flash` ended with `NETWORK_TIMEOUT` at 90.082 seconds. No Chairman synthesis was produced. This request was not replayed.

The submitted prompt placed a lengthy Chairman-only evaluation section in the same user message. The orchestrator correctly removed that block from ordinary participants, but still forwarded the expanded Chairman prompt to the Chairman invocation. The app's own V3 schema/prompt also prescribed a multi-section audit and a comparison matrix split into multiple fields for every case/subfield, increasing synthesis overhead.

## Fix merged
PR #374: https://github.com/Mamoussa1966/free-chat-app/pull/374
Feature head: `7047d1f726d512c3cbe10fc643ed0b9e2f1d2711`
Squash merge / Production SHA: `00a361c3413a447d9f34d7fbeecc887908fe1225`

Changes (three files):
- `main.py`: after detecting and isolating a private Chairman directive section, pass only the participant task to the Chairman execution. The block is still used to require Chairman enablement and remains excluded from ordinary participant prompts; it is not repeated in Gemini's task payload.
- `council_chairman.py`: simplify the application-owned Chairman instructions. The Chairman is asked for a natural concise synthesis, one comparison row per numbered case/main question (not one row per requested value), and short source-specific notes. Keep full-response reading, untrusted source isolation, source-local quote IDs, requested-language assessment, and truthful use of local deterministic checks. Keep the V3 JSON parser and local source/evidence validation in place.
- `tests/test_council_chairman.py`: regression coverage confirms private directives are not re-injected, the Chairman receives task-only context, and compact case-level comparison is instructed.

## Exact-head PR acceptance
PR head `7047d1f726d512c3cbe10fc643ed0b9e2f1d2711`:
- AI Council CI `50508288807`: SUCCESS — 1,517 passed / 3 skipped; HOTFIX164.30 identity PASS; release ZIP and SHA-256 verification PASS; artifact `17317817626`.
- Mobile UI `50508288735`: SUCCESS — phone viewport and Auth/restore/account-switching checks.
- Voice `50508288753`: SUCCESS.
- Supabase RLS `50508288748`: SUCCESS — local isolated stack, migrations and RLS tests.
- Runtime identity PR workflow `50508288736`: public app shell PASS; deployed-runtime subjob correctly SKIPPED in PR context (not a live deployment attestation).
- No outstanding review submissions or inline review threads. PR was squash-merged after all required checks succeeded.

## Post-merge exact Production acceptance
Production ref was read back at `00a361c3413a447d9f34d7fbeecc887908fe1225`.
- AI Council CI `50508676104`: SUCCESS — 1,517 passed / 3 skipped twice; HOTFIX164.30 release identity PASS; artifact `17318331047`.
- HOTFIX164.15 `50508676188`: SUCCESS — 1,517 passed / 3 skipped twice; artifact `17317338836`. Gated publish job was SKIPPED because fresh final live closure evidence was not available to that job.
- HOTFIX164.16 `50508676075`: SUCCESS — 1,517 passed / 3 skipped twice; artifact `17318266365`.
- HOTFIX164.17 `50508676100`: SUCCESS — 1,517 passed / 3 skipped twice; artifact `17317378705`.
- Mobile UI `50508676180`: SUCCESS.
- Voice smoke `50508676109`: SUCCESS.
- Live Streamlit Runtime Identity `50508676149`: IN PROGRESS at this report. The run is checking the deployed Git HEAD and complete source bundle. No Runtime Match for `00a361c3...` is claimed until its result or a fresh owner-authenticated in-app report proves the exact SHA.

## Safety and remaining gate
No provider API call/inference was made by code changes or CI. No credentials, billing, model allowlists, provider routing, retries, permissions, production database, Cloudflare Worker/account, Streamlit hosting controls or manual restart were changed. Strict $0; one Gemini Chairman call only; no retry, paid fallback, cascade fallback, or Local Engine remain unchanged.

Next live gate: exact owner/runtime identity for Production SHA `00a361c3413a447d9f34d7fbeecc887908fe1225`, source `git_rev_parse_HEAD`, Runtime Match=true, `source_bundle_complete=true`, HOTFIX123 PASS and public runtime probe PASS/matching attestation. Only then perform one fresh single-round acceptance Request with Groq Cloud + Cloudflare Workers AI as participants, Gemini `gemini-3.8-flash` as Chairman, Advanced Context Bridge OFF. Do not replay Request `e0ebc634ccff410ea495e3bce57dc189`.
