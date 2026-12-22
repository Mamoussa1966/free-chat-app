# PR #420 — avoid redundant encrypted-browser write/rerun for Auth verification metadata

Date: 2026-12-22  
Production branch: `gitops-v0.4-final`  
Previous Production SHA: `2373fc5d54b8d9fbbaf3a8c45e638dfb7ec76980`  
PR: https://github.com/Mamoussa1966/free-chat-app/pull/420  
Validated PR head: `2a838f02332c7a56721ab43968b295ba6b8fc8fb`  
Squash merge SHA / verified Production HEAD: **`f99361d2c3a1e30bb9ba96af5423d8474d0e1beb`**

## 1. Owner-supplied authenticated baseline report for PR #419 Production SHA

The owner supplied the exact live Runtime Identity report for `2373fc5d54b8d9fbbaf3a8c45e638dfb7ec76980`. The report proves:
- `git_rev_parse_HEAD`, branch `gitops-v0.4-final`, HOTFIX123 PASS and Runtime Match=True.
- Complete `hotfix164.30-deployment-source-attestation/v1` source bundle; Public Runtime Probe PASS and matching attestation.
- `startup_phase_metrics.script_run_count=7`.
- Browser telemetry: response start 381.2 ms; DOMContentLoaded 1,713.1 ms; FCP 3,184 ms; hosted observer start 3,883.5 ms; app-shell marker 4,002 ms; room title 10,073.1 ms; visible composer textarea + Send control 11,371.9 ms.
- Navigation time origin: `2026-12-22T01:33:33.371Z`; first app script entry: `01:33:36.434Z` (about 3.063 s after navigation); module-ready timestamp: `01:33:26.199Z`; module-ready→first-script interval 10.235 s. Browser navigation began about 7.172 s after module readiness, so the module-ready boundary includes host idle before navigation and is not the browser-open duration.
- Server-side phases over the recorded script runs: Auth gate aggregate 0.0255 s; recovery readiness wait 1.2691 s; saved-session revalidation aggregate 1.3908 s (4 attempts, maximum 1.3908 s; latest attempt 0); active conversation hydration 0.0002 s; canonical reconciliation 0; room shell render 0.0727 s; first room-shell→title render call 0.0007 s (0.0832 s after current script entry); conversation timeline render 0.0002 s; participant controls render 0.0059 s; composer server render 0.002 s; saved history remained DEFERRED.
- This sample's visible composer-ready milestone is 11.372 s, compared with 9.526 s in the immediately preceding owner report for SHA `9748d911...`. These are individual observations, not a controlled benchmark, so the difference is not proof of a lasting regression or improvement.

The owner report shows very small server render-call durations compared with browser-observed delays. It also shows saved-session revalidation took up to 1.3908 s. It does **not** explicitly identify whether that revalidation changed only `verified_at` or rotated credentials, so the exact 1.3908 s must not be represented as a confirmed metadata-only case.

## 2. Source-level inefficiency confirmed

In `supabase_auth.py`, `SupabaseAuthClient.restore_or_refresh()` performs these security checks:
- Reject missing access token, refresh token, or user identity.
- Refresh/rotate tokens when expiry is within the existing 90-second safety margin, and reject an identity change.
- Otherwise, when `verified_at` is at least 300 seconds old, verify the access token against Supabase Auth `/user`, compare the returned user ID to the stored subject, and return updated server-side session metadata.
- If the 300-second verification interval has not elapsed, return the same credential state without a network verification.

Before PR #420, `ensure_supabase_auth()` compared the entire refreshed session dictionary with the previous one. Thus a successful `/user` verification which changed only the server-side `verified_at` timestamp was treated as a browser-persistence change. When encrypted browser persistence was configured, the app scheduled a Fernet-encrypted localStorage envelope write and called `st.rerun()`, delaying the normal app render until another full script run.

This is unnecessary because `verified_at` is server-side revalidation metadata, not a credential. The active Streamlit server session can retain the fresh timestamp. The browser's encrypted copy may keep its older timestamp; on a later independent Streamlit connection, that older value conservatively causes another `/user` revalidation if it is stale. That preserves the existing check rather than weakening it.

## 3. PR #420 change

PR #420 introduces `_browser_session_requires_persistence_update(previous, refreshed)`, which compares the complete session dictionaries after removing only `verified_at` from both sides.

- When only `verified_at` changes, the existing `_activate_session()` stores the fresh value in the current server-side Streamlit session. The encrypted browser envelope is not rewritten and no persistence-triggered rerun is requested.
- When any other field changes, the function returns true. Access-token rotation, refresh-token rotation, expiry, user ID, email, issuer, missing/malformed session dictionaries, and any future additional session fields continue to require the encrypted browser update and rerun.
- `client.restore_or_refresh(stored)` remains in the Auth gate. Verification, identity comparison, expiry handling and refresh-token rotation remain intact.

Exactly two files changed:
- `supabase_streamlit_auth.py`
- `tests/test_supabase_streamlit_auth.py`

### Focused regression coverage

Three new tests cover the precise boundary:
1. A verified-at-only change returns false, but any change to access token, refresh token, expiry, subject/user ID, email or issuer requires persistence.
2. A successful metadata-only refresh updates the server-side Auth session but neither schedules a browser write nor calls `st.rerun()`.
3. Rotated access/refresh tokens and expiry still schedule the encrypted browser write and the existing rerun.

