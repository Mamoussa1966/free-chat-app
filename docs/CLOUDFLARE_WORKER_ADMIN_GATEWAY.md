# Cloudflare Worker Admin Gateway

## Status and environment boundary

Implementation history: originally reviewed on
`security/cloudflare-admin-authenticated-gateway-20261109`. That initial review
was test-project-only. The deployment and application status below was
re-verified read-only on 2026-12-01 and supersedes those original environment
statements.

- Worker deletion is intentionally not exposed. The design uses per-Worker
  `Individual Workers Editor` permissions for explicitly registered Workers;
  it does not provide account-wide Worker deletion.
- No automatic operator enrollment is performed. Production currently has one
  enabled operator row; its effective action set and identity-verification
  limitation are documented in the 2026-12-01 audit section below.
- `cloudflare_worker_admin_client.py` is wired to the Streamlit page
  `pages/10_Cloudflare_Worker_Admin.py`. The page provides authenticated
  overview, MFA, Worker registration, policy, version, deploy/rollback, and
  metadata panels. Source presence does not itself prove that the live
  Streamlit runtime is serving the current commit.
- Worker actions remain subject to both the operator allow-list and each
  Worker's separate registration/action policy. The database rejects delete.
- The 21 pgTAP assertions validate database authorization logic with controlled
  test claims. They do not constitute proof of a live request using a real
  user's Supabase Auth session.

## Request path

`Streamlit server` → `cloudflare_worker_admin_client.py` → authenticated
Supabase Edge Function `cloudflare-worker-admin` → public RPC
`cloudflare_worker_admin_dispatch` → private per-Worker administration
functions → Cloudflare API using the Vault token.

The Streamlit client sends only:
- the project's publishable (or legacy anon) key in `apikey`;
- the signed-in user's short-lived JWT in `Authorization: Bearer`;
- the operation name, a target Worker name, a bounded operation payload, and
  an optional exact confirmation phrase.

The Edge Function uses a publishable/legacy anon key only, validates that
the bearer key is a signed-in user's JWT by calling Supabase Auth, and forwards
the same user JWT to the SQL gateway. It never reads a Supabase secret/service
key or the Cloudflare API token.

It does not accept a Cloudflare token, Supabase secret key, service-role key,
arbitrary HTTP method, arbitrary Cloudflare API path, or raw SQL from the caller.

The Python adapter is implemented and unit-tested on this branch, but it has
not yet been wired into a visible Streamlit administration page or controls.
That UI integration remains a separate reviewable step; no new admin page is
currently active in the Production Streamlit application.

## Authentication and authorization

1. Supabase Edge Function configuration requires `verify_jwt = true`.
2. The Edge Function independently asks Supabase Auth to validate the caller's
   bearer token using `auth.getUser(accessToken)`.
3. The SQL dispatcher requires a non-anonymous `authenticated` user identity.
4. The user's UUID must appear in `private_cloudflare.worker_admin_operators`
   with `enabled = true`.
5. The requested action must appear in that user's `allowed_actions`.
6. Every operation except read-only `list` requires JWT assurance level
   `aal2` (MFA).
7. The dispatcher's operation switch accepts a fixed set of actions and calls
   only the corresponding private SQL function. It does not expose the
   internal HTTP helper.
8. The operator table is RLS + FORCE RLS protected and is accessible only to
   the database owner role. The dispatcher is a narrowly scoped
   `SECURITY DEFINER` function with a fixed search path; it does not grant
   clients access to the operator table or private Cloudflare schema.
9. Anonymous and service-role callers have no execute grant on the dispatcher.
   Authenticated users can execute only the dispatcher, not the private
   administration functions or tables.

## Operator enrollment — manual, separate approval

No operator is enrolled by default. Do not add a user until the application
owner explicitly approves the exact Auth user UUID and action list. Every
operator action update must also identify an existing approving Auth user UUID.

Obtain the UUID from a trusted, verified Supabase Auth `/user` response for
the intended signed-in account. Do not infer it from an email address or
unverified JWT payload.

For the initial safest read-only enrolment, the database owner may use this
template in the intended environment after approval:

```sql
insert into private_cloudflare.worker_admin_operators
    (user_id, enabled, allowed_actions, created_by)
values
    ('<VERIFIED_AUTH_USER_UUID>'::uuid,
     true,
     array['inspect']::text[],
     '<DATABASE_OWNER_AUDIT_USER_UUID>'::uuid);
```

This template is documentation only. It has not been run in Production or
Test by this change. Replace both UUID placeholders only after independently
verifying their identities. Do not add `deploy` or `set_policy`
merely to make setup convenient. The insert is recorded automatically in the
append-only Worker audit table with the creator UUID and allowed actions.

To change an operator's actions, use an audited UPDATE and identify the
approving owner in `updated_by`:

```sql
update private_cloudflare.worker_admin_operators
   set allowed_actions = array['inspect']::text[],
       enabled = true,
       updated_by = '<VERIFIED_DATABASE_OWNER_AUTH_USER_UUID>'::uuid,
       updated_at = now()
 where user_id = '<VERIFIED_AUTH_USER_UUID>'::uuid;
```

