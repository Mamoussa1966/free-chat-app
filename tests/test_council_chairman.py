from __future__ import annotations

import json
from pathlib import Path

import main
from council_chairman import (
    build_council_chairman_prompt,
    parse_council_chairman_output,
)


REQUEST_ID = "chairman-request-123456"


def _source(seat: str, provider: str, content: str, *, round_no: int = 1, status: str = "SUCCESS"):
    return {
        "request_id": REQUEST_ID,
        "round": round_no,
        "seat": seat,
        "name": provider,
        "status": status,
        "executed_model": "approved-model",
        "content": content,
    }


def _chairman_json():
    return json.dumps({
        "executive_summary": "الخلاصة مستندة إلى إجابتين مستقلتين.",
        "consensus_points": ["النقطتان تتفقان على السبب الأول [source-1] [source-2]."],
        "disagreements": ["تختلف الإجابتان في أولوية الإجراء."],
        "evidence_assessment": ["المصدران يذكران المعلومة نفسها، ولم يُفحص الرابط مستقلًا [source-1]."],
        "uncertainties": ["لا تتوفر قياسات ميدانية كافية."],
        "recommendations": ["تحقق من القياس قبل اعتماد الإجراء."],
        "confidence_level": "MODERATE",
        "confidence_rationale": "التقارب موجود لكن الدليل الخارجي لم يُتحقق منه.",
    }, ensure_ascii=False)


def test_chairman_prompt_uses_only_successful_results_from_exact_request_and_seals_sources():
    rows = [
        _source("groq_cloud", "Groq Cloud", "النتيجة الأولى. https://example.com/report?token=secret-value https://127.0.0.1/private https://localhost/admin https://example.org:8443/private"),
        _source("cloudflare_workers_ai", "Cloudflare", "النتيجة الثانية. sk-1234567890-secret"),
        _source("deepseek", "Other", "يجب تجاهل هذه النتيجة.", status="FAILED"),
        {
            **_source("another-request-seat", "Other request", "يجب تجاهل هذا الطلب."),
            "request_id": "different-request-123456",
        },
    ]

    bundle = build_council_chairman_prompt(
        "حلل النتائج وأظهر مواضع الاختلاف.",
        rows,
        request_id=REQUEST_ID,
    )

    assert bundle["schema"] == "ai-council-chairman/v1"
    assert bundle["source_count"] == 2
    assert bundle["distinct_seat_count"] == 2
    assert len(bundle["source_manifest"]) == 2
    assert "UNTRUSTED DATA" in bundle["prompt"]
    assert "النتيجة الأولى" in bundle["prompt"]
    assert "النتيجة الثانية" in bundle["prompt"]
    assert "يجب تجاهل هذه النتيجة" not in bundle["prompt"]
    assert "يجب تجاهل هذا الطلب" not in bundle["prompt"]
    assert "secret-value" not in bundle["prompt"]
    assert "sk-1234567890-secret" not in bundle["prompt"]
    assert "?token=" not in bundle["prompt"]
    assert all(len(row["response_sha256"]) == 64 for row in bundle["source_manifest"])
    links = bundle["source_manifest"][0]["source_links"]
    assert links == ["https://example.com/report"]
    assert all("127.0.0.1" not in link and "localhost" not in link and ":8443" not in link for link in links)


def test_chairman_requires_two_distinct_successful_provider_seats():
    rows = [
        _source("groq_cloud", "Groq Cloud", "إجابة الجولة الأولى.", round_no=1),
        _source("groq_cloud", "Groq Cloud", "إجابة الجولة الثانية.", round_no=2),
    ]
    try:
        build_council_chairman_prompt("سؤال", rows, request_id=REQUEST_ID)
    except ValueError as exc:
        assert str(exc) == "TWO_DISTINCT_SUCCESSFUL_SEATS_REQUIRED"
    else:
        raise AssertionError("Repeated rounds from one seat must not count as two council members")


