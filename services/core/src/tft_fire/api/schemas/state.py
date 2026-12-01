from __future__ import annotations

from datetime import UTC, datetime

from pydantic import BaseModel, ConfigDict, Field

from ...domain.state import MatchState


def iso_now() -> str:
    """RFC 3339 UTC timestamp, e.g. 2026-12-01T10:00:00Z."""
    return datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


class StateSnapshot(BaseModel):
    """Wire model for MatchState. This is the contract source for the TS types."""

    model_config = ConfigDict(populate_by_name=True)

    set_number: int | None = Field(default=None, alias="setNumber")
    stage: str | None = None
    gold: int | None = None
    level: int | None = None
    hp: int | None = None
    augments: list[str] = Field(default_factory=list)
    source: str = "stub"

    @classmethod
    def from_domain(cls, state: MatchState) -> StateSnapshot:
        return cls(
            setNumber=state.set_number,
            stage=state.stage,
            gold=state.gold,
            level=state.level,
            hp=state.hp,
            augments=list(state.augments),
            source=state.source,
        )
