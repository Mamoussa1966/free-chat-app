# Android API 23 WebView checkpoint — 2026-12-12

## Scope and constraints
This checkpoint records the first real Android API 23 WebView run against the isolated `ai-council-streamlit-compat` Worker. It does not change the Android application URL or APK. API 26 and API 35 acceptance results remain closed and were not repeated. TLS validation remains the Android platform default: no custom trust manager, custom CA, or TLS bypass. The owner-attested $0 / no-payment / no-bank-card condition remains accepted; the duplicate automated billing/card reread remains closed and must not be repeated.

## Verified deployment and transport evidence
- Isolated Worker: `ai-council-streamlit-compat`.
- Endpoint: `https://ai-council-streamlit-compat.electroplating-engineer.workers.dev`.
- Deployed Cloudflare Version ID: `f66f7371-5a7c-46de-8ffc-6a99bf9b7ede`.
- Worker deployment workflow: `48997329032`, SUCCESS; eight Worker contract tests and Wrangler dry-run passed before deploying only this Worker.
- API 23 TLS-only workflow: `48997329031`, SUCCESS; artifact `16627054368`; SHA-256 `841d6698dfbc67c72ce0de634cb95d3a7401ad3f5900ad2001326aafeae9e916`.
- TLS 1.2, default platform trust validation, and default hostname verification passed. The TLS-only probe sent no HTTP request.

## Actual WebView run — partial evidence, not acceptance PASS
- PR #255 (`test(android): verify API 23 WebView through isolated compatibility Worker`) was merged at commit `0bb5e67f9b2151428e9bb8684f9afced18efc5c6`.
- The API 23 WebView workflow run `48999981566` completed with conclusion `failure`; its job `Android API 23 system trust-store and hostname verification` failed at the test step `Run TLS handshake on Android 6 API 23`. The workflow artifact upload succeeded.
- Artifact `16628230308`, name `android-api23-workers-tls-48999981566-1`, size 2,880 bytes, digest `sha256:1af7109fd7d5975ee998467d6b9f22160bd5b4fda9cd33075e1dda56d95f39db`.
- Artifact `result.json` records `status=NOT_EXECUTED_PROBE_TIMEOUT`. Its log proves `TLS_HANDSHAKE_PASS` and `WEBVIEW_HEALTH_PASS` for `/__compat_health`.
- It does **not** contain `WEBVIEW_ROOT_START`, `WEBVIEW_ROOT_COMMIT`, `WEBVIEW_ROOT_PASS`, or terminal `RESULT=PASS`. The Streamlit root page readiness is therefore NOT PROVEN. Do not call the WebView test PASS and do not classify this evidence as a TLS trust failure.
- Runner preflight reports `/dev/kvm` as not readable/writable, although ADB did see a booted API 23 emulator and the health request completed. This is an infrastructure warning, not by itself proof of the root-navigation cause.

## New source delta and next bounded action
- The merged PR #255 commit history includes Streamlit share-auth redirect proxying, cookie hardening/namespacing, and more precise main-frame/subresource TLS classification. These changes post-date the deployed Worker Version ID above; the currently deployed Worker has not been shown to contain this merged source delta.
- The deployment workflow `.github/workflows/cloudflare-streamlit-compat-deploy.yml` has a `push` trigger restricted to `cloudflare/streamlit-compat-api23-20261212` and a job-level exact-ref guard. It deploys only `ai-council-streamlit-compat` after contract tests and Wrangler dry-run. No connected GitHub Actions workflow-dispatch action or Cloudflare deploy write action is available in this session.
- Next: advance the dedicated deploy branch to the merged, reviewed Worker source; allow the exact-branch push workflow to run its contract tests and dry-run, then deploy only this Worker. After verifying the new Worker version, run one corrected API 23 WebView smoke and inspect its artifact for all four required lines: `TLS_HANDSHAKE_PASS`, `WEBVIEW_HEALTH_PASS`, `WEBVIEW_ROOT_PASS`, and `RESULT=PASS`.
- Do not change the existing canary, DNS, production app URL/traffic, APK, signing keys, secrets, permissions, or billing. Do not repeat API 26/API 35 or the closed billing/card reread.

## Release disposition
No new Android APK was built or published in this checkpoint. Do not issue a new APK until the API 23 WebView root acceptance is proven against the updated isolated Worker and the remaining app updater/release checks are bound to the intended source SHA. The owner release decision and previously closed gates are unchanged.
