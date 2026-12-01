"""Fetch datatft's season JSON and write a normalized KB snapshot.

Usage:
    npm run crawl:datatft
    uv run --project services/core python tools/crawler/fetch_datatft.py --season 19
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from _http import fetch_text

from tft_fire.kb.datatft import normalize_set, parse_season_urls, pick_season_url

BASE = "https://www.datatft.com"


def main() -> int:
    parser = argparse.ArgumentParser(prog="fetch_datatft")
    parser.add_argument(
        "--season",
        default="auto",
        help='datatft season, e.g. "19" or "16.5"; default auto = highest available',
    )
    parser.add_argument("--out", default="data/kb/dev", help="output root directory")
    args = parser.parse_args()

    shell = fetch_text(f"{BASE}/comp/rank")
    urls = parse_season_urls(shell)
    season_arg = None if args.season == "auto" else args.season
    season, path = pick_season_url(urls, season_arg)
    source_url = path if path.startswith("http") else f"{BASE}{path}"

    payload = json.loads(fetch_text(source_url))
    kb = normalize_set(payload, season, source_url)

    out_dir = Path(args.out) / f"set-{season}"
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / "kb.json"
    target.write_text(
        json.dumps(kb.model_dump(mode="json"), ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
        newline="\n",
    )

    print(f"season {season}: {kb.counts}")
    print(f"wrote {target}")
    if kb.warnings:
        for warning in kb.warnings[:20]:
            print(f"warn: {warning}")
        if len(kb.warnings) > 20:
            print(f"... {len(kb.warnings) - 20} more warnings")
    return 0


if __name__ == "__main__":
    sys.exit(main())
