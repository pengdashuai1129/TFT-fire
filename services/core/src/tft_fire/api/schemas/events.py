from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field

from .state import iso_now

EventType = Literal[
    "state.snapshot",
    "heartbeat",
    "suggestion.created",
    "recognition.debug",
    "kb.update",
    "health.degraded",
    "error",
]


class WsEnvelope(BaseModel):
    v: int = 1
    seq: int
    ts: str
    type: EventType
    payload: dict[str, Any] = Field(default_factory=dict)


class HeartbeatPayload(BaseModel):
    uptimeSeconds: float


class ErrorPayload(BaseModel):
    code: str
    message: str
    detail: str | None = None


def envelope(seq: int, event_type: EventType, payload: dict[str, Any]) -> dict[str, Any]:
    return WsEnvelope(seq=seq, ts=iso_now(), type=event_type, payload=payload).model_dump()
