from __future__ import annotations

from types import SimpleNamespace

from main import SharedContextBridge


def _seat(key: str, slot: int, name: str):
    return SimpleNamespace(key=key, room_slot=slot, name=name)


def _validated_source(content: str):
    return {
        "seat": "cloudflare_workers_ai",
        "status": "SUCCESS",
        "classification": "SUCCESS",
        "model": "@cf/zai-org/glm-4.7-flash",
        "executed_model": "@cf/zai-org/glm-4.7-flash",
        "content": content,
    }


def test_normal_cloudflare_output_is_included_in_gemini_shared_context():
    source_text = "NORMAL_CONTEXT_HANDOFF_CANARY_7F31"
    bridge = SharedContextBridge(
        initial_snapshot="Earlier conversation context",
        request_id="normal-gemini-handoff",
        round_no=1,
    )
    cloudflare = _seat("cloudflare_workers_ai", 9, "Cloudflare Workers AI")
    gemini = _seat("gemini", 2, "Gemini")

    bridge.append_agent_output(cloudflare, _validated_source(source_text))
    target_prompt = bridge.prompt_snapshot(gemini)

    assert source_text in target_prompt
    assert "BRIDGE CONTEXT CAPABILITY (SANITIZED)" not in target_prompt
    assert "Provider identity: Cloudflare Workers AI" in target_prompt


def test_transactional_bridge_still_redacts_source_output_from_gemini():
    source_text = "PRIVATE_BRIDGE_VALUE_CANARY_9B22"
    bridge = SharedContextBridge(
        request_id="strict-gemini-bridge",
        round_no=1,
        application_owned_test=True,
    )
    cloudflare = _seat("cloudflare_workers_ai", 9, "Cloudflare Workers AI")
    gemini = _seat("gemini", 2, "Gemini")
    bridge.seed_application_state(
        "BRIDGE_RESULT",
        source_text,
        source="Cloudflare Workers AI",
        source_seat=9,
    )
    bridge.append_agent_output(cloudflare, _validated_source(source_text))

    target_prompt = bridge.prompt_snapshot(gemini)

    assert source_text not in target_prompt
    assert "BRIDGE_RESULT" not in target_prompt
    assert "BRIDGE CONTEXT CAPABILITY (SANITIZED)" in target_prompt


def test_normal_gemini_handoff_with_bridge_write_attempt_fails_closed():
    source_text = "NORMAL_TEXT_WITH_BRIDGE_WRITE: BRIDGE_RESULT = PRIVATE_VALUE_ABC123"
    bridge = SharedContextBridge(
        request_id="normal-gemini-private-marker",
        round_no=1,
    )
    cloudflare = _seat("cloudflare_workers_ai", 9, "Cloudflare Workers AI")
    gemini = _seat("gemini", 2, "Gemini")
    bridge.append_agent_output(cloudflare, _validated_source(source_text))

    target_prompt = bridge.prompt_snapshot(gemini)

    assert "PRIVATE_VALUE_ABC123" not in target_prompt
    assert "BRIDGE_RESULT" not in target_prompt
    assert "BRIDGE CONTEXT CAPABILITY (SANITIZED)" in target_prompt
