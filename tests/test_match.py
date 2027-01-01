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
        ("school uniform", "outfit"),
        ("open mouth", "camera"),
        ("best quality", "quality"),
        ("french braid", "identity"),
        ("hair ornament", "identity"),
        ("forehead mark", "identity"),
        ("huge cock", "body"),
        ("natural breasts", "body"),
        ("light smile", "camera"),
        ("full body", "camera"),
        ("male focus", "count"),
        ("multiple girls", "count"),
        ("black vest", "outfit"),
        ("ahoge", "identity"),
        ("arm up", "camera"),
        ("night sky", "setting"),
        ("blurry background", "setting"),
        ("rabbit ears", "identity"),
        ("medium hair", "identity"),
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
        ("cowgirl position", "act"),
        ("fellatio", "act"),
        ("forest", "setting"),
        ("on bed", "setting"),
        ("starry sky", "setting"),
        ("rain", "setting"),
        ("cafe", "setting"),
        ("blue_sky", "setting"),
        ("school", "setting"),
        ("classroom", "setting"),
        ("hallway", "setting"),
        ("official art", "quality"),
        ("dramatic lighting", "quality"),
        ("2d", "quality"),
        ("mouth focus", "camera"),
        ("nude", "act"),
        ("pointy ears", "identity"),
        ("gigantic breasts", "body"),
        ("black background", "setting"),
        ("green sclera", "identity"),
        ("fullbody", "camera"),
        ("1 man", "count"),
        ("male", "count"),
        ("official style", "quality"),
        ("arched back", "camera"),
        ("eye catching", "quality"),
        ("closeup", "camera"),
        ("close-up", "camera"),
        ("hi res", "quality"),
        ("shiny skin", "identity"),
        ("long hair", "identity"),
        ("from behind", "camera"),
        ("simple background", "setting"),
        ("fox ears", "identity"),
        ("pale skin", "identity"),
        ("detailed eyes", "quality"),
        ("medium breast", "body"),
        ("looking up", "camera"),
        ("black eyeliner", "identity"),
    ],
)
def test_lookup_role(payload, tag, want):
    assert lookup(tag, payload)["role"] == want


def test_alias_targets_are_in_by_role(payload):
    aliases = payload.get("aliases") or {}
    for src, dst in aliases.items():
        role = lookup(dst, payload)["role"]
        assert role != "unknown", f"{src!r} -> {dst!r} is unknown"


def test_stamp_order_puts_ask_then_body_before_quality(payload):
    from freya_tags.match import order_tags

    out = order_tags(
        ["masterpiece", "1boy", "navel", "standing", "beach", "xyzzy"],
        payload,
    )
    assert out[0] == "xyzzy"
    assert out.index("navel") < out.index("1boy")
    assert out.index("1boy") < out.index("standing")
    assert out.index("standing") < out.index("beach")
    assert out[-1] == "masterpiece"
