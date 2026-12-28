import hashlib
import json
import socket

import pytest

import council_source_verification as source_verification
from council_source_verification import (
    _seal,
    _validate_and_resolve,
    assess_claim_against_source,
    verify_source_claim,
)


def test_phase6_claim_screen_is_a_candidate_not_a_fact_verdict():
    report = assess_claim_against_source(
        "Water boils at 100 degrees Celsius at standard pressure",
        "At standard atmospheric pressure, water boils at 100 degrees Celsius.",
    )
    assert report["classification"] == "SUPPORTING_TEXT_CANDIDATE"
    assert report["token_coverage_percent"] >= 45


def test_phase6_low_overlap_is_not_labelled_false():
    report = assess_claim_against_source(
        "The company acquired the manufacturer in 2024",
        "A different organization released its annual sustainability report.",
    )
    assert report["classification"] == "NO_DIRECT_SUPPORT_FOUND"


def test_phase6_rejects_http_credentials_queries_and_nonstandard_ports():
    for url in (
        "http://example.org/article",
        "https://user:pass@example.org/article",
        "https://example.org/article?token=secret",
        "https://example.org:8443/article",
        "https://127.0.0.1/private",
    ):
        with pytest.raises(ValueError):
            _validate_and_resolve(url)


def test_phase6_rejects_private_dns_resolution(monkeypatch):
    monkeypatch.setattr(
        socket, "getaddrinfo",
        lambda *args, **kwargs: [(socket.AF_INET, socket.SOCK_STREAM, 6, "", ("127.0.0.1", 443))],
    )
    with pytest.raises(ValueError, match="DNS_CONTAINS_NON_PUBLIC_ADDRESS"):
        _validate_and_resolve("https://example.org/article")


def test_phase6_missing_claim_fails_closed_without_network():
    report = verify_source_claim("", "https://example.org/article")
    assert report["status"] == "NOT_RUN_INVALID_CLAIM"
    assert report["network_requests"] == 0
    assert report["provider_api_calls"] == 0
    assert report["factual_verification"] == "NOT_PROVEN"


def test_phase6_seal_is_deterministic():
    payload = {"schema": "phase6-test/v1", "status": "PASS"}
    report = _seal(payload)
    canonical = json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    assert report["integrity_sha256"] == hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def test_query_enabled_resolver_keeps_dns_pinning_and_exact_crossref_host(monkeypatch):
    monkeypatch.setattr(
        socket,
        "getaddrinfo",
        lambda *args, **kwargs: [
            (socket.AF_INET, socket.SOCK_STREAM, 6, "", ("93.184.216.34", 443))
        ],
    )
    host, ip, target, safe_url = _validate_and_resolve(
        "https://api.crossref.org/works?rows=5&query.bibliographic=nickel+bath",
        allow_query=True,
        allowed_hosts={"api.crossref.org"},
    )
    assert host == "api.crossref.org"
    assert ip == "93.184.216.34"
    assert target.startswith("/works?")
    assert "query.bibliographic=" in target
    assert "rows=5" in safe_url



def test_phase6_returns_a_bounded_verbatim_excerpt_from_the_best_local_match_window():
    claim = (
        "Watts nickel bath contains nickel sulfate and boric acid at pH 3.5 to 4.5"
    )
    source_text = (
        "Unrelated opening paragraph. " * 55
        + "The Watts nickel bath contains nickel sulfate and boric acid at pH 3.5 to 4.5 "
          "under the stated operating conditions. "
        + "Unrelated closing paragraph. " * 55
    )

    report = assess_claim_against_source(claim, source_text)
    excerpt = report["evidence_excerpt"]

    assert report["classification"] == "SUPPORTING_TEXT_CANDIDATE"
    assert excerpt["text"]
    assert len(excerpt["text"]) <= 700
    assert source_text[excerpt["char_start"]:excerpt["char_end"]] == excerpt["text"]
    assert {"watts", "nickel", "sulfate", "boric", "acid"}.issubset(set(excerpt["matched_terms"]))
    assert excerpt["method"] == "BOUNDED_LOCAL_TOKEN_OVERLAP_WINDOW/v1"


def test_phase6_no_direct_support_returns_no_fabricated_source_quote():
    report = assess_claim_against_source(
        "Nickel sulfate concentration increases deposition rate substantially",
        "A public document describes the history of marine navigation and shipbuilding.",
    )

    assert report["classification"] == "NO_DIRECT_SUPPORT_FOUND"
    assert report["evidence_excerpt"]["text"] == ""
    assert report["evidence_excerpt"]["char_start"] is None
    assert report["evidence_excerpt"]["char_end"] is None


def test_phase6_verification_hash_binds_quote_to_exact_extracted_source_slice(monkeypatch):
    claim = "Water boils at 100 degrees Celsius at standard pressure"
    source_text = (
        "General reference material. " * 40
        + "At standard atmospheric pressure, water boils at 100 degrees Celsius. "
        + "Additional unrelated reference text. " * 40
    )
    monkeypatch.setattr(
        source_verification,
        "_fetch_public_https",
        lambda url: {"url": url, "text": source_text, "content_sha256": hashlib.sha256(source_text.encode("utf-8")).hexdigest()},
    )

    report = verify_source_claim(claim, "https://example.org/boiling-point")
    excerpt = report["assessment"]["evidence_excerpt"]
    integrity = report["evidence_excerpt_integrity"]

    assert report["status"] == "SOURCE_CONTENT_RETRIEVED"
    assert report["network_requests"] == 1
    assert report["provider_api_calls"] == 0
    assert integrity["source_text_sha256"] == report["extracted_text_sha256"]
    assert integrity["excerpt_sha256"] == hashlib.sha256(excerpt["text"].encode("utf-8")).hexdigest()
    assert integrity["exact_source_slice"] is True
    assert source_text[integrity["source_char_start"]:integrity["source_char_end"]] == excerpt["text"]
    assert report["factual_verification"] == "NOT_PROVEN_REQUIRES_DOMAIN_AND_CONTEXT_REVIEW"
