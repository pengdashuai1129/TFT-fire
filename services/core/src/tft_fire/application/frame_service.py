from __future__ import annotations

from ..domain.frames import FrameAck
from ..ports.frame_sink import FrameSink


class FrameService:
    def __init__(self, sink: FrameSink) -> None:
        self._sink = sink

    def submit(self, data: bytes, ts: str | None) -> FrameAck:
        return self._sink.submit(data, ts)
