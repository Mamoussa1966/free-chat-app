from __future__ import annotations

import time

import pytest
from urllib.parse import parse_qs, urlsplit

import council_free_evidence_discovery as discovery
from council_source_verification import _validate_and_resolve


def _crossref_response():
    return {
        "url": "https://api.crossref.org/works?rows=5",
        "content_sha256": "a" * 64,
        "structured_data": {
            "message": {
                "total-results": 1,
                "items": [
                    {
                        "DOI": "10.1234/example.2026",
                        "title": ["Nickel electroplating bath chemistry"],
                        "author": [{"given": "A.", "family": "Engineer"}],
                        "published-print": {"date-parts": [[2026, 5, 12]]},
                        "publisher": "Example Publisher",
                        "container-title": ["Journal of Surface Engineering"],
                        "type": "journal-article",
                        "URL": "https://publisher.example/article",
                    }
                ],
            }
        },
    }


def test_invalid_or_sensitive_topic_never_makes_a_network_request(monkeypatch):
    called = []
    monkeypatch.setattr(discovery, "_fetch_public_https", lambda *a, **k: called.append((a, k)))
    assert discovery.discover_crossref_metadata("short")["network_requests"] == 0
    assert discovery.discover_crossref_metadata("Confidential bath https://internal.example/path")["network_requests"] == 0
    assert discovery.discover_crossref_metadata("contact engineer@example.com")["network_requests"] == 0
    assert called == []


def test_discovery_uses_only_public_crossref_metadata_and_never_claims_verification(monkeypatch):
    discovery._CACHE.clear()
    discovery._LAST_REQUEST_MONOTONIC = 0.0
    calls = []

    def fake_fetch(url, **kwargs):
        calls.append((url, kwargs))
        return _crossref_response()

    monkeypatch.setattr(discovery, "_fetch_public_https", fake_fetch)
    report = discovery.discover_crossref_metadata("nickel electroplating bath chemistry")

    assert len(calls) == 1
    url, kwargs = calls[0]
    parsed = urlsplit(url)
    params = parse_qs(parsed.query)
    assert parsed.scheme == "https"
    assert parsed.netloc == "api.crossref.org"
    assert params["rows"] == ["5"]
    assert params["query.bibliographic"] == ["nickel electroplating bath chemistry"]
    assert "mailto" not in params
    assert "api_key" not in params
    assert kwargs["allow_query"] is True
    assert kwargs["allowed_hosts"] == discovery.CROSSREF_HOSTS
    assert kwargs["parse_json"] is True

    assert report["status"] == "DISCOVERY_COMPLETED"
    assert report["result_count"] == 1
    candidate = report["results"][0]
    assert candidate["doi"] == "10.1234/example.2026"
    assert candidate["year"] == "2026"
    assert candidate["title"] == "Nickel electroplating bath chemistry"
    assert candidate["evidence_status"] == "METADATA_CANDIDATE_NOT_CLAIM_VERIFICATION"
    assert report["metadata_only"] is True
    assert report["claim_support_status"] == "NOT_ASSESSED"
    assert report["factual_verification"] == "NOT_PROVEN"
    assert report["provider_api_calls"] == 0
    assert report["automatic_retries"] == 0
    assert report["network_requests"] == 1


