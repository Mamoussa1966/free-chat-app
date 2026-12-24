from __future__ import annotations

import hashlib
import json
from types import SimpleNamespace

import main


REQUEST_ID = "normal-handoff-round-request"
SOURCE_TEXT = "X9K2M5P1Q8R4"


def _seats():
    return (
        SimpleNamespace(
            key="cloudflare_workers_ai",
            name="Cloudflare Workers AI",
            label="Cloudflare Workers AI",
            room_slot=9,
            kind="cloudflare_workers_ai",
        ),
        SimpleNamespace(
            key="groq_cloud",
            name="Groq Cloud",
            label="Groq Cloud",
            room_slot=8,
            kind="chat_completions",
        ),
    )


def _run_round(
    monkeypatch,
    *,
    include_groq_attestation=True,
    independent_provider_context=False,
    peer_review_context_by_seat=None,
    chat_messages=None,
    cloudflare_content=SOURCE_TEXT,
    on_seat_result=None,
):
    seats = _seats()
    calls = []
    provider_contexts = []
    monkeypatch.setattr(main, "get_seats", lambda: seats)
    monkeypatch.setattr(main, "_dispatch_gate", lambda *args, **kwargs: (True, "READY_FREE_MODEL"))
    monkeypatch.setattr(main, "_render_live_cascade_telemetry", lambda result: None)

    def fake_call_seat(
        seat,
        user_prompt,
        shared_context,
        round_no,
        local_fallback,
        credential,
        attachments=None,
        model_candidates=None,
        deadline=None,
        request_id="",
    ):
        calls.append(seat.key)
        provider_contexts.append((seat.key, str(shared_context or "")))
        model = (model_candidates or ("test-model",))[0]
        actual_prompt = "\n\n".join(
            part for part in (str(user_prompt or ""), str(shared_context or "")) if part
        )
        result = {
            "seat": seat.key,
            "name": seat.name,
            "label": seat.label,
            "status": "SUCCESS",
            "classification": "SUCCESS",
            "mode": "official",
            "model": model,
            "executed_model": model,
            "provider_reported_model": model,
            "content": cloudflare_content if seat.key == "cloudflare_workers_ai" else SOURCE_TEXT,
            "error": None,
            "latency": 0.01,
            "attempted_models": [model],
            "attempt_diagnostics": [],
            "attempt_summaries": [],
            "attempt_telemetry": [],
            "runtime_execution_events": [{
                "provider": seat.key,
                "attempt": 1,
                "model": model,
                "status": "SUCCESS",
                "execution_started": True,
                "execution_time": 0.01,
                "status_code": 200,
                "request_id": request_id,
                "round": round_no,
                "attempt_id": f"{request_id}:r{round_no}:a1",
            }],
            "official_authenticated": True,
            "request_id": request_id,
            "round": round_no,
            "_provider_input_prompt": actual_prompt,
        }
        if seat.key == "groq_cloud" and include_groq_attestation:
            payload = {
                "model": model,
                "messages": [{"role": "user", "content": actual_prompt}],
            }
            payload_json = json.dumps(
                payload,
                ensure_ascii=False,
                sort_keys=True,
                separators=(",", ":"),
            )
            result["_runtime_payload_attestation"] = {
                "payload_json": payload_json,
                "payload_sha256": hashlib.sha256(payload_json.encode("utf-8")).hexdigest(),
                "prepared_request_verified": True,
                "transport_boundary": "requests.PreparedRequest.body",
                "transport_attempt_status": "HTTP_RESPONSE_RECEIVED",
                "transport_response_received": True,
                "transport_response_attached": True,
                "transport_http_status_code": 200,
                "request_id": request_id,
                "round_no": round_no,
                "seat_key": seat.key,
                "seat_slot": seat.room_slot,
                "executed_model": model,
            }
        return result

    monkeypatch.setattr(main, "call_seat", fake_call_seat)
    results = main._run_round(
        "Repeat the Cloudflare token from the shared context exactly.",
        {"messages": list(chat_messages or [])},
        1,
        {"cloudflare_workers_ai": "test-token", "groq_cloud": "test-token"},
        [],
        {
            "cloudflare_workers_ai": ("@cf/zai-org/glm-4.7-flash",),
            "groq_cloud": ("openai/gpt-oss-20b",),
        },
        "normal-handoff-message",
        None,
        REQUEST_ID,
        selected_seat_keys=("cloudflare_workers_ai", "groq_cloud"),
        independent_provider_context=independent_provider_context,
        peer_review_context_by_seat=peer_review_context_by_seat,
        on_seat_result=on_seat_result,
    )
    return calls, {row["seat"]: row for row in results}, provider_contexts


