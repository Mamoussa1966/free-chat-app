from contextlib import nullcontext
import copy
from types import SimpleNamespace

import main
from main import (
    _latest_seat_execution_result,
    _seat_execution_status,
    _seat_result_has_message,
)


def _request(request_id, results, state="COMPLETED"):
    return {"request_id": request_id, "state": state, "results": results}


def _result(seat, request_id, round_no, status, **kwargs):
    return {
        "seat": seat,
        "request_id": request_id,
        "round": round_no,
        "status": status,
        **kwargs,
    }


def test_latest_result_for_seat_uses_newest_request_and_round():
    chat = {
        "request_records": [
            _request("request-1", [
                _result("claude", "request-1", 1, "SUCCESS", classification="SUCCESS"),
            ]),
            _request("request-2", [
                _result("gemini", "request-2", 1, "SUCCESS", classification="SUCCESS"),
                _result(
                    "claude", "request-2", 1, "PROVIDER_ERROR",
                    classification="PROVIDER_ERROR",
                    dispatch_reason="READY_FREE_MODEL",
                    attempted_models=["claude-free-model"],
                    error="private transport detail must not reach UI",
                ),
                _result("claude", "request-2", 2, "RATE_LIMITED", classification="RATE_LIMITED"),
            ]),
        ]
    }

    latest = _latest_seat_execution_result(chat, "claude")

    assert latest is not None
    assert latest["request_id"] == "request-2"
    assert latest["round"] == 2
    assert latest["status"] == "RATE_LIMITED"
    assert "error" not in latest
    assert "private transport detail" not in str(latest)


def test_latest_result_is_scoped_to_the_requested_seat_and_its_request():
    chat = {
        "request_records": [
            _request("request-1", [
                _result("gemini", "request-1", 1, "SUCCESS"),
                _result("claude", "another-request", 1, "PROVIDER_ERROR"),
            ]),
        ]
    }

    assert _latest_seat_execution_result(chat, "gemini")["status"] == "SUCCESS"
    assert _latest_seat_execution_result(chat, "claude") is None


def test_missing_credentials_and_model_list_have_clear_non_failure_labels():
    missing_credentials = _seat_execution_status({
        "status": "NOT_CONFIGURED",
        "classification": "NOT_CONFIGURED",
        "dispatch_reason": "CREDENTIAL_MISSING",
        "request_id": "r1",
        "round": 1,
    })
    missing_models = _seat_execution_status({
        "status": "NOT_CONFIGURED",
        "classification": "NOT_CONFIGURED",
        "dispatch_reason": "FREE_MODEL_LIST_EMPTY",
        "request_id": "r2",
        "round": 1,
    })

    assert missing_credentials["status"] == "NOT_CONFIGURED"
    assert missing_credentials["reason"] == "اعتماد API غير متوفر لهذا المزوّد."
    assert missing_models["reason"] == "قائمة النماذج المجانية الصريحة غير مهيأة."


def test_provider_failure_is_readable_without_exposing_raw_error():
    status = _seat_execution_status({
        "status": "PROVIDER_ERROR",
        "classification": "PROVIDER_ERROR",
        "request_id": "r3",
        "round": 4,
        "attempted_models": ["provider-free-a", "provider-free-b"],
        "error": "api_key=NEVER_RENDER_THIS",
    })

    assert status["label"] == "فشل التنفيذ بعد قبول الإرسال"
    assert status["request_id"] == "r3"
    assert status["round"] == 4
    assert status["attempted_models"] == ["provider-free-a", "provider-free-b"]
    assert "NEVER_RENDER_THIS" not in str(status)
    assert "error" not in status


def test_success_is_matched_only_to_its_own_request_round_and_seat():
    seat = SimpleNamespace(key="gemini")
    result = {"request_id": "request-9", "round": 2}
    chat = {
        "messages": [
            {
                "request_id": "request-8",
                "round": 2,
                "seat_key": "gemini",
            },
            {
                "request_id": "request-9",
                "round": 1,
                "seat_key": "gemini",
            },
        ]
    }

    assert _seat_result_has_message(chat, seat, result) is False

    chat["messages"].append({
        "request_id": "request-9",
        "round": 2,
        "seat_key": "gemini",
    })
    assert _seat_result_has_message(chat, seat, result) is True


