# AI Council — Current Project Handoff and Public Beta Gate

**Snapshot date:** 2026-12-01 (Asia/Riyadh)  
**Repository:** `Mamoussa1966/free-chat-app`  
**Production branch:** `gitops-v0.4-final`  
**Production HEAD observed during this audit:** `20c0a34ebcead9503d53a93aa54b736aa8acfb3e`  
**Decision:** `PUBLIC_BETA = NO-GO` until every mandatory release gate has current, independently verifiable evidence.

> This file is a dated handoff snapshot, not proof that a live setting remains unchanged. At the start of each new engineering session, re-read this file and re-check all live gates before taking action. Update this record after every verified change. Do not rely on previous chat statements when newer live evidence is available.

## 1. Operating rules — do not regress

1. Preserve the production provider core: `V22.1-HOTFIX123.2-SINGLE-REQUEST-DETERMINISM-LIVE-CASCADE`.
2. No paid fallback, Local Engine, dynamic model discovery, automatic model selection, or provider substitution.
3. Use only explicitly approved free provider model lists. No provider API sends during read-only audits.
4. Streamlit Secrets take priority over environment variables where the project contract says so.
5. Never expose Supabase `service_role` / secret keys, Cloudflare API tokens, session cookies, or raw bearer tokens in client code, reports, GitHub artifacts, or chat.
6. Production data/Auth/Secrets/Workers are not to be changed as part of a diagnostic read. Test and production environments must remain clearly separated.
7. Read-only audits must not create Requests, Rounds, Bridges, messages, or provider executions. HOTFIX164.30 closure must use the canonical records that already exist.
8. Never merge or deploy a code change merely because CI passes. Require the repository's human review policy and explicit scope approval.
9. Do not call paid browser/agent services for Cloudflare inspection. No Cloudflare session was available to this audit.
10. Never claim GO from a stale report, a source-branch SHA, an offline test, or a successful HTTP page load alone.

## 2. Verified live findings — 2026-12-01

### GitHub production source and CI

- Repository metadata confirms `gitops-v0.4-final` is the default branch.
- The current branch HEAD returned by GitHub was `20c0a34ebcead9503d53a93aa54b736aa8acfb3e`.
- The commit is the merge commit for PR #132, dated 2026-12-01 04:49:01 UTC. PR #132 only renamed the existing Cloudflare authenticated gateway migration file to align its filename with the already-recorded remote migration version; Git reported zero additions and zero deletions for the rename.
- Three GitHub Actions check runs attached to this HEAD were read as completed/successful:
  - `CI / regression-and-package`
  - `Full regression suite and fresh ZIP round-trip`
  - `Full regression, production core, and ZIP round-trip`
- These successful checks do not establish the deployed Streamlit process SHA. They establish CI evidence for the Git commit only.
- PR #132's review record reports 1,063 passed / 3 skipped for its exact PR head and a separate local Supabase RLS run with 37 SQL tests passed. Those figures belong to the PR head `a9c6131e9916fc1f5fb190e24ab1bbbfdf9f7fc0`, not a new live-runtime verification. Do not relabel them as a fresh production runtime test.

### GitHub production Ruleset — confirmed blocker

The active repository Ruleset `AI Council production branch protection` applies to the default branch and `gitops-v0.4-final`.

Observed parameters:
- Required approving review count: **0**.
- Code-owner review required: **false**.
- Last-push approval required: **false**.
- Required CI context: `CI / regression-and-package`.
- Required review-thread resolution: true.
- Deletion and non-fast-forward restrictions: enabled.
- Current-user bypass: `never`.

**Conclusion:** CI is required, but an independent human approval is not. This gate remains open. Target policy for the next reviewed change: at least one independent approving review, code-owner/appropriate reviewer protection where applicable, last-push approval, and CI. Do not change production policy until the repository owner has confirmed an eligible independent reviewer and the resulting ruleset can be verified.