No changes to Supabase client verification, access/refresh token semantics, the five-minute revalidation interval, the 90-second refresh margin, login/recovery/Turnstile, OAuth/PKCE, account switching, logout, browser clear acknowledgements, RLS, schema/migrations, canonical conversation persistence, providers/Chairman or any UI behavior.

## 4. Exact PR-head acceptance — all required workflows SUCCESS

Exact tested PR source head: `2a838f02332c7a56721ab43968b295ba6b8fc8fb`; exact base `2373fc5d54b8d9fbbaf3a8c45e638dfb7ec76980`.

- AI Council CI #50947612707: **1,598 passed / 3 skipped**, HOTFIX123 and Production Core PASS, candidate archive SHA-256 `172718a3aad508f0e371e3bf0f6c9c550855a21bd632b5426a2acb20050f060e`, sidecar verified and full extracted-archive round trip PASS.
- Push-triggered CI #50947322238: SUCCESS on the same two-commit feature branch; full regression, release archive and SHA round trip passed.
- Supabase Auth refresh-token live acceptance #50947612709: SUCCESS. Both pinned test identities signed in, restored/refreshed, passed refresh-chain checks and identity isolation; test sessions were cleaned up.
- Supabase Auth live acceptance / PostgREST two-owner RLS #50947612644: SUCCESS. Direct account-B PATCH and DELETE were filtered by RLS; dedicated signup smoke was skipped by its existing condition.
- Supabase local migrations + PostgreSQL RLS/two-account #50947612871: SUCCESS; versioned migrations applied; SQL RLS tests returned `Result: PASS`; local Supabase stack stopped.
- Mobile UI acceptance #50947612786: SUCCESS, **2 passed**.
- Auth login / encrypted restore / account switching browser acceptance #50947612786: SUCCESS, **2 passed**.
- No PR review threads, changes-requested reviews, or PR conversation comments at merge.
- No model-provider API call or provider test was performed.

## 5. Exact Production post-merge acceptance

PR #420 is CLOSED/MERGED. Directly re-read Production branch `gitops-v0.4-final` and compared to the squash merge SHA: **IDENTICAL**, ahead 0 / behind 0.

Production merge SHA: **`f99361d2c3a1e30bb9ba96af5423d8474d0e1beb`**.

- AI Council CI #50948289619: SUCCESS, **1,598 passed / 3 skipped**, HOTFIX123 and Production Core PASS; candidate archive SHA-256 `357cd59565b31caf91aa515b1663baeb8da905fc7f8f2793957c5969b7c98917`; sidecar verified and full ZIP roundtrip PASS.
- HOTFIX164.15 #50948289701: SUCCESS, **1,598 passed / 3 skipped**, version contract PASS. Its conditional final-closure publication child #157281609158 remains SKIPPED by the existing strict final-closure evidence gate; it was not bypassed.
- HOTFIX164.16 #50948289666: SUCCESS, **1,598 passed / 3 skipped**, archive roundtrip PASS.
- HOTFIX164.17 #50948289756: SUCCESS, **1,598 passed / 3 skipped**, Production Core and version identity PASS.
- PR-head Auth refresh, live Auth/PostgREST RLS, isolated local RLS, phone and Auth browser acceptance all passed as listed above. No Production DB/Auth/RLS/schema write was made.

The push-triggered workflow set for this merge included AI Council CI and HOTFIX164.15/.16/.17. It did not include a new hosted Runtime Identity workflow, so hosted Streamlit process identity on `f99361d...` is not claimed solely from the GitHub branch check.

## 6. Runtime/performance status and next evidence

PR #420 is a source-level optimization of an unnecessary browser-envelope write and associated full-script rerun when only `verified_at` changes. It keeps the Auth `/user` verification itself. Its tests prove the no-write/no-rerun case and prove that token rotation still writes and reruns.

A quantified browser startup gain is **not yet proven**. The owner's last report is for predecessor `2373fc5d...`, with title at 10.073 s and composer at 11.372 s. Do not reuse it as an attestation for `f99361d...`, and do not claim the measured 1.3908 s saved-session revalidation was definitely metadata-only.

The only next owner delta is one authenticated, read-only Runtime Identity → Copy report from the already signed-in app after exact Production SHA `f99361d2c3a1e30bb9ba96af5423d8474d0e1beb` is loaded. Require `git_rev_parse_HEAD`, HOTFIX123 PASS, Runtime Match, complete source bundle and Public Runtime Probe match, positive script count, browser FCP/shell/title/composer timings, and same-run Auth/recovery/saved-session revalidation plus shell/timeline/participant/composer server timings. No Council prompt, Send, provider request, credential/secret, manual hosting reboot or repeated anonymous probe. Do not request the already supplied `2373fc5d...` report again.

Strict $0: no paid API/fallback, no LLM provider calls, no secrets/billing/permission/Cloudflare/hosting changes, no Production data mutation. PR-head live Auth tests used the existing pinned dedicated test project and account identities; local RLS tests used and stopped a local isolated Supabase stack. Canonical Message→Request→Round and all security gates remain unchanged.

Detailed issue continuation: Issue #79 will record the new Production SHA, checks and the single remaining owner measurement.
