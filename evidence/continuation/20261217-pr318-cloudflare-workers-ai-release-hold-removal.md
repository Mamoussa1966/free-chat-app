# AI Council — PR #318 Cloudflare Workers AI source-level release-hold removal

**Date:** 2026-12-17  
**Repository:** `Mamoussa1966/free-chat-app`  
**Authorization:** The owner explicitly delegated merge and deployment of PR #318 in the current conversation, limited to the Cloudflare Workers AI source-level release-hold removal.  
**Scope:** Source promotion only. No Cloudflare Worker deployment, provider inference, account/billing/secret/permission mutation, or paid operation.

## Result

PR #318, `fix(cloudflare): remove Workers AI source-level release hold`, was squash-merged successfully at `2026-12-17T05:07:27Z`.

- PR head: `04eaa9c3a55a6d272a99c7d35c810fb16965e656`
- Base before merge: `c881b31a7d5ea858b2e73988e933d4710eb54f94`
- Squash merge / Production HEAD: `2b63712a69c53698ebe60d42a1e66ffbf6042e58`
- Production branch: `gitops-v0.4-final`; the live branch ref was re-read after merge and matched the merge SHA.
- PR state: `CLOSED / MERGED`.
- Merge method: `squash`.
- Changed files: `README.md`, `providers.py`, `tests/test_cloudflare_workers_ai_policy.py` (3 files; 15 additions / 32 deletions).

## Policy change and preserved controls

The hard-coded `CLOUDFLARE_WORKERS_AI_RELEASE_HOLD` constant and its blocking branch were removed from `providers.py`. The source-level hold is no longer present at the merged Production SHA.

The following runtime controls remain in source:
- Cloudflare seat must have the exact `cloudflare_workers_ai` contract and official endpoint.
- `CLOUDFLARE_API_TOKEN` and a valid `CLOUDFLARE_ACCOUNT_ID` are required.
- `CLOUDFLARE_WORKERS_FREE_PLAN_CONFIRMED=true` is required, and `CLOUDFLARE_WORKERS_FREE_CONFIRMED_ACCOUNT_ID` must exactly match `CLOUDFLARE_ACCOUNT_ID`.
- Dispatch candidates are restricted to the single allowlisted model `@cf/zai-org/glm-4.7-flash`.
- The provider adapter retains hard-stop classifications for exhausted Free allocation/quota, rate/capacity, and Workers Paid-required errors.
- No retry to a different model, another provider, or paid fallback is introduced.

The account-ID/Free-plan flags remain operator attestations, not an independent Cloudflare billing API read. This merge does not itself prove account-wide zero charges or change an account plan. The owner's previously supplied Workers Free confirmation is not being re-requested; no Cloudflare billing gate or G9 was reopened.

The Cloudflare policy tests were updated so the correctly configured seat is eligible and the diagnostic calls `call_seat` only through a mocked function. No live Cloudflare provider request was made by these tests.

## Review and pre-merge gates

- PR #318 was open, non-draft and mergeable against the exact current Production base.
- The active Production ruleset permits Squash, requires zero approvals, requires resolved review threads and requires `CI / regression-and-package`.
- PR-head CI run `49979721707` completed `SUCCESS`; required job `154057646729` completed successfully.
- No review submissions or unresolved review threads were present.
- Merge used `expected_head_sha=04eaa9c3a55a6d272a99c7d35c810fb16965e656`, preventing a stale-head merge.

## Exact-Production post-merge acceptance

All four automatic push-triggered checks completed `SUCCESS` on exact Production SHA `2b63712a69c53698ebe60d42a1e66ffbf6042e58`:

| Workflow | Run / Job | Result |
|---|---:|---|
| AI Council CI | Run `49981084665` / Job `154062064700` | `SUCCESS`; 1,361 passed / 3 skipped; frozen HOTFIX164.30 identity PASS; release ZIP and SHA-256 verification PASS |
| HOTFIX164.15 | Run `49981084861` / Job `154062065288` | `SUCCESS`; complete release validator and full test suite PASS; conditional publish subjob skipped by existing final-closure gate |
| HOTFIX164.16 | Run `49981084687` / Job `154062064942` | `SUCCESS`; full regression and fresh ZIP round-trip PASS |
| HOTFIX164.17 | Run `49981084705` / Job `154062064807` | `SUCCESS`; full regression, Production Core and ZIP round-trip PASS |