### Supabase Production — project and database

- The connected Supabase organization plan was read as `free`.
- Production project `ai-council-storage-prod` was `ACTIVE_HEALTHY`.
- PostgreSQL major version returned by project metadata: 17.
- Security Advisor / Issues returned two current warnings:
  1. `authenticated_security_definer_function_executable`
  2. `auth_leaked_password_protection`

#### Security-definer warning — exact current finding

The function is:

`public.cloudflare_worker_admin_dispatch(text,text,jsonb,text,uuid)`

Live database inspection showed:
- `SECURITY DEFINER = true`.
- Function owner: `postgres`.
- `authenticated` has `EXECUTE`.
- The current ACL output showed no `anon` or `service_role` EXECUTE grant.
- Function uses a fixed search path and checks `auth.uid()`, authenticated/non-anonymous status, existence and active state of the Auth user, explicit operator enrollment, allowed action, and AAL2 for all operations other than read-only `list`.
- It writes denial records and delegates only to named private Cloudflare administration functions.
- `private_cloudflare.worker_admin_operators` has RLS and FORCE RLS, with a postgres-only policy. Its direct table access is revoked from client roles.
- Private Cloudflare administration functions inspected in the audit are SECURITY INVOKER and not executable by `anon` or `authenticated`.

**Do not “fix” this warning by blindly revoking EXECUTE or changing to SECURITY INVOKER.** The deployed Edge Function calls this RPC using the signed-in user's JWT; such a change could break the gateway. The owner is `postgres`, so the current callable SECURITY DEFINER boundary is genuinely privileged and needs architectural review. A safe remediation must preserve the no-service-role client boundary, validate the same signed-in user and authorization claims, prove least-privilege execution, and pass negative/positive tests before deployment. Supabase Advisor's 0029 guidance lists revoking EXECUTE, switching to SECURITY INVOKER, or moving the function out of an exposed schema; each option must be evaluated against the current Edge Function request path rather than applied blindly.

### Supabase leaked-password protection — plan blocker

- The organization plan was confirmed as Free.
- The live Advisor finding says leaked-password protection is disabled.
- Current Supabase documentation says leaked-password protection via HaveIBeenPwned is available on Pro and above.
- This is not a code-only setting that can be represented as enabled on Free. Do not claim it is fixed by increasing minimum password length or complexity.
- No upgrade was made or authorized. The project owner has a no-paid-service constraint.
- Future options must be presented honestly: a supported plan upgrade, or a properly enforced passwordless/alternate-authentication strategy with migration and account-recovery impact assessed. A client-side-only HIBP check is not an equivalent enforcement control.

### Supabase exposed schemas — still unverified

- The repository's `supabase/config.toml` explicitly identifies itself as a local-only test-stack configuration and lists `public` and `graphql_public`. It is not proof of the hosted Production Data API settings.
- A live database query did not expose the hosted Dashboard's Data API “Exposed schemas” configuration.
- The live privilege/RLS inspection found:
  - `public.council_conversations`: RLS and FORCE RLS enabled; client SELECT granted to `authenticated`, not `anon`.
  - The four `private_cloudflare` administrative tables inspected: RLS and FORCE RLS enabled; no direct SELECT for `anon` or `authenticated`.
- These are useful database-side protections, but they do not prove the exact hosted exposed-schema allowlist. Keep this gate open until the live Data API setting is read and independently compared with object grants, function grants, and RLS.

### Cloudflare authenticated gateway — live production correction

