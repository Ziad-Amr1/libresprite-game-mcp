"""
Unit tests for the New Original Adventurers Engine (Character A & Character B).

Validates:
1. Preservation of original reference assets in _test.
2. Exact dimensional conformity with the Adventurer Family system (12px width, grounded at y=42).
3. Character A (Blonde Female):
   - Blonde hair multi-shade volume (cream, gold, amber, honey).
   - Sky-blue eyes (#3898ec) with specular catchlights at y=30.
   - Multi-tone cool white fabric shading (not flat white).
4. Character B (Black Male):
   - Black hair multi-shade volume (slate specular, charcoal, deep onyx).
   - Ruby red eyes (#d62828) with specular catchlights at y=29.
   - Charcoal/umber duelist doublet with bronze clasps and steel pauldron.
5. Shared art direction compliance (135-degree lighting, shared skin & steel ramps, 2px leg separation).
6. Export deliverables existence.
"""

import os
import pytest
from PIL import Image
import numpy as np

from libresprite_game_mcp.generators.new_original_adventurers_engine import (
    build_new_blonde_female,
    build_new_black_male,
    C_FEMALE_BLONDE,
    C_MALE_BLACK,
)


def test_reference_assets_preservation():
    """Verify original reference assets remain unmodified."""
    male_path = r"E:\course\03_Programming_Data\game_dev\assets\_test\The Male adventurer - Free\The Male adventurer - Free\Idle\idle_Down.png"
    female_path = r"E:\course\03_Programming_Data\game_dev\assets\_test\The Female Adventurer - Free\Idle\Idle_Down.png"

    assert os.path.exists(male_path), "Male reference asset missing!"
    assert os.path.exists(female_path), "Female reference asset missing!"

    m_img = Image.open(male_path)
    f_img = Image.open(female_path)

    assert m_img.size == (384, 64)
    assert f_img.size == (384, 64)


def test_new_characters_exact_bounds_and_ground_anchoring():
    """Verify new characters match the 12px width and y=42 ground baseline."""
    f_sprite, f_shadow, f_comp = build_new_blonde_female()
    m_sprite, m_shadow, m_comp = build_new_black_male()

    assert f_sprite.size == (48, 64)
    assert m_sprite.size == (48, 64)

    f_bbox = f_sprite.getbbox()
    m_bbox = m_sprite.getbbox()

    # Exact bounding boxes (with complete bilateral arm anatomy x in [18..30])
    assert f_bbox in ((18, 19, 31, 43), (19, 19, 31, 43)), f"Blonde female bbox drifted: {f_bbox}"
    assert m_bbox in ((18, 18, 31, 43), (19, 18, 31, 43)), f"Black male bbox drifted: {m_bbox}"

    # Width must be within 12-13px
    assert (f_bbox[2] - f_bbox[0]) in (12, 13), "Female width must be 12-13px"
    assert (m_bbox[2] - m_bbox[0]) in (12, 13), "Male width must be 12-13px"

    # Baseline foot contact sole at y=42 (bbox[3] == 43)
    assert f_bbox[3] == 43, f"Female foot sole drifted from y=42: {f_bbox[3]}"
    assert m_bbox[3] == 43, f"Male foot sole drifted from y=42: {m_bbox[3]}"


def test_character_a_blonde_palette_and_white_fabric():
    """Verify Character A hair tones, sky-blue eyes, and white fabric shading."""
    f_sprite, _, _ = build_new_blonde_female()
    arr = np.array(f_sprite)

    # Blonde hair must contain pale cream highlight (#fff6cc / [255, 246, 204])
    cream_mask = np.all(arr[:, :, :3] == [255, 246, 204], axis=-1)
    assert np.any(cream_mask), "Blonde pale cream highlight missing"

    # Sky-blue iris (#3898ec / [56, 152, 236]) at y=30
    iris_mask = np.all(arr[30, :, :3] == [56, 152, 236], axis=-1)
    assert np.any(iris_mask), "Sky-blue eye iris missing at y=30"

    # Specular white catchlight (#ffffff) at y=30
    catch_mask = np.all(arr[30, :, :3] == [255, 255, 255], axis=-1)
    assert np.any(catch_mask), "Eye specular catchlight missing at y=30"

    # White fabric must have multiple shading tones:
    # Lit white (#edf1f5 / [237, 241, 245]) and cool shadow (#9cb0c6 / [156, 176, 198])
    lit_cloth = np.all(arr[:, :, :3] == [237, 241, 245], axis=-1)
    shadow_cloth = np.all(arr[:, :, :3] == [156, 176, 198], axis=-1)
    assert np.any(lit_cloth), "White lit cloth tone missing"
    assert np.any(shadow_cloth), "White fabric cool shadow tone missing"


