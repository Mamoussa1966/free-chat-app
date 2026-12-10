# AI Council — owner follow-up: update banner disappeared and APK link
Date: 2026-12-10 (Asia-Riyadh)

## Current verified release and Production identity
- Protected Production branch: `gitops-v0.4-final`.
- Live Production HEAD at inspection: `9c1d4fca90692fae63b309e47c07dc61bdc0927e` (protected).
- Latest public, non-draft Android release: `android-v1.0.16`, release ID `475969075`, published `2026-12-09T23:40:50Z`.
- Release page: https://github.com/Mamoussa1966/free-chat-app/releases/tag/android-v1.0.16
- Direct APK: https://github.com/Mamoussa1966/free-chat-app/releases/download/android-v1.0.16/app-debug.apk
- APK asset ID `857780032`; package `com.mamoussa.aicouncil`; version `1.0.16`, versionCode `16`; size `2,184,621` bytes.
- APK SHA-256: `fddf284f421055d023cedfaf063b55591740f478d40292814ed57d97d3ad29c0`.
- Owner signing certificate SHA-256: `D5:CB:90:93:17:AB:A2:49:FA:3C:64:BE:5D:21:9E:79:5E:9A:22:88:CE:5C:33:45:61:93:44:27:9C:2E:54:D8`.
- APK was built/released from Production SHA `45739e6dda1137da2a9ddb3f07bd4651c14bf4e0`.

## Owner's new observation
The owner reports that the in-app Update button/banner has now disappeared and is not visible. This is recorded as an owner-reported handset observation; the handset's installed version has not been independently read in this inspection.

## Source-supported explanation
On inspected Production HEAD `9c1d4fca90692fae63b309e47c07dc61bdc0927e`, `AndroidUpdateManager` hides the update banner when the latest public release `versionCode` is less than or equal to the installed package `versionCode`. Therefore, if the handset has already installed v1.0.16 (versionCode 16), the missing banner is expected because no newer public release exists. This remains conditional, not a handset-confirmed diagnosis.

## Important release distinction
PR #245 was merged at `9c1d4fca90692fae63b309e47c07dc61bdc0927e` and changed only `.github/workflows/catalog-download-visual.yml` to validate the existing immutable v1.0.16 release. It did not change Android application source, rebuild an APK, create a new release, or change the release asset. No newer public Android release exists in GitHub Releases at this checkpoint. The link above is the latest verified APK; it is not a newly modified APK.

## Reused evidence — no repeat tests
- PR #245 CI run `48622136415`: SUCCESS.
- PR #245 visual acceptance run `48622136288`: SUCCESS.
- Post-merge Catalog Download Visual Acceptance run `48622510569`: SUCCESS; artifact `16445155533`.
- Browser-clicked APK and Android share fallback matched the immutable APK SHA-256 above.
- Exact Production HEAD checks: AI Council CI `48622510530`, HOTFIX164.15 `48622510601`, HOTFIX164.16 `48622510437`, HOTFIX164.17 `48622510355`: SUCCESS.
- Controlled Account run `48622510370`: workflow execution SUCCESS; internal report classification remains `PARTIAL_UNVERIFIED`.
- No successful test was repeated in this follow-up.

## Continuity and authorization
- Mandatory read order followed: Continuity Protocol, Current State, Baseline, latest Issue #79 comment, then live Production/release refs.
- Latest Issue #79 comment before this report: `7597541332`.
- The existing `AI Council Daily Progress` automation (`6b13ea528fa081918aa532e69c381463`) is enabled, DAILY / Asia-Riyadh, report-only. Its current prompt already enforces the user's nine anti-repeat/authorization/delta-only rules and three-layer evidence policy; its schedule was not changed.
- No Production source, APK, release, signing identity, Worker, Cloudflare, Supabase, secret, permission, billing, account setting or user data was changed.
- No workflow was dispatched/rerun; no provider API calls or paid operations occurred. Strict $0 preserved.
- No personal-memory write is claimed; GitHub is the durable project record.
- Owner release decision remains `PUBLIC BETA — GO`. No closed gate was reopened.
