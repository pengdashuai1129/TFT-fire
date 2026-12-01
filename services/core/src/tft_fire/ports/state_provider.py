from __future__ import annotations

from typing import Protocol

from ..domain.state import MatchState


class StateProvider(Protocol):
    def get_state(self) -> MatchState: ...
