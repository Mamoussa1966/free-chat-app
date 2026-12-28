from __future__ import annotations

import copy

import pytest

from council_independent_auditor import (
    add_chairman_confidence_review,
    build_independent_auditor_report,
    chairman_audit_context,
    _safe_excerpt,
)


REQUEST_ID = "auditor-request-123456"


def _result(
    content: str,
    *,
    seat: str = "groq_cloud",
    name: str = "Groq Cloud",
    request_id: str = REQUEST_ID,
    round_no: int = 1,
    status: str = "SUCCESS",
    finish_reason: str = "stop",
    termination: str = "COMPLETED",
):
    return {
        "request_id": request_id,
        "round": round_no,
        "seat": seat,
        "name": name,
        "executed_model": "approved-free-model",
        "status": status,
        "content": content,
        "provider_finish_reason": finish_reason,
        "generation_termination_status": termination,
    }


def test_independent_auditor_flags_hydrated_nickel_sulfate_mass_mislabeled_as_ni_ions():
    row = _result("NiSO₄·6H₂O: 240–300 g/L as free Ni²+ concentration.")
    before = copy.deepcopy(row)

    report = build_independent_auditor_report(
        "Explain a Watts nickel-plating bath composition.",
        [row],
        request_id=REQUEST_ID,
        round_no=1,
    )

    assert row == before
    finding = next(
        item for item in report["findings"]
        if item["finding_code"] == "NICKEL_SULFATE_SALT_MASS_MISLABELED_AS_NI_ION"
    )
    assert finding["severity"] == "MATERIAL"
    assert finding["calculation"]["salt_formula"] == "NiSO4·6H2O"
    derived = [float(value) for value in finding["calculation"]["derived_species_range_g_l"]]
    assert derived[0] == pytest.approx(53.6, abs=0.15)
    assert derived[1] == pytest.approx(67.0, abs=0.15)
    assert report["additional_model_calls"] == 0
    assert report["network_requests"] == 0
    assert report["participant_outputs_modified"] is False


def test_independent_auditor_does_not_flag_correct_salt_to_ionic_nickel_conversion():
    row = _result(
        "NiSO4·6H2O: 240–300 g/L as salt, equivalent to 53.6–67.0 g/L Ni2+."
    )
    report = build_independent_auditor_report(
        "Explain the chemical basis.",
        [row],
        request_id=REQUEST_ID,
        round_no=1,
    )
    assert not any(
        item["finding_code"] == "NICKEL_SULFATE_SALT_MASS_MISLABELED_AS_NI_ION"
        for item in report["findings"]
    )


def test_independent_auditor_associates_ranges_when_salt_formula_follows_its_range():
    row = _result(
        "240–300 g/L NiSO4·6H2O salt, and Ni2+ concentration is 53.6–67.0 g/L."
    )
    report = build_independent_auditor_report(
        "Check the salt and ionic concentration bases.",
        [row],
        request_id=REQUEST_ID,
        round_no=1,
    )
    assert not any(
        item["finding_code"] == "NICKEL_SULFATE_SALT_MASS_MISLABELED_AS_NI_ION"
        for item in report["findings"]
    )


def test_independent_auditor_flags_hydrated_nickel_chloride_mass_mislabeled_as_chloride_ions():
    row = _result("NiCl₂·6H₂O: 30–90 g/L as chloride ion (Cl−).")
    report = build_independent_auditor_report(
        "Check this nickel salt concentration.",
        [row],
        request_id=REQUEST_ID,
        round_no=1,
    )
    finding = next(
        item for item in report["findings"]
        if item["finding_code"] == "NICKEL_CHLORIDE_SALT_MASS_MISLABELED_AS_CHLORIDE_ION"
    )
    derived = [float(value) for value in finding["calculation"]["derived_species_range_g_l"]]
    assert derived[0] == pytest.approx(8.95, abs=0.10)
    assert derived[1] == pytest.approx(26.85, abs=0.15)


