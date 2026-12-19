# PR #369 — Deterministic Council Audit and Saved Request Recheck

Date: 2026-12-19
Repository: Mamoussa1966/free-chat-app
Production merge: c5b435114e223a113daffed262774287ebfd38be
PR: https://github.com/Mamoussa1966/free-chat-app/pull/369

## Input evidence

Owner-supplied saved Streamlit output:
- Request: c1ac3eda27a64bd58f3e8d9d61a13087
- Round: 1
- Runtime SHA at test time: 930c4afd6e33431c6fac4a9125c829aaff7fd03a
- Runtime source: git_rev_parse_HEAD; observed Git SHA matched; Runtime Match=True; source_bundle_complete=true; public probe PASS/match.
- The owner runtime report above is for SHA 930c4afd... only. It is not a runtime attestation for the later PR #369 merge SHA.

## Findings from saved response

### Gemini
- Case 1 logistics: substantively correct.
- Case 2 Python shallow/deep copy: substantively correct.
- Case 3 IPv4 /28: substantively correct.
- Case 4 compound/simple interest: the compound final amount was reported as 5,441.59; compound interest as 641.59; difference as 29.59.
- Independent Decimal calculation:
  - Principal 4,800
  - Annual rate 0.0425
  - Years 3
  - Compound final amount 5,438.38
  - Compound interest 638.38
  - Simple interest 612.00
  - Simple final amount 5,412.00
  - Difference 26.38
- Therefore Gemini's Case 4 is INCORRECT despite correct simple-interest figures.

### Cloudflare Workers AI
- The saved user-visible response contained generic process/status messages, not substantive numbered case answers.
- No exact numbered case section is available for local source matching.
- Local audit classifies coverage UNCLEAR and accuracy UNVERIFIED; it does not infer NOT_ADDRESSED solely from absent exact section text.

### Groq Chairman
- The model-generated summary contradicted the saved participant content and failed to detect Gemini's Case 4 arithmetic error.
- Chairman prose is not treated as a truth oracle.

## PR #369 changes

1. Added Spanish and Arabic evaluation-heading recognition to the Chairman-only prompt boundary. The heading INSTRUCCIONES DE EVALUACIÓN DEL COUNCIL is now separated from participant-facing task text.
2. Added no-network deterministic validators for:
   - truck-capacity arithmetic;
   - the recognized Python shallow/deep copy pattern;
   - IPv4 subnet parameters using Python ipaddress;
   - simple and compound interest using Decimal.
3. Coverage is reported separately from accuracy. Exact section presence may establish ADDRESSED, but not correctness. Missing exact sections remain UNCLEAR; incomplete or unsupported checks remain UNVERIFIED.
4. Deterministic accuracy overrides a Chairman model judgment only when the validator has enough labeled evidence.
5. The existing saved Request is re-audited locally at render time from the canonical user message, saved RequestRecord participant results, and the Chairman source manifest. No new Request, provider call, or user rerun is required.
6. Public Runtime source identity now fingerprints the loaded council_chairman.py and council_deterministic_audit.py modules, in addition to the existing frozen HOTFIX164.30 contract. Runtime PASS requires these modules to be loaded from the exact deployment checkout.

## CI and release evidence

PR-head:
- AI Council CI 50488270331: SUCCESS — 1,503 passed / 3 skipped in both full-suite executions.
- Supabase RLS 50488270397: SUCCESS.
- Mobile acceptance 50488270391: SUCCESS.
- Voice acceptance 50488270326: SUCCESS.
- Runtime PR acceptance 50488270366: SUCCESS (deployed-runtime subjob skipped in PR context).

Post-merge exact Production SHA c5b435114e223a113daffed262774287ebfd38be:
- AI Council CI 50488526347: SUCCESS — 1,503 passed / 3 skipped in both full-suite executions.
- Candidate artifact ID 17310245940.
- Uploaded artifact SHA-256 7ca503ad6094367c1940d67df39a0356f9a77ca7ffc1102f70051d27eb28ab61.
- HOTFIX164.15 50488526344: SUCCESS.
- HOTFIX164.16 50488526395: SUCCESS.
- HOTFIX164.17 50488526354: SUCCESS.
- Mobile 50488526371: SUCCESS.
- Voice 50488526330: SUCCESS.
- Live Runtime Identity 50488526296: IN_PROGRESS at report time; waiting for exact hosted Streamlit SHA and the expanded Council module fingerprint.

## Safety boundary

No provider API calls were made by CI or during local audit development. No paid API/fallback, Local Engine inference, billing/secrets/permissions changes, Cloudflare Worker/account mutation, Supabase Production mutation, Android/APK change, or Streamlit host/reboot action occurred. Strict $0 remains in force. G9 remains CLOSED — PASS WITH RECORDED RESIDUALS; owner PUBLIC BETA — GO.

## Next gate

Wait for Runtime Identity proof for exact SHA c5b435114e223a113daffed262774287ebfd38be. If the workflow succeeds with the expanded module fingerprint, no owner duplicate is needed. Then the user can refresh the existing saved conversation and inspect the local audit for Request c1ac3eda...; do not repeat the provider test.


## Owner Runtime Identity immediately preceding Request c1ac3eda...

The user supplied an in-app report before the saved Request:
- Exact checkout SHA 930c4afd6e33431c6fac4a9125c829aaff7fd03a; source git_rev_parse_HEAD; observed Git SHA matched; Runtime Match=True.
- HOTFIX123 Release Identity Gate PASS; V26.3 Message→Request→Round and HOTFIX145 preserved.
- Streamlit process start 2026-12-19 14:58:19 AST / 11:58:19 UTC; PID 246.
- App script execution started at 2026-12-19T12:00:03.665Z.
- source_bundle_complete=true; frozen source bundle SHA-256 584a8119e6dfa42f52d4c80413c14af16ff2428aa0212c2c3fe68ea36f2a2690.
- Public runtime probe PASS and matches runtime attestation; probe module SHA-256 72cf2f8381dd60ff3465922ab4420a148a5993b42afef145d496f1ebe7d8cbb1; public probe source bundle SHA-256 dbf249031bac7f96fcbe5d70bf45b2dc52ebf803f9a70c8ca2d48490bd114a44.
- This proves SHA 930c4afd... at the time of Request c1ac3eda... only. It does not attest the later merge SHA c5b435...; the new public probe extension in PR #369 adds loaded Council module fingerprints for that subsequent deployment.
