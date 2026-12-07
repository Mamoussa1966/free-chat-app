# 2026-12-07 — Owner Runtime attestation and PR #184 Sidebar move

## Runtime identity — owner supplied
The owner supplied the complete in-app Runtime diagnostic for current Production SHA `6cc041c9264be7620d17e89e9f91bd4f7a18399f`:

- Runtime checkout commit: `6cc041c9264be7620d17e89e9f91bd4f7a18399f`.
- Source: `git_rev_parse_HEAD`; reference branch: `gitops-v0.4-final`.
- Current Streamlit process start: `2026-12-07 18:17:36 AST` (Riyadh UTC+03) / `2026-12-07 15:17:36 UTC`.
- Process ID: `288`; source: `linux_procfs`.
- HOTFIX123 Release Identity Gate: `PASS`.
- Frozen provider identity: `V22.1-HOTFIX123.2-SINGLE-REQUEST-DETERMINISM-LIVE-CASCADE`.
- Runtime Match: `True`.
- V26.3 Authoritative Conversation Persistence; Message→Request→Round chain; HOTFIX145 Core Preserved.

Classification: **PASS — OWNER-ATTESTED EXACT PRODUCTION SHA MATCH**. This closes the previously open hosted Runtime identity delta for SHA `6cc041c...`. The process time/PID and the in-app output are recorded as owner-supplied evidence, not as an independent remote process inspection. No conversation was submitted and no provider was invoked to obtain this diagnostic.

## PR #184 — move advanced runtime information into Sidebar
PR: https://github.com/Mamoussa1966/free-chat-app/pull/184

- Base: Production `gitops-v0.4-final` at `6cc041c9264be7620d17e89e9f91bd4f7a18399f`.
- Candidate head after source-plumbing correction: `c9b59b62c79a06135cd79bbaa6107a3f79a22225`.
- Branch: `ux/sidebar-runtime-details-20261207`.
- Changed files only: `main.py`, `tests/test_council_mobile_ux.py`, `tests/browser/test_mobile_acceptance.py`.
- The complete advanced Runtime expander (source/branch, checkout SHA, copy control, process start/PID/procfs, HOTFIX123 provider identity/Runtime Match, and V26.3/HOTFIX145 line) is moved inside the existing Sidebar operational evidence function and remains collapsed by default. The prior main-room copy is removed. The compact release-gate, $0 policy and privacy status remain in the room.
- No provider dispatch, keys/secrets, API requests, Auth/Supabase/RLS, Cloudflare/Worker/account/billing/traffic, permission or production deployment configuration changed.

### Exact-head test history
- Initial candidate `2a9c6f1ed335a07774d8daa8c2d2d0f836e2f120`: AI Council CI push #47854671196 and pull_request #47854786191 succeeded. Mobile UI browser #47854786071 failed with a real render-time `NameError: runtime_commit_source is not defined` in the Sidebar helper; failure screenshot artifact #16075217222 confirmed the issue.
- Correction commits: `f22e3a98097cc94ca88a85e113c4e1c7be44bd77` passes the source into the helper; `c9b59b62c79a06135cd79bbaa6107a3f79a22225` adds regression assertions for helper signature and call-site wiring.
- Corrected-head AI Council CI PR #47855673266: **SUCCESS**, 1,270 passed / 3 skipped; frozen identity, full release regression and ZIP/SHA validation PASS. Push CI #47855666606: SUCCESS. Mobile UI acceptance #47855673087: **SUCCESS** (real phone viewport, Sidebar open, advanced expander/copy-report assertions); Supabase Auth UI job in the same workflow: SUCCESS. Voice browser #47855672873: SUCCESS. Supabase RLS #47855672976: SUCCESS. Dependabot compatibility #47855673032: SKIPPED (non-required). The first failure on the earlier head remains retained as historical evidence, not reclassified as PASS.
- PR #184 remains **OPEN / DRAFT / UNMERGED / UNDEPLOYED**. The prior scoped authorization to merge/deploy PR #157 is not blanket authorization for PR #184. Production remains at `6cc041c...`.

