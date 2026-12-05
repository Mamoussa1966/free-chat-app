# AI Council — Zero-Cost Dispatch Hardening Review
**Date:** 2026-12-05 (Asia/Riyadh)  
**Scope:** Read-only acceptance/security review plus non-production draft remediation.  
**Production baseline:** `gitops-v0.4-final` = `bb83a4235dbaf6a57b7f7950cd7f2128be2ead86`.  
**Authoritative acceptance record at review start:** evidence branch commit `035eb7834134ce5abf40f9156af181e4a88657ab`; latest Issue #79 continuation comment `7442100874`.

## 1. Preserved accepted state — do not reopen
- Owner-declared **PUBLIC BETA — GO** remains the current project status. It is a release/status decision, not a claim that every future hardening enhancement is complete.
- Production HEAD and owner-supplied Streamlit runtime SHA match `bb83a4235dbaf6a57b7f7950cd7f2128be2ead86`; Runtime Match was PASS.
- PR #156 is merged. Relevant post-merge AI Council CI, Voice browser, mobile phone viewport, HOTFIX164.16 and HOTFIX164.17 runs are recorded PASS. HOTFIX164.15 publish job was SKIPPED on push; no GitHub Release publication is claimed.
- Auth Refresh run #47542791092 passed for both disposable test identities. Preserve this result; do not rerun absent a relevant change/regression.
- G9 is CLOSED — PASS under the strict $0 scope. Previously accepted Cloudflare Worker deployment/source binding and standard Wrangler evidence remain PASS. PR #156 changed application/test files only; do not create a new Cloudflare gate or redeploy Worker solely because the app HEAD advanced.
- Do not independently merge superseded PRs #154 or #155. PR #153 is a UX plan, not a production requirement.

## 2. New source-level hardening findings (not evidence of paid usage)
### H1 — Gemini Free-tier confirmation is not bound to project/key
Read-only source inspection of Production `providers.py` found `gemini_free_tier_is_confirmed()` checking only the boolean `GEMINI_API_ZERO_COST_CONFIRMED`. It does not compare the currently configured Google project ID or the active API-key fingerprint. The voice transcription entry point likewise previously checked the boolean but not that the credential passed to it matched the attested key.

**Risk classification:** Defense-in-depth gap / stale-attestation risk. This finding does not prove that a paid request occurred, that a key changed, or that the current Google project is billable.

**Remediation prepared:** Draft PR #157 adds a fail-closed binding requiring:
1. explicit operator confirmation;
2. valid `GEMINI_PROJECT_ID`;
3. exact equality with `GEMINI_API_ZERO_COST_CONFIRMED_PROJECT_ID`;
4. a valid 64-character SHA-256 fingerprint in `GEMINI_API_ZERO_COST_CONFIRMED_KEY_SHA256`;
5. constant-time comparison with the active `GEMINI_API_KEY` / `GOOGLE_API_KEY`; and
6. for voice transcription, a fingerprint check against the exact credential passed to that function.

A project switch, key rotation, missing setting, malformed project/fingerprint, or voice-key mismatch fails closed before provider dispatch. Tests use fake credentials and mocked transport. The fingerprint is generated locally from hidden input; the raw key must never be sent in chat, committed, or printed in logs.

**PR #157:** https://github.com/Mamoussa1966/free-chat-app/pull/157  
Branch: `fix/gemini-zero-cost-attestation-binding-20261205`  
Base: exact Production SHA `bb83a4235dbaf6a57b7f7950cd7f2128be2ead86`  
Head at opening: `9aab595b4756b6fa7ecaa94b8faa6b3800ea7eca`  
Status: Draft / OPEN / UNMERGED. AI Council CI run #47548472384 was queued/in progress at the time of this record; Dependabot Python Compatibility run #47548472381 was SKIPPED. No PASS is claimed until the exact-head run completes and is inspected.

The PR does not auto-enable Gemini. Until the exact project is owner-verified as Free Tier with no paid billing association and all four settings are securely configured, Gemini remains blocked. The settings are an operator attestation, not a live Google billing API.

