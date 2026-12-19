# AI Council — PR #360 multilingual Chairman correction and live acceptance review

Date: 2026-12-19  
Production branch: `gitops-v0.4-final`  
Production merge SHA: `d02f1bcab3d38512608b8493d28b0f43196ee8e3`  
PR: https://github.com/Mamoussa1966/free-chat-app/pull/360  
Owner live Request: `bae053eec5f54b95a96364bdef4f9c54`, Round 1

## Executive disposition

- PR #360 is squash-merged into the protected Production branch at `d02f1bcab3d38512608b8493d28b0f43196ee8e3`.
- Production source merge and regression/release checks are PASS.
- The live multilingual acceptance Request is NOT ACCEPTED: Gemini produced usable responses, but Cloudflare returned technically successful yet substantially incoherent content across the four requested languages/domains. Chairman synthesis was withheld as `PARTIAL`.
- The Groq normal participant card's `NOT_EXECUTED` is expected because Groq was assigned as Chairman-only, not selected as an ordinary participant. Chairman invocation/result is a separate record.
- The latest post-merge hosted Runtime Identity workflow `50463945409` was still in progress at the evidence cutoff. Do not claim deployed Runtime Match until it produces exact-SHA evidence.
- No second provider Request was sent. Strict $0, no paid calls, no API retries by the assistant, no token increases, no paid fallback, no Local Engine, no secrets/billing/permissions changes, no Cloudflare/Supabase Production mutation, no Android/APK changes, and no Streamlit reboot/hosting-account changes.

## Owner-supplied live Request observations

The owner supplied the four-case multilingual Request result. The participant configuration was Gemini and Cloudflare Workers AI as ordinary seats, Groq Cloud as Chairman-only, one round, final synthesis enabled, Advanced Context Sharing/Bridge disabled, no attachments.

### Gemini

- Final executed model: `gemini-3.5-flash-lite`.
- Cascade reached the final candidate after two HTTP 429 quota responses and one HTTP 503 transient provider response; final attempt returned HTTP 200 / SUCCESS.
- It answered the four requested sections in Arabic, English, French, and Spanish respectively.
- Its main calculations were consistent with the task:
  - NaCl mixing: 6 kg + 6 kg solute; 150 kg final mixture; 8 wt%.
  - A/B: 48% vs 60%; 12 percentage-point absolute difference; 25% relative lift; two-sided pooled z-test p approximately 0.089, not significant at 0.05.
  - SQL section recommended a prepared statement with a `?` parameter and explained separation of SQL code from data.
  - Series circuit: 6 Ω total, 2 A, 4 V and 8 V drops, 24 W total.
- These results are participant answers, not independent source verification.

### Cloudflare Workers AI

- Executed model: `@cf/zai-org/glm-4.7-flash`.
- Provider transport returned HTTP 200 / SUCCESS.
- The answer was materially unusable: it mixed Italian, Arabic, English and Spanish unexpectedly; large portions were malformed or unrelated; it did not supply usable calculations or analysis for the four requested cases.
- This is a functional content-quality failure, despite transport SUCCESS. The application must not equate HTTP success with content acceptance.
- The request's context receipt reported `source_output_available=YES` but `source_output_in_target_payload=NO`. Because Advanced Context Sharing/Bridge was OFF, the participants must be evaluated as independent source responses. This receipt does not establish peer-answer handoff.

### Groq Chairman

- Groq was configured as Chairman-only. Its normal participant seat therefore showed `NOT_EXECUTED`; that status alone does not mean the independent Chairman call was skipped.
- The separate Chairman panel identified `openai/gpt-oss-20b` and withheld the synthesis with status `PARTIAL`.
- The generated content was not surfaced, which is the safe outcome when local validation is not passed.
- The production UI at the time failed to display the local allowlisted reason for PARTIAL, preventing diagnosis from the owner-facing screen. The exact parser diagnostic for this historical Request was not visible in the supplied screen. Do not invent a particular quote/JSON failure.
- Since the Chairman result is saved under the Request record, after the new UI is running, inspect this same Request's Chairman panel first. If its saved result contains validation diagnostics, the new renderer will expose only the safe application-owned reason without a new provider call. Do not resubmit the historical Request merely to create a newer timestamp.

## Confirmed code findings at pre-merge Production SHA

