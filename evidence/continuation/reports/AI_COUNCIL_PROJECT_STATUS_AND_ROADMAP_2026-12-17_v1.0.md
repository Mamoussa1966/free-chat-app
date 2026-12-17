# AI Council — Project Status and Approved Roadmap

- Review date: 2026-12-17
- Document version: 1.0
- Production branch: `gitops-v0.4-final`
- Last accepted Production SHA: `17af0bf29b70543fd2424293fda1513eb648d7cc`
- Last relevant merge: PR #316, CLOSED / MERGED
- Owner release decision: `PUBLIC BETA — GO`
- G9: `CLOSED — PASS WITH RECORDED RESIDUALS`

## PDF archive record

- PDF: `AI_Council_Project_Status_and_Roadmap_2026-12-17_v1.0.pdf`
- SHA-256: `0c3dd52cde2b299e1dbdd3f66604309215ef37e1a62f87f83fdc919f09ddc17f`
- Persistent Library path: `/AI Council/Reports/AI_Council_Project_Status_and_Roadmap_2026-12-17_v1.0.pdf`
- Library file ID: `file_0000000006f8820882ec970c54b8b1f6`
- Library folder: https://chatgpt.com/library/d/6b233ab41f5881919402c1ba4aa3618b
- The GitHub evidence record stores this manifest and checksum. The binary PDF is retained as a Library file; no claim is made that the binary was uploaded as a GitHub repository blob.

## Executive status

AI Council is a Python/Streamlit multi-seat council application presented on Android through a native WebView wrapper. Android v1.0.37 is the latest public owner-signed release in the accepted evidence. PR #316 removed a retired refresh-completion Toast resource and passed the owner-signed Android 15 in-place upgrade acceptance. The owner also confirmed that the old message disappeared on the physical handset; this is owner-attested, not an independent remote package-version read.

## Production and Android release

| Item | Accepted value |
|---|---|
| Production SHA | `17af0bf29b70543fd2424293fda1513eb648d7cc` |
| Android version | `1.0.37` / versionCode `37` |
| Package | `com.mamoussa.aicouncil` |
| Release tag / ID | `android-v1.0.37` / `484627695` |
| APK SHA-256 | `155908540222e4cd78f48763bd952e479ac6a749e8f7732fae189fce2ad09840` |
| Owner certificate SHA-256 | `D5CB909317ABA249FA3C64BE5D219E795E9A2288CE5C3345619344279C2E54D8` |
| Android Production workflow | `49775841463` — SUCCESS |
| Android 15 job | `153347255683` — SUCCESS |
| Main post-merge CI | `49775841365` — SUCCESS |
| Catalog / HOTFIX164.15/.16/.17 | `49775841382` / `49775841375` / `49775841416` / `49775841617` — SUCCESS |

PR #316 acceptance: in-place v1.0.36 → v1.0.37 upgrade PASS; old Toast resource ABSENT; startup and post-refresh UI probes ABSENT; native refresh and drag/position persistence PASS. The specific defect is CLOSED. No repeat screenshot or test request is pending absent a concrete recurrence.

## Architecture and data

- Web UI: Python + Streamlit Community Cloud.
- Android: native app with Android WebView.
- API 23: compatibility WebView route through the configured Cloudflare Worker because of the legacy TLS trust constraint; newer APIs use the Streamlit origin.
- A full PWA manifest/service-worker offline package has not been proven. No published iOS app is present in the accepted release evidence.
- Supabase authentication/session and conversation persistence code exists. Existing-record cross-session readback is CLOSED_PASS within the recorded scope; do not infer every conversation lifecycle case from that limited proof.
- Conversation lifecycle preserves Message → Request → Round; the council uses request/seat determinism, provider isolation, Free Cascade and a Shared Context Bridge.

## Providers and $0 policy