### H2 — app dispatch gate does not freshly revalidate the model allowlist
Read-only source inspection of Production `main.py` found that `_dispatch_gate` validates Request ID, round, credential presence, and that the caller-supplied model list is non-empty. It does not accept or compare a fresh application-owned approved-model snapshot. The normal user-submission path captures model candidates earlier, then the round dispatch path passes that candidate tuple to `call_seat`. In `providers.py`, Cloudflare has a direct-call allowlist recheck, while the Gemini branch can consume a supplied candidate tuple.

**Risk classification:** Missing defense-in-depth check at the final app dispatch boundary. This is not evidence that an unapproved or billable model was actually dispatched.

**Remediation design:** Port the previously tested intent of PR #135 onto the current Production HEAD in a separate, narrow Draft PR:
- take a fresh `get_model_candidates_for_dispatch(seat)` snapshot immediately before each real provider dispatch;
- require every supplied candidate to be in that snapshot; reject mixed approved/unapproved tuples rather than filtering silently;
- fail closed with a stable reason such as `FREE_MODEL_NOT_APPROVED` before `call_seat`;
- enable this enforcement only on the real user-submission path and production diagnostics that can call providers; preserve offline fake-adapter test seams explicitly;
- add regression tests proving empty, unapproved, and mixed tuples produce zero provider calls and zero attempted models.

Do not merge stale PR #135 directly: it is based on an earlier Production SHA. Rebuild the change against `bb83a423...` after PR #157's exact-head verification, or as a dependent branch with a clearly documented dependency.

## 3. Read-only Supabase Production inspection
Project `ai-council-storage-prod` (`wzhsilufajemyqtednie`) was read only:
- Project state: `ACTIVE_HEALTHY`; Postgres 17.11.0.003.
- Migration `20261202091508_worker_admin_dispatch_invoker_wrapper` and subsequent Worker Admin owner-identity migrations are present in Production migration history. Do not reapply the migration from stale PR #143.
- Security/performance/health advisor coverage returned complete.
- One security warning remains: `auth_leaked_password_protection` is disabled. This is a known Free-plan limitation in the current project record; do not recommend a paid upgrade under the $0 policy.
- Two informational performance findings report missing covering indexes for `private_cloudflare.worker_admin_operators.created_by` and `updated_by` foreign keys. No production DDL was run. Consider indexes only if measured workload/EXPLAIN evidence justifies a separately reviewed migration.

No Supabase Auth, CAPTCHA, RLS, schema, database, Edge Function, or project configuration was changed during this review.

## 4. Open PR inventory — classification, not a request to merge
- #157: new Gemini project/key-binding hardening Draft; exact-head CI pending at record time.
- #135: old dispatch-gate proposal on stale base; use only as implementation reference, never merge as-is.
- #133: old Gemini binding proposal on stale base; superseded by the current-base #157.
- #143: Worker Admin invoker wrapper migration is already present in Production migration history; do not reapply or merge blindly from its stale base.
- #154 and #155: explicitly superseded by merged #156; do not merge.
- #153: UX planning document only; no immediate production action.
- #134 and #136: documentation drafts with stale pre-#156 state; do not merge without a fresh reconciliation.
- #127/#128: historical non-operator denial test proposals on older bases; preserve accepted evidence and do not rerun unless a new security requirement appears.
- #118: autonomous Gemini agent remains paused until a separately verified zero-cost Gemini credential/project condition; do not enable.
- #112: Clerk pilot is historical; native Supabase Auth remains the production direction.

## 5. Execution order and safety boundaries
1. Inspect exact-head results for PR #157. Fix only actual failures; do not repeat successful checks.
2. If PR #157 passes, leave it Draft for owner review. Before any future promotion, the owner must personally inspect the exact diff and use the existing protected controlled-promotion process. No direct merge/auto-merge/bypass.
3. Prepare a separate current-base Draft PR for H2 dispatch-bound allowlist revalidation; run only relevant tests and exact-head CI.
4. Only after a separate explicit owner decision to promote, and only after confirming the new Gemini settings can be configured without exposing credentials, consider promotion. A promotion must not trigger a live Gemini call automatically.
5. Do not change Production, Cloudflare, Supabase, Secrets, permissions, billing, traffic, or provider inference during this hardening review. Strict $0 policy remains mandatory.

