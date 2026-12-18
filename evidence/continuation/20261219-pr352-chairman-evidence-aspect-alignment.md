# PR #352 — Chairman comparison evidence aspect alignment

Date: 2026-12-19 (Asia/Riyadh)
Repository: `Mamoussa1966/free-chat-app`
Production branch: `gitops-v0.4-final`

## Decision and defect

The owner-supplied Request `b485ebb81bbe4ae3ab4b0909f874269e`, Round 1, proved that the Gemini and Cloudflare participant calculations were numerically correct and that Groq generated a Chairman result. The saved V3 synthesis returned `READY`, but its Cloudflare comparison excerpts did not establish the claims in their respective rows: the final-mass row quoted the initial-mass calculation, and the final-concentration row quoted only a heading. Exact quote containment had proved source attribution, not aspect relevance. This pre-fix Request remains historical evidence and is not retroactively promoted.

## Correction

PR #352, `fix(chairman): validate comparison evidence against its aspect`, adds a bounded deterministic local relevance guard to `council_chairman.py` and the Chairman V3 parser:

- an explicit initial-state excerpt cannot substantiate a final-state comparison (and vice versa);
- quantitative comparison aspects, including mass and concentration, require an excerpt containing a numeric value, not a heading or unevaluated symbolic formula;
- the parser emits only the allowlisted `QUOTE_NOT_RELEVANT_TO_ASPECT` diagnostic and keeps an invalid comparison at `PARTIAL`;
- the Chairman prompt instructs selection of numeric, stage-aligned excerpts;
- `main.py` renders the safe diagnostic in Arabic; two targeted regression tests and a UI diagnostic test were added.

This is a conservative deterministic plausibility screen, not general semantic verification or proof of factual truth. Exact-source quote checks, source coverage, application-issued source IDs, source-quality coverage, and the existing READY/PARTIAL gate remain in force. No quote is fabricated and no PARTIAL result is auto-promoted.

## Scope

Changed files: `council_chairman.py`, `main.py`, `tests/test_council_chairman.py` only.

No provider inference/API request was run by the assistant or CI. No secret, credential, provider allowlist, paid API, fallback, Local Engine, billing, permission, Cloudflare Worker/account/traffic, Supabase Production DB/Auth/RLS, or Android/APK setting was changed. No Streamlit reboot was performed. Strict `$0` remains mandatory; G9 remains `CLOSED — PASS WITH RECORDED RESIDUALS`; owner release decision `PUBLIC BETA — GO` remains unchanged.

## Merge and verification

- PR: https://github.com/Mamoussa1966/free-chat-app/pull/352
- Feature branch: `fix/chairman-evidence-aspect-alignment-20261219`
- Exact PR head: `be5d366e0e8a667a2e0320141e5819f51feeaa51`
- Base before merge: `4182a187489e2e1caa235223d51c770a9d314187`
- Squash merge SHA and current Production HEAD: `788dd13789bfe13dacecdeccb24eb1777f001336`
- PR-head AI Council CI #6002 / run `50392013317`: SUCCESS; 1,464 passed / 3 skipped; Production Core, frozen provider identity, HOTFIX164.30 release identity, ZIP/SHA verification PASS.
- PR-head Mobile UI #464 / run `50392013407`: SUCCESS, including phone viewport and Auth login/encrypted restore/account switching.
- PR-head Voice #567 / run `50392013471`: SUCCESS.
- PR-head isolated Supabase RLS #712 / run `50392013490`: SUCCESS; local migrations and two-account isolation passed; local stack torn down.
- PR-head Runtime Identity #266 / run `50392013423`: public shell PASS; deployed-runtime SHA subjob SKIPPED because it was a PR event, not deployment proof.
- Post-merge AI Council CI #6003 / run `50392501639`: SUCCESS on exact Production SHA; 1,464 passed / 3 skipped; Production Core PASS; HOTFIX164.30 and frozen provider identity PASS; release ZIP round-trip PASS. Candidate ZIP SHA-256: `9e6338751d7833fa9276991d882544a23dcca1e541f899f8365da3c5e84627dc`. Artifact #17268898368 (outer artifact digest `sha256:f89ad7a212b2bbdc093800876f95b219f5a90146be072c7fa1269446a5d90c57`). Attestation explicitly records `live_deployment_closure_proven=false`.
- Post-merge HOTFIX164.15 #413 / run `50392501670`: SUCCESS for validator/full tests/ZIP; publication-after-final-closure subjob SKIPPED by design, no release-publication claim.
- Post-merge HOTFIX164.16 #396 / run `50392501644`: SUCCESS; 1,464 passed / 3 skipped, Production Core and scope guards PASS, ZIP round-trip PASS.
- Post-merge HOTFIX164.17 #392 / run `50392501566`: SUCCESS; 1,464 passed / 3 skipped, Production Core and scope guards PASS, ZIP round-trip PASS.
- Post-merge Mobile UI #465 / run `50392501567`: SUCCESS, real Council phone viewport PASS; Auth browser subjob SKIPPED by workflow policy.
- Post-merge Voice #568 / run `50392501616`: SUCCESS.
- Production branch `gitops-v0.4-final` was directly read after merge and matched `788dd13789bfe13dacecdeccb24eb1777f001336`.

## Remaining deployment/functional boundary

At this evidence cutoff, the post-merge hosted Runtime Identity workflow #267 / run `50392501522`, job `155473882676`, was still `IN_PROGRESS` at `Wait for Streamlit deployment and verify live Git HEAD plus source bundle`. The PR-triggered Runtime Identity job skipped its deployed-SHA subjob and is not used as deployment evidence. The last owner-authenticated Runtime attestation at SHA `4182a187489e2e1caa235223d51c770a9d314187` is historical and cannot attest `788dd13789bfe13dacecdeccb24eb1777f001336`.

Do not submit a new participant/Chairman Request until the live Production Runtime Identity is proven for exact SHA `788dd13789bfe13dacecdeccb24eb1777f001336`, with source `git_rev_parse_HEAD`, `source_bundle_complete=true`, and valid source/module SHA-256 digests. If the current read-only Runtime Identity workflow cannot prove it, use the existing owner-authenticated app sidebar `🛠️ معلومات الإصدار والتشغيل (متقدم)` → `📋 نسخ التقرير` and share only Runtime checkout commit, Runtime commit source, and Runtime source identity JSON. Do not share secrets or environment values and do not repeat an anonymous browser probe merely to seek a PASS.

After exact runtime identity is established, the next and only required live functional acceptance is one new owner-triggered Request using the existing canonical mass-balance test: Gemini + Cloudflare Workers AI as ordinary participants; Groq `openai/gpt-oss-20b` as Chairman-only; one round; final synthesis ON; Advanced Bridge OFF; existing Free-tier gates. The old Request `b485ebb81bbe4ae3ab4b0909f874269e` must not be replayed or retroactively accepted. Acceptance must include both participant SUCCESS results, validated Gemini provider `modelVersion`, Groq Chairman SUCCESS, local parser `READY`, comparison excerpts that substantiate each aspect for every source, one quality assessment per source, and explicit evidence/uncertainty distinction.
