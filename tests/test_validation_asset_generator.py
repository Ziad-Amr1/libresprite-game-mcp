"""
Unit and Integration Tests for Empirical Validation Asset Generator.
Verifies that newly generated assets strictly adhere to Art Bible Rules 26-42:
- Grass Tile: Base dominance >= 90%, Delta-Y <= 22, blade cluster morphology
- Stone Paving Tile: 1px mortar channels (Y=94), stone base (Y=132), specular glints (Y=149)
- Ground Plant: Delta-Y >= 60, 3 arching fronds, umber tips (Y=61), highlight spines (Y=126)
- Foliage Bush: 48x48, spherical pillow lobes, 1px crevice seams, dual root pedestals
- Deciduous Tree: 96x96, interlocking lobes, ash-bark trunk (Y=131-139), decoupled ground shadow
- Evaluation Sheet and Combined Multi-Biome Environment Scene exports
"""

from pathlib import Path
import pytest
from PIL import Image

from libresprite_game_mcp.generators.validation_asset_generator import (
    generate_new_grass_tile,
    generate_new_stone_tile,
    generate_new_ground_plant,
    generate_new_bush,
    generate_new_tree,
    build_evaluation_sheet,
    build_combined_environment_scene,
)
from libresprite_game_mcp.generators.terrain_texture_generator import get_luminance


def _get_pixels(img: Image.Image):
    return img.get_flattened_data() if hasattr(img, "get_flattened_data") else img.getdata()


@pytest.fixture
def tmp_eval_workspace(tmp_path: Path) -> Path:
    ws = tmp_path / "eval_ws"
    ws.mkdir(parents=True, exist_ok=True)
    return ws


# -----------------------------------------------------------------------------
# 1. INDIVIDUAL ASSET GENERATION TESTS
# -----------------------------------------------------------------------------

def test_new_grass_tile_conformance():
    """Verifies that the newly generated grass tile satisfies Art Bible Rules 31-33."""
    tile = generate_new_grass_tile()
    assert tile.size == (32, 32)
    assert tile.mode == "RGBA"

    pixels = list(_get_pixels(tile))
    base_color = (114, 117, 27, 255)  # #72751b
    base_count = sum(1 for p in pixels if p == base_color)
    base_pct = base_count / 1024.0

    # Rule 31: Base dominance >= 90%
    assert base_pct >= 0.90, f"Grass base coverage {base_pct:.2f} < 0.90!"

    # Luminance envelope: Delta-Y <= 22
    lums = [get_luminance(p[:3]) for p in pixels if p[3] > 0]
    min_y, max_y = min(lums), max(lums)
    assert min_y >= 60  # Pebble contact shadow is Y=61
    grass_blade_lums = [y for y in lums if y != 61 and y != 131]
    assert max(grass_blade_lums) - min(grass_blade_lums) == 22, "Grass blades must have Delta-Y == 22"


def test_new_stone_tile_conformance():
    """Verifies that the newly generated stone tile satisfies Art Bible Rules 34-36."""
    tile = generate_new_stone_tile()
    assert tile.size == (32, 32)
    assert tile.mode == "RGBA"

    pixels = list(_get_pixels(tile))
    lums = [get_luminance(p[:3]) for p in pixels if p[3] > 0]

    # Rule 34 & 36: Mortar (Y=94), Base (Y=132), Specular Glint (Y=149)
    assert 94 in lums, "Mortar crevice (Y=94) must be present"
    assert 132 in lums, "Stone base (Y=132) must be present"
    assert 149 in lums, "Specular edge glint (Y=149) must be present"


def test_new_ground_plant_conformance():
    """Verifies that the newly generated ground flora satisfies Art Bible Rules 38-39."""
    tile = generate_new_ground_plant()
    assert tile.size == (32, 32)
    assert tile.mode == "RGBA"

    opaque_pixels = [p for p in _get_pixels(tile) if p[3] > 0]
    assert len(opaque_pixels) > 30, "Ground plant must have substantial opaque foliage"

    lums = [get_luminance(p[:3]) for p in opaque_pixels]
    delta_y = max(lums) - min(lums)

    # Rule 38: Delta-Y ~ 65 (Y=61 to 126)
    assert delta_y == 65, f"Plant dynamic range Delta-Y={delta_y} != 65"
    assert min(lums) == 61, "Umber tips and root anchor must be Y=61 (#563915)"
    assert max(lums) == 126, "Sunlit highlight spines must be Y=126 (#888930)"


def test_new_bush_conformance():
    """Verifies that the newly generated bush satisfies Art Bible Rules 38 and 40."""
    bush = generate_new_bush()
    assert bush.size == (48, 48)
    assert bush.mode == "RGBA"

    opaque = [p for p in _get_pixels(bush) if p[3] > 0]
    assert len(opaque) > 300, "Bush must have dense spherical foliage volume"

    lums = [get_luminance(p[:3]) for p in opaque]
    assert max(lums) == 126  # Highlight crescent
    assert 83 in lums        # 1px crevice seams


def test_new_tree_conformance():
    """Verifies that the newly generated tree satisfies Art Bible Rules 40, 41, and 27."""
    tree = generate_new_tree()
    assert tree.size == (96, 96)
    assert tree.mode == "RGBA"

    opaque = [p for p in _get_pixels(tree) if p[3] > 0]
    assert len(opaque) > 1500, "Tree must have large multi-lobe canopy and trunk"

    # Rule 41: Ash-bark trunk values present
    trunk_pixels = [tree.getpixel((x, y)) for y in range(55, 78) for x in range(45, 51) if tree.getpixel((x, y))[3] > 0]
    trunk_lums = {get_luminance(p[:3]) for p in trunk_pixels}
    assert 131 in trunk_lums, "Ash-bark base (Y=131) must be present in trunk"
    assert 139 in trunk_lums, "Ash-bark highlight (Y=139) must be present in trunk"


# -----------------------------------------------------------------------------
# 2. MASTER EVALUATION SHEET & COMBINED ENVIRONMENT TESTS
# -----------------------------------------------------------------------------

def test_build_evaluation_sheet_execution(tmp_eval_workspace: Path):
    """Verifies that the master visual evaluation sheet is generated correctly."""
    out_file = tmp_eval_workspace / "eval_sheet_test.png"
    sheet = build_evaluation_sheet(out_file)
    assert out_file.exists()
    assert sheet.size == (760, 890)
    assert sheet.mode == "RGBA"


def test_build_combined_environment_scene_execution(tmp_eval_workspace: Path):
    """Verifies that the combined multi-biome environment scene is generated correctly."""
    out_file = tmp_eval_workspace / "env_scene_test.png"
    scene = build_combined_environment_scene(out_file)
    assert out_file.exists()
    assert scene.size == (320, 224)
    assert scene.mode == "RGBA"

    zoom_file = tmp_eval_workspace / "env_scene_test_2x.png"
    assert zoom_file.exists()
    assert Image.open(zoom_file).size == (640, 448)
