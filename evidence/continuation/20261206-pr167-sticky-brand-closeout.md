# PR #167 — Fixed AI Council artwork while page content scrolls

Date: 2026-12-06  
Status: **Implementation and exact-PR-head acceptance PASS; draft review only; not merged or deployed.**

## Owner-approved behavior
- The original approved AI Council PNG remains fixed at the top of the main room.
- Text and data below it move vertically as the main content scrolls.
- The artwork itself does not scroll, resize, crop, animate, or change.
- The image keeps its original aspect ratio, full-width mobile rendering, full opacity, and original colors.

## Implementation
- Production baseline: `gitops-v0.4-final` HEAD `2e8f07214fcfea72a4ff1df8035fa0bf13cce022`.
- PR: [#167](https://github.com/Mamoussa1966/free-chat-app/pull/167), draft, targeting `gitops-v0.4-final`.
- Final PR head: `c08d830c95240409039e9c5e8513de69999b79ae`; compare result is 7 commits ahead, 0 behind relative to the unchanged Production HEAD.
- Three files changed: `main.py`, `tests/test_council_mobile_ux.py`, and `tests/browser/test_mobile_acceptance.py`.
- The existing `.st-key-council-brand` gets `position: sticky; top: 0; z-index: 1000` and an opaque theme-aware background.
- Streamlit renders the keyed container inside a layout wrapper whose height initially equaled the image height. That prevented sticky movement. A targeted `:has(> .st-key-council-brand)` selector applies `display: contents` to that wrapper so the sticky brand participates in the full-height main vertical block. This was confirmed by the phone browser test.
- The browser acceptance scrolls the actual Streamlit `stMain` scroll container, confirms the brand remains pinned at the viewport top, and verifies the image dimensions remain unchanged. Unit acceptance checks the CSS contract.
- Original image path and image-rendering call are unchanged.

## Exact final PR-head CI
All applicable workflows passed on final PR head `c08d830c95240409039e9c5e8513de69999b79ae`:
- AI Council CI — run `47657139187`: SUCCESS.
- Mobile UI acceptance (real 390×844 phone viewport and Auth UI) — run `47657139206`: SUCCESS.
- Voice virtual-microphone browser smoke — run `47657139196`: SUCCESS.
- Supabase RLS isolated local-stack tests — run `47657139186`: SUCCESS.
- Dependabot Python Compatibility was skipped by its normal workflow condition.

## Debugging record
- First mobile attempt incorrectly assumed the document window was the scrolling element; Streamlit uses `stMain`.
- The next run identified the real layout issue: the brand's immediate `stLayoutWrapper` was only as tall as the logo. Flattening that wrapper fixed the containing-block constraint.
- One intermediate test-only edit omitted the selected `scroller` reference; it was corrected before final acceptance.
- Final mobile viewport acceptance passed. Earlier failed attempts are retained as diagnostic history, not counted as final acceptance.

## Release and safety boundary
- PR #167 remains **DRAFT / OPEN**. No merge or deployment was performed or authorized by this request.
- Production HEAD remains `2e8f07214fcfea72a4ff1df8035fa0bf13cce022`; it was not mutated.
- No provider/API request, paid operation, database/Auth/RLS mutation, Cloudflare/Worker change, secret/permission/billing/traffic change, or deployment operation occurred.
- Strict $0 policy preserved.
- Existing owner release decision **PUBLIC BETA — GO** and all previously recorded project gate dispositions remain unchanged.
