# AI Council — Accuracy, Evidence and Independent Auditor Continuity

## 2026-12-26 reconciliation after project report v1.1 merge

- The repository Production branch `gitops-v0.4-final` advanced through documentation-only PR #512 to `648f9f0e826211d6ef01ecb7e5197df74fecad1b`. No Auditor, Crossref, provider, application, Auth/RLS, persistence, or conversation-lifecycle code was changed by that merge.
- The latest owner-generated Runtime Identity PASS in Issue #79 comment #8092512365 is bound to the prior exact SHA `4c4dfc5306b60a4f4840da98c9aefb2b7892905f`; it is not an exact-HEAD proof for `648f9f0...`. Preserve the earlier PASS for its own SHA; current repository-head Runtime Identity remains `NOT_PROVEN` until a fresh in-app report/public probe confirms the exact SHA and complete source bundle.
- PR #511 is a documentation-only continuity update being synchronized on top of `648f9f0...`; after its merge, obtain another exact-HEAD Runtime Identity proof. This checkpoint does not authorize application or hosting changes.
- The latest Cloudflare account evidence remains the repository's 2026-12-06 read-only snapshot. G9 remains `CLOSED — PASS WITH RECORDED RESIDUALS`; account-wide Free/zero-billing remains `PARTIAL_UNVERIFIED`. Do not state that billing is zero or repeat Cloudflare account reads without a concrete reason.

**Snapshot date:** 2026-12-25 (Asia/Riyadh)  
**Repository:** `Mamoussa1966/free-chat-app`  
**Production branch:** `gitops-v0.4-final`  
**Production HEAD at latest correction:** `29689b45cf21300f98d195c9e76779eda8bb8e08`  
**Status:** Phase 1 Independent Auditor implemented and merged by PR #465; later evidence-discovery, claim verification, domain validators and adjudication improvements remain in progress.  
**Issue #79 current owner directive:** [#8047411444](https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-8047411444)

## 1. Objective — one continuous workstream

Carry the work from source review through implementation, validation, merge/deployment and runtime proof as a single connected engineering mission:

1. Review all participant generation paths, Chairman synthesis/adjudication, source/evidence plumbing, deterministic audits, result status/UI, relevant PR history and tests.
2. Design and implement an independent, visible Auditor seat without reducing participant freedom or changing the single-pass execution contract.
3. Build a robust, secure, genuinely $0 evidence discovery/retrieval and claim-audit engine, including content-level provenance and protection against irrelevant, stale or misleading evidence.
4. Improve Chairman adjudication and contextual confidence calibration without forcing narrow answers, suppressing hypotheses or applying arbitrary confidence caps.
5. Add varied tests including the three original owner-supplied failure classes, new natural-language and open-ended requests, incomplete inputs, unit/species errors, hallucinated/irrelevant responses, misleading provider agreement, truncation, stale/contradictory sources, and legitimate disagreement. Assess quality as well as execution.
6. Review every PR on its exact final head; merge/deploy only after required CI, security, persistence, mobile, voice, release and runtime-identity gates pass.

## 2. Non-negotiable participant freedom

Participant generation remains open and natural. No new restrictive global prompt, rigid response schema, forced abstention, answer-length restriction, pre-answer filtering, hidden rewriting or deletion of participant output is permitted for this work.

Models may reason, explore, hypothesize, disagree, challenge references, and express provisional positions. The Auditor acts after generation. Unsupported claims remain visible with clear epistemic labels; counter-evidence and unresolved disagreement remain visible. Evaluation rewards accuracy, relevance, usefulness and legitimate diversity rather than matching a canonical phrase.

Preserve one Request, one Round, one call per participant and one Chairman invocation. No hidden re-call, peer-review round or historical Request replay.

## 3. Independent Auditor seat

Create a distinct, visible application-owned Auditor assessment separate from Chairman. It should evaluate:
- relevance and task coverage;
- factual and internal consistency;
- numeric values, units, species, formulae and concentration basis;
- source quality, exact support and temporal applicability;
- contradictions, omissions, hallucination and irrelevant material;
- truncation/completion evidence;
- uncertainty, scope and what remains unverified.

For each material issue, show the claim, source/provider owner, exact response excerpt, independent evidence or reproducible calculation, finding, reason and confidence basis. The Auditor must not rewrite, suppress or replace participant outputs or alter canonical conversation history. It must not impersonate ChatGPT/OpenAI.

ChatGPT in this conversation can serve as a human-in-the-loop engineering/research reviewer. It cannot automatically become an in-app inference endpoint. ChatGPT Free is not an API entitlement. Do not add OpenAI API requests, keys, paid fallback or browser automation under an assumed free entitlement. Add a genuine ChatGPT/OpenAI in-app seat only after proving an officially authorized, no-cost interface. Otherwise deliver the best honest application-owned deterministic/evidence auditor and document its exact limitations.

## 4. Evidence retrieval and technical validation

Retrieval is context-aware and optional; it can be skipped where supplied data is sufficient or when the user opts out. Never send the full prompt, conversation history, credentials, or proprietary plant/process data to public search.

