# AI Council — G2 owner setup correction (2026-12-03)

## Owner correction — setup work is already complete

In the current conversation on 2026-12-03, the repository owner explicitly corrected the prior repeated instructions and confirmed that all setup steps previously listed for the isolated Turnstile test app have already been completed. From this point forward, those setup steps are accepted as OWNER-REPORTED / SAVED and must not be presented as open tasks or requested again.

The owner-confirmed completed setup scope is:
- The isolated Turnstile widget allows the actual isolated Streamlit test hostname.
- The public Sitekey and the Secret were created as a matching widget pair.
- Only the public Sitekey was saved in the isolated Streamlit test app under SUPABASE_AUTH_CAPTCHA_SITE_KEY.
- The matching Turnstile Secret is held only in the isolated test Supabase Auth CAPTCHA provider configuration, with CAPTCHA protection enabled.
- The isolated test Streamlit app remains private with Only specific people can view this app.

This confirmation is owner-reported, not independent dashboard readback. No raw Sitekey, Secret, password, session cookie, or browser token was requested, copied, or stored. This correction supersedes older TODO text in earlier progress notes that asked the owner to perform these same setup operations. Do not repeat them.

## Evidence that remains necessary for G2 acceptance

The remaining G2 work is acceptance proof, not setup:
1. Show that the already configured isolated test app actually renders a fresh Turnstile challenge on its exact hostname.
2. Demonstrate a fresh valid token is accepted by the isolated hosted Supabase Auth endpoint. The current available logs do not prove this.
3. Demonstrate hosted rejection of missing, invalid, expired and replayed tokens using controlled test-only requests. Existing captcha_failed evidence is partial and does not distinguish those token classes.
4. Cover password sign-in, signup and recovery request using the isolated test project, preserving the test-only recovery redirect. Do not create an account, send a recovery email, or issue Auth requests unless performed as a deliberate controlled acceptance case with the owner’s test identity and no Production impact.
5. After isolated acceptance, obtain one successful normal Production sign-in with a fresh challenge and retain only sanitized result/time evidence. The Production setup itself is already owner-reported saved; do not ask the owner to repeat Production settings.

## Interpretation of current sanitized logs

Read-only Supabase log query over 2026-12-02T17:41:52Z through 2026-12-03T17:41:52Z:
- Test project: 115 password-grant POST HTTP 200 requests at 10:00 UTC, 6 at 11:00 UTC, and 22 at 12:00 UTC; six password-grant POST HTTP 400 captcha_failed requests at 14:00 UTC. The successful requests predate the observed CAPTCHA failures and cannot be attributed to a fresh valid Turnstile token or to the final Sitekey setup state. They must not be claimed as G2 acceptance proof.
- Production project: one refresh_token POST HTTP 200 at 11:00 UTC and one PKCE POST HTTP 200 at 12:00 UTC, but no classified password-grant POST acceptance or CAPTCHA event in this window. These are not proof of a successful password sign-in after the reported Production CAPTCHA configuration.
- Queries returned only hour, component, method, grant_type, status, error_code and counts. No identity, email, IP, body, challenge token, Sitekey, Secret or credential was queried.

## No-cost execution boundary

The connected GitHub and Supabase tools can read source, project metadata and aggregate logs. They cannot access the Streamlit Community Cloud Secrets UI, read back the hosted Supabase Auth CAPTCHA provider settings, or solve a live Turnstile challenge in the authenticated test app. Available browser automation uses a credit/wallet-priced service; it was not used because the project policy is strict $0. Do not substitute fake tokens, guess token values, bypass CAPTCHA, or use a paid browser/credit provider.

## Gate status freeze

G2 remains PARTIAL / OPEN solely because hosted valid-token acceptance and differentiated negative-path acceptance are not yet proven, plus one successful Production sign-in after the reported setting save is not yet evidenced. The setup tasks above are not blockers and must not be repeated.

G7 Streamlit runtime acceptance remains ACCEPTED / PASS with the documented caveat. G8 HOTFIX164.30 remains ACCEPTED / PASS. Neither is to be reopened or rerun because of stale historical text. Only G2 and G9 remain open in the accepted gate matrix.

No Production mutation, Auth request, signup, recovery email, deployment, workflow dispatch, secret read, permission or billing change, provider inference, paid tool, or successful-test rerun occurred.

## LOG HOST / TIMELINE CORRECTION — OLD PILOT APP IS NOT THE PRIVATE TEST APP

A later sanitized aggregate query extracted only the Auth request Referer hostname and grouped counts. It shows that all earlier test-project Auth records (password-grant HTTP 200 at 10:00, 11:00 and 12:00 UTC, and six captcha_failed HTTP 400 at 14:00 UTC) used the Referer host ai-council-supabase-pilot-test.streamlit.app.

This is not the isolated private Streamlit app hostname recorded in Issue #79 comment #7381563096: free-chat-app-9nu2lshqohmun5cuxenr2c.streamlit.app. The private app / redirect-isolation owner save was documented in commits 135b2a28ddab93181752f2eaab22984a5936f78b and d6522c4b3c49a89d45294ec0f276562f26d4185a at 2026-12-03T14:46:46Z and 14:46:52Z, respectively. Therefore the earlier 10:00–14:00 UTC Auth records predate that documented private-app setup and belong to a different pilot hostname; they must not be attributed to the new isolated private app or used as its hosted acceptance proof.

Conclusion: earlier successful 200s do not prove valid-token acceptance for the current isolated private app; the six captcha_failed responses do not prove its rejection cases either. They are historical traffic from the old pilot app. A fresh Auth acceptance record after the owner-confirmed setup must be bound to the exact current private test app hostname. Do not repeat any of the owner's completed setup steps.

The current direct web retrieval of the known Streamlit hosts was inaccessible, and the connected tools cannot read Streamlit Secrets or perform a browser challenge. Strict $0 means no TinyFish/Firecrawl wallet or credit usage. No Auth request was sent during this correction.

## Fresh read-only log revalidation — 2026-12-03 17:50 UTC

The exact 24-hour window 2026-12-02T17:50:04.335Z–2026-12-03T17:50:04.335Z confirms the host correction: all classified test-project password-grant activity remains attached to the old pilot host `ai-council-supabase-pilot-test.streamlit.app` (200: 115 at 10:00Z, 6 at 11:00Z, 22 at 12:00Z; six 400 `captcha_failed` at 14:00Z). There are zero classified Auth events for the current private test hostname `free-chat-app-9nu2lshqohmun5cuxenr2c.streamlit.app`.

Production logs show only one `refresh_token` 200 at 11:00Z, one `pkce` 200 at 12:00Z and one `refresh_token` 200 at 13:00Z from the Production host; no classified password-grant or CAPTCHA event is present. Both Supabase projects remain ACTIVE_HEALTHY. No Auth request or write was performed.

Full durable evidence is in [AI_COUNCIL_G2_LIVE_AUTH_REVALIDATION_2026-12-03T1750Z.md](AI_COUNCIL_G2_LIVE_AUTH_REVALIDATION_2026-12-03T1750Z.md), commit `60adc71a866b8b82ab5ef23d08e2dbde536e8cca`. G2 remains PARTIAL/OPEN; completed setup is not to be repeated. The remaining blocker is live challenge/auth acceptance on the exact private test host, controlled isolated negative cases, and one Production password sign-in with a fresh challenge.
