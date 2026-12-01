from __future__ import annotations

from pydantic import BaseModel


class FrameAckResponse(BaseModel):
    accepted: bool
    bytes: int
    ts: str | None = None
