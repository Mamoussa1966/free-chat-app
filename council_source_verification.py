"""Bounded, zero-provider source-content retrieval and claim evidence screening.

This is not a semantic model or a truth oracle. It retrieves a public HTTPS
source on explicit user action, extracts bounded text, and reports auditable
lexical evidence candidates. Factual truth remains NOT_PROVEN.
"""
from __future__ import annotations

from datetime import datetime, timezone
from html.parser import HTMLParser
import hashlib
import ipaddress
import json
import re
import socket
import ssl
from urllib.parse import urlsplit, urlunsplit

from urllib3 import HTTPSConnectionPool
from urllib3.exceptions import HTTPError
from urllib3.util import Timeout

MAX_SOURCE_BYTES = 384 * 1024
MAX_EXTRACTED_CHARS = 120_000
CONNECT_TIMEOUT = 4.0
READ_TIMEOUT = 6.0
USER_AGENT = "AI-Council-Source-Evidence/1.0 (+user-initiated; no-provider-api)"


class _TextExtractor(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []
        self.skip_depth = 0
        self.title_parts = []
        self.in_title = False

    def handle_starttag(self, tag, attrs):
        tag = tag.lower()
        if tag in {"script", "style", "noscript", "svg", "iframe", "form", "nav", "footer"}:
            self.skip_depth += 1
        if tag == "title":
            self.in_title = True
        if tag in {"p", "div", "article", "section", "li", "h1", "h2", "h3", "br"}:
            self.parts.append("\n")

    def handle_endtag(self, tag):
        tag = tag.lower()
        if tag in {"script", "style", "noscript", "svg", "iframe", "form", "nav", "footer"} and self.skip_depth:
            self.skip_depth -= 1
        if tag == "title":
            self.in_title = False
        if tag in {"p", "div", "article", "section", "li", "h1", "h2", "h3"}:
            self.parts.append("\n")

    def handle_data(self, data):
        if self.in_title:
            self.title_parts.append(data)
        if not self.skip_depth:
            self.parts.append(data)


def _seal(payload):
    raw = json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return {**payload, "integrity_sha256": hashlib.sha256(raw.encode("utf-8")).hexdigest()}


def _validate_and_resolve(url, *, allow_query=False, allowed_hosts=None):
    raw = str(url or "").strip()
    if len(raw) > 2048:
        raise ValueError("URL_TOO_LONG")
    parts = urlsplit(raw)
    if parts.scheme.lower() != "https" or not parts.hostname:
        raise ValueError("HTTPS_PUBLIC_URL_REQUIRED")
    if parts.username is not None or parts.password is not None:
        raise ValueError("URL_CREDENTIALS_REJECTED")
    if parts.fragment:
        raise ValueError("URL_FRAGMENT_NOT_ALLOWED")
    # Query strings remain denied by default. The only current query-enabled
    # caller is the fixed Crossref endpoint with an exact hostname allowlist.
    if parts.query and not allow_query:
        raise ValueError("QUERY_AND_FRAGMENT_NOT_ALLOWED")
    if allow_query and not allowed_hosts:
        raise ValueError("QUERY_REQUIRES_HOST_ALLOWLIST")
    try:
        host = parts.hostname.encode("idna").decode("ascii").lower().rstrip(".")
        port = parts.port or 443
    except (UnicodeError, ValueError):
        raise ValueError("INVALID_HOST_OR_PORT")
    if not host or port != 443:
        raise ValueError("ONLY_STANDARD_HTTPS_PORT_ALLOWED")
    if allowed_hosts is not None:
        normalized_allowed = {
            str(item).encode("idna").decode("ascii").lower().rstrip(".")
            for item in allowed_hosts
        }
        if host not in normalized_allowed:
            raise ValueError("HOST_NOT_ALLOWLISTED")
    if host in {"localhost"} or host.endswith((".localhost", ".local", ".internal", ".test", ".invalid")):
        raise ValueError("NON_PUBLIC_HOST_REJECTED")
    try:
        literal = ipaddress.ip_address(host)
    except ValueError:
        literal = None
    if literal is not None:
        raise ValueError("IP_LITERAL_REJECTED")
    try:
        records = socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)
    except OSError:
        raise ValueError("DNS_RESOLUTION_FAILED")
    addresses = sorted({row[4][0].split("%", 1)[0] for row in records})
    if not addresses:
        raise ValueError("DNS_NO_ADDRESS")
    parsed = [ipaddress.ip_address(value) for value in addresses]
    if any(not value.is_global for value in parsed):
        raise ValueError("DNS_CONTAINS_NON_PUBLIC_ADDRESS")
    # Pin the TCP connection to the already-validated public IP. TLS SNI and
    # certificate hostname verification remain bound to the original host.
    path = parts.path or "/"
    request_target = path + (("?" + parts.query) if allow_query and parts.query else "")
    safe_url = urlunsplit(("https", host, path, parts.query if allow_query else "", ""))
    return host, addresses[0], request_target, safe_url