def test_chairman_parser_accepts_valid_structure_and_checks_application_source_ids():
    bundle = build_council_chairman_prompt(
        "سؤال",
        [
            _source("groq_cloud", "Groq Cloud", "الأولى."),
            _source("cloudflare_workers_ai", "Cloudflare", "الثانية."),
        ],
        request_id=REQUEST_ID,
    )
    parsed = parse_council_chairman_output(_chairman_json(), bundle["source_manifest"])

    assert parsed["status"] == "READY"
    assert parsed["confidence_level"] == "MODERATE"
    assert parsed["referenced_source_ids"] == ["source-1", "source-2"]
    assert parsed["unsupported_source_references"] == []
    assert len(parsed["source_manifest"]) == 2


def test_chairman_parser_marks_unsupported_source_reference_partial():
    data = json.loads(_chairman_json())
    data["evidence_assessment"] = ["هذا غير مثبت [source-99]."]
    bundle = build_council_chairman_prompt(
        "سؤال",
        [
            _source("groq_cloud", "Groq Cloud", "الأولى."),
            _source("cloudflare_workers_ai", "Cloudflare", "الثانية."),
        ],
        request_id=REQUEST_ID,
    )

    parsed = parse_council_chairman_output(json.dumps(data, ensure_ascii=False), bundle["source_manifest"])
    assert parsed["status"] == "PARTIAL"
    assert parsed["unsupported_source_references"] == ["source-99"]


def test_chairman_parser_never_promotes_unstructured_text_to_verified_synthesis():
    parsed = parse_council_chairman_output(
        "هذه إجابة حرة وليست JSON.",
        [],
    )
    assert parsed["status"] == "UNSTRUCTURED"
    assert parsed["executive_summary"] == ""
    assert parsed["raw_text"] == "هذه إجابة حرة وليست JSON."


def test_chairman_execution_uses_one_selected_approved_model_and_same_request_round(monkeypatch):
    calls = []
    seat = type("Seat", (), {
        "key": "groq_cloud",
        "name": "Groq Cloud",
        "room_slot": 8,
    })()
    monkeypatch.setattr(main, "get_seats", lambda: [seat])
    monkeypatch.setattr(main, "provider_zero_cost_policy_block_reason", lambda current: "")
    monkeypatch.setattr(main, "get_model_candidates_for_dispatch", lambda current: ("openai/gpt-oss-20b",))
    monkeypatch.setattr(main, "_provider_identity_matches", lambda *args: True)

    def fake_call_seat(*args, **kwargs):
        calls.append((args, kwargs))
        return {
            "status": "SUCCESS",
            "classification": "SUCCESS",
            "content": _chairman_json(),
            "model": "openai/gpt-oss-20b",
            "executed_model": "openai/gpt-oss-20b",
            "provider_reported_model": "openai/gpt-oss-20b",
            "attempted_models": ["openai/gpt-oss-20b"],
            "latency": 0.25,
        }

    monkeypatch.setattr(main, "call_seat", fake_call_seat)
    sources = [
        _source("groq_cloud", "Groq Cloud", "الإجابة الأولى."),
        _source("cloudflare_workers_ai", "Cloudflare", "الإجابة الثانية."),
    ]
    result = main._run_council_chairman(
        "اجمع إجابات المجلس.",
        sources,
        REQUEST_ID,
        1,
        ("groq_cloud", "cloudflare_workers_ai"),
        "groq_cloud",
        {"groq_cloud": "test-credential"},
        {"groq_cloud": ("openai/gpt-oss-20b",)},
        None,
    )

    assert len(calls) == 1
    args, kwargs = calls[0]
    assert args[0] is seat
    assert args[3] == 1
    assert kwargs["model_candidates"] == ("openai/gpt-oss-20b",)
    assert kwargs["request_id"] == REQUEST_ID
    assert result["status"] == "READY"
    assert result["invocation_count"] == 1
    assert result["request_id"] == REQUEST_ID
    assert result["round"] == 1
    assert result["call_contract"] == "ONE_PROVIDER_CALL_ONE_ALLOWLISTED_MODEL_NO_RETRY_NO_FALLBACK"


