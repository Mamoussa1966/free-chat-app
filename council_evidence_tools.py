from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
import re

from council_auto_adjudication import (
    build_automated_evidence_assessment,
    build_source_traceability_register,
)
from urllib.parse import urlsplit, urlunsplit
from typing import Any

# Read-only evidence checkpoint recorded from the exact Production merge SHA.
EVIDENCE_BASELINE_SHA = "d242274c74dd6ebeb2664215a100ded3491238be"
EVIDENCE_RECORDED_AT = "2026-12-06T17:38:00+00:00"
EVIDENCE_STALE_AFTER_HOURS = 24
CI_CHECKS = (
    {"name": "AI Council CI", "run": 47680263148, "status": "SUCCESS"},
    {"name": "Mobile UI acceptance", "run": 47680263137, "status": "SUCCESS"},
    {"name": "Voice smoke", "run": 47680263070, "status": "SUCCESS"},
    {"name": "HOTFIX164.15", "run": 47680263049, "status": "SUCCESS"},
    {"name": "HOTFIX164.16", "run": 47680263073, "status": "SUCCESS"},
    {"name": "HOTFIX164.17", "run": 47680263187, "status": "SUCCESS"},
)
ACCOUNT_REPORT = {
    "workflow_run": 47680263060,
    "artifact_id": 16000741982,
    "classification": "PARTIAL_UNVERIFIED",
    "source_sha": EVIDENCE_BASELINE_SHA,
    "summary": (
        "قراءات Cloudflare المرتبطة بالاستخدام/الفوترة والتطابق الحي لإصدار Worker "
        "لا تكفي لإثبات صفر استخدام أو صفر تكلفة."
    ),
}

_SECRET_PATTERNS = (
    re.compile(r"(?i)\bAIza[A-Za-z0-9_-]{20,}\b"),
    re.compile(r"(?i)\b(?:sk|xai)-[A-Za-z0-9._-]{8,}\b"),
    re.compile(r"(?i)\b(?:api[_ -]?key|authorization|x-api-key|x-goog-api-key|secret|token|password|credential)\s*[:=]\s*[^\s,;]+"),
    re.compile(r"(?i)\bbearer\s+[A-Za-z0-9._-]+"),
)


def _strip_url_query_strings(value: str) -> tuple[str, bool]:
    changed = False

    def clean(match: re.Match) -> str:
        nonlocal changed
        raw = match.group(0)
        candidate = raw.rstrip(".,;:!?)]}>'\"")
        suffix = raw[len(candidate):]
        try:
            parts = urlsplit(candidate)
            if parts.scheme.lower() in {"http", "https"} and parts.hostname and (parts.query or parts.fragment):
                changed = True
                return urlunsplit((parts.scheme.lower(), parts.netloc, parts.path or "/", "", "")) + suffix
        except (TypeError, ValueError):
            pass
        return raw

    return re.sub(r"https?://\S+", clean, value, flags=re.IGNORECASE), changed


def redact_sensitive_text(value: Any, *, limit: int = 3000) -> tuple[str, bool]:
    text = str(value or "")
    changed = False
    for pattern in _SECRET_PATTERNS:
        text, count = pattern.subn("[REDACTED]", text)
        changed = changed or bool(count)
    text, urls_changed = _strip_url_query_strings(text)
    changed = changed or urls_changed
    text = text[:max(0, int(limit))]
    return text, changed


def _safe_citation_urls(value: Any) -> list[str]:
    if isinstance(value, str):
        candidates = re.findall(r"https?://\S+", value, flags=re.IGNORECASE)
    elif isinstance(value, (list, tuple)):
        candidates = []
        for item in value:
            if isinstance(item, str):
                candidates.extend(re.findall(r"https?://\S+", item, flags=re.IGNORECASE))
            elif isinstance(item, dict):
                candidates.extend(
                    re.findall(r"https?://\S+", str(item.get("url") or item.get("uri") or ""), flags=re.IGNORECASE)
                )
    else:
        candidates = []

    safe: list[str] = []
    for candidate in candidates:
        candidate = candidate.rstrip(".,;:!?)]}>'\"")
        try:
            parts = urlsplit(candidate)
            if parts.scheme.lower() not in {"http", "https"} or not parts.hostname:
                continue
            if parts.username or parts.password:
                continue
            hostname = parts.hostname.lower()
            if not re.fullmatch(r"[a-z0-9.-]+", hostname):
                continue
            path = parts.path or "/"
            # Never export URL query strings/fragments; they can contain tokens.
            clean = urlunsplit((parts.scheme.lower(), parts.netloc, path, "", ""))
            if any(pattern.search(clean) for pattern in _SECRET_PATTERNS):
                clean = urlunsplit((parts.scheme.lower(), parts.netloc, "/", "", ""))
            if clean not in safe:
                safe.append(clean)
        except (TypeError, ValueError):
            continue
    return safe[:20]


def _split_statements(text: str) -> list[str]:
    chunks = re.split(r"(?<=[.!?؟؛])\s+|\n+", str(text or ""))
    result = []
    for chunk in chunks:
        cleaned, _ = redact_sensitive_text(chunk, limit=900)
        cleaned = cleaned.strip(" \t\r\n-•*")
        if len(cleaned) >= 24:
            result.append(cleaned)
    return result


def _normalize_statement(text: str) -> str:
    folded = str(text or "").casefold().translate(str.maketrans({
        "أ": "ا", "إ": "ا", "آ": "ا", "ى": "ي", "ة": "ه",
    }))
    return re.sub(r"[^\w]+", " ", folded, flags=re.UNICODE).strip()


