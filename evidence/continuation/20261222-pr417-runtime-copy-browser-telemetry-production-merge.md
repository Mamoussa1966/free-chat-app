# PR #417 — browser startup telemetry copy handoff repair and Production merge

Date: 2026-12-22 (Asia/Riyadh)
Repository: `Mamoussa1966/free-chat-app`
Production branch: `gitops-v0.4-final`

## Owner's live evidence on predecessor SHA

The owner supplied an authenticated Runtime Identity report for Production SHA `d277244ec935f53d085ac826ec5110df29fe9668`:
- `git_rev_parse_HEAD`, observed commit exactly matched the protected Production ref.
- HOTFIX123 Release Identity PASS; frozen Provider `V22.1-HOTFIX123.2-SINGLE-REQUEST-DETERMINISM-LIVE-CASCADE`; Runtime Match=True.
- Complete source bundle; public runtime probe PASS/matched the attestation.
- Startup metrics were now retained through Auth restore: `script_run_count=4`; first script-entry timestamp present.
- Relevant measurements: module import 0.3772s; module-ready→first `run_app()` entry 29.106s; process birth→module import 94.499s; process birth→first `run_app()` entry 123.984s; Auth gate aggregate 0.0246s; Recovery readiness 1.2862s; session revalidation 0.0s; history DEFERRED; room shell render 0.0874s; first room shell→title render call 0.1059s; runtime-attestation rebuild 0.0098s.
- Browser telemetry was still `NOT_AVAILABLE`, so navigation→first app-shell/title timing was not yet measurable from the copied report.

## Root cause and correction

PR #416 moved the browser startup observer from `st.components.v1.html` into the main app document using `st.html(..., unsafe_allow_javascript=True)`. However, the advanced Runtime Identity copy button remained in an iframe-backed `st.components.v1.html` and attempted to read the observer via `window.top.__aiCouncilStartupTelemetry`. The owner report's `Browser startup telemetry JSON` therefore returned the `NOT_AVAILABLE` sentinel.

PR #417 corrected the context mismatch:
- Render the small, source-controlled diagnostics copy fragment with `st.html(..., unsafe_allow_javascript=True)`, in the same app document as the observer.
- Read `window.__aiCouncilStartupTelemetry` directly; no parent/iframe access.
- Wrap script code in an IIFE and use a replaceable `button.onclick` handler so Streamlit reruns do not accumulate click listeners.
- Escape `</`, U+2028 and U+2029 in the JSON payload before embedding it in script context.
- Keep the same allowlisted browser fields and existing Clipboard API / textarea fallback. No Auth/session, prompt, conversation, provider, token, cookie or secret data is read by browser telemetry.

## Exact PR and merge provenance