def test_independent_auditor_skips_ambiguous_thousands_or_decimal_comma():
    row = _result("NiSO4·6H2O: 240,000–300,000 g/L as Ni2+ concentration.")
    report = build_independent_auditor_report(
        "Check nickel salt and ion concentration.",
        [row],
        request_id=REQUEST_ID,
        round_no=1,
    )
    assert not any(
        item["finding_code"] == "NICKEL_SULFATE_SALT_MASS_MISLABELED_AS_NI_ION"
        for item in report["findings"]
    )


def test_independent_auditor_respects_an_explicit_negative_claim():
    row = _result(
        "NiSO4·6H2O 240–300 g/L is not the Ni2+ concentration; it is the hydrated salt mass."
    )
    report = build_independent_auditor_report(
        "Check the wording, not a bath setpoint.",
        [row],
        request_id=REQUEST_ID,
        round_no=1,
    )
    assert not any(
        item["finding_code"] == "NICKEL_SULFATE_SALT_MASS_MISLABELED_AS_NI_ION"
        for item in report["findings"]
    )


def test_independent_auditor_does_not_treat_salt_mass_alone_as_an_ionic_claim():
    row = _result("A Watts bath may contain NiCl2·6H2O at 30–90 g/L.")
    report = build_independent_auditor_report(
        "Discuss bath chemistry.",
        [row],
        request_id=REQUEST_ID,
        round_no=1,
    )
    assert not report["findings"]


def test_independent_auditor_detects_truncation_without_rewriting_the_response():
    row = _result(
        "The first three recommendations are...",
        status="PARTIAL",
        finish_reason="length",
        termination="TRUNCATED",
    )
    before = copy.deepcopy(row)
    report = build_independent_auditor_report(
        "Summarise the answer.",
        [row],
        request_id=REQUEST_ID,
        round_no=1,
    )
    assert row == before
    assert report["truncated_participant_count"] == 1
    assert report["findings"][0]["finding_code"] == "PARTICIPANT_OUTPUT_TRUNCATED_OR_PARTIAL"


def test_independent_auditor_does_not_count_empty_failed_seats_as_outputs():
    row = _result("", status="ERROR", finish_reason="", termination="FAILED")
    report = build_independent_auditor_report(
        "Review outputs only when a participant actually returned content.",
        [row],
        request_id=REQUEST_ID,
        round_no=1,
    )
    assert report["participant_count"] == 0
    assert report["response_record_count"] == 1
    assert report["status"] == "NOT_ENOUGH_PARTICIPANT_OUTPUTS"


def test_independent_auditor_scopes_inputs_to_exact_request_and_round():
    rows = [
        _result("NiSO4·6H2O 240–300 g/L as Ni2+.", request_id="historical-request", round_no=1),
        _result("No relevant numeric claim.", round_no=1),
        _result("NiSO4·6H2O 240–300 g/L as Ni2+.", round_no=2, seat="cloudflare_workers_ai"),
    ]
    report = build_independent_auditor_report(
        "Review this Request only.",
        rows,
        request_id=REQUEST_ID,
        round_no=1,
    )
    assert report["participant_count"] == 1
    assert report["request_id"] == REQUEST_ID
    assert report["round"] == 1
    assert not report["findings"]


def test_chairman_confidence_review_preserves_the_model_label_and_exposes_conflict():
    report = build_independent_auditor_report(
        "Check nickel chemistry.",
        [_result("NiSO4·6H2O 240–300 g/L as Ni2+")],
        request_id=REQUEST_ID,
        round_no=1,
    )
    reviewed = add_chairman_confidence_review(
        report,
        {"confidence_level": "HIGH"},
    )
    assert reviewed["chairman_confidence_review"]["model_reported_confidence"] == "HIGH"
    assert reviewed["chairman_confidence_review"]["assessment_status"] == (
        "HIGH_MODEL_CONFIDENCE_CONFLICTS_WITH_AUDITOR_FINDINGS"
    )
    assert reviewed["chairman_confidence_review"]["model_confidence_changed"] is False


