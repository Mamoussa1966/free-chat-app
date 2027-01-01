from __future__ import annotations

"""Independent live observer; it never dispatches providers or performs network I/O."""

import copy
import threading
from typing import Any

from council_independent_auditor import build_independent_auditor_report


class AuditorSeat:
    def __init__(self, request_id: str, round_no: int, user_prompt: str, selected_participants: list[dict[str, Any]] | None = None) -> None:
        self.request_id = str(request_id or "").strip()
        self.round_no = int(round_no or 0)
        self.user_prompt = str(user_prompt or "")
        self._lock = threading.RLock()
        self._participants: dict[str, dict[str, Any]] = {}
        self._results: dict[str, dict[str, Any]] = {}
        self._report: dict[str, Any] = {}
        self._analysis_error = ""
        for item in selected_participants or []:
            if isinstance(item, dict):
                key = str(item.get("seat_key") or item.get("seat") or "").strip()
                if key:
                    self._participants[key] = {"seat_key": key, "provider": str(item.get("provider") or item.get("name") or key), "model": "", "status": "PENDING", "content": "", "partial_unconfirmed": False}

    def observe_stream(self, seat_key: str, preview: str, *, reset: bool = False, model: str = "") -> None:
        key = str(seat_key or "").strip()
        if not key:
            return
        with self._lock:
            row = self._participants.setdefault(key, {"seat_key": key, "provider": key, "model": "", "status": "PENDING", "content": "", "partial_unconfirmed": False})
            if reset:
                row["content"] = ""
                row["partial_unconfirmed"] = False
                row["status"] = "CONNECTING"
            else:
                row["content"] = str(preview or "")
                row["status"] = "STREAMING" if row["content"] else "CONNECTING"
            if model:
                row["model"] = str(model)

    def observe_result(self, result: dict[str, Any]) -> None:
        if not isinstance(result, dict):
            return
        key = str(result.get("seat") or result.get("seat_key") or "").strip()
        if not key:
            return
        with self._lock:
            row = self._participants.setdefault(key, {"seat_key": key, "provider": str(result.get("name") or key), "model": "", "status": "PENDING", "content": "", "partial_unconfirmed": False})
            content = str(result.get("content") or "")
            if content:
                row["content"] = content
                row["partial_unconfirmed"] = False
            elif row.get("content"):
                row["partial_unconfirmed"] = True
            row["provider"] = str(result.get("name") or row.get("provider") or key)
            row["model"] = str(result.get("executed_model") or result.get("model") or row.get("model") or "")
            row["status"] = str(result.get("status") or "UNKNOWN").upper()
            self._results[key] = copy.deepcopy(result)
            try:
                self._report = build_independent_auditor_report(self.user_prompt, list(self._results.values()), request_id=self.request_id, round_no=self.round_no)
                self._analysis_error = ""
            except Exception as exc:
                self._analysis_error = type(exc).__name__[:80]

    def snapshot(self) -> dict[str, Any]:
        with self._lock:
            participants = [copy.deepcopy(row) for row in self._participants.values()]
            completed = sum(1 for row in participants if str(row.get("status") or "").upper() not in {"PENDING", "CONNECTING", "STREAMING"})
            total = len(participants)
            report = copy.deepcopy(self._report)
            summary = str(report.get("summary") or "") if report else ""
            if not summary:
                summary = f"وصلت إجابات {completed} من {total} مشارك؛ يستقبل Auditor الإجابات المتاحة الآن."
            return {
                "schema": "ai-council-auditor-seat/v1", "request_id": self.request_id, "round": self.round_no,
                "status": "COMPLETED" if total and completed >= total else "OBSERVING",
                "participant_count": total, "completed_count": completed, "participants": participants,
                "summary": summary, "findings": copy.deepcopy(report.get("findings") or []) if report else [],
                "material_claim_ledger": copy.deepcopy(report.get("material_claim_ledger") or {}) if report else {},
                "analysis_error_class": self._analysis_error, "additional_model_calls": 0, "network_requests": 0,
                "participant_outputs_modified": False, "chairman_coupled": False,
            }