def test_malformed_round_values_do_not_break_message_lookup():
    seat = SimpleNamespace(key="gemini")
    chat = {"messages": [{"request_id": "r", "round": "not-a-number", "seat_key": "gemini"}]}

    assert _seat_result_has_message(chat, seat, {"request_id": "r", "round": 1}) is False


def test_missing_result_does_not_invent_a_provider_failure():
    assert _latest_seat_execution_result({"request_records": []}, "kimi") is None
    assert _latest_seat_execution_result({}, "kimi") is None



def test_historical_not_configured_result_is_distinguished_when_current_setup_exists():
    from main import _historical_not_configured_with_current_setup

    old_result = {"status": "NOT_CONFIGURED", "dispatch_reason": "CREDENTIAL_MISSING"}
    assert _historical_not_configured_with_current_setup(old_result, ("claude-sonnet-4-6",)) is True
    assert _historical_not_configured_with_current_setup(old_result, ()) is False
    assert _historical_not_configured_with_current_setup(
        {"status": "PROVIDER_ERROR"}, ("claude-sonnet-4-6",)
    ) is False


def test_runtime_commit_summary_requires_exact_git_sha_and_source():
    from main import _runtime_commit_summary

    commit = "e5d0d054572e69c2f42990e2ecb2bfb88bf310fa"
    assert _runtime_commit_summary({
        "observed_git_commit_sha": commit,
        "observed_git_commit_source": "git_rev_parse_HEAD",
    }) == (commit, "git_rev_parse_HEAD", True)
    assert _runtime_commit_summary({
        "observed_git_commit_sha": "NOT_AVAILABLE",
        "observed_git_commit_source": "commit_metadata_unavailable",
    }) == ("NOT_PROVEN", "commit_metadata_unavailable", False)
    assert _runtime_commit_summary({
        "observed_git_commit_sha": "abc",
        "observed_git_commit_source": "environment:SOURCE_VERSION",
    }) == ("NOT_PROVEN", "environment:SOURCE_VERSION", False)



def test_saved_success_is_marked_when_current_first_free_model_was_not_attempted():
    from main import _saved_result_uses_different_current_first_model

    saved = {
        "status": "SUCCESS",
        "executed_model": "gemini-3.6-flash",
        "attempted_models": ["gemini-3.6-flash"],
    }
    assert _saved_result_uses_different_current_first_model(
        saved, ("gemini-3.8-flash", "gemini-3.7-flash")
    ) is True
    assert _saved_result_uses_different_current_first_model(
        {**saved, "attempted_models": ["gemini-3.8-flash", "gemini-3.6-flash"]},
        ("gemini-3.8-flash", "gemini-3.7-flash")
    ) is False
    assert _saved_result_uses_different_current_first_model(
        {"status": "PROVIDER_ERROR", "executed_model": "gemini-3.6-flash"},
        ("gemini-3.8-flash",)
    ) is False



def test_internal_control_suppression_marker_is_translated_only_for_display():
    from main import _display_safe_agent_content

    stored = "[AGENT_CONTROL_PROSE_SUPPRESSED]"
    displayed = _display_safe_agent_content(stored)
    assert "[AGENT_CONTROL_PROSE_SUPPRESSED]" not in displayed
    assert "حُجبت تعليمات التحكم الداخلية" in displayed
    assert stored == "[AGENT_CONTROL_PROSE_SUPPRESSED]"


def test_control_suppression_marker_does_not_hide_surrounding_agent_prose():
    from main import _display_safe_agent_content

    displayed = _display_safe_agent_content(
        "[AGENT_CONTROL_PROSE_SUPPRESSED]\nThe agent has no separate user-facing text."
    )
    assert "حُجبت تعليمات التحكم الداخلية" in displayed
    assert "The agent has no separate user-facing text." in displayed