- Supabase lists the Production Edge Function `cloudflare-worker-admin` as ACTIVE, version 2, with `verify_jwt = true`.
- The isolated test project also lists this Edge Function as ACTIVE, version 3, with `verify_jwt = true`.
- Production Edge Function source was read. It accepts POST JSON, validates the bearer token with `supabase.auth.getUser(accessToken)`, and calls `cloudflare_worker_admin_dispatch` with the same user JWT. The implementation reads a publishable/legacy anon key only; it explicitly rejects secret/service-role key formats.
- This corrects older repository documentation that described the gateway as deployed only in Test. The documentation is stale and must be reconciled in a separate reviewed documentation change.
- Production has one enabled worker allow-list row in `staging`; deletion is disabled. This does not establish the current Cloudflare account plan, billing, traffic, or Production Worker inventory.
- The operator table contains an enabled operator record with broad listed actions. Its `created_by` matches the operator's `user_id`; that database fact does **not** independently prove owner approval. Do not expand, revoke, or use operator privileges based solely on this record.
- The audit log contains denied gateway probes (including `operator_not_enrolled` and `aal2_required`) and prior staging management events. No production Cloudflare Worker deploy/change was executed during this review.

### Auth settings and owner approval — still unverified

- Supabase project metadata, advisors, tables, migrations, extensions, keys metadata, and Edge Function metadata were read.
- The hosted Auth configuration (password minimum, complexity, providers, confirmations, MFA policy, session limits and rate limits) was not available through the connected read-only project tools in this session. Do not infer these values from local `config.toml`.
- No independent owner-approval artifact for operator enrollment was found. The operator row/audit entry records the actor, but it is not a separate independent approval.

### Streamlit runtime SHA — still unverified

- The public production Streamlit URL returned HTTP 200 but exposed the unauthenticated login page, not an authenticated application diagnostic panel containing the runtime commit SHA.
- GitHub branch HEAD is `20c0a34ebcead9503d53a93aa54b736aa8acfb3e`; this is not proof that the Streamlit runtime has already checked out that SHA.
- No deployed process SHA, process start time, or source-bundle attestation was read from the live Streamlit application.
- A future closure must compare the runtime-reported SHA against the then-current production branch head, and the host/process deployment identity must remain stable through the verification.

### HOTFIX164.30 — stale evidence; closure NOT_PROVEN

- The checked-in evidence file `evidence/HOTFIX164.30_DEPLOYMENT_BRIDGE_EVIDENCE.json` has `report_generated_at = 2026-11-10T05:15:29Z`.
- Its deployment attestation reports source commit `a8011cd7b8747840ea3039af13dbc16e3ceb933b` and its report status is `NOT_PROVEN`.
- The two explicitly targeted historical Bridge records in that file each show target status PASS, including their canonical Request/Round bindings and HTTP attestations. The full historical canonical counts at that time were 16 messages, 16 Requests, and 16 Rounds, with canonical counter consistency PASS.
- The report also records four blockers on two non-target historical Requests: missing cascade summaries/executed-model artifacts and execution not proven. These blockers must be reconstructed and classified by the independent gate; do not invent substitute evidence.
- The current production HEAD is now `20c0a34ebcead9503d53a93aa54b736aa8acfb3e`, so the November evidence does not bind to the current production source. It cannot close the current release.
- The independent workflow `.github/workflows/hotfix164-30-deployment-commit-closure.yml` requires a fresh app-generated deployment attestation (within 30 minutes), source-file hash map and source-bundle hash, exact deployed commit equal to independently fetched current production HEAD, target evidence, full regression, archive/checksum validation, and the literal final PASS. It also verifies the production branch head did not move during closure.
- The workflow is intentionally separated from production evidence commits: fresh runtime evidence must be committed to a dedicated `evidence/hotfix16430/**` branch based on current production, or supplied via workflow dispatch. Do not commit evidence to the production branch and thereby move the SHA being attested.
- No new Request/Round/Bridge was created during this audit.

## 3. Public Beta blockers — current board

