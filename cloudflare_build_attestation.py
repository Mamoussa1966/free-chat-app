from __future__ import annotations

"""Pure, fail-closed mapping of live Cloudflare Worker versions to source commits."""

import math
import re
from typing import Any

_UUID_RE = re.compile(
    r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$",
    re.IGNORECASE,
)
_SHA_RE = re.compile(r"^[0-9a-f]{40}$", re.IGNORECASE)
_ALLOWED_BUILD_OUTCOMES = {"success", "fail", "skipped", "cancelled", "terminated"}


def summarize_active_version_builds(
    active_versions: Any,
    build_records: Any,
    *,
    expected_commit: str,
    expected_branch: str,
) -> dict[str, Any]:
    """Compare each active serving version with the exact current Production source.

    The response is deliberately allowlisted. Version IDs and raw API objects are
    never emitted. A PASS requires a successful build, a 40-character commit SHA,
    and an exact branch + commit match for every active serving version.
    """
    versions = [
        item for item in active_versions
        if isinstance(item, dict)
    ] if isinstance(active_versions, list) else []

    if len(versions) > 20:
        return {
            "status": "UNVERIFIED_VERSION_LIMIT_EXCEEDED",
            "active_version_count": len(versions),
            "mapped_version_count": 0,
            "successful_build_count": 0,
            "production_branch_match_count": 0,
            "production_commit_match_count": 0,
            "serving_versions": [],
        }

    if not versions:
        return {
            "status": "UNVERIFIED_NO_ACTIVE_VERSIONS",
            "active_version_count": 0,
            "mapped_version_count": 0,
            "successful_build_count": 0,
            "production_branch_match_count": 0,
            "production_commit_match_count": 0,
            "serving_versions": [],
        }

    expected_sha = str(expected_commit or "").strip().lower()
    expected_ref = str(expected_branch or "").strip()
    if not _SHA_RE.fullmatch(expected_sha) or not expected_ref:
        return {
            "status": "UNVERIFIED_EXPECTED_PRODUCTION_IDENTITY",
            "active_version_count": len(versions),
            "mapped_version_count": 0,
            "successful_build_count": 0,
            "production_branch_match_count": 0,
            "production_commit_match_count": 0,
            "serving_versions": [],
        }

    records = build_records if isinstance(build_records, dict) else {}
    normalized_records = {
        str(key).strip().lower(): value
        for key, value in records.items()
        if isinstance(key, str)
    }

    mapped_count = 0
    successful_count = 0
    branch_match_count = 0
    commit_match_count = 0
    incomplete = False
    mismatch_reasons: set[str] = set()
    serving_rows: list[dict[str, Any]] = []
    traffic_total = 0.0
    traffic_values_complete = True
    seen_version_ids: set[str] = set()

    for version in versions:
        version_id = str(version.get("version_id") or "").strip().lower()
        percentage = version.get("percentage")
        safe_percentage = (
            percentage
            if isinstance(percentage, (int, float))
            and not isinstance(percentage, bool)
            and 0 <= percentage <= 100
            else "not_returned"
        )

        if safe_percentage == "not_returned":
            incomplete = True
            traffic_values_complete = False
        else:
            traffic_total += float(safe_percentage)

        if not _UUID_RE.fullmatch(version_id):
            incomplete = True
            serving_rows.append({
                "traffic_percentage": safe_percentage,
                "build_outcome": "not_returned",
                "source_branch": "not_returned",
                "source_commit_sha": "not_returned",
                "mapping_status": "UNVERIFIED_INVALID_VERSION_ID",
            })
            continue

        if version_id in seen_version_ids:
            incomplete = True
            serving_rows.append({
                "traffic_percentage": safe_percentage,
                "build_outcome": "not_returned",
                "source_branch": "not_returned",
                "source_commit_sha": "not_returned",
                "mapping_status": "UNVERIFIED_DUPLICATE_VERSION_ID",
            })
            continue
        seen_version_ids.add(version_id)

        record = normalized_records.get(version_id)
        if not isinstance(record, dict):
            incomplete = True
            serving_rows.append({
                "traffic_percentage": safe_percentage,
                "build_outcome": "not_returned",
                "source_branch": "not_returned",
                "source_commit_sha": "not_returned",
                "mapping_status": "UNVERIFIED_BUILD_RECORD_MISSING",
            })
            continue

        mapped_count += 1
        metadata = record.get("build_trigger_metadata")
        metadata = metadata if isinstance(metadata, dict) else {}

        outcome = str(record.get("build_outcome") or "").strip().lower()
        branch = str(metadata.get("branch") or record.get("branch") or "").strip()
        commit = str(
            metadata.get("commit_hash")
            or record.get("commit_hash")
            or ""
        ).strip().lower()

        safe_outcome = outcome if outcome in _ALLOWED_BUILD_OUTCOMES else "not_returned"
        safe_branch = branch[:80] if branch else "not_returned"
        safe_commit = commit if _SHA_RE.fullmatch(commit) else "not_returned"

        row_status = "PASS"
        if safe_outcome == "not_returned" or safe_branch == "not_returned" or safe_commit == "not_returned":
            incomplete = True
            row_status = "UNVERIFIED_INCOMPLETE_BUILD_METADATA"
        else:
            if safe_outcome == "success":
                successful_count += 1
            else:
                mismatch_reasons.add("BUILD_OUTCOME_NOT_SUCCESS")
                row_status = "MISMATCH_BUILD_OUTCOME"

            if safe_branch == expected_ref:
                branch_match_count += 1
            else:
                mismatch_reasons.add("SOURCE_BRANCH_MISMATCH")
                row_status = "MISMATCH_SOURCE_BRANCH"

            if safe_commit == expected_sha:
                commit_match_count += 1
            else:
                mismatch_reasons.add("SOURCE_COMMIT_MISMATCH")
                row_status = "MISMATCH_SOURCE_COMMIT"

        serving_rows.append({
            "traffic_percentage": safe_percentage,
            "build_outcome": safe_outcome,
            "source_branch": safe_branch,
            "source_commit_sha": safe_commit,
            "mapping_status": row_status,
        })

    if not traffic_values_complete or not math.isclose(traffic_total, 100.0, rel_tol=0.0, abs_tol=0.01):
        incomplete = True
        mismatch_reasons.add("TRAFFIC_PERCENTAGE_TOTAL_NOT_100")

    if incomplete:
        status = "UNVERIFIED_INCOMPLETE_MAPPING"
    elif mismatch_reasons:
        status = "MISMATCH"
    elif (
        mapped_count == len(versions)
        and successful_count == len(versions)
        and branch_match_count == len(versions)
        and commit_match_count == len(versions)
    ):
        status = "PASS"
    else:
        status = "UNVERIFIED_INCOMPLETE_MAPPING"

    return {
        "status": status,
        "active_version_count": len(versions),
        "mapped_version_count": mapped_count,
        "successful_build_count": successful_count,
        "production_branch_match_count": branch_match_count,
        "production_commit_match_count": commit_match_count,
        "traffic_percentage_total": round(traffic_total, 4) if traffic_values_complete else "not_returned",
        "mismatch_reasons": sorted(mismatch_reasons),
        "serving_versions": serving_rows,
    }
