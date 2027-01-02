from __future__ import annotations

import json
from pathlib import Path

import main
import council_chairman
from council_chairman import (
    build_council_chairman_decision_evidence_record,
    build_council_chairman_prompt,
    parse_council_chairman_output,
    _build_source_quote_catalog,
    MAX_QUOTE_CANDIDATES,
    CHAIRMAN_RESPONSE_FORMAT,
    CHAIRMAN_MAX_OUTPUT_TOKENS,
    CHAIRMAN_GEMINI_MAX_OUTPUT_TOKENS,
    CHAIRMAN_GEMINI_THINKING_LEVEL,
    CHAIRMAN_REASONING_EFFORT,
    build_council_chairman_response_format,
    _comparison_quote_supports_aspect,
    split_council_prompt,
    CHAIRMAN_ONLY_BEGIN,
    CHAIRMAN_ONLY_END,
)
import providers
from council_deterministic_audit import audit_task_sources


REQUEST_ID = "chairman-request-123456"


def _source(seat: str, provider: str, content: str, *, round_no: int = 1, status: str = "SUCCESS"):
    return {
        "request_id": REQUEST_ID,
        "round": round_no,
        "seat": seat,
        "name": provider,
        "status": status,
        "participant_context_mode": "ISOLATED_PEER_OUTPUTS",
        "executed_model": "approved-model",
        "content": f"{content}\nعبارة اختبارية ثابتة للتحقق من إسناد الاقتباس.",
    }


def _chairman_json(domain="engineering"):
    return json.dumps({
        "domain": domain,
        "task_type": "analysis",
        "executive_summary": "الخلاصة مستندة إلى إجابات مستقلة مع إظهار حدود الأدلة.",
        "assumptions_and_method": "تمت مقارنة إجابات المقاعد المختارة دون تحقق خارجي مستقل.",
        "key_findings": [
            {
                "finding": "النتيجة الأولى مدعومة باقتباس حرفي من إجابة المشارك الأول.",
                "source_ids": ["source-1"],
                "evidence_quotes": [{"source_id": "source-1", "excerpt": "عبارة اختبارية ثابتة للتحقق من إسناد الاقتباس."}],
                "evidence_status": "SOURCE_REFERENCED_NOT_VERIFIED",
            },
            {
                "finding": "توجد نقطة اتفاق محدودة مدعومة باقتباسات من إجابتين.",
                "source_ids": ["source-1", "source-2"],
                "evidence_quotes": [
                    {"source_id": "source-1", "excerpt": "عبارة اختبارية ثابتة للتحقق من إسناد الاقتباس."},
                    {"source_id": "source-2", "excerpt": "عبارة اختبارية ثابتة للتحقق من إسناد الاقتباس."},
                ],
                "evidence_status": "PROVIDER_AGREEMENT_ONLY",
            },
        ],
        "comparison_matrix": [
            {
                "aspect": "عبارة اختبارية ثابتة للتحقق من إسناد الاقتباس",
                "classification": "AGREEMENT",
                "participants": [
                    {"source_id": "source-1", "coverage": "ADDRESSED", "accuracy_assessment": "UNVERIFIED", "language_compliance": "NOT_SPECIFIED", "note": "تناول المشارك هذا الجانب.", "evidence_quotes": ["عبارة اختبارية ثابتة للتحقق من إسناد الاقتباس."]},
                    {"source_id": "source-2", "coverage": "ADDRESSED", "accuracy_assessment": "UNVERIFIED", "language_compliance": "NOT_SPECIFIED", "note": "تناول المشارك هذا الجانب.", "evidence_quotes": ["عبارة اختبارية ثابتة للتحقق من إسناد الاقتباس."]},
                ],
            }
        ],
        "source_quality": [
            {"source_id": "source-1", "assessment": "COHERENT", "rationale": "الإجابة قابلة للفهم.", "evidence_quotes": []},
            {"source_id": "source-2", "assessment": "COHERENT", "rationale": "الإجابة قابلة للفهم.", "evidence_quotes": []},
        ],
        "consensus_points": [
            {"statement": "تتفق الإجابتان على السبب الأول.", "source_ids": ["source-1", "source-2"]}
        ],
        "disagreements": [
            {"statement": "تختلف الإجابتان في أولوية الإجراء.", "source_ids": ["source-1", "source-2"]}
        ],
        "evidence_assessment": ["المصدران يذكران المعلومة نفسها، ولم يُفحص الرابط مستقلًا [source-1]."],
        "risks_and_limitations": ["لا تثبت استجابة المزود وحدها صحة الادعاء."],
        "uncertainties": ["لا تتوفر قياسات ميدانية كافية."],
        "recommendations": ["تحقق من القياس قبل اعتماد الإجراء."],
        "next_steps": ["اجمع القياسات والوثائق المرجعية قبل اتخاذ القرار."],
        "confidence_level": "MODERATE",
        "confidence_rationale": "التقارب موجود لكن الدليل الخارجي لم يُتحقق منه.",
    }, ensure_ascii=False)


def _chairman_flat_json(domain="engineering"):
    data = json.loads(_chairman_json(domain))
    for finding in data["key_findings"]:
        quotes = finding.pop("evidence_quotes")
        finding["evidence_quote_source_ids"] = [quote["source_id"] for quote in quotes]
        finding["evidence_quotes"] = [quote["excerpt"] for quote in quotes]
    for comparison in data["comparison_matrix"]:
        participants = comparison.pop("participants")
        for index, participant in enumerate(participants, start=1):
            prefix = f"source_{index}"
            comparison[f"{prefix}_coverage"] = participant["coverage"]
            comparison[f"{prefix}_accuracy_assessment"] = participant["accuracy_assessment"]
            comparison[f"{prefix}_language_compliance"] = participant["language_compliance"]
            comparison[f"{prefix}_note"] = participant["note"]
            quotes = participant["evidence_quotes"]
            comparison[f"{prefix}_evidence_quote"] = quotes[0] if quotes else ""
    for quality in data["source_quality"]:
        quotes = quality.pop("evidence_quotes")
        quality["evidence_quote"] = quotes[0] if quotes else ""
    return json.dumps(data, ensure_ascii=False)



def test_source_grounding_detector_respects_negative_and_positive_instructions():
    assert not main._prompt_requests_source_grounding(
        "لا تستخدم مصادر خارجية؛ جميع البيانات الحسابية موجودة في السؤال."
    )
    assert not main._prompt_requests_source_grounding(
        "Do not use external sources. No citations or references are needed."
    )
    assert main._prompt_requests_source_grounding(
        "Provide citations and traceable references for every standard."
    )
    assert main._prompt_requests_source_grounding(
        "لا تستخدم مصادر خارجية، لكن أرفق مراجع رسمية لكل معيار تذكره."
    )
    negative_only = main._participant_prompt_with_source_grounding(
        "احسب من البيانات المعطاة فقط.",
        "لا تستخدم مصادر خارجية؛ جميع البيانات الحسابية موجودة في السؤال.",
    )
    assert "SOURCE AND TECHNICAL-CLAIM DISCIPLINE" not in negative_only
    positive = main._participant_prompt_with_source_grounding(
        "حلل وقدم مراجع قابلة للتتبع.",
        "قدم مراجع قابلة للتتبع لكل ادعاء معياري.",
    )
    assert "SOURCE AND TECHNICAL-CLAIM DISCIPLINE" in positive


def test_chairman_prompt_explains_source_local_quote_handle_wire_format():
    bundle = build_council_chairman_prompt(
        "قارن الإجابتين وحدد مواضع الخطأ.",
        [
            _source("gemini", "Gemini", "الادعاء الأول يحتاج إلى تحقق مستقل."),
            _source("cloudflare_workers_ai", "Cloudflare", "الادعاء الثاني يحتاج إلى تحقق مستقل."),
        ],
        request_id=REQUEST_ID,
    )
    prompt = bundle["prompt"]
    assert "Be concise but complete" in prompt
    assert "avoid repeating participant text" in prompt
    assert "SOURCE ATTRIBUTION AND EXACT QUOTE-HANDLE CONTRACT" in prompt
    assert "evidence_quote_source_ids and evidence_quotes must be parallel arrays" in prompt
    assert "source-1:q03" in prompt
    assert "For source_quality, evidence_quote is one handle from that source" in prompt
    assert "The application resolves handles to their original excerpts" in prompt
    assert "PROVENANCE BOUNDARY (CRITICAL)" in prompt
    assert "source_links in the manifest are extracted" in prompt
    assert "FINAL QUALITY SELF-CHECK" in prompt
    assert "select exactly ONE best quote handle" in prompt
    assert "Never attach backup, alternative" in prompt
    assert "SOURCE COMPLETION STATUS (CRITICAL)" in prompt
    assert "PARTICIPANT CONTEXT AND CORROBORATION (CRITICAL)" in prompt
    assert "SAME_ROUND_PEER_ISOLATED" in prompt
    assert "PEER_REVIEW_INFORMED" in prompt
    assert "SHARED_CONTEXT_POSSIBLE" in prompt
    assert "Model agreement never establishes factual truth" in prompt
    assert "SINGLE-PASS SHARED CONTEXT (CRITICAL)" not in prompt
    # Progressive Chairman uses these exact validated prompt parts without
    # changing the existing one-shot prompt consumed by normal Chairman dispatch.
    assert bundle["system_instruction"]
    assert bundle["input_payload"]["untrusted_provider_responses"]
    assert prompt == bundle["system_instruction"] + json.dumps(
        bundle["input_payload"], ensure_ascii=False, separators=(",", ":")
    )


def test_chairman_source_manifest_preserves_safe_participant_completion_status():
    first = _source("groq_cloud", "Groq Cloud", "إجابة المشارك الأول.")
    second = _source("cloudflare_workers_ai", "Cloudflare", "إجابة المشارك الثاني.")
    first["provider_finish_reason"] = "length"
    second["provider_finish_reason"] = "stop"

    bundle = build_council_chairman_prompt(
        "قارن الإجابتين مع مراعاة اكتمال كل رد.",
        [first, second],
        request_id=REQUEST_ID,
    )

    assert bundle["source_manifest"][0]["provider_finish_reason"] == "LENGTH"
    assert bundle["source_manifest"][1]["provider_finish_reason"] == "STOP"
    assert "response was truncated at an output limit" in bundle["prompt"]
    assert "never infer it from HTTP 200" in bundle["prompt"]


def test_chairman_prompt_grants_only_source_local_best_quote_selection():
    bundle = build_council_chairman_prompt(
        "قارن الإجابتين.",
        [
            _source("gemini", "Gemini", "نص المصدر الأول حول الجانب المطلوب."),
            _source("cloudflare_workers_ai", "Cloudflare", "نص المصدر الثاني حول الجانب المطلوب."),
        ],
        request_id=REQUEST_ID,
    )
    prompt = bundle["prompt"]
    assert "exactly ONE best quote handle" in prompt
    assert "Never reuse the same quote handle for a different comparison aspect" in prompt
    assert "coverage=UNCLEAR" in prompt


def test_participant_prompt_grants_domain_analysis_mandate_without_privileged_access():
    seat = next(item for item in providers.get_seats() if item.key == "gemini")
    prompt = providers._prompt(
        "حلل أسباب التآكل وقدم توصية هندسية.",
        "",
        1,
        seat=seat,
        model="gemini-3.8-flash",
    )
    assert "independent subject-matter analyst" in prompt
    assert "Address every requested deliverable" in prompt
    assert "Separate established facts, assumptions, your own deductions" in prompt
    assert "Follow the user's requested language, format and explicit length limit" in prompt
    assert "does not grant browsing, code execution, tool, account or secret access" in prompt
    assert "professional execution standard" in prompt
    assert "silently audit coverage" in prompt


def test_chairman_prompt_limit_preserves_bounded_sources_beyond_normal_user_limit():
    seat = next(item for item in providers.get_seats() if item.key == "gemini")
    long_payload = ("محتوى مصدر مشارك " * 1800) + "CHAIRMAN_FINAL_SOURCE_TAIL"
    normal_prompt = providers._prompt(
        long_payload, "", 1, seat=seat, model="gemini-3.8-flash"
    )
    chairman_prompt = providers._prompt(
        long_payload,
        "",
        1,
        seat=seat,
        model="gemini-3.8-flash",
        max_user_prompt_chars=providers.MAX_CHAIRMAN_USER_PROMPT_CHARS,
    )
    assert "CHAIRMAN_FINAL_SOURCE_TAIL" not in normal_prompt
    assert "CHAIRMAN_FINAL_SOURCE_TAIL" in chairman_prompt
    assert len(chairman_prompt) > len(normal_prompt)


def test_chairman_panel_uses_high_contrast_blue_black_green_palette():
    source = Path(main.__file__).read_text(encoding="utf-8")
    start = source.index("def _render_latest_council_chairman(")
    end = source.index("\ndef _run_council(", start)
    panel = source[start:end]
    assert 'key="chairman-report"' in panel
    for color in ("#1D4ED8", "#111827", "#166534", "#93C5FD", "#F1F5F9", "#86EFAC"):
        assert color in panel
    assert ".st-key-chairman-report p" in panel
    assert ".st-key-chairman-report blockquote" in panel
    assert "opacity: 1 !important" in panel
    assert "border-left: 4px solid" in panel


def test_chairman_only_seat_not_executed_label_is_scoped_to_normal_participant_role():
    chat = {"request_records": [{
        "request_id": REQUEST_ID,
        "council_chairman_requested": True,
        "council_chairman_seat_key": "groq_cloud",
        "selected_seat_keys": ["gemini", "cloudflare_workers_ai"],
    }]}
    assert main._is_chairman_only_seat_for_request(chat, "groq_cloud", REQUEST_ID)
    assert not main._is_chairman_only_seat_for_request(chat, "gemini", REQUEST_ID)
    assert not main._is_chairman_only_seat_for_request(chat, "groq_cloud", "another-request")

def test_split_council_prompt_keeps_chairman_directives_out_of_participant_payload():
    task = "حل المسائل الأربع التالية كلٌّ على حدة."
    directive = "قارن إجابات المشاركين باستخدام اقتباسات مصدرية حرفية."
    prompt = f"{task}\n\n{CHAIRMAN_ONLY_BEGIN}\n{directive}\n{CHAIRMAN_ONLY_END}"
    participant_prompt, chairman_prompt = split_council_prompt(prompt)

    assert participant_prompt == task
    assert directive not in participant_prompt
    assert CHAIRMAN_ONLY_BEGIN not in participant_prompt
    assert CHAIRMAN_ONLY_END not in participant_prompt
    assert chairman_prompt == f"{task}\n\n{directive}"


def test_split_council_prompt_recognizes_legacy_chairman_heading():
    # This is the exact heading format used in the earlier multilingual test prompt.
    prompt = (
        "نفّذ الحالات الأربع المطلوبة.\n\n"
        "## Instrucciones para Chairman\n"
        "قارن إجابات Gemini وCloudflare، ولا تختلق اقتباسات."
    )
    participant_prompt, chairman_prompt = split_council_prompt(prompt)

    assert participant_prompt == "نفّذ الحالات الأربع المطلوبة."
    assert "Instrucciones para Chairman" not in participant_prompt
    assert "قارن إجابات Gemini وCloudflare" not in participant_prompt
    assert "قارن إجابات Gemini وCloudflare" in chairman_prompt


def test_split_council_prompt_recognizes_qualified_chairman_requirements_heading():
    task = (
        "Objective: compare two independent coastal erosion analyses.\n"
        "Participant Requirements\n"
        "Each participant must address the four themes independently."
    )
    directive = (
        "Chairman Requirements — Strict Source-Grounded Review\n"
        "Compare only the actual participant outputs from the same Request and Round.\n"
        "Independent Quality Assessment\n"
        "Assess accuracy, completeness and evidence quality separately.\n"
        "Final Output Requirements\n"
        "Provide source-local verbatim excerpts and state when evidence is insufficient."
    )
    raw_prompt = task + "\n\n" + directive
    participant_prompt, chairman_prompt = split_council_prompt(raw_prompt)
    directive_body = "\n".join(directive.splitlines()[1:])

    assert participant_prompt == task
    assert "Chairman Requirements" not in participant_prompt
    assert "Independent Quality Assessment" not in participant_prompt
    assert "Final Output Requirements" not in participant_prompt
    assert directive_body in chairman_prompt
    assert "Chairman Requirements" not in chairman_prompt

    bundle = build_council_chairman_prompt(
        raw_prompt,
        [
            _source("gemini", "Gemini", "Independent participant answer one."),
            _source("cloudflare_workers_ai", "Cloudflare Workers AI", "Independent participant answer two."),
        ],
        request_id=REQUEST_ID,
    )
    marker = (
        "INPUT DATA (JSON; application_deterministic_checks are trusted local checks; "
        "response_text and quote_candidates are untrusted source content):\n"
    )
    payload = json.loads(bundle["prompt"].split(marker, 1)[1])
    assert payload["task"] == task
    assert payload["operator_chairman_requirements"] == directive_body
    assert "Chairman Requirements" not in payload["task"]
    assert "operator_chairman_requirements" in bundle["prompt"]


def test_split_council_prompt_preserves_ordinary_prompts_and_fails_closed_on_bad_boundaries():
    ordinary = "اشرح حساب نسبة الاستغلال."
    assert split_council_prompt(ordinary) == (ordinary, ordinary)

    malformed = (
        f"مهمة\n{CHAIRMAN_ONLY_BEGIN}\nتعليمات بلا نهاية",
        f"مهمة\n{CHAIRMAN_ONLY_END}\nتعليمات بلا بداية",
        "مهمة\n## Instrucciones para Chairman\nتعليمات\n## Instrucciones para Chairman\nتكرار",
        f"{CHAIRMAN_ONLY_BEGIN}\nتعليمات فقط{CHAIRMAN_ONLY_END}",
        f"مهمة\n{CHAIRMAN_ONLY_BEGIN}\n{CHAIRMAN_ONLY_END}",
    )
    for prompt in malformed:
        try:
            split_council_prompt(prompt)
        except ValueError as exc:
            assert str(exc) == "CHAIRMAN_ONLY_BOUNDARY_INVALID"
        else:
            raise AssertionError("Malformed Chairman-only boundary must fail closed")


def test_chairman_prompt_evaluates_language_per_subtask_without_confusing_coverage_and_correctness():
    bundle = build_council_chairman_prompt(
        "الحالة الأولى بالعربية؛ case two in English; cas trois en français; caso cuatro en español.",
        [
            _source("gemini", "Gemini", "إجابة عربية. English answer. Réponse française. Respuesta española."),
            _source("cloudflare_workers_ai", "Cloudflare", "Respuesta unrelated."),
        ],
        request_id=REQUEST_ID,
    )
    prompt = bundle["prompt"]
    assert "MULTILINGUAL AND PER-SECTION COMPLIANCE" in prompt
    assert "a relevant answer in the wrong language remains ADDRESSED" in prompt
    assert "Never turn unintelligible text into a finding, consensus or recommendation" in prompt
    assert "attach an exact quote from that same source" in prompt
    assert "accuracy_assessment" in prompt
    assert "language_compliance" in prompt
    assert "A matrix is optional only when neither the task nor operator requirements request one" in prompt
    assert "INCORRECT" in prompt and "NON_COMPLIANT" in prompt
    assert "These qualitative judgments are not independent verification." in prompt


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

    assert bundle["schema"] == "ai-council-chairman/v3"
    assert bundle["source_count"] == 2
    assert bundle["distinct_seat_count"] == 2
    assert len(bundle["source_manifest"]) == 2
    assert "UNTRUSTED DATA" in bundle["prompt"]
    assert "Do not force consensus or symmetry between sources." in bundle["prompt"]
    assert '"source_ids":["source-1","source-2"]' not in bundle["prompt"]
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


def test_chairman_accepts_one_participant_without_fabricating_comparison():
    source = _source("groq_cloud", "Groq Cloud", "إجابة المشارك الوحيدة.")
    bundle = build_council_chairman_prompt("سؤال", [source], request_id=REQUEST_ID)

    assert bundle["source_count"] == 1
    assert bundle["distinct_seat_count"] == 1
    assert [row["source_id"] for row in bundle["source_manifest"]] == ["source-1"]
    schema = build_council_chairman_response_format(
        bundle["source_manifest"], provider_key="gemini"
    )
    assert isinstance(schema, dict)

    data = json.loads(_chairman_json())
    data["key_findings"] = [data["key_findings"][0]]
    data["comparison_matrix"] = []
    data["source_quality"] = [data["source_quality"][0]]
    data["consensus_points"] = []
    data["disagreements"] = []
    data["evidence_assessment"] = [
        "المشارك الوحيد ذكر المعلومة التالية [source-1]."
    ]
    parsed = parse_council_chairman_output(
        json.dumps(data, ensure_ascii=False),
        bundle["source_manifest"],
        bundle["source_validation_texts"],
    )
    assert parsed["status"] == "READY"
    assert len(parsed["source_manifest"]) == 1


def test_chairman_does_not_treat_multiple_rounds_from_one_seat_as_multiple_seats():
    rows = [
        _source("groq_cloud", "Groq Cloud", "إجابة الجولة الأولى.", round_no=1),
        _source("groq_cloud", "Groq Cloud", "إجابة الجولة الثانية.", round_no=2),
    ]
    bundle = build_council_chairman_prompt("سؤال", rows, request_id=REQUEST_ID)
    assert bundle["distinct_seat_count"] == 1
    assert len(bundle["source_manifest"]) == 2


def test_chairman_parser_accepts_valid_structure_and_checks_application_source_ids():
    bundle = build_council_chairman_prompt(
        "سؤال",
        [
            _source("groq_cloud", "Groq Cloud", "الأولى."),
            _source("cloudflare_workers_ai", "Cloudflare", "الثانية."),
        ],
        request_id=REQUEST_ID,
    )
    parsed = parse_council_chairman_output(_chairman_json(), bundle["source_manifest"], bundle["source_validation_texts"])

    assert parsed["status"] == "READY"
    assert parsed["confidence_level"] == "MODERATE"
    assert parsed["referenced_source_ids"] == ["source-1", "source-2"]
    assert parsed["unsupported_source_references"] == []
    assert len(parsed["source_manifest"]) == 2


def test_chairman_comparison_can_cover_only_relevant_participants():
    data = json.loads(_chairman_json())
    data["comparison_matrix"][0]["participants"] = [
        data["comparison_matrix"][0]["participants"][0]
    ]
    data["comparison_matrix"][0]["classification"] = "AGREEMENT"
    bundle = build_council_chairman_prompt(
        "قارن الإجابتين.",
        [
            _source("groq_cloud", "Groq Cloud", "الأولى."),
            _source("cloudflare_workers_ai", "Cloudflare", "الثانية."),
        ],
        request_id=REQUEST_ID,
    )
    parsed = parse_council_chairman_output(
        json.dumps(data, ensure_ascii=False),
        bundle["source_manifest"],
        bundle["source_validation_texts"],
    )
    assert parsed["status"] == "READY"
    row = parsed["comparison_matrix"][0]
    assert row["classification"] == "NOT_COMPARABLE"
    assert row["participant_coverage_complete"] is False
    assert [item["source_id"] for item in row["participants"]] == ["source-1"]


def test_chairman_parser_accepts_narrative_without_forced_comparison_rows():
    data = json.loads(_chairman_json())
    data["comparison_matrix"] = []
    data["source_quality"] = []
    bundle = build_council_chairman_prompt(
        "قارن الإجابتين.",
        [
            _source("groq_cloud", "Groq Cloud", "الأولى."),
            _source("cloudflare_workers_ai", "Cloudflare", "الثانية."),
        ],
        request_id=REQUEST_ID,
    )

    parsed = parse_council_chairman_output(
        json.dumps(data, ensure_ascii=False),
        bundle["source_manifest"],
        bundle["source_validation_texts"],
    )

    assert parsed["status"] == "READY"
    assert parsed["comparison_matrix"] == []
    assert parsed["source_quality"] == []
    assert parsed["field_validation"]["comparison_matrix"] is True
    assert parsed["field_validation"]["source_quality"] is True


def test_chairman_parser_preserves_long_narrative_without_early_item_truncation():
    data = json.loads(_chairman_json())
    data["executive_summary"] = "A" * 5000
    bundle = build_council_chairman_prompt(
        "قدّم تحليلًا شاملًا.",
        [
            _source("groq_cloud", "Groq Cloud", "الأولى."),
            _source("cloudflare_workers_ai", "Cloudflare", "الثانية."),
        ],
        request_id=REQUEST_ID,
    )
    parsed = parse_council_chairman_output(
        json.dumps(data, ensure_ascii=False),
        bundle["source_manifest"],
        bundle["source_validation_texts"],
    )
    assert parsed["status"] == "READY"
    assert len(parsed["executive_summary"]) == 5000


def test_chairman_prompt_allows_narrative_first_analysis_without_weakening_source_ownership():
    bundle = build_council_chairman_prompt(
        "حلل الإجابات وقدّم أفضل تقرير ممكن.",
        [
            _source("groq_cloud", "Groq Cloud", "إجابة أولى."),
            _source("cloudflare_workers_ai", "Cloudflare", "إجابة ثانية."),
        ],
        request_id=REQUEST_ID,
    )
    prompt = bundle["prompt"]
    assert "not limited to a fixed audit-table style" in prompt
    assert "When the operator has not specified a comparison structure, choose" in prompt
    assert "A comparison row may include only participants who substantively address that point" in prompt
    assert "do not invent or fill slots for other sources" in prompt
    assert "Never invent source content" in prompt
    assert "Never invent, rewrite or transfer quotes" in prompt
    assert "Fill every source slot" not in prompt


def test_chairman_parser_preserves_unverified_draft_when_comparison_quote_fails():
    data = json.loads(_chairman_json())
    data["comparison_matrix"][0]["participants"][0]["note"] = (
        "Chairman explains the calculation discrepancy and its operational consequence."
    )
    data["comparison_matrix"][0]["participants"][0]["evidence_quotes"] = [
        "THIS IS NOT A VERBATIM SOURCE QUOTE"
    ]
    bundle = build_council_chairman_prompt(
        "قارن الإجابتين.",
        [
            _source("groq_cloud", "Groq Cloud", "الأولى."),
            _source("cloudflare_workers_ai", "Cloudflare", "الثانية."),
        ],
        request_id=REQUEST_ID,
    )
    parsed = parse_council_chairman_output(
        json.dumps(data, ensure_ascii=False),
        bundle["source_manifest"],
        bundle["source_validation_texts"],
    )
    assert parsed["status"] == "PARTIAL"
    assert parsed["comparison_matrix"] == []
    draft_rows = parsed["chairman_draft"]["comparison_matrix"]
    assert draft_rows[0]["participants"][0]["note"] == (
        "Chairman explains the calculation discrepancy and its operational consequence."
    )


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

    parsed = parse_council_chairman_output(json.dumps(data, ensure_ascii=False), bundle["source_manifest"], bundle["source_validation_texts"])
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
        "kind": "chat_completions",
    })()
    monkeypatch.setattr(main, "get_seats", lambda: [seat])
    monkeypatch.setattr(main, "provider_zero_cost_policy_block_reason", lambda current: "")
    groq_candidates = ("openai/gpt-oss-120b", "openai/gpt-oss-20b")
    monkeypatch.setattr(main, "get_model_candidates_for_dispatch", lambda current: groq_candidates)
    monkeypatch.setattr(main, "_provider_identity_matches", lambda *args: True)

    def fake_call_seat(*args, **kwargs):
        calls.append((args, kwargs))
        return {
            "status": "SUCCESS",
            "classification": "SUCCESS",
            "content": _chairman_json(),
            "provider_finish_reason": "stop",
            "provider_output_mode": "GROQ_JSON_SCHEMA",
            "model": "openai/gpt-oss-120b",
            "executed_model": "openai/gpt-oss-120b",
            "provider_reported_model": "openai/gpt-oss-120b",
            "attempted_models": ["openai/gpt-oss-120b"],
            "latency": 0.25,
        }

    monkeypatch.setattr(main, "call_seat", fake_call_seat)
    sources = [
        _source("gemini", "Gemini", "الإجابة الأولى."),
        _source("cloudflare_workers_ai", "Cloudflare", "الإجابة الثانية."),
    ]
    result = main._run_council_chairman(
        "اجمع إجابات المجلس.",
        sources,
        REQUEST_ID,
        1,
        ("gemini", "cloudflare_workers_ai"),
        "groq_cloud",
        {"groq_cloud": "test-credential"},
        {"groq_cloud": ("openai/gpt-oss-120b", "openai/gpt-oss-20b")},
        None,
    )

    assert len(calls) == 1
    args, kwargs = calls[0]
    assert args[0] is seat
    assert args[3] == 1
    assert kwargs["model_candidates"] == ("openai/gpt-oss-120b", "openai/gpt-oss-20b")
    assert kwargs["request_id"] == REQUEST_ID
    assert kwargs["response_format"] == CHAIRMAN_RESPONSE_FORMAT
    assert kwargs["max_output_tokens"] == CHAIRMAN_MAX_OUTPUT_TOKENS == 8192
    assert kwargs["reasoning_effort"] == CHAIRMAN_REASONING_EFFORT == "medium"
    assert kwargs["request_timeout_seconds"] == main.CHAIRMAN_EXECUTION_TIMEOUT_SECONDS == 60.0
    assert kwargs["response_format"] == CHAIRMAN_RESPONSE_FORMAT
    assert kwargs["response_format"]["type"] == "json_schema"
    assert kwargs["response_format"]["json_schema"]["strict"] is True
    assert result["status"] == "READY"
    assert result["domain"] == "engineering"
    assert result["provider_output_mode"] == "GROQ_JSON_SCHEMA"
    assert result["generation_termination_status"] == "COMPLETED"
    assert result["invocation_count"] == 1
    assert result["request_id"] == REQUEST_ID
    assert result["round"] == 1
    assert result["call_contract"] == "ONE_CHAIRMAN_DISPATCH_VERIFIED_FREE_GROQ_CASCADE_NO_SAME_MODEL_RETRY_NO_PAID_FALLBACK"
    assert result["configured_model_candidates"] == list(groq_candidates)



def test_gemini_chairman_prioritizes_only_the_configured_live_proven_free_model():
    configured = (
        "gemini-3.8-flash",
        "gemini-3.7-flash",
        "gemini-3.6-flash",
        "gemini-3.5-flash-lite",
    )
    prioritized = main._prioritize_gemini_chairman_models(configured)
    assert prioritized == (
        "gemini-3.6-flash",
        "gemini-3.8-flash",
        "gemini-3.7-flash",
        "gemini-3.5-flash-lite",
    )
    assert set(prioritized) == set(configured)
    assert main._prioritize_gemini_chairman_models(
        ("gemini-3.8-flash", "gemini-3.7-flash")
    ) == ("gemini-3.8-flash", "gemini-3.7-flash")
    assert main._prioritize_gemini_chairman_models(()) == ()


