"""Fetch tftable.cc comp index + detail pages and write a normalized comps file.

Usage:
    npm run crawl:tftable
    uv run --project services/core python tools/crawler/fetch_tftable.py --limit 5
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

from _http import fetch_text

from tft_fire.kb.tftable import derive_set_number, normalize_comps, page_props

BASE = "https://tftable.cc"


def main() -> int:
    parser = argparse.ArgumentParser(prog="fetch_tftable")
    parser.add_argument("--set", type=int, default=None, help="override detected set number")
    parser.add_argument("--limit", type=int, default=None, help="only fetch the first N comps (dev)")
    parser.add_argument("--out", default="data/kb/dev", help="output root directory")
    parser.add_argument("--delay", type=float, default=0.6, help="seconds between detail requests")
    args = parser.parse_args()

    meta_html = fetch_text(f"{BASE}/meta")
    meta_props = page_props(meta_html)
    patch = ((meta_props.get("metaStats") or {}).get("metadata") or {}).get("patch")
    set_number = args.set or derive_set_number(patch)
    if set_number is None:
        raise SystemExit("cannot determine set number; pass --set")

    cards = [card for card in meta_props.get("compositionCards") or [] if card.get("slug")]
    if args.limit is not None:
        cards = cards[: args.limit]

    pages: dict[str, dict] = {}
    failures: list[str] = []
    for index, card in enumerate(cards, start=1):
        slug = str(card["slug"])
        try:
            html = fetch_text(f"{BASE}/{slug}")
            pages[slug] = page_props(html)
            print(f"[{index}/{len(cards)}] {slug}: ok")
        except Exception as exc:  # noqa: BLE001 - report and continue
            failures.append(f"{slug}: {exc}")
            print(f"[{index}/{len(cards)}] {slug}: failed ({exc})")
        if args.delay:
            time.sleep(args.delay)

    kb = normalize_comps(
        meta_props,
        pages,
        set_number=set_number,
        source_url=f"{BASE}/meta",
    )
    kb.warnings.extend(failures)

    out_dir = Path(args.out) / f"set-{set_number}"
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / "comps.json"
    target.write_text(
        json.dumps(kb.model_dump(mode="json"), ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
        newline="\n",
    )

    print(f"set {set_number} patch {kb.patch}: {kb.counts}")
    print(f"wrote {target}")
    for warning in kb.warnings[:10]:
        print(f"warn: {warning}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
