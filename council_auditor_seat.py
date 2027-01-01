from __future__ import annotations

"""Independent live Auditor seat: observes participant output without dispatching AI."""

import copy
import threading
from typing import Any


class AuditorSeat:
    """Collect live answer previews and create a simple extractive rolling summary."""

    def __init__(
        self,
        request_id: str,
        round_no: int,
        user_prompt: str,
        selected_participants: list[dict[str, Any]] | None = None,
    ) -> None:
        self.request_id = str(request_id or "").strip()
        self.round_no = int(round_no or 1)
        self.user_prompt = str(user_prompt or "")
        self._lock = threading.RLock()
        self._participants: dict[str, dict[str, Any]] = {}
        self._results: dict[str, dict[str, Any]] = {}
        # Show the participants selected for the Request's already-reserved
        # first Round. Later rounds are added only when real stream/result events
        # arrive; the Auditor never invents future PENDING rounds in advance.
        for item in selected_participants or []:
            if not isinstance(item, dict):
                continue
            seat_key = str(item.get("seat_key") or item.get("seat") or "").strip()
            if not seat_key:
                continue
            key = self._participant_key(self.round_no, seat_key)
            self._participants[key] = {
                "round": self.round_no,
                "seat_key": seat_key,
                "provider": str(item.get("provider") or item.get("name") or seat_key),
                "model": "",
                "status": "PENDING",
                "content": "",
                "partial_unconfirmed": False,
            }

    @staticmethod
    def _participant_key(round_no: int, seat_key: str) -> str:
        return f"{int(round_no)}:{str(seat_key or '').strip()}"

    @staticmethod
    def _excerpt(value: str, limit: int = 420) -> str:
        text = " ".join(str(value or "").split())
        if len(text) <= limit:
            return text
        boundary = max(
            text.rfind(". ", 0, limit),
            text.rfind("。", 0, limit),
            text.rfind("؟", 0, limit),
            text.rfind("!", 0, limit),
            text.rfind("?", 0, limit),
        )
        if boundary >= 100:
            return text[: boundary + 1]
        return text[:limit].rstrip() + "…"

    def observe_stream(
        self,
        seat_key: str,
        preview: str,
        *,
        reset: bool = False,
        model: str = "",
        round_no: int | None = None,
    ) -> None:
        seat = str(seat_key or "").strip()
        if not seat:
            return
        current_round = int(round_no or self.round_no)
        key = self._participant_key(current_round, seat)
        with self._lock:
            row = self._participants.setdefault(key, {
                "round": current_round,
                "seat_key": seat,
                "provider": seat,
                "model": "",
                "status": "PENDING",
                "content": "",
                "partial_unconfirmed": False,
            })
            if reset:
                row["content"] = ""
                row["partial_unconfirmed"] = False
                row["status"] = "CONNECTING"
            else:
                # Caller passes the entire accumulated, sanitized preview.
                row["content"] = str(preview or "")
                row["status"] = "STREAMING" if row["content"] else "CONNECTING"
            if model:
                row["model"] = str(model)

    def observe_result(self, result: dict[str, Any]) -> None:
        if not isinstance(result, dict):
            return
        seat = str(result.get("seat") or result.get("seat_key") or "").strip()
        if not seat:
            return
        try:
            current_round = int(result.get("round") or self.round_no)
        except (TypeError, ValueError):
            current_round = self.round_no
        key = self._participant_key(current_round, seat)
        with self._lock:
            row = self._participants.setdefault(key, {
                "round": current_round,
                "seat_key": seat,
                "provider": str(result.get("name") or seat),
                "model": "",
                "status": "PENDING",
                "content": "",
                "partial_unconfirmed": False,
            })
            final_content = str(result.get("content") or "")
            if final_content:
                row["content"] = final_content
                row["partial_unconfirmed"] = False
            elif row.get("content"):
                row["partial_unconfirmed"] = True
            row["provider"] = str(result.get("name") or row.get("provider") or seat)
            row["model"] = str(result.get("executed_model") or result.get("model") or row.get("model") or "")
            row["status"] = str(result.get("status") or "UNKNOWN").upper()
            self._results[key] = copy.deepcopy(result)

    def snapshot(self) -> dict[str, Any]:
        with self._lock:
            participants = [copy.deepcopy(row) for row in self._participants.values()]
            completed = sum(
                1 for row in participants
                if str(row.get("status") or "").upper() not in {"PENDING", "CONNECTING", "STREAMING"}
            )
            excerpts = []
            for row in participants:
                content = str(row.get("content") or "").strip()
                status = str(row.get("status") or "PENDING").upper()
                if content:
                    excerpt = self._excerpt(content)
                    excerpts.append(
                        f"Round {row.get('round')} · {row.get('provider')}: {excerpt}"
                    )
                elif status not in {"PENDING", "CONNECTING", "STREAMING"}:
                    excerpts.append(
                        f"Round {row.get('round')} · {row.get('provider')}: {status}"
                    )
            summary = "\n\n".join(excerpts)
            if not summary:
                summary = "Auditor يستقبل إجابات المشاركين؛ سيظهر الملخص مع وصول النص."
            total = len(participants)
            observed_rounds = sorted({int(row.get("round") or self.round_no) for row in participants})
            return {
                "schema": "ai-council-auditor-seat/v1",
                "request_id": self.request_id,
                "round": self.round_no,
                "round_count": len(observed_rounds),
                "observed_rounds": observed_rounds,
                "status": "COMPLETED" if total and completed >= total else "OBSERVING",
                "participant_count": total,
                "completed_count": completed,
                "participants": participants,
                "summary": summary,
                "findings": [],
                "material_claim_ledger": {},
                "additional_model_calls": 0,
                "network_requests": 0,
                "participant_outputs_modified": False,
                "chairman_coupled": False,
            }