def test_chairman_context_contains_compact_auditor_findings_without_raw_participant_text():
    report = build_independent_auditor_report(
        "Check nickel chemistry.",
        [_result("NiSO4·6H2O 240–300 g/L as Ni2+")],
        request_id=REQUEST_ID,
        round_no=1,
    )
    context = chairman_audit_context(report)
    assert context["findings"]
    assert context["findings"][0]["finding_code"] == (
        "NICKEL_SULFATE_SALT_MASS_MISLABELED_AS_NI_ION"
    )
    assert context["additional_model_calls"] == 0
    assert context["network_requests"] == 0
    assert "NiSO4·6H2O 240–300 g/L as Ni2+" not in str(context)


def test_auditor_is_post_generation_and_does_not_change_single_pass_or_participant_prompt_contract():
    from pathlib import Path
    import main

    source = Path(main.__file__).read_text(encoding="utf-8")
    start = source.index("def _run_council(")
    end = source.index("\ndef _run_hotfix141_abc_harness(", start)
    orchestrator = source[start:end]
    assert "build_independent_auditor_report(" in orchestrator
    assert orchestrator.index("build_independent_auditor_report(") < orchestrator.index(
        "chairman_result = _run_council_chairman("
    )
    assert orchestrator.count("_run_council_chairman(") == 1
    assert "total_rounds = _single_pass_round_count(rounds)" in orchestrator
    assert "participant_prompt = _participant_prompt_with_response_language(" in orchestrator


def test_auditor_excerpt_redacts_credential_shaped_text_before_persistence_or_display():
    excerpt = _safe_excerpt(
        "API_KEY=sk-1234567890abcdef Bearer eyJhbGciOiJIUzI1NiJ9 "
        "password:plaintext-secret ghp_1234567890abcdefgh"
    )
    assert "sk-1234567890abcdef" not in excerpt
    assert "eyJhbGciOiJIUzI1NiJ9" not in excerpt
    assert "plaintext-secret" not in excerpt
    assert "ghp_1234567890abcdefgh" not in excerpt
    assert "[REDACTED]" in excerpt


def test_chairman_audit_context_exposes_crossref_candidates_as_metadata_only():
    report = {
        "status": "COMPLETED_WITH_FINDINGS",
        "summary": "One local warning.",
        "external_evidence_discovery": {
            "status": "DISCOVERY_COMPLETED",
            "provider": "Crossref REST API public pool",
            "topic": "nickel electroplating bath",
            "result_count": 1,
            "network_requests": 1,
            "metadata_only": True,
            "claim_support_status": "NOT_ASSESSED",
            "factual_verification": "NOT_PROVEN",
            "results": [{
                "title": "Nickel electroplating bath chemistry",
                "authors": ["A. Engineer"],
                "year": "2026",
                "publisher": "Example Publisher",
                "container_title": "Surface Engineering",
                "doi": "10.1234/example.2026",
                "doi_url": "https://doi.org/10.1234/example.2026",
            }],
        },
    }
    context = chairman_audit_context(report)
    discovery = context["external_evidence_discovery"]
    assert discovery["status"] == "DISCOVERY_COMPLETED"
    assert discovery["metadata_only"] is True
    assert discovery["claim_support_status"] == "NOT_ASSESSED"
    assert discovery["factual_verification"] == "NOT_PROVEN"
    assert discovery["network_requests"] == 1
    assert discovery["results"][0]["doi"] == "10.1234/example.2026"
    assert context["additional_model_calls"] == 0

