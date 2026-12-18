# AI Council — PR #353 Domain-neutral Chairman coverage — Production acceptance

**Date:** 2026-12-19  
**Repository:** `Mamoussa1966/free-chat-app`  
**Production branch:** `gitops-v0.4-final`

## Disposition

PR #353 is CLOSED / MERGED by squash. Its merge commit is `dd508d9a5486db7e245275494820d29f08dd0bf5`, and the protected Production branch was directly re-read at that exact SHA.

- PR: https://github.com/Mamoussa1966/free-chat-app/pull/353
- Feature branch: `fix/chairman-domain-neutral-coverage-validation-20261219`
- Exact PR head: `879ffebf9fe3ee2e684d07b9ee7a9e76ecec7fe6`
- Previous Production base: `788dd13789bfe13dacecdeccb24eb1777f001336`
- Merge SHA: `dd508d9a5486db7e245275494820d29f08dd0bf5`
- Changed files: `council_chairman.py`, `main.py`, `tests/test_council_chairman.py`

## Defect addressed

Chairman v3 had two distinct concepts entangled in comparison coverage:

1. Whether a participant materially discussed the requested aspect.
2. Whether the participant's answer was correct.

A wrong or inconsistent answer could be classified `NOT_ADDRESSED`, concealing the fact that it had answered the aspect and preventing the comparison matrix from representing the disagreement. A separate narrow relevance check also risked being too engineering-specific for general user topics.

## Implementation

- The Chairman prompt now explicitly defines coverage as presence, not correctness. A wrong, unsupported or conflicting answer remains `ADDRESSED` when it materially discusses the aspect; correctness is represented separately through the comparison classification and synthesis.
- `NOT_ADDRESSED` is rejected if conservative lexical evidence shows that the participant response contains even a partial topic mention. Ambiguous/synonym-only mentions should remain `UNCLEAR`, not be erased.
- Comparison quote relevance uses domain-neutral lexical anchors, English and Arabic normalization, cautious Arabic clitic/inflection handling, and the existing initial/final-stage checks.
- Quantitative aspects still require a reported numeric value. A heading or an unevaluated symbolic formula is not sufficient evidence.
- Context may be inherited for a value-only quote only from an adjacent short heading, not an unrelated neighboring sentence.
- Exact same-source quote provenance, application-issued source IDs, participant coverage, source-quality completeness and the existing READY/PARTIAL gate remain enforced.
- A safe Arabic UI diagnostic was added for a false `NOT_ADDRESSED` classification.

This is a conservative local plausibility/relevance check, **not** general semantic entailment or factual-truth verification. Synonyms, implicit reasoning and context-heavy prose may still require `UNCLEAR` or human inspection. No external factual measurements or citations are inferred.

## Generalized regression coverage

The exact PR-head CI added/updated tests for:

- A wrong final mass cannot be hidden as `NOT_ADDRESSED`.
- Correct and incorrect numeric answers remain `ADDRESSED` and can be represented as `DISAGREEMENT` with each source's own quote.
- An unrelated consumer-product quote (screen brightness) cannot substantiate battery life.
- Software/API rate-limit content and Arabic industrial corrosion content can be matched to their actual aspects.
- A partial mention of product performance cannot be labeled `NOT_ADDRESSED`.
- A bare numeric/unit quote may inherit context from a short heading, but not from a neighboring unrelated sentence.
- A genuinely one-sided comparison still passes when the second source contains no relevant discussion.
- Safe diagnostic rendering does not reveal raw provider text.

## Exact PR-head verification

On PR head `879ffebf9fe3ee2e684d07b9ee7a9e76ecec7fe6`:

- AI Council CI PR run `50399799871`: SUCCESS — **1,470 passed / 3 skipped / 0 failed**.
- Duplicate push CI run `50399793886`: SUCCESS on the same PR head.
- Mobile phone viewport run `50399799895`: SUCCESS.
- Auth UI / encrypted restore / account-switching job within run `50399799895`: SUCCESS on pinned test identities.
- Voice virtual-microphone run `50399799912`: SUCCESS.
- Isolated local Supabase RLS/two-account test run `50399799867`: SUCCESS; local stack teardown completed successfully; no Production DB operation.
- Public Streamlit shell check in PR Runtime workflow `50399799875`: SUCCESS. Its deployed-runtime subjob was skipped on the PR event and is not Production runtime proof.
- Supabase Preview was skipped in PR context by the configured integration policy.