def test_latest_result_exposes_only_safe_saved_attempt_diagnostics():
    secret_text = "private provider payload and authorization=NEVER_RENDER_THIS"
    chat = {
        "request_records": [
            _request("request-safe-telemetry", [
                _result(
                    "cloudflare_workers_ai",
                    "request-safe-telemetry",
                    1,
                    "NO_RESPONSE",
                    classification="NO_RESPONSE",
                    attempted_models=["@cf/zai-org/glm-4.7-flash"],
                    error=secret_text,
                    attempt_telemetry=[{
                        "attempt": 1,
                        "model": "@cf/zai-org/glm-4.7-flash",
                        "status_code": None,
                        "classification": "TIMEOUT",
                        "retryable": False,
                        "execution_time": 19.75,
                        "cascade_action": "CASCADE_STOP",
                        "cascade_reason": secret_text,
                        "final_result": "FAILED",
                        "error": secret_text,
                        "authorization": "Bearer NEVER_RENDER_THIS",
                    }],
                ),
            ]),
        ],
    }

    latest = _latest_seat_execution_result(chat, "cloudflare_workers_ai")

    assert latest is not None
    assert latest["attempt_telemetry"] == [{
        "attempt": 1,
        "model": "@cf/zai-org/glm-4.7-flash",
        "status_code": None,
        "classification": "NO_RESPONSE",
        "execution_time": 19.75,
        "cascade_action": "CASCADE_STOP",
        "retryable": False,
        "final_result": "FAILED",
        "failure_code": "",
        "transport_attempt_status": "NOT_PROVEN",
        "transport_http_status_code": None,
    }]
    assert "error" not in latest
    assert "authorization" not in str(latest)
    assert "NEVER_RENDER_THIS" not in str(latest)
    assert "private provider payload" not in str(latest)


def test_seat_execution_status_carries_only_projected_attempt_telemetry():
    telemetry = [{
        "attempt": 1,
        "model": "free-model",
        "status_code": 429,
        "classification": "RATE_LIMITED",
        "execution_time": 1.234,
        "cascade_action": "CASCADE_STOP",
        "retryable": False,
        "final_result": "FAILED",
        "failure_code": "",
        "transport_attempt_status": "NOT_PROVEN",
        "transport_http_status_code": None,
    }]
    status = _seat_execution_status({
        "status": "PROVIDER_ERROR",
        "classification": "PROVIDER_ERROR",
        "request_id": "r-safe",
        "round": 1,
        "attempt_telemetry": telemetry,
        "error": "private failure text",
    })

    assert status["attempt_telemetry"] == telemetry
    assert "error" not in status
    assert "private failure text" not in str(status)



def test_saved_success_attempt_remains_success_in_safe_saved_telemetry():
    import main

    safe = main._safe_saved_attempt_telemetry({
        "attempt_telemetry": [{
            "attempt": 4,
            "model": "gemini-3.5-flash-lite",
            "status_code": 200,
            "classification": "SUCCESS",
            "execution_time": 60.641,
            "cascade_action": "SUCCESS",
            "retryable": False,
            "final_result": "SUCCESS",
        }],
    })

    assert len(safe) == 1
    assert safe[0]["classification"] == "SUCCESS"
    assert safe[0]["cascade_action"] == "SUCCESS"
    assert safe[0]["final_result"] == "SUCCESS"


def test_http_200_does_not_promote_a_failed_attempt_to_success():
    import main

    safe = main._safe_saved_attempt_telemetry({
        "attempt_telemetry": [{
            "attempt": 1,
            "model": "gateway-model",
            "status_code": 200,
            "classification": "UNKNOWN",
            "execution_time": 1.0,
            "cascade_action": "CASCADE_STOP",
            "retryable": False,
            "final_result": "FAILED",
        }],
    })

    assert safe[0]["classification"] == "UNKNOWN"
    assert safe[0]["final_result"] == "FAILED"


def test_saved_attempt_telemetry_renderer_shows_safe_fields_only(monkeypatch):
    import main

    rendered = []
    monkeypatch.setattr(main.st, "caption", lambda value: rendered.append(str(value)))

    main._render_saved_attempt_telemetry([{
        "attempt": 1,
        "model": "@cf/zai-org/glm-4.7-flash",
        "status_code": None,
        "classification": "NO_RESPONSE",
        "execution_time": 19.75,
        "cascade_action": "CASCADE_STOP",
        "retryable": False,
        "final_result": "FAILED",
        "error": "NEVER_RENDER_THIS",
        "cascade_reason": "NEVER_RENDER_THIS",
    }])

    output = "\\n".join(rendered)
    assert "NO_RESPONSE" in output
    assert "لم يصل رد من المزوّد" in output
    assert "زمن التنفيذ: 19.750 ثانية" in output
    assert "لم يُسجّل رمز HTTP" in output
    assert "إيقاف سلسلة النماذج" in output
    assert "قابلة لإعادة المحاولة: لا" in output
    assert "NEVER_RENDER_THIS" not in output


