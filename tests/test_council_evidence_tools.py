from datetime import datetime, timezone

from council_evidence_tools import (
    build_council_evidence_matrix,
    build_cross_round_comparison,
    build_dispatch_preflight,
    build_operational_evidence_cockpit,
    build_safe_decision_record,
    serialize_safe_decision_record,
)


def test_evidence_matrix_reports_exact_text_overlap_without_semantic_claims():
    rows = [
        {
            "status": "SUCCESS", "name": "Gemini", "seat": "gemini",
            "round": 1, "executed_model": "gemini-free",
            "content": "Shared factual statement is exactly repeated across the council. See https://example.com/source?token=abc123.",
        },
        {
            "status": "SUCCESS", "name": "Cloudflare", "seat": "cloudflare",
            "round": 1, "executed_model": "cf-free",
            "content": "Shared factual statement is exactly repeated across the council. A second independent point needs review.",
        },
    ]
    report = build_council_evidence_matrix(rows)
    assert report["status"] == "READY"
    assert report["successful_response_count"] == 2
    assert len(report["shared_text_candidates"]) == 1
    assert report["shared_text_candidates"][0]["provider_count"] == 2
    assert report["shared_text_candidates"][0]["interpretation"] == "EXACT_NORMALIZED_TEXT_OVERLAP_ONLY"
    assert report["confidence"]["semantic_confidence"] == "NOT_COMPUTED"
    assert all("token=abc123" not in url for url in report["response_attribution"][0]["citation_urls"])


def test_dispatch_preflight_is_explicitly_local_and_fail_closed_for_selected_blocked_seats():
    report = build_dispatch_preflight(
        [
            {"key": "gemini", "name": "Gemini", "candidate_models": ["gemini-free"], "block_reason": ""},
            {"key": "grok", "name": "Grok", "candidate_models": [], "block_reason": "POLICY_BLOCKED"},
        ],
        selected_provider_keys=["gemini", "grok"],
        captured_at="2026-12-06T18:00:00+00:00",
    )
    assert report["readiness"] == "BLOCKED"
    assert report["blocked_selected_provider_keys"] == ["grok"]
    assert report["provider_api_calls"] == 0
    assert report["network_requests"] == 0
    assert report["billing_probes"] == 0
    assert report["external_billing_plan"] == "NOT_VERIFIED_BY_LOCAL_PREFLIGHT"


def test_operational_cockpit_binds_ci_and_account_report_to_exact_runtime_sha():
    report = build_operational_evidence_cockpit(
        "d242274c74dd6ebeb2664215a100ded3491238be",
        True,
        {"process_id": 123, "process_started_at_utc": "2026-12-06T17:00:00+00:00"},
        {"gate": "PASS"},
        now=datetime(2026, 12, 6, 18, 0, tzinfo=timezone.utc),
    )
    assert report["production_ci"]["status"] == "PASS_EXACT_SHA"
    assert len(report["production_ci"]["checks"]) == 6
    assert report["cloudflare_account_evidence"]["classification"] == "PARTIAL_UNVERIFIED"
    assert report["cloudflare_account_evidence"]["freshness_status"] == "WITHIN_24H"
    assert report["cloudflare_account_evidence"]["zero_cost_proven"] is False
    stale = build_operational_evidence_cockpit(
        "d242274c74dd6ebeb2664215a100ded3491238be",
        True, {}, {"gate": "PASS"},
        now=datetime(2026, 12, 8, 18, 0, tzinfo=timezone.utc),
    )
    assert stale["cloudflare_account_evidence"]["classification"] == "PARTIAL_UNVERIFIED"
    assert stale["cloudflare_account_evidence"]["freshness_status"] == "STALE"
    assert stale["production_ci"]["status"] == "PASS_EXACT_SHA"
    assert report["owner_decisions"]["public_beta"] == "PUBLIC BETA — GO"
    assert report["owner_decisions"]["g9"] == "CLOSED — PASS WITH RECORDED RESIDUALS"


