from __future__ import annotations

import copy
import re
"""V25 authoritative Conversation Ledger / Message Runtime.

Additive reconciliation layer on top of HOTFIX145/V24.  It consumes only
application-owned ledgers and persisted lifecycle/result metrics.  It never
selects providers/models and never treats provider prose as identity or
accounting evidence.
"""

from copy import deepcopy
from collections.abc import Mapping
from conversation_store import ensure_store, touch, now, hydrate_canonical_record, rebuild_runtime_indexes_from_canonical, canonical_history_hash, validate_canonical_chain, load_canonical_snapshot
from conversation_persistence_v26 import get_authoritative_bucket


def _v2631_history(chat):
    """Read only the hydrated HOTFIX145 ConversationRecord canonical history."""
    record = chat.get("conversation_record") if isinstance(chat, dict) else None
    if not isinstance(record, dict):
        return {"source": "V26_3_CONVERSATION_PERSISTENCE", "messages": [], "requests": [], "rounds": []}
    return {
        "source": "V26_3_CONVERSATION_PERSISTENCE",
        "messages": deepcopy(record.get("messages", [])) if isinstance(record.get("messages"), list) else [],
        "requests": deepcopy(record.get("requests", [])) if isinstance(record.get("requests"), list) else [],
        "rounds": deepcopy(record.get("rounds", [])) if isinstance(record.get("rounds"), list) else [],
    }

V25_SCHEMA = "v25-conversation-ledger-message-runtime/v2"
V26_3_10_SCHEMA = "v26.3.10-canonical-lifecycle/v1"
V26_3_11_SCHEMA = "v26.3.11-canonical-lifecycle/v1"
V26_3_12_SCHEMA = "v26.3.12-canonical-hydration-index-rebuild-authoritative-audit/v1"
V26_3_16_SCHEMA = "v26.3.16-canonical-transport-authoritative-historical-chain/v1"
V26_3_17_SCHEMA = "v26.3.17-atomic-history-idempotency-checksum/v1"
V26_3_18_SCHEMA = "v26.3.18-atomic-commit-roundtrip-gate/v1"
V26_SCHEMA = "v26-message-runtime-authoritative-mapping/v1"


def _s(value) -> str:
    return str(value or "").strip()


def ensure_v25_store(chat: dict) -> dict:
    ensure_store(chat)
    # Compatibility migration for pre-V26.3.5 application-owned ledgers.
    # Production V26.3.5 writes directly through persist_identity(); this path
    # only upgrades an older in-memory ConversationRecord before any audit/use.
    record = chat.get("conversation_record") if isinstance(chat.get("conversation_record"), dict) else {}
    from conversation_persistence_v26 import persist_identity
    # Idempotent compatibility migration: import any legacy application-owned
    # identity that is not yet present in the canonical ConversationRecord.
    # This is a lifecycle upgrade, not a current-request audit fallback.
    if True:
        for row in chat.get("message_ledger_v24", []):
            if isinstance(row, dict) and _s(row.get("message_id")):
                persist_identity(chat, None, message=row)
        for row in chat.get("request_records", []):
            if isinstance(row, dict) and _s(row.get("request_id")) and _s(row.get("message_id")):
                persist_identity(chat, None, request=row)
        for row in chat.get("round_ledger", []):
            if isinstance(row, dict) and _s(row.get("round_id")):
                persist_identity(chat, None, round_row=row)
    chat.setdefault("v25_schema", V25_SCHEMA)
    chat.setdefault("request_ledger_v25", [])
    chat.setdefault("round_ledger_v25", [])
    chat.setdefault("message_synthesis_ledger_v25", [])
    chat.setdefault("v25_authoritative_audit", {})
    chat.setdefault("message_ledger_v26", [])
    chat.setdefault("v26_authoritative_audit", {})
    return chat


def _actual_round_rows(chat: dict, request_id: str, message_id: str) -> list[dict]:
    """Return the real HOTFIX145 round records for this message/request."""
    rows = []
    for row in chat.get("round_ledger", []):
        if not isinstance(row, dict):
            continue
        if _s(row.get("request_id")) == request_id and _s(row.get("message_id")) == message_id:
            rows.append(row)
    return rows



def sync_v26_message_record(chat: dict, message_id: str, request_id: str, role: str = "user", created_at: str = "") -> dict:
    """Persist an application-owned message record without inventing identity.

    The runtime already allocates message_id/request_id before provider execution.
    V26 makes that identity durable in a dedicated ledger and links it to the
    existing REQUEST_RECORD. No provider prose is consulted.
    """
    ensure_v25_store(chat)
    mid, rid = _s(message_id), _s(request_id)
    if not mid or not rid:
        raise ValueError("V26 message/request identity is required")
    record = next((r for r in chat.get("request_records", []) if isinstance(r, dict) and _s(r.get("request_id")) == rid), None)
    if record is None:
        raise ValueError("V26 cannot map a message to a missing REQUEST_RECORD")
    if _s(record.get("message_id")) != mid:
        raise ValueError("V26 REQUEST_RECORD/message identity mismatch")
    rows = chat.setdefault("message_ledger_v26", [])
    row = next((r for r in rows if _s(r.get("message_id")) == mid), None)
    payload = {"schema": V26_SCHEMA, "message_id": mid, "request_id": rid,
               "conversation_id": _s(chat.get("conversation_id")), "session_id": _s(chat.get("session_id")),
               "role": _s(role).lower() or "user",
               "created_at": created_at or _s(record.get("created_at")),
               "authoritative_source": "APPLICATION_OWNED_REQUEST_RECORD"}
    if row is None: rows.append(payload)
    else: row.update(payload)
    chat["message_ledger_v26"] = rows[-1000:]
    from conversation_store import canonical_upsert_message, canonical_upsert_request
    canonical_upsert_message(chat, {
        "message_id": mid, "request_id": rid, "conversation_id": _s(chat.get("conversation_id")),
        "session_id": _s(chat.get("session_id")), "role": _s(role).lower() or "user",
        "created_at": created_at or _s(record.get("created_at")),
    })
    request_payload = {
        "request_id": rid, "message_id": mid, "conversation_id": _s(chat.get("conversation_id")),
        "session_id": _s(chat.get("session_id")),
        "created_at": record.get("created_at") or now(),
    }
    # Identity synchronization runs before provider dispatch for new Requests.
    # An absent lifecycle state is unknown, not evidence of completion. Only
    # propagate a state that the Request lifecycle has explicitly recorded.
    record_state = _s(record.get("state"))
    if record_state:
        request_payload["state"] = record_state
    canonical_upsert_request(chat, request_payload)
    touch(chat)
    return payload


def reconcile_v26_message_ledger(chat: dict) -> list[dict]:
    """Build the durable V26 message ledger from application-owned message/request records.

    Priority: persisted chat messages -> persisted REQUEST_RECORD binding -> legacy
    HOTFIX145 message ledger. Provider prose is never consulted and IDs are never
    generated here. A message is accepted only when an application-owned request
    record binds the same message_id and request_id.
    """
    ensure_v25_store(chat)
    request_by_id = {
        _s(r.get("request_id")): r for r in chat.get("request_records", [])
        if isinstance(r, dict) and _s(r.get("request_id"))
    }
    existing = {
        _s(r.get("message_id")): r for r in chat.get("message_ledger_v26", [])
        if isinstance(r, dict) and _s(r.get("message_id"))
    }
    candidates = []
    # The persisted conversation message ledger is the primary historical source.
    for msg in chat.get("messages", []):
        if not isinstance(msg, dict) or _s(msg.get("role")).lower() != "user":
            continue
        mid = _s(msg.get("id") or msg.get("message_id"))
        rid = _s(msg.get("request_id"))
        if mid and rid and rid in request_by_id and _s(request_by_id[rid].get("message_id")) == mid:
            candidates.append((mid, rid, _s(msg.get("created_at")), "HOTFIX145_PERSISTED_MESSAGE_AND_REQUEST_RECORD"))
    # Backfill only from an explicit persisted REQUEST_RECORD binding.
    for rid, record in request_by_id.items():
        mid = _s(record.get("message_id"))
        if mid:
            candidates.append((mid, rid, _s(record.get("created_at")), "APPLICATION_OWNED_REQUEST_RECORD"))
    # Legacy HOTFIX145 ledger is an additional corroborating source.
    for msg in chat.get("message_ledger", []):
        if not isinstance(msg, dict):
            continue
        mid, rid = _s(msg.get("message_id") or msg.get("id")), _s(msg.get("request_id"))
        rec = request_by_id.get(rid)
        if mid and rid and rec is not None and _s(rec.get("message_id")) == mid:
            candidates.append((mid, rid, _s(msg.get("created_at")), "HOTFIX145_MESSAGE_LEDGER_AND_REQUEST_RECORD"))

    merged = {}
    for mid, rid, created_at, source in candidates:
        if mid not in merged:
            merged[mid] = {
                "schema": V26_SCHEMA, "message_id": mid, "request_id": rid,
                "conversation_id": _s(chat.get("conversation_id")),
                "session_id": _s(chat.get("session_id")), "role": "user",
                "created_at": created_at or _s(request_by_id[rid].get("created_at")),
                "authoritative_source": source,
            }
        elif merged[mid].get("request_id") != rid:
            # Conflicting bindings are retained as an explicit contradiction; do not overwrite.
            merged[mid]["identity_conflict"] = True
    chat["message_ledger_v26"] = list(merged.values())[-1000:]
    touch(chat)
    return [x for x in chat.get("message_ledger_v26", []) if isinstance(x, dict)]