def test_successful_search_is_cached_without_another_network_request(monkeypatch):
    discovery._CACHE.clear()
    discovery._LAST_REQUEST_MONOTONIC = 0.0
    calls = []
    monkeypatch.setattr(
        discovery,
        "_fetch_public_https",
        lambda *a, **k: (calls.append((a, k)) or _crossref_response()),
    )

    first = discovery.discover_crossref_metadata("electroplating adhesion science")
    second = discovery.discover_crossref_metadata("electroplating adhesion science")

    assert first["status"] == "DISCOVERY_COMPLETED"
    assert second["status"] == "CACHE_HIT"
    assert second["cache_hit"] is True
    assert second["network_requests"] == 0
    import hashlib
    import json

    unsigned = {key: value for key, value in second.items() if key != "integrity_sha256"}
    canonical = json.dumps(unsigned, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    assert second["integrity_sha256"] == hashlib.sha256(canonical.encode("utf-8")).hexdigest()
    assert len(calls) == 1


def test_public_query_cooldown_prevents_concurrent_or_rapid_second_request(monkeypatch):
    discovery._CACHE.clear()
    discovery._LAST_REQUEST_MONOTONIC = time.monotonic()
    called = []
    monkeypatch.setattr(discovery, "_fetch_public_https", lambda *a, **k: called.append((a, k)))

    report = discovery.discover_crossref_metadata("nickel strike bath engineering")

    assert report["status"] == "RATE_LIMIT_COOLDOWN"
    assert report["network_requests"] == 0
    assert called == []


def test_crossref_host_allowlist_is_required_for_query_enabled_fetch(monkeypatch):
    with pytest.raises(ValueError, match="QUERY_REQUIRES_HOST_ALLOWLIST"):
        _validate_and_resolve(
            "https://api.crossref.org/works?rows=5",
            allow_query=True,
        )
    with pytest.raises(ValueError, match="HOST_NOT_ALLOWLISTED"):
        _validate_and_resolve(
            "https://attacker.example/works?rows=5",
            allow_query=True,
            allowed_hosts=discovery.CROSSREF_HOSTS,
        )


def test_crossref_public_metadata_candidate_drops_invalid_doi_and_keeps_claim_unverified():
    record = discovery._candidate({
        "DOI": "javascript:alert(1)",
        "title": ["A metadata record"],
        "URL": "javascript:alert(1)",
    })
    assert record is not None
    assert record["doi"] == ""
    assert record["doi_url"] == ""
    assert record["evidence_status"] == "METADATA_CANDIDATE_NOT_CLAIM_VERIFICATION"


def test_crossref_discovery_runs_only_in_the_post_request_auditor_sidecar():
    from pathlib import Path

    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    start = source.index("def _run_council(")
    end = source.index("\ndef _run_hotfix141_abc_harness(", start)
    orchestrator = source[start:end]
    assert "build_independent_auditor_report(" not in orchestrator
    assert "discover_crossref_metadata(" not in orchestrator

    sidecar_start = source.index("def _execute_independent_auditor_sidecar(")
    sidecar_end = source.index("def _start_independent_auditor_sidecar(", sidecar_start)
    sidecar = source[sidecar_start:sidecar_end]
    assert sidecar.index("build_independent_auditor_report(") < sidecar.index("discover_crossref_metadata(")
    assert 'if evidence_topic and int(report.get("participant_count") or 0) > 0' in sidecar

    finalizer_start = source.index("def _finalize_background_request_ui(")
    finalizer_end = source.index("@st.fragment(run_every=1.0)", finalizer_start)
    finalizer = source[finalizer_start:finalizer_end]
    assert finalizer.index("_supabase_persist_completed_chat(chat)") < finalizer.index(
        "_start_independent_auditor_sidecar("
    )
    assert "final_persist_confirmed=final_persist_confirmed is True" in finalizer


def test_crossref_search_is_explicitly_opt_in_and_topic_is_not_injected_into_participant_prompt():
    from pathlib import Path

    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    checkbox_start = source.index("free_evidence_search_enabled = bool(st.checkbox(")
    checkbox_end = source.index("if require_two_provider_test", checkbox_start)
    option = source[checkbox_start:checkbox_end]
    assert 'value=False' in option
    assert 'disabled=save_without_ai or not selected_provider_keys' in option
    assert 'st.text_input(' in option
    assert "لا تدخل بيانات مصنع سرية" in option

    start = source.index("def _run_council(")
    end = source.index("\ndef _run_hotfix141_abc_harness(", start)
    orchestrator = source[start:end]
    participant_prompt_build = orchestrator.index("_participant_prompt_with_source_grounding(")
    participant_dispatch = orchestrator.index("_run_round(")
    assert participant_prompt_build < participant_dispatch
    assert "free_evidence_topic" not in orchestrator[:participant_dispatch]
    assert "discover_crossref_metadata(" not in orchestrator

    sidecar_start = source.index("def _execute_independent_auditor_sidecar(")
    sidecar_end = source.index("def _start_independent_auditor_sidecar(", sidecar_start)
    sidecar = source[sidecar_start:sidecar_end]
    assert "free_evidence_topic" in sidecar
    assert "discover_crossref_metadata(" in sidecar


def test_created_metadata_timestamp_is_not_reported_as_publication_year():
    assert discovery._date_year({
        "created": {"date-parts": [[2026, 5, 12]]},
    }) == ""
    assert discovery._date_year({
        "published-online": {"date-parts": [[2025, 11, 3]]},
        "created": {"date-parts": [[2026, 5, 12]]},
    }) == "2025"