def _fetch_public_https(url, *, allow_query=False, allowed_hosts=None, parse_json=False):
    host, ip, path, safe_url = _validate_and_resolve(
        url, allow_query=allow_query, allowed_hosts=allowed_hosts
    )
    pool = HTTPSConnectionPool(
        host=ip, port=443, server_hostname=host, assert_hostname=host,
        cert_reqs=ssl.CERT_REQUIRED, timeout=Timeout(connect=CONNECT_TIMEOUT, read=READ_TIMEOUT),
        maxsize=1, block=True,
    )
    try:
        response = pool.urlopen(
            "GET", path, headers={
                "Host": host,
                "User-Agent": USER_AGENT,
                "Accept": "text/html,application/xhtml+xml,text/plain,application/json",
                "Accept-Encoding": "identity",
                "Connection": "close",
            },
            redirect=False, retries=False, preload_content=False,
        )
        try:
            status = int(response.status)
            content_type = str(response.headers.get("Content-Type", "")).split(";", 1)[0].strip().lower()
            if status in {301, 302, 303, 307, 308}:
                raise ValueError("REDIRECT_REJECTED")
            if status != 200:
                raise ValueError(f"HTTP_STATUS_{status}")
            if content_type not in {"text/html", "application/xhtml+xml", "text/plain", "application/json"}:
                raise ValueError("UNSUPPORTED_SOURCE_CONTENT_TYPE")
            if parse_json and content_type != "application/json":
                raise ValueError("EXPECTED_JSON_SOURCE")
            chunks, total = [], 0
            while True:
                chunk = response.read(min(16384, MAX_SOURCE_BYTES + 1 - total))
                if not chunk:
                    break
                total += len(chunk)
                if total > MAX_SOURCE_BYTES:
                    raise ValueError("SOURCE_BODY_LIMIT_EXCEEDED")
                chunks.append(chunk)
            raw = b"".join(chunks)
            charset = response.headers.get_content_charset() if hasattr(response.headers, "get_content_charset") else None
            try:
                decoded = raw.decode(charset or "utf-8", errors="replace")
            except LookupError:
                decoded = raw.decode("utf-8", errors="replace")
            if content_type in {"text/html", "application/xhtml+xml"}:
                parser = _TextExtractor()
                parser.feed(decoded)
                title = re.sub(r"\s+", " ", " ".join(parser.title_parts)).strip()[:300]
                text = " ".join(" ".join(parser.parts).split())
            elif content_type == "application/json":
                try:
                    data = json.loads(decoded)
                    if parse_json:
                        structured_data = data
                    text = " ".join(str(v) for v in _json_strings(data))
                except (ValueError, TypeError):
                    if parse_json:
                        raise ValueError("INVALID_JSON_SOURCE")
                    text = decoded
                title = ""
            else:
                title, text = "", decoded
            text = re.sub(r"\s+", " ", text).strip()[:MAX_EXTRACTED_CHARS]
            if len(text) < 40:
                raise ValueError("INSUFFICIENT_EXTRACTABLE_TEXT")
            result = {
                "url": safe_url, "host": host, "http_status": status,
                "content_type": content_type, "title": title,
                "text": text, "content_sha256": hashlib.sha256(raw).hexdigest(),
                "bytes_read": len(raw),
            }
            if parse_json:
                result["structured_data"] = data
            return result
        finally:
            response.release_conn()
    finally:
        pool.close()


