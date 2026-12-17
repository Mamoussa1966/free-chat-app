# AI Council — PR #329 Chairman v2 Production Integration Record

**Record date:** 2026-12-17 (UTC)  
**Repository:** `Mamoussa1966/free-chat-app`  
**Production branch:** `gitops-v0.4-final`  
**PR:** https://github.com/Mamoussa1966/free-chat-app/pull/329  
**Feature head:** `77650a3b96ea0568a132f61635a7bb90da119da0`  
**Squash merge / Production SHA:** `e6a30eaf3a0ed37a4412c529d0cf85347dfe9e52`

## Disposition

PR #329 was squash-merged on 2026-12-17 at 18:02:28 UTC. GitHub independently reported PR #329 as `CLOSED`, `merged=true`, and the protected Production branch `gitops-v0.4-final` at the exact merge SHA `e6a30eaf3a0ed37a4412c529d0cf85347dfe9e52` after the merge. This establishes that Chairman v2 is integrated into the Production source branch.

The hosted Streamlit runtime identity check for that exact SHA was still `IN_PROGRESS` at the evidence cutoff (18:05 UTC); therefore this record does **not** claim an owner-authenticated Streamlit process/source-bundle match or independently verified live hosting activation. The earlier authenticated runtime attestation belongs to predecessor SHA `7a158286221cf6c2bc8b4325519e6d9dffbdc359` and is not reused for the new SHA.

## Promoted code and behavior

The PR changed exactly five files: `council_chairman.py`, `providers.py`, `main.py`, `tests/test_council_chairman.py`, and `docs/AI_COUNCIL_CHAIRMAN_V2_ACCEPTANCE.md`.

Chairman v2 uses one domain-neutral strict JSON Schema contract across engineering, science, medicine, law, finance, business, education, software, operations, and general tasks. Required sections include domain/task classification, executive summary, assumptions/method, key findings with application-issued source IDs and evidence status, consensus, disagreement, evidence assessment, risks/limitations, uncertainty, recommendations, next steps, and qualitative confidence.

The execution path is restricted to the currently approved Groq Cloud seat/model `openai/gpt-oss-20b` for strict Structured Outputs (`json_schema`, `strict=true`, `max_completion_tokens=4096`, `reasoning_effort=low`). The app rechecks the existing zero-cost/credential/model allowlist. The Chairman remains opt-in and off by default, uses one call and one model with zero retries/fallbacks, and persists in the same Request/final Round. Cloudflare remains available as a normal Council participant. Ordinary provider calls retain their existing adapter behavior.

`READY` requires exact schema/type validation, valid application-issued source IDs, and provider `finish_reason=stop`. Malformed/truncated JSON is `UNSTRUCTURED`; structurally incomplete/invalid output or non-normal/unknown generation completion is `PARTIAL`. The source IDs identify Council provider responses, not independently verified external publications. Provider agreement is not proof and source URLs remain unverified pending the separate source-verification process.

## Post-merge exact-SHA verification

All listed checks below ran against Production merge SHA `e6a30eaf3a0ed37a4412c529d0cf85347dfe9e52` and completed successfully:

