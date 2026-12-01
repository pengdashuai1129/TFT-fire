"""datatft season JSON -> normalized KB.

The datatft site ships one static JSON per season. Its filename hash changes on
every deploy, so callers must locate the URL from the inline `h5-data-preload`
script before fetching. This module has no network code; `tools/crawler` does
the fetching.
"""

from __future__ import annotations

import html
import json
import re
from datetime import UTC, datetime
from typing import Any

from .models import AugmentTier, ItemKind, KbAugment, KbChampion, KbItem, KbSet, KbTrait, TraitKind

HEX_TIERS: tuple[AugmentTier, ...] = ("silver", "gold", "prismatic")

ITEM_KINDS: dict[str, ItemKind] = {
    "part": "component",
    "common": "completed",
    "guangming": "radiant",
    "aoen": "artifact",
    "zhuanzhi": "emblem",
    "zhuanzhi2": "emblem",
    "zhuanzhiJgg": "emblem",
    "other": "other",
    "remove": "other",
}

_SEASON_URLS_RE = re.compile(r"var urls = (\{[^}]*\})")


def parse_season_urls(page_html: str) -> dict[str, str]:
    """Extract the season -> asset path map from the datatft shell HTML."""
    match = _SEASON_URLS_RE.search(page_html)
    if not match:
        raise ValueError("datatft preload script not found; site layout may have changed")
    try:
        urls = json.loads(match.group(1))
    except json.JSONDecodeError as exc:
        raise ValueError(f"invalid datatft season map: {exc}") from exc
    if not isinstance(urls, dict) or not urls:
        raise ValueError("empty datatft season map")
    return {str(key): str(value) for key, value in urls.items()}


def pick_season_url(urls: dict[str, str], season: str | None = None) -> tuple[str, str]:
    """Return (season, path). Defaults to the highest numeric season."""
    if season is not None and season in urls:
        return season, urls[season]
    if season is not None:
        raise ValueError(f"season {season} not found; available: {', '.join(sorted(urls))}")
    try:
        selected = max(urls, key=lambda value: float(value))
    except ValueError as exc:
        raise ValueError(f"cannot pick a season from {sorted(urls)}") from exc
    return selected, urls[selected]


def clean_text(value: str | None) -> str | None:
    if not value:
        return value
    text = re.sub(r"<br\s*/?>", "\n", value)
    text = re.sub(r"<[^>]+>", "", text)
    return html.unescape(text).strip()


def _aliases(*groups: Any) -> list[str]:
    result: list[str] = []
    for group in groups:
        if isinstance(group, list):
            values = group
        elif isinstance(group, str):
            values = [group]
        else:
            values = []
        for value in values:
            text = str(value).strip()
            if text and text not in result:
                result.append(text)
    return result


def _epoch_ms(value: Any) -> datetime | None:
    if isinstance(value, (int, float)):
        return datetime.fromtimestamp(value / 1000, tz=UTC)
    return None


def _split_ids(value: Any) -> list[int]:
    if value is None or value == "":
        return []
    if isinstance(value, int):
        return [value]
    parts = [part.strip() for part in str(value).split(",") if part.strip()]
    result: list[int] = []
    for part in parts:
        try:
            result.append(int(part))
        except ValueError:
            continue
    return result


def _ensure_unique(values: list[str], label: str) -> None:
    seen: set[str] = set()
    duplicates: set[str] = set()
    for value in values:
        if value in seen:
            duplicates.add(value)
        seen.add(value)
    if duplicates:
        raise ValueError(f"duplicate {label} ids: {', '.join(sorted(duplicates))}")


def _raw_list(raw: dict[str, Any], name: str, season: str) -> list[Any]:
    """Resolve datatft's season-suffixed keys (heros19 / equips16.5 / ...)."""
    candidates = [f"{name}{season}", f"{name}{season.replace('.', '')}", f"{name}{season.replace('.', '_')}"]
    for key in candidates:
        if key in raw:
            value = raw[key]
            if not isinstance(value, list):
                raise ValueError(f"datatft payload field is not a list: {key}")
            return value
    raise ValueError(f"datatft payload missing {name} for season {season} (tried {candidates})")


