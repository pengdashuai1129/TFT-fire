from __future__ import annotations

from ..domain.state import MatchState
from ..ports.state_provider import StateProvider


class StateService:
    def __init__(self, provider: StateProvider) -> None:
        self._provider = provider

    def snapshot(self) -> MatchState:
        return self._provider.get_state()
