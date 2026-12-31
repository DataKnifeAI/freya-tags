#!/usr/bin/env python3
"""Optional: print Danbooru implication counts for garment roots.

Does not write a tag dump. Bare terms + combine rules live in data/by_role.json.
"""
from __future__ import annotations

import json
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
UA = "FreyaTags/0.1 (+https://github.com/DataKnifeAI/freya-tags)"
BASE = "https://danbooru.donmai.us"


def get_json(path: str, params: dict) -> object:
    q = urllib.parse.urlencode(params, doseq=True)
    req = urllib.request.Request(
        f"{BASE}{path}?{q}",
        headers={"User-Agent": UA, "Accept": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=45) as resp:
        return json.loads(resp.read().decode())


def main() -> None:
    roots = json.loads((ROOT / "data" / "garment_roots.json").read_text())
    print("implication counts (not written):")
    for name in roots:
        time.sleep(0.35)
        rows = get_json(
            "/tag_implications.json",
            {
                "search[consequent_name]": name,
                "search[status]": "active",
                "limit": 1,
            },
        )
        n = len(rows) if isinstance(rows, list) else 0
        print(f"  {name}: {'yes' if n else 'none'} (sample)")


if __name__ == "__main__":
    main()
