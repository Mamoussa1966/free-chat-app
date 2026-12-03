# AI Council — G2 CAPTCHA / HIBP remediation (2026-12-03)

## Status

**G2 remains OPEN / IMPLEMENTED-UNVERIFIED. Public Beta remains NO-GO.**

This branch contains an application-side Turnstile integration proposal and deterministic tests. It has not been merged or deployed. Production Supabase Auth settings, Streamlit Secrets, Cloudflare account settings, and user sessions have not been changed by this work.

## Verified pre-existing password screening

Production source already contains a fail-closed Have I Been Pwned (HIBP) range check in `supabase_auth.py`.

- Signup checks the proposed password before calling Supabase Auth.
- Password recovery completion checks the new password before the authenticated update request.
- Only the first five SHA-1 characters are sent to HIBP (k-anonymity); the full digest and password are not transmitted.
- The response is checked for complete, unique, well-formed padded records; malformed, incomplete, or failed responses reject the password change.
- This is application-side screening. It is not equivalent to Supabase's native Auth leaked-password protection and can be bypassed by callers that access the hosted Auth endpoint outside the application.

Supabase documents native leaked-password protection as a Pro-and-above feature. The project must remain on its existing Free plan; no upgrade or billing action is recommended or authorized. This native limitation must remain a recorded residual until a $0 native or hosted-plan capability exists.

## Proposed Turnstile integration

The proposed application changes:

1. Add a single Streamlit Components v2 Turnstile widget using Cloudflare's official explicit-rendering script.
2. Read only the public Sitekey from `SUPABASE_AUTH_CAPTCHA_SITE_KEY`.
3. Keep the one-use challenge token in transient Streamlit component state; never store it in localStorage, the encrypted session envelope, query strings, logs, or repository files.
4. Pass the token to Supabase Auth using `gotrue_meta_security.captcha_token` for:
   - email/password sign-in;
   - sign-up;
   - password-recovery request.
5. Fail closed at the application UI when a Sitekey is configured but the component cannot load, the challenge fails, or no valid current-generation token exists.
6. Invalidate the token after every attempted Auth request. A later submission requires a newly completed challenge.
7. Validate token length and reject whitespace/control characters before the Auth request.

The Cloudflare Turnstile Secret key is not read by this app. It must be entered only in the Supabase Auth CAPTCHA provider configuration so Supabase Auth can validate tokens server-side. Never put it in Streamlit Secrets, GitHub, repository files, logs, or chat.

## Files changed on the isolated branch

- `supabase_auth.py`: optional CAPTCHA token support in signup, password sign-in and recovery; strict token metadata validation.
- `supabase_streamlit_auth.py`: transient Turnstile component, token lifecycle, UI gating and per-attempt invalidation.
- `tests/test_supabase_captcha.py`: deterministic Auth request contract tests with fake transports.
- `tests/test_supabase_streamlit_auth_captcha.py`: component and token-generation contract tests.

Tests use fake tokens and fake transports only. They do not contact Cloudflare, Supabase Auth, HIBP or any model provider and do not create accounts or send emails.

## Required controlled rollout and acceptance

This proposal is not accepted as a gate closure until all of the following are proven:

1. Confirm Cloudflare Turnstile's zero-cost availability in the account and create a Managed widget restricted to the actual Streamlit production hostname. Record only the public Sitekey and widget identifier in GitHub evidence; do not expose the Secret key.
2. In the isolated Supabase test project, configure Auth CAPTCHA with the Turnstile Secret key and verify that Auth rejects a missing/invalid CAPTCHA token and accepts a valid token.
3. Place the public Sitekey in the test app's configuration and validate the real browser flow for signup, password sign-in and password-recovery request. No production user account or production Auth policy is used for these tests.
4. Run exact-commit CI and browser acceptance against the isolated test project. Verify CAPTCHA token invalidation after each request, expiration handling, and fail-closed behavior when Turnstile cannot load.
5. Only after test acceptance, prepare a separate production change plan. The production Supabase Auth CAPTCHA toggle and Secret key remain untouched until a separately approved production configuration window; after approval, configure Supabase and Streamlit together and verify real production sign-in before closure.
6. Keep native HIBP as an explicit Supabase Free-plan residual; do not describe the application-side Pwned Passwords check as platform-native HIBP.

## Non-actions and cost boundary

- No Production Auth setting was read or changed by this branch.
- No Streamlit production Secret was read or changed.
- No Cloudflare Widget was created or modified in this commit.
- No paid plan, paid API, billing change, inference request, Local Engine, or fallback was used.
- No Production code deployed; no PR merged.
- Do not declare G2 CLOSED until the real hosted Auth verification above passes and the residual HIBP disposition is accepted in the authoritative Baseline.

## Governing release decision

G4 remains CLOSED / PASS as documented in the authoritative Baseline. G9 remains OPEN / PARTIAL. G2 remains OPEN / IMPLEMENTED-UNVERIFIED. Therefore **PUBLIC BETA remains NO-GO / BLOCKED**.
