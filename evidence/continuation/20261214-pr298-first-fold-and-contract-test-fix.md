# PR #298 exact-head verification corrections — 2026-12-14

## Head and scope

PR #298 remains Draft / open / unmerged:
- Base Production SHA: `a07cd820384cc726b560e8e6b43647cb6c286520`
- Latest PR head: `17c01e3f86f402453c739c2c294e08aaec123224`
- Compare: 7 commits ahead, 0 behind; exactly three files (`main.py`, `tests/browser/test_mobile_acceptance.py`, `tests/test_council_mobile_ux.py`).

## Findings from exact-head checks

Initial PR-head CI run `49385858751` succeeded. Initial mobile browser run `49385858787` proved the visible redesign markers and computed styles appeared, but failed the existing first-fold requirement: at 390×844 the composer began at y=815.44 and Send at y=1000.44; the desktop composer also fell below its 900px viewport. The correction compacted the intro/panels on mobile and collapsed participant selection by default while retaining the visible expander and the option to open it.

The next CI run `49386679401` completed with 1,337 passed / 3 skipped and two failures in `tests/test_council_mobile_ux.py`; both were `ValueError: substring not found` because static source tests still expected the old unwrapped participant-expander statement with `expanded=True`. Those contracts were changed to assert the keyed panel/container order and the collapsed participant expander, not the former source layout.

The next mobile run `49386925051` passed its Auth browser job and failed the UI job on two assertions: the mobile radius assertion expected 18px while the active breakpoint set 16px, and the desktop Send button remained at y=967.38 (>900). The latest correction set the responsive panel radius to 18px and further tightened vertical margins/padding and heading/caption rhythm so the desktop Send action can remain above the fold.

Other completed exact-head checks:
- AI Council CI `49386925183`: SUCCESS.
- Voice virtual-microphone browser smoke `49386924954`: SUCCESS.
- Public Streamlit shell portion of runtime workflow `49386925125`: SUCCESS; its deployed-runtime identity job was skipped on this PR.
- The older mobile and RLS jobs were cancelled when newer commits superseded their heads; do not treat cancellation as failure or success.

## Latest-head verification in progress

At latest head `17c01e3f86f402453c739c2c294e08aaec123224`, these exact PR workflows had started and were not yet complete when recorded:
- AI Council CI `49387404371`
- Mobile UI acceptance browser smoke `49387404318`
- Supabase RLS database tests `49387404221`
- Voice virtual-microphone browser smoke `49387404408`
- Public Streamlit shell workflow `49387404338` (runtime SHA job skipped on PR)

No PASS is claimed for these in-progress runs.

## Safety boundary

No Production merge/deployment and no Android APK rebuild/publication. No provider calls, Production Auth/database/RLS writes, Cloudflare/Worker/account action, secrets/permissions/billing/DNS/TLS mutation or user-data change. Strict $0.