def build_council_evidence_matrix(results: Any, *, max_statements_per_provider: int = 6) -> dict:
    """Build a conservative text-overlap matrix; never label lexical overlap as semantic agreement."""
    rows = results if isinstance(results, list) else []
    successful = [
        row for row in rows
        if isinstance(row, dict)
        and str(row.get("status") or "").upper() == "SUCCESS"
        and str(row.get("content") or "").strip()
    ]
    statement_groups: dict[str, dict] = {}
    response_rows = []
    seen_by_provider: dict[str, set[str]] = {}

    for row in successful:
        provider = str(row.get("name") or row.get("seat") or "Provider").strip()
        seat = str(row.get("seat") or "")
        model = str(row.get("executed_model") or row.get("model") or "")
        try:
            round_no = int(row.get("round") or 0)
        except (TypeError, ValueError):
            round_no = 0
        provider_identity = f"{provider}|{seat}"
        seen = seen_by_provider.setdefault(provider_identity, set())
        content, was_redacted = redact_sensitive_text(row.get("content"), limit=12000)
        citations = _safe_citation_urls(content)
        statements = []
        for statement in _split_statements(content)[:max(1, int(max_statements_per_provider))]:
            key = _normalize_statement(statement)
            if not key or key in seen:
                continue
            seen.add(key)
            statement_citations = _safe_citation_urls(statement)
            claim_row = {
                "text": statement,
                "provider": provider,
                "seat": seat,
                "round": round_no,
                "citations": statement_citations,
            }
            statements.append(claim_row)
            group = statement_groups.setdefault(key, {"text": statement, "providers": {}, "citations": []})
            group["providers"][provider_identity] = {
                "provider": provider,
                "seat": seat,
                "round": round_no,
            }
            for url in statement_citations:
                if url not in group["citations"]:
                    group["citations"].append(url)
        response_rows.append({
            "provider": provider,
            "seat": seat,
            "model": model,
            "round": round_no,
            "status": "SUCCESS",
            "statements_considered": len(statements),
            "citation_urls": citations,
            "sensitive_text_redacted": was_redacted,
        })

    shared = []
    unique = []
    for group in statement_groups.values():
        providers = sorted(group["providers"].values(), key=lambda item: (item["round"], item["provider"], item["seat"]))
        item = {
            "text": group["text"],
            "provider_count": len(providers),
            "providers": providers,
            "citations": group["citations"][:20],
            "interpretation": "EXACT_NORMALIZED_TEXT_OVERLAP_ONLY",
        }
        if len(providers) >= 2:
            shared.append(item)
        else:
            only = providers[0] if providers else {}
            unique.append({
                "text": group["text"],
                "provider": only.get("provider", ""),
                "seat": only.get("seat", ""),
                "round": only.get("round", 0),
                "citations": group["citations"][:20],
                "interpretation": "UNIQUE_TEXT_REQUIRES_REVIEW_NOT_PROVEN_CONTRADICTION",
            })

    shared.sort(key=lambda item: (-item["provider_count"], item["text"]))
    unique.sort(key=lambda item: (item["round"], item["provider"], item["text"]))
    cited_responses = sum(bool(row["citation_urls"]) for row in response_rows)
    total_responses = len(response_rows)
    coverage = round((cited_responses / total_responses) * 100, 1) if total_responses else 0.0
    return {
        "schema": "council-evidence-matrix/v1",
        "status": "READY" if response_rows else "NO_SUCCESSFUL_RESPONSES",
        "successful_response_count": len(response_rows),
        "response_attribution": response_rows,
        "shared_text_candidates": shared[:30],
        "unique_statements_for_review": unique[:60],
        "source_coverage": {
            "responses_with_url_citations": cited_responses,
            "responses_total": total_responses,
            "coverage_percent": coverage,
        },
        "confidence": {
            "semantic_confidence": "NOT_COMPUTED",
            "reason": "لا يجري النظام استنتاج اتفاق أو تعارض دلالي من تشابه النص وحده.",
        },
        "method_limit": (
            "التطابق هنا حرفي بعد تطبيع بسيط للمسافات وبعض أحرف العربية؛ "
            "والعبارات المنفردة ليست تناقضًا مثبتًا. يجب مراجعة الادعاءات والمصادر."
        ),
    }


