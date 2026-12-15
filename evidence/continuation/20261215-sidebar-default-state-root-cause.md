# AI Council — Android main-room visibility / sidebar startup root cause

Date: 2026-12-15 (Asia/Riyadh)

## User evidence

The supplied Android screenshot shows the Streamlit sidebar expanded over roughly three quarters of the usable viewport. The logo is visible above it, while the main Council content is reduced to a narrow strip on the right. This is a real first-view usability defect: the primary room is not the initial visible surface.

## Root cause confirmed in source

The deployed production entrypoint `app.py` contains:

```python
st.set_page_config(
    page_title="AI Council — Free Cascade",
    page_icon="ai_council_brand.png",
    layout="wide",
    initial_sidebar_state="expanded",
)
```

The explicit `expanded` setting opens the drawer at startup. Git history for `app.py` shows this setting is longstanding; the latest icon change on 2026-12-08 retained it. This is not a merge conflict introduced by PR #298.

## Why earlier mobile acceptance missed it

The mobile browser fixture in `tests/browser/test_mobile_acceptance.py` launched `main.py` directly, not the deployed `app.py` entrypoint. That bypassed `st.set_page_config(... initial_sidebar_state="expanded")`. The test later opened the sidebar to inspect its diagnostic sections and closed it before composer acceptance, but never asserted the initial production entrypoint state. Therefore it could pass while the real app started with an expanded drawer.

## Prior UX decisions reconciled

- PR #246 (merged at `39609f85983f905554d864423b2dc5c81d4272fa`) retained the full-width approved logo and kept the Council/chat surface in the main page. It deliberately moved only account/provider eligibility, zero-cost and privacy details to the sidebar.
- PR #184 (merged at `e4e4d9b74d54416f30a4634b7a52ebb99c408c73`) moved the advanced runtime report into the sidebar, matching the owner's explicit request for advanced operational details there.
- PR #277 and #281 retained the main text composer/Send action and responsive first-fold layout.
- PR #298 (merged at `bddda14fb2c5651685ec5fe98a148a8cb9e307a0`) added the visible RTL room intro, participant and composer panels. It did not move those main-room elements into the sidebar. Its browser test, however, still used `main.py`, leaving the entrypoint mismatch untested.

## Bounded correction opened

PR #299: https://github.com/Mamoussa1966/free-chat-app/pull/299

Feature branch: `fix/mobile-sidebar-default-collapsed-20261215`

Base: Production `bddda14fb2c5651685ec5fe98a148a8cb9e307a0`

Head: `bc9e102f795810c66fffe6484b12814b9320cdb0`

Exactly two files:
- `app.py`: change initial sidebar state from `expanded` to `collapsed`; user can still open settings/diagnostics from the normal sidebar toggle.
- `tests/browser/test_mobile_acceptance.py`: launch the actual production entrypoint `app.py`, then assert the sidebar is collapsed immediately after initial render and the main surface is visible. Existing test flow still opens the sidebar to verify advanced controls and closes it before primary composer acceptance.

No UI content was removed, no main-room content was moved, and no provider, session, Auth, persistence, dispatch, voice, database, Android APK, Cloudflare/Worker, secret, permission, billing, DNS/TLS or user data was changed. Strict $0.

## Validation state at checkpoint

- PR #299 is open, non-draft, mergeable, based on exact Production HEAD, 2 commits ahead / 0 behind.
- AI Council CI run #49461054994 was still PENDING at checkpoint. No pass is claimed and PR #299 has not been merged.
- The post-PR #298 anonymous live-runtime identity run #49390559471 completed FAILURE after 19 attempts and a 10-minute TimeoutError. Its sanitized result reports app health HTTP 200 but `runtime_commit=NOT_PROVEN`, `main_room_ui_revision=NOT_PROVEN`, and source bundle incomplete. It does not establish a wrong Production SHA; the existing baseline documents the anonymous Streamlit hosting/authentication boundary. Do not change sharing/privacy settings or use paid browser automation to bypass it.
- PR #298's post-merge mobile browser test #49390559708 passed, but it exercised the local fixture launching `main.py`; it did not validate the production entrypoint startup configuration. This is why the new test corrects the fixture rather than repeating the already-passing old test unchanged.

## Durable evidence

- Production HEAD at PR #299 creation: `bddda14fb2c5651685ec5fe98a148a8cb9e307a0`.
- Issue #79 latest prior checkpoint: https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-7713716620