- `SUCCESS` on a participant result establishes technical execution/response receipt and identity, not factual correctness, completeness, or requested-language compliance.
- The Chairman is a separate invocation after participant responses; a Chairman-only Groq seat is not expected to execute as a normal participant.
- Chairman V3 already enforces structured output fields, application-issued source IDs, source-local exact excerpts, comparison coverage/relevance, and source-quality row structure. It is not a universal factual truth engine.
- The `PARTIAL` renderer's safe local diagnostics were nested in the `READY` branch and were unreachable in the actual outer `PARTIAL` branch. The generic withholding message therefore hid the diagnostic codes that had been saved.
- The Chairman prompt did not explicitly require language compliance to be evaluated separately for each explicitly language-assigned subtask.

## PR #360 implementation

PR #360: https://github.com/Mamoussa1966/free-chat-app/pull/360  
Feature branch: `fix/chairman-partial-safe-diagnostics-multilingual-20261219`  
Final pre-merge head: `6a5e3ccc6bf78d5aee184ca727c20c0bea1f8391`  
Squash merge: `d02f1bcab3d38512608b8493d28b0f43196ee8e3`

Only three files changed:

1. `main.py`
   - Moved safe PARTIAL diagnostics into the actual PARTIAL branch.
   - Only application-owned, allowlisted validation codes, fixed Arabic messages, bounded row positions, and known source labels are rendered.
   - Generated Chairman synthesis, raw provider content, and rejected/unverified quotations remain fully withheld.
   - Added an explicit statement that technical provider SUCCESS is not content correctness/completeness/language acceptance.
   - Added a scoped UI explanation when `NOT_EXECUTED` refers to a seat assigned Chairman-only for that Request.
2. `council_chairman.py`
   - Added prompt rules for per-subtask language compliance when the user explicitly assigns different languages.
   - Keeps language mismatch separate from topic coverage and factual correctness: a relevant response in the wrong language remains ADDRESSED, with the mismatch noted.
   - A coherent response is not called INCOHERENT solely because it uses the wrong language.
   - Garbled, semantically incoherent, or materially unrelated material must be assessed as INCOHERENT/PARTLY_INCOHERENT with a source-local exact excerpt; unintelligible text must not support findings, consensus or recommendations.
3. `tests/test_council_chairman.py`
   - Corrected stale expectations that explicitly asserted PARTIAL reasons must remain hidden.
   - Added tests for safe Arabic diagnostics, prompt language rules, and Chairman-only seat semantics.

### Scope limitation

The multilingual instruction is a Chairman semantic-assessment rule; it is not a deterministic offline language-identification engine. Quote/source structure is still checked locally, but no claim is made that arbitrary factual correctness or all languages are machine-proven. Cloudflare's bad response in Request `bae053eec5f54b95a96364bdef4f9c54` remains a failed participant result and is not retrospectively converted into an accepted answer.

## PR #360 exact-head checks — final SHA `6a5e3ccc6bf78d5aee184ca727c20c0bea1f8391`

- AI Council CI push `50463625752`: SUCCESS — 1,477 passed / 3 skipped / 0 failed; HOTFIX164.30 identity PASS; candidate ZIP, SHA sidecar, round trip and artifact upload PASS.
- AI Council CI pull_request `50463629521`: SUCCESS — 1,477 passed / 3 skipped / 0 failed; package/SHA round trip PASS.
- Supabase RLS / two-account isolation `50463629526`: SUCCESS; isolated local Supabase stack, migrations, PostgreSQL RLS suite, and teardown all completed.
- Mobile UI acceptance `50463629537`: SUCCESS for the real Council phone viewport. The separate Auth/restore/account-switching subjob was SKIPPED in this PR-context run; do not claim it passed here.
- Voice virtual microphone `50463629552`: SUCCESS.
- Public Runtime workflow `50463629538`: SUCCESS in PR context; the deployed-production-runtime SHA subjob was SKIPPED by policy, so it is not proof of hosted Production deployment.
- Dependabot Python compatibility `50463629523`: SKIPPED as expected.

One earlier CI run on superseded head `c5b54140c61156846b4dd7298b8618513f12223a` failed one stale test that expected local PARTIAL diagnostics to be hidden. The test was corrected to expect the new safe Arabic diagnostic output. The final head above passed 1,477 tests / 3 skipped.

## Exact post-merge Production validation — SHA `d02f1bcab3d38512608b8493d28b0f43196ee8e3`

