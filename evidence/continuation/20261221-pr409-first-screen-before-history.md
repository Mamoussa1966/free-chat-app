# PR #409 — authenticated first-screen render before saved-history hydration

Date: 2026-12-21 (Asia/Riyadh)
Repository: `Mamoussa1966/free-chat-app`
Production branch: `gitops-v0.4-final`

## Owner-authenticated predecessor runtime evidence

The owner supplied the Runtime Identity Copy report for Production SHA `f104ed7a648caf612b735eb8920062d7552ea875`. It proves:
- `git_rev_parse_HEAD` observed exactly `f104ed7a...`; Runtime Match true.
- HOTFIX123 release identity PASS.
- Public runtime identity probe PASS and matches runtime attestation.
- Complete deployment source bundle.
- Saved-history load: 9.9574s.
- First room shell to title: 10.1026s.
- First module-ready-to-first-`run_app`: 12.6141s.
- Supabase Auth gate 0.0027s; saved-session revalidation and recovery/browser listeners remained near-zero.

The reported `startup_process_to_module_import_seconds=230.218` is Linux process age, not a user-visible app-open duration: a Streamlit process may pre-exist the browser session that triggers script execution. It is not a valid target for this UI optimization.

## Root cause and implementation

At predecessor SHA, the application executed full saved-history hydration before emitting the room shell/title. This made the 9.9574s owner-scoped history load block the first visible room title.

PR [#409](https://github.com/Mamoussa1966/free-chat-app/pull/409) changes only render order:
1. Supabase Auth gate.
2. Session state initialization.
3. HOTFIX123 frozen release-identity assertion.
4. Render approved room shell and title.
5. Show a short saved-history loading indicator.
6. Run the same full owner-scoped, bounded, validated saved-history hydration.
7. Render sidebar, active conversation and normal Council controls.

The Auth gate and HOTFIX123 remain hard gates before any Council UI. No security check was bypassed, deferred, removed or weakened. History is not skipped or capped. The existing owner scope/RLS, schema and checksum checks, ordering, legacy-ID fallback, omitted-row confirmation and full paginated history remain unchanged.

Expected effect: the first room title is emitted before the history fetch, so the 9.96s history load no longer blocks that first visible title. Actual post-deploy timing must be verified from a new owner-authenticated report; no post-deploy latency improvement is claimed yet.

## Exact PR-head review and acceptance

- Base Production SHA: `f104ed7a648caf612b735eb8920062d7552ea875`.
- Final reviewed PR head: `886030d11d08fc2a2085b884fce41631fd1af6fb`.
- Changed files: `main.py`, `tests/test_startup_phase_telemetry.py`, `tests/browser/test_supabase_auth_ui.py`.
- The final diff was checked for correct ordering: Auth → init → HOTFIX123 → shell/title → history → sidebar/active chat. No unresolved review comments or threads. Active Production ruleset: required `CI / regression-and-package`, squash-only, no bypass actors; mergeability true; base had not drifted.
- Exact-head CI run `50875321941`: SUCCESS; 1,586 passed / 3 skipped; ZIP/SHA sidecar round-trip PASS. Candidate ZIP SHA-256 `28bd0dff2727fb3c6da5a0956b63cbf967fdd7953ec1df057f03f87f72df65a0`; artifact `17469958656`; uploaded artifact digest `sha256:6e41689ac606cada67c651003b0d257a2a9dd21532cd6a5c130b0f19a1e6cd22`.
- Auth UI encrypted restore/account switching: SUCCESS on retry after a first attempt was blocked before test execution by an Ubuntu/Microsoft package-mirror HTTP 403.
- Live Auth refresh/two-account renewal: SUCCESS on retry after the same package-mirror installation issue.
- Supabase local PostgreSQL RLS/two-account isolation: SUCCESS.
- Mobile phone viewport: SUCCESS.
- Voice virtual microphone/audio preview: SUCCESS.
- Public Streamlit shell: SUCCESS.
- Runtime identity observer was skipped by its PR workflow condition; no hosted Runtime PASS is inferred from that skipped job.

## Merge and Production identity

PR #409 was squash-merged at `2026-12-21T19:03:22Z`.
- Merge commit: `23808d7e7c38a0b7d644d1a106e99d9c34237906`.
- Production branch read-back: exact same SHA.
- PR state: CLOSED/MERGED.

Post-merge checks were automatically queued at the evidence checkpoint:
- AI Council CI run `50876028566`.
- HOTFIX164.15 run `50876028701`.
- HOTFIX164.17 run `50876028949`.
- HOTFIX164.16 run `50876029013`.
- Mobile run `50876028877`.
- Voice run `50876028970`.
- Automatic anonymous Runtime Identity observer `50876028769`.
- Supabase Preview was in progress.
These are pending at this checkpoint; no success is claimed until their actual conclusions are read. The automatic observer will not be manually retried. A new owner-authenticated Runtime Identity Copy report is required to prove hosted source SHA `23808d7e...`.

## Cost and safety

Strict $0 / verified-Free-only. No provider API calls, paid services, Production Supabase data/Auth/RLS changes, secrets, billing, permissions, DNS/TLS/routes, hosting or manual Cloudflare changes. No Streamlit reboot, keep-warm request or manual workflow dispatch. G9 remains CLOSED — PASS WITH RECORDED RESIDUALS; PUBLIC BETA — GO unchanged.

Issue #79 comment: https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-7923314493


## Post-merge verification addendum — 2026-12-21

Production branch `gitops-v0.4-final` was re-read and remains exactly `23808d7e7c38a0b7d644d1a106e99d9c34237906`.

- AI Council CI run `50876028566`: SUCCESS; 1,586 passed / 3 skipped; candidate ZIP SHA-256 `567d6f7b39a48e03b3745799db4c079af30738226393c80d0d32e8daf639a538`; artifact `17470782254`; uploaded digest `sha256:9ff41663fb2a1f77586b1f8fbe70270df877de8a3e9023faf61d00ef5e2956cd`; ZIP/SHA sidecar verified.
- HOTFIX164.15 run `50876028701`: validator SUCCESS; conditional publication remains SKIPPED by strict final-closure gate.
- HOTFIX164.16 run `50876029013`: SUCCESS; artifact `17469358965`, digest `sha256:31f1411367272f75db0d92711a1a21cc7af4b624c18ded1a2643609b00839d21`.
- HOTFIX164.17 run `50876028949`: SUCCESS; artifact `17470039238`, digest `sha256:44b9d82fb7a1e386487707f383f51bd2e5f8424074906635d56ba662b246824e`.
- Mobile `50876028877`, Voice `50876028970`, Supabase Preview, existing Workers Builds integration `ai-council-cloudflare-canary`, and read-only Production Status `50876259505`: SUCCESS.
- Post-merge Auth UI and public-shell child jobs were SKIPPED by workflow conditions; exact PR-head Auth UI and public shell checks had passed.
- Automatic anonymous Runtime Identity observer `50876028769` / job `157035038467` remained IN PROGRESS at this addendum, waiting for Streamlit deployment and live SHA/source-bundle verification. No Runtime PASS is claimed. Do not retry it. Obtain a fresh owner-authenticated Runtime Identity Copy report for exact SHA `23808d7e...`.

Issue #79 post-merge comment: https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-7923360238
