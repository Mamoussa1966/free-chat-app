# AI Council — 2026-12-17 Production prompt-isolation and Chairman correction

## Exact root cause
The production provider prompt builder appended Bridge control-plane instructions to ordinary prompts. For seats other than DeepSeek and Gemini it explicitly required `NO_TEST_ACTION`. This matches the irrelevant Cloudflare response in live Request `f2ffa09d652c4ec08bad39e873e3b53f`, despite an HTTP 200 response.

## Code changes merged
- PR #330 → `0a991d18683fa4f0e5a4ea06fbcbf4ff88c3724e`: Chairman receives a fresh bounded 45-second deadline and per-call timeout, preserving one approved Groq call, strict schema, no retries and no fallback. SUCCESS telemetry is preserved.
- PR #332 → `221067a7fc187b1d9a859dc307a56ed10b67f0f0`: Bridge protocol instructions now activate only on explicit Bridge-test markers. Normal Gemini, Cloudflare and Groq prompts are free of Bridge directives. Explicit Bridge test behavior remains.
- PR #331 was superseded and closed unmerged; no code from it entered Production.

## Verification
- PR #330: all six recorded acceptance workflows passed before merge.
- PR #332: pull_request and push AI Council CI passed, including regression, release packaging and checksum verification.
- Regression tests cover ordinary prompts for Gemini/Cloudflare/Groq, non-activation by generic bridge discussion, and explicit Bridge protocol preservation.
- Recent relevant merged PRs #317–#329 were reviewed for interactions: Groq Free eligibility, Cloudflare eligibility/empty-response handling, diagnostics, context handoff receipts, Gemini shared-context restoration, and Chairman schema. The shared prompt boundary was the decisive root defect.

## Current status
Production branch `gitops-v0.4-final` is at `221067a7fc187b1d9a859dc307a56ed10b67f0f0`. Post-merge AI Council CI completed successfully. Owner's supplied Runtime Identity block is for pre-merge SHA `e6a30eaf3a0ed37a4412c529d0cf85347dfe9e52`; it cannot prove the new commit is live. A fresh post-merge Runtime Identity and one normal live request remain necessary before claiming hosted-runtime acceptance.

Strict $0 is unchanged. No secrets, billing, permissions, provider settings, Cloudflare account/routing, or Supabase production data were changed. No paid APIs or fallback routes were used. G9 remains CLOSED and PUBLIC BETA — GO remains unchanged.
