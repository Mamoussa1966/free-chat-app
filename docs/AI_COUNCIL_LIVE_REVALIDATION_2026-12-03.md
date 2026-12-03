# AI Council — Live Evidence Revalidation (2026-12-03)

Status: **PUBLIC BETA = NO-GO / BLOCKED**. This is an append-only evidence supplement to the authoritative acceptance baseline on `evidence/acceptance/20261202-1a9af6d-live-gate-review`. It does not modify Production, credentials, account settings, billing, permissions, or Worker traffic.

## 1. Production identity and CI

- Production branch: `gitops-v0.4-final`
- Exact Production HEAD: `324a077c150fa56c06486942bd3be512442b30fb`
- PR #149 (Turnstile implementation) is merged at this HEAD.
- Exact-HEAD checks observed:
  - AI Council CI run #47133768842 — SUCCESS.
  - HOTFIX164.15 / Release validator, full tests and ZIP round-trip run #47133768821 — SUCCESS.
  - HOTFIX164.16 Bridge Runtime Evidence Closure run #47133768883 — SUCCESS.
  - HOTFIX164.17 Per-Request Bridge Runtime Proof run #47133768815 — SUCCESS.
  - Read-only Production and workflow status check #47133966370 — SUCCESS.
  - Supabase Preview check #144350619158 — SUCCESS.
- Cloudflare GitHub App check on the same HEAD: Workers Build for `ai-council-cloudflare-canary` — SUCCESS. Build ID `d4b8ac81-6108-4995-9ac6-891e8e6f10a9`; Cloudflare Version ID `f4376428-323c-42fa-9b91-5fa7905e4313`.
- Interpretation: a successful build correlated to the exact commit is proven. Active deployment allocation, current serving-version identity, traffic percentage, real end-user routing and health are **not** proven by this build check alone.

## 2. Supabase production read-only findings

- Organization plan: `free`; project `ai-council-storage-prod` is `ACTIVE_HEALTHY` (PostgreSQL 17.11).
- Current Security Advisor: no public SECURITY DEFINER warning; one warning remains for native leaked-password protection being disabled. Two unindexed foreign-key findings are INFO-level performance notices. Security, performance and health advisor coverage reported complete.
- G4 identity binding was independently revalidated with a privacy-preserving aggregate query: exactly one GitHub identity for the repository owner ID is linked to an Auth user; that same Auth user is the only enabled Worker Admin operator and has deploy allowed. The public dispatcher is SECURITY INVOKER, calls the private owner-identity guard, and function grants deny `anon` and `service_role` while allowing `authenticated`. **G4 = CLOSED / PASS**; no repeat of earlier successful functional tests is required absent regression.
- Production migration history contains `20261202091508`, `20261203103400` and `20261203111618`. The two owner-identity migration files in the current Production tree have identical blob content (SHA `c43698733c15e175c98fd59d2d6d643bc3e4facf`). Preserve this as migration-history hygiene evidence; do not reapply either migration or edit Production history as part of this revalidation.

## 3. G2 — Turnstile and password protection

- PR #149 implementation is merged. Its CI checks do not prove a real challenge was validated by hosted Supabase Auth.
- Owner reports that the Production Streamlit public Sitekey is saved in Streamlit Secrets and the matching Turnstile Secret plus CAPTCHA enablement are saved in Supabase Auth. Classify as **OWNER-REPORTED / SAVED**, not independently verified. No key or Secret is included in this record.
- No connected read-only surface exposed an independent readback of the Production Auth CAPTCHA setting or Streamlit Secrets. Direct opens of the Production and isolated-test Streamlit URLs were not accessible through the current free read-only web surface.
- Live production challenge visibility, successful sign-in with a valid token, and rejection of missing/invalid/expired/replayed tokens through the hosted Auth verifier remain **UNVERIFIED**. Do not use production test accounts or alter Production Auth settings in this revalidation.
- Supabase native HIBP protection remains unavailable on the current Free plan. The owner previously accepted app-side HIBP k-anonymity as a bounded compensating control; it is not equivalent to hosted Auth enforcement and does not cover direct Auth API callers. Record this limitation transparently; no plan upgrade.
- **G2 remains PARTIAL / OPEN** pending independent verification of the owner-reported hosted CAPTCHA configuration and the isolated live token acceptance/rejection flow, with the accepted HIBP risk disposition recorded separately.

## 4. Streamlit runtime fingerprint and HOTFIX164.30