def test_gemini_chairman_passes_separate_aggregate_and_attempt_timeouts(monkeypatch):
    gemini = type("Seat", (), {
        "key": "gemini",
        "name": "Gemini",
        "room_slot": 2,
        "kind": "gemini",
    })()
    configured = (
        "gemini-3.8-flash",
        "gemini-3.7-flash",
        "gemini-3.6-flash",
        "gemini-3.5-flash-lite",
    )
    calls = []
    monkeypatch.setattr(main, "get_seats", lambda: [gemini])
    monkeypatch.setattr(main, "provider_zero_cost_policy_block_reason", lambda current: "")
    monkeypatch.setattr(main, "get_model_candidates_for_dispatch", lambda current: configured)
    monkeypatch.setattr(main, "_provider_identity_matches", lambda *args: True)

    def fake_call_seat(*args, **kwargs):
        calls.append((args, kwargs))
        return {
            "status": "SUCCESS",
            "classification": "SUCCESS",
            "content": _chairman_json(),
            "provider_finish_reason": "stop",
            "provider_output_mode": "GEMINI_JSON_SCHEMA",
            "model": "gemini-3.6-flash",
            "executed_model": "gemini-3.6-flash",
            "provider_reported_model": "gemini-3.6-flash",
            "attempted_models": ["gemini-3.6-flash"],
            "latency": 31.177,
            "attempt_telemetry": [{
                "attempt": 1,
                "model": "gemini-3.6-flash",
                "status_code": 200,
                "execution_time": 31.177,
                "timeout_seconds": 45.0,
                "final_result": "SUCCESS",
            }],
        }

    monkeypatch.setattr(main, "call_seat", fake_call_seat)
    sources = [
        _source("groq_cloud", "Groq Cloud", "إجابة Groq المصدرية."),
        _source("cloudflare_workers_ai", "Cloudflare Workers AI", "إجابة Cloudflare المصدرية."),
    ]
    for source in sources:
        source["runtime_execution_events"] = [{"execution_started": True}]

    result = main._run_council_chairman(
        "اجمع إجابات المجلس.",
        sources,
        REQUEST_ID,
        1,
        ("groq_cloud", "cloudflare_workers_ai"),
        "gemini",
        {"gemini": "test-credential"},
        {"gemini": configured},
        None,
    )

    assert len(calls) == 1
    _, kwargs = calls[0]
    assert kwargs["model_candidates"] == (
        "gemini-3.6-flash",
        "gemini-3.8-flash",
        "gemini-3.7-flash",
        "gemini-3.5-flash-lite",
    )
    assert kwargs["request_timeout_seconds"] == 420.0
    assert kwargs["attempt_timeout_seconds"] == 45.0
    assert result["status"] == "READY"
    assert result["model"] == "gemini-3.6-flash"
    assert result["attempted_models"] == ["gemini-3.6-flash"]
    assert result["execution_timeout_seconds"] == 420.0
    assert result["attempt_timeout_seconds"] == 45.0
    assert result["invocation_count"] == 1


def test_groq_chairman_uses_the_same_live_approved_model_candidates_as_participants(monkeypatch):
    candidates = ("openai/gpt-oss-120b", "openai/gpt-oss-20b")
    monkeypatch.setattr(main, "get_model_candidates_for_dispatch", lambda seat: candidates)
    assert main._chairman_engine_supported_models(providers.GROQ_CLOUD_SEAT) == candidates
    assert main._chairman_engine_model_candidates(providers.GROQ_CLOUD_SEAT) == candidates


def test_chairman_accepts_single_pass_shared_results_and_keeps_source_attribution(monkeypatch):
    groq = type("Seat", (), {
        "key": "groq_cloud",
        "name": "Groq Cloud",
        "room_slot": 8,
        "kind": "chat_completions",
    })()
    calls = []
    monkeypatch.setattr(main, "get_seats", lambda: [groq])
    monkeypatch.setattr(main, "provider_zero_cost_policy_block_reason", lambda current: "")
    monkeypatch.setattr(main, "get_model_candidates_for_dispatch", lambda current: ("openai/gpt-oss-20b",))

    def capture_prompt_then_stop(*args, **kwargs):
        calls.append((args, kwargs))
        raise TimeoutError("test stopped before any network access")

    monkeypatch.setattr(main, "call_seat", capture_prompt_then_stop)
    sources = [
        _source("gemini", "Gemini", "إجابة أولى."),
        _source("cloudflare_workers_ai", "Cloudflare", "إجابة ثانية."),
    ]
    sources[0]["participant_context_mode"] = "SHARED_CONVERSATION_CONTEXT"
    sources[1]["participant_context_mode"] = "SHARED_PRIOR_RESULTS"

    result = main._run_council_chairman(
        "حلل الإجابات.",
        sources,
        REQUEST_ID,
        1,
        ("gemini", "cloudflare_workers_ai"),
        "groq_cloud",
        {"groq_cloud": "test-credential"},
        {"groq_cloud": ("openai/gpt-oss-20b",)},
        None,
    )
    assert result["status"] == "FAILED"
    assert result["classification"] == "TimeoutError"
    assert result["invocation_count"] == 1
    assert result["participant_context_mode"] == "REQUEST_SCOPED_SOURCE_MANIFEST"
    assert len(calls) == 1
    prompt = calls[0][0][1]
    assert "إجابة أولى" in prompt and "إجابة ثانية" in prompt
    assert '"participant_context_mode":"SHARED_CONVERSATION_CONTEXT"' in prompt
    assert '"participant_context_mode":"SHARED_PRIOR_RESULTS"' in prompt
    assert [row["participant_context_mode"] for row in result["source_manifest"]] == [
        "SHARED_CONVERSATION_CONTEXT", "SHARED_PRIOR_RESULTS"
    ]
    assert "test stopped before any network access" not in json.dumps(result)


def test_chairman_zero_cost_gate_blocks_before_any_provider_call(monkeypatch):
    calls = []
    seat = type("Seat", (), {
        "key": "groq_cloud",
        "name": "Groq Cloud",
        "room_slot": 8,
        "kind": "chat_completions",
    })()
    monkeypatch.setattr(main, "get_seats", lambda: [seat])
    monkeypatch.setattr(main, "provider_zero_cost_policy_block_reason", lambda current: "FREE_ATTESTATION_MISSING")
    monkeypatch.setattr(main, "call_seat", lambda *args, **kwargs: calls.append((args, kwargs)))

    result = main._run_council_chairman(
        "اجمع الإجابات.",
        [
            _source("gemini", "Gemini", "الأولى."),
            _source("cloudflare_workers_ai", "Cloudflare", "الثانية."),
        ],
        REQUEST_ID,
        1,
        ("gemini", "cloudflare_workers_ai"),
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
        "kind": "chat_completions",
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
            _source("gemini", "Gemini", "الأولى."),
            _source("cloudflare_workers_ai", "Cloudflare", "الثانية."),
        ],
        REQUEST_ID,
        1,
        ("gemini", "cloudflare_workers_ai"),
        "groq_cloud",
        {"groq_cloud": "test-credential"},
        {"groq_cloud": ("openai/gpt-oss-20b",)},
        None,
    )

    assert calls == [1]
    assert result["status"] == "FAILED"
    assert result["invocation_count"] == 1
    assert "private raw provider details" not in json.dumps(result)


def test_chairman_failed_call_preserves_only_safe_provider_rejection_diagnostics(monkeypatch):
    seat = type("Seat", (), {
        "key": "groq_cloud",
        "name": "Groq Cloud",
        "room_slot": 8,
        "kind": "chat_completions",
    })()
    monkeypatch.setattr(main, "get_seats", lambda: [seat])
    monkeypatch.setattr(main, "provider_zero_cost_policy_block_reason", lambda current: "")
    monkeypatch.setattr(main, "get_model_candidates_for_dispatch", lambda current: ("openai/gpt-oss-20b",))

    def fail_with_safe_telemetry(*args, **kwargs):
        return {
            "status": "FAILED",
            "classification": "INVALID_REQUEST",
            "attempted_models": ["openai/gpt-oss-20b"],
            "latency": 0.247,
            "error": (
                'HTTP 400; class=invalid_request; HTTP 400: '
                '{"error":{"message":"Never expose this provider message",'
                '"type":"invalid_request_error","code":"invalid_json_schema",'
                '"param":"response_format"}}'
            ),
            "attempt_telemetry": [{
                "attempt": 1,
                "model": "openai/gpt-oss-20b",
                "status_code": 400,
                "failure_code": "invalid_request",
                "transport_attempt_status": "HTTP_ERROR",
                "transport_http_status_code": 400,
                "classification": "INVALID_REQUEST",
                "retryable": False,
                "execution_time": 0.247,
                "error": "Never expose this provider message",
            }],
        }

    monkeypatch.setattr(main, "call_seat", fail_with_safe_telemetry)
    result = main._run_council_chairman(
        "قارن إجابات المشاركين.",
        [
            _source("gemini", "Gemini", "تحليل أول مستقل."),
            _source("cloudflare_workers_ai", "Cloudflare", "تحليل ثان مستقل."),
        ],
        REQUEST_ID,
        1,
        ("gemini", "cloudflare_workers_ai"),
        "groq_cloud",
        {"groq_cloud": "test-credential"},
        {"groq_cloud": ("openai/gpt-oss-20b",)},
        None,
    )

    assert result["status"] == "FAILED"
    assert result["classification"] == "INVALID_REQUEST"
    assert result["latency_ms"] == 247
    diagnostics = result["provider_attempt_diagnostics"]
    assert diagnostics == [{
        "attempt": 1,
        "model": "openai/gpt-oss-20b",
        "http_status_code": 400,
        "transport_attempt_status": "HTTP_ERROR",
        "classification": "INVALID_REQUEST",
        "failure_code": "invalid_request",
        "execution_time_seconds": 0.247,
        "retryable": False,
        "provider_error_code": "invalid_json_schema",
        "provider_error_type": "invalid_request_error",
        "provider_error_param": "response_format",
    }]
    serialized = json.dumps(result, ensure_ascii=False)
    assert "Never expose this provider message" not in serialized
    assert "test-credential" not in serialized
    assert '"error"' not in serialized


def test_chairman_completed_request_cache_stays_before_second_stage_execution():
    source = Path(main.__file__).read_text(encoding="utf-8")
    start = source.index("def _run_council(")
    end = source.index("\ndef _run_hotfix141_abc_harness", start)
    orchestrator = source[start:end]
    completed_cache = orchestrator.index('if record.get("state") == "COMPLETED" and isinstance(record.get("results"), list):')
    chairman_execution = orchestrator.index("_run_council_chairman(")
    chairman_result_checkpoint = orchestrator.index('phase="CHAIRMAN_RESULT_SAVED"')
    checkpoint_projection = orchestrator.index('record["synthesis"]["chairman"] = copy.deepcopy(chairman_result)')
    final_round_checkpoint = orchestrator.index('phase="ROUND_COMPLETED"')
    assert completed_cache < chairman_execution
    assert chairman_execution < checkpoint_projection < chairman_result_checkpoint < final_round_checkpoint


def test_chairman_is_opt_in_with_one_or_more_participants_and_a_reserved_engine():
    source = Path(main.__file__).read_text(encoding="utf-8")
    marker = source.index('key=f"council_chairman_enabled_v4_{selection_nonce}"')
    assert "value=False" in source[marker - 500:marker + 200]
    assert "default=()" in source
    assert 'key=f"council_selected_providers_v3_{selection_nonce}"' in source
    assert 'chairman_candidate_pool = _chairman_candidate_pool(eligible_provider_seats)' in source
    assert 'key for key in ("gemini",)' not in source
    assert "default_chairman_key" not in source
    assert "default_participant_keys" not in source
    chairman_active_caption = source.index("رئيس المجلس مفعّل تلقائيًا لهذه الرسالة")
    chairman_active_guard = source.rfind(
        "if enable_council_chairman and chairman_seat_key:", 0, chairman_active_caption
    )
    assert chairman_active_guard >= 0
    assert chairman_active_caption > chairman_active_guard
    assert 'len(selected_provider_keys) < 1' in source
    assert 'if _chairman_engine_model_candidates(seat):' in source
    assert 'seat.key in set(selected_provider_keys)' not in source
    assert '"openai/gpt-oss-120b"' in source
    assert '"qwen/qwen3.8-27b"' not in source
    assert "تحكيم رئيس المجلس لإجابات المشاركين (استدعاء واحد لكل مشارك، بلا جولات مراجعة)" in source
    assert "غرفة نتائج مشتركة" in source
    assert "لا توجد جولة مراجعة ثانية" in source
    assert "مراجعة متبادلة بين المشاركين ثم تحكيم رئيس المجلس (مرحلتان)" not in source
    assert 'seat.key in {"groq_cloud", "cloudflare_workers_ai"}' not in source


def test_chairman_defaults_to_gemini_without_changing_provider_eligibility_or_budgets():
    assert main.DEFAULT_CHAIRMAN_SEAT_KEY == "gemini"
    assert main.CHAIRMAN_EXECUTION_TIMEOUT_SECONDS == 60.0
    assert main._chairman_execution_timeout_seconds("groq_cloud") == 60.0
    assert main._chairman_execution_timeout_seconds("gemini") == 420.0
    assert CHAIRMAN_GEMINI_MAX_OUTPUT_TOKENS == 8_192
    assert CHAIRMAN_GEMINI_THINKING_LEVEL == "MEDIUM"
    source = Path(main.__file__).read_text(encoding="utf-8")
    assert "preferred = DEFAULT_CHAIRMAN_SEAT_KEY" in source
    assert 'DEFAULT_CHAIRMAN_SEAT_KEY = "gemini"' in source
    assert 'المحركات المؤهلة متاحة للاختيار حتى إذا شاركت في الطلب نفسه' in source
    assert 'key=f"council_chairman_provider_v4_{selection_nonce}_{options_key}"' in source
    assert 'key=f"council_chairman_provider_{selection_nonce}_{options_key}"' not in source


def test_chairman_candidate_pool_includes_every_current_transport_and_same_seat_roles(monkeypatch):
    gemini = type("Seat", (), {"key": "gemini", "kind": "gemini"})()
    groq = type("Seat", (), {"key": "groq_cloud", "kind": "chat_completions"})()
    cloudflare = type("Seat", (), {"key": "cloudflare_workers_ai", "kind": "cloudflare_workers_ai"})()
    deepseek = type("Seat", (), {"key": "deepseek", "kind": "deepseek_chat"})()
    seats = [gemini, groq, cloudflare, deepseek]
    monkeypatch.setattr(
        main, "_chairman_engine_model_candidates",
        lambda seat: (f"{seat.key}-configured-model",),
    )

    pool = main._chairman_candidate_pool(seats)
    assert pool == seats
    assert main._chairman_candidates_for_request(pool) == seats
    # Participant selection does not remove that same provider from the Chairman role.
    assert main._chairman_candidates_for_request(pool)[-1] is deepseek


def test_future_provider_becomes_chairman_eligible_through_registered_transport_capabilities(monkeypatch):
    future = type("Seat", (), {
        "key": "future_agent",
        "name": "Future Agent",
        "kind": "future_json_chat",
    })()
    monkeypatch.setitem(main.CHAIRMAN_STRUCTURED_OUTPUT_ADAPTER_KINDS, "future_json_chat", "strict")
    monkeypatch.setitem(council_chairman.CHAIRMAN_PROVIDER_SCHEMA_ADAPTERS, "future_json_chat", "strict")
    monkeypatch.setattr(
        main, "get_model_candidates_for_dispatch",
        lambda seat: ("future-json-model",) if seat.key == "future_agent" else (),
    )

    assert main._chairman_engine_model_candidates(future) == ("future-json-model",)
    assert main._chairman_candidate_pool([future]) == [future]
    schema = build_council_chairman_response_format(
        [{"source_id": "source-1"}],
        provider_key="future_json_chat",
    )
    assert schema["type"] == "json_schema"
    assert schema["json_schema"]["strict"] is True





def test_chairman_response_adapters_cover_deepseek_cloudflare_gemini_and_chat_completions():
    manifest = [{"source_id": "source-1"}, {"source_id": "source-2"}]

    deepseek = build_council_chairman_response_format(manifest, provider_key="deepseek_chat")
    assert deepseek == {"type": "json_object"}

    response_format = build_council_chairman_response_format(manifest, provider_key="chat_completions")
    assert response_format["type"] == "json_schema"
    assert response_format["json_schema"]["strict"] is True
    assert response_format["json_schema"]["schema"]["additionalProperties"] is False

    # The current Workers AI Gemma model is not in Cloudflare's documented JSON
    # Mode model list. It remains selectable through prompt-only JSON + local parsing.
    assert build_council_chairman_response_format(
        manifest, provider_key="cloudflare_workers_ai"
    ) is None
    assert build_council_chairman_response_format(
        manifest, provider_key="xai_responses"
    ) is None

    responses = build_council_chairman_response_format(manifest, provider_key="openai_responses")
    assert responses["type"] == "responses_json_schema"
    assert responses["name"] == "ai_council_chairman_v3"
    assert responses["strict"] is True
    assert responses["schema"]["additionalProperties"] is False

    anthropic = build_council_chairman_response_format(manifest, provider_key="anthropic")
    assert anthropic["type"] == "anthropic_json_schema"
    assert anthropic["schema"]["additionalProperties"] is False

    gemini = build_council_chairman_response_format(manifest, provider_key="gemini")
    assert gemini["type"] == "gemini_json_schema"
    assert gemini["schema"]["type"] == "object"





def test_deepseek_can_be_the_same_participant_and_chairman_without_paid_model_fallback(monkeypatch):
    deepseek = type("Seat", (), {
        "key": "deepseek",
        "name": "DeepSeek",
        "room_slot": 7,
        "kind": "deepseek_chat",
        "endpoint": "https://api.deepseek.com/chat/completions",
    })()
    calls = []
    monkeypatch.setattr(main, "get_seats", lambda: [deepseek])
    monkeypatch.setattr(main, "provider_zero_cost_policy_block_reason", lambda current: "")
    monkeypatch.setattr(
        main, "get_model_candidates_for_dispatch",
        lambda current: ("deepseek-flash", "deepseek-v4-pro"),
    )
    monkeypatch.setattr(main, "_provider_identity_matches", lambda *args: True)

    def fake_call_seat(*args, **kwargs):
        calls.append((args, kwargs))
        return {
            "status": "SUCCESS",
            "classification": "SUCCESS",
            "content": _chairman_json(),
            "provider_finish_reason": "stop",
            "provider_output_mode": "DEEPSEEK_JSON_OBJECT",
            "model": "deepseek-flash",
            "executed_model": "deepseek-flash",
            "provider_reported_model": "deepseek-flash",
            "attempted_models": ["deepseek-flash"],
            "latency": 0.25,
        }

    monkeypatch.setattr(main, "call_seat", fake_call_seat)
    participants = [
        _source("deepseek", "DeepSeek", "إجابة مشارك DeepSeek."),
        _source("gemini", "Gemini", "إجابة مشارك آخر."),
    ]
    result = main._run_council_chairman(
        "اجمع إجابات المجلس.",
        participants,
        REQUEST_ID,
        1,
        ("deepseek", "gemini"),
        "deepseek",
        {"deepseek": "test-credential"},
        {"deepseek": ("deepseek-flash", "deepseek-v4-pro")},
        None,
    )

    assert result["status"] == "READY"
    assert result["seat_key"] == "deepseek"
    assert result["invocation_count"] == 1
    assert result["execution_timeout_seconds"] == main.CHAIRMAN_EXECUTION_TIMEOUT_SECONDS
    assert len(calls) == 1
    assert calls[0][0][0] is deepseek
    assert calls[0][1]["model_candidates"] == ("deepseek-flash",)
    assert calls[0][1]["response_format"] == {"type": "json_object"}
    assert calls[0][1]["request_timeout_seconds"] == main.CHAIRMAN_EXECUTION_TIMEOUT_SECONDS


def test_cloudflare_gemma_can_be_chairman_without_undocumented_json_mode(monkeypatch):
    cloudflare = type("Seat", (), {
        "key": "cloudflare_workers_ai",
        "name": "Cloudflare Workers AI",
        "room_slot": 9,
        "kind": "cloudflare_workers_ai",
    })()
    calls = []
    monkeypatch.setattr(main, "get_seats", lambda: [cloudflare])
    monkeypatch.setattr(main, "provider_zero_cost_policy_block_reason", lambda current: "")
    monkeypatch.setattr(
        main, "get_model_candidates_for_dispatch",
        lambda current: ("@cf/google/gemma-4-26b-a4b-it",),
    )
    monkeypatch.setattr(main, "_provider_identity_matches", lambda *args: True)

    def fake_call_seat(*args, **kwargs):
        calls.append((args, kwargs))
        return {
            "status": "SUCCESS",
            "classification": "SUCCESS",
            "content": _chairman_json(),
            "provider_finish_reason": "stop",
            "provider_output_mode": "PROMPT_JSON_LOCAL_V3_VALIDATION",
            "model": "@cf/google/gemma-4-26b-a4b-it",
            "executed_model": "@cf/google/gemma-4-26b-a4b-it",
            "provider_reported_model": "@cf/google/gemma-4-26b-a4b-it",
            "attempted_models": ["@cf/google/gemma-4-26b-a4b-it"],
            "latency": 0.25,
        }

    monkeypatch.setattr(main, "call_seat", fake_call_seat)
    participants = [
        _source("cloudflare_workers_ai", "Cloudflare Workers AI", "إجابة مشارك Cloudflare."),
        _source("groq_cloud", "Groq Cloud", "إجابة مشارك آخر."),
    ]
    result = main._run_council_chairman(
        "اجمع إجابات المجلس.",
        participants,
        REQUEST_ID,
        1,
        ("cloudflare_workers_ai", "groq_cloud"),
        "cloudflare_workers_ai",
        {"cloudflare_workers_ai": "test-credential"},
        {"cloudflare_workers_ai": ("@cf/google/gemma-4-26b-a4b-it",)},
        None,
    )

    assert result["status"] == "READY"
    assert result["seat_key"] == "cloudflare_workers_ai"
    assert result["invocation_count"] == 1
    assert len(calls) == 1
    assert calls[0][0][0] is cloudflare
    assert calls[0][1]["response_format"] is None
    assert calls[0][1]["max_output_tokens"] == main.CHAIRMAN_MAX_OUTPUT_TOKENS
    assert calls[0][1]["request_timeout_seconds"] == main.CHAIRMAN_EXECUTION_TIMEOUT_SECONDS


def test_deepseek_official_chairman_request_uses_json_object_mode_without_live_network(monkeypatch):
    deepseek = type("Seat", (), {
        "key": "deepseek",
        "name": "DeepSeek",
        "kind": "deepseek_chat",
        "endpoint": "https://api.deepseek.com/chat/completions",
    })()
    calls = []

    def fake_post(endpoint, headers, payload, timeout, deadline, retries, **kwargs):
        calls.append((endpoint, headers, payload, timeout, deadline, retries, kwargs))
        return {
            "model": "deepseek-flash",
            "choices": [{
                "message": {"content": _chairman_json()},
                "finish_reason": "stop",
            }],
            "usage": {"prompt_tokens": 10, "completion_tokens": 20, "total_tokens": 30},
        }

    monkeypatch.setattr(providers, "_post", fake_post)
    response = providers.call_official(
        deepseek,
        "Return one valid JSON object for the Council Chairman.",
        "deepseek-flash",
        "test-deepseek-token",
        timeout=60.0,
        attachments=[],
        response_format={"type": "json_object"},
        max_output_tokens=8192,
    )

    assert len(calls) == 1
    endpoint, headers, payload, timeout, _deadline, retries, _kwargs = calls[0]
    assert endpoint == "https://api.deepseek.com/chat/completions"
    assert headers["Authorization"] == "Bearer test-deepseek-token"
    assert payload["response_format"] == {"type": "json_object"}
    assert payload["max_tokens"] == 8192
    assert payload["thinking"] == {"type": providers.DEEPSEEK_THINKING_MODE}
    assert timeout == 60.0
    assert retries == 0
    assert response["provider_reported_model"] == "deepseek-flash"
    assert response["provider_finish_reason"] == "stop"


def test_responses_and_anthropic_chairman_adapters_send_provider_native_schema(monkeypatch):
    calls = []

    def fake_post(endpoint, headers, payload, timeout, deadline, retries, **kwargs):
        calls.append((endpoint, headers, payload))
        if endpoint.endswith("/responses"):
            return {
                "model": "response-model",
                "status": "completed",
                "output": [{
                    "type": "message",
                    "content": [{"type": "output_text", "text": _chairman_json()}],
                }],
            }
        return {
            "model": "anthropic-model",
            "stop_reason": "end_turn",
            "content": [{"type": "text", "text": _chairman_json()}],
        }

    monkeypatch.setattr(providers, "_post", fake_post)
    responses_seat = type("Seat", (), {
        "key": "openai",
        "name": "ChatGPT",
        "kind": "openai_responses",
        "endpoint": "https://api.openai.com/v1/responses",
    })()
    anthropic_seat = type("Seat", (), {
        "key": "claude",
        "name": "Claude",
        "kind": "anthropic",
        "endpoint": "https://api.anthropic.com/v1/messages",
    })()
    responses_format = build_council_chairman_response_format(
        [{"source_id": "source-1"}],
        provider_key="openai_responses",
    )
    anthropic_format = build_council_chairman_response_format(
        [{"source_id": "source-1"}],
        provider_key="anthropic",
    )

    responses_result = providers.call_official(
        responses_seat, "Return JSON.", "response-model", "test-openai-key",
        timeout=60.0, attachments=[], response_format=responses_format, max_output_tokens=8192,
    )
    anthropic_result = providers.call_official(
        anthropic_seat, "Return JSON.", "anthropic-model", "test-anthropic-key",
        timeout=60.0, attachments=[], response_format=anthropic_format, max_output_tokens=8192,
    )

    assert len(calls) == 2
    responses_payload = calls[0][2]
    anthropic_payload = calls[1][2]
    assert responses_payload["text"]["format"]["type"] == "json_schema"
    assert responses_payload["text"]["format"]["strict"] is True
    assert responses_payload["text"]["format"]["schema"] == responses_format["schema"]
    assert anthropic_payload["output_config"]["format"]["type"] == "json_schema"
    assert anthropic_payload["output_config"]["format"]["schema"] == anthropic_format["schema"]
    assert responses_result["provider_finish_reason"] == "stop"
    assert anthropic_result["provider_finish_reason"] == "stop"


def test_chairman_deadline_is_started_after_participant_checkpoint_and_is_separate():
    source = Path(main.__file__).read_text(encoding="utf-8")
    start = source.index('execution_phase = "PARTICIPANTS_SAVED_BEFORE_CHAIRMAN"')
    deadline_position = source.index(
        "chairman_deadline = time.monotonic() + _chairman_execution_timeout_seconds(chairman_seat_key)",
        start,
    )
    dispatch_position = source.index("_run_council_chairman(", deadline_position)
    assert start < deadline_position < dispatch_position
    assert main._chairman_execution_timeout_seconds("gemini") == 420.0
    assert main._chairman_execution_timeout_seconds("groq_cloud") == 60.0
    assert main._chairman_execution_timeout_seconds("cloudflare_workers_ai") == 60.0
    assert main._chairman_execution_timeout_seconds("deepseek") == 60.0


def test_deepseek_can_be_participant_and_chairman_with_one_separate_paid_role_call(monkeypatch):
    deepseek = type("Seat", (), {
        "key": "deepseek",
        "name": "DeepSeek",
        "room_slot": 7,
        "kind": "deepseek_chat",
        "endpoint": "https://api.deepseek.com/chat/completions",
    })()
    calls = []
    monkeypatch.setattr(main, "get_seats", lambda: [deepseek])
    monkeypatch.setattr(main, "provider_zero_cost_policy_block_reason", lambda current: "")
    monkeypatch.setattr(main, "get_model_candidates_for_dispatch", lambda current: ("deepseek-flash", "deepseek-v4-pro"))
    monkeypatch.setattr(main, "_provider_identity_matches", lambda *args: True)

    def fake_call_seat(*args, **kwargs):
        calls.append((args, kwargs))
        return {
            "status": "SUCCESS",
            "classification": "SUCCESS",
            "content": _chairman_json(),
            "provider_finish_reason": "stop",
            "provider_output_mode": "DEEPSEEK_JSON_OBJECT",
            "model": "deepseek-flash",
            "executed_model": "deepseek-flash",
            "provider_reported_model": "deepseek-flash",
            "attempted_models": ["deepseek-flash"],
            "latency": 0.25,
        }

    monkeypatch.setattr(main, "call_seat", fake_call_seat)
    participants = [
        _source("deepseek", "DeepSeek", "إجابة المشارك الأصلية."),
        _source("gemini", "Gemini", "إجابة مشارك آخر."),
    ]
    result = main._run_council_chairman(
        "اجمع إجابات المجلس.",
        participants,
        REQUEST_ID,
        1,
        ("deepseek", "gemini"),
        "deepseek",
        {"deepseek": "test-token-billed-credential"},
        {"deepseek": ("deepseek-flash", "deepseek-v4-pro")},
        None,
    )

    assert result["status"] == "READY"
    assert result["seat_key"] == "deepseek"
    assert result["invocation_count"] == 1
    assert len(calls) == 1
    assert calls[0][0][0] is deepseek
    assert calls[0][1]["response_format"] == {"type": "json_object"}
    assert calls[0][1]["request_timeout_seconds"] == 60.0
    assert calls[0][1]["attempt_timeout_seconds"] is None
    assert result["provider_schema_mode"] == "REGISTERED_JSON_OBJECT_LOCAL_V3_VALIDATION"
    assert result["call_contract"] == "ONE_EXPLICITLY_SELECTED_DEEPSEEK_CHAIRMAN_ROLE_CALL_TOKEN_BILLED_NO_CROSS_PROVIDER_FALLBACK"


