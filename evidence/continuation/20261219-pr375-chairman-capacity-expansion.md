# PR #375 — Chairman capacity expansion and post-merge verification

Date: 2026-12-19 (UTC)

## Change and diagnosis

Owner Request `19234c7c14684bc680416c275ff62cb6` returned HTTP 200 from Gemini Chairman `gemini-3.8-flash`, but failed as `provider_output_truncated` after 35.202 seconds. The earlier Chairman implementation had a 4,096-token structured output ceiling, a 90-second execution timeout, and a 10,000-character cap for each participant source.

PR #375 expands these bounded resources without relaxing cost or evidence protections:
- Chairman execution window: 90 -> 180 seconds.
- Per-participant source text: 10,000 -> 20,000 characters.
- Gemini/Groq structured Chairman output token cap: 4,096 -> 8,192.
- Locally accepted normalized output text: 40,000 -> 80,000 characters.
- Per-item string normalization cap: 1,200 -> 2,400 characters.
- Added a regression proving a tail sentinel at the 20,000-character source boundary is retained in the manifest, prompt and local validation text.

The V3 structured response contract, source-local evidence quote handles, source isolation, local deterministic task checks, full source scanning, model allowlist and Free-tier attestations remain in force. One invocation only; no retries, paid fallback or Local Engine.

## Pull request and merge

PR: https://github.com/Mamoussa1966/free-chat-app/pull/375
Branch: `fix/chairman-180s-20k-sources-8192-output-20261219`
Final PR head: `fcaf7b6bfd53890ee0d15e7236964f2f04f48852`
Squash merge / Production HEAD: `cacfccec9e9805974f3fbca708956bd1c6f48c0d`
Production branch: `gitops-v0.4-final`

## Exact PR-head acceptance

All required workflows completed successfully on the exact PR head:
- AI Council CI `50512160152`: SUCCESS — 1,518 passed / 3 skipped twice; HOTFIX164.30 release identity PASS; candidate ZIP/sidecar SHA-256 and ZIP integrity PASS; artifact `17319452343`.
- Supabase RLS `50512160150`: SUCCESS — isolated local stack started, versioned migrations applied, PostgreSQL RLS tests passed, isolated stack stopped.
- Mobile UI `50512160147`: SUCCESS — real phone viewport and Supabase Auth/encrypted restore/account switching.
- Voice `50512160175`: SUCCESS.
- Live Runtime Acceptance `50512160314`: public app shell PASS; deployed runtime job skipped in PR context as designed.
- No review submissions or inline review threads existed; PR was mergeable.

The first transient CI run failed because one test's mock still passed 4,096 while asserting the updated 8,192 contract. This was corrected before merge; no production code rollback or weakening was needed.

## Post-merge exact Production checks

On exact Production SHA `cacfccec9e9805974f3fbca708956bd1c6f48c0d`:
- AI Council CI `50512493955`: SUCCESS — 1,518 passed / 3 skipped twice; HOTFIX164.30 identity PASS; ZIP SHA-256 sidecar and round-trip PASS; artifact `17319023608`; candidate ZIP SHA-256 `1b9cab1c5a9cbd5d0783e0a0880c983a37c34a6ca315fbb43ae9b56f16529963`.
- Mobile UI `50512493938`: SUCCESS.
- Voice `50512493950`: SUCCESS.
- HOTFIX164.15 `50512494047`: SUCCESS; gated publish subjob SKIPPED because it requires explicit live final-closure evidence.
- HOTFIX164.16 `50512494001`: SUCCESS.
- HOTFIX164.17 `50512493978`: SUCCESS.
- Live Runtime Identity `50512493946`: IN_PROGRESS at the time of this record. Its deployed-runtime job is checking the live Streamlit Git HEAD and complete source bundle against the exact Production SHA above. Do not claim live Runtime Match PASS until this workflow reports the exact SHA, `git_rev_parse_HEAD`, Runtime Match, complete source bundle, HOTFIX123 and public probe all PASS.

## Cost and production-safety invariants

No provider inference/API call was made by CI. No credentials, secrets, billing, account permissions, provider allowlist, Free-tier gate, retry/fallback behavior, production database, Cloudflare settings or manual Streamlit restart were changed. This change raises resource ceilings for the existing single free Chairman call only.

## Next gate

Await workflow `50512493946` to prove exact deployed Streamlit Runtime Identity for `cacfccec9e9805974f3fbca708956bd1c6f48c0d`. Then the owner can run one fresh, single-round acceptance Request with Groq Cloud and Cloudflare Workers AI as participants and Gemini `gemini-3.8-flash` as Chairman; Advanced Context Bridge OFF. Do not replay prior Request IDs.


## Owner-supplied live Production Runtime Identity — PASS (2026-12-19 16:53 UTC)

The owner supplied a fresh in-app Runtime source identity report after PR #375 was merged. It exactly attests the new Production SHA:
- Runtime checkout / `git_rev_parse_HEAD`: `cacfccec9e9805974f3fbca708956bd1c6f48c0d`.
- Production branch target: `gitops-v0.4-final`; current Production HEAD matches.
- `observed_git_commit_from_git=true`; `runtime_commit_display_matches_attestation=true`; `public_runtime_probe_matches_runtime_attestation=true`.
- `Runtime Match=True`; `source_bundle_complete=true`.
- `HOTFIX123 Release Identity Gate: PASS`; Frozen Provider `V22.1-HOTFIX123.2-SINGLE-REQUEST-DETERMINISM-LIVE-CASCADE`.
- V26.3 authoritative Conversation Persistence and HOTFIX145 Core were reported preserved.
- Public probe schema `ai-council-public-runtime-identity/v1`, result `PASS`; module SHA-256 `a990f2af935c31556598c39d0838def90b4bbdd43e918ddf392bf6e54baf8e29`; source-bundle SHA-256 `1f54158c3e5dfa310346dae55eca02f7f8a4f5898486fd768bd84a8d05cba3be`.
- Runtime source bundle contract `hotfix164.30-deployment-source-attestation/v1`; bundle SHA-256 `07a61e970ab1a6b8053c17230ed5f42db431f267ed2c5b0f3f24dbc62e344cee`.
- Runtime process started `2026-12-19 19:52:28 AST`; source-identity probe execution `2026-12-19T16:53:20.005Z`.

**Evidence distinction:** automated push Runtime Identity workflow `50512493946` ended FAILURE. The owner-supplied in-app report above is a separate direct runtime attestation and is accepted as the current live owner evidence because it records the exact expected Production SHA, `git_rev_parse_HEAD`, complete source bundle, HOTFIX123 PASS and public probe/attestation match. Do not misstate the GitHub workflow as successful.

**Next:** one fresh single-round Chairman acceptance Request is now authorized by the live identity evidence: Groq Cloud + Cloudflare Workers AI participants; Gemini `gemini-3.8-flash` Chairman only; Advanced Context Bridge OFF; no extra Chairman-only user prompt block; no replay of earlier Request IDs.
