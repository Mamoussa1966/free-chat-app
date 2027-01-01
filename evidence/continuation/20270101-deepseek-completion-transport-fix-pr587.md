# DeepSeek completion and transport evidence — PR #587

## Authority and baseline
- The immutable Acceptance Baseline remains pinned at commit `0d636f59ba8a79bbe011a4d68d4ba733fda3c646`, blob `0c2958a4c6886a5a169c68c131cd087067b50284`. It was not edited.
- Production base inspected before the change: `7fb29953f1b63255b2b23cd9973900a25702337d`.
- Production merge: PR #587, squash merge `aa2bc4374083b704678b734871afe2aed2daddf6`.
- Protected Production ref was independently read after merge and exactly matched `aa2bc4374083b704678b734871afe2aed2daddf6`.

## Diagnosis
DeepSeek was not blocked from participant dispatch in the current Production source. The seat was already configured as a distinct owner-authorized paid API seat, with the current official model allowlist `deepseek-flash` and `deepseek-v4-pro`; `provider_zero_cost_policy_block_reason(DEEPSEEK)` returned an empty block reason, and the owner-supplied room result showed that both candidates were actually attempted.

The observed diagnostic loss had two concrete code causes:
1. The failed-runtime-attestation allowlist omitted DeepSeek. As a result, a completed HTTP response followed by JSON/shape validation failure could lose its HTTP status and transport evidence, producing `NOT_PROVEN`.
2. The DeepSeek adapter returned only answer text and model identity. It discarded the provider's `finish_reason`, response ID, usage counters, and successful transport attestation. That prevented the Council from distinguishing a normally completed response from an incomplete or truncated one and contributed to `OTHER · UNCONFIRMED`.

## Implemented in PR #587
- Included DeepSeek in the existing safe failed-runtime-attestation path.
- Preserved the official terminal finish reason, response ID, allowlisted token-usage counters, and successful request transport attestation.
- Accepted only explicit normal terminal statuses `stop` and `length`; a missing/unknown/nonterminal status is not promoted to success.
- Mapped `length` to `PARTIAL / TRUNCATED`, never a completed answer.
- Preserved model identity attestation, current model allowlist, no-retry behavior, existing cascade order, and one Request/Round semantics.
- Added regression tests for successful metadata, HTTP 200 invalid JSON with transport proof, missing finish reason, and truncation. Updated legacy mocked DeepSeek fixtures to include the documented finish reason.

## Verification
- PR: https://github.com/Mamoussa1966/free-chat-app/pull/587
- Exact PR head: `3096ba3e00c2727a4f35e823f59398e4324393c9`.
- PR-head AI Council CI run `53188759426`: SUCCESS, 1,899 passed / 3 skipped.
- PR-head Runtime Identity Acceptance run `53188759427`: SUCCESS.
- Merge SHA: `aa2bc4374083b704678b734871afe2aed2daddf6`.
- Exact Production AI Council CI run `53189034562`: SUCCESS, 1,899 passed / 3 skipped.
- Exact Production HOTFIX164.15 run `53189034529`: SUCCESS, 1,899 passed / 3 skipped.
- Exact Production HOTFIX164.16 run `53189034493`: SUCCESS, 1,899 passed / 3 skipped.
- Exact Production HOTFIX164.17 run `53189034539`: SUCCESS, 1,899 passed / 3 skipped.
- Exact Production Runtime Identity Acceptance run `53189034595`: still waiting on automated deployed Streamlit SHA/source-bundle verification at time of this record. This is pending verification, not evidence of a mismatch.

## Cost, secrets, and operational boundary
- Assistant-issued provider API calls: 0.
- Assistant-paid operations: 0.
- Secrets read/write or rotation: 0. No DeepSeek key was displayed, changed, or deleted.
- Billing/account, Cloudflare, database, Auth, RLS, permission, and persisted conversation mutations: 0.
- No production request replay and no automated live DeepSeek inference.
- DeepSeek remains explicitly classified as a paid/prepaid API seat, not a Free-tier model. The owner explicitly requested temporary availability for owner-initiated comparative tests and stated that the DeepSeek key will be removed from Secrets after the tests. This source fix does not make DeepSeek free and does not change the global $0 policy for other providers/infrastructure.
- Owner's live DeepSeek comparative test and subsequent key removal remain owner actions; no claim of live model success or relative quality is made by this record.

## Next acceptance gate
After exact Production Runtime Identity is confirmed, the owner may run one controlled Council request with DeepSeek selected and inspect:
- executed model identity;
- `finish_reason=stop` and a non-empty final answer for SUCCESS;
- `length` only as PARTIAL/TRUNCATED;
- HTTP/transport diagnostics for any failure;
- answer quality and latency versus the existing Council participants.

The owner should remove the DeepSeek key from Streamlit Secrets after completing the intended comparison. Do not run a paid provider request from CI or from the assistant, do not add retries, and do not alter billing or any other provider configuration.
