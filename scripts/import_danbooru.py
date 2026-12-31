#!/usr/bin/env python3
"""Fill data/tags.json from Danbooru's public JSON API (not HTML).

Outfit roles come from active tag implications whose consequent is a garment
root (dress, underwear, …). Camera/body/quality/identity stay a small seed.
Emits both underscore and spaced names so Freya comma-tags match.
"""
from __future__ import annotations

import json
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
UA = "FreyaTags/0.1 (+https://github.com/DataKnifeAI/freya-tags; contact=https://dataknife.ai)"
BASE = "https://danbooru.donmai.us"
SLEEP_S = 0.35
PAGE_LIMIT = 200
MAX_PAGES = 8

OUTFIT_ROOTS = (
    "dress",
    "skirt",
    "shirt",
    "pants",
    "shorts",
    "underwear",
    "panties",
    "bra",
    "bikini",
    "swimsuit",
    "boots",
    "shoes",
    "jacket",
    "coat",
    "hat",
    "socks",
    "stockings",
    "pantyhose",
    "gloves",
    "necktie",
    "scarf",
    "hoodie",
    "sweater",
    "leotard",
    "kimono",
    "uniform",
    "armor",
    "lingerie",
    "see-through",
    "see_through",
    "bodysuit",
    "cape",
    "belt",
)

CAMERA = (
    "looking_at_viewer",
    "cowboy_shot",
    "from_behind",
    "from_side",
    "full_body",
    "upper_body",
    "sitting",
    "standing",
    "smile",
    "solo",
    "1girl",
    "1boy",
    "2girls",
    "2boys",
)

BODY = (
    "navel",
    "nipples",
    "areolae",
    "breasts",
    "collarbone",
    "midriff",
)

IDENTITY = ("cyclops", "eyepatch", "horns", "one-eyed", "one_eyed")

QUALITY = (
    "masterpiece",
    "best_quality",
    "amazing_quality",
    "worst_quality",
    "low_quality",
    "jpeg_artifacts",
)


def spaced(name: str) -> str:
    return name.replace("_", " ").strip().lower()


def get_json(path: str, params: dict) -> object:
    q = urllib.parse.urlencode(params, doseq=True)
    url = f"{BASE}{path}?{q}"
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=45) as resp:
        return json.loads(resp.read().decode())


def implications_for(consequent: str) -> list[str]:
    names: list[str] = []
    for page in range(1, MAX_PAGES + 1):
        time.sleep(SLEEP_S)
        try:
            rows = get_json(
                "/tag_implications.json",
                {
                    "search[consequent_name]": consequent,
                    "search[status]": "active",
                    "limit": PAGE_LIMIT,
                    "page": page,
                },
            )
        except urllib.error.HTTPError as exc:
            print(f"skip {consequent} page {page}: {exc}")
            break
        if not isinstance(rows, list) or not rows:
            break
        for row in rows:
            ant = (row.get("antecedent_name") or "").strip()
            if ant:
                names.append(ant)
        if len(rows) < PAGE_LIMIT:
            break
    return names


def put(dst: dict, name: str, role: str, source: str) -> None:
    for key in {name.lower(), spaced(name)}:
        if not key:
            continue
        prev = dst.get(key)
        if prev and prev.get("role") != role and prev.get("source") == "seed":
            continue
        dst[key] = {"role": role, "source": source}


def main() -> None:
    tags: dict = json.loads((ROOT / "data" / "tags.json").read_text())
    for name in OUTFIT_ROOTS:
        put(tags, name, "outfit", "danbooru-root")
        for ant in implications_for(name):
            put(tags, ant, "outfit", f"danbooru-implication:{name}")
    for name in CAMERA:
        put(tags, name, "camera", "danbooru-seed")
    for name in BODY:
        put(tags, name, "body", "danbooru-seed")
    for name in IDENTITY:
        put(tags, name, "identity", "danbooru-seed")
    for name in QUALITY:
        put(tags, name, "quality", "danbooru-seed")
    (ROOT / "data" / "tags.json").write_text(json.dumps(tags, indent=2, sort_keys=True) + "\n")
    print(f"data/tags.json now {len(tags)} keys")


if __name__ == "__main__":
    main()