Use public sources only after verifying free access, rate limits and terms. Search snippets, participant-supplied URLs and provider consensus alone are not proof. Fetch source content only where permitted; retain publisher, title, publication date, URL, retrieval time, exact supporting excerpt, and scope. Distinguish source discovery from actual claim support. Protect against SSRF, unsafe redirects, private-network access, oversized responses, timeouts and untrusted document content.

First specialist domain: electroplating and nickel chemistry. Check distinctions including salt mass vs ionic/elemental concentration; hydrated vs anhydrous formula basis; molecular formula and stoichiometry; g/L vs mg/L and elemental basis; nickel chloride salt vs chloride ion; Watts vs other bath families; pH, temperature and current-density context; source and process applicability. Never infer the actual plant bath composition or convert a generic handbook range into a factory setpoint without measured bath data and the applicable SOP.

Evidence statuses must clearly distinguish independently supported authority evidence, a found but unsupported source, participant agreement, reasoned inference, conflict and not found. Confidence is contextual and evidence-derived. High confidence remains possible when sufficient independent evidence or reproducible user-data derivation supports it; avoid arbitrary global caps.

## 5. Execution and governance invariants

- Strict $0: no paid APIs, paid models, paid search, paid fallback, Local Engine, metered browser automation, paid runner or account upgrade.
- No provider model/allowlist/permission change without a demonstrated defect and explicit scoped rationale.
- No secret, credential, permission, billing, hosting, Cloudflare Worker/traffic, Supabase Auth/RLS/schema/data change without a concrete defect and isolated authorized plan.
- Preserve encrypted session handling, recovery, account switching, RLS, backup/restore and Message→Request→Round integrity.
- Do not rerun passed tests without source/config change, a material evidence gap or concrete regression.
- Keep immutable owner-pinned acceptance baseline unchanged unless owner designates a new one.

## 6. Current verified starting point

### Immutable acceptance baseline
- Commit: `0d636f59ba8a79bbe011a4d68d4ba733fda3c646`
- File blob: `0c2958a4c6886a5a169c68c131cd087067b50284`
- Path: `docs/AI_COUNCIL_AUTHORITATIVE_ACCEPTANCE_BASELINE_2026-11-30.md`
- The baseline was fetched from that exact commit; returned blob SHA matched.

### Production identity (GitHub direct branch read)
- `gitops-v0.4-final` points to `c0bbd418cf7aec7442151f809bd518ba4dae2ea5`.
- Runtime evidence is separate from Git branch evidence.

### Owner-provided live Runtime Identity (2026-12-24 23:37 AST / 20:37 UTC)
- Runtime checkout SHA: `c0bbd418cf7aec7442151f809bd518ba4dae2ea5`; branch `gitops-v0.4-final`; PID 248.
- HOTFIX123 Release Identity PASS; Runtime Match=True; frozen provider `V22.1-HOTFIX123.2-SINGLE-REQUEST-DETERMINISM-LIVE-CASCADE`.
- Public runtime probe PASS; complete `hotfix164.30-deployment-source-attestation/v1` source bundle.
- Module SHA-256: `a990f2af935c31556598c39d0838def90b4bbdd43e918ddf392bf6e54baf8e29`.
- Public probe source bundle SHA-256: `2b8a729ba607191e11efde58e39bf5c76129eddbedb2d822d898414c8909f371`.
- Runtime source bundle SHA-256: `c250b108b24c80588837849b86f875ba048be6cb160e514f7dbcaea0b2275495`.
- Startup module import 0.5853 s; module-ready-to-app 22.993 s. These are runtime/startup measurements, not factual-quality metrics.

### CI after PR #463 merge on production SHA
- AI Council CI #51665694782: SUCCESS.
- AI Council CI #51660671247: SUCCESS.
- Mobile browser #51660671293: SUCCESS.
- HOTFIX164.15 #51660671424: SUCCESS.
- HOTFIX164.16 #51660671236: SUCCESS.
- HOTFIX164.17 #51660671253: SUCCESS.
- Voice browser #51660671242: SUCCESS.
- Anonymous Runtime Identity workflow #51660671231: FAILURE in its wait/probe step. This is distinct from owner-provided in-app Runtime Identity PASS; do not conflate either with factual answer quality.

### Three original owner-supplied output reviews
- Request identifiers and full findings: Issue #79 comment #8045376018.
- Original source-level quality diagnosis and evidence strategy: comment #8045904370.
- Full participant freedom and independent auditor requirement: comment #8046282216.
- Consolidated owner authorization and current scope: comment #8046574195.

### Source-level findings previously reviewed at production SHA
- `council_chairman.py` validates structured shape, exact Request/source ownership, quote provenance, comparison coverage and certain source-quality conditions. These are structural/provenance checks, not general factual verification.
- `council_deterministic_audit.py` deliberately covers a narrow set of known deterministic task families; unsupported chemistry/materials/process claims remain unverified.
- Chairman's qualitative confidence is parsed from its response; enum/format validation alone does not calibrate factual correctness.
- Participant source links are extracted, but their content is not generally independently fetched and claim-verified by the app.
- Existing source status and execution completion must not be misrepresented as factual validation.

## 7. Acceptance dimensions