## 6. Actions and non-actions recorded
- Created one non-production branch and Draft PR #157 from the exact Production HEAD.
- No production branch movement, merge, deployment, Streamlit setting change, provider API call/inference, Supabase write/DDL, Cloudflare operation, billing action, payment, secret read/change, or permission change.
- Existing PASS evidence was retained; no previously accepted gate was reopened.
- This document is an evidence-only addendum. It does not change the owner's PUBLIC BETA — GO declaration or authorize a release/promotion.


## 7. Follow-up after exact-head verification — 2026-12-05
- PR #157 exact head `9aab595b4756b6fa7ecaa94b8faa6b3800ea7eca`: AI Council CI run #47548472384 completed **SUCCESS**. The regression/package step, frozen HOTFIX164.30 identity check, release ZIP verification, checksum sidecar verification, and artifact upload all reported successful steps. Dependabot Python Compatibility #47548472381 was **SKIPPED**; no failure is implied. PR #157 remains Draft/open/unmerged pending owner review.
- H2 was prepared as independent Draft PR #159 directly against Production HEAD `bb83a4235dbaf6a57b7f7950cd7f2128be2ead86`, so it does not depend on merging #157 and can receive normal PR CI. Head at opening: `f59cd9a8981a5b0d3c356f93675b9103393c14f4`. Exact-head checks at record time: Mobile UI browser #47548719119, AI Council CI #47548719214, Supabase RLS #47548719189, and Voice browser #47548719182 were in progress; Dependabot #47548719156 was skipped. No PASS is claimed for these pending runs.
- The earlier dependent Draft #158 was closed as SUPERSEDED to remove duplicate review surface. It was not merged or deployed. Independent replacement is #159.
- PR #157 and #159 both remain Draft. No production branch movement, merge, deployment, provider request/inference, Secret change, Supabase/Cloudflare write, billing/payment action, or permission change occurred.


## 8. Latest PR #159 exact-head checks — 2026-12-05
At PR #159 head `f59cd9a8981a5b0d3c356f93675b9103393c14f4`:
- AI Council CI #47548719214: **SUCCESS**.
- Mobile UI acceptance browser smoke #47548719119: **SUCCESS**, including Supabase Auth UI acceptance and real Council phone viewport.
- Voice virtual-microphone browser smoke #47548719182: **SUCCESS**.
- Supabase RLS database tests #47548719189: **IN_PROGRESS** at the last check; the isolated local Supabase stack startup had not completed, so no RLS PASS is claimed yet.
- Dependabot Python Compatibility #47548719156: **SKIPPED** (not a failure).

PR #159 remains Draft/open/unmerged until the remaining RLS workflow completes and all exact-head evidence is reviewed. No successful test was manually repeated; these workflows were automatically triggered by the PR event. The only outstanding status in this PR check set is the isolated local RLS workflow.


## 9. PR consolidation — reuse #158, close duplicate #159 — 2026-12-05

### Final repository state
- Original PR #158 was reopened and retargeted from the dependent Gemini feature branch to Production `gitops-v0.4-final`.
- PR #158 head branch `fix/live-zero-cost-dispatch-allowlist-20261205` now points to the exact verified H2 implementation head `f59cd9a8981a5b0d3c356f93675b9103393c14f4`.
- PR #158 base SHA is Production `bb83a4235dbaf6a57b7f7950cd7f2128be2ead86`; PR #158 is the sole canonical Draft review surface: https://github.com/Mamoussa1966/free-chat-app/pull/158.
- PR #159 was closed unmerged as a duplicate and points reviewers to #158: https://github.com/Mamoussa1966/free-chat-app/pull/159.
- The prior dependent #158 commits based on PR #157 are no longer in the canonical PR diff. The canonical PR diff is limited to `main.py` and `tests/test_hotfix132_dispatch_gate.py` (2 commits, 2 files).