Operator rows cannot be hard-deleted. Disable an operator instead, so
enrollment and policy history remains auditable.

Worker enrollment is separate. A Worker must first exist in the Cloudflare
account, be registered in the per-Worker allow-list, and receive only the
minimum operation set it needs. Production deletion remains prohibited by the
existing lower-level Worker policy. Any production deployment/rollback still
requires the exact confirmation phrase enforced by the private function.

## Exact operation names

- `list`
- `register`
- `refresh_versions`
- `update_metadata`
- `upload_version`
- `deploy`
- `rollback`
- `set_policy`

The lower-level private functions remain the final enforcement layer for
resource scope, environment, release identity, allowed operation and exact
confirmation. A successful HTTP response alone is not treated as proof of a
successful Cloudflare operation; callers must inspect the structured result.

## Audit trail

The audit table is append-only. The dispatcher attaches actor UUID, request
UUID and interface context to inserted audit rows. Denied requests from
authenticated callers are recorded without storing bearer tokens, Cloudflare
credentials or Worker source code. Successful private operations also retain
their operation-specific audit metadata.

Operator enrollment remains a database-owner action. It must be performed as
a separately approved change and verified after execution.

## Production Cloudflare API token — proposed least privilege

Do not reuse the broad token currently held in the Test Vault. Create a
separate account-owned API token for Production after a Worker has been
selected.

Use a single narrowly scoped Workers permission policy on that token:

- **Individual Workers — Editor**: apply only to the explicitly selected
  existing Worker or Workers. This role covers reading the selected Worker,
  reading its versions, uploading a new version, deploying that version and
  editing Worker metadata. It does not permit creating or deleting Workers.

The List Workers and Get Worker APIs, List Worker Versions, Create Worker
Version, Create Deployment and Edit Worker endpoints all list
`Individual Workers Editor` as an accepted permission. This avoids granting
an account-wide Workers product role solely to discover or administer selected
Workers. The API list must be treated as inventory for the token's permitted
scope, not as authorization to operate on other Workers.

Do not grant product-level Workers Editor/Admin, Individual Workers Admin,
Workers Scripts Write as a broad account permission, or any Developer Platform
Admin role. Do not grant Billing, Account Settings, API Tokens, Secrets Store,
KV, R2, Workers AI, Tail, logs, DNS, Zone or User permissions.

Cloudflare's role guide says an Individual Worker Editor can update and deploy
existing Workers but cannot create or delete them. See:
- https://developers.cloudflare.com/workers/authorization/workers/
- https://developers.cloudflare.com/workers/authorization/
- https://developers.cloudflare.com/changelog/post/2026-09-15-granular-worker-permissions/
- https://developers.cloudflare.com/api/resources/workers/subresources/beta/subresources/workers/methods/list/
- https://developers.cloudflare.com/api/resources/workers/subresources/scripts/subresources/versions/methods/create/
- https://developers.cloudflare.com/api/resources/workers/subresources/scripts/subresources/deployments/methods/create/
- https://developers.cloudflare.com/api/go/resources/workers/subresources/beta/subresources/workers/methods/edit/

The current Cloudflare inventory is empty, so there is no existing
Worker to place in an Individual Workers Editor scope yet. The application
owner must first create or identify the intended Worker through the normal
Cloudflare Dashboard workflow. Then scope the token to that exact Worker.
Do not widen the token to a product-level role or Admin just to enable creation.

Set a short initial expiry (for example, 30 days). Use an IP restriction only
if the production runtime has a verified stable outbound IP range; do not
guess or invent ranges.

The token must not be saved in Streamlit Secrets or GitHub Secrets. The
intended server-side destination is the Production project's Vault secret
`cloudflare_account_api_token`, after a separate explicit approval. This
branch has not created or saved a Production token.

## Verification completed in the isolated test project

- Migration applied to `ai-council-storage-test`.
- pgTAP gateway authorization tests passed (21 assertions).
- No `anon` execute grant on the dispatcher.
- No `service_role` execute grant on the dispatcher.
- `authenticated` has access only to the public dispatcher; private schema
  remains unavailable to client roles.
- The operator table is empty. The Worker allow-list has no active
  entries; it retains one historical test tombstone marked disabled/deleted
  (the disposable safety-test Worker), with historical version and audit rows.
  No Worker is active or manageable through the test gateway.
- Edge Function deployed with `verify_jwt = true`.
- Calling the Edge Function without a JWT returns HTTP 401.
- Calling the Edge Function with a malformed JWT returns HTTP 401.
- The gateway's delete operation is rejected as unsupported; delete-policy
  registration is rejected before reaching the private Worker functions.
- No Cloudflare administrative write, deploy or delete was attempted as part
  of the gateway-authentication tests.

## Remaining release gates

- Review the branch and pass CI before merging.
- Supabase Security Advisor reports one intentional
  `authenticated_security_definer_function_executable` warning for the
  public dispatcher. The only granted caller role is `authenticated`; the
  function is owner-executed with a fixed search path, verifies `auth.uid()`,
  requires an explicit operator row/action, and exposes no private schema
  grants. This is a deliberate narrow RPC boundary rather than a broad
  service-role bypass.