def normalize_set(
    raw: dict[str, Any],
    season: int | str,
    source_url: str,
    *,
    fetched_at: datetime | None = None,
) -> KbSet:
    """Convert a datatft season payload into the internal KB model."""
    season_key = str(season)
    hero_rows = _raw_list(raw, "heros", season_key)
    equip_rows = _raw_list(raw, "equips", season_key)
    trait_rows = _raw_list(raw, "races", season_key)
    job_rows = _raw_list(raw, "jobs", season_key)
    hex_groups = _raw_list(raw, "hexs", season_key)

    warnings: list[str] = []

    # Items first: recipes and champion recommendations reference equip ids.
    items: list[KbItem] = []
    item_rows: list[tuple[KbItem, dict[str, Any]]] = []
    item_by_equip_id: dict[int, KbItem] = {}
    for row in equip_rows:
        equip_id = row.get("equipId")
        item_id = row.get("key") or (f"equip:{equip_id}" if equip_id is not None else None)
        if not item_id:
            warnings.append("skipped item without key/equipId")
            continue
        item = KbItem(
            id=str(item_id),
            name=str(row.get("name") or item_id),
            kind=ITEM_KINDS.get(str(row.get("type2")), "other"),
            effect=clean_text(row.get("effect")),
            effect_attributes=clean_text(row.get("effectAttr")),
            aliases=_aliases(
                (row.get("searchNames") or {}).get("CN"),
                row.get("otherNames"),
                row.get("nickname"),
                row.get("jccname"),
            ),
            external_ids={"equipId": equip_id} if isinstance(equip_id, int) else {},
        )
        items.append(item)
        item_rows.append((item, row))
        if isinstance(equip_id, int):
            item_by_equip_id[equip_id] = item

    for item, row in item_rows:
        recipe: list[str] = []
        for equip_id in _split_ids(row.get("formula")):
            component = item_by_equip_id.get(equip_id)
            if component is None:
                warnings.append(f"item {item.id}: unresolved recipe component {equip_id}")
                continue
            recipe.append(component.id)
        item.recipe = recipe

    # Champions, then traits (traits need chessId -> champion id).
    champions: list[KbChampion] = []
    champion_rows: list[tuple[KbChampion, dict[str, Any]]] = []
    champion_by_chess_id: dict[int, KbChampion] = {}
    for row in hero_rows:
        champion_id = row.get("key")
        if not champion_id:
            warnings.append("skipped champion without key")
            continue
        stats = {
            "hp": row.get("lifeData2"),
            "attack_damage": row.get("attackData2") or row.get("attackData"),
            "armor": row.get("armor"),
            "magic_resist": row.get("spellBlock"),
            "attack_speed": row.get("attackSpeed"),
            "attack_range": row.get("attackRange"),
            "mana_start": row.get("startMagic"),
            "mana": row.get("magic"),
        }
        external_ids: dict[str, int | str] = {}
        if row.get("tftCode") is not None:
            external_ids["tftCode"] = row["tftCode"]
        if isinstance(row.get("chessId"), int):
            external_ids["chessId"] = row["chessId"]
        champion = KbChampion(
            id=str(champion_id),
            name=str(row.get("displayName") or row.get("name") or champion_id),
            cost=row.get("price") if isinstance(row.get("price"), int) else None,
            role=row.get("role"),
            stats={key: value for key, value in stats.items() if value is not None},
            ability_name=row.get("skillName"),
            ability_description=clean_text(row.get("skillDetail2")),
            aliases=_aliases(
                (row.get("searchNames") or {}).get("CN"),
                row.get("nickname"),
                row.get("title"),
            ),
            external_ids=external_ids,
        )
        champions.append(champion)
        champion_rows.append((champion, row))
        if isinstance(row.get("chessId"), int):
            champion_by_chess_id[row["chessId"]] = champion

    traits: list[KbTrait] = []
    trait_ids: set[str] = set()
    trait_by_id: dict[int, str] = {}
    trait_specs: tuple[tuple[TraitKind, list[Any], str], ...] = (
        ("race", trait_rows, "raceId"),
        ("job", job_rows, "jobId"),
    )
    for kind, rows, id_field in trait_specs:
        for row in rows:
            trait_id = row.get("key") or row.get("code")
            if not trait_id:
                warnings.append(f"skipped {kind} trait without key/code")
                continue
            members: list[str] = []
            for chess_id in row.get("heros") or []:
                member = champion_by_chess_id.get(chess_id)
                if member is None:
                    warnings.append(f"trait {trait_id}: unresolved member chessId {chess_id}")
                    continue
                members.append(member.id)
            # tftable/datatft can contain duplicated or unsorted breakpoints.
            breakpoints = sorted(
                {
                    entry["level"]
                    for entry in row.get("level") or []
                    if isinstance(entry, dict) and isinstance(entry.get("level"), int)
                }
            )
            trait = KbTrait(
                id=str(trait_id),
                name=str(row.get("name") or trait_id),
                kind=kind,
                code=row.get("code"),
                members=members,
                breakpoints=breakpoints,
                description=clean_text(row.get("introduce")),
                aliases=_aliases((row.get("searchNames") or {}).get("CN"), row.get("otherNames")),
                external_ids={id_field: row[id_field]} if isinstance(row.get(id_field), int) else {},
            )
            traits.append(trait)
            trait_ids.add(trait.id)
            if isinstance(row.get(id_field), int):
                trait_by_id[row[id_field]] = trait.id

    # Emblem items grant a trait. datatft ids look like DA_Mosher19_Emblem;
    # casing can differ from the trait id (DA_IllBeats19 vs DA_Illbeats19).
    trait_lookup = {trait_id.lower(): trait_id for trait_id in trait_ids}
    for item in items:
        if item.kind != "emblem":
            continue
        candidate = item.id
        for suffix in ("_Emblem2", "_EmblemJgg", "_Emblem"):
            if candidate.endswith(suffix):
                candidate = candidate[: -len(suffix)]
                break
        matched = trait_lookup.get(candidate.lower())
        if matched:
            item.granted_trait_id = matched

    for champion, row in champion_rows:
        trait_refs: list[str] = []
        for trait_id in _split_ids(row.get("raceIds")) + _split_ids(row.get("jobIds")):
            trait_key = trait_by_id.get(trait_id)
            if trait_key is None:
                warnings.append(f"champion {champion.id}: unresolved trait id {trait_id}")
                continue
            if trait_key not in trait_refs:
                trait_refs.append(trait_key)
        champion.traits = trait_refs

        recommended: list[str] = []
        for equip_id in _split_ids(row.get("recEquip")):
            recommended_item = item_by_equip_id.get(equip_id)
            if recommended_item is None:
                warnings.append(f"champion {champion.id}: unresolved recommended item {equip_id}")
                continue
            recommended.append(recommended_item.id)
        champion.recommended_items = recommended

    augments: list[KbAugment] = []
    for tier_index, group in enumerate(hex_groups):
        tier: AugmentTier | None = HEX_TIERS[tier_index] if tier_index < len(HEX_TIERS) else None
        for row in group or []:
            augment_id = row.get("hexId") or row.get("code")
            if not augment_id:
                warnings.append("skipped augment without hexId/code")
                continue
            augments.append(
                KbAugment(
                    id=str(augment_id),
                    name=str(row.get("name") or augment_id),
                    tier=tier,
                    tier_index=tier_index,
                    description=clean_text(row.get("desc")),
                    rounds=[str(value) for value in row.get("round") or []],
                    icon=row.get("img"),
                    aliases=_aliases((row.get("searchNames") or {}).get("CN"), row.get("jccname")),
                )
            )

    _ensure_unique([item.id for item in items], "item")
    _ensure_unique([champion.id for champion in champions], "champion")
    _ensure_unique([trait.id for trait in traits], "trait")
    _ensure_unique([augment.id for augment in augments], "augment")

    set_number = int(float(season_key))
    return KbSet(
        set_number=set_number,
        season=season_key,
        source="datatft",
        source_url=source_url,
        fetched_at=fetched_at or datetime.now(UTC),
        source_updated_at=_epoch_ms(raw.get("databaseUpdateTime")),
        counts={
            "champions": len(champions),
            "items": len(items),
            "augments": len(augments),
            "traits": len(traits),
            "warnings": len(warnings),
        },
        warnings=warnings,
        champions=champions,
        items=items,
        augments=augments,
        traits=traits,
    )
