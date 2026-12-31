#!/usr/bin/env python3
"""Look up a tag: exact map, then color/garment combine rules."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from match import lookup  # noqa: E402


def load_payload() -> dict:
    dist = ROOT / "dist" / "freya-tags.json"
    if dist.is_file():
        return json.loads(dist.read_text())
    tags = json.loads((ROOT / "data" / "tags.json").read_text())
    tags.update(json.loads((ROOT / "data" / "overrides.json").read_text()))
    return {
        "tags": tags,
        "colors": json.loads((ROOT / "data" / "colors.json").read_text()),
        "garment_roots": json.loads((ROOT / "data" / "garment_roots.json").read_text()),
        "rules": json.loads((ROOT / "data" / "rules.json").read_text()),
    }


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("usage: lookup.py <tag>", file=sys.stderr)
        return 2
    print(json.dumps(lookup(argv[1], load_payload())))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