def build_dispatch_preflight(
    seat_rows: Any,
    selected_provider_keys: Any = (),
    *,
    captured_at: str | None = None,
) -> dict:
    """Summarize a local allowlist snapshot without network, provider or billing calls."""
    rows = seat_rows if isinstance(seat_rows, list) else []
    selected = list(dict.fromkeys(str(key).strip() for key in (selected_provider_keys or ()) if str(key).strip()))
    normalized = []
    eligible_keys = set()
    for row in rows:
        if not isinstance(row, dict):
            continue
        key = str(row.get("key") or "").strip()
        if not key:
            continue
        models = [str(model).strip() for model in (row.get("candidate_models") or []) if str(model).strip()]
        block_reason = str(row.get("block_reason") or "").strip()
        eligible = bool(models) and not block_reason
        if eligible:
            eligible_keys.add(key)
        normalized.append({
            "key": key,
            "name": str(row.get("name") or key),
            "seat": row.get("room_slot"),
            "eligible": eligible,
            "candidate_models": models[:10],
            "block_reason": block_reason or ("" if eligible else "NO_APPROVED_FREE_MODEL_CANDIDATE"),
        })
    blocked_selected = [key for key in selected if key not in eligible_keys]
    return {
        "schema": "zero-cost-dispatch-preflight/v1",
        "captured_at": captured_at or datetime.now(timezone.utc).isoformat(),
        "eligible_seats": [row for row in normalized if row["eligible"]],
        "blocked_seats": [row for row in normalized if not row["eligible"]],
        "selected_provider_keys": selected,
        "blocked_selected_provider_keys": blocked_selected,
        "readiness": (
            "NO_PROVIDER_SELECTED" if not selected
            else "BLOCKED" if blocked_selected
            else "PREFLIGHT_CLEAR_EXISTING_DISPATCH_GATE_STILL_AUTHORITATIVE"
        ),
        "provider_api_calls": 0,
        "network_requests": 0,
        "billing_probes": 0,
        "external_billing_plan": "NOT_VERIFIED_BY_LOCAL_PREFLIGHT",
        "execution_authority": "EXISTING_DISPATCH_TIME_POLICY_ONLY",
    }


def _parse_datetime(value: Any) -> datetime | None:
    try:
        parsed = datetime.fromisoformat(str(value or "").replace("Z", "+00:00"))
        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=timezone.utc)
        return parsed.astimezone(timezone.utc)
    except (TypeError, ValueError, OverflowError):
        return None


def build_operational_evidence_cockpit(
    runtime_commit: str,
    runtime_commit_proven: bool,
    runtime_attestation: Any,
    release_identity: Any,
    *,
    now: datetime | None = None,
) -> dict:
    """Bind recorded CI/account evidence to its exact SHA and surface freshness separately."""
    now_utc = (now or datetime.now(timezone.utc)).astimezone(timezone.utc)
    runtime_sha = str(runtime_commit or "").strip().lower()
    source_match = bool(runtime_commit_proven and runtime_sha == EVIDENCE_BASELINE_SHA)
    recorded_at = _parse_datetime(EVIDENCE_RECORDED_AT)
    age_hours = max(0.0, (now_utc - recorded_at).total_seconds() / 3600.0) if recorded_at else None
    evidence_stale = age_hours is None or age_hours > EVIDENCE_STALE_AFTER_HOURS
    attestation = runtime_attestation if isinstance(runtime_attestation, dict) else {}
    release = release_identity if isinstance(release_identity, dict) else {}
    process_started = _parse_datetime(attestation.get("process_started_at_utc"))
    process_age_minutes = (
        round(max(0.0, (now_utc - process_started).total_seconds() / 60.0), 1)
        if process_started else None
    )
    return {
        "schema": "operational-evidence-cockpit/v1",
        "generated_at": now_utc.isoformat(),
        "runtime": {
            "sha": runtime_sha or "NOT_PROVEN",
            "proven": bool(runtime_commit_proven),
            "matches_evidence_baseline": source_match,
            "process_id": attestation.get("process_id"),
            "process_started_at_utc": attestation.get("process_started_at_utc"),
            "process_age_minutes": process_age_minutes,
            "release_identity_gate": str(release.get("gate") or "NOT_PROVEN"),
        },
        "production_ci": {
            "source_sha": EVIDENCE_BASELINE_SHA,
            "status": "PASS_EXACT_SHA" if source_match else "NOT_BOUND_TO_CURRENT_RUNTIME",
            "checks": [dict(item) for item in CI_CHECKS],
        },
        "cloudflare_account_evidence": {
            **ACCOUNT_REPORT,
            "recorded_at": EVIDENCE_RECORDED_AT,
            "age_hours": round(age_hours, 2) if age_hours is not None else None,
            "freshness": "STALE" if evidence_stale else "WITHIN_24H",
            "source_binding": "EXACT_SHA" if source_match else "NOT_BOUND_TO_CURRENT_RUNTIME",
            "classification": ACCOUNT_REPORT["classification"],
            "freshness_status": "STALE" if evidence_stale else "WITHIN_24H",
            "zero_cost_proven": False,
        },
        "owner_decisions": {
            "public_beta": "PUBLIC BETA — GO",
            "g9": "CLOSED — PASS WITH RECORDED RESIDUALS",
            "note": "قرار المالك منفصل عن اكتمال أدلة الحساب والفوترة.",
        },
        "safety": {
            "provider_api_calls": 0,
            "cloudflare_api_calls": 0,
            "database_writes": 0,
            "secrets_or_billing_changed": False,
        },
    }


def _request_messages(chat: dict, request_id: str) -> list[dict]:
    rows = []
    for source in (chat.get("messages"), (chat.get("conversation_record") or {}).get("messages")):
        if not isinstance(source, list):
            continue
        for row in source:
            if (
                isinstance(row, dict)
                and str(row.get("request_id") or "") == request_id
                and str(row.get("role") or "").lower() == "user"
            ):
                rows.append(row)
    return rows


