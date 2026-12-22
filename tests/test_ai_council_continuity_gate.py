from __future__ import annotations

import importlib.util
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / ".github" / "scripts" / "verify_ai_council_continuity_gate.py"
SPEC = importlib.util.spec_from_file_location("verify_ai_council_continuity_gate", SCRIPT)
assert SPEC and SPEC.loader
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


def valid_event():
    baseline = "0d636f59ba8a79bbe011a4d68d4ba733fda3c646"
    blob = "0c2958a4c6886a5a169c68c131cd087067b50284"
    production = "d7143b6a3e94562fad66d3d5438d3e30011d4b39"
    pr_head = "9fb3cc1c424c2837dd121a42fb2984f3b3c01c9a"
    body = f"""<!-- AI_COUNCIL_CONTINUITY_GATE:v1 -->
- Acceptance Baseline commit SHA: `{baseline}`
- Acceptance Baseline blob SHA: `{blob}`
- Latest Issue #79 comment ID: `7960722509`
- Latest Issue #79 comment URL: `https://github.com/Mamoussa1966/free-chat-app/issues/79#issuecomment-7960722509`
- Production `gitops-v0.4-final` HEAD inspected directly: `{production}`
- Current open PRs, relevant reviews/threads and exact-head CI inspected: `YES`
- Latest relevant Runtime Identity and Cloudflare evidence reviewed: `YES`
- Closed/unmerged/superseded experiments reviewed for duplicate work: `YES`
- $0, Auth/session/recovery, RLS, persisted conversation and Message→Request→Round invariants reviewed: `YES`
- Exact PR head SHA (must equal the head SHA tested by this PR's CI): `{pr_head}`
- Post-merge production HEAD and live Runtime Identity verification: `REQUIRED`
"""
    return {
        "pull_request": {
            "body": body,
            "base": {"ref": "gitops-v0.4-final", "sha": production},
            "head": {"sha": pr_head},
        }
    }


def test_complete_matching_preflight_passes():
    assert MODULE.validate_event(valid_event()) == []


def test_missing_preflight_fields_fail_closed():
    event = valid_event()
    event["pull_request"]["body"] = "<!-- AI_COUNCIL_CONTINUITY_GATE:v1 -->"
    errors = MODULE.validate_event(event)
    assert errors
    assert any("Missing or duplicated required field" in error for error in errors)


def test_mismatched_pr_head_fails_closed():
    event = valid_event()
    event["pull_request"]["head"]["sha"] = "a" * 40
    errors = MODULE.validate_event(event)
    assert any("does not match" in error for error in errors)


def test_wrong_pinned_baseline_fails_closed():
    event = valid_event()
    event["pull_request"]["body"] = event["pull_request"]["body"].replace(
        "0d636f59ba8a79bbe011a4d68d4ba733fda3c646", "1" * 40
    )
    errors = MODULE.validate_event(event)
    assert any("owner-pinned baseline" in error for error in errors)


def test_recorded_production_head_must_match_event_base_sha():
    event = valid_event()
    event["pull_request"]["base"]["sha"] = "a" * 40
    errors = MODULE.validate_event(event)
    assert any("current PR base SHA" in error for error in errors)


def test_non_production_pr_is_not_in_this_gate_scope():
    event = valid_event()
    event["pull_request"]["base"]["ref"] = "feature/other"
    assert MODULE.validate_event(event) == []


def test_non_pr_event_is_not_in_this_gate_scope():
    assert MODULE.validate_event({"push": {"ref": "refs/heads/main"}}) == []
