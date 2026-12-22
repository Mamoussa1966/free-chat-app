# G2 — sanitized Turnstile client diagnostics (2026-12-03)

## Purpose

This isolated draft adds diagnostic visibility to the existing fail-closed Turnstile component. The test app currently displays the same generic initialization error for several distinct causes. The change preserves the authentication block and exposes only a short diagnostic category or Cloudflare's numeric client error code.

## Scope

- Preserve the existing public Sitekey lookup, transient token handling, single-use token rotation, and Supabase Auth request behavior.
- Distinguish a missing component root, invalid public Sitekey formatting, component mount failure, Cloudflare script load failure, unavailable Turnstile API, and widget render failure.
- Accept Cloudflare's documented error-callback(errorCode) argument, keep only a numeric 3–8 digit code, and show a short Arabic explanation for known codes.
- Do not print errors, token values, Sitekeys, Secrets, email addresses, or credentials to logs or the UI.
- Normalize frontend status values against an allowlist before displaying diagnostic text.
- Keep every failure fail-closed: no current token means no sign-in, sign-up, or recovery Auth request.

## Targeted code/test changes

- supabase_streamlit_auth.py: sanitized diagnostics, Arabic explanations, and distinct script/API/render/client error states.
- tests/test_supabase_streamlit_auth_captcha.py: status normalization, code-to-guidance, and no-token/no-secret regression coverage.

Cloudflare's documented examples include 110100 (invalid Sitekey), 110110 (Sitekey not found), 110200 (current hostname not authorized), and 200500 (Turnstile iframe could not load).

References:
- https://developers.cloudflare.com/turnstile/troubleshooting/client-side-errors/
- https://developers.cloudflare.com/turnstile/troubleshooting/client-side-errors/error-codes/
- https://docs.streamlit.io/develop/concepts/custom-components/components-v2/register

## Verification and release boundary

- Based on Production HEAD 324a077c150fa56c06486942bd3be512442b30fb.
- Draft PR only. Not merged, not deployed, and not connected to the test app automatically.
- No Streamlit settings, secrets, Cloudflare widgets, Supabase Auth settings, permissions, billing, or Production data were changed.
- No real CAPTCHA challenge or Auth request is claimed by these deterministic tests.
- Targeted tests and exact-head CI should run on this new draft commit; previously successful Production workflows are not being rerun manually.
- G2 remains OPEN until real hosted test-app challenge and Auth acceptance/negative-path evidence is obtained. Public Beta remains NO-GO.