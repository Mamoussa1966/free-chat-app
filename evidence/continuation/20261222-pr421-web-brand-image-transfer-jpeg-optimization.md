# PR #421 — reduce initial Streamlit brand-image transfer without changing canonical PNG assets

Date: 2026-12-22  
Production branch: `gitops-v0.4-final`  
Previous Production SHA: `f99361d2c3a1e30bb9ba96af5423d8474d0e1beb`  
PR: https://github.com/Mamoussa1966/free-chat-app/pull/421  
Validated PR source head: `4d8a7835691d30acc162211f4674a981c66c3259`  
Squash merge SHA / verified Production HEAD: **`4d1ee2b3aa7950ac06070cf839e48ff8bcc9388c`**

## 1. Performance baseline and scope

The owner supplied a read-only authenticated Runtime Identity report for exact predecessor SHA `f99361d2c3a1e30bb9ba96af5423d8474d0e1beb`. Runtime Match, HOTFIX123, complete deployment source bundle and Public Runtime Probe all PASS.

Browser milestones from that report:
- FCP: 2,564 ms
- App-shell revision marker: 3,466.4 ms
- Room title: 7,258.7 ms
- Composer textarea + Send control visible: 7,851.7 ms

The prior owner report for SHA `2373fc5d...` had FCP 3,184 ms, shell marker 4,002 ms, room title 10,073.1 ms and composer ready 11,371.9 ms. The two reports show a meaningful improvement already present in the predecessor sample (composer 3,520.2 ms earlier; ~30.95%), but they are individual observations, not a controlled benchmark. That measured improvement must not be attributed to PR #421, which had not yet been deployed.

The brand artwork is rendered before the first room title. The canonical `ai_council_brand.png` source is a 1536×1024 RGB PNG of **1,756,858 bytes**. It is also the canonical Android/share visual asset and must not be replaced or modified.

## 2. Root cause and implementation

The pinned Streamlit 1.66.1 image-transfer implementation was inspected at its exact release tag. Its `st.image(..., output_format="JPEG")` path converts a PNG source to JPEG quality 90 and applies Streamlit's 1460 px maximum content-width resize boundary before the media resource is served. The frontend still receives an ordinary image URL and draws the exact same Streamlit image element in the same container.

PR #421 changes only the main-room image render:
`st.image(council_logo_path, width="stretch", output_format="JPEG")`.

No separate binary, alternate logo, CSS crop, lower-resolution artwork, CDN, remote image host or new dependency was introduced. The canonical PNG remains used for:
- `app.py` page favicon,
- Android icon generation/build input,
- share-page artwork,
- all repository release/source assets.

### Local conversion measurement

Using the exact original PNG and the same 1460 px BILINEAR resize + JPEG quality-90 conversion used by the pinned Streamlit code:
- Result: 1460×973 JPEG.
- Result bytes: **232,054**.
- Source PNG: **1,756,858 bytes**.
- Local result: approximately **86.8% smaller** than the PNG.

This is a local reproduction of the pinned conversion path. The browser test separately verifies the actual emitted Streamlit media response is JPEG and less than 25% of the canonical PNG size; the CI log does not export the exact response byte count, so this report does not represent 232,054 bytes as a measured Production HTTP response.

## 3. Browser and source-contract acceptance

The mobile Playwright acceptance now fetches the actual Streamlit media URL emitted by the rendered Council brand image and checks:
- HTTP response succeeds.
- Content-Type is `image/jpeg`.
- Body begins with the JPEG magic bytes.
- Payload is less than 25% of the repository's canonical PNG size.
- Existing natural dimensions, aspect ratio, visible rendering, opacity, fixed-position, zero-outer-spacing, logo placement and phone layout assertions remain.

The source tests verify the explicit JPEG transfer format and verify the page favicon still uses `ai_council_brand.png`.

The exact Production image blob at merge SHA remains unchanged:
- Original PNG blob SHA: `9dfd4cbcbe09d4077c048dd9443fc9142d2803fe`.
- Production merge tree reports the same blob SHA and source size **1,756,858 bytes**.
- `app.py` continues to declare `page_icon="ai_council_brand.png"`.

Thus the web response format changed; no original brand file or Android/share/icon asset changed.

## 4. Exact PR-head acceptance — all required checks SUCCESS

Exact PR source head: `4d8a7835691d30acc162211f4674a981c66c3259`; base `f99361d2c3a1e30bb9ba96af5423d8474d0e1beb`. Four changed files:
- `main.py`
- `tests/browser/test_mobile_acceptance.py`
- `tests/test_council_mobile_ux.py`
- `tests/test_streamlit_app_icon.py`

