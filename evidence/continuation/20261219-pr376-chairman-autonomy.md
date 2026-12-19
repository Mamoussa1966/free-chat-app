# PR #376 — Chairman narrative-first autonomy (2026-12-19)

## Production change
- PR: https://github.com/Mamoussa1966/free-chat-app/pull/376
- PR head: `7158296fe8093d75a13a84fdce1da689ae109927`
- Squash merge: `0882103544cef6e92611995af6ab8e284cdd13dc`
- Target: `gitops-v0.4-final`
- The merged Production source was re-read from `gitops-v0.4-final`; the narrative autonomy directive, bounded Chairman draft snapshot and draft renderer are present.

## Root cause addressed
The Chairman prompt had over-prescribed a one-row-per-numbered-case comparison, required every source slot to be filled, requested short executive summaries and concise comparison notes, and supplied placeholder findings/consensus/disagreement examples. The parser/UI then withheld useful analysis when exact quote or matrix checks failed. The live Request `f1c21ef83ae74b46ac08092676dc03eb` showed these limitations: Groq and Cloudflare responses had substantive calculations and errors, but differing multilingual section headings and invalid/incomplete quote matches caused some comparisons to be classified UNCLEAR/NOT_COMPARABLE or hidden.

## Implemented
- Replaced the rigid Chairman instruction style with narrative-first autonomy: Chairman chooses the report structure, depth, headings, comparison dimensions, explanations and recommendations based on the actual task.
- Explicitly instructs Chairman to scan complete responses, match semantically across languages/scripts, identify truncation and errors, and assess language per requested section.
- Removed forced one-row-per-case and fill-every-source-slot requirements.
- Removed placeholder findings, comparison rows, source-quality rows, consensus and disagreement examples; optional arrays may be empty.
- Empty comparison and source-quality arrays are accepted as valid when prose is more useful.
- Increased per-item normalized text capacity from 2,400 to 8,000 characters; total normalized output remains bounded at 80,000 characters and Gemini output at 8,192 tokens.
- Preserves a bounded and redacted `chairman_draft` when strict validation rejects a section. The UI now renders useful unverified draft analysis instead of hiding it, with clear unverified labels.
- Exact quote ownership, source-ID validation, source isolation, deterministic checks, contradiction handling and the distinction between participant claims and independent verification remain in force.

## Acceptance evidence
### Exact PR head
- AI Council CI run `50516280277`: SUCCESS — 1,521 passed / 3 skipped; HOTFIX164.30 identity PASS; ZIP checksum and round-trip PASS; artifact `17320779183`.
- Supabase RLS `50516280270`: SUCCESS; isolated local stack, migrations and PostgreSQL RLS tests passed; stack stopped.
- Mobile/Auth UI `50516280229`: SUCCESS (phone viewport and Auth restore/account-switching jobs).
- Voice `50516280222`: SUCCESS.
- PR Runtime Acceptance `50516280201`: workflow SUCCESS; deployed-production-runtime subjob SKIPPED as expected in PR context.

### Post-merge Production SHA `0882103544cef6e92611995af6ab8e284cdd13dc`
- AI Council CI `50516627869`: SUCCESS — 1,521 passed / 3 skipped; HOTFIX164.30 identity PASS; release ZIP checksum and round-trip PASS; candidate SHA-256 `1c3bc1b36d7ccadeb435f6141cfc1664c160b18c95b25e3f5dca5ae19eb4696a`; artifact `17320954167`.
- HOTFIX164.15 `50516627789`: SUCCESS; publish-only final-closure subjob SKIPPED (not a failure).
- HOTFIX164.16 `50516627827`: SUCCESS.
- HOTFIX164.17 `50516627792`: SUCCESS.
- Mobile UI `50516627822`: SUCCESS.
- Voice `50516627989`: SUCCESS.
- Live Streamlit Runtime Identity `50516627913`: IN_PROGRESS at the time of this evidence update, waiting to verify deployed Git HEAD and source bundle. No live Runtime Match PASS is claimed yet. This gate must be resolved before the next live Chairman request.

## Invariants / non-actions
- No provider inference/API calls were made by CI.
- No credentials, secrets, billing, account permissions, model allowlists, Cloudflare Worker settings, production database or hosting settings were changed.
- Strict $0, Gemini Free-only eligibility, one Chairman invocation, no retry, no paid fallback and no Local Engine remain unchanged.
- No manual Streamlit reboot was performed.

## Next gate
Wait for automated Runtime Identity run `50516627913`. If it cannot prove exact deployed SHA `0882103544cef6e92611995af6ab8e284cdd13dc`, obtain the owner's in-app identity block for this exact SHA. Do not replay Request `f1c21ef83ae74b46ac08092676dc03eb`; after exact live identity is proven, run one new single-round acceptance request with the same two free participant seats and Gemini Chairman.