def _persisted_chat(by_seat):
    return {
        "request_records": [{
            "request_id": REQUEST_ID,
            "results": [
                main._public_result(by_seat["cloudflare_workers_ai"]),
                main._public_result(by_seat["groq_cloud"]),
            ],
        }]
    }


def test_normal_cloudflare_to_groq_round_emits_and_persists_exact_body_receipt(monkeypatch):
    calls, by_seat, _ = _run_round(monkeypatch)

    assert calls == ["cloudflare_workers_ai", "groq_cloud"]
    groq = by_seat["groq_cloud"]
    receipts = groq["context_handoff_receipts"]
    assert len(receipts) == 1

    receipt = receipts[0]
    assert receipt["source_seat_key"] == "cloudflare_workers_ai"
    assert receipt["target_seat_key"] == "groq_cloud"
    assert receipt["source_output_available"] is True
    assert receipt["source_output_in_target_payload"] == "YES"
    assert receipt["target_shared_context_in_prepared_payload"] == "YES"
    assert receipt["target_prepared_payload_verified"] is True
    assert receipt["target_transport_attempt_status"] == "HTTP_RESPONSE_RECEIVED"
    assert receipt["target_http_status_code"] == 200
    assert receipt["target_response_received"] is True
    assert receipt["handoff_status"] == "PASS"
    assert SOURCE_TEXT not in json.dumps(receipt)
    assert "payload_json" not in receipt

    public_groq = main._public_result(groq)
    assert public_groq.get("context_handoff_receipts"), (
        "public projection dropped handoff receipt: " + repr(receipt)
    )
    saved_projection = main._safe_saved_context_handoff_receipts(public_groq)
    assert saved_projection, (
        "safe persistence projection dropped handoff receipt: " + repr(receipt)
    )
    assert main._safe_saved_context_handoff_receipts({
        "context_handoff_receipts": saved_projection
    }) == saved_projection, "safe receipt projection must be idempotent"

    latest = main._latest_seat_execution_result(_persisted_chat(by_seat), "groq_cloud")
    assert latest is not None
    status = main._seat_execution_status(latest)
    assert status["context_handoff_receipts"][0]["handoff_status"] == "PASS"
    assert status["context_handoff_receipt_missing"] is False


def test_long_cloudflare_result_is_shared_as_a_balanced_verified_free_excerpt(monkeypatch):
    sections = [
        f"THEME {number} — TECHNICAL ANALYSIS\n" + (f"theme-{number}-detail " * 520)
        for number in range(1, 5)
    ]
    long_source = "\n\n".join(sections)
    direct_excerpt = main.SharedContextBridge._bounded_source_excerpt(long_source, 7_700)
    assert all(
        f"THEME {number} — TECHNICAL ANALYSIS" in direct_excerpt
        for number in range(1, 5)
    )

    calls, by_seat, contexts = _run_round(
        monkeypatch,
        cloudflare_content=long_source,
    )

    assert calls == ["cloudflare_workers_ai", "groq_cloud"]
    groq_context = dict(contexts)["groq_cloud"]
    delivered_excerpt = groq_context.split("Source output excerpt:\n", 1)[1]
    missing_themes = [
        number for number in range(1, 5)
        if f"THEME {number} — TECHNICAL ANALYSIS" not in delivered_excerpt
    ]
    assert not missing_themes, (
        f"Groq context chars={len(groq_context)}, excerpt chars={len(delivered_excerpt)}, "
        f"missing themes={missing_themes}, excerpt head={delivered_excerpt[:160]!r}"
    )
    assert "characters omitted within this theme" in delivered_excerpt

    receipt = by_seat["groq_cloud"]["context_handoff_receipts"][0]
    canonical_source = long_source.strip()
    assert receipt["source_output_available"] is True
    assert receipt["source_output_sha256"] == hashlib.sha256(canonical_source.encode()).hexdigest()
    assert receipt["source_output_chars"] == len(canonical_source)
    assert receipt["source_output_delivery_mode"] == "BOUNDED_EXCERPT"
    assert receipt["source_excerpt_chars"] < len(long_source)
    assert receipt["source_output_in_target_payload"] == "PARTIAL"
    assert receipt["target_shared_context_in_prepared_payload"] == "YES"
    assert receipt["target_prepared_payload_verified"] is True
    assert receipt["handoff_status"] == "BOUNDED_SOURCE_EXCERPT_INCLUDED"
    assert receipt["source_excerpt_sha256"] == hashlib.sha256(
        groq_context.split("Source output excerpt:\n", 1)[1].encode()
    ).hexdigest()


