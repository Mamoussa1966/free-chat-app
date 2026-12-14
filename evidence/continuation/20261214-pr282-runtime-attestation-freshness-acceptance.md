# AI Council — PR #282 runtime attestation freshness fix

**Date:** 2026-12-14  
**Repository:** Mamoussa1966/free-chat-app  
**Production branch:** gitops-v0.4-final  
**Scope:** Runtime deployment-attestation freshness only; no UI, provider, routing, database, Android, or Cloudflare changes.

## Root cause

`run_app()` retained `_hotfix16430_runtime_attestation` in `st.session_state`. Before this correction it refreshed the report only when it was missing, lacked process-start metadata, or its PID differed from the current worker PID. It did not compare the saved Git commit or source-bundle digest with the currently checked-out files.

A Streamlit session can survive a script rerun while the same Python worker PID remains alive. If the checked-out source changes during that process lifetime, the UI can therefore retain a previous runtime SHA. This is a confirmed defect in the freshness predicate; it is **not** evidence that the currently hosted Streamlit process was observed serving a stale commit.

## Bounded correction

- Added `runtime_attestation_matches_current_checkout()` in `hotfix16430_deployment_attestation.py`.
- A cached attestation is reusable only when its process ID and process-start evidence remain valid, the current Git HEAD and its source are identical to the attested values, the required source bundle is complete, and its freshly calculated SHA-256 equals the attested source-bundle hash.
- `main.py::run_app()` now rebuilds the read-only runtime attestation whenever any of those conditions fail.
- Added regression tests for a changed Git HEAD with the same PID and for changed source bytes/source-bundle hash with the same PID and Git HEAD.
- The comparison uses only local Git metadata and file reads/hashes. It makes no network or provider calls.

## Production promotion

- PR #282: https://github.com/Mamoussa1966/free-chat-app/pull/282
- Base Production before change: `6513e455f73e3cca05dd6a2f9bba335c3cc8dd30`
- Feature head: `5f760c0a61c720ccaf01624fd4f6efefed4be353`
- Squash merge / verified Production HEAD: `0bdf017bf38fd16da09b7290473f431d42c407c7`
- PR #282 is CLOSED / MERGED. A fresh read of `gitops-v0.4-final` returned the exact merge SHA.
- Changed files only: `main.py`, `hotfix16430_deployment_attestation.py`, `tests/test_hotfix16430_deployment_attestation.py` (3 files; 116 additions / 17 deletions).

## Exact feature-head acceptance

All required PR-head checks completed successfully on feature head `5f760c0a61c720ccaf01624fd4f6efefed4be353`:

- AI Council CI #49249588267: SUCCESS — 1,331 passed / 3 skipped; release candidate ZIP and SHA-256 sidecar verified. Artifact #16733260811; artifact digest `sha256:e2e956b45db5ed2dfc939ac9035f384bc020bcf24441f1784d53bed38f5cc947`; candidate ZIP SHA-256 `a6baf09443df7e891ede8b2a5200a1c64cd95bfb2a83c294eecb03657ab060bb`.
- Mobile UI #49249588458: SUCCESS — phone viewport and Auth browser acceptance completed successfully.
- Voice #49249588495: SUCCESS — 2 passed.
- Isolated local Supabase RLS #49249588128: SUCCESS — migrations and RLS tests passed; the local stack was stopped.
- Dependabot Python Compatibility #49249588260: SKIPPED by workflow conditions (not a failure).

## Exact Production post-merge acceptance

All six relevant Production push workflows completed SUCCESS on exact merge SHA `0bdf017bf38fd16da09b7290473f431d42c407c7`:

- AI Council CI #49250017414: SUCCESS — 1,331 passed / 3 skipped. Artifact #16732598442; digest `sha256:fa09973afba8a0b4c29dd550c58db154beeab518034f5f9982454d8f5ebaf837`; candidate ZIP SHA-256 `62e3f1e6339f4417d03b2e84bc26676dde19bcc8a52312357531c75a8173c63e`.
- Mobile UI #49250017377: SUCCESS — real Council phone viewport passed; the Auth sub-job was skipped by its post-merge workflow condition.
- Voice #49250017406: SUCCESS.
- HOTFIX164.15 #49250017416: SUCCESS — release validator and full regression/ZIP round-trip passed; publication-only job skipped by the final-closure condition.
- HOTFIX164.16 #49250017435: SUCCESS — 1,331 passed / 3 skipped; artifact #16733685370, digest `sha256:666fb0e108ecf93616e6bb285da794627871b52504dc1de84826120ed0a05d0d`.
- HOTFIX164.17 #49250017502: SUCCESS — 1,331 passed / 3 skipped; artifact #16733088413, digest `sha256:c0583d2bcc6a8d26601d61ef886ed9b2fffe1e7cdd8742ae7952e2cdacd6082f`.

## Proof boundary — hosted Streamlit runtime

Production source and exact-SHA CI are verified. They do not independently prove that the hosted Streamlit process has loaded `0bdf017bf38fd16da09b7290473f431d42c407c7`.

A post-merge attempt to open the public Streamlit root and `/healthz` through the available web fetcher returned “URL is not accessible”; this is a fetch-layer limitation, not evidence of application failure. No Cloudflare Worker operation is needed to update or attest the Streamlit application source.

The existing app already exposes a read-only `🛠️ معلومات الإصدار والتشغيل (متقدم)` section with a full runtime-report copy control. A fresh report from the currently serving process is the single remaining evidence item needed to compare its observed Git SHA and source-bundle SHA-256 with this Production HEAD. No screenshot, Cloudflare dashboard action, API call, or secret disclosure is required.

## Safety and release boundary

- Strict $0; no paid API/provider, inference, metered browser automation, or paid operation.
- No provider/API calls, production Message/Request/Round/Bridge records, Supabase Production database/Auth/RLS changes, or user-data mutations.
- No Worker/Cloudflare deployment, settings, traffic, secrets, permissions, billing, DNS, or TLS changes.
- Android remains v1.0.24. No APK, signing key, release tag, or Android package change.
- Owner decision remains `PUBLIC BETA — GO`; G9 remains `CLOSED — PASS WITH RECORDED RESIDUALS`; no closed gate was reopened.
