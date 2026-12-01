# AI Council — Controlled Production Automation (2026-12-01)

## Authorization and scope

The owner authorized creation of controlled repository workflows for account reads, reviewed source promotion, and production deployment orchestration on 2026-12-01.

This is implemented as a standing, bounded operating path—not an unrestricted credential grant. It allows the workflow to:
- Read allowlisted Supabase Auth/PostgREST settings and Cloudflare Worker deployment metadata, subscription state, and billing summaries.
- Promote an exact, owner-reviewed, app-only pull request to the protected production branch after the owner's exact-SHA self-review attestation and successful exact-head checks.
- Trigger the existing post-merge production CI and read-only status-report workflow.
- Retain sanitized JSON evidence as GitHub Actions artifacts.

It does not grant the workflow permission to:
- Run provider inference, spend model credits, enable paid fallback, or change billing/plan settings.
- Write Supabase SQL/DDL, migrations, Auth, RLS, Data API, Edge Functions, secrets, or operator records.
- Deploy or change Cloudflare Worker source/settings, routes, secrets, or traffic allocation.
- Bypass GitHub branch protection, skip checks, force-push, delete branches, or merge an unreviewed PR.
- Claim that a GitHub merge is proof of a live Streamlit process or active Cloudflare traffic.

These exclusions preserve the existing $0 provider policy and separate the app-code release from database/account administration.

## Workflow A — controlled account acceptance

File: .github/workflows/controlled-account-acceptance.yml

Supabase, Cloudflare configuration, deployment, subscription and billing-history calls use HTTP GET. The only POST is a fixed Cloudflare GraphQL **query** against `workersInvocationsAdaptive`; Cloudflare's Analytics GraphQL API supports Query operations and does not support Mutations. No arbitrary GraphQL text, provider prompt, user content, database query, or write operation is submitted. The workflow performs no model inference, database/Auth/RLS writes, Worker deployment, configuration mutation, or traffic change. The public canary `/health` probe uses GET only. The workflow runs daily at 10:15 Asia/Riyadh on the protected Production branch after bootstrap merge. Manual dispatch is owner-only and its protected Environment restricts execution to that same Production branch; there is no push-triggered path that exposes account secrets to a feature branch.

It reads only these fixed account surfaces:
- Supabase Auth configuration via `GET /v1/projects/{ref}/config/auth` using `auth_config_read`.
- Supabase Data API/PostgREST configuration via `GET /v1/projects/{ref}/postgrest` using `data_api_config_read`.
- Cloudflare deployments and script settings for the single Worker `ai-council-cloudflare-canary`.
- Cloudflare account subscriptions and billing history.
- Cloudflare Workers Analytics through one fixed `workersInvocationsAdaptive` GraphQL query over the prior 24 hours. `Account Analytics Read` is required; only the returned aggregate request/error/subrequest sums are retained, with a note that adaptive rows may be sampled/limited.
- Active Worker version-to-source mapping by comparing the deployment's active Version IDs with the successful Cloudflare Workers Builds GitHub check attached to the exact same commit SHA. This uses GitHub `checks: read`; it needs no extra Cloudflare token and does not call the Cloudflare Builds API.
- Cloudflare account billable-usage `GET /billable/usage` over the previous 31 days. This is an Alpha/restricted endpoint; it may return 403 or be unavailable for the account. If unavailable, Workers AI usage remains `UNVERIFIED`. The endpoint returns metered quantities including free-tier consumption, but currently does not return rated cost fields. The report stores only product-family names, record counts, and whether Workers AI records/units were returned; no exact quantities or costs are stored.
- A public GET to the explicitly configured `CLOUDFLARE_WORKER_HEALTH_URL`, constrained to the exact canary Worker hostname under `workers.dev` and the `/health` path. It checks HTTP 200 and the expected `ok`, service and release identity; the URL itself and response body are not persisted.