AI Council CI candidate:
- Artifact ID: `17083132567`
- Artifact digest: `sha256:a42eba0f02aad944f64391346d8e90c0cd8c4fc3ca0538adb317bea3e5b57efe`
- Candidate ZIP SHA-256: `c2dfa35cbed8a8540d968ec66df0b1d56fe433ab270dde22f627d0198b99b768`

Other post-merge evidence artifacts:
- HOTFIX164.15 artifact `17082273269`, digest `sha256:df1462192d883e630bb7a86e4ad508e957502b72d45a9dc8cdd67c732366e453`.
- HOTFIX164.16 artifact `17083345906`, digest `sha256:96a2badf0f6949ad38b35bdf15f99b9d5d75a8da9b85d29c9278e1b528f24df4`.
- HOTFIX164.17 artifact `17083097808`, digest `sha256:34cc963a5a3d9f4e8f1188063f3e4425f2d26909228f78afc294aecc1af7deb0`.

## Production Status Report and deployment boundary

Read-only Production Status Report run `49981219221` completed `SUCCESS` on the exact merge SHA and produced artifact `17081779668` (digest `sha256:062372698c3d41d7dc3a9c5fe3175d01702418169f62a263120e8212aaf4db84`).

Its internal summary was `report_status=WARN` while `current_commit_ci_status=PASS`. The warning aggregates historical failures on intermediate Groq feature-branch commits and older workflow runs; it does not indicate failure on the current merge SHA. It recorded `provider_api_calls=0` and `repository_mutations=0`.

Source promotion to the protected Production branch is **PASS**. The owner-supplied public Runtime Identity probe confirms that the hosted Streamlit process is running exact Production SHA `2b63712a69c53698ebe60d42a1e66ffbf6042e58`, observed through `git_rev_parse_HEAD`, with `source_bundle_complete=true` and `result=PASS`. This supersedes the earlier read-only browser access limitation; no deployment or source change was required.

The separate Cloudflare compatibility-Worker deploy workflow is path-filtered to `cloudflare/ai-council-streamlit-compat/**` and its own workflow file. PR #318 changed none of those paths. No Cloudflare Worker deployment, source change, traffic adjustment, secret write or credential operation was necessary or performed: this PR changes the Python application adapter, not Worker source.

## Cost, security and governance

- Strict `$0` preserved; no provider inference/API call and no live Cloudflare diagnostic request.
- No Cloudflare Worker/account/traffic, plan, billing, credentials, secrets, permissions, DNS/TLS, Production Auth/RLS/database, or user-data change.
- No workflow dispatch or rerun; post-merge workflows were automatically triggered by the Production push.
- No paid fallback, model retry, alternative provider or local engine.
- Owner release decision remains `PUBLIC BETA — GO`.
- G9 remains `CLOSED — PASS WITH RECORDED RESIDUALS`; it was not reopened or modified.



## Public Runtime Identity confirmation — exact Production SHA

The owner supplied the public, read-only Runtime Identity JSON generated at `2026-12-17T05:16:49+00:00`. The probe reports schema `ai-council-public-runtime-identity/v1` and result **PASS**.

- Expected branch: `gitops-v0.4-final`
- Observed Git commit: `2b63712a69c53698ebe60d42a1e66ffbf6042e58` — exact match to the PR #318 squash merge and verified Production HEAD.
- Commit observation source: `git_rev_parse_HEAD`
- Main-room UI revision: `council-main-room-v4-20261216`
- Complete source bundle: `true`
- Public probe module SHA-256: `72cf2f8381dd60ff3465922ab4420a148a5993b42afef145d496f1ebe7d8cbb1`
- Source bundle SHA-256: `abaeaefef650d8738257913b9d329e7906db913c9f3b873277ee4b9483b90e9c`

This owner-supplied public probe is the accepted exact-SHA Runtime evidence. It states that the check is read-only and does not read sessions, conversations, or secrets and does not call any provider. The earlier browser-renderer/CSS preload limitation is superseded for acceptance by this supplied JSON result. This evidence does not imply a live Cloudflare Workers AI inference or an independent billing-plan API read.

**Final classification:** `PR318_SOURCE_MERGED_AND_EXACT_PRODUCTION_POSTMERGE_CHECKS_PASS; SOURCE_LEVEL_CLOUDFLARE_AI_HOLD_REMOVED; OWNER_SUPPLIED_PUBLIC_RUNTIME_IDENTITY_PASS_ON_EXACT_PRODUCTION_SHA_WITH_COMPLETE_SOURCE_BUNDLE; NO_LIVE_CLOUDFLARE_INFERENCE`.
