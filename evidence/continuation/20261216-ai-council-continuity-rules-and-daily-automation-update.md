# AI Council — Operating continuity rules and daily follow-up update

Date: 2026-12-16
Repository: `Mamoussa1966/free-chat-app`
Evidence branch: `evidence/acceptance/20261216-pr314-runtime-dom-closure`
Production branch: `gitops-v0.4-final`

## Purpose

This report records the owner's mandatory continuation protocol and confirms the existing daily AI Council progress automation was updated. The change is documentation and automation-instruction only. It does not modify application source, Production, workflow configuration, account settings, or the existing daily schedule.

## Mandatory session-start order

Every interactive continuation and every daily report must follow this exact order:

1. Read `evidence/continuation/AI_COUNCIL_CONTINUITY_PROTOCOL.md`.
2. Read `evidence/continuation/AI_COUNCIL_CURRENT_STATE.json`; extract the active scope, owner-action ledger, gate state, no-repeat guards, and exact evidence IDs.
3. Read `docs/AI_COUNCIL_AUTHORITATIVE_ACCEPTANCE_BASELINE_2026-11-30.md`.
4. Read Issue #79 comments and identify the newest actual owner/project comment by timestamp and ID.
5. Read the live protected Production branch HEAD; inspect relevant open PRs, reviews/review threads, and CI/workflow results bound to relevant SHAs.
6. Review already-recorded Cloudflare/account evidence. Do not rerun a read merely to refresh its timestamp; inspect only a newer existing report or material new evidence.
7. Check the owner-action ledger and recent conversation context before proposing an action.

## Nine non-negotiable operating rules

1. Do not reopen a CLOSED/PASS gate unless new authoritative, scope-matching regression evidence exists or the owner explicitly requests reopening.
2. Do not ask again for information, screenshots, files, logs, IDs, SHAs, versions, settings, or decisions already supplied for the same scope.
3. Do not rerun successful tests without a concrete technical reason: relevant source/config/input change, failed gate requiring correction, or reproducible regression. A newer timestamp alone is not a reason.
4. Do not present unrelated historical PRs, superseded findings, old failures, closed gates, or completed work as pending.
5. Do not turn old history into current action items.
6. Do not mutate Production, merge, deploy, publish/rebuild an APK, dispatch/rerun workflows, or change DB/Auth/RLS, Worker/traffic, billing, secrets, permissions, DNS/TLS, or account settings without explicit authorization for that exact bounded operation and target.
7. Report only material deltas since the latest synchronized checkpoint.
8. Preserve exact PR/commit/Production SHA, workflow/run/job/artifact, release/version, signer, and SHA-256 identifiers; retain provenance and distinguish owner-attested from independently verified evidence.
9. Keep the strict `$0` policy; never infer PASS, Free plan, zero charges, or successful deployment from missing data, HTTP 403/404, empty rows, or workflow-level SUCCESS alone.

## Three evidence levels

1. **Personal continuity:** preserve important results and decisions only when a genuine supported memory operation is available and confirmed. Never claim a personal-memory write unless it actually succeeded.
2. **Permanent GitHub records:** for each material owner-authorized delta, synchronize the authoritative Baseline, Current State JSON, and one matching newest Issue #79 comment.
3. **Standalone report:** retain a separate report bound to the exact inspected Production commit, with SHA-256 and a `.sha256` sidecar; link it from Baseline and Issue #79. Record evidence-only commits separately from Production commits.

GitHub Baseline, Current State, Continuity Protocol, Issue #79, and SHA-bound reports remain the controlling durable project record. Personal continuity is supplemental.

## Existing daily automation updated

- Automation: `AI Council Daily Progress`.
- Automation ID: `6b13ea528fa081918aa532e69c381463`.
- Updated: `2026-12-16T11:02:42.987511Z`.
- New instruction set: mandatory ordered reads, no gate reopening, no repeated information requests, no unjustified retesting, no historic backlog, exact-operation Production authorization, delta-only reporting, evidence provenance, Cloudflare evidence reuse, and the three evidence levels.
- Schedule preserved: DAILY, `Asia/Riyadh`, flexible timing; existing task remains enabled and report-only. Next scheduled occurrence returned by the automation service: `2026-12-17T09:00:00+03:00`.
- No schedule, cadence, timezone, thread mode, or enabled-state change.
- The automation itself remains read-only/report-only: it does not write GitHub, update memory, create PRs, dispatch workflows, or mutate user data.

## Current project anchor retained

- Production `gitops-v0.4-final` HEAD: `17af0bf29b70543fd2424293fda1513eb648d7cc`.
- PR #316: CLOSED / MERGED.
- Public owner-signed Android release: `android-v1.0.37`, release ID `484627695`.
- APK SHA-256: `155908540222e4cd78f48763bd952e479ac6a749e8f7732fae189fce2ad09840`.
- Android 15 Production in-place upgrade job #153347255683: SUCCESS; startup and post-refresh legacy Toast probes are both `ABSENT`.
- The owner confirmed the old message disappeared on the physical handset. This is owner-attested; the confirmation did not independently expose the installed package versionCode.
- The specific Android Toast issue is CLOSED. Do not ask again for a screenshot, version read, install, or retest unless the owner reports a concrete recurrence.
- Exact merge-SHA checks remain successful: AI Council CI #49775841365; Catalog Visual #49775841382; HOTFIX164.15 #49775841375; HOTFIX164.16 #49775841416; HOTFIX164.17 #49775841617. Do not rerun absent a technical trigger.
- Owner release decision remains `PUBLIC BETA — GO`; G9 remains `CLOSED — PASS WITH RECORDED RESIDUALS`.
- Hosted Streamlit Runtime identity remains separately `NOT_PROVEN`.
- Latest recorded Cloudflare account evidence remains `PARTIAL_UNVERIFIED`; no new read was performed and no zero-cost inference is made.

## Change/safety classification

This task changed the existing daily automation prompt and adds evidence-branch documentation only. No Production branch/source mutation, merge, deployment, APK build/publication, CI/emulator rerun, workflow dispatch, provider API/inference, paid operation, Cloudflare/Worker/account mutation, secret/permission/billing/DNS/TLS change, Production Auth/RLS/database write, or user-data mutation occurred.

Automation update success was explicitly returned by the task service. GitHub evidence synchronization is tracked separately by the evidence commit and Issue #79 comment; neither constitutes a Production change.
