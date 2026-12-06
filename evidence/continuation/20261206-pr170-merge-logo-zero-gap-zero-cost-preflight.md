# PR #170 — logo zero-gap and local zero-cost preflight — merged 2026-12-06

## Promotion identity

- Pull request: https://github.com/Mamoussa1966/free-chat-app/pull/170
- Feature branch: `feat/zero-cost-preflight-logo-gap-phase1-20261206`
- Final feature head: `3d828b12dabf21eed950abc45689aaa982ea3b97`
- Squash merge commit: `d242274c74dd6ebeb2664215a100ded3491238be`
- Merged at: `2026-12-06T17:37:40Z`
- Production branch: `gitops-v0.4-final`
- Freshly re-read Production branch HEAD after merge: `d242274c74dd6ebeb2664215a100ded3491238be`
- PR state: CLOSED / MERGED; base branch remained Production. Production branch remains protected.

## Delivered scope

1. Logo/content vertical spacing:
   - Main content top padding is zero.
   - The vertical block containing the fixed Council brand is targeted and its flex `gap` / `row-gap` are set to zero.
   - The wrapper immediately following the logo spacer and the first heading have their top margin/padding removed.
   - Existing full-width/contained image, exact fixed-logo geometry, full-height spacer, and zero-scroll-motion assertions remain in place.
   - The browser test was corrected to inspect the first visible semantic content after the logo spacer, including Streamlit `stElementContainer` siblings, rather than skipping those nodes and selecting a later layout wrapper.

2. Local-only Zero-Cost preflight in Sidebar:
   - Counts seats for which the existing `get_model_candidates_for_dispatch` allowlist currently returns eligible candidates, and counts the remaining seats as blocked/not eligible.
   - It performs no provider request, inference, billing probe, or network/API request.
   - This panel is a local dispatch-readiness indicator only. It does not independently attest to a provider's external billing plan, metered usage, or invoice balance; the existing dispatch-time zero-cost rules remain authoritative.

## Exact feature-head acceptance

All required PR checks below completed on the same feature head `3d828b12dabf21eed950abc45689aaa982ea3b97` before merge:

- AI Council CI [#47679972298](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47679972298): SUCCESS.
- Mobile UI acceptance [#47679972391](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47679972391): SUCCESS; real 390×844 browser viewport, phone test `1 passed in 8.46s`. The first-visible-content/logo-spacer gap assertion passed within 1 CSS px, and existing pinned-logo checks passed.
- Voice smoke [#47679972112](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47679972112): SUCCESS.
- Supabase Auth browser login/encrypted restore/account switching: SUCCESS, nested job in Mobile run #47679972391.
- Isolated Supabase RLS / two-account isolation [#47679972097](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47679972097): SUCCESS. The local Supabase stack started, migrations applied, PostgreSQL RLS tests passed, and the local stack was stopped. This was not a Production database write.
- Push-triggered AI Council CI [#47679968494](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47679968494): SUCCESS.
- Dependabot Python compatibility was SKIPPED as expected; it is not an acceptance failure.

## Exact Production merge-SHA checks

All checks below completed on exact Production merge SHA `d242274c74dd6ebeb2664215a100ded3491238be`:

- AI Council CI [#47680263148](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47680263148): SUCCESS; release identity, regression/package, release ZIP, and checksum sidecar steps succeeded.
- Mobile UI acceptance [#47680263137](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47680263137): SUCCESS; real phone viewport test `1 passed in 8.99s`.
- Voice smoke [#47680263070](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47680263070): SUCCESS.
- HOTFIX164.15 [#47680263049](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47680263049): SUCCESS.
- HOTFIX164.16 [#47680263073](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47680263073): SUCCESS.
- HOTFIX164.17 [#47680263187](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47680263187): SUCCESS.
- Controlled Account Acceptance [#47680263060](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47680263060): workflow SUCCESS, but report classification `PARTIAL_UNVERIFIED`. Report SHA-256: `12bc25e0400ac911d4993cc740ca0b44c034d5288536e6196763ae42c4568fb3`; artifact #16000741982, archive SHA-256 `7d49cd6e8719e40006ed4dda4e5a2c40a46404bb0a49fde13a4675ea90a92347`. Preserve the report's unverified Cloudflare billing/usage and live-runtime residuals; a successful workflow exit does not convert the report to PASS and does not prove zero billing.

## Safety, deployment, and remaining boundaries

- No provider API calls or inference were issued by the preflight.
- No paid operation, Cloudflare Worker deployment/config/traffic change, Production Supabase DB/Auth/RLS write, secret/permission change, billing mutation, or provider-setting change was performed.
- Strict $0 policy remains in force.
- The GitHub production source is promoted and verified at merge SHA `d242274c74dd6ebeb2664215a100ded3491238be`. The private Streamlit hosting process SHA/start time/PID was not independently attested in this run; do not describe the live process as proven to be running the new SHA until the existing runtime diagnostic from the live app confirms it.
- No Cloudflare Worker deployment is implied by this Streamlit source merge.
- Owner release decision remains **PUBLIC BETA — GO**. G9 remains **CLOSED — PASS WITH RECORDED RESIDUALS**. Do not rewrite either from the Controlled Account report's `PARTIAL_UNVERIFIED` result.

## Scope limitation

This completes the PR #170 first slice only: logo/content zero gap plus local-only dispatch preflight. Council agreement/dissent matrix, operational evidence cockpit, and decision-record export remain separate future development candidates; they are not claimed as implemented by this PR.
