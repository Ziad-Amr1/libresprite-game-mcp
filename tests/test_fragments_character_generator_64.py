"""
Unit and Integration Tests for Fragments 64x64 Character Generator.
Validates project dimensions, layer hierarchy, animation frame counts,
narrative details, and asset export integrity.
"""

from __future__ import annotations

import tempfile
from pathlib import Path
from PIL import Image
import pytest

from libresprite_game_mcp.generators.fragments_character_generator_64 import (
    FRAGMENTS_CHARACTERS_64,
    build_fragments_character_project_64,
    export_fragments_character_suite_64,
    render_mira_64_layers,
    render_warden_64_layers,
    render_sella_64_layers,
    render_keeper_64_layers,
    render_hollow_citizen_64_layers,
)


def test_all_five_characters_registered():
    expected = {"mira", "lamp_warden", "sella", "keeper_of_light", "hollow_citizen"}
    assert set(FRAGMENTS_CHARACTERS_64.keys()) == expected


def test_mira_64_layers_and_project():
    # 1. Test individual layer rendering
    layers = render_mira_64_layers("idle", 0)
    assert set(layers.keys()) == {"Shadow", "Body", "Clothes", "Gear"}
    for name, img in layers.items():
        assert img.size == (64, 64)
        # Check layer has non-transparent pixels (except Gear when character is unequipped)
        if name != "Gear":
            bbox = img.getbbox()
            assert bbox is not None, f"Layer {name} is completely empty!"

    # 2. Test full AsepriteProject build
    proj = build_fragments_character_project_64("mira")
    assert proj.width == 64
    assert proj.height == 64
    assert len(proj.sprite.layers) == 4
    # Frame count: idle(8) + move(8) + jump(8) + shadow_step(8) = 32
    assert len(proj.sprite.frames) == 32

    tag_names = {tag.name for tag in proj.sprite.tags}
    assert tag_names == {"idle", "move", "jump", "shadow_step"}


def test_lamp_warden_64_light_beam_and_project():
    layers = render_warden_64_layers("idle", 0)
    assert set(layers.keys()) == {"Shadow", "Body", "Clothes", "Gear"}
    for name, img in layers.items():
        assert img.size == (64, 64)
        assert img.getbbox() is not None

    # Verify light beam on Shadow layer extends into foreground
    shadow_img = layers["Shadow"]
    beam_pixel = shadow_img.getpixel((48, 55))
    assert beam_pixel[3] > 0, f"Expected projected light beam pixel at (48, 55), got {beam_pixel}"

    proj = build_fragments_character_project_64("lamp_warden")
    assert proj.width == 64
    assert proj.height == 64
    # idle(6) + patrol(6) + alert(4) = 16
    assert len(proj.sprite.frames) == 16
    assert {tag.name for tag in proj.sprite.tags} == {"idle", "patrol", "alert"}


def test_sella_64_layers_and_project():
    layers = render_sella_64_layers("sketch", 0)
    assert set(layers.keys()) == {"Shadow", "Body", "Clothes", "Gear"}
    for name, img in layers.items():
        assert img.size == (64, 64)
        assert img.getbbox() is not None

    proj = build_fragments_character_project_64("sella")
    assert proj.width == 64
    assert proj.height == 64
    # idle(6) + sketch(6) + walk(6) = 18
    assert len(proj.sprite.frames) == 18
    assert {tag.name for tag in proj.sprite.tags} == {"idle", "sketch", "walk"}


def test_keeper_of_light_radiant_pool_and_project():
    layers = render_keeper_64_layers("idle", 0)
    assert set(layers.keys()) == {"Shadow", "Body", "Clothes", "Gear"}

    # Verify Keeper has NO pitch black shadow (all opaque pixels in shadow layer should be radiant/golden/cyan)
    shadow_img = layers["Shadow"]
    for y in range(shadow_img.height):
        for x in range(shadow_img.width):
            px = shadow_img.getpixel((x, y))
            if px[3] > 0:
                # Should not be pure dark obsidian
                brightness = (px[0] + px[1] + px[2]) / 3
                assert brightness > 50, f"Found dark shadow pixel {px} on Keeper's radiant layer!"

    proj = build_fragments_character_project_64("keeper_of_light")
    assert proj.width == 64
    assert proj.height == 64
    # idle(6) + offer(6) + glide(6) = 18
    assert len(proj.sprite.frames) == 18
    assert {tag.name for tag in proj.sprite.tags} == {"idle", "offer", "glide"}


def test_hollow_citizen_64_project():
    layers = render_hollow_citizen_64_layers("idle", 0)
    assert set(layers.keys()) == {"Shadow", "Body", "Clothes", "Gear"}

    proj = build_fragments_character_project_64("hollow_citizen")
    assert proj.width == 64
    assert proj.height == 64
    # idle(6) + work(6) = 12
    assert len(proj.sprite.frames) == 12
    assert {tag.name for tag in proj.sprite.tags} == {"idle", "work"}


def test_export_fragments_character_suite_64():
    with tempfile.TemporaryDirectory() as tmpdir:
        res = export_fragments_character_suite_64("mira", tmpdir, scale=4)
        assert Path(res["aseprite"]).exists()
        assert Path(res["sheet_png"]).exists()
        assert Path(res["sheet_json"]).exists()
        assert Path(res["preview_gif"]).exists()
        assert Path(res["idle"]).exists()
        assert Path(res["move"]).exists()
        assert Path(res["jump"]).exists()
        assert Path(res["shadow_step"]).exists()

        # Check sheet image dimensions: 32 frames * 64px = 2048px wide, 64px tall
        with Image.open(res["sheet_png"]) as sheet_img:
            assert sheet_img.size == (32 * 64, 64)
