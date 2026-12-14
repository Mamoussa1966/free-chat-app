# AI Council — main-room UI stale after Android v1.0.28 (2026-12-14)

## Owner observation and acceptance scope

The owner reports that Android v1.0.28 / versionCode 28 is installed, but the old main UI still appears. The app was placed in the background for at least 15 seconds and resumed; the owner saw no prompt and the old UI remained. The handset itself is not remotely observable from GitHub Actions, so this remains an owner-attested physical-device observation.

A visible refresh prompt is not part of the native refresh contract: the foreground refresh is intentionally silent. The absence of a message alone is not a defect; persistence of the old UI is the acceptance failure.

## PR and regression review

The responsive main-room UI was introduced and finalized by merged PRs #277 and #281. The later merged PRs relevant to this path were #288 (foreground WebView refresh), #291 (safe-refresh false-blocker corrections and script-run identity), #293 (package-upgrade-aware safe refresh), #295 (modern JavaScript feature compatibility), and #296 (Android 10 JobScheduler acceptance parser only). Comparing the relevant source history and Production HEAD showed no later merged PR reverting the responsive main-room layout or restoring the old composer/card ordering. PRs #154/#155 are superseded historical drafts consolidated into merged PR #156; they are not active conflicting changes.

The user-supplied Actions run `40106623889` is an unrelated October 2026 `Supabase Auth live acceptance` failure on `feature/supabase-auth-streamlit-gated`, not an Android v1.0.28 or UI-refresh run.

## Android v1.0.28 artifact evidence

The official owner-signed v1.0.28 APK is unchanged: versionCode 28, 2,194,316 bytes, SHA-256 `ca75ee0f8b6bf6e07e9c748f6ad90660d5137f9dfc8b7fd32d2eb6f762ca17dd`.

The Production Android 15 acceptance run #49354499386 / artifact #16792183463 recorded a real background interval of about 17.176 seconds (`MAIN_ACTIVITY_ON_PAUSE` then `MAIN_ACTIVITY_ON_RESUME`). It then recorded `WEBVIEW_FOREGROUND_REFRESH=STARTED`, `WEBVIEW_FRESH_NETWORK_LOAD=STARTED reason=foreground_resume`, completed a main-frame network reload, and ended with `WEBVIEW_FOREGROUND_REFRESH=PASS` and `WEBVIEW_FRESH_NETWORK_LOAD=PASS`. The WebView provider in that emulator was 124.0.6367.219; modern JavaScript features were supported.

Important limitation: that emulator's document remained at the public Streamlit shell / Cloudflare Turnstile login page. It did not enter the authenticated Council main room, so it proves the native reload path, not the new authenticated layout. It cannot override the owner's physical-device report.

## Hosted Streamlit source identity gap

The previous live-runtime identity acceptance #49325610210 returned health HTTP 200 but timed out after 19 anonymous browser attempts before obtaining the hosted Python runtime SHA or source-bundle digest. The established Streamlit Community Cloud access/login boundary can intercept an anonymous browser before Python mounts. This result is `NOT_PROVEN`, not proof of a live SHA mismatch or a stale source deployment. The protocol's existing rule remains: do not change Streamlit access settings or use metered/paid browser automation to bypass this boundary.

## PR #297 remediation merged

PR #297 (`fix(ui): attest active main-room revision and redeploy Streamlit`) was squash-merged to protected Production with an expected-head guard.

- Feature head: `7434ef8763876ac01a0809701cfa1f0ee6d57523`.
- Production merge SHA and verified `gitops-v0.4-final` HEAD: `a07cd820384cc726b560e8e6b43647cb6c286520`.
- Main-room revision: `council-main-room-v2-20261214`.

The PR adds the revision to the read-only public runtime identity and the copied runtime diagnostic, adds a hidden non-visual revision marker within the authenticated main-room shell, and makes the runtime acceptance require the exact revision in addition to Production SHA and complete source-bundle integrity. The `main.py` change triggers the repository's existing Streamlit source-deployment path. No layout/CSS redesign and no Android APK rebuild were included.

## CI and acceptance results

PR-head checks on `7434ef8763876ac01a0809701cfa1f0ee6d57523`:

- AI Council CI #49377640180: SUCCESS, 1,339 passed / 3 skipped.
- Mobile UI acceptance #49377643053: SUCCESS, including real Council phone viewport and Auth session restore/account switching.
- Voice browser smoke #49377640347: SUCCESS.
- Live runtime public shell check #49377640069: SUCCESS; its production runtime identity subjob is skipped on PR events.
- Isolated local Supabase RLS #49377640123: SUCCESS; local stack start, migrations, two-account isolation tests and local stack stop all passed.
- Push AI Council CI #49377621288: SUCCESS.

Post-merge checks on Production SHA `a07cd820384cc726b560e8e6b43647cb6c286520`:

- AI Council CI #49378229694: SUCCESS.
- Mobile phone viewport #49378229756: SUCCESS.
- Voice browser smoke #49378229590: SUCCESS.
- HOTFIX164.15 #49378229696: SUCCESS.
- HOTFIX164.16 #49378229715: SUCCESS.
- HOTFIX164.17 #49378229798: SUCCESS.
- Live runtime identity acceptance #49378229926: IN_PROGRESS at report capture; no PASS or FAIL is claimed here. Reconcile its exact final result in a superseding note.

## Boundaries and current conclusion

The code-side regression review did not find a merged CSS/layout rollback. Android v1.0.28 demonstrably reloads after a 17-second background interval in the Android 15 emulator. The accepted missing link was proof that the hosted Streamlit source and authenticated main-room UI correspond to current Production. PR #297 has now promoted an explicit source/UI revision contract and triggered the existing deployment/verification path. Until the exact live-runtime result and a handset observation are available, the physical UI issue must not be reported as independently closed.

Strict $0 preserved. No provider/API calls, Cloudflare Worker/account changes, secrets, permissions, billing, DNS/TLS, Auth, production database/RLS, or user-data mutations were performed. The isolated RLS suite ran only against its disposable local stack. Owner decision `PUBLIC BETA — GO` and G9 `CLOSED — PASS WITH RECORDED RESIDUALS` are unchanged.
