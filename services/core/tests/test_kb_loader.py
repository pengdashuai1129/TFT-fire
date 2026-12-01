from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path

import pytest

from tft_fire.application.kb_service import KbService
from tft_fire.kb.build import build_kb_package
from tft_fire.kb.bundle import FileKbRepository, KbLoadError
from tft_fire.kb.models import KbComps, KbSet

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


def _build(tmp_path: Path) -> Path:
    base = KbSet(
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
    comps = KbComps(
        set_number=19,
        patch="19.1",
        source="test",
        source_url="https://example.test/comps.json",
        fetched_at=datetime(2026, 12, 1, tzinfo=UTC),
        source_updated_at=datetime(2026, 12, 1, 2, tzinfo=UTC),
        comps=[],
    )
    out_dir = tmp_path / "kb" / "202612011030"
    build_kb_package(
        base,
        comps,
        RULES,
        out_dir,
        kb_version=202612011030,
        min_app_version="0.1.0",
        published_at=datetime(2026, 12, 1, 3, tzinfo=UTC),
        extra_files={
            "item_tierlist.json": {
                "schema_version": 1,
                "source_url": "https://example.test/item-tierlist",
                "fetched_at": "2026-12-01T00:00:00Z",
                "tabs": {"emblems": []},
            }
        },
    )
    return out_dir


def test_file_kb_repository_loads_and_verifies(tmp_path: Path) -> None:
    out_dir = _build(tmp_path)
    bundle = FileKbRepository(out_dir).load()
    assert bundle.manifest.kbVersion == 202612011030
    assert bundle.manifest.setNumber == 19
    assert bundle.manifest.dataUpdatedAt == datetime(2026, 12, 1, 2, tzinfo=UTC)
    assert bundle.rules["rules"][0]["id"] == "test.rule"
    assert bundle.item_tierlist is not None
    assert bundle.item_tierlist.tabs["emblems"] == []


def test_corrupted_file_is_rejected(tmp_path: Path) -> None:
    out_dir = _build(tmp_path)
    (out_dir / "champions.json").write_text("[]\n", encoding="utf-8")
    with pytest.raises(KbLoadError, match="mismatch"):
        FileKbRepository(out_dir).load()


def test_kb_service_status(tmp_path: Path) -> None:
    out_dir = _build(tmp_path)
    service = KbService(out_dir)
    status = service.status()
    assert status.loaded is True
    assert status.kb_version == 202612011030
    assert status.counts["comps"] == 0
    assert status.counts["item_tierlist_rows"] == 0

    missing = KbService(None)
    assert missing.status().loaded is False
    assert missing.status().error is not None
