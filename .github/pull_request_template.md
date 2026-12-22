<!-- AI_COUNCIL_CONTINUITY_GATE:v1 -->
## Mandatory AI Council continuity preflight

Complete this section from fresh GitHub reads before creating this PR. Do not copy stale values from an earlier conversation.

- Acceptance Baseline commit SHA: `<40-character-commit-sha>`
- Acceptance Baseline blob SHA: `<40-character-blob-sha>`
- Latest Issue #79 comment ID: `<numeric-comment-id>`
- Latest Issue #79 comment URL: `https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-<numeric-comment-id>`
- Production `gitops-v0.4-final` HEAD inspected directly: `<40-character-commit-sha>`
- Current open PRs, relevant reviews/threads and exact-head CI inspected: `YES`
- Latest relevant Runtime Identity and Cloudflare evidence reviewed: `YES`
- Closed/unmerged/superseded experiments reviewed for duplicate work: `YES`
- $0, Auth/session/recovery, RLS, persisted conversation and Message→Request→Round invariants reviewed: `YES`
- Exact PR head SHA (must equal the head SHA tested by this PR's CI): `<40-character-commit-sha>`
- Post-merge production HEAD and live Runtime Identity verification: `REQUIRED`

## Change summary

Describe the proven problem, evidence, narrow change, files changed, and measurable acceptance condition.

## Safety and regression acceptance

- [ ] No paid API/service, billing, secret, permission, hosting or Worker change.
- [ ] Auth, recovery-first, encrypted session, refresh rotation, account switching, RLS and conversation continuity preserved.
- [ ] Relevant regression tests pass on the exact final PR head.
- [ ] Diff, review threads and exact-head checks reviewed.
- [ ] Post-merge runtime identity verification is planned; CI success is not treated as deployment proof.
