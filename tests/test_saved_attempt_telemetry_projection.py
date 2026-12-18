from __future__ import annotations

import json

import main


REQUEST_ID = "saved-attempt-telemetry-projection"


def _failed_cloudflare_result():
    return {
        "seat": "cloudflare_workers_ai",
        "request_id": REQUEST_ID,
        "round": 1,
        "status": "FAILED",
        "classification": "API_ERROR",
        "attempt_telemetry": [
            {
                "provider": "Cloudflare Workers AI",
                "attempt": 1,
                "model": "@cf/zai-org/glm-4.7-flash",
                "status_code": None,
                "failure_code": "api_error",
                "transport_attempt_status": "TRANSPORT_FAILED",
                "transport_http_status_code": None,
                "classification": "API_ERROR",
                "retryable": False,
                "execution_time": 55.650,
                "request_id": REQUEST_ID,
                "round": 1,
                "final_result": "FAILED",
                "cascade_action": "CASCADE_STOP",
                "credential": "NEVER_RENDER_THIS",
                "raw_provider_body": "NEVER_RENDER_RAW_PROVIDER_BODY",
            }
        ],
    }


def test_saved_attempt_projection_preserves_safe_transport_diagnostics_end_to_end():
    result = _failed_cloudflare_result()
    chat = {
        "request_records": [
            {
                "request_id": REQUEST_ID,
                "state": "COMPLETED",
                "results": [result],
            }
        ]
    }

    latest = main._latest_seat_execution_result(chat, "cloudflare_workers_ai")
    assert latest is not None
    status = main._seat_execution_status(latest)

    assert status["attempt_telemetry"] == [
        {
            "attempt": 1,
            "model": "@cf/zai-org/glm-4.7-flash",
            "status_code": None,
            "classification": "API_ERROR",
            "execution_time": 55.650,
            "cascade_action": "CASCADE_STOP",
            "retryable": False,
            "final_result": "FAILED",
            "failure_code": "api_error",
            "transport_attempt_status": "TRANSPORT_FAILED",
            "transport_http_status_code": None,
        }
    ]

    rendered = []
    original_caption = main.st.caption
    main.st.caption = lambda value, *args, **kwargs: rendered.append(str(value))
    try:
        main._render_saved_attempt_telemetry(status["attempt_telemetry"])
    finally:
        main.st.caption = original_caption

    text = "\n".join(rendered)
    assert "Failure Code: api_error" in text
    assert "Transport: TRANSPORT_FAILED" in text
    assert "NEVER_RENDER_THIS" not in text
    assert "NEVER_RENDER_RAW_PROVIDER_BODY" not in text
    assert "credential" not in json.dumps(status).lower()


def test_saved_attempt_projection_rejects_malformed_failure_and_transport_fields():
    rows = main._safe_saved_attempt_telemetry({
        "attempt_telemetry": [
            {
                "attempt": 1,
                "model": "@cf/zai-org/glm-4.7-flash",
                "status_code": None,
                "classification": "API_ERROR",
                "execution_time": 1.0,
                "retryable": False,
                "failure_code": "provider error with unsafe prose",
                "transport_attempt_status": "UNTRUSTED_STATUS",
                "transport_http_status_code": 9999,
            }
        ]
    })

    assert len(rows) == 1
    assert rows[0]["failure_code"] == ""
    assert rows[0]["transport_attempt_status"] == "NOT_PROVEN"
    assert rows[0]["transport_http_status_code"] is None