def _json_strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for item in value.values():
            yield from _json_strings(item)
    elif isinstance(value, list):
        for item in value:
            yield from _json_strings(item)


def _tokens(value):
    stop = {
        "this", "that", "with", "from", "have", "were", "been", "which", "their",
        "there", "about", "into", "than", "then", "also", "when", "what", "where",
        "كيف", "هذا", "هذه", "ذلك", "التي", "الذي", "على", "الى", "من", "في", "عن",
        "كان", "كانت", "وقد", "كما", "بين", "بعد", "قبل", "انه", "انها",
    }
    words = re.findall(r"[\w]+", str(value or "").casefold(), flags=re.UNICODE)
    return {word for word in words if len(word) >= 3 and word not in stop}


def assess_claim_against_source(claim, source_text):
    claim_tokens = _tokens(claim)
    source_tokens = _tokens(source_text)
    if len(claim_tokens) < 3 or not source_tokens:
        return {"classification": "INSUFFICIENT_EVIDENCE", "token_coverage_percent": 0.0, "matched_terms": []}
    matched = sorted(claim_tokens & source_tokens)
    coverage = round(100 * len(matched) / len(claim_tokens), 1)
    classification = "SUPPORTING_TEXT_CANDIDATE" if coverage >= 45 and len(matched) >= 3 else "NO_DIRECT_SUPPORT_FOUND"
    return {
        "classification": classification,
        "token_coverage_percent": coverage,
        "matched_terms": matched[:40],
        "claim_distinctive_term_count": len(claim_tokens),
        "matched_term_count": len(matched),
    }


def verify_source_claim(claim, url, *, fetched_at=None):
    """Fetch one public HTTPS source and produce a sealed lexical evidence candidate."""
    statement = re.sub(r"\s+", " ", str(claim or "")).strip()[:900]
    if len(statement) < 12:
        return _seal({
            "schema": "ai-council-phase6-source-content-check/v1",
            "status": "NOT_RUN_INVALID_CLAIM",
            "assessment": {"classification": "INSUFFICIENT_EVIDENCE"},
            "factual_verification": "NOT_PROVEN",
            "network_requests": 0, "provider_api_calls": 0, "billing_probes": 0,
        })
    try:
        source = _fetch_public_https(url)
        assessment = assess_claim_against_source(statement, source["text"])
        payload = {
            "schema": "ai-council-phase6-source-content-check/v1",
            "status": "SOURCE_CONTENT_RETRIEVED",
            "generated_at": (fetched_at or datetime.now(timezone.utc)).isoformat(),
            "claim_excerpt": statement,
            "source": {key: value for key, value in source.items() if key != "text"},
            "extracted_text_sha256": hashlib.sha256(source["text"].encode("utf-8")).hexdigest(),
            "extracted_text_excerpt": source["text"][:1800],
            "assessment": assessment,
            "method": "PUBLIC_HTTPS_FETCH_AND_DETERMINISTIC_LEXICAL_EVIDENCE_SCREEN",
            "factual_verification": "NOT_PROVEN_REQUIRES_DOMAIN_AND_CONTEXT_REVIEW",
            "semantic_assessment": "NOT_COMPUTED_NO_MODEL",
            "redirects_followed": False,
            "dns_resolution_performed": True,
            "raw_source_body_exported": False,
            "network_requests": 1, "provider_api_calls": 0, "billing_probes": 0,
            "limitations": [
                "النتيجة تقيس وجود مصطلحات الادعاء في نص المصدر، ولا تفهم السياق أو النفي أو السببية أو صلاحية المنهج.",
                "SUPPORTING_TEXT_CANDIDATE ليست إثباتًا لصحة الادعاء، وNO_DIRECT_SUPPORT_FOUND لا تعني أن الادعاء خاطئ.",
                "لم تُتبع التحويلات، ولم تُرسل بيانات اعتماد أو مفاتيح أو ملفات تعريف ارتباط.",
                "التحقق الواقعي النهائي يتطلب مراجعة بشرية متخصصة ومقارنة مستقلة عند الحاجة.",
            ],
        }
        return _seal(payload)
    except (ValueError, OSError, ssl.SSLError, TimeoutError, HTTPError) as exc:
        code = str(exc)[:120] or "SOURCE_FETCH_FAILED"
        return _seal({
            "schema": "ai-council-phase6-source-content-check/v1",
            "status": "SOURCE_NOT_VERIFIED",
            "generated_at": (fetched_at or datetime.now(timezone.utc)).isoformat(),
            "source_status": code,
            "assessment": {"classification": "INSUFFICIENT_EVIDENCE"},
            "factual_verification": "NOT_PROVEN",
            "network_requests": 0 if code.startswith(("HTTPS_", "URL_", "DNS_", "NON_PUBLIC_", "IP_", "ONLY_")) else 1,
            "provider_api_calls": 0, "billing_probes": 0,
            "raw_source_body_exported": False,
        })


