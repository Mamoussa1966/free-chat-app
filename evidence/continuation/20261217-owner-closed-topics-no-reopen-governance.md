# AI Council — Owner directive: closed topics must not be reopened

**Recorded:** 2026-12-17  
**Repository:** `Mamoussa1966/free-chat-app`  
**Evidence branch:** `evidence/acceptance/20261216-pr314-runtime-dom-closure`  
**Production branch / HEAD verified at recording:** `gitops-v0.4-final` / `17af0bf29b70543fd2424293fda1513eb648d7cc`  
**Latest Issue #79 comment before this record:** #7791720977

## Owner directive

The owner explicitly instructed that no topic previously marked CLOSED, PASS, COMPLETED, ACCEPTED, or otherwise closed by an authoritative project record may be reopened, re-presented as pending, or used as a new action item merely because an older note, historical snapshot, assistant memory, or stale automation prompt still contains an earlier unresolved description.

The assistant must not ask the owner to repeat completed checks, share already-supplied evidence, redo successful tests, revisit accepted decisions, or repeat setup steps for the same closed scope.

## Gemini-specific superseding disposition

The owner expressly said not to reopen the Gemini subject again and pointed out that its outcomes were already recorded. For follow-up and reporting purposes, Gemini is therefore recorded as:

`CLOSED_BY_OWNER_DIRECTIVE — DO_NOT_REOPEN_OR_SURFACE_AS_PENDING`.

This is a governing owner instruction about future discussion and task selection. Earlier Gemini snapshots, including any older `BLOCKED`, `NOT_RUN`, or pending wording, are retained only as historical audit context; they must not be promoted into a current blocker, request, test, setup step, or roadmap item. Do not propose Google AI Studio checks, key rotation, Streamlit secret changes, preflight, inference, model selection, or any other Gemini follow-up unless the owner explicitly asks to reopen Gemini.

## Reopening control for all closed topics

A closed topic may be reconsidered only when one of the following happens:

1. The owner explicitly requests that exact topic be reopened; or
2. New, authoritative, scope-matching evidence identifies a concrete regression against the previously accepted result.

Even in the second case, the assistant must first report the exact prior closure and the new contradictory evidence, preserve the old closure record, and wait for the owner's explicit direction before changing the recorded disposition or creating implementation/test work. A new Production SHA by itself, stale history, an unrelated failure, incomplete evidence, a changed timestamp, or an old `NOT_RUN`/`BLOCKED` field is not a reopening reason.

## Required behavior before recommending work

- Read the Continuity Protocol, Current State, Baseline, and newest actual Issue #79 comment in the required order.
- Consult the closed-topic registry and owner-action ledger before every recommendation or question.
- Treat the newest explicit owner closure as controlling over older historical wording in the same scope.
- Keep historical evidence intact and append superseding status; do not rewrite history to make an earlier record appear never to have existed.
- Report only current material deltas. Never list a closed topic as a blocker, pending item, next step, or user action.
- If no authorized reopening condition exists, do not mention that closed topic in routine progress reports.

## Automation updates

The existing read-only daily progress task and weekly roadmap task were updated successfully to include the same closure override while retaining their existing schedules, timezones, enabled states and report-only boundaries:

- Daily: `AI Council Daily Progress`, ID `6b13ea528fa081918aa532e69c381463`.
- Weekly: `AI Council Weekly Roadmap`, ID `6b233a6ff1a481918cc89eccec6dc5e8`.

## Honesty and assurance

This record establishes a mandatory project governance control and a memory aid. It does not claim that an AI assistant is mathematically incapable of making a future mistake. The assurance is procedural: future work must consult the authoritative closure registry and must not reopen a closed topic without the exact owner authorization or evidence-and-owner-direction sequence defined above.

## Change boundary

This is evidence/documentation-only. It does not modify Production source, deployment, Android APKs, workflows, provider configuration, Gemini credentials, Cloudflare, secrets, permissions, billing, databases, Auth/RLS, DNS/TLS, or user data. No provider call, paid operation, test rerun, or workflow dispatch was performed.
