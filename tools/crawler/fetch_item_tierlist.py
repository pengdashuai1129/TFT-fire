"""Fetch tftable.cc item tier list and write a normalized item_tierlist.json.

Usage:
    npm run crawl:tierlist
    uv run --project services/core python tools/crawler/fetch_item_tierlist.py --set 19
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from _http import fetch_text

from tft_fire.kb.tftable import derive_set_number, page_props
from tft_fire.kb.tierlist import DEFAULT_SOURCE_URL, normalize_tierlist

BASE = "https://tftable.cc"


def main() -> int:
    parser = argparse.ArgumentParser(prog="fetch_item_tierlist")
    parser.add_argument("--set", type=int, default=None, help="override detected set number")
    parser.add_argument("--out", default="data/kb/dev", help="output root directory")
    args = parser.parse_args()

    set_number = args.set
    if set_number is None:
        meta_html = fetch_text(f"{BASE}/meta")
        patch = ((page_props(meta_html).get("metaStats") or {}).get("metadata") or {}).get("patch")
        set_number = derive_set_number(patch)
        if set_number is None:
            raise SystemExit("cannot determine set number; pass --set")

    html = fetch_text(DEFAULT_SOURCE_URL)
    tierlist = normalize_tierlist(
        page_props(html),
        set_number=set_number,
        source_url=DEFAULT_SOURCE_URL,
    )

    out_dir = Path(args.out) / f"set-{set_number}"
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / "item_tierlist.json"
    target.write_text(
        json.dumps(tierlist.model_dump(mode="json"), ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
        newline="\n",
    )

    rows = sum(len(value) for value in tierlist.tabs.values())
    placements = sum(len(row.placements) for value in tierlist.tabs.values() for row in value)
    print(f"set {set_number}: {rows} items, {placements} placements, {len(tierlist.warnings)} warnings")
    print(f"wrote {target}")
    for warning in tierlist.warnings[:10]:
        print(f"warn: {warning}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