### Preserved exact-head verification
For the identical canonical head `f59cd9a8981a5b0d3c356f93675b9103393c14f4`, the completed PR #159 runs remain valid commit-level evidence:
- AI Council CI #47548719214 — SUCCESS.
- Mobile UI browser smoke #47548719119 — SUCCESS.
- Voice browser smoke #47548719182 — SUCCESS.
- Supabase RLS database tests #47548719189 — SUCCESS (the earlier IN_PROGRESS status was superseded by this completed result).
- Dependabot Python Compatibility #47548719156 — SKIPPED, not a failure.

Reopening/retargeting PR #158 triggered fresh PR-event checks on the same exact commit. At the time of this record: AI Council CI #47550331736, Mobile UI #47550331797, Voice #47550331749, and Supabase RLS #47550331733 were IN_PROGRESS; Dependabot #47550331790 was SKIPPED. Do not claim these new PR #158 runs passed until their final results are checked. Do not rerun the completed earlier successful tests manually.

### Safety and scope
- No merge, production branch movement, deployment, live provider request/inference, billing/payment, Secret, permission, Supabase, Cloudflare, Worker, traffic, or configuration change occurred.
- PR #158 remains Draft and unmerged. The owner-controlled protected promotion boundary remains unchanged.
- PR #159 remains in GitHub history as a closed duplicate; GitHub does not support deleting a PR record. Its review surface is closed, not erased.
- This consolidation corrected the earlier unnecessary duplicate-PR handling while preserving the original PR number and exact tested implementation.


## Operational rule — reuse PR #159 instead of creating a new PR number — 2026-12-05

The repository owner requests that future work reuse the existing PR number **#159** rather than opening #160 or another new PR number by default. Before each new task, inspect #159's state, head branch, base, diff, reviews, and exact-head CI. If safe and logically appropriate, reopen/update #159 and replace or adapt its branch/content to the narrowly scoped task while preserving relevant history and evidence. Do not overwrite unrelated or still-needed changes, mix independent tasks, or discard useful CI/review evidence. If reuse is unsafe or impossible (for example, #159 is merged, its branch cannot safely be repurposed, or the new task is independent and would contaminate its review), stop and explain the concrete conflict before creating a new PR. Only create a new PR after that exception is established; do not create #160 merely by habit. GitHub PR records cannot be erased; close superseded duplicates with an explicit cross-reference. This housekeeping rule does not authorize merge, deployment, production changes, paid usage, or bypass of protected owner-controlled promotion. Strict $0 policy and exact-head validation remain mandatory.


## PR #158 exact-head validation and protected-promotion hold — 2026-12-05

Canonical PR: https://github.com/Mamoussa1966/free-chat-app/pull/158
- Current PR state at review: OPEN / Draft; base `gitops-v0.4-final` at `bb83a4235dbaf6a57b7f7950cd7f2128be2ead86`; head `f59cd9a8981a5b0d3c356f93675b9103393c14f4`.
- Diff remains limited to `main.py` and `tests/test_hotfix132_dispatch_gate.py` (2 commits / 2 files; 205 additions / 24 deletions). It adds fresh approved-model allowlist validation at the real user dispatch boundary and fail-closed rejection before provider call.
- Fresh PR #158 exact-head checks completed: AI Council CI #47550331736 SUCCESS; Mobile UI acceptance #47550331797 SUCCESS; Voice browser #47550331749 SUCCESS; Supabase RLS #47550331733 SUCCESS; Dependabot #47550331790 SKIPPED (not a failure). Earlier successful exact-head runs remain valid evidence; no duplicate test reruns were initiated.
- PR reviews: none submitted; inline review threads: none. GitHub reports mergeable=true, but the PR is still Draft.
- **Promotion not performed.** The authoritative protected-promotion process requires the owner to personally inspect and attest to the exact current diff and dispatch the existing protected workflow. The connected GitHub actions available in this session do not expose workflow dispatch. Do not bypass this with direct merge, auto-merge, changing environment protection/reviewers, or an assistant-generated owner attestation.
- No merge, production branch movement, deployment, provider API request/inference, billing/payment, Secret, permission, Supabase, Cloudflare, Worker, traffic, or configuration change occurred. Production base remains `bb83a4235dbaf6a57b7f7950cd7f2128be2ead86`; G9 remains CLOSED — PASS and accepted Cloudflare evidence remains PASS.

