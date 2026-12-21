# 2026-12-21 — PR #404 merged: clear accepted Council prompt

## Production merge

- PR: https://github.com/Mamoussa1966/free-chat-app/pull/404 — CLOSED / MERGED by squash.
- Reviewed PR head: `69cfee58eb3df2c96b0fa455b22646a26b492aee`.
- Parent Production SHA: `0fb848aa761c24c91718d6b648767f6ec42b6dfc`.
- Production merge SHA: `7ad648b4390a1d21f333d7c29bed6f9138bcc368`.
- Protected Production branch `gitops-v0.4-final` was read back at the merge SHA.
- Evidence branch: `evidence/runtime-identity-pass-20261219`.

## User-observed defect and root-cause correction

The owner observed that the Council message was successfully sent, but the same test prompt remained visible in the message composer.

The production composer used `clear_on_submit=False` and changed `input_nonce` only at the far end of Request processing, after participant execution, Chairman synthesis, evidence reconciliation, canonical commit, persistence, and audit. Consequently, clearing the widget depended on reaching the end of this long/fallible path. The prior AppTest proved that the exact textarea text reached the Request once, but did not assert that the textarea was empty after submission.

PR #404 makes the accepted message consumed at the point where its user MessageRecord is committed:
- Rotate `input_nonce` immediately after canonical user-message/Request identity recording and before provider execution.
- Remove the former late-only input nonce increment.
- Preserve the explicit Send-button gate, batched text/file submission, canonical Message→Request→Round lifecycle, provider selection and single-pass Chairman behavior.
- The next widget namespace is fresh, so the accepted text is not retained in the composer even if later provider, Chairman, audit or persistence work is slow or exits exceptionally.

## Regression coverage

The isolated Streamlit AppTest now verifies:
- Editing the textarea alone does not dispatch a request.
- Clicking Send forwards the exact text once.
- The textarea is empty after the accepted submission.
- A subsequent rerun neither replays the Request nor restores the old text.

A production wiring assertion verifies that input-key rotation happens after the canonical user message commit and before provider execution.

Exact PR-head CI run `50832148232`: **1,572 passed / 3 skipped / 0 failed**; release ZIP and SHA-256 sidecar verification passed. Exact PR-head browser/integration gates passed:
- Mobile phone-viewport and authenticated restore/account-switching: run `50832148353`.
- Voice virtual-microphone/audio preview: run `50832148146`.
- Isolated Supabase RLS/two-account isolation: run `50832148079`.
- Public Streamlit shell: run `50832148086`.
- No unresolved review threads; branch ruleset required CI, squash-only merge and resolved review threads. Merge used exact expected head SHA.

## Post-merge Production checks

All listed runs target merge SHA `7ad648b4390a1d21f333d7c29bed6f9138bcc368`:
- AI Council CI: `50832798124` — SUCCESS.
- Mobile UI acceptance browser smoke: `50832797886` — SUCCESS.
- Voice browser smoke: `50832797986` — SUCCESS.
- HOTFIX164.15 regression/final closure validator: `50832797792` — SUCCESS; conditional release-publication remains separately governed by its strict-Bridge evidence gate and must not be bypassed.
- HOTFIX164.16: `50832797970` — SUCCESS.
- HOTFIX164.17: `50832797973` — regression/build/ZIP job SUCCESS.
- Live Runtime Identity: `50832798009` — IN PROGRESS at this checkpoint. Hosted Streamlit runtime SHA and source-bundle identity for `7ad648b...` are NOT YET PROVEN. Do not substitute the previous SHA's owner report or infer hosted identity from GitHub branch HEAD/CI. Do not rerun the anonymous probe or manually reboot Streamlit.

## Owner-authenticated Runtime Identity report for PR #403