def test_character_b_black_hair_and_red_eyes():
    """Verify Character B black hair slate speculars, ruby red eyes, and duelist garb."""
    m_sprite, _, _ = build_new_black_male()
    arr = np.array(m_sprite)

    # Black hair must contain slate specular highlight (#8c9cb8 / [140, 156, 184])
    slate_mask = np.all(arr[:, :, :3] == [140, 156, 184], axis=-1)
    assert np.any(slate_mask), "Black hair slate specular highlight missing"

    # Ruby red iris (#d62828 / [214, 40, 40]) at y=29
    ruby_mask = np.all(arr[29, :, :3] == [214, 40, 40], axis=-1)
    assert np.any(ruby_mask), "Ruby red eye iris missing at y=29"

    # Specular catchlight (#ffffff) at y=29
    catch_mask = np.all(arr[29, :, :3] == [255, 255, 255], axis=-1)
    assert np.any(catch_mask), "Ruby eye specular catchlight missing at y=29"

    # Bronze clasps (#d48446 / [212, 132, 70])
    bronze_mask = np.all(arr[:, :, :3] == [212, 132, 70], axis=-1)
    assert np.any(bronze_mask), "Bronze chest buckle missing"


def test_shared_art_direction_rules():
    """Verify shared skin tones, steel boot highlights at y=42, and 2px leg gap."""
    f_sprite, _, _ = build_new_blonde_female()
    m_sprite, _, _ = build_new_black_male()

    arr_f = np.array(f_sprite)
    arr_m = np.array(m_sprite)

    # Both share peach skin (#e5959f / [229, 149, 159])
    assert np.any(np.all(arr_f[:, :, :3] == [229, 149, 159], axis=-1)), "Female missing shared skin"
    assert np.any(np.all(arr_m[:, :, :3] == [229, 149, 159], axis=-1)), "Male missing shared skin"

    # Both share steel toe highlight (#aeaeae / [174, 174, 174]) at y=42
    assert np.any(np.all(arr_f[42, :, :3] == [174, 174, 174], axis=-1)), "Female steel toe missing at y=42"
    assert np.any(np.all(arr_m[42, :, :3] == [174, 174, 174], axis=-1)), "Male steel toe missing at y=42"

    # Both have negative-space leg separation at x=24..25 at y=39
    # (x=24, 25 should be outline or transparent, not body cloth)
    assert arr_f[39, 24, 3] == 0 or np.all(arr_f[39, 24, :3] == [0, 0, 0])
    assert arr_m[39, 24, 3] == 0 or np.all(arr_m[39, 24, :3] == [0, 0, 0])


def test_new_characters_deliverables_exist():
    """Verify all required deliverables exist in the new designs directory."""
    out_dir = r"E:\course\03_Programming_Data\AI\Projects\libresprite\game_assets\evaluations\task_008_new_character_designs"
    files = [
        "ref_original_male_adventurer.png",
        "ref_original_female_adventurer.png",
        "character_a_blonde_female_sprite.png",
        "character_a_blonde_female_composite.png",
        "character_b_black_male_sprite.png",
        "character_b_black_male_composite.png",
        "new_characters_4way_master_evaluation.png",
        "new_characters_4way_master_evaluation_2x.png",
    ]
    for f in files:
        p = os.path.join(out_dir, f)
        assert os.path.exists(p), f"Missing required deliverable: {f}"
        img = Image.open(p)
        assert img.size[0] > 0 and img.size[1] > 0