- PR [#417](https://github.com/Mamoussa1966/free-chat-app/pull/417) — CLOSED / MERGED by squash.
- Exact reviewed PR head: `dbd35c1542e31a8348e392f79848d6ce372057b4`.
- Exact PR base / predecessor Production SHA: `d277244ec935f53d085ac826ec5110df29fe9668`.
- Squash merge and directly re-read protected Production HEAD: **`d5bcb82e974443a62c68111e55d7d2392a2d1e5d`**.
- Four changed files: `main.py`, `tests/test_startup_phase_telemetry.py`, `tests/browser/test_mobile_acceptance.py`, `tests/test_council_mobile_ux.py`.
- No review comments or unresolved review threads; PR was marked Ready only after all exact-head checks passed, then merged with expected head SHA protection.

## Exact-head PR validation

On `dbd35c1...`:
- AI Council CI #50932700936 and push CI #50932608247: SUCCESS — **1,590 passed / 3 skipped**; HOTFIX123/frozen identity and Production Core PASS; release ZIP SHA-256 `6edb0358dda4e36193f1c5988c8dc438b6f0ac695dea1535f50ccbb6ed47e162`, sidecar and ZIP integrity PASS.
- Auth login/refresh and encrypted restore/account switching #50932700925: SUCCESS — 2 passed.
- Isolated local Supabase migrations + PostgreSQL RLS/two-account isolation #50932700921: SUCCESS; `supabase db reset --local`, test DB `Result: PASS`, local stack stop SUCCESS.
- Phone/browser runtime-copy same-document acceptance #50932700925: SUCCESS — 2 passed. The test reads the live page's `window.__aiCouncilStartupTelemetry`, verifies the copy button's `ownerDocument.defaultView === window`, clicks it, and asserts the copied allowlisted telemetry exactly equals the page's live telemetry object.
- Voice #50932700875: SUCCESS — 2 passed.
- Public Streamlit shell #50932701137: SUCCESS.
- PR-head hosted-runtime SHA subcheck was SKIPPED as expected for a PR and is not a runtime identity PASS. Supabase Preview was SKIPPED on the PR event.

## Exact Production post-merge validation

On Production SHA `d5bcb82...`:
- AI Council CI #50933186513: SUCCESS — **1,590 passed / 3 skipped**, frozen HOTFIX123 identity, Production Core PASS, release ZIP/SHA sidecar and extracted ZIP round-trip PASS. Candidate ZIP SHA-256: `338c5c39311f3852c8a11ea3e8a4ce821331f27b2c33b018756edbafa6742c07`.
- HOTFIX164.15 #50933186481: SUCCESS — 1,590 passed / 3 skipped. Conditional publish child #157231119566 remains SKIPPED by the pre-existing strict final-closure evidence condition.
- HOTFIX164.16 #50933186437: SUCCESS — 1,590 passed / 3 skipped; ZIP round-trip PASS.
- HOTFIX164.17 #50933186408: SUCCESS — 1,590 passed / 3 skipped; Production Core and ZIP/SHA PASS.
- Mobile #50933186476: SUCCESS — 2 passed.
- Voice #50933186458: SUCCESS — 2 passed.
- Supabase Preview check #157230762041: SUCCESS.
- Existing Cloudflare Workers Builds integration #157230643760: SUCCESS; no Worker source/configuration or account mutation.
- Read-only Production Status Report #50933418559: workflow SUCCESS; report classification WARN is due historical workflow failures. It reports current commit CI PASS and zero AI Council CI failures in the last 30 days. Provider API calls=0; repository mutations by the report=0.
- Post-merge anonymous Runtime Identity workflow #50933186551 remains IN_PROGRESS at the live deploy/source SHA observation step in this checkpoint. No hosted-runtime PASS is claimed yet.

## Performance interpretation and next proof

The owner’s `29.106s` module-ready→first-script-entry and `94.499s` process-birth→module-import are distinct execution-boundary measurements, not Auth or saved-conversation load times. Auth is 0.0246s aggregate, recovery readiness 1.2862s, session revalidation 0.0s, history is deferred, room shell render 0.0874s and title render-call 0.1059s. In the checked-in `app.py`, Streamlit page config precedes `from main import run_app`, followed directly by `run_app()`; `main.py` marks module-ready immediately before its standalone `run_app()` entry guard. There is no explicit application Auth/storage/provider work between those markers. This points to a Streamlit/script-runner/hosting scheduling boundary for the 29.106s interval, but does not independently prove the cause or user-visible latency.

PR #417 repairs the copy transport so the next owner-authenticated Runtime Identity report can provide the actual browser navigation→first shell/title timing. It does **not** prove a numeric speed gain. After the already-running deployment check settles, one fresh read-only copy report from the signed-in app must show exact checkout `d5bcb82e974443a62c68111e55d7d2392a2d1e5d`, Runtime Match, complete source bundle, public probe PASS/match, positive startup run count, and browser telemetry where `status` is absent and both shell/title markers are not PENDING. Do not repeat the known anonymous observer, manually reboot Streamlit, send a provider Request, or weaken a security gate.

## Safety and cost

The only Production mutation was the owner-authorized squash merge of PR #417. Strict $0 / no paid fallback remains. No provider inference/API calls, Production conversation/database writes, Auth/RLS/schema/migration changes, secrets, billing, permissions, Cloudflare account/Worker/route/traffic changes or manual hosting reboot occurred. Conversation integrity and canonical Message→Request→Round persistence remain unchanged.
