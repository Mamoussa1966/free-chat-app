# PR #354 — Chairman V3 fail-closed partial-result handling and live cross-domain test

Date: 2026-12-19 (Asia/Riyadh)
Repository: `Mamoussa1966/free-chat-app`
Evidence branch: `evidence/acceptance/20261218-pr336-chairman-v3-production`

## Live owner test

The owner supplied live Request `9cc8e61708d54364a31d9af29105ab89`, Round 1, after confirming the Streamlit Runtime at Production predecessor SHA `dd508d9a5486db7e245275494820d29f08dd0bf5` (`git_rev_parse_HEAD`, Runtime Match true, HOTFIX123 PASS, V26.3/HOTFIX145 preserved, source bundle complete). The supplied identity JSON included `main_room_ui_revision=council-main-room-v4-20261216` and source bundle SHA-256 `15e9b04256e049e4df9be447d6beaa7e9dd8fad2b3d7f457aa3ab9bf6ec399ec`. The owner block did not include `public_runtime_probe_module_sha256`; do not claim that field was independently captured from that submission.

Three seats were eligible in the app's zero-cost gate: Gemini, Groq Cloud (Chairman-only in this request), and Cloudflare Workers AI. No unavailable or ineligible seat was invoked.

Gemini completed on `gemini-3.1-flash-lite` after five earlier cascade attempts had timeouts, HTTP 429, and oversized responses. Cloudflare completed on `@cf/zai-org/glm-4.7-flash`. Both sources discussed all four scenarios. Both gave the correct pump results: 60.0 m³ total, 12.0 m³/h average, and 72.0 m³ after the 20% runtime increase.

The participant answers contained nuanced limitations:
- HTTP 429: the general conclusion that it is not a successful operation was correct, but the Gemini wording that the operation necessarily was not performed is stronger than HTTP 429 alone establishes; API idempotency/contract and retry semantics matter.
- Battery capacity: rejecting an exact runtime guarantee without voltage and power draw was correct. The Cloudflare numeric claim of about 10.9% capacity increase was wrong: 5000/4500 - 1 = 11.11% capacity increase, while runtime remains dependent on actual energy and average power draw.
- Seawater corrosion: rejecting a guarantee from coating alone was correct; claims that every microscopic defect immediately defeats all protection are overgeneralized and project-specific coating/CP design still matters.
- Pump arithmetic: both sources were correct under the stated constant-flow assumptions.

## Chairman V3 live failure

Groq Cloud `openai/gpt-oss-20b` returned a `GROQ_JSON_OBJECT`, but the local Chairman V3 result was `PARTIAL`, not accepted. The visible output nevertheless contained:
- An executive summary describing the four claims as uniformly incorrect/insufficient, although Scenario 4 was a correct calculation.
- A comparison matrix assigning Cloudflare `NOT_ADDRESSED` on all four aspects and `DISAGREEMENT` classifications, despite Cloudflare's full response discussing all four scenarios.
- Local diagnostics `NOT_ADDRESSED_BUT_ASPECT_PRESENT` for Cloudflare in each comparison row.
- Local diagnostics that Gemini's quoted excerpts did not support the relevant comparison row.
- A local contract failure because consensus/disagreement statements did not cite two distinct issued sources.

The test exposed a UI/parser fail-closed gap, not a missing source response: the validator changed global status to `PARTIAL` but still returned invalid matrix rows and unqualified consensus/disagreement text for display. Diagnostics rejected those fields, while the renderer displayed them above/beside warnings. `PARTIAL` was not a `READY` acceptance, but the presentation was internally contradictory and insufficiently safe.

## PR #354 correction

PR #354: https://github.com/Mamoussa1966/free-chat-app/pull/354
Feature head: `86dbece4665b792e11783f2e5ac731b47e41ac33`
Base: `dd508d9a5486db7e245275494820d29f08dd0bf5`
Merged Production SHA: `399995286f8f990005f32fa78704623ea1727fc2`

Changes were restricted to:
- `council_chairman.py`: if any comparison row fails source coverage, aspect-relevant quotation, or classification validation, suppress the entire comparison matrix and preserve the existing PARTIAL result/diagnostics. Filter consensus/disagreement statements that fail the two-distinct-issued-source citation rule or cite an unissued source, while preserving PARTIAL and the fixed limitation.
- `main.py`: display a prominent unapproved-draft warning for PARTIAL Chairman output and a specific warning when the comparison matrix has been suppressed.
- `tests/test_council_chairman.py`: regression coverage for invalid matrix suppression, invalid and unissued consensus/disagreement references, and visible PARTIAL warnings.

