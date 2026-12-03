# G2 — isolated test-app Auth gate observation (2026-12-03)

## Owner-provided runtime page
The owner supplied the complete visible text from the isolated Streamlit test app:
`https://free-chat-app-9nu2lshqohmun5cuxenr2c.streamlit.app/`.

The visible page rendered the normal AI Council conversation interface, with no visible Supabase sign-in/sign-up form, no Turnstile challenge/status message, and no authenticated-account caption or cloud logout control. The page reported runtime checkout commit:
`e7ff8f97aeab77cdcea46205aaf7501872fe45b7`,
source `git_rev_parse_HEAD`, process start `2026-12-03 20:38:13 AST / 17:38:13 UTC`, PID 294. This is an owner-supplied test-app observation, not an independent runtime fetch and not the Production branch SHA.

## Code-path explanation
Read-only GitHub source inspection at that runtime commit confirmed:
- `main.py` invokes `ensure_supabase_auth(st)` at app startup and returns before the council UI only when the Auth gate returns `False`.
- `supabase_streamlit_auth.py:get_supabase_config()` enables that gate only when `SUPABASE_AUTH_ENABLED` is one of `1/true/yes/on`; the `SUPABASE_URL` and `SUPABASE_PUBLISHABLE_KEY` must also be present.
- When Auth is enabled and no valid session exists, the source renders the Supabase login/signup/recovery page and calls `_render_auth_captcha()`; the Turnstile component reads `SUPABASE_AUTH_CAPTCHA_SITE_KEY`.
- When the flag is not enabled, `ensure_supabase_auth()` returns `None` and the normal council page loads without rendering the Auth gate or Turnstile. When an authenticated session is active, the sidebar shows the account and cloud logout control.

## Evidence interpretation / next check
The supplied page therefore strongly suggests (but does not independently prove) that the isolated app's `SUPABASE_AUTH_ENABLED` flag is absent/false, or that the app is not loading the expected Auth configuration. Because the visible page includes neither the login gate nor the authenticated-account/logout indicator, do not attribute this observation to a successful Auth login.

The owner-reported setup already completed—test hostname allowlisted, matching widget keys, public Sitekey saved, test Supabase Auth Secret/provider and CAPTCHA toggle saved, and private app sharing—must not be repeated.

Next targeted action is a read-only check by the owner in the isolated test app's Streamlit Secrets page for the exact flag:
`SUPABASE_AUTH_ENABLED = "true"`.
Also confirm the existing `SUPABASE_URL` and `SUPABASE_PUBLISHABLE_KEY` values point to test project `pidcepvwsezdrlhxqksg`; do not paste either value or any secret into chat. Preserve existing secrets. Do not modify Production. The test recovery redirect must remain the exact isolated test hostname as previously recorded.

After the test-only Auth gate is correctly configured, reload the test app. Expected acceptance entry point is the login page with a live Turnstile challenge. No Auth requests, account creation, recovery email or password sign-in were performed as part of this observation.

## Disposition
**G2 remains PARTIAL / OPEN.** This observation identifies a likely test-app configuration gate before live CAPTCHA testing; it does not close hosted CAPTCHA acceptance. HIBP's native Free-plan limitation remains owner-accepted as a bounded residual. G7/G8 remain ACCEPTED / PASS and frozen closed. G9 remains open. No Production configuration/source/secret change, no CI rerun, no paid action and no provider API call occurred.