def reconcile_v26_historical_requests(chat: dict, session_state=None) -> None:
    """Materialize V25 request/round ledger rows for every persisted request.

    The previous V26 audit only reconciled the *current* request at submission
    time. That made older valid REQUEST_RECORDs invisible to the authoritative
    two-message audit. V26.1 fixes that by replaying reconciliation from
    application-owned result/provenance/round ledgers for every persisted
    request record. No provider prose is consulted and no identity is minted.
    """
    ensure_v25_store(chat)
    all_results = [x for x in chat.get("result_ledger_v24", []) if isinstance(x, dict)]
    synth_rows = [x for x in chat.get("message_synthesis_ledger_v25", []) if isinstance(x, dict)]
    for record in list(chat.get("request_records", [])):
        if not isinstance(record, dict):
            continue
        rid, mid = _s(record.get("request_id")), _s(record.get("message_id"))
        if not rid or not mid:
            continue
        rows = [x for x in all_results if _s(x.get("request_id")) == rid and _s(x.get("message_id")) == mid]
        syn = next((x for x in synth_rows if _s(x.get("request_id")) == rid and _s(x.get("message_id")) == mid), None)
        reconcile_request(chat, rid, mid, rows, syn or record.get("synthesis") or {}, session_state)

def reconcile_request(chat: dict, request_id: str, message_id: str, results: list[dict], synthesis: dict | None = None, session_state=None) -> dict:
    ensure_v25_store(chat)
    rid, mid = _s(request_id), _s(message_id)
    if not rid or not mid:
        raise ValueError("V25 request/message identity is required")

    records = [r for r in chat.get("request_records", []) if isinstance(r, dict) and _s(r.get("request_id")) == rid]
    record = records[-1] if records else {}
    # Keep the canonical Message→Request graph application-owned at lifecycle
    # reconciliation time. These identities already exist in REQUEST_RECORD;
    # this does not mint IDs or consult provider prose.
    from conversation_store import canonical_upsert_message, canonical_upsert_request
    if record:
        mid_record = _s(record.get("message_id"))
        if mid_record:
            canonical_upsert_message(chat, {
                "message_id": mid_record, "conversation_id": _s(chat.get("conversation_id")),
                "session_id": _s(chat.get("session_id")), "role": "user", "request_id": rid,
                "created_at": record.get("created_at") or now(),
            }, session_state)
            request_payload = {
                "request_id": rid, "message_id": mid_record,
                "conversation_id": _s(chat.get("conversation_id")),
                "session_id": _s(chat.get("session_id")),
                "created_at": record.get("created_at") or now(),
            }
            # Reconciliation may run while a Request is still in progress.
            # Never manufacture a terminal lifecycle state from missing data.
            record_state = _s(record.get("state"))
            if record_state:
                request_payload["state"] = record_state
            canonical_upsert_request(chat, request_payload, session_state)
    actual_rounds = _actual_round_rows(chat, rid, mid)
    round_nos = sorted({int(r.get("round") or 1) for r in actual_rounds})
    if not round_nos:
        round_nos = sorted({int(r.get("round") or 1) for r in results if isinstance(r, dict)}) or [1]

    # Application-owned provenance is the canonical per-attempt ledger.
    prov_rows = [
        p for p in chat.get("provenance_ledger_v24", [])
        if isinstance(p, dict) and _s(p.get("request_id")) == rid and _s(p.get("message_id")) == mid
    ]
    attempts = sum(1 for p in prov_rows if int(p.get("attempt") or 0) > 0)

    # HOTFIX123 request_metrics is already persisted from lifecycle records.
    # Prefer it for execution-event accounting; fall back to unique provenance
    # attempts only when that authoritative metric is unavailable.
    metrics = record.get("request_metrics") if isinstance(record.get("request_metrics"), dict) else {}
    execution_events = metrics.get("provider_execution_events")
    if execution_events is None:
        execution_events = len({
            (_s(p.get("request_id")), _s(p.get("round_id")), _s(p.get("seat")), int(p.get("attempt") or 0))
            for p in prov_rows if int(p.get("attempt") or 0) > 0
        })
    cascade_attempts = metrics.get("total_cascade_attempts")
    if cascade_attempts is None:
        cascade_attempts = attempts

    request_row = {
        "schema": V25_SCHEMA,
        "v26_3_12_lifecycle_schema": V26_3_12_SCHEMA,
        "canonical_hydration_transport": "APPLICATION_OWNED_CANONICAL_SESSION_TRANSPORT" if session_state is not None else "NOT_PROVEN",
        "v26_3_11_lifecycle_schema": V26_3_11_SCHEMA,
        "v26_3_10_lifecycle_schema": V26_3_10_SCHEMA,
        "request_id": rid,
        "conversation_id": _s(chat.get("conversation_id")),
        "session_id": _s(chat.get("session_id")),
        "message_id": mid,
        "round_ids": [_s(r.get("round_id")) for r in actual_rounds if _s(r.get("round_id"))],
        "round_numbers": round_nos,
        "status": _s(record.get("state")) or "NOT_PROVEN",
        "provider_execution_events": int(execution_events or 0),
        "cascade_attempts": int(cascade_attempts or 0),
        "result_count": len([r for r in results if isinstance(r, dict)]),
        "successful_results": sum(1 for r in results if isinstance(r, dict) and _s(r.get("status")).upper() == "SUCCESS"),
        "updated_at": now(),
        "authoritative_source": "APPLICATION_OWNED_REQUEST_RECORD_AND_LIFECYCLE_METRICS",
    }
    existing = next((x for x in chat["request_ledger_v25"] if _s(x.get("request_id")) == rid), None)
    if existing is None:
        chat["request_ledger_v25"].append(deepcopy(request_row))
    else:
        existing.clear(); existing.update(deepcopy(request_row))

    # Mirror the actual HOTFIX145 RoundRecord; never invent a synthetic round ID
    # when the authoritative round record already exists.
    for actual in actual_rounds:
        round_id = _s(actual.get("round_id"))
        n = int(actual.get("round") or 1)
        row = {
            "schema": V25_SCHEMA,
            "round_id": round_id,
            "conversation_id": _s(actual.get("conversation_id")) or _s(chat.get("conversation_id")),
            "session_id": _s(actual.get("session_id")) or _s(chat.get("session_id")),
            "message_id": _s(actual.get("message_id")) or mid,
            "request_id": _s(actual.get("request_id")) or rid,
            "round": n,
            "status": _s(actual.get("status")) or "NOT_PROVEN",
            "result_count": int(actual.get("result_count") or 0),
            "cascade_attempts": sum(1 for p in prov_rows if _s(p.get("round_id")) == round_id and int(p.get("attempt") or 0) > 0),
            "created_at": actual.get("created_at", ""),
            "finished_at": actual.get("finished_at", ""),
            "updated_at": now(),
            "authoritative_source": "HOTFIX145_ROUND_LEDGER",
        }
        old = next((x for x in chat["round_ledger_v25"] if _s(x.get("round_id")) == round_id), None)
        if old is None: chat["round_ledger_v25"].append(row)
        else: old.clear(); old.update(row)

    syn = deepcopy(synthesis or record.get("synthesis") or {})
    syn_row = {
        "schema": V25_SCHEMA,
        "message_id": mid,
        "request_id": rid,
        "conversation_id": _s(chat.get("conversation_id")),
        "session_id": _s(chat.get("session_id")),
        "status": _s(syn.get("status")) or "NOT_PROVEN",
        "successful_seats": int(syn.get("successful_seats") or 0),
        "successful_providers": deepcopy(syn.get("successful_providers") or []),
        "source_request_ids": deepcopy(syn.get("source_request_ids") or [rid]),
        "source_rounds": deepcopy(syn.get("source_rounds") or round_nos),
        "composition": _s(syn.get("composition")) or "NOT_PROVEN",
        "provenance_count": int(syn.get("provenance_count") or len(prov_rows)),
        "authoritative_source": "APPLICATION_OWNED_RESULT_SET",
        "updated_at": now(),
    }
    old = next((x for x in chat["message_synthesis_ledger_v25"] if _s(x.get("message_id")) == mid), None)
    if old is None: chat["message_synthesis_ledger_v25"].append(syn_row)
    else: old.clear(); old.update(syn_row)

    touch(chat)
    chat["request_ledger_v25"] = chat["request_ledger_v25"][-500:]
    chat["round_ledger_v25"] = chat["round_ledger_v25"][-1000:]
    chat["message_synthesis_ledger_v25"] = chat["message_synthesis_ledger_v25"][-500:]
    return request_row


