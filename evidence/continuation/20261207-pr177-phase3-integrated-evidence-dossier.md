# PR #177 — Phase 3 Integrated Request Evidence Dossier

**Recorded:** 2026-12-07  
**Production base:** `dec7320db7fb4422a5f7a98d74bc1a39fe510f26`  
**Final tested feature head:** `735ebdae1af8b008348cf6b80d9d3e886b9697b7`  
**Squash merge / Production SHA:** `083bd6b80e07142d23b9fdbeed8f1a2ac60ec46c`

## Delivered

Phase 3 adds one integrated, read-only evidence dossier for one explicitly selected existing Request.

- Joins the Phase 1 redacted decision record and cross-provider exact-normalized-text evidence matrix with Phase 2 deduplicated Request history and per-provider/seat cross-round comparison.
- Produces a request summary, response/source coverage counts, safe source index, and human-review queue for unique provider text and round-only statements.
- Does not classify a unique statement or a round difference as a proven contradiction.
- Human adjudication remains explicit and unrecorded: `decision=NOT_RECORDED`, `automatic_verdict=false`, `semantic_assessment=NOT_COMPUTED`, `factual_verification=NOT_PERFORMED`, and `source_verification=NOT_PERFORMED_NO_EXTERNAL_LOOKUP`.
- Safe export redacts prompt/response secrets, strips URL query strings/fragments, never exports the raw Request ID, and includes a deterministic SHA-256 integrity digest.
- Unknown Request selection fails closed with `REQUEST_NOT_FOUND`; it never substitutes another Request.
- The UI exposes the dossier and its four summary metrics in two mobile-friendly rows, with JSON export and integrity reference.

## Exact feature-head acceptance

Final feature head: `735ebdae1af8b008348cf6b80d9d3e886b9697b7`.

- AI Council CI / regression and package, PR run #47794081689: SUCCESS; **1,245 passed / 3 skipped**.
- AI Council CI push #47794070271: SUCCESS; full release round-trip, detached checksum and ZIP integrity passed.
- Mobile UI acceptance #47794081481: SUCCESS; phone viewport and nested Supabase Auth login/encrypted restore/account-switching jobs both SUCCESS.
- Voice virtual-microphone #47794081683: SUCCESS.
- Isolated Supabase RLS/two-account database tests #47794081939: SUCCESS; local Supabase stack started, migrations/reset completed, PostgreSQL RLS suite passed, local stack stopped successfully.
- Supabase Preview and Dependabot Python Compatibility were SKIPPED by configured conditions.
- The first draft head had one UI source-string assertion that assumed a single-line call; it was corrected in test-only commit `735ebdae...`. The final tested head above is fully green; no application behavior change was needed for that correction.

## Merge and exact Production acceptance

- PR [#177](https://github.com/Mamoussa1966/free-chat-app/pull/177) was squash-merged at `2026-12-07T09:53:57Z`.
- Protected Production `gitops-v0.4-final` was independently re-read and points exactly to `083bd6b80e07142d23b9fdbeed8f1a2ac60ec46c`.
- The merge contains four files only: `council_evidence_tools.py`, `main.py`, `tests/test_council_evidence_tools.py`, and `tests/test_council_mobile_ux.py`. No file deletions.
- Exact Production push workflows all completed SUCCESS:
  - AI Council CI #47794647093.
  - Mobile phone viewport #47794646951 (phone test SUCCESS; nested Auth job SKIPPED on the push event; feature-head Auth acceptance above is PASS).
  - Voice #47794647122.
  - HOTFIX164.15 #47794647025.
  - HOTFIX164.16 #47794646969.
  - HOTFIX164.17 #47794647038.
- The HOTFIX164.15 publish-after-final-closure step was SKIPPED by its configured gate; this is not evidence of a separate artifact/Worker deployment.
- No Cloudflare Worker source file is changed by PR #177; no Worker deployment is claimed.

## Safety and preserved contracts

- Read-only projection of existing application-owned records. Input immutability, zero new Message/Request/Round records and zero provider/network/billing calls are covered by tests.
- No provider/API inference, external source lookup, billing probe, Production database/Auth/RLS write, secret/permission/billing change, or paid operation.
- Frozen provider identity, VERSION.txt, release identity, HOTFIX145 and V26.3 lifecycle contracts are preserved.
- No production secrets, configuration, Worker deployment, traffic change, or billing setting was modified.
- The Production branch merge is verified. A separate owner-visible live Streamlit Runtime attestation for the new SHA `083bd6b...` has not yet been supplied; do not claim a directly inspected host process or reuse the prior `dec7320...` Runtime attestation for the new commit.
- Strict $0 only.

## Anti-repeat disposition

`phase3_pr177_merge_083bd6b`, exact feature-head acceptance, and exact Production post-merge acceptance are COMPLETED. Do not recreate PR #177 or rerun successful checks absent a relevant source/configuration change or concrete regression.