## Project decisions and guardrails
Owner release decision remains **PUBLIC BETA — GO**. G9 remains **CLOSED — PASS WITH RECORDED RESIDUALS**. Strict $0 remains in force; no provider API inference or paid operation was performed. Existing Cloudflare/Worker evidence and billing limitations are unchanged and must not be reopened by this UI/Runtime checkpoint.


## Superseding Production merge checkpoint — PR #184 (2026-12-07)

Owner authorization was received in the current conversation. PR #184 was squash-merged into protected `gitops-v0.4-final` at `e4e4d9b74d54416f30a4634b7a52ebb99c408c73` (2026-12-07T15:49:14Z), based directly on `6cc041c9264be7620d17e89e9f91bd4f7a18399f`. The corrected PR head was `c9b59b62c79a06135cd79bbaa6107a3f79a22225`. The branch ref was re-read and matched the merge SHA. Exactly three intended files changed: `main.py`, `tests/test_council_mobile_ux.py`, `tests/browser/test_mobile_acceptance.py`.

### Exact Production results
- AI Council CI #47858742389: SUCCESS.
- Mobile UI phone-viewport #47858742361: SUCCESS.
- Voice browser #47858742393: SUCCESS.
- HOTFIX164.15 #47858742380, HOTFIX164.16 #47858742602, HOTFIX164.17 #47858742883: all SUCCESS.
- Optional HOTFIX164.15 publish-after-final-closure step: SKIPPED by existing gate.
- Exact corrected PR-head AI CI #47855673266, Mobile UI #47855673087, Voice #47855672873, Supabase RLS #47855672976 and push CI #47855666606 all SUCCESS; PR-head AI CI reported 1,270 passed / 3 skipped.

### Exact-Production Cloudflare report
Controlled Account workflow #47858742608 completed SUCCESS on the exact merge SHA, but the sanitized report classification is `PARTIAL_UNVERIFIED`. Artifact #16075364227 (digest `sha256:f56ed41b63c35f5e5df85963595e9e640c57af40fe34ac8eaff88cbca5a8b555`); report SHA-256 `fa4fe273ea40aafb8399586f26dbf84b7bf53a679169c4a58f6c4ccec2d5fb63`.

Cloudflare has one serving Worker version at 100% traffic; active source mapping to the exact Production push SHA and successful official Workers Builds check is PASS. Deployment and health reads are HTTP 200; Observability settings read PASS, while Observability itself is disabled. Billable Usage V2 usage/cost each returned HTTP 403/code 1171; V1 coverage is `covered=false`; billing profile and unpaid-invoice detail are HTTP 404. Empty rows do not prove zero charges. Workers AI adaptive Analytics is not a billing meter. Worker `usage_model=standard` explicitly has `is_account_plan=false`. Preserve prior owner dashboard observations without repetition; do not claim an independently verified account-wide zero or confirmed Free entitlement.

Supabase Auth reads PASS; CAPTCHA enabled. Signup remains enabled and leaked-password protection remains disabled. No Auth/Supabase/RLS/DB write, provider inference, credential/secret change, Worker mutation, billing/scope/permission change or paid action occurred.

### Runtime/deployment qualification
Production Git ref and exact-SHA workflows are verified. The live Streamlit page was inaccessible to the external page reader; there is no owner-attested Runtime diagnostic for new SHA `e4e4d9b...` yet. Previous PID 288 attestation is bound only to `6cc041c...`; do not reuse it or claim the new hosted process match. No manual Cloudflare Worker deploy occurred. Matching Issue #79 checkpoint: #7487671430.

Owner release decision remains PUBLIC BETA — GO; G9 remains CLOSED — PASS WITH RECORDED RESIDUALS; strict $0 remains policy, while actual account-wide $0 is not independently verified.
