from __future__ import annotations

import pytest

from tft_fire.kb.models import KbItemTierList
from tft_fire.kb.tierlist import normalize_tierlist

PAGE_PROPS = {
    "dataset": {
        "metadata": {
            "generated_at": "2026-12-01T02:02:01.407302+00:00",
            "sub_metadata": {
                "emblems": {
                    "scope": {
                        "window_hours": 24,
                        "min_sample": 50,
                        "max_comps_per_artifact": 3,
                    }
                }
            },
        },
        "tabs": {
            "emblems": {
                "rows": [
                    {
                        "artifact_id": "DA_Choreographer19_Emblem",
                        "comps": [
                            # Same comp twice: the stronger row must win.
                            {
                                "comp_id": "hyperpop",
                                "item_strength": -1.5658,
                                "top_carrier_unit_id": "DA_Teemo19",
                            },
                            {
                                "comp_id": "hyperpop",
                                "item_strength": -1.0,
                                "top_carrier_unit_id": "DA_Teemo19",
                            },
                            {
                                "comp_id": "choreographer_ahri",
                                "item_strength": -0.1181,
                                "top_carrier_unit_id": "DA_Leona19",
                                "top_pair": {"item_ids": ["DA_GargoyleStoneplate", "DA_WarmogsArmor"]},
                            },
                        ],
                    }
                ],
                "all_artifact_ids": ["DA_Choreographer19_Emblem"],
            },
            "artifacts": {
                "rows": [
                    {
                        "artifact_id": "DA_Artifact_GoldCollector",
                        "comps": [
                            {
                                "comp_id": "slayer_reroll",
                                "item_strength": -0.8148,
                                "top_carrier_unit_id": "DA_Viego19",
                                "top_pair": {"item_ids": ["DA_EdgeOfNight", "DA_InfinityEdge"]},
                            }
                        ],
                    }
                ],
                "all_artifact_ids": ["DA_Artifact_GoldCollector"],
            },
        },
    }
}


def test_normalize_tierlist_flips_sign_and_dedupes() -> None:
    tierlist = normalize_tierlist(PAGE_PROPS, set_number=19)

    assert isinstance(tierlist, KbItemTierList)
    assert tierlist.set_number == 19

    rows = tierlist.tabs["emblems"]
    assert len(rows) == 1
    placements = {placement.comp_id: placement for placement in rows[0].placements}
    assert len(placements) == 2

    # item_strength is negative upstream; strength is positive = better.
    assert placements["hyperpop"].strength == pytest.approx(1.5658)
    assert placements["hyperpop"].carrier_unit_id == "DA_Teemo19"

    ahri = placements["choreographer_ahri"]
    assert ahri.strength == pytest.approx(0.1181)
    assert ahri.pair_item_ids == ["DA_GargoyleStoneplate", "DA_WarmogsArmor"]


def test_normalize_tierlist_captures_scope_and_timestamp() -> None:
    tierlist = normalize_tierlist(PAGE_PROPS, set_number=19)

    assert tierlist.generated_at is not None
    assert tierlist.generated_at.year == 2026
    assert tierlist.scopes["emblems"]["window_hours"] == 24
    assert tierlist.scopes["emblems"]["min_sample"] == 50
    # artifacts has no scope block in this fixture
    assert "artifacts" not in tierlist.scopes


def test_normalize_tierlist_requires_dataset() -> None:
    with pytest.raises(ValueError):
        normalize_tierlist({}, set_number=19)
