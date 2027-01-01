"""Exact by_role, then count/control/color combine rules."""
from __future__ import annotations

from typing import Any


def _norm(tag: str) -> str:
    return tag.strip().lower().replace(" ", "_")


def _set(payload: dict[str, Any], key: str) -> set[str]:
    return {_norm(x) for x in (payload.get(key) or [])}


def _index(payload: dict[str, Any]) -> dict[str, str]:
    out: dict[str, str] = {}
    for role, names in (payload.get("by_role") or {}).items():
        for name in names:
            out[name.lower()] = role
            out[_norm(name)] = role
            out[name.lower().replace("_", " ")] = role
    tags = payload.get("tags") or {}
    for name, meta in tags.items():
        if isinstance(meta, dict) and meta.get("role"):
            out[name.lower()] = meta["role"]
    return out


def _pair(
    unders: str, lefts: set[str], rights: set[str]
) -> tuple[str, str] | None:
    lefts_l = sorted(lefts, key=len, reverse=True)
    rights_l = sorted(rights, key=len, reverse=True)
    for left in lefts_l:
        for sep in ("_", "-", ""):
            prefix = f"{left}{sep}"
            if len(prefix) >= len(unders):
                continue
            if unders.startswith(prefix) and unders[len(prefix) :] in rights:
                return left, unders[len(prefix) :]
    for right in rights_l:
        for sep in ("_", "-", ""):
            prefix = f"{right}{sep}"
            if len(prefix) >= len(unders):
                continue
            if unders.startswith(prefix) and unders[len(prefix) :] in lefts:
                return unders[len(prefix) :], right
    return None