def test_saved_attempt_telemetry_renderer_labels_every_requested_field(monkeypatch):
    import main

    rendered = []
    monkeypatch.setattr(main.st, "caption", lambda value: rendered.append(str(value)))
    main._render_saved_attempt_telemetry([{
        "attempt": 1,
        "model": "free-model",
        "status_code": 503,
        "classification": "NO_RESPONSE",
        "execution_time": 2.5,
        "cascade_action": "CASCADE_STOP",
        "retryable": False,
        "final_result": "FAILED",
    }])
    output = "\\n".join(rendered)
    for expected in ("Classification:", "HTTP Status:", "Execution Time:", "Cascade Action:", "Retryable:"):
        assert expected in output
    assert "NO_RESPONSE" in output and "503" in output and "2.500 ثانية" in output


def test_saved_context_handoff_renderer_displays_all_required_receipt_fields(monkeypatch):
    import main

    rendered = []
    monkeypatch.setattr(main.st, "caption", lambda value: rendered.append(str(value)))
    monkeypatch.setattr(main.st, "markdown", lambda value: rendered.append(str(value)))
    main._render_saved_context_handoff_receipts([{
        "source_provider": "Cloudflare Workers AI",
        "source_model": "@cf/zai-org/glm-4.7-flash",
        "target_provider": "Groq Cloud",
        "target_model": "openai/gpt-oss-20b",
        "source_output_available": False,
        "source_output_in_target_payload": "NOT_APPLICABLE",
        "target_shared_context_in_prepared_payload": "NOT_PROVEN",
        "target_prepared_payload_verified": False,
        "target_transport_attempt_status": "NETWORK_TIMEOUT",
        "target_http_status_code": None,
        "handoff_status": "SOURCE_OUTPUT_UNAVAILABLE",
        "target_payload_sha256": "",
    }])
    output = "\\n".join(rendered)
    for expected in (
        "source_output_available:",
        "source_output_in_target_payload:",
        "target_shared_context_in_prepared_payload:",
        "target_prepared_payload_verified:",
        "target_transport_attempt_status:",
        "target_http_status_code:",
        "SOURCE_OUTPUT_UNAVAILABLE",
    ):
        assert expected in output


def test_provider_diagnostics_expander_opens_automatically_when_saved_telemetry_exists(monkeypatch):
    from contextlib import nullcontext
    from types import SimpleNamespace
    import main

    captured = {}
    monkeypatch.setattr(main.st, "container", lambda **kwargs: nullcontext())
    monkeypatch.setattr(main.st, "subheader", lambda *args, **kwargs: None)
    monkeypatch.setattr(main.st, "caption", lambda *args, **kwargs: None)
    monkeypatch.setattr(main.st, "warning", lambda *args, **kwargs: None)
    monkeypatch.setattr(main.st, "info", lambda *args, **kwargs: None)
    monkeypatch.setattr(main.st, "expander", lambda label, expanded=False: (captured.update(label=label, expanded=expanded) or nullcontext()))
    monkeypatch.setattr(main, "provider_zero_cost_policy_block_reason", lambda seat: "")

    seat = SimpleNamespace(key="cloudflare_workers_ai", name="Cloudflare Workers AI", label="Cloudflare")
    chat = {
        "messages": [],
        "request_records": [{
            "request_id": "visible-diagnostics-request",
            "results": [{
                "seat": "cloudflare_workers_ai",
                "request_id": "visible-diagnostics-request",
                "round": 1,
                "status": "NO_RESPONSE",
                "classification": "NO_RESPONSE",
                "attempted_models": ["@cf/zai-org/glm-4.7-flash"],
                "attempt_telemetry": [{
                    "attempt": 1, "model": "@cf/zai-org/glm-4.7-flash",
                    "status_code": None, "classification": "NO_RESPONSE",
                    "execution_time": 1.0, "cascade_action": "CASCADE_STOP",
                    "retryable": False, "final_result": "FAILED",
                }],
            }],
        }],
    }
    main._render_ai_room(chat, seat, {"cloudflare_workers_ai": ("@cf/zai-org/glm-4.7-flash",)})
    assert captured["label"] == "تفاصيل آخر تنفيذ"
    assert captured["expanded"] is False