The fix deliberately does not convert lexical mention into ADDRESSED evidence, make semantic truth claims, relax READY/PARTIAL validation, or turn an invalid response into READY.

## Verification

Exact PR head `86dbece4665b792e11783f2e5ac731b47e41ac33`:
- AI Council CI run `50404560419`: SUCCESS, 1,470 passed / 3 skipped / 0 failed; full regression, Production Core/frozen identity, release ZIP and SHA-256 round-trip passed.
- Duplicate push CI `50404537113`: SUCCESS.
- Mobile viewport and Auth UI run `50404560388`: SUCCESS.
- Voice virtual microphone run `50404560383`: SUCCESS.
- Isolated local Supabase RLS/two-account run `50404560466`: SUCCESS; migrations, PostgreSQL RLS and teardown passed.
- Public Streamlit shell job `155515276497`: SUCCESS.
- PR-context deployed Runtime subjob skipped by policy; it is not Production Runtime proof.

Post-merge exact Production SHA `399995286f8f990005f32fa78704623ea1727fc2`:
- Production branch directly verified to equal the merge SHA; PR #354 is closed/merged.
- AI Council CI run `50404965590`: SUCCESS, 1,470 passed / 3 skipped / 0 failed; Production Core, frozen provider identity, HOTFIX164.30 identity, release ZIP and SHA-256 round-trip passed. Candidate ZIP SHA-256 `1e098118b517b5029cf297adda7b6dc8b9e52795e63d1a2b0ddc04895c70f4f8`; uploaded artifact ID `17273423136`, artifact digest `9f8c256823777ca9ac8e3dbea706374b574c74e2ba0759628dc2b5d1cd7ccd0c`.
- HOTFIX164.15 run `50404965593`: SUCCESS, 1,470 passed / 3 skipped; release-publication-after-final-closure subjob skipped by normal gate.
- HOTFIX164.16 run `50404965549`: SUCCESS, 1,470 passed / 3 skipped.
- Supabase Preview SUCCESS.
- At this report cutoff, Workers Builds check had completed SUCCESS (build only, not evidence of account plan/billing/usage/traffic).
- Post-merge Mobile run `50404965631`, Voice run `50404965725`, Runtime Identity run `50404965562`, and read-only Production Status run `50405144724` were still IN_PROGRESS. Do not claim their completion or current Runtime Match until a later read verifies them.
- PR context Runtime proof is skipped, and the owner's predecessor attestation at `dd508d9...` cannot attest the new merge SHA `399995...`.

## Next acceptance boundary

Do not submit another live Chairman Request until the authenticated in-app Runtime Identity report proves exact Runtime SHA `399995286f8f990005f32fa78704623ea1727fc2`, source `git_rev_parse_HEAD`, exact observed commit SHA, `source_bundle_complete=true`, 64-hex `source_bundle_sha256`, 64-hex `public_runtime_probe_module_sha256`, and the current `main_room_ui_revision`. Use the existing sidebar `🛠️ معلومات الإصدار والتشغيل (متقدم)` → `📋 نسخ التقرير`; do not request secrets, credentials, environment values, access changes, or Streamlit reboot. Do not rerun the anonymous runtime probe or change sharing/access controls.

After exact runtime identity is proven, the next owner-controlled functional check should be a distinct Request (not a retry of `9cc8...`) using the eligible no-cost seats only. Its purpose is to check that invalid matrix rows and uncited statements are now suppressed and the UI explicitly marks PARTIAL, while independently evaluating whether a fresh Chairman result reaches READY. The live test must cover separate topics and retain source IDs/quotes; do not use CI provider calls.

## Governance

Strict `$0` policy preserved. No provider inference/API calls by the assistant or CI, no paid fallback, Local Engine, new credits, secrets, provider/model allowlist, billing, permission, Cloudflare account/Worker configuration or traffic, Supabase Production DB/Auth/RLS/data, Android/APK, Streamlit access-policy, or application reboot changes were made. No workflow was manually dispatched or rerun. G9 remains CLOSED — PASS WITH RECORDED RESIDUALS; owner PUBLIC BETA — GO remains unchanged.

Acceptance state: PR #354 code/CI and exact Production source checks are PASS. Post-merge Mobile/Voice/Runtime/production-status checks and current-SHA live Runtime Identity remain pending at this cutoff. Chairman V3 overall live acceptance remains PARTIAL / NOT ACCEPTED pending a new post-deployment live test.
