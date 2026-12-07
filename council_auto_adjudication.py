"""Deterministic, zero-cost automated classification of Council evidence.

This module classifies evidence already present in a Phase 3 dossier. It performs
no model inference, provider/API dispatch, network access, billing probe, or I/O.
Its labels describe evidence patterns, not the truth of the underlying claims.
"""
from __future__ import annotations

import hashlib
import json
import re
from ipaddress import ip_address
from urllib.parse import urlsplit, urlunsplit
from typing import Any


def _items(value: Any) -> list[dict[str, Any]]:
    return [row for row in value if isinstance(row, dict)] if isinstance(value, list) else []


def _providers(rows: Any) -> list[dict[str, str]]:
    unique: dict[tuple[str, str], dict[str, str]] = {}
    for row in _items(rows):
        provider = str(row.get("provider") or row.get("name") or "Provider").strip()[:100]
        seat = str(row.get("seat") or "").strip()[:80]
        unique[(provider.casefold(), seat.casefold())] = {"provider": provider, "seat": seat}
    return [unique[key] for key in sorted(unique)]


def _safe_urls(value: Any) -> list[str]:
    urls = value if isinstance(value, list) else []
    result = []
    for item in urls:
        if not isinstance(item, str):
            continue
        url = item.strip()
        if url.startswith(("https://", "http://")) and url not in result:
            result.append(url[:500])
    return result[:20]


