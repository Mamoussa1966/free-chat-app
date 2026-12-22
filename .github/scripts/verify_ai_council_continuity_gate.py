#!/usr/bin/env python3
"""Validate the mandatory AI Council continuity record in production-bound PRs."""

from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path
from typing import Any

MARKER = "<!-- AI_COUNCIL_CONTINUITY_GATE:v1 -->"
TARGET_BASE = "gitops-v0.4-final"
PINNED_BASELINE_COMMIT = "0d636f59ba8a79bbe011a4d68d4ba733fda3c646"
PINNED_BASELINE_BLOB = "0c2958a4c6886a5a169c68c131cd087067b50284"
SHA_RE = re.compile(r"^[0-9a-f]{40}$")
FIELD_LABELS = (
    "Acceptance Baseline commit SHA",
    "Acceptance Baseline blob SHA",
    "Latest Issue #79 comment ID",
    "Latest Issue #79 comment URL",
    "Production `gitops-v0.4-final` HEAD inspected directly",
    "Current open PRs, relevant reviews/threads and exact-head CI inspected",
    "Latest relevant Runtime Identity and Cloudflare evidence reviewed",
    "Closed/unmerged/superseded experiments reviewed for duplicate work",
    "$0, Auth/session/recovery, RLS, persisted conversation and Message→Request→Round invariants reviewed",
    "Exact PR head SHA (must equal the head SHA tested by this PR's CI)",
    "Post-merge production HEAD and live Runtime Identity verification",
)


def _field(body: str, label: str) -> str | None:
    pattern = re.compile(r"(?m)^- " + re.escape(label) + r":\s*(.*?)\s*$")
    matches = pattern.findall(body)
    if len(matches) != 1:
        return None
    return matches[0].strip().strip("`").strip()


def validate_event(event: dict[str, Any]) -> list[str]:
    """Return blocking errors. Non-production PRs and non-PR events are not gated."""
    pull_request = event.get("pull_request")
    if not isinstance(pull_request, dict):
        return []
    base = pull_request.get("base") or {}
    if base.get("ref") != TARGET_BASE:
        return []

    errors: list[str] = []
    body = pull_request.get("body") or ""
    if MARKER not in body:
        errors.append(f"Missing required marker: {MARKER}")

    values = {label: _field(body, label) for label in FIELD_LABELS}
    for label, value in values.items():
        if not value:
            errors.append(f"Missing or duplicated required field: {label}")

    if errors:
        return errors

    if values["Acceptance Baseline commit SHA"] != PINNED_BASELINE_COMMIT:
        errors.append("Acceptance Baseline commit SHA does not match the owner-pinned baseline.")
    if values["Acceptance Baseline blob SHA"] != PINNED_BASELINE_BLOB:
        errors.append("Acceptance Baseline blob SHA does not match the owner-pinned baseline.")

    recorded_production_head = (values["Production `gitops-v0.4-final` HEAD inspected directly"] or "").lower()
    event_base_sha = (base.get("sha") or "").lower()
    if not SHA_RE.fullmatch(event_base_sha):
        errors.append("GitHub event did not provide a valid pull_request.base.sha.")
    elif recorded_production_head != event_base_sha:
        errors.append("Recorded Production HEAD does not match the current PR base SHA in the GitHub event.")

    for label in ("Acceptance Baseline commit SHA", "Acceptance Baseline blob SHA",
                  "Production `gitops-v0.4-final` HEAD inspected directly",
                  "Exact PR head SHA (must equal the head SHA tested by this PR's CI)"):
        if not SHA_RE.fullmatch(values[label] or ""):
            errors.append(f"Invalid 40-character lowercase SHA in field: {label}")

    comment_id = values["Latest Issue #79 comment ID"] or ""
    comment_url = values["Latest Issue #79 comment URL"] or ""
    if not re.fullmatch(r"[0-9]+", comment_id):
        errors.append("Latest Issue #79 comment ID must be numeric.")
    if f"#issuecomment-{comment_id}" not in comment_url or not comment_url.startswith(
        "https://github.com/Mamoussa1966/free-chat-app/issues/79"
    ):
        errors.append("Latest Issue #79 comment URL must point to the recorded comment ID.")

    for label in (
        "Current open PRs, relevant reviews/threads and exact-head CI inspected",
        "Latest relevant Runtime Identity and Cloudflare evidence reviewed",
        "Closed/unmerged/superseded experiments reviewed for duplicate work",
        "$0, Auth/session/recovery, RLS, persisted conversation and Message→Request→Round invariants reviewed",
    ):
        if values[label] != "YES":
            errors.append(f"Field must be YES after actual inspection: {label}")

    if values["Post-merge production HEAD and live Runtime Identity verification"] != "REQUIRED":
        errors.append("Post-merge production/live Runtime Identity verification must be REQUIRED.")

    actual_head = ((pull_request.get("head") or {}).get("sha") or "").lower()
    recorded_head = (values["Exact PR head SHA (must equal the head SHA tested by this PR's CI)"] or "").lower()
    if not SHA_RE.fullmatch(actual_head):
        errors.append("GitHub event did not provide a valid pull_request.head.sha.")
    elif recorded_head != actual_head:
        errors.append("Recorded PR head SHA does not match the actual GitHub pull_request.head.sha.")

    return errors


def main() -> int:
    event_path = os.environ.get("GITHUB_EVENT_PATH")
    if not event_path:
        print("CONTINUITY_GATE=FAIL: GITHUB_EVENT_PATH is not set.", file=sys.stderr)
        return 2
    try:
        event = json.loads(Path(event_path).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"CONTINUITY_GATE=FAIL: cannot read GitHub event payload ({type(exc).__name__}).",
              file=sys.stderr)
        return 2

    errors = validate_event(event)
    if errors:
        for error in errors:
            print(f"CONTINUITY_GATE_ERROR={error}", file=sys.stderr)
        print("CONTINUITY_GATE=FAIL", file=sys.stderr)
        return 1

    print("CONTINUITY_GATE=PASS")
    print("CONTINUITY_GATE_SCOPE=production-bound-pull-request")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
