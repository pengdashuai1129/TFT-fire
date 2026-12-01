from __future__ import annotations

from datetime import datetime
from typing import Any, Literal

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
    granted_trait_id: str | None = None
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
    source_updated_at: datetime | None = None
    counts: dict[str, int] = Field(default_factory=dict)
    warnings: list[str] = Field(default_factory=list)
    champions: list[KbChampion]
    items: list[KbItem]
    augments: list[KbAugment]
    traits: list[KbTrait]


class KbCompTrait(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str
    units_required: int | None = None
    icon: str | None = None


class KbCompBuild(BaseModel):
    model_config = ConfigDict(extra="forbid")

    index: int | None = None
    items: list[str] = Field(default_factory=list)


class KbCompCoreUnit(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str
    name: str | None = None
    name_cn: str | None = None
    name_en: str | None = None
    cost: int | None = None
    builds: list[KbCompBuild] = Field(default_factory=list)


class KbCompVariant(BaseModel):
    model_config = ConfigDict(extra="forbid")

    label: str | None = None
    is_primary: bool = False
    share: float | None = None
    avg_placement: float | None = None
    team_code: str | None = None
    units: list[str] = Field(default_factory=list)
    traits: list[KbCompTrait] = Field(default_factory=list)


class KbScoredItem(BaseModel):
    model_config = ConfigDict(extra="forbid")

    item_id: str
    necessity: float | None = None
    priority_score: float | None = None


class KbCompItemPriority(BaseModel):
    model_config = ConfigDict(extra="forbid")

    unit_id: str
    unit_cost: int | None = None
    unit_priority: float | None = None
    bis_item_ids: list[str] = Field(default_factory=list)
    buckets: dict[str, list[KbScoredItem]] = Field(default_factory=dict)


class KbEmblemCarrier(BaseModel):
    model_config = ConfigDict(extra="forbid")

    unit_id: str
    best: bool = False


class KbCompEmblem(BaseModel):
    model_config = ConfigDict(extra="forbid")

    item_id: str
    average_placement: float | None = None
    appearance_rate: float | None = None
    carriers: list[KbEmblemCarrier] = Field(default_factory=list)


class KbTierPlacement(BaseModel):
    """One (item, comp) row from tftable's item tier list."""

    model_config = ConfigDict(extra="forbid")

    comp_id: str
    # >0 表示平均名次改善。源站字段 item_strength 是负值（-1.57），这里取反，
    # 保持"越大越好"的直觉，避免下游每处都要想起来加负号。
    strength: float
    carrier_unit_id: str | None = None
    pair_item_ids: list[str] = Field(default_factory=list)


class KbTierRow(BaseModel):
    model_config = ConfigDict(extra="forbid")

    item_id: str
    placements: list[KbTierPlacement] = Field(default_factory=list)


class KbItemTierList(BaseModel):
    """item × comp 适配度（神器 / 纹章）。

    源站 UI 的"质变/强力/可选"不在 payload 里，由消费方按 strength 分布推导，
    所以这里只存原始分数，不做分级。
    """

    model_config = ConfigDict(extra="forbid")

    schema_version: int = 1
    set_number: int | None = None
    source: str = "tftable"
    source_url: str
    fetched_at: datetime
    generated_at: datetime | None = None
    scopes: dict[str, dict[str, Any]] = Field(default_factory=dict)
    tabs: dict[str, list[KbTierRow]] = Field(default_factory=dict)
    warnings: list[str] = Field(default_factory=list)


class KbComp(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str
    key: str
    names: dict[str, str] = Field(default_factory=dict)
    name_cn: str | None = None
    name_en: str | None = None
    title: str | None = None
    cost: int | None = None
    icon: str | None = None
    average_placement: float | None = None
    win_rate: float | None = None
    wins: int | None = None
    sample_size: int | None = None
    core_units: list[KbCompCoreUnit] = Field(default_factory=list)
    variants: list[KbCompVariant] = Field(default_factory=list)
    item_priorities: list[KbCompItemPriority] = Field(default_factory=list)
    emblems: list[KbCompEmblem] = Field(default_factory=list)
    source_url: str


class KbComps(BaseModel):
    model_config = ConfigDict(extra="forbid")

    schema_version: int = 1
    set_number: int
    patch: str | None = None
    source: str
    source_url: str
    fetched_at: datetime
    source_updated_at: datetime | None = None
    counts: dict[str, int] = Field(default_factory=dict)
    warnings: list[str] = Field(default_factory=list)
    comps: list[KbComp]
