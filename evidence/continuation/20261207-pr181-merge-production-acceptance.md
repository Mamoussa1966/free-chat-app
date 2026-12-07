# PR #181 — Phase 6 Sidebar visibility and compact pre-send copy: merge and Production acceptance

Date: 2026-12-07 (Asia/Riyadh)
Repository: `Mamoussa1966/free-chat-app`
Production branch: `gitops-v0.4-final`

## Owner authorization and merge

- Owner explicitly authorized merge and deployment of PR #181 in chat on 2026-12-07.
- PR: https://github.com/Mamoussa1966/free-chat-app/pull/181
- Base before merge: `40dda1eb81737858565bb498a15612d22de784c0`
- Exact tested PR head: `656532d5833dd39ef14a53e616b9ea330da0d7ab`
- Merge method: squash.
- Merge commit: `97fd89597e84516fd8ef5b271b4c95a5b0b7b04f`
- Merged at: `2026-12-07T12:37:47Z`.
- The merge commit is GitHub-verified (`verification.verified=true`), and its parent is exactly the pre-merge Production SHA.
- After merge, the protected Production branch ref was independently fetched and matched the merge SHA exactly.
- PR state: CLOSED / MERGED.

## Scope delivered

1. Phase 6 is surfaced directly in the application Sidebar as `🧪 المرحلة السادسة — فحص محتوى المصدر`, instead of remaining hidden inside the nested collapsed Request evidence dossier.
2. It selects only a previously saved Request and a stored claim/source reference that is linked exactly. The Phase 6 button is disabled unless the saved dossier is `READY` and the exact source URL has status `HTTPS_URL_SYNTAX_VALID_ONLY` with a matching stored claim reference.
3. No source is substituted when there is no qualifying link. No external fetch occurs automatically; the existing bounded public-HTTPS retrieval still occurs only after explicit user click. Existing lexical-screening labels remain candidates, not factual verdicts.
4. `تفاصيل لقطة ما قبل الإرسال` now contains a compact 54×27 px `نسخ` button. It copies the complete serialized preflight JSON and keeps the existing visible JSON snapshot intact.
5. Updated unit and mobile browser acceptance tests cover the complete payload, HTML-safe encoding, visible/fail-closed Phase 6 state, and clipboard contents.

PR files changed: `main.py`, `tests/test_council_mobile_ux.py`, `tests/browser/test_mobile_acceptance.py`. No Worker source/configuration, database migration, provider core, credential, or billing file changed in this PR.

## Exact PR-head validation

PR head `656532d5833dd39ef14a53e616b9ea330da0d7ab`, base `40dda1eb81737858565bb498a15612d22de784c0`:

- AI Council CI run #47819198731 — SUCCESS; 1,258 passed, 3 skipped.
- A duplicate CI/push run #47819190046 — SUCCESS.
- Mobile UI / real Council phone viewport #47819198477 — SUCCESS; the phone browser verified Phase 6 is visible and disabled without a saved Request, then opened the pre-send snapshot, clicked the compact copy control, read clipboard JSON, and verified the complete eligible/blocked seat arrays.
- Supabase Auth login/encrypted restore/account switching #47819198477 — SUCCESS.
- Voice virtual-microphone/browser #47819198545 — SUCCESS.
- Isolated local Supabase RLS / two-account isolation #47819198582 — SUCCESS.
- Supabase Preview on the PR head was SKIPPED by the then-existing preview-branch integration setting; it does not affect this UI-only PR.

## Exact Production merge-SHA checks

All listed checks are bound to `97fd89597e84516fd8ef5b271b4c95a5b0b7b04f` unless stated:

- AI Council CI run #47822053446 — SUCCESS; 1,258 passed, 3 skipped. Release candidate SHA-256: `c9e6f7bb468f33cf2942464da8e8ee3e6262cb7941b3ea2526ad29dde21871c7`; artifact #16059913639; uploaded artifact digest `sha256:2d45bf8221ae98c10dd6a4227a9bedb88835183b15f153b6e6d3544b113a9050`.
- HOTFIX164.15 run #47822053664 — SUCCESS; 1,258 passed, 3 skipped. Artifact #16060247563; uploaded artifact digest `sha256:37505805ccf9d88de455c9d034ad4b4aef6784403a3dcd6709d415bc44b0e725`. The optional Publish job was SKIPPED by the existing explicit final-closure gate; no release publish was performed.
- HOTFIX164.16 run #47822053472 — SUCCESS; 1,258 passed, 3 skipped. Artifact #16060102818; uploaded artifact digest `sha256:c8cb2dc2d91c7fb5e5be5dfd1cbe3c890b90f679a3101071e2a0f4c8ba029cdb`.
- HOTFIX164.17 run #47822053436 — SUCCESS; 1,258 passed, 3 skipped. Artifact #16060656033; uploaded artifact digest `sha256:3becb9e3943f50ddf41f33585ab8f59be4813e74c6118358b8c7500ed27a80bb`.
- Mobile UI / phone viewport run #47822053457 — SUCCESS; 1 browser acceptance test passed in 10.89s, including the new Sidebar visibility/fail-closed and clipboard flow.
- Voice virtual-microphone/browser run #47822053464 — SUCCESS.
- Supabase Preview check #146639105764 — SUCCESS.
- HOTFIX164.15 publication step #146639370610 — SKIPPED by the existing explicit final-closure gate.
- Read-only production/workflow status run #47822224280 — SUCCESS; artifact #16060987108; digest `sha256:15729ac4d010a4e230ebfd02879e29abf2b477e8d0642ed0933388b19c3a5b3c`.