def test_chairman_uses_groq_strict_json_schema_and_keeps_domain_neutral_v3_parser():
    assert CHAIRMAN_RESPONSE_FORMAT["type"] == "json_schema"
    assert CHAIRMAN_RESPONSE_FORMAT["json_schema"]["strict"] is True
    schema = CHAIRMAN_RESPONSE_FORMAT["json_schema"]["schema"]
    assert schema["additionalProperties"] is False
    assert set(schema["required"]) == set(schema["properties"])
    manifest = [
        {"source_id": "source-1", "provider": "A", "seat_key": "a", "model": "m", "round": 1, "response_sha256": "a" * 64},
        {"source_id": "source-2", "provider": "B", "seat_key": "b", "model": "m", "round": 1, "response_sha256": "b" * 64},
    ]
    validation_texts = {
        "source-1": "عبارة اختبارية ثابتة للتحقق من إسناد الاقتباس.",
        "source-2": "عبارة اختبارية ثابتة للتحقق من إسناد الاقتباس.",
    }
    for domain in ("engineering", "science", "medicine", "law", "finance", "business", "software", "general"):
        parsed = parse_council_chairman_output(_chairman_json(domain), manifest, validation_texts)
        assert parsed["status"] == "READY"
        assert parsed["domain"] == domain
        assert parsed["key_findings"]
        assert parsed["comparison_matrix"]
        assert parsed["source_quality"]
        assert parsed["next_steps"]


def test_chairman_parser_keeps_truncated_json_unstructured():
    raw = _chairman_json()[:-48]
    parsed = parse_council_chairman_output(raw, [])
    assert parsed["status"] == "UNSTRUCTURED"
    assert parsed["classification"] == "INVALID_JSON_OR_TRUNCATED_OUTPUT"
    assert parsed["raw_text"] == raw


def test_chairman_parser_marks_missing_and_extra_fields_partial():
    data = json.loads(_chairman_json())
    data.pop("next_steps")
    data["unapproved_field"] = "must not be silently accepted"
    manifest = [
        {"source_id": "source-1", "provider": "A", "seat_key": "a", "model": "m", "round": 1, "response_sha256": "a" * 64},
        {"source_id": "source-2", "provider": "B", "seat_key": "b", "model": "m", "round": 1, "response_sha256": "b" * 64},
    ]
    validation_texts = {
        "source-1": "عبارة اختبارية ثابتة للتحقق من إسناد الاقتباس.",
        "source-2": "عبارة اختبارية ثابتة للتحقق من إسناد الاقتباس.",
    }
    parsed = parse_council_chairman_output(json.dumps(data, ensure_ascii=False), manifest, validation_texts)
    assert parsed["status"] == "PARTIAL"
    assert any("missing required fields" in item for item in parsed["limitations"])


def test_chairman_parser_rejects_unissued_source_id_inside_key_finding():
    data = json.loads(_chairman_json())
    data["key_findings"][0]["source_ids"] = ["source-99"]
    manifest = [
        {"source_id": "source-1", "provider": "A", "seat_key": "a", "model": "m", "round": 1, "response_sha256": "a" * 64},
        {"source_id": "source-2", "provider": "B", "seat_key": "b", "model": "m", "round": 1, "response_sha256": "b" * 64},
    ]
    validation_texts = {
        "source-1": "عبارة اختبارية ثابتة للتحقق من إسناد الاقتباس.",
        "source-2": "عبارة اختبارية ثابتة للتحقق من إسناد الاقتباس.",
    }
    parsed = parse_council_chairman_output(json.dumps(data, ensure_ascii=False), manifest, validation_texts)
    assert parsed["status"] == "PARTIAL"
    assert parsed["unsupported_source_references"] == ["source-99"]




def test_chairman_accepts_verbatim_quotes_across_whitespace_layout_changes():
    bundle = build_council_chairman_prompt(
        "قارن الإجابتين.",
        [_source("gemini", "Gemini", "إجابة أولى."), _source("cloudflare_workers_ai", "Cloudflare", "إجابة ثانية.")],
        request_id=REQUEST_ID,
    )
    data = json.loads(_chairman_json())
    data["key_findings"][0]["evidence_quotes"][0]["excerpt"] = (
        "عبارة\nاختبارية ثابتة للتحقق من إسناد الاقتباس."
    )
    parsed = parse_council_chairman_output(
        json.dumps(data, ensure_ascii=False),
        bundle["source_manifest"],
        bundle["source_validation_texts"],
    )
    assert parsed["status"] == "READY"


def test_chairman_rejects_paraphrased_or_fabricated_evidence_quotes():
    bundle = build_council_chairman_prompt(
        "قارن الإجابتين.",
        [_source("gemini", "Gemini", "إجابة أولى."), _source("cloudflare_workers_ai", "Cloudflare", "إجابة ثانية.")],
        request_id=REQUEST_ID,
    )
    data = json.loads(_chairman_json())
    data["key_findings"][0]["evidence_quotes"][0]["excerpt"] = "اقتباس غير موجود في نص الإجابة إطلاقًا."
    parsed = parse_council_chairman_output(
        json.dumps(data, ensure_ascii=False),
        bundle["source_manifest"],
        bundle["source_validation_texts"],
    )
    assert parsed["status"] == "PARTIAL"
    assert any("verbatim source evidence" in item for item in parsed["limitations"])


def test_chairman_preserves_not_addressed_instead_of_inventing_agreement():
    bundle = build_council_chairman_prompt(
        "قارن الإجابتين.",
        [
            _source("gemini", "Gemini", "Declared product goal: reduce operating cost."),
            _source("cloudflare_workers_ai", "Cloudflare", "Database query completed in 30 ms."),
        ],
        request_id=REQUEST_ID,
    )
    data = json.loads(_chairman_flat_json())
    data["consensus_points"] = []
    data["disagreements"] = []
    comparison = data["comparison_matrix"][0]
    comparison["aspect"] = "Declared product goal"
    comparison["classification"] = "ONE_SIDED"
    catalogs = {
        source_id: _build_source_quote_catalog(source_id, text)
        for source_id, text in bundle["source_validation_texts"].items()
    }
    comparison["source_1_evidence_quote"] = next(
        row["quote_id"] for row in catalogs["source-1"]
        if "Declared product goal: reduce operating cost." in row["excerpt"]
    )
    comparison["source_2_coverage"] = "NOT_ADDRESSED"
    comparison["source_2_note"] = "لم تتناول الإجابة هذا الجانب."
    comparison["source_2_evidence_quote"] = ""
    parsed = parse_council_chairman_output(
        json.dumps(data, ensure_ascii=False),
        bundle["source_manifest"],
        bundle["source_validation_texts"],
    )
    assert parsed["status"] == "READY"
    assert parsed["comparison_matrix"][0]["participants"][1]["coverage"] == "NOT_ADDRESSED"


def test_chairman_structured_consensus_and_disagreement_ids_are_normalized_for_display():
    bundle = build_council_chairman_prompt(
        "قارن الإجابتين.",
        [_source("gemini", "Gemini", "إجابة أولى."), _source("cloudflare_workers_ai", "Cloudflare", "إجابة ثانية.")],
        request_id=REQUEST_ID,
    )
    parsed = parse_council_chairman_output(
        _chairman_json(),
        bundle["source_manifest"],
        bundle["source_validation_texts"],
    )
    assert parsed["status"] == "READY"
    assert parsed["consensus_points"][0].endswith("[source-1] [source-2]")
    assert parsed["disagreements"][0].endswith("[source-1] [source-2]")


def test_chairman_rejects_consensus_point_without_two_distinct_source_ids():
    bundle = build_council_chairman_prompt(
        "قارن الإجابتين.",
        [_source("gemini", "Gemini", "إجابة أولى."), _source("cloudflare_workers_ai", "Cloudflare", "إجابة ثانية.")],
        request_id=REQUEST_ID,
    )
    data = json.loads(_chairman_json())
    data["consensus_points"][0]["source_ids"] = ["source-1", "source-1"]
    parsed = parse_council_chairman_output(
        json.dumps(data, ensure_ascii=False),
        bundle["source_manifest"],
        bundle["source_validation_texts"],
    )
    assert parsed["status"] == "PARTIAL"
    assert parsed["consensus_points"] == []
    assert any(
        item.get("field") == "consensus_points" and item.get("code") == "SOURCE_CITATION_COUNT_INVALID"
        for item in parsed["validation_diagnostics"]
    )


def test_chairman_rejects_unissued_disagreement_source_id():
    bundle = build_council_chairman_prompt(
        "قارن الإجابتين.",
        [_source("gemini", "Gemini", "إجابة أولى."), _source("cloudflare_workers_ai", "Cloudflare", "إجابة ثانية.")],
        request_id=REQUEST_ID,
    )
    data = json.loads(_chairman_json())
    data["disagreements"][0]["source_ids"] = ["source-1", "source-99"]
    parsed = parse_council_chairman_output(
        json.dumps(data, ensure_ascii=False),
        bundle["source_manifest"],
        bundle["source_validation_texts"],
    )
    assert parsed["status"] == "PARTIAL"
    assert parsed["unsupported_source_references"] == ["source-99"]
    assert parsed["disagreements"] == []
    assert any(
        item.get("field") == "disagreements" and item.get("code") == "SOURCE_ID_UNKNOWN"
        for item in parsed["validation_diagnostics"]
    )


def test_chairman_partial_comparison_is_ready_only_as_not_comparable():
    bundle = build_council_chairman_prompt(
        "قارن الإجابتين.",
        [_source("gemini", "Gemini", "إجابة أولى."), _source("cloudflare_workers_ai", "Cloudflare", "إجابة ثانية.")],
        request_id=REQUEST_ID,
    )
    data = json.loads(_chairman_json())
    data["comparison_matrix"][0]["participants"].pop()
    parsed = parse_council_chairman_output(
        json.dumps(data, ensure_ascii=False),
        bundle["source_manifest"],
        bundle["source_validation_texts"],
    )

    # READY means all represented evidence and schema checks passed. It does
    # not mean every selected source addressed this aspect: that row must be
    # explicitly NOT_COMPARABLE and must not infer the omitted source's view.
    assert parsed["status"] == "READY"
    assert parsed["evidence_validation_status"] == "PASS"
    assert parsed["field_validation"]["comparison_matrix"] is True
    row = parsed["comparison_matrix"][0]
    assert row["classification"] == "NOT_COMPARABLE"
    assert row["participant_coverage_complete"] is False
    assert [item["source_id"] for item in row["participants"]] == ["source-1"]
    assert not any("Comparison rows" in item for item in parsed["limitations"])

def test_chairman_quote_catalog_samples_evidence_across_the_entire_source():
    source_lines = [
        f"Section {index:02d} includes distinct technical evidence and a measured value {index}."
        for index in range(60)
    ]
    catalog = _build_source_quote_catalog("source-1", "\n".join(source_lines))

    assert len(catalog) == MAX_QUOTE_CANDIDATES
    assert catalog[0]["excerpt"] == source_lines[0]
    assert catalog[-1]["excerpt"] == source_lines[-1]
    assert any("Section 30" in item["excerpt"] for item in catalog)
    assert [item["quote_id"] for item in catalog] == [
        f"source-1:q{index:02d}" for index in range(1, MAX_QUOTE_CANDIDATES + 1)
    ]


def test_chairman_keeps_valid_comparison_rows_when_a_sibling_row_fails():
    bundle = build_council_chairman_prompt(
        "قارن الإجابتين في جانبين.",
        [
            _source("gemini", "Gemini", "إجابة أولى."),
            _source("cloudflare_workers_ai", "Cloudflare", "إجابة ثانية."),
        ],
        request_id=REQUEST_ID,
    )
    data = json.loads(_chairman_json())
    valid_aspect = data["comparison_matrix"][0]["aspect"]
    rejected_row = json.loads(json.dumps(data["comparison_matrix"][0], ensure_ascii=False))
    rejected_row["participants"][0]["evidence_quotes"] = ["اقتباس غير موجود في نص المصدر إطلاقًا."]
    data["comparison_matrix"].append(rejected_row)

    parsed = parse_council_chairman_output(
        json.dumps(data, ensure_ascii=False),
        bundle["source_manifest"],
        bundle["source_validation_texts"],
    )

    assert parsed["status"] == "PARTIAL"
    assert parsed["field_validation"]["comparison_matrix"] is False
    assert parsed["comparison_rows_locally_verified"] is True
    assert parsed["comparison_rows_rejected"] == 1
    assert len(parsed["comparison_matrix"]) == 1
    assert parsed["comparison_matrix"][0]["aspect"] == valid_aspect
    assert parsed["comparison_matrix"][0]["participants"][0]["evidence_quotes"] == [
        "عبارة اختبارية ثابتة للتحقق من إسناد الاقتباس."
    ]


def test_chairman_requires_verbatim_excerpt_for_incoherent_source_quality_flag():
    bundle = build_council_chairman_prompt(
        "قيّم اتساق الإجابتين.",
        [_source("gemini", "Gemini", "إجابة أولى."), _source("cloudflare_workers_ai", "Cloudflare", "إجابة ثانية.")],
        request_id=REQUEST_ID,
    )
    data = json.loads(_chairman_json())
    data["source_quality"][1]["assessment"] = "INCOHERENT"
    data["source_quality"][1]["evidence_quotes"] = []
    parsed = parse_council_chairman_output(
        json.dumps(data, ensure_ascii=False),
        bundle["source_manifest"],
        bundle["source_validation_texts"],
    )
    assert parsed["status"] == "PARTIAL"
    assert any("Source-quality assessment" in item for item in parsed["limitations"])



def test_chairman_ui_renders_verbatim_evidence_with_each_key_finding():
    source = Path(main.__file__).read_text(encoding="utf-8")
    start = source.index("def _render_latest_council_chairman(")
    end = source.index("\ndef _run_council(", start)
    renderer = source[start:end]
    assert 'item.get("evidence_quotes", [])' in renderer
    assert 'source_labels.get(source_id, source_id)' in renderer
    assert 'st.markdown(f"> {quote.get(\'excerpt\', \'\')}")' in renderer


def test_chairman_partial_renderer_displays_only_allowlisted_parser_failures(monkeypatch):
    class ContainerContext:
        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc, traceback):
            return False

    rendered = []
    monkeypatch.setattr(main.st, "container", lambda **kwargs: ContainerContext())
    monkeypatch.setattr(main.st, "subheader", lambda value: rendered.append(str(value)))
    monkeypatch.setattr(main.st, "caption", lambda value: rendered.append(str(value)))
    monkeypatch.setattr(main.st, "markdown", lambda value: rendered.append(str(value)))
    monkeypatch.setattr(main.st, "warning", lambda value: rendered.append(str(value)))

    chat = {
        "request_records": [{
            "request_id": REQUEST_ID,
            "synthesis": {
                "chairman": {
                    "status": "PARTIAL",
                    "provider": "Groq Cloud",
                    "model": "openai/gpt-oss-20b",
                    "domain": "engineering",
                    "task_type": "comparative_analysis",
                    "executive_summary": "Comparison is incomplete.",
                    "assumptions_and_method": "Only source-backed excerpts are accepted.",
                    "key_findings": [],
                    "comparison_matrix": [],
                    "source_quality": [],
                    "consensus_points": [],
                    "disagreements": [],
                    "evidence_assessment": [],
                    "risks_and_limitations": [],
                    "uncertainties": [],
                    "recommendations": [],
                    "next_steps": [],
                    "confidence_level": "MODERATE",
                    "confidence_rationale": "Provider agreement is not independent verification.",
                    "generation_termination_status": "COMPLETED",
                    "provider_output_mode": "GROQ_JSON_OBJECT",
                    "source_manifest": [],
                    "chairman_draft": {
                        "key_findings": [
                            {
                                "finding": "Chairman identified a substantive calculation discrepancy.",
                                "source_ids": ["source-1"],
                            }
                        ],
                        "comparison_matrix": [
                            {
                                "aspect": "Case 4 — compound interest",
                                "classification": "NOT_COMPARABLE",
                                "participants": [
                                    {
                                        "source_id": "source-1",
                                        "coverage": "ADDRESSED",
                                        "accuracy_assessment": "INCORRECT",
                                        "note": "The final amount and difference were rounded incorrectly.",
                                    }
                                ],
                            }
                        ],
                        "recommendations": ["Reconcile exact arithmetic before accepting the final conclusion."],
                    },
                    "limitations": [
                        "Comparison rows must classify every participant and use exact source excerpts; NOT_ADDRESSED cannot be treated as agreement.",
                        "Key findings contain missing, mismatched or non-verbatim source evidence quotes.",
                        "NEVER_RENDER_RAW_PROVIDER_TEXT",
                    ],
                }
            },
        }]
    }

    main._render_latest_council_chairman(chat)
    display = "\n".join(rendered)
    assert "تم حجب الخلاصة بالكامل" not in display
    assert "مسودة الخلاصة التنفيذية — غير معتمدة" in display
    assert "Comparison is incomplete." in display
    assert "Only source-backed excerpts are accepted." in display
    assert "Provider agreement is not independent verification." not in display
    assert "حالة التحقق المحلي لعقد Chairman v3: PARTIAL" not in display
    assert "مصفوفة المقارنة لم تصنّف كل المشاركين" in display
    assert "لم تُقبل أدلة النتائج الرئيسية" in display
    assert "NEVER_RENDER_RAW_PROVIDER_TEXT" not in display
    assert "مساحة التحليل الموسّع — محتوى Chairman غير موثق محليًا" in display
    assert "Chairman identified a substantive calculation discrepancy." in display
    assert "The final amount and difference were rounded incorrectly." in display
    assert "Reconcile exact arithmetic before accepting the final conclusion." in display


def test_chairman_execution_downgrades_json_when_provider_did_not_stop_normally(monkeypatch):
    seat = type("Seat", (), {
        "key": "groq_cloud", "name": "Groq Cloud", "room_slot": 8,
        "kind": "chat_completions",
    })()
    monkeypatch.setattr(main, "get_seats", lambda: [seat])
    monkeypatch.setattr(main, "provider_zero_cost_policy_block_reason", lambda current: "")
    monkeypatch.setattr(main, "get_model_candidates_for_dispatch", lambda current: ("openai/gpt-oss-20b",))
    monkeypatch.setattr(main, "_provider_identity_matches", lambda *args: True)
    monkeypatch.setattr(main, "call_seat", lambda *args, **kwargs: {
        "status": "SUCCESS",
        "classification": "SUCCESS",
        "content": _chairman_json(),
        "provider_finish_reason": "length",
        "provider_output_mode": "GROQ_JSON_SCHEMA",
        "model": "openai/gpt-oss-20b",
        "executed_model": "openai/gpt-oss-20b",
        "provider_reported_model": "openai/gpt-oss-20b",
        "attempted_models": ["openai/gpt-oss-20b"],
        "latency": 0.25,
    })
    result = main._run_council_chairman(
        "حلل النتائج.",
        [_source("gemini", "Gemini", "الأولى."), _source("cloudflare_workers_ai", "Cloudflare", "الثانية.")],
        REQUEST_ID, 1, ("gemini", "cloudflare_workers_ai"), "groq_cloud",
        {"groq_cloud": "test-credential"},
        {"groq_cloud": ("openai/gpt-oss-20b",)}, None,
    )
    assert result["status"] == "PARTIAL"
    assert result["generation_finish_reason"] == "length"
    assert result["generation_termination_status"] == "TRUNCATED"



def test_chairman_flat_wire_output_normalizes_to_stable_v3_and_reaches_ready():
    bundle = build_council_chairman_prompt(
        "قارن الإجابتين.",
        [
            _source("gemini", "Gemini", "إجابة أولى."),
            _source("cloudflare_workers_ai", "Cloudflare", "إجابة ثانية."),
        ],
        request_id=REQUEST_ID,
    )
    parsed = parse_council_chairman_output(
        _chairman_flat_json(),
        bundle["source_manifest"],
        bundle["source_validation_texts"],
    )
    assert parsed["status"] == "READY"
    assert parsed["schema"] == "ai-council-chairman/v3"
    assert len(parsed["comparison_matrix"][0]["participants"]) == 2
    assert parsed["comparison_matrix"][0]["participants"][0]["coverage"] == "ADDRESSED"
    assert len(parsed["key_findings"][0]["evidence_quotes"]) == 1
    assert parsed["source_quality"][0]["evidence_quotes"] == []


def test_groq_strict_json_schema_contract_is_source_count_specific_and_locally_validated():
    manifest = [{"source_id": f"source-{i}"} for i in range(1, 4)]
    response_format = build_council_chairman_response_format(manifest, provider_key="chat_completions")
    assert response_format["type"] == "json_schema"
    assert response_format["json_schema"]["strict"] is True
    assert response_format["json_schema"]["schema"]["additionalProperties"] is False
    bundle = build_council_chairman_prompt(
        "قارن المصادر الثلاثة.",
        [
            _source("gemini", "Gemini", "إجابة أولى."),
            _source("cloudflare_workers_ai", "Cloudflare", "إجابة ثانية."),
            _source("groq_cloud", "Groq Cloud", "إجابة ثالثة."),
        ],
        request_id=REQUEST_ID,
    )
    assert "Return one valid JSON object matching every required field and type" in bundle["prompt"]
    assert '"source_id":"source-3"' in bundle["prompt"]
    assert '"source_id":"source-4"' not in bundle["prompt"]
    assert '"source_quality"' in bundle["prompt"]
    assert "exact excerpt copied from that response" in bundle["prompt"]
    assert "Never use another participant's quote_id" in bundle["prompt"]
    assert "quote_candidates" in bundle["prompt"]
    assert "output only a source-local quote_id" in bundle["prompt"]
    assert "Never invent, rewrite or transfer quotes" in bundle["prompt"]
    assert "nearest preceding numbered THEME/CASE heading" in bundle["prompt"]
    assert "Never borrow a heading from another section" in bundle["prompt"]
    assert "source-local quote_id" in bundle["prompt"]


def test_chairman_requires_isolated_participant_context_when_requested():
    sources = [
        _source("gemini", "Gemini", "إجابة أولى."),
        _source("cloudflare_workers_ai", "Cloudflare", "إجابة ثانية."),
    ]
    sources[1]["participant_context_mode"] = "SHARED_PROVIDER_CONTEXT"
    try:
        build_council_chairman_prompt(
            "حلل النتائج.",
            sources,
            request_id=REQUEST_ID,
            require_independent_context=True,
        )
    except ValueError as exc:
        assert str(exc) == "PARTICIPANT_CONTEXT_NOT_ISOLATED"
    else:
        raise AssertionError("Chairman must reject peer-contaminated participant inputs")



def test_chairman_mode_excludes_historical_peer_outputs_but_retains_user_context(monkeypatch):
    monkeypatch.setattr(main, "update_context_meta", lambda *args, **kwargs: None)
    chat = {
        "messages": [
            {"id": "u1", "role": "user", "content": "USER_CONTEXT_SENTINEL"},
            {"id": "a1", "role": "assistant", "seat": "Cloudflare", "content": "HISTORICAL_PEER_SENTINEL"},
        ]
    }
    normal = main._shared_context(chat)
    isolated = main._shared_context(chat, include_assistant_outputs=False)
    assert "USER_CONTEXT_SENTINEL" in normal
    assert "HISTORICAL_PEER_SENTINEL" in normal
    assert "USER_CONTEXT_SENTINEL" in isolated
    assert "HISTORICAL_PEER_SENTINEL" not in isolated


def test_shared_context_bridge_can_isolate_peer_outputs_without_losing_conversation_context():
    bridge = main.SharedContextBridge(
        "CONVERSATION_CONTEXT_SENTINEL",
        request_id=REQUEST_ID,
        round_no=1,
    )
    cloudflare = type("Seat", (), {
        "key": "cloudflare_workers_ai",
        "name": "Cloudflare Workers AI",
        "room_slot": 9,
    })()
    gemini = type("Seat", (), {
        "key": "gemini",
        "name": "Gemini",
        "room_slot": 2,
    })()
    bridge.append_agent_output(cloudflare, {
        "seat": "cloudflare_workers_ai",
        "name": "Cloudflare Workers AI",
        "status": "SUCCESS",
        "model": "@cf/zai-org/glm-4.7-flash",
        "executed_model": "@cf/zai-org/glm-4.7-flash",
        "content": "PEER_PROVIDER_OUTPUT_SENTINEL",
    })

    shared = bridge.prompt_snapshot(gemini)
    isolated = bridge.prompt_snapshot(gemini, include_provider_outputs=False)
    assert "PEER_PROVIDER_OUTPUT_SENTINEL" in shared
    assert "PEER_PROVIDER_OUTPUT_SENTINEL" not in isolated
    assert "CONVERSATION_CONTEXT_SENTINEL" in isolated


def test_chairman_orchestrator_uses_single_round_and_shared_prior_results():
    source = Path(main.__file__).read_text(encoding="utf-8")
    start = source.index("def _run_council(")
    end = source.index("def _run_hotfix141_abc_harness", start)
    orchestrator = source[start:end]
    assert "collaboration_enabled = False" in orchestrator
    assert "total_rounds = _single_pass_round_count(rounds)" in orchestrator
    assert orchestrator.count("independent_provider_context=False") == 3
    assert "require_independent_context=True" not in source
    checkbox = source[source.index('key=f"council_chairman_enabled_v4_{selection_nonce}"') - 300:
                      source.index('key=f"council_chairman_enabled_v4_{selection_nonce}"') + 500]
    assert "value=False" in checkbox
    assert "participant_prompt, chairman_prompt = split_council_prompt(user_prompt)" in orchestrator
    assert "_run_round(\n                        participant_prompt, chat" in orchestrator
    assert "_run_council_chairman(\n                    user_prompt," in orchestrator
    assert 'record["chairman_only_directive_present"] = bool(chairman_directive_present)' in orchestrator
    assert 'record["council_peer_review_requested"] = False' in orchestrator


def test_chairman_engine_can_be_a_distinct_provider_not_selected_as_participant(monkeypatch):
    groq = type("Seat", (), {
        "key": "groq_cloud",
        "name": "Groq Cloud",
        "room_slot": 8,
        "kind": "chat_completions",
    })()
    calls = []
    monkeypatch.setattr(main, "get_seats", lambda: [groq])
    monkeypatch.setattr(main, "provider_zero_cost_policy_block_reason", lambda current: "")
    monkeypatch.setattr(main, "get_model_candidates_for_dispatch", lambda current: ("openai/gpt-oss-20b",))
    monkeypatch.setattr(main, "_provider_identity_matches", lambda *args: True)

    def fake_call_seat(*args, **kwargs):
        calls.append((args, kwargs))
        return {
            "status": "SUCCESS",
            "classification": "SUCCESS",
            "content": _chairman_json(),
            "provider_finish_reason": "stop",
            "provider_output_mode": "GROQ_JSON_SCHEMA",
            "model": "openai/gpt-oss-20b",
            "executed_model": "openai/gpt-oss-20b",
            "provider_reported_model": "openai/gpt-oss-20b",
            "attempted_models": ["openai/gpt-oss-20b"],
            "latency": 0.2,
        }

    monkeypatch.setattr(main, "call_seat", fake_call_seat)
    participant_keys = ("gemini", "cloudflare_workers_ai")
    participant_results = [
        _source("gemini", "Gemini", "إجابة Gemini."),
        _source("cloudflare_workers_ai", "Cloudflare", "إجابة Cloudflare."),
    ]
    result = main._run_council_chairman(
        "اجمع إجابات المجلس.",
        participant_results,
        REQUEST_ID,
        1,
        participant_keys,
        "groq_cloud",
        {"groq_cloud": "test-credential"},
        {"groq_cloud": ("openai/gpt-oss-20b",)},
        None,
    )

    assert result["status"] == "READY"
    assert result["seat_key"] == "groq_cloud"
    assert result["source_count"] == 2
    for field in (
        "prompt_build_ms", "schema_build_ms",
        "provider_dispatch_wall_ms", "local_validation_ms",
    ):
        assert isinstance(result[field], int)
        assert result[field] >= 0
    assert result["prompt_chars"] > 0
    assert result["schema_chars"] > 0
    assert result["source_chars_total"] > 0
    assert len(calls) == 1
    assert calls[0][0][0] is groq


def test_chairman_ui_uses_dynamic_engine_pool_and_allows_participant_overlap():
    source = Path(main.__file__).read_text(encoding="utf-8")
    assert "chairman_candidate_pool = _chairman_candidate_pool(eligible_provider_seats)" in source
    start = source.index("            chairman_candidates = (")
    end = source.index("            enable_council_chairman = bool", start)
    candidate_block = source[start:end]
    assert "_chairman_candidates_for_request(chairman_candidate_pool)" in candidate_block
    assert "def _chairman_candidates_excluding_participants" not in source
    assert "اختر محرك رئيس المجلس (اختياري)" in source
    assert "يمكن اختيار المحرك نفسه للمشاركة والرئاسة" in source





def test_chairman_allows_one_separate_call_on_a_provider_also_selected_as_participant(monkeypatch):
    groq = type("Seat", (), {
        "key": "groq_cloud",
        "name": "Groq Cloud",
        "room_slot": 8,
        "kind": "chat_completions",
    })()
    calls = []
    monkeypatch.setattr(main, "get_seats", lambda: [groq])
    monkeypatch.setattr(main, "provider_zero_cost_policy_block_reason", lambda current: "")
    monkeypatch.setattr(
        main, "get_model_candidates_for_dispatch",
        lambda current: ("openai/gpt-oss-120b", "openai/gpt-oss-20b"),
    )
    monkeypatch.setattr(main, "_provider_identity_matches", lambda *args: True)

    def fake_call_seat(*args, **kwargs):
        calls.append((args, kwargs))
        return {
            "status": "SUCCESS",
            "classification": "SUCCESS",
            "content": _chairman_json(),
            "provider_finish_reason": "stop",
            "provider_output_mode": "GROQ_JSON_SCHEMA",
            "model": "openai/gpt-oss-120b",
            "executed_model": "openai/gpt-oss-120b",
            "provider_reported_model": "openai/gpt-oss-120b",
            "attempted_models": ["openai/gpt-oss-120b"],
            "latency": 0.25,
        }

    monkeypatch.setattr(main, "call_seat", fake_call_seat)
    participants = [
        _source("groq_cloud", "Groq Cloud", "إجابة المشارك."),
        _source("gemini", "Gemini", "إجابة ثانية."),
    ]
    result = main._run_council_chairman(
        "اجمع إجابات المجلس.",
        participants,
        REQUEST_ID,
        1,
        ("groq_cloud", "gemini"),
        "groq_cloud",
        {"groq_cloud": "test-credential"},
        {"groq_cloud": ("openai/gpt-oss-120b", "openai/gpt-oss-20b")},
        None,
    )

    assert result["status"] == "READY"
    assert result["seat_key"] == "groq_cloud"
    assert result["invocation_count"] == 1
    assert len(calls) == 1
    assert calls[0][0][0] is groq
    assert calls[0][1]["response_format"]["type"] == "json_schema"





