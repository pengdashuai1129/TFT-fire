from __future__ import annotations

from datetime import UTC, datetime

import pytest

from tft_fire.kb.datatft import normalize_set, parse_season_urls, pick_season_url
from tft_fire.kb.models import KbSet

RAW = {
    "databaseUpdateTime": 1795877915054,
    "heros19": [
        {
            "key": "DA_Test19",
            "displayName": "测试英雄",
            "price": 2,
            "raceIds": "1",
            "jobIds": "2",
            "role": "战士",
            "roleKey": "ADFighter",
            "tftCode": "001",
            "chessId": 9001,
            "lifeData2": "600/1080/1944",
            "attackData2": "50/75/113",
            "armor": 40,
            "spellBlock": 40,
            "attackSpeed": 0.7,
            "attackRange": 1,
            "startMagic": 0,
            "magic": 60,
            "skillName": "测试技能",
            "skillDetail2": "<b>造成</b>伤害<br>第二行",
            "recEquip": "101,102,999",
            "searchNames": {"CN": ["测试英雄", "小测"]},
            "nickname": "小测",
            "title": "测试之王",
        }
    ],
    "equips19": [
        {
            "equipId": 101,
            "key": "DA_Component_A",
            "name": "大剑",
            "type2": "part",
            "effect": "AD+10",
            "effectAttr": "",
            "searchNames": {"CN": ["暴风大剑", "大剑"]},
            "otherNames": ["剑"],
        },
        {
            "equipId": 102,
            "key": "DA_Component_B",
            "name": "反曲弓",
            "type2": "part",
            "effect": "AS+10",
            "searchNames": {"CN": ["反曲弓"]},
        },
        {
            "equipId": 103,
            "key": "DA_Item_Test",
            "name": "测试之刃",
            "type2": "common",
            "formula": "101,101",
            "effect": "造成伤害",
            "effectAttr": "AD+55",
            "searchNames": {"CN": ["测试之刃"]},
            "nickname": "杀人剑",
            "jccname": "锐利之刃",
        },
        {
            "equipId": 104,
            "key": "DA_Race_Test_Emblem",
            "name": "测试纹章",
            "type2": "zhuanzhi",
            "effect": "获得【测试族】",
            "searchNames": {"CN": ["测试纹章"]},
        },
    ],
    "hexs19": [
        [
            {
                "hexId": "DA_H_Silver",
                "name": "白银测试",
                "desc": "<b>白银</b>",
                "round": ["2-1"],
                "img": "silver_1",
                "searchNames": {"CN": ["白银测试"]},
            }
        ],
        [
            {
                "hexId": "DA_H_Gold",
                "name": "黄金测试",
                "desc": "黄金",
                "round": ["3-2"],
                "img": "gold_1",
                "searchNames": {"CN": ["黄金测试"]},
            }
        ],
        [
            {
                "hexId": "DA_H_Prismatic",
                "name": "棱彩测试",
                "desc": "棱彩",
                "round": ["4-2"],
                "img": "prism_1",
                "searchNames": {"CN": ["棱彩测试"]},
            }
        ],
    ],
    "races19": [
        {
            "raceId": 1,
            "key": "DA_Race_Test",
            "name": "测试族",
            "code": "r1",
            "heros": [9001],
            "level": [{"level": 2, "levelDesc": "2级"}, {"level": 4, "levelDesc": "4级"}],
            "introduce": "族介绍",
            "searchNames": {"CN": ["测试族"]},
        }
    ],
    "jobs19": [
        {
            "jobId": 2,
            "key": "DA_Job_Test",
            "name": "测试职",
            "code": "j1",
            "heros": [9001],
            "level": [{"level": 2, "levelDesc": "2级"}],
            "introduce": "职介绍",
            "searchNames": {"CN": ["测试职"]},
        }
    ],
}


def test_parse_and_pick_season_url() -> None:
    page = '<script>var urls = {"18":"/a.json","19":"/b.json","16.5":"/c.json"};</script>'
    urls = parse_season_urls(page)
    assert pick_season_url(urls, "19") == ("19", "/b.json")
    assert pick_season_url(urls)[0] == "19"


def test_normalize_set() -> None:
    fetched_at = datetime(2026, 12, 1, tzinfo=UTC)
    kb = normalize_set(RAW, "19", "https://example.test/kb.json", fetched_at=fetched_at)

    assert kb.set_number == 19
    assert kb.season == "19"
    assert kb.source_updated_at is not None
    assert kb.counts["champions"] == 1
    assert kb.counts["items"] == 4
    assert kb.counts["augments"] == 3
    assert kb.counts["traits"] == 2

    champion = kb.champions[0]
    assert champion.traits == ["DA_Race_Test", "DA_Job_Test"]
    assert champion.recommended_items == ["DA_Component_A", "DA_Component_B"]
    assert champion.ability_description == "造成伤害\n第二行"
    assert "小测" in champion.aliases

    item = next(item for item in kb.items if item.id == "DA_Item_Test")
    assert item.kind == "completed"
    assert item.recipe == ["DA_Component_A", "DA_Component_A"]
    assert "锐利之刃" in item.aliases

    emblem = next(item for item in kb.items if item.id == "DA_Race_Test_Emblem")
    assert emblem.kind == "emblem"
    assert emblem.granted_trait_id == "DA_Race_Test"

    assert [augment.tier for augment in kb.augments] == ["silver", "gold", "prismatic"]
    assert any("unresolved recommended item 999" in warning for warning in kb.warnings)

    # Round-trip through JSON to prove the output is schema-valid.
    KbSet.model_validate(kb.model_dump(mode="json"))


def test_missing_season_payload_raises() -> None:
    with pytest.raises(ValueError, match="missing heros"):
        normalize_set({"equips20": []}, "20", "https://example.test/kb.json")
