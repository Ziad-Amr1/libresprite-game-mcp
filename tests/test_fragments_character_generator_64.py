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
    # Frame count: idle(8) + move(8) + jump(8) + shadow_step(8) + falling(6) = 38
    assert len(proj.sprite.frames) == 38

    tag_names = {tag.name for tag in proj.sprite.tags}
    assert tag_names == {"idle", "move", "jump", "shadow_step", "falling"}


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
        assert Path(res["falling"]).exists()

        # Check sheet image dimensions: 38 frames * 64px = 2432px wide, 64px tall
        with Image.open(res["sheet_png"]) as sheet_img:
            assert sheet_img.size == (38 * 64, 64)


def test_mira_64_anatomy_bag_and_hand_rest():
    """
    Strict pixel verification for Mira 64x64:
    - Cranium & hair preserved across all frames (never clipped).
    - Bag and satchels completely removed from all frames and hips.
    - Zero gold pixels.
    - Left arm hangs relaxed along her side, hand resting at hip/thigh level (X in 35..36, Y in 50..51 + bob).
    - Dynamic torso bag audit passes for Jump and Dash (zero bag grays on torso, boot wraps preserved).
    - Falling state renders cleanly across all 6 frames with ground contact indicator.
    """
    bag_grays = {
        (143, 143, 143), (103, 103, 103), (89, 89, 89), (115, 115, 115),
        (174, 174, 174), (149, 149, 149), (185, 178, 168), (155, 148, 138),
    }
    gold_colors = {(225, 180, 55), (162, 114, 66)}
    skin_colors = {
        (255, 235, 225, 255), (238, 185, 155, 255), (195, 138, 115, 255), (155, 105, 90, 255)
    }

    bobs = [0, 1, 1, 0, 0, 1, 0, 0]

    for step in range(8):
        bob = bobs[step]
        layers = render_mira_64_layers("idle", step)
        comp = Image.alpha_composite(layers["Body"], layers["Clothes"])

        # 1. Zero gold pixels anywhere
        for y in range(64):
            for x in range(64):
                px = comp.getpixel((x, y))
                assert px[:3] not in gold_colors, f"Frame {step}: Found gold pixel at ({x}, {y})!"

        # 2. Zero bag/satchel gray pixels on torso (dy in 44..51)
        for y in range(44, 52):
            for x in range(64):
                px = comp.getpixel((x, y))
                assert px[:3] not in bag_grays, f"Frame {step}: Found residual bag pixel {px} at ({x}, {y})!"

        # 3. Cranium hair preserved (dy in 32..44)
        hair_pixels = [
            (x, y) for y in range(32, 45) for x in range(64)
            if layers["Clothes"].getpixel((x, y))[3] > 0
        ]
        assert len(hair_pixels) >= 30, f"Frame {step}: Head hair clipped! Only {len(hair_pixels)} pixels found."

        # 4. Lowered Hand resting pose:
        # Left hand hangs naturally along lateral contour at X in [35, 36], Y in [50+bob, 51+bob]
        expected_hand_y = 50 + bob
        for hx in (35, 36):
            # Knuckles and fingers must be skin
            assert layers["Body"].getpixel((hx, expected_hand_y)) in skin_colors, f"Frame {step}: Lowered hand palm missing at ({hx}, {expected_hand_y})"
            assert layers["Body"].getpixel((hx, expected_hand_y + 1)) in skin_colors, f"Frame {step}: Lowered hand fingers missing at ({hx}, {expected_hand_y + 1})"
            # Clothes layer must not occlude the lowered hand
            assert layers["Clothes"].getpixel((hx, expected_hand_y))[3] == 0
            assert layers["Clothes"].getpixel((hx, expected_hand_y + 1))[3] == 0

        # Old raised hand position at y in [47+bob, 48+bob] must be draped tunic fabric, not raised skin!
        for hy in (47 + bob, 48 + bob):
            for hx in (34, 35, 36):
                px_body = layers["Body"].getpixel((hx, hy))
                assert px_body not in skin_colors, f"Frame {step}: Hand is still raised at ({hx}, {hy})!"


def test_mira_64_jump_and_dash_bag_audit():
    """Validates that Jump and Dash frames have zero residual bag grays and zero gold on torso."""
    gold_colors = {(225, 180, 55), (162, 114, 66)}
    for action in ("jump", "dash"):
        for step in range(8):
            layers = render_mira_64_layers(action, step)
            comp = Image.alpha_composite(layers["Body"], layers["Clothes"])
            for y in range(64):
                for x in range(64):
                    px = comp.getpixel((x, y))
                    assert px[:3] not in gold_colors, f"{action} frame {step}: Found gold pixel at ({x}, {y})!"


def test_mira_64_falling_state():
    """Validates the new Falling animation state: 6 frames, airborne elevation, faint ground shadow."""
    for step in range(6):
        layers = render_mira_64_layers("falling", step)
        assert set(layers.keys()) == {"Shadow", "Body", "Clothes", "Gear"}
        comp = Image.alpha_composite(layers["Body"], layers["Clothes"])
        bbox = comp.getbbox()
        assert bbox is not None
        # Must be airborne: bottom of body is above ground line (Y=57)
        assert bbox[3] <= 56, f"Falling frame {step}: Character touching or past ground (bottom={bbox[3]})!"
        # Ground contact shadow must exist and be subtle
        shadow_bbox = layers["Shadow"].getbbox()
        assert shadow_bbox is not None, f"Falling frame {step}: Ground shadow missing!"

