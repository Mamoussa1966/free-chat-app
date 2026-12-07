# AI Council — Phase 4 Automated Evidence Assessment Acceptance

**Date:** 2026-12-07  
**PR:** [#178 — automate Phase 4 evidence assessment](https://github.com/Mamoussa1966/free-chat-app/pull/178)  
**Production branch:** `gitops-v0.4-final`  
**Previous Production SHA:** `083bd6b80e07142d23b9fdbeed8f1a2ac60ec46c`  
**Tested feature head:** `9853e1509de223c659f4ca9c8905edca97a17bc8`  
**Squash merge / verified Production HEAD:** `13f0224110b6e61a347ed976484897bc1d6488e5`  
**Merged at:** `2026-12-07T10:39:14Z`

## Delivered behavior

Phase 4 replaces Phase 3's human-review queue with a deterministic, automatic evidence-classification stage. It runs over the already-existing Request dossier whenever the selected existing Request dossier is built; it does not require a separate human adjudication step.

The rule engine classifies:
- exact normalized-text recurrence across multiple providers;
- provider-unique statements that lack exact cross-provider corroboration;
- text that appears in only one of the compared rounds;
- citation URL presence in the already-sanitized source index.

The dossier now uses schema `ai-council-integrated-evidence-dossier/v2` and embeds an independently SHA-256-sealed automated assessment (`ai-council-automated-evidence-assessment/v1`). The interface no longer displays the human-review queue or requests a human verdict; it displays and exports the automatic classifications. Unknown Request IDs fail closed.

## Exact feature-head checks — `9853e1509de223c659f4ca9c8905edca97a17bc8`

- AI Council CI / regression and release package, PR run [#47801799332](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47801799332): SUCCESS, **1,247 passed / 3 skipped**; release candidate ZIP, detached checksum, and archive integrity passed. Artifact `16050518856`.
- AI Council CI push [#47801788771](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47801788771): SUCCESS.
- Mobile UI and Auth browser acceptance [#47801799121](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47801799121): SUCCESS; phone viewport and nested login/encrypted restore/account-switching jobs both SUCCESS.
- Voice virtual-microphone browser smoke [#47801799189](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47801799189): SUCCESS.
- Isolated local Supabase RLS/two-account isolation [#47801799142](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47801799142): SUCCESS; local stack startup, migrations, RLS tests, and teardown all succeeded.
- Dependabot Python Compatibility was SKIPPED by its configured condition.

The first feature-head CI attempt exposed one test-only missing `hashlib` import. That import was corrected in the final tested head above. The failed earlier attempt is not used as final acceptance evidence.

## Exact Production merge-SHA checks — `13f0224110b6e61a347ed976484897bc1d6488e5`

- AI Council CI [#47802284397](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47802284397): SUCCESS, **1,247 passed / 3 skipped**; release package, detached checksum, ZIP round-trip and artifact upload passed. Artifact `16051542362`.
- Mobile phone-viewport acceptance [#47802284600](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47802284600): SUCCESS. The nested Auth job was SKIPPED on this push event; feature-head PR Auth acceptance above is SUCCESS.
- Voice virtual-microphone smoke [#47802284480](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47802284480): SUCCESS, 2 passed.
- HOTFIX164.15 regression/final closure [#47802284579](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47802284579): SUCCESS, production-core gate PASS, version contract PASS, 1,247 passed / 3 skipped. Publish-after-final-closure step SKIPPED; this does not indicate a Worker deployment.
- HOTFIX164.16 Bridge runtime evidence [#47802284841](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47802284841): SUCCESS, production-core and scope guards PASS, 1,247 passed / 3 skipped.
- HOTFIX164.17 per-Request Bridge proof [#47802284719](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47802284719): SUCCESS, production-core and scope guards PASS, 1,247 passed / 3 skipped.

GitHub PR #178 is CLOSED / MERGED. The protected `gitops-v0.4-final` branch was independently re-read and matches merge SHA `13f0224110b6e61a347ed976484897bc1d6488e5` exactly.

## Separate Cloudflare / Controlled Account observation

The read-only Controlled Account workflow [#47802284801](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47802284801) completed execution SUCCESS, but its internal evidence classification is **`PARTIAL_UNVERIFIED`**, not PASS. Report SHA-256: `7fe32d323293d7c1d1a2b34fbc2c4c3c5d0dd0dbfee114e10820bec537d86623`; GitHub artifact `16051597025`, artifact digest `sha256:3076e9ace9eea1a6e4bf9b36c173fce6fd95fb197f928b837dc6e3530089430f`.

Do not infer zero usage or zero cost from missing/inaccessible Cloudflare Workers AI analytics or Billable Usage records. This Phase 4 change does not resolve those independent Cloudflare evidence residuals.

## Cost, safety, and deployment boundary

- Deterministic standard-library processing only; no LLM or local-model inference.
- Provider/API calls: 0; network requests from Phase 4: 0; billing probes from Phase 4: 0.
- Database writes: 0; new Message/Request/Round records: 0.
- No Production DB/Auth/RLS, secret, permission, billing, Cloudflare Worker, or account-setting mutation occurred.
- No Cloudflare Worker source file changed and no Worker deployment is claimed.
- Production source promotion is proven by the exact protected Git branch SHA. A new owner-supplied live Streamlit process attestation for `13f0224110b6e61a347ed976484897bc1d6488e5` has not been supplied; do not reuse the prior runtime attestation for SHA `083bd6b...` as proof of the new running process.

## Interpretation limits

The automatic classifications are evidence-pattern labels, not factual verdicts:
- exact text recurrence does not prove semantic agreement or truth;
- unique text does not prove falsity;
- cross-round variation is not automatically a contradiction;
- a citation URL is noted as present but is not opened or verified.

## Anti-repeat

PR #178 and all listed exact-head checks are complete. Do not recreate the PR or rerun these successful tests without a relevant source/configuration change or concrete regression. Do not reopen the closed Phase 1–3 gates. Retain the separate Cloudflare `PARTIAL_UNVERIFIED` status and the unverified live Streamlit process identity as distinct facts.
