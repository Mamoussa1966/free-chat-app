# PR #368 — Live multilingual Chairman coverage regression and fix

Date: 2026-12-19

## Owner Runtime Identity and live acceptance

The owner supplied an in-app Runtime Identity report for Production SHA `0fcbd8b7c05fdab4d6a9d650dd2713c7956e6f36` before the live acceptance Request:
- `git_rev_parse_HEAD`; observed Git SHA matches checkout; Runtime Match=True.
- HOTFIX123 PASS; frozen provider identity preserved; V26.3 Message→Request→Round persistence and HOTFIX145 preserved.
- `source_bundle_complete=true`; source bundle SHA-256: `584a8119e6dfa42f52d4c80413c14af16ff2428aa0212c2c3fe68ea36f2a2690`.
- Public Runtime Probe PASS and matches runtime attestation; module SHA-256: `72cf2f8381dd60ff3465922ab4420a148a5993b42afef145d496f1ebe7d8cbb1`; public probe source bundle SHA-256: `dbf249031bac7f96fcbe5d70bf45b2dc52ebf803f9a70c8ca2d48490bd114a44`.
- Streamlit process start: 2026-12-19 14:20:59 AST / 11:20:59 UTC; PID 249.

Live Request: `e32d8a693bc0420abd9281b47d1ed9cd`, Round 1. Gemini and Cloudflare were ordinary participants; Groq Cloud was Chairman-only.

### Participant results

**Gemini**
- Successful executed model: `gemini-3.5-flash-lite`, cascade attempt #4.
- Attempts #1–#3 timed out at approximately 25 seconds each; attempt #4 returned HTTP 200.
- Its four answers were correct in the supplied response: logistics (5 trucks, 16.0 t capacity, 1.4 t spare, 91.25% utilization); Python shallow/deep copy; IPv4 /27; compound/simple interest.

**Cloudflare Workers AI**
- `@cf/zai-org/glm-4.7-flash`, HTTP 200.
- It returned substantive content for all four cases, but made two material calculation errors:
  1. For `10.20.30.160/27`, it incorrectly reported network `10.20.30.128`, broadcast `.159`, first host `.129`, last host `.158`. Correct values are network `10.20.30.160`, first host `.161`, last host `.190`, broadcast `.191`; mask `255.255.255.224`, 32 total addresses, 30 usable.
  2. For simple interest on 3,200 at 3.5% for two years, it calculated 2,240.00 instead of 224.00. Correct calculation: `3,200 × 0.035 × 2 = 224.00`. Its compound interest result 227.92 and difference 3.92 were correct; the simple-interest error also made its reported difference incorrect (-2,012.08 instead of 3.92).
- Groq's `NOT_EXECUTED` normal-participant status is expected because Groq is Chairman-only, not a failure.

**Groq Chairman**
- Executed as `openai/gpt-oss-20b`.
- The synthesis incorrectly claimed Cloudflare provided no content / marked several case aspects NOT_ADDRESSED or UNCLEAR despite the saved Cloudflare response visibly containing all four case sections.
- It consequently failed to surface the IPv4 and simple-interest errors. This demonstrates a Chairman coverage/evidence-selection failure; the output is a model judgment, not independent verification.

## Root cause and implementation

The Chairman source builder bounded each participant response to 4,000 characters, which could truncate late sections in long multilingual responses. Separately, the parser's ambiguity guard compared model-generated aspect labels with source text lexically; translated aspect labels (e.g. English "Case 1 — Logistics" vs an Arabic case heading) could evade the local presence check. The Chairman's generated absence judgment was therefore not reliably reconciled with the user's explicit case structure.

PR #368:
- PR URL: https://github.com/Mamoussa1966/free-chat-app/pull/368
- Head before merge: `b2a00955927ad2965eff2ef4031ebf18c5902546`
- Squash merge / Production SHA: `930c4afd6e33431c6fac4a9125c829aaff7fd03a`
- Changes: increase the bounded source window to 10,000 characters; parse explicit numbered case headings in Arabic, English, French and Spanish; reconcile NOT_ADDRESSED/UNCLEAR only when the exact requested heading and following source text are present; attach an exact source-local excerpt; set accuracy UNVERIFIED and language UNCLEAR when the model missed the case; downgrade the comparison classification to NOT_COMPARABLE rather than infer agreement. An ADDRESSED quote from another case section is replaced with exact text from the matching section and the assessment is conservatively reset.
- This is coverage/evidence reconciliation only. It does not claim deterministic mathematical verification of arbitrary answers and does not override correctness based on heading presence alone.