def test_safe_decision_record_redacts_secrets_and_hashes_allowlisted_export_only():
    chat = {
        "messages": [
            {"role": "user", "request_id": "request-1", "content": "Check the catalyst API_KEY=secret-value now."}
        ],
        "request_records": [
            {
                "request_id": "request-1",
                "results": [
                    {
                        "status": "SUCCESS", "name": "Gemini", "seat": "gemini",
                        "round": 1, "executed_model": "gemini-free",
                        "content": "The result is acceptable. Bearer very-secret-token https://example.com/evidence?access_token=unsafe",
                    }
                ],
            }
        ],
        "conversation_record": {"messages": [], "requests": [], "rounds": []},
    }
    record = build_safe_decision_record(
        chat, "request-1",
        now=datetime(2026, 12, 6, 18, 0, tzinfo=timezone.utc),
    )
    serialized = serialize_safe_decision_record(record)
    assert record["integrity_sha256"]
    assert record["redactions_applied"] is True
    assert "secret-value" not in serialized
    assert "very-secret-token" not in serialized
    assert "access_token" not in serialized
    assert record["provider_results"][0]["provider"] == "Gemini"
    assert record["round_order"][0]["round"] == 1
    assert "credentials" in record["excluded_fields"]


def test_release_manifest_requires_new_runtime_evidence_module():
    import build_release

    assert "council_evidence_tools.py" in build_release.REQUIRED



def test_cross_round_comparison_keeps_each_round_separate_and_counts_exact_overlap():
    rows = [
        {"status": "SUCCESS", "name": "Gemini", "seat": "gemini", "round": 1,
         "content": "The reactor temperature is 80 C. Catalyst conversion reached 90 percent. "},
        {"status": "SUCCESS", "name": "Gemini", "seat": "gemini", "round": 2,
         "content": "The reactor temperature is 80 C. Pressure increased during the test."},
        {"status": "SUCCESS", "name": "Cloudflare", "seat": "cloudflare", "round": 2,
         "content": "An independent result from another seat."},
    ]
    report = build_cross_round_comparison(rows)
    assert report["status"] == "READY"
    assert len(report["comparisons"]) == 1
    comparison = report["comparisons"][0]
    assert (comparison["previous_round"], comparison["current_round"]) == (1, 2)
    assert comparison["shared_count"] == 1
    assert comparison["current_only_count"] == 1
    assert comparison["previous_only_count"] == 1
    assert comparison["overlap_percent"] == 33.3
    assert comparison["semantic_stability"] == "NOT_COMPUTED"
    assert report["provider_api_calls"] == report["network_requests"] == 0
    assert report["billing_probes"] == report["new_request_records"] == report["new_round_records"] == 0


def test_cross_round_comparison_fails_closed_when_only_one_round_exists():
    report = build_cross_round_comparison([
        {"status": "SUCCESS", "name": "Gemini", "seat": "gemini", "round": 1,
         "content": "Only one round is available for comparison."},
    ])
    assert report["status"] == "INSUFFICIENT_ROUNDS"
    assert report["comparisons"] == []
    assert report["semantic_comparison"] == "NOT_COMPUTED"


def test_request_history_index_is_read_only_deduplicated_and_secret_redacted():
    from copy import deepcopy
    from council_evidence_tools import build_request_history_index

    chat = {
        "messages": [
            {"role": "user", "request_id": "request-one", "content": "Review the batch API_KEY=not-a-secret."},
            {"role": "user", "request_id": "request-two", "content": "Compare the second run."},
        ],
        "request_records": [
            {"request_id": "request-one", "canonical_request_ordinal": 1, "state": "COMPLETED",
             "created_at": "2026-12-06T10:00:00Z", "results": [
                {"status": "SUCCESS", "name": "Gemini", "seat": "gemini", "round": 1, "content": "Result."},
                {"status": "SUCCESS", "name": "Gemini", "seat": "gemini", "round": 2, "content": "Result again."},
             ]},
            {"request_id": "request-two", "canonical_request_ordinal": 2, "state": "FAILED", "results": []},
        ],
        "conversation_record": {"messages": [], "requests": [
            {"request_id": "request-one", "canonical_request_ordinal": 1, "state": "COMPLETED"}
        ], "rounds": []},
    }
    before = deepcopy(chat)
    index = build_request_history_index(chat)
    assert len(index) == 2
    first = index[0]
    assert first["request_id"] == "request-one"
    assert first["result_count"] == 2
    assert first["success_count"] == 2
    assert first["rounds"] == [1, 2]
    assert first["request_reference_sha256"]
    assert "not-a-secret" not in first["prompt_excerpt"]
    assert chat == before
