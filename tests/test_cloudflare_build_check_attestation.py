from __future__ import annotations

from cloudflare_build_attestation import summarize_active_versions_from_cloudflare_check_runs

EXPECTED_COMMIT = "a" * 40
EXPECTED_BRANCH = "gitops-v0.4-final"
WORKER = "ai-council-cloudflare-canary"
VERSION_A = "11111111-1111-4111-8111-111111111111"
VERSION_B = "22222222-2222-4222-8222-222222222222"
ACCOUNT_ID = "1171975142d29fc55425b752629bb8bd"
BUILD_A = "33333333-3333-4333-8333-333333333333"
BUILD_B = "44444444-4444-4444-8444-444444444444"


def _check(
    version: str = VERSION_A,
    build: str = BUILD_A,
    *,
    head: str = EXPECTED_COMMIT,
    status: str = "completed",
    conclusion: str = "success",
    app_slug: str = "cloudflare-workers-and-pages",
    app_owner: str = "cloudflare",
    script: str = WORKER,
    account_id: str = ACCOUNT_ID,
    external_id: str | None = None,
) -> dict:
    return {
        "name": "Workers Builds: ai-council-cloudflare-canary",
        "head_sha": head,
        "status": status,
        "conclusion": conclusion,
        "external_id": external_id if external_id is not None else build,
        "app": {"slug": app_slug, "owner": {"login": app_owner}},
        "output": {
            "summary": (
                f"Build ID: [{build}](https://dash.cloudflare.com/{account_id}/workers/services/view/{script}/production/builds/{build})\n"
                f"Script: [{script}](https://dash.cloudflare.com/{account_id}/workers/services/view/{script}/production)\n"
                f"Version ID: {version}\n"
            )
        },
    }


def _map(active: list[dict], checks: list[dict], *, commit: str = EXPECTED_COMMIT, branch: str = EXPECTED_BRANCH) -> dict:
    return summarize_active_versions_from_cloudflare_check_runs(
        active,
        checks,
        expected_commit=commit,
        expected_branch=branch,
        expected_worker=WORKER,
        expected_account_id=ACCOUNT_ID,
    )


def test_exact_active_version_matches_successful_cloudflare_check_on_same_sha() -> None:
    result = _map([{"version_id": VERSION_A, "percentage": 100}], [_check()])
    assert result["status"] == "PASS"
    assert result["mapped_version_count"] == 1
    assert result["production_branch_match_count"] == 1
    assert result["production_commit_match_count"] == 1
    assert result["traffic_percentage_total"] == 100.0
    assert result["serving_versions"][0]["source_commit_sha"] == EXPECTED_COMMIT
    assert VERSION_A not in repr(result)
    assert BUILD_A not in repr(result)


def test_every_active_version_must_match_a_successful_exact_sha_check() -> None:
    result = _map(
        [
            {"version_id": VERSION_A, "percentage": 60},
            {"version_id": VERSION_B, "percentage": 40},
        ],
        [_check(VERSION_A, BUILD_A), _check(VERSION_B, BUILD_B)],
    )
    assert result["status"] == "PASS"
    assert result["mapped_version_count"] == 2
    assert result["traffic_percentage_total"] == 100.0


def test_unmatched_active_version_is_mismatch_not_pass() -> None:
    result = _map(
        [{"version_id": VERSION_B, "percentage": 100}],
        [_check(VERSION_A)],
    )
    assert result["status"] == "MISMATCH_ACTIVE_VERSION_NOT_BUILT_FROM_CURRENT_PRODUCTION_SHA"
    assert result["mismatch_reasons"] == ["ACTIVE_VERSION_NOT_IN_EXACT_SHA_CLOUDFLARE_BUILD_CHECK"]


def test_check_on_different_commit_is_rejected() -> None:
    result = _map([{"version_id": VERSION_A, "percentage": 100}], [_check(head="b" * 40)])
    assert result["status"] == "UNVERIFIED_NO_SUCCESSFUL_CLOUDFLARE_BUILD_CHECK"


def test_wrong_check_name_is_rejected() -> None:
    check = _check()
    check["name"] = "Some other check"
    result = _map([{"version_id": VERSION_A, "percentage": 100}], [check])
    assert result["status"] == "UNVERIFIED_NO_SUCCESSFUL_CLOUDFLARE_BUILD_CHECK"


def test_non_cloudflare_app_is_rejected() -> None:
    result = _map([{"version_id": VERSION_A, "percentage": 100}], [_check(app_slug="other-app")])
    assert result["status"] == "UNVERIFIED_NO_SUCCESSFUL_CLOUDFLARE_BUILD_CHECK"


