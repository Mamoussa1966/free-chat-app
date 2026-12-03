# AI Council — G2 Turnstile implementation progress (2026-12-03)

## Decision and current state

**G2 = OPEN / IMPLEMENTED-UNVERIFIED. Public Beta = NO-GO / BLOCKED.**

The isolated application implementation is proposed in Draft PR #149. Exact-head CI and existing Auth/browser regression workflows pass, but there is no real Turnstile token verification through the hosted Supabase Auth service yet. No Production Auth CAPTCHA setting, Production Streamlit Secret, Cloudflare widget, Production deployment, or PR merge was changed/performed.

## Governing refs re-read for this checkpoint

- Evidence-only branch: `evidence/acceptance/20261202-1a9af6d-live-gate-review`.
- Previous Baseline commit read: `2eb8de91a8b08e47b6594d504d6c995095fc4398` (the preceding Engineering Issue #79 record).
- Previous newest Issue #79 comment read: [#7378811152](https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-7378811152).
- Production branch `gitops-v0.4-final`: `84ffb37c803b61ae571e361848de3a83caf3a78d`, unchanged through this isolated work.
- Draft PR: [#149](https://github.com/Mamoussa1966/free-chat-app/pull/149).
- Feature branch: `security/g2-turnstile-captcha`.
- Latest verified feature head: `0205477903c1aaa6057493c8c155032b650519be`.

## Implementation in PR #149

The proposal modifies only the Auth client/UI, tests and this evidence note:

- `supabase_auth.py`: adds optional `captcha_token` arguments to email/password sign-up, password sign-in and password-recovery request. The client forwards the one-use token in Supabase GoTrue's `gotrue_meta_security.captcha_token` request metadata. Tokens with surrounding whitespace, control characters or length above the bound are rejected before any Auth network request.
- `supabase_streamlit_auth.py`: adds a Streamlit Components v2 Cloudflare Turnstile widget using the official explicit-rendering script. Only the public Sitekey is read from `SUPABASE_AUTH_CAPTCHA_SITE_KEY`. The token is kept in transient component state and is not written to localStorage, the encrypted session envelope, URL, log or repo. Token generation is checked, and each attempted Auth request invalidates the token so a fresh one-use challenge is required. Configured CAPTCHA fails closed on widget/config/load/token errors.
- `tests/test_supabase_captcha.py`: request payload, token validation and optional-compatibility tests with fake Auth transport.
- `tests/test_supabase_streamlit_auth_captcha.py`: component state, generation invalidation, fail-closed configuration and no-persistent-browser-storage assertions.
- `docs/AI_COUNCIL_G2_TURNSTILE_CLOSURE_2026-12-03.md`: controlled rollout and acceptance criteria.

The component is deliberately not wired to Production settings until the hosted Auth validator and a real browser flow are proven in the isolated test project.

## Exact-head CI and acceptance evidence

All references below belong to the same exact feature head `0205477903c1aaa6057493c8c155032b650519be`:

- [AI Council CI / regression and release package #47109127978](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47109127978): **SUCCESS**, full suite **1,187 passed / 3 skipped**, release candidate ZIP validation passed.
- [Supabase Auth sessions, refresh and PostgREST RLS #47109136978](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47109136978): **SUCCESS**, against the isolated, pinned test project. This run does not configure or validate Turnstile CAPTCHA.
- [Mobile/Auth browser acceptance #47109136752](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47109136752): **SUCCESS** for the existing email/password login, encrypted session restore, account switching, and real Council phone viewport. This run did not solve a Turnstile challenge or validate the Supabase server-side CAPTCHA secret.
- PR #149 has no submitted reviews or inline review threads at this checkpoint. It remains Draft/open/unmerged.

Two early checks failed and were corrected before the successful exact-head run:
1. The first import check showed that Streamlit v2 interprets the CSS argument as file-backed assets requiring `pyproject.toml` asset_dir. The component was corrected to use inline HTML styling.
2. The next full suite found one incorrect test double: it returned the current component generation while the test expected an old generation. The test now simulates a genuinely stale generation. The corrected exact-head full suite passed.

## HIBP plan limitation and residual

Production already has an application-side HIBP range check on signup and password recovery password update:

- SHA-1 is computed locally; only the first five hex characters are sent to the HIBP range endpoint (k-anonymity).
- The complete padded response is validated; malformed, incomplete, duplicate or failed responses fail closed.
- This does not equal Supabase's native hosted Auth breached-password protection. A client outside the app can call hosted Auth directly, bypassing the app-side pre-check.
- Supabase's native leaked-password protection is documented as Pro+; the project must remain Free under the $0 policy.
- Supabase's Password Verification Attempt Hook is available only on Teams/Enterprise, not Free, so it is not a no-cost route to enforce the app's HIBP screening on every hosted Auth password verification.

Do not claim the HIBP part of G2 is fully closed, and do not upgrade the plan.

## Required remaining test-project acceptance

1. Complete the owner-authorized Cloudflare account browser sign-in handoff and verify that the account shows the Free Turnstile entitlement.
2. Create a Free Turnstile widget restricted to the exact isolated-test hostname(s) first. Record only widget ID and public Sitekey in the evidence record; never persist the Secret.
3. Configure the Secret directly in the isolated Supabase test project's Authentication → CAPTCHA settings. Do not put it in GitHub, Streamlit Secrets, PR, repo file, CI output or chat.
4. Supply only the public Sitekey to the isolated app config.
5. Prove using the actual hosted test project's Auth endpoints:
   - missing token is denied;
   - invalid/expired/replayed token is denied;
   - a valid freshly solved Turnstile challenge is accepted;
   - these outcomes are separately demonstrated for password sign-in, signup and password-recovery request.
6. Confirm the UI clears the token after attempted requests and requires a new challenge.
7. Only after the isolated test passes, produce a separate Production configuration plan and get the specific production change approval. Keep Production Auth CAPTCHA disabled and Production Streamlit secrets untouched until that step is explicitly authorized and coordinated.

## Global release state and non-actions

- G4 = CLOSED / PASS as recorded in the authoritative Baseline.
- G2 = OPEN / IMPLEMENTED-UNVERIFIED.
- G9 = OPEN / PARTIAL (Cloudflare plan/billing, Workers AI use, Observability/Log Explorer and complete live traffic remain unverified).
- **PUBLIC BETA = NO-GO / BLOCKED.**
- PR #149 is Draft/unmerged. No production source/settings, Supabase Auth, Streamlit Secrets, Cloudflare widget, Worker, billing, permission or migration was changed. No deployment, inference, paid API or credit was used.
- Keep all $0, no-secrets, no-unauthorized-production-mutation and no-unapproved-merge rules in force.


## OWNER-REPORTED CLOUDFLARE WIDGET CREATION — 2026-12-03

The owner reported that the Cloudflare Turnstile Spin dashboard completed setup and displayed the success state **“Turnstile is ready”** with the Site key section. This records the owner's report of widget creation only; no Sitekey value or Secret was supplied to chat or written to this repository.

- Intended application hostname supplied during the guided setup: `free-chat-app-qmqyxzh2oe2n3qwcvqvpdh.streamlit.app`. The actual widget domain allowlist, widget identifier/name, mode, and account-side configuration have not yet been independently re-read from the Cloudflare dashboard; keep these details **UNVERIFIED** until inspected.
- The Supabase connector independently lists the isolated test project `ai-council-storage-test`, ref `pidcepvwsezdrlhxqksg`, as `ACTIVE_HEALTHY`. Production remains the separate project `ai-council-storage-prod`, ref `wzhsilufajemyqtednie`.
- The Turnstile Secret has not been configured in the isolated test project's Supabase Auth CAPTCHA settings. The public Sitekey has not yet been placed in an isolated test Streamlit app configuration. No real hosted Auth CAPTCHA request has been exercised.
- The Secret must be entered directly in the test project's Supabase Auth CAPTCHA provider setting; never paste it into chat, GitHub, source files, Streamlit Secrets, CI logs, or this evidence ledger. The public Sitekey may be configured as `SUPABASE_AUTH_CAPTCHA_SITE_KEY` only in an isolated test app.
- PR #149 remains Draft/open/unmerged at `0205477903c1aaa6057493c8c155032b650519be`; the exact-head CI runs remain regression evidence only and are not hosted CAPTCHA acceptance.

**Disposition remains unchanged:** G2 = OPEN / IMPLEMENTED-UNVERIFIED; G4 = CLOSED / PASS; G9 = OPEN / PARTIAL; PUBLIC BETA = NO-GO / BLOCKED. Production HEAD remains `84ffb37c803b61ae571e361848de3a83caf3a78d`. No Production Auth setting, Production Streamlit Secret, Worker, deployment, billing, permission, or provider setting was changed.


## OWNER-REPORTED SUPABASE TEST CAPTCHA CONFIGURATION — 2026-12-03

The owner reports completing the Supabase Dashboard setup in the isolated project `ai-council-storage-test` (`pidcepvwsezdrlhxqksg`): on Authentication → Attack Protection → Bot and Abuse Protection, selected **Turnstile by Cloudflare**, entered the Cloudflare Secret in the provider's Captcha secret field, enabled **Enable Captcha protection**, and saved the settings. No Secret was supplied to chat or written to GitHub.

- The Supabase connector independently confirms the test project remains `ACTIVE_HEALTHY`; it does not expose the project's current Auth CAPTCHA setting for independent readback. Therefore the new Auth CAPTCHA configuration is **OWNER-REPORTED / NOT INDEPENDENTLY VERIFIED**.
- The separate Production project `ai-council-storage-prod` (`wzhsilufajemyqtednie`) must remain untouched. No production setting change is authorized by this checkpoint.
- The public Sitekey has not been configured in an isolated Streamlit test deployment. Do **not** put the test Sitekey in the currently deployed production Streamlit app's Secrets: the application's existing Production Supabase Auth configuration would not match the test project's CAPTCHA Secret and could interrupt real user authentication.
- The hostname supplied during initial widget creation was `free-chat-app-qmqyxzh2oe2n3qwcvqvpdh.streamlit.app`, the currently identified application hostname. A separate isolated test deployment/hostname is required before end-to-end testing; after its hostname is known, verify/add only that test hostname to a dedicated test widget (or deliberately managed test-only widget configuration). Do not use the live Production app as the test frontend.
- The next acceptance step is to establish an isolated Streamlit test app on PR #149's feature branch, configure only the public Sitekey in that app's own Streamlit Secrets as `SUPABASE_AUTH_CAPTCHA_SITE_KEY`, then test missing/invalid/replayed-token rejection and valid-token acceptance against the isolated test Supabase Auth project.

**Disposition:** G2 remains OPEN / IMPLEMENTED-UNVERIFIED. The report of dashboard saving is not yet proof of actual hosted CAPTCHA verification. G4 remains CLOSED / PASS; G9 remains OPEN / PARTIAL; PUBLIC BETA remains NO-GO / BLOCKED. Production HEAD remains `84ffb37c803b61ae571e361848de3a83caf3a78d`; no production configuration, code, deployment, secret or billing change occurred.


## TEST DEPLOYMENT ENTRYPOINT CORRECTION — 2026-12-03

For the proposed isolated Streamlit Community Cloud test app on branch `security/g2-turnstile-captcha`, the correct **Main file path is `app.py`**, not `main.py`. GitHub source was checked: `app.py` is the Streamlit entrypoint and calls `main.run_app()`; `main.py` contains the application implementation imported by that entrypoint. No app has been deployed yet.


## STREAMLIT TEST APP SUBDOMAIN VALIDATION — 2026-12-03

The owner encountered Streamlit Community Cloud validation error: **“Custom subdomains can't include the term 'auth'. Please provide an alternative subdomain.”** The earlier suggested value `free-chat-app-g2-auth-test` is invalid and must not be used. Use the following replacement candidate, which omits the reserved term:

- Preferred candidate: `free-chat-app-g2-check`.
- This is a candidate only; Streamlit must confirm that it is available. If already taken, use `ai-council-g2-check-2026`.
- This is only the isolated test app hostname; it does not change the repository, Production deployment, or the existing Cloudflare widget allowlist. After Streamlit confirms the final hostname, add/verify that exact hostname in the dedicated test Turnstile widget before testing.


## ISOLATED STREAMLIT TEST DEPLOYMENT OBSERVED — 2026-12-03

The owner supplied the first loaded-app screen from Streamlit Community Cloud. It shows:

- App URL: `https://free-chat-app-9nu2lshqohmun5cuxenr2c.streamlit.app`.
- Runtime checkout/source SHA: `0205477903c1aaa6057493c8c155032b650519be`, which exactly matches PR #149 feature head `security/g2-turnstile-captcha`; it does not match Production `gitops-v0.4-final` HEAD `84ffb37c803b61ae571e361848de3a83caf3a78d`.
- This proves a page loaded from the isolated feature-code revision, but it does not yet prove the app is private, that test-project Auth secrets are present, or that any CAPTCHA token is being verified. No Secret or Sitekey has been added to the Streamlit app at this checkpoint.
- The actual deployed hostname above differs from the earlier suggested App URL candidate `free-chat-app-muqmadyiwvvjmimsuou6ca`; treat the URL observed in the loaded-app screen as the current actual hostname pending the Streamlit workspace settings readback.
- The Turnstile widget was initially created with the Production app hostname `free-chat-app-qmqyxzh2oe2n3qwcvqvpdh.streamlit.app`, not this test hostname. Before loading the challenge on the test app, verify/add `free-chat-app-9nu2lshqohmun5cuxenr2c.streamlit.app` in the widget's allowed domains, or use a dedicated test widget and update the test-project Secret to match it. Do not add the test Sitekey to Production.
- Security prerequisite: the repository is public, so Community Cloud defaults this app to public unless sharing is changed. Before adding any app settings or secrets, set the app's Sharing privacy to **Only specific people can view this app** and verify the private state. Streamlit currently documents one private app at a time; if the workspace limit prevents this, stop and do not enter secrets.
- Next immediate step: from this app, open **Manage app → Settings → Sharing** (or workspace app menu → Settings → Sharing), choose **Only specific people can view this app**, save, and verify. No application Secret is to be entered until privacy is confirmed.

No production settings, app, deployment, secrets, Worker, database, billing or permissions were changed by this observation. **G2 remains OPEN / IMPLEMENTED-UNVERIFIED; G4 CLOSED / PASS; G9 OPEN / PARTIAL; Public Beta NO-GO.**


## OWNER-REPORTED STREAMLIT SHARING STEP COMPLETED — 2026-12-03

The owner reports that the requested Streamlit app Sharing step was completed successfully. No screenshot or read-only workspace state showing the selected access mode was supplied with this report. Therefore record the action as **OWNER-REPORTED / PRIVATE STATE NOT YET VERIFIED**; do not infer that `Only specific people can view this app` is actually selected or that the deployed app is inaccessible to the public.

- Before adding any Sitekey or other secret to this app, obtain a screenshot or equivalent visible readback showing `Only specific people can view this app` enabled/saved for `free-chat-app-9nu2lshqohmun5cuxenr2c.streamlit.app`.
- If the workspace is already at its one-private-app limit, leave this app without secrets and do not make the Production app public or private to work around it.
- No secrets were entered or requested in this checkpoint. No Production settings, Streamlit app, Cloudflare widget, Supabase Production settings, worker, deployment, billing or permissions were changed.

**G2 remains OPEN / IMPLEMENTED-UNVERIFIED; G4 CLOSED / PASS; G9 OPEN / PARTIAL; PUBLIC BETA NO-GO.**


## G2 ISOLATED STREAMLIT TEST APP — PRIVATE SHARING SAVED (OWNER-REPORTED, 2026-12-03)

The owner now confirms that the isolated Streamlit test app `free-chat-app-9nu2lshqohmun5cuxenr2c.streamlit.app` (repo branch `security/g2-turnstile-captcha`, entrypoint `app.py`) has the Sharing option **Only specific people can view this app** selected and that **Save changes** completed successfully. This supersedes the earlier pending-save report. Classification: **OWNER-REPORTED / SAVED / NOT INDEPENDENTLY VERIFIED**. At the owner's request, no further screenshots are requested to conserve the free usage quota; do not describe the privacy state as independently verified.

### Source-level test isolation findings (read-only review of PR #149 feature HEAD)
- `get_supabase_config()` reads only `SUPABASE_URL`, `SUPABASE_PUBLISHABLE_KEY`, and `SUPABASE_AUTH_ENABLED` from the test app's Streamlit Secrets/environment. It does not automatically bind to the Production Supabase project.
- The public Turnstile Sitekey is read from `SUPABASE_AUTH_CAPTCHA_SITE_KEY`. The widget Secret is not read by application code.
- **Recovery redirect hazard:** if `SUPABASE_AUTH_RECOVERY_REDIRECT_URL` is absent, the current feature code defaults to `https://free-chat-app-qmqyxzh2oe2n3qwcvqvpdh.streamlit.app/` (the existing app hostname), not the isolated test app. Before testing password recovery, explicitly set this variable to `https://free-chat-app-9nu2lshqohmun5cuxenr2c.streamlit.app/` in the isolated test app and add that exact URL to the isolated test Supabase project's Auth URL Configuration → Additional Redirect URLs. Do not alter Production URL configuration.
- The isolated Supabase project `ai-council-storage-test` / `pidcepvwsezdrlhxqksg` was independently read as `ACTIVE_HEALTHY`; its API URL and active public publishable key were read-only verified. No service-role or secret key is used or needed.
- The app's private Sharing state is owner-reported only; no app Sitekey has been entered yet and no live Auth/CAPTCHA request has been made.

### Safe next sequence
1. Verify/add the exact test hostname `free-chat-app-9nu2lshqohmun5cuxenr2c.streamlit.app` to the existing Turnstile widget's allowed hostnames; keep its Secret only in the test Supabase Auth CAPTCHA setting.
2. Configure only the isolated test app with the test project's URL, its publishable key, `SUPABASE_AUTH_ENABLED=true`, the public Sitekey, and the test-only recovery redirect URL above. Do not copy Production Secrets or provider credentials into this app.
3. Add the same test redirect URL to the isolated test project's Additional Redirect URLs before a recovery email test.
4. Test CAPTCHA denial/acceptance against the isolated test project only. No Production Auth/Streamlit/Cloudflare Worker/secret/permission/billing/deployment mutation is authorized by this checkpoint.

**Gate status unchanged:** G2 = OPEN / IMPLEMENTED-UNVERIFIED; G4 = CLOSED / PASS; G9 = OPEN / PARTIAL; PUBLIC BETA = NO-GO / BLOCKED. Production HEAD remains `84ffb37c803b61ae571e361848de3a83caf3a78d`. Strict $0 and no-secret-in-chat rules remain mandatory.


## OWNER ACCEPTANCE — HIBP FREE-PLAN RESIDUAL (2026-12-03)

The owner explicitly accepts the following bounded residual risk for the current strict-$0 deployment:

- Supabase native Auth leaked-password protection (HIBP integration) is unavailable on the current Free plan; no paid upgrade or billing change is authorized.
- Keep the existing application-side HIBP Pwned Passwords range check (k-anonymity) on signup and password-recovery password update.
- This application-side check is not equivalent to native hosted Auth protection and can be bypassed by clients calling Supabase Auth directly. This limitation remains disclosed in the security record and is accepted by the owner as a Free-plan residual.
- This acceptance does **not** waive CAPTCHA/Turnstile validation, does not accept missing/invalid/replayed-token handling, and does not declare the whole G2 gate closed.
- The acceptance does not authorize changing Production Auth, Production Streamlit Secrets, Cloudflare settings, billing, permissions, merging PR #149, or deploying any code.

Current G2 status: **PARTIAL — HIBP residual risk ACCEPTED; Turnstile implementation still requires hosted isolated-test proof.** Production remains unchanged at `84ffb37c803b61ae571e361848de3a83caf3a78d`.

### Exact-head CI revalidation after token-boundary hardening

- PR #149 feature head: `e7ff8f97aeab77cdcea46205aaf7501872fe45b7`.
- Exact-head GitHub Actions run [#47132032193](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47132032193): **SUCCESS**. The run verified the frozen HOTFIX164.30 identity contract, full regression/release candidate build, release ZIP and SHA-256 sidecar, and uploaded its artifact.
- Artifact [#15737521069](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47132032193) `HOTFIX164.30-automation-foundation-47132032193-1`, 1,073,038 bytes; SHA-256 `c05c60156b660f345ad869fa652b32da34c4f37454e8072b06a2907fca432fd3`.
- The hardening aligns app-side token bounds with Cloudflare's documented Turnstile token maximum: 2,048 characters; explicit boundary tests cover 2,048 acceptance and 2,049 rejection.
- PR #149 remains Draft/open/unmerged with no submitted reviews or inline review threads. CI success is not hosted Turnstile acceptance.

Outstanding G2 acceptance remains:
1. Configure the isolated Streamlit test app with only the public Sitekey and test-project settings after the already owner-reported private Sharing save; do not request extra screenshots now.
2. Ensure the actual test hostname is permitted by the test Turnstile widget, and isolate the recovery redirect to the test app.
3. Prove real hosted Supabase Auth denial for missing/invalid/expired/replayed CAPTCHA tokens and acceptance for valid freshly solved tokens across password sign-in, signup and recovery request.
4. Keep Production untouched pending separate explicit approval.

**Disposition:** HIBP residual risk accepted by owner; CAPTCHA remains OPEN pending real isolated hosted verification; PR #149 stays Draft; G2 is not yet CLOSED; Public Beta remains NO-GO/BLOCKED.

---

## OWNER-AUTHORIZED PR #149 MERGE — POST-MERGE CI PASS (2026-12-03)

- The owner explicitly authorized merging PR #149 and the Production rollout. The owner has accepted the Supabase Free-plan native HIBP residual with the existing app-side HIBP k-anonymity checks retained.
- PR #149 is CLOSED / MERGED. Squash merge commit and current Production `gitops-v0.4-final` HEAD: `324a077c150fa56c06486942bd3be512442b30fb`.
- Post-merge workflows all SUCCESS on that exact SHA: AI Council CI #47133768842; HOTFIX164.15 #47133768821; HOTFIX164.16 #47133768883; HOTFIX164.17 #47133768815.
- The code is published to the configured Streamlit production branch, which triggers Community Cloud deployment. Runtime rollout remains UNVERIFIED: public app fetch failed, and direct HTTP resolution failed from the current verification environment. No fresh app runtime SHA/PID/procfs/bundle hash was captured.
- Current source reads public Sitekey only from `SUPABASE_AUTH_CAPTCHA_SITE_KEY`; the matching Cloudflare Secret belongs in Supabase Auth provider settings, not Streamlit.
- No no-cost connected write/read capability was available for Community Cloud app Secrets or Supabase hosted Auth CAPTCHA settings. Therefore Production Sitekey has not been saved/read back and Production Supabase Auth Turnstile Secret/toggle have not been changed/read back. They remain pending, not claimed PASS.
- Safe order: save and verify the public Sitekey in the Production app's existing Community Cloud Secrets; open the Production app and confirm the challenge renders on the Production hostname; only then enter the matching widget Secret directly into Production Supabase Auth → Authentication → Bot and Abuse Protection, choose Turnstile, enable CAPTCHA and Save; immediately validate an existing-account sign-in with a fresh challenge plus the signup/recovery request flows.
- Do not enable Production Auth CAPTCHA before the frontend Sitekey is configured: the app would be unable to submit the required token and users could be locked out.
- The existing Turnstile widget was originally reported as created for `free-chat-app-qmqyxzh2oe2n3qwcvqvpdh.streamlit.app`; hostname allowlist, widget identifier/mode and Sitekey/Secret pair were not independently read back.
- **G2 = PARTIAL / NOT CLOSED** (HIBP residual accepted; code merged and CI green; Production Auth/Secrets and live verification pending). **Public Beta = NO-GO / BLOCKED.** No paid tool/credit, secret pasted in chat, provider inference, billing/permission change, Worker/DB/Auth setting mutation or other PR merge occurred.

## OWNER-REPORTED PRODUCTION STREAMLIT + SUPABASE CAPTCHA SETTINGS SAVED — 2026-12-03

The owner confirms both previously requested Production dashboard tasks are complete and saved:

- Production Streamlit Community Cloud app: public `SUPABASE_AUTH_CAPTCHA_SITE_KEY` added to the existing app Secrets.
- Production Supabase project `wzhsilufajemyqtednie`: Cloudflare Turnstile selected under Authentication → Bot and Abuse Protection; the matching Turnstile Secret entered directly in Supabase; **Enable CAPTCHA protection** enabled; settings saved.

This confirmation is recorded as **OWNER-REPORTED / SAVED / NOT INDEPENDENTLY VERIFIED**. No raw Sitekey or Secret was sent to chat or committed. Read-only Supabase project metadata still reports `ACTIVE_HEALTHY`; the connected API cannot read the hosted Auth CAPTCHA provider/toggle. The Production Streamlit URL remained inaccessible from the current verification environment, so no live runtime SHA or proof of rendered widget was captured.

### Remaining G2 evidence (not yet complete)
1. Confirm that the Production app now renders the Turnstile challenge on the Auth form at `free-chat-app-qmqyxzh2oe2n3qwcvqvpdh.streamlit.app`.
2. Successfully sign in with an existing account after completing a fresh challenge.
3. Prove hosted Auth rejects missing/invalid/expired/replayed tokens and accepts valid fresh tokens for sign-in, signup and recovery request. Use isolated identities for controlled negative-path tests where possible.
4. Bind current Streamlit runtime identity to Production HEAD `324a077c150fa56c06486942bd3be512442b30fb`.

**Current disposition:** PR #149 MERGED; post-merge CI PASS; HIBP residual OWNER-ACCEPTED; both Production dashboard steps OWNER-REPORTED / SAVED; live runtime/widget/hosted Auth acceptance UNVERIFIED. **G2 = PARTIAL / NOT CLOSED. PUBLIC BETA = NO-GO / BLOCKED.**
