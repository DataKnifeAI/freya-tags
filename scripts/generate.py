#!/usr/bin/env python3
"""Build a compact role matrix for the Freya LLM classifier to pull."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "dist" / "freya-tags.json"


def variants(name: str) -> list[str]:
    n = name.strip().lower()
    out = {n, n.replace("_", " "), n.replace(" ", "_")}
    return sorted(x for x in out if x)


def main() -> None:
    by_role = json.loads((ROOT / "data" / "by_role.json").read_text())
    overrides = json.loads((ROOT / "data" / "overrides.json").read_text())
    colors = json.loads((ROOT / "data" / "colors.json").read_text())
    garment_roots = json.loads((ROOT / "data" / "garment_roots.json").read_text())
    rules = json.loads((ROOT / "data" / "rules.json").read_text())
    not_suffix = json.loads((ROOT / "data" / "not_garment_suffix.json").read_text())
    counts = json.loads((ROOT / "data" / "counts.json").read_text())
    subjects = json.loads((ROOT / "data" / "subjects.json").read_text())
    key_names = json.loads((ROOT / "data" / "keys.json").read_text())
    values = json.loads((ROOT / "data" / "values.json").read_text())
    sizes = json.loads((ROOT / "data" / "sizes.json").read_text())
    body_roots = json.loads((ROOT / "data" / "body_roots.json").read_text())
    appearance_roots = json.loads((ROOT / "data" / "appearance_roots.json").read_text())
    setting_roots = json.loads((ROOT / "data" / "setting_roots.json").read_text())
    aliases = json.loads((ROOT / "data" / "aliases.json").read_text())
    stamp_order = json.loads((ROOT / "data" / "stamp_order.json").read_text())
    appearance_mods = json.loads((ROOT / "data" / "appearance_mods.json").read_text())
    background_mods = json.loads((ROOT / "data" / "background_mods.json").read_text())
    from_rel = json.loads((ROOT / "data" / "from_rel.json").read_text())
    creature_mods = json.loads((ROOT / "data" / "creature_mods.json").read_text())
    creature_parts = json.loads((ROOT / "data" / "creature_parts.json").read_text())
    quality_mods = json.loads((ROOT / "data" / "quality_mods.json").read_text())
    quality_parts = json.loads((ROOT / "data" / "quality_parts.json").read_text())
    looking_rel = json.loads((ROOT / "data" / "looking_rel.json").read_text())
    extra_keys = [
        "face_state_mods",
        "face_state_parts",
        "camera_mods",
        "camera_tails",
        "quality_heads",
        "quality_tails",
        "style_mods",
        "style_parts",
        "hair_suffixes",
        "mark_mods",
        "mark_parts",
        "expression_mods",
        "expression_parts",
        "nipple_mods",
        "count_heads",
        "count_tails",
        "sky_mods",
        "sex_mods",
        "region_mods",
        "region_parts",
        "limb_mods",
        "limb_tails",
    ]
    extra = {
        k: json.loads((ROOT / "data" / f"{k}.json").read_text()) for k in extra_keys
    }
    compact: dict[str, list[str]] = {}
    for role, names in by_role.items():
        acc: list[str] = []
        seen: set[str] = set()
        for name in names:
            for v in variants(name):
                if v not in seen:
                    seen.add(v)
                    acc.append(v)
        compact[role] = acc
    for tag, meta in overrides.items():
        role = meta.get("role") if isinstance(meta, dict) else None
        if not role:
            continue
        compact.setdefault(role, [])
        for v in variants(tag):
            if v not in compact[role]:
                compact[role].append(v)
    payload = {
        "schema": "freya-tags/v1",
        "for": "LLM tag-role classifier. One role per tag. Do not invent roles. LoRA/IP names are not in this file.",
        "roles": {
            "outfit": "clothes, underwear, see-through",
            "body": "anatomy",
            "camera": "framing, angle — not how many people, not what they are doing",
            "act": "what people are doing: kiss, hug, a position — not camera",
            "count": "how many people (1girl, 2boys, solo)",
            "setting": "place / time / weather",
            "identity": "generic character marks, not a named IP",
            "quality": "masterpiece / score fluff",
            "unknown": "no match",
        },
        "rules": rules,
        "rule_plain": [
            "Exact string in by_role wins.",
            "{count}{subject} (1girl, 2girl, 3girls, 1boy) → count, not camera.",
            "{key}_{value} / {key}-{value} / {value}{key} (score_9, rating-explicit) → quality.",
            "{size}_{body_root} → body (wide hips, large breasts).",
            "{appearance_mod}_{appearance} → identity (shiny skin, long hair).",
            "{background_mod}_{setting_root} → setting (simple background).",
            "from_{rel} → camera (from behind).",
            "{creature}_{ears|tail} → identity (fox ears).",
            "{quality_mod}_{eyes|hair|face} → quality (detailed eyes).",
            "{color}_{appearance} (orange hair, black eyes) → identity.",
            "{color}_{setting_root} (white background) → setting.",
            "{color}_{garment_root} and {color}-{garment_root} → outfit.",
            "Last token after _ or - is a garment_root → outfit.",
            "Last token in not_garment_suffix (eyes, hair, background, …) is not outfit.",
            "Else unknown. Request-conditional keep/drop is Freya's job, not this file.",
            "stamp_order is CLIP-front priority for kept tags. Unknown/user-ask stays first. Quality last (usually dropped).",
            "adult_assumptions are generic-nude defaults (navel/nipples plus count genitals). Freya stamps them after nude unless the ask or negativePrompt cancels them.",
        ],
        "colors": colors,
        "garment_roots": garment_roots,
        "not_garment_suffix": not_suffix,
        "counts": counts,
        "subjects": subjects,
        "keys": key_names,
        "values": values,
        "sizes": sizes,
        "body_roots": body_roots,
        "appearance_roots": appearance_roots,
        "setting_roots": setting_roots,
        "aliases": aliases,
        "stamp_order": stamp_order,
        "appearance_mods": appearance_mods,
        "background_mods": background_mods,
        "from_rel": from_rel,
        "creature_mods": creature_mods,
        "creature_parts": creature_parts,
        "quality_mods": quality_mods,
        "quality_parts": quality_parts,
        "looking_rel": looking_rel,
        "adult_assumptions": json.loads(
            (ROOT / "data" / "adult_assumptions.json").read_text()
        ),
        **extra,
        "by_role": compact,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(payload, indent=2) + "\n")
    n = sum(len(v) for v in compact.values())
    print(f"wrote {OUT} ({n} bare terms, {len(colors)} colors, {len(garment_roots)} garment roots)")


if __name__ == "__main__":
    main()