| Gate | Status | Current evidence / next requirement |
|---|---|---|
| Supabase Security Advisor | BLOCKED | Two live warnings remain; redesign the exposed SECURITY DEFINER boundary and resolve/mitigate leaked-password protection honestly. |
| Leaked-password check | BLOCKED | Free plan does not include the native HIBP control. No paid upgrade authorized. |
| Hosted Auth configuration | NOT VERIFIED | Read live Production Auth configuration from an owner-authorized source. |
| Operator owner approval | NOT PROVEN | Independently record approval of the exact Auth identity and least-privilege actions. |
| Exposed schemas | NOT VERIFIED | Read the hosted Data API exposed-schema allowlist; compare it with live grants, functions and RLS. |
| Human review gate | BLOCKED | Current active Ruleset requires zero approving reviews. |
| Streamlit runtime SHA | NOT VERIFIED | Obtain current deployed process SHA and bind it to the production branch HEAD. |
| HOTFIX164.30 closure | NOT PROVEN | Fresh report and independent workflow PASS required on current deployed SHA. |
| Cloudflare plan/billing/traffic | NOT VERIFIED | Read Cloudflare Dashboard account plan, Workers usage/requests and invoices using authorized account access. |
| Residual-risk approval | NOT GRANTED | Owner must explicitly accept any residual risk after the technical gates are completed. |

## 4. Ordered next actions

1. **Re-read and revalidate this record** against GitHub production HEAD, CI/check runs, current Ruleset, Supabase production metadata, Security Advisor, exposed schemas, Edge Function version, and latest HOTFIX164.30 report.
2. **Resolve the SECURITY DEFINER design safely**. First document call graph, exact privileges and RLS path. Prepare a testable migration/implementation on a dedicated branch. Do not change Production until negative tests prove that unapproved, anonymous, non-AAL2, wrong-action, and cross-user calls are denied while intended approved operations still work.
3. **Resolve the leaked-password control path without violating the no-paid-service constraint**. Do not make a false PASS. Evaluate whether password authentication should remain disabled/restricted for public users until a server-enforced equivalent or plan capability exists.
4. **Read hosted Auth settings and Data API exposed schemas** from the live Production configuration source. Record values and compare with intended policy; do not modify without a reviewed change plan.
5. **Obtain independent approval evidence for the operator** and reduce privileges to the exact necessary actions. Owner/creator identity matching is not independent approval.
6. **Prepare a dedicated GitHub Ruleset update** requiring an independent approving review. Verify an eligible independent reviewer is available; never self-approve or bypass the rule.
7. **Verify the Streamlit deployment SHA** and wait for the app to report the current commit identity; do not substitute GitHub HEAD.
8. **Generate a fresh HOTFIX164.30 report from the active deployed app**, with no new synthetic Requests/Rounds/Bridges, then run the independent workflow on the exact current production commit. Require all target, canonical-history, source-bundle, SHA, ZIP, checksum, and full-regression conditions.
9. **Read Cloudflare plan, traffic and billing** only through a currently authorized, no-cost session/API route. Do not use paid TinyFish/Firecrawl agent execution or store tokens in GitHub/Streamlit client secrets.
10. **Make the GO/NO-GO decision** only after every mandatory gate has current evidence and the owner explicitly accepts the remaining documented risks.

## 5. Actions not performed in this snapshot

- No production SQL/DDL, Auth setting, Data API setting, RLS policy, function grant, Edge Function, secret, Cloudflare token, Worker, or billing setting was changed.
- No GitHub production Ruleset was changed.
- No production branch commit, merge, deployment, or provider API call was performed as part of the audit.
- No live user conversation or canonical Request/Round/Bridge state was mutated.
- No paid browser automation was invoked.

## 6. Session-start checklist

At the start of every future session:
- Read this file first.
- Re-fetch production branch HEAD; do not use a SHA from chat memory as current.
- Re-fetch Security Advisor and hosted configuration evidence.
- Re-fetch Ruleset and check-run results.
- Re-fetch Edge Function status and latest HOTFIX164.30 report.
- Separate VERIFIED, NOT VERIFIED, BLOCKED, and NOT PROVEN states.
- Never mark a gate PASS from an old snapshot.
- Append a dated update after each verified change; retain older snapshots as history.


