# AI Council — Controlled Production Automation (2026-12-01)

## Authorization and scope

The owner authorized creation of controlled repository workflows for account reads, reviewed source promotion, and production deployment orchestration on 2026-12-01.

This is implemented as a standing, bounded operating path—not an unrestricted credential grant. It allows the workflow to:
- Read allowlisted Supabase Auth/PostgREST settings and Cloudflare Worker deployment metadata, subscription state, and billing summaries.
- Promote an exact, already-reviewed, app-only pull request to the protected production branch after independent approval and successful exact-head checks.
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

All outbound requests from this workflow use HTTP GET only. It does not perform model calls, database writes, authentication writes, Worker deployments, or Cloudflare observability POST queries. Once enabled, the workflow also runs daily at 10:15 Asia/Riyadh on the default production branch. Scheduled execution is disabled unless the Environment variable below is explicitly set. Manual execution and the one-time branch-validation push are restricted to the repository owner.

It reads only:
- Supabase project Auth configuration via GET /v1/projects/{ref}/config/auth.
- Supabase PostgREST configuration via GET /v1/projects/{ref}/postgrest.
- Cloudflare Worker deployments and script settings for the single Worker ai-council-cloudflare-canary.
- Cloudflare account subscriptions and billing history.

Raw API responses, tokens, JWT secrets, SMTP fields, provider secrets, invoice links, invoice identifiers, billing descriptions, raw logs, and PII are never written to logs or artifacts. Billing evidence is reduced to presence/count/zero-charge/unpaid-state indicators; exact transaction amounts and identifiers are not retained.

Workers AI neuron usage is intentionally reported as UNVERIFIED: this GET-only workflow does not issue inference or a POST-based analytics query. A Worker deployment record also does not by itself prove healthy traffic. Streamlit runtime SHA and process start time still require the app's own sanitized runtime attestation.

Required GitHub Actions Environment: acceptance-readonly

Configure this environment once:
- Do not require a manual reviewer for this read-only Environment if unattended daily monitoring is intended; access is limited by the read-only token scopes, exact branch restrictions and the job's owner/schedule enable latches.
- Secret SUPABASE_MGMT_READ_TOKEN: a Supabase project-scoped token restricted to project wzhsilufajemyqtednie, only the Auth config read permission and PostgREST config read permission.
- Secret CLOUDFLARE_READONLY_API_TOKEN: Cloudflare token with Individual Workers Metadata Read-Only scoped only to ai-council-cloudflare-canary, plus account-level Billing Read for subscriptions and billing history. Workers AI Read and Account Analytics Read are deliberately not requested because this workflow does not query neuron usage or analytics.
- Variable CLOUDFLARE_ACCOUNT_ID: the account identifier, stored as a protected environment variable.
- Variable CONTROLLED_ACCOUNT_READS_ENABLED with the exact value `I_ENABLED_READ_ONLY_ACCOUNT_CHECKS` only after both read-only tokens and the account ID are configured. This unlocks the daily schedule; without it, scheduled reads are skipped.
- Restrict deployment branches to the controlled automation branch and gitops-v0.4-final.
- Manual and push-triggered runs require actor Mamoussa1966; scheduled runs require the enable variable above.

Never paste tokens into ChatGPT, Issues, source files, workflow variables, or build logs. Do not use a Global Cloudflare API key, Supabase service_role key, or any write permission in this read-only environment.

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
6. A human reviewer other than the PR author approved that exact head SHA.
7. The ruleset-required CI / regression-and-package check succeeded on that exact SHA.
8. No check is pending or failed.
9. The changed-file set contains no .github automation/workflow, any Supabase infrastructure, Cloudflare Worker infrastructure, SQL, secrets, or local environment files.

Only then does the promotion job reference the production environment, merge the exact SHA using squash (without an admin bypass), verify the production branch points to the returned merge commit, explicitly dispatch CI against that production SHA, wait for that CI to succeed, and dispatch the existing read-only production status report.

The workflow does not auto-revert a failed production merge. If post-merge CI fails or times out, it records failure and stops. It does not declare the hosted runtime deployed until the independent Streamlit and Cloudflare runtime checks confirm it.

Required GitHub Actions Environment: production

One-time owner setup:
- Create the production environment in repository Settings → Environments.
- Add a required reviewer who is not the person dispatching the workflow.
- Enable prevention of self-review.
- Restrict deployment branches to gitops-v0.4-final.
- Only after those protection rules are configured, add this environment variable:
  PRODUCTION_DEPLOYMENT_ENABLED=I_CONFIGURED_PRODUCTION_REVIEWERS

If the environment is missing or the variable is absent, the deploy job fails closed. The variable is a safety latch, not a secret; it must not be set before the required-reviewer protection is in place.

## Repository ruleset still requires an owner change

The currently-read Ruleset #25483477 is active but configured for zero approving reviews, no CODEOWNERS review, and no latest-push approval. The promotion workflow independently checks the exact-head reviewer approval, but this workflow cannot make every other merge path enforce that rule.

For repository-wide protection, set the ruleset to:
- At least one approving review.
- Approval of the most recent reviewable push by someone other than the last pusher.
- Keep required thread resolution and strict status checks enabled.

A separate independent collaborator must provide the review. The GitHub connection can read this ruleset but does not expose a Ruleset write action; no broad Administration token is requested. Because the controlled promotion workflow explicitly blocks all .github/ changes, the initial workflow-bootstrap PR must be merged manually by the repository owner after a separate independent review and exact-head CI; the automatic promotion workflow is intended for later application-only PRs.

## Current state at creation

- Production source HEAD: 20c0a34ebcead9503d53a93aa54b736aa8acfb3e.
- The eight existing PRs remain open/unmerged; PR #135 remains Draft.
- No PR was merged or production deployment triggered while creating these workflows.
- No Supabase or Cloudflare credential was created or read by ChatGPT.
- No Actions secrets or variables were added by this commit.
- Account acceptance waits for the owner to configure the scoped read-only environment secrets.
- Production promotion waits for a reviewed eligible PR and protected production environment.
- Public Beta remains NO-GO until the separate nine acceptance gates have evidence or permitted residual-risk decisions.