def test_wrong_app_owner_is_rejected() -> None:
    result = _map([{"version_id": VERSION_A, "percentage": 100}], [_check(app_owner="another-owner")])
    assert result["status"] == "UNVERIFIED_NO_SUCCESSFUL_CLOUDFLARE_BUILD_CHECK"


def test_in_progress_or_failed_check_is_rejected() -> None:
    for check in (_check(status="in_progress", conclusion=""), _check(conclusion="failure")):
        result = _map([{"version_id": VERSION_A, "percentage": 100}], [check])
        assert result["status"] == "UNVERIFIED_NO_SUCCESSFUL_CLOUDFLARE_BUILD_CHECK"


def test_wrong_worker_script_is_rejected() -> None:
    result = _map([{"version_id": VERSION_A, "percentage": 100}], [_check(script="another-worker")])
    assert result["status"] == "UNVERIFIED_NO_SUCCESSFUL_CLOUDFLARE_BUILD_CHECK"


def test_build_external_id_must_match_summary_build_id() -> None:
    result = _map(
        [{"version_id": VERSION_A, "percentage": 100}],
        [_check(external_id="55555555-5555-4555-8555-555555555555")],
    )
    assert result["status"] == "UNVERIFIED_NO_SUCCESSFUL_CLOUDFLARE_BUILD_CHECK"


def test_missing_or_malformed_summary_is_rejected() -> None:
    check = _check()
    check["output"]["summary"] = "Build finished without a version binding"
    result = _map([{"version_id": VERSION_A, "percentage": 100}], [check])
    assert result["status"] == "UNVERIFIED_NO_SUCCESSFUL_CLOUDFLARE_BUILD_CHECK"


def test_missing_traffic_or_non_total_split_is_unverified() -> None:
    missing = _map([{"version_id": VERSION_A}], [_check()])
    incomplete = _map(
        [{"version_id": VERSION_A, "percentage": 90}],
        [_check()],
    )
    assert missing["status"] == "UNVERIFIED_INCOMPLETE_ACTIVE_DEPLOYMENT"
    assert incomplete["status"] == "UNVERIFIED_INCOMPLETE_ACTIVE_DEPLOYMENT"


def test_duplicate_active_version_id_is_unverified() -> None:
    result = _map(
        [
            {"version_id": VERSION_A, "percentage": 50},
            {"version_id": VERSION_A, "percentage": 50},
        ],
        [_check()],
    )
    assert result["status"] == "UNVERIFIED_INCOMPLETE_ACTIVE_DEPLOYMENT"


def test_empty_and_excessive_active_version_lists_are_unverified() -> None:
    empty = _map([], [_check()])
    too_many = _map(
        [
            {"version_id": f"66666666-6666-4666-8666-{index:012d}", "percentage": 100 / 21}
            for index in range(21)
        ],
        [_check()],
    )
    assert empty["status"] == "UNVERIFIED_NO_ACTIVE_VERSIONS"
    assert too_many["status"] == "UNVERIFIED_VERSION_LIMIT_EXCEEDED"


def test_invalid_current_production_identity_fails_closed() -> None:
    result = _map(
        [{"version_id": VERSION_A, "percentage": 100}],
        [_check()],
        commit="not-a-sha",
    )
    assert result["status"] == "UNVERIFIED_EXPECTED_PRODUCTION_IDENTITY"


def test_check_output_does_not_leak_build_or_version_ids() -> None:
    result = _map([{"version_id": VERSION_A, "percentage": 100}], [_check()])
    serialized = repr(result)
    assert VERSION_A not in serialized
    assert BUILD_A not in serialized


def test_extreme_integer_traffic_percentage_fails_closed_without_overflow() -> None:
    result = _map(
        [{"version_id": VERSION_A, "percentage": 10**10000}],
        [_check()],
    )
    assert result["status"] == "UNVERIFIED_INCOMPLETE_ACTIVE_DEPLOYMENT"
    assert result["traffic_percentage_total"] == "not_returned"


def test_wrong_cloudflare_account_in_build_links_is_rejected() -> None:
    result = _map(
        [{"version_id": VERSION_A, "percentage": 100}],
        [_check(account_id="aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa")],
    )
    assert result["status"] == "UNVERIFIED_NO_SUCCESSFUL_CLOUDFLARE_BUILD_CHECK"


def test_non_mapping_active_version_record_is_unverified() -> None:
    result = _map(
        [{"version_id": VERSION_A, "percentage": 100}, "invalid"],
        [_check()],
    )
    assert result["status"] == "UNVERIFIED_INVALID_ACTIVE_VERSION_RECORD"