def test_successful_pair_without_target_attestation_is_visible_as_not_proven(monkeypatch):
    calls, by_seat, _ = _run_round(monkeypatch, include_groq_attestation=False)

    assert calls == ["cloudflare_workers_ai", "groq_cloud"]
    groq = by_seat["groq_cloud"]
    assert groq["status"] == "SUCCESS"
    assert len(groq["context_handoff_receipts"]) == 1
    receipt = groq["context_handoff_receipts"][0]
    assert receipt["source_output_available"] is True
    assert receipt["target_prepared_payload_verified"] is False
    assert receipt["target_response_received"] is False
    assert receipt["handoff_status"] == "NOT_PROVEN"

    latest = main._latest_seat_execution_result(_persisted_chat(by_seat), "groq_cloud")
    assert latest is not None
    status = main._seat_execution_status(latest)
    assert status["context_handoff_receipts"][0]["handoff_status"] == "NOT_PROVEN"
    assert status["context_handoff_receipt_missing"] is False


def test_successful_cloudflare_groq_pair_with_no_saved_receipt_is_flagged_not_proven():
    chat = {
        "request_records": [{
            "request_id": REQUEST_ID,
            "results": [
                {
                    "seat": "cloudflare_workers_ai",
                    "request_id": REQUEST_ID,
                    "round": 1,
                    "status": "SUCCESS",
                    "content": SOURCE_TEXT,
                    "executed_model": "@cf/zai-org/glm-4.7-flash",
                },
                {
                    "seat": "groq_cloud",
                    "request_id": REQUEST_ID,
                    "round": 1,
                    "status": "SUCCESS",
                    "content": SOURCE_TEXT,
                    "executed_model": "openai/gpt-oss-20b",
                    "attempt_telemetry": [],
                    "context_handoff_receipts": [],
                },
            ],
        }]
    }

    latest = main._latest_seat_execution_result(chat, "groq_cloud")
    assert latest is not None
    assert latest["context_handoff_receipt_missing"] is True
    status = main._seat_execution_status(latest)
    assert status["context_handoff_receipt_missing"] is True



def test_chairman_mode_isolates_cloudflare_and_groq_participant_inputs(monkeypatch):
    calls, by_seat, contexts = _run_round(
        monkeypatch,
        independent_provider_context=True,
    )
    assert calls == ["cloudflare_workers_ai", "groq_cloud"]
    assert contexts == [
        ("cloudflare_workers_ai", ""),
        ("groq_cloud", ""),
    ]
    groq_receipt = by_seat["groq_cloud"]["context_handoff_receipts"][0]
    assert groq_receipt["source_output_available"] is True
    assert groq_receipt["source_output_in_target_payload"] == "NO"
    assert groq_receipt["source_output_delivery_mode"] == "NOT_SENT"
    assert groq_receipt["target_prepared_payload_verified"] is True


