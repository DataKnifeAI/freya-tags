#!/usr/bin/env python3
"""Merge seed + overrides into dist/freya-slots.json for Freya to pull."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "dist" / "freya-slots.json"


def main() -> None:
    slots = json.loads((ROOT / "data" / "slots.json").read_text())
    overrides = json.loads((ROOT / "data" / "overrides.json").read_text())
    if not isinstance(slots, dict) or not isinstance(overrides, dict):
        raise SystemExit("slots/overrides must be objects")
    slots.update(overrides)
    payload = {
        "schema": "freya-slots/v1",
        "slots": slots,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(payload, indent=2, sort_keys=False) + "\n")
    print(f"wrote {OUT} ({len(slots)} tags)")


if __name__ == "__main__":
    main()