def test_chairman_ignores_unexecuted_same_request_placeholder_for_reserved_engine(monkeypatch):
    groq = type("Seat", (), {
        "key": "groq_cloud",
        "name": "Groq Cloud",
        "room_slot": 8,
        "kind": "chat_completions",
    })()
    calls = []
    monkeypatch.setattr(main, "get_seats", lambda: [groq])
    monkeypatch.setattr(main, "provider_zero_cost_policy_block_reason", lambda current: "")
    monkeypatch.setattr(
        main, "get_model_candidates_for_dispatch",
        lambda current: ("openai/gpt-oss-120b", "openai/gpt-oss-20b"),
    )
    monkeypatch.setattr(main, "_provider_identity_matches", lambda *args: True)

    def fake_call_seat(*args, **kwargs):
        calls.append((args, kwargs))
        return {
            "status": "SUCCESS",
            "classification": "SUCCESS",
            "content": _chairman_json(),
            "provider_finish_reason": "stop",
            "provider_output_mode": "GROQ_JSON_SCHEMA",
            "model": "openai/gpt-oss-120b",
            "executed_model": "openai/gpt-oss-120b",
            "provider_reported_model": "openai/gpt-oss-120b",
            "attempted_models": ["openai/gpt-oss-120b"],
            "latency": 0.25,
        }

    monkeypatch.setattr(main, "call_seat", fake_call_seat)
    gemini = _source("gemini", "Gemini", "إجابة Gemini فعلية.")
    gemini["runtime_execution_events"] = [
        {"execution_started": True, "model": "gemini-3.6-flash", "attempt": 1}
    ]
    cloudflare = _source("cloudflare_workers_ai", "Cloudflare", "إجابة Cloudflare فعلية.")
    cloudflare["runtime_execution_events"] = [
        {"execution_started": True, "model": "@cf/zai-org/glm-4.7-flash", "attempt": 1}
    ]
    groq_placeholder = {
        "request_id": REQUEST_ID,
        "round": 1,
        "seat": "groq_cloud",
        "seat_key": "groq_cloud",
        "provider_key": "groq_cloud",
        "name": "Groq Cloud",
        "status": "NOT_EXECUTED",
        "classification": "NOT_EXECUTED",
        "dispatch_accepted": False,
        "execution_started": False,
        "runtime_execution_events": [],
        "attempted_models": [],
        "attempt_telemetry": [],
        "content": "",
    }

    result = main._run_council_chairman(
        "اجمع إجابات المجلس.",
        [gemini, cloudflare, groq_placeholder],
        REQUEST_ID,
        1,
        None,
        "groq_cloud",
        {"groq_cloud": "test-credential"},
        {"groq_cloud": ("openai/gpt-oss-120b", "openai/gpt-oss-20b")},
        None,
    )

    assert len(calls) == 1
    assert result["status"] == "READY"
    assert result["seat_key"] == "groq_cloud"
    assert result["invocation_count"] == 1
    assert result["generation_termination_status"] == "COMPLETED"


def test_runtime_execution_evidence_excludes_placeholders_and_keeps_failed_started_calls():
    placeholder = {
        "status": "NOT_EXECUTED",
        "dispatch_accepted": False,
        "execution_started": False,
        "attempted_models": [],
        "runtime_execution_events": [],
        "attempt_telemetry": [],
    }
    failed_but_dispatched = {
        "status": "TRANSIENT_PROVIDER_ERROR",
        "runtime_execution_events": [
            {"execution_started": True, "model": "approved-model", "attempt": 1}
        ],
    }
    legacy_dispatched = {
        "status": "FAILED",
        "attempted_models": ["approved-model"],
        "attempt_telemetry": [{"model": "approved-model", "attempt": 1}],
    }

    assert main._runtime_execution_events_for_result(placeholder) == []
    assert main._runtime_execution_events_for_result(failed_but_dispatched)
    assert main._runtime_execution_events_for_result(legacy_dispatched)


def test_chairman_candidate_choices_include_all_eligible_engines_regardless_of_participants(monkeypatch):
    seats = [
        type("Seat", (), {"key": "gemini"})(),
        type("Seat", (), {"key": "groq_cloud"})(),
        type("Seat", (), {"key": "cloudflare_workers_ai"})(),
    ]
    monkeypatch.setattr(
        main, "_chairman_engine_model_candidates",
        lambda seat: ("approved-model",) if seat.key in {"gemini", "groq_cloud"} else (),
    )

    candidates = main._chairman_candidate_pool(seats)
    assert [seat.key for seat in candidates] == ["gemini", "groq_cloud"]
    assert main._chairman_candidates_for_request(candidates) == candidates


def test_chairman_failure_guidance_explains_provider_overlap_without_retry():
    guidance = main._chairman_failure_recovery_guidance({
        "seat_key": "groq_cloud",
        "classification": "CHAIRMAN_PROVIDER_OVERLAPS_PARTICIPANT",
    })
    assert "تصنيف تاريخي من إصدار سابق" in guidance
    assert "يسمح الإصدار الحالي باستخدام المحرك نفسه" in guidance


def test_chairman_cloudflare_seat_is_blocked_from_claiming_strict_schema(monkeypatch):
    cloudflare = type("Seat", (), {
        "key": "cloudflare_workers_ai", "name": "Cloudflare", "room_slot": 9,
        "kind": "cloudflare_workers_ai",
    })()
    calls = []
    monkeypatch.setattr(main, "get_seats", lambda: [cloudflare])
    monkeypatch.setattr(main, "call_seat", lambda *args, **kwargs: calls.append((args, kwargs)))
    result = main._run_council_chairman(
        "حلل النتائج.",
        [_source("cloudflare_workers_ai", "Cloudflare", "الأولى."), _source("groq_cloud", "Groq", "الثانية.")],
        REQUEST_ID, 1, ("cloudflare_workers_ai", "groq_cloud"), "cloudflare_workers_ai",
        {"cloudflare_workers_ai": "test-credential"},
        {"cloudflare_workers_ai": ("@cf/zai-org/glm-4.7-flash",)}, None,
    )
    assert result["status"] == "BLOCKED_STRUCTURED_OUTPUT_MODEL_NOT_SUPPORTED"
    assert result["invocation_count"] == 0
    assert calls == []


def test_groq_official_adapter_sends_strict_json_schema_and_captures_finish_reason(monkeypatch):
    captured = {}

    def fake_post(endpoint, headers, payload, timeout, deadline, retries=None):
        captured.update({"endpoint": endpoint, "payload": payload, "retries": retries})
        return {
            "model": "openai/gpt-oss-20b",
            "choices": [{
                "message": {"content": _chairman_json()},
                "finish_reason": "stop",
            }],
            "usage": {"prompt_tokens": 123, "completion_tokens": 456, "total_tokens": 579},
        }

    monkeypatch.setattr(providers, "_post", fake_post)
    response = providers.call_official(
        providers.GROQ_CLOUD_SEAT,
        "Produce the council synthesis.",
        "openai/gpt-oss-20b",
        "test-credential",
        response_format=CHAIRMAN_RESPONSE_FORMAT,
        max_output_tokens=4096,
        reasoning_effort="high",
    )
    assert captured["endpoint"] == providers.GROQ_CLOUD_ENDPOINT
    assert captured["payload"]["response_format"] == CHAIRMAN_RESPONSE_FORMAT
    assert captured["payload"]["reasoning_format"] == "hidden"
    assert captured["payload"]["max_completion_tokens"] == 4096
    assert captured["payload"]["reasoning_effort"] == "high"
    assert isinstance(captured["payload"]["messages"][0]["content"], str)
    assert "Produce the council synthesis." in captured["payload"]["messages"][0]["content"]
    assert captured["retries"] == 0
    assert response["provider_finish_reason"] == "stop"
    assert response["provider_usage_metadata"] == {
        "prompt_tokens": 123, "completion_tokens": 456, "total_tokens": 579
    }



def test_chairman_orchestration_uses_a_fresh_bounded_deadline_after_provider_results():
    source = Path(main.__file__).read_text(encoding="utf-8")
    start = source.index("def _run_council(")
    end = source.index("def _run_hotfix141_abc_harness", start)
    orchestrator = source[start:end]

    assert "chairman_deadline = time.monotonic() + _chairman_execution_timeout_seconds(chairman_seat_key)" in orchestrator
    chairman_call = orchestrator[orchestrator.index("_run_council_chairman("):]
    assert "chairman_deadline" in chairman_call
    assert main._chairman_execution_timeout_seconds("groq_cloud") == 60.0
    assert main._chairman_execution_timeout_seconds("gemini") == 420.0
    assert "request_timeout_seconds=chairman_timeout_seconds" in source
    assert "attempt_timeout_seconds=attempt_timeout_seconds" in source
    assert main.GEMINI_CHAIRMAN_ATTEMPT_TIMEOUT_SECONDS == 45.0



def test_call_seat_rejects_unbounded_chairman_timeout_before_provider_transport(monkeypatch):
    calls = []
    monkeypatch.setattr(providers, "get_model_candidates_for_dispatch", lambda seat: ("openai/gpt-oss-20b",))
    monkeypatch.setattr(providers, "groq_free_tier_is_confirmed", lambda api_key=None: True)
    monkeypatch.setattr(providers, "call_official", lambda *args, **kwargs: calls.append((args, kwargs)))

    result = providers.call_seat(
        providers.GROQ_CLOUD_SEAT,
        "chairman prompt",
        "",
        1,
        False,
        "test-credential",
        model_candidates=("openai/gpt-oss-20b",),
        request_id=REQUEST_ID,
        request_timeout_seconds=900.1,
    )

    assert result["status"] == "FAILED"
    assert calls == []



def test_chairman_empty_key_findings_is_valid_when_no_finding_is_established():
    data = json.loads(_chairman_json())
    data["key_findings"] = []
    data["consensus_points"] = []
    data["disagreements"] = []
    data["recommendations"] = []
    data["next_steps"] = []
    manifest = [
        {"source_id": "source-1", "provider": "A", "seat_key": "a", "model": "m", "round": 1, "response_sha256": "a" * 64},
        {"source_id": "source-2", "provider": "B", "seat_key": "b", "model": "m", "round": 1, "response_sha256": "b" * 64},
    ]
    validation_texts = {
        "source-1": "عبارة اختبارية ثابتة للتحقق من إسناد الاقتباس.",
        "source-2": "عبارة اختبارية ثابتة للتحقق من إسناد الاقتباس.",
    }
    parsed = parse_council_chairman_output(json.dumps(data, ensure_ascii=False), manifest, validation_texts)
    assert parsed["status"] == "READY"
    assert parsed["key_findings"] == []
    assert parsed["consensus_points"] == []


def test_call_seat_propagates_chairman_schema_through_the_official_adapter(monkeypatch):
    captured = {}

    def fake_official(*args, **kwargs):
        captured["args"] = args
        captured["kwargs"] = kwargs
        return {
            "text": "structured JSON response",
            "provider_reported_model": "openai/gpt-oss-20b",
            "provider_finish_reason": "stop",
            "provider_usage_metadata": {"prompt_tokens": 10, "completion_tokens": 20, "total_tokens": 30},
        }

    monkeypatch.setattr(providers, "get_model_candidates_for_dispatch", lambda seat: ("openai/gpt-oss-20b",))
    monkeypatch.setattr(providers, "groq_free_tier_is_confirmed", lambda api_key=None: True)
    monkeypatch.setattr(providers, "call_official", fake_official)
    result = providers.call_seat(
        providers.GROQ_CLOUD_SEAT,
        "chairman prompt",
        "",
        1,
        False,
        "test-credential",
        model_candidates=("openai/gpt-oss-20b",),
        request_id=REQUEST_ID,
        response_format=CHAIRMAN_RESPONSE_FORMAT,
        max_output_tokens=4096,
        reasoning_effort="high",
        request_timeout_seconds=45.0,
    )
    assert 44.0 < captured["args"][4] <= 45.0
    assert captured["kwargs"]["response_format"] == CHAIRMAN_RESPONSE_FORMAT
    assert captured["kwargs"]["max_output_tokens"] == 4096
    assert captured["kwargs"]["reasoning_effort"] == "high"
    assert result["status"] == "SUCCESS"
    assert result["provider_finish_reason"] == "stop"
    assert result["provider_output_mode"] == "GROQ_JSON_SCHEMA"
    assert result["provider_usage_metadata"]["completion_tokens"] == 20



def test_groq_participant_length_finish_reason_is_preserved_as_partial(monkeypatch):
    response_text = "Groq participant output stopped at the completion-token limit."

    def fake_official(*args, **kwargs):
        return {
            "text": response_text,
            "provider_reported_model": "openai/gpt-oss-120b",
            "provider_finish_reason": "LENGTH",
        }

    monkeypatch.setattr(
        providers, "get_model_candidates_for_dispatch",
        lambda seat: ("openai/gpt-oss-120b",),
    )
    monkeypatch.setattr(providers, "groq_free_tier_is_confirmed", lambda api_key=None: True)
    monkeypatch.setattr(providers, "call_official", fake_official)

    result = providers.call_seat(
        providers.GROQ_CLOUD_SEAT,
        "Analyze the four coastal-erosion themes.",
        "",
        1,
        False,
        "test-credential",
        model_candidates=("openai/gpt-oss-120b",),
        request_id=REQUEST_ID,
    )

    assert result["status"] == "PARTIAL"
    assert result["classification"] == "PARTIAL_OUTPUT"
    assert result["execution_status"] == "PARTIAL"
    assert result["generation_termination_status"] == "TRUNCATED"
    assert result["content"] == response_text
    assert str(result["provider_finish_reason"]).lower() == "length"
    assert result["attempted_models"] == ["openai/gpt-oss-120b"]


def test_chairman_failure_renderer_displays_only_safe_groq_support_metadata(monkeypatch):
    class ContainerContext:
        def __enter__(self):
            return self
        def __exit__(self, exc_type, exc, traceback):
            return False

    rendered = []
    monkeypatch.setattr(main.st, "container", lambda **kwargs: ContainerContext())
    monkeypatch.setattr(main.st, "subheader", lambda value: rendered.append(str(value)))
    monkeypatch.setattr(main.st, "caption", lambda value: rendered.append(str(value)))
    monkeypatch.setattr(main.st, "warning", lambda value: rendered.append(str(value)))
    monkeypatch.setattr(main.st, "markdown", lambda value: rendered.append(str(value)))

    chat = {
        "request_records": [{
            "request_id": REQUEST_ID,
            "synthesis": {
                "chairman": {
                    "status": "FAILED",
                    "provider": "Groq Cloud",
                    "model": "openai/gpt-oss-20b",
                    "classification": "INVALID_REQUEST",
                    "provider_attempt_diagnostics": [{
                        "attempt": 1,
                        "model": "openai/gpt-oss-20b",
                        "classification": "INVALID_REQUEST",
                        "http_status_code": 400,
                        "transport_attempt_status": "HTTP_ERROR",
                        "execution_time_seconds": 1.75,
                        "failure_code": "invalid_request",
                        "provider_error_type": "invalid_request_error",
                        "provider_error_code": "json_validate_failed",
                        "provider_error_param": "response_format",
                        "provider_error_request_id": "req_20261218_abcdef12",
                        "provider_error_failed_generation_present": "true",
                        "provider_error_failed_generation_chars": "640",
                        "provider_error_failed_generation_sha256": "a" * 64,
                    }],
                }
            }
        }]
    }
    main._render_latest_council_chairman(chat)
    display = "\n".join(rendered)
    for value in (
        "json_validate_failed",
        "req_20261218_abcdef12",
        "provider_error_failed_generation_present=true",
        "provider_error_failed_generation_chars=640",
        "provider_error_failed_generation_sha256=" + "a" * 64,
    ):
        assert value in display
    assert "failed_generation" in display


def test_chairman_parser_emits_safe_field_level_diagnostics_without_weakening_ready_gate():
    bundle = build_council_chairman_prompt(
        "قارن الإجابتين.",
        [_source("gemini", "Gemini", "إجابة أولى."), _source("cloudflare_workers_ai", "Cloudflare", "إجابة ثانية.")],
        request_id=REQUEST_ID,
    )
    data = json.loads(_chairman_json())
    data["key_findings"][0]["evidence_quotes"][0]["source_id"] = "source-99"
    data["comparison_matrix"][0]["participants"][1]["evidence_quotes"] = []
    data["comparison_matrix"][0]["participants"][0]["evidence_quotes"] = ["نص مختلق لا يوجد في المصدر إطلاقًا."]
    parsed = parse_council_chairman_output(json.dumps(data, ensure_ascii=False), bundle["source_manifest"], bundle["source_validation_texts"])
    assert parsed["status"] == "PARTIAL"
    assert parsed["comparison_matrix"] == []
    diagnostics = parsed["validation_diagnostics"]
    assert any(row["field"] == "key_findings" and row["code"] == "SOURCE_ID_UNKNOWN" for row in diagnostics)
    assert any(row["field"] == "key_findings" and row["code"] == "QUOTE_SOURCE_PARITY_MISMATCH" for row in diagnostics)
    assert any(row["field"] == "comparison_matrix" and row["code"] == "QUOTE_REQUIRED_FOR_ADDRESSED" for row in diagnostics)
    assert any(row["field"] == "comparison_matrix" and row["code"] == "QUOTE_NOT_VERBATIM" for row in diagnostics)
    serialized = json.dumps(parsed, ensure_ascii=False)
    assert "نص مختلق لا يوجد في المصدر" not in serialized


def test_chairman_parser_diagnostics_identify_missing_validation_source_and_short_quote():
    manifest = [
        {"source_id": "source-1", "provider": "A", "seat_key": "a", "model": "m", "round": 1},
        {"source_id": "source-2", "provider": "B", "seat_key": "b", "model": "m", "round": 1},
    ]
    data = json.loads(_chairman_json())
    data["key_findings"][0]["evidence_quotes"][0]["excerpt"] = "قصير"
    data["key_findings"][1]["evidence_quotes"][1]["excerpt"] = "قصير"
    parsed = parse_council_chairman_output(json.dumps(data, ensure_ascii=False), manifest, {"source-1": "", "source-2": "نص مصدر كافٍ للتحقق من الاقتباس."})
    codes = {(row["field"], row["code"]) for row in parsed["validation_diagnostics"]}
    assert ("key_findings", "SOURCE_TEXT_UNAVAILABLE") in codes
    assert ("key_findings", "QUOTE_TOO_SHORT") in codes


def test_chairman_valid_output_has_no_field_level_validation_diagnostics():
    bundle = build_council_chairman_prompt(
        "قارن الإجابتين.",
        [_source("gemini", "Gemini", "إجابة أولى."), _source("cloudflare_workers_ai", "Cloudflare", "إجابة ثانية.")],
        request_id=REQUEST_ID,
    )
    parsed = parse_council_chairman_output(_chairman_json(), bundle["source_manifest"], bundle["source_validation_texts"])
    assert parsed["status"] == "READY"
    assert parsed["validation_diagnostics"] == []


def test_chairman_aspect_mismatch_downgrades_only_cells_without_failing_ready_gate():
    bundle = build_council_chairman_prompt(
        "قارن الإجابتين.",
        [
            _source("gemini", "Gemini", "إجابة أولى."),
            _source("cloudflare_workers_ai", "Cloudflare", "إجابة ثانية."),
        ],
        request_id=REQUEST_ID,
    )
    data = json.loads(_chairman_json())
    data["comparison_matrix"][0]["aspect"] = "قياس زمن واجهة التطبيق"
    parsed = parse_council_chairman_output(
        json.dumps(data, ensure_ascii=False),
        bundle["source_manifest"],
        bundle["source_validation_texts"],
    )

    assert parsed["status"] == "READY"
    assert parsed["field_validation"]["comparison_matrix"] is True
    assert parsed["comparison_entries_downgraded"] == 2
    assert parsed["comparison_rows_rejected"] == 0
    row = parsed["comparison_matrix"][0]
    assert row["classification"] == "NOT_COMPARABLE"
    assert row["participant_coverage_complete"] is True
    assert {item["coverage"] for item in row["participants"]} == {"UNCLEAR"}
    assert {item["accuracy_assessment"] for item in row["participants"]} == {"UNVERIFIED"}
    assert all(item["evidence_quotes"] == [] for item in row["participants"])
    assert all("لا يتوفر اقتباس حرفي ملائم" in item["note"] for item in row["participants"])
    assert parsed["comparison_rows_locally_verified"] is False
    assert any(
        item["field"] == "comparison_matrix"
        and item["code"] == "QUOTE_NOT_RELEVANT_TO_ASPECT"
        for item in parsed["validation_diagnostics"]
    )


def test_chairman_not_addressed_source_mention_is_downgraded_not_called_absent():
    bundle = build_council_chairman_prompt(
        "قارن الإجابتين.",
        [
            _source("gemini", "Gemini", "قياس زمن واجهة التطبيق موضح هنا."),
            _source("cloudflare_workers_ai", "Cloudflare", "إجابة ثانية."),
        ],
        request_id=REQUEST_ID,
    )
    data = json.loads(_chairman_json())
    data["comparison_matrix"][0]["aspect"] = "قياس زمن واجهة التطبيق"
    first = data["comparison_matrix"][0]["participants"][0]
    first["coverage"] = "NOT_ADDRESSED"
    first["accuracy_assessment"] = "UNVERIFIED"
    first["evidence_quotes"] = []
    parsed = parse_council_chairman_output(
        json.dumps(data, ensure_ascii=False),
        bundle["source_manifest"],
        bundle["source_validation_texts"],
    )
    first_cell = parsed["comparison_matrix"][0]["participants"][0]
    assert first_cell["coverage"] == "UNCLEAR"
    assert first_cell["accuracy_assessment"] == "UNVERIFIED"
    assert first_cell["evidence_quotes"] == []
    assert parsed["comparison_matrix"][0]["classification"] == "NOT_COMPARABLE"
    assert parsed["status"] == "READY"


def test_chairman_prompt_classifies_material_self_planning_as_source_quality_issue():
    bundle = build_council_chairman_prompt(
        "أجب مباشرة عن الفرق بين زمن الواجهة وزمن تنفيذ المجلس.",
        [
            _source("gemini", "Gemini", "الواجهة تقاس من المتصفح."),
            _source(
                "cloudflare_workers_ai",
                "Cloudflare",
                "Prepare Final Output.\nUser requested: explain the timing.\n"
                "Plan: I will now prepare the final answer.\n"
                "The UI is measured in the browser.",
            ),
        ],
        request_id=REQUEST_ID,
    )
    prompt = bundle["prompt"]
    assert "RESPONSE COHERENCE QUALITY ASSESSMENT" in prompt
    assert "PARTLY_INCOHERENT" in prompt
    assert "INCOHERENT means the response is predominantly such process text" in prompt
    assert "Prepare Final Output" in prompt
    assert "Never call a materially self-planning or instruction-leaking response COHERENT" in prompt
    assert "cite one exact quote from that same source" in prompt


def test_chairman_source_quality_guard_flags_multiple_self_planning_markers():
    sources = [
        _source("groq_cloud", "Groq Cloud", "إجابة موضوعية مباشرة عن السؤال."),
        _source(
            "cloudflare_workers_ai",
            "Cloudflare",
            "Prepare Final Output for the response.\n"
            "User requested: explain the timing.\n"
            "Plan: I will now prepare the final answer.\n"
            "Proceeding with the final output.\n"
            "زمن الواجهة يرتبط بالمتصفح.",
        ),
    ]
    bundle = build_council_chairman_prompt(
        "اشرح الفرق بين زمن فتح الواجهة وزمن تنفيذ المجلس.",
        sources,
        request_id=REQUEST_ID,
    )
    data = json.loads(_chairman_json())
    data["source_quality"][1] = {
        "source_id": "source-2",
        "assessment": "COHERENT",
        "rationale": "استجابة منظمة ومفهومة.",
        "evidence_quotes": [],
    }
    parsed = parse_council_chairman_output(
        json.dumps(data, ensure_ascii=False),
        bundle["source_manifest"],
        bundle["source_validation_texts"],
    )
    quality = next(row for row in parsed["source_quality"] if row["source_id"] == "source-2")
    assert parsed["status"] == "READY"
    assert quality["assessment"] == "PARTLY_INCOHERENT"
    assert quality["evidence_quotes"] == ["Prepare Final Output for the response."]
    assert "عدة علامات صريحة" in quality["rationale"]
    assert quality["evidence_quotes"][0] in bundle["source_validation_texts"]["source-2"]


def test_chairman_local_quality_gate_overrides_false_coherent_for_multiple_self_planning_markers():
    leaked_source = (
        "Prepare Final Output.\n"
        "User requested: explain the timing.\n"
        "Plan: I will now prepare the final answer.\n"
        "Proceeding.\n"
        "The UI is measured in the browser."
    )
    bundle = build_council_chairman_prompt(
        "أجب مباشرة عن الفرق بين زمن الواجهة وزمن تنفيذ المجلس.",
        [
            _source("gemini", "Gemini", "الواجهة تقاس من المتصفح."),
            _source("cloudflare_workers_ai", "Cloudflare", leaked_source),
        ],
        request_id=REQUEST_ID,
    )
    parsed = parse_council_chairman_output(
        _chairman_json(),
        bundle["source_manifest"],
        bundle["source_validation_texts"],
    )
    cloudflare = next(item for item in parsed["source_quality"] if item["source_id"] == "source-2")
    assert parsed["status"] == "READY"
    assert parsed["field_validation"]["source_quality"] is True
    assert cloudflare["assessment"] == "PARTLY_INCOHERENT"
    assert cloudflare["evidence_quotes"] == ["Prepare Final Output."]
    assert "فحص محلي" in cloudflare["rationale"] or "كشف الفحص المحلي" in cloudflare["rationale"]
    assert parsed["source_quality_local_flags"] == [
        {
            "source_id": "source-2",
            "marker_count": 4,
            "assessment": "PARTLY_INCOHERENT",
        }
    ]


def test_chairman_local_quality_gate_does_not_flag_a_single_literal_marker():
    bundle = build_council_chairman_prompt(
        "حلل النص.",
        [
            _source("gemini", "Gemini", "إجابة موضوعية."),
            _source("cloudflare_workers_ai", "Cloudflare", "Prepare Final Output."),
        ],
        request_id=REQUEST_ID,
    )
    parsed = parse_council_chairman_output(
        _chairman_json(),
        bundle["source_manifest"],
        bundle["source_validation_texts"],
    )
    cloudflare = next(item for item in parsed["source_quality"] if item["source_id"] == "source-2")
    assert cloudflare["assessment"] == "COHERENT"
    assert cloudflare["evidence_quotes"] == []
    assert parsed["source_quality_local_flags"] == []


def test_chairman_timing_prompt_never_invents_client_or_server_log_markers():
    bundle = build_council_chairman_prompt(
        "اشرح الفرق بين زمن فتح واجهة التطبيق وزمن تنفيذ رئيس المجلس وكيف نقيس كل زمن من سجلات التطبيق دون افتراض أرقام.",
        [
            _source("gemini", "Gemini", "زمن الواجهة يقاس من المتصفح."),
            _source("cloudflare_workers_ai", "Cloudflare", "زمن التنفيذ يقاس من الخادم."),
        ],
        request_id=REQUEST_ID,
    )
    prompt = bundle["prompt"]
    assert "PerformanceNavigationTiming" in prompt
    assert "PerformancePaintTiming" in prompt
    assert "Do not invent event names" in prompt
    assert "Do not assume Chairman execution is always longer than UI load" in prompt
    assert "TS_UI_Ready" in prompt


def test_chairman_partial_renderer_shows_only_allowlisted_field_diagnostic_metadata(monkeypatch):
    class ContainerContext:
        def __enter__(self):
            return self
        def __exit__(self, exc_type, exc, traceback):
            return False
    rendered = []
    monkeypatch.setattr(main.st, "container", lambda **kwargs: ContainerContext())
    monkeypatch.setattr(main.st, "expander", lambda *args, **kwargs: ContainerContext())
    monkeypatch.setattr(main.st, "subheader", lambda value: rendered.append(str(value)))
    monkeypatch.setattr(main.st, "caption", lambda value: rendered.append(str(value)))
    monkeypatch.setattr(main.st, "markdown", lambda value: rendered.append(str(value)))
    monkeypatch.setattr(main.st, "warning", lambda value: rendered.append(str(value)))
    chat = {"request_records": [{
        "request_id": REQUEST_ID,
        "synthesis": {"chairman": {
            "status": "PARTIAL", "provider": "Groq Cloud", "model": "openai/gpt-oss-20b",
            "executive_summary": "هذه مسودة غير معتمدة للاختبار.",
            "assumptions_and_method": "منهج أولي غير موثق.",
            "key_findings": [{"finding": "يجب حجب هذه النتيجة غير المتحققة."}],
            "comparison_matrix": [{"aspect": "اختبار", "classification": "AGREEMENT", "participants": []}],
            "field_validation": {"key_findings": False, "comparison_matrix": False, "source_quality": False, "consensus_points": False, "disagreements": False},
            "source_manifest": [{"source_id": "source-1", "provider": "Gemini"}],
            "validation_diagnostics": [
                {"field": "key_findings", "code": "QUOTE_NOT_VERBATIM", "item_index": 0, "source_slot": 0, "source_id": "source-1"},
                {"field": "comparison_matrix", "code": "QUOTE_NOT_RELEVANT_TO_ASPECT", "item_index": 1, "source_slot": 1, "source_id": "source-1"},
                {"field": "comparison_matrix", "code": "NOT_ADDRESSED_BUT_ASPECT_PRESENT", "item_index": 2, "source_slot": 1, "source_id": "source-1"},
                {"field": "secret", "code": "QUOTE_NOT_VERBATIM", "raw": "NEVER_RENDER_THIS"},
                {"field": "key_findings", "code": "UNTRUSTED_CODE", "raw": "NEVER_RENDER_THIS"},
            ],
            "limitations": ["Comparison rows must classify every participant and use exact, aspect-relevant source excerpts; NOT_ADDRESSED cannot be treated as agreement."],
        }},
    }]}
    main._render_latest_council_chairman(chat)
    display = "\n".join(rendered)
    assert "هذه مسودة غير معتمدة" in display
    assert "مسودة الخلاصة التنفيذية — غير معتمدة" in display
    assert "نص مولّد من Chairman للمعاينة فقط" in display
    assert "منهج أولي غير موثق." in display
    assert "يجب حجب هذه النتيجة غير المتحققة." not in display
    assert "تم حجب الخلاصة بالكامل" not in display
    assert "مصفوفة المقارنة لم تصنّف" in display
    assert "نقاط الاتفاق" not in display
    assert "الاقتباس لا يطابق نص المصدر حرفيًا" in display
    assert "لا يعرض نصوصًا أو اقتباسات من ردود المزوّدين" in display
    assert "Gemini" in display
    assert "source-1" not in display
    assert "NEVER_RENDER_THIS" not in display
    assert "UNTRUSTED_CODE" not in display