def test_stage_b_peer_packets_are_target_specific_and_proven_in_prepared_payload(monkeypatch):
    packets = {
        "cloudflare_workers_ai": {
            "prompt": "ONLY_FOR_CLOUDFLARE_PEER_PACKET",
            "receipt": {
                "schema": "ai-council-peer-review-receipt/v1",
                "source_request_id": REQUEST_ID,
                "source_round": 1,
                "target_seat_key": "cloudflare_workers_ai",
                "original_response_sha256": hashlib.sha256(b"cf-original").hexdigest(),
                "peer_source_seat_keys": ["groq_cloud"],
                "peer_response_sha256": [hashlib.sha256(b"groq-original").hexdigest()],
                "packet_sha256": hashlib.sha256(b"ONLY_FOR_CLOUDFLARE_PEER_PACKET").hexdigest(),
                "packet_chars": len("ONLY_FOR_CLOUDFLARE_PEER_PACKET"),
                "packet_in_prepared_payload": "NOT_PROVEN",
                "target_prepared_payload_verified": False,
            },
        },
        "groq_cloud": {
            "prompt": "ONLY_FOR_GROQ_PEER_PACKET",
            "receipt": {
                "schema": "ai-council-peer-review-receipt/v1",
                "source_request_id": REQUEST_ID,
                "source_round": 1,
                "target_seat_key": "groq_cloud",
                "original_response_sha256": hashlib.sha256(b"groq-original").hexdigest(),
                "peer_source_seat_keys": ["cloudflare_workers_ai"],
                "peer_response_sha256": [hashlib.sha256(b"cf-original").hexdigest()],
                "packet_sha256": hashlib.sha256(b"ONLY_FOR_GROQ_PEER_PACKET").hexdigest(),
                "packet_chars": len("ONLY_FOR_GROQ_PEER_PACKET"),
                "packet_in_prepared_payload": "NOT_PROVEN",
                "target_prepared_payload_verified": False,
            },
        },
    }

    calls, by_seat, contexts = _run_round(
        monkeypatch,
        independent_provider_context=True,
        peer_review_context_by_seat=packets,
    )

    assert calls == ["cloudflare_workers_ai", "groq_cloud"]
    assert "ONLY_FOR_CLOUDFLARE_PEER_PACKET" in dict(contexts)["cloudflare_workers_ai"]
    assert "ONLY_FOR_GROQ_PEER_PACKET" not in dict(contexts)["cloudflare_workers_ai"]
    assert "ONLY_FOR_GROQ_PEER_PACKET" in dict(contexts)["groq_cloud"]
    assert "ONLY_FOR_CLOUDFLARE_PEER_PACKET" not in dict(contexts)["groq_cloud"]

    groq_receipt = by_seat["groq_cloud"]["peer_review_receipt"]
    assert groq_receipt["packet_in_prepared_payload"] == "YES"
    assert groq_receipt["target_prepared_payload_verified"] is True
    assert groq_receipt["packet_sha256"] == hashlib.sha256(
        b"ONLY_FOR_GROQ_PEER_PACKET"
    ).hexdigest()

    cloudflare_receipt = by_seat["cloudflare_workers_ai"]["peer_review_receipt"]
    assert cloudflare_receipt["packet_in_prepared_payload"] == "NOT_PROVEN"
    assert cloudflare_receipt["target_prepared_payload_verified"] is False


def test_stage_b_packet_excludes_unrelated_conversation_history(monkeypatch):
    packets = {
        "cloudflare_workers_ai": {"prompt": "CURRENT_REQUEST_PEER_PACKET_CF", "receipt": {}},
        "groq_cloud": {"prompt": "CURRENT_REQUEST_PEER_PACKET_GROQ", "receipt": {}},
    }
    stale = "STALE_OTHER_REQUEST_USER_CONTEXT_MUST_NOT_LEAK"

    _, _, contexts = _run_round(
        monkeypatch,
        independent_provider_context=True,
        peer_review_context_by_seat=packets,
        chat_messages=[{
            "role": "user",
            "request_id": "previous-request",
            "content": stale,
        }],
    )

    assert "CURRENT_REQUEST_PEER_PACKET_CF" in dict(contexts)["cloudflare_workers_ai"]
    assert "CURRENT_REQUEST_PEER_PACKET_GROQ" in dict(contexts)["groq_cloud"]
    assert stale not in dict(contexts)["cloudflare_workers_ai"]
    assert stale not in dict(contexts)["groq_cloud"]



