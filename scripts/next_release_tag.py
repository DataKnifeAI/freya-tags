#!/usr/bin/env python3
"""Print the next patch GitHub release tag (vMAJOR.MINOR.PATCH)."""
from __future__ import annotations

import sys


def next_patch(latest: str | None) -> str:
    tag = (latest or "").strip()
    if not tag:
        return "v0.1.1"
    body = tag[1:] if tag[:1] in "vV" else tag
    parts = body.split(".")
    if len(parts) != 3 or not all(p.isdigit() for p in parts):
        raise SystemExit(f"not a vMAJOR.MINOR.PATCH tag: {latest!r}")
    major, minor, patch = (int(p) for p in parts)
    return f"v{major}.{minor}.{patch + 1}"


def main() -> None:
    latest = sys.argv[1] if len(sys.argv) > 1 else ""
    print(next_patch(latest or None))


if __name__ == "__main__":
    main()
