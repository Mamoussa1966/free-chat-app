# AI Council — Groq Cloud integration: Production merge and acceptance record

**Recorded:** 2026-12-17 (Asia/Riyadh)  
**Repository:** `Mamoussa1966/free-chat-app`  
**Production branch:** `gitops-v0.4-final`  
**Production commit:** `c881b31a7d5ea858b2e73988e933d4710eb54f94`

## Outcome

PR #317 (`feat(provider): add Groq Cloud Free-tier seat with fail-closed billing guard`) was squash-merged successfully. The merge commit is `c881b31a7d5ea858b2e73988e933d4710eb54f94`. A subsequent direct GitHub branch read confirmed that protected `gitops-v0.4-final` points to this exact SHA. PR #317 is CLOSED / MERGED.

- PR feature head: `acd68aad55495a9d091d9374d8a45c45d968e079`
- PR base before merge: `17af0bf29b70543fd2424293fda1513eb648d7cc`
- Changed files: `README.md`, `providers.py`, `tests/test_groq_cloud_policy.py`
- Merge method: Squash, guarded by `expected_head_sha=acd68aad55495a9d091d9374d8a45c45d968e079`

## Integrated provider contract

- Groq Cloud is a provider identity distinct from xAI Grok.
- Official endpoint: `https://api.groq.com/openai/v1/chat/completions`.
- Initial model allowlist: `openai/gpt-oss-20b` only.
- Groq occupies room seat 8 only when a syntactically valid `GROQ_API_KEY` is configured; configurable extra agents start at seat 9 in that case. Without the credential, the existing seat layout remains unchanged.
- Dispatch is fail-closed. It requires `GROQ_API_KEY`, the explicit model in `GROQ_FREE_MODELS`, `GROQ_API_ZERO_COST_CONFIRMED=true`, `GROQ_API_ZERO_COST_CONFIRMED_KEY_SHA256` matching the exact active key, `GROQ_API_ZERO_COST_CONFIRMED_BILLING_TIER=FREE`, and `GROQ_API_ZERO_COST_CONFIRMED_NO_PAID_BILLING=true`.
- These are operator attestations bound to the key fingerprint; they are not an independent live billing-tier API proof. The source comments explicitly preserve that distinction.
- Actual execution credentials are checked against the attested key fingerprint. Caller-supplied models cannot bypass the one-model allowlist. HTTP 429/rate/quota exhaustion terminates the attempt; there is no second-model or cross-provider fallback.

## CI and post-merge evidence

PR-head runs:
- AI Council CI, PR event #49962204527 — SUCCESS; `1,361 passed, 3 skipped`.
- AI Council CI, push event #49962197784 — SUCCESS; `1,361 passed, 3 skipped`.
- PR-head release candidate artifact #17074847643; SHA-256 `5108f97de0370ed6c7e0efc0c15c080a81c1012c8629c137f34a06c4d143ac9f`.

Exact Production merge-SHA runs:
- AI Council CI #49963244646 — SUCCESS; `1,361 passed, 3 skipped`; artifact #17073814797; SHA-256 `286e9f6ccbe15ab4c6664144655edf0ec1c4ea302530f7ba992519a69970a7c4`.
- HOTFIX164.15 #49963244935 — SUCCESS; `1,361 passed, 3 skipped`; artifact #17075556331; SHA-256 `da11d26e2a81fbe34ef6234432b60b96f14607a5dcb6fd8f7e007ad426b14f7c`.
- HOTFIX164.16 #49963244731 — SUCCESS; `1,361 passed, 3 skipped`; artifact #17075163406; SHA-256 `5269b184a982f61e40dbffde2b310b855b5b55f998fffcb74efb5980855b18bb`.
- HOTFIX164.17 #49963244582 — SUCCESS; `1,361 passed, 3 skipped`; artifact #17075226020; SHA-256 `e93ba7bc153ab154f2c3c79366646c78c214553cd375b8161849a6a07b111443`.

The four post-merge workflows independently passed the complete regression suite, Production Core checks, frozen identity/scope checks and ZIP verification. No successful workflow was rerun.

## Production status report and interpretation

Read-only Production Status Report run #49963386092 completed SUCCESS on the same merge SHA and uploaded artifact #17074922598 (2,987 bytes; SHA-256 `d7df9ea4b7561166a5451f4b8cab33c0227ef05c032a3be4101a575649859988`). Its JSON `report_status` is `WARN`, while `ci.current_commit_status` is `PASS`.

The warning is repository-history scope, not a failed check on the merged Groq commit: the report samples up to 1,000 Actions runs over 30 days and lists earlier intermediate Groq feature-branch commits whose CI failed before later corrections and successful PR-head/Production runs. It also lists an older Android workflow failure from the previous Production SHA. Those historic entries are retained as audit history and are not reclassified as current Groq failures.

The report also says its latest deployed-commit closure is an older run on another branch/commit and therefore **does not prove current live hosted deployment**. Consequently this record confirms the source merge and exact-commit automation acceptance, but does not claim that the hosted Streamlit process has loaded this SHA.

## $0 and live-dispatch boundary

- No Groq API inference/request was sent during implementation, tests, merge or post-merge checks.
- No Groq key or other secret was created, read, changed or disclosed by this work; no billing plan, account setting, permissions or Production service configuration was changed.
- No paid operation or fallback was used. Strict `$0` was preserved.
- The provider integration is source-merged but **live Groq execution is not yet validated**. Dispatch must remain closed unless the exact account/key Free eligibility and no-paid-billing conditions are verified and the required protected settings are supplied securely in the app's secret/configuration store. Never put the API key in chat, source, logs or reports.
- A successful real response and its canonical `Message → Request → Round` persistence chain have not been demonstrated; do not describe that live acceptance as PASS.

## External provider terms relied upon

Groq's published Free Plan limits list `openai/gpt-oss-20b` (10 RPM, 100 RPD, 8K TPM and 200K TPD); rate-limit exhaustion returns HTTP 429. Groq states that moving from Free to Developer requires adding a valid payment method and that Developer usage is pay-as-you-go. These public terms explain the fail-closed handling but do not prove this particular account's plan or billing status.

## Final disposition

- PR #317 source merge: **PASS / CLOSED / MERGED**.
- Protected Production branch SHA match: **PASS**.
- Exact-merge CI + HOTFIX164.15/.16/.17: **PASS**.
- Live hosted Streamlit activation on this SHA: **NOT PROVEN** by the available status report.
- Exact Groq account Free/no-paid eligibility: **NOT VERIFIED**.
- Live Groq inference and persisted `Message → Request → Round`: **NOT RUN / NOT PROVEN**.
- Cost and mutation policy: **$0 preserved; no provider calls, secrets or billing changes**.