Measure independently:
- claim precision/recall and unsupported-claim rate;
- material number/unit/species/basis error detection;
- citation/source support rate and source-scope applicability;
- irrelevant-content and hallucinated-context detection;
- contradiction detection while preserving legitimate disagreement;
- confidence calibration and uncertainty disclosure;
- answer usefulness, coverage, natural-language flexibility and participant freedom;
- truncation detection and completion correctness;
- extra latency and free-endpoint usage.

Test negative cases explicitly: missing user data, false context assumptions, hydrated/anhydrous conversion mistakes, salt/ion confusion, invalid units, out-of-scope source, provider agreement with a shared error, source that does not support the claim, conflicting authorities, stale reference, malformed or truncated response, SSRF/private-network target and explicit no-search opt-out.

## 8. Current implementation status

At the original pre-implementation snapshot, the Auditor and supporting upgrades were not yet claimed. Phase 1 was subsequently implemented and merged by PR #465, as recorded in Section 10 below. Evidence discovery, contextual source verification, broader electroplating validation and further adjudication improvements remain open.

The next engineering actions must start from a fresh continuity preflight: fetch this immutable baseline, latest Issue #79 comment, production HEAD, open PRs/reviews/threads, exact-head CI and latest available owner Runtime/Cloudflare evidence. Keep open unrelated PRs and completed/closed gates untouched.


## 9. Existing source retrieval and evidence tooling discovered during source review

The production code already contains `council_source_verification.py`; this task must extend its existing safe retrieval rather than create a duplicate fetcher. The existing path is explicitly user-initiated and manual: after a response, the owner selects or enters a claim/source pair in the Phase 6 sidebar and presses a source-check button.

The source verifier fetches a single public HTTPS URL, resolves DNS and rejects non-public addresses, pins the HTTPS connection to the validated public IP with TLS hostname verification, rejects redirects and non-standard ports, uses bounded connect/read timeouts, caps response bytes at 384 KiB and extracted text at 120,000 characters, and does not export the raw response body. It computes URL/content hashes and a lexical claim/source term-overlap candidate. It explicitly labels factual verification NOT_PROVEN and semantic assessment NOT_COMPUTED_NO_MODEL. The lexical candidate threshold is not a truth determination.

Existing `council_evidence_tools.py` creates a read-only dossier from an existing Request, exact-normalized-text overlap matrix, source attribution, URL traceability and cross-round text variation. `council_auto_adjudication.py` classifies repeated/unique text and citation URL presence only; it explicitly does not perform semantic or factual verification, and currently reports no manual review queue. This dossier/source check is not an automatic pre-answer discovery stage and is not yet a visible, claim-aware Independent Auditor result integrated beside the live Chairman synthesis.

Therefore the proven gap is **not the total absence of public-source retrieval**. The gap is lack of task-aware automatic discovery, typed material-claim extraction/ledger, contextual source-support assessment, domain-specific chemistry checks, and integration into the live shared-results Auditor view. Preserve and test the existing SSRF/DNS-pinning/TLS/redirect/size/time controls. Extend rather than duplicate them, keep retrieval optional and bounded, verify each source provider's current $0 terms, and do not transmit private plant data or complete prompts.


## 10. Phase 1 implementation merged — PR #465 (2026-12-25)