def test_round_publishes_each_selected_seat_result_before_dispatching_the_next_seat(monkeypatch):
    callbacks = []
    dispatched = []

    def on_result(row):
        seat_key = str(row.get("seat") or "")
        callbacks.append((seat_key, tuple(dispatched), str(row.get("status") or "")))

    original_result = on_result

    def recording_call(seat, *args, **kwargs):
        dispatched.append(seat.key)
        # The existing helper's provider response path is used without any
        # network call; call_seat is replaced by a synthetic result.
        model = (kwargs.get("model_candidates") or args[6] or ("test-model",))[0]
        request_id = kwargs.get("request_id") or args[-1]
        round_no = kwargs.get("round_no") or args[3]
        return {
            "seat": seat.key,
            "name": seat.name,
            "label": seat.label,
            "status": "SUCCESS",
            "classification": "SUCCESS",
            "mode": "official",
            "model": model,
            "executed_model": model,
            "provider_reported_model": model,
            "content": f"synthetic answer {seat.key}",
            "error": None,
            "latency": 0.01,
            "attempted_models": [model],
            "attempt_diagnostics": [],
            "attempt_summaries": [],
            "attempt_telemetry": [],
            "runtime_execution_events": [{
                "provider": seat.key,
                "attempt": 1,
                "model": model,
                "status": "SUCCESS",
                "execution_started": True,
                "execution_time": 0.01,
                "status_code": 200,
                "request_id": request_id,
                "round": round_no,
                "attempt_id": f"{request_id}:r{round_no}:a1",
            }],
            "official_authenticated": True,
            "request_id": request_id,
            "round": round_no,
        }

    seats = _seats()
    monkeypatch.setattr(main, "get_seats", lambda: seats)
    monkeypatch.setattr(main, "_dispatch_gate", lambda *args, **kwargs: (True, "READY_FREE_MODEL"))
    monkeypatch.setattr(main, "_render_live_cascade_telemetry", lambda result: None)
    monkeypatch.setattr(main, "call_seat", recording_call)

    results = main._run_round(
        "progressive result checkpoint test",
        {"messages": []},
        1,
        {"cloudflare_workers_ai": "test-token", "groq_cloud": "test-token"},
        [],
        {
            "cloudflare_workers_ai": ("@cf/zai-org/glm-4.7-flash",),
            "groq_cloud": ("openai/gpt-oss-20b",),
        },
        "progress-message",
        None,
        "progress-request",
        selected_seat_keys=("cloudflare_workers_ai", "groq_cloud"),
        on_seat_result=original_result,
    )

    assert dispatched == ["cloudflare_workers_ai", "groq_cloud"]
    assert callbacks == [
        ("cloudflare_workers_ai", ("cloudflare_workers_ai",), "SUCCESS"),
        ("groq_cloud", ("cloudflare_workers_ai", "groq_cloud"), "SUCCESS"),
    ]
    assert {row["seat"] for row in results} == {"cloudflare_workers_ai", "groq_cloud"}


def test_checkpoint_callback_failure_stops_before_the_next_provider_dispatch(monkeypatch):
    calls = []

    def fail_checkpoint(row):
        raise RuntimeError(f"CHECKPOINT_FAILED:{row.get('seat')}")

    def fake_call(seat, *args, **kwargs):
        calls.append(seat.key)
        model = (args[6] or ("test-model",))[0]
        request_id = args[-1]
        round_no = args[3]
        return {
            "seat": seat.key,
            "name": seat.name,
            "label": seat.label,
            "status": "SUCCESS",
            "classification": "SUCCESS",
            "mode": "official",
            "model": model,
            "executed_model": model,
            "provider_reported_model": model,
            "content": f"synthetic answer {seat.key}",
            "attempted_models": [model],
            "attempt_diagnostics": [],
            "attempt_summaries": [],
            "attempt_telemetry": [],
            "runtime_execution_events": [{
                "provider": seat.key,
                "attempt": 1,
                "model": model,
                "status": "SUCCESS",
                "execution_started": True,
                "request_id": request_id,
                "round": round_no,
                "attempt_id": f"{request_id}:r{round_no}:a1",
            }],
            "official_authenticated": True,
            "request_id": request_id,
            "round": round_no,
        }

    seats = _seats()
    monkeypatch.setattr(main, "get_seats", lambda: seats)
    monkeypatch.setattr(main, "_dispatch_gate", lambda *args, **kwargs: (True, "READY_FREE_MODEL"))
    monkeypatch.setattr(main, "_render_live_cascade_telemetry", lambda result: None)
    monkeypatch.setattr(main, "call_seat", fake_call)

    import pytest
    with pytest.raises(RuntimeError, match="CHECKPOINT_FAILED:cloudflare_workers_ai"):
        main._run_round(
            "progressive checkpoint failure test",
            {"messages": []},
            1,
            {"cloudflare_workers_ai": "test-token", "groq_cloud": "test-token"},
            [],
            {
                "cloudflare_workers_ai": ("@cf/zai-org/glm-4.7-flash",),
                "groq_cloud": ("openai/gpt-oss-20b",),
            },
            "progress-fail-message",
            None,
            "progress-fail-request",
            selected_seat_keys=("cloudflare_workers_ai", "groq_cloud"),
            on_seat_result=fail_checkpoint,
        )

    assert calls == ["cloudflare_workers_ai"]
