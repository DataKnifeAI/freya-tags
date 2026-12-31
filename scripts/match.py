"""Exact tag map, then combine rules (color+garment, suffix garment)."""
from __future__ import annotations

from typing import Any


def _norm(tag: str) -> str:
    return tag.strip().lower().replace(" ", "_")


def _garment_roots(payload: dict[str, Any]) -> set[str]:
    roots = payload.get("garment_roots") or []
    return {_norm(g) for g in roots}


def _colors(payload: dict[str, Any]) -> set[str]:
    return {_norm(c) for c in (payload.get("colors") or [])}


def _split_last(norm: str, sep: str) -> tuple[str, str] | None:
    if sep not in norm:
        return None
    head, last = norm.rsplit(sep, 1)
    if not head or not last:
        return None
    return head, last


def lookup(tag: str, payload: dict[str, Any]) -> dict[str, str]:
    raw = tag.strip().lower()
    tags = payload.get("tags") or {}
    if raw in tags:
        return {"tag": raw, **tags[raw]}
    unders = raw.replace(" ", "_")
    if unders in tags:
        return {"tag": raw, **tags[unders]}
    spaced = raw.replace("_", " ")
    if spaced in tags:
        return {"tag": raw, **tags[spaced]}

    garments = _garment_roots(payload)
    colors = _colors(payload)
    norm = _norm(raw)
    for sep, color_src, suffix_src in (
        ("_", "rule:color_garment", "rule:suffix_garment"),
        ("-", "rule:color-garment", "rule:suffix-garment"),
    ):
        parts = _split_last(norm, sep)
        if not parts:
            continue
        head, last = parts
        if last not in garments:
            continue
        first = head.split(sep, 1)[0]
        if first in colors:
            return {"tag": raw, "role": "outfit", "source": color_src}
        return {"tag": raw, "role": "outfit", "source": suffix_src}
    return {"tag": raw, "role": "unknown", "source": "miss"}
