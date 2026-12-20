from __future__ import annotations

import inspect

import main


def test_council_round_count_is_always_one_even_if_legacy_setting_requests_more():
    assert main._single_pass_round_count(1) == 1
    assert main._single_pass_round_count(2) == 1
    assert main._single_pass_round_count(4) == 1
    assert main._single_pass_round_count(None) == 1


def test_council_orchestrator_uses_shared_conversation_context_and_never_enables_stage_b():
    source = inspect.getsource(main._run_council)
    assert "collaboration_enabled = False" in source
    assert "total_rounds = _single_pass_round_count(rounds)" in source
    assert source.count("independent_provider_context=False") == 3
    assert '"SHARED_RESULT_ROOM_WITH_CHAIRMAN"' in source
    assert '"NOT_REQUESTED_SINGLE_PASS"' in source


def test_single_pass_ui_does_not_offer_two_stage_peer_review_or_multiple_rounds():
    source = inspect.getsource(main._render_council_room) if hasattr(main, "_render_council_room") else open(main.__file__, encoding="utf-8").read()
    assert 'rounds = 1' in source
    assert "مراجعة متبادلة بين المشاركين ثم تحكيم رئيس المجلس (مرحلتان)" not in source
    assert "تحكيم رئيس المجلس لإجابات المشاركين (استدعاء واحد لكل مشارك، بلا جولات مراجعة)" in source



def test_single_pass_provider_and_context_budgets_remain_bounded():
    import providers

    assert providers.DEFAULT_PROVIDER_TIMEOUT_SECONDS == 25.0
    assert providers.CLOUDFLARE_WORKERS_AI_REQUEST_TIMEOUT_SECONDS == 90.0
    assert providers.DEFAULT_PROVIDER_SEAT_BUDGET_SECONDS == 300.0
    assert providers.DEFAULT_MAX_OUTPUT_TOKENS == 2400
    assert providers.MAX_OUTPUT_TOKENS == 2400
    assert providers.CLOUDFLARE_WORKERS_AI_MAX_OUTPUT_TOKENS == 4096
    assert providers.MAX_SHARED_CONTEXT_CHARS == 30_000
    assert main.DEFAULT_COUNCIL_EXECUTION_TIMEOUT_SECONDS == 300.0
    assert main.CHAIRMAN_EXECUTION_TIMEOUT_SECONDS == 180.0