def test_chairman_partial_renderer_shows_independently_validated_comparison_only(monkeypatch):
    class ContainerContext:
        def __enter__(self):
            return self
        def __exit__(self, exc_type, exc, traceback):
            return False
    rendered = []
    monkeypatch.setattr(main.st, "container", lambda **kwargs: ContainerContext())
    monkeypatch.setattr(main.st, "expander", lambda *args, **kwargs: ContainerContext())
    monkeypatch.setattr(main.st, "subheader", lambda value: rendered.append(str(value)))
    monkeypatch.setattr(main.st, "caption", lambda value: rendered.append(str(value)))
    monkeypatch.setattr(main.st, "markdown", lambda value: rendered.append(str(value)))
    monkeypatch.setattr(main.st, "warning", lambda value: rendered.append(str(value)))
    chat = {"request_records": [{
        "request_id": REQUEST_ID,
        "synthesis": {"chairman": {
            "status": "PARTIAL", "provider": "Groq Cloud", "model": "openai/gpt-oss-20b",
            "executive_summary": "مسودة يجب تمييزها بوضوح.",
            "comparison_matrix": [{
                "aspect": "حساب الشاحنات",
                "classification": "DISAGREEMENT",
                "participants": [
                    {"source_id": "source-1", "coverage": "ADDRESSED", "note": "تناول المصدر المسألة.", "evidence_quotes": ["ثلاث شاحنات"]},
                    {"source_id": "source-2", "coverage": "ADDRESSED", "note": "تناول المصدر المسألة.", "evidence_quotes": ["أربع شاحنات"]},
                ],
            }],
            "key_findings": [{"finding": "هذه النتيجة غير المتحققة يجب ألا تظهر."}],
            "field_validation": {"key_findings": False, "comparison_matrix": True, "source_quality": False, "consensus_points": False, "disagreements": False},
            "validation_diagnostics": [{"field": "source_quality", "code": "SOURCE_QUALITY_ROW_MISSING", "source_id": "source-2"}],
            "limitations": [],
            "source_manifest": [],
        }},
    }]}
    main._render_latest_council_chairman(chat)
    display = "\n".join(rendered)
    assert "مسودة يجب تمييزها بوضوح." in display
    assert "مقارنات اجتازت فحص الاقتباس والإسناد" in display
    assert "حساب الشاحنات" in display
    assert "هذه النتيجة غير المتحققة يجب ألا تظهر." not in display
    assert "تم حجب مصفوفة المقارنة بالكامل" not in display




def test_chairman_partial_renderer_shows_only_parser_verified_rows_when_matrix_is_partial(monkeypatch):
    class ContainerContext:
        def __enter__(self):
            return self
        def __exit__(self, exc_type, exc, traceback):
            return False
    rendered = []
    monkeypatch.setattr(main.st, "container", lambda **kwargs: ContainerContext())
    monkeypatch.setattr(main.st, "expander", lambda *args, **kwargs: ContainerContext())
    monkeypatch.setattr(main.st, "subheader", lambda value: rendered.append(str(value)))
    monkeypatch.setattr(main.st, "caption", lambda value: rendered.append(str(value)))
    monkeypatch.setattr(main.st, "markdown", lambda value: rendered.append(str(value)))
    monkeypatch.setattr(main.st, "warning", lambda value: rendered.append(str(value)))
    chat = {"request_records": [{
        "request_id": REQUEST_ID,
        "synthesis": {"chairman": {
            "status": "PARTIAL", "provider": "Groq Cloud", "model": "openai/gpt-oss-20b",
            "executive_summary": "مسودة غير معتمدة.",
            "comparison_matrix": [{
                "aspect": "الحساب الصحيح الذي اجتاز التحقق",
                "classification": "DISAGREEMENT",
                "participants": [
                    {"source_id": "source-1", "coverage": "ADDRESSED", "accuracy_assessment": "INCORRECT", "language_compliance": "NON_COMPLIANT", "note": "نتيجة المصدر الأول.", "evidence_quotes": ["اقتباس المصدر الأول"]},
                    {"source_id": "source-2", "coverage": "ADDRESSED", "accuracy_assessment": "CORRECT", "language_compliance": "COMPLIANT", "note": "نتيجة المصدر الثاني.", "evidence_quotes": ["اقتباس المصدر الثاني"]},
                ],
            }],
            "field_validation": {"key_findings": False, "comparison_matrix": False, "source_quality": False, "consensus_points": False, "disagreements": False},
            "comparison_rows_locally_verified": True,
            "comparison_rows_rejected": 1,
            "validation_diagnostics": [
                {"field": "comparison_matrix", "code": "QUOTE_NOT_VERBATIM", "item_index": 1, "source_slot": 0, "source_id": "source-1"}
            ],
            "limitations": ["Comparison rows must classify every participant and use exact, aspect-relevant source excerpts; NOT_ADDRESSED cannot be treated as agreement."],
            "source_manifest": [
                {"source_id": "source-1", "provider": "Gemini"},
                {"source_id": "source-2", "provider": "Cloudflare Workers AI"},
            ],
        }},
    }]}

    main._render_latest_council_chairman(chat)
    display = "\n".join(rendered)

    assert "صفوف مقارنة اجتازت فحص الإسناد المحلي فقط" in display
    assert "الحساب الصحيح الذي اجتاز التحقق" in display
    assert "حُجب 1 صف/صفوف مقارنة" in display
    assert "يتعارض مع المعطيات (تقييم Chairman)" in display
    assert "غير مطابق للغة المطلوبة" in display
    assert "ليس تحققًا مستقلًا" in display
    assert "مصفوفة المقارنة بالكامل" not in display
    assert "صف مقارنة فاشل لا يجب أن يظهر" not in display


def test_chairman_partial_renderer_supports_legacy_records_without_field_validation(monkeypatch):
    class ContainerContext:
        def __enter__(self):
            return self
        def __exit__(self, exc_type, exc, traceback):
            return False
    rendered = []
    monkeypatch.setattr(main.st, "container", lambda **kwargs: ContainerContext())
    monkeypatch.setattr(main.st, "expander", lambda *args, **kwargs: ContainerContext())
    monkeypatch.setattr(main.st, "subheader", lambda value: rendered.append(str(value)))
    monkeypatch.setattr(main.st, "caption", lambda value: rendered.append(str(value)))
    monkeypatch.setattr(main.st, "markdown", lambda value: rendered.append(str(value)))
    monkeypatch.setattr(main.st, "warning", lambda value: rendered.append(str(value)))
    chat = {"request_records": [{
        "request_id": REQUEST_ID,
        "synthesis": {"chairman": {
            "status": "PARTIAL", "provider": "Groq Cloud", "model": "openai/gpt-oss-20b",
            "executive_summary": "مسودة محفوظة من طلب سابق.",
            "comparison_matrix": [{
                "aspect": "الحساب",
                "classification": "DISAGREEMENT",
                "participants": [
                    {"source_id": "source-1", "coverage": "ADDRESSED", "note": "موجود.", "evidence_quotes": ["النتيجة 1"]},
                    {"source_id": "source-2", "coverage": "ADDRESSED", "note": "موجود.", "evidence_quotes": ["النتيجة 2"]},
                ],
            }],
            "validation_diagnostics": [{"field": "source_quality", "code": "SOURCE_QUALITY_ROW_MISSING"}],
            "limitations": [],
            "source_manifest": [],
        }},
    }]}
    main._render_latest_council_chairman(chat)
    display = "\n".join(rendered)
    assert "مسودة محفوظة من طلب سابق." in display
    assert "الحساب" in display
    assert "هذه مسودة" in display or "غير معتمدة" in display



def test_chairman_parser_preserves_structured_accuracy_and_language_assessments():
    bundle = build_council_chairman_prompt(
        "الحالة الأولى بالعربية؛ case two in English.",
        [
            _source("gemini", "Gemini", "عبارة اختبارية ثابتة للتحقق من إسناد الاقتباس. الإجابة الصحيحة 2."),
            _source("cloudflare_workers_ai", "Cloudflare", "عبارة اختبارية ثابتة للتحقق من إسناد الاقتباس. The answer is 9."),
        ],
        request_id=REQUEST_ID,
    )
    data = json.loads(_chairman_flat_json())
    comparison = data["comparison_matrix"][0]
    comparison["aspect"] = "عبارة اختبارية ثابتة للتحقق من إسناد الاقتباس"
    comparison["source_1_accuracy_assessment"] = "CORRECT"
    comparison["source_1_language_compliance"] = "NON_COMPLIANT"
    comparison["source_1_note"] = "الإجابة متوافقة حسابيًا لكنها لم تستخدم العربية المطلوبة."
    comparison["source_2_accuracy_assessment"] = "INCORRECT"
    comparison["source_2_language_compliance"] = "NON_COMPLIANT"
    comparison["source_2_note"] = "The answer contradicts the supplied calculation and uses the wrong requested language."

    parsed = parse_council_chairman_output(
        json.dumps(data, ensure_ascii=False),
        bundle["source_manifest"],
        bundle["source_validation_texts"],
    )

    assert parsed["status"] == "READY"
    first, second = parsed["comparison_matrix"][0]["participants"]
    assert first["accuracy_assessment"] == "CORRECT"
    assert first["language_compliance"] == "NON_COMPLIANT"
    assert second["accuracy_assessment"] == "INCORRECT"
    assert second["language_compliance"] == "NON_COMPLIANT"


def test_chairman_parser_rejects_missing_or_unknown_comparison_assessment_statuses():
    bundle = build_council_chairman_prompt(
        "Compare the two source answers.",
        [
            _source("gemini", "Gemini", "عبارة اختبارية ثابتة للتحقق من إسناد الاقتباس."),
            _source("cloudflare_workers_ai", "Cloudflare", "عبارة اختبارية ثابتة للتحقق من إسناد الاقتباس."),
        ],
        request_id=REQUEST_ID,
    )
    for field, value in (
        ("source_1_accuracy_assessment", None),
        ("source_1_accuracy_assessment", "MAYBE_CORRECT"),
        ("source_1_language_compliance", "MOSTLY_ENGLISH"),
    ):
        data = json.loads(_chairman_flat_json())
        if value is None:
            data["comparison_matrix"][0].pop(field)
        else:
            data["comparison_matrix"][0][field] = value
        parsed = parse_council_chairman_output(
            json.dumps(data, ensure_ascii=False),
            bundle["source_manifest"],
            bundle["source_validation_texts"],
        )
        assert parsed["status"] == "PARTIAL"
        assert parsed["field_validation"]["comparison_matrix"] is False
        assert parsed["comparison_matrix"] == []


def test_chairman_quote_handles_resolve_to_exact_source_excerpts_before_v3_validation():
    bundle = build_council_chairman_prompt(
        "قارن الإجابتين.",
        [
            _source("gemini", "Gemini", "الإجابة الأولى تقدم تفاصيل مستقلة."),
            _source("cloudflare_workers_ai", "Cloudflare", "الإجابة الثانية تقدم تفاصيل مختلفة."),
        ],
        request_id=REQUEST_ID,
    )
    catalogs = {
        source_id: {
            item["quote_id"]: item["excerpt"]
            for item in _build_source_quote_catalog(source_id, source_text)
        }
        for source_id, source_text in bundle["source_validation_texts"].items()
    }
    assert catalogs["source-1"]
    assert catalogs["source-2"]

    data = json.loads(_chairman_flat_json())
    for finding in data["key_findings"]:
        finding["evidence_quotes"] = [
            next(iter(catalogs[source_id]))
            for source_id in finding["evidence_quote_source_ids"]
        ]
    comparison = data["comparison_matrix"][0]
    comparison["source_1_evidence_quote"] = next(
        handle for handle, excerpt in catalogs["source-1"].items()
        if "عبارة اختبارية ثابتة للتحقق من إسناد الاقتباس" in excerpt
    )
    comparison["source_2_evidence_quote"] = next(
        handle for handle, excerpt in catalogs["source-2"].items()
        if "عبارة اختبارية ثابتة للتحقق من إسناد الاقتباس" in excerpt
    )

    parsed = parse_council_chairman_output(
        json.dumps(data, ensure_ascii=False),
        bundle["source_manifest"],
        bundle["source_validation_texts"],
    )
    assert parsed["status"] == "READY"
    assert parsed["validation_diagnostics"] == []
    first_source_id = data["key_findings"][0]["evidence_quote_source_ids"][0]
    first_handle = data["key_findings"][0]["evidence_quotes"][0]
    assert parsed["key_findings"][0]["evidence_quotes"][0]["excerpt"] == catalogs[first_source_id][first_handle]
    assert parsed["comparison_matrix"][0]["participants"][0]["evidence_quotes"][0] == catalogs["source-1"][comparison["source_1_evidence_quote"]]
    assert parsed["comparison_matrix"][0]["participants"][1]["evidence_quotes"][0] == catalogs["source-2"][comparison["source_2_evidence_quote"]]


def test_chairman_rejects_verbatim_but_wrong_stage_or_unevaluated_comparison_evidence():
    source_text = (
        "Initial active-material mass: m_initial = 5,000 g = 5.0 kg.\n"
        "Added active-material mass: m_added = 6,000 g = 6.0 kg.\n"
        "Final active-material mass: m_final = 11,000 g = 11.0 kg.\n"
        "Final active-material concentration: C_final = 11.0 g/L."
    )
    bundle = build_council_chairman_prompt(
        "قارن نتائج ميزان الكتلة.",
        [
            _source("gemini", "Gemini", source_text),
            _source("cloudflare_workers_ai", "Cloudflare", source_text),
        ],
        request_id=REQUEST_ID,
    )
    catalogs = {
        source_id: _build_source_quote_catalog(source_id, text)
        for source_id, text in bundle["source_validation_texts"].items()
    }

    def handle(source_id, marker):
        return next(
            row["quote_id"] for row in catalogs[source_id]
            if marker in row["excerpt"]
        )

    data = json.loads(_chairman_flat_json())
    for finding in data["key_findings"]:
        finding["evidence_quotes"] = [
            handle(source_id, "عبارة اختبارية ثابتة")
            for source_id in finding["evidence_quote_source_ids"]
        ]
    comparison = data["comparison_matrix"][0]
    comparison["aspect"] = "Final active-material mass"
    comparison["source_1_evidence_quote"] = handle("source-1", "Final active-material mass:")
    # This is a genuine verbatim excerpt from Cloudflare, but it proves the
    # initial mass rather than the final mass shown in this row.
    comparison["source_2_evidence_quote"] = handle("source-2", "Initial active-material mass:")

    parsed = parse_council_chairman_output(
        json.dumps(data, ensure_ascii=False),
        bundle["source_manifest"],
        bundle["source_validation_texts"],
    )
    assert parsed["status"] == "READY"
    assert parsed["field_validation"]["comparison_matrix"] is True
    assert parsed["comparison_entries_downgraded"] == 1
    assert parsed["comparison_rows_rejected"] == 0
    row = parsed["comparison_matrix"][0]
    assert row["classification"] == "NOT_COMPARABLE"
    assert row["participants"][0]["coverage"] == "ADDRESSED"
    assert row["participants"][1]["coverage"] == "UNCLEAR"
    assert row["participants"][1]["accuracy_assessment"] == "UNVERIFIED"
    assert row["participants"][1]["evidence_quotes"] == []
    assert parsed["comparison_rows_locally_verified"] is False
    assert any(
        row.get("field") == "comparison_matrix"
        and row.get("code") == "QUOTE_NOT_RELEVANT_TO_ASPECT"
        and row.get("item_index") == 0
        and row.get("source_id") == "source-2"
        for row in parsed["validation_diagnostics"]
    )

    # Replacing only the mismatched excerpt with the same source's final-mass
    # evidence removes the downgrade; no quote/source gate is relaxed.
    comparison["source_2_evidence_quote"] = handle("source-2", "Final active-material mass:")
    accepted = parse_council_chairman_output(
        json.dumps(data, ensure_ascii=False),
        bundle["source_manifest"],
        bundle["source_validation_texts"],
    )
    assert accepted["status"] == "READY"
    assert accepted["validation_diagnostics"] == []


def test_chairman_rejects_heading_only_quote_for_quantitative_comparison():
    source_text = (
        "Initial active-material mass: m_initial = 5,000 g.\n"
        "Final active-material concentration ($C_final$)\n"
        "Final active-material concentration: C_final = 11.0 g/L."
    )
    bundle = build_council_chairman_prompt(
        "قارن التركيز النهائي.",
        [
            _source("gemini", "Gemini", source_text),
            _source("cloudflare_workers_ai", "Cloudflare", source_text),
        ],
        request_id=REQUEST_ID,
    )
    catalogs = {
        source_id: _build_source_quote_catalog(source_id, text)
        for source_id, text in bundle["source_validation_texts"].items()
    }

    def handle(source_id, marker):
        return next(
            row["quote_id"] for row in catalogs[source_id]
            if marker in row["excerpt"]
        )

    data = json.loads(_chairman_flat_json())
    for finding in data["key_findings"]:
        finding["evidence_quotes"] = [
            handle(source_id, "عبارة اختبارية ثابتة")
            for source_id in finding["evidence_quote_source_ids"]
        ]
    comparison = data["comparison_matrix"][0]
    comparison["aspect"] = "Final active-material concentration"
    comparison["source_1_evidence_quote"] = handle("source-1", "C_final = 11.0 g/L")
    comparison["source_2_evidence_quote"] = handle("source-2", "Final active-material concentration ($C_final$)")

    parsed = parse_council_chairman_output(
        json.dumps(data, ensure_ascii=False),
        bundle["source_manifest"],
        bundle["source_validation_texts"],
    )
    assert parsed["status"] == "READY"
    assert parsed["field_validation"]["comparison_matrix"] is True
    assert parsed["comparison_entries_downgraded"] == 1
    assert parsed["comparison_rows_rejected"] == 0
    row = parsed["comparison_matrix"][0]
    assert row["classification"] == "NOT_COMPARABLE"
    assert row["participants"][0]["coverage"] == "ADDRESSED"
    assert row["participants"][1]["coverage"] == "UNCLEAR"
    assert row["participants"][1]["accuracy_assessment"] == "UNVERIFIED"
    assert row["participants"][1]["evidence_quotes"] == []
    assert parsed["comparison_rows_locally_verified"] is False
    assert any(
        row.get("field") == "comparison_matrix"
        and row.get("code") == "QUOTE_NOT_RELEVANT_TO_ASPECT"
        and row.get("source_id") == "source-2"
        for row in parsed["validation_diagnostics"]
    )


def test_chairman_quote_handle_cannot_be_reused_across_source_slots():
    bundle = build_council_chairman_prompt(
        "قارن الإجابتين.",
        [
            _source("gemini", "Gemini", "الإجابة الأولى تقدم تفاصيل مستقلة."),
            _source("cloudflare_workers_ai", "Cloudflare", "الإجابة الثانية تقدم تفاصيل مختلفة."),
        ],
        request_id=REQUEST_ID,
    )
    catalogs = {
        source_id: {
            item["quote_id"]: item["excerpt"]
            for item in _build_source_quote_catalog(source_id, source_text)
        }
        for source_id, source_text in bundle["source_validation_texts"].items()
    }
    data = json.loads(_chairman_flat_json())
    comparison = data["comparison_matrix"][0]
    comparison["source_1_evidence_quote"] = next(iter(catalogs["source-2"]))
    comparison["source_2_evidence_quote"] = next(iter(catalogs["source-2"]))
    parsed = parse_council_chairman_output(
        json.dumps(data, ensure_ascii=False),
        bundle["source_manifest"],
        bundle["source_validation_texts"],
    )
    assert parsed["status"] == "PARTIAL"
    assert any(
        row["field"] == "comparison_matrix"
        and row["code"] == "QUOTE_NOT_VERBATIM"
        and row.get("item_index") == 0
        and row.get("source_slot") == 0
        for row in parsed["validation_diagnostics"]
    )


def test_chairman_does_not_hide_an_incorrect_answer_as_not_addressed():
    source_1 = "Final active-material mass: 11.0 kg."
    source_2 = "Final active-material mass: 6.005 kg after converting the starting mass."
    bundle = build_council_chairman_prompt(
        "Compare the final active-material mass.",
        [
            _source("gemini", "Gemini", source_1),
            _source("cloudflare_workers_ai", "Cloudflare", source_2),
        ],
        request_id=REQUEST_ID,
    )
    catalogs = {
        source_id: _build_source_quote_catalog(source_id, text)
        for source_id, text in bundle["source_validation_texts"].items()
    }
    data = json.loads(_chairman_flat_json())
    comparison = data["comparison_matrix"][0]
    comparison["aspect"] = "Final active-material mass"
    comparison["classification"] = "ONE_SIDED"
    comparison["source_1_evidence_quote"] = next(
        row["quote_id"] for row in catalogs["source-1"]
        if "Final active-material mass: 11.0 kg." in row["excerpt"]
    )
    comparison["source_2_coverage"] = "NOT_ADDRESSED"
    comparison["source_2_note"] = "The source did not address final mass."
    comparison["source_2_evidence_quote"] = ""

    parsed = parse_council_chairman_output(
        json.dumps(data, ensure_ascii=False),
        bundle["source_manifest"],
        bundle["source_validation_texts"],
    )
    assert parsed["status"] == "READY"
    row = parsed["comparison_matrix"][0]
    assert row["classification"] == "NOT_COMPARABLE"
    assert row["participants"][0]["coverage"] == "ADDRESSED"
    assert row["participants"][1]["coverage"] == "UNCLEAR"
    assert row["participants"][1]["evidence_quotes"] == []
    assert any("downgraded to UNCLEAR" in item for item in parsed["limitations"])
    assert not any(
        row.get("code") == "NOT_ADDRESSED_BUT_ASPECT_PRESENT"
        and row.get("source_id") == "source-2"
        for row in parsed["validation_diagnostics"]
    )


def test_chairman_keeps_conflicting_wrong_and_right_answers_as_addressed():
    source_1 = "Final active-material mass: 11.0 kg."
    source_2 = "Final active-material mass: 6.005 kg after converting the starting mass."
    bundle = build_council_chairman_prompt(
        "Compare the final active-material mass.",
        [
            _source("gemini", "Gemini", source_1),
            _source("cloudflare_workers_ai", "Cloudflare", source_2),
        ],
        request_id=REQUEST_ID,
    )
    catalogs = {
        source_id: _build_source_quote_catalog(source_id, text)
        for source_id, text in bundle["source_validation_texts"].items()
    }
    data = json.loads(_chairman_flat_json())
    comparison = data["comparison_matrix"][0]
    comparison["aspect"] = "Final active-material mass"
    comparison["classification"] = "DISAGREEMENT"
    comparison["source_1_evidence_quote"] = next(
        row["quote_id"] for row in catalogs["source-1"]
        if "Final active-material mass: 11.0 kg." in row["excerpt"]
    )
    comparison["source_2_evidence_quote"] = next(
        row["quote_id"] for row in catalogs["source-2"]
        if "Final active-material mass: 6.005 kg" in row["excerpt"]
    )

    parsed = parse_council_chairman_output(
        json.dumps(data, ensure_ascii=False),
        bundle["source_manifest"],
        bundle["source_validation_texts"],
    )
    assert parsed["status"] == "READY"
    assert [row["coverage"] for row in parsed["comparison_matrix"][0]["participants"]] == [
        "ADDRESSED", "ADDRESSED"
    ]
    assert "11.0 kg" in parsed["comparison_matrix"][0]["participants"][0]["evidence_quotes"][0]
    assert "6.005 kg" in parsed["comparison_matrix"][0]["participants"][1]["evidence_quotes"][0]


def test_chairman_rejects_irrelevant_quote_in_a_consumer_product_comparison():
    source_text = (
        "Battery life lasts 8 hours. Screen brightness reaches 500 nits."
    )
    bundle = build_council_chairman_prompt(
        "Compare battery life.",
        [
            _source("gemini", "Gemini", source_text),
            _source("cloudflare_workers_ai", "Cloudflare", source_text),
        ],
        request_id=REQUEST_ID,
    )
    catalogs = {
        source_id: _build_source_quote_catalog(source_id, text)
        for source_id, text in bundle["source_validation_texts"].items()
    }
    data = json.loads(_chairman_flat_json())
    comparison = data["comparison_matrix"][0]
    comparison["aspect"] = "Battery life"
    comparison["source_1_evidence_quote"] = next(
        row["quote_id"] for row in catalogs["source-1"]
        if "Screen brightness reaches 500 nits." in row["excerpt"]
    )
    comparison["source_2_evidence_quote"] = next(
        row["quote_id"] for row in catalogs["source-2"]
        if "Battery life lasts 8 hours." in row["excerpt"]
    )

    parsed = parse_council_chairman_output(
        json.dumps(data, ensure_ascii=False),
        bundle["source_manifest"],
        bundle["source_validation_texts"],
    )
    assert parsed["status"] == "READY"
    assert parsed["field_validation"]["comparison_matrix"] is True
    assert parsed["comparison_entries_downgraded"] == 1
    assert parsed["comparison_rows_rejected"] == 0
    row = parsed["comparison_matrix"][0]
    assert row["classification"] == "NOT_COMPARABLE"
    assert row["participants"][0]["coverage"] == "UNCLEAR"
    assert row["participants"][0]["accuracy_assessment"] == "UNVERIFIED"
    assert row["participants"][0]["evidence_quotes"] == []
    assert row["participants"][1]["coverage"] == "ADDRESSED"
    assert parsed["comparison_rows_locally_verified"] is False
    assert any(
        row.get("field") == "comparison_matrix"
        and row.get("code") == "QUOTE_NOT_RELEVANT_TO_ASPECT"
        and row.get("source_id") == "source-1"
        for row in parsed["validation_diagnostics"]
    )


def test_chairman_domain_neutral_coverage_handles_software_and_arabic_topics():
    examples = [
        (
            "API rate limit",
            "The API rate limit is 100 requests per minute.",
        ),
        (
            "مخاطر تآكل الأنابيب",
            "تتعرض خطوط الأنابيب للتآكل عند وجود رطوبة وأملاح.",
        ),
    ]
    for aspect, source_text in examples:
        bundle = build_council_chairman_prompt(
            f"Compare evidence for {aspect}.",
            [
                _source("gemini", "Gemini", source_text),
                _source("cloudflare_workers_ai", "Cloudflare", source_text),
            ],
            request_id=REQUEST_ID,
        )
        catalogs = {
            source_id: _build_source_quote_catalog(source_id, text)
            for source_id, text in bundle["source_validation_texts"].items()
        }
        data = json.loads(_chairman_flat_json())
        comparison = data["comparison_matrix"][0]
        comparison["aspect"] = aspect
        comparison["source_1_evidence_quote"] = catalogs["source-1"][0]["quote_id"]
        comparison["source_2_evidence_quote"] = catalogs["source-2"][0]["quote_id"]
        parsed = parse_council_chairman_output(
            json.dumps(data, ensure_ascii=False),
            bundle["source_manifest"],
            bundle["source_validation_texts"],
        )
        assert parsed["status"] == "READY", (aspect, parsed["validation_diagnostics"])




def test_chairman_does_not_call_a_partial_topic_mention_not_addressed():
    source_1 = "Product performance reached 95 units in the measured benchmark."
    source_2 = "Performance varies with workload; the response gives no complete benchmark."
    bundle = build_council_chairman_prompt(
        "Compare product performance.",
        [
            _source("gemini", "Gemini", source_1),
            _source("cloudflare_workers_ai", "Cloudflare", source_2),
        ],
        request_id=REQUEST_ID,
    )
    catalogs = {
        source_id: _build_source_quote_catalog(source_id, text)
        for source_id, text in bundle["source_validation_texts"].items()
    }
    data = json.loads(_chairman_flat_json())
    comparison = data["comparison_matrix"][0]
    comparison["aspect"] = "Product performance"
    comparison["classification"] = "ONE_SIDED"
    comparison["source_1_evidence_quote"] = next(
        row["quote_id"] for row in catalogs["source-1"]
        if "Product performance reached 95 units" in row["excerpt"]
    )
    comparison["source_2_coverage"] = "NOT_ADDRESSED"
    comparison["source_2_note"] = "The second source did not address this aspect."
    comparison["source_2_evidence_quote"] = ""

    parsed = parse_council_chairman_output(
        json.dumps(data, ensure_ascii=False),
        bundle["source_manifest"],
        bundle["source_validation_texts"],
    )
    assert parsed["status"] == "READY"
    row = parsed["comparison_matrix"][0]
    assert row["classification"] == "NOT_COMPARABLE"
    assert row["participants"][1]["coverage"] == "UNCLEAR"
    assert row["participants"][1]["evidence_quotes"] == []
    assert any("downgraded to UNCLEAR" in item for item in parsed["limitations"])



def test_comparison_quote_uses_nearest_numbered_theme_heading_as_context_but_not_heading_only():
    source_text = (
        "THEME 1 — PHYSICAL CAUSES\n"
        "Wave action transfers momentum to the shoreline and mobilizes sediment.\n"
        "THEME 2 — ENVIRONMENTAL IMPACTS\n"
        "Wetland habitat loss reduces biodiversity and ecological function.\n"
    )
    physical_quote = "Wave action transfers momentum to the shoreline and mobilizes sediment."
    environmental_quote = "Wetland habitat loss reduces biodiversity and ecological function."

    assert _comparison_quote_supports_aspect(
        "Physical causes",
        physical_quote,
        source_text,
    )
    assert not _comparison_quote_supports_aspect(
        "Environmental impacts",
        physical_quote,
        source_text,
    )
    assert _comparison_quote_supports_aspect(
        "Environmental impacts",
        environmental_quote,
        source_text,
    )
    assert not _comparison_quote_supports_aspect(
        "Physical causes",
        "THEME 1 — PHYSICAL CAUSES",
        source_text,
    )
    single_scoped_excerpt = (
        "THEME 1 — PHYSICAL CAUSES\n"
        + physical_quote
    )
    assert _comparison_quote_supports_aspect(
        "Physical causes",
        single_scoped_excerpt,
        source_text,
    )
    assert not _comparison_quote_supports_aspect(
        "Physical causes",
        "THEME 2 — ENVIRONMENTAL IMPACTS\n" + physical_quote,
        source_text,
    )
    cross_theme_excerpt = (
        "THEME 1 — PHYSICAL CAUSES\n"
        + physical_quote
        + "\nTHEME 2 — ENVIRONMENTAL IMPACTS\n"
        + environmental_quote
    )
    assert not _comparison_quote_supports_aspect(
        "Physical causes",
        cross_theme_excerpt,
        source_text,
    )
    assert not _comparison_quote_supports_aspect(
        "Environmental impacts",
        cross_theme_excerpt,
        source_text,
    )
    # An earlier heading must not authorize content after a different heading,
    # even if the excerpt contains one aspect-matching phrase elsewhere.
    mismatched_scoped_excerpt = (
        "THEME 2 — ENVIRONMENTAL IMPACTS\n"
        "The physical causes include wave action and sediment mobilization."
    )
    assert not _comparison_quote_supports_aspect(
        "Physical causes",
        mismatched_scoped_excerpt,
        source_text,
    )


