from __future__ import annotations

import hashlib
import json
from types import SimpleNamespace

from main import SharedContextBridge, _safe_saved_context_handoff_receipts


def _seat(key: str, slot: int, name: str):
    return SimpleNamespace(key=key, room_slot=slot, name=name)


def _source_bridge(status="SUCCESS", content="CF_SOURCE_OUTPUT_SAFE_CANARY"):
    bridge = SharedContextBridge(request_id="request-handoff-1", round_no=1)
    source = _seat("cloudflare_workers_ai", 9, "Cloudflare Workers AI")
    bridge.record_handoff_source(
        source,
        {
            "status": status,
            "classification": status,
            "executed_model": "@cf/zai-org/glm-4.7-flash",
            "content": content,
            "error": "authorization=NEVER_PERSIST_THIS",
        },
        output_validated=(status == "SUCCESS"),
    )
    return bridge, source, content


def _attestation(payload_json, *, request_id="request-handoff-1", round_no=1,
                 target_key="groq_cloud", target_slot=8, response_attached=True,
                 response_received=True, http_status=200):
    return {
        "payload_json": payload_json,
        "payload_sha256": hashlib.sha256(payload_json.encode("utf-8")).hexdigest(),
        "request_id": request_id,
        "round_no": round_no,
        "seat_key": target_key,
        "seat_slot": target_slot,
        "prepared_request_verified": True,
        "transport_boundary": "requests.PreparedRequest.body",
        "transport_response_attached": response_attached,
        "transport_response_received": response_received,
        "transport_attempt_status": "HTTP_RESPONSE_RECEIVED" if response_received else "NETWORK_TIMEOUT",
        "transport_http_status_code": http_status,
    }


def _payload(*values):
    return json.dumps(
        {"messages": [{"role": "user", "content": "\n".join(values)}]},
        ensure_ascii=False,
        sort_keys=True,
    )


def test_context_handoff_pass_requires_exact_source_output_in_verified_target_body():
    bridge, _, source_text = _source_bridge()
    shared_context = "PREVIOUS_SEAT_CONTEXT_CANARY"
    provider_input = f"wrapped request: {shared_context}\n{source_text}"
    payload = _payload(shared_context, source_text)
    target = _seat("groq_cloud", 8, "Groq Cloud")

    receipts = bridge.context_handoff_receipts_for_target(
        target,
        shared_context_prompt=shared_context,
        provider_input_prompt=provider_input,
        attestation=_attestation(payload),
        target_result={"status": "SUCCESS", "executed_model": "openai/gpt-oss-20b"},
    )

    assert len(receipts) == 1
    receipt = receipts[0]
    assert receipt["handoff_status"] == "PASS"
    assert receipt["source_output_in_target_payload"] == "YES"
    assert receipt["target_shared_context_in_prepared_payload"] == "YES"
    assert receipt["target_prepared_payload_verified"] is True
    assert receipt["target_response_received"] is True
    assert receipt["source_output_sha256"] == hashlib.sha256(source_text.encode()).hexdigest()
    assert source_text not in json.dumps(receipt)
    assert "payload_json" not in receipt
    assert "_source_output" not in receipt


def test_failed_source_never_counts_as_context_handoff_even_if_target_succeeds():
    bridge, _, _ = _source_bridge(status="NO_RESPONSE", content="")
    shared_context = "OLD_CONVERSATION_CONTEXT"
    payload = _payload(shared_context)
    target = _seat("groq_cloud", 8, "Groq Cloud")

    receipts = bridge.context_handoff_receipts_for_target(
        target,
        shared_context_prompt=shared_context,
        provider_input_prompt=f"wrapped: {shared_context}",
        attestation=_attestation(payload),
        target_result={"status": "SUCCESS", "executed_model": "openai/gpt-oss-20b"},
    )

    assert receipts[0]["handoff_status"] == "SOURCE_OUTPUT_UNAVAILABLE"
    assert receipts[0]["source_output_available"] is False
    assert receipts[0]["source_output_in_target_payload"] == "NOT_APPLICABLE"
    assert receipts[0]["source_status"] == "NO_RESPONSE"


