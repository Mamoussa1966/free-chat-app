# PR #584 — isolated composer Resource Timing diagnostic

**Date:** 2027-01-01  
**Status:** Draft diagnostic only; not merged; no Production application change.

## Production binding and baseline

- Protected Production branch: `gitops-v0.4-final`.
- Current Production HEAD: `7fb29953f1b63255b2b23cd9973900a25702337d`.
- The owner's fresh in-app Runtime Identity matches that exact SHA via `git_rev_parse_HEAD`; HOTFIX123 PASS, Runtime Match=True, public probe PASS and source bundle complete. PID 246, process start 2027-01-01T15:40:45Z. This remains owner-attested process metadata.
- PR #583 is CLOSED/MERGED at the same Production SHA. Exact-merge AI Council CI #10183, Mobile #1413, Voice #1502 and HOTFIX164.15–.17 runs #618/#601/#597 passed. HOTFIX164.15 publish-only-after-closure was SKIPPED; no external publication is claimed.
- Immutable Acceptance Baseline remains commit `0d636f59ba8a79bbe011a4d68d4ba733fda3c646`, blob `0c2958a4c6886a5a169c68c131cd087067b50284`. The baseline file was not changed.

## Owner-supplied performance evidence

The latest owner-authenticated browser sample reported:
- Main import 0.4584s; module ready 15:40:51.992Z.
- Browser navigation started 15:42:09.603Z, 77.611s after module-ready; navigation→first app script was 2.160s. The recorded 79.771s module-ready→first-script span is not a 79.771s user-visible load and not a Python import stall.
- Page response 451.3ms; DOMContentLoaded 522.5ms; FCP 2.284s; app shell 3.134s; room title 4.9705s.
- Composer panel inserted at 6.4503s; textarea widget inserted at 7.4578s; textarea visible at 7.4649s. The production-sample panel→textarea insertion gap is approximately 1.0075s; insertion→visible is 7.1ms.
- Two Long Tasks overlapped the production-sample composer wait (560ms total; 342ms max), but the owner report provided no script attribution. The LoAF observer returned zero entries and does not prove there was no browser work.
- Existing source audit showed very small measured server render phases and did not attribute the delay to the collapsed advanced panel. No reorder, lazy load, logo change or Streamlit dependency upgrade was justified.

## PR #584 diagnostic implementation

- PR: https://github.com/Mamoussa1966/free-chat-app/pull/584
- Final head: `de00a9752273031d8b90d2aa3f77fe70ff7e633f`; base: exact Production SHA above.
- State: OPEN / DRAFT / UNMERGED.
- Only changed files: `tests/browser/test_composer_mount_profile.py` and `.github/workflows/composer-mount-profile.yml`.
- Test starts the real Streamlit entrypoint on loopback with an isolated HOME; removes provider and Supabase/Auth credential environment variables; fails closed if project-local Streamlit secrets exist; browser HTTP(S) requests are blocked except the ephemeral local app.
- It does not click Send, submit prompts, open saved History, read user data, invoke providers, or persist traces/CPU profiles. It exports only the composer interval, Long Task aggregates, resource initiator categories, transfer bytes and durations. No URLs, function names, source text, DOM or form values are exported.
- No application source, widget order, Streamlit pin, Auth/session, persistence, providers, Cloudflare, secrets, billing, permissions or hosting setting changed.

## Exact-head validation

- Resource profile run #53166028653: SUCCESS.
- Observed local isolated panel→textarea interval: **199.7ms**.
- Long Tasks overlapping that local interval: **0**.
- Resource entries intersecting the interval:
  - Script initiators: 32 entries, total transfer 593,755 bytes, maximum individual resource duration 304.7ms.
  - Image initiators: 1 entry, 205,915 transfer bytes, duration 177.9ms.
- Durations are the full duration of each resource entry; the entry merely overlaps the target interval. These values do not prove that a script or image caused the delay. This local no-Auth fixture is not a physical Android or hosted-production sample and does not reproduce the owner's approximately one-second gap.
- Exact-head AI Council CI #53166075483: SUCCESS; mandatory continuity preflight PASS; 1,895 passed / 4 skipped; frozen Provider and HOTFIX164.30 identity PASS; release ZIP, SHA-256 sidecar and full round-trip PASS.
- Candidate ZIP SHA-256: `e4126f4b5eb679afb7fd5d578ec9db1f40aca9f22e372ac1cd5911ef1462bfe1`.
- Exact-head Voice run #53166028639: SUCCESS.
- No mobile/Auth run was needed: this test-only PR does not change the mobile or authenticated application paths.

## CPU Profiler experiment — rejected

The first CPU Profiler run reported 390.8ms for the local interval but started sampling 273.3ms after the panel insertion, leaving only 135.4ms sampled. A second run after pre-enabling the profiler still started 217.4ms after the start of a 358.8ms interval; reported coverage was only 45.3% and the stricter coverage gate correctly failed. These partial CPU samples are **not accepted** as root-cause evidence.

The final PR removes the CPU Profiler completely and retains only native Performance API Resource Timing and Long Tasks. No further profiler attempt is justified without a measurement method that does not consume the target interval.

## Decision and safety

- Keep PR #584 draft/unmerged. It is a diagnostic instrument, not a user-facing or production release.
- Do not change composer order, Streamlit version, logo, image size, lazy loading, Auth/session, persistence or hosting based on this local sample.
- Production remained unchanged; no Streamlit reboot occurred.
- No provider inference/API call, Send, Request/Message/Round, production DB/Auth/RLS operation, Cloudflare Worker/account/billing/traffic mutation, secret/permission change, or paid operation occurred.
- The separate Cloudflare account-wide zero-cost/plan evidence remains PARTIAL_UNVERIFIED; this diagnostic does not change that status.
- Latest Issue #79 record: #8285634823.