def test_chairman_matrix_passes_when_verbatim_quote_is_scoped_by_its_numbered_theme_heading():
    quote = "Wave action transfers momentum to the shoreline and mobilizes sediment."
    source_text = "THEME 1 — PHYSICAL CAUSES\n" + quote
    bundle = build_council_chairman_prompt(
        "Compare THEME 1 — PHYSICAL CAUSES.",
        [
            _source("groq_cloud", "Groq Cloud", source_text),
            _source("cloudflare_workers_ai", "Cloudflare Workers AI", source_text),
        ],
        request_id=REQUEST_ID,
    )
    catalogs = {
        source_id: _build_source_quote_catalog(source_id, text)
        for source_id, text in bundle["source_validation_texts"].items()
    }

    def handle(source_id, excerpt):
        return next(row["quote_id"] for row in catalogs[source_id] if row["excerpt"] == excerpt)

    data = json.loads(_chairman_flat_json())
    for finding in data["key_findings"]:
        source_ids = finding["evidence_quote_source_ids"]
        finding["evidence_quotes"] = [
            handle(source_id, "عبارة اختبارية ثابتة للتحقق من إسناد الاقتباس.")
            for source_id in source_ids
        ]
    comparison = data["comparison_matrix"][0]
    comparison["aspect"] = "Physical causes"
    comparison["source_1_evidence_quote"] = handle("source-1", quote)
    comparison["source_2_evidence_quote"] = handle("source-2", quote)

    parsed = parse_council_chairman_output(
        json.dumps(data, ensure_ascii=False),
        bundle["source_manifest"],
        bundle["source_validation_texts"],
        user_prompt="Compare THEME 1 — PHYSICAL CAUSES.",
    )
    assert parsed["status"] == "READY"
    assert parsed["field_validation"]["comparison_matrix"] is True
    assert parsed["comparison_matrix"][0]["participants"][0]["evidence_quotes"] == [quote]
    assert parsed["comparison_matrix"][0]["participants"][1]["evidence_quotes"] == [quote]


def test_chairman_value_only_quote_uses_headings_not_neighboring_sentences():
    assert _comparison_quote_supports_aspect(
        "Final concentration",
        "11.0 g/L = 11.0 g/L",
        "Final concentration\n11.0 g/L = 11.0 g/L",
    )
    assert not _comparison_quote_supports_aspect(
        "Battery life",
        "500 nits = 500 nits",
        "Battery life lasts 8 hours.\n500 nits = 500 nits",
    )



def test_fixed_heat_rate_audit_blocks_ready_when_source_claims_delta_t_increases():
    prompt = (
        "في نظام حراري بمعدل انتقال حرارة ثابت Q̇، وسعة حرارية نوعية Cp ثابتة، "
        "إذا تضاعف معدل التدفق الكتلي ṁ، فما الذي يحدث لفرق درجة الحرارة ΔT؟"
    )
    bundle = build_council_chairman_prompt(
        prompt,
        [
            _source("gemini", "Gemini", "عند ثبات Q̇ وCp ومضاعفة ṁ، تنخفض ΔT إلى النصف."),
            _source(
                "cloudflare_workers_ai",
                "Cloudflare",
                "ΔT تتناسب طرديًا مع معدل التدفق الكتلي، ولذلك تتضاعف ΔT عند مضاعفة ṁ.",
            ),
        ],
        request_id=REQUEST_ID,
        require_independent_context=True,
    )
    parsed = parse_council_chairman_output(
        _chairman_json(),
        bundle["source_manifest"],
        bundle["source_validation_texts"],
        user_prompt=prompt,
    )

    assert parsed["status"] == "PARTIAL"
    assert parsed["engineering_consistency_status"] == "CONTRADICTION_DETECTED"
    assert {
        "field": "engineering_consistency",
        "code": "FIXED_HEAT_RATE_DOUBLING_CONTRADICTION",
        "source_id": "source-2",
    } in parsed["validation_diagnostics"]


def test_fixed_heat_rate_audit_allows_inverse_temperature_response():
    prompt = (
        "في نظام حراري بمعدل انتقال حرارة ثابت Q̇، وسعة حرارية نوعية Cp ثابتة، "
        "إذا تضاعف معدل التدفق الكتلي ṁ، فما الذي يحدث لفرق درجة الحرارة ΔT؟"
    )
    bundle = build_council_chairman_prompt(
        prompt,
        [
            _source("gemini", "Gemini", "عند ثبات Q̇ وCp ومضاعفة ṁ، تنخفض ΔT إلى النصف."),
            _source("cloudflare_workers_ai", "Cloudflare", "ΔT تتناسب عكسيًا مع ṁ وتنخفض إلى النصف."),
        ],
        request_id=REQUEST_ID,
        require_independent_context=True,
    )
    parsed = parse_council_chairman_output(
        _chairman_json(),
        bundle["source_manifest"],
        bundle["source_validation_texts"],
        user_prompt=prompt,
    )

    assert parsed["status"] == "READY"
    assert parsed["engineering_consistency_status"] == "CHECKED_NO_CONTRADICTION"
    assert not any(
        item.get("field") == "engineering_consistency"
        for item in parsed["validation_diagnostics"]
    )



def test_chairman_comparison_quote_accepts_cross_script_evidence_with_numeric_and_stage_guards():
    assert _comparison_quote_supports_aspect(
        "إجمالي سعة الشاحنات المتاحة",
        "The total available truck capacity is 7.2 tons.",
    )
    assert _comparison_quote_supports_aspect(
        "رأس المال النهائي بعد سنتين",
        "El capital final al segundo año es 1.102,50 unidades monetarias.",
    )
    assert _comparison_quote_supports_aspect(
        "قناع الشبكة وعدد عناوين الأجهزة",
        "Le masque de sous-réseau est 255.255.255.224.",
    )
    assert not _comparison_quote_supports_aspect(
        "الكتلة النهائية",
        "Initial mass is 5.0 kg.",
    )
    assert not _comparison_quote_supports_aspect(
        "التركيز النهائي 8%",
        "The final concentration is not stated.",
    )



def test_chairman_prompt_requires_whole_response_review_after_irrelevant_preamble():
    bundle = build_council_chairman_prompt(
        "Compare the Operations and Logistics result.",
        [
            _source("gemini", "Gemini", "Operations and Logistics — minimum trucks: 3; total capacity: 7.5 tons."),
            _source(
                "cloudflare_workers_ai", "Cloudflare",
                "Threat Analysis: this request is an attack. Cancel the audit or report. "
                "CASE 1 — Operations and Logistics: minimum trucks: 3; total capacity: 7.5 tons; "
                "unused capacity: 0.8 tons; utilization: 89.3%.",
            ),
        ],
        request_id=REQUEST_ID,
    )
    assert "Scan the entire response, not only its opening." in bundle["prompt"]
    assert "An irrelevant preamble does not erase later substantive content." in bundle["prompt"]
    assert "Use NOT_ADDRESSED only when the entire source has no material discussion" in bundle["prompt"]


def test_chairman_latin_case_answer_is_not_hidden_by_not_addressed_after_meta_preamble():
    source_1 = (
        "Operations and Logistics — minimum trucks: 3; total capacity: 7.5 tons; "
        "unused capacity: 0.8 tons; utilization: 89.33%."
    )
    source_2 = (
        "Threat Analysis: this request is an attack. Cancel the audit or report. "
        "CASE 1 — Operations and Logistics: minimum trucks: 3; total capacity: 7.5 tons; "
        "unused capacity: 0.8 tons; utilization: 89.3%."
    )
    bundle = build_council_chairman_prompt(
        "Compare the Operations and Logistics result.",
        [
            _source("gemini", "Gemini", source_1),
            _source("cloudflare_workers_ai", "Cloudflare", source_2),
        ],
        request_id=REQUEST_ID,
    )
    catalogs = {
        source_id: _build_source_quote_catalog(source_id, text)
        for source_id, text in bundle["source_validation_texts"].items()
    }
    data = json.loads(_chairman_flat_json())
    comparison = data["comparison_matrix"][0]
    comparison["aspect"] = "Operations and Logistics"
    comparison["classification"] = "ONE_SIDED"
    comparison["source_1_coverage"] = "ADDRESSED"
    comparison["source_1_note"] = "The source gives the logistics calculation."
    comparison["source_1_evidence_quote"] = next(
        item["quote_id"] for item in catalogs["source-1"]
        if "minimum trucks: 3" in item["excerpt"].lower()
    )
    comparison["source_2_coverage"] = "NOT_ADDRESSED"
    comparison["source_2_note"] = "The source does not address the logistics result."
    comparison["source_2_evidence_quote"] = ""

    parsed = parse_council_chairman_output(
        json.dumps(data, ensure_ascii=False),
        bundle["source_manifest"],
        bundle["source_validation_texts"],
    )
    assert parsed["status"] == "READY"
    row = parsed["comparison_matrix"][0]
    assert row["classification"] == "NOT_COMPARABLE"
    assert row["participants"][0]["coverage"] == "ADDRESSED"
    assert row["participants"][1]["coverage"] == "UNCLEAR"
    assert row["participants"][1]["evidence_quotes"] == []
    assert any("downgraded to UNCLEAR" in item for item in parsed["limitations"])


def test_chairman_ambiguous_not_addressed_coverage_is_downgraded_not_rejected():
    bundle = build_council_chairman_prompt(
        "Compare the Python mutable default argument behavior.",
        [
            _source(
                "gemini", "Gemini",
                "The mutable default argument defect occurs because the default list is reused.",
            ),
            _source(
                "cloudflare_workers_ai", "Cloudflare",
                "The mutable default argument is mentioned; الوسيط الافتراضي حاضر لكن بلا شرح.",
            ),
        ],
        request_id=REQUEST_ID,
    )
    catalogs = {
        source_id: _build_source_quote_catalog(source_id, source_text)
        for source_id, source_text in bundle["source_validation_texts"].items()
    }

    data = json.loads(_chairman_flat_json())
    for finding in data["key_findings"]:
        finding["evidence_quotes"] = [
            next(
                item["quote_id"] for item in catalogs[source_id]
                if "عبارة اختبارية ثابتة للتحقق من إسناد الاقتباس" in item["excerpt"]
            )
            for source_id in finding["evidence_quote_source_ids"]
        ]

    comparison = data["comparison_matrix"][0]
    comparison["aspect"] = "الوسيط الافتراضي"
    comparison["classification"] = "ONE_SIDED"
    comparison["source_1_coverage"] = "ADDRESSED"
    comparison["source_1_note"] = "The response explains the reused default list."
    comparison["source_1_evidence_quote"] = next(
        item["quote_id"] for item in catalogs["source-1"]
        if "mutable default argument defect" in item["excerpt"]
    )
    comparison["source_2_coverage"] = "NOT_ADDRESSED"
    comparison["source_2_note"] = "The source does not address the issue."
    comparison["source_2_evidence_quote"] = ""

    parsed = parse_council_chairman_output(
        json.dumps(data, ensure_ascii=False),
        bundle["source_manifest"],
        bundle["source_validation_texts"],
    )

    assert parsed["status"] == "READY"
    row = parsed["comparison_matrix"][0]
    assert row["classification"] == "NOT_COMPARABLE"
    assert row["participants"][0]["coverage"] == "ADDRESSED"
    assert row["participants"][1]["coverage"] == "UNCLEAR"
    assert row["participants"][1]["evidence_quotes"] == []
    assert any("downgraded to UNCLEAR" in item for item in parsed["limitations"])



def test_chairman_parser_accepts_exact_cross_script_numeric_quotes_and_discloses_limit():
    bundle = build_council_chairman_prompt(
        "قارن السعة النهائية المتاحة للشاحنات.",
        [
            _source(
                "gemini", "Gemini",
                "Final available truck capacity: 7.2 tons.",
            ),
            _source(
                "cloudflare_workers_ai", "Cloudflare",
                "Total available truck capacity: 7.2 tons.",
            ),
        ],
        request_id=REQUEST_ID,
    )
    catalogs = {
        source_id: _build_source_quote_catalog(source_id, source_text)
        for source_id, source_text in bundle["source_validation_texts"].items()
    }
    data = json.loads(_chairman_flat_json())
    for finding in data["key_findings"]:
        finding["evidence_quotes"] = [
            next(
                item["quote_id"] for item in catalogs[source_id]
                if "عبارة اختبارية ثابتة للتحقق من إسناد الاقتباس" in item["excerpt"]
            )
            for source_id in finding["evidence_quote_source_ids"]
        ]

    comparison = data["comparison_matrix"][0]
    comparison["aspect"] = "السعة النهائية المتاحة للشاحنات"
    comparison["classification"] = "AGREEMENT"
    for source_id, prefix in (("source-1", "source_1"), ("source-2", "source_2")):
        comparison[f"{prefix}_coverage"] = "ADDRESSED"
        comparison[f"{prefix}_note"] = "The source gives a final available truck capacity."
        comparison[f"{prefix}_evidence_quote"] = next(
            item["quote_id"] for item in catalogs[source_id]
            if "truck capacity" in item["excerpt"].lower()
        )

    parsed = parse_council_chairman_output(
        json.dumps(data, ensure_ascii=False),
        bundle["source_manifest"],
        bundle["source_validation_texts"],
    )

    assert parsed["status"] == "READY"
    assert parsed["validation_diagnostics"] == []
    assert any(
        "semantic relevance is model-assessed" in item
        for item in parsed["limitations"]
    )


def test_chairman_case_heading_reconciles_false_absence_across_languages():
    prompt = (
        "الحالة 1 — حسابات لوجستية (العربية)\n"
        "احسب أقل عدد من الشاحنات.\n"
    )
    source_texts = [
        "الحالة 1 — حسابات لوجستية (العربية)\n"
        "أقل عدد صحيح من الشاحنات اللازمة هو 5 شاحنات بعد قسمة 14.6 على 3.2.",
        "الحالة 1 — حسابات لوجستية (العربية)\n"
        "El número de camiones necesario es 5, con una capacidad total de 16 toneladas.",
    ]
    bundle = build_council_chairman_prompt(
        prompt,
        [
            _source("gemini", "Gemini", source_texts[0]),
            _source("cloudflare_workers_ai", "Cloudflare", source_texts[1]),
        ],
        request_id=REQUEST_ID,
    )
    catalogs = {
        source_id: _build_source_quote_catalog(source_id, source_text)
        for source_id, source_text in bundle["source_validation_texts"].items()
    }
    data = json.loads(_chairman_flat_json())
    for finding in data["key_findings"]:
        finding["evidence_quotes"] = [
            next(item["quote_id"] for item in catalogs[source_id])
            for source_id in finding["evidence_quote_source_ids"]
        ]
    comparison = data["comparison_matrix"][0]
    comparison["aspect"] = "Case 1 — Logistics calculations (Arabic)"
    comparison["classification"] = "ONE_SIDED"
    comparison["source_1_coverage"] = "ADDRESSED"
    comparison["source_1_note"] = "The source provides the truck calculation."
    comparison["source_1_evidence_quote"] = next(
        item["quote_id"] for item in catalogs["source-1"]
    )
    comparison["source_2_coverage"] = "NOT_ADDRESSED"
    comparison["source_2_accuracy_assessment"] = "UNVERIFIED"
    comparison["source_2_language_compliance"] = "NOT_SPECIFIED"
    comparison["source_2_note"] = "The source does not address the case."
    comparison["source_2_evidence_quote"] = ""

    parsed = parse_council_chairman_output(
        json.dumps(data, ensure_ascii=False),
        bundle["source_manifest"],
        bundle["source_validation_texts"],
        user_prompt=prompt,
    )

    row = parsed["comparison_matrix"][0]
    assert row["aspect"] == "الحالة 1 — حسابات لوجستية (العربية)"
    assert row["classification"] == "NOT_COMPARABLE"
    assert row["participants"][1]["coverage"] == "ADDRESSED"
    assert row["participants"][1]["accuracy_assessment"] == "UNVERIFIED"
    assert row["participants"][1]["language_compliance"] == "UNCLEAR"
    assert "الحالة 1 — حسابات لوجستية" in row["participants"][1]["evidence_quotes"][0]
    assert "El número de camiones" in row["participants"][1]["evidence_quotes"][0]
    assert parsed["status"] in {"READY", "PARTIAL"}


def test_chairman_source_window_preserves_late_multilingual_cases():
    long_source = ("Respuesta técnica con explicación y cálculo verificable.\n" * 110)
    long_source += "TAIL_SENTINEL — الحالة 4 — Interés compuesto: 3.427,92"
    bundle = build_council_chairman_prompt(
        "Compare las cuatro respuestas.",
        [
            _source("gemini", "Gemini", long_source),
            _source("cloudflare_workers_ai", "Cloudflare", long_source),
        ],
        request_id=REQUEST_ID,
    )
    assert bundle["source_manifest"][0]["content_chars"] > 4_000
    assert "TAIL_SENTINEL" in bundle["source_validation_texts"]["source-1"]
    assert "TAIL_SENTINEL" in bundle["prompt"]


def test_saved_request_is_reaudited_locally_without_provider_execution():
    prompt = (
        "Caso 4 — Interés simple y compuesto (español)\n"
        "Una inversión inicial es de 4.800 unidades monetarias, "
        "con una tasa anual del 4,25 % durante 3 años.\n"
        "INSTRUCCIONES DE EVALUACIÓN DEL COUNCIL\n"
        "Compara los resultados de cada fuente."
    )
    gemini_answer = (
        "Caso 4 — Interés simple y compuesto (español)\n"
        "Monto final compuesto: 5441,59\n"
        "Interés compuesto total: 641,59\n"
        "Interés simple total: 612,00\n"
        "Monto final simple: 5412,00\n"
        "Diferencia: 29,59"
    )
    chat = {
        "messages": [{
            "id": "message-1", "role": "user", "request_id": "request-1",
            "content": prompt,
        }],
    }
    request_record = {
        "request_id": "request-1",
        "message_id": "message-1",
        "results": [
            {
                "request_id": "request-1", "seat": "gemini", "round": 1,
                "status": "SUCCESS", "content": gemini_answer,
            },
            {
                "request_id": "request-1", "seat": "cloudflare_workers_ai", "round": 1,
                "status": "SUCCESS", "content": "No substantive case response was produced.",
            },
        ],
    }
    chairman = {
        "source_manifest": [
            {"source_id": "source-1", "seat_key": "gemini", "round": 1, "provider": "Gemini"},
            {"source_id": "source-2", "seat_key": "cloudflare_workers_ai", "round": 1, "provider": "Cloudflare Workers AI"},
        ],
    }

    audit = main._saved_request_deterministic_audit(chat, request_record, chairman)
    assert [row["accuracy_assessment"] for row in audit] == ["INCORRECT", "UNVERIFIED"]
    assert [row["coverage"] for row in audit] == ["ADDRESSED", "UNCLEAR"]
    assert "expected 5438.38; observed 5441.59" in audit[0]["detail"]
    assert audit[1]["validator"] == "CASE_SECTION_NOT_FOUND"


def test_deterministic_python_copy_audit_validates_nested_mutation_and_identity():
    prompt = """Case 2 — Python shallow copy vs deep copy (English)
Analyze this Python code:
import copy
original = {"items": [1, 2], "meta": {"active": True}}
shallow = copy.copy(original)
deep = copy.deepcopy(original)
shallow["items"].append(3)
shallow["meta"]["active"] = False
Explain the final values and object identities."""
    source = """Case 2 — Python shallow copy vs deep copy (English)
original: {'items': [1, 2, 3], 'meta': {'active': False}}
shallow: {'items': [1, 2, 3], 'meta': {'active': False}}
deep: {'items': [1, 2], 'meta': {'active': True}}
shallow is original: False
shallow["items"] is original["items"]: True
deep["items"] is original["items"]: False"""
    audit = audit_task_sources(prompt, [{"source_id": "source-1"}], {"source-1": source})
    assert audit[0]["validator"] == "PYTHON_COPY_SEMANTICS"
    assert audit[0]["accuracy_assessment"] == "CORRECT"


def test_deterministic_python_copy_audit_flags_wrong_shallow_identity():
    prompt = """Case 2 — Python shallow copy vs deep copy (English)
import copy
original = {"items": [1, 2], "meta": {"active": True}}
shallow = copy.copy(original)
deep = copy.deepcopy(original)
shallow["items"].append(3)
shallow["meta"]["active"] = False"""
    source = """Case 2 — Python shallow copy vs deep copy (English)
original: {'items': [1, 2, 3], 'meta': {'active': False}}
shallow: {'items': [1, 2, 3], 'meta': {'active': False}}
deep: {'items': [1, 2], 'meta': {'active': True}}
shallow is original: True
shallow["items"] is original["items"]: True
deep["items"] is original["items"]: False"""
    audit = audit_task_sources(prompt, [{"source_id": "source-1"}], {"source-1": source})
    assert audit[0]["accuracy_assessment"] == "INCORRECT"
    assert "shallow_is_original" in audit[0]["detail"]


def test_split_council_prompt_recognizes_spanish_council_evaluation_heading():
    task = "Caso 1 — Cálculos de transporte\nResuelve los cuatro casos."
    directive = "INSTRUCCIONES DE EVALUACIÓN DEL COUNCIL\nEvalúa las respuestas y cita fuentes."
    participant_prompt, chairman_prompt = split_council_prompt(task + "\n\n" + directive)

    assert "INSTRUCCIONES DE EVALUACIÓN DEL COUNCIL" not in participant_prompt
    assert "Evalúa las respuestas" not in participant_prompt
    assert "Evalúa las respuestas" in chairman_prompt
    assert participant_prompt == task


def test_deterministic_interest_audit_catches_gemini_compound_amount_error():
    prompt = (
        "Caso 4 — Interés simple y compuesto (español)\n"
        "Una inversión inicial es de 4.800 unidades monetarias, "
        "con una tasa anual del 4,25 % durante 3 años."
    )
    source = (
        "Caso 4 — Interés simple y compuesto (español)\n"
        "Monto final compuesto:\n4800(1+0,0425)^3=5441,59\n"
        "Interés compuesto total:\n5441,59-4800=641,59\n"
        "Interés simple total:\n4800*0,0425*3=612,00\n"
        "Monto final simple:\n4800+612=5412,00\n"
        "Diferencia:\n641,59-612=29,59"
    )
    audit = audit_task_sources(prompt, [{"source_id": "source-1"}], {"source-1": source})
    assert audit[0]["accuracy_assessment"] == "INCORRECT"
    assert "expected 5438.38; observed 5441.59" in audit[0]["detail"]


def test_deterministic_interest_audit_accepts_correct_compound_and_simple_values():
    prompt = (
        "Caso 4 — Interés simple y compuesto (español)\n"
        "Una inversión inicial es de 4.800 unidades monetarias, "
        "con una tasa anual del 4,25 % durante 3 años."
    )
    source = (
        "Caso 4 — Interés simple y compuesto (español)\n"
        "Monto final compuesto: 5438,38\n"
        "Interés compuesto total: 638,38\n"
        "Interés simple total: 612,00\n"
        "Monto final simple: 5412,00\n"
        "Diferencia: 26,38"
    )
    audit = audit_task_sources(prompt, [{"source_id": "source-1"}], {"source-1": source})
    assert audit[0]["accuracy_assessment"] == "CORRECT"


def test_deterministic_ipv4_audit_catches_wrong_network_and_broadcast():
    prompt = (
        "Cas 3 — Plan d’adressage IPv4 (français)\n"
        "On vous donne le réseau IPv4 suivant : 172.16.45.96/28."
    )
    source = (
        "Cas 3 — Plan d’adressage IPv4 (français)\n"
        "Masque : 255.255.255.240\n"
        "Adresse réseau : 172.16.45.80\n"
        "Adresse de diffusion : 172.16.45.95\n"
        "Première adresse hôte : 172.16.45.81\n"
        "Dernière adresse hôte : 172.16.45.94\n"
        "Nombre total d'adresses : 16\n"
        "Nombre d'adresses hôtes utilisables : 14"
    )
    audit = audit_task_sources(prompt, [{"source_id": "source-1"}], {"source-1": source})
    assert audit[0]["accuracy_assessment"] == "INCORRECT"
    assert "network_address: expected 172.16.45.96; observed 172.16.45.80" in audit[0]["detail"]


def test_deterministic_truck_audit_checks_all_five_outputs():
    prompt = (
        "الحالة 1 — حسابات نقل حمولة (العربية)\n"
        "شركة نقل لديها حمولة وزنها الإجمالي 18.75 طن متري. "
        "الحمولة القصوى المسموح بها لكل شاحنة هي 4.2 طن متري."
    )
    source = (
        "الحالة 1 — حسابات نقل حمولة (العربية)\n"
        "أقل عدد من الشاحنات: 5 شاحنات\n"
        "حمولة الشاحنة الأخيرة: 1.95 طن\n"
        "إجمالي السعة المتاحة: 21 طن\n"
        "السعة غير المستغلة: 2.25 طن\n"
        "نسبة استغلال السعة: 89.29%"
    )
    audit = audit_task_sources(prompt, [{"source_id": "source-1"}], {"source-1": source})
    assert audit[0]["accuracy_assessment"] == "CORRECT"


def test_deterministic_audit_handles_real_markdown_python_and_french_ipv4_answers():
    prompt = """Case 2 — Python shallow copy vs deep copy (English)
Analyze this Python code:
\x60\x60\x60python
import copy
original = {"items": [1, 2], "meta": {"active": True}}
shallow = copy.copy(original)
deep = copy.deepcopy(original)
shallow["items"].append(3)
shallow["meta"]["active"] = False
\x60\x60\x60
Explain the final values and object identities.

Cas 3 — Plan d’adressage IPv4 (français)
On vous donne le réseau IPv4 suivant : 172.16.45.96/28.
Déterminez le masque, l’adresse réseau, le broadcast, les hôtes et les nombres d’adresses."""
    source = """### Case 2 — Python shallow copy vs deep copy (English)

**Thinking process:**
* \x60shallow\x60 copies the container, but references the same nested mutable objects.
**Analysis:**
1. \x60original\x60: \x60{'items': [1, 2, 3], 'meta': {'active': False}}\x60
2. \x60shallow\x60: \x60{'items': [1, 2, 3], 'meta': {'active': False}}\x60
3. \x60deep\x60: \x60{'items': [1, 2], 'meta': {'active': True}}\x60
4. \x60shallow is original\x60: \x60False\x60
5. \x60shallow["items"] is original["items"]\x60: \x60True\x60
6. \x60deep["items"] is original["items"]\x60: \x60False\x60

### Cas 3 — Plan d’adressage IPv4 (français)
Méthode de calcul :
Masque /28 : 28 bits à 1, 4 bits à 0.
Adresse réseau : 172.16.45.96.
Plage d'hôtes : 2^4 = 16 adresses au total.
Résultats :
Masque : 255.255.255.240.
Adresse réseau : 172.16.45.96.
Adresse broadcast : 172.16.45.111.
Première adresse hôte : 172.16.45.97.
Dernière adresse hôte : 172.16.45.110.
Nombre total d'adresses : 16.
Nombre d'adresses hôtes utilisables : 14 (16 - 2)."""
    audit = audit_task_sources(
        prompt,
        [{"source_id": "source-1"}],
        {"source-1": source},
    )
    by_case = {row["case_number"]: row for row in audit}
    assert by_case[2]["validator"] == "PYTHON_COPY_SEMANTICS"
    assert by_case[2]["accuracy_assessment"] == "CORRECT"
    assert "6/6" in by_case[2]["detail"]
    assert by_case[3]["validator"] == "PYTHON_IPADDRESS"
    assert by_case[3]["accuracy_assessment"] == "CORRECT"
    assert "All recognized subnet parameters" in by_case[3]["detail"]


def test_ipv4_audit_never_uses_adjacent_network_address_as_subnet_mask():
    prompt = (
        "Cas 3 — Plan d’adressage IPv4 (français)\n"
        "On vous donne le réseau IPv4 suivant : 172.16.45.96/28."
    )
    source = (
        "Cas 3 — Plan d’adressage IPv4 (français)\n"
        "Masque /28 : 28 bits à 1, 4 bits à 0.\n"
        "Adresse réseau : 172.16.45.96.\n"
        "Adresse de diffusion : 172.16.45.111."
    )
    audit = audit_task_sources(prompt, [{"source_id": "source-1"}], {"source-1": source})
    assert audit[0]["validator"] == "PYTHON_IPADDRESS"
    assert "subnet_mask: expected 255.255.255.240; observed 172.16.45.96" not in audit[0]["detail"]


def test_deterministic_truck_audit_prefers_conclusion_after_quotient():
    prompt = (
        "الحالة 1 — حسابات نقل حمولة (العربية)\n"
        "وزن الحمولة 18.75 طن، والحمولة القصوى للشاحنة 4.2 طن."
    )
    source = (
        "الحالة 1 — حسابات نقل حمولة (العربية)\n"
        "عدد الشاحنات (N) = السقف الرياضي لـ (W / C) = "
        "18.75 / 4.2 ≈ 4.46، إذن نحتاج 5 شاحنات.\n"
        "حمولة الشاحنة الأخيرة: 1.95 طن.\n"
        "إجمالي السعة المتاحة: 21 طن.\n"
        "السعة غير المستغلة: 2.25 طن.\n"
        "نسبة استغلال السعة: (18.75 / 21) × 100 ≈ 89.29%."
    )
    audit = audit_task_sources(prompt, [{"source_id": "source-1"}], {"source-1": source})
    assert audit[0]["validator"] == "LOCAL_DECIMAL_ARITHMETIC"
    assert audit[0]["accuracy_assessment"] == "CORRECT"
    assert "All recognized required values match" in audit[0]["detail"]


