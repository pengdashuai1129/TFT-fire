from __future__ import annotations

import sys
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path

from ..kb.bundle import FileKbRepository, KbBundle


@dataclass(frozen=True, slots=True)
class KbStatus:
    loaded: bool
    kb_version: int | None = None
    set_number: int | None = None
    game_patch: str | None = None
    data_updated_at: datetime | None = None
    counts: dict[str, int] = field(default_factory=dict)
    error: str | None = None


class KbService:
    def __init__(self, directory: Path | None) -> None:
        self._directory = directory
        self._bundle: KbBundle | None = None
        self._error: str | None = "KB directory not configured"
        self.reload()

    def reload(self) -> None:
        if self._directory is None:
            self._bundle = None
            self._error = "KB directory not configured"
            print("[kb] not configured", file=sys.stderr, flush=True)
            return
        try:
            self._bundle = FileKbRepository(self._directory).load()
            self._error = None
            print(
                f"[kb] loaded set {self._bundle.manifest.setNumber} "
                f"version {self._bundle.manifest.kbVersion}",
                file=sys.stderr,
                flush=True,
            )
        except Exception as exc:  # noqa: BLE001 - status must not crash the core
            self._bundle = None
            self._error = str(exc)
            print(f"[kb] load failed: {exc}", file=sys.stderr, flush=True)

    @property
    def bundle(self) -> KbBundle | None:
        return self._bundle

    def status(self) -> KbStatus:
        bundle = self._bundle
        if bundle is None:
            return KbStatus(loaded=False, error=self._error)
        manifest = bundle.manifest
        counts = {
            "champions": len(bundle.champions),
            "items": len(bundle.items),
            "augments": len(bundle.augments),
            "traits": len(bundle.traits),
            "comps": len(bundle.comps.comps),
        }
        if bundle.item_tierlist is not None:
            counts["item_tierlist_rows"] = sum(
                len(rows) for rows in bundle.item_tierlist.tabs.values()
            )
        return KbStatus(
            loaded=True,
            kb_version=manifest.kbVersion,
            set_number=manifest.setNumber,
            game_patch=manifest.gamePatch,
            data_updated_at=manifest.dataUpdatedAt,
            counts=counts,
        )
