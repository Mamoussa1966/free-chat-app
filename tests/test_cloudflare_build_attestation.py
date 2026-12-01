from __future__ import annotations

from cloudflare_build_attestation import summarize_active_version_builds


EXPECTED_COMMIT = "a" * 40
EXPECTED_BRANCH = "gitops-v0.4-final"
VERSION_A = "11111111-1111-4111-8111-111111111111"
VERSION_B = "22222222-2222-4222-8222-222222222222"


def _build(commit: str = EXPECTED_COMMIT, branch: str = EXPECTED_BRANCH, outcome: str = "success") -> dict:
    return {
        "build_outcome": outcome,
        "build_trigger_metadata": {
            "branch": branch,
            "commit_hash": commit,
        },
    }


def test_every_active_version_must_match_exact_production_source() -> None:
    result = summarize_active_version_builds(
        [
            {"version_id": VERSION_A, "percentage": 70},
            {"version_id": VERSION_B, "percentage": 30},
        ],
        {
            VERSION_A: _build(),
            VERSION_B: _build(),
        },
        expected_commit=EXPECTED_COMMIT,
        expected_branch=EXPECTED_BRANCH,
    )

    assert result["status"] == "PASS"
    assert result["active_version_count"] == 2
    assert result["mapped_version_count"] == 2
    assert result["successful_build_count"] == 2
    assert result["production_branch_match_count"] == 2
    assert result["production_commit_match_count"] == 2
    assert [row["traffic_percentage"] for row in result["serving_versions"]] == [70, 30]
    assert all("version_id" not in row for row in result["serving_versions"])


def test_source_commit_mismatch_is_not_a_pass() -> None:
    result = summarize_active_version_builds(
        [{"version_id": VERSION_A, "percentage": 100}],
        {VERSION_A: _build(commit="b" * 40)},
        expected_commit=EXPECTED_COMMIT,
        expected_branch=EXPECTED_BRANCH,
    )

    assert result["status"] == "MISMATCH"
    assert "SOURCE_COMMIT_MISMATCH" in result["mismatch_reasons"]
    assert result["production_commit_match_count"] == 0


def test_non_production_branch_is_not_a_pass() -> None:
    result = summarize_active_version_builds(
        [{"version_id": VERSION_A, "percentage": 100}],
        {VERSION_A: _build(branch="main")},
        expected_commit=EXPECTED_COMMIT,
        expected_branch=EXPECTED_BRANCH,
    )

    assert result["status"] == "MISMATCH"
    assert "SOURCE_BRANCH_MISMATCH" in result["mismatch_reasons"]


def test_missing_build_record_remains_unverified() -> None:
    result = summarize_active_version_builds(
        [{"version_id": VERSION_A, "percentage": 100}],
        {},
        expected_commit=EXPECTED_COMMIT,
        expected_branch=EXPECTED_BRANCH,
    )

    assert result["status"] == "UNVERIFIED_INCOMPLETE_MAPPING"
    assert result["mapped_version_count"] == 0
    assert result["serving_versions"][0]["mapping_status"] == "UNVERIFIED_BUILD_RECORD_MISSING"


def test_missing_metadata_never_becomes_zero_or_pass() -> None:
    result = summarize_active_version_builds(
        [{"version_id": VERSION_A, "percentage": 100}],
        {VERSION_A: {"build_outcome": "success", "build_trigger_metadata": {}}},
        expected_commit=EXPECTED_COMMIT,
        expected_branch=EXPECTED_BRANCH,
    )

    assert result["status"] == "UNVERIFIED_INCOMPLETE_MAPPING"
    assert result["serving_versions"][0]["source_commit_sha"] == "not_returned"


def test_invalid_expected_commit_fails_closed() -> None:
    result = summarize_active_version_builds(
        [{"version_id": VERSION_A, "percentage": 100}],
        {VERSION_A: _build()},
        expected_commit="not-a-sha",
        expected_branch=EXPECTED_BRANCH,
    )

    assert result["status"] == "UNVERIFIED_EXPECTED_PRODUCTION_IDENTITY"
    assert result["mapped_version_count"] == 0


def test_non_success_build_is_mismatch() -> None:
    result = summarize_active_version_builds(
        [{"version_id": VERSION_A, "percentage": 100}],
        {VERSION_A: _build(outcome="fail")},
        expected_commit=EXPECTED_COMMIT,
        expected_branch=EXPECTED_BRANCH,
    )

    assert result["status"] == "MISMATCH"
    assert "BUILD_OUTCOME_NOT_SUCCESS" in result["mismatch_reasons"]


def test_empty_active_versions_are_unverified_not_zero_traffic() -> None:
    result = summarize_active_version_builds(
        [],
        {},
        expected_commit=EXPECTED_COMMIT,
        expected_branch=EXPECTED_BRANCH,
    )

    assert result["status"] == "UNVERIFIED_NO_ACTIVE_VERSIONS"
    assert result["active_version_count"] == 0


def test_version_id_is_not_persisted_in_output() -> None:
    result = summarize_active_version_builds(
        [{"version_id": VERSION_A, "percentage": 100}],
        {VERSION_A: _build()},
        expected_commit=EXPECTED_COMMIT,
        expected_branch=EXPECTED_BRANCH,
    )

    assert VERSION_A not in repr(result)


def test_missing_traffic_percentage_prevents_pass() -> None:
    result = summarize_active_version_builds(
        [{"version_id": VERSION_A}],
        {VERSION_A: _build()},
        expected_commit=EXPECTED_COMMIT,
        expected_branch=EXPECTED_BRANCH,
    )

    assert result["status"] == "UNVERIFIED_INCOMPLETE_MAPPING"
    assert result["traffic_percentage_total"] == "not_returned"


def test_traffic_percentages_must_sum_to_one_hundred() -> None:
    result = summarize_active_version_builds(
        [
            {"version_id": VERSION_A, "percentage": 70},
            {"version_id": VERSION_B, "percentage": 20},
        ],
        {
            VERSION_A: _build(),
            VERSION_B: _build(),
        },
        expected_commit=EXPECTED_COMMIT,
        expected_branch=EXPECTED_BRANCH,
    )

    assert result["status"] == "UNVERIFIED_INCOMPLETE_MAPPING"
    assert result["traffic_percentage_total"] == 90.0
    assert "TRAFFIC_PERCENTAGE_TOTAL_NOT_100" in result["mismatch_reasons"]


def test_more_than_twenty_active_versions_never_truncate_into_pass() -> None:
    active = [
        {"version_id": f"33333333-3333-4333-8333-{i:012d}", "percentage": 5}
        for i in range(21)
    ]
    result = summarize_active_version_builds(
        active,
        {},
        expected_commit=EXPECTED_COMMIT,
        expected_branch=EXPECTED_BRANCH,
    )

    assert result["status"] == "UNVERIFIED_VERSION_LIMIT_EXCEEDED"
    assert result["active_version_count"] == 21
    assert result["mapped_version_count"] == 0


def test_duplicate_active_version_id_never_passes() -> None:
    result = summarize_active_version_builds(
        [
            {"version_id": VERSION_A, "percentage": 50},
            {"version_id": VERSION_A, "percentage": 50},
        ],
        {VERSION_A: _build()},
        expected_commit=EXPECTED_COMMIT,
        expected_branch=EXPECTED_BRANCH,
    )

    assert result["status"] == "UNVERIFIED_INCOMPLETE_MAPPING"
    assert result["mapped_version_count"] == 1
    assert result["serving_versions"][1]["mapping_status"] == "UNVERIFIED_DUPLICATE_VERSION_ID"
