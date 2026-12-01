"""tftable.cc `/item-tierlist` -> item x comp strength table.

The page is server-rendered and carries everything in `__NEXT_DATA__`:
`props.pageProps.dataset.tabs.<tab>.rows[]` holds `artifact_id` and a `comps`
list with `item_strength` (negative = better average placement),
`top_carrier_unit_id` and an optional `top_pair.item_ids`.

The site groups items into 质变 / 强力 / 可选 in the UI, but that grouping is
not in the payload; callers derive it from `strength`.
"""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

from .models import KbItemTierList, KbTierPlacement, KbTierRow

DEFAULT_SOURCE_URL = "https://tftable.cc/item-tierlist"


def _float(value: Any) -> float | None:
    if isinstance(value, (int, float)):
        return float(value)
    return None


def _iso_datetime(value: Any) -> datetime | None:
    if not isinstance(value, str):
        return None
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None
    return parsed if parsed.tzinfo else parsed.replace(tzinfo=UTC)


def _dict(value: Any) -> dict[str, Any]:
    return value if isinstance(value, dict) else {}


def normalize_tierlist(
    page_props: dict[str, Any],
    *,
    set_number: int | None = None,
    source_url: str = DEFAULT_SOURCE_URL,
    fetched_at: datetime | None = None,
) -> KbItemTierList:
    dataset = page_props.get("dataset")
    if not isinstance(dataset, dict):
        raise ValueError("item-tierlist page has no dataset")

    metadata = _dict(dataset.get("metadata"))
    sub_metadata = _dict(metadata.get("sub_metadata"))
    tabs_raw = _dict(dataset.get("tabs"))

    warnings: list[str] = []
    scopes: dict[str, dict[str, Any]] = {}
    tabs: dict[str, list[KbTierRow]] = {}

    for tab_name, payload in tabs_raw.items():
        if not isinstance(payload, dict):
            continue

        scope = _dict(_dict(sub_metadata.get(tab_name)).get("scope"))
        if scope:
            scopes[str(tab_name)] = {str(key): value for key, value in scope.items()}

        rows: list[KbTierRow] = []
        raw_rows = payload.get("rows")
        for raw in raw_rows if isinstance(raw_rows, list) else []:
            if not isinstance(raw, dict):
                continue
            item_id = raw.get("artifact_id") or raw.get("item_id")
            if not item_id:
                warnings.append(f"{tab_name}: row without artifact_id")
                continue

            # 同一 comp 若出现多次，保留分数更高的一条，避免下游重复计数。
            best: dict[str, KbTierPlacement] = {}
            raw_comps = raw.get("comps")
            for comp in raw_comps if isinstance(raw_comps, list) else []:
                if not isinstance(comp, dict):
                    continue
                comp_id = comp.get("comp_id")
                delta = _float(comp.get("item_strength"))
                if not comp_id or delta is None:
                    warnings.append(f"{tab_name}/{item_id}: placement without comp_id or strength")
                    continue
                pair = _dict(comp.get("top_pair"))
                raw_pair_ids = pair.get("item_ids")
                placement = KbTierPlacement(
                    comp_id=str(comp_id),
                    strength=-delta,
                    carrier_unit_id=comp.get("top_carrier_unit_id") or None,
                    pair_item_ids=[str(item) for item in raw_pair_ids or [] if item],
                )
                current = best.get(placement.comp_id)
                if current is None or placement.strength > current.strength:
                    best[placement.comp_id] = placement

            rows.append(KbTierRow(item_id=str(item_id), placements=list(best.values())))

        tabs[str(tab_name)] = rows

    if not tabs:
        raise ValueError("item-tierlist payload has no tabs")

    return KbItemTierList(
        set_number=set_number,
        source_url=source_url,
        fetched_at=fetched_at or datetime.now(UTC),
        generated_at=_iso_datetime(metadata.get("generated_at")),
        scopes=scopes,
        tabs=tabs,
        warnings=warnings,
    )