- Verify the Edge Function's runtime behavior after deploy with an
  independently issued test-user JWT, while the operator allow-list remains
  empty; the expected result is a sanitized 403, not an administrative action.
- Do not enroll an operator, add a Production Cloudflare token, deploy the
  Production Edge Function, or run Worker operations until each is approved
  as a separate change.
- Before future Production activation, compare the existing Production
  migration/function definitions to this branch and prepare a written
  deployment/rollback plan. Do not reapply the base migration blindly.


## Current deployment and security verification — 2026-12-01

**Authoritative Git source:** production branch `gitops-v0.4-final`, HEAD
`20c0a34ebcead9503d53a93aa54b736aa8acfb3e`.

### Supabase Edge Function deployment

Read-only Supabase function metadata and deployed source inspection confirmed:

| Environment | Project | Status | Version | `verify_jwt` | Last updated (UTC) |
|---|---|---|---:|---|---|
| Production | `wzhsilufajemyqtednie` | ACTIVE | 2 | true | 2026-12-01 04:49:38 |
| Test | `pidcepvwsezdrlhxqksg` | ACTIVE | 3 | true | 2026-11-09 12:05:45 |

The deployed `index.ts` content in both projects matches the Git source
`supabase/functions/cloudflare-worker-admin/index.ts` byte-for-byte as returned
by the connected Supabase and GitHub read APIs. No function deployment,
configuration change, token read, or secret read was performed during this
audit. The production Edge Function being ACTIVE does not prove that any
Cloudflare Worker version is currently deployed or receiving traffic.

### Streamlit administration UI

The production Git source contains
`pages/10_Cloudflare_Worker_Admin.py`. It requires a verified Supabase Auth
session, uses a publishable/legacy anon API key with the signed-in user's JWT,
and includes MFA/AAL2 step-up before privileged actions. Its tabs cover
overview, MFA, Worker registration, policy, versions/deploy/rollback and
metadata. The live Streamlit runtime SHA remains **UNVERIFIED**, so this
source-level finding does not prove that the current hosted page is running.

### Production SQL gateway authorization

The read-only catalog review found:

- `public.cloudflare_worker_admin_dispatch(text,text,jsonb,text,uuid)` is
  owned by `postgres`, uses `SECURITY DEFINER`, and has a fixed
  `search_path = pg_catalog, auth, private_cloudflare`.
- Explicit execute ACL grants are limited to `authenticated`; `anon` and
  `service_role` cannot execute it. This is an authenticated-only RPC façade,
  not an anonymous endpoint.
- The function validates `auth.uid()`, the JWT role and anonymous claim,
  current Auth-user status (not deleted/banned), operator enrollment, the
  per-operator allowed action list, bounded payload and a fixed operation
  switch. All non-`list` actions require AAL2. Worker deletion is not
  supported.
- The authenticated role has no `USAGE` on `private_cloudflare` and no
  direct SELECT on the operator or audit tables. Private helper functions are
  `SECURITY INVOKER`, use a fixed search path and have no authenticated/anon
  EXECUTE grant.
- Read-only aggregate metadata found exactly one enabled production operator
  row. Its allowed action names are
  `inspect`, `register`, `refresh_versions`, `update_metadata`,
  `upload_version`, `deploy`, `rollback`, and `set_policy`; delete is
  absent. The operator UUID was deliberately not exported into this document.
- This audit did not independently verify that operator row's Auth identity
  against the repository owner or an approval record. Treat the full action
  set as a privileged operator assignment requiring separate owner-identity
  verification before relying on it. Do not silently revoke, modify, or
  re-enroll it as part of documentation work.

Supabase Security Advisor reports the expected
`authenticated_security_definer_function_executable` warning because signed-in
users can invoke this public RPC. The warning is not dismissed: it remains an
accepted-but-monitored warning only because the function is the intentional
privileged façade and performs the controls listed above. Reassess it if the
function body, ACL, search path, operator table, or AAL2 enforcement changes.
Do not suppress or remove the grant without a tested replacement design.

### Free-plan limitation and open gates

- The production Supabase organization is on the Free plan. Supabase's current
  password-security documentation states that HaveIBeenPwned leaked-password
  protection is available on Pro and above. It is disabled in this project;
  do not upgrade or create a paid dependency. Record this as a Free-plan
  limitation, not as a bypassable application toggle.
- No production Auth, RLS, DB, Edge Function, Cloudflare token, operator row,
  Worker registration, Worker deployment, or rollback was changed in this audit.
- Cloudflare account plan/billing and the active deployment/traffic state of
  `ai-council-cloudflare-canary` remain **UNVERIFIED**. A CI canary build or an
  ACTIVE Supabase Edge Function is not evidence of Worker traffic.
- Keep the strict $0-only policy. No API/provider test calls, Firecrawl,
  TinyFish, credit-consuming browser, paid plan, or secret disclosure.
