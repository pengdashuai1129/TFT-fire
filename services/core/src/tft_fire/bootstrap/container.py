from __future__ import annotations

import time
from dataclasses import dataclass, field
from pathlib import Path

from ..application.frame_service import FrameService
from ..application.kb_service import KbService
from ..application.state_service import StateService
from ..config import Settings
from ..infrastructure.in_memory import InMemoryFrameSink, InMemoryStateProvider


@dataclass(slots=True)
class Container:
    settings: Settings
    state_service: StateService
    frame_service: FrameService
    frame_sink: InMemoryFrameSink
    kb_service: KbService
    started_at: float = field(default_factory=time.time)

    def uptime_seconds(self) -> float:
        return round(time.time() - self.started_at, 1)


def build_container(settings: Settings) -> Container:
    state_provider = InMemoryStateProvider()
    frame_sink = InMemoryFrameSink()
    return Container(
        settings=settings,
        state_service=StateService(state_provider),
        frame_service=FrameService(frame_sink),
        frame_sink=frame_sink,
        kb_service=KbService(Path(settings.kb_dir) if settings.kb_dir else None),
    )
