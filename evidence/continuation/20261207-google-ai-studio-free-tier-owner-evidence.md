# AI Council — Google AI Studio Free-tier owner evidence and Gemini execution disposition

Date: 2026-12-07 (Asia/Riyadh)
Production branch: `gitops-v0.4-final`
Exact Production HEAD verified from GitHub: `3e1ac52f1bc0467e8c20abe9bc8009bfa489be45`
Authoritative evidence branch: `evidence/acceptance/20261202-1a9af6d-live-gate-review`
Project ID: `gen-lang-client-0662159229`
Project display name: `gen-lang-client-0861114680`

## Owner-supplied visual evidence — accepted

The owner supplied two original Android Chrome screenshots from Google AI Studio Projects, captured at approximately 22:43 and 22:46 AST on 2026-12-07. The phone screen is narrow, and the Projects table is horizontally scrollable; the screenshots are two horizontal views of the same table, not separate billing records.

- The left-side Projects view shows the first row as project `gen-lang-client-0861114680`, Project ID `gen-lang-client-0662159229`, with `1 key`.
- The horizontally shifted billing view shows the first row created Nov 7, 2026, with Monthly Spend displayed as `-`, Billing Tier displayed as `Free tier`, and the action `Set up billing`.
- The row order and first-row position across the two views are accepted as the owner's visual row association for this mobile capture. Do not ask the owner to reproduce or expand the screenshots.
- The owner explicitly attests that this project has no billing configured. The screenshots support a visible Free-tier state and no displayed monthly spend; they are not an independent Cloud Billing account query or invoice audit.

**Disposition:** AI Studio project Free-tier / no-billing setup evidence = **ACCEPTED — OWNER-SUPPLIED VISUAL EVIDENCE**. Monthly spend display = **NO VALUE DISPLAYED (`-`)**. No billing activation or paid operation is authorized or required.

## Existing key — handling and privacy

The Projects screenshot displays one API key for the project, but does not show its Key Type. The owner subsequently pasted a credential value into ChatGPT. The value is intentionally omitted from this report and all repository records.

- Treat that credential as exposed. It was not tested, sent to Google, hashed, stored, copied into a repository, or placed in Streamlit Secrets by the assistant.
- Do not use the disclosed value for Gemini dispatch. The safe operational recommendation is to revoke that exposed credential in Google AI Studio and create/assign a replacement only if the owner chooses to continue; never share its value in chat.
- Key Type `AUTH` is **NOT SHOWN** by the supplied screenshots and must not be falsely recorded as PASS.
- No new key was created and no key was rotated/deleted by this work.

## PR #188 gate / current execution

Production PR #188 is already merged at `3e1ac52f1bc0467e8c20abe9bc8009bfa489be45`. Exact merge-SHA AI Council CI #47895864336 passed (1,278 passed / 3 skipped); HOTFIX164.15 #47895864298, HOTFIX164.16 #47895864286, HOTFIX164.17 #47895864339, voice #47895864323 and mobile #47895864359 passed. Controlled Account workflow #47895864278 completed, but its internal classification remains `PARTIAL_UNVERIFIED`.

The Gemini production gate still requires:
1. Existing active configured Gemini key;
2. exact configured Project ID `gen-lang-client-0662154680`? No: the authoritative Project ID supplied in the AI Studio screenshot is `gen-lang-client-0662159229`, and configured/confirmed IDs must match that exact value;
3. offline SHA-256 of the active configured key matching `GEMINI_API_ZERO_COST_CONFIRMED_KEY_SHA256`;
4. `GEMINI_API_ZERO_COST_CONFIRMED_BILLING_TIER=FREE`;
5. `GEMINI_API_ZERO_COST_CONFIRMED_KEY_TYPE=AUTH`;
6. `GEMINI_API_ZERO_COST_CONFIRMED=true).

The AI Studio Free-tier visual evidence now closes the project Free-tier evidence item as owner-supplied visual evidence. It does **not** establish Key Type AUTH or the exact active-key fingerprint/Streamlit Secrets binding. The credential disclosure prevents safe use of that pasted value; no provider inference is performed.

No fresh hosted Runtime diagnostic or local dispatch preflight for Production SHA `3e1ac52f1bc0467e8c20abe9bc8009bfa489be45` has been supplied. No Gemini inference/provider request has been sent. The previously accepted Runtime diagnostic/PID 294 belongs to prior Production SHA `1e05566382c54d7fbd7800e3573ba61d23901768` and must not be reused.

## Safety and release disposition

- Strict $0 remains mandatory. No paid provider/API, no paid fallback, no Billing activation.
- No provider call, billing probe, production deployment, production source change, Streamlit Secret write, Auth/RLS/Supabase mutation, Cloudflare Worker change, token/scope/permission change, or database write occurred in this evidence update.
- No new production change is justified: PR #188 already contains the required fail-closed code contract. Do not create a redundant app PR to restate an evidence-only status.
- The live Shared Context Bridge remains deferred until a second independent provider is evidenced as zero-cost. Cloudflare Workers AI and DeepSeek remain unavailable for Bridge dispatch under the existing policy.
- Owner release decision remains **PUBLIC BETA — GO**; G9 remains **CLOSED — PASS WITH RECORDED RESIDUALS**.

## Next safe operational path

Do not use the credential disclosed in chat. If the owner chooses to continue Gemini live validation, rotate/revoke that exposed key in AI Studio, store the replacement only in Streamlit Secrets, calculate its SHA-256 locally on the owner's device, bind the project ID above and attest FREE/AUTH, then obtain one fresh Runtime diagnostic and local preflight for the current Production SHA. Only then may the owner submit the already-defined one-round Gemini-only non-sensitive smoke prompt. Do not request screenshots or ask the owner to paste another key.

