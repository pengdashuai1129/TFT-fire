from __future__ import annotations

import json
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[3]
KB_DIR = ROOT / "apps" / "desktop" / "resources" / "kb-baseline"


def test_rules_example_matches_schema() -> None:
    schema = json.loads((KB_DIR / "rules.schema.json").read_text(encoding="utf-8"))
    rules = json.loads((KB_DIR / "rules.json").read_text(encoding="utf-8"))

    Draft202012Validator(schema).validate(rules)

    ids = [rule["id"] for rule in rules["rules"]]
    assert len(ids) == len(set(ids)), "rule ids must be unique"
