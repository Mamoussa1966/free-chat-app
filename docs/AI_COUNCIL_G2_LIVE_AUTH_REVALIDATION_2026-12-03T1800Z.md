# AI Council — G2 live Auth revalidation (2026-12-03 18:00 UTC)

## Scope
Read-only continuation of G2 on 2026-12-03. This record documents the current blocker and must not be interpreted as a hosted CAPTCHA pass. No production, Auth, Streamlit, Cloudflare, secret, billing, permission, or deployment setting was changed.

## Supabase project health
Direct project metadata reads returned:
- Test `ai-council-storage-test` / `pidcepvwsezdrlhxqksg`: `ACTIVE_HEALTHY`, PostgreSQL 17.11.0.003.
- Production `ai-council-storage-prod` / `wzhsilufajemyqtednie`: `ACTIVE_HEALTHY`, PostgreSQL 17.11.0.003.

## Fresh log-window check
Read-only `count()` queries against the unified `logs` table returned zero rows in both adjacent windows:
- 2026-12-03T17:50:04Z–2026-12-03T17:58:30Z.
- 2026-12-03T17:58:30Z–2026-12-03T18:00:30Z.
Therefore no new test or Production Auth event was available from these windows. This is absence of new log rows, not CAPTCHA acceptance or rejection evidence.

## Static production-source review
Read-only review of `gitops-v0.4-final` confirms:
- `supabase_streamlit_auth.py` renders the Cloudflare Turnstile component using the public `SUPABASE_AUTH_CAPTCHA_SITE_KEY`, tracks an ephemeral token/generation and invalidates the token after an Auth attempt.
- `supabase_auth.py` sends `gotrue_meta_security.captcha_token` on password sign-in, signup and password-recovery request.
- The source review is not a live browser challenge and does not prove Supabase-hosted token acceptance.

## Existing merge/CI evidence — not rerun
The Production commit recorded by the latest authoritative G2 continuation is `324a077c150fa56c06486942bd3be512442b30fb`. The commit object exists and its message identifies the owner-authorized G2 Turnstile merge. The four post-merge push workflows remain completed SUCCESS:
- HOTFIX164.15: run 47133768821.
- AI Council CI: run 47133768842.
- HOTFIX164.16 Bridge Runtime Evidence Closure: run 47133768883.
- HOTFIX164.17 Per-Request Bridge Runtime Proof: run 47133768815.
No successful workflow or test was rerun. This continuation did not claim a fresh production branch-ref read beyond the exact SHA in the authoritative report.

## Owner-reported configuration — not independently read back
The owner-confirmed isolated test-app Turnstile allowlist, matching Sitekey/Secret pair, public Sitekey in the private Streamlit app, matching Secret/provider and enabled CAPTCHA in test Supabase Auth, and private app sharing state remain `OWNER-REPORTED / SAVED / NOT INDEPENDENTLY READ BACK`. Do not ask the owner to repeat setup.

## Exact remaining G2 acceptance gap
The latest host-bound evidence still shows no Auth events from the current private test hostname `free-chat-app-9nu2lshqohmun5cuxenr2c.streamlit.app`; prior test-project records belonged to the older pilot hostname and are not attributable to this app. Production's previously observed refresh-token/PKCE events do not prove a normal post-save password sign-in.

A real authenticated browser interaction is still required to:
1. Render Turnstile on the exact current private test hostname and prove hosted acceptance of a fresh valid token.
2. Prove the agreed isolated missing/invalid/expired/replayed-token negative cases on sign-in, signup and recovery request, without fabricated success, bypass, uncontrolled Auth activity or recovery email.
3. After isolated acceptance, complete one normal Production password sign-in with a fresh challenge and retain only sanitized time/result evidence.

The available connected Supabase tools can read project metadata and logs but cannot operate Streamlit Community Cloud Secrets, read back the hosted Auth CAPTCHA dashboard toggle/provider, or complete a real Turnstile challenge in the authenticated private app. The available authenticated browser automation path was excluded by the strict $0/no-paid-credit rule. No screenshot, password, token, Sitekey, Secret, user identifier, request body or email was accessed. No Auth request, signup, recovery email, Production mutation, workflow dispatch, deploy or paid action occurred.

## Disposition
**G2 = PARTIAL / OPEN.** The implementation and owner-reported setup are not substitutes for real hosted acceptance evidence. Native Supabase HIBP remains an owner-accepted bounded Free-plan residual, not equivalent to native HIBP. G7/G8 remain ACCEPTED / PASS and frozen closed. Only G2 and G9 remain open; Public Beta remains NO-GO / BLOCKED.
