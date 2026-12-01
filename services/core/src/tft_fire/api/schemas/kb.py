from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field


class KbStatusResponse(BaseModel):
    loaded: bool
    kbVersion: int | None = None
    setNumber: int | None = None
    gamePatch: str | None = None
    dataUpdatedAt: datetime | None = None
    counts: dict[str, int] = Field(default_factory=dict)
    error: str | None = None
