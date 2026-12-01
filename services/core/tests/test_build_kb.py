from __future__ import annotations

import hashlib
import json
from datetime import UTC, datetime
from pathlib import Path

import pytest

from tft_fire.kb.build import KbManifest, build_kb_package
from tft_fire.kb.models import KbComps, KbSet


def _base() -> KbSet:
    return KbSet(
        set_number=19,
        season="19",
        source="test",
        source_url="https://example.test/base.json",
        fetched_at=datetime(2026, 12, 1, tzinfo=UTC),
        source_updated_at=datetime(2026, 12, 1, 1, tzinfo=UTC),
        champions=[],
        items=[],
        augments=[],
        traits=[],
    )


def _comps() -> KbComps:
    return KbComps(
        set_number=19,
        patch="19.1",
        source="test",
        source_url="https://example.test/comps.json",
        fetched_at=datetime(2026, 12, 1, tzinfo=UTC),
        source_updated_at=datetime(2026, 12, 1, 2, tzinfo=UTC),
        comps=[],
    )


RULES = {
    "schemaVersion": 1,
    "setNumber": 19,
    "patch": "19.1",
    "rules": [
        {
            "id": "test.rule",
            "when": {"field": "gold", "op": "gte", "value": 50},
            "then": {
                "kind": "economy",
                "title": "存钱",
                "reason": "测试",
                "priority": 60,
                "confidence": 0.8,
            },
        }
    ],
}


def test_build_kb_package(tmp_path: Path) -> None:
    out_dir = tmp_path / "kb" / "2026120101"
    manifest = build_kb_package(
        _base(),
        _comps(),
        RULES,
        out_dir,
        kb_version=2026120101,
        min_app_version="0.1.0",
        published_at=datetime(2026, 12, 1, tzinfo=UTC),
    )

    assert manifest.kbVersion == 2026120101
    assert manifest.setNumber == 19
    assert manifest.gamePatch == "19.1"
    assert manifest.dataUpdatedAt == datetime(2026, 12, 1, 2, tzinfo=UTC)

    expected = {"augments.json", "champions.json", "comps.json", "items.json", "rules.json", "traits.json"}
    assert {file.path for file in manifest.files} == expected

    for file in manifest.files:
        target = out_dir / file.path
        assert target.stat().st_size == file.size
        assert hashlib.sha256(target.read_bytes()).hexdigest() == file.sha256

    manifest_json = json.loads((out_dir / "manifest.json").read_text(encoding="utf-8"))
    KbManifest.model_validate(manifest_json)
    assert manifest_json["files"] == [file.model_dump(mode="json") for file in manifest.files]


def test_build_kb_package_includes_extra_files(tmp_path: Path) -> None:
    out_dir = tmp_path / "kb" / "2026120102"
    manifest = build_kb_package(
        _base(),
        _comps(),
        RULES,
        out_dir,
        kb_version=2026120102,
        min_app_version="0.1.0",
        extra_files={"tftactics_comps.json": {"comps": [{"name": "test"}]}},
    )
    assert "tftactics_comps.json" in {file.path for file in manifest.files}
    payload = json.loads((out_dir / "tftactics_comps.json").read_text(encoding="utf-8"))
    assert payload["comps"][0]["name"] == "test"


def test_set_mismatch_is_rejected(tmp_path: Path) -> None:
    base = _base().model_copy(update={"set_number": 18})
    with pytest.raises(ValueError, match="set mismatch"):
        build_kb_package(
            base,
            _comps(),
            RULES,
            tmp_path / "kb",
            kb_version=1,
            min_app_version="0.1.0",
        )


def test_empty_rules_is_rejected(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="no rules"):
        build_kb_package(
            _base(),
            _comps(),
            {"schemaVersion": 1, "rules": []},
            tmp_path / "kb",
            kb_version=1,
            min_app_version="0.1.0",
        )