def bind_source_check_to_material_claim(source_check, material_claim):
    """Bind a completed Phase 6 source check to one exact saved material-claim row."""
    report = source_check if isinstance(source_check, dict) else {}
    claim = material_claim if isinstance(material_claim, dict) else {}
    payload = dict(report)
    payload.pop("integrity_sha256", None)

    claim_id = str(claim.get("claim_id") or "").strip().lower()
    request_id = str(claim.get("request_id") or "").strip()
    response_sha = str(claim.get("response_sha256") or "").strip().lower()
    try:
        round_no = int(claim.get("round") or 0)
        start = int(claim.get("source_char_start"))
        end = int(claim.get("source_char_end"))
    except (TypeError, ValueError):
        round_no, start, end = 0, -1, -1
    valid = (
        re.fullmatch(r"[0-9a-f]{24}", claim_id) is not None
        and bool(request_id)
        and round_no > 0
        and re.fullmatch(r"[0-9a-f]{64}", response_sha) is not None
        and start >= 0
        and end > start
        and str(claim.get("claim_origin") or "") == "MATERIAL_CLAIM_LEDGER"
        and str(claim.get("verification_status") or "") == "NOT_VERIFIED"
    )
    if valid:
        payload["claim_binding"] = {
            "schema": "ai-council-phase6-material-claim-binding/v1",
            "status": "BOUND_TO_EXACT_MATERIAL_CLAIM_ROW",
            "claim_origin": "MATERIAL_CLAIM_LEDGER",
            "claim_id": claim_id,
            "request_id": request_id,
            "round": round_no,
            "provider": str(claim.get("provider") or "")[:100],
            "seat_key": str(claim.get("seat_key") or "")[:80],
            "source_id": str(claim.get("source_id") or "")[:40],
            "claim_type": str(claim.get("claim_type") or "")[:80],
            "response_sha256": response_sha,
            "source_char_start": start,
            "source_char_end": end,
            "verification_status": "NOT_VERIFIED",
            "review_status": "REQUIRES_SOURCE_REVIEW",
        }
        payload["claim_binding_status"] = "BOUND_TO_EXACT_MATERIAL_CLAIM_ROW"
    else:
        payload["claim_binding"] = {
            "schema": "ai-council-phase6-material-claim-binding/v1",
            "status": "NOT_BOUND_INVALID_OR_INCOMPLETE_CLAIM_IDENTITY",
        }
        payload["claim_binding_status"] = "NOT_BOUND"

    # Binding provenance must never strengthen the source's lexical assessment
    # or change factual/semantic status.
    payload["factual_verification"] = str(
        report.get("factual_verification") or "NOT_PROVEN"
    )
    payload["semantic_assessment"] = str(
        report.get("semantic_assessment") or "NOT_COMPUTED_NO_MODEL"
    )
    payload["provider_api_calls"] = int(report.get("provider_api_calls") or 0)
    payload["billing_probes"] = int(report.get("billing_probes") or 0)
    payload["network_requests"] = int(report.get("network_requests") or 0)
    return _seal(payload)