def lookup(tag: str, payload: dict[str, Any]) -> dict[str, str]:
    raw = tag.strip().lower()
    idx = _index(payload)
    if raw in idx:
        return {"tag": raw, "role": idx[raw], "source": "by_role"}
    unders = _norm(raw)
    if unders in idx:
        return {"tag": raw, "role": idx[unders], "source": "by_role"}
    spaced = raw.replace("_", " ")
    if spaced in idx:
        return {"tag": raw, "role": idx[spaced], "source": "by_role"}

    aliases = payload.get("aliases") or {}
    dest = aliases.get(raw) or aliases.get(unders) or aliases.get(spaced)
    if dest:
        d = str(dest).strip().lower()
        if d and d != raw:
            d_under = _norm(d)
            d_space = d.replace("_", " ")
            role = idx.get(d) or idx.get(d_under) or idx.get(d_space)
            if role:
                return {"tag": raw, "role": role, "source": "alias"}
            chained = dict(payload)
            chained["aliases"] = {}
            hit = lookup(d, chained)
            if hit.get("role") and hit["role"] != "unknown":
                return {"tag": raw, "role": hit["role"], "source": "alias"}

    garments = _set(payload, "garment_roots")
    if unders in garments:
        return {"tag": raw, "role": "outfit", "source": "rule:garment_atom"}
    if unders in _set(payload, "body_roots"):
        return {"tag": raw, "role": "body", "source": "rule:body_atom"}
    if unders in _set(payload, "appearance_roots"):
        return {"tag": raw, "role": "identity", "source": "rule:appearance_atom"}
    if unders in _set(payload, "setting_roots"):
        return {"tag": raw, "role": "setting", "source": "rule:setting_atom"}

    counts = sorted(_set(payload, "counts"), key=len, reverse=True)
    subjects = _set(payload, "subjects") or _set(payload, "count_nouns")
    for count in counts:
        if unders.startswith(count):
            rest = unders[len(count) :]
            if rest.startswith("_"):
                rest = rest[1:]
            if rest in subjects:
                return {"tag": raw, "role": "count", "source": "rule:count_subject"}

    keys = _set(payload, "keys") or _set(payload, "controls")
    values = _set(payload, "values") or _set(payload, "versions")
    if _pair(unders, keys, values):
        return {"tag": raw, "role": "quality", "source": "rule:key_value"}

    garments = _set(payload, "garment_roots")
    colors = _set(payload, "colors")
    blocked = _set(payload, "not_garment_suffix")
    for sep, color_src, suffix_src in (
        ("_", "rule:color_garment", "rule:suffix_garment"),
        ("-", "rule:color-garment", "rule:suffix-garment"),
    ):
        if sep not in unders:
            continue
        head, last = unders.rsplit(sep, 1)
        if not head or not last or last in blocked or last not in garments:
            continue
        first = head.split(sep, 1)[0]
        if first in colors:
            return {"tag": raw, "role": "outfit", "source": color_src}
        return {"tag": raw, "role": "outfit", "source": suffix_src}

    sizes = _set(payload, "sizes")
    body_roots = _set(payload, "body_roots")
    words = raw.split()
    if len(words) == 2 and _norm(words[0]) in sizes and _norm(words[1]) in body_roots:
        return {"tag": raw, "role": "body", "source": "rule:size_body"}
    for sep in ("_", "-"):
        if sep not in unders:
            continue
        head, last = unders.rsplit(sep, 1)
        if not head or not last:
            continue
        first = head.split(sep, 1)[0]
        if first in sizes and last in body_roots:
            return {"tag": raw, "role": "body", "source": "rule:size_body"}

    colors = _set(payload, "colors")
    appear = _set(payload, "appearance_roots")
    words = raw.split()
    if len(words) == 2 and _norm(words[0]) in colors and _norm(words[1]) in appear:
        return {"tag": raw, "role": "identity", "source": "rule:color_appearance"}
    for sep in ("_", "-"):
        if sep not in unders:
            continue
        head, last = unders.rsplit(sep, 1)
        if not head or not last:
            continue
        first = head.split(sep, 1)[0]
        if first in colors and last in appear:
            return {"tag": raw, "role": "identity", "source": "rule:color_appearance"}
    setting_roots = _set(payload, "setting_roots")
    if (
        len(words) == 2
        and _norm(words[0]) in colors
        and _norm(words[1]) in setting_roots
    ):
        return {"tag": raw, "role": "setting", "source": "rule:color_setting"}
    for sep in ("_", "-"):
        if sep not in unders:
            continue
        head, last = unders.rsplit(sep, 1)
        if not head or not last:
            continue
        first = head.split(sep, 1)[0]
        if first in colors and last in setting_roots:
            return {"tag": raw, "role": "setting", "source": "rule:color_setting"}

    hit = _two_word(
        raw,
        unders,
        _set(payload, "quality_mods"),
        _set(payload, "quality_parts"),
        "quality",
        "rule:quality_mod_part",
    )
    if hit:
        return hit
    hit = _two_word(
        raw,
        unders,
        _set(payload, "appearance_mods"),
        _set(payload, "appearance_roots"),
        "identity",
        "rule:appearance_mod",
    )
    if hit:
        return hit
    hit = _two_word(
        raw,
        unders,
        _set(payload, "background_mods"),
        _set(payload, "setting_roots"),
        "setting",
        "rule:background_mod",
    )
    if hit:
        return hit
    hit = _two_word(
        raw,
        unders,
        {"from"},
        _set(payload, "from_rel"),
        "camera",
        "rule:from_rel",
    )
    if hit:
        return hit
    hit = _two_word(
        raw,
        unders,
        _set(payload, "creature_mods"),
        _set(payload, "creature_parts") or {"ears", "tail"},
        "identity",
        "rule:creature_part",
    )
    if hit:
        return hit
    hit = _two_word(
        raw,
        unders,
        {"looking"},
        _set(payload, "looking_rel"),
        "camera",
        "rule:looking_rel",
    )
    if hit:
        return hit
    hit = _two_word(
        raw,
        unders,
        _set(payload, "face_state_mods"),
        _set(payload, "face_state_parts"),
        "camera",
        "rule:face_state",
    )
    if hit:
        return hit
    hit = _two_word(
        raw,
        unders,
        _set(payload, "camera_mods"),
        _set(payload, "camera_tails"),
        "camera",
        "rule:camera_mod_tail",
    )
    if hit:
        return hit
    hit = _two_word(
        raw,
        unders,
        _set(payload, "quality_heads"),
        _set(payload, "quality_tails"),
        "quality",
        "rule:quality_head_tail",
    )
    if hit:
        return hit
    hit = _two_word(
        raw,
        unders,
        _set(payload, "style_mods"),
        _set(payload, "style_parts"),
        "identity",
        "rule:style_part",
    )
    if hit:
        return hit
    hit = _two_word(
        raw,
        unders,
        {"hair"},
        _set(payload, "hair_suffixes"),
        "identity",
        "rule:hair_suffix",
    )
    if hit:
        return hit
    hit = _two_word(
        raw,
        unders,
        _set(payload, "mark_mods"),
        _set(payload, "mark_parts"),
        "identity",
        "rule:mark",
    )
    if hit:
        return hit
    hit = _two_word(
        raw,
        unders,
        _set(payload, "expression_mods"),
        _set(payload, "expression_parts"),
        "camera",
        "rule:expression",
    )
    if hit:
        return hit
    hit = _two_word(
        raw,
        unders,
        _set(payload, "nipple_mods"),
        {"nipples", "areolae"},
        "body",
        "rule:nipple_state",
    )
    if hit:
        return hit
    hit = _two_word(
        raw,
        unders,
        _set(payload, "count_heads"),
        _set(payload, "count_tails"),
        "count",
        "rule:count_head_tail",
    )
    if hit:
        return hit
    hit = _two_word(
        raw,
        unders,
        _set(payload, "sky_mods"),
        {"sky"},
        "setting",
        "rule:sky_mod",
    )
    if hit:
        return hit
    hit = _two_word(
        raw,
        unders,
        _set(payload, "sex_mods"),
        {"sex"},
        "act",
        "rule:sex_mod",
    )
    if hit:
        return hit
    hit = _two_word(
        raw,
        unders,
        {"completely"},
        {"nude"},
        "act",
        "rule:completely_nude",
    )
    if hit:
        return hit
    hit = _two_word(
        raw,
        unders,
        _set(payload, "region_mods"),
        _set(payload, "region_parts"),
        "body",
        "rule:region",
    )
    if hit:
        return hit
    hit = _two_word(
        raw,
        unders,
        _set(payload, "limb_mods"),
        _set(payload, "limb_tails"),
        "camera",
        "rule:limb_up",
    )
    if hit:
        return hit
    return {"tag": raw, "role": "unknown", "source": "miss"}


