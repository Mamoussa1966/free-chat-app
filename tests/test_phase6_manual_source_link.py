from pathlib import Path

import main


def _ready_dossier(*, sources=None):
    return {
        "status": "READY",
        "automated_assessment": {
            "claim_classifications": [
                {
                    "claim_reference": "claim-solidworks-ai",
                    "statement_excerpt": "SOLIDWORKS LEO can assist with selected design tasks.",
                    "classification": "PROVIDER_AGREEMENT_ONLY",
                },
                {
                    "claim_reference": "",
                    "statement_excerpt": "Missing claim reference must be ignored.",
                },
            ],
        },
        "source_traceability": {"sources": sources or []},
    }


def test_phase6_manual_claim_picker_uses_only_ready_saved_claims():
    claims = main._phase6_claims_from_dossier(_ready_dossier())

    assert list(claims) == ["claim-solidworks-ai"]
    assert claims["claim-solidworks-ai"]["statement_excerpt"].startswith("SOLIDWORKS LEO")


def test_phase6_manual_claim_picker_fails_closed_for_non_ready_dossier():
    dossier = _ready_dossier()
    dossier["status"] = "PARTIAL"

    assert main._phase6_claims_from_dossier(dossier) == {}
    assert main._phase6_pairs_from_dossier(dossier) == {}


def test_phase6_does_not_select_an_automatic_fallback_when_claim_has_no_saved_url():
    assert main._phase6_pairs_from_dossier(_ready_dossier()) == {}
    assert main._phase6_claims_from_dossier(_ready_dossier())


def test_phase6_manual_url_candidate_requires_clean_https_and_standard_port():
    assert main._phase6_manual_https_url_candidate(
        "https://help.solidworks.com/2026/english/api/sldworksapi/"
    )
    assert not main._phase6_manual_https_url_candidate("http://help.solidworks.com/article")
    assert not main._phase6_manual_https_url_candidate("https://user:pass@help.solidworks.com/article")
    assert not main._phase6_manual_https_url_candidate("https://help.solidworks.com/article?utm_source=test")
    assert not main._phase6_manual_https_url_candidate("https://help.solidworks.com/article#section")
    assert not main._phase6_manual_https_url_candidate("https://help.solidworks.com:8443/article")
    assert not main._phase6_manual_https_url_candidate("https://service.local/article")
    assert not main._phase6_manual_https_url_candidate("https://service.invalid/article")
    assert not main._phase6_manual_https_url_candidate("")


def test_phase6_source_fetch_remains_behind_the_explicit_button():
    source = Path(main.__file__).read_text(encoding="utf-8")
    start = source.index("def _render_phase6_sidebar(")
    button = source.index("phase6_clicked = st.button(", start)
    click_gate = source.index("if phase6_clicked and phase6_claim and phase6_source and phase6_report_key:", start)
    fetch = source.index("verify_source_claim(", start)

    assert button < click_gate < fetch
    assert "disabled=not phase6_ready" in source[start:fetch]
    assert "لا يحدث أي جلب أو اتصال شبكي أثناء الكتابة." in source[start:fetch]



def test_phase6_source_excerpt_display_is_bounded_and_requires_exact_retrieval():
    report = {
        "status": "SOURCE_CONTENT_RETRIEVED",
        "assessment": {
            "evidence_excerpt": {
                "text": "A bounded verbatim quote from the selected source.",
                "matched_terms": ["verbatim", "selected", "source"],
            }
        },
        "evidence_excerpt_integrity": {
            "source_char_start": 120,
            "source_char_end": 120 + len("A bounded verbatim quote from the selected source."),
            "excerpt_sha256": __import__("hashlib").sha256(
                "A bounded verbatim quote from the selected source.".encode("utf-8")
            ).hexdigest(),
            "exact_source_slice": True,
        },
    }

    visible = main._phase6_source_excerpt_for_display(report)

    assert visible == {
        "text": "A bounded verbatim quote from the selected source.",
        "source_char_start": 120,
        "source_char_end": 120 + len("A bounded verbatim quote from the selected source."),
        "matched_terms": ["verbatim", "selected", "source"],
        "exact_source_slice": True,
    }
    assert main._phase6_source_excerpt_for_display({
        **report,
        "status": "SOURCE_NOT_VERIFIED",
    }) is None


def test_phase6_source_excerpt_display_fails_closed_for_oversized_or_unlocated_quotes():
    oversized = {
        "status": "SOURCE_CONTENT_RETRIEVED",
        "assessment": {"evidence_excerpt": {"text": "x" * 701, "matched_terms": []}},
        "evidence_excerpt_integrity": {
            "source_char_start": 0,
            "source_char_end": 701,
            "excerpt_sha256": "not-the-quote-hash",
            "exact_source_slice": True,
        },
    }
    unlocated = {
        "status": "SOURCE_CONTENT_RETRIEVED",
        "assessment": {"evidence_excerpt": {"text": "A quote with no source offsets.", "matched_terms": []}},
        "evidence_excerpt_integrity": {
            "source_char_start": None,
            "source_char_end": None,
            "excerpt_sha256": "",
            "exact_source_slice": False,
        },
    }

    assert main._phase6_source_excerpt_for_display(oversized) is None
    assert main._phase6_source_excerpt_for_display(unlocated) is None
