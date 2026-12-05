# AI Council UX and Performance Audit — Safe Refactor Plan
Date: 2026-12-05

## Status and scope

This is a planning-only draft based on production commit `56d17132a15305ed9a6af592c0e5d23458f162fb`.
It changes no application code, runtime configuration, secrets, provider policy, authentication, database policy, Cloudflare configuration, traffic, or deployment.

The intent is to preserve the product decision: a simple group AI chat room on the surface, with advanced operational controls available but not competing with the conversation.

## Evidence reviewed

- `main.py` on `gitops-v0.4-final`: the main Streamlit application is approximately 7,119 lines.
- `_render_sidebar()` renders provider diagnostics, platform health, security/context audits, conversation management, history, and backup controls in the sidebar.
- The message composer is a multiline `st.text_area` in a form, with a 20,000-character boundary and explicit send action.
- Provider participation is opt-in per message; the default selection is empty and sending is gated.
- Technical audit sections include collapsed expanders.
- `tests/test_council_mobile_ux.py` already protects composer behavior, provider dispatch gating, privacy messaging, and collapsed audit sections.
- `tests/browser/test_mobile_acceptance.py` exercises a 390x844 mobile viewport, sidebar actions, collapsed audits, composer limits, disabled send with no eligible providers, and horizontal overflow.

## Findings: friction vs. confirmed defects

### Confirmed UX friction

1. The sidebar's first visible area gives substantial space to diagnostics and platform controls before conversation management.
2. Provider diagnostics expose several separate actions in the default sidebar view.
3. The main room displays release/policy/status information before the participant selector and composer.
4. Participant selection is intentionally explicit and currently expanded by default. It must remain immediately understandable and must never be hidden in a way that causes accidental provider calls.

### Not established

- No measured latency regression has been demonstrated.
- The 7,119-line size of `main.py` is a maintainability concern, not proof of slow runtime.
- No RTL defect is confirmed from source inspection alone.
- Existing mobile tests are evidence of current safeguards, not proof that every device/browser combination is flawless.

## Proposed implementation, in small reversible steps

### Step A — Sidebar information hierarchy

- Keep conversation history, new conversation, rename, backup, and clear actions easy to locate.
- Group provider diagnostics and platform health/security/context audits under a clearly named advanced/technical section, collapsed by default.
- Avoid nested Streamlit expanders; preserve existing audit outputs and action keys.
- Do not change diagnostic functions, provider calls, authentication, persistence, or deletion semantics.

### Step B — Main-room hierarchy

- Keep the AI Council identity, conversation timeline, participant selection, and message composer prominent.
- Condense secondary release/policy/status copy into a compact, readable status area without removing privacy or zero-cost disclosures.
- Keep participant selection visible and explicit; do not change its empty default, opt-in semantics, or send gate.
- Preserve multiline entry, attachments, voice behavior, character limit, and the explicit send button.

### Step C — Maintainability only if justified

- Do not split `main.py` as part of the initial UX patch.
- Consider extraction only after identifying a cohesive, low-coupling component and adding behavior-equivalence tests.
- No broad CSS rewrite or unverified RTL assumptions.

## Acceptance criteria for any implementation PR

1. Existing unit tests for mobile composer and dispatch gating remain unchanged in expected behavior.
2. Existing mobile browser acceptance passes at 390x844.
3. No horizontal overflow at the tested viewport.
4. Technical diagnostics are collapsed by default while remaining reachable.
5. Conversation history, new chat, backup, and clear controls remain reachable and retain their current semantics.
6. Participant selection remains explicit, starts empty, and never triggers a provider call without user selection.
7. User-only save mode remains available.
8. No new provider API calls, paid services, paid fallback, local impersonation, or automatic model routing.
9. No changes to Supabase/Auth/RLS, Cloudflare, secrets, billing, permissions, production traffic, or deployment.
10. No claim of performance improvement without before/after measurements.

## Verification strategy

- Run only targeted existing tests plus new tests directly covering modified layout behavior.
- Run the mobile browser acceptance test if its local Playwright/Chromium prerequisites are available.
- Record skipped tests and missing prerequisites explicitly; do not treat skipped as passed.
- Compare the PR against the exact production base SHA and check for unrelated files.
- Keep the PR in draft until the owner reviews the actual UI diff and test evidence.

## Open pull-request coordination

At audit time, nine PRs were open, including existing dispatch, security, authentication, and documentation work. This UX work must remain isolated and must not retarget, rebase, merge, or modify those PRs. Recheck the current production base before any implementation.

## Explicit non-actions

This plan does not authorize or perform a merge, deployment, production setting change, provider activation, paid subscription, billing action, secret access, or permission change.
