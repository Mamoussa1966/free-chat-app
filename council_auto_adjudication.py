"""Deterministic, zero-cost automated classification of Council evidence.

This module classifies evidence already present in a Phase 3 dossier. It performs
no model inference, provider/API dispatch, network access, billing probe, or I/O.
Its labels describe evidence patterns, not the truth of the underlying claims.
"""
from __future__ import annotations

import hashlib
import json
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
        "source_verification": "URL_PRESENCE_ONLY_NO_NETWORK_FETCH",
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