- Production source includes `hotfix16430_deployment_attestation.py`. It can report the observed Git HEAD, process ID, Linux `/proc` process start timestamp, nine-file SHA-256 map, and deterministic source-bundle SHA-256, without provider API calls or secret export.
- The currently committed `evidence/HOTFIX164.30_DEPLOYMENT_BRIDGE_EVIDENCE.json` is stale: it was generated on 2026-11-10 and reports deployed SHA `a8011cd7b8747840ea3039af13dbc16e3ceb933b`, not current Production HEAD.
- `HOTFIX164.30_FINAL_CLOSURE_STATUS.md` explicitly remains **NOT_PROVEN** until a fresh app-generated report passes the independent workflow.
- The independent procedure remains: in the active Production app open **HOTFIX164.30 — Deployed Commit Closure Gate**, select two existing canonical Request IDs that already have valid strict-live Bridge evidence, run the read-only audit, download the JSON, then commit only that JSON to a new evidence-only branch based on current Production HEAD. The existing workflow must confirm fresh attestation (within 30 minutes), current SHA equality, complete source-file hashes and bundle hash, unchanged Production HEAD, full suite and release ZIP integrity. Do not create new Requests/Rounds/Bridges or invoke providers.
- Direct access to the Production Streamlit app was unavailable through the current read-only web surface; therefore live Runtime SHA, PID, procfs timestamp and bundle equality for `324a077...` remain **UNVERIFIED**. **G7/G8 are not newly closed by this note.**

## 5. G9 — Cloudflare plan, billing, usage, Observability and live traffic

- Exact-HEAD Cloudflare Workers Build SUCCESS is recorded above; it is not active-deployment or traffic proof.
- Available prior account evidence is stale and cannot prove current account state. Prior Billing/Subscriptions/Invoices empty results are not proof of zero charges; Billable Usage previously returned HTTP 403. Workers AI no-row results are not proof of zero usage. The prior report also lacked required `observability` root / `observability.enabled` fields.
- Current Production Supabase mirror for `ai-council-cloudflare-canary` remains a staging allowlist/cache last reconciled 2026-11-09; its cached active Version ID does not equal the exact-HEAD Cloudflare Build Version ID above. This cache is stale and does not establish Cloudflare's current live allocation.
- No free authenticated Cloudflare account connector/provider was available to this session; Alexandria provider discovery found no Cloudflare account/billing/Workers AI/Observability capability. The protected controlled-account workflow is configured for a daily read-only schedule, but no current-HEAD account report was available after the 2026-12-03 Production merge. No paid browser/credits, API token scope changes, account mutations, dummy commits or workflow dispatch were used.
- Cloudflare plan/entitlements, complete charges, Billable Usage, actual Workers AI usage, Observability ingestion/settings, Log Explorer status, current serving version/allocation and real application traffic remain **UNVERIFIED**. **G9 = OPEN / PARTIAL**.

## 6. Why the Council Send button appears disabled

Current Production `main.py` has an explicit per-message dispatch boundary:
- The eligible-seat list is computed only from a seat with a credential, configured model candidates and a passing zero-cost policy.
- The multi-select defaults to an empty list.
- The Send button is disabled unless at least one eligible seat is explicitly selected or the user explicitly chooses “save without invoking any model”.
- Unselected seats are recorded as `NOT_SELECTED` and receive no provider call. If no eligible seat exists, the UI displays a warning and blocks model dispatch.

This is a fail-closed cost/consent control, not evidence of an application crash. To obtain a Council answer in the UI, the owner must explicitly choose one or more seats that actually appear in **🎛️ اختيار المشاركين في هذه الرسالة**. “Save only” stores a user message and intentionally does not produce an AI response. If the eligible-seat list is empty, credential/model eligibility must be resolved through authorized Free-tier evidence; do not auto-select seats, bypass the gate, invoke paid/unverified models or weaken the zero-cost guard.

## 7. Automation maintenance

Existing instructions were refreshed without changing schedules or enabled/paused states:
- **AI Council daily engineering** remains enabled at its existing flexible daily 09:00 Asia/Riyadh schedule; it remains the sole writer and now reads current Baseline → Issue #79 → Production/PR/reviews/CI → Cloudflare account evidence.
- **Security/Public Beta** instructions were refreshed but the task remains paused/disabled at its existing daily 10:00 schedule.
- **Free-provider eligibility** instructions were refreshed but the task remains paused/disabled at its existing daily 08:00 schedule. No model inference or key probing.
- Both legacy standalone Cloudflare monitor tasks remain paused/expired. They were not reactivated, extended or duplicated.

## 8. Final decision and next evidence

- G4 = **CLOSED / PASS**.
- G2 = **PARTIAL / OPEN**.
- G7/G8 = **NOT_PROVEN on current Production HEAD** until a fresh Streamlit runtime attestation and HOTFIX164.30 workflow PASS are captured.
- G9 = **OPEN / PARTIAL**.
- Public Beta = **NO-GO / BLOCKED**.

No Production source/config/secret/permission/billing/Worker mutation, PR merge, provider inference, paid tool/credit use or repeat of successful tests occurred during this revalidation.