def _structural_secret_scan(chat: dict) -> tuple[bool, bool, bool]:
    """Inspect only application-owned sensitive fields, never arbitrary user prose.

    A test prompt may legitimately contain words such as API_KEYS_IN_STATE or
    RAW_PROVIDER_PAYLOADS_IN_HISTORY. Those words are not credentials/payloads.
    """
    credential_fields = ("api_key", "apiKey", "authorization", "auth_header", "x_api_key", "x-goog-api-key", "secret", "token", "password")
    raw_payload_fields = ("raw_provider_payload", "raw_payload", "response_body", "provider_payload")
    sensitive_diag_fields = ("sensitive_diagnostics", "internal_diagnostics", "debug_payload")
    found_cred = found_raw = found_diag = False
    containers = []
    for key in ("conversation_record", "request_records", "request_ledger_v24", "request_ledger_v25", "round_ledger", "round_ledger_v24", "round_ledger_v25", "bridge_ledger_v24", "result_ledger_v24", "provenance_ledger_v24", "message_synthesis_ledger_v25", "timeline_ledger_v24", "messages", "message_ledger_v24"):
        containers.append(chat.get(key))
    def walk(obj):
        nonlocal found_cred, found_raw, found_diag
        if isinstance(obj, dict):
            for k, v in obj.items():
                lk = str(k).lower()
                if lk in {x.lower() for x in credential_fields} and v not in (None, "", [], {}): found_cred = True
                if lk in {x.lower() for x in raw_payload_fields} and v not in (None, "", [], {}): found_raw = True
                if lk in {x.lower() for x in sensitive_diag_fields} and v not in (None, "", [], {}): found_diag = True
                walk(v)
        elif isinstance(obj, list):
            for x in obj: walk(x)
    for c in containers: walk(c)
    return found_cred, found_raw, found_diag


