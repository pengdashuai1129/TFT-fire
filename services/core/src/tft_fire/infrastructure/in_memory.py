from __future__ import annotations

from dataclasses import dataclass

from ..domain.frames import FrameAck
from ..domain.state import MatchState, empty_state


class InMemoryStateProvider:
    def __init__(self, state: MatchState | None = None) -> None:
        self._state = state or empty_state()

    def get_state(self) -> MatchState:
        return self._state


@dataclass(slots=True)
class InMemoryFrameSink:
    frames: int = 0
    total_bytes: int = 0

    def submit(self, data: bytes, ts: str | None) -> FrameAck:
        self.frames += 1
        self.total_bytes += len(data)
        return FrameAck(accepted=True, bytes=len(data), ts=ts)
