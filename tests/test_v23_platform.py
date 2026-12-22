from production_platform import compact_context, synthesize_council_results, security_audit, provider_health_snapshot, CORE_BASELINE


def test_context_compaction_is_bounded_and_identity_aware():
    text, meta = compact_context([{"role":"user","request_id":"r1","content":"x"*100000}], max_chars=6000)
    assert len(text) <= 6000
    assert meta["digest"]


def test_synthesis_is_application_owned():
    result = synthesize_council_results([
        {"status":"SUCCESS","name":"Gemini","request_id":"r1","round":1,"content":"ok"},
        {"status":"FAILED","name":"Grok","request_id":"r1","round":1},
    ])
    assert result["status"] == "READY"
    assert result["source_request_ids"] == ["r1"]
    assert result["composition"] == "APPLICATION_OWNED_RESULT_SET"


def test_security_audit_does_not_break_baseline_contract():
    report = security_audit([{"messages":[{"role":"assistant","content":"normal"}]}])
    assert report["status"] == "PASS"
    assert report["checks"]["REQUEST_ID_AUTHORITY_PRESERVED"]
    assert CORE_BASELINE.endswith("LIVE-CASCADE")


def test_provider_health_uses_existing_configuration_only():
    class S:
        key="gemini"; name="Gemini"
    rows = provider_health_snapshot([S()], {"gemini": "configured"}, {"gemini": ("model-a",)})
    assert rows[0]["status"] == "READY"
    assert rows[0]["free_models"] == 1


def test_staged_synthesis_counts_unique_participants_not_two_versions_as_two_seats():
    result = synthesize_council_results([
        {
            "status": "SUCCESS",
            "seat": "groq_cloud",
            "name": "Groq Cloud",
            "participant_stage": "INDEPENDENT_FIRST_PASS",
            "request_id": "r-staged",
            "round": 1,
            "content": "original",
        },
        {
            "status": "SUCCESS",
            "seat": "groq_cloud",
            "name": "Groq Cloud",
            "participant_stage": "PEER_REVIEW_REVISION",
            "request_id": "r-staged",
            "round": 2,
            "content": "revision",
        },
        {
            "status": "SUCCESS",
            "seat": "cloudflare_workers_ai",
            "name": "Cloudflare Workers AI",
            "participant_stage": "INDEPENDENT_FIRST_PASS",
            "request_id": "r-staged",
            "round": 1,
            "content": "original",
        },
        {
            "status": "SUCCESS",
            "seat": "cloudflare_workers_ai",
            "name": "Cloudflare Workers AI",
            "participant_stage": "PEER_REVIEW_REVISION",
            "request_id": "r-staged",
            "round": 2,
            "content": "revision",
        },
    ])

    assert result["successful_seats"] == 2
    assert result["successful_result_versions"] == 4
    assert result["successful_seat_keys"] == ["groq_cloud", "cloudflare_workers_ai"]
    assert result["successful_stages"] == ["INDEPENDENT_FIRST_PASS", "PEER_REVIEW_REVISION"]
