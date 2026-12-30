from __future__ import annotations

import threading
import time
from types import SimpleNamespace

import main


def _seats():
    return [
        SimpleNamespace(
            key="cloudflare_workers_ai",
            name="Cloudflare Workers AI",
            label="Cloudflare Workers AI",
            room_slot=9,
            kind="cloudflare_workers_ai",
        ),
        SimpleNamespace(
            key="groq_cloud",
            name="Groq Cloud",
            label="Groq Cloud",
            room_slot=8,
            kind="chat_completions",
        ),
    ]


def _worker_result(seats, selected_key, request_id, round_no):
    rows = []
    for seat in seats:
        if seat.key == selected_key:
            rows.append({
                "seat": seat.key,
                "name": seat.name,
                "label": seat.label,
                "status": "SUCCESS",
                "classification": "SUCCESS",
                "model": f"{seat.key}-test-model",
                "executed_model": f"{seat.key}-test-model",
                "content": f"{seat.key}-answer",
                "request_id": request_id,
                "round": round_no,
            })
        else:
            rows.append({
                "seat": seat.key,
                "name": seat.name,
                "label": seat.label,
                "status": "NOT_SELECTED",
                "classification": "NOT_SELECTED",
                "content": "",
                "request_id": request_id,
                "round": round_no,
            })
    return rows


def _run_parallel_helper(monkeypatch, fake_worker, *, on_seat_result=None, on_seat_stage=None):
    seats = _seats()
    monkeypatch.setattr(main, "get_seats", lambda: seats)
    monkeypatch.setattr(
        main,
        "_round_provider_execution_order",
        lambda _seats, strict_live_bridge=False: list(_seats),
    )
    monkeypatch.setattr(main, "_run_round", fake_worker)
    results = main._run_round_parallel_provider_seats(
        "parallel test prompt",
        {"messages": []},
        4,
        {"cloudflare_workers_ai": "test", "groq_cloud": "test"},
        [],
        {
            "cloudflare_workers_ai": ("@cf/google/gemma-4-26b-a4b-it",),
            "groq_cloud": ("openai/gpt-oss-120b",),
        },
        "parallel-test-message",
        time.monotonic() + 30.0,
        "parallel-test-request",
        [],
        ("cloudflare_workers_ai", "groq_cloud"),
        True,
        False,
        on_seat_result=on_seat_result,
        on_seat_stage=on_seat_stage,
    )
    return seats, results


def test_selected_participants_run_concurrently_and_publish_fast_result_before_slowest(monkeypatch):
    seats = _seats()
    both_started = threading.Barrier(2)
    lock = threading.Lock()
    active = 0
    max_active = 0
    slow_finished = threading.Event()
    completed = []
    callback_threads = []
    caller_thread = threading.get_ident()

    def fake_worker(*args, **kwargs):
        nonlocal active, max_active
        selected_key = kwargs["selected_seat_keys"][0]
        stage_callback = kwargs["on_seat_stage"]
        with lock:
            active += 1
            max_active = max(max_active, active)
        stage_callback({"seat": selected_key, "stage": "SEAT_CLAIMED"})
        stage_callback({"seat": selected_key, "stage": "PROVIDER_CALL_STARTED"})
        both_started.wait(timeout=2.0)
        if selected_key == "groq_cloud":
            time.sleep(0.04)
        else:
            time.sleep(0.25)
            slow_finished.set()
        with lock:
            active -= 1
        stage_callback({"seat": selected_key, "stage": "PROVIDER_CALL_RETURNED"})
        return _worker_result(seats, selected_key, "parallel-test-request", 4)

    def on_result(result):
        completed.append((result["seat"], slow_finished.is_set()))
        callback_threads.append(threading.get_ident())

    def on_stage(event):
        callback_threads.append(threading.get_ident())

    returned_seats, results = _run_parallel_helper(
        monkeypatch,
        fake_worker,
        on_seat_result=on_result,
        on_seat_stage=on_stage,
    )

    assert max_active == 2
    assert [row["seat"] for row in results if row["status"] == "SUCCESS"] == [
        "cloudflare_workers_ai",
        "groq_cloud",
    ]
    assert [row["seat"] for row in results if row["status"] == "NOT_SELECTED"] == []
    assert completed[0][0] == "groq_cloud"
    assert completed[0][1] is False
    assert completed[1][0] == "cloudflare_workers_ai"
    assert callback_threads
    assert set(callback_threads) == {caller_thread}
    assert [seat.key for seat in returned_seats] == [
        "cloudflare_workers_ai",
        "groq_cloud",
    ]


def test_parallel_workers_receive_one_seat_each_and_the_same_request_deadline(monkeypatch):
    observed = []
    seats = _seats()

    def fake_worker(*args, **kwargs):
        selected = tuple(kwargs["selected_seat_keys"])
        observed.append({
            "selected": selected,
            "deadline": args[7],
            "parallel_provider_calls": kwargs.get("parallel_provider_calls"),
            "on_seat_result": kwargs.get("on_seat_result"),
        })
        return _worker_result(seats, selected[0], "parallel-test-request", 4)

    _run_parallel_helper(monkeypatch, fake_worker)
    assert len(observed) == 2
    assert {item["selected"] for item in observed} == {
        ("cloudflare_workers_ai",),
        ("groq_cloud",),
    }
    assert len({item["deadline"] for item in observed}) == 1
    assert all(item["parallel_provider_calls"] is False for item in observed)
    assert all(item["on_seat_result"] is None for item in observed)


def test_cloudflare_receives_its_dedicated_bounded_window_not_a_fair_share(monkeypatch):
    now = {"value": 100.0}
    monkeypatch.setattr(main.time, "monotonic", lambda: now["value"])
    deadline = 700.0
    cloudflare = SimpleNamespace(key="cloudflare_workers_ai")

    actual = main._provider_execution_deadline(
        cloudflare,
        deadline,
        remaining_selected_seats=3,
    )

    assert actual == now["value"] + main.CLOUDFLARE_WORKERS_AI_REQUEST_TIMEOUT_SECONDS
    assert actual == 280.0
    assert actual <= deadline


def test_chairman_opt_in_is_the_only_path_that_enables_parallel_seat_execution():
    source = open(main.__file__, encoding="utf-8").read()
    start = source.index("def _run_council(")
    end = source.index("\ndef ", start + 10)
    orchestrator = source[start:end]

    assert orchestrator.count("parallel_provider_calls=True") == 2
    assert "parallel_provider_calls: bool = False" in source
    parallel_start = source.index("def _run_round_parallel_provider_seats(")
    parallel_end = source.index("def _run_round(", parallel_start)
    parallel_helper = source[parallel_start:parallel_end]
    assert "ThreadPoolExecutor" in parallel_helper
    assert "on_seat_result(copy.deepcopy(selected_result))" in parallel_helper
    assert "max_workers = min(3, len(selected_seats))" in parallel_helper
