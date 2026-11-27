"""
Unit tests for libresprite_game_mcp/generators/top_down_character_engine.py.
Verifies Slynyrd Pixelblog 22 top-down character sprite principles:
- Condensed 1/3-to-1/2 head proportions
- Dummy base blockout generation
- 4-direction turnaround and the Mirror Symmetry Trick (West = mirrored East)
- 4-frame foreshortened top-down walk cycles
- Grounding footprint shadow
"""

import pytest
from PIL import Image, ImageOps

from libresprite_game_mcp.generators.top_down_character_engine import (
    generate_dummy_sprite,
    render_top_down_hero_frame,
    build_character_walk_strip,
    build_4direction_turnaround,
    create_footprint_shadow,
    PALETTE_HERO,
    SHADOW_COLOR,
)


def _get_pixel_list(img: Image.Image):
    if hasattr(img, "get_flattened_data"):
        return list(img.get_flattened_data())
    return list(img.getdata())


def test_dummy_sprite_generation():
    dummy_down = generate_dummy_sprite("down", size=32)
    assert dummy_down.size == (32, 32)
    assert dummy_down.mode == "RGBA"

    # Verify dummy base pixels exist
    data = _get_pixel_list(dummy_down)
    assert PALETTE_HERO["dummy_base"] in data

    # Verify dummy directions
    for d in ["up", "east", "west"]:
        dummy = generate_dummy_sprite(d, size=32)
        assert dummy.size == (32, 32)


def test_mirror_symmetry_trick():
    """Pixelblog 22 doctrine: West must be an exact horizontal mirror of East."""
    frame_east = render_top_down_hero_frame("east", action="walk", frame=0, size=32)
    frame_west = render_top_down_hero_frame("west", action="walk", frame=0, size=32)

    mirrored_east_sprite = ImageOps.mirror(frame_east["sprite"])
    assert list(frame_west["sprite"].tobytes()) == list(mirrored_east_sprite.tobytes())


def test_top_down_hero_proportions_and_anatomy():
    frame = render_top_down_hero_frame("down", action="idle", frame=0, size=32)
    sprite = frame["sprite"]
    assert sprite.size == (32, 32)

    # Check that head region (y=4..13) contains skin and hair
    has_hair = False
    has_skin = False
    for y in range(4, 14):
        for x in range(32):
            pix = sprite.getpixel((x, y))
            if pix == PALETTE_HERO["hair_base"]:
                has_hair = True
            elif pix == PALETTE_HERO["skin_base"]:
                has_skin = True
    assert has_hair, "Head should contain hair base pixels"
    assert has_skin, "Head should contain skin base pixels"


def test_footprint_shadow_presence():
    frame = render_top_down_hero_frame("down", action="walk", frame=1, size=32)
    shadow = frame["shadow"]
    assert shadow.size == (32, 32)

    # Shadow should be located in lower ground contact area (cy ~ 28)
    pix = shadow.getpixel((16, 28))
    assert pix == SHADOW_COLOR


def test_walk_cycle_frames():
    for d in ["down", "up", "east", "west"]:
        for f in range(4):
            data = render_top_down_hero_frame(d, action="walk", frame=f, size=32)
            assert data["composite"].size == (32, 32)


def test_turnaround_and_walk_strips():
    strip = build_character_walk_strip("down", size=32)
    assert strip.size == (128, 32)

    turnaround = build_4direction_turnaround(size=32)
    assert turnaround.size == (128, 32)


def test_reference_adventurer_reconstruction():
    from libresprite_game_mcp.generators.top_down_character_engine import (
        render_reference_adventurer_frame,
        build_reference_adventurer_sheet,
    )
    # Test 48x64 frame metric
    f_down = render_reference_adventurer_frame("down", action="walk", frame=0, frame_w=48, frame_h=64)
    assert f_down["composite"].size == (48, 64)
    assert f_down["sprite"].size == (48, 64)
    assert f_down["shadow"].size == (48, 64)

    # Test Ground Contact baseline around y=44..47
    sprite = f_down["sprite"]
    bbox = sprite.getbbox()
    assert bbox is not None
    assert 42 <= bbox[3] <= 48

    # Test Mirror Symmetry Trick for West direction
    f_east = render_reference_adventurer_frame("east", action="walk", frame=2, frame_w=48, frame_h=64)
    f_west = render_reference_adventurer_frame("west", action="walk", frame=2, frame_w=48, frame_h=64)
    mirrored_east = ImageOps.mirror(f_east["sprite"])
    assert list(f_west["sprite"].tobytes()) == list(mirrored_east.tobytes())

    # Test 8-frame sheet generation (8 cols x 4 rows = 384x256)
    sheet = build_reference_adventurer_sheet(action="walk", frame_w=48, frame_h=64)
    assert sheet.size == (384, 256)
    assert sheet.mode == "RGBA"
