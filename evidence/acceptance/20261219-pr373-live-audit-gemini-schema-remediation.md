# PR #373 — Live audit and Gemini schema remediation

Date: 2026-12-19 (Asia/Riyadh)
Production parent: `e0e3965f78017042d09f474083674c563c5c27ee`
Merged Production commit: `4ce3eeca7af5731afe57e884c04ab21da644f4fb`
Pull request: https://github.com/Mamoussa1966/free-chat-app/pull/373
Owner Request reviewed: `1c07b77172d84c20b2958de824d418fc`, Round 1

## Live findings

- Groq `openai/gpt-oss-20b`: HTTP 200. Case 1 and Case 3 were correct. Case 2 incorrectly asserted `shallow is original: True`; Case 4 returned compound amount 5,436.88, compound interest 636.88, and difference 24.88 instead of the independently calculated 5,438.38, 638.38, and 26.38.
- Cloudflare `@cf/zai-org/glm-4.7-flash`: HTTP 200. Case 1's final result line contained unused capacity 2.05 t instead of 2.25 t; its explanation contained the correct value, which exposed cross-field extraction contamination. Case 2 reported the original object unchanged instead of reflecting the nested shallow-copy mutation. Case 3 was correct. Case 4 returned 5,435.89 / 635.89 / 23.89 rather than 5,438.38 / 638.38 / 26.38.
- Gemini Chairman `gemini-3.8-flash`: one HTTP 400 / `INVALID_REQUEST` after 59.597 s; no final synthesis. The exact provider schema field rejected was not retained, so the specific root cause is not asserted as proven.

## Code changes in PR #373

1. `council_deterministic_audit.py`: field extraction now searches final rows first and bounds a value to its own label and the next recognized field. This prevents later labels on the same line from being parsed as the current field.
2. `council_deterministic_audit.py`: Python copy auditing now parses Python/JSON dict literals safely, recognizes the Arabic “final state of object” table labels and Arabic yes/no identity answers, and flags wrong object states and identity claims.
3. `council_chairman.py`: Gemini's API-side response schema now uses structural object/array/string types and required property names. Enum membership, source-ID binding, evidence requirements, and cardinality checks remain enforced by the local Chairman V3 validator; the one-call/no-retry/no-fallback contract is unchanged.
4. `tests/test_council_chairman.py`: added table-format regressions, a same-line multi-label arithmetic regression, and structural-schema assertions.

Google's official Structured Output documentation warns that complex schemas can produce HTTP 400 / INVALID_ARGUMENT and recommends reducing enum and other schema complexity. That supports schema simplification as the leading remediation hypothesis; it does not prove the exact cause of the earlier request's 400:
https://docs.cloud.google.com/gemini/platform/models/capabilities/control-generated-output?hl=en

## Verification

- PR #373 merged by squash; PR head `72555137ed870fec55fad54c5bb65e3cff89bcbd`.
- PR CI `50504028937`: SUCCESS, 1,516 passed / 3 skipped in each of two complete runs; release artifact `17315734271`.
- PR Live Runtime Acceptance `50504029066`: SUCCESS.
- Production HEAD after merge: `4ce3eeca7af5731afe57e884c04ab21da644f4fb`.
- Post-merge AI Council CI `50504207025`: SUCCESS, 1,516 passed / 3 skipped in each of two complete runs. Release candidate ZIP SHA-256 `7a4a94bfeaacb21d1769794b9a1ae84d09cd32b4d7e708eba1785a6b82beeb99`; artifact `17315873059`; ZIP and SHA-256 sidecar validation passed.
- Post-merge HOTFIX164.15 `50504207065`: SUCCESS.
- Post-merge HOTFIX164.16 `50504207008`: SUCCESS.
- Post-merge HOTFIX164.17 `50504207047`: SUCCESS.
- Post-merge Live Runtime Identity Acceptance `50504207097`: IN_PROGRESS at time of this note; its deployed Streamlit SHA check has not yet produced a result. CI and merge do not prove the hosted Streamlit process has switched to the new commit.

## Cost and change boundary

No model/provider API call was made by this remediation or CI. No secret, credential, billing setting, account permission, Cloudflare configuration, production data, or hosting setting was changed; no hosting restart was requested. Strict zero-cost provider eligibility, model allowlists, Gemini one-call invocation, no retries, no paid fallback, and no Local Engine remain unchanged.

## Next acceptance gate

Require a fresh owner-supplied in-app Runtime Identity report for exact SHA `4ce3eeca7af5731afe57e884c04ab21da644f4fb`, with `git_rev_parse_HEAD`, Runtime Match=true, complete source bundle, and matching public runtime probe. The earlier proof for `e0e396...` does not attest the merged SHA. After that, make one new Request / one Round using only the two free participant seats (Groq Cloud + Cloudflare Workers AI) and Gemini `gemini-3.8-flash` as separate Chairman, with advanced context sharing OFF. Verify actual Chairman JSON Schema mode, local V3 `READY`, `invocation_count=1`, `STOP` / `COMPLETED`, and source-bound output. Do not replay old Requests or issue direct provider calls.
