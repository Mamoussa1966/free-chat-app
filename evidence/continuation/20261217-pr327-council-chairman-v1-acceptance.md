# AI Council — PR #327 Council Chairman v1 Production Acceptance

**Date:** 2026-12-17  
**Repository:** `Mamoussa1966/free-chat-app`  
**PR:** [#327 — feat(council): add opt-in Chairman verified synthesis](https://github.com/Mamoussa1966/free-chat-app/pull/327)  
**Final PR head:** `8714221754af1a2ba5977af07aab7fdf0191ddca`  
**Production merge SHA:** `dcce6a056a9115ed7b68c7bf7f5319dc95c2fe37`

## Disposition

PR #327 was squash-merged into protected `gitops-v0.4-final`. GitHub's Production branch ref was reread and exactly matches the merge SHA. The PR is closed/merged.

This is the first shipped milestone of the Council Chairman recommendation. It does not claim every P1–P5 roadmap item is complete, that a live Chairman provider response has already been observed, or that the new Streamlit process SHA has been owner-attested.

## Delivered behavior

Four files changed: `main.py`, `council_chairman.py`, `tests/test_council_chairman.py`, and `docs/AI_COUNCIL_CHAIRMAN_V1_ACCEPTANCE.md`. No Android file or release asset changed.

Chairman v1 is opt-in and OFF by default. The user must select at least two provider seats and explicitly choose the Chairman from already-selected, currently eligible seats supported by v1 (Groq Cloud or Cloudflare Workers AI). The chosen seat is revalidated at execution time against the existing zero-cost gate and exact model allowlist. Exactly one model candidate and at most one provider adapter call are allowed; no retry, fallback, alternate provider, or hidden Request.

The Chairman executes within the same existing Request and final Round, before terminal Round completion. It creates no new Message, Request, Round, conversation, or Bridge. Only successful non-empty provider responses bound to the exact Request are used. The result is saved under the same canonical RequestRecord `synthesis.chairman` and in the durable final-Round checkpoint. Completed-Request idempotency precedes Chairman execution.

The app generates an application-owned source manifest with source IDs, provider/seat/model/Round attribution, and SHA-256 digests of bounded redacted response excerpts. Provider responses are untrusted data; the Chairman has no browser, tools, code execution, account, or external-action capability. Malformed output is `UNSTRUCTURED`; incomplete output or unsupported source IDs is `PARTIAL`. Confidence is qualitative and model-reported, not calibrated. Agreement is not treated as proof. Provider-reported links remain unverified until explicit source verification; local/IP-literal/nonstandard-port links are excluded.

## PR-head checks

Final PR head `8714221754af1a2ba5977af07aab7fdf0191ddca`:

- AI Council CI #50081399409: SUCCESS, **1,391 passed / 3 skipped / 0 failed**; candidate ZIP SHA-256 `694230ce100c42eef2759590980cb428e9355b26caa0c6615061f15da74c521d`.
- Mobile UI and Supabase Auth #50081399445: SUCCESS.
- Voice #50081399425: SUCCESS.
- Isolated local two-account RLS #50081399398: SUCCESS.
- Public Streamlit shell #50081399407: SUCCESS; its anonymous runtime-SHA subjob was skipped, not claimed as PASS.

## Exact Production post-merge checks

The protected branch ref is `dcce6a056a9115ed7b68c7bf7f5319dc95c2fe37`. All exact-merge push checks completed SUCCESS:

- AI Council CI #50081992284: 1,391 passed / 3 skipped; candidate ZIP SHA-256 `890c522d45116ab9e44079991bcc71d428393374fee0cd80a4dcfcaca5b4e141`; artifact #17128437596 digest `3c74a2e74a51c344212713e73ed82f052dc858aea4ef5cd64dc7569961ce6c5d`.
- HOTFIX164.15 #50081992256: SUCCESS, 1,391 passed / 3 skipped; artifact #17130011918 digest `037941b234d1f0619ec4eb47f7652c8af6fb617c74bf6f79b5df6b1b8902d575`.
- HOTFIX164.16 #50081992326: SUCCESS, 1,391 passed / 3 skipped; artifact #17129541644 digest `6d779149a717dd6fc8bf02e8d9ee5dddecd2a9fe373d2d718c947b103e3a97fd`.
- HOTFIX164.17 #50081992209: SUCCESS, 1,391 passed / 3 skipped; artifact #17129087703 digest `d2a8fa6542dceadbf3042f1e8345187b32b8a3e1b0e292cc2798fc209f278d96`.
- Mobile UI #50081992241: SUCCESS.
- Voice #50081992293: SUCCESS.

Production status report #50082223105 completed successfully, with internal classification WARN because it includes historical failures from older feature commits and prior anonymous runtime attempts. Its own output says current-commit CI PASS, CI failures in the last 30 days 0, provider API calls 0, and repository mutations by the report 0. This historical rolling-window WARN is not a current-SHA regression.

## Runtime and live-provider boundary

The owner previously supplied an authenticated in-app Runtime report for the *previous* Production SHA `3f495e3edb309812a779637c0c1435e32c7d4a01`: source `git_rev_parse_HEAD`, PID 246, `linux_procfs`, and a complete nine-file HOTFIX164.30 source bundle. Its SHA-256 `97829de1268124824a5369f12e5a8a97137d81afdacd146eff15534bd8c8e95e` was independently recalculated from the exact nine source files at that old SHA and matched. This evidence is valid only for `3f495e3...`; it must not be reused for the new Chairman commit.

The new Production Live Runtime Identity workflow #50081992446 was intentionally SKIPPED using the one-commit owner marker `[OWNER_SKIP_KNOWN_ANONYMOUS_RUNTIME_PROBE]` to avoid repeating the known anonymous Streamlit Community Cloud login boundary. Therefore the new authenticated Streamlit process SHA/source bundle remain **NOT_PROVEN** until one fresh owner-authenticated in-app report for `dcce6a056a9115ed7b68c7bf7f5319dc95c2fe37` is available.

No live Chairman inference was made by the assistant, PR, or CI. CI used mocked provider adapters only. Actual Chairman result remains NOT_RUN; no response or success was fabricated.

## Cost, security, and production boundaries

- Assistant/PR/CI provider API calls: 0; paid operations: 0.
- No secret/credential, Cloudflare account/Worker/traffic, billing, permission, DNS/TLS, Production Auth/RLS/database schema or data mutation.
- The only Production source mutation was the owner-authorized PR #327 squash merge.
- RLS ran against an isolated local test stack; no Production RLS/data mutation.
- No Android APK rebuild or new Android release.
- G9 remains CLOSED — PASS WITH RECORDED RESIDUALS; PUBLIC BETA — GO unchanged.

## One remaining owner-side confirmation

A single authenticated in-app observation is still needed for the new deployment and live Chairman behavior: in the updated app, select two already-eligible provider seats, enable the optional Chairman option, select one eligible seat as Chairman, and send once. The Chairman stage is one additional free-policy-gated provider call. If quota/rate/policy blocks it, execution stops without retry or paid fallback.

In that same session, provide the full copied Runtime diagnostic block and the Chairman result. This one observation can bind the new Runtime/source bundle to the Production SHA and show the actual Chairman status. Do not repeat earlier handoff requests or closed regression tests.

## Roadmap boundary

P0 Chairman v1 is merged and accepted at code/CI/Production-source level. The existing Phase 6 source-verification foundation remains unchanged. Specialist engineering templates, wider research integration, a 30–50-task benchmark, and feedback/usage dashboards remain separate roadmap work; they are not claimed as complete by PR #327.

**Evidence classification:** code/PR/Production acceptance PASS; current new Runtime identity NOT_PROVEN; live Chairman inference NOT_RUN; strict $0 and closed release gates preserved.