The protected Production branch ref was independently verified equal to the exact merge SHA.

## Read-only Supabase and Cloudflare evidence

Controlled Account run #47822053603 completed successfully as a workflow and produced sanitized artifact #16061370942 (size 3,827 bytes; uploaded digest `sha256:1e09ba2ebabe4297496a1375c9059aa4561b9e95f5925a9d83c70cfec0d9bbba`). The report is SHA-256 `ae0b3e53d75c0b775e31fd9036f07ad50b5fbc78e6bcc0b969d71be2a98fcafc`, bound to source SHA `97fd89597e84516fd8ef5b271b4c95a5b0b7b04f`.

Internal report classification remains **`PARTIAL_UNVERIFIED`**, despite workflow execution SUCCESS:

- Supabase Auth and PostgREST reads returned HTTP 200 and PASS.
- Cloudflare Worker deployments and health reads returned HTTP 200; service/release identity checks were positive.
- Cloudflare Observability/script settings reads were classified PASS; several optional fields were not returned and were not treated as failures.
- Cloudflare account subscription/history reads returned zero rows; billing profile and unpaid invoices returned HTTP 404; billing credits had no record. These do not establish a Free plan or zero charges.
- Billable Usage v2 usage and cost reads each returned HTTP 403; Workers AI metered usage and cost remain UNVERIFIED. Estimate-only Workers AI Analytics is not a billing meter.
- The report sees one active serving Worker version at 100% traffic but cannot map that serving version to the exact current Worker-source build. `active_version_source_mapping.status=MISMATCH_ACTIVE_VERSION_NOT_BUILT_FROM_CURRENT_PRODUCTION_SHA` remains an evidence residual.
- Streamlit live process SHA/start time remain unverified in the report.

A Cloudflare Workers Builds check completed successfully with Build ID `045c2916-83ca-4b16-ae76-783b1f6ba1ae` and Version ID `f30a73a9-286a-4388-9b3b-1df98b5692fd`. This was an automatic build check; this PR changed no Worker source/configuration. Active traffic/source mapping remains unverified. No manual Worker deployment, traffic mutation, billing change, token scope change, secret/permission change, or database/Auth/RLS write was performed.

## Runtime and deployment boundary

- Owner's pre-merge runtime attestation in the immediately preceding conversation reports checkout SHA `40dda1eb81737858565bb498a15612d22de784c0`, which was the pre-merge Production HEAD. It is not reusable as an attestation for `97fd89597e84516fd8ef5b271b4c95a5b0b7b04f`.
- GitHub Production branch update and all exact merge-SHA automation/browser checks are independently verified.
- The connected Streamlit hosted process itself has **not yet been owner-attested** on the new merge SHA. Therefore do not claim a live hosted Runtime Match or exact process start/PID on `97fd895...` until a fresh Runtime diagnostic is supplied from the app.
- The GitHub production push was completed; any Streamlit Cloud auto-reload/deploy is not independently observed from this GitHub evidence alone.
- Owner release decision remains `PUBLIC BETA — GO`; G9 remains `CLOSED — PASS WITH RECORDED RESIDUALS`. Do not reopen either because of the report's PARTIAL_UNVERIFIED status.

## Safety boundary

No provider/model API call, live source fetch, paid service, billing probe by an operator, Production DB/Auth/RLS write, Message/Request/Round creation, secret or permission mutation, Worker source/config mutation, manual Worker deployment, traffic change, or release publish occurred as part of PR #181. The automatically triggered controlled-account read-only workflow and Worker Builds check are separately identified above.

The next evidence delta needed is only a fresh owner-supplied Runtime diagnostic from Streamlit on exact SHA `97fd89597e84516fd8ef5b271b4c95a5b0b7b04f`; do not reuse the pre-merge process details.
