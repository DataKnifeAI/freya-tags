from pathlib import Path

import pytest

from freya_tags.match import lookup

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def payload():
    return __import__("json").loads((ROOT / "dist" / "freya-tags.json").read_text())


@pytest.mark.parametrize(
    ("tag", "want"),
    [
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
        ("red_eyes", "unknown"),
        ("white_background", "unknown"),
        ("black_hair", "unknown"),
    ],
)
def test_lookup_role(payload, tag, want):
    assert lookup(tag, payload)["role"] == want