def test_material_claim_ledger_extracts_typed_candidates_with_exact_request_round_and_response_provenance():
    import hashlib

    content = (
        "Use a Wire-to-Wall ratio ≥ 3:1 and keep local Re > 4000. "
        "The centre velocity should remain at least 70% of the edge velocity; "
        "temperature spread is ±3 °C and local voltage deviation is greater than 10%. "
        "Example process ranges are 3–5 A/dm² and 15–30 µm. "
        "The bath chemistry lists NiSO4·6H2O, H2SO4, Cl−, SO4²− and Cu++. "
        "The named Pirani Equation is cited as a model. "
        "ASTM B733, XRF, PIV and a tracer test are listed as checks. "
        "Weak centre flow can reduce mass transfer and lower local nickel deposition."
    )
    row = _result(content, seat="groq_cloud", name="Groq Cloud", round_no=1)
    before = copy.deepcopy(row)
    report = build_independent_auditor_report(
        "Review this electroplating process response.",
        [row],
        request_id=REQUEST_ID,
        round_no=1,
    )

    ledger = report["material_claim_ledger"]
    claims = ledger["claims"]
    kinds = {item["claim_type"] for item in claims}
    assert {
        "NUMERIC_THRESHOLD",
        "UNIT_OR_CONCENTRATION_BASIS",
        "CHEMICAL_SPECIES_OR_FORMULA",
        "EQUATION_OR_MODEL",
        "STANDARD_OR_TEST_METHOD",
        "CAUSAL_PROCESS_ASSERTION",
    } <= kinds
    assert ledger["status"] == "EXTRACTED_REQUIRES_SOURCE_REVIEW"
    assert ledger["request_id"] == REQUEST_ID
    assert ledger["round"] == 1
    assert ledger["network_requests"] == 0
    assert ledger["additional_model_calls"] == 0
    assert report["network_requests"] == 0
    assert report["additional_model_calls"] == 0
    assert row == before

    for claim in claims:
        assert claim["request_id"] == REQUEST_ID
        assert claim["round"] == 1
        assert claim["provider"] == "Groq Cloud"
        assert claim["seat_key"] == "groq_cloud"
        assert claim["response_sha256"] == hashlib.sha256(content.encode("utf-8")).hexdigest()
        assert claim["verification_status"] == "NOT_VERIFIED"
        assert claim["review_status"] == "REQUIRES_SOURCE_REVIEW"
        assert claim["evidence_status"] == "NO_SOURCE_ATTACHED"
        assert claim["claim_excerpt"] in content
        assert claim["excerpt_sha256"]


def test_existing_electroplating_answer_patterns_are_catalogued_not_adjudicated_as_errors():
    rows = [
        _result(
            "Wire-to-Wall Ratio ≥ 3:1; local Reynolds number Re > 4000; "
            "centre velocity below 70% of edge velocity; bath temperature spread ±3 °C; "
            "local voltage deviation >10%; thickness 15–30 µm; current density 3–5 A/dm².",
            seat="groq_cloud",
            name="Groq Cloud",
        ),
        _result(
            "The so-called Pirani Equation is used for deposition; ASTM B733 is cited. "
            "Nickel chemistry includes NiSO4·6H2O, H2SO4, Cl− and SO4²−. "
            "Weak central flow can reduce nickel-ion mass transfer.",
            seat="cloudflare_workers_ai",
            name="Cloudflare Workers AI",
        ),
    ]
    report = build_independent_auditor_report(
        "The original saved Request asks about centre/edge nickel thickness variation.",
        rows,
        request_id=REQUEST_ID,
        round_no=1,
    )
    ledger = report["material_claim_ledger"]
    assert ledger["claim_count"] > 0
    assert {claim["seat_key"] for claim in ledger["claims"]} == {
        "groq_cloud", "cloudflare_workers_ai"
    }
    assert all(claim["verification_status"] == "NOT_VERIFIED" for claim in ledger["claims"])
    assert all(claim["review_status"] == "REQUIRES_SOURCE_REVIEW" for claim in ledger["claims"])
    # Extraction is not a truth classifier and does not add ordinary material findings.
    assert report["material_finding_count"] == 0
    assert report["network_requests"] == 0
    assert report["additional_model_calls"] == 0


