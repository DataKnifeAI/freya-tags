from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest

_ROOT = Path(__file__).resolve().parents[1]
_SPEC = importlib.util.spec_from_file_location(
    "next_release_tag", _ROOT / "scripts" / "next_release_tag.py"
)
assert _SPEC and _SPEC.loader
_mod = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(_mod)
next_patch = _mod.next_patch


def test_next_patch_from_latest() -> None:
    assert next_patch("v0.1.6") == "v0.1.7"
    assert next_patch("0.1.6") == "v0.1.7"


def test_next_patch_when_none() -> None:
    assert next_patch(None) == "v0.1.1"
    assert next_patch("") == "v0.1.1"
    assert next_patch("   ") == "v0.1.1"


def test_next_patch_rolls_patch_not_minor() -> None:
    assert next_patch("v1.2.9") == "v1.2.10"
    assert next_patch("v0.9.99") == "v0.9.100"


def test_next_patch_rejects_junk() -> None:
    with pytest.raises(SystemExit, match="vMAJOR.MINOR.PATCH"):
        next_patch("main")
