"""tftable.cc meta pages -> normalized comps.

tftable is server-rendered; every page embeds its payload in
`<script id="__NEXT_DATA__">`. This module is pure: the crawler fetches the
HTML, this module parses it. No browser is required.
"""

from __future__ import annotations

import json
import re
from datetime import UTC, datetime
from typing import Any

from .models import (
    KbComp,
    KbCompBuild,
    KbCompCoreUnit,
    KbCompEmblem,
    KbCompItemPriority,
    KbComps,
    KbCompTrait,
    KbCompVariant,
    KbEmblemCarrier,
    KbScoredItem,
)

_NEXT_DATA_RE = re.compile(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', re.S)
_PATCH_SET_RE = re.compile(r"^(\d+)")


def extract_next_data(html: str) -> dict[str, Any]:
    match = _NEXT_DATA_RE.search(html)
    if not match:
        raise ValueError("__NEXT_DATA__ not found; tftable layout may have changed")
    payload = json.loads(match.group(1))
    if not isinstance(payload, dict):
        raise ValueError("unexpected __NEXT_DATA__ payload")
    return payload


def page_props(html: str) -> dict[str, Any]:
    data = extract_next_data(html)
    props = data.get("props", {}).get("pageProps")
    if not isinstance(props, dict):
        raise ValueError("tftable page has no pageProps")
    return props


def derive_set_number(patch: str | None) -> int | None:
    if not patch:
        return None
    match = _PATCH_SET_RE.match(patch)
    return int(match.group(1)) if match else None


def _float(value: Any) -> float | None:
    if isinstance(value, (int, float)):
        return float(value)
    if isinstance(value, str):
        text = value.strip().replace("%", "")
        try:
            return float(text)
        except ValueError:
            return None
    return None


def _int(value: Any) -> int | None:
    return value if isinstance(value, int) else None


def _iso_datetime(value: Any) -> datetime | None:
    if not isinstance(value, str):
        return None
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None
    return parsed if parsed.tzinfo else parsed.replace(tzinfo=UTC)


def _names(card: dict[str, Any], composition: dict[str, Any]) -> dict[str, str]:
    names: dict[str, str] = {}
    titles = composition.get("titles") or {}
    if isinstance(titles, dict):
        names.update({str(key): str(value) for key, value in titles.items() if value})
    for key, card_key in (
        ("zh-CN", "display_name_cn"),
        ("en-US", "display_name_en"),
        ("ko-KR", "display_name_ko"),
        ("ja-JP", "display_name_ja"),
        ("fr-FR", "display_name_fr"),
    ):
        if key not in names and card.get(card_key):
            names[key] = str(card[card_key])
    return names


def _core_units(overview: dict[str, Any]) -> list[KbCompCoreUnit]:
    units: list[KbCompCoreUnit] = []
    for row in overview.get("coreUnits") or []:
        if not isinstance(row, dict) or not row.get("id"):
            continue
        builds: list[KbCompBuild] = []
        for build in row.get("builds") or []:
            if not isinstance(build, dict):
                continue
            builds.append(
                KbCompBuild(
                    index=_int(build.get("index")),
                    items=[str(item["id"]) for item in build.get("items") or [] if item.get("id")],
                )
            )
        units.append(
            KbCompCoreUnit(
                id=str(row["id"]),
                name=row.get("name"),
                name_cn=row.get("nameCn"),
                name_en=row.get("nameEn"),
                cost=_int(row.get("cost")),
                builds=builds,
            )
        )
    return units


def _variants(composition: dict[str, Any]) -> list[KbCompVariant]:
    variants: list[KbCompVariant] = []
    for row in composition.get("variants") or []:
        if not isinstance(row, dict):
            continue
        clustered = row.get("clustered_stats") or {}
        traits: list[KbCompTrait] = []
        for trait in row.get("traits") or []:
            if isinstance(trait, dict) and trait.get("id"):
                traits.append(
                    KbCompTrait(
                        id=str(trait["id"]),
                        units_required=_int(trait.get("units_required")),
                        icon=trait.get("icon"),
                    )
                )
        variants.append(
            KbCompVariant(
                label=row.get("variant_label"),
                is_primary=bool(row.get("is_primary")),
                share=_float(clustered.get("share")),
                avg_placement=_float(clustered.get("avg_placement")),
                team_code=row.get("team_code"),
                units=[str(unit["id"]) for unit in row.get("units") or [] if unit.get("id")],
                traits=traits,
            )
        )
    return variants


def _item_priorities(composition: dict[str, Any]) -> list[KbCompItemPriority]:
    rows: list[KbCompItemPriority] = []
    for row in composition.get("priorityMatrixRows") or []:
        if not isinstance(row, dict) or not row.get("unitId"):
            continue
        buckets: dict[str, list[KbScoredItem]] = {}
        for bucket, items in (row.get("buckets") or {}).items():
            scored: list[KbScoredItem] = []
            for item in items or []:
                if isinstance(item, dict) and item.get("itemId"):
                    scored.append(
                        KbScoredItem(
                            item_id=str(item["itemId"]),
                            necessity=_float(item.get("necessity")),
                            priority_score=_float(item.get("priorityScore")),
                        )
                    )
            buckets[str(bucket)] = scored
        rows.append(
            KbCompItemPriority(
                unit_id=str(row["unitId"]),
                unit_cost=_int(row.get("unitCost")),
                unit_priority=_float(row.get("unitPriority")),
                bis_item_ids=[str(value) for value in row.get("bisItemIds") or []],
                buckets=buckets,
            )
        )
    return rows


def _emblems(composition: dict[str, Any]) -> list[KbCompEmblem]:
    special = composition.get("specialGroups") or {}
    rows = special.get("emblems") or []
    result: list[KbCompEmblem] = []
    for row in rows:
        if not isinstance(row, dict) or not row.get("itemId"):
            continue
        carriers = [
            KbEmblemCarrier(unit_id=str(carrier["unit_id"]), best=bool(carrier.get("best")))
            for carrier in row.get("carriers") or []
            if isinstance(carrier, dict) and carrier.get("unit_id")
        ]
        result.append(
            KbCompEmblem(
                item_id=str(row["itemId"]),
                average_placement=_float(row.get("avgPlacement")),
                appearance_rate=_float(row.get("appearanceRate")),
                carriers=carriers,
            )
        )
    return result


def normalize_comps(
    meta_props: dict[str, Any],
    pages: dict[str, dict[str, Any]],
    *,
    set_number: int,
    source_url: str,
    fetched_at: datetime | None = None,
) -> KbComps:
    """Combine the /meta index with per-comp pageProps into one comps document."""
    cards = meta_props.get("compositionCards") or []
    meta_stats = meta_props.get("metaStats") or {}
    metadata = meta_stats.get("metadata") or {}
    patch = metadata.get("patch") or None
    wins = {
        str(row.get("slug")): _int(row.get("wins"))
        for row in (meta_stats.get("winShare") or {}).get("compositions") or []
        if isinstance(row, dict) and row.get("slug")
    }

    warnings: list[str] = []
    comps: list[KbComp] = []
    for card in cards:
        if not isinstance(card, dict):
            continue
        slug = card.get("slug") or card.get("key")
        if not slug:
            warnings.append("skipped comp card without slug")
            continue
        props = pages.get(str(slug)) or {}
        composition = props.get("composition") or {}
        if not composition:
            warnings.append(f"comp {slug}: detail page missing; indexed card only")
        overview = composition.get("overview") or {}
        stats = overview.get("stats") or {}
        summary = composition.get("summary") or {}
        names = _names(card, composition)
        comps.append(
            KbComp(
                id=str(slug),
                key=str(composition.get("key") or card.get("key") or slug),
                names=names,
                name_cn=names.get("zh-CN") or card.get("display_name_cn"),
                name_en=names.get("en-US") or card.get("display_name_en"),
                title=composition.get("title") or card.get("display_name_en"),
                cost=_int(card.get("compCost")),
                icon=card.get("compIcon"),
                average_placement=_float(card.get("averagePlacementValue")) or _float(stats.get("avgPlacementValue")),
                win_rate=_float(stats.get("winRateValue")) or _float(stats.get("winRate")),
                wins=wins.get(str(slug)),
                sample_size=_int(summary.get("sampleSize")),
                core_units=_core_units(overview),
                variants=_variants(composition),
                item_priorities=_item_priorities(composition),
                emblems=_emblems(composition),
                source_url=source_url,
            )
        )

    ids = [comp.id for comp in comps]
    if len(ids) != len(set(ids)):
        raise ValueError("duplicate comp slugs in tftable payload")

    return KbComps(
        set_number=set_number,
        patch=patch,
        source="tftable",
        source_url=source_url,
        fetched_at=fetched_at or datetime.now(UTC),
        source_updated_at=_iso_datetime(metadata.get("timestamp")),
        counts={"comps": len(comps), "with_detail": sum(1 for comp in comps if comp.variants), "warnings": len(warnings)},
        warnings=warnings,
        comps=comps,
    )
