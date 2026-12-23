# AI Council — Mandatory Session Continuity Gate

**Status: REQUIRED before every project action or continuation.**  
**Scope:** all AI Council engineering, review, testing, evidence, PR, merge and deployment work.

This gate exists so project continuity is determined from current repository evidence, not from model memory, old chat summaries, issue bodies, or assumptions. A new chat/session is not an exception.

## Latest project-state reconciliation — 2026-12-24 (after PR #452)

- Owner-pinned Acceptance Baseline commit/blob re-read and matched: `0d636f59ba8a79bbe011a4d68d4ba733fda3c646` / `0c2958a4c6886a5a169c68c131cd087067b50284`.
- Latest Issue #79 status: [#8012124677](https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-8012124677).
- Production `gitops-v0.4-final` directly verified: `868c13f811f5cc03eb0b3946f80d9ff6d14d09fb`, PR #452 squash merge.
- PR #452 exact tested head `d2fd284087af9422733a83e4f83c74b7d679329f`: AI Council CI 1,647 passed / 3 skipped; Auth encrypted restore/account switching, phone viewport, Voice, public Streamlit shell and RLS two-account isolation passed on that exact PR head.
- PR #452 review submissions and unresolved review threads: none. PR #451 Groq Chairman TPM optimization was CLOSED / UNMERGED as superseded.
- Exact Production post-merge AI Council CI #51458255152, mobile #51458255179, Voice #51458255103, HOTFIX164.15 #51458255184, HOTFIX164.16 #51458255241 and HOTFIX164.17 #51458255277 completed SUCCESS. Existing Cloudflare canary build #159016942105 completed SUCCESS without a Cloudflare configuration change.
- Live Runtime Identity #51458255207 remains IN_PROGRESS / NOT_VERIFIED at this checkpoint. The old owner report is bound to `59d41bb...` and cannot prove new SHA `868c13f...`.
- Gemini is now the exclusive Chairman engine. Existing Free-tier credential/model gates, Gemini 420-second timeout, 8,192-token cap, MEDIUM reasoning, strict JSON Schema, one invocation and one-Round persistence lifecycle remain intact. Groq remains an eligible participant only; no silent Chairman substitution is allowed.
- Strict $0, Auth/session/recovery, RLS, persisted conversation, Message→Request→Round, Cloudflare G9 and other closed gates remain protected.

## Required final gates
- Do not claim deployment closure until live Runtime Identity/source-bundle matches `868c13f...`.
- Do not claim live Chairman success or latency until one owner-authenticated request on that exact deployed SHA produces one Gemini Chairman invocation, natural completion, READY, one Round and durable Request/Round checkpoints.
- Do not invoke paid APIs, retries, Paid fallback or Local Engine. Do not mutate secrets, billing, credentials, permissions, Auth/RLS settings, Supabase production data, Cloudflare Worker configuration or hosting settings.

---

## Historical reconciliation retained below for audit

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