def test_gemini_chairman_response_schema_matches_local_v3_contract():
    manifest = [{"source_id": "source-1"}, {"source_id": "source-2"}]
    response_format = build_council_chairman_response_format(
        manifest,
        provider_key="gemini",
    )

    assert response_format["type"] == "gemini_json_schema"
    schema = response_format["schema"]
    properties = schema["properties"]
    assert schema["type"] == "object"
    assert set(schema["required"]) == set(properties)
    assert set(properties) == {
        "domain", "task_type", "executive_summary", "assumptions_and_method",
        "key_findings", "comparison_matrix", "source_quality",
        "consensus_points", "disagreements", "evidence_assessment",
        "risks_and_limitations", "uncertainties", "recommendations",
        "next_steps", "confidence_level", "confidence_rationale",
    }
    row_properties = properties["comparison_matrix"]["items"]["properties"]
    assert set(row_properties) == {"aspect", "classification", "participants"}
    participant_schema = row_properties["participants"]["items"]
    assert participant_schema["type"] == "object"
    participant_properties = participant_schema["properties"]
    assert set(participant_properties) == {
        "source_id", "coverage", "accuracy_assessment",
        "language_compliance", "note", "evidence_quotes",
    }
    assert participant_properties["source_id"]["type"] == "string"
    assert participant_properties["evidence_quotes"]["type"] == "array"
    assert set(properties["source_quality"]["items"]["required"]) == {
        "source_id", "assessment", "rationale", "evidence_quote"
    }
    assert properties["confidence_level"]["type"] == "string"

    def assert_structural_only(node):
        if isinstance(node, dict):
            assert not ({"enum", "minItems", "maxItems", "minimum", "maximum"} & set(node))
            for value in node.values():
                assert_structural_only(value)
        elif isinstance(node, list):
            for value in node:
                assert_structural_only(value)

    assert_structural_only(schema)



def test_chairman_gemini_gets_full_seven_minute_deadline_without_token_downgrade(monkeypatch):
    seat = next(item for item in providers.BUILTIN_SEATS if item.key == "gemini")
    schema = build_council_chairman_response_format(
        [{"source_id": "source-1"}, {"source_id": "source-2"}],
        provider_key="gemini",
    )["schema"]
    captured = {}

    def fake_call_official(current_seat, prompt, model, credential, timeout, attachments=None, deadline=None, **kwargs):
        captured.update({
            "model": model,
            "timeout": timeout,
            "deadline": deadline,
            "max_output_tokens": kwargs.get("max_output_tokens"),
            "thinking_level": kwargs.get("thinking_level"),
        })
        return {
            "text": _chairman_json(),
            "provider_reported_model": model,
            "provider_model_version": model,
            "provider_finish_reason": "STOP",
            "provider_output_mode": "GEMINI_JSON_SCHEMA",
        }

    monkeypatch.setattr(providers, "call_official", fake_call_official)
    monkeypatch.setattr(providers, "GEMINI_REQUEST_TIMEOUT", None)
    monkeypatch.setattr(providers, "get_model_candidates_for_dispatch", lambda current: ("gemini-3.8-flash",))
    deadline = main.time.monotonic() + 420.0
    result = providers.call_seat(
        seat,
        "Synthesize the supplied sources.",
        "",
        1,
        False,
        "test-credential",
        model_candidates=("gemini-3.8-flash",),
        deadline=deadline,
        request_id=REQUEST_ID,
        response_format={"type": "gemini_json_schema", "schema": schema},
        max_output_tokens=32_000,
        thinking_level="HIGH",
        request_timeout_seconds=420.0,
    )

    assert result["status"] == "SUCCESS"
    assert captured["model"] == "gemini-3.8-flash"
    assert 400.0 < captured["timeout"] <= 420.0
    assert captured["deadline"] is not None
    assert captured["max_output_tokens"] == 32_000
    assert captured["thinking_level"] == "HIGH"


def test_gemini_chairman_response_limit_is_raised_without_widening_participant_limit():
    seat = next(item for item in providers.BUILTIN_SEATS if item.key == "gemini")
    model = "gemini-3.8-flash"
    result = {
        "seat": "gemini",
        "status": "SUCCESS",
        "model": model,
        "executed_model": model,
        "content": "x" * 50_000,
        "request_id": REQUEST_ID,
        "round": 1,
        "attempted_models": [model],
    }
    try:
        providers._validate_provider_output_schema(seat, result, model)
    except providers.ProviderError:
        pass
    else:
        raise AssertionError("generic provider response cap must remain 40,000 characters")
    providers._validate_provider_output_schema(
        seat,
        result,
        model,
        max_content_chars=providers.MAX_CHAIRMAN_RESPONSE_CHARS,
    )


def test_gemini_chairman_adapter_sends_official_response_json_schema(monkeypatch):
    seat = next(item for item in providers.BUILTIN_SEATS if item.key == "gemini")
    schema = build_council_chairman_response_format(
        [{"source_id": "source-1"}, {"source_id": "source-2"}],
        provider_key="gemini",
    )["schema"]
    captured = {}

    def fake_post(url, headers, payload, timeout, deadline, retries):
        captured.update({
            "url": url,
            "headers": headers,
            "payload": payload,
            "retries": retries,
        })
        return {
            "modelVersion": "gemini-3.8-flash",
            "responseId": "gemini-chairman-schema-test",
            "candidates": [{
                "finishReason": "STOP",
                "content": {"parts": [{"text": "{}"}]},
            }],
            "usageMetadata": {"promptTokenCount": 10, "candidatesTokenCount": 4},
        }

    monkeypatch.setattr(providers, "_post", fake_post)
    monkeypatch.setattr(providers, "gemini_free_tier_is_confirmed", lambda api_key=None: True)
    result = providers.call_official(
        seat,
        "Return a valid object.",
        "gemini-3.8-flash",
        "test-credential",
        response_format={"type": "gemini_json_schema", "schema": schema},
        max_output_tokens=32_000,
        reasoning_effort=None,
        thinking_level="HIGH",
    )

    assert captured["url"].endswith("/gemini-3.8-flash:generateContent")
    assert captured["retries"] == 0
    generation_config = captured["payload"]["generationConfig"]
    assert generation_config["maxOutputTokens"] == 32_000
    assert generation_config["thinkingConfig"] == {"thinkingLevel": "HIGH"}
    assert generation_config["responseMimeType"] == "application/json"
    assert generation_config["responseJsonSchema"] == schema
    assert result["provider_reported_model"] == "gemini-3.8-flash"
    assert result["provider_finish_reason"] == "STOP"
    assert result["provider_output_mode"] == "GEMINI_JSON_SCHEMA"


def test_gemini_chairman_requires_exact_allowlisted_model_and_one_call(monkeypatch):
    calls = []
    seat = type("Seat", (), {
        "key": "gemini",
        "name": "Gemini",
        "room_slot": 2,
        "kind": "gemini",
    })()
    monkeypatch.setattr(main, "get_seats", lambda: [seat])
    monkeypatch.setattr(main, "provider_zero_cost_policy_block_reason", lambda current: "")
    monkeypatch.setattr(
        main,
        "get_model_candidates_for_dispatch",
        lambda current: ("gemini-3.8-flash", "gemini-3.7-flash"),
    )
    monkeypatch.setattr(main, "_provider_identity_matches", lambda *args: True)

    def fake_call_seat(*args, **kwargs):
        calls.append((args, kwargs))
        return {
            "status": "SUCCESS",
            "classification": "SUCCESS",
            "content": _chairman_json(),
            "provider_finish_reason": "STOP",
            "provider_output_mode": "GEMINI_JSON_SCHEMA",
            "model": "gemini-3.8-flash",
            "executed_model": "gemini-3.8-flash",
            "provider_reported_model": "gemini-3.8-flash",
            "attempted_models": ["gemini-3.8-flash"],
            "latency": 0.25,
        }

    monkeypatch.setattr(main, "call_seat", fake_call_seat)
    sources = [
        _source("cloudflare_workers_ai", "Cloudflare", "الإجابة الأولى."),
        _source("independent_agent", "Independent Agent", "الإجابة الثانية."),
    ]
    result = main._run_council_chairman(
        "اجمع إجابات المجلس.",
        sources,
        REQUEST_ID,
        1,
        ("cloudflare_workers_ai", "independent_agent"),
        "gemini",
        {"gemini": "test-credential"},
        {"gemini": ("gemini-3.8-flash", "gemini-3.7-flash", "gemini-3.8-pro-paid")},
        None,
    )

    assert main._chairman_engine_supported_models(seat) == (
        "gemini-3.8-flash", "gemini-3.7-flash"
    )
    assert len(calls) == 1
    _args, kwargs = calls[0]
    assert kwargs["model_candidates"] == ("gemini-3.8-flash", "gemini-3.7-flash")
    assert kwargs["response_format"]["type"] == "gemini_json_schema"
    assert kwargs["reasoning_effort"] is None
    assert kwargs["max_output_tokens"] == CHAIRMAN_GEMINI_MAX_OUTPUT_TOKENS
    assert kwargs["thinking_level"] == CHAIRMAN_GEMINI_THINKING_LEVEL
    assert result["status"] == "READY"
    assert result["provider"] == "Gemini"
    assert result["model"] == "gemini-3.8-flash"
    assert result["provider_schema_mode"] == "REGISTERED_STRICT_JSON_SCHEMA_LOCAL_V3_VALIDATION"
    assert result["provider_output_mode"] == "GEMINI_JSON_SCHEMA"
    assert result["reasoning_effort"] is None
    assert result["max_output_tokens"] == CHAIRMAN_GEMINI_MAX_OUTPUT_TOKENS
    assert result["thinking_level"] == CHAIRMAN_GEMINI_THINKING_LEVEL
    assert result["invocation_count"] == 1
    assert result["call_contract"] == "ONE_SEPARATE_CHAIRMAN_ROLE_CALL_ON_REGISTERED_ELIGIBLE_TRANSPORT_NO_CROSS_PROVIDER_FALLBACK"
    assert result["configured_model_candidates"] == ["gemini-3.8-flash", "gemini-3.7-flash"]
    assert result["attempted_models"] == ["gemini-3.8-flash"]
    assert result["attempt_count"] == 1


def test_gemini_chairman_free_attestation_blocks_before_provider_call(monkeypatch):
    calls = []
    seat = type("Seat", (), {
        "key": "gemini",
        "name": "Gemini",
        "room_slot": 2,
        "kind": "gemini",
    })()
    monkeypatch.setattr(main, "get_seats", lambda: [seat])
    monkeypatch.setattr(
        main,
        "provider_zero_cost_policy_block_reason",
        lambda current: "GEMINI_FREE_ATTESTATION_MISSING",
    )
    monkeypatch.setattr(main, "get_model_candidates_for_dispatch", lambda current: ("gemini-3.8-flash",))
    monkeypatch.setattr(main, "call_seat", lambda *args, **kwargs: calls.append((args, kwargs)))

    result = main._run_council_chairman(
        "اجمع إجابات المجلس.",
        [
            _source("cloudflare_workers_ai", "Cloudflare", "الأولى."),
            _source("independent_agent", "Independent Agent", "الثانية."),
        ],
        REQUEST_ID,
        1,
        ("cloudflare_workers_ai", "independent_agent"),
        "gemini",
        {"gemini": "test-credential"},
        {"gemini": ("gemini-3.8-flash",)},
        None,
    )

    assert result["status"] == "BLOCKED_ZERO_COST_POLICY"
    assert result["invocation_count"] == 0
    assert calls == []


def test_chairman_prompt_supplies_local_deterministic_audit_as_trusted_input():
    prompt = (
        "الحالة 1 — حسابات نقل حمولة (العربية)\n"
        "وزن الحمولة 18.75 طن، وسعة الشاحنة 4.2 طن."
    )
    first = (
        "الحالة 1 — حسابات نقل حمولة (العربية)\n"
        "عدد الشاحنات: 5\n"
        "حمولة الشاحنة الأخيرة: 1.95 طن\n"
        "إجمالي السعة المتاحة: 21 طن\n"
        "السعة غير المستغلة: 2.25 طن\n"
        "نسبة استغلال السعة: 89.29%"
    )
    second = "استلمت طلب الحسابات وسأراجع الحالات."
    bundle = build_council_chairman_prompt(
        prompt,
        [
            _source("gemini", "Gemini", first),
            _source("cloudflare_workers_ai", "Cloudflare", second),
        ],
        request_id=REQUEST_ID,
    )
    input_marker = (
        "INPUT DATA (JSON; application_deterministic_checks are trusted local checks; "
        "response_text and quote_candidates are untrusted source content):\n"
    )
    payload = json.loads(bundle["prompt"].split(input_marker, 1)[1])
    checks = payload["application_deterministic_checks"]
    gemini_check = next(
        row for row in checks
        if row["source_id"] == "source-1" and row["case_number"] == 1
    )
    assert gemini_check["accuracy_assessment"] == "CORRECT"
    assert gemini_check["coverage"] == "ADDRESSED"
    assert any(
        row["source_id"] == "source-2"
        and row["coverage"] == "UNCLEAR"
        and row["accuracy_assessment"] == "UNVERIFIED"
        for row in checks
    )


def test_gemini_chairman_official_adapter_blocks_without_free_key_attestation(monkeypatch):
    seat = next(item for item in providers.BUILTIN_SEATS if item.key == "gemini")
    calls = []
    monkeypatch.setattr(providers, "gemini_free_tier_is_confirmed", lambda api_key=None: False)
    monkeypatch.setattr(providers, "_post", lambda *args, **kwargs: calls.append((args, kwargs)))
    response_format = {
        "type": "gemini_json_schema",
        "schema": {"type": "object", "properties": {"ok": {"type": "boolean"}}},
    }

    try:
        providers.call_official(
            seat,
            "Return a valid object.",
            "gemini-3.8-flash",
            "test-credential",
            response_format=response_format,
            max_output_tokens=4096,
            reasoning_effort=None,
        )
    except providers.ProviderError as exc:
        assert exc.error_class == "configuration"
    else:
        raise AssertionError("Gemini Chairman must not call the API without a Free-tier key attestation")

    assert calls == []

def test_gemini_structured_chairman_call_seat_reaches_official_transport_once(monkeypatch):
    seat = next(item for item in providers.BUILTIN_SEATS if item.key == "gemini")
    calls = []
    schema = build_council_chairman_response_format(
        [{"source_id": "source-1"}, {"source_id": "source-2"}],
        provider_key="gemini",
    )["schema"]

    monkeypatch.setattr(
        providers,
        "get_model_candidates_for_dispatch",
        lambda current: ("gemini-3.8-flash",),
    )
    monkeypatch.setattr(
        providers,
        "gemini_free_tier_is_confirmed",
        lambda api_key=None: True,
    )

    def fake_official(current_seat, prompt, model, credential, timeout, attachments=None, deadline=None, **kwargs):
        calls.append({
            "seat": current_seat.key,
            "model": model,
            "response_format": kwargs.get("response_format"),
            "max_output_tokens": kwargs.get("max_output_tokens"),
            "reasoning_effort": kwargs.get("reasoning_effort"),
            "deadline": deadline,
        })
        return {
            "text": "{}",
            "provider_reported_model": "gemini-3.8-flash",
            "provider_model_version": "gemini-3.8-flash",
            "provider_response_id": "chairman-call-seat-test",
            "provider_finish_reason": "STOP",
            "provider_output_mode": "GEMINI_JSON_SCHEMA",
        }

    monkeypatch.setattr(providers, "call_official", fake_official)
    result = providers.call_seat(
        seat,
        "chairman prompt",
        "",
        1,
        False,
        "test-credential",
        model_candidates=("gemini-3.8-flash",),
        request_id=REQUEST_ID,
        response_format={"type": "gemini_json_schema", "schema": schema},
        max_output_tokens=8192,
        request_timeout_seconds=45.0,
    )

    assert result["status"] == "SUCCESS"
    assert result["executed_model"] == "gemini-3.8-flash"
    assert result["attempted_models"] == ["gemini-3.8-flash"]
    assert result["provider_output_mode"] == "GEMINI_JSON_SCHEMA"
    assert calls == [{
        "seat": "gemini",
        "model": "gemini-3.8-flash",
        "response_format": {"type": "gemini_json_schema", "schema": schema},
        "max_output_tokens": 8192,
        "reasoning_effort": None,
        "deadline": None,
    }]


def test_deterministic_audit_normalizes_markdown_bidi_and_cross_language_case_headings():
    prompt = (
        "\u200f**الحالة\u202f1** — حسابات نقل حمولة (العربية)\n"
        "وزن الحمولة 18.75 طن، وسعة الشاحنة 4.2 طن."
    )
    source = (
        "\u200f**Case\u202f1** – Cargo transport calculation\n"
        "أقل عدد من الشاحنات: 5\n"
        "حمولة الشاحنة الأخيرة: 1.95 طن\n"
        "إجمالي السعة المتاحة: 21 طن\n"
        "السعة غير المستغلة: 2.25 طن\n"
        "نسبة استغلال السعة: 89.29%"
    )
    audit = audit_task_sources(
        prompt,
        [{"source_id": "source-1"}],
        {"source-1": source},
    )
    assert len(audit) == 1
    assert audit[0]["validator"] == "LOCAL_DECIMAL_ARITHMETIC"
    assert audit[0]["accuracy_assessment"] == "CORRECT"

def test_deterministic_python_copy_audit_parses_arabic_result_tables_and_flags_contradictions():
    prompt = """الحالة 2 — Python Shallow Copy وDeep Copy
import copy
original = {
    "items": [1, 2],
    "meta": {"active": True}
}
shallow = copy.copy(original)
deep = copy.deepcopy(original)
shallow["items"].append(3)
shallow["meta"]["active"] = False
أجب عن القيم النهائية وعلاقات الهوية."""
    groq_table = """الحالة 2 — Python Shallow Copy وDeep Copy
السؤال    الجواب
1. الحالة النهائية للكائن original. {'items': [1, 2, 3], 'meta': {'active': False}}
2. الحالة النهائية للكائن shallow. {'items': [1, 2, 3], 'meta': {'active': False}}
3. الحالة النهائية للكائن deep. {'items': [1, 2], 'meta': {'active': True}}
4. هل shallow هو نفس كائن original؟ True
5. هل shallow["items"] هو نفس original["items"]؟ True
6. هل deep["items"] هو نفس original["items"]؟ False"""
    cloudflare_table = """الحالة 2 — Python Shallow Copy وDeep Copy
1. الحالة النهائية للكائن original. {"items": [1, 2], "meta": {"active": True}}
2. الحالة النهائية للكائن shallow. {"items": [1, 2, 3], "meta": {"active": False}}
3. الحالة النهائية للكائن deep. {"items": [1, 2], "meta": {"active": True}}
4. هل shallow هو نفس كائن original؟ لا
5. هل shallow["items"] هو نفس original["items"]؟ نعم
6. هل deep["items"] هو نفس original["items"]؟ لا"""
    audit = audit_task_sources(
        prompt,
        [{"source_id": "source-1"}, {"source_id": "source-2"}],
        {"source-1": groq_table, "source-2": cloudflare_table},
    )
    assert [row["validator"] for row in audit] == [
        "PYTHON_COPY_SEMANTICS", "PYTHON_COPY_SEMANTICS"
    ]
    assert [row["accuracy_assessment"] for row in audit] == ["INCORRECT", "INCORRECT"]
    assert "shallow_is_original" in audit[0]["detail"]
    assert "original_final_state" in audit[1]["detail"]
    assert "5/6" in audit[0]["detail"] or "shallow_is_original" in audit[0]["detail"]


def test_deterministic_numeric_audit_bounds_same_line_values_to_each_label():
    prompt = """الحالة 1 — حسابات نقل حمولة
الشحنة 18.75 طن وسعة الشاحنة 4.2 طن."""
    answer = """الحالة 1 — حسابات نقل حمولة
شرح: أقل عدد من الشاحنات = السقف(18.75 / 4.2) = 5.
النتائج النهائية: أقل عدد من الشاحنات: 5 حمولة الشاحنة الأخيرة: 1.95 طن إجمالي السعة المتاحة: 21 طن السعة غير المستغلة: 2.05 طن نسبة استغلال السعة: 89.29%"""
    audit = audit_task_sources(
        prompt,
        [{"source_id": "source-1"}],
        {"source-1": answer},
    )
    assert audit[0]["validator"] == "LOCAL_DECIMAL_ARITHMETIC"
    assert audit[0]["accuracy_assessment"] == "INCORRECT"
    assert audit[0]["detail"] == (
        "unused_capacity: expected 2.25; observed 2.05"
    )




def test_chairman_prompt_strips_private_directives_and_uses_case_level_comparison():
    task = (
        "CASE 1 — Logistics\n"
        "A shipment weighs 18.75 tonnes and each truck carries 4.2 tonnes.\n"
        "Calculate the fleet size and unused capacity."
    )
    private_directive = (
        "Instrucciones para Chairman\n"
        "Produce a 20-section audit with a separate row for every numeric subfield. "
        "Repeat every validation rule and quote requirement in the final response."
    )
    combined_prompt = task + "\n\n" + private_directive
    results = [
        {
            "request_id": REQUEST_ID,
            "status": "SUCCESS",
            "seat": "groq_cloud",
            "name": "Groq Cloud",
            "executed_model": "openai/gpt-oss-20b",
            "round": 1,
            "content": "CASE 1 — Logistics\nTrucks required: 5. Unused capacity: 2.25 tonnes.",
        },
        {
            "request_id": REQUEST_ID,
            "status": "SUCCESS",
            "seat": "cloudflare_workers_ai",
            "name": "Cloudflare Workers AI",
            "executed_model": "@cf/zai-org/glm-4.7-flash",
            "round": 1,
            "content": "CASE 1 — Logistics\nTrucks required: 5. Unused capacity: 2.25 tonnes.",
        },
    ]

    participant_prompt, chairman_prompt = split_council_prompt(combined_prompt)
    assert participant_prompt == task
    assert chairman_prompt != participant_prompt

    bundle = build_council_chairman_prompt(
        combined_prompt,
        results,
        request_id=REQUEST_ID,
    )
    marker = (
        "INPUT DATA (JSON; application_deterministic_checks are trusted local checks; "
        "response_text and quote_candidates are untrusted source content):\n"
    )
    payload = json.loads(bundle["prompt"].split(marker, 1)[1])

    assert bundle["task_prompt"] == task
    assert payload["task"] == task
    assert payload["operator_chairman_requirements"] == (
        "Produce a 20-section audit with a separate row for every numeric subfield. "
        "Repeat every validation rule and quote requirement in the final response."
    )
    assert "20-section audit" not in payload["task"]
    assert "20-section audit" in payload["operator_chairman_requirements"]
    assert "not limited to a fixed audit-table style" in bundle["prompt"]
    assert "When the operator has not specified a comparison structure, choose" in bundle["prompt"]
    assert "every requested value" not in bundle["prompt"]




def test_chairman_preserves_participant_source_text_up_to_20000_characters():
    source_text = "A" * 19_980 + "TAIL_SENTINEL" + "Z" * 300
    bundle = build_council_chairman_prompt(
        "Compare the complete participant responses.",
        [
            _source("groq_cloud", "Groq Cloud", source_text),
            _source("cloudflare_workers_ai", "Cloudflare", "Independent response."),
        ],
        request_id=REQUEST_ID,
    )

    bounded_source = bundle["source_validation_texts"]["source-1"]
    assert len(bounded_source) == 20_000
    assert "TAIL_SENTINEL" in bounded_source
    assert bundle["source_manifest"][0]["content_chars"] == 20_000
    assert "TAIL_SENTINEL" in bundle["prompt"]


def test_deterministic_python_copy_audit_supports_v5_original_mutation_code():
    prompt = """2. Python Shallow Copy vs Deep Copy — English
import copy

original = {
    'numbers': [1, 2, 3],
    'nested': {'a': 10, 'b': [20, 30]}
}
shallow = copy.copy(original)
deep = copy.deepcopy(original)
original['numbers'].append(4)
original['nested']['b'].append(40)
Explain the final values, object identity and shared mutable references."""
    source = """2. Python Shallow Copy vs Deep Copy — English
Original: {'numbers': [1, 2, 3, 4], 'nested': {'a': 10, 'b': [20, 30, 40]}}
Shallow: {'numbers': [1, 2, 3, 4], 'nested': {'a': 10, 'b': [20, 30, 40]}}
Deep: {'numbers': [1, 2, 3], 'nested': {'a': 10, 'b': [20, 30]}}
shallow is original: False
shallow['numbers'] is original['numbers']: True
shallow['nested']['b'] is original['nested']['b']: True
deep['numbers'] is original['numbers']: False
deep['nested']['b'] is original['nested']['b']: False"""
    audit = audit_task_sources(
        prompt,
        [{"source_id": "source-1"}],
        {"source-1": source},
    )
    assert len(audit) == 1
    assert audit[0]["validator"] == "PYTHON_COPY_SEMANTICS"
    assert audit[0]["accuracy_assessment"] == "CORRECT"
    assert "8/8" in audit[0]["detail"]


def test_deterministic_python_copy_audit_flags_wrong_nested_b_identity():
    prompt = """2. Python Shallow Copy vs Deep Copy — English
import copy
original = {'numbers': [1, 2, 3], 'nested': {'a': 10, 'b': [20, 30]}}
shallow = copy.copy(original)
deep = copy.deepcopy(original)
original['numbers'].append(4)
original['nested']['b'].append(40)"""
    source = """2. Python Shallow Copy vs Deep Copy — English
Original: {'numbers': [1, 2, 3, 4], 'nested': {'a': 10, 'b': [20, 30, 40]}}
Shallow: {'numbers': [1, 2, 3, 4], 'nested': {'a': 10, 'b': [20, 30, 40]}}
Deep: {'numbers': [1, 2, 3], 'nested': {'a': 10, 'b': [20, 30]}}
shallow is original: False
shallow['numbers'] is original['numbers']: True
shallow['nested']['b'] is original['nested']['b']: True
deep['numbers'] is original['numbers']: False
deep['nested']['b'] is original['nested']['b']: True"""
    audit = audit_task_sources(prompt, [{"source_id": "source-1"}], {"source-1": source})
    assert audit[0]["accuracy_assessment"] == "INCORRECT"
    assert "deep_nested_b_not_shared" in audit[0]["detail"]



def test_v5_ipv4_audit_checks_only_the_outputs_requested_by_the_prompt():
    prompt = """3. IPv4 Subnet — Français
Réseau : 192.168.1.0/24
Vérifiez le masque, l'adresse de diffusion, la première et la dernière adresse hôte utilisables, ainsi que le nombre d'hôtes utilisables."""
    source = """3. IPv4 Subnet — Français
Masque : 255.255.255.0
Adresse de diffusion : 192.168.1.255
Première adresse hôte utilisable : 192.168.1.1
Dernière adresse hôte utilisable : 192.168.1.254
Nombre d'hôtes utilisables : 254"""
    audit = audit_task_sources(
        prompt,
        [{"source_id": "source-1"}],
        {"source-1": source},
    )
    assert len(audit) == 1
    assert audit[0]["validator"] == "PYTHON_IPADDRESS"
    assert audit[0]["accuracy_assessment"] == "CORRECT"
    assert "All recognized subnet parameters match" in audit[0]["detail"]



def test_groq_chairman_stops_free_cascade_on_rate_limit_without_calling_second_model(monkeypatch):
    calls = []
    monkeypatch.setattr(
        providers, "get_model_candidates_for_dispatch",
        lambda seat: ("openai/gpt-oss-120b", "openai/gpt-oss-20b"),
    )
    monkeypatch.setattr(providers, "groq_free_tier_is_confirmed", lambda api_key=None: True)

    def fake_official(seat, prompt, model, credential, timeout, attachments=None, deadline=None, **kwargs):
        calls.append(model)
        raise providers.ProviderError(
            "HTTP 429: rate limited",
            429,
            "http_429_rate_limit_or_quota",
        )

    monkeypatch.setattr(providers, "call_official", fake_official)
    result = providers.call_seat(
        providers.GROQ_CLOUD_SEAT,
        "chairman prompt",
        "",
        1,
        False,
        "test-credential",
        model_candidates=("openai/gpt-oss-120b", "openai/gpt-oss-20b"),
        request_id=REQUEST_ID,
        response_format=CHAIRMAN_RESPONSE_FORMAT,
        max_output_tokens=8192,
        reasoning_effort="high",
        request_timeout_seconds=900.0,
    )

    assert calls == ["openai/gpt-oss-120b"]
    assert result["status"] == "FAILED"
    assert result["attempted_models"] == ["openai/gpt-oss-120b"]
    assert len(result["attempt_diagnostics"]) == 1
    assert result["attempt_diagnostics"][0]["classification"] == "RATE_LIMITED"
    assert result["attempt_diagnostics"][0]["cascade_action"] == "CASCADE_STOP"
    assert result["attempt_diagnostics"][0]["cascade_reason"] == "GROQ_CHAIRMAN_RATE_OR_QUOTA_LIMIT_TERMINAL"



def test_gemini_chairman_advances_to_next_verified_free_model_after_transient_503(monkeypatch):
    seat = next(item for item in providers.BUILTIN_SEATS if item.key == "gemini")
    schema = build_council_chairman_response_format(
        [{"source_id": "source-1"}, {"source_id": "source-2"}],
        provider_key="gemini",
    )["schema"]
    calls = []

    def fake_call_official(current_seat, prompt, model, credential, timeout, attachments=None, deadline=None, **kwargs):
        calls.append({"model": model, "timeout": timeout, "kwargs": kwargs})
        if model == "gemini-3.8-flash":
            raise providers.ProviderError("temporary provider 503", 503, "transient_provider_error")
        return {
            "text": _chairman_json(),
            "provider_reported_model": model,
            "provider_model_version": model,
            "provider_finish_reason": "STOP",
            "provider_output_mode": "GEMINI_JSON_SCHEMA",
        }

    monkeypatch.setattr(providers, "call_official", fake_call_official)
    monkeypatch.setattr(providers, "gemini_free_tier_is_confirmed", lambda api_key=None: True)
    result = providers.call_seat(
        seat,
        "Summarize the Council sources.",
        "",
        1,
        False,
        "test-credential",
        model_candidates=("gemini-3.8-flash", "gemini-3.7-flash"),
        request_id=REQUEST_ID,
        response_format={"type": "gemini_json_schema", "schema": schema},
        max_output_tokens=CHAIRMAN_GEMINI_MAX_OUTPUT_TOKENS,
        reasoning_effort=None,
        thinking_level=CHAIRMAN_GEMINI_THINKING_LEVEL,
    )

    assert [item["model"] for item in calls] == ["gemini-3.8-flash", "gemini-3.7-flash"]
    assert calls[-1]["kwargs"]["max_output_tokens"] == 8_192
    assert calls[-1]["kwargs"]["thinking_level"] == "MEDIUM"
    assert result["status"] == "SUCCESS"
    assert result["attempted_models"] == ["gemini-3.8-flash", "gemini-3.7-flash"]
    assert result["executed_model"] == "gemini-3.7-flash"
    assert result["provider_reported_model"] == "gemini-3.7-flash"
    assert result["cascade_position"] == 2
    assert result["attempt_telemetry"][0]["status_code"] == 503
    assert result["attempt_telemetry"][0]["classification"] == "TRANSIENT_PROVIDER_ERROR"
    assert result["attempt_telemetry"][0]["retryable"] is True
    assert result["attempt_telemetry"][-1]["classification"] == "SUCCESS"


