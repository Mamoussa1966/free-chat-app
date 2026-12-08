# 2026-12-08 — Gemini Free Tier cascade restored

Production merge: `eb31d1f462f76cad9dfc1f4c4ec6845d521be244` (PR #196).

The temporary one-model first-smoke pin is removed. Production dispatch now derives eligible candidates from the unchanged owner `GEMINI_FREE_MODELS` Secret, normalizes legacy IDs to current Free Tier targets, deduplicates candidates in Secret order, and excludes unknown/non-Free IDs. The active targets are `gemini-3.8-flash`, `gemini-3.6-flash`, `gemini-3.5-flash-lite`, `gemini-3.1-flash-lite`, and `gemini-3-flash-preview`.

Exact PR CI #48060975808 and feature Push CI #48060954644 passed. No provider API calls or Secrets changes occurred during CI. The owner-supplied first-smoke response was `GEMINI_OK` on `gemini-3.1-flash-lite`.

Hosted Streamlit runtime/preflight on the new Production SHA remains to be owner-attested. Cloudflare Workers AI remains hard-blocked pending independent account-level Free/$0 evidence.
