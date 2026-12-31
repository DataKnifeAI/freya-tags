#!/usr/bin/env python3
"""Look up a tag in data/slots.json (overrides win)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load() -> dict:
    slots = json.loads((ROOT / "data" / "slots.json").read_text())
    overrides = json.loads((ROOT / "data" / "overrides.json").read_text())
    slots.update(overrides)
    return slots


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("usage: lookup.py <tag>", file=sys.stderr)
        return 2
    tag = argv[1].strip().lower()
    hit = load().get(tag)
    if not hit:
        print(json.dumps({"tag": tag, "slot": "unknown", "source": "miss"}))
        return 0
    print(json.dumps({"tag": tag, **hit}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