## Validation

PR head `b2a00955927ad2965eff2ef4031ebf18c5902546`:
- AI Council CI pull_request run `50483961691`: SUCCESS, 1,494 passed / 3 skipped in both full-suite executions.
- AI Council CI push run `50483957751`: SUCCESS.
- Runtime PR acceptance run `50483961707`: SUCCESS; public app shell passed; deployed-runtime subjob skipped as expected in PR context.
- Candidate ZIP SHA-256: `d5c63131660ff38d64db8e9b60c6bcb18fc3e957ee559de22aa3aa215d86b39d`.
- Uploaded artifact ID: `17307878404`; uploaded artifact digest: `96fc482ff8a009f9f8a06b48da30608825635d79888f45c936c523821852a04c`.

PR #368 was squash-merged. Exact Production `gitops-v0.4-final` HEAD was directly read as `930c4afd6e33431c6fac4a9125c829aaff7fd03a`. Post-merge workflows at time of writing were queued/in progress:
- AI Council CI `50484103213`
- HOTFIX164.15 `50484103276`
- HOTFIX164.16 `50484103220`
- HOTFIX164.17 `50484103223`
- Live Runtime Identity `50484103232`

Do not claim post-merge CI or deployed runtime identity until those gates complete. The previous owner Runtime report proves `0fcbd8b7...`, not the new SHA `930c4afd...`.

## Next action

Wait for post-merge checks. Then obtain one owner-authenticated in-app Runtime Identity report for exact SHA `930c4afd6e33431c6fac4a9125c829aaff7fd03a`: source `git_rev_parse_HEAD`, matching observed SHA, Runtime Match=True, `source_bundle_complete=true`, valid source/probe SHA-256, public probe PASS/match. No Streamlit reboot or host change.

After exact runtime proof, the next live acceptance should be a new single-round test only if needed to validate PR #368 behavior. It must not replay Request `e32d8a...`. The two Cloudflare correctness errors should be checked independently; do not infer that the Chairman now verifies arbitrary arithmetic merely because coverage is fixed.

Strict $0 remains unchanged: no paid provider calls, no Local Engine, no provider API calls from CI, no paid fallback, no secrets/billing/permissions changes, no Cloudflare Worker/account or Supabase Production mutation, no Android/APK change and no Streamlit reboot/hosting change. G9 remains CLOSED — PASS WITH RECORDED RESIDUALS; owner PUBLIC BETA — GO.


## Post-merge production checks — 2026-12-19

Exact Production `gitops-v0.4-final` HEAD: `930c4afd6e33431c6fac4a9125c829aaff7fd03a`; PR #368 closed/merged at 2026-12-19T11:53:42Z.

- Post-merge AI Council CI `50484103213`: SUCCESS — 1,494 passed / 3 skipped in both full-suite executions; candidate SHA-256 `32c340c20b8f379ce9b6fe9c1fe4a8cc37711ec78e4354f3847bede272e2f997`; artifact ID `17308221720`; uploaded artifact digest `225a21b2d7216a855e2693db12bd804a92ce6daef54ff7bfed9af53620c97ae9`.
- HOTFIX164.15 `50484103276`: SUCCESS; gated publish step SKIPPED as expected.
- HOTFIX164.16 `50484103220`: SUCCESS.
- HOTFIX164.17 `50484103223`: SUCCESS.
- Live Runtime Identity `50484103232`: still IN_PROGRESS at the time of this update; hosted Streamlit check is waiting to read live Git HEAD and complete source-bundle attestation. Its public-shell subjob is SKIPPED. The owner Runtime report provided earlier attests `0fcbd8b7...`, not the new `930c4afd...`.
- Read-only Production Status Report `50484202974`: in progress.

The CI and release-core gates for the new Production SHA are green. The deployed Runtime Identity gate is not yet closed. Do not reboot Streamlit and do not run another provider Request until the exact `930c4afd...` Runtime Identity is proven by the workflow or one owner-authenticated in-app report.
