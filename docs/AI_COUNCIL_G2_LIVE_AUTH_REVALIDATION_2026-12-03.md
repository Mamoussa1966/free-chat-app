# AI Council — G2 live Auth revalidation (2026-12-03)

## Scope and guardrails

This is a read-only continuation focused only on G2. G7 and G8 remain owner-accepted closed gates; no G7/G8 verifier, runtime attestation, HOTFIX164.30 workflow, or previously successful CI was rerun. No Auth request was issued, no account was created, no recovery email was triggered, and no secrets were read or copied. No Production or test-project setting was changed. No paid service, TinyFish/Firecrawl browser run, wallet credit, API inference, or provider call was used.

Production gitops-v0.4-final identity is recorded in the latest Issue #79 revalidation as 324a077c150fa56c06486942bd3be512442b30fb. PR #149 is merged. The four exact-head post-merge workflows remain the previously recorded successes: AI Council CI #47133768842, HOTFIX164.15 #47133768821, HOTFIX164.16 #47133768883, HOTFIX164.17 #47133768815. They were not rerun.

## Static source verification

Read-only source inspection at Production branch gitops-v0.4-final confirms:
- supabase_auth.py places the one-use token in GoTrue request metadata gotrue_meta_security.captcha_token for password sign-in, signup and recovery request, and rejects whitespace/control characters or tokens longer than 2,048 characters.
- supabase_streamlit_auth.py reads only the public SUPABASE_AUTH_CAPTCHA_SITE_KEY, uses Cloudflare's explicit Turnstile renderer, checks the current token generation, keeps the token transient, and invalidates it after each Auth request attempt.
- Existing deterministic tests use fake tokens and fake transports; they prove request construction/token lifecycle only, not a real Cloudflare challenge or hosted Supabase verification.

Relevant source blobs read:
- supabase_auth.py: 653d6021321e0223344b564d9ef0fb09bfe97f69.
- supabase_streamlit_auth.py: b8605eb6b537d0fa67d690495a2048aab5db5261.
- tests/test_supabase_captcha.py: fc78dc3248a40cc53fd4cda160ad7526f276fb14.
- tests/test_supabase_streamlit_auth_captcha.py: 6689d702d9f5ca02d445aba51dd7be9ce15f53cb.

Supabase's current Auth CAPTCHA guide, updated 2026-11-18, confirms Turnstile support for sign-in, sign-up and password reset, with the Secret configured in Supabase Auth and the public Sitekey used in the frontend. The available Supabase connector does not provide hosted Auth CAPTCHA setting readback.

## Direct Supabase read-only verification

Both projects independently returned ACTIVE_HEALTHY:
- Test: ai-council-storage-test / pidcepvwsezdrlhxqksg.
- Production: ai-council-storage-prod / wzhsilufajemyqtednie.

Read-only Auth log window: 2026-12-03T13:30:00Z through 2026-12-03T17:04:00Z. The query selected only grouped component/level/method/grant-type/status/error-code counts; no identity, email, IP, request body, CAPTCHA token or credential was selected.

Test project:
- Six rows: component api, level warning, method POST, grant_type password, HTTP 400, error_code captcha_failed.
- Two additional API warning rows plus one reloader info row and one apiworker info row had no usable status/error classification in the safe aggregate.
- These six failures are evidence that the test project's hosted password-grant path rejected CAPTCHA-failing requests. The logs do not distinguish missing, malformed/invalid, expired or replayed tokens.

Production project:
- Four Auth log rows in the same interval had no method/status/error classification in the safe aggregate.
- No password-grant request or CAPTCHA failure was visible in that interval. Therefore a successful Production sign-in after the owner-reported setting save has not been evidenced by these logs.

## Owner-reported settings and accepted residual

Issue #79 records the owner reporting that the isolated test project's Auth CAPTCHA provider/Secret and enable setting were saved, and that Production Streamlit public Sitekey plus matching Production Supabase Auth Turnstile Secret/provider and Enable CAPTCHA were saved. These remain OWNER-REPORTED / SAVED / NOT INDEPENDENTLY READ BACK; raw keys and Secrets were not requested, read or copied.

The owner accepted the bounded native HIBP residual on the Supabase Free plan, retaining application-side k-anonymity password screening and acknowledging it is not equivalent to hosted native Auth protection. No plan upgrade or billing change is allowed.

## Remaining G2 acceptance — no repeat of completed work

G2 is still PARTIAL / OPEN, not closed. Required evidence still missing:
1. The private isolated Streamlit test app needs only the public Sitekey configured in its own app Secrets; the exact test hostname must be allowed by its Turnstile widget. The widget Secret remains only in the isolated test Supabase Auth CAPTCHA configuration. Do not copy any Production Secret to test or chat.
2. In the isolated test app, confirm that a fresh browser challenge renders and obtain one valid token. Demonstrate hosted Auth acceptance of that fresh token and rejection of missing/invalid/expired/replayed tokens. Exercise password sign-in, signup and recovery request with controlled test identities and the test Supabase project only. For recovery, keep the redirect pinned to the isolated test hostname. The existing six captcha_failed records count only as partial negative-path evidence; they do not satisfy these separate cases.
3. After test acceptance, verify that the already owner-reported Production settings work by opening the existing Production Auth form and performing one normal sign-in with a fresh challenge using the owner's existing account. Capture only sanitized time/result evidence; never collect credentials, tokens or screenshots unless indispensable.
4. Reconcile the app-generated evidence and Auth log aggregates, then mark G2 closed only when both isolated hosted acceptance and Production sign-in work are demonstrated, and keep HIBP as the explicit owner-accepted Free-plan residual.

## Access limitation

The available connected tools provide read-only Supabase project metadata, SQL and logs, plus GitHub source/evidence access. They do not expose Streamlit Community Cloud app Secrets or Supabase hosted Auth CAPTCHA settings for readback/write, nor an authenticated browser flow for solving Turnstile. Public retrieval of both Streamlit app hosts failed before an HTTP response in the current environment. Browser automation providers available in this environment have a credit/wallet billing model and were not used under the strict $0 instruction.

Accordingly, this continuation cannot safely self-provision the isolated app Sitekey or obtain a real Turnstile token. Do not attempt an Auth request without a real fresh token, and do not substitute fake-token tests for hosted acceptance.

## Gate freeze

The accepted nine-gate matrix is:
- G1 CLOSED/PASS
- G2 PARTIAL/OPEN
- G3 ACCEPTED/PASS WITH RECORDED RESIDUALS
- G4 CLOSED/PASS
- G5 CLOSED/PASS
- G6 CLOSED under OWNER-REVIEW-ONLY / INDEPENDENT REVIEW WAIVED BY OWNER
- G7 ACCEPTED/PASS with recorded process caveat
- G8 ACCEPTED/PASS
- G9 OPEN/PARTIAL

Only G2 and G9 remain open. G7/G8 are not blockers and must not be reopened or rerun absent a changed Production SHA or concrete, independently evidenced regression.

Strict $0, no secrets in chat/repository/artifacts, no Production changes, no unauthorized tests, and no unnecessary repeat of successful CI remain mandatory.