| Gate | GitHub Actions run | Result |
|---|---:|---|
| AI Council CI / release package | [#50121063983](https://github.com/Mamoussa1966/free-chat-app/actions/runs/50121063983) | SUCCESS |
| HOTFIX164.15 regression/final closure gate | [#50121063995](https://github.com/Mamoussa1966/free-chat-app/actions/runs/50121063995) | SUCCESS |
| HOTFIX164.16 Bridge evidence closure | [#50121064030](https://github.com/Mamoussa1966/free-chat-app/actions/runs/50121064030) | SUCCESS |
| HOTFIX164.17 per-Request Bridge runtime proof | [#50121063961](https://github.com/Mamoussa1966/free-chat-app/actions/runs/50121063961) | SUCCESS |
| Mobile phone-viewport browser smoke | [#50121063979](https://github.com/Mamoussa1966/free-chat-app/actions/runs/50121063979) | SUCCESS |
| Voice virtual-microphone browser smoke | [#50121064133](https://github.com/Mamoussa1966/free-chat-app/actions/runs/50121064133) | SUCCESS |

The exact Production regression/package log reported **1,403 passed / 3 skipped**, `PRODUCTION CORE GATE: PASS`, and successful release ZIP integrity/sidecar verification. AI Council CI produced release candidate ZIP `HOTFIX164.30_AUTOMATION_FOUNDATION_CANDIDATE.zip`, SHA-256 `f35a5ab90a6a4b46442114fa609e0a9e1cb5db1ada34f8733ba62c3123f37f80`; uploaded artifact #17147768008 has artifact digest `77e203056c6f769be3e111885145cd6147f029fb48609771238039e2fe6b4461`.

The optional “Publish only after explicit final-closure evidence” subjob in HOTFIX164.15 was `SKIPPED`; this is a separate publication/final-evidence gate and is not misreported as a pass. The Auth restore/account-switching subjob and public Streamlit-shell subjob were also skipped by their workflow event conditions; the primary Mobile and Voice checks passed.

## Hosted runtime identity — not yet established at cutoff

Live Runtime Identity workflow [#50121064084](https://github.com/Mamoussa1966/free-chat-app/actions/runs/50121064084), push event on exact merge SHA, was `IN_PROGRESS` at cutoff. Its deployed SHA/source-bundle step had not yet run; the workflow was still installing its isolated browser. No `PASS` or `FAIL` is assigned here. The predecessor SHA's owner attestation is not carried forward.

The existing workflow condition did not skip the anonymous hosted-runtime probe because the squash commit message lacked `[OWNER_SKIP_KNOWN_ANONYMOUS_RUNTIME_PROBE]`. This was a process deviation from the project's recorded no-repeat rule for the known Streamlit anonymous access boundary. No hosting sharing/privacy/Auth setting was modified, and no paid browser automation was used. Do not interpret a timeout or anonymous access failure as proof that the code merge failed. If this workflow does not yield an exact-SHA/source-bundle PASS, use one owner-authenticated in-app Runtime Identity report for this exact SHA; do not repeat the anonymous probe or change access controls merely to force a pass.

## Cloudflare build and cost boundary

The Production commit check `Workers Builds: ai-council-cloudflare-canary` completed `SUCCESS`, reporting Build ID `3c83eea2-23f9-4dd1-91cf-1100c56eb4f0` and Version ID `58c11b94-88f5-473c-aafd-350574c46cc3`. This is only a build-check observation; it does not prove account plan, account-wide zero cost, usage, traffic routing, or billing. No Worker source file was part of PR #329. The latest recorded read-only Cloudflare account report remains the older workflow #48369330374 on predecessor SHA `55528c2b83b965ad026d58cd161658c4644e617c`, classified `PARTIAL_UNVERIFIED`; account-wide Free/zero-dollar status remains `NOT_INDEPENDENTLY_VERIFIED`. No new account read or Cloudflare setting/traffic/secret/billing/permission mutation was performed.

## Live Chairman test and cost/scope

No live Groq/Chairman inference was issued by the PR, CI, or this integration continuation. Consequently no live Chairman `READY` result is claimed. The next functional observation is one owner-triggered in-app Chairman execution under the existing Free gate, after confirming the currently deployed runtime identity; do not replay historical Requests. Chairman remains disabled unless selected by the user.

No paid operation or provider inference call occurred during coding, PR CI, merge, or post-merge validation. No secrets, credentials, billing, permissions, Cloudflare account/Worker settings, Worker traffic, Production database/Auth/RLS/data, DNS/TLS, or Android APK/release settings were changed. No Android source or APK was included in this PR.

## Governance/process exception

The repository also contains a controlled-promotion workflow whose preflight requires an open PR and an explicit owner self-review attestation tied to the full PR head SHA. PR #329 was instead squash-merged directly through the GitHub merge API under the user's explicit in-chat authorization, after source/diff and exact-head CI/review-state inspection. The `OWNER-SELF-REVIEW <full SHA>` workflow attestation was **not** submitted, and the controlled-promotion workflow was **not** dispatched. This is recorded as a process exception; no attestation is fabricated after the fact and no rollback/revert is inferred or performed.

## Evidence sources

- PR #329: https://github.com/Mamoussa1966/free-chat-app/pull/329
- Latest continuity Issue #79 update for this integration: https://github.com/Mamoussa1966/free-chat-app/issues/79
- Production branch `gitops-v0.4-final` verified at merge SHA `e6a30eaf3a0ed37a4412c529d0cf85347dfe9e52`.
- Exact-SHA post-merge workflow runs linked in the table above.
