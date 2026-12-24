from __future__ import annotations

"""Opt-in, zero-cost Crossref metadata discovery.

The public Crossref pool is used without credentials, mailto identity, API key,
or automatic retry. Results are bibliographic leads only: metadata discovery
does not fetch full text and does not verify that a publication supports a claim.
"""

from copy import deepcopy
from datetime import datetime, timezone
import hashlib
import re
import threading
import time
import unicodedata
from urllib.parse import quote, urlencode

from council_source_verification import _fetch_public_https, _seal


CROSSREF_HOSTS = frozenset({"api.crossref.org"})
CROSSREF_ENDPOINT = "https://api.crossref.org/works"
MAX_QUERY_CHARS = 180
MAX_RESULTS = 5
CACHE_TTL_SECONDS = 6 * 60 * 60
MIN_SECONDS_BETWEEN_QUERIES = 1.0
_CACHE_MAX_ENTRIES = 128

_LOCK = threading.Lock()
_LAST_REQUEST_MONOTONIC = 0.0
_CACHE: dict[str, tuple[float, dict]] = {}

_SECRET_OR_PERSONAL_RE = re.compile(
    r"(?i)(?:https?://\S+|\b[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}\b|"
    r"\b(?:api[_ -]?key|token|password|secret|authorization)\s*[:=]\s*\S+|"
    r"\b(?:sk-[A-Za-z0-9_-]{12,}|AIza[A-Za-z0-9_-]{20,}|gh[pousr]_[A-Za-z0-9_]{12,})\b)"
)
_DOI_RE = re.compile(r"^10\.\d{4,9}/[-._;()/:A-Z0-9]+$", re.IGNORECASE)


def _clean_text(value, limit: int) -> str:
    text = unicodedata.normalize("NFKC", str(value or ""))
    text = "".join(char for char in text if unicodedata.category(char) != "Cf")
    text = re.sub(r"<[^>]{1,300}>", " ", text)
    return re.sub(r"\s+", " ", text).strip()[:limit]


def _topic(value) -> tuple[str, str]:
    topic = unicodedata.normalize("NFKC", str(value or ""))
    topic = "".join(char for char in topic if unicodedata.category(char) != "Cf")
    topic = re.sub(r"\s+", " ", topic).strip()
    if len(topic) < 8:
        return "", "TOPIC_TOO_SHORT"
    if len(topic) > MAX_QUERY_CHARS:
        return "", "TOPIC_TOO_LONG"
    if _SECRET_OR_PERSONAL_RE.search(topic):
        return "", "TOPIC_CONTAINS_URL_OR_PERSONAL_OR_CREDENTIAL_DATA"
    if not re.search(r"[\w\u0600-\u06FF]{3,}", topic, flags=re.UNICODE):
        return "", "TOPIC_NOT_SEARCHABLE"
    return topic, ""


def _date_year(item: dict) -> str:
    for field in ("published", "published-print", "published-online", "issued", "created"):
        date = item.get(field)
        parts = date.get("date-parts") if isinstance(date, dict) else None
        if isinstance(parts, list) and parts and isinstance(parts[0], list) and parts[0]:
            value = str(parts[0][0])
            if re.fullmatch(r"\d{4}", value):
                return value
    return ""


def _authors(item: dict) -> list[str]:
    output = []
    rows = item.get("author") if isinstance(item.get("author"), list) else []
    for row in rows[:8]:
        if not isinstance(row, dict):
            continue
        name = " ".join(
            value for value in (
                _clean_text(row.get("given"), 60),
                _clean_text(row.get("family"), 80),
            ) if value
        )
        if name:
            output.append(name)
    return output


def _candidate(item: dict) -> dict | None:
    if not isinstance(item, dict):
        return None
    doi = _clean_text(item.get("DOI"), 180)
    doi = doi.lower() if _DOI_RE.fullmatch(doi) else ""
    title_rows = item.get("title") if isinstance(item.get("title"), list) else []
    title = _clean_text(title_rows[0] if title_rows else "", 320)
    if not title:
        return None
    candidate = {
        "title": title,
        "authors": _authors(item),
        "year": _date_year(item),
        "publisher": _clean_text(item.get("publisher"), 180),
        "container_title": _clean_text(
            (item.get("container-title") or [""])[0]
            if isinstance(item.get("container-title"), list) else "",
            180,
        ),
        "work_type": _clean_text(item.get("type"), 80),
        "doi": doi,
        "doi_url": f"https://doi.org/{quote(doi, safe='/')}" if doi else "",
        "landing_url": _clean_text(item.get("URL"), 500),
        "metadata_source": "Crossref public REST API",
        "evidence_status": "METADATA_CANDIDATE_NOT_CLAIM_VERIFICATION",
    }
    return candidate


