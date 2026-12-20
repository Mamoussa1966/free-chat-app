from __future__ import annotations

import hashlib

import main
import providers
from council_chairman import build_council_chairman_prompt


REQUEST_ID = "two-stage-peer-review-request"


def _stage_a(seat, name, content, *, request_id=REQUEST_ID, round_no=4, status="SUCCESS"):
    return {
        "seat": seat,
        "name": name,
        "status": status,
        "classification": status,
        "content": content,
        "request_id": request_id,
        "round": round_no,
        "participant_stage": "INDEPENDENT_FIRST_PASS",
        "participant_context_mode": "INDEPENDENT_FIRST_PASS",
        "executed_model": f"{seat}-free-model",
        "model": f"{seat}-free-model",
    }


def test_peer_review_packets_are_request_round_scoped_and_exclude_other_peers_from_own_packet():
    rows = [
        _stage_a("groq_cloud", "Groq", "GROQ_INDEPENDENT_ANSWER"),
        _stage_a("cloudflare_workers_ai", "Cloudflare", "CLOUDFLARE_INDEPENDENT_ANSWER"),
        _stage_a("gemini", "Gemini", "WRONG_REQUEST_ANSWER", request_id="another-request"),
        _stage_a("deepseek", "DeepSeek", "WRONG_ROUND_ANSWER", round_no=3),
        _stage_a("claude", "Claude", "FAILED_ANSWER", status="PROVIDER_ERROR"),
    ]

    contexts = main._build_peer_review_contexts(rows, REQUEST_ID, 4)

    assert set(contexts) == {"groq_cloud", "cloudflare_workers_ai"}
    groq_packet = contexts["groq_cloud"]["prompt"]
    cloudflare_packet = contexts["cloudflare_workers_ai"]["prompt"]

    assert "GROQ_INDEPENDENT_ANSWER" in groq_packet
    assert "CLOUDFLARE_INDEPENDENT_ANSWER" in groq_packet
    assert "CLOUDFLARE_INDEPENDENT_ANSWER" not in groq_packet.split(
        "YOUR OWN IMMUTABLE STAGE-A ANSWER:", 1
    )[1].split("OTHER PARTICIPANTS", 1)[0]
    assert "WRONG_REQUEST_ANSWER" not in groq_packet
    assert "WRONG_ROUND_ANSWER" not in groq_packet
    assert "FAILED_ANSWER" not in groq_packet
    assert REQUEST_ID not in groq_packet

    receipt = contexts["groq_cloud"]["receipt"]
    assert receipt["source_request_id"] == REQUEST_ID
    assert receipt["source_round"] == 4
    assert receipt["target_seat_key"] == "groq_cloud"
    assert receipt["peer_source_seat_keys"] == ["cloudflare_workers_ai"]
    assert receipt["packet_sha256"] == hashlib.sha256(groq_packet.encode("utf-8")).hexdigest()
    assert len(groq_packet) <= main.GROQ_FREE_PEER_REVIEW_PACKET_MAX_CHARS + 100


def test_peer_review_is_not_dispatched_without_two_successful_independent_participants():
    rows = [_stage_a("groq_cloud", "Groq", "ONLY_ONE_SUCCESS")]
    assert main._build_peer_review_contexts(rows, REQUEST_ID, 4) == {}


def test_safe_peer_review_receipt_keeps_hashes_and_redacts_unrecognized_fields():
    digest = hashlib.sha256(b"review-packet").hexdigest()
    safe = main._safe_peer_review_receipt({
        "schema": "ai-council-peer-review-receipt/v1",
        "source_request_id": REQUEST_ID,
        "source_round": 4,
        "target_seat_key": "groq_cloud",
        "packet_sha256": digest,
        "original_response_sha256": digest,
        "packet_chars": 1234,
        "peer_source_seat_keys": ["cloudflare_workers_ai", "invalid/seat"],
        "peer_response_sha256": [digest, "not-a-hash"],
        "packet_in_prepared_payload": "YES",
        "target_prepared_payload_verified": True,
        "api_key": "must-not-survive",
        "payload_json": "must-not-survive",
    })

    assert safe["packet_sha256"] == digest
    assert safe["peer_source_seat_keys"] == ["cloudflare_workers_ai"]
    assert safe["peer_response_sha256"] == [digest]
    assert safe["packet_in_prepared_payload"] == "YES"
    assert "api_key" not in safe
    assert "payload_json" not in safe


