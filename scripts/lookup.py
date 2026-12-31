#!/usr/bin/env python3
"""Look up a tag against dist/freya-tags.json (compact rule matrix)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from match import lookup  # noqa: E402


def load_payload() -> dict:
    dist = ROOT / "dist" / "freya-tags.json"
    if not dist.is_file():
        raise SystemExit("run scripts/generate.py first")
    return json.loads(dist.read_text())


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("usage: lookup.py <tag>", file=sys.stderr)
        return 2
    print(json.dumps(lookup(argv[1], load_payload())))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