def test_latest_saved_telemetry_preserves_safe_transport_failure_fields(monkeypatch):
    import main

    chat = {
        "request_records": [
            _request("cloudflare-diagnostic-request", [
                _result(
                    "cloudflare_workers_ai",
                    "cloudflare-diagnostic-request",
                    1,
                    "PROVIDER_ERROR",
                    classification="API_ERROR",
                    attempt_telemetry=[{
                        "attempt": 1,
                        "model": "@cf/zai-org/glm-4.7-flash",
                        "status_code": 200,
                        "classification": "API_ERROR",
                        "execution_time": 55.65,
                        "cascade_action": "CASCADE_STOP",
                        "retryable": False,
                        "final_result": "FAILED",
                        "failure_code": "response_too_large",
                        "transport_attempt_status": "HTTP_RESPONSE_RECEIVED",
                        "transport_http_status_code": 200,
                        "error": "PRIVATE_RAW_PROVIDER_ERROR",
                        "cascade_reason": "PRIVATE_CASCADE_REASON",
                    }],
                ),
            ]),
        ]
    }

    latest = _latest_seat_execution_result(chat, "cloudflare_workers_ai")
    assert latest is not None
    status = _seat_execution_status(latest)
    attempt = status["attempt_telemetry"][0]
    assert attempt["failure_code"] == "response_too_large"
    assert attempt["transport_attempt_status"] == "HTTP_RESPONSE_RECEIVED"
    assert attempt["transport_http_status_code"] == 200
    assert "PRIVATE_RAW_PROVIDER_ERROR" not in str(status)
    assert "PRIVATE_CASCADE_REASON" not in str(status)

    rendered = []
    monkeypatch.setattr(main.st, "caption", lambda value: rendered.append(str(value)))
    main._render_saved_attempt_telemetry(status["attempt_telemetry"])
    output = "\\n".join(rendered)
    assert "Failure Code: response_too_large" in output
    assert "Transport: HTTP_RESPONSE_RECEIVED" in output
    assert "Transport HTTP: HTTP 200" in output
    assert "PRIVATE_RAW_PROVIDER_ERROR" not in output

def test_provider_finish_reason_projection_distinguishes_truncation_and_redacts_unknown():
    import main

    truncated = main._seat_execution_status({
        "status": "SUCCESS",
        "classification": "SUCCESS",
        "provider_finish_reason": "length",
    })
    assert truncated["provider_finish_reason"] == "LENGTH"
    assert truncated["generation_termination_status"] == "TRUNCATED"

    completed = main._seat_execution_status({
        "status": "SUCCESS",
        "classification": "SUCCESS",
        "provider_finish_reason": "stop",
    })
    assert completed["provider_finish_reason"] == "STOP"
    assert completed["generation_termination_status"] == "COMPLETED"

    unknown = main._seat_execution_status({
        "status": "SUCCESS",
        "classification": "SUCCESS",
        "provider_finish_reason": "secret=do-not-render",
    })
    assert unknown["provider_finish_reason"] == "OTHER"
    assert unknown["generation_termination_status"] == "UNCONFIRMED"
    assert "secret=do-not-render" not in str(unknown)


def test_saved_success_with_length_finish_reason_shows_truncation_warning(monkeypatch):
    from contextlib import nullcontext
    from types import SimpleNamespace
    import main

    warnings = []
    monkeypatch.setattr(main.st, "container", lambda **kwargs: nullcontext())
    monkeypatch.setattr(main.st, "subheader", lambda *args, **kwargs: None)
    monkeypatch.setattr(main.st, "caption", lambda *args, **kwargs: None)
    monkeypatch.setattr(main.st, "warning", lambda value: warnings.append(str(value)))
    monkeypatch.setattr(main.st, "info", lambda *args, **kwargs: None)
    monkeypatch.setattr(main.st, "expander", lambda *args, **kwargs: nullcontext())
    monkeypatch.setattr(main, "provider_zero_cost_policy_block_reason", lambda seat: "")

    seat = SimpleNamespace(
        key="groq_cloud",
        name="Groq Cloud",
        label="Groq Cloud",
    )
    chat = {
        "messages": [],
        "request_records": [{
            "request_id": "truncated-participant-request",
            "results": [{
                "seat": "groq_cloud",
                "request_id": "truncated-participant-request",
                "round": 1,
                "status": "SUCCESS",
                "classification": "SUCCESS",
                "provider_finish_reason": "length",
                "executed_model": "openai/gpt-oss-120b",
                "model": "openai/gpt-oss-120b",
                "attempted_models": ["openai/gpt-oss-120b"],
                "content": "",
            }],
        }],
    }

    main._render_ai_room(chat, seat, {"groq_cloud": ("openai/gpt-oss-120b",)})
    assert any("الرد غير مكتمل" in value for value in warnings)

