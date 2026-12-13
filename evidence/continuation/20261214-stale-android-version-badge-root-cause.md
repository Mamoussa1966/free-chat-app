# AI Council — stale Android release badge root-cause report

**Date:** 2026-12-14  
**Production branch:** gitops-v0.4-final  
**Corrective PR:** https://github.com/Mamoussa1966/free-chat-app/pull/275  
**Production merge commit:** 1c608133288e23b55ff4f22313339097a1a0f587

## Finding

The badge above the AI Council artwork was not an APK-side label. It was rendered by the Streamlit Python application from android/version.properties.

Before the fix, main.py executed _load_android_app_version() once during module import and assigned its result to the module-global ANDROID_APP_VERSION. The main-room badge then reused that cached value on every Streamlit rerun. A long-lived Streamlit Python process could therefore continue displaying an older value after the release metadata file had advanced.

The source-history correlation confirms the mismatch boundary:

- main.py last changed in PR #247 (dbc95fc1f5fadfee6f2b873f35f902ebc38c5431, 2026-12-11). That PR correctly returned the logo to normal document flow and fixed the heading overlap.
- PR #271 advanced android/version.properties to 1.0.23 without changing main.py.
- PR #274 advanced android/version.properties to 1.0.24 without changing main.py.
- Production before the correction was bf9f50fa9c8d7b19222847861306924935f78d9c; its version file contained appVersionCode=24 and appVersionName=1.0.24, while the UI still showed the older value.

This was a stale module-level version snapshot, not a Git merge conflict, APK signing issue, Android updater problem, or logo CSS regression. PR #257/#271's WebView origin correction and PR #205/#225/#274's updater signer changes are separate concerns.

## Corrective change

PR #275 removed the module-global ANDROID_APP_VERSION snapshot and reads the validated version file inside _render_main_room_shell() on each render. The existing logo artwork, version-badge markup and CSS, spacing, and PR #247 normal-flow positioning were preserved.

Regression coverage was added to verify that the reader observes successive values from the properties file, and the existing Android release-source contract test was updated to require the per-render lookup.

Only these files changed:

- main.py
- tests/test_streamlit_app_icon.py
- tests/test_android_update_contract.py

No APK version bump or rebuild was required. No provider/API calls, Cloudflare/Worker changes, secrets, permissions, TLS/DNS, billing, account, or user-data changes were made. Scope remained strict $0.

## Merge and CI evidence

- PR #275 merged by squash at 1c608133288e23b55ff4f22313339097a1a0f587.
- Production branch gitops-v0.4-final was reread and pointed to that exact commit.
- Post-merge Production AI Council CI run #49177407825 passed: 1,326 passed, 3 skipped; frozen HOTFIX164.30 identity and package round-trip checks passed.
- Exact-head PR CI run #49177265301 passed: 1,326 passed, 3 skipped.
- Native Streamlit-host acceptance #49177265339 passed.
- Post-merge mobile phone viewport acceptance #49177407793 passed.
- Post-merge HOTFIX164.16 workflow #49177407791 passed.

## Live verification boundary

After merge, Production source was verified to contain the per-render read and no ANDROID_APP_VERSION module global; the Android version file remained 1.0.24. The public Streamlit /healthz endpoint returned {"status":"ok"}.

A read-only external page fetch did not obtain the rendered app DOM: its browser layer returned an Unexpected Application Error while preloading Streamlit's CSS asset. The generic web fetcher also could not open the app URL. Therefore the exact live Streamlit runtime commit and the badge text as rendered to the user's handset remain not independently visually verified by this external probe. These fetch limitations are not proof that the user's app itself is broken. The final user-side confirmation is still needed to establish that the visible badge changed to 1.0.24 after the Streamlit deployment refresh.

The user has already confirmed Android v1.0.24 is installed. No uninstall, reinstall, new APK, or user-side command is required for this web UI correction.

## Durable pointer

Issue #79 root-cause and merge checkpoint: https://github.com/Mamoussa1966/free-chat-app/issues/79
