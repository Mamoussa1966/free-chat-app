# G2 — isolated test-app Supabase config values (2026-12-03)

## Read-only project metadata
The connected Supabase project tools were used to read the isolated test project's metadata and current publishable keys.

- Project label: `ai-council-storage-test`
- Project ref: `pidcepvwsezdrlhxqksg`
- Project URL: `https://pidcepvwsezdrlhxqksg.supabase.co`
- Status: `ACTIVE_HEALTHY`
- Publishable key inventory: one enabled modern key of type `publishable` (`sb_publishable_...`) and one enabled legacy `anon` key.
- The modern publishable key was selected for the app's `SUPABASE_PUBLISHABLE_KEY` setting. The exact key is intentionally not copied to this evidence note or the Git repository.

Production project `wzhsilufajemyqtednie` was read only for scope confirmation and remains separate. No Production URL/key/setting was used in these instructions.

## Source contract
At Production source `gitops-v0.4-final`, `supabase_streamlit_auth.py:get_supabase_config()` reads the exact names:
- `SUPABASE_URL`
- `SUPABASE_PUBLISHABLE_KEY`
- `SUPABASE_AUTH_ENABLED`

The app enables Auth only for `1/true/yes/on` and requires non-empty URL and publishable key. A message stating that Auth is enabled but URL or publishable key is missing means the enabled flag is already being read; at least one of the other two values is absent, empty, or saved under a different name.

## Required isolated test-app Secrets entries
The owner was provided the exact test-only URL and the selected modern publishable key to enter under the exact names above, with `SUPABASE_AUTH_ENABLED = "true"`. The publishable key is public by design; do not substitute a service-role/secret key or the Production project's key. Preserve all existing Streamlit Secrets and add/replace only those three test-project settings.

## Safety / disposition
No Streamlit Secrets were accessed or changed by the assistant. No hosted Auth request, account creation, password sign-in, recovery email, Production mutation, deploy, CI rerun, provider API call or paid action occurred. This is a configuration instruction backed by read-only project metadata, not proof the owner has saved the values or that CAPTCHA has passed.

G2 remains PARTIAL / OPEN until the test app renders the login/Turnstile form and real hosted acceptance/negative cases pass, followed by the already-required Production fresh-challenge password sign-in. Native HIBP Free-plan residual remains owner-accepted. G7/G8 remain ACCEPTED / PASS; G9 remains OPEN / PARTIAL; Public Beta remains NO-GO / BLOCKED.
