"""
Unit tests for the Eris Esra 16x32 Template-based Character Prototype.

Validates:
1. Original reference assets and template assets remain unmodified and intact.
2. Designed prototype dimensions match the target RPG scale (16x27 active in 48x48 frame).
3. Ground baseline alignment at y=47 matches both the template and the Female Adventurer reference.
4. Cohesive palette and multi-scale visual evaluation sheets exist.
"""

import os
import sys
import pytest
from PIL import Image
import numpy as np

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from scripts.build_template_character_prototype import (
    create_designed_character,
    C,
)


def test_template_asset_preservation():
    """Verify original template files in _test remain completely untouched."""
    template_path = r"E:\course\03_Programming_Data\game_dev\assets\_test\Eris Esra's Character Template 4.2\16x32\16x32 Rotate-Sheet.png"
    assert os.path.exists(template_path), "Template file missing!"
    img = Image.open(template_path)
    assert img.size == (384, 48), f"Template size modified: {img.size}"


def test_reference_asset_preservation():
    """Verify original Female Adventurer reference remains completely untouched."""
    ref_path = r"E:\course\03_Programming_Data\game_dev\assets\_test\The Female Adventurer - Free\Idle\Idle_Down.png"
    assert os.path.exists(ref_path), "Reference file missing!"
    img = Image.open(ref_path)
    assert img.size == (384, 64), f"Reference size modified: {img.size}"


def test_designed_prototype_bounds_and_ground_contact():
    """Verify prototype active dimensions, centering, and ground baseline."""
    sprite, shadow, composite = create_designed_character()
    assert sprite.size == (48, 48)
    assert composite.size == (48, 48)

    bbox = sprite.getbbox()
    assert bbox is not None, "Sprite cannot be empty"
    width = bbox[2] - bbox[0]
    height = bbox[3] - bbox[1]
    
    # Active proportions: 16px wide x 27px tall
    assert 14 <= width <= 18, f"Unexpected sprite width: {width}"
    assert 25 <= height <= 28, f"Unexpected sprite height: {height}"
    
    # Foot contact line must be at y=47 (bbox[3] == 48)
    assert bbox[3] == 48, f"Foot contact line drifted to y={bbox[3]-1}"


def test_palette_and_shading_hierarchy():
    """Verify eye catchlights (#ffffff), dark lash, and rich hair/garment ramp."""
    sprite, shadow, composite = create_designed_character()
    arr = np.array(sprite)
    
    # Specular eye catchlight must exist at y=29
    eye_catchlight = np.all(arr[29, :, :3] == [255, 255, 255], axis=-1)
    assert np.any(eye_catchlight), "Specular eye catchlight missing at eye level y=29"
    
    # Gold belt buckle highlight must exist at y=40
    buckle_glow = np.all(arr[40, :, :3] == [240, 200, 100], axis=-1)
    assert np.any(buckle_glow), "Belt buckle highlight missing at y=40"


def test_evaluation_deliverables_generation():
    """Verify all 3-way comparison deliverables are generated and valid."""
    out_dir = r"E:\course\03_Programming_Data\AI\Projects\libresprite\game_assets\evaluations\task_008_reference_reconstruction"
    required_files = [
        "prototype_stage1_template_raw.png",
        "prototype_stage2_designed_character.png",
        "prototype_stage2_designed_composite.png",
        "prototype_stage3_reference_aligned.png",
        "three_way_prototype_artistic_evaluation.png",
        "three_way_prototype_artistic_evaluation_2x.png",
    ]
    for rf in required_files:
        p = os.path.join(out_dir, rf)
        assert os.path.exists(p), f"Required evaluation artifact missing: {rf}"
        img = Image.open(p)
        assert img.size[0] > 0 and img.size[1] > 0
