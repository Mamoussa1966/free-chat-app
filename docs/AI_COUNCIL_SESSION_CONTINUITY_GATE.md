# AI Council — Mandatory Session Continuity Gate

**Status: REQUIRED before every project action or continuation.**  
**Scope:** all AI Council engineering, review, testing, evidence, PR, merge and deployment work.

This gate exists so project continuity is determined from current repository evidence, not from model memory, old chat summaries, issue bodies, or assumptions. A new chat/session is not an exception.

## Latest project-state reconciliation — 2026-12-24

- Owner-pinned Acceptance Baseline was re-read at commit `0d636f59ba8a79bbe011a4d68d4ba733fda3c646`; file blob `0c2958a4c6886a5a169c68c131cd087067b50284` matches.
- Latest Issue #79 status pointer: [#8010779645](https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-8010779645). Detailed root-cause forensic record: [#8010458001](https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-8010458001).
- Production `gitops-v0.4-final` directly verified: `59d41bbd4ca9ef25361fa90aa99e73e8b4313d3f`; this is PR #450's squash merge.
- PR #450 exact tested head `d8295fd7c959f1591771b3b42def2acfc67be5a8`; full PR CI 1,646 passed / 3 skipped; Auth encrypted restore/account switching, phone viewport, Voice and two-account RLS passed. Review submissions and unresolved review threads were empty.
- Exact Production post-merge AI Council CI #51449567361, HOTFIX164.15 #51449567870, HOTFIX164.16 #51449567726, HOTFIX164.17 #51449567337, phone viewport #51449567296, Voice #51449567642, and read-only Production Status Report #51449817412 all completed SUCCESS. HOTFIX164.15 publication was intentionally SKIPPED by closure condition.
- A second exact-Production push AI Council CI #51449917083 also completed SUCCESS (1,646 passed / 3 skipped; candidate ZIP SHA-256 `f2a536af68839eb18fedfa99baad96e26211cda32f5cde3a0fb98ef4532080b9`; ZIP/SHA round-trip PASS; live deployment closure explicitly remains false).
- Live Runtime Identity run #51449567400 remains **IN_PROGRESS / NOT_VERIFIED** at this snapshot. The anonymous browser step had not yet completed verification of live Git HEAD/source bundle. A previous owner in-app report was bound to old Production SHA `925f5d8230f8c6ee64df7406f364ff3d42f31332`; it cannot be carried forward to `59d41bb...`.
- Strict $0 policy and Auth/session/recovery/RLS/Message→Request→Round invariants remain unchanged. No secrets, provider config, billing, hosting, Worker, Supabase data/schema or permissions were modified.

## Chairman false-overlap correction — PR #450 MERGED

- Production Request `76da5e377c0d406ea37ffa2897c7f09d` selected Gemini and Cloudflare; both produced real runtime execution events. Groq's same-Request row was `NOT_EXECUTED`, `dispatch_accepted=false`, empty model and zero runtime execution events.
- PR #444 introduced a lower-level overlap check that counted all same-Request result rows, including the Groq placeholder, and therefore falsely blocked Chairman with invocation_count=0. PR #449's pre-allocation guard did not fix this runtime-level false positive.
- PR #450 now uses the canonical runtime execution event predicate for Chairman overlap defense-in-depth and request metrics. Genuine provider calls that started—including failed attempts—still block same-provider reuse; unexecuted placeholders do not.
- Groq remains the default verified-Free Chairman at 60 seconds; explicit Gemini has a separate finite 420-second budget. No second round, retries, paid fallback or Local Engine was introduced. Participant Bridge ordering remains sequential.
- Live Chairman latency remains **NOT_MEASURED**; the prior Chairman was blocked before invocation. Do not claim live resolution until a post-deploy owner-authenticated Request proves exactly one Chairman invocation, natural completion, READY and durable one-Round checkpoints.
- The owner-provided browser telemetry v5 sample and Request timings on old SHA `925f5d8...` remain historical. Do not label them as measurements from `59d41bb...`.

## 1. Hard stop before work

Before inspecting source for a proposed change, editing files, creating a branch/PR, requesting owner action, merging, or deploying:

1. Read the owner-pinned Acceptance Baseline from the exact immutable commit recorded below or from the newer owner-designated baseline. Verify both the commit SHA and file blob SHA. Do not substitute an older baseline copied into the production branch.
2. Read **all available Issue #79 comments** and select the newest by `created_at`; read its full body. The issue description/body is historical context only and is never a substitute for its newest comment.
3. Read the production branch ref directly from GitHub (`gitops-v0.4-final`) and record its exact current commit SHA. Never infer production HEAD from a previous response, a PR merge message, an Android release, or a runtime attestation.
4. List every currently open PR. For each PR relevant to the intended files or behavior, inspect base/head SHAs, state, draft status, diff, review submissions, unresolved review threads, and exact-head checks. Identify closed/unmerged experiments and superseded PRs so they are not repeated.
5. Read the latest relevant CI runs bound to the exact production SHA and the latest read-only Runtime Identity and Cloudflare evidence. Keep CI success, artifact integrity, runtime identity, deployment, traffic, billing and performance as separate claims. Do not reopen a closed acceptance gate without new evidence or an owner request.
6. Reconcile the above with `docs/AI_COUNCIL_CURRENT_STATE.md`. Update that file only from evidence actually fetched; preserve prior IDs, SHAs, run IDs, version IDs and evidence hashes.

**If any required source cannot be read or its identity cannot be verified, stop implementation and mark that item `NOT_VERIFIED`.** Do not silently fall back to memory, an old comment, a guessed path, or an unverified runtime. Do not ask the owner to repeat information already present in GitHub.

## 2. Required preflight record on every production-bound PR