Next required step: repository owner reviews the exact PR #158 diff at head `f59cd9a8981a5b0d3c356f93675b9103393c14f4`, then personally marks it Ready and dispatches the repository's existing protected promotion workflow using that exact head. After promotion, verify post-merge CI and the Streamlit runtime SHA against the resulting Production HEAD. This app-only PR does not authorize or require a Cloudflare Worker redeploy.


## PR #158 merged — post-merge Production CI verified — 2026-12-05

- GitHub confirms PR #158 is CLOSED with `merged=true`, merged at `2026-12-05T18:17:07Z` into `gitops-v0.4-final`.
- Merge commit / current Production HEAD observed in repository commit search: `1152ca39c80d7983766b0f1bec2bf786e0dd76e6`.
- Post-merge `push` workflows on that exact merge commit all completed SUCCESS: AI Council CI; Mobile UI acceptance browser smoke; Voice virtual-microphone browser smoke; HOTFIX164.15 Regression and Final Closure Gate; HOTFIX164.16 Bridge Runtime Evidence Closure; HOTFIX164.17 Per-Request Bridge Runtime Proof.
- The PR #158 change is app/test-only (`main.py`, `tests/test_hotfix132_dispatch_gate.py`). No Cloudflare Worker source/configuration was changed; no Worker redeploy is authorized or required by this merge.
- Deployment distinction: Git merge and post-merge CI are verified. A live Streamlit runtime SHA matching `1152ca39c80d7983766b0f1bec2bf786e0dd76e6` has **not** yet been independently verified in this session. Do not claim deployment/runtime match until owner-provided read-only runtime evidence confirms it.
- No live provider inference, paid API request, billing/payment, Secret, permission, Supabase, Cloudflare, Worker, traffic, or production configuration mutation was performed by this verification. Existing G9 CLOSED — PASS, Auth Refresh PASS, and accepted Cloudflare evidence remain preserved.
- Next: obtain/read the existing owner-controlled Streamlit runtime SHA evidence only; compare it with the merge commit. Do not trigger provider calls or Cloudflare redeployment as a substitute.


## PR #158 — exact Production and Streamlit runtime identity confirmed — 2026-12-05

- PR #158 is merged into `gitops-v0.4-final` at `1152ca39c80d7983766b0f1bec2bf786e0dd76e6`.
- Fresh GitHub comparison against `gitops-v0.4-final` returned `identical` (0 ahead / 0 behind): Production HEAD equals the PR #158 merge commit.
- Exact merge-commit post-merge workflows all completed SUCCESS: AI Council CI #47552784482; Voice browser #47552784495; HOTFIX164.15 #47552784562; HOTFIX164.16 #47552784612; HOTFIX164.17 #47552784536; Mobile UI #47552784783.
- Owner-provided Streamlit runtime diagnostic reports `git_rev_parse_HEAD=1152ca39c80d7983766b0f1bec2bf786e0dd76e6`, `HOTFIX123 Release Identity Gate=PASS`, and `Runtime Match=True`. Therefore **Streamlit runtime identity PASS** against the current Production branch.
- Runtime process start reported as 2026-12-05 21:22:14 AST (UTC+03) / 18:22:14 UTC; PID 290; source `linux_procfs`.
- PR #158 modifies only `main.py` and `tests/test_hotfix132_dispatch_gate.py`; no Cloudflare Worker source/configuration changed. No Worker redeploy is needed or authorized by this PR.
- No provider inference, paid API request, billing/payment, Secret/permission change, Supabase/Cloudflare/Worker/traffic/configuration write occurred in this verification.
- Preserve G9 CLOSED — PASS, Auth Refresh PASS, and the previously accepted Cloudflare evidence PASS. Do not repeat successful tests without cause.

**Disposition:** PR #158 MERGED; Production HEAD = Streamlit runtime SHA = `1152ca39c80d7983766b0f1bec2bf786e0dd76e6`; all six post-merge workflows SUCCESS; Runtime Match PASS.


## UI refinement — PR #160 — 2026-12-05

