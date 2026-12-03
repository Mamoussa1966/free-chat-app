# G2 — isolated test-app Auth form is now visible (owner-supplied page text, 2026-12-03)

## Observation
The owner supplied the current visible text from the private isolated Streamlit test app. The page now shows:
- The normal Auth-entry heading and explanation.
- Sign-in and signup tabs.
- Email/password fields and the password-recovery request field.
- The message "جارٍ تحميل التحقق الأمني…" / Turnstile challenge loading.
- The prompt to complete Cloudflare Turnstile before sign-in, signup or recovery.

This is a clear positive change from the prior observation where the normal Council UI loaded without the Auth form. The latest display is consistent with `SUPABASE_AUTH_ENABLED`, the test `SUPABASE_URL` and the test `SUPABASE_PUBLISHABLE_KEY` now being present and read by the app. This is an inference from the app behavior; the Streamlit Secrets themselves were not independently read.

## CAPTCHA state
The page text still says Turnstile is loading and does not include a confirmed challenge-completed message or a hosted Auth result. Therefore this observation proves the Auth/CAPTCHA UI path is entered, but **does not yet prove the Cloudflare challenge has rendered successfully, nor that Supabase Auth accepts a fresh valid token**.

Do not enter credentials or submit sign-in/signup/recovery while the widget remains at "loading". Wait for the real challenge to appear. If it remains loading after a normal page refresh, capture only the sanitized status text and stop; no token or secret is needed.

## Session encryption warning
The page also shows the app warning that `SUPABASE_SESSION_ENCRYPTION_KEY` is not configured. The application explicitly says current-session sign-in remains available. This key governs encrypted browser-session persistence/restoration across new connections; it is separate from Turnstile and is not a prerequisite for the G2 CAPTCHA acceptance test. Do not generate or change this secret as part of the present G2 step.

## Non-actions and disposition
No credential was entered, no CAPTCHA token was obtained or submitted, no Auth request was issued, no signup or recovery email was triggered, no Production setting/secret changed, no deploy/CI rerun/paid action occurred.

**G2 remains PARTIAL / OPEN.** The app has advanced from a missing Auth gate to a visible Auth form with Turnstile loading. Next gate: confirm the actual Turnstile challenge appears; then perform controlled real hosted acceptance/negative-path tests in the isolated project. After those pass, perform one normal Production password sign-in with a fresh challenge. HIBP native Free-plan limitation remains owner-accepted. G7/G8 remain ACCEPTED / PASS and frozen closed; G9 remains OPEN / PARTIAL; Public Beta remains NO-GO / BLOCKED.