Raw API responses, tokens, JWT secrets, SMTP/OAuth secrets, provider secrets, invoice links, invoice identifiers, billing descriptions, raw logs and PII are never written to logs or artifacts. The repository is public, and GitHub documents that anyone with repository read access can download Actions artifacts; therefore the report stores only bounded booleans and aggregate fields, not raw Auth settings, exact password length, exposed schema names, version IDs, account IDs or raw billing rows. Billing history is reduced to summary indicators. Billable usage omits exact quantities and all cost fields.

A successful deployment list proves the active deployment record and traffic percentages, not a healthy HTTP response or source commit for each version. The health probe independently checks `/health`. Source binding now correlates each active version with the official Cloudflare Workers & Pages GitHub check on the exact current commit. No Cloudflare Builds API or additional Cloudflare token is used; the account workflow requests GitHub `checks: read` only. Workers AI usage remains `UNVERIFIED` if the optional Alpha endpoint is not readable. Streamlit runtime SHA and process start time still require the app's own sanitized runtime attestation.

Required GitHub Actions Environment: acceptance-readonly

Configure this environment once:
- Do not require a manual reviewer for this read-only Environment if unattended daily monitoring is intended; access is limited by the read-only token scopes, the exact Production-branch guard in the workflow, and the workflow's owner-only manual-dispatch rule.
- Secret SUPABASE_MGMT_READ_TOKEN: a Supabase project-scoped token restricted to project wzhsilufajemyqtednie, only the Auth config read permission and PostgREST config read permission.
- Secret CLOUDFLARE_READONLY_API_TOKEN: account-owned read-only token with Worker Metadata Read-Only for the canary, Account Analytics Read, and Billing Read. It is never used for the Builds API.
- Variable `CLOUDFLARE_ACCOUNT_ID`: the 32-character account ID, stored as a protected environment variable.
- Variable `CLOUDFLARE_WORKER_HEALTH_URL`: the canary's exact URL in the form `https://ai-council-cloudflare-canary.<account-subdomain>.workers.dev/health`. The code validates HTTPS, hostname shape and exact path; it sends no authorization header to the public health URL.
- No schedule-unlock variable is required after the owner's explicit 2026-12-01 authorization for daily read-only monitoring. The former `CONTROLLED_ACCOUNT_READS_ENABLED` latch is ignored by the current workflow; scheduled runs are restricted in-code to `refs/heads/gitops-v0.4-final`.
- Restrict Environment deployment branches to `gitops-v0.4-final` only. Do not permit the automation/feature branch to access account secrets.
- Manual dispatch requires actor `Mamoussa1966` and the exact Production ref; scheduled runs are confined to the default Production branch and the same protected `acceptance-readonly` Environment.
- The account workflow has no `push` trigger. Do not add one while this Environment contains account credentials.

Never paste tokens into ChatGPT, Issues, source files, workflow variables, or build logs. Do not use a Global Cloudflare API key, Supabase `service_role` key, or any write permission in this read-only Environment. Only store the health URL and account ID as GitHub Environment variables; never put secrets in variables.

## Workflow B — controlled production promotion

File: .github/workflows/controlled-production-promotion.yml

This workflow is manually triggered by the repository owner. It accepts a PR number, the full exact PR head SHA, and the exact confirmation phrase:

PROMOTE <first 12 characters of expected_head_sha>

Before any write, it verifies:
1. The trigger is from Mamoussa1966 in the expected repository.
2. The PR is open, not Draft, targets gitops-v0.4-final, and originates from this repository rather than a fork.
3. The PR head SHA equals the supplied 40-character SHA.
4. The PR base SHA still equals the current production branch SHA.
5. GitHub reports the PR mergeable.
6. The workflow actor and PR author are both the repository owner `Mamoussa1966`. The owner supplies `OWNER-SELF-REVIEW <full 40-character expected_head_sha>` after personally inspecting the complete diff. This is owner self-review/self-authorization, not independent human review. The workflow records the exact-SHA attestation and still requires exact-head CI, current production base, permitted file scope, and the protected production Environment.
7. The ruleset-required CI / regression-and-package check succeeded on that exact SHA.
8. No check is pending or failed.
9. The changed-file set contains no .github automation/workflow, any Supabase infrastructure, Cloudflare Worker infrastructure, SQL, secrets, or local environment files.

