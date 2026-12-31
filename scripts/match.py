"""Exact by_role, then color/garment combine rules."""
from __future__ import annotations

from typing import Any


def _norm(tag: str) -> str:
    return tag.strip().lower().replace(" ", "_")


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

    garments = {_norm(g) for g in (payload.get("garment_roots") or [])}
    colors = {_norm(c) for c in (payload.get("colors") or [])}
    blocked = {_norm(c) for c in (payload.get("not_garment_suffix") or [])}
    for sep, color_src, suffix_src in (
        ("_", "rule:color_garment", "rule:suffix_garment"),
        ("-", "rule:color-garment", "rule:suffix-garment"),
    ):
        if sep not in unders:
            continue
        head, last = unders.rsplit(sep, 1)
        if not head or not last:
            continue
        if last in blocked:
            continue
        if last not in garments:
            continue
        first = head.split(sep, 1)[0]
        if first in colors:
            return {"tag": raw, "role": "outfit", "source": color_src}
        return {"tag": raw, "role": "outfit", "source": suffix_src}
    return {"tag": raw, "role": "unknown", "source": "miss"}