def test_latest_result_recovers_from_canonical_request_when_live_projection_is_stale():
    request_id = "request-canonical-recovery"
    groq_text = "saved Groq answer"
    cloudflare_text = "saved Cloudflare answer"
    chat = {
        "request_records": [{
            "request_id": request_id,
            "state": "UNKNOWN",
            "selected_seat_keys": ["groq_cloud", "cloudflare_workers_ai"],
            "results": [],
        }],
        "conversation_record": {
            "requests": [{
                "request_id": request_id,
                "state": "COMPLETED",
                "selected_seat_keys": ["groq_cloud", "cloudflare_workers_ai"],
                "results": [
                    _result(
                        "groq_cloud", request_id, 3, "SUCCESS",
                        classification="SUCCESS", content=groq_text,
                    ),
                    _result(
                        "cloudflare_workers_ai", request_id, 3, "SUCCESS",
                        classification="SUCCESS", content=cloudflare_text,
                    ),
                ],
            }],
        },
    }

    groq = _latest_seat_execution_result(chat, "groq_cloud", request_id=request_id)
    cloudflare = _latest_seat_execution_result(
        chat, "cloudflare_workers_ai", request_id=request_id
    )

    assert groq is not None
    assert groq["status"] == "SUCCESS"
    assert groq["content"] == groq_text
    assert cloudflare is not None
    assert cloudflare["status"] == "SUCCESS"
    assert cloudflare["content"] == cloudflare_text


def test_render_agent_rooms_recovers_canonical_answers_without_mutating_source_records(monkeypatch):
    request_id = "request-canonical-room-recovery"
    seats = [
        SimpleNamespace(key="groq_cloud", name="Groq Cloud", label="Groq Cloud"),
        SimpleNamespace(
            key="cloudflare_workers_ai",
            name="Cloudflare Workers AI",
            label="Cloudflare Workers AI",
        ),
    ]
    canonical_results = [
        _result(
            "groq_cloud", request_id, 3, "SUCCESS",
            classification="SUCCESS", content="saved Groq answer",
        ),
        _result(
            "cloudflare_workers_ai", request_id, 3, "SUCCESS",
            classification="SUCCESS", content="saved Cloudflare answer",
        ),
    ]
    chat = {
        "messages": [],
        "request_records": [{
            "request_id": request_id,
            "state": "UNKNOWN",
            "selected_seat_keys": ["groq_cloud", "cloudflare_workers_ai"],
            "results": [],
        }],
        "conversation_record": {
            "requests": [{
                "request_id": request_id,
                "state": "COMPLETED",
                "selected_seat_keys": ["groq_cloud", "cloudflare_workers_ai"],
                "results": copy.deepcopy(canonical_results),
            }],
        },
    }
    original_chat = copy.deepcopy(chat)
    rendered = []

    monkeypatch.setattr(main, "get_seats", lambda: seats)
    monkeypatch.setattr(
        main, "_request_room_participant_keys",
        lambda _chat, record, _seats: tuple(record["selected_seat_keys"]),
    )
    monkeypatch.setattr(
        main, "_render_ai_room",
        lambda _chat, seat, _models, request_id=None: rendered.append((seat.key, request_id)),
    )
    monkeypatch.setattr(main.st, "expander", lambda *args, **kwargs: nullcontext())
    monkeypatch.setattr(main.st, "container", lambda *args, **kwargs: nullcontext())
    for name in ("subheader", "caption", "markdown", "info", "warning"):
        monkeypatch.setattr(main.st, name, lambda *args, **kwargs: None)

    main._render_agent_rooms(chat, {}, {}, render_user_room=False)

    assert rendered == [
        ("groq_cloud", request_id),
        ("cloudflare_workers_ai", request_id),
    ]
    # The renderer must merge into detached display copies only. Neither the live
    # RequestRecord nor the canonical Conversation record may be mutated.
    assert chat == original_chat
