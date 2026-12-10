# Owner follow-up — Android download link and continuity controls
Date: 2026-12-10 (Asia/Riyadh)

## Exact source and package evidence
- Inspected protected Production branch: `gitops-v0.4-final`.
- Exact Production HEAD inspected: `9c1d4fca90692fae63b309e47c07dc61bdc0927e`.
- Latest public, non-draft, non-prerelease Android release verified from GitHub: `android-v1.0.16`, release ID `475969075`, published `2026-12-09T23:40:50Z`.
- Release page: https://github.com/Mamoussa1966/free-chat-app/releases/tag/android-v1.0.16
- Direct APK: https://github.com/Mamoussa1966/free-chat-app/releases/download/android-v1.0.16/app-debug.apk
- APK asset ID: `857780032`; package `com.mamoussa.aicouncil`; version `1.0.16` / versionCode `16`; APK size `2,184,621` bytes.
- APK SHA-256: `fddf284f421055d023cedfaf063b55591740f478d40292814ed57d97d3ad29c0`.
- Owner signing certificate SHA-256: `D5:CB:90:93:17:AB:A2:49:FA:3C:64:BE:5D:21:9E:79:5E:9A:22:88:CE:5C:33:45:61:93:44:27:9C:2E:54:D8`.
- APK build/release source Production commit recorded in Current State: `45739e6dda1137da2a9ddb3f07bd4651c14bf4e0`.
- Current Production HEAD `9c1d4fca...` contains the catalog workflow correction only; it did not rebuild or republish the APK. No release newer than v1.0.16 was found.

## Why the in-app update button can disappear
At inspected Production HEAD `9c1d4fca90692fae63b309e47c07dc61bdc0927e`, `AndroidUpdateManager.java` compares the latest public release versionCode with the installed package. When `releaseVersionCode <= installedVersionCode`, it calls `hideBanner()` and returns. Therefore, if the handset already has v1.0.16 installed, hiding the update banner is expected: there is no newer release to offer. The handset's installed version was not independently read in this check, so this is a code-supported explanation, not a verified statement about that handset.
The owner-facing direct download remains available at the APK link above. No uninstall is prescribed. No APK rebuild, version bump, publication, updater-source change, or Production mutation was performed.

## Reused exact evidence — no repeat tests
- PR #245 merged as Production HEAD `9c1d4fca90692fae63b309e47c07dc61bdc0927e`.
- PR CI run `48622136415`: SUCCESS.
- PR visual acceptance run `48622136288`: SUCCESS.
- Post-merge Catalog Download Visual Acceptance run `48622510569`: SUCCESS.
- Post-merge AI Council CI `48622510530`, HOTFIX164.15 `48622510601`, HOTFIX164.16 `48622510437`, HOTFIX164.17 `48622510355`: SUCCESS on the exact Production HEAD.
- Real download/share-path evidence artifact `16445155533`; browser-clicked APK and Android share fallback both matched the release APK SHA-256 above.
- The read-only Controlled Account workflow `48622510370` executed SUCCESS, while its report classification remained `PARTIAL_UNVERIFIED`; no account-wide Free/$0 conclusion is inferred.
- The v1.0.16 release is immutable. No successful test was repeated in this follow-up.

## Daily continuation policy
The existing enabled `AI Council Daily Progress` automation was updated in place. It remains DAILY / Asia-Riyadh, enabled and report-only; next scheduled run is `2026-12-11T09:00:00+03:00`. Its prompt now explicitly states that any earlier blanket delegation is not authorization for a new Production operation. A current-task authorization must identify the bounded action. A request for a link or records does not authorize APK rebuild/publication/deployment. The prompt continues to require protocol and Current State first, then Baseline and newest Issue #79 comment; no closed-gate reopening, repeated requests, unjustified successful-test reruns, unrelated historical backlog, or non-delta reports.

## Continuity / memory handling
- Production code, APK, release assets, Worker, Cloudflare, Supabase, secrets, permissions, billing and user data were not changed.
- No tests were rerun; existing exact-HEAD evidence was reused.
- Personal-memory write was unavailable in this session; no manual memory update is claimed. Repository records are the durable continuity source.
- Owner release decision remains `PUBLIC BETA — GO`; no unrelated gate was reopened.