- User request: add a discreet copy control beside the Runtime checkout SHA in “معلومات الإصدار والتشغيل (متقدم)”, reduce unnecessary top whitespace, and add a fitting product name/logo.
- Proposed UI retains the established product identity **AI Council**, adds a compact custom inline SVG connected-agent mark and Arabic descriptor, reduces main content top padding, removes a redundant divider, and uses the Arabic room heading “غرفة المجلس”.
- Runtime SHA is placed in Streamlit's native code display, which supplies the copy icon without custom JavaScript, clipboard API calls, or extra dependencies.
- Reuse rule honored as far as GitHub permits: #159 was closed/unmerged and contained only the dispatch implementation already merged in #158. Its head was safely reset to the exact current Production SHA using force-with-lease. GitHub refused reopening it because its branch had been force-pushed/recreated. Thus #159's PR record cannot be reused. New PR #160 was opened only under this specific platform exception, not by habit.
- PR #160: https://github.com/Mamoussa1966/free-chat-app/pull/160
- Head `ea9212365f2ff89c75fc56369bf000b5c3167ca3`; base `gitops-v0.4-final` at `1152ca39c80d7983766b0f1bec2bf786e0dd76e6`; one changed file (`main.py`), 61 additions / 7 deletions.
- Initial exact-head CI: AI Council #47555044646 IN_PROGRESS; Mobile #47555044698 IN_PROGRESS; Voice #47555044701 IN_PROGRESS; Supabase RLS #47555044648 IN_PROGRESS; Dependabot #47555044651 SKIPPED. No review submissions/threads.
- PR is Draft. No merge, deployment, provider inference, paid API, Auth/Supabase/Cloudflare, billing, secret, permission, or production config change.
- Production HEAD remains `1152ca39c80d7983766b0f1bec2bf786e0dd76e6`; G9 CLOSED — PASS, Auth Refresh PASS, accepted Cloudflare evidence PASS remain unchanged.


## Approved AI Council brand identity and PR #160 refinement — 2026-12-05

- Owner explicitly approved the bilingual product identity: Arabic **مجلس العقول**, international **AI Council**, tagline **عقول متعددة، قرار أذكى.**
- The approved logo direction is a neural-brain motif above a circular council table, with connected agent nodes and a cyan-to-violet gradient. The implementation is an inline SVG in the app; no paid or external asset is used.
- Updated the existing Draft PR #160 branch `ui/council-branding-runtime-copy-20261205`; exact head is now `e5e797e529d3a419762050c64c881322b060d250`. The PR base remains Production HEAD `1152ca39c80d7983766b0f1bec2bf786e0dd76e6`.
- Scope now covers `main.py`, `tests/browser/test_mobile_acceptance.py`, and `tests/browser/test_supabase_auth_ui.py`. Application changes remain presentation-only: bilingual brand/mark, “غرفة المجلس” room heading, reduced top whitespace, and native Streamlit runtime-SHA copy affordance.
- The prior Mobile UI failure (#47555044698) was a stale browser locator waiting for the removed `h1=AI Council`; the Auth UI failure (#47555044698) reached the authenticated state (logout control present) but failed at the same obsolete heading assertion. The tests now assert the approved accessible brand identity. No evidence indicates a CAPTCHA, credentials, or Auth configuration failure in that run.
- New exact-head workflows were triggered for head `e5e797e529d3a419762050c64c881322b060d250`: AI Council CI #47559871977, Mobile UI #47559872068, Voice #47559871917, Supabase RLS #47559872024, and Supabase Auth refresh #47559871936 were still running at the time of this record; Dependabot #47559871985 was SKIPPED. Do not infer PASS until completed.
- PR #160 remains Draft / OPEN / UNMERGED. No merge, deployment, runtime change, production branch movement, provider inference, paid API, Auth/Supabase configuration, RLS, Cloudflare, secrets, billing, permission, or deployment-setting write was performed. Production HEAD remains `1152ca39c80d7983766b0f1bec2bf786e0dd76e6`; compare reports identical (0 ahead / 0 behind).
- Preserve strict $0 policy, G9 CLOSED — PASS, Auth Refresh PASS (existing evidence), and accepted Cloudflare evidence. The newly triggered Auth refresh workflow is a separate exact-head CI result and must be recorded independently; it does not authorize any production Auth changes.