The owner supplied an authenticated report for the preceding Production SHA `0fb848aa761c24c91718d6b648767f6ec42b6dfc` (PR #403), showing:
- Runtime source `git_rev_parse_HEAD`; Runtime Match=True; HOTFIX123 Release Identity Gate PASS.
- `source_bundle_complete=true`; public runtime probe PASS and matching attestation.
- Source-bundle SHA-256: `9308310e26e21200944a5dc5044c9b4a741166c025f6b1f170520dabccfd4227`.
- Public probe module SHA-256: `a990f2af935c31556598c39d0838def90b4bbdd43e918ddf392bf6e54baf8e29`.
- Public-probe source-bundle SHA-256: `2228bdccfe32b9a379216cd43c8a256e9a950261999fcc736e455eb3f1f29175`.
- Process start: `2026-12-21 18:12:13 AST` / `15:12:13 UTC`; app script entry: `2026-12-21T15:12:45.505Z`.
- Startup measurements: process birth→module import `6.519s`; dependency imports `0.546s`; module definition `0.0015s`; module ready→`run_app()` `24.958s`; process birth→`run_app()` `32.024s`.

Interpretation: in this measured process, Python dependency imports and module definitions were not the dominant delay. The approximately 25-second module-ready→app-entry interval is visible, while the report does not measure the full user-visible wait before a server process exists or the time to first fully rendered screen. Therefore it does **not** prove that the owner's earlier 112-second first-open delay has been resolved, and it does not justify a speculative import refactor or a paid keep-warm/hosting change. The report belongs only to `0fb848aa...`; it does not attest PR #404's newer `7ad648b...` runtime.

## Guardrails and next gate

- Strict $0 / verified-Free-only remains; no paid API/fallback, Local Engine or keep-warm traffic.
- No provider inference by tests/CI; no change to provider allowlists, secrets, credentials, billing, permissions, hosting configuration, Cloudflare, Supabase Production data or Android release.
- G9 remains CLOSED — PASS WITH RECORDED RESIDUALS; PUBLIC BETA — GO unchanged.
- Next evidence gate is the already-running post-merge Runtime Identity workflow `50832798009`. If it completes without proving exact SHA `7ad648b4390a1d21f333d7c29bed6f9138bcc368`, use the existing signed-in app's read-only Runtime Identity copy report once for that exact SHA; no Council prompt, provider request, Send action or reboot is required.


 
## Owner-provided live single-pass result — coastal erosion Request NOT ACCEPTED

The owner supplied the pre-PR #404 live result for Request `2a49ca17c8e942a98f47ff367ff5ea4c`, Round 1. The Council UI rendered participant answer bodies for Groq Cloud (`openai/gpt-oss-120b`) and Cloudflare Workers AI (`@cf/zai-org/glm-4.7-flash`). The displayed terminal section states: **"تم طلب تحكيم رئيس المجلس، لكن لم يُسجَّل ناتج Chairman لهذا الطلب."** It shows Request state `COMPLETED`, requested engine `gemini`, and `SHARED_RESULT_ROOM_WITH_CHAIRMAN` with `NOT_REQUESTED_SINGLE_PASS` peer-review status.

This Request is **NOT ACCEPTED / BLOCKED** against the owner's strict conditions:
- The Chairman output was not recorded.
- The supplied UI excerpt does not prove Gemini invocation count = 1.
- It does not provide the Chairman source manifest, both source IDs/hashes/completion states, or evidence that both actual response texts were delivered to Gemini.
- Therefore it does not prove Gemini SUCCESS or READY, regardless of the overall Request state `COMPLETED`.
- The UI correctly avoids claiming provider refusal or inventing a missing result.

Do not replay or append a second participant pass to Request `2a49ca17c8e942a98f47ff367ff5ea4c`. The supplied screen does not include the application-owned Chairman lifecycle/audit detail needed to distinguish a skipped invocation from a lost/unpersisted result. No root cause for that missing Chairman record is claimed. The current code's display is fail-closed when `synthesis.chairman` is absent. A separate new live acceptance Request on the exact current Production runtime is required to prove: two participant SUCCESS records in one canonical Round, one Gemini Chairman invocation, both actual source records/texts/hashes in the manifest, Chairman SUCCESS and final READY. No assistant or CI provider inference was performed.



## Final post-merge Runtime Identity result — anonymous observer timeout

Workflow `50832798009`, job `156884146760`, completed FAILURE at `2026-12-21T15:31:46Z` after 19 fresh anonymous-browser attempts. Machine report: `/healthz` HTTP 200 / `ok`; `production_head_before=7ad648b4390a1d21f333d7c29bed6f9138bcc368`; `failure_type=RuntimeError`; `failure_code=TimeoutError`; `runtime_commit=NOT_PROVEN`; `runtime_commit_source=NOT_PROVEN`; `production_head_after=NOT_READ`; `source_bundle_complete=false`; source/runtime/UI identity hashes and `main_room_ui_revision` = NOT_PROVEN; `result=FAIL`. Privacy scope was a fresh anonymous browser only: no login, saved-chat access, prompt submission, Send action, or provider inference.

Disposition: this proves only that the anonymous observer could not read the runtime identity payload; it does **not** prove a wrong or stale deployment. Production Git branch HEAD is independently verified at the merge SHA, but hosted process identity remains NOT PROVEN. Do not repeat the anonymous observer or manually reboot Streamlit.

**One owner action to close hosted identity:** in the already signed-in app browser, use the existing advanced Runtime Identity `نسخ التقرير` control (or open `https://free-chat-app-qmqyxzh2oe2n3qwcvqvpdh.streamlit.app/?runtime_probe=1`) and provide only the read-only JSON. It must show exact checkout/observed SHA `7ad648b4390a1d21f333d7c29bed6f9138bcc368`, source `git_rev_parse_HEAD`, Runtime Match true, `source_bundle_complete=true`, valid source and public-probe SHA-256 fields, public probe PASS/match and current `main_room_ui_revision`. No Council prompt, provider request, Send action, secret or reboot.

The earlier owner report for SHA `0fb848aa...` remains valid for PR #403 only and cannot attest PR #404's merge SHA.