Every PR targeting `gitops-v0.4-final` must use `.github/pull_request_template.md` and contain the exact marker and all required fields. The required CI job validates the record and validates that its recorded PR-head SHA equals the actual event head SHA.

The required fields record:
- immutable Acceptance Baseline commit and blob;
- newest Issue #79 comment ID and URL;
- directly inspected production HEAD;
- review of open PRs, relevant reviews/threads and exact-head checks;
- review of latest Runtime Identity and Cloudflare evidence;
- review of closed/superseded experiments;
- acknowledgement of zero-cost, Auth/session/RLS, persistence and Message→Request→Round invariants;
- exact PR head SHA and the need for post-merge runtime verification.

A blank, placeholder, stale-format, malformed, or mismatched field fails the existing required `CI / regression-and-package` check. The workflow does not grant credentials, call external providers, or read secrets.

## 3. Execution and release rules

- Evidence first; implementation second. No speculative PR when the current evidence does not establish a root cause or measurable benefit.
- Test the final exact PR head. A test on an earlier head does not qualify after another push.
- Review the complete diff for scope creep, privacy, injection, security and regressions. Do not merge while required CI is pending/failed, unresolved review threads remain, or the candidate's exact-head identity is uncertain.
- A successful merge is not proof of deployment. After merge, re-read production HEAD, verify the exact commit's CI, and obtain fresh app-generated Runtime Identity/source-bundle evidence. Record unavailable evidence as `NOT_PROVEN` / `NOT_VERIFIED`.
- Deployment is complete only when the live application identity is bound to the production commit. Do not claim the application updated merely because GitHub shows a merge.
- Do not rerun passed tests without a source/configuration change, material evidence gap, or concrete regression.

## 4. Non-negotiable invariants

The gate may not be bypassed for speed or convenience. Preserve:
- the strict **$0** policy; no paid APIs, paid fallback, paid runner, billing change, or unapproved provider call;
- recovery-first handling, PKCE/OAuth validation, Fernet-encrypted browser sessions, Auth `/user` revalidation, refresh-token rotation, logout and account-switch isolation;
- RLS and cross-account isolation;
- persisted conversation integrity and continuity, backup/restore guarantees, and the complete Message→Request→Round lifecycle;
- Cloudflare G9 and every other closed gate unless new evidence or an explicit owner request justifies reopening it;
- secrets, permissions, production data, hosting, Worker configuration and billing remain unchanged unless the owner gives specific authorization for that exact change.

## 5. Authoritative pointers

- Repository: `Mamoussa1966/free-chat-app`
- Production branch: `gitops-v0.4-final`
- Owner-pinned Acceptance Baseline commit: `0d636f59ba8a79bbe011a4d68d4ba733fda3c646`
- Acceptance Baseline file blob: `0c2958a4c6886a5a169c68c131cd087067b50284`
- Baseline path: `docs/AI_COUNCIL_AUTHORITATIVE_ACCEPTANCE_BASELINE_2026-11-30.md`
- Latest verified continuation pointer at this snapshot: Issue #79 comment `8006209217` (2026-12-23 status reconciliation).
- Raw owner-provided Runtime Identity report: Issue #79 comment `8005884518` (2026-12-23). It is retained in GitHub; retrieve it directly and do not ask the owner to paste it again while the comment remains available.
- Production HEAD last directly recorded with that report: `20ec6c5c213952c250dfb400030356db481eec72`. Re-fetch the live branch ref at every continuation.
- Owner report records HOTFIX123 PASS, Runtime Match=True, public probe PASS, complete `hotfix164.30-deployment-source-attestation/v1` source bundle, module SHA `a990f2af935c31556598c39d0838def90b4bbdd43e918ddf392bf6e54baf8e29`, source bundle SHA `28c88cc3c29d58b28adad34a886374f8c827ad4d4b3da55746da9f71f75135b6`, and public probe bundle SHA `44626184852b474a3eb303402700976b14d356af2cc6f8822cb53820ae6d535b`.
- Runtime CI run `51408052885` failed on both attempts with `RUNTIME_PROBE_SCHEMA_TIMEOUT` despite health HTTP 200; preserve this as a failed anonymous CI probe, separately from the owner-provided in-app Runtime Identity PASS.
- Rolling state: `docs/AI_COUNCIL_CURRENT_STATE.md`
- Enforcement: the preflight validator runs inside the ruleset-required `CI / regression-and-package` job.

When a newer baseline is explicitly designated by the owner, update these pointers and the validator/template/tests in the same reviewed PR. Never silently re-anchor the baseline.


## 6. Retained owner Runtime Identity report — do not request it again

The owner-provided in-app Runtime Identity report is stored in Issue #79 comment [#8005884518](https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-8005884518). The latest status reconciliation is [#8006209217](https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-8006209217). On continuation, retrieve the complete comment from GitHub; do not ask the owner to repaste the report while that comment is available.

The owner report is an authenticated in-app source-identity observation for PID 244 and Production SHA `20ec6c5c213952c250dfb400030356db481eec72`. Its Runtime Match, HOTFIX123 PASS, public probe PASS and complete source bundle are distinct evidence from GitHub Actions Runtime Identity run `51408052885`, whose two anonymous-browser attempts failed to observe the public schema after an HTTP 200 health response. Report both without conflating them.

The reported `642.059s` module-ready→first-session-script interval is not browser/UI startup. Process-global module timestamps and session-scoped Streamlit phase history have different scopes. Use the owner report's sub-second room-shell/composer server phases only as server-side timings; browser navigation→visible composer must be measured independently. Chairman test `8571a32c49ce` remains NOT_PROVEN with zero invocations due provider overlap; do not claim Chairman latency.
