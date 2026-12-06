# 2026-12-06 — report (16) exact-head closure and runtime SHA copy control

## Report (16): new exact-current-HEAD evidence

Source: owner attachment `نص ملصق.txt`, JSON report (16), generated `2026-12-06T09:33:07Z`.

- Runtime process: PID 293; process start `2026-12-06T09:30:19.526Z`; source `linux_procfs`.
- Checkout: `gitops-v0.4-final` SHA `698d911f51faa8496490047f7f7a8040348e6fe9`, observed with `git_rev_parse_HEAD`.
- Source bundle complete; missing files empty; V26.3 loaded module fingerprints PASS.
- Read-only true; provider API calls 0; secrets exported false.
- Canonical Message / Request / Round counts are 16 / 16 / 16 and counters are consistent.
- Strict-live Bridge PASS for the explicit target Requests:
  - `025b74c0d0e044ac9a54cb56d4bd85f8`
  - `947c8cd69e0c4349892423af4751a426`
- Aggregate report status remains NOT_PROVEN due only to two non-target historical Requests `58f1dba1a5164b8caa12eb00be111b4c` and `6758325c035a492680030ed83a6368a7`, both missing `CASCADE_SUMMARIES` and `EXECUTED_MODELS`. Keep these records NOT_PROVEN; do not rerun the two successful target proofs.

The unmodified report JSON was saved as the sole changed evidence file on `evidence/hotfix16430/20261206-093307Z-698d911-report16`, commit `fb34a01fd84e6fd882148f29fd5740b625a96b89`.

## Independent deployed-commit closure

Workflow: [HOTFIX164.30 Deployed Commit-Bound Live Closure run 47634360927](https://github.com/Mamoussa1966/free-chat-app/actions/runs/47634360927).

Result: **SUCCESS**. Steps passed:
- evidence branch base and exact current Production HEAD verification;
- exact checkout of reported commit `698d911...`;
- frozen provider and release identity validation;
- complete offline regression suite;
- exact release ZIP and SHA-256 generation;
- source-bundle and runtime report independent binding;
- final deployed-commit closure assertion;
- Production HEAD stability check;
- verified candidate artifact publication after closure PASS.

Production HEAD remained `698d911f51faa8496490047f7f7a8040348e6fe9` before and after the workflow. This exact-head closure does not relabel the two historical non-target rows as PASS.

## Runtime SHA copy-button request

Production `main.py` had a caption and `st.code(runtime_commit)`, but not a distinct adjacent compact copy control. PR [#163](https://github.com/Mamoussa1966/free-chat-app/pull/163) now proposes:
- compact Arabic `📋 نسخ` button immediately beside the exact full runtime SHA;
- browser Clipboard API with legacy textarea copy fallback;
- brief copied/error button state;
- focused source regression test in `tests/test_council_mobile_ux.py`.

PR details:
- branch: `fix/ux/runtime-sha-copy-button-20261206`;
- head: `417a2483dffde271fde546a022e6e123523534e6`;
- base: current Production `698d911...`;
- only `main.py` and `tests/test_council_mobile_ux.py` changed;
- OPEN / DRAFT / mergeable; no reviews or review threads at last check.
- AI Council CI, Mobile UI acceptance browser smoke, Voice virtual-microphone browser smoke and Supabase RLS database checks all returned SUCCESS.

PR #159 reuse was attempted. GitHub rejected reopening it with HTTP 422 because its branch was force-pushed/recreated. PR #163 was then created as the minimal separate review request. The old branch tip `7ec25d4b3921b13ed29d0e4c7b4fde7ff10231f2` remains preserved by immutable SHA; it was not merged into Production.

PR #163 remains unmerged and no deployment was initiated. The copy button is implemented in the review branch, not yet present in the Production app. A separate owner authorization is required before merge/deploy.

## Safety and release status

- Owner release decision remains **PUBLIC BETA — GO**.
- G9 CLOSED — PASS and Auth Refresh PASS remain unchanged.
- Strict $0. No provider calls, secrets, production writes, Auth/RLS changes, Cloudflare changes, billing/permissions changes, merge or deployment occurred during this work.
- No successful historical target was rerun; no missing historical artifacts were fabricated.
