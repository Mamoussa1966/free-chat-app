# AI Council — Groq Cloud Runtime Identity Confirmation

**Recorded:** 2026-12-17 (Asia/Riyadh)  
**Repository:** `Mamoussa1966/free-chat-app`  
**Production branch:** `gitops-v0.4-final`  
**Expected Production SHA:** `c881b31a7d5ea858b2e73988e933d4710eb54f94`

## Owner-supplied deployed Runtime probe

The owner supplied the JSON returned by the application's public read-only `?runtime_probe=1` endpoint at 2026-12-17T03:29:36+00:00 UTC. The probe reports:

- `result`: `PASS`.
- `observed_git_commit_sha`: `c881b31a7d5ea858b2e73988e933d4710eb54f94`.
- `observed_git_commit_source`: `git_rev_parse_HEAD`.
- `expected_deployment_branch`: `gitops-v0.4-final`.
- `main_room_ui_revision`: `council-main-room-v4-20261216`.
- `source_bundle_complete`: `true`.
- `source_bundle_sha256` (combined HOTFIX164.30 bundle plus public probe module): `8a1e3a12d4508bd3422cf3ff2c3c5ad67642d755909d335ef227f93e7441eafe`.
- `public_runtime_probe_module_sha256`: `72cf2f8381dd60ff3465922ab4420a148a5993b42afef145d496f1ebe7d8cbb1`.
- Schema: `ai-council-public-runtime-identity/v1`.

The reported commit exactly matches the GitHub Production branch and PR #317 squash-merge SHA. The source bundle is reported complete. Classification: **PASS — OWNER-SUPPLIED PUBLIC RUNTIME IDENTITY PROBE; EXACT PRODUCTION SHA MATCH**.

Provenance limitation: the probe output was supplied by the owner in chat. The assistant did not independently retrieve the Streamlit endpoint; a direct external page fetch was inaccessible in this session. The evidence is therefore owner-supplied, not independently assistant-observed. The public probe does not include Linux process PID/start-time fields or a full HOTFIX164.30 deployed-commit closure artifact; those are not inferred from this result.

## Groq Cloud integration disposition

PR #317 remains CLOSED / MERGED at the exact Production SHA above. Existing exact-SHA CI and HOTFIX164.15/.16/.17 runs remain successful (1,361 passed / 3 skipped per run); they were not rerun.

The Runtime identity portion is now **PASS by owner-supplied probe**. The following Groq acceptance items remain unproven and unchanged:

- Exact Groq organization/account plan: `NOT_VERIFIED`.
- Absence of a paid Developer billing configuration, outstanding balance, or paid invoice: `NOT_VERIFIED`.
- Live Groq API request: `NOT_RUN`.
- Real provider response plus canonical `Message → Request → Round` persistence: `NOT_RUN / NOT_PROVEN`.

The Groq dispatch gate remains fail-closed. No API key was provided in chat. No Groq/provider request, Streamlit Secret mutation, account/billing/permission change, paid operation, workflow dispatch/rerun, Production mutation, or new CI run occurred.

## Current official Groq documentation reviewed

- Groq's Rate Limits page currently lists `openai/gpt-oss-20b` in the Free Plan limits table at 10 RPM, 100 RPD, 8K TPM and 200K TPD. It notes that exact limits are organization-specific and should be checked in the account's Limits page.
- Groq's Billing FAQ says upgrading from Free to Developer requires a valid payment method and describes Developer usage as pay-as-you-go, with invoicing in arrears/progressive thresholds.
- The model page also displays token prices ($0.17 per million input tokens and $0.36 per million output tokens); a public model page or a Free Plan row cannot establish the user's actual organization tier or billing status.

These vendor pages establish the documented plan distinctions, not this specific account's current status. No account conclusion is inferred from public documentation.

## Final status

- Source merge / exact-commit automation: **PASS** (existing evidence reused).
- Hosted Streamlit source identity on current Production SHA: **PASS — OWNER-SUPPLIED PUBLIC PROBE**.
- Exact account Free-tier and no-paid-billing evidence: **NOT VERIFIED**.
- Live Groq dispatch and canonical persistence acceptance: **NOT RUN / NOT PROVEN**.
- Strict `$0`: preserved; all live provider dispatch remains closed until account eligibility and no-paid-billing status are evidenced.

## Sources

- Runtime probe: `https://free-chat-app-qmqyxzh2oe2n3qwcvqvpdh.streamlit.app/?runtime_probe=1`.
- Production commit: `https://github.com/Mamoussa1966/free-chat-app/commit/c881b31a7d5ea858b2e73988e933d4710eb54f94`.
- PR #317: `https://github.com/Mamoussa1966/free-chat-app/pull/317`.
- Groq Rate Limits: `https://console.groq.com/docs/rate-limits`.
- Groq Billing FAQs: `https://console.groq.com/docs/billing-faqs`.
- Groq GPT OSS 20B model page: `https://console.groq.com/docs/model/openai/gpt-oss-20b`.
