from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

TraitKind = Literal["race", "job"]
ItemKind = Literal["component", "completed", "radiant", "artifact", "emblem", "other"]
AugmentTier = Literal["silver", "gold", "prismatic"]


class KbTrait(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str
    name: str
    kind: TraitKind
    code: str | None = None
    members: list[str] = Field(default_factory=list)
    breakpoints: list[int] = Field(default_factory=list)
    description: str | None = None
    aliases: list[str] = Field(default_factory=list)
    external_ids: dict[str, int | str] = Field(default_factory=dict)


class KbChampion(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str
    name: str
    cost: int | None = None
    role: str | None = None
    traits: list[str] = Field(default_factory=list)
    stats: dict[str, int | float | str | None] = Field(default_factory=dict)
    ability_name: str | None = None
    ability_description: str | None = None
    recommended_items: list[str] = Field(default_factory=list)
    aliases: list[str] = Field(default_factory=list)
    external_ids: dict[str, int | str] = Field(default_factory=dict)


class KbItem(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str
    name: str
    kind: ItemKind
    recipe: list[str] = Field(default_factory=list)
    effect: str | None = None
    effect_attributes: str | None = None
    aliases: list[str] = Field(default_factory=list)
    external_ids: dict[str, int | str] = Field(default_factory=dict)


class KbAugment(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str
    name: str
    tier: AugmentTier | None = None
    tier_index: int
    description: str | None = None
    rounds: list[str] = Field(default_factory=list)
    icon: str | None = None
    aliases: list[str] = Field(default_factory=list)


class KbSet(BaseModel):
    model_config = ConfigDict(extra="forbid")

    schema_version: int = 1
    set_number: int
    season: str
    source: str
    source_url: str
    fetched_at: datetime
    counts: dict[str, int] = Field(default_factory=dict)
    warnings: list[str] = Field(default_factory=list)
    champions: list[KbChampion]
    items: list[KbItem]
    augments: list[KbAugment]
    traits: list[KbTrait]
