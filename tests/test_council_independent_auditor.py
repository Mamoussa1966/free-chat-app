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


def test_independent_auditor_is_retired_from_the_live_request_path():
    from pathlib import Path
    import main

    source = Path(main.__file__).read_text(encoding="utf-8")
    orchestrator_start = source.index("def _run_council(")
    orchestrator_end = source.index("\ndef _run_hotfix141_abc_harness(", orchestrator_start)
    orchestrator = source[orchestrator_start:orchestrator_end]
    assert "build_independent_auditor_report(" not in orchestrator
    assert "discover_crossref_metadata(" not in orchestrator
    assert "chairman_audit_context(" not in orchestrator
    assert orchestrator.count("_run_council_chairman(") == 1
    assert "total_rounds = _single_pass_round_count(rounds)" in orchestrator
    assert "participant_prompt = _participant_prompt_with_response_language(" in orchestrator

    assert "from council_independent_auditor import" not in source
    assert "def _execute_independent_auditor_sidecar(" not in source
    assert "def _start_independent_auditor_sidecar(" not in source
    assert "def _render_latest_council_independent_auditor(" not in source
    assert "def _render_independent_auditor_watch_fragment(" not in source
    assert "discover_crossref_metadata(" not in source
    assert "free_evidence_topic" not in source

    finalizer_start = source.index("def _finalize_background_request_ui(")
    finalizer_end = source.index("@st.fragment(run_every=1.0)", finalizer_start)
    finalizer = source[finalizer_start:finalizer_end]
    assert finalizer.index("_supabase_persist_completed_chat(chat)") < finalizer.index(
        "_render_latest_council_chairman(chat)"
    )
    assert "_start_independent_auditor_sidecar(" not in finalizer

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


def test_material_claim_ledger_extracts_bounded_typed_candidates_without_adjudicating_them():
    text = (
        "Wire-to-Wall Ratio ≥ 3:1. Local Reynolds number Re > 4000; "
        "centre velocity below 70% of edge velocity and bath temperature spread ±3 °C. "
        "Current density 3–5 A/dm²; nickel concentration 250 g/L as free Ni²+ concentration. "
        "NiSO₄·6H₂O and chloride Cl⁻ are present in the stated chemistry. "
        "The Pirani Equation is cited: J = I/A. ASTM B733 and X‑RF are referenced. "
        "Uneven flow causes lower mass transfer in the centre."
    )
    row = _result(text, seat="groq_cloud", name="Groq Cloud")
    report = build_independent_auditor_report(
        "Review this nickel electroplating diagnosis.",
        [row],
        request_id=REQUEST_ID,
        round_no=1,
    )

    ledger = report["material_claim_ledger"]
    claim_types = {item["claim_type"] for item in ledger["claims"]}
    assert {
        "NUMERIC_THRESHOLD",
        "UNIT_OR_BASIS",
        "CHEMICAL_FORMULA_OR_SPECIES",
        "EQUATION_OR_NAMED_RELATION",
        "STANDARD_OR_TEST_METHOD",
        "CAUSAL_OR_PROCESS_ASSERTION",
    }.issubset(claim_types)
    assert ledger["schema"] == "ai-council-material-claim-ledger/v1"
    assert ledger["claim_count"] == len(ledger["claims"])
    assert any(
        item["extracted_value"].get("value") == "4000"
        and item["extracted_value"].get("operator") == ">"
        for item in ledger["claims"] if item["claim_type"] == "NUMERIC_THRESHOLD"
    )
    assert any(
        item["extracted_value"].get("ratio_denominator") == "1"
        for item in ledger["claims"] if item["claim_type"] == "NUMERIC_THRESHOLD"
    )
    assert all(item["verification_status"] == "NOT_VERIFIED" for item in ledger["claims"])
    assert all(item["review_status"] == "REQUIRES_SOURCE_REVIEW" for item in ledger["claims"])
    assert all(item["evidence_status"] == "NO_SOURCE_ATTACHED" for item in ledger["claims"])
    assert any(
        item["claim_type"] == "STANDARD_OR_TEST_METHOD"
        and "X‑RF" in item["matched_text"]
        for item in ledger["claims"]
    )
    assert any(
        item["claim_type"] == "UNIT_OR_BASIS"
        and "Ni" in item["extracted_value"].get("basis_phrase", "")
        for item in ledger["claims"]
    )
    assert ledger["network_requests"] == 0
    assert ledger["additional_model_calls"] == 0
    assert report["participant_outputs_modified"] is False


def test_material_claim_ledger_is_request_round_and_response_hash_scoped():
    rows = [
        _result("ASTM B733 and Re > 4000.", request_id="another-request"),
        _result("NiSO4·6H2O 240–300 g/L.", round_no=2, seat="cloudflare_workers_ai"),
        _result("H2SO4 concentration 15–20 wt%.", round_no=1),
    ]
    report = build_independent_auditor_report(
        "Check the saved Request only.",
        rows,
        request_id=REQUEST_ID,
        round_no=1,
    )
    ledger = report["material_claim_ledger"]
    assert ledger["request_id"] == REQUEST_ID
    assert ledger["round"] == 1
    assert ledger["source_response_count"] == 1
    assert ledger["claim_count"] > 0
    assert all(item["request_id"] == REQUEST_ID and item["round"] == 1 for item in ledger["claims"])
    assert all(len(item["response_sha256"]) == 64 for item in ledger["claims"])