def test_handoff_fails_when_source_output_is_absent_from_prepared_body():
    bridge, _, _ = _source_bridge()
    shared_context = "OLD_CONTEXT_ONLY"
    payload = _payload(shared_context)
    target = _seat("groq_cloud", 8, "Groq Cloud")

    receipt = bridge.context_handoff_receipts_for_target(
        target,
        shared_context_prompt=shared_context,
        provider_input_prompt=shared_context,
        attestation=_attestation(payload),
        target_result={"status": "SUCCESS", "executed_model": "openai/gpt-oss-20b"},
    )[0]

    assert receipt["target_shared_context_in_prepared_payload"] == "YES"
    assert receipt["source_output_in_target_payload"] == "NO"
    assert receipt["handoff_status"] == "SOURCE_OUTPUT_NOT_INCLUDED"


def test_unbound_target_body_is_not_proof_even_when_it_contains_source_output():
    bridge, _, source_text = _source_bridge()
    payload = _payload(source_text)
    target = _seat("groq_cloud", 8, "Groq Cloud")
    evidence = _attestation(payload, request_id="another-request")

    receipt = bridge.context_handoff_receipts_for_target(
        target,
        shared_context_prompt=source_text,
        provider_input_prompt=source_text,
        attestation=evidence,
        target_result={"status": "SUCCESS", "executed_model": "openai/gpt-oss-20b"},
    )[0]

    assert receipt["target_prepared_payload_verified"] is False
    assert receipt["source_output_in_target_payload"] == "NOT_PROVEN"
    assert receipt["handoff_status"] == "NOT_PROVEN"
    assert receipt["target_payload_sha256"] == ""


def test_prepared_source_payload_without_received_success_is_not_pass():
    bridge, _, source_text = _source_bridge()
    payload = _payload(source_text)
    target = _seat("groq_cloud", 8, "Groq Cloud")
    evidence = _attestation(
        payload,
        response_attached=False,
        response_received=False,
        http_status=None,
    )

    receipt = bridge.context_handoff_receipts_for_target(
        target,
        shared_context_prompt=source_text,
        provider_input_prompt=source_text,
        attestation=evidence,
        target_result={"status": "NO_RESPONSE", "executed_model": "openai/gpt-oss-20b"},
    )[0]

    assert receipt["source_output_in_target_payload"] == "YES"
    assert receipt["handoff_status"] == "PREPARED_BUT_RESPONSE_UNCONFIRMED"
    assert receipt["target_response_received"] is False


def test_safe_handoff_projection_drops_raw_prompt_payload_error_and_unknown_fields():
    bridge, _, source_text = _source_bridge()
    payload = _payload(source_text)
    target = _seat("groq_cloud", 8, "Groq Cloud")
    receipt = bridge.context_handoff_receipts_for_target(
        target,
        shared_context_prompt=source_text,
        provider_input_prompt=f"private prompt {source_text}",
        attestation=_attestation(payload),
        target_result={"status": "SUCCESS", "executed_model": "openai/gpt-oss-20b"},
    )[0]
    receipt.update({
        "raw_prompt": "PROMPT_SECRET",
        "raw_payload": "PAYLOAD_SECRET",
        "error": "authorization=API_SECRET",
    })
    result = _safe_saved_context_handoff_receipts({"context_handoff_receipts": [receipt]})

    assert len(result) == 1
    rendered = json.dumps(result)
    assert source_text not in rendered
    assert "PROMPT_SECRET" not in rendered
    assert "PAYLOAD_SECRET" not in rendered
    assert "API_SECRET" not in rendered
    assert "raw_prompt" not in rendered
    assert result[0]["handoff_status"] == "PASS"


