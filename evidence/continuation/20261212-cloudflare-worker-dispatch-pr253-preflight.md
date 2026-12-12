# Cloudflare Streamlit-compat Worker — GitHub dispatch preparation (2026-12-12)

## Scope and existing evidence

This checkpoint records the smallest repository-side change needed to make the isolated Worker deployment workflow manually triggerable, while leaving PR #252 and the Cloudflare Worker itself unmerged/unmodified.

- Production branch `gitops-v0.4-final` remains at `4b0311ba75a5d4e30ca80a45c0c1a6962b1fc405`.
- The owner-reported `ai-council-streamlit-compat` service still has the temporary Hello World starter. This was not independently inspected through Cloudflare.
- PR [#252](https://github.com/Mamoussa1966/free-chat-app/pull/252) remains OPEN / UNMERGED, base SHA `4b0311ba75a5d4e30ca80a45c0c1a6962b1fc405`, current head `be518bf61505aa8f2c660695d21096870302fcd9`, seven files.
- Exact-current-head Cloudflare Worker contract/dry-run run [#48988643155](https://github.com/Mamoussa1966/free-chat-app/actions/runs/48988643155) is SUCCESS. Its job completed the pinned Wrangler install, proxy contract tests and credential-free `wrangler deploy --dry-run`.
- Exact-current-head AI Council CI run [#48988643148](https://github.com/Mamoussa1966/free-chat-app/actions/runs/48988643148) is SUCCESS.
- These runs establish source/contract/dry-run results only; they do not show Cloudflare deployment or live proxy/Android API 23 behavior.

## Root cause of the manual-dispatch gap

PR #252 includes `.github/workflows/cloudflare-streamlit-compat-deploy.yml`, configured with only `workflow_dispatch`. However, that file does not exist on the repository default branch `gitops-v0.4-final`; the current branch-ref file lookup and Actions workflow lookup return 404. GitHub's documentation states that a workflow must exist on the default branch before `workflow_dispatch` can be triggered or the **Run workflow** control appears:
- https://docs.github.com/en/actions/how-tos/manage-workflow-runs/manually-run-a-workflow
- https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows

## Bounded remedy prepared

A separate, one-file PR was created:
- PR [#253](https://github.com/Mamoussa1966/free-chat-app/pull/253)
- Branch: `ops/cloudflare-compat-dispatch-20261212`
- Head: `268a73a8ff7a0373ad969c9f83f65cdfdbca0bb6`
- Base: `gitops-v0.4-final` at `4b0311ba75a5d4e30ca80a45c0c1a6962b1fc405`
- Only changed file: `.github/workflows/cloudflare-streamlit-compat-deploy.yml`
- Its only trigger is manual `workflow_dispatch`; its deploy job requires the exact feature ref `cloudflare/streamlit-compat-api23-20261212` and explicitly checks out that same ref.
- It installs the pinned Wrangler dependency, runs the existing contract tests and credential-free dry-run, then deploys the Worker named in the feature branch's Wrangler config.
- It references only the GitHub Actions secret `CLOUDFLARE_API_TOKEN`; no token value is in source. The token must be created as a per-Worker Editor token for `ai-council-streamlit-compat`, not the existing canary token.
- PR #253 is OPEN / UNMERGED. AI Council CI push run [#48990376375](https://github.com/Mamoussa1966/free-chat-app/actions/runs/48990376375) is PENDING at this checkpoint; do not merge until it completes successfully.

PR #252 remains OPEN / UNMERGED. PR #253 adds only the isolated deployment entry point; it does not merge or promote application code.

## Current execution boundary

- No Cloudflare write/deploy action is available in the current connected toolset; no Cloudflare token or GitHub secret was created, read, exposed or changed.
- The connected GitHub integration has no workflow-dispatch or repository-secret-write action. Its generic fetch is read-only.
- TinyFish dashboard automation is metered; it was not used under the strict $0 constraint.
- Cloudflare account Free/Paid entitlement and account-wide zero-cost status remain `PARTIAL_UNVERIFIED`; no billing re-check was requested and no billing setting was changed.
- The compatibility Proxy remains **NOT DEPLOYED**. Its `workers.dev` endpoint and health route remain unverified; redirects, cookies, XSRF, upload, WebSocket and live Streamlit behavior remain untested. Android API 23 remains **NOT TESTED** against this new Worker.
- Existing `ai-council-cloudflare-canary`, production traffic, DNS, application source, immutable Android v1.0.17 APK/release, TLS validation, credentials, secrets, permissions, plan and billing were not changed. No provider calls or paid operations occurred.

## Next acceptance sequence

1. PR #253 must pass CI and be merged before the manual deployment workflow becomes triggerable from the default branch. PR #252 stays open/unmerged.
2. Only after strict $0 and per-Worker token scope are satisfied, the owner can place the per-Worker token in GitHub Actions secret `CLOUDFLARE_API_TOKEN`; the value must never be sent in chat.
3. Dispatch the workflow on exactly `cloudflare/streamlit-compat-api23-20261212`.
4. Verify the actual new Worker `workers.dev` URL and `/__compat_health`, then test Streamlit HTTP, redirects/cookies/XSRF, uploads and WebSocket session continuity.
5. Adapt the API 23 probe to target this new Worker hostname and execute only the relevant API 23 acceptance. Do not repeat accepted API 26/API 35 checks. Do not change APK/app URL or Production routing until a separately accepted proof supports it.

Owner release decision `PUBLIC BETA — GO` remains unchanged; this checkpoint adds no release decision or Production application change.


## Superseding execution checkpoint — PR #253 merged (2026-12-12)

The prior "PR #253 OPEN / CI PENDING" status above is superseded by this verified result:

- PR [#253](https://github.com/Mamoussa1966/free-chat-app/pull/253) completed CI successfully on head `268a73a8ff7a0373ad969c9f83f65cdfdbca0bb6`; run [#48990376375](https://github.com/Mamoussa1966/free-chat-app/actions/runs/48990376375) SUCCESS. The run included the full regression/package suite, frozen identity contract, release ZIP/SHA verification and artifact upload.
- PR #253 was squash-merged at `d4e2dcda7585015340d384c179a672db3ee1d1cc`. The Production branch was independently re-read at this exact SHA.
- GitHub now recognizes `.github/workflows/cloudflare-streamlit-compat-deploy.yml` on the default branch as an **active** workflow, workflow ID `451232408`. This removes the default-branch prerequisite that previously blocked manual dispatch.
- PR [#252](https://github.com/Mamoussa1966/free-chat-app/pull/252) remains OPEN / UNMERGED at head `be518bf61505aa8f2c660695d21096870302fcd9`; exact-head Worker check [#48988643155](https://github.com/Mamoussa1966/free-chat-app/actions/runs/48988643155) and AI Council CI [#48988643148](https://github.com/Mamoussa1966/free-chat-app/actions/runs/48988643148) remain SUCCESS.
- Exact post-merge Production workflows on `d4e2dcda7585015340d384c179a672db3ee1d1cc`: HOTFIX164.15 [#48990639707](https://github.com/Mamoussa1966/free-chat-app/actions/runs/48990639707), HOTFIX164.16 [#48990639685](https://github.com/Mamoussa1966/free-chat-app/actions/runs/48990639685), and HOTFIX164.17 [#48990639716](https://github.com/Mamoussa1966/free-chat-app/actions/runs/48990639716) are SUCCESS. AI Council CI [#48990640078](https://github.com/Mamoussa1966/free-chat-app/actions/runs/48990640078) and read-only Controlled Account Acceptance [#48990639737](https://github.com/Mamoussa1966/free-chat-app/actions/runs/48990639737) are IN_PROGRESS at this checkpoint.
- The merged Production change is only the manual deployment workflow file. It does not merge PR #252's Proxy source, alter application runtime, route traffic, change DNS, modify the old canary Worker, or change/rebuild/re-publish Android v1.0.17.
- This merge does not deploy the Cloudflare Worker. No Cloudflare token or repository secret was created, changed or exposed; no Cloudflare write occurred. Strict $0/account entitlement remains `PARTIAL_UNVERIFIED`.
- Compatibility Proxy remains NOT DEPLOYED; workers.dev endpoint, health, Streamlit redirects/cookies/XSRF/uploads/WebSocket and Android API 23 live acceptance remain NOT TESTED. Do not repeat existing API 26/API 35 checks.


## Final post-merge CI checkpoint

All five post-merge workflows on Production SHA `d4e2dcda7585015340d384c179a672db3ee1d1cc` have now completed execution:

- AI Council CI [#48990640078](https://github.com/Mamoussa1966/free-chat-app/actions/runs/48990640078): SUCCESS.
- Read-only Controlled Account Acceptance [#48990639737](https://github.com/Mamoussa1966/free-chat-app/actions/runs/48990639737): workflow execution SUCCESS. Its embedded account classification was not inspected in this checkpoint; retain the existing Cloudflare Free/Paid and account-wide $0 status as `PARTIAL_UNVERIFIED`. Do not infer $0 from workflow execution success.
- HOTFIX164.15 [#48990639707](https://github.com/Mamoussa1966/free-chat-app/actions/runs/48990639707): SUCCESS.
- HOTFIX164.16 [#48990639685](https://github.com/Mamoussa1966/free-chat-app/actions/runs/48990639685): SUCCESS.
- HOTFIX164.17 [#48990639716](https://github.com/Mamoussa1966/free-chat-app/actions/runs/48990639716): SUCCESS.

The active manual dispatch workflow is registered as ID `451232408`. PR #252 remains open/unmerged. No Cloudflare deployment, token creation, GitHub secret mutation, Worker setting change or Android API 23 request was performed.