def _two_word(
    raw: str,
    unders: str,
    lefts: set[str],
    rights: set[str],
    role: str,
    source: str,
) -> dict[str, str] | None:
    words = raw.split()
    if len(words) == 2 and _norm(words[0]) in lefts and _norm(words[1]) in rights:
        return {"tag": raw, "role": role, "source": source}
    for sep in ("_", "-"):
        if sep not in unders:
            continue
        head, last = unders.rsplit(sep, 1)
        if not head or not last:
            continue
        first = head.split(sep, 1)[0]
        if first in lefts and last in rights:
            return {"tag": raw, "role": role, "source": source}
    return None


DEFAULT_STAMP_ORDER = [
    "body",
    "count",
    "identity",
    "act",
    "camera",
    "outfit",
    "setting",
    "quality",
]


def stamp_priority(role: str, payload: dict[str, Any] | None = None) -> int:
    """Lower number is closer to CLIP's 77-token head. Unknown (the ask) is 0."""
    order = (payload or {}).get("stamp_order") or DEFAULT_STAMP_ORDER
    if role == "unknown":
        return 0
    try:
        return list(order).index(role) + 1
    except ValueError:
        return 0


def order_tags(tags: list[str], payload: dict[str, Any]) -> list[str]:
    """Stable sort of kept tags. Does not keep/drop."""
    ranked = []
    for i, raw in enumerate(tags):
        t = raw.strip()
        if not t:
            continue
        role = lookup(t, payload)["role"]
        ranked.append((stamp_priority(role, payload), i, t))
    ranked.sort()
    return [t for _, _, t in ranked]