def build_safe_decision_record(chat: Any, request_id: str, *, now: datetime | None = None) -> dict:
    """Build a secret-redacted, allowlisted export for one existing Request only."""
    live = chat if isinstance(chat, dict) else {}
    rid = str(request_id or "").strip()
    canonical = live.get("conversation_record") if isinstance(live.get("conversation_record"), dict) else {}
    canonical_requests = canonical.get("requests") if isinstance(canonical.get("requests"), list) else []
    runtime_requests = live.get("request_records") if isinstance(live.get("request_records"), list) else []
    request_rows = [row for row in (runtime_requests + canonical_requests) if isinstance(row, dict) and str(row.get("request_id") or "") == rid]
    request_row = next((row for row in reversed(request_rows) if row.get("results") is not None), request_rows[-1] if request_rows else {})
    messages = _request_messages(live, rid)
    prompt_source = str((messages[0] if messages else {}).get("content") or "")
    safe_prompt, prompt_redacted = redact_sensitive_text(prompt_source, limit=12000)
    raw_results = request_row.get("results") if isinstance(request_row.get("results"), list) else []
    provider_results = []
    citation_urls = []
    redactions_applied = prompt_redacted
    for row in raw_results:
        if not isinstance(row, dict):
            continue
        status = str(row.get("status") or "UNKNOWN").upper()
        content, content_redacted = redact_sensitive_text(row.get("content") if status == "SUCCESS" else "", limit=3500)
        redactions_applied = redactions_applied or content_redacted
        citations = _safe_citation_urls(row.get("citations") or row.get("sources") or [])
        for url in _safe_citation_urls(content):
            if url not in citations:
                citations.append(url)
        for url in citations:
            if url not in citation_urls:
                citation_urls.append(url)
        try:
            round_no = int(row.get("round") or 0)
        except (TypeError, ValueError):
            round_no = 0
        provider_results.append({
            "round": round_no,
            "provider": str(row.get("name") or row.get("seat") or "Provider"),
            "seat": str(row.get("seat") or ""),
            "model": str(row.get("executed_model") or row.get("model") or ""),
            "status": status,
            "answer_redacted_excerpt": content,
            "citations": citations[:20],
        })
    provider_results.sort(key=lambda item: (item["round"], item["seat"], item["provider"]))
    round_order = []
    for item in provider_results:
        round_no = item["round"]
        round_row = next((entry for entry in round_order if entry["round"] == round_no), None)
        if round_row is None:
            round_row = {"round": round_no, "providers_in_seat_order": []}
            round_order.append(round_row)
        attribution = {
            "provider": item["provider"],
            "seat": item["seat"],
            "model": item["model"],
            "status": item["status"],
        }
        if attribution not in round_row["providers_in_seat_order"]:
            round_row["providers_in_seat_order"].append(attribution)
    record = {
        "schema": "ai-council-decision-record/v1",
        "exported_at": (now or datetime.now(timezone.utc)).astimezone(timezone.utc).isoformat(),
        "authoritative_source": "EXISTING_APPLICATION_OWNED_REQUEST_AND_RESULT_RECORDS",
        "request_reference_sha256": hashlib.sha256(rid.encode("utf-8")).hexdigest()[:24] if rid else "",
        "user_prompt_redacted": safe_prompt,
        "round_order": round_order,
        "provider_results": provider_results,
        "source_citations": citation_urls[:40],
        "redactions_applied": bool(redactions_applied),
        "excluded_fields": [
            "credentials", "API keys", "passwords", "tokens", "cookies",
            "raw Bridge IDs/values", "raw runtime HTTP payloads", "raw request IDs",
        ],
        "limitations": [
            "يحتوي التصدير على مقتطفات إجابات منقحة، لا أجسام طلبات HTTP الخام.",
            "الروابط المقتبسة أزيلت منها query strings وfragments احتياطًا.",
            "بصمة SHA-256 تثبت سلامة هذا الملف بعد إنشائه ولا تثبت صحة الادعاءات داخله.",
        ],
    }
    canonical_json = json.dumps(record, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    record["integrity_sha256"] = hashlib.sha256(canonical_json.encode("utf-8")).hexdigest()
    return record


def serialize_safe_decision_record(record: Any) -> str:
    safe_record = record if isinstance(record, dict) else {}
    return json.dumps(safe_record, ensure_ascii=False, indent=2, sort_keys=True)


def build_cross_round_comparison(results: Any, *, max_statements_per_provider: int = 24) -> dict:
    """Compare a provider's exact normalized statements across its recorded rounds.

    This is a lexical evidence aid only. It does not infer semantic stability,
    factual correctness, agreement, or contradiction and performs no I/O.
    """
    rows = results if isinstance(results, list) else []
    observations: dict[tuple[str, str, int], dict[str, Any]] = {}
    provider_labels: dict[tuple[str, str], tuple[str, str]] = {}
    for row in rows:
        if not isinstance(row, dict) or str(row.get("status") or "").upper() != "SUCCESS":
            continue
        provider = str(row.get("name") or row.get("seat") or "Provider").strip() or "Provider"
        seat = str(row.get("seat") or "").strip()
        try:
            round_no = int(row.get("round") or 0)
        except (TypeError, ValueError):
            continue
        if round_no <= 0:
            continue
        identity = (provider.casefold(), seat.casefold())
        provider_labels.setdefault(identity, (provider, seat))
        bucket = observations.setdefault((identity[0], identity[1], round_no), {
            "provider": provider, "seat": seat, "round": round_no, "statements": {},
        })
        content, _ = redact_sensitive_text(row.get("content"), limit=12000)
        for statement in _split_statements(content)[:max(1, int(max_statements_per_provider))]:
            normalized = _normalize_statement(statement)
            if not normalized:
                continue
            citation_urls = _safe_citation_urls(statement)
            existing = bucket["statements"].get(normalized)
            if existing is None:
                bucket["statements"][normalized] = {"text": statement, "citations": citation_urls}
            else:
                for url in citation_urls:
                    if url not in existing["citations"]:
                        existing["citations"].append(url)

    by_provider: dict[tuple[str, str], list[dict[str, Any]]] = {}
    for (provider_key, seat_key, _round_no), observation in observations.items():
        by_provider.setdefault((provider_key, seat_key), []).append(observation)

    comparisons = []
    summaries = []
    for identity, provider_observations in sorted(by_provider.items(), key=lambda item: item[0]):
        provider_observations.sort(key=lambda item: item["round"])
        provider, seat = provider_labels[identity]
        for observation in provider_observations:
            summaries.append({
                "provider": provider,
                "seat": seat,
                "round": observation["round"],
                "unique_normalized_statements": len(observation["statements"]),
            })
        for previous, current in zip(provider_observations, provider_observations[1:]):
            previous_map = previous["statements"]
            current_map = current["statements"]
            previous_keys = set(previous_map)
            current_keys = set(current_map)
            shared_keys = previous_keys & current_keys
            current_only_keys = current_keys - previous_keys
            previous_only_keys = previous_keys - current_keys
            union_count = len(previous_keys | current_keys)
            overlap = round((len(shared_keys) / union_count) * 100, 1) if union_count else 0.0
            comparisons.append({
                "provider": provider,
                "seat": seat,
                "previous_round": previous["round"],
                "current_round": current["round"],
                "round_gap": current["round"] - previous["round"],
                "shared_count": len(shared_keys),
                "current_only_count": len(current_only_keys),
                "previous_only_count": len(previous_only_keys),
                "overlap_percent": overlap,
                "shared_statements": [previous_map[key] for key in sorted(shared_keys)][:24],
                "current_only_statements": [current_map[key] for key in sorted(current_only_keys)][:24],
                "previous_only_statements": [previous_map[key] for key in sorted(previous_only_keys)][:24],
                "interpretation": "EXACT_NORMALIZED_TEXT_OVERLAP_ONLY",
                "semantic_stability": "NOT_COMPUTED",
            })
    return {
        "schema": "council-cross-round-comparison/v1",
        "status": "READY" if comparisons else "INSUFFICIENT_ROUNDS",
        "round_summaries": summaries[:120],
        "comparisons": comparisons[:60],
        "compared_provider_count": len({(item["provider"], item["seat"]) for item in comparisons}),
        "semantic_comparison": "NOT_COMPUTED",
        "interpretation": "EXACT_NORMALIZED_TEXT_OVERLAP_ONLY",
        "provider_api_calls": 0,
        "network_requests": 0,
        "billing_probes": 0,
        "new_request_records": 0,
        "new_round_records": 0,
        "method_limit": (
            "تقارن الأداة العبارات المتطابقة نصيًا بعد تطبيع بسيط فقط، وبين الجولات المتاحة لكل مقعد. "
            "لا تستنتج ثبات المعنى أو صحة المعلومة أو الاتفاق أو التناقض."
        ),
    }


_MATERIAL_CLAIM_TYPES = {
    "NUMERIC_THRESHOLD",
    "UNIT_OR_BASIS",
    "CHEMICAL_FORMULA_OR_SPECIES",
    "EQUATION_OR_NAMED_RELATION",
    "STANDARD_OR_TEST_METHOD",
    "CAUSAL_OR_PROCESS_ASSERTION",
}
_MATERIAL_CLAIM_ID_RE = re.compile(r"^[0-9a-f]{24}$")
_MATERIAL_RESPONSE_SHA_RE = re.compile(r"^[0-9a-f]{64}$")


def _safe_material_claim_ledger(record: Any, request_id: str) -> dict[str, Any] | None:
    """Expose only bounded claim rows that bind to this Request's saved Auditor sources."""
    if not isinstance(record, dict):
        return None
    auditor = record.get("independent_auditor")
    if not isinstance(auditor, dict):
        synthesis = record.get("synthesis")
        auditor = synthesis.get("independent_auditor") if isinstance(synthesis, dict) else None
    if not isinstance(auditor, dict):
        return None
    ledger = auditor.get("material_claim_ledger")
    if not isinstance(ledger, dict) or ledger.get("schema") != "ai-council-material-claim-ledger/v1":
        return None
    if str(ledger.get("request_id") or "").strip() != request_id:
        return None

    source_map: dict[str, dict[str, Any]] = {}
    for source in auditor.get("source_manifest", []) if isinstance(auditor.get("source_manifest"), list) else []:
        if not isinstance(source, dict):
            continue
        source_id = str(source.get("source_id") or "").strip()[:40]
        digest = str(source.get("response_sha256") or "").strip().lower()
        try:
            source_round = int(source.get("round") or 0)
            source_chars = int(source.get("content_chars") or 0)
        except (TypeError, ValueError):
            continue
        if source_id and _MATERIAL_RESPONSE_SHA_RE.fullmatch(digest) and source_round > 0 and source_chars >= 0:
            source_map[source_id] = {
                "provider": str(source.get("provider") or "")[:100],
                "seat_key": str(source.get("seat_key") or "")[:80],
                "round": source_round,
                "response_sha256": digest,
                "content_chars": source_chars,
            }

    claims: list[dict[str, Any]] = []
    raw_claims = ledger.get("claims") if isinstance(ledger.get("claims"), list) else []
    for raw in raw_claims[:160]:
        if not isinstance(raw, dict):
            continue
        claim_id = str(raw.get("claim_id") or "").strip().lower()
        source_id = str(raw.get("source_id") or "").strip()[:40]
        if not _MATERIAL_CLAIM_ID_RE.fullmatch(claim_id):
            continue
        if str(raw.get("request_id") or "").strip() != request_id:
            continue
        claim_type = str(raw.get("claim_type") or "").strip()
        if claim_type not in _MATERIAL_CLAIM_TYPES:
            continue
        source = source_map.get(source_id)
        if not source:
            continue
        response_sha = str(raw.get("response_sha256") or "").strip().lower()
        seat = str(raw.get("seat_key") or "").strip()[:80]
        provider = str(raw.get("provider") or "").strip()[:100]
        try:
            round_no = int(raw.get("round") or 0)
            start = int(raw.get("source_char_start"))
            end = int(raw.get("source_char_end"))
        except (TypeError, ValueError):
            continue
        if (
            response_sha != source["response_sha256"]
            or seat != source["seat_key"]
            or provider != source["provider"]
            or round_no != source["round"]
            or start < 0
            or end <= start
            or end > source["content_chars"]
        ):
            continue
        excerpt, _ = redact_sensitive_text(raw.get("claim_excerpt"), limit=300)
        matched, _ = redact_sensitive_text(raw.get("matched_text"), limit=160)
        if len(excerpt.strip()) < 12:
            continue
        extracted_raw = raw.get("extracted_value") if isinstance(raw.get("extracted_value"), dict) else {}
        extracted: dict[str, Any] = {}
        for key in (
            "value", "upper_value", "ratio_denominator", "operator", "range_separator",
            "unit", "parameter_hint", "formula_or_species", "equation_or_named_relation",
            "standard_or_method", "basis_phrase", "relationship_marker",
        ):
            value = extracted_raw.get(key)
            if isinstance(value, str):
                extracted[key], _ = redact_sensitive_text(value, limit=140)
        nearby = extracted_raw.get("nearby_units")
        if isinstance(nearby, list):
            extracted["nearby_units"] = [
                redact_sensitive_text(item, limit=60)[0]
                for item in nearby[:6] if isinstance(item, str)
            ]
        dimensions = raw.get("claim_dimensions") if isinstance(raw.get("claim_dimensions"), list) else []
        claims.append({
            "claim_id": claim_id,
            "request_reference_sha256": hashlib.sha256(request_id.encode("utf-8")).hexdigest()[:24],
            "round": round_no,
            "source_id": source_id,
            "provider": provider,
            "seat_key": seat,
            "claim_type": claim_type,
            "claim_dimensions": [
                str(item)[:60] for item in dimensions[:4] if isinstance(item, str)
            ],
            "claim_excerpt": excerpt,
            "matched_text": matched,
            "source_char_start": start,
            "source_char_end": end,
            "response_sha256": response_sha,
            "extracted_value": extracted,
            "verification_status": "NOT_VERIFIED",
            "review_status": "REQUIRES_SOURCE_REVIEW",
            "evidence_status": "NO_SOURCE_ATTACHED",
            "extraction_status": "PATTERN_MATCH_ONLY",
        })
    if not claims:
        return None
    counts: dict[str, int] = {}
    for claim in claims:
        claim_type = claim["claim_type"]
        counts[claim_type] = counts.get(claim_type, 0) + 1
    return {
        "schema": "ai-council-material-claim-ledger/v1",
        "status": "CLAIMS_EXTRACTED_REQUIRING_SOURCE_REVIEW",
        "request_reference_sha256": hashlib.sha256(request_id.encode("utf-8")).hexdigest()[:24],
        "claim_count": len(claims),
        "counts_by_type": counts,
        "claims": claims,
        "verification_status": "NOT_VERIFIED",
        "review_status": "REQUIRES_SOURCE_REVIEW",
        "evidence_status": "NO_SOURCE_ATTACHED",
        "network_requests": 0,
        "provider_api_calls": 0,
        "database_writes": 0,
        "participant_outputs_modified": False,
        "limitation": "Bounded allowlisted claim rows cross-checked against the saved Auditor source manifest; no claim is treated as fact.",
    }


def build_request_history_index(
    chat: Any,
    *,
    max_entries: int = 50,
    include_material_claim_ledger: bool = False,
) -> list[dict[str, Any]]:
    """Create a read-only, redacted index of existing Request records in one chat."""
    live = chat if isinstance(chat, dict) else {}
    canonical = live.get("conversation_record") if isinstance(live.get("conversation_record"), dict) else {}
    sources = (
        live.get("request_records") if isinstance(live.get("request_records"), list) else [],
        canonical.get("requests") if isinstance(canonical.get("requests"), list) else [],
    )
    selected: dict[str, dict[str, Any]] = {}
    insertion_order: list[str] = []
    for source in sources:
        for raw in source:
            if not isinstance(raw, dict):
                continue
            request_id = str(raw.get("request_id") or "").strip()
            if not request_id:
                continue
            results = raw.get("results") if isinstance(raw.get("results"), list) else []
            score = (100000 if isinstance(raw.get("results"), list) else 0) + len(results) * 100
            score += sum(1 for key in ("created_at", "state", "canonical_request_ordinal", "rounds_executed") if raw.get(key) not in (None, "", [], {}))
            previous = selected.get(request_id)
            if previous is None:
                insertion_order.append(request_id)
                selected[request_id] = {"score": score, "record": dict(raw)}
            elif score > previous["score"]:
                merged = dict(previous["record"])
                merged.update(raw)
                selected[request_id] = {"score": score, "record": merged}
            else:
                merged = dict(raw)
                merged.update(previous["record"])
                selected[request_id] = {"score": previous["score"], "record": merged}

    entries = []
    for position, request_id in enumerate(insertion_order, start=1):
        record = selected[request_id]["record"]
        raw_results = record.get("results") if isinstance(record.get("results"), list) else []
        valid_results = [item for item in raw_results if isinstance(item, dict)]
        successful = [item for item in valid_results if str(item.get("status") or "").upper() == "SUCCESS"]
        providers = sorted({str(item.get("name") or item.get("seat") or "Provider").strip() for item in valid_results if str(item.get("name") or item.get("seat") or "").strip()})
        rounds = sorted({
            int(item.get("round") or 0) for item in valid_results
            if str(item.get("round") or "").strip() and str(item.get("round") or "").lstrip("+-").isdigit() and int(item.get("round") or 0) > 0
        })
        messages = _request_messages(live, request_id)
        prompt_source = str((messages[0] if messages else {}).get("content") or "")
        safe_prompt, _ = redact_sensitive_text(prompt_source, limit=12000)
        excerpt = re.sub(r"\s+", " ", safe_prompt).strip()[:140]
        if not excerpt:
            excerpt = "نص الطلب غير متاح في السجل"
        raw_ordinal = record.get("canonical_request_ordinal")
        try:
            ordinal = int(raw_ordinal) if raw_ordinal is not None else position
        except (TypeError, ValueError):
            ordinal = position
        entry = {
            "request_id": request_id,
            "ordinal": max(1, ordinal),
            "request_reference_sha256": hashlib.sha256(request_id.encode("utf-8")).hexdigest()[:16],
            "created_at": str(record.get("created_at") or ""),
            "state": str(record.get("state") or "RECORDED").upper(),
            "prompt_excerpt": excerpt,
            "result_count": len(valid_results),
            "success_count": len(successful),
            "rounds": rounds,
            "providers": providers[:20],
            "available_for_export": True,
            "results": valid_results,
        }
        if include_material_claim_ledger:
            material_ledger = _safe_material_claim_ledger(record, request_id)
            if material_ledger:
                entry["material_claim_ledger"] = material_ledger
        entries.append(entry)
    entries.sort(key=lambda item: (item["ordinal"], item["created_at"]))
    return entries[-max(1, int(max_entries)):]


def _seal_evidence_dossier(payload: dict[str, Any]) -> dict[str, Any]:
    """Attach a deterministic SHA-256 integrity digest to an allowlisted dossier."""
    canonical = json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return {**payload, "integrity_sha256": hashlib.sha256(canonical.encode("utf-8")).hexdigest()}


def build_request_evidence_dossier(
    chat: Any,
    request_id: str,
    *,
    now: datetime | None = None,
) -> dict[str, Any]:
    """Build a read-only Phase 3 dossier plus Phase 4 automatic evidence classification."""
    live = chat if isinstance(chat, dict) else {}
    rid = str(request_id or "").strip()
    reference_sha = hashlib.sha256(rid.encode("utf-8")).hexdigest()[:24] if rid else ""
    selected = next(
        (
            entry for entry in build_request_history_index(
                live, include_material_claim_ledger=True
            )
            if str(entry.get("request_id") or "") == rid
        ),
        None,
    )
    if selected is None:
        return _seal_evidence_dossier({
            "schema": "ai-council-integrated-evidence-dossier/v2",
            "status": "REQUEST_NOT_FOUND",
            "authoritative_source": "EXISTING_APPLICATION_OWNED_REQUEST_RECORDS_ONLY",
            "request_reference_sha256": reference_sha,
            "decision_readiness": "NOT_AVAILABLE",
            "automated_assessment": {
                "schema": "ai-council-automated-evidence-assessment/v1",
                "status": "NOT_RUN_REQUEST_NOT_FOUND",
                "automation_completed": False,
                "automatic_evidence_classification": True,
                "manual_review_required": False,
                "human_review_queue_count": 0,
                "claim_classifications": [],
                "safety": {
                    "provider_api_calls": 0,
                    "network_requests": 0,
                    "billing_probes": 0,
                    "database_writes": 0,
                    "new_message_records": 0,
                    "new_request_records": 0,
                    "new_round_records": 0,
                },
            },
            "safety": {
                "provider_api_calls": 0,
                "network_requests": 0,
                "billing_probes": 0,
                "database_writes": 0,
                "new_message_records": 0,
                "new_request_records": 0,
                "new_round_records": 0,
            },
            "limitations": [
                "لم يُعثر على Request قائم مطابق؛ لم يُستخدم أي طلب بديل.",
                "لم تُنفذ أي عملية قراءة خارجية أو تغيير في السجل.",
            ],
        })

    results = selected.get("results") if isinstance(selected.get("results"), list) else []
    decision_record = build_safe_decision_record(live, rid, now=now)
    evidence_matrix = build_council_evidence_matrix(results)
    cross_round = build_cross_round_comparison(results)

    source_index: list[dict[str, Any]] = []
    source_seen: set[tuple[str, str, str, int]] = set()
    for response in decision_record.get("provider_results", []):
        provider = str(response.get("provider") or "")
        seat = str(response.get("seat") or "")
        try:
            round_no = int(response.get("round") or 0)
        except (TypeError, ValueError):
            round_no = 0
        for url in response.get("citations", []):
            for safe_url in _safe_citation_urls(url):
                key = (safe_url, provider, seat, round_no)
                if key in source_seen:
                    continue
                source_seen.add(key)
                source_index.append({
                    "url": safe_url,
                    "provider": provider,
                    "seat": seat,
                    "round": round_no,
                })
    source_index.sort(key=lambda item: (item["provider"], item["seat"], item["round"], item["url"]))
    provider_results = decision_record.get("provider_results", [])
    successful_count = sum(1 for row in provider_results if row.get("status") == "SUCCESS")
    source_coverage = evidence_matrix.get("source_coverage", {})
    automated_assessment = build_automated_evidence_assessment(
        evidence_matrix=evidence_matrix,
        cross_round_comparison=cross_round,
        provider_results=provider_results,
        source_index=source_index,
    )
    source_traceability = build_source_traceability_register(
        source_index,
        automated_assessment.get("claim_classifications", []),
    )
    source_traceability_summary = source_traceability.get("summary", {})
    automated_summary = automated_assessment.get("summary", {})

    payload = {
        "schema": "ai-council-integrated-evidence-dossier/v2",
        "status": "READY" if successful_count else "INSUFFICIENT_SUCCESSFUL_RESPONSES",
        "generated_at": (now or datetime.now(timezone.utc)).astimezone(timezone.utc).isoformat(),
        "authoritative_source": "EXISTING_APPLICATION_OWNED_REQUEST_RECORDS_ONLY",
        "request_reference_sha256": reference_sha or decision_record.get("request_reference_sha256", ""),
        "request_summary": {
            "ordinal": selected.get("ordinal"),
            "state": selected.get("state"),
            "created_at": selected.get("created_at"),
            "rounds": list(selected.get("rounds") or []),
        },
        "evidence_summary": {
            "response_count": len(provider_results),
            "successful_response_count": successful_count,
            "non_successful_response_count": len(provider_results) - successful_count,
            "shared_exact_text_candidate_count": len(evidence_matrix.get("shared_text_candidates", [])),
            "unique_statement_candidate_count": len(evidence_matrix.get("unique_statements_for_review", [])),
            "cross_round_comparison_count": len(cross_round.get("comparisons", [])),
            "automated_classification_count": automated_summary.get("claim_classification_count", 0),
            "exact_text_corroboration_count": automated_summary.get("exact_text_corroboration_count", 0),
            "single_provider_only_count": automated_summary.get("single_provider_only_count", 0),
            "cross_round_variation_count": automated_summary.get("cross_round_variation_count", 0),
            "source_url_count": len(source_index),
            "responses_with_url_citations": source_coverage.get("responses_with_url_citations", 0),
            "responses_total_for_source_coverage": source_coverage.get("responses_total", 0),
            "source_coverage_percent": source_coverage.get("coverage_percent", 0.0),
            "traceable_source_count": source_traceability_summary.get("unique_source_count", 0),
            "traceable_source_host_count": source_traceability_summary.get("unique_host_count", 0),
            "https_url_syntax_valid_count": source_traceability_summary.get("https_url_syntax_valid_count", 0),
            "claims_with_citation_urls": source_traceability_summary.get("claims_with_citation_urls", 0),
            "material_claim_count": int(
                (selected.get("material_claim_ledger") or {}).get("claim_count") or 0
            ),
        },
        "decision_readiness": (
            "AUTOMATED_EVIDENCE_CLASSIFICATION_COMPLETE"
            if successful_count else "INSUFFICIENT_EVIDENCE"
        ),
        "automated_assessment": automated_assessment,
        "material_claim_ledger": selected.get("material_claim_ledger"),
        "source_traceability": source_traceability,
        "semantic_assessment": automated_assessment.get("semantic_assessment", "NOT_COMPUTED"),
        "factual_verification": automated_assessment.get("factual_verification", "NOT_PROVEN"),
        "source_verification": automated_assessment.get("source_verification", "NOT_PERFORMED"),
        "decision_record": decision_record,
        "evidence_matrix": evidence_matrix,
        "cross_round_comparison": cross_round,
        "source_index": source_index[:160],
        "safety": {
            "provider_api_calls": 0,
            "network_requests": 0,
            "billing_probes": 0,
            "database_writes": 0,
            "new_message_records": 0,
            "new_request_records": 0,
            "new_round_records": 0,
        },
        "limitations": [
            "المرحلة الرابعة تصنف أنماط الأدلة آليًا بقواعد حتمية دون مراجعة بشرية أو استدعاء نموذج.",
            "التطابق النصي بين مزودين يثبت تكرار الصياغة بعد التطبيع فقط، ولا يثبت صحة المعلومة أو الاتفاق الدلالي.",
            "النص المنفرد أو المتغير بين الجولات لا يُصنف تلقائيًا على أنه خطأ أو تناقض.",
            "المرحلة الخامسة تربط الروابط بالادعاءات والمزوّدين وتفحص بنيتها محليًا فقط، دون DNS أو طلب شبكة.",
            "وجود رابط HTTPS سليم البنية لا يثبت إتاحة النطاق أو موثوقيته أو صحة محتواه.",
            "التحقق الواقعي والدلالي يظل غير منفذ؛ لا يُرفع أي ادعاء إلى PASS بسبب سجل التتبع.",
            "التحقق الدلالي والواقعي المستقل يتطلب محركًا أو مصادر خارجية غير مستخدمة في هذا المسار الصفري التكلفة.",
        ],
    }
    return _seal_evidence_dossier(payload)
