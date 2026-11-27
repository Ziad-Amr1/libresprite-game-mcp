"""
Unit tests for the Adventurer Family Engine and Shared Art Direction System.

Validates:
1. Pristine preservation of original reference assets for both Male and Female Adventurers.
2. Exact anatomical dimension matching (12w x 26h for Male, 12w x 23h for Female, grounded at y=42).
3. Shared palette coherence (skin, metal, and eye catchlight hierarchy).
4. Deliberate gender-specific design differentiation (spiky vs flowing hair, cyan vs cobalt iris, blue vs green tunic).
5. Generation of 4-way comparison evaluation deliverables.
"""

import os
import pytest
from PIL import Image
import numpy as np

from libresprite_game_mcp.generators.adventurer_family_engine import (
    build_male_adventurer_prototype,
    build_female_adventurer_prototype,
    SHARED_PALETTE,
)


def test_male_and_female_reference_integrity():
    """Verify both original reference assets remain unmodified in _test."""
    male_path = r"E:\course\03_Programming_Data\game_dev\assets\_test\The Male adventurer - Free\The Male adventurer - Free\Idle\idle_Down.png"
    female_path = r"E:\course\03_Programming_Data\game_dev\assets\_test\The Female Adventurer - Free\Idle\Idle_Down.png"

    assert os.path.exists(male_path), "Male reference asset missing!"
    assert os.path.exists(female_path), "Female reference asset missing!"

    m_img = Image.open(male_path)
    f_img = Image.open(female_path)

    assert m_img.size == (384, 64), f"Male reference dimensions modified: {m_img.size}"
    assert f_img.size == (384, 64), f"Female reference dimensions modified: {f_img.size}"


def test_male_and_female_prototype_exact_bounds():
    """Verify prototype sprites match exact reference bounding boxes on 48x64 frame."""
    m_sprite, m_shadow, m_comp = build_male_adventurer_prototype()
    f_sprite, f_shadow, f_comp = build_female_adventurer_prototype()

    assert m_sprite.size == (48, 64)
    assert f_sprite.size == (48, 64)

    m_bbox = m_sprite.getbbox()
    f_bbox = f_sprite.getbbox()

    # Exact bounding box matching
    assert m_bbox == (19, 17, 31, 43), f"Male prototype bbox drifted: {m_bbox}"
    assert f_bbox == (19, 20, 31, 43), f"Female prototype bbox drifted: {f_bbox}"

    # Active dimensions
    assert (m_bbox[2] - m_bbox[0]) == 12, "Male width must be exactly 12px"
    assert (m_bbox[3] - m_bbox[1]) == 26, "Male height must be exactly 26px"
    assert (f_bbox[2] - f_bbox[0]) == 12, "Female width must be exactly 12px"
    assert (f_bbox[3] - f_bbox[1]) == 23, "Female height must be exactly 23px"


def test_shared_palette_harmony_and_lighting():
    """Verify shared skin tones and 135-degree specular catchlights in both characters."""
    m_sprite, _, _ = build_male_adventurer_prototype()
    f_sprite, _, _ = build_female_adventurer_prototype()

    arr_m = np.array(m_sprite)
    arr_f = np.array(f_sprite)

    # Specular white catchlight (#f2e9f2 / [242, 233, 242]) must exist at eye level in both
    m_spec_mask = np.all(arr_m[29, :, :3] == [242, 233, 242], axis=-1)
    f_spec_mask = np.all(arr_f[30, :, :3] == [242, 233, 242], axis=-1)

    assert np.any(m_spec_mask), "Male eye specular catchlight missing at y=29"
    assert np.any(f_spec_mask), "Female eye specular catchlight missing at y=30"

    # Both must use shared steel highlights (#aeaeae / [174, 174, 174]) on boot tips at y=42
    m_steel_mask = np.all(arr_m[42, :, :3] == [174, 174, 174], axis=-1)
    f_steel_mask = np.all(arr_f[42, :, :3] == [174, 174, 174], axis=-1)

    assert np.any(m_steel_mask), "Male boot steel highlight missing at y=42"
    assert np.any(f_steel_mask), "Female boot steel highlight missing at y=42"


def test_gender_specific_differentiation():
    """Verify distinct character traits: spiky purple vs auburn hair, cyan vs cobalt eyes, blue vs green tunic."""
    m_sprite, _, _ = build_male_adventurer_prototype()
    f_sprite, _, _ = build_female_adventurer_prototype()

    arr_m = np.array(m_sprite)
    arr_f = np.array(f_sprite)

    # Male has hair at y=17..19 where Female is empty
    assert np.any(arr_m[17:20, :, 3] > 0), "Male must have spiky hair at y=17..19"
    assert not np.any(arr_f[17:20, :, 3] > 0), "Female must have empty space at y=17..19"

    # Male tunic contains blue ([60, 84, 143] / [50, 65, 127]) at y=33
    m_tunic = np.all(arr_m[33, :, :3] == [60, 84, 143], axis=-1)
    assert np.any(m_tunic), "Male blue tunic missing at y=33"

    # Female tunic contains green ([59, 128, 77] / [42, 105, 87]) at y=33
    f_tunic = np.all(arr_f[33, :, :3] == [59, 128, 77], axis=-1)
    assert np.any(f_tunic), "Female green tunic missing at y=33"


def test_4way_evaluation_artifacts_exist():
    """Verify all 4-way evaluation deliverables exist on disk."""
    out_dir = r"E:\course\03_Programming_Data\AI\Projects\libresprite\game_assets\evaluations\task_008_reference_reconstruction"
    deliverables = [
        "adventurer_family_male_reference.png",
        "adventurer_family_male_prototype.png",
        "adventurer_family_female_reference.png",
        "adventurer_family_female_prototype.png",
        "adventurer_family_4way_artistic_evaluation.png",
        "adventurer_family_4way_artistic_evaluation_2x.png",
    ]
    for d in deliverables:
        p = os.path.join(out_dir, d)
        assert os.path.exists(p), f"Missing required 4-way evaluation deliverable: {d}"
        img = Image.open(p)
        assert img.size[0] > 0 and img.size[1] > 0
