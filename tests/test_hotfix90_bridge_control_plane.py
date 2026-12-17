import providers


def test_hotfix90_bridge_control_plane_is_explicit_and_provider_agnostic():
    seats = providers.get_seats()
    ds = next(s for s in seats if s.key == "deepseek")
    gem = next(s for s in seats if s.key == "gemini")
    explicit_prompt = (
        "AI Council — FINAL RUNTIME CLOSURE TEST MESSAGE 1 OF 2\\n"
        "TRANSACTIONAL BRIDGE — REQUIRED"
    )
    dp = providers._prompt(explicit_prompt, "BRIDGE CONTEXT CAPABILITY (SANITIZED)", 1, ds, "deepseek-flash")
    gp = providers._prompt(explicit_prompt, "BRIDGE CONTEXT CAPABILITY (SANITIZED)", 1, gem, "gemini-3.8-flash")
    assert "BRIDGE CONTROL-PLANE CONTRACT" in dp
    assert "BRIDGE_WRITE: BRIDGE_RESULT = <value>" in dp
    assert "BRIDGE CONTROL-PLANE CONTRACT" in gp
    assert "BRIDGE_RESULT" not in gp
    assert "BRIDGE_READ" not in gp
    assert "bridge value" in gp.lower()


def test_normal_requests_never_receive_bridge_test_instructions():
    seats = providers.get_seats()
    normal_request = (
        "Explain the difference between chemical and electrochemical corrosion "
        "with one industrial example."
    )
    for key in ("gemini", "cloudflare_workers_ai", "groq_cloud"):
        seat = next(s for s in seats if s.key == key)
        prompt = providers._prompt(normal_request, "", 1, seat, "configured-free-model")
        assert "BRIDGE CONTROL-PLANE CONTRACT" not in prompt
        assert "NO_TEST_ACTION" not in prompt
        assert "BRIDGE_WRITE" not in prompt
        assert "FINAL RUNTIME CLOSURE TEST" not in prompt


def test_bridge_protocol_is_enabled_only_by_explicit_marker():
    seat = next(s for s in providers.get_seats() if s.key == "cloudflare_workers_ai")
    ordinary = providers._prompt(
        "Please explain what a bridge is in distributed systems.",
        "",
        1,
        seat,
        "configured-free-model",
    )
    explicit = providers._prompt(
        "TRANSACTIONAL BRIDGE — REQUIRED",
        "",
        1,
        seat,
        "configured-free-model",
    )
    assert "NO_TEST_ACTION" not in ordinary
    assert "NO_TEST_ACTION" in explicit
