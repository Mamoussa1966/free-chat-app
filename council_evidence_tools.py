from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
import re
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
        candidate = raw.rstrip(".,;:!?")
        suffix = raw[len(candidate):]
        try:
            parts = urlsplit(candidate)
            if parts.scheme.lower() in {"http", "https"} and parts.hostname and (parts.query or parts.fragment):
                changed = True
                return urlunsplit((parts.scheme.lower(), parts.netloc, parts.path or "/", "", "")) + suffix
        except (TypeError, ValueError):
            pass
        return raw

    return re.sub(r"https?://[^\s<>\])}]+", clean, value, flags=re.IGNORECASE), changed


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
        candidates = re.findall(r"https?://[^\s<>\])}]+", value, flags=re.IGNORECASE)
    elif isinstance(value, (list, tuple)):
        candidates = []
        for item in value:
            if isinstance(item, str):
                candidates.extend(re.findall(r"https?://[^\s<>\])}]+", item, flags=re.IGNORECASE))
            elif isinstance(item, dict):
                candidates.extend(
                    re.findall(r"https?://[^\s<>\])}]+", str(item.get("url") or item.get("uri") or ""), flags=re.IGNORECASE)
                )
    else:
        candidates = []

    safe: list[str] = []
    for candidate in candidates:
        candidate = candidate.rstrip(".,;:!?")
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
