from __future__ import annotations

from typing import Protocol

from ..domain.frames import FrameAck


class FrameSink(Protocol):
    def submit(self, data: bytes, ts: str | None) -> FrameAck: ...
