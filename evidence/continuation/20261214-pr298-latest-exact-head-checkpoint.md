# PR #298 latest exact-head checkpoint — 2026-12-14

## Current proposal

PR #298 remains Draft/open/unmerged:
- Production base: `a07cd820384cc726b560e8e6b43647cb6c286520`
- Latest PR head: `0dd17005767605faea8a379a357b0038dfea89a5`
- Seven code commits plus the eighth browser-test threshold commit; compare is 8 ahead / 0 behind with exactly three files changed: `main.py`, `tests/browser/test_mobile_acceptance.py`, `tests/test_council_mobile_ux.py`.

## Exact-head history and corrections

- Run `49385858751` (AI Council CI) succeeded. Run `49385858787` proved the visible design marker/styles rendered, but the title/panels pushed the Send action below the 390×844 first fold (composer y=815.44; Send y=1000.44), and desktop composer y=904.94. The design was compacted for phone and the participant selector is collapsed initially.
- Run `49386679401` completed with 1,337 passed / 3 skipped and two static source-contract failures. The tests were updated to assert the keyed panel/expander order instead of the former unwrapped source statement.
- Run `49386925183` (CI), `49386924954` (Voice) and public-shell part of `49386925125` succeeded. The mobile/Auth run `49386925051` passed Auth and exposed a stale radius assertion (18px expected versus 16px actual) and desktop Send at y=967.38. The next styling commit corrected the radius and tightened the shared vertical rhythm.
- Run `49387404371` (CI), `49387404408` (Voice), and public-shell part of `49387404338` succeeded. The phone browser run `49387404318` passed Auth and desktop layout but stopped in the phone style assertion because it expected padding >=12px while the compact CSS produced 7.68px. The assertion is now aligned to >=7.5px, preserving the compact UI; the phone first-fold/send assertions are further down the same test and had not yet executed on that head.

## Current exact-head checks

For head `0dd17005767605faea8a379a357b0038dfea89a5`, the following PR checks were in progress at the time of this checkpoint:
- AI Council CI `49387817718`
- Mobile UI acceptance browser smoke `49387817703`
- Supabase RLS database tests `49387817693`
- Voice virtual-microphone browser smoke `49387817710`
- Live runtime identity workflow `49387817784` (deployed-runtime SHA job is skipped for PR; public-shell portion is running)
- Push-triggered AI Council CI `49387805087`

Do not claim the phone first-fold acceptance passes until the current `49387817703` run completes. No PASS is claimed for any current-head in-progress run.

## Safety boundary

No Production merge/deployment, no Android APK rebuild/publication, no provider/API call, no Production Auth/database/RLS write, no Cloudflare/Worker/account operation, and no secrets/permissions/billing/DNS/TLS or user-data mutation. Strict $0.