def test_chairman_manifest_distinguishes_original_and_peer_review_versions_without_double_counting():
    digest = hashlib.sha256(b"peer packet").hexdigest()
    receipt = {
        "schema": "ai-council-peer-review-receipt/v1",
        "source_request_id": REQUEST_ID,
        "source_round": 4,
        "target_seat_key": "groq_cloud",
        "original_response_sha256": digest,
        "peer_source_seat_keys": ["cloudflare_workers_ai"],
        "peer_response_sha256": [digest],
        "packet_sha256": digest,
        "packet_chars": 11,
        "packet_in_prepared_payload": "YES",
        "target_prepared_payload_verified": True,
    }
    rows = [
        {
            **_stage_a("groq_cloud", "Groq", "Original Groq answer"),
            "provider_finish_reason": "STOP",
        },
        {
            **_stage_a("groq_cloud", "Groq", "Groq revised after peer review", round_no=5),
            "participant_stage": "PEER_REVIEW_REVISION",
            "participant_context_mode": "REQUEST_SCOPED_PEER_REVIEW",
            "peer_review_receipt": receipt,
            "provider_finish_reason": "STOP",
        },
        {
            **_stage_a("cloudflare_workers_ai", "Cloudflare", "Original Cloudflare answer"),
            "provider_finish_reason": "STOP",
        },
        {
            **_stage_a("cloudflare_workers_ai", "Cloudflare", "Cloudflare revised after peer review", round_no=5),
            "participant_stage": "PEER_REVIEW_REVISION",
            "participant_context_mode": "REQUEST_SCOPED_PEER_REVIEW",
            "peer_review_receipt": {
                **receipt,
                "target_seat_key": "cloudflare_workers_ai",
                "peer_source_seat_keys": ["groq_cloud"],
            },
            "provider_finish_reason": "STOP",
        },
    ]

    bundle = build_council_chairman_prompt(
        "Do not compare your response with another participant. Do not claim access to another participant's current response. Compare only the exact source records supplied to you as Chairman.",
        rows,
        request_id=REQUEST_ID,
        require_independent_context=True,
    )

    assert len(bundle["source_manifest"]) == 4
    assert [item["participant_stage"] for item in bundle["source_manifest"]] == [
        "INDEPENDENT_FIRST_PASS",
        "PEER_REVIEW_REVISION",
        "INDEPENDENT_FIRST_PASS",
        "PEER_REVIEW_REVISION",
    ]
    assert bundle["source_manifest"][1]["peer_review_receipt"]["packet_in_prepared_payload"] == "YES"
    assert "CHAIRMAN ROLE SCOPE OVERRIDE" in bundle["prompt"]
    assert "You are the Chairman, not a participant; you must compare" in bundle["prompt"]
    assert "These are two versions from the SAME participant" in bundle["prompt"]
    assert "Count each participant seat once" in bundle["prompt"]


def test_participant_time_and_output_budgets_are_doubled_but_still_bounded():
    assert providers.DEFAULT_PROVIDER_TIMEOUT_SECONDS == 50.0
    assert providers.CLOUDFLARE_WORKERS_AI_REQUEST_TIMEOUT_SECONDS == 180.0
    assert providers.DEFAULT_PROVIDER_SEAT_BUDGET_SECONDS == 600.0
    assert providers.DEFAULT_MAX_OUTPUT_TOKENS == 4800
    assert providers.MAX_OUTPUT_TOKENS == 4800
    assert providers.CLOUDFLARE_WORKERS_AI_MAX_OUTPUT_TOKENS == 8192
    assert providers.MAX_SHARED_CONTEXT_CHARS == 90_000
    assert main.DEFAULT_COUNCIL_EXECUTION_TIMEOUT_SECONDS == 600.0


def test_provider_timeout_override_is_doubled_with_a_hard_upper_bound(monkeypatch):
    monkeypatch.setattr(
        providers,
        "_setting",
        lambda names: "120" if tuple(names) == ("COUNCIL_PROVIDER_TIMEOUT_SECONDS",) else None,
    )
    assert providers._configured_provider_timeout_seconds() == 240.0


def test_whole_request_timeout_override_doubles_to_the_finite_600_second_cap(monkeypatch):
    monkeypatch.setattr(
        main,
        "get_secret",
        lambda names: "300" if tuple(names) == ("COUNCIL_EXECUTION_TIMEOUT_SECONDS",) else None,
    )
    assert main._configured_execution_timeout_seconds() == 600.0


def test_stage_b_scope_override_authorizes_review_without_weakening_evidence_rules():
    original_task = (
        "Do not compare your response with another participant. "
        "Do not claim access to another participant's current response. "
        "Never invent citations, measurements or quotations."
    )
    stage_b_prompt = main._peer_review_participant_prompt(original_task)

    assert original_task in stage_b_prompt
    assert "applies only to the independent Stage-A first pass" in stage_b_prompt
    assert "does not apply to this separate Stage-B review call" in stage_b_prompt
    assert "requires you to compare the Stage-A snapshots" in stage_b_prompt
    assert "not to any participant's Stage-B response" in stage_b_prompt
    assert "rules against fabricated sources, citations, measurements and quotations" in stage_b_prompt
