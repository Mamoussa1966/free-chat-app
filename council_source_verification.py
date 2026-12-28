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


def _best_matching_source_excerpt(claim, source_text):
    """Return a bounded verbatim source window with the highest local claim-token overlap."""
    text = str(source_text or "")
    wanted = _tokens(claim)
    if not wanted or not text:
        return {
            "text": "",
            "char_start": None,
            "char_end": None,
            "matched_terms": [],
            "token_coverage_percent": 0.0,
            "method": "BOUNDED_LOCAL_TOKEN_OVERLAP_WINDOW/v1",
        }

    source_tokens = [
        (match.group(0).casefold(), match.start(), match.end())
        for match in re.finditer(r"[\\w]+", text, flags=re.UNICODE)
    ]
    if not source_tokens:
        return {
            "text": "",
            "char_start": None,
            "char_end": None,
            "matched_terms": [],
            "token_coverage_percent": 0.0,
            "method": "BOUNDED_LOCAL_TOKEN_OVERLAP_WINDOW/v1",
        }

    # A sliding window prevents widely separated generic words from being
    # presented as one contiguous evidentiary passage.
    max_window_tokens = 64
    max_window_chars = 520
    left = 0
    counts = {}
    best = None
    best_count = 0
    best_span = None

    for right, (token, _start, end) in enumerate(source_tokens):
        if token in wanted:
            counts[token] = counts.get(token, 0) + 1

        while left <= right and (
            right - left + 1 > max_window_tokens
            or end - source_tokens[left][1] > max_window_chars
        ):
            old_token = source_tokens[left][0]
            if old_token in wanted:
                remaining = counts.get(old_token, 0) - 1
                if remaining > 0:
                    counts[old_token] = remaining
                else:
                    counts.pop(old_token, None)
            left += 1

        current_count = len(counts)
        current_span = end - source_tokens[left][1] if left <= right else 0
        if (
            current_count > best_count
            or (current_count == best_count and current_count > 0
                and (best_span is None or current_span < best_span))
        ):
            best_count = current_count
            best_span = current_span
            best = (left, right, sorted(counts))

    if best is None or best_count == 0:
        return {
            "text": "",
            "char_start": None,
            "char_end": None,
            "matched_terms": [],
            "token_coverage_percent": 0.0,
            "method": "BOUNDED_LOCAL_TOKEN_OVERLAP_WINDOW/v1",
        }

    first = source_tokens[best[0]][1]
    last = source_tokens[best[1]][2]
    excerpt_start = max(0, first - 90)
    excerpt_end = min(len(text), last + 90)
    if excerpt_end - excerpt_start > 700:
        excerpt_start = max(0, first - 90)
        excerpt_end = min(len(text), excerpt_start + 700)
        if excerpt_end < last:
            excerpt_start = max(0, last - 610)
            excerpt_end = min(len(text), excerpt_start + 700)

    excerpt = text[excerpt_start:excerpt_end]
    matched_terms = best[2]
    return {
        "text": excerpt,
        "char_start": excerpt_start,
        "char_end": excerpt_end,
        "matched_terms": matched_terms[:40],
        "token_coverage_percent": round(100 * len(matched_terms) / len(wanted), 1),
        "method": "BOUNDED_LOCAL_TOKEN_OVERLAP_WINDOW/v1",
    }


def assess_claim_against_source(claim, source_text):
    claim_tokens = _tokens(claim)
    source_tokens = _tokens(source_text)
    evidence_excerpt = _best_matching_source_excerpt(claim, source_text)
    if len(claim_tokens) < 3 or not source_tokens:
        return {
            "classification": "INSUFFICIENT_EVIDENCE",
            "token_coverage_percent": 0.0,
            "matched_terms": [],
            "claim_distinctive_term_count": len(claim_tokens),
            "matched_term_count": 0,
            "evidence_excerpt": evidence_excerpt,
        }
    matched = sorted(claim_tokens & source_tokens)
    coverage = round(100 * len(matched) / len(claim_tokens), 1)
    classification = "SUPPORTING_TEXT_CANDIDATE" if coverage >= 45 and len(matched) >= 3 else "NO_DIRECT_SUPPORT_FOUND"
    return {
        "classification": classification,
        "token_coverage_percent": coverage,
        "matched_terms": matched[:40],
        "claim_distinctive_term_count": len(claim_tokens),
        "matched_term_count": len(matched),
        "evidence_excerpt": evidence_excerpt,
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
        extracted_text_sha256 = hashlib.sha256(source["text"].encode("utf-8")).hexdigest()
        evidence_excerpt = assessment.get("evidence_excerpt") or {}
        evidence_excerpt_text = str(evidence_excerpt.get("text") or "")
        excerpt_start = evidence_excerpt.get("char_start")
        excerpt_end = evidence_excerpt.get("char_end")
        exact_source_slice = (
            isinstance(excerpt_start, int)
            and isinstance(excerpt_end, int)
            and 0 <= excerpt_start <= excerpt_end <= len(source["text"])
            and source["text"][excerpt_start:excerpt_end] == evidence_excerpt_text
            and bool(evidence_excerpt_text)
        )
        payload = {
            "schema": "ai-council-phase6-source-content-check/v1",
            "status": "SOURCE_CONTENT_RETRIEVED",
            "generated_at": (fetched_at or datetime.now(timezone.utc)).isoformat(),
            "claim_excerpt": statement,
            "source": {key: value for key, value in source.items() if key != "text"},
            "extracted_text_sha256": extracted_text_sha256,
            "extracted_text_excerpt": source["text"][:1800],
            "evidence_excerpt_integrity": {
                "source_text_sha256": extracted_text_sha256,
                "excerpt_sha256": hashlib.sha256(evidence_excerpt_text.encode("utf-8")).hexdigest()
                if evidence_excerpt_text else "",
                "source_char_start": excerpt_start,
                "source_char_end": excerpt_end,
                "exact_source_slice": exact_source_slice,
            },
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