def _inspect_source_url(value: Any) -> dict[str, str]:
    """Inspect a citation URL locally; never resolve DNS or fetch remote content."""
    raw = str(value or "").strip()
    if not raw or len(raw) > 2048:
        return {"url": "", "host": "", "status": "INVALID_URL_REDACTED"}

    try:
        parts = urlsplit(raw)
        scheme = parts.scheme.lower()
        hostname = parts.hostname
        port = parts.port
    except (TypeError, ValueError):
        return {"url": "", "host": "", "status": "INVALID_URL_REDACTED"}

    if scheme not in {"http", "https"} or not hostname:
        return {"url": "", "host": "", "status": "INVALID_URL_REDACTED"}

    try:
        host = hostname.encode("idna").decode("ascii").lower().rstrip(".")
    except (UnicodeError, AttributeError):
        return {"url": "", "host": "", "status": "INVALID_HOSTNAME"}

    if not host:
        return {"url": "", "host": "", "status": "INVALID_HOSTNAME"}

    is_ipv6 = ":" in host
    rendered_host = f"[{host}]" if is_ipv6 else host
    if port is not None:
        rendered_host = f"{rendered_host}:{port}"

    # User-info and URL query/fragment data are never retained in this register.
    path = parts.path or "/"
    if re.search(
        r"(?i)(?:AIza[A-Za-z0-9_-]{20,}|(?:api[_-]?key|access[_-]?token|refresh[_-]?token|token|secret|password|credential|authorization))",
        path,
    ):
        path = "/"
    safe_url = urlunsplit((scheme, rendered_host, path, "", ""))

    status = ""
    if parts.username is not None or parts.password is not None:
        status = "URL_CREDENTIALS_REJECTED"
    else:
        try:
            address = ip_address(host)
        except ValueError:
            address = None

        if address is not None:
            if not address.is_global:
                status = "NON_PUBLIC_IP_LITERAL"
        elif (
            host == "localhost"
            or host.endswith((".localhost", ".local", ".internal", ".test", ".invalid"))
        ):
            status = "NON_PUBLIC_HOST_SUFFIX"
        elif not re.fullmatch(
            r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?(?:\\.[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?)+",
            host,
        ):
            status = "INVALID_HOSTNAME"

    if not status and port is not None and port != (443 if scheme == "https" else 80):
        status = "NONSTANDARD_PORT"
    if not status and scheme == "http":
        status = "INSECURE_HTTP_TRANSPORT"
    if not status:
        status = "HTTPS_URL_SYNTAX_VALID_ONLY"

    return {"url": safe_url, "host": host, "status": status}


def build_source_traceability_register(
    source_index: Any,
    claim_classifications: Any,
) -> dict[str, Any]:
    """Build an offline source-to-claim provenance register with no network access."""
    records: dict[str, dict[str, Any]] = {}
    claim_refs_with_citations: set[str] = set()
    claim_refs_with_sources: set[str] = set()
    status_rank = {
        "HTTPS_URL_SYNTAX_VALID_ONLY": 0,
        "INSECURE_HTTP_TRANSPORT": 1,
        "NONSTANDARD_PORT": 2,
        "NON_PUBLIC_HOST_SUFFIX": 3,
        "NON_PUBLIC_IP_LITERAL": 4,
        "INVALID_HOSTNAME": 5,
        "URL_CREDENTIALS_REJECTED": 6,
        "INVALID_URL_REDACTED": 7,
    }

    def add_source(
        raw_url: Any,
        *,
        attribution: dict[str, Any] | None = None,
        claim_reference: str = "",
    ) -> None:
        inspected = _inspect_source_url(raw_url)
        safe_url = inspected["url"]
        status = inspected["status"]
        key = safe_url or f"{status}:REDACTED"
        source_reference = hashlib.sha256(key.encode("utf-8")).hexdigest()[:24]
        record = records.setdefault(key, {
            "source_reference": source_reference,
            "url": safe_url,
            "host": inspected["host"],
            "status": status,
            "provider_attributions": [],
            "claim_references": [],
        })
        if status_rank.get(status, 99) > status_rank.get(record["status"], 99):
            record["status"] = status

        if isinstance(attribution, dict):
            provider = str(attribution.get("provider") or "").strip()[:100]
            seat = str(attribution.get("seat") or "").strip()[:80]
            try:
                round_no = int(attribution.get("round") or 0)
            except (TypeError, ValueError):
                round_no = 0
            if provider or seat:
                item = {"provider": provider, "seat": seat, "round": max(0, round_no)}
                if item not in record["provider_attributions"]:
                    record["provider_attributions"].append(item)

        if claim_reference and claim_reference not in record["claim_references"]:
            record["claim_references"].append(claim_reference)

    for row in _items(source_index):
        add_source(
            row.get("url"),
            attribution={
                "provider": row.get("provider"),
                "seat": row.get("seat"),
                "round": row.get("round"),
            },
        )

    for claim in _items(claim_classifications):
        claim_reference = str(claim.get("claim_reference") or "").strip()[:80]
        urls = _safe_urls(claim.get("citation_urls"))
        if urls and claim_reference:
            claim_refs_with_citations.add(claim_reference)
        for url in urls:
            add_source(url, claim_reference=claim_reference)
            if claim_reference:
                claim_refs_with_sources.add(claim_reference)

    sources = sorted(
        records.values(),
        key=lambda row: (row["host"], row["url"], row["source_reference"]),
    )[:160]
    for row in sources:
        row["provider_attributions"].sort(
            key=lambda item: (item["provider"].casefold(), item["seat"], item["round"])
        )
        row["claim_references"].sort()

    summary = {
        "unique_source_count": len(sources),
        "unique_host_count": len({row["host"] for row in sources if row["host"]}),
        "https_url_syntax_valid_count": sum(
            row["status"] == "HTTPS_URL_SYNTAX_VALID_ONLY" for row in sources
        ),
        "insecure_http_count": sum(
            row["status"] == "INSECURE_HTTP_TRANSPORT" for row in sources
        ),
        "rejected_or_nonstandard_url_count": sum(
            row["status"] not in {
                "HTTPS_URL_SYNTAX_VALID_ONLY",
                "INSECURE_HTTP_TRANSPORT",
            } for row in sources
        ),
        "provider_attribution_count": sum(
            len(row["provider_attributions"]) for row in sources
        ),
        "claims_with_citation_urls": len(claim_refs_with_citations),
        "claims_with_source_records": len(claim_refs_with_sources),
        "claims_without_citation_urls": sum(
            not _safe_urls(claim.get("citation_urls"))
            for claim in _items(claim_classifications)
        ),
    }

    return _seal({
        "schema": "ai-council-source-traceability/v1",
        "status": "COMPLETED_OFFLINE_TRACEABILITY" if sources else "NO_CITATIONS_CAPTURED",
        "method": "LOCAL_URL_SYNTAX_CHECK_AND_CLAIM_PROVIDER_ATTRIBUTION",
        "summary": summary,
        "sources": sources,
        "content_fetch_performed": False,
        "dns_resolution_performed": False,
        "content_verified": False,
        "factual_verification": "NOT_PERFORMED",
        "network_requests": 0,
        "provider_api_calls": 0,
        "billing_probes": 0,
        "limitations": [
            "يفحص السجل بنية الرابط والنطاق محليًا ويربط الرابط بالمزوّد والمقعد والجولة والادعاء.",
            "لا يجري حل DNS أو فتح الصفحة أو تنزيل محتواها أو التحقق من صحة ما تنقله.",
            "HTTPS_URL_SYNTAX_VALID_ONLY تعني سلامة بنية الرابط فقط، ولا تثبت أن النطاق متاح أو موثوق.",
            "لا يثبت تعدد الاستشهادات أو تكرار النص صحة الادعاء أو الاتفاق الدلالي.",
        ],
    })


def _claim_ref(kind: str, text: str, providers: list[dict[str, str]], rounds: list[int]) -> str:
    canonical = json.dumps(
        {
            "kind": kind,
            "text": text,
            "providers": providers,
            "rounds": rounds,
        },
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    )
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()[:24]


def _claim(
    *,
    kind: str,
    classification: str,
    text: Any,
    provider_rows: Any,
    rounds: Any = None,
    citations: Any = None,
) -> dict[str, Any] | None:
    statement = str(text or "").strip()[:900]
    if not statement:
        return None
    providers = _providers(provider_rows)
    normalized_rounds = sorted({
        int(value) for value in (rounds or [])
        if str(value).strip().lstrip("+-").isdigit() and int(value) > 0
    }) if isinstance(rounds, (list, tuple, set)) else []
    urls = _safe_urls(citations)
    return {
        "claim_reference": _claim_ref(kind, statement, providers, normalized_rounds),
        "evidence_kind": kind,
        "classification": classification,
        "statement_excerpt": statement,
        "provider_count": len(providers),
        "providers": providers,
        "rounds": normalized_rounds,
        "citation_url_count": len(urls),
        "citation_status": "URL_PRESENT_NOT_VERIFIED" if urls else "NO_CITATION_URL_CAPTURED",
        "citation_urls": urls,
    }


def _seal(payload: dict[str, Any]) -> dict[str, Any]:
    canonical = json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return {
        **payload,
        "integrity_sha256": hashlib.sha256(canonical.encode("utf-8")).hexdigest(),
    }


def build_automated_evidence_assessment(
    *,
    evidence_matrix: Any,
    cross_round_comparison: Any,
    provider_results: Any,
    source_index: Any,
) -> dict[str, Any]:
    """Automatically classify exact-text support, unique text, round variation and URL presence."""
    matrix = evidence_matrix if isinstance(evidence_matrix, dict) else {}
    cross = cross_round_comparison if isinstance(cross_round_comparison, dict) else {}
    responses = _items(provider_results)
    successful_count = sum(1 for row in responses if str(row.get("status") or "").upper() == "SUCCESS")
    claims: list[dict[str, Any]] = []

    for row in _items(matrix.get("shared_text_candidates")):
        provider_rows = _items(row.get("providers"))
        providers = _providers(provider_rows)
        classification = (
            "MULTI_PROVIDER_EXACT_TEXT_MATCH"
            if len(providers) >= 2
            else "SINGLE_PROVIDER_TEXT_OBSERVATION"
        )
        record = _claim(
            kind="CROSS_PROVIDER",
            classification=classification,
            text=row.get("text"),
            provider_rows=provider_rows,
            rounds=[item.get("round") for item in provider_rows],
            citations=row.get("citations"),
        )
        if record:
            claims.append(record)

    for row in _items(matrix.get("unique_statements_for_review")):
        provider_rows = [{
            "provider": row.get("provider"),
            "seat": row.get("seat"),
        }]
        record = _claim(
            kind="PROVIDER_UNIQUE",
            classification="SINGLE_PROVIDER_ONLY_NOT_CORROBORATED",
            text=row.get("text"),
            provider_rows=provider_rows,
            rounds=[row.get("round")],
            citations=row.get("citations"),
        )
        if record:
            claims.append(record)

    for comparison in _items(cross.get("comparisons")):
        provider_rows = [{
            "provider": comparison.get("provider"),
            "seat": comparison.get("seat"),
        }]
        for field, round_field in (
            ("current_only_statements", "current_round"),
            ("previous_only_statements", "previous_round"),
        ):
            for row in _items(comparison.get(field)):
                round_value = comparison.get(round_field)
                record = _claim(
                    kind="CROSS_ROUND_VARIATION",
                    classification="ROUND_VARIATION_NOT_SEMANTIC_CONTRADICTION",
                    text=row.get("text"),
                    provider_rows=provider_rows,
                    rounds=[round_value],
                    citations=row.get("citations"),
                )
                if record:
                    claims.append(record)

    # Stable de-duplication: preserve the first source-derived record for a claim ref.
    deduplicated: dict[str, dict[str, Any]] = {}
    for row in claims:
        deduplicated.setdefault(row["claim_reference"], row)
    claims = [deduplicated[key] for key in sorted(deduplicated)][:240]

    exact_matches = sum(
        1 for row in claims
        if row["classification"] == "MULTI_PROVIDER_EXACT_TEXT_MATCH"
    )
    unique_count = sum(1 for row in claims if row["evidence_kind"] == "PROVIDER_UNIQUE")
    round_variations = sum(1 for row in claims if row["evidence_kind"] == "CROSS_ROUND_VARIATION")
    cited_claims = sum(1 for row in claims if row["citation_url_count"] > 0)
    source_rows = _items(source_index)

    if successful_count == 0:
        overall = "INSUFFICIENT_SUCCESSFUL_RESPONSES"
        status = "INSUFFICIENT_EVIDENCE"
    elif exact_matches:
        overall = "EXACT_TEXT_CORROBORATION_PRESENT"
        status = "COMPLETED"
    else:
        overall = "NO_EXACT_CROSS_PROVIDER_CORROBORATION"
        status = "COMPLETED"

    payload = {
        "schema": "ai-council-automated-evidence-assessment/v1",
        "status": status,
        "method": "DETERMINISTIC_ZERO_COST_RULE_ENGINE",
        "automation_completed": successful_count > 0,
        "automatic_evidence_classification": True,
        "manual_review_required": False,
        "human_review_queue_count": 0,
        "overall_classification": overall,
        "summary": {
            "successful_response_count": successful_count,
            "claim_classification_count": len(claims),
            "exact_text_corroboration_count": exact_matches,
            "single_provider_only_count": unique_count,
            "cross_round_variation_count": round_variations,
            "claims_with_citation_urls": cited_claims,
            "source_index_url_count": len(source_rows),
        },
        "claim_classifications": claims,
        "semantic_assessment": "NOT_COMPUTED_NO_SEMANTIC_MODEL",
        "factual_verification": "NOT_PROVEN_NO_EXTERNAL_FACT_CHECK",
        "source_verification": "URL_SYNTAX_AND_ATTRIBUTION_ONLY_NO_NETWORK_FETCH",
        "interpretation_limits": [
            "MULTI_PROVIDER_EXACT_TEXT_MATCH means normalized text recurred; it does not prove semantic agreement or factual truth.",
            "SINGLE_PROVIDER_ONLY means no exact cross-provider text match was found; it does not prove the statement is false.",
            "ROUND_VARIATION records text present in one compared round only; it is not automatically a contradiction.",
            "A citation URL is recorded as present only; the referenced page was not fetched or validated.",
            "This automated stage uses no LLM inference, provider API, network request, local model, or human-review queue.",
        ],
        "safety": {
            "provider_api_calls": 0,
            "network_requests": 0,
            "billing_probes": 0,
            "database_writes": 0,
            "new_message_records": 0,
            "new_request_records": 0,
            "new_round_records": 0,
        },
    }
    return _seal(payload)
