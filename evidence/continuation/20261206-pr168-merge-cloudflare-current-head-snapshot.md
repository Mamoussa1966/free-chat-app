# PR #168 merge and first current-Production Cloudflare account snapshot

Date: 2026-12-06
Repository: Mamoussa1966/free-chat-app
Production branch: `gitops-v0.4-final`

## Merge / production result

- PR: https://github.com/Mamoussa1966/free-chat-app/pull/168
- PR #168 merged successfully at 2026-12-06T14:58:58Z.
- Squash merge commit / resulting Production HEAD: `09b627b28654d9fa4dc53be747535afb5d0bebcc`.
- Expected PR head at merge: `74473b6651fae0f61a9539eef6fdb963310b38eb`.
- Production branch was verified at the resulting merge SHA.
- The PR adds a read-only evidence workflow and sanitized reporting code; it does not change Cloudflare Worker source. No Cloudflare Worker deployment was performed or required by this PR. The Worker deployment timestamp returned by the report is 2026-12-06T14:03:57.94697Z, before this merge. Streamlit live runtime fingerprint still requires a runtime attestation from the running app.

## Root cause and implemented fix

The earlier Production Status Report only checked GitHub/CI state and did not query Cloudflare. The dedicated controlled-account acceptance workflow already had read-only Cloudflare access but did not trigger on Production pushes, so Cloudflare snapshots stayed attached to older source SHA `56d17132a15305ed9a6af592c0e5d23458f162fb`.

A second defect compared the serving Worker build with the entire app HEAD, even when newer commits only changed Streamlit/UI. The PR separates the whole-app Production SHA from the latest commit touching `cloudflare/ai-council-cloudflare-canary`, and checks the active serving Worker against the Worker-source SHA.

The PR also:
- Replaces legacy Billable Usage v1 GET with Cloudflare Billable Usage v2 read-only POST queries: `Metric=usage` with DAILY granularity over 30 UTC days, and `Metric=cost` without granularity to preserve native currency breakdowns.
- Extends Workers AI adaptive Analytics to a 31-calendar-day range, explicitly an estimate rather than a billing meter.
- Adds privacy-preserving aggregate projection and fail-closed handling for empty, malformed, missing or error responses.
- Runs on Production push only for the repository owner actor and the live Production ref, using existing `acceptance-readonly` GitHub Environment.

## Exact Production verification

Controlled Account Acceptance:
- Workflow run: https://github.com/Mamoussa1966/free-chat-app/actions/runs/47664067495
- Run ID: `47664067495`; status SUCCESS.
- Artifact ID: `15992878670`; name `AI-COUNCIL-CONTROLLED-ACCOUNT-ACCEPTANCE-47664067495-1`.
- Artifact SHA-256: `ae6dbb91d291e30f181ec190c82b5b481cc0818e20eef951add94cdd442d64fb`.
- Report source SHA: `09b627b28654d9fa4dc53be747535afb5d0bebcc`.
- Report generated: `2026-12-06T14:59:06.972941Z`.
- Overall result: `PARTIAL_UNVERIFIED`, despite the read-only workflow job itself completing successfully.

Production CI:
- AI Council CI run `47664067437`: SUCCESS, 1,229 passed / 3 skipped.
- HOTFIX164.15 Regression and Final Closure Gate run `47664067414`: SUCCESS; full tests 1,229 passed / 3 skipped; publish-after-final-closure job SKIPPED by its explicit gate.
- Controlled Account Acceptance job completed SUCCESS and uploaded the sanitized report artifact.

## First current-head Cloudflare findings

Positive read-only results:
- Worker deployments endpoint HTTP 200; latest deployment metadata returned.
- Worker health HTTP 200; `ok`, service identity and release identity matched.
- Worker settings HTTP 200; execution usage model `standard` (this is not an account Free/Paid plan determination).
- Worker/script Observability settings were returned with PASS status.
- Worker Analytics HTTP 200; one adaptive row returned for the 24-hour window.
- Workers AI adaptive Analytics HTTP 200; one row, estimated 181.7674 neurons and 10 inference count over 2026-11-06 through 2026-12-06 (31 calendar days). This is an estimate, not billable cost.
- Subscription and billing-history endpoints returned HTTP 200 with zero records in the returned responses. These endpoints alone do not prove a Free plan or zero total charges.
- Billing credits endpoint returned HTTP 200 with `has_record=false`; this does not prove a Free plan or no charges.
- Spend policies endpoint returned HTTP 200; no policies returned. This does not prove zero usage/cost.

Remaining unverified / mismatch:
1. Billable Usage v2 `Metric=usage`: HTTP 403.
2. Billable Usage v2 `Metric=cost`: HTTP 403.
   - The endpoint requires Cloudflare account `Billing Read`.
   - Most likely next check: confirm that the existing `CLOUDFLARE_READONLY_API_TOKEN` has the account-level Billing Read scope. Do not expose the token or request Billing Edit. If scope is missing, the owner must update the existing token permissions and replace the stored secret through the normal secure GitHub Environment workflow. Do not do this in chat.
3. Billing profile: HTTP 404; remains UNVERIFIED.
4. Unpaid invoices: HTTP 404; remains UNVERIFIED.
5. Active Worker source mapping: `MISMATCH_ACTIVE_VERSION_NOT_BUILT_FROM_CURRENT_PRODUCTION_SHA`; active serving version count 1, mapped version count 0, serving traffic 100%. The report resolved latest Worker-source commit and build check to `56d17132a15305ed9a6af592c0e5d23458f162fb`, but the active serving version could not be tied to a successful exact-source official Workers Builds check. No Worker deploy/config/traffic mutation was attempted.
6. Streamlit runtime SHA/start-time attestation is still required from the live process.

## Interpretation

- A successful workflow means the read-only collection completed and produced a report; it does not mean every Cloudflare evidence field passed.
- HTTP 403/404 are not zero usage, zero cost, a Free plan, or no unpaid invoices.
- Empty subscription/billing history and absent spend policies are not a complete invoice or billable-usage proof.
- Workers AI Analytics is an estimate, not a billing meter.
- The Worker execution `usage_model=standard` is not an account plan label.
- G9 remains CLOSED — PASS WITH RECORDED RESIDUALS until the unresolved evidence is closed with exact-source evidence.
- Owner release decision `PUBLIC BETA — GO` remains unchanged.

## Cost and safety

- Cost: $0.
- No provider/inference calls.
- No Cloudflare Worker source/deployment/config/traffic change.
- No billing configuration change, secret/token rotation, permission change or write scope grant.
- No Production database/Auth/RLS or Supabase mutation.
- Only existing read-only credentials were used by the owner-gated acceptance workflow; no secret values were printed or stored.
- No claim of a Cloudflare Worker deploy or live Streamlit runtime match is made.

## Next controlled actions

1. Owner verifies the existing Cloudflare token has `Billing Read` and securely updates the existing GitHub Environment secret only if needed.
2. Resolve active Worker-version to official Cloudflare build attestation using Cloudflare's actual serving-version/build metadata; do not redeploy the Worker merely to silence a mismatch.
3. Read-only rerun on exact current Production SHA and inspect the new sanitized artifact.
4. Capture Streamlit runtime SHA/start-time attestation separately.
5. Update G9 residuals only after evidence is actually verified.
