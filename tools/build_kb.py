"""Build a KB package from C1/C2 outputs.

Usage:
    npm run build:kb
    npm run build:kb -- --in-dir data/kb/dev/set-19 --kb-version 2026120101
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import UTC, datetime
from pathlib import Path

from jsonschema import Draft202012Validator

from tft_fire.kb.build import build_kb_package
from tft_fire.kb.models import KbComps, KbSet

ROOT = Path(__file__).resolve().parents[1]


def read_json(path: Path) -> object:
    return json.loads(path.read_text(encoding="utf-8"))


def main() -> int:
    parser = argparse.ArgumentParser(prog="build_kb")
    parser.add_argument("--in-dir", default="data/kb/dev/set-19", help="directory with kb.json + comps.json")
    parser.add_argument("--rules", default="apps/desktop/resources/kb-baseline/rules.json")
    parser.add_argument("--rules-schema", default="apps/desktop/resources/kb-baseline/rules.schema.json")
    parser.add_argument("--out", default="dist/kb", help="output root; package goes to <out>/<kb-version>/")
    parser.add_argument(
        "--kb-version",
        type=int,
        default=int(datetime.now(UTC).strftime("%Y%m%d%H%M")),
        help="monotonic integer; defaults to YYYYMMDDHHMM (minute granularity for hotfixes)",
    )
    parser.add_argument("--min-app-version", default=None)
    parser.add_argument("--published-at", default=None, help="ISO timestamp (default: now)")
    args = parser.parse_args()

    in_dir = Path(args.in_dir)
    base = KbSet.model_validate(read_json(in_dir / "kb.json"))
    comps = KbComps.model_validate(read_json(in_dir / "comps.json"))

    rules = read_json(Path(args.rules))
    rules_schema = read_json(Path(args.rules_schema))
    Draft202012Validator(rules_schema).validate(rules)

    min_app_version = args.min_app_version
    if min_app_version is None:
        min_app_version = str(read_json(ROOT / "package.json")["version"])  # type: ignore[index]

    published_at = None
    if args.published_at:
        published_at = datetime.fromisoformat(args.published_at.replace("Z", "+00:00"))
        if published_at.tzinfo is None:
            published_at = published_at.replace(tzinfo=UTC)

    extra_files: dict[str, object] = {}
    tftactics_path = in_dir / "tftactics_comps.json"
    if tftactics_path.exists():
        extra_files["tftactics_comps.json"] = read_json(tftactics_path)
    tierlist_path = in_dir / "item_tierlist.json"
    if tierlist_path.exists():
        extra_files["item_tierlist.json"] = read_json(tierlist_path)

    out_dir = Path(args.out) / str(args.kb_version)
    manifest = build_kb_package(
        base,
        comps,
        rules,
        out_dir,
        kb_version=args.kb_version,
        min_app_version=min_app_version,
        published_at=published_at,
        extra_files=extra_files,
    )

    # The stable manifest URL points at the latest build. Its file paths are
    # relative to the immutable /<kbVersion>/ directory.
    Path(args.out).mkdir(parents=True, exist_ok=True)
    stable_manifest = json.loads((out_dir / "manifest.json").read_text(encoding="utf-8"))
    stable_manifest["basePath"] = str(manifest.kbVersion)
    (Path(args.out) / "manifest.json").write_text(
        json.dumps(stable_manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
        newline="\n",
    )

    print(
        f"KB {manifest.kbVersion} set {manifest.setNumber} patch {manifest.gamePatch} "
        f"dataUpdatedAt {manifest.dataUpdatedAt}: "
        f"{len(manifest.files)} files, {sum(file.size for file in manifest.files)} bytes"
    )
    print(f"wrote {out_dir} (manifest: {Path(args.out) / 'manifest.json'})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