- Exact accepted PR head: `cb23fb2ed8118fa0c779728dfb73145255e38082`.
- Production merge commit and directly verified branch HEAD: `29689b45cf21300f98d195c9e76779eda8bb8e08`.
- Exact PR-head CI #51671782207 SUCCESS: `1,692 passed, 3 skipped`; full HOTFIX164.30 release package, candidate ZIP and SHA-256 round trip passed. Candidate SHA-256: `72265b31cba6faf4697063618a3ed4c45c4f8adf098702b1f58b7208e4c2e78c`.
- Exact PR-head RLS two-account isolation #51671778115 SUCCESS; Mobile/Auth #51671778081 SUCCESS; Voice #51671778096 SUCCESS; public Streamlit shell #51671778156 SUCCESS (the deployed SHA comparison was skipped in PR context).
- Post-merge on merge SHA: AI Council CI #51672257816 PASS; HOTFIX164.15 #51672257802 PASS; HOTFIX164.16 #51672257787 PASS; HOTFIX164.17 #51672257748 PASS; Mobile #51672257731 PASS; Voice #51672257709 PASS.
- Post-merge live Runtime Identity workflow #51672257834 remains pending at the wait/verify-live-Git-HEAD/source-bundle step. The earlier user-generated attestation bound to `c0bbd418cf7aec7442151f809bd518ba4dae2ea5` does not prove deployment of `29689b45cf21300f98d195c9e76779eda8bb8e08`.
- Deliverables: new `council_independent_auditor.py`; integration in `main.py`, `council_chairman.py`, and `build_release.py`; regression tests in `tests/test_council_independent_auditor.py` and `tests/test_council_chairman.py`.
- The Auditor reads exact Request/Round outputs after generation, with no model/network call, no answer rewriting, and no additional Round or Chairman call. It reuses supported local deterministic checks, detects truncation, and performs narrow stoichiometric basis checks for hydrated nickel sulfate/nickel chloride vs ionic species. It renders findings separately, stores the report with the Request/Synthesis and supplies compact advisory context to the same Chairman call.
- Participant freedom, all provider prompts and permissions, single-pass lifecycle, encrypted storage/session/auth/RLS, and strict $0 are preserved.
- Scope limits remain explicit: general semantic relevance and scientific truth NOT_ASSESSED; no Watts bath/process specification validation; source links not verified; automatic source discovery is Phase 2.
- Phase 1 owner record: [Issue #79 comment #8047245669](https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-8047245669).


## 11. Latest owner directive and authoritative state correction — 2026-12-25

### Owner directive
Issue #79 comment [#8047411444](https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-8047411444) is the latest mission directive at the time of this update. It authorizes one continuous workstream from full code review through implementation, varied validation, reviewed PRs, merge/deployment and exact live runtime proof.

### Production and Phase 1 status
- Direct Production branch read: gitops-v0.4-final = 29689b45cf21300f98d195c9e76779eda8bb8e08 (PR #465 merge). The previous owner Runtime Identity at c0bbd418cf7aec7442151f809bd518ba4dae2ea5 is historical and is not proof for this latest HEAD.
- Phase 1 Auditor is already delivered: exact Request/Round post-generation assessment, preserved participant answers, separate persisted/rendered report, no extra model/network calls, narrow nickel salt/ion stoichiometry checks and advisory findings into the single existing Chairman invocation. No participant prompt/permission/provider settings were changed.
- Exact PR #465 head CI #51671782207 passed (1,692 passed / 3 skipped); RLS #51671778115, Mobile/Auth #51671778081, Voice #51671778096 and public app shell #51671778156 passed. Post-merge checks on Production HEAD passed: AI Council CI #51672257816 and #51672610689; HOTFIX164.15 #51672257802; HOTFIX164.16 #51672257787; HOTFIX164.17 #51672257748; Mobile #51672257731; Voice #51672257709.
- Live Runtime Identity workflow #51672257834 was still waiting for the exact deployed Git HEAD/source bundle at last inspection. Do not call PR #465 live until a new app-generated attestation matches 29689b45.
- PR #466 documentation update is open at head 4e1068dc24cd2d9d17efa20a97576027e1b70f85, base 29689b45; exact-head CI #51672704132 passed continuity preflight and full release tests. It must be updated to latest owner directive #8047411444 and revalidated before merge.

### Non-negotiable execution design
1. Preserve completely unrestricted participant generation: no new restrictive prompt rules, schemas, answer-length restrictions, forced abstention, pre-answer filtering, hidden rewriting or suppression. Keep hypotheses and legitimate disagreement visible.
2. Auditor is a post-generation, independent evaluation seat. It cannot alter participant outputs or canonical history. Unsupported claims and conflicts receive explanation/evidence labels, not deletion.
3. Keep one Request / one Round / one call per participant / one Chairman call. Any additional model call or round requires explicit separate owner approval and measured benefit.
4. Extend the existing secure manual HTTPS retrieval component; do not duplicate it or weaken its DNS/IP pinning, TLS, redirect, public-network, timeout or size safeguards. Automatic retrieval must be optional, task-aware, query-minimized and source-policy validated for genuine $0 use.
5. Add a typed material-claim/evidence ledger and contextual source support/contradiction assessment. A URL, search snippet, lexical overlap or participant consensus alone is not proof.
6. Prioritize nickel/electroplating: hydrate and salt/ion basis, formula stoichiometry, concentration/unit conversions, bath family and source applicability. Do not infer a user's plant formula or setpoints from generic literature values.
7. Improve Chairman's use of evidence and confidence rationale contextually. Do not impose a global confidence cap or a narrow canonical response. Chairman may disagree with Auditor but must show its reasoning and evidence boundaries.
8. Separate execution-completed, synthesis/provenance-validated and factual-verification states.
9. Evaluate varied natural-language tasks for accuracy, relevance, hallucination, numerical/species/unit correctness, source support, contradictions, calibrated uncertainty, usefulness, freedom and latency. Do not overfit to the three original test prompts.
10. Strict $0; no paid API/fallback, Local Engine, metered browser automation or unverified free-tier dependency. No changes to provider permissions/allowlists, secrets, billing, Cloudflare, hosting, Supabase Auth/RLS/data, encryption, backup/restore or conversation lifecycle without a demonstrated defect and scoped authorization.

### Independent ChatGPT seat boundary
The reviewer in the ChatGPT conversation can independently inspect code, sources and outputs here. ChatGPT Free access is not an application API entitlement. Do not present the application Auditor as ChatGPT or invent a free OpenAI API integration. A true in-app ChatGPT seat can be implemented only if an officially permitted no-cost inference interface is proven; otherwise the application-owned Auditor remains the active deterministic/evidence reviewer.

### Open remaining work
- Automatic optional evidence discovery and safe retrieval integration.
- Typed claim extraction and provenance/verification ledger.
- Contextual source support/contradiction checks beyond lexical overlap.
- Wider chemistry and electroplating verification with authoritative, bath-specific references.
- Evidence-aware Chairman synthesis and contextual confidence calibration.
- Distinct factual status presentation and robust varied acceptance corpus.
- Exact-head PR reviews and live Runtime Identity after each production merge.


## Owner reaffirmation — 2026-12-25 (Issue #79 comment #8047507911)

The owner reaffirmed that the six work packages recorded above are a single continuous implementation mission: comprehensive source review; independent Auditor; genuinely free and secure evidence discovery/retrieval; evidence-aware Chairman adjudication and contextual confidence; diverse quality tests; exact-head PR review, merge/deployment and live Runtime Identity proof.

**Participant freedom is not negotiable.** Participants keep unrestricted reasoning, exploration, hypotheses, response style/length and disagreement. No restrictive global prompts, forced output schemas, abstention rules, answer-length caps, pre-answer filters, hidden rewriting, suppression or forced consensus. The Auditor evaluates after generation and adds visible findings without changing the original answer. Keep one Request / one Round / one call per participant / one Chairman invocation.

**Runtime truth:** GitHub Production HEAD is `29689b45cf21300f98d195c9e76779eda8bb8e08`. The owner-provided PID 248 report supplied again in this conversation is tied to prior SHA `c0bbd418cf7aec7442151f809bd518ba4dae2ea5`; it cannot attest to the later merge. Post-merge code/security/UI checks recorded for 29689b45 passed, but live Runtime Identity for that SHA is still `NOT_PROVEN` pending #51672257834 or fresh owner-provided evidence. Do not conflate code CI with deployment or runtime identity.

Phase 1 Auditor exists and is merged by PR #465; automatic evidence discovery, typed claim ledger, broader source support/contradiction validation, expanded chemistry checks, contextual Chairman calibration and distinct factual status presentation remain open. The existing secure manual HTTPS verifier must be extended, not duplicated or weakened. Its lexical overlap is not factual proof.

Strict $0 and all Auth/session/RLS/backup/persistence/Message→Request→Round invariants remain. No paid API/fallback, Local Engine, metered browser automation, unverified endpoint quota or unscoped production/provider/security change. Do not claim a free ChatGPT/OpenAI API seat without an officially authorized no-cost route.

Latest owner reaffirmation and runtime reconciliation: [Issue #79 comment #8047507911](https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-8047507911).


## Phase 2 — opt-in Crossref metadata discovery PR #467 (2026-12-25)

### Implementation delivered on isolated branch (not yet merged)
- New council_free_evidence_discovery.py queries Crossref's public /works endpoint for up to five metadata records based only on an explicitly entered research topic. It is off by default; there is no implicit search of the full prompt, conversation, attachments or plant data.
- Integration is after actual participant generation and before the existing Chairman invocation. Participant prompts and saved outputs are unaffected; there is no extra participant call, Chairman call, Request, Round or replay.
- Discovery topic rejects URLs, email addresses and credential-shaped content. The API call contains no mailto, API key or user identity. Public query rate limits are observed using a process-local concurrency lock/cooldown; results cache for six hours; no automatic retry on 429 or any failure.
- The source verifier now allows a query string only via an explicit opt-in flag and exact host allowlist; the Crossref module supplies only api.crossref.org. The generic fetch path still denies query strings. DNS/public-IP validation, pinned-IP TLS verification, redirect denial, bounded response bytes, extracted text, connect/read timeouts and public-host validation remain.
- Chairman gets up to five candidate metadata records with explicit instructions that a title, DOI or publisher does not prove that a publication supports a claim. The UI presents DOI leads for human review and labels the result as metadata-only, not scientific verification.
- Crossref's current public list-query policy was checked against the official access page and the 21 July 2026 limit notice: public pool does not require authentication/registration; list queries are limited to 1 request/second and concurrency 1; polite pool requires a contact email and is not used. References: https://www.crossref.org/documentation/retrieve-metadata/rest-api/access-and-authentication ; https://community.crossref.org/t/refining-rest-api-limits-for-improved-stability-and-reliability/16137 ; https://www.crossref.org/documentation/retrieve-metadata/rest-api/ .
- Important limitation: Crossref is a scholarly metadata discovery service, not a general internet search engine and not full-text retrieval. This PR's metadata candidates do not count as independent evidence or change a claim's verification status. Further safe source retrieval, source support/contradiction analysis, claim ledger and broader chemistry validation remain later work.
- Exact production base at PR creation: 356e541867248f9665a9aaf8f47cc22cb120b24c. Live Runtime Identity for that SHA remains NOT_PROVEN. The previous owner report is only for historical c0bbd418...; anonymous runtime probe #51672257834 failed on earlier 29689b45....
- Initial AI Council CI PR run #51676458135 stopped at continuity preflight because the PR body lacked required fields. It did not install dependencies or run Python tests/package checks; it is not a code-test failure and is not a pass. The required PR-body preflight is being repaired before the final exact-head run.

### Test and merge acceptance still required
- New unit tests cover invalid/sensitive topics, no-secret/public-pool query construction, max-five results, metadata-only labels, cache, 1-second cooldown, exact host allowlist, safe DOI handling and the post-generation / pre-Chairman execution order.
- Extended tests cover query-enable host restrictions, Auditor metadata context and Chairman language that bars treating metadata candidates as verified evidence.
- Final exact PR-head CI must prove all test/compile/release ZIP+SHA round-trip checks. The exact final head must also pass applicable mobile, Auth/RLS, voice, public app-shell and release gates before merge.
- After merge, confirm exact new Production SHA, all relevant post-merge CI and a fresh Runtime Identity/source-bundle match. No deployment or runtime PASS is claimed yet.
- No provider, allowlist, model, secret, key, billing, Cloudflare, hosting, Supabase Auth/RLS/data, database schema or conversation lifecycle changes are included.



## 2026-12-26 operational continuity cross-reference — PR #508

This is a UI-only project-state update and does not change the Independent Auditor Phase 1 acceptance, participant freedom, evidence-discovery scope or Chairman single-pass contract described above.

- Current Production HEAD after PR #508: `c14e75d23e097f4e6be099553153faf94ab570ce`. PR #508 is merged and changes only the mobile composer layout/resize path plus targeted tests.
- Exact-merge full CI, mobile browser, voice and HOTFIX164.15/.16/.17 checks passed. Their exact run IDs and scope are recorded in `docs/AI_COUNCIL_CURRENT_STATE.md` and Issue #79 comment #8092022382.
- Live Runtime Identity is still `NOT_PROVEN`: workflow #51939797269 failed after 19 anonymous probe attempts with `RUNTIME_PROBE_SCHEMA_TIMEOUT`, despite app health HTTP 200. The old PID 245 report is for parent SHA `fd72bbf...` and cannot prove `c14e75d...`. Require a fresh in-app report for the exact current SHA; do not conflate CI or health with deployed identity.
- This PR does not modify Auditor code, retrieval, claim extraction, evidence grading, participant prompting, Chairman adjudication, provider dispatch, Auth/RLS, storage or Message→Request→Round persistence. Do not rerun Auditor acceptance tests solely because this UI checkpoint was recorded.
- Strict $0, no Paid fallback, no Local Engine and all existing session/security/persistence invariants remain.

See the mandatory procedural reconciliation in `docs/AI_COUNCIL_SESSION_CONTINUITY_GATE.md` and the current operational checkpoint in `docs/AI_COUNCIL_CURRENT_STATE.md`.

## 2026-12-26 follow-up — documentation PR #509 and runtime SHA distinction

- PR #509 merged documentation-only at Production commit `7d49b41a92dae13bf7cb86a09053fd679bb75193`; parent app-code commit remains `c14e75d23e097f4e6be099553153faf94ab570ce`.
- This docs-only merge does not modify Auditor code, participant freedom, evidence retrieval, claim audit, Chairman adjudication, provider paths, Auth/RLS, or Message→Request→Round persistence.
- PR #509 exact PR-event CI #51942487504 passed continuity preflight, frozen release identity, full regression/package, and ZIP/SHA checks. Its initial preflight-format failure #51942379849 is preserved as a field-label mismatch resolved by editing the PR body; it was not an application test failure.
- Live Runtime Identity for app SHA `c14e75d...` remains NOT_PROVEN due anonymous public probe schema timeout in #51939797269. Do not confuse the repository docs HEAD `7d49b41...` with the runtime app commit. Require fresh owner in-app attestation for `c14e75d...`; prior PID 245 evidence applies only to parent `fd72bbf...`.
- Latest continuity record: [Issue #79 comment #8092113469](https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-8092113469).


## 2026-12-26 Runtime Identity reconciliation and performance boundary

- Fresh owner in-app Runtime Identity for the exact current Production HEAD `4c4dfc5306b60a4f4840da98c9aefb2b7892905f` is PASS, recorded in Issue #79 comment #8092512365 and the Current State checkpoint. HOTFIX123/frozen provider identity PASS, Runtime Match=True, complete `hotfix164.30-deployment-source-attestation/v1` bundle, public runtime probe PASS/matches attestation.
- Source bundle SHA-256: `d24c493ebca24ee6b8a4dd5781897521c97eb4628e8dd1170dfb612fd5952f62`; module SHA-256: `a990f2af935c31556598c39d0838def90b4bbdd43e918ddf392bf6e54baf8e29`; public probe bundle SHA-256: `1a6b0df8607a36c2d29555ef4b6c9b29ca2bcc6732846aacecdd61b47c8b3f36`.
- The prior anonymous workflow #51939797269 stays historical FAILURE / `RUNTIME_PROBE_SCHEMA_TIMEOUT`; the new report independently closes the active Runtime Identity evidence gap. No Auditor, source discovery, claim verification, participant prompt or Chairman behavior is changed by this record.
- Performance remains a separate investigation: module import took 0.3661s, but module-ready→first app script was 948.751s and process-start→first script 1548.326s. Browser FCP was 2.876s; composer became visible 11.929s after navigation, with only 6ms from textarea DOM insertion to visibility and 5.5ms server render. Cause is NOT ESTABLISHED. These observations do not prove any Auditor or provider latency.
- Preserve strict $0, no Paid fallback, no Local Engine, and all Auth/session/RLS/persistence/Message→Request→Round invariants. Any follow-up investigation should be read-only and scoped to process/host/browser lifecycle timing before any proposed change.


## 2026-12-28 — Phase 2 first implementation slice: typed material-claim ledger

- Implementation branch: feat/phase2-material-claim-ledger-20261228; exact Production base: e34ed9b6babb3c3826d882511437a440cf536d50; immutable Acceptance Baseline remains pinned at commit/blob 0d636f59ba8a79bbe011a4d68d4ba733fda3c646 / 0c2958a4c6886a5a169c68c131cd087067b50284.
- Extends council_independent_auditor.py with a bounded, deterministic, offline material-claim ledger. It records Request/Round, provider/seat, source ID, exact response SHA-256, character offsets, a redacted bounded excerpt, matched text and typed extracted values.
- Claim types cover numeric thresholds, units/basis, chemical formulae/species, equations/named relations, standards/test methods, and causal/process assertions. Source scan is capped at 50,000 characters per participant output; claims are capped at 24 per source and 160 per ledger. Omitted and truncated counts remain explicit.
- Every row begins NOT_VERIFIED / REQUIRES_SOURCE_REVIEW / NO_SOURCE_ATTACHED. This is a source-absence/review status, not a falsehood judgment. Extraction itself does not evaluate truth, recommend bath setpoints, fetch URLs or attach participant-mentioned references.
- The saved Independent Auditor renderer displays the ledger separately from deterministic findings. The Chairman receives at most 12 compact claim metadata rows, source offsets and response hashes in the existing one-shot advisory context; no participant answer is rewritten and no extra model call or review round is added.
- The existing Phase 6 HTTPS verifier, DNS/public-IP validation, pinned-IP TLS hostname verification, redirect rejection, host/port rules, timeouts and byte/text caps are not changed. Contextual support/conflict assessment from a user-selected source remains subsequent work; Crossref remains metadata-only.
- Strict $0 / Free-only / no Paid fallback / no Local Engine. No provider credentials, billing, Cloudflare settings/traffic/Worker deployment, Supabase schema/data, Auth/RLS, sessions, backups or conversation lifecycle are changed. No replay of Request 9f493c08787c498b8bec7016812c7e41.
- This branch is not production until its exact PR head passes required CI, code review and merge. Post-merge code deployment and live Runtime Identity must be proved separately from GitHub merge state.


- Follow-up quality gate within PR #536: the per-source 24-row budget is now split across claim types (6 numeric, 4 units/basis, 4 chemistry, 3 equations, 3 standards/methods, 4 causal/process) so numeric-heavy answers cannot starve the other categories. Numeric rows retain their unit in extracted metadata/dimensions rather than consuming a duplicate unit row.
- A static excerpt fixture now covers the owner-supplied completed electroplating Request `9f493c08787c498b8bec7016812c7e41`. It intentionally contains verbatim excerpts, not full canonical saved responses; its test-computed SHA-256 values are hashes of those excerpts only and are not misrepresented as the original provider-response hashes.

 
---

## 2026-12-29 — Owner direction supersedes prior Chairman advisory-Auditor coupling

The earlier Phase 1/Phase 2 sections describe the historical design in which a compact Auditor report could be supplied to the one Chairman call. That design is superseded by the owner's explicit 2026-12-29 direction: **Chairman must not receive or depend on Independent Auditor output**. Chairman works from the user task and the ordinary participant results only. The Auditor remains a separate, post-finalization, best-effort sidecar and has no ability to gate, delay, rewrite or suppress answers.

- The specific Production coupling was confirmed at `main.py`: the synchronous audit and optional Crossref lookup occurred before the durable participant checkpoint and before Chairman; an exception could enter the orchestrator failure handler. The report was also injected into the Chairman prompt.
- Isolated branch `fix/independent-auditor-post-request-isolation-20261229` removes that call path and removes the Auditor-specific payload/instructions from `council_chairman.py`.
- The post-request sidecar is bounded to one worker and four queued/active jobs; it is started by UI finalization only after the completed Request's final-save attempt. Findings are additive and advisory.
- Sidecar reports are currently process-local only. Do not write them through a full-snapshot upsert from a stale background copy; that could overwrite newer conversation state. Durable report storage remains a separate owner-scoped, concurrency-safe/RLS-gated task.
- The owner acceptance contract and current implementation status are tracked in Issue #79 comments `8165723599` and the follow-up entry added for this branch.
 
---

## Owner-approved Chairman Decision Evidence Ledger — 2026-12-31

### Accepted objective
After the complete, saved final Chairman answer, display a separate collapsed section titled **"كيف بُني هذا الحكم؟"** with only:
1. Names of participants/sources the Chairman actually cited or relied upon in the saved structured result.
2. Verbatim original excerpts from those participants' saved responses, bound to the exact application-issued source ID and parser-validated source text; no paraphrasing or generated quotations.
3. Disagreements explicitly identified by the Chairman.
4. Limitations, uncertainties and open questions explicitly stated by the Chairman.

The section is read-only provenance and appears below the entire final answer. It must not modify, rewrite, regenerate, or append to the canonical Chairman answer. Unbound or ambiguous source references/quotes fail closed and are omitted or clearly marked unavailable. A quote proves only that the text appeared in the participant response, not that the claim or cited external source is true.

### Explicit owner non-goals
- The owner explicitly rejected participant follow-up/revision rounds. Do not add Chairman review requests, participant re-answering, peer-review revision passes, extra Rounds, retries, or a changed dispatch mode.
- Do not alter participant prompts/answers, concurrency, progressive Chairman execution, Chairman invocation count, provider/model selection, cascades, token/time budgets, or Message→Request→Round persistence.
- No new model/provider calls, external network lookups, Crossref, cost, quota use, paid APIs/fallback, or Local Engine.
- No DB schema/migration, secrets, billing, Auth/session, RLS, Cloudflare, account, or permission changes.
- Independent Auditor is retired from the live Request/answer-room path because it adds no value to this approved objective. Keep historical saved Auditor fields and legacy module/tests for compatibility; do not delete historical records or reinterpret Auditor output as the evidence ledger.

### Governance and implementation checkpoint
- Immutable Acceptance Baseline remains commit `0d636f59ba8a79bbe011a4d68d4ba733fda3c646`, blob `0c2958a4c6886a5a169c68c131cd087067b50284`; never edit or re-anchor it.
- Production `gitops-v0.4-final` remains `06bb0337ac1d06248b46454ff4a39eb08a646c18` at this checkpoint. No merge or deployment has occurred.
- The scope, non-goals and corrections are recorded in Issue #79 comments `#8263578154`, `#8263656638`, and `#8263692664`, PR #572, and `docs/AI_COUNCIL_DECISION_EVIDENCE_RECORD_2026-12-31.md`.
- PR #572's three later commits that introduced bounded Chairman review requests and a progressive participant review pass were removed from its branch because they violated the owner's prior rejection.
- The evidence ledger is reconstructed locally from the saved READY Chairman result; it lists only sources actually linked by the Chairman, original validated quotes, Chairman-stated disagreements, and Chairman-stated limitations/open questions. It is collapsed and placed after the complete final answer.
- Strict $0 / no paid fallback / no Local Engine remains mandatory. No secrets, providers, billing, Cloudflare, Auth/RLS, account, or persisted conversation data were changed.
- Merge remains blocked until the exact final PR head passes the mandatory continuity gate, full AI Council regression/release ZIP/SHA checks, Mobile/Auth, Voice and RLS gates, followed by direct Production HEAD verification and a fresh owner Runtime Identity matching the exact merge SHA and complete source bundle.


## External ChatGPT moderator role vs. in-app Auditor (owner clarification — 2027-01-01)

The owner clarifies that a prior desired role for ChatGPT is to act **in the ongoing ChatGPT conversation** as an external moderator of AI Council outputs supplied by the owner: inspect the participant answers, preserve provider/model attribution and verbatim excerpts, compare claims, prepare an evidence-grounded synthesis for the owner's approval, cite independent evidence where available, and explicitly separate participant agreement from independently verified facts and unresolved claims.

This role is not the in-app Independent Auditor and is not a new provider seat:
- The in-app Independent Auditor remains retired from the live path under the owner's accepted PR #572 decision.
- The in-app **«كيف بُني هذا الحكم؟»** ledger remains local read-only provenance and is not a truth-verification engine.
- The external ChatGPT moderator cannot directly inspect the private Streamlit room or this personal ChatGPT session from within AI Council; the owner must supply the transcript/answers unless a future separately approved integration exists.
- No new model/provider call, Chairman invocation, participant follow-up/revision pass, Request/Round, external fetch, or quota is implied by this clarification.

For moderator output, preserve source text exactly, identify provider/model and source IDs where present, separate agreement/disagreement, cite each externally verified material fact, and label unverified claims, assumptions, confidence limits and open questions. Do not fabricate quotations or treat model consensus as proof. The owner reviews/approves the final synthesis.

The related Sign in with ChatGPT / hosted-app request is a separate unresolved product-access track and does not implement this moderator role. The request destination is uncertain (owner recalls Google; supplied historical response names OpenAI); connected mailbox searches found no primary support acknowledgement or outbound request. No OAuth or API integration is authorized pending primary evidence and current official approval. See AI_COUNCIL_OWNER_MODERATOR_AND_EXTERNAL_ACCESS_2027-01-01.md.


---

## 2027-01-02 — Owner replaces retired Auditor with an independent live observer seat

The owner's 2027-01-02 direction explicitly supersedes the 2026-12-29 retirement of the old Independent Auditor sidecar. The new requirement is **not** to restore the old post-Request sidecar or to extend the Chairman architecture. Create a separate in-room logical seat named **Auditor** that receives each participant answer immediately after its existing save checkpoint and continuously updates a cumulative summary.

The new design is documented in `docs/AI_COUNCIL_LIVE_AUDITOR_SEAT_2027-01-02.md`:
- Separate stateless Gemini `generateContent` calls, one per newly saved participant answer, each using the full cumulative participant snapshot.
- Plain prose, no Chairman JSON/schema parser, no stateful Interactions chain, no `previous_interaction_id`, and no import of the Chairman interaction helper.
- Separate worker/queue and room panel. Auditor does not wait for Chairman, depend on its toggle, alter participant outputs, or control Request/Round lifecycle.
- Existing Gemini Free attestation and model allowlist remain mandatory; no paid fallback or new credential.
- Live summary remains process-local in this slice. No stale full-conversation snapshot write is permitted; targeted durable storage is separate work.

Candidate branch: `feat/independent-live-auditor-20270102`, based on exact Production `f5591978f35b15bf83e63b1f7148162f4350d405`. Candidate is not merged/deployed; exact-head CI and release/governance gates remain mandatory.
