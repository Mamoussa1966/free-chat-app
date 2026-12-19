# PR #362 — Arabic / multilingual Chairman comparison correction

Date: 2026-12-19
PR: https://github.com/Mamoussa1966/free-chat-app/pull/362
Feature head: a037cf0287d803671bfada93aeda5ecda0574366
Production merge SHA: 3680a188433dc9eb1fd5ebabd2c9769db8772d0a
Owner Request: e9725d0904904ca4b0b1b2fbdfaadcf6

## Triggering evidence
Gemini returned correct core results for the four multilingual subtasks. Cloudflare returned HTTP 200 but claimed 87.5% logistics capacity utilization instead of 73.61%, and did not substantiate all requested details. Chairman returned PARTIAL and the comparison matrix was withheld. Diagnostics showed Gemini quote-relevance false negatives and a contradicted NOT_ADDRESSED label for Cloudflare. Context handoff was not proven because source output was unavailable in the target payload.

## Root cause
A local lexical checker rejected exact source-local evidence when the Arabic aspect and English/French/Spanish excerpt used different writing systems. A NOT_ADDRESSED conflict also invalidated the whole matrix rather than preserving explicit uncertainty.

## Corrective implementation
- Preserve application-owned source IDs and exact quote handles bound to their original response.
- Do not reject Arabic-aspect / Latin-script source quotes solely for lack of shared tokens. Model semantic relevance is disclosed as model-assessed, not deterministic proof.
- Keep numeric and initial/final-stage checks. Add normalized Arabic final-stage variants.
- Downgrade only ambiguous Arabic-aspect / Latin-or-mixed-source NOT_ADDRESSED cases with an actual topic mention to UNCLEAR; same-language NOT_ADDRESSED remains fail-closed.
- Use NOT_COMPARABLE when previous row classification no longer fits.
- No production data, credentials, service settings, billing, permissions or provider calls were changed.

## Validation
PR-head a037cf0287d803671bfada93aeda5ecda0574366:
- AI Council CI #50466866180 and #50466941153: SUCCESS, 1,480 passed / 3 skipped / 0 failed.
- Push CI #50466924680 and #50466862669: SUCCESS.
- Public Streamlit shell #50466941214: SUCCESS; Runtime identity subjob skipped in PR context.

Post-merge Production SHA 3680a188433dc9eb1fd5ebabd2c9769db8772d0a:
- AI Council CI #50467088430: SUCCESS, 1,480 passed / 3 skipped / 0 failed.
- HOTFIX164.15 #50467088402: SUCCESS, 1,480 passed / 3 skipped / 0 failed.
- HOTFIX164.16 #50467088395: SUCCESS, 1,480 passed / 3 skipped / 0 failed.
- HOTFIX164.17 #50467088433: SUCCESS, 1,480 passed / 3 skipped / 0 failed.
- Candidate ZIP SHA-256: be46c88ebd49fb4cb105a307d18d8619491c821a222605a2ce78d9e29b71d843; sidecar and ZIP round-trip verified.
- Runtime workflow #50467088409: IN_PROGRESS at report cutoff; no post-merge Runtime Match claimed.

## Required next boundary
Obtain one owner-authenticated in-app Runtime report for exact SHA 3680a188433dc9eb1fd5ebabd2c9769db8772d0a. Require observed Git SHA match, Runtime Match=True, complete source bundle, public probe PASS/match, valid SHA-256 digests and current UI revision. Do not run a new provider Request or reboot Streamlit before exact identity confirmation.

Strict $0; G9 CLOSED — PASS WITH RECORDED RESIDUALS; owner PUBLIC BETA — GO unchanged.


## Post-merge CI completion update
All post-merge code/package checks have now completed successfully on exact Production SHA \`3680a188433dc9eb1fd5ebabd2c9769db8772d0a\`:
- AI Council CI #50467088430: SUCCESS — 1,480 passed / 3 skipped / 0 failed.
- HOTFIX164.15 #50467088402: SUCCESS — 1,480 passed / 3 skipped / 0 failed; guarded publish stage skipped.
- HOTFIX164.16 #50467088395: SUCCESS — 1,480 passed / 3 skipped / 0 failed.
- HOTFIX164.17 #50467088433: SUCCESS — 1,480 passed / 3 skipped / 0 failed.
- Candidate ZIP SHA-256 remains \`be46c88ebd49fb4cb105a307d18d8619491c821a222605a2ce78d9e29b71d843\`; checksum sidecar and archive integrity passed.

The deployed Runtime Identity workflow #50467088409 is still in progress at the hosted Streamlit deployment wait step. The exact Production checkout is confirmed, but a live Runtime Match is not yet established.
