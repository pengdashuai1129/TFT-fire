from __future__ import annotations

from datetime import UTC, datetime

from tft_fire.kb.models import KbComps
from tft_fire.kb.tftable import derive_set_number, extract_next_data, normalize_comps

META = {
    "compositionCards": [
        {
            "slug": "jazz",
            "key": "jazz",
            "display_name_cn": "爵士乐",
            "display_name_en": "Jazz Zeri",
            "compIcon": "/set19/avatar-webp/DA_Zeri19.webp",
            "compCost": 5,
            "averagePlacementValue": 3.86,
        }
    ],
    "metaStats": {
        "metadata": {"patch": "19.pbe.1126", "timestamp": "2026-12-01T02:04:40.130Z"},
        "winShare": {"compositions": [{"slug": "jazz", "wins": 100}]},
    },
}

PAGES = {
    "jazz": {
        "composition": {
            "key": "jazz",
            "title": "Jazz Zeri",
            "titles": {"zh-CN": "爵士乐", "en-US": "Jazz Zeri"},
            "overview": {
                "stats": {"avgPlacementValue": 3.86, "winRateValue": 0.25},
                "coreUnits": [
                    {
                        "id": "DA_Zeri19",
                        "name": "Zeri",
                        "nameCn": "泽丽",
                        "nameEn": "Zeri",
                        "cost": 5,
                        "builds": [{"index": 1, "items": [{"id": "DA_InfinityEdge"}]}],
                    }
                ],
            },
            "summary": {"sampleSize": 22566},
            "dataSource": {"patch": "19.pbe.1126"},
            "variants": [
                {
                    "variant_label": "primary",
                    "is_primary": True,
                    "clustered_stats": {"share": 0.87, "avg_placement": 3.36},
                    "team_code": "abc",
                    "units": [{"id": "DA_Zeri19"}],
                    "traits": [{"id": "DA_Jazz19", "units_required": 3, "icon": "/t.svg"}],
                }
            ],
            "priorityMatrixRows": [
                {
                    "unitId": "DA_Zeri19",
                    "unitCost": 5,
                    "unitPriority": 4.57,
                    "bisItemIds": ["DA_InfinityEdge"],
                    "buckets": {
                        "Core": [
                            {"itemId": "DA_InfinityEdge", "necessity": 0.3, "priorityScore": 0.8}
                        ]
                    },
                }
            ],
            "specialGroups": {
                "emblems": [
                    {
                        "itemId": "DA_Mosher19_Emblem",
                        "avgPlacement": 2.55,
                        "appearanceRate": 0.0951,
                        "carriers": [{"unit_id": "DA_Zeri19", "best": True}],
                    }
                ]
            },
        }
    }
}


def test_extract_next_data() -> None:
    html = '<script id="__NEXT_DATA__" type="application/json">{"props":{"pageProps":{"a":1}}}</script>'
    assert extract_next_data(html)["props"]["pageProps"]["a"] == 1


def test_derive_set_number() -> None:
    assert derive_set_number("19.pbe.1126") == 19
    assert derive_set_number(None) is None


def test_normalize_comps() -> None:
    kb = normalize_comps(
        META,
        PAGES,
        set_number=19,
        source_url="https://tftable.cc/meta",
        fetched_at=datetime(2026, 12, 1, tzinfo=UTC),
    )
    assert kb.patch == "19.pbe.1126"
    assert kb.source_updated_at is not None
    assert kb.counts["comps"] == 1
    assert kb.counts["with_detail"] == 1

    comp = kb.comps[0]
    assert comp.id == "jazz"
    assert comp.name_cn == "爵士乐"
    assert comp.name_en == "Jazz Zeri"
    assert comp.cost == 5
    assert comp.win_rate == 0.25
    assert comp.wins == 100
    assert comp.sample_size == 22566
    assert comp.core_units[0].builds[0].items == ["DA_InfinityEdge"]
    assert comp.variants[0].units == ["DA_Zeri19"]
    assert comp.variants[0].traits[0].id == "DA_Jazz19"
    assert comp.item_priorities[0].bis_item_ids == ["DA_InfinityEdge"]
    assert comp.item_priorities[0].buckets["Core"][0].priority_score == 0.8
    assert comp.emblems[0].item_id == "DA_Mosher19_Emblem"
    assert comp.emblems[0].carriers[0].unit_id == "DA_Zeri19"
    assert comp.emblems[0].carriers[0].best is True

    KbComps.model_validate(kb.model_dump(mode="json"))


def test_missing_detail_is_reported() -> None:
    kb = normalize_comps(META, {}, set_number=19, source_url="https://tftable.cc/meta")
    assert kb.counts["with_detail"] == 0
    assert any("detail page missing" in warning for warning in kb.warnings)
