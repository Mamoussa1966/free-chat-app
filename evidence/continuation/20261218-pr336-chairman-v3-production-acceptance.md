# 2026-12-18 — PR #336 Chairman v3 Production acceptance

**Disposition at evidence cutoff:** MERGED / EXACT PRODUCTION HEAD VERIFIED / POST-MERGE CI AND REGRESSION GATES PASS / HOSTED RUNTIME IDENTITY CHECK FAILED / NEW v3 LIVE FUNCTIONAL ACCEPTANCE NOT RUN.

## 1. Source merge and Production identity

- Repository: `Mamoussa1966/free-chat-app`.
- PR [#336 — source-grounded Chairman comparison](https://github.com/Mamoussa1966/free-chat-app/pull/336) is CLOSED / MERGED by Squash.
- PR feature head: `011042785eb4bb415c8472f4d6fbe9132d9fbd4d`.
- Previous Production HEAD: `02ff2eb48c9b6260451fc2616ae77c21fc88102e`.
- Squash merge SHA and independently read `gitops-v0.4-final` HEAD: `d8c9502a829bbd3a95986b288db68e98cf9512d6`.
- The merge commit parent is the previous Production SHA. The merge changes four files only: `council_chairman.py`, `main.py`, `tests/test_council_chairman.py`, and `docs/AI_COUNCIL_CHAIRMAN_V2_ACCEPTANCE.md`.

## 2. Chairman v3 contract now on Production

- Strict output contract upgraded from `ai-council-chairman/v2` to `ai-council-chairman/v3`.
- Each finding carries source IDs and verbatim excerpts. The local parser validates each excerpt against the exact response text for that source (Unicode-normalized whitespace matching, contiguous text, 12–500 characters).
- Each comparison row accounts for every participating source exactly once and records `ADDRESSED`, `NOT_ADDRESSED`, or `UNCLEAR`.
- `NOT_ADDRESSED` requires no quote and cannot be presented as agreement or disagreement. `AGREEMENT` / `DISAGREEMENT` require all compared sources to address the same aspect with evidence excerpts.
- Per-source quality assessment is required. `PARTLY_INCOHERENT` and `INCOHERENT` require a verbatim excerpt supporting the clarity/coherence assessment.
- The interface now renders finding-level quotes, source labels, the comparison matrix, coverage state and source-quality evidence.
- Response texts used for local quote validation are transient parser inputs and are not persisted in the chairman output/source manifest. A verbatim quote proves attribution to an answer, not the factual truth of the quoted claim. Model semantic classifications remain subject to review.
- Six focused regression/UI tests were added for fabricated quotes, `NOT_ADDRESSED`, missing participant coverage, incoherent-output evidence, multiline quote matching and finding-level quote display.

## 3. Exact Production post-merge automation

- [AI Council CI #50180140613](https://github.com/Mamoussa1966/free-chat-app/actions/runs/50180140613): SUCCESS on exact Production SHA. Full suite: **1,426 passed / 3 skipped / 0 failed**. Production Core, frozen provider identity and HOTFIX164.30 identity passed; ZIP round-trip and SHA-256 sidecar verification passed.
- Candidate ZIP SHA-256: `745e15177e9b9d033ca0b5f6f5b36c51ae1b2c6fcb590c61115133563a9a7563`.
- Uploaded CI artifact: `HOTFIX164.30-automation-foundation-50180140613-1`, ID `17173398990`, size `4556549` bytes, artifact digest `sha256:a642025ed9e057b81c411636a6ee369b8cddc685779b522f2a26308611abc792`.
- [HOTFIX164.15 #50180140579](https://github.com/Mamoussa1966/free-chat-app/actions/runs/50180140579): validator, full tests and ZIP round-trip SUCCESS; the release publication subjob was SKIPPED under its normal automatic-push condition. No release publication is claimed.
- [HOTFIX164.16 #50180140666](https://github.com/Mamoussa1966/free-chat-app/actions/runs/50180140666): SUCCESS.
- [HOTFIX164.17 #50180140720](https://github.com/Mamoussa1966/free-chat-app/actions/runs/50180140720): SUCCESS.
- [Mobile UI acceptance #50180140705](https://github.com/Mamoussa1966/free-chat-app/actions/runs/50180140705): SUCCESS on exact Production SHA.
- [Voice browser smoke #50180140628](https://github.com/Mamoussa1966/free-chat-app/actions/runs/50180140628): SUCCESS on exact Production SHA.
- [Isolated local Supabase RLS #50179742761](https://github.com/Mamoussa1966/free-chat-app/actions/runs/50179742761): SUCCESS on the exact PR feature head. This used an isolated local stack; no Supabase Production DB/Auth/RLS data or settings were changed.

## 4. Hosted Streamlit Runtime Identity

- [Runtime Identity workflow #50180140653](https://github.com/Mamoussa1966/free-chat-app/actions/runs/50180140653) targets the exact Production SHA `d8c9502a829bbd3a95986b288db68e98cf9512d6`.
- [Runtime Identity workflow #50180140653](https://github.com/Mamoussa1966/free-chat-app/actions/runs/50180140653) completed with conclusion **FAILURE** on the exact target Production SHA `d8c9502a829bbd3a95986b288db68e98cf9512d6`.
- The dedicated step `Wait for Streamlit deployment and verify live Git HEAD plus source bundle` failed after **19 attempts** with `failure_type=RuntimeError` and `failure_code=TimeoutError` (completed at `2026-12-17T23:18:39Z`; workflow completed at `23:18:42Z`).
- Public app health was independently read as **HTTP 200 / status ok**. This is evidence that the health endpoint responds; it is not evidence that the live code identity was measured or that the complete source bundle was exposed.
- Exact probe output: `production_head_before=d8c9502a829bbd3a95986b288db68e98cf9512d6`; `production_head_after=NOT_READ`; `runtime_commit=NOT_PROVEN`; `runtime_commit_source=NOT_PROVEN`; `source_bundle_complete=false`; `source_bundle_sha256=NOT_PROVEN`; `public_runtime_probe_module_sha256=NOT_PROVEN`; `main_room_ui_revision=NOT_PROVEN`; `attempts=19`; `result=FAIL`.
- Therefore the hosted Runtime SHA match and source-bundle attestation remain **NOT_PROVEN**. The timeout does **not** prove the Streamlit application is down: its `/healthz` endpoint returned healthy. The PR-time anonymous Streamlit shell check also passed, but neither substitutes for a post-merge live source-identity attestation. Do not infer deployment identity from CI or the branch SHA alone.
- The Production runtime workflow source already documents this as a known anonymous Streamlit hosting access boundary and contains an explicit one-commit owner-directed skip marker. PR #336's squash commit did not contain that marker, so the push-triggered workflow executed; no manual rerun was issued. The failed public probe was not followed by any attempt to weaken app access policy.
- The earlier PR #328 acceptance records a successful **owner-authenticated in-app** Runtime Identity attestation for the older Production SHA `7a158286221cf6c2bc8b4325519e6e9dffbdc359` (source `git_rev_parse_HEAD`, complete source bundle). That attestation is historically valid for its SHA but is stale for current Production `d8c9502a...`; it must not be reused as current identity.
- The current app already exposes the safe owner workflow in the sidebar: expand **`🛠️ معلومات الإصدار والتشغيل (متقدم)`**, then use **`📋 نسخ التقرير`**. The report contains the current Runtime checkout commit/source, process diagnostic, release gate and aggregate Runtime source identity JSON; no login credentials or secrets are needed for this handoff. The next owner-supplied read-only attestation must show observed Git SHA exactly `d8c9502a829bbd3a95986b288db68e98cf9512d6`, source `git_rev_parse_HEAD`, `source_bundle_complete=true`, and a valid source bundle SHA-256.
- No access-policy relaxation, login, saved-chat access, prompt submission, Send action, provider inference, or secrets change was used to force the probe. The failed workflow was not rerun.

## 5. Owner-supplied prior live request evidence

The owner-provided app result in this conversation records Request `6f2477021ea546989f023fc7fc4852a8`, Round 1, with Gemini SUCCESS (final provider-reported model `gemini-3.5-flash-lite`), Cloudflare Workers AI SUCCESS (`@cf/zai-org/glm-4.7-flash`), and Groq Chairman COMPLETED (`openai/gpt-oss-20b`) using both responses. Groq was `NOT_EXECUTED` as an ordinary participant, consistent with its Chairman-only role in that run. The production Gemini adapter requires and validates Google's `modelVersion` on SUCCESS.

This owner-supplied result provides the previously requested same-Request functional shape for the PR #335 / Chairman v2 path. Its Request record does not itself carry a Runtime SHA; the separate PR #335 Runtime probe was bound to `02ff2eb48c9b6260451fc2616ae77c21fc88102e`. It is not evidence of Chairman v3 behavior.

## 6. Remaining narrow functional acceptance

Before one NEW in-app Request is used to verify Chairman v3, obtain a successful read-only Runtime Identity attestation for `d8c9502a829bbd3a95986b288db68e98cf9512d6`. The current public anonymous probe timed out; do not treat the healthy `/healthz` response as proof of deployed source identity. The owner should select Gemini and Cloudflare Workers AI as ordinary participants and use Groq Cloud `openai/gpt-oss-20b` as Chairman engine only, not as an ordinary participant. In the same Request/final Round, retain the Request ID and safe participant/Chairman diagnostics.

The v3 result should show:
- each finding's quote is a literal excerpt from its named participant;
- a topic absent from Cloudflare's answer (for example beach nourishment) is marked `NOT_ADDRESSED`, not consensus;
- garbled or unsupported Cloudflare passages are reflected in a source-quality assessment with an exact excerpt;
- Chairman's comparison matrix covers each source for every row and does not invent places, positions or agreement.

No provider inference was made by the assistant as part of this implementation. No extra provider retry/fallback was added.

## 7. Preserved boundaries

- Strict project budget remains `$0`; no paid API or browser operation.
- No secrets, provider settings/model allowlists, billing, account/permissions, Cloudflare Worker/route/traffic, Supabase Production DB/Auth/RLS, DNS/TLS, or Android/APK changes.
- No manual workflow dispatch or rerun. All listed post-merge workflows were automatic push-triggered checks.
- G9 remains `CLOSED — PASS WITH RECORDED RESIDUALS`; owner release decision `PUBLIC BETA — GO` is unchanged.