Checks:
- AI Council CI #50953657796: **1,598 passed / 3 skipped**, HOTFIX123 and Production Core PASS; candidate SHA-256 `addea93470bc366b89f463f2e2e788270f3764169012a50d57c98309eeaa911f`; ZIP sidecar verified and full extracted-archive round trip PASS.
- Feature branch push CI #50953623985: SUCCESS.
- Mobile #50953657709: SUCCESS, **2 passed**. The phone browser test included the actual emitted JPEG media response, MIME/magic-byte and 25%-of-PNG transfer assertion alongside the existing branding and layout checks.
- Auth browser login/encrypted restore/account switching #50953657709: SUCCESS, **2 passed**.
- Voice virtual-microphone/audio preview #50953657667: SUCCESS, **2 passed**.
- Supabase local migrations and PostgreSQL two-account RLS #50953657710: SUCCESS. Migrations applied, SQL output `Result: PASS`, local Supabase stack stopped.
- Public Streamlit shell test in #50953657909: SUCCESS. Its separate anonymous deployed-SHA subcheck was SKIPPED on the PR event as expected; no live Production SHA was inferred from that skipped subcheck.
- No unresolved review threads, PR comments or changes-requested reviews.

## 5. Exact Production post-merge acceptance

PR #421 is CLOSED/MERGED. Production branch `gitops-v0.4-final` was re-read and directly compared to the merge SHA: **IDENTICAL**, ahead 0 / behind 0.

Production merge SHA: **`4d1ee2b3aa7950ac06070cf839e48ff8bcc9388c`**.

- AI Council CI #50954425376: SUCCESS, **1,598 passed / 3 skipped**, HOTFIX123 + Production Core PASS; candidate SHA-256 `354df533fe1f76ae17b60da59fff32907054fcdc4068005400260265a4f67684`; sidecar verified and full ZIP round trip PASS.
- HOTFIX164.15 #50954425284: SUCCESS, **1,598 passed / 3 skipped**, frozen provider/version contract PASS. Conditional publish child #157302215749 remains SKIPPED by the existing strict final-closure evidence gate; it was not bypassed.
- HOTFIX164.16 #50954425296: SUCCESS, **1,598 passed / 3 skipped**, fresh release archive round trip PASS.
- HOTFIX164.17 #50954425325: SUCCESS, **1,598 passed / 3 skipped**, Production Core/version identity PASS.
- Mobile #50954425249: SUCCESS, **2 passed**.
- Voice #50954425252: SUCCESS, **2 passed**.
- The post-push Auth browser subjob and public-shell subjob were SKIPPED by their existing push-event conditions; the equivalent exact PR-head Auth and public-shell acceptance completed successfully before merge.

### Hosted Runtime Identity status

Automatic post-merge Runtime Identity workflow #50954425302 / job #157301537651 was still **IN_PROGRESS** at the wait-for-Streamlit-deployment and live Git SHA/source-bundle step at the last check. The public shell child #157301539956 was SKIPPED on the push event. Therefore:
- GitHub protected Production source identity is verified at `4d1ee2b3...`.
- Hosted Streamlit process identity and source-bundle match are **not yet claimed PASS** for this new SHA.
- No manual workflow dispatch, repeated anonymous probe or hosting reboot was made.

One exact owner-attested Runtime Identity → Copy report is needed after the signed-in app serves SHA `4d1ee2b3aa7950ac06070cf839e48ff8bcc9388c`. It should include `git_rev_parse_HEAD`, HOTFIX123 PASS, Runtime Match, complete source bundle/Public Probe, positive script count and browser FCP/shell/title/composer timings. No prompt, Send, provider request, secrets/credentials or manual reboot. The already supplied predecessor report for `f99361d...` must not be requested again.

## 6. Preservation and zero-cost boundary

No Auth/session/recovery/Turnstile/RLS, database schema, Production data, canonical Message→Request→Round, provider dispatch, Chairman, release gate or security logic changed. The original PNG was verified unchanged by its exact Git blob SHA. Android/share/favicon assets remain the original PNG. Only the Streamlit room image transfer uses JPEG.

No model-provider API calls, provider inference, paid operations, Production data mutations, secrets, billing, permissions, Cloudflare account/Worker/traffic changes, DNS/TLS changes or hosting changes were made. All tests used existing CI behavior, pinned test identities and isolated local RLS environment; the local Supabase stack was stopped.

Detailed PR: https://github.com/Mamoussa1966/free-chat-app/pull/421  
Issue #79 will carry the synchronized checkpoint.