- Strict `$0`: no paid APIs, credits, services, paid fallback or non-authorized inference.
- Gemini integration is code-supported and fail-closed. Production allowlist observed in `providers.py`: `gemini-3.8-flash`, `gemini-3.7-flash`, `gemini-3.6-flash`, `gemini-3.5-flash-lite`, `gemini-3.1-flash-lite`, `gemini-3-flash-preview`. Code/configuration alone is not proof of a live provider response.
- Cloudflare Workers AI adapter allows `@cf/zai-org/glm-4.7-flash`, but production dispatch remains hard-disabled by `CLOUDFLARE_WORKERS_AI_RELEASE_HOLD = True`.
- Cloudflare account-wide Free/zero-cost status remains `PARTIAL_UNVERIFIED`; missing data and HTTP 403/404 do not prove zero charges or Free plan.
- Preserve G9 as `CLOSED — PASS WITH RECORDED RESIDUALS` and owner decision `PUBLIC BETA — GO`.

## Independent evidence classifications

| Topic | Classification |
|---|---|
| Android v1.0.37 / PR #316 | CLOSED / PASS |
| Existing-record cross-session persistence | CLOSED_PASS within accepted scope |
| Hosted Streamlit Runtime SHA/source bundle on latest Production | NOT_PROVEN |
| Cloudflare account-wide Free/zero billing | PARTIAL_UNVERIFIED |
| Live Gemini response for every allowlisted model | Not inferred from code; requires response evidence |
| Full PWA offline / iOS release | NOT_PROVEN / not published in accepted evidence |

## Roadmap

- **P0 — Release integrity:** retain signer/package/version/checksum provenance; investigate only reproducible new defects.
- **P1 — Runtime evidence:** keep hosted Runtime SHA, source bundle and UI revision distinct from CI status; reuse existing Cloudflare report without redundant account reads.
- **P2 — UX and compatibility:** improve WebView UX while retaining API 23 compatibility and Android PackageInstaller user confirmation; assess PWA/iOS as future separate products.
- **P3 — Council/provider growth:** improve result comparisons and multi-seat views; add providers only after exact Free-tier and live-response evidence; never introduce paid fallback or an unapproved local engine.

Planning windows (17 Dec 2026 onward) are proposals, not delivery promises: 0–30 days release integrity and runtime evidence; 31–60 days WebView UX and architectural assessment; 61–90 days evidence-led provider/council expansion.

## Governance

Read order: Continuity Protocol → Current State → Authoritative Baseline → newest actual Issue #79 comment → live Production HEAD and relevant PR/CI evidence. Never reopen closed gates or repeat successful tests without scope-matching evidence. Report only material deltas. Keep all evidence commits on an evidence-only branch; never change Production, releases, workflows, data, account settings, secrets, permissions, billing, Worker traffic, DNS or TLS under this report task.

## Primary references

- Production: https://github.com/Mamoussa1966/free-chat-app/tree/17af0bf29b70543fd2424293fda1513eb648d7cc
- Baseline: https://github.com/Mamoussa1966/free-chat-app/blob/evidence/acceptance/20261216-pr314-runtime-dom-closure/docs/AI_COUNCIL_AUTHORITATIVE_ACCEPTANCE_BASELINE_2026-11-30.md
- Continuity Protocol: https://github.com/Mamoussa1966/free-chat-app/blob/evidence/acceptance/20261216-pr314-runtime-dom-closure/evidence/continuation/AI_COUNCIL_CONTINUITY_PROTOCOL.md
- Current State: https://github.com/Mamoussa1966/free-chat-app/blob/evidence/acceptance/20261216-pr314-runtime-dom-closure/evidence/continuation/AI_COUNCIL_CURRENT_STATE.json
- Latest Issue #79 owner/project checkpoint: https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-7768430787
- PR #316: https://github.com/Mamoussa1966/free-chat-app/pull/316
- Android release: https://github.com/Mamoussa1966/free-chat-app/releases/tag/android-v1.0.37
