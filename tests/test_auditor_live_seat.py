from __future__ import annotations
import copy
from council_auditor_seat import AuditorSeat

def test_auditor_observes_live_preview_and_completed_answer_without_mutation():
    source={"request_id":"live-auditor-req","round":1,"seat":"groq_cloud","name":"Groq Cloud","executed_model":"free-model","status":"SUCCESS","content":"The answer is 42.","provider_finish_reason":"stop","generation_termination_status":"COMPLETED"}
    original=copy.deepcopy(source)
    auditor=AuditorSeat("live-auditor-req",1,"What is the answer?",[{"seat_key":"groq_cloud","provider":"Groq Cloud"}])
    auditor.observe_stream("groq_cloud","The answer",model="free-model")
    live=auditor.snapshot()
    assert live["participants"][0]["status"]=="STREAMING"
    assert live["participants"][0]["content"]=="The answer"
    auditor.observe_stream("groq_cloud","The answer is 42.",model="free-model")
    auditor.observe_result(source)
    final=auditor.snapshot()
    assert source==original
    assert final["status"]=="COMPLETED"
    assert final["participants"][0]["content"]==source["content"]
    assert final["additional_model_calls"]==0
    assert final["network_requests"]==0
    assert final["participant_outputs_modified"] is False
    assert final["chairman_coupled"] is False
    assert final["summary"]

def test_auditor_preserves_failed_stream_as_unconfirmed_preview():
    auditor=AuditorSeat("live-auditor-fail",1,"Explain.",[{"seat_key":"cloudflare_workers_ai","provider":"Cloudflare"}])
    auditor.observe_stream("cloudflare_workers_ai","partial text",model="@cf/free-model")
    auditor.observe_result({"request_id":"live-auditor-fail","round":1,"seat":"cloudflare_workers_ai","name":"Cloudflare","status":"FAILED","content":""})
    row=auditor.snapshot()["participants"][0]
    assert row["content"]=="partial text"
    assert row["partial_unconfirmed"] is True
