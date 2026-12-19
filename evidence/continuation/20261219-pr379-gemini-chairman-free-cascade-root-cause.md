# AI Council — Chairman Free Gemini Cascade Root-Cause Review

Date: 2026-12-19 (Asia/Riyadh)
Repository: `Mamoussa1966/free-chat-app`
Production branch: `gitops-v0.4-final`

## Executive result

The supplied live Request `e923e6375e1f4163991f892c4e86698a` is a failed Chairman synthesis, not a participant-dispatch failure. Both selected participant seats returned SUCCESS. The Chairman's only Gemini candidate, `gemini-3.8-flash`, returned HTTP 503 after 80.762 seconds, classified `TRANSIENT_PROVIDER_ERROR`; no final synthesis was produced.

The direct root cause was the Chairman engine's one-model restriction: its structured-output registry exposed only `gemini-3.8-flash`, so the otherwise configured six-model Free Gemini cascade was reduced to one candidate before `call_seat`. A transient failure therefore became terminal. The ordinary participant Gemini cascade did have the six-model Free chain, as evidenced by the earlier attached Request `c1ac3eda27a64bd58f3e8d9d61a13087`, where the cascade moved across timeouts, HTTP 503 and truncated completions before `gemini-3.1-flash-lite` succeeded. The Chairman path had not been wired to that same verified-Free candidate progression.

## Root cause correction merged

PR #379: https://github.com/Mamoussa1966/free-chat-app/pull/379
- PR head: `7adba6b8504f750b5b790cabf7317bd8557d9fdb`
- Squash merge / current Production SHA at this checkpoint: `b6dfafcba4ecf3993402937465441bfe9cf83cef`
- Commit message: `fix(chairman): use verified Free Gemini model cascade`.

The Chairman Gemini allowlist now admits only these six exact configured Free models, in their configured order:
1. `gemini-3.8-flash`
2. `gemini-3.7-flash`
3. `gemini-3.6-flash`
4. `gemini-3.5-flash-lite`
5. `gemini-3-flash-preview`
6. `gemini-3.1-flash-lite`

The dispatch passes the verified candidate sequence into the existing Free cascade controller. It still makes one Chairman dispatch within the same Request; a failed model can advance to the next allowlisted Free model. Same-model transport retries remain zero. Model eligibility/Free attestation is checked before each candidate. Execution identity must match the final attempted model and provider-reported model. Groq's Chairman path remains a one-model path. No paid model, Paid fallback, Local Engine, new provider, credential, secret, quota, billing, or account permission was enabled or changed.

## Related defects corrected by the immediately preceding merges

- PR #376 (`0882103544cef6e92611995af6ab8e284cdd13dc`): gave Chairman narrative-first editorial autonomy; removed forced one-row-per-case and mandatory comparison/source slots; permits empty optional arrays; preserves a bounded/redacted unverified draft rather than hiding all useful analysis.
- PR #377 (`4035c676c9e8a7ed3a8f841382771f6d00b3edc7`): removed source_1/source_2 fixed comparison slots in the Gemini schema and uses source-specific participant entries. Partial-scope comparisons no longer require fabricated participant positions; source ownership and exact quote validation remain.
- PR #378 (`05920bcecc89b581cb9a62ed9b5d7c2380ee081a`): taught the local audit to recognize V5's bare numbered multilingual case headings and added targeted deterministic checks for the V5 Python-copy and IPv4 cases plus fleet arithmetic. These checks are local and do not call a provider.
- Existing PR #369–#375 changes supply evaluation-directive isolation, numeric validation, Markdown/labeled-answer parsing, multilingual case reconciliation, Gemini's simplified structural schema, a separate 180-second bounded Chairman budget, 20,000-character source windows and 8,192 output tokens.

## Source-context investigation — resolved false lead

The Bridge receipt in Request `e923…` says Cloudflare output was not included in Groq's target payload. That receipt describes participant-to-participant Advanced Context Bridge transport. It does not establish that Chairman lacked participant outputs. The merged Chairman builder independently filters successful results by the exact Request ID and Round, then embeds each complete response as `untrusted_provider_responses[].response_text`, with application-issued source IDs, source hashes and quote handles. With Advanced Context Bridge OFF, participant outputs are correctly isolated; Chairman still receives both saved successful participant outputs directly. Therefore Bridge `SOURCE_OUTPUT_NOT_INCLUDED` was not the cause of the Gemini Chairman HTTP 503.

## Review of every PR created in the 48-hour window