Only then does the promotion job reference the production environment, merge the exact SHA using squash (without an admin bypass), verify the production branch points to the returned merge commit, explicitly dispatch CI against that production SHA, wait for that CI to succeed, and dispatch the existing read-only production status report.

The workflow does not auto-revert a failed production merge. If post-merge CI fails or times out, it records failure and stops. It does not declare the hosted runtime deployed until the independent Streamlit and Cloudflare runtime checks confirm it.

Required GitHub Actions Environment: production

One-time owner setup:
- Create the production environment in repository Settings → Environments.
- Add the repository owner's own GitHub account as a required reviewer.
- Leave `Prevent self-review` disabled so the same owner account that dispatched the workflow can approve the protected Environment job.
- Record this accurately as owner self-authorization, not an independent second-person deployment review.
- Restrict deployment branches to gitops-v0.4-final.
- Only after those protection rules are configured, add this environment variable:
  PRODUCTION_DEPLOYMENT_ENABLED=I_CONFIGURED_PRODUCTION_REVIEWERS

If the environment is missing or the variable is absent, the deploy job fails closed. The variable is a safety latch, not a secret; it must not be set before the required-reviewer protection is in place.

## Repository ruleset — owner review policy configured

Ruleset #25483477 remains active. For a one-account workflow, set `required_approving_review_count=0` and `require_last_push_approval=false`; GitHub prohibits the PR author from approving their own PR. Retain strict CI, required review-thread resolution, linear history, squash-only merge, stale-review dismissal, and no bypass.

The repository has one GitHub owner account. GitHub does not allow a PR author to approve their own PR. The Ruleset therefore must not require PR approvals for this owner-operated path (`required_approving_review_count=0`, `require_last_push_approval=false`). In place of an impossible self-approval, the promotion workflow requires an explicit owner self-review attestation containing the full exact PR head SHA, owner-only dispatch, exact-SHA confirmation, successful exact-head CI, current production base, app-only file scope, and approval of the protected `production` Environment by the owner's configured account. This is owner self-authorization, not independent human assurance.

Because the controlled promotion workflow explicitly blocks all `.github/` changes, the initial workflow-bootstrap PR must be merged manually by the repository owner after personally reviewing the exact diff, recording the owner decision, confirming exact-head CI, and updating the Ruleset to zero required PR approvals. The automatic promotion workflow is intended for later application-only PRs.

## Current state at creation

- Production source HEAD: 20c0a34ebcead9503d53a93aa54b736aa8acfb3e.
- The eight existing PRs remain open/unmerged; PR #135 remains Draft.
- No PR was merged or production deployment triggered while creating these workflows.
- No Supabase or Cloudflare credential was created or read by ChatGPT.
- No Actions secrets or variables were added by this commit.
- Account acceptance waits for the owner to configure the scoped read-only environment secrets.
- Production promotion waits for a reviewed eligible PR and protected production environment.
- Public Beta remains NO-GO until the separate nine acceptance gates have evidence or permitted residual-risk decisions.


---

## Follow-up — daily read-only account monitoring authorized (2026-12-01)

The repository owner explicitly authorized unattended, bounded, zero-cost account reads and monitoring. The account-acceptance workflow now:
- Runs on its existing daily schedule without the former `CONTROLLED_ACCOUNT_READS_ENABLED` variable.
- Refuses to run unless the ref is exactly `refs/heads/gitops-v0.4-final`; manual dispatch additionally requires actor `Mamoussa1966`.
- Keeps the `acceptance-readonly` Environment and its existing least-privilege secrets/variables. No secret or token value was copied into code or artifacts.
- Uses the documented Cloudflare Workers Analytics GraphQL shape including `dimensions { datetime scriptName status }` with aggregate sums; no raw event rows or identifiers are stored.
- Continues to make only fixed GET requests plus the one fixed GraphQL query-only POST. No mutations, account changes, DB/Auth/RLS writes, Worker deployment/settings changes, or provider inference are allowed.

