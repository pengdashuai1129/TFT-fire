"""Build a versioned KB package (data files + manifest) from normalized inputs."""

from __future__ import annotations

import hashlib
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field

from .models import KbComps, KbSet


class KbManifestFile(BaseModel):
    path: str
    size: int
    sha256: str


class KbManifest(BaseModel):
    schemaVersion: int = 1
    minAppVersion: str
    kbVersion: int
    setNumber: int
    gamePatch: str | None = None
    publishedAt: datetime
    dataUpdatedAt: datetime | None = None
    basePath: str = ""
    files: list[KbManifestFile] = Field(default_factory=list)


def _write_json(path: Path, payload: Any) -> None:
    path.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
        newline="\n",
    )


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def build_kb_package(
    base: KbSet,
    comps: KbComps,
    rules: dict[str, Any],
    out_dir: Path,
    *,
    kb_version: int,
    min_app_version: str,
    published_at: datetime | None = None,
    extra_files: dict[str, Any] | None = None,
) -> KbManifest:
    if base.set_number != comps.set_number:
        raise ValueError(f"set mismatch: base={base.set_number} comps={comps.set_number}")
    if not rules.get("rules"):
        raise ValueError("rules.json has no rules")

    out_dir.mkdir(parents=True, exist_ok=True)
    payloads: dict[str, Any] = {
        "champions.json": [champion.model_dump(mode="json") for champion in base.champions],
        "items.json": [item.model_dump(mode="json") for item in base.items],
        "augments.json": [augment.model_dump(mode="json") for augment in base.augments],
        "traits.json": [trait.model_dump(mode="json") for trait in base.traits],
        "comps.json": comps.model_dump(mode="json"),
        "rules.json": rules,
    }
    if extra_files:
        payloads.update(extra_files)

    files: list[KbManifestFile] = []
    for name, payload in payloads.items():
        target = out_dir / name
        _write_json(target, payload)
        files.append(KbManifestFile(path=name, size=target.stat().st_size, sha256=_sha256(target)))

    source_times = [value for value in (base.source_updated_at, comps.source_updated_at) if value is not None]
    manifest = KbManifest(
        minAppVersion=min_app_version,
        kbVersion=kb_version,
        setNumber=base.set_number,
        gamePatch=comps.patch,
        publishedAt=published_at or datetime.now(UTC),
        dataUpdatedAt=max(source_times) if source_times else None,
        files=files,
    )
    _write_json(out_dir / "manifest.json", manifest.model_dump(mode="json"))
    return manifest
