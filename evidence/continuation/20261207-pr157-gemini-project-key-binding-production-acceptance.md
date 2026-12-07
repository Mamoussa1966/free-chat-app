# PR #157 — Gemini Free-tier project/key binding — Production acceptance

Date: 2026-12-07 (UTC)

## Merge and exact Production identity

- PR: https://github.com/Mamoussa1966/free-chat-app/pull/157
- PR #157 was updated against the current Production base, marked Ready, and squash-merged with explicit owner authorization.
- Prior feature head: `9aab595b4756b6fa7ecaa94b8faa6b3800ea7eca`.
- Synchronized PR head before squash: `fba0bd0d0950c086ef39bdc1cd7554203cabe072`. The sync merge commit has Production `b73c6f3d86bb3eb4e17ab8f75ba328ccc87021e5` as first parent and prior PR head as second parent.
- Squash merge / current Production `gitops-v0.4-final` HEAD: `6cc041c9264be7620d17e89e9f91bd4f7a18399f`, merged at `2026-12-07T14:57:11Z`.
- GitHub branch ref re-read after merge equals the merge SHA; compare reports IDENTICAL (0 ahead / 0 behind).
- PR diff against Production contains exactly six intended files: `.streamlit/secrets.toml.example`, `README.md`, `providers.py`, `tests/test_v214_voice.py`, `tests/test_v215_resilience.py`, and `tests/test_zero_cost_api_policy.py` (158 additions / 13 deletions).

## Implemented safety behavior

- Gemini's Free-tier operator confirmation is bound to the exact configured Google Cloud project ID and the SHA-256 fingerprint of the active API key.
- The check requires the explicit confirmation flag, valid matching current/confirmed project IDs, a valid 64-character lowercase fingerprint, and constant-time `hmac.compare_digest`.
- Gemini voice transcription validates the credential actually passed into that entry point before any provider HTTP request.
- Project changes, key rotation, absent/malformed bindings, or a mismatched voice credential fail closed before dispatch.
- The code does not prove a vendor billing tier by itself; this is an operator attestation, not a Google billing-state API.
- Gemini was **not activated** by this merge. Missing or mismatched settings continue to block Gemini text/voice dispatch.

## Exact-head and Production verification

### PR-head checks

- Push AI Council CI #47847397415: SUCCESS on `fba0bd0...`.
- Pull-request AI Council CI #47847408502: SUCCESS on the same exact head.
- Dependabot Python Compatibility #47847408536: SKIPPED (non-required).
- No review submissions or unresolved review threads were recorded; active branch ruleset requires the exact CI context and resolved review threads, permits zero approvals, and allows squash only.

### Production merge-SHA checks

All listed workflows are tied to Production SHA `6cc041c...`:

- AI Council CI #47848037161: SUCCESS; full regression **1,270 passed / 3 skipped**; frozen provider and HOTFIX164.30 identity checks PASS; release candidate built; checksum and ZIP round-trip PASS. Artifact #16072182213, digest `sha256:8e34fc1496585c2a397b30cff29c9ca3bd3941ddc9ddcd3ec3954f3b8a212df2`; candidate ZIP SHA-256 `6f875e8559fcec57a8d305cfa00bb68b1b51729b307d6d4af6762ac21663a91e`.
- HOTFIX164.15 #47848037132: SUCCESS; full regression **1,270 passed / 3 skipped**; release ZIP round-trip PASS. Artifact #16073215441, digest `sha256:ee24d115047c3d7cdd234f09f5e7f4f90abb94cae0dc5ec536c3b8bff5d233cb`. The optional publish-after-final-closure job was SKIPPED by the pre-existing explicit gate; no package publication is claimed.
- HOTFIX164.16 #47848037237: SUCCESS; full regression **1,270 passed / 3 skipped**; scope/identity and ZIP checks PASS. Artifact #16071867587, digest `sha256:2c34f9dc35c61cd356d02e85c0e63336b9881d35e3f6c86ec0dd898d9448af2e`.
- HOTFIX164.17 #47848036969: SUCCESS; full regression **1,270 passed / 3 skipped**; core identity and ZIP checks PASS. Artifact #16070014803, digest `sha256:cb2a62277cf57aebc8e05a1303667941cf21a304469401f072490016c398f147`.
- Supabase Preview check #146729376776: SUCCESS.
- Cloudflare Workers Builds check #146729334593: SUCCESS; Build ID `580862c6-69b3-4b3d-bcc4-bdc4808d9086`; Version ID `f629101f-5635-4c43-a7c7-75ff282cc05e`. This was the repository's automatic integration check on the Production push; no manual Worker deploy/config/traffic mutation was performed.
- Read-only Production Status Report #47848222735: workflow SUCCESS, internal report `WARN`; it confirms current-commit CI PASS but explicitly says that this report does not prove the currently served Streamlit runtime matches the Production branch.