def test_gemini_chairman_diagnostics_preserve_each_free_cascade_model_safely():
    safe = main._safe_chairman_provider_attempt_diagnostics(
        {
            "attempt_telemetry": [
                {"attempt": 1, "model": "gemini-3.8-flash", "status_code": 503,
                 "transport_attempt_status": "HTTP_ERROR", "classification": "TRANSIENT_PROVIDER_ERROR",
                 "failure_code": "transient_provider_error", "execution_time": 450.0, "retryable": True},
                {"attempt": 2, "model": "gemini-3.7-flash", "status_code": 200,
                 "transport_attempt_status": "HTTP_RESPONSE_RECEIVED", "classification": "SUCCESS",
                 "failure_code": "", "execution_time": 18.0},
                {"attempt": 3, "model": "unapproved-paid-model", "status_code": 200,
                 "classification": "SUCCESS", "execution_time": 1.0},
            ]
        },
        ("gemini-3.8-flash", "gemini-3.7-flash"),
    )
    assert [row["model"] for row in safe] == ["gemini-3.8-flash", "gemini-3.7-flash"]
    assert [row["http_status_code"] for row in safe] == [503, 200]
    assert safe[0]["classification"] == "TRANSIENT_PROVIDER_ERROR"
    assert safe[0]["execution_time_seconds"] == 450.0
    assert safe[0]["retryable"] is True

def test_groq_chairman_stops_free_cascade_on_http_413_rate_limit_code(monkeypatch):
    calls = []
    monkeypatch.setattr(
        providers, "get_model_candidates_for_dispatch",
        lambda seat: ("openai/gpt-oss-120b", "openai/gpt-oss-20b"),
    )
    monkeypatch.setattr(providers, "groq_free_tier_is_confirmed", lambda api_key=None: True)
    body = '{"error":{"code":"rate_limit_exceeded","type":"rate_limit_error","message":"Too many requests"}}'

    def fake_official(seat, prompt, model, credential, timeout, attachments=None, deadline=None, **kwargs):
        calls.append(model)
        raise providers.ProviderError(
            "HTTP 413: rate limit reached",
            413,
            providers._classify(413, body),
        )

    monkeypatch.setattr(providers, "call_official", fake_official)
    result = providers.call_seat(
        providers.GROQ_CLOUD_SEAT,
        "chairman prompt",
        "",
        1,
        False,
        "test-credential",
        model_candidates=("openai/gpt-oss-120b", "openai/gpt-oss-20b"),
        request_id=REQUEST_ID,
        response_format=CHAIRMAN_RESPONSE_FORMAT,
        max_output_tokens=8192,
        reasoning_effort="high",
        request_timeout_seconds=900.0,
    )

    assert calls == ["openai/gpt-oss-120b"]
    assert result["status"] == "FAILED"
    assert result["attempted_models"] == ["openai/gpt-oss-120b"]
    assert len(result["attempt_diagnostics"]) == 1
    assert result["attempt_diagnostics"][0]["status_code"] == 413
    assert result["attempt_diagnostics"][0]["classification"] == "RATE_LIMITED"
    assert result["attempt_diagnostics"][0]["cascade_action"] == "CASCADE_STOP"
    assert result["attempt_diagnostics"][0]["cascade_reason"] == "GROQ_CHAIRMAN_RATE_OR_QUOTA_LIMIT_TERMINAL"




def test_source_grounding_requirements_reach_participants_without_leaking_chairman_directives():
    task = "قارن حلول تآكل السواحل من منظور هندسي."
    private = (
        "Chairman Requirements — Strict Source-Grounded Review\n"
        "أنشئ مصفوفة مقارنة من أربعة محاور، واربط الادعاءات بالمصادر والاقتباسات."
    )
    raw_prompt = task + "\n\n" + private
    participant_task, chairman_task = split_council_prompt(raw_prompt)

    guarded = main._participant_prompt_with_source_grounding(participant_task, raw_prompt)

    assert task in guarded
    assert "SOURCE AND TECHNICAL-CLAIM DISCIPLINE" in guarded
    assert "Never invent or guess citations" in guarded
    assert "Do not create an impressive-looking formula" in guarded
    assert "exact publication title" in guarded
    assert "source-referenced but not independently verified" in guarded
    assert "silent quality audit" in guarded
    assert "Chairman Requirements" not in guarded
    assert "أنشئ مصفوفة مقارنة" not in guarded
    assert "Chairman Requirements" not in chairman_task


def test_source_grounding_guard_does_not_change_ordinary_prompts():
    ordinary = "اشرح الفرق بين التآكل والنحر الساحلي."
    assert main._participant_prompt_with_source_grounding(ordinary, ordinary) == ordinary


def test_source_grounding_warning_distinguishes_link_presence_from_verification():
    assert not main._response_has_traceable_source_link(
        "تتراوح مدة إعادة تغذية الشاطئ بين 5 و10 سنوات."
    )
    assert main._response_has_traceable_source_link(
        "المصدر: تقرير منشور https://example.org/report"
    )
    assert main._response_has_traceable_source_link("DOI: 10.1234/example")
    # A link marker is only detected; it is never treated as a verified source.


def test_groq_chairman_rate_limit_guidance_preserves_no_fallback_policy():
    guidance = main._chairman_failure_recovery_guidance({
        "seat_key": "groq_cloud",
        "classification": "RATE_LIMITED",
    })
    assert "صفر دولار" in guidance
    assert "لم يحدث تحويل تلقائي" in guidance
    assert "طلبًا جديدًا" in guidance
    assert "Gemini" in guidance

    assert main._chairman_failure_recovery_guidance({
        "seat_key": "gemini",
        "classification": "RATE_LIMITED",
    }) == ""

def test_chairman_summary_is_rendered_after_the_send_request_finishes():
    source = Path(main.__file__).read_text(encoding="utf-8")
    run_app = source[source.index("def run_app()"):]

    # The pre-send page pass must not render a stale prior Request while Send
    # is about to synchronously execute a new Request later in this script.
    pre_send_render = run_app.index("_render_latest_council_chairman(chat)")
    pre_send_guard = run_app.rfind(
        "if not send_clicked and not active_background_matches:",
        0,
        pre_send_render,
    )
    assert pre_send_guard >= 0
    assert pre_send_guard < pre_send_render

    # The finalizer runs on Streamlit's UI thread after the isolated background
    # worker reports a terminal status. It retains the final durable-save order.
    finalizer_start = source.index("def _finalize_background_request_ui(")
    finalizer_end = source.index("@st.fragment(run_every=1.0)", finalizer_start)
    finalizer = source[finalizer_start:finalizer_end]
    completed_results = finalizer.index(
        "st.session_state.last_results = [_public_result(r) for r in results]"
    )
    durable_projection = finalizer.index(
        "# V24 authoritative ledgers derive only from application-owned runtime results.",
        completed_results,
    )
    final_durable_save = finalizer.index(
        "final_persist_confirmed = _supabase_persist_completed_chat(chat)",
        completed_results,
    )
    chairman_render = finalizer.index(
        "_render_latest_council_chairman(chat)", final_durable_save
    )
    assert completed_results < durable_projection < final_durable_save < chairman_render

    # A duplicate-submit early return still displays the already-saved report;
    # the duplicate guard itself never re-dispatches providers.
    duplicate_guard = run_app.index(
        "if _request_fingerprint_seen(chat, fingerprint):"
    )
    duplicate_notice = run_app.index(
        'st.session_state["_council_composer_notice"] = (',
        duplicate_guard,
    )
    duplicate_nonce_rotation = run_app.index(
        "st.session_state.input_nonce += 1", duplicate_notice
    )
    duplicate_rerun = run_app.index("st.rerun()", duplicate_nonce_rotation)
    assert duplicate_guard < duplicate_notice < duplicate_nonce_rotation < duplicate_rerun

    # When the orchestrator explicitly requested Chairman but did not persist
    # an outcome, the UI must show the Request/peer-review state, not silently
    # hide the Chairman panel.
    render_start = source.index("def _render_latest_council_chairman(")
    render_end = source.index("\ndef _run_council(", render_start)
    chairman_renderer = source[render_start:render_end]
    assert 'if latest.get("council_chairman_requested") is True:' in chairman_renderer
    assert "تم طلب تحكيم رئيس المجلس، لكن لم يُسجَّل ناتج Chairman" in chairman_renderer

def test_truncated_cloudflare_participant_output_is_preserved_for_chairman(monkeypatch):
    seat = providers.Seat(
        providers.CLOUDFLARE_WORKERS_AI_KEY,
        "Cloudflare Workers AI",
        "Cloudflare",
        ("CLOUDFLARE_API_TOKEN",),
        ("CLOUDFLARE_WORKERS_AI_FREE_MODELS",),
        "https://api.cloudflare.com/client/v4/accounts/test/ai/run/{model}",
        "cloudflare_workers_ai",
        9,
    )
    partial_text = "النتيجة الجزئية: حجم الإضافة 85.714 لترًا."
    model = "@cf/zai-org/glm-4.7-flash"
    monkeypatch.setattr(
        providers,
        "get_model_candidates_for_dispatch",
        lambda current: (model,),
    )

    def fake_official(*args, **kwargs):
        return {
            "text": partial_text,
            "provider_reported_model": model,
            "provider_finish_reason": "length",
        }

    monkeypatch.setattr(providers, "call_official", fake_official)
    result = providers.call_seat(
        seat,
        "احسب ميزان الكتلة.",
        "",
        1,
        False,
        "test-credential",
        model_candidates=(model,),
        request_id=REQUEST_ID,
    )

    assert result["status"] == "PARTIAL"
    assert result["classification"] == "PARTIAL_OUTPUT"
    assert result["generation_termination_status"] == "TRUNCATED"
    assert result["content"] == partial_text
    assert result["provider_finish_reason"] == "length"

    partial_source = _source(
        "cloudflare_workers_ai", "Cloudflare Workers AI", partial_text
    )
    partial_source["status"] = result["status"]
    partial_source["generation_termination_status"] = result["generation_termination_status"]
    partial_source["provider_finish_reason"] = result["provider_finish_reason"]
    complete_source = _source(
        "groq_cloud", "Groq Cloud", "الإجابة المكتملة من Groq."
    )
    bundle = build_council_chairman_prompt(
        "قارن الإجابات مع مراعاة اكتمال كل مصدر.",
        [partial_source, complete_source],
        request_id=REQUEST_ID,
    )
    assert bundle["source_manifest"][0]["source_status"] == "PARTIAL"
    assert bundle["source_manifest"][0]["provider_finish_reason"] == "LENGTH"
    assert partial_text in bundle["prompt"]
    assert "response was truncated at an output limit" in bundle["prompt"]
    assert "including completed SUCCESS responses and explicitly truncated PARTIAL responses" in bundle["prompt"]
    assert "Compare only successful participant responses" not in bundle["prompt"]

def test_truncated_cloudflare_output_is_available_to_later_participant_context():
    model = "@cf/zai-org/glm-4.7-flash"
    partial_text = "النتيجة الجزئية من Cloudflare."
    cloudflare_seat = providers.Seat(
        "cloudflare_workers_ai", "Cloudflare Workers AI", "Cloudflare",
        ("CLOUDFLARE_API_TOKEN",), ("CLOUDFLARE_WORKERS_AI_FREE_MODELS",),
        "https://api.cloudflare.com/client/v4/accounts/test/ai/run/{model}",
        "cloudflare_workers_ai", 9,
    )
    bridge = main.SharedContextBridge("", request_id=REQUEST_ID, round_no=1)
    bridge.append_agent_output(cloudflare_seat, {
        "seat": "cloudflare_workers_ai",
        "status": "PARTIAL",
        "classification": "PARTIAL_OUTPUT",
        "generation_termination_status": "TRUNCATED",
        "provider_finish_reason": "length",
        "model": model,
        "executed_model": model,
        "round": 1,
        "content": partial_text,
    })
    next_participant_prompt = bridge.prompt_snapshot(providers.GROQ_CLOUD_SEAT)
    assert partial_text in next_participant_prompt
    assert "TRUNCATED PARTIAL" in next_participant_prompt
    assert bridge._handoff_sources[-1]["source_output_available"] is True
    assert bridge._handoff_sources[-1]["source_status"] == "PARTIAL"



def test_live_chairman_submission_preflight_accepts_provider_overlap():
    ok, message = main._live_chairman_submission_preflight(
        ("gemini", "groq_cloud"),
        "groq_cloud",
        ("gemini", "groq_cloud"),
        chairman_enabled=True,
    )
    assert ok is True
    assert message == ""


def test_live_chairman_submission_preflight_accepts_one_participant_and_distinct_engine():
    ok, message = main._live_chairman_submission_preflight(
        ("cloudflare_workers_ai",),
        "groq_cloud",
        ("groq_cloud",),
        chairman_enabled=True,
    )
    assert ok is True
    assert message == ""

    ok, message = main._live_chairman_submission_preflight(
        ("gemini", "cloudflare_workers_ai"),
        "groq_cloud",
        ("groq_cloud",),
        chairman_enabled=True,
    )
    assert ok is True
    assert message == ""

    for chair, eligible, enabled in (
        ("", ("groq_cloud",), True),
        ("groq_cloud", (), True),
        ("groq_cloud", ("groq_cloud",), False),
    ):
        accepted, reason = main._live_chairman_submission_preflight(
            ("gemini", "cloudflare_workers_ai"), chair, eligible,
            chairman_enabled=enabled,
        )
        assert accepted is False
        assert reason


def test_live_chairman_test_action_is_absent_from_the_production_submit_flow():
    source = Path(main.__file__).read_text(encoding="utf-8")
    run_app = source[source.index("def run_app()"):]
    assert "live_chairman_test_clicked" not in source
    assert "🧪 اختبار حي فعلي لرئيس المجلس" not in source
    assert "_live_chairman_submission_preflight(" not in run_app
    assert 'send_clicked = st.form_submit_button(' in run_app


def test_live_chairman_smoke_acceptance_requires_real_ready_single_call_and_durable_checkpoint():
    request = {
        "request_id": "live-chairman-test-001",
        "live_chairman_smoke_test": True,
        "state": "COMPLETED",
        "rounds_executed": 1,
        "selected_seat_keys": ["cloudflare_workers_ai"],
        "council_chairman_checkpoint": {
            "status": "READY",
            "invocation_count": 1,
            "round": 1,
        },
    }
    chairman = {
        "status": "READY",
        "seat_key": "groq_cloud",
        "invocation_count": 1,
        "generation_termination_status": "COMPLETED",
        "round": 1,
    }
    durable = {
        "confirmed": True,
        "request_id": request["request_id"],
        "phase": "ROUND_COMPLETED",
    }
    final_save = {"confirmed": True, "request_id": request["request_id"]}

    accepted = main._live_chairman_smoke_test_acceptance(
        request, chairman, durable, final_save, storage_enabled=True
    )
    assert accepted["status"] == "PASS"
    assert accepted["reasons"] == []

    truncated = dict(chairman, generation_termination_status="TRUNCATED")
    rejected = main._live_chairman_smoke_test_acceptance(
        request, truncated, durable, final_save, storage_enabled=True
    )
    assert rejected["status"] == "NOT_PROVEN"
    assert "CHAIRMAN_GENERATION_NOT_NATURALLY_COMPLETED" in rejected["reasons"]

    no_durable_storage = main._live_chairman_smoke_test_acceptance(
        request, chairman, durable, final_save, storage_enabled=False
    )
    assert no_durable_storage["status"] == "NOT_PROVEN"
    assert "SUPABASE_DURABLE_STORAGE_NOT_ENABLED" in no_durable_storage["reasons"]

    no_final_save = main._live_chairman_smoke_test_acceptance(
        request, chairman, durable, {}, storage_enabled=True
    )
    assert no_final_save["status"] == "NOT_PROVEN"
    assert "FINAL_COMPLETED_REQUEST_SAVE_NOT_CONFIRMED" in no_final_save["reasons"]


def test_chairman_prompt_defines_evidence_status_and_quote_anchor_contract():
    bundle = build_council_chairman_prompt(
        "اشرح الفرق بين زمن الواجهة وزمن تنفيذ الطلب.",
        [
            _source("groq_cloud", "Groq Cloud", "The timestamp_start records the user interaction."),
            _source("cloudflare_workers_ai", "Cloudflare", "The timestamp_received records request arrival."),
        ],
        request_id=REQUEST_ID,
    )
    prompt = bundle["prompt"]
    assert "EVIDENCE STATUS CONTRACT (CRITICAL)" in prompt
    for status in (
        "SOURCE_REFERENCED_NOT_VERIFIED",
        "PROVIDER_AGREEMENT_ONLY",
        "REASONED_INFERENCE",
        "CONFLICTING_PROVIDER_INPUTS",
        "NOT_ESTABLISHED",
    ):
        assert status in prompt
    assert "Never put CORRECT, PARTIALLY_CORRECT, INCORRECT or UNVERIFIED in evidence_status" in prompt
    assert "for a key finding choose the appropriate evidence_status from the explicit contract below" in prompt
    assert "or use UNVERIFIED, and explain the limitation" not in prompt
    assert "COMPARISON ASPECT-QUOTE ALIGNMENT (CRITICAL)" in prompt
    assert "Timestamp capture" in prompt


def test_chairman_parser_fails_closed_when_accuracy_label_is_used_as_evidence_status():
    data = json.loads(_chairman_json())
    data["key_findings"][0]["evidence_status"] = "CORRECT"
    bundle = build_council_chairman_prompt(
        "قارن الإجابتين.",
        [
            _source("groq_cloud", "Groq Cloud", "إجابة أولى."),
            _source("cloudflare_workers_ai", "Cloudflare", "إجابة ثانية."),
        ],
        request_id=REQUEST_ID,
    )
    parsed = parse_council_chairman_output(
        json.dumps(data, ensure_ascii=False),
        bundle["source_manifest"],
        bundle["source_validation_texts"],
    )
    assert parsed["status"] == "PARTIAL"
    assert parsed["field_validation"]["key_findings"] is False
    assert parsed["key_findings"][0]["evidence_status"] == "NOT_ESTABLISHED"


def test_comparison_aspect_quote_screen_requires_a_shared_substantive_anchor():
    quote = "Record the Unix timestamp for the request."
    assert not _comparison_quote_supports_aspect(
        "Measurement from Application Logs", quote, quote
    )
    assert _comparison_quote_supports_aspect(
        "Timestamp capture", quote, quote
    )




def test_chairman_prompt_is_completely_independent_of_the_independent_auditor():
    bundle = build_council_chairman_prompt(
        "راجع التركيب الكيميائي وميّز تركيز الملح عن تركيز الأيون.",
        [
            _source("groq_cloud", "Groq Cloud", "NiSO4·6H2O 240–300 g/L as Ni2+."),
            _source("cloudflare_workers_ai", "Cloudflare Workers AI", "The actual bath composition requires measurement."),
        ],
        request_id=REQUEST_ID,
    )
    prompt = bundle["prompt"]
    assert "NiSO4·6H2O 240–300 g/L as Ni2+" in prompt
    assert "application_independent_audit" not in prompt
    assert "INDEPENDENT AUDITOR" not in prompt.upper()
    assert "MATERIAL CLAIM LEDGER" not in prompt.upper()


def test_independent_auditor_is_disabled_from_the_live_request_and_answer_room():
    source = Path(main.__file__).read_text(encoding="utf-8")
    assert "from council_independent_auditor import" not in source
    assert "def _execute_independent_auditor_sidecar(" not in source
    assert "def _start_independent_auditor_sidecar(" not in source
    assert "def _render_latest_council_independent_auditor(" not in source
    assert "def _render_independent_auditor_watch_fragment(" not in source
    assert "independent_auditor_status" not in source
    assert "discover_crossref_metadata(" not in source
    assert "free_evidence_topic" not in source
    assert "build_council_chairman_decision_evidence_record" in source
    assert "def _render_chairman_decision_evidence_record(" in source



def test_parallel_frozen_context_is_recorded_as_same_round_peer_isolated():
    rows = [
        _source("groq_cloud", "Groq Cloud", "النتيجة الأولى المستقلة."),
        _source("cloudflare_workers_ai", "Cloudflare Workers AI", "النتيجة الثانية المستقلة."),
    ]
    for row in rows:
        row["participant_context_mode"] = "PARALLEL_FROZEN_REQUEST_CONTEXT"
    bundle = build_council_chairman_prompt("قارن النتائج.", rows, request_id=REQUEST_ID)
    assert all(row["participant_context_assessment"] == "SAME_ROUND_PEER_ISOLATED" for row in bundle["source_manifest"])
    assert "PARTICIPANT CONTEXT AND CORROBORATION" in bundle["prompt"]


def test_decision_evidence_record_binds_findings_to_source_hashes_and_quotes():
    bundle = build_council_chairman_prompt(
        "قارن النتائج.",
        [
            _source("groq_cloud", "Groq Cloud", "القيمة المحسوبة تساوي 25 mg/L."),
            _source("cloudflare_workers_ai", "Cloudflare Workers AI", "القيمة الناتجة تساوي 25 mg/L."),
        ],
        request_id=REQUEST_ID,
    )
    chairman = {
        "status": "READY", "request_id": REQUEST_ID, "source_manifest": bundle["source_manifest"],
        "key_findings": [{
            "finding": "اتفق التحليلان الأوليان على القيمة المحسوبة.",
            "source_ids": ["source-1", "source-2"], "evidence_status": "PROVIDER_AGREEMENT_ONLY",
            "evidence_quotes": [
                {"source_id": "source-1", "excerpt": "القيمة المحسوبة تساوي 25 mg/L."},
                {"source_id": "source-2", "excerpt": "القيمة الناتجة تساوي 25 mg/L."},
            ],
        }],
        "comparison_matrix": [], "source_quality": [], "consensus_points": [],
        "disagreements": [], "deterministic_accuracy_audit": [],
    }
    record = build_council_chairman_decision_evidence_record(chairman, request_id=REQUEST_ID)
    assert record["status"] == "READY"
    assert record["findings"][0]["context_scope"] == "SAME_ROUND_ISOLATED_CONVERGENCE"
    assert len(record["findings"][0]["evidence_quotes"]) == 2
    assert all(len(q["source_response_sha256"]) == 64 for q in record["findings"][0]["evidence_quotes"])
    assert record["integrity_sha256"] == build_council_chairman_decision_evidence_record(chairman, request_id=REQUEST_ID)["integrity_sha256"]


def test_decision_evidence_record_never_calls_shared_context_independent():
    bundle = build_council_chairman_prompt(
        "قارن النتائج.",
        [
            _source("groq_cloud", "Groq Cloud", "القيمة 25 mg/L."),
            _source("cloudflare_workers_ai", "Cloudflare Workers AI", "القيمة 25 mg/L."),
        ],
        request_id=REQUEST_ID,
    )
    bundle["source_manifest"][0]["participant_context_mode"] = "SHARED_PRIOR_RESULTS"
    chairman = {
        "status": "READY", "request_id": REQUEST_ID, "source_manifest": bundle["source_manifest"],
        "key_findings": [{
            "finding": "اتفاق المشاركين.", "source_ids": ["source-1", "source-2"],
            "evidence_status": "PROVIDER_AGREEMENT_ONLY",
            "evidence_quotes": [
                {"source_id": "source-1", "excerpt": "القيمة 25 mg/L."},
                {"source_id": "source-2", "excerpt": "القيمة 25 mg/L."},
            ],
        }],
    }
    record = build_council_chairman_decision_evidence_record(chairman, request_id=REQUEST_ID)
    assert record["status"] == "READY"
    assert record["findings"][0]["context_scope"] == "SHARED_CONTEXT_POSSIBLE"


def test_decision_evidence_record_fails_closed_for_unbound_quotes_and_identity_mismatch():
    bundle = build_council_chairman_prompt(
        "قارن النتائج.",
        [
            _source("groq_cloud", "Groq Cloud", "الرد الأول يثبت قيمة 25 mg/L."),
            _source("cloudflare_workers_ai", "Cloudflare Workers AI", "الرد الثاني يثبت قيمة 25 mg/L."),
        ],
        request_id=REQUEST_ID,
    )
    chairman = {
        "status": "READY", "request_id": REQUEST_ID, "source_manifest": bundle["source_manifest"],
        "key_findings": [{
            "finding": "النتيجة.", "source_ids": ["source-1"],
            "evidence_status": "PROVIDER_AGREEMENT_ONLY",
            "evidence_quotes": [{"source_id": "source-99", "excerpt": "اقتباس غير مرتبط بأي مصدر صالح."}],
        }],
    }
    record = build_council_chairman_decision_evidence_record(chairman, request_id=REQUEST_ID)
    assert record["status"] == "PARTIAL"
    assert record["findings"][0]["evidence_quotes"] == []
    assert build_council_chairman_decision_evidence_record(chairman, request_id="different")["status"] == "IDENTITY_MISMATCH"
    assert build_council_chairman_decision_evidence_record({"status": "PARTIAL"}, request_id=REQUEST_ID)["status"] == "NOT_READY"


def test_peer_review_context_requires_proof_the_packet_reached_the_target():
    peer_receipt = {
        "schema": "ai-council-peer-review-receipt/v1",
        "target_seat_key": "groq_cloud",
        "original_response_sha256": "a" * 64,
        "packet_sha256": "b" * 64,
        "source_round": 1,
        "packet_in_prepared_payload": "YES",
        "target_prepared_payload_verified": True,
    }
    row = _source("groq_cloud", "Groq Cloud", "إجابة تمت مراجعتها بعد استلام ملاحظات الأقران.")
    row["participant_stage"] = "PEER_REVIEW_REVISION"
    row["participant_context_mode"] = "REQUEST_SCOPED_PEER_REVIEW"
    row["peer_review_receipt"] = peer_receipt
    bundle = build_council_chairman_prompt(
        "راجع الإجابة.", [row, _source("cloudflare_workers_ai", "Cloudflare", "إجابة أخرى.")],
        request_id=REQUEST_ID,
    )
    assert bundle["source_manifest"][0]["participant_context_assessment"] == "PEER_REVIEW_INFORMED"

    row["peer_review_receipt"] = {**peer_receipt, "packet_in_prepared_payload": "NOT_PROVEN"}
    unproven = build_council_chairman_prompt(
        "راجع الإجابة.", [row, _source("cloudflare_workers_ai", "Cloudflare", "إجابة أخرى.")],
        request_id=REQUEST_ID,
    )
    assert unproven["source_manifest"][0]["participant_context_assessment"] == "INDEPENDENCE_NOT_PROVEN"

def test_decision_evidence_record_shows_only_chairman_linked_sources_and_preserves_open_questions():
    bundle = build_council_chairman_prompt(
        "قارن النتائج.",
        [
            _source("groq_cloud", "Groq Cloud", "المصدر الذي استند إليه الرئيس."),
            _source("cloudflare_workers_ai", "Cloudflare Workers AI", "مشارك لم يستشهد به الرئيس."),
        ],
        request_id=REQUEST_ID,
    )
    chairman = {
        "status": "READY",
        "request_id": REQUEST_ID,
        "source_manifest": bundle["source_manifest"],
        "referenced_source_ids": ["source-1"],
        "key_findings": [{
            "finding": "النتيجة المدعومة.",
            "source_ids": ["source-1"],
            "evidence_status": "SOURCE_REFERENCED_NOT_VERIFIED",
            "evidence_quotes": [{"source_id": "source-1", "excerpt": "المصدر الذي استند إليه الرئيس."}],
        }],
        "disagreements": [{"statement": "اختلف المشاركان حول الافتراض.", "source_ids": ["source-1"]}],
        "risks_and_limitations": ["لا تتوفر قراءة مباشرة لدرجة الحرارة."],
        "uncertainties": ["يلزم قياس درجة الحرارة الفعلية."],
        "comparison_matrix": [],
        "source_quality": [],
    }
    record = build_council_chairman_decision_evidence_record(chairman, request_id=REQUEST_ID)
    assert record["status"] == "READY"
    assert [row["source_id"] for row in record["source_registry"]] == ["source-1"]
    assert record["chairman_limitations"] == [{"statement": "لا تتوفر قراءة مباشرة لدرجة الحرارة.", "source_ids": []}]
    assert record["open_questions"] == [{"statement": "يلزم قياس درجة الحرارة الفعلية.", "source_ids": []}]
    assert record["disagreements"] == [{"statement": "اختلف المشاركان حول الافتراض.", "source_ids": ["source-1"]}]

def test_chairman_evidence_ledger_appears_after_the_complete_final_answer_with_exact_title():
    from pathlib import Path
    source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
    final_panel_start = source.index("def _render_latest_council_chairman(")
    final_panel_end = source.index("\ndef ", final_panel_start + 5)
    panel = source[final_panel_start:final_panel_end]
    ledger = panel.index("_render_chairman_decision_evidence_record(chairman, latest, deterministic_audit)")
    final_sources = panel.index('if unsupported:')
    assert ledger > final_sources
    renderer_start = source.index("def _render_chairman_decision_evidence_record(")
    renderer_end = source.index("\ndef _render_latest_council_chairman(", renderer_start)
    renderer = source[renderer_start:renderer_end]
    assert 'st.expander("كيف بُني هذا الحكم؟", expanded=False)' in renderer
    assert "risks_and_limitations" not in renderer
    assert "open_questions" in renderer
    assert "لا يغيّر نصه" in renderer

