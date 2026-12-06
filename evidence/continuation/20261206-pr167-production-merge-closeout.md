# PR #167 — sticky approved AI Council artwork: Production merge closeout

Date: 2026-12-06
Repository: Mamoussa1966/free-chat-app
Production branch: `gitops-v0.4-final`

## Owner authorization and merge
The owner explicitly authorized the assistant to merge and deploy PR #167.
- PR: https://github.com/Mamoussa1966/free-chat-app/pull/167
- PR head: `c08d830c95240409039e9c5e8513de69999b79ae`
- Base before merge: `2e8f07214fcfea72a4ff1df8035fa0bf13cce022`
- Merge method: Squash
- Merge commit / new Production HEAD: `34dda3899e9e8ea755c907b230e5c0aaa89ab4a2`
- GitHub reports PR #167 CLOSED / MERGED.
- The live `gitops-v0.4-final` branch ref was re-read and matches the merge commit exactly.

## Scope delivered
The original approved artwork remains fixed at the top of the main room while content below it scrolls vertically. The original PNG, image dimensions, aspect ratio, width, opacity, and appearance are preserved. No crop or animation was introduced.

Only these three files changed:
- `main.py`
- `tests/test_council_mobile_ux.py`
- `tests/browser/test_mobile_acceptance.py`

## Exact merge-SHA push validation
All six push-triggered workflows on `34dda3899e9e8ea755c907b230e5c0aaa89ab4a2` completed successfully:
- AI Council CI — run 47658568306 — SUCCESS
- Mobile UI acceptance browser smoke — run 47658568246 — SUCCESS (real Council phone viewport job passed; Auth subjob skipped by normal push-event condition; Auth UI had passed on the exact PR head)
- Voice virtual-microphone browser smoke — run 47658568395 — SUCCESS
- HOTFIX164.15 Regression and Final Closure Gate — run 47658568282 — SUCCESS
- HOTFIX164.16 Bridge Runtime Evidence Closure — run 47658568305 — SUCCESS
- HOTFIX164.17 Per-Request Bridge Runtime Proof — run 47658568269 — SUCCESS

Pre-merge exact-PR-head acceptance also passed: AI Council CI 47657139187, Mobile UI 47657139206 (including Auth UI), Voice 47657139196, and isolated local Supabase RLS 47657139186. Dependabot compatibility was skipped under its normal workflow condition. No successful tests were rerun unnecessarily.

## Deployment boundary
Production source promotion is confirmed by the merged PR and live branch SHA. The repository's push workflows completed successfully. The external hosted Streamlit process was not independently observable through the available read-only access path during this task; therefore hosted process activation/current runtime SHA is recorded as AWAITING OWNER RUNTIME OBSERVATION, not independently verified. Expected runtime checkout SHA after the host reload is `34dda3899e9e8ea755c907b230e5c0aaa89ab4a2`. Do not reuse the previous runtime attestation bound to `2e8f07214fcfea72a4ff1df8035fa0bf13cce022`.

## Safety and cost
Strict $0 preserved. No provider/API inference calls, paid operations, production DB/Auth/RLS changes, Cloudflare Worker/config/traffic/billing changes, secrets, permissions, or deployment configuration changes were made. The deployment action in scope was the owner-authorized merge into the production Git branch; hosted activation remains unverified until the runtime reports the new SHA.

Owner release decision remains **PUBLIC BETA — GO**, separately from technical evidence. Existing G9 and Cloudflare caveats remain unchanged; no missing Cloudflare evidence is reclassified as zero usage or zero cost.
