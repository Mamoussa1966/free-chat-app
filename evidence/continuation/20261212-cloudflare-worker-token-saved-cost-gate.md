# Isolated Cloudflare compatibility Worker — token handoff and cost-gate review
Date: 2026-12-12 (Asia/Riyadh)

## Owner-reported credential handoff
- The owner reports that a Cloudflare API token has been created for `ai-council-streamlit-compat` with `Individual Workers Editor` scope and saved in GitHub Actions as the repository secret `CLOUDFLARE_API_TOKEN`.
- The token value was not requested, read, copied, or exposed by the assistant. GitHub secret contents are not inspectable through the connected GitHub read-only interface.
- The workflow consumes the secret value `secrets.CLOUDFLARE_API_TOKEN`. A separate Cloudflare Token ID is not referenced by the workflow and must not be added as another variable. This does not independently prove the saved secret contains the token value rather than its ID.

## Current repository and workflow state
- Live Production branch `gitops-v0.4-final`: `d4e2dcda7585015340d384c179a672db3ee1d1cc`.
- The manual-only workflow `.github/workflows/cloudflare-streamlit-compat-deploy.yml` is active, workflow ID `451232408`, and guarded to run only on `cloudflare/streamlit-compat-api23-20261212`.
- PR #252 remains OPEN / UNMERGED at exact head `be518bf61505aa8f2c660695d21096870302fcd9`.
- Existing exact-head Worker contract/dry-run check #48988643155 and AI Council CI #48988643148 are SUCCESS.
- No `workflow_dispatch` run was found for the PR #252 feature head at this checkpoint. The proxy is not deployed.

## Reuse of the already completed Controlled Account report
Existing Production read-only Controlled Account run #48990639737 completed SUCCESS on the exact Production SHA above. Its existing artifact:
- Artifact ID: `16623827168`
- Artifact SHA-256 digest: `c84853839476ef924b30139e587c36c9612d35ecf953fc3389829f6e477507b3`

The embedded report's overall classification is `PARTIAL_UNVERIFIED`, not Free/$0:
- Subscription and billing-history endpoints returned zero records, which is not proof of no charges or Free entitlement.
- Billing profile and unpaid-invoice detail were unavailable (`404`).
- Billable usage and cost v2 reads were denied (`403`, code `1171`).
- The billable-usage v1 dataset returned `covered=false`.
- Worker `usage_model=standard` is explicitly not an account-plan indicator.
- The report states adaptive Workers AI analytics is an estimate and not a billing meter.
No billing test was rerun; the existing artifact was inspected only.

## Safety disposition
- The strict $0 requirement remains unsatisfied by available account evidence. No deployment was triggered, because the account's Free/Paid plan and zero-cost status cannot be established from the existing report.
- No Cloudflare Worker write, deployment, setting change, billing change, DNS change, production traffic change, APK change, provider inference, or paid operation occurred.
- No GitHub workflow-dispatch action or Cloudflare write/deploy integration is available in the connected toolset. Metered browser automation was not used.
- Existing `ai-council-cloudflare-canary` and accepted Android API 26/API 35 results were not touched or retested.
- Android API 23 against the new compatibility Worker remains NOT TESTED.

## Next safe boundary
Do not dispatch the deploy workflow until authoritative evidence establishes that deployment can remain within the owner's $0 constraint. Do not repeat the same Controlled Account run or ask for another billing inspection absent a new permitted evidence source. Once the $0 condition is established, the only deployment target is the existing manual workflow on `cloudflare/streamlit-compat-api23-20261212`; verify its deployment output and live health/proxy behavior before starting API 23 acceptance.
