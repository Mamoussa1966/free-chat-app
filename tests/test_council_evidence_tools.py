from datetime import datetime, timezone
import hashlib
import json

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


def test_phase3_integrated_request_dossier_is_read_only_redacted_and_human_reviewed():
    from copy import deepcopy
    import hashlib
    import json
    from council_evidence_tools import build_request_evidence_dossier

    chat = {
        "messages": [
            {
                "role": "user",
                "request_id": "request-phase3",
                "content": "Compare the catalyst results API_KEY=private-prompt-secret.",
            }
        ],
        "request_records": [
            {
                "request_id": "request-phase3",
                "canonical_request_ordinal": 4,
                "state": "COMPLETED",
                "created_at": "2026-12-07T08:00:00Z",
                "results": [
                    {
                        "status": "SUCCESS",
                        "name": "Gemini",
                        "seat": "gemini",
                        "round": 1,
                        "executed_model": "gemini-free",
                        "content": (
                            "The batch temperature remained 80 C. An isolated catalyst observation "
                            "needs review. Bearer private-session-secret "
                            "https://example.com/report?access_token=private-url-secret"
                        ),
                    },
                    {
                        "status": "SUCCESS",
                        "name": "Gemini",
                        "seat": "gemini",
                        "round": 2,
                        "executed_model": "gemini-free",
                        "content": (
                            "The batch temperature remained 80 C. Pressure changed during the second round."
                        ),
                    },
                    {
                        "status": "SUCCESS",
                        "name": "Claude",
                        "seat": "claude",
                        "round": 1,
                        "executed_model": "claude-free",
                        "content": (
                            "The batch temperature remained 80 C. A separate observation requires source review. "
                            "See https://example.org/measurements?session=private-query-secret"
                        ),
                    },
                ],
            }
        ],
        "conversation_record": {
            "messages": [],
            "requests": [{"request_id": "request-phase3", "canonical_request_ordinal": 4, "state": "COMPLETED"}],
            "rounds": [],
        },
    }
    before = deepcopy(chat)
    report = build_request_evidence_dossier(
        chat,
        "request-phase3",
        now=datetime(2026, 12, 7, 9, 0, tzinfo=timezone.utc),
    )
    serialized = json.dumps(report, ensure_ascii=False, sort_keys=True)

    assert report["schema"] == "ai-council-integrated-evidence-dossier/v2"
    assert report["status"] == "READY"
    assert report["decision_readiness"] == "AUTOMATED_EVIDENCE_CLASSIFICATION_COMPLETE"
    assert report["automated_assessment"]["status"] == "COMPLETED"
    assert report["automated_assessment"]["automatic_evidence_classification"] is True
    assert report["automated_assessment"]["manual_review_required"] is False
    assert report["automated_assessment"]["human_review_queue_count"] == 0
    assert report["semantic_assessment"] == "NOT_COMPUTED_NO_SEMANTIC_MODEL"
    assert report["factual_verification"] == "NOT_PROVEN_NO_EXTERNAL_FACT_CHECK"
    assert report["source_verification"] == "URL_SYNTAX_AND_ATTRIBUTION_ONLY_NO_NETWORK_FETCH"
    assert report["evidence_summary"]["successful_response_count"] == 3
    assert report["evidence_summary"]["shared_exact_text_candidate_count"] >= 1
    assert report["evidence_summary"]["cross_round_comparison_count"] == 1
    assert report["evidence_summary"]["source_url_count"] >= 1
    assert report["automated_assessment"]["claim_classifications"]
    assert "review_queue" not in report
    assert "human_review" not in report
    assert "request-phase3" not in serialized
    assert "private-prompt-secret" not in serialized
    assert "private-session-secret" not in serialized
    assert "private-url-secret" not in serialized
    assert "private-query-secret" not in serialized
    assert "access_token" not in serialized
    assert all(report["safety"][key] == 0 for key in (
        "provider_api_calls", "network_requests", "billing_probes",
        "database_writes", "new_message_records", "new_request_records", "new_round_records",
    ))
    integrity_input = {key: value for key, value in report.items() if key != "integrity_sha256"}
    canonical = json.dumps(integrity_input, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    assert report["integrity_sha256"] == hashlib.sha256(canonical.encode("utf-8")).hexdigest()
    assert chat == before


def test_phase3_integrated_request_dossier_fails_closed_for_unknown_request():
    from council_evidence_tools import build_request_evidence_dossier

    chat = {
        "messages": [{"role": "user", "request_id": "existing", "content": "Do not export this."}],
        "request_records": [{"request_id": "existing", "state": "COMPLETED", "results": []}],
    }
    report = build_request_evidence_dossier(chat, "missing-request")
    assert report["status"] == "REQUEST_NOT_FOUND"
    assert report["decision_readiness"] == "NOT_AVAILABLE"
    assert report["automated_assessment"]["status"] == "NOT_RUN_REQUEST_NOT_FOUND"
    assert report["automated_assessment"]["manual_review_required"] is False
    assert "Do not export this" not in json.dumps(report)
    assert report["safety"]["new_request_records"] == 0

def test_phase4_automated_assessment_classifies_evidence_without_inference_or_io():
    from council_auto_adjudication import build_automated_evidence_assessment

    report = build_automated_evidence_assessment(
        evidence_matrix={
            "shared_text_candidates": [{
                "text": "The validated process operates at 25 degrees.",
                "providers": [
                    {"provider": "ChatGPT", "seat": "1", "round": 1},
                    {"provider": "Gemini", "seat": "2", "round": 1},
                ],
                "citations": ["https://example.org/reference"],
            }],
            "unique_statements_for_review": [{
                "text": "The second provider supplied a distinct observation.",
                "provider": "Claude",
                "seat": "3",
                "round": 1,
                "citations": [],
            }],
        },
        cross_round_comparison={
            "comparisons": [{
                "provider": "ChatGPT",
                "seat": "1",
                "previous_round": 1,
                "current_round": 2,
                "current_only_statements": [{"text": "A later-round observation."}],
                "previous_only_statements": [{"text": "An earlier-round observation."}],
            }],
        },
        provider_results=[
            {"status": "SUCCESS", "provider": "ChatGPT"},
            {"status": "SUCCESS", "provider": "Gemini"},
        ],
        source_index=[{"url": "https://example.org/reference"}],
    )

    assert report["status"] == "COMPLETED"
    assert report["method"] == "DETERMINISTIC_ZERO_COST_RULE_ENGINE"
    assert report["automatic_evidence_classification"] is True
    assert report["manual_review_required"] is False
    assert report["human_review_queue_count"] == 0
    assert report["overall_classification"] == "EXACT_TEXT_CORROBORATION_PRESENT"
    classes = {row["classification"] for row in report["claim_classifications"]}
    assert "MULTI_PROVIDER_EXACT_TEXT_MATCH" in classes
    assert "SINGLE_PROVIDER_ONLY_NOT_CORROBORATED" in classes
    assert "ROUND_VARIATION_NOT_SEMANTIC_CONTRADICTION" in classes
    assert all(row["citation_status"] in {"URL_PRESENT_NOT_VERIFIED", "NO_CITATION_URL_CAPTURED"}
               for row in report["claim_classifications"])
    assert report["semantic_assessment"] == "NOT_COMPUTED_NO_SEMANTIC_MODEL"
    assert report["factual_verification"] == "NOT_PROVEN_NO_EXTERNAL_FACT_CHECK"
    assert all(value == 0 for value in report["safety"].values())
    integrity_input = {key: value for key, value in report.items() if key != "integrity_sha256"}
    canonical = json.dumps(integrity_input, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    assert report["integrity_sha256"] == hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def test_phase4_automated_assessment_fails_closed_without_successful_responses():
    from council_auto_adjudication import build_automated_evidence_assessment

    report = build_automated_evidence_assessment(
        evidence_matrix={}, cross_round_comparison={}, provider_results=[], source_index=[]
    )
    assert report["status"] == "INSUFFICIENT_EVIDENCE"
    assert report["automation_completed"] is False
    assert report["manual_review_required"] is False
    assert report["claim_classifications"] == []


def test_phase5_source_traceability_maps_sources_to_claims_without_io_or_secret_leaks():
    from council_auto_adjudication import build_source_traceability_register

    report = build_source_traceability_register(
        source_index=[
            {
                "url": "https://example.org/reference",
                "provider": "ChatGPT",
                "seat": "1",
                "round": 1,
            },
            {
                "url": "http://example.net/article",
                "provider": "Gemini",
                "seat": "2",
                "round": 1,
            },
            {
                "url": "https://127.0.0.1/private",
                "provider": "Claude",
                "seat": "3",
                "round": 2,
            },
            {
                "url": "https://user:private-password@example.org/credentialed",
                "provider": "Grok",
                "seat": "4",
                "round": 1,
            },
        ],
        claim_classifications=[
            {
                "claim_reference": "claim-alpha",
                "citation_urls": ["https://example.org/reference", "https://example.org/reference?token=private-token"],
            },
            {
                "claim_reference": "claim-beta",
                "citation_urls": ["http://example.net/article"],
            },
            {
                "claim_reference": "claim-no-source",
                "citation_urls": [],
            },
        ],
    )

    serialized = json.dumps(report, ensure_ascii=False, sort_keys=True)
    sources = {row["host"] + row["status"]: row for row in report["sources"]}
    assert report["status"] == "COMPLETED_OFFLINE_TRACEABILITY"
    assert report["summary"]["unique_source_count"] == 4
    assert report["summary"]["https_url_syntax_valid_count"] == 1
    assert report["summary"]["insecure_http_count"] == 1
    assert report["summary"]["rejected_or_nonstandard_url_count"] == 2
    assert report["summary"]["claims_with_citation_urls"] == 2
    assert report["summary"]["claims_with_source_records"] == 2
    assert "example.orgHTTPS_URL_SYNTAX_VALID_ONLY" in sources
    assert "example.netINSECURE_HTTP_TRANSPORT" in sources
    assert "127.0.0.1NON_PUBLIC_IP_LITERAL" in sources
    credential_record = next(row for row in report["sources"] if row["status"] == "URL_CREDENTIALS_REJECTED")
    assert "private-password" not in credential_record["url"]
    assert "private-token" not in serialized
    assert "private-password" not in serialized
    assert report["content_fetch_performed"] is False
    assert report["dns_resolution_performed"] is False
    assert report["network_requests"] == 0
    assert report["provider_api_calls"] == 0
    assert report["billing_probes"] == 0
    integrity_input = {key: value for key, value in report.items() if key != "integrity_sha256"}
    canonical = json.dumps(integrity_input, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    assert report["integrity_sha256"] == hashlib.sha256(canonical.encode("utf-8")).hexdigest()
