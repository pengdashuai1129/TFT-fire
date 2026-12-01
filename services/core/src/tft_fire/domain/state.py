from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class MatchState:
    """Snapshot of a match as understood by the core.

    Kept framework-free so recognition and decision code can be tested without
    FastAPI, SQLite or OCR installed.
    """

    set_number: int | None = None
    stage: str | None = None
    gold: int | None = None
    level: int | None = None
    hp: int | None = None
    augments: tuple[str, ...] = ()
    source: str = "stub"


def empty_state() -> MatchState:
    return MatchState()