def test_material_claim_ledger_is_bounded_per_source_and_marks_truncated_coverage():
    repeated = "The ratio threshold is ≥ 3:1. " * 50
    report = build_independent_auditor_report(
        "Check bounded claim extraction.",
        [_result(repeated)],
        request_id=REQUEST_ID,
        round_no=1,
    )
    ledger = report["material_claim_ledger"]
    assert len(ledger["claims"]) <= 18
    assert ledger["claim_limit_reached"] is True
    assert ledger["status"] == "EXTRACTION_BOUNDED_REQUIRES_SOURCE_REVIEW"


def test_chairman_audit_context_receives_compact_claim_index_without_raw_excerpts():
    content = "The named Pirani Equation is used with Re > 4000 for this example."
    report = build_independent_auditor_report(
        "Review electroplating claims.",
        [_result(content)],
        request_id=REQUEST_ID,
        round_no=1,
    )
    context = chairman_audit_context(report)
    compact = context["material_claim_ledger"]
    assert compact["claim_count"] == report["material_claim_ledger"]["claim_count"]
    assert compact["excerpts_included"] is False
    assert compact["network_requests"] == 0
    assert compact["additional_model_calls"] == 0
    assert all(item["verification_status"] == "NOT_VERIFIED" for item in compact["claims"])
    assert all(item["review_status"] == "REQUIRES_SOURCE_REVIEW" for item in compact["claims"])
    assert content not in str(context)
    assert "claim_excerpt" not in str(context)


def test_auditor_ui_renders_material_claim_ledger_as_advisory_without_source_fetching():
    from pathlib import Path
    import main

    source = Path(main.__file__).read_text(encoding="utf-8")
    start = source.index("def _render_latest_council_independent_auditor(")
    end = source.index("\ndef ", start + 5)
    renderer = source[start:end]
    assert 'report.get("material_claim_ledger")' in renderer
    assert "REQUIRES_SOURCE_REVIEW" in renderer
    assert "NOT_VERIFIED" in renderer
    assert "claim_excerpt" in renderer
    assert "verify_source_claim(" not in renderer
    assert "discover_crossref_metadata(" not in renderer


def test_material_claim_ledger_is_advisory_to_the_existing_single_chairman_call():
    context = chairman_audit_context({
        "material_claim_ledger": {
            "schema": "ai-council-material-claim-ledger/v1",
            "status": "EXTRACTED_REQUIRES_SOURCE_REVIEW",
            "claim_count": 1,
            "counts_by_type": {"NUMERIC_THRESHOLD": 1},
            "claims": [{
                "claim_id": "claim-abc123",
                "claim_type": "NUMERIC_THRESHOLD",
                "provider": "Groq Cloud",
                "seat_key": "groq_cloud",
                "round": 1,
                "response_sha256": "a" * 64,
                "extracted_values": [{"raw": "Re > 4000", "value": "4000", "operator": ">", "unit": "", "symbol": "Re"}],
                "claim_excerpt": "raw participant quote must not be copied into Chairman index",
                "verification_status": "INCORRECT",
                "review_status": "RESOLVED_FALSE",
            }],
        }
    })
    ledger = context["material_claim_ledger"]
    assert ledger["claim_count"] == 1
    assert ledger["claims"][0]["verification_status"] == "NOT_VERIFIED"
    assert ledger["claims"][0]["review_status"] == "REQUIRES_SOURCE_REVIEW"
    assert ledger["claims"][0]["extracted_values"][0]["value"] == "4000"

def test_material_claim_ledger_does_not_claim_full_coverage_when_scan_limit_is_reached_without_matches():
    report = build_independent_auditor_report(
        "Check scan-boundary reporting.",
        [_result("Ordinary narrative without typed material claims. " * 900)],
        request_id=REQUEST_ID,
        round_no=1,
    )
    ledger = report["material_claim_ledger"]
    assert ledger["claim_count"] == 0
    assert ledger["scan_truncated_source_count"] == 1
    assert ledger["status"] == "EXTRACTION_BOUNDED_NO_CLAIMS_DETECTED"