The run report remains diagnostic rather than a green launch gate. Empty Analytics rows do not mean zero traffic; the billable-usage 403 does not prove zero cost or zero Workers AI usage. At the time of the first account-read workflow, Workers Builds source mapping was unverified because the general Builds API requires a user-owned token. The newer production workflow supersedes that path by correlating active deployment Version IDs with the Cloudflare-issued GitHub check on the exact Production SHA using GitHub checks:read only; do not create or configure an additional Cloudflare Builds token. Streamlit runtime evidence continues to require a fresh app-generated HOTFIX164.30 report and independent closure workflow.

This monitoring authorization does not authorize Public Beta release or weaken any of the nine acceptance gates.


---

## Follow-up — Cloudflare active version/source binding via official GitHub check (2026-12-01)

The controlled account workflow no longer calls Cloudflare's general Builds API. Instead it reads the GitHub Check Runs collection for the exact current Production commit using a built-in `GITHUB_TOKEN` restricted to `checks: read`.

An active Worker version maps to the current Production source only when all of the following match:
- Check name exactly `Workers Builds: ai-council-cloudflare-canary`.
- Check `head_sha` exactly equals `GITHUB_SHA`; workflow ref is exactly `gitops-v0.4-final`.
- Check is completed with conclusion `success`.
- GitHub App is `cloudflare-workers-and-pages`, owned by `cloudflare`.
- Check summary identifies the exact Worker, provides a valid Build ID, and includes a Version ID; the Build ID must equal the check's `external_id`.
- Every active deployment version ID must appear in a successful exact-SHA Cloudflare check; active IDs must be unique and all traffic percentages must be numeric and sum to 100%.

The report emits only traffic percentages, counts, mapping statuses and the exact public Production branch/SHA for a matched version. Build IDs, Version IDs, raw check summaries, tokens and destinations are not persisted. A matched row is reported as bound to the exact Production branch context and SHA carried by the read-only GitHub workflow. If the GitHub Check Runs API is unavailable, the result is UNVERIFIED; if a serving Version ID is not in a successful check for the current SHA, the result is MISMATCH. No API or Cloudflare account write is attempted.

This approach removes the need for `CLOUDFLARE_BUILDS_USER_READ_TOKEN`, avoids the Cloudflare Builds API's user-owned-token constraint and avoids requesting Workers Builds Configuration Edit.

## Follow-up — Observability schema optionality corrected (2026-12-01)

Cloudflare's current Script Settings schema marks the root Observability object as optional in the API type, but `observability.enabled` is required when the object is returned. Agents, Issues, Logs and Traces sub-objects and most nested controls are optional. The Logs object, when present, requires both `enabled` and `invocation_logs`; nullable sampling rates and nullable trace propagation policy have documented special meanings.

The controlled report now distinguishes:
- `missing_fields`: required controls absent/malformed or a present value with the wrong type; this blocks a complete settings status.
- `optional_fields_not_returned`: schema-optional values absent/null; they remain `not_returned` or `api_default_not_explicit`, never false.
- Explicit null `propagation_policy`: reported as `not_enabled_for_account`; omitted propagation field remains `not_returned`.

This prevents treating legitimate sparse API responses as failures, while still avoiding any inference that omitted optional settings are disabled. Destination names remain redacted; only counts are retained.

Official schema references:
- https://developers.cloudflare.com/api/resources/workers/subresources/scripts/subresources/settings/methods/get/
- https://developers.cloudflare.com/api/typescript/resources/workers/subresources/scripts/


## Official endpoint references for the source binding method

- Cloudflare's actual deployment version list: https://developers.cloudflare.com/api/resources/workers/subresources/scripts/subresources/deployments/methods/list/
- GitHub Check Runs API (read-only): https://docs.github.com/en/rest/checks/runs?apiVersion=2022-11-28#list-check-runs-for-a-git-reference
- Cloudflare Workers Builds GitHub integration: https://developers.cloudflare.com/workers/ci-cd/builds/
