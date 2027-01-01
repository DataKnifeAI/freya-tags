#!/usr/bin/env python3
"""Smoke the v0.1 matrix. Fail if a known tag gets the wrong role."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from freya_tags.match import lookup
CASES = [
    ("lingerie", "outfit"),
    ("fuchsia_shirt", "outfit"),
    ("bracer", "outfit"),
    ("navel", "body"),
    ("cleavage", "outfit"),
    ("formal", "outfit"),
    ("cowboy shot", "camera"),
    ("arms at sides", "camera"),
    ("1girl", "count"),
    ("3girls", "count"),
    ("2girl", "count"),
    ("solo", "count"),
    ("bedroom", "setting"),
    ("cyclops", "identity"),
    ("lipstick", "identity"),
    ("score_9", "quality"),
    ("rating-explicit", "quality"),
    ("large breasts", "body"),
    ("medium_breasts", "body"),
    ("orange hair", "identity"),
    ("red_eyes", "identity"),
    ("black_hair", "identity"),
    ("1man", "count"),
    ("male focus", "count"),
    ("bulge", "body"),
    ("night", "setting"),
    ("absurdres", "quality"),
    ("crop_top", "outfit"),
    ("blonde hair", "identity"),
    ("grey skin", "identity"),
    ("white_background", "setting"),
    ("wide hips", "body"),
    ("long sleeves", "outfit"),
    ("kissing", "act"),
    ("sex", "act"),
    ("on back", "act"),
    ("missionary", "act"),
    ("doggystyle", "act"),
    ("forest", "setting"),
    ("on bed", "setting"),
    ("cafe", "setting"),
    ("blue_sky", "setting"),
    ("school", "setting"),
    ("classroom", "setting"),
    ("official art", "quality"),
    ("dramatic lighting", "quality"),
    ("2d", "quality"),
    ("mouth focus", "camera"),
    ("nude", "act"),
    ("school uniform", "outfit"),
    ("pointy ears", "identity"),
    ("gigantic breasts", "body"),
    ("wide hips", "body"),
    ("shiny skin", "identity"),
    ("fox ears", "identity"),
    ("multiple girls", "count"),
    ("black vest", "outfit"),
    ("ahoge", "identity"),
]


def main() -> int:
    payload = json.loads((ROOT / "dist" / "freya-tags.json").read_text())
    bad = 0
    for tag, want in CASES:
        got = lookup(tag, payload)["role"]
        mark = "ok" if got == want else "FAIL"
        if got != want:
            bad += 1
        print(f"{mark:4} {tag!r:22} → {got} (want {want})")
    aliases = payload.get("aliases") or {}
    for src, dst in aliases.items():
        got = lookup(dst, payload)["role"]
        mark = "ok" if got != "unknown" else "FAIL"
        if got == "unknown":
            bad += 1
        print(f"{mark:4} alias {src!r} -> {dst!r} → {got}")
    assume = payload.get("adult_assumptions") or {}
    if "navel" not in (assume.get("always") or []):
        print("FAIL adult_assumptions.always missing navel")
        bad += 1
    else:
        print("ok   adult_assumptions")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
