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
