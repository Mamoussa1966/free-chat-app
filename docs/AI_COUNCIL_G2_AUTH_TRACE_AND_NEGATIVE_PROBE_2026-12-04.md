# AI Council G2 — Auth trace markers and isolated CAPTCHA negative probe

Date: 2026-12-04

## Scope

This change prepares two separate evidence paths:

1. A non-secret, project-scoped HTTP `User-Agent` marker on Supabase Auth requests, so existing Auth API and Auth Audit events can be attributed to the AI Council Test or Production application.
2. A Test-project-only negative CAPTCHA probe that exercises invalid, expired, and single-use/replayed Turnstile responses without creating an Auth user, a login session, a Council message, a Request/Round/Bridge, or any provider call.

This work does not close G2 by itself. It creates the instrumentation and controlled test mechanism needed to collect the missing hosted evidence.

## Auth trace markers

- Test project `pidcepvwsezdrlhxqksg`: `ai-council-g2-test-auth/1` (existing marker retained).
- Production project `wzhsilufajemyqtednie`: `ai-council-g2-production-auth/1` (new marker).
- All unrelated Supabase projects retain the standard Requests User-Agent.
- The marker contains no account identifier, token, credential, email, or secret.
- It is applied consistently to Auth calls made by `SupabaseAuthClient`, including password `POST /token` and identity `GET /user`.

The marker is a correlation key, not an acceptance result. A Production login can be marked PASS only after the expected password-grant HTTP 200 and matching user-verification event are observed in hosted logs.

## Isolated negative probe

The helper `g2_captcha_probe.py` and Test-only Streamlit diagnostics page are restricted to:

- Project URL: `https://pidcepvwsezdrlhxqksg.supabase.co`.
- The existing Test publishable-key SHA-256 fingerprint already used by the isolated Auth workflow.
- Test marker `ai-council-g2-test-auth/1`.

The probe sends exactly one password-grant request per button press. It uses a newly generated `example.invalid` email and random password, so a valid CAPTCHA can be consumed before GoTrue rejects the non-existent credentials. It does not attempt sign-up and cannot create a user through this flow.

### Cases and expected results

| Case | Operation | Expected server result |
|---|---|---|
| Invalid | Send a random, locally well-formed token string | HTTP 400 / `captcha_failed` |
| Expired | Capture a real Turnstile token, hold it only in Streamlit server session memory for at least 310 seconds, then submit it | HTTP 400 / `captcha_failed` |
| Replay — first use | Submit a fresh real token with the generated non-existent identity | CAPTCHA accepted, then credentials rejected (normally `invalid_credentials`) |
| Replay — second use | Wait at least 6 seconds after first use, then submit exactly the same token again | HTTP 400 / `captcha_failed` |

A rate-limit response is inconclusive and is never treated as a CAPTCHA pass. Cloudflare documents eventual replay detection with a 99% rejection SLO once the replay is delayed at least 5 seconds; the Test page enforces a 6-second minimum and requires an explicit page refresh to update the countdown. The diagnostic page does not auto-retry.

## Evidence and privacy

The returned diagnostic record contains only case name, Test-project label, non-secret User-Agent marker, UTC timestamp, HTTP status, allowlisted error code, safe request identifier when present, and boolean redaction assertions.

It never exports or displays the CAPTCHA token, email, generated password, publishable key, raw provider body, or session credentials. The token is held only in transient Streamlit session state and removed after its test. No database or application-data row is created.

A `CAPTCHA_REJECTED` result from the probe is necessary but still must be correlated with the corresponding hosted Supabase Auth event by marker, timestamp and request identifier where available. The operator must not paste a CAPTCHA token into chat, GitHub comments, an issue, or an artifact.

## Production validation boundary

The new Production marker makes the already-authorized, normal password sign-in correlatable after the code is reviewed, merged and deployed. It does not run or change Production Auth settings itself. The remaining Production acceptance requires:

- a fresh Turnstile-backed password `POST /token` returning HTTP 200;
- a matching `GET /user` HTTP 200 and Auth Audit record;
- marker `ai-council-g2-production-auth/1` in the corresponding hosted records; and
- an independent served Streamlit runtime SHA matching the current protected Production branch HEAD.

The Production runtime attestation continues to use the existing HOTFIX164.30 read-only export and exact-HEAD closure workflow. The negative probe is never allowed to target Production.

## Release and cost boundary

- No production branch update or deployment is performed by this change.
- No Supabase or Cloudflare setting, secret, permission, billing plan, or user account is changed.
- No model/provider API is called; no paid service or paid runner is introduced.
- The PR is for review only. The isolated test deployment is a separate Streamlit branch and does not move Production HEAD.
- G2 remains PARTIAL / OPEN until hosted results and current-runtime identity are independently verified.