## Exact post-merge Production verification

On Production SHA `dd508d9a5486db7e245275494820d29f08dd0bf5`:

- AI Council CI run `50400228212`: SUCCESS — **1,470 passed / 3 skipped / 0 failed**; frozen HOTFIX164.30 identity, Production Core, release ZIP, detached SHA-256 and ZIP round-trip passed. CI artifact `17271817226`; uploaded artifact SHA-256 `2d9cc512c55cd505fdca7807fc12f790034b213efdf9e24667b5505907bf7b32`.
- HOTFIX164.15 run `50400228267`: SUCCESS; full tests, validator and ZIP round-trip passed. Publication-after-final-closure step was skipped by the workflow's normal gate; no public release publication is claimed.
- HOTFIX164.16 run `50400228276`: SUCCESS; regression, core identity, scope guards and ZIP verification passed.
- HOTFIX164.17 run `50400228335`: SUCCESS; regression, frozen provider identity, scope guards and ZIP verification passed.
- Mobile phone viewport run `50400228315`: SUCCESS.
- Voice virtual-microphone run `50400228302`: SUCCESS.
- Supabase Preview run `155500781550`: SUCCESS.
- Workers Builds check `155500641395`: SUCCESS. This is build-check evidence only; it does not prove Cloudflare account billing, plan, usage or traffic.
- Read-only Production status run `50400360062`: SUCCESS.
- Post-merge Auth UI and public shell subjobs were skipped by workflow policy; the equivalent Auth UI acceptance did pass on the exact PR head.

## Runtime identity boundary

- Production branch HEAD was directly verified as `dd508d9a5486db7e245275494820d29f08dd0bf5`.
- Post-merge Runtime Identity workflow `50400228283`, job `155500486718`, was **IN_PROGRESS at this evidence cutoff** at `Wait for Streamlit deployment and verify live Git HEAD plus source bundle`. No new Runtime Match is claimed.
- The owner-provided Runtime attestation for the previous SHA `788dd13789bfe13dacecdeccb24eb1777f001336` is valid only for that prior commit and must not be reused to prove the new merge SHA.
- The Runtime workflow contains an owner-directed marker `[OWNER_SKIP_KNOWN_ANONYMOUS_RUNTIME_PROBE]`; the PR #353 squash commit message did not contain it, so the push-triggered anonymous Runtime check started automatically. No manual dispatch or rerun was made. Do not repeat this anonymous probe or weaken Streamlit access settings.
- To close the new runtime identity, use the existing owner-authenticated sidebar `🛠️ معلومات الإصدار والتشغيل (متقدم)` → `📋 نسخ التقرير` and provide only:
  - Runtime checkout commit = `dd508d9a5486db7e245275494820d29f08dd0bf5`
  - Runtime commit source = `git_rev_parse_HEAD`
  - Runtime source identity JSON with `observed_git_commit_sha` equal to the merge SHA, `source_bundle_complete=true`, valid 64-hex `source_bundle_sha256` and `public_runtime_probe_module_sha256`, and the current `main_room_ui_revision`.
- No secrets, credentials, access headers, process environment, reboot or access-policy change are needed.

## Cost, governance and non-actions

- Strict `$0` preserved. No provider inference/API calls by the assistant or CI, paid API/fallback, Local Engine, or external credits.
- No provider credentials, model allowlists, secrets, billing, permissions, Cloudflare account/Worker settings/traffic, Supabase Production DB/Auth/RLS/data, Android/APK or Streamlit access configuration changed.
- No manual workflow dispatch/rerun or Streamlit reboot was performed.
- G9 remains `CLOSED — PASS WITH RECORDED RESIDUALS`; owner release decision `PUBLIC BETA — GO` remains unchanged.

**Acceptance boundary:** PR #353 code merge and its exact-head plus post-merge CI/companion checks are PASS. The new live Runtime Identity remains NOT PROVEN at this snapshot. A new owner-triggered functional Chairman request must not be submitted until that exact new Production Runtime identity is established.