## Exact-head read-only Cloudflare/Supabase snapshot

- Controlled Account workflow #47848037394: workflow execution SUCCESS on exact Production SHA `6cc041c...`; artifact #16072692700; archive digest `sha256:84792cddb5bd35dafdcf91ca917f8f5ad92e567d93def28a17971a889220e3d9`.
- Sanitized report's embedded `report_sha256`: `5801f3b8b9c9226f0ac4845a1e7ed2f2925aaf70520d78a8e1afe2b6e6feb48f`. Downloaded JSON file SHA-256: `358ece28d1aa185aa80a48575568bedbae104bfc413cfaf06d370d6f4bc8c84b`.
- Internal classification remains **PARTIAL_UNVERIFIED** because Cloudflare Billable Usage V1 reports `covered=false`; the V2 usage and cost reads are HTTP 403 / code 1171; Billing Profile and unpaid-invoice detail are HTTP 404. These gaps are not interpreted as zero charges or a Free-plan proof.
- Worker active-version mapping is **PASS**: Cloudflare Deployments GET 200; latest active deployment `2026-12-07T14:57:41.533806Z`; one serving version at 100%; 1/1 active versions mapped to a successful Cloudflare Builds check on exact Production push SHA/branch; no mismatch reasons.
- Worker health HTTP 200; observability/script settings PASS. Worker `usage_model=standard` is explicitly `is_account_plan=false` in this report; it is a Worker execution usage model, not an account-plan result.
- 24-hour returned Worker analytics: 15 requests, 0 errors, 0 subrequests (returned adaptive rows only; not a billing meter).
- Workers AI adaptive analytics estimate for 2026-11-07 through 2026-12-07: 181.7674 estimated neurons / 10 estimated inferences; explicitly **not** a billing meter. Billable usage rows do not identify a Workers AI cost total.
- Supabase Auth and PostgREST reads PASS.
- Safety fields: GraphQL mutations false; Cloudflare billable-usage POST is a fixed read-only query; provider inference false; database/Auth/RLS writes false; Worker deployment/settings writes false; raw logs/secrets not persisted.
- This newer technical report does not invalidate the previously accepted owner-attested dashboard observations recorded in Issue #79 comment #7434768024. Do not ask the owner to repeat Workers plan, invoice, Billable Usage, or Workers AI dashboard pages. It does not change the separate G9 closure or owner release decision.

## Safety, scope and residuals

- No real Gemini/other provider inference or API call was made.
- No production API key, Secret, Streamlit setting, token scope, permission, billing setting, Cloudflare account setting, Supabase/Auth/RLS/database setting, or Worker configuration was changed.
- No manual Cloudflare deployment, rollback or traffic mutation was performed.
- Strict $0 policy remains binding. Gemini remains blocked unless the complete exact-project/exact-key binding is present and Free/no-paid-billing eligibility is verified independently.
- Owner decision remains **PUBLIC BETA — GO**; G9 remains **CLOSED — PASS WITH RECORDED RESIDUALS**. The Controlled Account report's billing coverage limitation does not reopen G9.
- Hosted Streamlit process/runtime attestation for new SHA `6cc041c...` is not supplied by the read-only status report; do not claim an owner-attested exact runtime match yet. The next user-side check, only if required, is a fresh in-app Runtime diagnostic for this new SHA (no provider call or conversation submission).

## Evidence links

- PR: https://github.com/Mamoussa1966/free-chat-app/pull/157
- Merge: https://github.com/Mamoussa1966/free-chat-app/commit/6cc041c9264be7620d17e89e9f91bd4f7a18399f
- AI Council CI: https://github.com/Mamoussa1966/free-chat-app/actions/runs/47848037161
- HOTFIX164.15: https://github.com/Mamoussa1966/free-chat-app/actions/runs/47848037132
- HOTFIX164.16: https://github.com/Mamoussa1966/free-chat-app/actions/runs/47848037237
- HOTFIX164.17: https://github.com/Mamoussa1966/free-chat-app/actions/runs/47848036969
- Controlled Account (read-only): https://github.com/Mamoussa1966/free-chat-app/actions/runs/47848037394
- Production Status Report: https://github.com/Mamoussa1966/free-chat-app/actions/runs/47848222735
