from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .build import KbManifest
from .models import KbAugment, KbChampion, KbComps, KbItem, KbItemTierList, KbTrait


class KbLoadError(RuntimeError):
    pass


@dataclass(frozen=True, slots=True)
class KbBundle:
    manifest: KbManifest
    champions: list[KbChampion]
    items: list[KbItem]
    augments: list[KbAugment]
    traits: list[KbTrait]
    comps: KbComps
    rules: dict[str, Any]
    tftactics_comps: dict[str, Any] | None = None
    item_tierlist: KbItemTierList | None = None


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


class FileKbRepository:
    """Load a KB package from a directory and verify every manifest hash."""

    def __init__(self, directory: Path) -> None:
        self._dir = directory.resolve()

    def load(self) -> KbBundle:
        if not self._dir.is_dir():
            raise KbLoadError(f"KB directory not found: {self._dir}")

        manifest = KbManifest.model_validate(self._read_json("manifest.json"))
        for entry in manifest.files:
            path = self._safe_path(entry.path)
            if not path.is_file():
                raise KbLoadError(f"KB file missing: {entry.path}")
            if path.stat().st_size != entry.size:
                raise KbLoadError(f"KB file size mismatch: {entry.path}")
            if _sha256(path) != entry.sha256:
                raise KbLoadError(f"KB file hash mismatch: {entry.path}")

        champions = [KbChampion.model_validate(item) for item in self._read_list("champions.json")]
        items = [KbItem.model_validate(item) for item in self._read_list("items.json")]
        augments = [KbAugment.model_validate(item) for item in self._read_list("augments.json")]
        traits = [KbTrait.model_validate(item) for item in self._read_list("traits.json")]
        comps = KbComps.model_validate(self._read_json("comps.json"))
        rules = self._read_json("rules.json")
        if not isinstance(rules, dict):
            raise KbLoadError("rules.json must be an object")
        tftactics = self._read_json("tftactics_comps.json") if (self._dir / "tftactics_comps.json").exists() else None
        tierlist = (
            KbItemTierList.model_validate(self._read_json("item_tierlist.json"))
            if (self._dir / "item_tierlist.json").exists()
            else None
        )

        return KbBundle(
            manifest=manifest,
            champions=champions,
            items=items,
            augments=augments,
            traits=traits,
            comps=comps,
            rules=rules,
            tftactics_comps=tftactics if isinstance(tftactics, dict) else None,
            item_tierlist=tierlist,
        )

    def _safe_path(self, relative: str) -> Path:
        path = (self._dir / relative).resolve()
        if self._dir not in path.parents and path != self._dir:
            raise KbLoadError(f"unsafe KB path: {relative}")
        return path

    def _read_json(self, name: str) -> Any:
        return json.loads(self._safe_path(name).read_text(encoding="utf-8"))

    def _read_list(self, name: str) -> list[Any]:
        value = self._read_json(name)
        if not isinstance(value, list):
            raise KbLoadError(f"{name} must be a list")
        return value
