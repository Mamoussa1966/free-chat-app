# Production Worker Admin migration/source reconciliation — 2026-12-02

## Purpose

This change restores the versioned SQL source for migration `20261202091508` to Git so the repository can reproduce and validate the Worker Admin SECURITY INVOKER boundary that is already present in the Production database.

## Current Production facts verified before this PR

- Production Supabase project: `ai-council-storage-prod`; status `ACTIVE_HEALTHY`.
- Production migration history already contains version `20261202091508`, name `20261202084448_worker_admin_dispatch_invoker_wrapper`.
- The public RPC `public.cloudflare_worker_admin_dispatch` is a SECURITY INVOKER wrapper; the privileged implementation is in the non-exposed `private_cloudflare` schema.
- Current Production Security Advisor returns only `auth_leaked_password_protection`; the former public SECURITY DEFINER finding is closed.
- The migration SQL was previously committed on a stale-head branch/PR #143, but the SQL file was absent from the current `gitops-v0.4-final` tree. Supabase Preview therefore reports remote migration version not found in the local migrations directory.

## Scope of this PR

1. Add the already-applied migration SQL file at its exact recorded version.
2. Replace the stale 21-assertion gateway test with the 27-assertion version that verifies the invoker wrapper, private implementation, execute grants, and existing authorization behavior.
3. This PR does **not** run, reapply, or alter the Production migration.
4. This PR does **not** change Auth settings, RLS policies, operator enrollment, Cloudflare tokens, Worker configuration, traffic, billing, secrets, or account permissions.
5. No provider inference or Cloudflare Workers AI inference is part of this change.

## Safe validation expectations

- Supabase Preview/local reset should see the versioned migration file and build a fresh database with the same invoker/private-function boundary.
- The 27 gateway assertions should pass against the migration-created schema.
- A Production migration history read should continue to show version `20261202091508` as already applied. Do not reapply it.

## Remaining independent release gates

- Owner-to-Worker-Admin identity binding remains NOT PROVEN; the latest read-only query found an enabled operator row but no matching GitHub OAuth identity row for owner login `Mamoussa1966`.
- HIBP leaked-password protection is unavailable under the current Supabase Free plan.
- Auth signup and CAPTCHA residuals remain.
- Independent review/governance is not satisfied by owner-only approval.
- Cloudflare account plan/billing, Billable Usage, Workers AI usage, Observability and Log Explorer remain PARTIAL/UNVERIFIED.

This is an isolated source-reconciliation PR. It is not a Public Beta approval and is not authorized for automatic merge/deployment.