def test_material_claim_ledger_does_not_turn_absent_sources_into_false_claims():
    report = build_independent_auditor_report(
        "Check the standard.",
        [_result("ASTM B733 applies to this process.")],
        request_id=REQUEST_ID,
        round_no=1,
    )
    ledger = report["material_claim_ledger"]
    assert ledger["claim_count"] > 0
    assert ledger["verification_status"] == "NOT_VERIFIED"
    assert ledger["review_status"] == "REQUIRES_SOURCE_REVIEW"
    assert ledger["evidence_status"] == "NO_SOURCE_ATTACHED"
    assert not any(
        item.get("severity") == "MATERIAL" and "ASTM" in str(item)
        for item in report["findings"]
    )


def test_chairman_context_contains_compact_material_claim_metadata_only():
    report = build_independent_auditor_report(
        "Check nickel chemistry.",
        [_result("NiSO4·6H2O 240–300 g/L as Ni2+ concentration.")],
        request_id=REQUEST_ID,
        round_no=1,
    )
    context = chairman_audit_context(report)
    ledger = context["material_claim_ledger"]
    assert ledger["claim_count"] > 0
    assert ledger["network_requests"] == 0
    assert ledger["additional_model_calls"] == 0
    assert all(item["verification_status"] == "NOT_VERIFIED" for item in ledger["claims"])
    assert "NiSO4·6H2O 240–300 g/L as Ni2+ concentration." not in str(context)


def test_independent_auditor_is_not_part_of_the_live_answer_room():
    from pathlib import Path
    import main

    source = Path(main.__file__).read_text(encoding="utf-8")
    assert "from council_independent_auditor import" not in source
    assert "def _render_latest_council_independent_auditor(" not in source
    assert "def _render_independent_auditor_watch_fragment(" not in source
    assert "def _render_chairman_decision_evidence_record(" in source
    assert "build_council_chairman_decision_evidence_record" in source

def test_material_claim_ledger_balances_claim_types_under_numeric_pressure():
    numeric_rows = " ".join(f"Thickness {value} µm." for value in range(1, 31))
    content = (
        numeric_rows
        + " NiSO4·6H2O and H2SO4 as free Ni2+ concentration. "
        + "Pirani Equation: J = I/A. ASTM B733 is referenced. "
        + "Uneven flow causes lower mass transfer in the centre."
    )
    report = build_independent_auditor_report(
        "Review the technical statements without adjudicating them.",
        [_result(content)],
        request_id=REQUEST_ID,
        round_no=1,
    )
    ledger = report["material_claim_ledger"]
    by_type = {}
    for item in ledger["claims"]:
        by_type[item["claim_type"]] = by_type.get(item["claim_type"], 0) + 1

    assert by_type["NUMERIC_THRESHOLD"] == 6
    assert by_type["CHEMICAL_FORMULA_OR_SPECIES"] >= 1
    assert by_type["EQUATION_OR_NAMED_RELATION"] >= 1
    assert by_type["STANDARD_OR_TEST_METHOD"] >= 1
    assert by_type["CAUSAL_OR_PROCESS_ASSERTION"] >= 1
    assert by_type["UNIT_OR_BASIS"] >= 1
    assert len(ledger["claims"]) <= 24
    assert ledger["omitted_claim_count"] > 0


def test_material_claim_ledger_covers_owner_supplied_electroplating_request_excerpt_fixture():
    import json
    from pathlib import Path

    fixture_path = (
        Path(__file__).parent
        / "fixtures"
        / "material_claims_electroplating_request_9f493c08.json"
    )
    fixture = json.loads(fixture_path.read_text(encoding="utf-8"))
    rows = [
        _result(
            item["content"],
            seat=item["seat"],
            name=item["provider"],
            request_id=fixture["request_id"],
            round_no=fixture["round"],
        )
        for item in fixture["responses"]
    ]
    report = build_independent_auditor_report(
        "Review the existing nickel electroplating answer excerpts.",
        rows,
        request_id=fixture["request_id"],
        round_no=fixture["round"],
    )
    ledger = report["material_claim_ledger"]
    claim_types = {item["claim_type"] for item in ledger["claims"]}
    all_matches = " ".join(item["matched_text"] for item in ledger["claims"])

    assert fixture["request_id"] == "9f493c08787c498b8bec7016812c7e41"
    assert ledger["source_response_count"] == 2
    assert {
        "NUMERIC_THRESHOLD",
        "CHEMICAL_FORMULA_OR_SPECIES",
        "EQUATION_OR_NAMED_RELATION",
        "STANDARD_OR_TEST_METHOD",
        "CAUSAL_OR_PROCESS_ASSERTION",
    }.issubset(claim_types)
    assert any(
        item["claim_type"] == "NUMERIC_THRESHOLD"
        and item["extracted_value"].get("unit")
        and "UNIT_OR_BASIS" in item.get("claim_dimensions", [])
        for item in ledger["claims"]
    )
    assert "4000" in all_matches
    assert "Pirani" in all_matches
    assert "ASTM" in all_matches
    assert all(
        item["request_id"] == fixture["request_id"]
        and item["round"] == fixture["round"]
        and len(item["response_sha256"]) == 64
        for item in ledger["claims"]
    )
    assert ledger["network_requests"] == 0
    assert ledger["additional_model_calls"] == 0
    assert report["participant_outputs_modified"] is False