def _report(status: str, *, topic: str = "", query_hash: str = "", **fields) -> dict:
    base = {
        "schema": "ai-council-crossref-discovery/v1",
        "status": status,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "provider": "Crossref REST API public pool",
        "endpoint": CROSSREF_ENDPOINT,
        "topic": topic,
        "query_sha256": query_hash,
        "results": [],
        "result_count": 0,
        "metadata_total_reported": None,
        "metadata_only": True,
        "claim_support_status": "NOT_ASSESSED",
        "factual_verification": "NOT_PROVEN",
        "network_requests": 0,
        "provider_api_calls": 0,
        "billing_probes": 0,
        "authentication": "NONE_PUBLIC_POOL",
        "automatic_retries": 0,
        "limitations": [
            "Crossref returns bibliographic metadata, not verified full text.",
            "A title, DOI, publisher or metadata match does not prove that the work supports a specific claim.",
            "Metadata is deposited by publishers/members and can be incomplete or inaccurate.",
            "Copyright, access and full-text availability must be checked at the publisher or repository.",
            "The application does not send the complete user prompt, conversation, attachments or plant measurements.",
        ],
    }
    base.update(fields)
    return _seal(base)


def discover_crossref_metadata(topic) -> dict:
    """Discover up to five Crossref metadata candidates for one explicit user topic.

    Performs at most one public query request; no auto-retries or provider calls.
    A per-process lock/cooldown respects the public list-query pool's 1 req/s and
    concurrency-1 limits. Successful results are cached for six hours.
    """
    clean_topic, error = _topic(topic)
    if error:
        return _report("NOT_RUN_INVALID_TOPIC", error_code=error)
    query_hash = hashlib.sha256(clean_topic.casefold().encode("utf-8")).hexdigest()

    global _LAST_REQUEST_MONOTONIC
    with _LOCK:
        now_mono = time.monotonic()
        cached = _CACHE.get(query_hash)
        if cached and now_mono - cached[0] < CACHE_TTL_SECONDS:
            result = deepcopy(cached[1])
            result["status"] = "CACHE_HIT"
            result["cache_hit"] = True
            result["generated_at"] = datetime.now(timezone.utc).isoformat()
            result["network_requests"] = 0
            result["integrity_sha256"] = ""
            return _seal(result)

        wait = MIN_SECONDS_BETWEEN_QUERIES - (now_mono - _LAST_REQUEST_MONOTONIC)
        if _LAST_REQUEST_MONOTONIC and wait > 0:
            return _report(
                "RATE_LIMIT_COOLDOWN",
                topic=clean_topic,
                query_hash=query_hash,
                cooldown_seconds=round(wait, 3),
                cache_hit=False,
            )

        params = {
            "query.bibliographic": clean_topic,
            "rows": str(MAX_RESULTS),
            "select": "DOI,title,author,published,published-print,published-online,issued,created,container-title,type,URL,publisher",
        }
        url = CROSSREF_ENDPOINT + "?" + urlencode(params)
        _LAST_REQUEST_MONOTONIC = now_mono
        try:
            fetched = _fetch_public_https(
                url,
                allow_query=True,
                allowed_hosts=CROSSREF_HOSTS,
                parse_json=True,
            )
            payload = fetched.get("structured_data")
            message = payload.get("message") if isinstance(payload, dict) else None
            items = message.get("items") if isinstance(message, dict) else None
            if not isinstance(items, list):
                return _report(
                    "SOURCE_NOT_VERIFIED",
                    topic=clean_topic,
                    query_hash=query_hash,
                    error_code="CROSSREF_RESPONSE_SCHEMA_UNEXPECTED",
                    network_requests=1,
                )
            candidates = []
            seen = set()
            for item in items[:MAX_RESULTS]:
                record = _candidate(item)
                if not record:
                    continue
                key = record["doi"] or record["title"].casefold()
                if key in seen:
                    continue
                seen.add(key)
                candidates.append(record)

            result = _report(
                "DISCOVERY_COMPLETED" if candidates else "NO_RESULTS",
                topic=clean_topic,
                query_hash=query_hash,
                results=candidates,
                result_count=len(candidates),
                metadata_total_reported=(
                    int(message.get("total-results"))
                    if str(message.get("total-results", "")).isdigit() else None
                ),
                network_requests=1,
                cache_hit=False,
                response_sha256=str(fetched.get("content_sha256") or ""),
                retrieved_source_url=str(fetched.get("url") or ""),
                retrieved_at=datetime.now(timezone.utc).isoformat(),
            )
            if result["status"] in {"DISCOVERY_COMPLETED", "NO_RESULTS"}:
                if len(_CACHE) >= _CACHE_MAX_ENTRIES:
                    oldest = min(_CACHE, key=lambda key: _CACHE[key][0])
                    _CACHE.pop(oldest, None)
                _CACHE[query_hash] = (time.monotonic(), deepcopy(result))
            return result
        except (ValueError, OSError, TimeoutError) as exc:
            error_code = str(exc)[:120] or "CROSSREF_REQUEST_FAILED"
            return _report(
                "SOURCE_NOT_VERIFIED",
                topic=clean_topic,
                query_hash=query_hash,
                error_code=error_code,
                network_requests=1,
                cache_hit=False,
            )
        except Exception:
            return _report(
                "SOURCE_NOT_VERIFIED",
                topic=clean_topic,
                query_hash=query_hash,
                error_code="CROSSREF_UNEXPECTED_ERROR",
                network_requests=1,
                cache_hit=False,
            )