Reviewed the changed-file summaries and relevant code/test diffs for PRs #330–#379 (50 consecutive PRs), including merged, closed and still-open proposals. The inventory and dispositions are:

| PR | Disposition | Reviewed change |
|---:|---|---|
| #330 | Merged | Bounded Chairman execution; error/telemetry projection; Phase 6 source link. |
| #331 | Closed, unmerged | Duplicate Bridge protocol prompt isolation proposal; superseded by #332. |
| #332 | Merged | Bridge protocol instructions made opt-in and isolated from normal inference. |
| #333 | Merged | Independent deadlines for Free providers so slow Gemini does not starve Groq. |
| #334 | Merged | Chairman engine decoupled from normal participant-seat selection. |
| #335 | Merged | Gemini execution-identity mismatch preserved through projections. |
| #336 | Merged | Chairman V3 source-grounded findings, quotes and comparison validation. |
| #337 | Merged | Safe Groq rejection diagnostics. |
| #338 | Merged | Provider error identifiers retained before diagnostic truncation. |
| #339 | Merged | Dedicated bounded Cloudflare Workers AI timeout. |
| #340 | Merged | Participant truncation recognized; truncated completions cannot count as SUCCESS. |
| #341 | Merged | Participant output isolation and flattened Chairman V3 schema. |
| #342 | Open, unmerged | Saved Cloudflare transport-telemetry projection; unrelated to Chairman cascade. |
| #343 | Merged | Cloudflare post-response / finish-reason diagnostics preserved. |
| #344 | Merged | Groq JSON Object transport with strict local V3 validation after schema rejection. |
| #345 | Merged | Empty comparison matrix initially rejected; optional comparison behavior was later superseded by #376/#377. |
| #346 | Merged | Live Runtime Identity workflow triggers on Chairman/provider source files. |
| #347 | Merged | Safe parser rejection reasons made visible. |
| #348 | Merged | Source-specific evidence-quote coverage enforced. |
| #349 | Merged | Safe field-level evidence diagnostics. |
| #350 | Merged | Quote handles resolved against their own source before V3 validation. |
| #351 | Merged | Consensus/disagreement source citations structured and validated. |
| #352 | Merged | Comparison quotes checked against the comparison aspect. |
| #353 | Merged | Comparison coverage validation generalized across domains. |
| #354 | Merged | Invalid comparison rows fail closed. |
| #355 | Merged | Authenticated Runtime report exposes the public-probe digest. |
| #356 | Merged | Provider output truncation separated from oversized response classification. |
| #357 | Open, unmerged | Evidence-only update for the earlier PR #356 Runtime proof; no code change. |
| #358 | Merged | Unvalidated partial synthesis hidden. |
| #359 | Merged | Narrow deterministic guard against a known contradicted heat-balance conclusion. |
| #360 | Merged | Safe Chairman diagnostics and multilingual review guidance. |
| #361 | Closed, superseded | First multilingual evidence patch; identical implementation was merged as #362. |
| #362 | Merged | Arabic/multilingual source evidence normalization. |
| #363 | Merged | Chairman-only evaluation directives separated from participant prompts. |
| #364 | Merged | Ambiguous multilingual source coverage preserved. |
| #365 | Merged | Safe unverified partial Chairman reports rendered rather than hiding all output. |
| #366 | Merged | Valid comparison rows/quote coverage retained while invalid rows are withheld. |
| #367 | Merged | Accuracy and per-section language assessments; medium reasoning effort. |
| #368 | Merged | Multilingual numbered cases reconciled against source sections. |
| #369 | Merged | Evaluation directives isolated; deterministic numeric audits and runtime module fingerprints added. |
| #370 | Merged | Markdown and labeled audit evidence parsed correctly. |
| #371 | Merged | Gemini structured Chairman output enabled under the existing zero-cost attestation, initially for #1 only. |
| #372 | Merged | Case parser hardened and Chairman deadline increased to 90 seconds. |
| #373 | Merged | Provider-side Gemini schema simplified; V3 local validation retained; deterministic arithmetic parsers improved. |
| #374 | Merged | Chairman prompt made more natural and concise; user task separated from private instructions. |
| #375 | Merged | Chairman deadline to 180 seconds; source, item and output limits expanded. |
| #376 | Merged | Narrative-first Chairman autonomy and unverified-draft visibility. |
| #377 | Merged | Mandatory fixed participant slots removed from comparison schema. |
| #378 | Merged | V5 multilingual headings, fleet audit and Python-copy audit. |
| #379 | Merged | Gemini Chairman connected to the verified six-model Free cascade. |

