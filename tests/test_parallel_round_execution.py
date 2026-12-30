from __future__ import annotations

import hashlib
import threading
from types import SimpleNamespace

import main


def _seat(key, slot):
    return SimpleNamespace(key=key, name=key.title(), label=key, room_slot=slot)


def _not_selected_rows(seats, request_id, round_no):
    return [
        {
            "seat": seat.key,
            "name": seat.name,
            "label": seat.label,
            "status": "NOT_SELECTED",
            "classification": "NOT_SELECTED",
            "request_id": request_id,
            "round": round_no,
        }
        for seat in seats
    ]


def test_parallel_round_starts_all_selected_providers_before_any_can_finish(monkeypatch):
    seats = [_seat("gemini", 2), _seat("groq_cloud", 8), _seat("cloudflare_workers_ai", 9)]
    monkeypatch.setattr(main, "get_seats", lambda: seats)
    import attachment_utils
    monkeypatch.setattr(attachment_utils, "is_image", lambda item: False)

    started = set()
    started_lock = threading.Lock()
    all_started = threading.Event()
    completed = []
    callback_lock = threading.Lock()
    round_events = []
    expected = {
        seat.key: hashlib.sha256(f"parallel-request:1:{seat.key}".encode()).hexdigest()[:24]
        for seat in seats
    }

    def fake_run_round(
        user_prompt, chat, round_no, credentials, attachments, model_candidates,
        message_id, deadline, request_id, bridge_controls, selected_seat_keys=None,
        **kwargs,
    ):
        assert len(selected_seat_keys) == 1
        key = selected_seat_keys[0]
        kwargs["on_seat_stage"]({
            "seat": "ROUND", "stage": "ROUND_EXECUTION_ENTERED", "request_id": request_id, "round": round_no
        })
        kwargs["on_seat_stage"]({
            "seat": key, "stage": "PROVIDER_CALL_STARTED", "request_id": request_id, "round": round_no
        })
        with started_lock:
            started.add(key)
            if len(started) == len(seats):
                all_started.set()
        assert all_started.wait(timeout=3.0), "participants were not dispatched concurrently"
        with callback_lock:
            completed.append(key)
        result = {
            "seat": key,
            "name": key.title(),
            "label": key,
            "status": "SUCCESS",
            "classification": "SUCCESS",
            "content": f"answer-{key}",
            "request_id": request_id,
            "round": round_no,
            "execution_id": expected[key],
        }
        kwargs["on_seat_result"](result)
        return [
            result if seat.key == key else {
                "seat": seat.key,
                "name": seat.name,
                "label": seat.label,
                "status": "NOT_SELECTED",
                "classification": "NOT_SELECTED",
                "request_id": request_id,
                "round": round_no,
            }
            for seat in seats
        ]

    monkeypatch.setattr(main, "_run_round", fake_run_round)
    seen_results = []
    seen_stages = []

    result_rows = main._run_parallel_selected_round(
        "normal text task",
        {"messages": []},
        1,
        {seat.key: "synthetic-key" for seat in seats},
        [],
        {seat.key: ("free-model",) for seat in seats},
        "message-1",
        None,
        "parallel-request",
        selected_seat_keys=tuple(seat.key for seat in seats),
        on_seat_result=lambda row: seen_results.append(row["seat"]),
        on_seat_stage=lambda row: (
            round_events.append(row["seat"]) if row["seat"] == "ROUND" else None,
            seen_stages.append((row["seat"], row["stage"])),
        ),
    )

    assert started == {seat.key for seat in seats}
    assert set(completed) == {seat.key for seat in seats}
    assert seen_results == completed
    assert round_events == ["ROUND"]
    assert [row["seat"] for row in result_rows] == [seat.key for seat in seats]
    assert [row["content"] for row in result_rows] == [f"answer-{seat.key}" for seat in seats]
    assert all(row["status"] == "SUCCESS" for row in result_rows)


def test_parallel_round_keeps_image_requests_on_the_existing_ordered_path(monkeypatch):
    seats = [_seat("gemini", 2), _seat("groq_cloud", 8)]
    monkeypatch.setattr(main, "get_seats", lambda: seats)
    import attachment_utils
    monkeypatch.setattr(attachment_utils, "is_image", lambda item: True)

    calls = []

    def fake_run_round(*args, **kwargs):
        calls.append(kwargs.get("selected_seat_keys"))
        return [{"seat": seat.key, "status": "SUCCESS"} for seat in seats]

    monkeypatch.setattr(main, "_run_round", fake_run_round)
    result = main._run_parallel_selected_round(
        "normal image task",
        {"messages": []},
        1,
        {"gemini": "key", "groq_cloud": "key"},
        [{"type": "image"}],
        {"gemini": ("free-model",), "groq_cloud": ("free-model",)},
        "message-2",
        None,
        "image-request",
        selected_seat_keys=("gemini", "groq_cloud"),
    )
    assert calls == [("gemini", "groq_cloud")]
    assert len(result) == 2
