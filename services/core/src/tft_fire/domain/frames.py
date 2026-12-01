from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class FrameAck:
    accepted: bool
    bytes: int
    ts: str | None = None
