"""Export pydantic wire models to JSON Schema.

Usage:
    python scripts/export_contract.py <output-dir>

Callers must put services/core/src on PYTHONPATH. The generated schemas are the
input for packages/protocol/src/generated.ts; they are never edited by hand.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

from pydantic import BaseModel

from tft_fire.api.schemas import (
    ErrorPayload,
    FrameAckResponse,
    HealthResponse,
    HeartbeatPayload,
    KbStatusResponse,
    StateSnapshot,
    SuggestionsResponse,
    WsEnvelope,
)

MODELS: list[type[BaseModel]] = [
    StateSnapshot,
    WsEnvelope,
    HeartbeatPayload,
    ErrorPayload,
    HealthResponse,
    FrameAckResponse,
    KbStatusResponse,
    SuggestionsResponse,
]


def strip_nested_titles(node: object, *, is_root: bool = True) -> None:
    """Pydantic puts a title on every property; json2ts turns those into noisy
    top-level type aliases that collide between schemas. Keep only the root
    title (used as the interface name) and let primitives inline."""
    if isinstance(node, dict):
        for key in list(node):
            if key == "title" and not is_root:
                del node[key]
            else:
                strip_nested_titles(node[key], is_root=False)
    elif isinstance(node, list):
        for item in node:
            strip_nested_titles(item, is_root=False)


def main() -> int:
    if len(sys.argv) != 2:
        print("usage: export_contract.py <output-dir>", file=sys.stderr)
        return 2

    out_dir = Path(sys.argv[1])
    out_dir.mkdir(parents=True, exist_ok=True)

    for model in MODELS:
        schema = model.model_json_schema(by_alias=True)
        strip_nested_titles(schema)
        target = out_dir / f"{model.__name__}.schema.json"
        target.write_text(
            json.dumps(schema, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
            newline="\n",
        )
        print(f"wrote {target}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