def test_malformed_handoff_rows_are_ignored():
    assert _safe_saved_context_handoff_receipts({
        "context_handoff_receipts": [
            {"schema": "wrong", "handoff_status": "PASS"},
            "not-a-record",
        ]
    }) == []


def test_cloudflare_and_groq_adapters_return_transient_prepared_body_attestations(monkeypatch):
    import providers

    cases = [
        (
            providers.Seat(
                "cloudflare_workers_ai",
                "Cloudflare Workers AI",
                "Cloudflare",
                ("CLOUDFLARE_API_TOKEN",),
                ("CLOUDFLARE_FREE_MODELS",),
                providers.CLOUDFLARE_WORKERS_AI_ENDPOINT,
                "cloudflare_workers_ai",
                9,
            ),
            "@cf/zai-org/glm-4.7-flash",
            "a" * 32,
        ),
        (
            providers.Seat(
                "groq_cloud",
                "Groq Cloud",
                "Groq",
                ("GROQ_API_KEY",),
                ("GROQ_FREE_MODELS",),
                providers.GROQ_CLOUD_ENDPOINT,
                "chat_completions",
                8,
            ),
            "openai/gpt-oss-20b",
            "",
        ),
    ]

    for seat, model, account_id in cases:
        def fake_setting(names):
            if providers.CLOUDFLARE_ACCOUNT_ID_SETTING in names:
                return account_id
            return ""

        def fake_candidates(_seat):
            return (model,)

        def fake_post(*args, **kwargs):
            payload = {"messages": [{"role": "user", "content": "EXACT_PREPARED_PROMPT"}]}
            payload_json = json.dumps(payload, sort_keys=True)
            providers._RUNTIME_ATTESTATION_LOCAL.value = {
                "payload_json": payload_json,
                "payload_sha256": hashlib.sha256(payload_json.encode()).hexdigest(),
                "prepared_request_verified": True,
                "transport_boundary": "requests.PreparedRequest.body",
                "transport_attempt_status": "HTTP_RESPONSE_RECEIVED",
                "transport_response_received": True,
                "transport_http_status_code": 200,
            }
            return {
                "model": model,
                "choices": [{"message": {"content": "provider response"}}],
            }

        monkeypatch.setattr(providers, "_setting", fake_setting)
        monkeypatch.setattr(providers, "get_model_candidates_for_dispatch", fake_candidates)
        monkeypatch.setattr(providers, "_post", fake_post)

        result = providers.call_official(seat, "EXACT_PREPARED_PROMPT", model, "test-token", 2, None)

        assert result["text"] == "provider response"
        assert result["__runtime_attestation"]["prepared_request_verified"] is True
        assert result["__runtime_attestation"]["payload_sha256"] == hashlib.sha256(
            result["__runtime_attestation"]["payload_json"].encode()
        ).hexdigest()
        assert "authorization" not in result["__runtime_attestation"].get("payload_json", "").lower()


def test_handoff_pass_requires_complete_shared_context_snapshot_in_target_body():
    bridge, _, source_text = _source_bridge()
    target = _seat("groq_cloud", 8, "Groq Cloud")
    # The source string appears coincidentally in the body, but the complete
    # context snapshot supplied by the bridge does not.
    payload = _payload("user happened to mention: " + source_text)
    receipt = bridge.context_handoff_receipts_for_target(
        target,
        shared_context_prompt="FULL_SHARED_CONTEXT_SNAPSHOT_NOT_PRESENT",
        provider_input_prompt="user-only body",
        attestation=_attestation(payload),
        target_result={"status": "SUCCESS", "executed_model": "openai/gpt-oss-20b"},
    )[0]
    assert receipt["source_output_in_target_payload"] == "YES"
    assert receipt["target_shared_context_in_prepared_payload"] == "NO"
    assert receipt["handoff_status"] == "NOT_PROVEN"
