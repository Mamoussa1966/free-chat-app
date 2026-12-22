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


_CLOUDFLARE_BUILDS_CHECK_NAME = "Workers Builds: ai-council-cloudflare-canary"
_CLOUDFLARE_BUILDS_APP_SLUG = "cloudflare-workers-and-pages"
_CLOUDFLARE_BUILDS_APP_OWNER = "cloudflare"


def summarize_active_versions_from_cloudflare_check_runs(
    active_versions: Any,
    check_runs: Any,
    *,
    expected_commit: str,
    expected_branch: str,
    expected_worker: str,
    expected_account_id: str,
) -> dict[str, Any]:
    """Bind active deployment versions to successful Cloudflare checks on exact source.

    The accepted check must have the Cloudflare Workers & Pages GitHub App identity,
    exact check name and head SHA, completed/success conclusion, exact Worker name,
    matching external Build ID, and a Version ID in its output summary. The result
    is privacy-allowlisted; raw check output, Build IDs and Version IDs are omitted.
    """
    versions = active_versions if isinstance(active_versions, list) else []
    base_result = {
        "active_version_count": len(versions),
        "mapped_version_count": 0,
        "cloudflare_build_check_count": 0,
        "production_branch_match_count": 0,
        "production_commit_match_count": 0,
        "traffic_percentage_total": "not_returned",
        "serving_versions": [],
    }

    if len(versions) > 20:
        return {"status": "UNVERIFIED_VERSION_LIMIT_EXCEEDED", **base_result}
    if not versions:
        return {"status": "UNVERIFIED_NO_ACTIVE_VERSIONS", **base_result}
    if any(not isinstance(item, dict) for item in versions):
        return {"status": "UNVERIFIED_INVALID_ACTIVE_VERSION_RECORD", **base_result}

    expected_sha = str(expected_commit or "").strip().lower()
    expected_ref = str(expected_branch or "").strip()
    expected_worker_name = str(expected_worker or "").strip()
    expected_account = str(expected_account_id or "").strip().lower()
    if (
        not _SHA_RE.fullmatch(expected_sha)
        or expected_ref != "gitops-v0.4-final"
        or expected_worker_name != "ai-council-cloudflare-canary"
        or not re.fullmatch(r"[0-9a-f]{32}", expected_account)
    ):
        return {"status": "UNVERIFIED_EXPECTED_PRODUCTION_IDENTITY", **base_result}

    check_list = check_runs if isinstance(check_runs, list) else []
    attested_version_ids: set[str] = set()
    accepted_checks = 0

    for check in check_list:
        if not isinstance(check, dict):
            continue
        if check.get("name") != _CLOUDFLARE_BUILDS_CHECK_NAME:
            continue
        if str(check.get("head_sha") or "").strip().lower() != expected_sha:
            continue
        if check.get("status") != "completed" or check.get("conclusion") != "success":
            continue

        app = check.get("app")
        if not isinstance(app, dict) or app.get("slug") != _CLOUDFLARE_BUILDS_APP_SLUG:
            continue
        owner = app.get("owner")
        if not isinstance(owner, dict) or owner.get("login") != _CLOUDFLARE_BUILDS_APP_OWNER:
            continue

        output = check.get("output")
        summary = output.get("summary") if isinstance(output, dict) else None
        if not isinstance(summary, str) or not summary or len(summary) > 8192:
            continue

        account_pattern = r"([0-9a-fA-F]{32})"
        worker_pattern = re.escape(expected_worker_name)
        script_match = re.search(
            r"(?m)^Script:\s+\[" + worker_pattern + r"\]\(https://dash\.cloudflare\.com/"
            + account_pattern + r"/workers/services/view/" + worker_pattern + r"/production/?\)",
            summary,
            re.IGNORECASE,
        )
        build_match = re.search(
            r"(?m)^Build ID:\s+\[([0-9a-fA-F-]{36})\]\(https://dash\.cloudflare\.com/"
            + account_pattern + r"/workers/services/view/" + worker_pattern
            + r"/production/builds/([0-9a-fA-F-]{36})/?\)",
            summary,
            re.IGNORECASE,
        )
        version_match = re.search(
            r"(?m)^Version ID:\s*([0-9a-fA-F-]{36})\s*$",
            summary,
            re.IGNORECASE,
        )
        build_id = build_match.group(1).lower() if build_match else ""
        build_account_id = build_match.group(2).lower() if build_match else ""
        build_url_id = build_match.group(3).lower() if build_match else ""
        script_account_id = script_match.group(1).lower() if script_match else ""
        version_id = version_match.group(1).lower() if version_match else ""
        external_id = str(check.get("external_id") or "").strip().lower()
        if not script_match or not build_match or not _UUID_RE.fullmatch(build_id):
            continue
        if (
            build_account_id != expected_account
            or script_account_id != expected_account
            or build_url_id != build_id
            or not _UUID_RE.fullmatch(version_id)
            or external_id != build_id
        ):
            continue

        accepted_checks += 1
        attested_version_ids.add(version_id)

    if accepted_checks == 0:
        return {
            "status": "UNVERIFIED_NO_SUCCESSFUL_CLOUDFLARE_BUILD_CHECK",
            **base_result,
        }

    total_traffic = 0.0
    traffic_complete = True
    incomplete = False
    mismatch = False
    seen_ids: set[str] = set()
    serving_rows: list[dict[str, Any]] = []

    for version in versions:
        version_id = str(version.get("version_id") or "").strip().lower()
        percentage = version.get("percentage")
        percentage_number: float | None = None
        if isinstance(percentage, (int, float)) and not isinstance(percentage, bool):
            try:
                candidate_percentage = float(percentage)
                if math.isfinite(candidate_percentage) and 0 <= candidate_percentage <= 100:
                    percentage_number = candidate_percentage
            except (OverflowError, TypeError, ValueError):
                percentage_number = None
        valid_percentage = percentage_number is not None
        if valid_percentage:
            safe_percentage: int | float | str = percentage
            total_traffic += percentage_number
        else:
            safe_percentage = "not_returned"
            traffic_complete = False
            incomplete = True

        if not _UUID_RE.fullmatch(version_id) or version_id in seen_ids:
            incomplete = True
            serving_rows.append({
                "traffic_percentage": safe_percentage,
                "mapping_status": "UNVERIFIED_INVALID_OR_DUPLICATE_VERSION_ID",
                "build_outcome": "not_returned",
                "source_branch": "not_returned",
                "source_commit_sha": "not_returned",
            })
            continue
        seen_ids.add(version_id)

        if version_id not in attested_version_ids:
            mismatch = True
            serving_rows.append({
                "traffic_percentage": safe_percentage,
                "mapping_status": "MISMATCH_NOT_BUILT_FROM_CURRENT_PRODUCTION_SHA",
                "build_outcome": "not_returned",
                "source_branch": "not_returned",
                "source_commit_sha": "not_returned",
            })
        else:
            serving_rows.append({
                "traffic_percentage": safe_percentage,
                "mapping_status": "PASS",
                "build_outcome": "success",
                "production_branch_context": expected_ref,
                "source_commit_sha": expected_sha,
            })

    if not traffic_complete or not math.isclose(
        total_traffic, 100.0, rel_tol=0.0, abs_tol=0.01
    ):
        incomplete = True

    mapped = sum(1 for row in serving_rows if row["mapping_status"] == "PASS")
    result = {
        "active_version_count": len(versions),
        "mapped_version_count": mapped,
        "cloudflare_build_check_count": accepted_checks,
        "production_branch_match_count": mapped,
        "production_commit_match_count": mapped,
        "traffic_percentage_total": round(total_traffic, 4) if traffic_complete else "not_returned",
        "mismatch_reasons": (
            ["ACTIVE_VERSION_NOT_IN_EXACT_SHA_CLOUDFLARE_BUILD_CHECK"] if mismatch else []
        ),
        "serving_versions": serving_rows,
    }
    if incomplete:
        status = "UNVERIFIED_INCOMPLETE_ACTIVE_DEPLOYMENT"
    elif mismatch:
        status = "MISMATCH_ACTIVE_VERSION_NOT_BUILT_FROM_CURRENT_PRODUCTION_SHA"
    else:
        status = "PASS"
    return {"status": status, **result}