- Production `gitops-v0.4-final` direct branch ref and PR #360 merge commit both equal `d02f1bcab3d38512608b8493d28b0f43196ee8e3`; branch protection remains enabled.
- AI Council CI `50463945332`: SUCCESS — 1,477 passed / 3 skipped / 0 failed; HOTFIX164.30 release identity PASS; ZIP integrity and artifact upload PASS (artifact `17300370776`).
- HOTFIX164.15 `50463945347`: SUCCESS — 1,477 passed / 3 skipped; ZIP/SHA round-trip PASS; publication-after-final-closure step SKIPPED by the normal gate.
- HOTFIX164.16 `50463945334`: SUCCESS — 1,477 passed / 3 skipped; fresh ZIP round-trip PASS (artifact `17300375406`).
- HOTFIX164.17 `50463945337`: SUCCESS — 1,477 passed / 3 skipped; Production Core and ZIP/SHA round-trip PASS (artifact `17299368953`).
- Mobile UI `50463945370`: browser phone-viewport job SUCCESS. Its separate Auth UI job was SKIPPED in the push context; equivalent RLS/Auth-related browser coverage is not claimed from that skipped job.
- Voice `50463945435`: SUCCESS (artifact `17300121935` in HOTFIX164.15 report refers to that validator; voice run is separate).
- Live Runtime Identity `50463945409`: IN PROGRESS at this evidence cutoff. It checks the actual public Streamlit runtime against the protected branch head using an anonymous read-only browser. It may prove exact Runtime Match or fail/timeout. No current deployment claim is made yet. Do not reuse the prior Runtime report for `ddc2ed77b6e9da1b1a9bca0d362d70be53e7f8e0` as evidence for `d02f1bcab3d38512608b8493d28b0f43196ee8e3`.

## Next action and acceptance boundary

1. Wait for workflow `50463945409` exact Production Runtime SHA acceptance. It performs only public health/source-identity reads, no login, no saved-chat access, no prompt submission, no provider API calls, and no Streamlit reboot.
2. If the workflow passes exact SHA `d02f1bcab3d38512608b8493d28b0f43196ee8e3`, open the existing saved Request `bae053eec5f54b95a96364bdef4f9c54` after the app refresh and inspect the newly visible safe PARTIAL diagnostics. Do not resend the provider Request simply to obtain diagnostics.
3. If the runtime workflow fails/timeouts, obtain only one fresh authenticated in-app Runtime Identity report for exact SHA `d02f1bcab3d38512608b8493d28b0f43196ee8e3` using the existing advanced sidebar copy-report control. Require `git_rev_parse_HEAD`, matching observed SHA, `source_bundle_complete=true`, valid source-bundle and public-probe module SHA-256, public probe PASS/match, and current main-room UI revision. No secrets are needed.
4. Do not submit a new live provider Request until the exact deployed Runtime Identity gate is closed. When resumed, choose a new rotating cross-domain/multilingual sample only if the existing Request diagnostics do not resolve the Chairman parser failure. Keep ordinary participants and Chairman role separate; keep context-sharing off unless explicitly testing it.

## Governance

Strict $0. No provider inference/API calls by assistant or CI; no paid services, retries, token increases, fallback, Local Engine, secrets, billing, permissions, Cloudflare Worker/account settings, Supabase Production data/Auth/RLS, Android/APK, or Streamlit hosting/account/reboot changes. G9 remains CLOSED — PASS WITH RECORDED RESIDUALS. No production configuration changed.

---

## Final hosted Runtime Identity attempt

Workflow: `50463945409`; Production SHA: `d02f1bcab3d38512608b8493d28b0f43196ee8e3`.

- Completed with FAILURE after its configured anonymous deployment wait.
- `app_health`: HTTP 200, status `ok`.
- Browser attempts: 19.
- Last failure: `TimeoutError` while waiting for the public runtime probe payload; no page text or provider/user data was collected.
- `runtime_commit=NOT_PROVEN`; `runtime_commit_source=NOT_PROVEN`; `main_room_ui_revision=NOT_PROVEN`; `source_bundle_complete=false`; `source_bundle_sha256=NOT_PROVEN`; `public_runtime_probe_module_sha256=NOT_PROVEN`.
- Exact hosted Runtime Match is NOT PROVEN. This does not establish whether the app is running old or new code; it establishes only that the anonymous page probe could not read the public probe object despite healthy `/healthz`.
- Required next evidence: owner-authenticated in-app Runtime Identity report for exact merge SHA `d02f1bcab3d38512608b8493d28b0f43196ee8e3`, obtained from the existing advanced sidebar copy-report control. Do not reuse the previous report for SHA `ddc2ed77...`.
- No reboot, hosting-setting change, provider Request, or paid API call was made.