## 7. SECURITY DEFINER remediation — next engineering design (not deployed)

A second read-only inspection on 2026-12-01 confirmed:
- `private_cloudflare` schema USAGE is currently false for `anon`, `authenticated`, and `service_role`.
- The only caller found by repository-wide code search for `cloudflare_worker_admin_dispatch` is the authenticated Supabase Edge Function `supabase/functions/cloudflare-worker-admin/index.ts`; it invokes the public RPC after `auth.getUser(accessToken)`. Other matches are the SQL migration, tests, and documentation.
- The current public RPC remains owned by `postgres`, SECURITY DEFINER, with EXECUTE for `authenticated` only (no `anon` or `service_role`).

### Candidate architecture to evaluate in a dedicated review

Supabase's current 0029 Advisor documentation lists three remedies: revoke EXECUTE, switch to SECURITY INVOKER, or move the privileged function out of the exposed API schema. Blind revocation or a direct invoker conversion would break the current Edge Function call path. A candidate that preserves the public RPC name is:

1. Move the existing privileged implementation to a non-exposed schema such as `private_cloudflare` while preserving its fixed search_path, full authentication/operator/AAL2 checks, audit behavior, and function signature.
2. Replace `public.cloudflare_worker_admin_dispatch` with a thin SECURITY INVOKER SQL wrapper that delegates to the private implementation and has no independent privileged logic.
3. Grant only the minimum schema USAGE and function EXECUTE required to the `authenticated` role for the wrapper to call the private implementation. Do not grant either to `anon` or `service_role`; do not grant table access.
4. Keep `private_cloudflare` strictly outside the hosted Data API exposed-schema allowlist. This condition is mandatory: the current hosted exposed-schema list has not been read, and SQL ACLs or the local-only `supabase/config.toml` do not prove it.
5. Confirm direct PostgREST access to the private schema is rejected while the public wrapper continues to work with a real signed-in JWT. Validate both allowed and denied paths, including non-operator, anonymous, banned, AAL1 write, action-not-allowed, invalid-payload, and audit behavior.
6. Re-run the Security Advisor in an isolated local/test path and require the 0029 warning to disappear without creating a 0028 anon warning or any new exposed-surface finding. Test that the public wrapper is SECURITY INVOKER, the private function remains SECURITY DEFINER with a fixed search_path, and grants are exactly scoped.
7. Prepare a reversible versioned migration and rollback procedure. Preserve the prior implementation byte-for-byte in the migration history; never edit the already-applied 20261109133151 migration.

### Hard preconditions and current state

- The proposal requires granting `USAGE` on `private_cloudflare` and EXECUTE on the private dispatcher to `authenticated`. Those grants are a security-sensitive expansion and must not be applied until the hosted exposed-schema setting is independently read and proved not to include `private_cloudflare`.
- The isolated `ai-council-storage-test` project is shared with a separate authentication pilot; do not alter its live schema as a shortcut. First build and validate in an ephemeral local Supabase stack through CI. A dedicated isolated staging database is required before any hosted rollout.
- Current environment did not have the Supabase CLI available, so no new migration file was created and no DDL or database write was attempted. The exact next coding step is to use the official CLI's `supabase migration new` in a controlled project checkout, then implement the migration/test changes on a dedicated PR branch.
- No production grant, function, Edge Function, Auth setting, Data API setting, secret, Worker, or operator record was changed during this analysis.
- **Status: DESIGN CANDIDATE ONLY / NOT IMPLEMENTED / NOT TESTED / NOT APPROVED FOR DEPLOYMENT.** The existing Advisor finding remains open until a fresh live Advisor result proves otherwise.

This candidate is not a claim that moving a function alone eliminates the risk. The proof obligation is the combined boundary: a public invoker facade, a genuinely unexposed private schema, narrowly scoped grants, preserved per-user checks, and negative PostgREST tests.