PR review submissions: none recorded on PRs #330–#379. No inline review threads were returned for the open PRs #342 and #357 or for merged PR #379. This does not replace the CI evidence; all listed changes were inspected at source/test diff level. The latest relevant open PRs #342 and #357 remain unmerged and are not prerequisites for the Chairman cascade fix.

## Validation after PR #379

PR-head checks:
- AI Council CI runs `50522489079` and `50522493246`: SUCCESS.
- Supabase RLS/two-account isolation `50522493324`: SUCCESS.
- Voice `50522493340`: SUCCESS.
- Mobile phone viewport and Auth/restore `50522493250`: SUCCESS.
- PR runtime-deployment subcheck was skipped as expected; PR checks cannot prove the deployed Streamlit process SHA.
- PR reviews: zero submitted.

Post-merge checks on exact Production SHA `b6dfafcba4ecf3993402937465441bfe9cf83cef`:
- AI Council CI `50523546565`: SUCCESS.
- HOTFIX164.15 `50523546552`: SUCCESS; publish-only subjob SKIPPED pending explicit final-closure evidence.
- HOTFIX164.16 `50523546599`: SUCCESS.
- HOTFIX164.17 `50523546567`: SUCCESS.
- Mobile phone viewport `50523546557`: SUCCESS.
- Voice `50523546515`: SUCCESS.
- Supabase Preview check `155894160645`: SUCCESS.
- Cloudflare Workers Builds check `155894031514`: SUCCESS. Build ID `edb66155-5fe5-497b-9fca-8f8bf872cd7f`; Version ID `d6aad658-6505-4bdb-ae25-068578ffbefc`. This is the latest Cloudflare build attached to the exact post-merge SHA.
- Read-only Production Status workflow `50523661790`: SUCCESS.
- Live Runtime Identity workflow `50523546590`: still IN_PROGRESS at the time of this report, waiting on the deployed Streamlit Git HEAD plus source-bundle verification. No Runtime Match PASS is claimed for `b6dfafcba4ecf3993402937465441bfe9cf83cef` yet.

## Acceptance gate — do not bypass

Do not rerun Request `e923e6375e1f4163991f892c4e86698a` and do not treat the prior owner proof for SHA `0882103544cef6e92611995af6ab8e284cdd13dc` as proof of the new runtime. Before the one next live test, obtain exact current in-app Runtime Identity for `b6dfafcba4ecf3993402937465441bfe9cf83cef`: `git_rev_parse_HEAD`, `Runtime Match=True`, complete source bundle, HOTFIX123 PASS, and public probe PASS/matching attestation.

After exact Runtime identity passes, run one fresh request with Groq Cloud + Cloudflare Workers AI as ordinary participants, Gemini as Chairman only, one round, final synthesis ON, Advanced Context Bridge OFF, and the existing verified Free-only eligibility. Acceptance requires:
- Both participants SUCCESS and exact saved outputs.
- Chairman `invocation_count=1`, a configured Free candidate sequence, and attempt diagnostics showing candidate progression only when a transient eligible failure occurs.
- Actual executed model and provider-reported model identity match.
- No paid model, Paid fallback, Local Engine, same-model retry, or new provider.
- Provider finish reason `STOP` and normal completion.
- Chairman V3 parser `READY`, useful independent synthesis, source-attributed claims, no invented participant positions, faithful local deterministic audit results, and language-specific answers.
- The arithmetic baseline for V5 remains: truck 2 +800 kg only; cost 6,000 JD, 500 JD remaining; average 9,800 kg; Python deep copy unchanged; IPv4 /24 254 usable hosts; compound final 1,157.625 EUR (1,157.63 rounded); compound/simple final difference 7.625 EUR (7.63 rounded).

No provider request was made by this code review or by CI. No secrets, credentials, billing, permissions, provider cost policy, paid API, production database, Cloudflare account/configuration, or hosting settings were changed. No manual Streamlit reboot was performed.

## Final Runtime Identity finding

The post-merge runtime workflow `50523546590` completed at 18:37:06Z with FAILURE in the live probe only. Its sanitized report says Streamlit health was HTTP 200 / `ok`, but reading the public identity page timed out after 19 attempts across the configured 540-second deployment window. Runtime SHA, UI revision, module digest and source-bundle fingerprint stayed `NOT_PROVEN`; source bundle completeness was false. The workflow did not prove a stale deployment; it failed to read the public probe. The exact owner in-app identity for Production SHA `b6dfafcba4ecf3993402937465441bfe9cf83cef` is still required. Do not replay the failed AI Request or send a new Request before that exact identity is confirmed.