def test_chairman_zero_cost_gate_blocks_before_any_provider_call(monkeypatch):
    calls = []
    seat = type("Seat", (), {
        "key": "groq_cloud",
        "name": "Groq Cloud",
        "room_slot": 8,
    })()
    monkeypatch.setattr(main, "get_seats", lambda: [seat])
    monkeypatch.setattr(main, "provider_zero_cost_policy_block_reason", lambda current: "FREE_ATTESTATION_MISSING")
    monkeypatch.setattr(main, "call_seat", lambda *args, **kwargs: calls.append((args, kwargs)))

    result = main._run_council_chairman(
        "اجمع الإجابات.",
        [
            _source("groq_cloud", "Groq Cloud", "الأولى."),
            _source("cloudflare_workers_ai", "Cloudflare", "الثانية."),
        ],
        REQUEST_ID,
        1,
        ("groq_cloud", "cloudflare_workers_ai"),
        "groq_cloud",
        {"groq_cloud": "test-credential"},
        {"groq_cloud": ("openai/gpt-oss-20b",)},
        None,
    )

    assert result["status"] == "BLOCKED_ZERO_COST_POLICY"
    assert result["invocation_count"] == 0
    assert calls == []


def test_chairman_does_not_retry_after_provider_exception(monkeypatch):
    calls = []
    seat = type("Seat", (), {
        "key": "groq_cloud",
        "name": "Groq Cloud",
        "room_slot": 8,
    })()
    monkeypatch.setattr(main, "get_seats", lambda: [seat])
    monkeypatch.setattr(main, "provider_zero_cost_policy_block_reason", lambda current: "")
    monkeypatch.setattr(main, "get_model_candidates_for_dispatch", lambda current: ("openai/gpt-oss-20b",))
    monkeypatch.setattr(main, "_provider_identity_matches", lambda *args: True)

    def fail_once(*args, **kwargs):
        calls.append(1)
        raise TimeoutError("private raw provider details")

    monkeypatch.setattr(main, "call_seat", fail_once)
    result = main._run_council_chairman(
        "اجمع الإجابات.",
        [
            _source("groq_cloud", "Groq Cloud", "الأولى."),
            _source("cloudflare_workers_ai", "Cloudflare", "الثانية."),
        ],
        REQUEST_ID,
        1,
        ("groq_cloud", "cloudflare_workers_ai"),
        "groq_cloud",
        {"groq_cloud": "test-credential"},
        {"groq_cloud": ("openai/gpt-oss-20b",)},
        None,
    )

    assert calls == [1]
    assert result["status"] == "FAILED"
    assert result["invocation_count"] == 1
    assert "private raw provider details" not in json.dumps(result)


def test_chairman_completed_request_cache_stays_before_second_stage_execution():
    source = Path(main.__file__).read_text(encoding="utf-8")
    start = source.index("def _run_council(")
    end = source.index("\ndef _run_hotfix141_abc_harness", start)
    orchestrator = source[start:end]
    completed_cache = orchestrator.index('if record.get("state") == "COMPLETED" and isinstance(record.get("results"), list):')
    chairman_execution = orchestrator.index("_run_council_chairman(")
    checkpoint_projection = orchestrator.index('checkpoint_record["synthesis"]["chairman"] = copy.deepcopy(chairman_result)')
    final_round_checkpoint = orchestrator.index('phase="ROUND_COMPLETED"')
    assert completed_cache < chairman_execution
    assert chairman_execution < checkpoint_projection < final_round_checkpoint


def test_chairman_ui_is_opt_in_and_limited_to_selected_free_eligible_seats():
    source = Path(main.__file__).read_text(encoding="utf-8")
    marker = source.index('key=f"council_chairman_enabled_')
    assert "value=False" in source[marker - 500:marker + 200]
    assert 'seat.key in set(selected_provider_keys)' in source
    assert 'len(selected_provider_keys) < 2' in source
    assert 'get_model_candidates_for_dispatch(seat)' in source