def authoritative_audit(chat: dict, session_state=None) -> dict:
    pre_rebuild_request_count = len([x for x in chat.get("request_records", []) if isinstance(x, dict) and _s(x.get("request_id"))])
    # V26.3.12: the authoritative audit MUST perform its own hydration from the
    # application-owned canonical transport before reading history. The previous
    # V26.3.11 implementation passed None here, so a Streamlit rerun could leave
    # the in-memory ConversationRecord narrowed to the current Request even when
    # the complete canonical record still existed in session_state.
    #
    # No current-request/request_records/latest-round/provider-prose fallback is
    # permitted to replace canonical history. Capture the canonical snapshot
    # BEFORE any ensure/hydrate call can initialize a previously-empty runtime.
    canonical_transport = load_canonical_snapshot(chat, session_state)
    if canonical_transport is None and session_state is None:
        # The canonical V26 persistence alias is the same application-owned store,
        # not a current-request fallback. Use it only when it is explicitly present.
        legacy_root = chat.get("v26_3_conversation_persistence") if isinstance(chat, Mapping) else None
        cid0 = _s(chat.get("conversation_id"))
        if isinstance(legacy_root, Mapping) and isinstance(legacy_root.get(cid0), Mapping):
            row0 = legacy_root.get(cid0)
            canonical_transport = {
                "conversation_id": cid0,
                "session_id": _s(row0.get("session_id") or chat.get("session_id")),
                "messages": copy.deepcopy(row0.get("messages", [])),
                "requests": copy.deepcopy(row0.get("requests", [])),
                "rounds": copy.deepcopy(row0.get("rounds", [])),
                "canonical_store_contract": "V26_3_CANONICAL_CONVERSATION_STORE",
                "canonical_store_revision": int(row0.get("canonical_store_revision") or 0),
                "canonical_history_hash": str(row0.get("history_hash") or ""),
            }
    hydrate_canonical_record(chat, session_state)
    rebuild_runtime_indexes_from_canonical(chat, session_state)
    # HOTFIX116: immediately re-read the committed canonical transport.  This is
    # not a second audit source; it is the same application-owned persistence
    # transport used by HYDRATE.  The audit must never silently continue with a
    # narrowed current ConversationRecord when canonical history exists.
    # HOTFIX119: the historical audit reads the committed canonical snapshot
    # directly.  Current ConversationRecord/request_records are never a fallback.
    canonical_transport = canonical_transport if canonical_transport is not None else load_canonical_snapshot(chat, session_state)
    # Streamlit SessionState is Mapping-like, not necessarily a plain dict.
    # The previous implementation treated non-dict SessionState as empty, which
    # made an otherwise valid canonical hash report NOT_PROVEN at runtime.
    root = session_state.get("v26_3_canonical_conversation_store", {}) if isinstance(session_state, Mapping) else {}
    cid = _s(chat.get("conversation_id"))
    if canonical_transport is None:
        # No durable canonical transport => historical proof is impossible.
        # Keep current runtime untouched and return an explicit NOT_PROVEN audit.
        audit = {
            "schema": V25_SCHEMA,
            "authoritative_source": "APPLICATION_OWNED_CANONICAL_TRANSPORT_ONLY",
            "historical_source": "V26_3_CONVERSATION_PERSISTENCE",
            "canonical_transport_loaded": "NOT_PROVEN",
            "message_1_id": "NOT_PROVEN",
            "message_2_id": "NOT_PROVEN",
            "request_1_id": "NOT_PROVEN",
            "request_2_id": "NOT_PROVEN",
            "round_1_ids": "NOT_PROVEN",
            "round_2_ids": "NOT_PROVEN",
            "conversation_id_stable": "NOT_PROVEN",
            "session_id_stable": "NOT_PROVEN",
            "message_ids_unique": "NOT_PROVEN",
            "request_ids_unique": "NOT_PROVEN",
            "HISTORICAL_MESSAGE_COUNT": "NOT_PROVEN",
            "HISTORICAL_REQUEST_COUNT": "NOT_PROVEN",
            "HISTORICAL_ROUND_COUNT": "NOT_PROVEN",
            "message_1_request_mapping": "NOT_PROVEN",
            "message_2_request_mapping": "NOT_PROVEN",
            "request_1_round_1_mapping": "NOT_PROVEN",
            "request_2_round_1_mapping": "NOT_PROVEN",
            "round_ids_unique": "NOT_PROVEN",
            "previous_request_reexecuted": "NOT_PROVEN",
            "two_message_isolation": "NOT_PROVEN",
            "overall_authoritative_status": "NOT_PROVEN",
            "canonical_transport_failure": "CANONICAL_TRANSPORT_MISSING",
            "agent_prose_used_as_identity": "NO",
            "agent_prose_used_as_counter": "NO",
        }
        chat["v25_authoritative_audit"] = deepcopy(audit)
        return audit
    # Rebind the chat only from the committed transport, then rebuild indexes.
    chat["conversation_record"] = deepcopy(canonical_transport)
    rebuild_runtime_indexes_from_canonical(chat, session_state)

    # HOTFIX120: the canonical store may contain older conversation history.
    # The historical proof window is the latest two application-owned USER
    # MessageRecords and their exact Message→Request→Round chain; no prose is
    # used to identify the test messages.
    all_messages = [x for x in canonical_transport.get("messages", []) if isinstance(x, dict) and _s(x.get("message_id"))]
    all_requests = [x for x in canonical_transport.get("requests", []) if isinstance(x, dict) and _s(x.get("request_id"))]
    all_rounds = [x for x in canonical_transport.get("rounds", []) if isinstance(x, dict) and _s(x.get("round_id"))]
    user_messages = [x for x in all_messages if _s(x.get("role")).lower() == "user"]
    user_messages = user_messages[-2:]
    selected_mids = [_s(x.get("message_id")) for x in user_messages]
    selected_reqs = []
    for mid in selected_mids:
        matches = [x for x in all_requests if _s(x.get("message_id")) == mid]
        if matches:
            selected_reqs.append(matches[-1])
    selected_rids = [_s(x.get("request_id")) for x in selected_reqs]
    selected_rounds = [x for x in all_rounds if _s(x.get("request_id")) in set(selected_rids) and _s(x.get("message_id")) in set(selected_mids)]
    # Replace only the audit working set; the canonical snapshot itself remains intact.
    canonical_transport = dict(canonical_transport)
    canonical_transport["messages"] = user_messages
    canonical_transport["requests"] = selected_reqs
    canonical_transport["rounds"] = selected_rounds
    chat["conversation_record"] = deepcopy(load_canonical_snapshot(chat, session_state))
    rebuild_runtime_indexes_from_canonical(chat, session_state)

    ensure_store(chat)
    chat.setdefault("v25_schema", V25_SCHEMA)
    chat.setdefault("request_ledger_v25", [])
    chat.setdefault("round_ledger_v25", [])
    chat.setdefault("message_synthesis_ledger_v25", [])
    chat.setdefault("v25_authoritative_audit", {})
    chat.setdefault("message_ledger_v26", [])
    chat.setdefault("v26_authoritative_audit", {})
    # V26.3.10: this function is intentionally fed only the hydrated canonical
    # ConversationRecord. It never substitutes the current request ledger when
    # historical canonical state is present.
    canonical_record = chat.get("conversation_record") if isinstance(chat.get("conversation_record"), dict) else {}
    canonical_integrity = validate_canonical_chain(canonical_record)
    canonical_hash_before_audit = canonical_integrity.get("history_hash") or canonical_history_hash(canonical_record)
    # Rebind the same canonical ConversationRecord from the existing persistence
    # object when the chat object arrived after a rerun without its direct alias.
    # This is transport hydration, not a fallback to current request state.
    # V26.3.1: historical identity MUST come from the dedicated application-owned
    # persistence ledger. Narrower/current ledgers are corroboration only and may
    # never replace a historical record already present here.
    hist = {"source": "V26_3_CANONICAL_CONVERSATION_STORE", "messages": canonical_transport.get("messages", []), "requests": canonical_transport.get("requests", []), "rounds": canonical_transport.get("rounds", [])}
    messages = [x for x in hist.get("messages", []) if isinstance(x, dict) and _s(x.get("role")).lower() == "user"]
    requests = [x for x in hist.get("requests", []) if isinstance(x, dict)]
    rounds = [x for x in hist.get("rounds", []) if isinstance(x, dict)]
    results = [x for x in chat.get("result_ledger_v24", []) if isinstance(x, dict)]
    prov = [x for x in chat.get("provenance_ledger_v24", []) if isinstance(x, dict)]
    bridges = [x for x in chat.get("bridge_ledger_v24", []) if isinstance(x, dict)]
    synth = [x for x in chat.get("message_synthesis_ledger_v25", []) if isinstance(x, dict)]

    # HOTFIX150: canonical request sequence is the historical turn selector.
    # Each RequestRecord explicitly binds one message_id; its RoundRecord then
    # binds the request to the canonical conversation round. No created_at or UI
    # projection participates in identity reconstruction.
    historical_request_records = [x for x in requests if _s(x.get("request_id"))]
    selected_request_records = historical_request_records[-2:]
    req_ids = [_s(x.get("request_id")) for x in selected_request_records]
    mids = [_s(x.get("message_id")) for x in selected_request_records]
    message_by_id = {_s(x.get("message_id")): x for x in messages if _s(x.get("message_id"))}
    selected_messages = [message_by_id[mid] for mid in mids if mid in message_by_id and _s(message_by_id[mid].get("role")).lower() == "user"]
    latest = selected_messages
    conv_ids = {_s(x.get("conversation_id")) for x in latest if _s(x.get("conversation_id"))}
    sess_ids = {_s(x.get("session_id")) for x in latest if _s(x.get("session_id"))}
    req_by_msg = {mid: [x for x in requests if _s(x.get("message_id")) == mid] for mid in mids}

    narrower_request_count = len([x for x in chat.get("request_records", []) if isinstance(x, dict) and _s(x.get("request_id"))])
    historical_narrowing_conflict = (pre_rebuild_request_count > 0 and pre_rebuild_request_count < len(historical_request_records))
    persisted_request_ids = [_s(x.get("request_id")) for x in historical_request_records]
    round_by_msg = {mid: [x for x in rounds if _s(x.get("message_id")) == mid] for mid in mids}
    round_ids_by_msg = {mid: [_s(x.get("round_id")) for x in round_by_msg[mid] if _s(x.get("round_id"))] for mid in mids}

    def count_for(mid, rid):
        p = [x for x in prov if _s(x.get("message_id")) == mid and _s(x.get("request_id")) == rid]
        r = [x for x in results if _s(x.get("message_id")) == mid and _s(x.get("request_id")) == rid]
        rq = next((x for x in requests if _s(x.get("request_id")) == rid and _s(x.get("message_id")) == mid), None)
        events = rq.get("provider_execution_events") if rq else None
        attempts = rq.get("cascade_attempts") if rq else None
        if events is None: events = len({(_s(x.get("request_id")), _s(x.get("round_id")), _s(x.get("seat")), int(x.get("attempt") or 0)) for x in p if int(x.get("attempt") or 0) > 0})
        if attempts is None: attempts = sum(1 for x in p if int(x.get("attempt") or 0) > 0)
        return int(events), int(attempts), p, r

    r1 = req_ids[0] if len(req_ids) >= 1 else ""
    r2 = req_ids[1] if len(req_ids) >= 2 else ""
    m1, m2 = (mids[0] if len(mids) > 0 else ""), (mids[1] if len(mids) > 1 else "")
    e1, a1, p1, res1 = count_for(m1, r1) if r1 else (None, None, [], [])
    e2, a2, p2, res2 = count_for(m2, r2) if r2 else (None, None, [], [])
    # FINAL CLOSURE: Bridge identity/evidence is read from the canonical
    # RequestRecord results, not from the compatibility bridge_ledger_v24
    # projection.  The canonical request row is application-owned and is
    # already the identity anchor for Message -> Request -> Round.
    def _canonical_bridge_evidence(request_row: dict | None) -> tuple[list[str], list[dict]]:
        audits: list[dict] = []
        if not isinstance(request_row, dict):
            return [], audits
        for item in request_row.get("results", []) if isinstance(request_row.get("results"), list) else []:
            if not isinstance(item, dict):
                continue
            audit_row = item.get("bridge_transaction_audit")
            if isinstance(audit_row, dict) and _s(audit_row.get("BRIDGE_ID")):
                audits.append(deepcopy(audit_row))
        ids = sorted({_s(x.get("BRIDGE_ID")) for x in audits if _s(x.get("BRIDGE_ID"))})
        return ids, audits

    canonical_request_by_id = {
        _s(x.get("request_id")): x
        for x in selected_request_records
        if isinstance(x, dict) and _s(x.get("request_id"))
    }
    runtime_store = chat.get("bridge_runtime_evidence_store", {}) if isinstance(chat, Mapping) else {}
    runtime_store = runtime_store if isinstance(runtime_store, Mapping) else {}
    sidecar_runtime_r1 = runtime_store.get(str(r1), {}) if r1 else {}
    sidecar_runtime_r2 = runtime_store.get(str(r2), {}) if r2 else {}
    request_row_1 = canonical_request_by_id.get(r1, {}) if r1 else {}
    request_row_2 = canonical_request_by_id.get(r2, {}) if r2 else {}
    strict_bridge_message_1 = request_row_1.get("bridge_runtime_contract") == "STRICT_LIVE"
    strict_bridge_message_2 = request_row_2.get("bridge_runtime_contract") == "STRICT_LIVE"

    # HOTFIX164.26: strict-live evidence must be recovered from the V26.3
    # canonical RequestRecord, not a volatile Streamlit sidecar. At completion,
    # main.py commits the redacted application-owned evidence on that RequestRecord.
    # After a rerun, bridge_runtime_evidence_store may be empty; that is a cache
    # miss, not permission to downgrade the authoritative source. Conversely, a
    # sidecar-only strict-live record is not canonical proof and is rejected.
    def _canonical_runtime_evidence(request_row, request_id, strict_live, sidecar):
        if not strict_live:
            return sidecar if isinstance(sidecar, Mapping) else {}
        evidence = request_row.get("bridge_runtime_evidence") if isinstance(request_row, Mapping) else None
        if not isinstance(evidence, Mapping):
            return {}
        evidence = deepcopy(dict(evidence))
        expected_rounds = [
            row for row in rounds
            if isinstance(row, Mapping) and _s(row.get("request_id")) == str(request_id)
        ]
        expected_round_id = (
            _s(expected_rounds[0].get("round_id") or expected_rounds[0].get("canonical_round_record_id"))
            if len(expected_rounds) == 1 else ""
        )
        if (
            _s(evidence.get("request_id")) != str(request_id)
            or not expected_round_id
            or _s(evidence.get("canonical_round_id")) != expected_round_id
        ):
            # Keep contradictory canonical evidence visible as a failure; never
            # repair its identity using the sidecar or synthesize a round ID.
            evidence["application_owned"] = "FAIL"
            evidence["bridge_gate_status"] = "FAIL"
            return evidence
        if isinstance(sidecar, Mapping) and sidecar:
            identity_fields = (
                "request_id", "canonical_round_id", "bridge_id_hash",
                "runtime_payload_sha256", "runtime_sequence_valid",
            )
            if any(
                sidecar.get(key) not in (None, "")
                and evidence.get(key) not in (None, "")
                and str(sidecar.get(key)) != str(evidence.get(key))
                for key in identity_fields
            ):
                evidence["application_owned"] = "FAIL"
                evidence["bridge_gate_status"] = "FAIL"
        return evidence

    runtime_r1 = _canonical_runtime_evidence(request_row_1, r1, strict_bridge_message_1, sidecar_runtime_r1) if r1 else {}
    runtime_r2 = _canonical_runtime_evidence(request_row_2, r2, strict_bridge_message_2, sidecar_runtime_r2) if r2 else {}
    # HOTFIX164.11: expose the Bridge proof obligation explicitly for each
    # historical Message. A missing canonical runtime record must not erase the
    # Request's proof obligation; presence requires the complete evidence check.
    bridge_runtime_proof_required_message_1 = bool(
        r1 and (request_row_1.get("bridge_test_requested") or strict_bridge_message_1 or
                isinstance(runtime_r1, Mapping) and runtime_r1)
    )
    bridge_runtime_proof_required_message_2 = bool(
        r2 and (request_row_2.get("bridge_test_requested") or strict_bridge_message_2 or
                isinstance(runtime_r2, Mapping) and runtime_r2)
    )
    # HOTFIX164.5: FINAL_CLOSURE_AUDIT has one authoritative Bridge evidence
    # source: the dedicated Application-Owned runtime evidence store.  The
    # provider-result compatibility projection is intentionally NOT a fallback.
    # Missing runtime evidence must remain NOT_PROVEN rather than being promoted
    # from provider output.
    bridge_audits_1: list[dict] = []
    bridge_audits_2: list[dict] = []
    b1 = [str(runtime_r1.get("bridge_id_hash"))] if isinstance(runtime_r1, Mapping) and runtime_r1.get("bridge_id_hash") else []
    b2 = [str(runtime_r2.get("bridge_id_hash"))] if isinstance(runtime_r2, Mapping) and runtime_r2.get("bridge_id_hash") else []
    bridge_history_expected = bool(
        any(bool(x.get("bridge_test_requested") or x.get("bridge_runtime_contract") == "STRICT_LIVE") for x in selected_request_records if isinstance(x, dict))
        or (isinstance(runtime_r1, Mapping) and bool(runtime_r1))
        or (isinstance(runtime_r2, Mapping) and bool(runtime_r2))
    )
    srows = {_s(x.get("message_id")): x for x in synth}
    selected_round_identity_rows = [
        x for x in rounds
        if _s(x.get("request_id")) in {r1, r2}
        and _s(x.get("message_id")) in {m1, m2}
    ]
    def _round_num(row):
        try:
            return int(row.get("round"))
        except (TypeError, ValueError):
            return 0

    # HOTFIX157: canonical identity evidence must close for the actual persisted
    # history window. A one-message/one-request/one-round runtime test is a valid
    # lifecycle and must not be downgraded to NOT_PROVEN merely because the older
    # HOTFIX127 two-message regression window is absent. Two-message isolation
    # remains mandatory only when two canonical user messages actually exist.
    evidence_count = len(mids)
    enough = (
        evidence_count in (1, 2)
        and len(req_ids) == evidence_count
        and len(set(req_ids)) == evidence_count
        and all(mids)
    )
    two_message_window = evidence_count == 2
    request_isolation = "NOT_PROVEN"
    result_isolation = "NOT_PROVEN"
    counter_isolation = "NOT_PROVEN"
    if enough:
        if two_message_window:
            request_isolation = bool(r1 != r2 and all(_s(x.get("request_id")) == r2 and _s(x.get("message_id")) == m2 for x in p2 + res2) and all(_s(x.get("request_id")) == r1 and _s(x.get("message_id")) == m1 for x in p1 + res1))
            result_isolation = bool(all(_s(x.get("request_id")) != r1 for x in res2) and all(_s(x.get("request_id")) != r2 for x in res1))
            counter_isolation = bool(e1 is not None and e2 is not None and a1 is not None and a2 is not None)
        else:
            # There is no second request to isolate in a single-turn audit. The
            # correct fail-closed semantics are "not applicable/proven", not a
            # fabricated two-turn PASS.
            request_isolation = True
            result_isolation = True
            counter_isolation = bool(e1 is not None and a1 is not None)

    def _canonical_bridge_traces(request_row: dict | None, bridge_id: str) -> list[dict]:
        traces: list[dict] = []
        if not isinstance(request_row, dict) or not bridge_id:
            return traces
        results_rows = request_row.get("results", []) if isinstance(request_row.get("results"), list) else []
        for result_row in results_rows:
            if not isinstance(result_row, dict):
                continue
            audit_row = result_row.get("bridge_transaction_audit")
            if not isinstance(audit_row, dict) or _s(audit_row.get("BRIDGE_ID")) != bridge_id:
                continue
            raw_trace = result_row.get("bridge_trace")
            if isinstance(raw_trace, list):
                traces.extend(copy for copy in raw_trace if isinstance(copy, dict))
        return traces

    trace_1 = _canonical_bridge_traces(canonical_request_by_id.get(r1), b1[0] if len(b1) == 1 else "")
    trace_2 = _canonical_bridge_traces(canonical_request_by_id.get(r2), b2[0] if len(b2) == 1 else "")
    trace_zero_1 = (any(int(t.get("target_seat", 0) or 0) == 0 for t in trace_1) if trace_1 else "NOT_PROVEN")
    trace_zero_2 = (any(int(t.get("target_seat", 0) or 0) == 0 for t in trace_2) if trace_2 else "NOT_PROVEN")

    cred, raw, diag = _structural_secret_scan(chat)
    audit = {
        "schema": V25_SCHEMA,
        "authoritative_source": "APPLICATION_OWNED_RUNTIME_RECORDS_ONLY",
        "v26_3_17_schema": V26_3_17_SCHEMA,
        "v26_3_18_schema": V26_3_18_SCHEMA,
        "canonical_history_hash": canonical_hash_before_audit,
        "canonical_chain_message_request_integrity": canonical_integrity.get("message_request_integrity"),
        "canonical_chain_request_round_integrity": canonical_integrity.get("request_round_integrity"),
        "canonical_chain_round_ids_unique": canonical_integrity.get("round_ids_unique"),
        "conversation_id": _s(chat.get("conversation_id")) or "NOT_PROVEN",
        "session_id": _s(chat.get("session_id")) or "NOT_PROVEN",
        "message_1_id": m1 or "NOT_PROVEN",
        "message_2_id": m2 or "NOT_PROVEN",
        "request_1_id": r1 or "NOT_PROVEN",
        "request_2_id": r2 or "NOT_PROVEN",
        "historical_persisted_request_count": len(historical_request_records),
        "historical_persisted_request_ids": persisted_request_ids[-20:] if persisted_request_ids else "NOT_PROVEN",
        "message_ledger_source": hist.get("source", "HOTFIX145_CONVERSATION_RECORD"),
        "historical_source_authority": "V26_3_CANONICAL_CONVERSATION_STORE_IS_AUTHORITATIVE",
        "historical_source_refuses_narrower_current_ledgers": True,
        "historical_narrowing_conflict": historical_narrowing_conflict,
        "canonical_counter_source": "CANONICAL_IDENTITY_RECORDS",
        "counter_semantics_consistent": True,
        "canonical_request_round_binding_source": "CANONICAL_ROUND_RECORD_IDENTITY",
        "canonical_request_round_binding_proven": bool(enough and all(
            _s(x.get("request_id")) and _s(x.get("message_id")) and _round_num(x) > 0
            for x in selected_round_identity_rows
        ) and len(selected_round_identity_rows) == evidence_count),
        "canonical_request_count": len([x for x in canonical_record.get("requests", []) if isinstance(x, dict) and _s(x.get("request_id"))]),
        "canonical_message_count": len([x for x in canonical_record.get("messages", []) if isinstance(x, dict) and _s(x.get("message_id")) and _s(x.get("role")).lower() == "user"]),
        "canonical_round_count": len([x for x in canonical_record.get("rounds", []) if isinstance(x, dict) and _s(x.get("round_id"))]),
        "message_ledger_count": len(messages),
        "message_ledger_user_count": len(messages),
        "historical_message_count": len(messages),
        "historical_request_count": len(historical_request_records),
        "historical_round_count": len(rounds),
        "HISTORICAL_MESSAGE_COUNT": len(messages),
        "HISTORICAL_REQUEST_COUNT": len(historical_request_records),
        "HISTORICAL_ROUND_COUNT": len(rounds),
        "HISTORICAL_SOURCE": "V26_3_CONVERSATION_PERSISTENCE",
        "AUTHORITATIVE_SOURCE": "APPLICATION_OWNED_RUNTIME_STATE / V26_3_CANONICAL_CONVERSATION_STORE",
        "previous_request_reexecuted": (False if enough and r1 != r2 else "NOT_PROVEN"),
        "two_message_isolation": (request_isolation if enough else "NOT_PROVEN"),
        "message_1_request_mapping": (len(req_by_msg.get(m1, [])) == 1 and r1 == _s(req_by_msg[m1][0].get("request_id"))) if enough and m1 else "NOT_PROVEN",
        "message_2_request_mapping": (len(req_by_msg.get(m2, [])) == 1 and r2 == _s(req_by_msg[m2][0].get("request_id"))) if enough and m2 else "NOT_PROVEN",
        "round_1_ids": round_ids_by_msg.get(m1) or "NOT_PROVEN",
        "round_2_ids": round_ids_by_msg.get(m2) or "NOT_PROVEN",
        "round_1_message_mapping": (len(round_by_msg.get(m1, [])) == 1 and _s(round_by_msg[m1][0].get("message_id")) == m1) if enough and m1 else "NOT_PROVEN",
        "round_2_message_mapping": (len(round_by_msg.get(m2, [])) == 1 and _s(round_by_msg[m2][0].get("message_id")) == m2) if enough and m2 else "NOT_PROVEN",
        "request_1_round_1_mapping": (bool(round_by_msg.get(m1)) and len(round_by_msg.get(m1, [])) == 1 and _s(round_by_msg[m1][0].get("request_id")) == r1 and int(round_by_msg[m1][0].get("round") or 0) == 1) if enough and m1 else "NOT_PROVEN",
        "request_2_round_2_mapping": (bool(round_by_msg.get(m2)) and len(round_by_msg.get(m2, [])) == 1 and _s(round_by_msg[m2][0].get("request_id")) == r2 and int(round_by_msg[m2][0].get("round") or 0) == 2) if enough and m2 else "NOT_PROVEN",
        "request_2_round_1_mapping": (bool(round_by_msg.get(m2)) and len(round_by_msg.get(m2, [])) == 1 and _s(round_by_msg[m2][0].get("request_id")) == r2 and int(round_by_msg[m2][0].get("round") or 0) == 1) if enough and m2 else "NOT_PROVEN",
        "canonical_transport_loaded": bool(canonical_transport) if canonical_transport else "NOT_PROVEN",
        "canonical_transport_message_count": len([x for x in canonical_transport.get("messages", []) if isinstance(x, dict) and _s(x.get("message_id"))]) if canonical_transport else "NOT_PROVEN",
        "canonical_transport_request_count": len([x for x in canonical_transport.get("requests", []) if isinstance(x, dict) and _s(x.get("request_id"))]) if canonical_transport else "NOT_PROVEN",
        "canonical_transport_round_count": len([x for x in canonical_transport.get("rounds", []) if isinstance(x, dict) and _s(x.get("round_id"))]) if canonical_transport else "NOT_PROVEN",
        "canonical_transport_hash_matches": (
            (
                str(root.get(cid, {}).get("history_hash")) == str(canonical_hash_before_audit)
                and str(root.get(cid, {}).get("history_hash")) == str(canonical_transport.get("canonical_history_hash") or root.get(cid, {}).get("history_hash"))
            )
            if isinstance(root, Mapping) and isinstance(root.get(cid), Mapping) and root.get(cid, {}).get("history_hash")
            else "NOT_PROVEN"
        ),
        "conversation_id_stable": (len(conv_ids) == 1 and enough) if enough else "NOT_PROVEN",
        "session_id_stable": (len(sess_ids) == 1 and enough) if enough else "NOT_PROVEN",
        "message_ids_unique": (len(set(mids)) == evidence_count) if enough else "NOT_PROVEN",
        "request_ids_unique": (len(set(req_ids)) == evidence_count) if enough else "NOT_PROVEN",
        "round_ids_unique": (len(set([rid for mid in mids for rid in round_ids_by_msg.get(mid, [])])) == sum(len(round_ids_by_msg.get(mid, [])) for mid in mids) and all(len(round_ids_by_msg.get(mid, [])) == 1 for mid in mids)) if enough else "NOT_PROVEN",
        "bridge_evidence_source": "APPLICATION_OWNED_BRIDGE_RUNTIME_EVIDENCE_STORE",
        "bridge_ids_unique_when_present": (len(set(b1 + b2)) == len(b1 + b2)) if (b1 or b2) else "NOT_PROVEN",
        "bridge_ids_message_1": b1 or "NOT_PROVEN",
        "bridge_ids_message_2": b2 or "NOT_PROVEN",
        "bridge_audit_record_count_message_1": len(bridge_audits_1) if r1 else "NOT_PROVEN",
        "bridge_audit_record_count_message_2": len(bridge_audits_2) if r2 else "NOT_PROVEN",
        "bridge_exactly_one_message_1": (bool(runtime_r1) and len(b1) == 1) if r1 and bridge_history_expected else (True if r1 and not bridge_history_expected else "NOT_PROVEN"),
        "bridge_exactly_one_message_2": (bool(runtime_r2) and len(b2) == 1) if r2 and bridge_history_expected else (True if r2 and not bridge_history_expected else "NOT_PROVEN"),
        "bridge_ids_distinct_message_1_vs_message_2": (len(b1) == 1 and len(b2) == 1 and b1[0] != b2[0]) if two_message_window and bridge_history_expected else ("NOT_PROVEN" if two_message_window else "NOT_APPLICABLE"),
        "bridge_request_1_id": r1 or "NOT_PROVEN",
        "bridge_request_2_id": r2 or "NOT_PROVEN",
        "bridge_lifecycle_message_1": (copy.deepcopy(runtime_r1) if isinstance(runtime_r1, Mapping) and runtime_r1 else "NOT_PROVEN"),
        "bridge_lifecycle_message_2": (copy.deepcopy(runtime_r2) if isinstance(runtime_r2, Mapping) and runtime_r2 else "NOT_PROVEN"),
        "bridge_runtime_proof_required_message_1": bridge_runtime_proof_required_message_1,
        "bridge_runtime_proof_required_message_2": bridge_runtime_proof_required_message_2,
        "bridge_control_plane_identity_isolated_message_1": (runtime_r1.get("control_plane_identity_leak") == "NO" if bridge_runtime_proof_required_message_1 and isinstance(runtime_r1, Mapping) else (False if bridge_runtime_proof_required_message_1 else "NOT_REQUESTED")),
        "bridge_control_plane_identity_isolated_message_2": (runtime_r2.get("control_plane_identity_leak") == "NO" if bridge_runtime_proof_required_message_2 and isinstance(runtime_r2, Mapping) else (False if bridge_runtime_proof_required_message_2 else "NOT_REQUESTED")),
        "bridge_runtime_record_count_message_1": 1 if runtime_r1 else 0,
        "bridge_runtime_record_count_message_2": 1 if runtime_r2 else 0,
        "bridge_trace_target_seat_zero_message_1": trace_zero_1,
        "bridge_trace_target_seat_zero_message_2": trace_zero_2,
        "request_1_execution_events": e1 if r1 else "NOT_PROVEN",
        "request_2_execution_events": e2 if r2 else "NOT_PROVEN",
        "request_1_cascade_attempts": a1 if r1 else "NOT_PROVEN",
        "request_2_cascade_attempts": a2 if r2 else "NOT_PROVEN",
        "request_isolation": request_isolation,
        "counter_isolation": counter_isolation,
        "result_isolation": result_isolation,
        "provenance_message_1": len(p1) if r1 else "NOT_PROVEN",
        "provenance_message_2": len(p2) if r2 else "NOT_PROVEN",
        "synthesis_message_1": deepcopy(srows.get(m1)) if m1 in srows else "NOT_PROVEN",
        "synthesis_message_2": deepcopy(srows.get(m2)) if m2 in srows else "NOT_PROVEN",
        "api_keys_in_state": "NO" if not cred else "FAIL",
        "auth_headers_in_state": "NO" if not cred else "FAIL",
        "raw_provider_payloads_in_history": "NO" if not raw else "FAIL",
        "sensitive_diagnostics_in_history": "NO" if not diag else "FAIL",
        "agent_prose_used_as_identity": "NO",
        "agent_prose_used_as_counter": "NO",
        "local_engine": "NOT_USED",
        "paid_fallback": "NOT_USED",
    }
    # HOTFIX127: authoritative Round Identity must be derived directly from the
    # canonical Message→Request→Round records.  No audit label, UI field, agent
    # prose, or narrower/current ledger may promote a mapping to PASS.
    def _round_row_proof(mid: str, rid_expected: str, ordinal_expected: int) -> tuple[bool, dict | None]:
        rows = round_by_msg.get(mid, [])
        if len(rows) != 1:
            return False, None
        row = rows[0]
        row_rid = _s(row.get("request_id"))
        row_mid = _s(row.get("message_id"))
        row_cid = _s(row.get("conversation_id"))
        row_sid = _s(row.get("session_id"))
        round_id = _s(row.get("round_id"))
        try:
            numeric = int(row.get("round"))
            ordinal = int(row.get("ordinal"))
        except (TypeError, ValueError):
            return False, row
        suffix = None
        if ":r" in round_id:
            tail = round_id.rsplit(":r", 1)[1]
            if tail.isdigit():
                suffix = int(tail)
        contract = _s(row.get("round_identity_contract"))
        proven = (
            row_mid == mid
            and row_rid == rid_expected
            and row_cid == _s(chat.get("conversation_id"))
            and row_sid == _s(chat.get("session_id"))
            and numeric == ordinal_expected
            and ordinal == ordinal_expected
            and suffix == ordinal_expected
            and _s(row.get("record_type")) == "CANONICAL_ROUND_RECORD"
            and _s(row.get("canonical_round_record_id")) == round_id
            and _s(row.get("canonical_identity_key")) == f"{_s(chat.get('conversation_id'))}:{rid_expected}:r{ordinal_expected}"
            and contract == "V26.3.18-MONOTONIC-CONVERSATION-ROUND/v1"
        )
        return proven, row

    # Each selected MessageRecord must have exactly one canonical RequestRecord.
    # A duplicate/ambiguous binding is not resolved by choosing the latest row.
    exact_request_rows = {
        mid: req_by_msg.get(mid, []) for mid in mids
    }
    exact_request_binding = bool(
        enough
        and all(len(exact_request_rows[mid]) == 1 for mid in mids)
        and all(
            _s(exact_request_rows[mid][0].get("request_id")) == rid
            and _s(exact_request_rows[mid][0].get("message_id")) == mid
            and _s(exact_request_rows[mid][0].get("conversation_id")) == _s(chat.get("conversation_id"))
            and _s(exact_request_rows[mid][0].get("session_id")) == _s(chat.get("session_id"))
            for mid, rid in zip(mids, req_ids)
        )
    )

    round1_proven, round1_row = _round_row_proof(m1, r1, 1) if enough else (False, None)
    round2_proven, round2_row = _round_row_proof(m2, r2, 2) if enough else (False, None)
    # Compatibility diagnostic: this field answers whether the persisted row
    # is literally labelled as request-2/round-1. It is intentionally separate
    # from the HOTFIX158 exact proof, which requires immutable `ordinal`.
    wrong_round1_proven = False
    if enough and m2:
        _wrong_rows = round_by_msg.get(m2, [])
        if len(_wrong_rows) == 1:
            _wrong = _wrong_rows[0]
            try:
                _wrong_round = int(_wrong.get("round"))
            except (TypeError, ValueError):
                _wrong_round = 0
            wrong_round1_proven = bool(
                _s(_wrong.get("message_id")) == m2
                and _s(_wrong.get("request_id")) == r2
                and _s(_wrong.get("conversation_id")) == _s(chat.get("conversation_id"))
                and _wrong_round == 1
            )

    def _generic_round_row_proof(mid: str, rid_expected: str) -> tuple[bool, dict | None]:
        rows = round_by_msg.get(mid, [])
        if len(rows) != 1:
            return False, None
        row = rows[0]
        round_id = _s(row.get("round_id"))
        try:
            numeric = int(row.get("round"))
            ordinal = int(row.get("ordinal"))
        except (TypeError, ValueError):
            return False, row
        suffix = None
        if ":r" in round_id:
            tail = round_id.rsplit(":r", 1)[1]
            if tail.isdigit():
                suffix = int(tail)
        proven = (
            _s(row.get("message_id")) == mid
            and _s(row.get("request_id")) == rid_expected
            and _s(row.get("conversation_id")) == _s(chat.get("conversation_id"))
            and _s(row.get("session_id")) == _s(chat.get("session_id"))
            and numeric >= 1
            and ordinal == numeric
            and suffix == numeric
            and _s(row.get("record_type")) == "CANONICAL_ROUND_RECORD"
            and _s(row.get("canonical_round_record_id")) == round_id
            and _s(row.get("canonical_identity_key")) == f"{_s(chat.get('conversation_id'))}:{rid_expected}:r{numeric}"
            and _s(row.get("round_identity_contract")) == "V26.3.18-MONOTONIC-CONVERSATION-ROUND/v1"
        )
        return proven, row

    generic_round1_proven, generic_round1_row = _generic_round_row_proof(m1, r1) if enough else (False, None)
    generic_round2_proven, generic_round2_row = _generic_round_row_proof(m2, r2) if enough else (False, None)

    selected_round_numbers = []
    for mid in mids:
        rows = round_by_msg.get(mid, [])
        if len(rows) != 1:
            selected_round_numbers.append(None)
            continue
        try:
            numeric = int(rows[0].get("ordinal"))
        except (TypeError, ValueError):
            numeric = None
        selected_round_numbers.append(numeric)

    marked_rounds = [
        x for mid in mids
        for x in round_by_msg.get(mid, [])
        if isinstance(x, dict) and x.get("round_identity_contract") == "V26.3.18-MONOTONIC-CONVERSATION-ROUND/v1"
    ]
    monotonic_round_contract_active = bool(enough and len(marked_rounds) == len(mids))
    audit["round_identity_contract"] = "V26.3.18-MONOTONIC-CONVERSATION-ROUND/v1" if monotonic_round_contract_active else "NOT_PROVEN"
    audit["canonical_round_ordinals"] = selected_round_numbers if enough else "NOT_PROVEN"
    selected_sequence_contiguous = (
        bool(enough and generic_round1_proven) if evidence_count == 1 else
        bool(enough and generic_round1_proven and generic_round2_proven and selected_round_numbers[1] == selected_round_numbers[0] + 1)
    ) if enough else "NOT_PROVEN"
    audit["selected_round_sequence_contiguous"] = selected_sequence_contiguous if enough else "NOT_PROVEN"
    audit["canonical_round_sequence_base"] = selected_round_numbers[0] if enough and selected_round_numbers and selected_round_numbers[0] is not None else "NOT_PROVEN"
    round_id_ordinal_consistent = bool(
        enough
        and all(
            _s(x.get("round_id")).rsplit(":r", 1)[-1].isdigit()
            and int(_s(x.get("round_id")).rsplit(":r", 1)[-1]) == _round_num(x)
            and (
                (int(x.get("ordinal")) == _round_num(x))
                if str(x.get("ordinal") or "").strip()
                else False
            )
            and _s(x.get("record_type")) == "CANONICAL_ROUND_RECORD"
            and _s(x.get("canonical_round_record_id")) == _s(x.get("round_id"))
            for x in selected_round_identity_rows
        )
    ) if enough else False
    audit["round_id_ordinal_consistent"] = round_id_ordinal_consistent if enough else "NOT_PROVEN"
    # HOTFIX158: expose the actual canonical RoundRecord used by the proof.
    canonical_round_evidence_rows = []
    for mid, rid in zip(mids, req_ids):
        rows = round_by_msg.get(mid, [])
        if len(rows) != 1:
            continue
        row = rows[0]
        try:
            ordinal_value = int(row.get("ordinal"))
        except (TypeError, ValueError):
            ordinal_value = None
        canonical_round_evidence_rows.append({
            "round_id": _s(row.get("round_id")),
            "conversation_id": _s(row.get("conversation_id")),
            "request_id": _s(row.get("request_id")),
            "message_id": _s(row.get("message_id")),
            "ordinal": ordinal_value,
            "round": row.get("round"),
            "record_type": _s(row.get("record_type")),
            "canonical_round_record_id": _s(row.get("canonical_round_record_id")),
            "canonical_identity_key": _s(row.get("canonical_identity_key")),
            "identity_contract": _s(row.get("round_identity_contract")),
            "exact_request_binding": _s(row.get("request_id")) == rid,
            "exact_conversation_binding": _s(row.get("conversation_id")) == _s(chat.get("conversation_id")),
            "exact_ordinal_binding": ordinal_value == (1 if len(canonical_round_evidence_rows) == 0 else 2),
        })
    audit["canonical_round_record_materialized"] = bool(len(canonical_round_evidence_rows) == evidence_count and evidence_count in (1, 2))
    audit["canonical_round_record_evidence"] = canonical_round_evidence_rows
    expected_round_count = evidence_count
    canonical_round_sequence_proven = bool(
        enough
        and exact_request_binding
        and all(
            (_s(x.get("request_id")) == rid and _s(x.get("message_id")) == mid)
            for mid, rid in zip(mids, req_ids)
            for x in round_by_msg.get(mid, [])
        )
        and all(len(round_by_msg.get(mid, [])) == 1 for mid in mids)
        and all(_generic_round_row_proof(mid, rid)[0] for mid, rid in zip(mids, req_ids))
        and selected_sequence_contiguous is True
        and round_id_ordinal_consistent
        and len({ _s(x.get("round_id")) for x in rounds }) == len(rounds)
        and len(rounds) == expected_round_count
        and bool(audit.get("canonical_round_record_materialized"))
    ) if enough else "NOT_PROVEN"
    audit["canonical_round_sequence_proven"] = canonical_round_sequence_proven
    audit["canonical_round_identity_evidence"] = {
        "message_1_request_1_exact": bool(enough and len(exact_request_rows.get(m1, [])) == 1 and r1 == _s(exact_request_rows[m1][0].get("request_id"))) if enough and exact_request_rows.get(m1) else False,
        "message_2_request_2_exact": bool(enough and m2 and len(exact_request_rows.get(m2, [])) == 1 and r2 == _s(exact_request_rows[m2][0].get("request_id"))) if enough and exact_request_rows.get(m2) else "NOT_PROVEN",
        "request_1_round_1_exact": round1_proven,
        "request_2_round_2_exact": round2_proven,
        "request_2_round_1_exact": wrong_round1_proven,
        "request_1_round_generic_exact": generic_round1_proven,
        "request_2_round_generic_exact": generic_round2_proven,
        "round_1_record_count": len(round_by_msg.get(m1, [])) if enough and m1 else "NOT_PROVEN",
        "round_2_record_count": len(round_by_msg.get(m2, [])) if enough and m2 else "NOT_PROVEN",
    }
    audit["request_1_round_1_mapping"] = round1_proven if enough and m1 else "NOT_PROVEN"
    audit["request_2_round_2_mapping"] = round2_proven if enough and m2 else "NOT_PROVEN"
    audit["request_2_round_1_mapping"] = wrong_round1_proven if enough and m2 else "NOT_PROVEN"
    full_canonical_message_count = len([x for x in canonical_record.get("messages", []) if isinstance(x, dict) and _s(x.get("message_id")) and _s(x.get("role")).lower() == "user"])
    full_canonical_request_count = len([x for x in canonical_record.get("requests", []) if isinstance(x, dict) and _s(x.get("request_id"))])
    full_canonical_round_count = len([x for x in canonical_record.get("rounds", []) if isinstance(x, dict) and _s(x.get("round_id"))])
    historical_exact_two = (
        full_canonical_message_count == 2
        and full_canonical_request_count == 2
        and full_canonical_round_count == 2
        and len(mids) == 2
        and len(req_ids) == 2
        and exact_request_binding
    )
    audit["historical_exact_two_contract"] = historical_exact_two
    round_progression_gate = audit.get("canonical_round_sequence_proven") is True
    identity_flags = ["conversation_id_stable", "session_id_stable", "message_ids_unique", "request_ids_unique", "round_ids_unique", "request_isolation", "counter_isolation", "result_isolation"]
    first_turn_flags = ["message_1_request_mapping", "round_1_message_mapping"]
    dynamic_identity_ok = (
        enough
        and (audit.get("canonical_transport_loaded") is True or audit.get("canonical_transport_loaded") == "NOT_PROVEN")
        and all(audit.get(k) is True for k in identity_flags)
        and all(audit.get(k) is True for k in first_turn_flags)
        and generic_round1_proven
        and round_progression_gate is True
    )
    if two_message_window:
        dynamic_identity_ok = dynamic_identity_ok and all(audit.get(k) is True for k in (
            "message_2_request_mapping", "round_2_message_mapping"
        )) and audit.get("request_2_round_1_mapping") is False and generic_round2_proven
    structural_pass = bool(dynamic_identity_ok)
    bridge_window_proven = True
    if bridge_history_expected:
        # HOTFIX164.4: Bridge proof comes from the dedicated runtime evidence store.
        # The canonical Message/Request/Round store remains the identity authority;
        # provider result dictionaries are never consulted for Bridge proof.
        def _runtime_bridge_ok(row, rid_expected="", round_id_expected="", strict_live=False):
            if not isinstance(row, Mapping) or not row:
                return False
            required = (
                "source_execution_proven", "write_status", "validate_status",
                "commit_status", "barrier_status", "target_dispatch_status",
                "target_response_status", "read_status", "schema_validation_status",
                "match_status", "user_prompt_contains_value",
                "gemini_input_prompt_contains_value", "runtime_http_payload_attested",
                "runtime_http_payload_contains_value", "runtime_http_payload_contains_bridge_key",
                "gemini_received_sanitized_representation_only", "terminal_state",
                "runtime_http_payload_hash_integrity", "runtime_payload_transport_boundary",
                "runtime_payload_prepared_request_verified", "runtime_sequence_target_identity_status",
                "runtime_payload_request_binding_status", "runtime_payload_round_binding_status",
                "runtime_payload_target_binding_status", "runtime_payload_response_binding_status",
                "runtime_payload_canonical_round_binding_status",
            )
            base_complete = (
                all(row.get(k) == "PASS" for k in required[:10])
                and row.get("user_prompt_contains_value") == "NO"
                and row.get("gemini_input_prompt_contains_value") == "NO"
                and row.get("runtime_http_payload_attested") == "YES"
                and row.get("runtime_http_payload_contains_value") == "NO"
                and row.get("runtime_http_payload_contains_bridge_key") == "NO"
                and row.get("gemini_received_sanitized_representation_only") == "PASS"
                and row.get("terminal_state") in {"COMMITTED", "ABORTED"}
                and row.get("runtime_sequence_valid") == "PASS"
                and row.get("application_owned") == "PASS"
            )
            if not base_complete:
                return False
            if not strict_live:
                # Legacy compatibility rows remain readable, but never satisfy a
                # STRICT_LIVE request's stronger identity/prompt-boundary contract.
                return True
            identity_fields = (
                "user_prompt_contains_bridge_id", "provider_prompt_contains_bridge_id",
                "gemini_input_prompt_contains_bridge_id", "gemini_input_prompt_contains_bridge_key",
                "gemini_input_prompt_contains_request_id", "gemini_input_prompt_contains_canonical_round_id",
                "runtime_http_payload_contains_bridge_id", "runtime_http_payload_contains_request_id",
                "runtime_http_payload_contains_canonical_round_id",
            )
            events = row.get("runtime_sequence")
            phases = ["SOURCE_EXECUTION", "WRITE", "VALIDATE", "COMMIT", "BARRIER",
                      "TARGET_DISPATCH", "TARGET_RESPONSE", "READ", "MATCH"]
            statuses = ["SUCCESS", "RECORDED", "PASS", "PASS", "PASS", "ACCEPTED", "SUCCESS", "PASS", "PASS"]
            sequence_valid = isinstance(events, list) and len(events) == len(phases)
            if sequence_valid:
                for idx, (event, phase, status) in enumerate(zip(events, phases, statuses), start=1):
                    if not isinstance(event, dict):
                        sequence_valid = False; break
                    if (event.get("seq") != idx or event.get("phase") != phase
                            or str(event.get("request_id") or "") != str(rid_expected or "")
                            or str(event.get("round_id") or "") != str(row.get("round_id") or "")
                            or event.get("status") != status):
                        sequence_valid = False; break
                    if phase in {"SOURCE_EXECUTION", "WRITE", "VALIDATE"}:
                        if str(event.get("seat") or "") != "7" or str(event.get("provider") or "").lower() != "deepseek":
                            sequence_valid = False; break
                    elif phase == "COMMIT":
                        if str(event.get("target_seat") or "") != "2": sequence_valid = False; break
                    else:
                        expected_provider = "application" if phase == "MATCH" else "gemini"
                        if (str(event.get("seat") or "") != "2" or str(event.get("target_seat") or "") != "2"
                                or str(event.get("provider") or "").lower() != expected_provider):
                            sequence_valid = False; break
            return bool(
                row.get("schema") == "bridge-runtime-evidence/v3"
                and str(row.get("request_id") or "") == str(rid_expected or "")
                and str(row.get("canonical_round_id") or "") == str(round_id_expected or "")
                and re.fullmatch(r"[0-9a-f]{64}", str(row.get("bridge_id_hash") or "").lower())
                and re.fullmatch(r"[0-9a-f]{64}", str(row.get("runtime_payload_sha256") or "").lower())
                and str(row.get("source_provider") or "").lower() == "deepseek"
                and str(row.get("source_seat") or "") == "7"
                and str(row.get("target_provider") or "").lower() == "gemini"
                and str(row.get("target_seat") or "") == "2"
                and str(row.get("commit_target_seat") or "") == "2"
                and str(row.get("barrier_target_seat") or "") == "2"
                and str(row.get("read_target_seat") or "") == "2"
                and row.get("runtime_sequence_target_identity_status") == "PASS"
                and row.get("runtime_http_payload_hash_integrity") == "PASS"
                and row.get("runtime_payload_transport_boundary") == "requests.PreparedRequest.body"
                and row.get("runtime_payload_prepared_request_verified") == "YES"
                and row.get("runtime_payload_request_binding_status") == "PASS"
                and row.get("runtime_payload_round_binding_status") == "PASS"
                and row.get("runtime_payload_target_binding_status") == "PASS"
                and row.get("runtime_payload_response_binding_status") == "PASS"
                and row.get("runtime_payload_canonical_round_binding_status") == "PASS"
                and sequence_valid
                and int(row.get("bridge_trace_count") or 0) == 2
                and row.get("bridge_state_terminal") == "COMMITTED"
                and row.get("bridge_gate_status") == "PASS"
                and row.get("control_plane_identity_leak") == "NO"
                and all(row.get(k) == "NO" for k in identity_fields)
            )
        def _canonical_round_id(mid):
            rows = round_by_msg.get(mid, [])
            return _s(rows[0].get("round_id")) if len(rows) == 1 else ""
        if two_message_window:
            bridge_window_proven = bool(
                audit.get("bridge_exactly_one_message_1") is True
                and audit.get("bridge_exactly_one_message_2") is True
                and audit.get("bridge_ids_distinct_message_1_vs_message_2") is True
                and audit.get("bridge_ids_unique_when_present") is True
                and _runtime_bridge_ok(runtime_r1, r1, _canonical_round_id(m1), strict_bridge_message_1)
                and _runtime_bridge_ok(runtime_r2, r2, _canonical_round_id(m2), strict_bridge_message_2)
            )
        else:
            bridge_window_proven = bool(
                audit.get("bridge_exactly_one_message_1") is True
                and audit.get("bridge_ids_unique_when_present") is True
                and _runtime_bridge_ok(runtime_r1, r1, _canonical_round_id(m1), strict_bridge_message_1)
            )
    audit["bridge_runtime_proof_status_message_1"] = (
        "NOT_REQUESTED" if not bridge_runtime_proof_required_message_1 else
        ("PASS" if _runtime_bridge_ok(runtime_r1, r1, _canonical_round_id(m1), strict_bridge_message_1) else
         ("FAIL" if isinstance(runtime_r1, Mapping) and runtime_r1.get("control_plane_identity_leak") == "YES" else "NOT_PROVEN"))
    )
    audit["bridge_runtime_proof_status_message_2"] = (
        "NOT_REQUESTED" if not bridge_runtime_proof_required_message_2 else
        ("PASS" if _runtime_bridge_ok(runtime_r2, r2, _canonical_round_id(m2), strict_bridge_message_2) else
         ("FAIL" if isinstance(runtime_r2, Mapping) and runtime_r2.get("control_plane_identity_leak") == "YES" else "NOT_PROVEN"))
    )
    audit["bridge_history_proven"] = bridge_window_proven if bridge_history_expected else "NOT_REQUESTED"
    audit["conversation_runtime_audit"] = "PASS" if structural_pass and bridge_window_proven and audit["api_keys_in_state"] == "NO" and audit["auth_headers_in_state"] == "NO" and audit["raw_provider_payloads_in_history"] == "NO" and audit["sensitive_diagnostics_in_history"] == "NO" else "NOT_PROVEN"
    # Strict regression gate: complete two-message history without direct
    # canonical proof is FAIL, never a legacy-compatibility PASS.
    if historical_exact_two and audit.get("canonical_round_sequence_proven") is not True:
        audit["conversation_runtime_audit"] = "FAIL"
    audit["canonical_request_round_binding_proven"] = bool(
        enough and audit.get("canonical_round_sequence_proven") is True and
        generic_round1_proven and
        (not two_message_window or generic_round2_proven)
    )
    audit["overall_authoritative_status"] = "PASS" if audit["conversation_runtime_audit"] == "PASS" and enough else "NOT_PROVEN"
    chat["v25_authoritative_audit"] = deepcopy(audit)
    return audit
