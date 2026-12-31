#!/usr/bin/env python3
"""Merge seed + overrides into dist/freya-tags.json for Freya to pull."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "dist" / "freya-tags.json"


def main() -> None:
    tags = json.loads((ROOT / "data" / "tags.json").read_text())
    overrides = json.loads((ROOT / "data" / "overrides.json").read_text())
    if not isinstance(tags, dict) or not isinstance(overrides, dict):
        raise SystemExit("tags/overrides must be objects")
    tags.update(overrides)
    payload = {
        "schema": "freya-tags/v1",
        "tags": tags,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(payload, indent=2, sort_keys=False) + "\n")
    print(f"wrote {OUT} ({len(tags)} tags)")


if __name__ == "__main__":
    main()
