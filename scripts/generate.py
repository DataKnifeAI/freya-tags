#!/usr/bin/env python3
"""Merge seed + overrides + combine rules into dist/freya-tags.json."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "dist" / "freya-tags.json"


def main() -> None:
    tags = json.loads((ROOT / "data" / "tags.json").read_text())
    overrides = json.loads((ROOT / "data" / "overrides.json").read_text())
    colors = json.loads((ROOT / "data" / "colors.json").read_text())
    garment_roots = json.loads((ROOT / "data" / "garment_roots.json").read_text())
    rules = json.loads((ROOT / "data" / "rules.json").read_text())
    if not isinstance(tags, dict) or not isinstance(overrides, dict):
        raise SystemExit("tags/overrides must be objects")
    tags.update(overrides)
    payload = {
        "schema": "freya-tags/v1",
        "tags": tags,
        "colors": colors,
        "garment_roots": garment_roots,
        "rules": rules,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(payload, indent=2, sort_keys=False) + "\n")
    print(f"wrote {OUT} ({len(tags)} tags, {len(colors)} colors, {len(garment_roots)} garment roots)")


if __name__ == "__main__":
    main()
