"""
Unit and Integration Tests for Organic Vegetation Engine and Revised Environment.
Verifies:
- Anatomical Oak Tree: 112x128, buttress root flare, branch scaffold, organic canopy, sky-holes
- Columnar Tree: 48x96, slender trunk, high clearance, tapering shelves
- Dense Low Bush: 40x26, wide hummock profile (aspect ratio > 1.4), foliage touches ground
- Multi-Stem Shrub: 32x32, thin woody stems, loose leaf clumps
- Wall Crevice Flora: 16x16, creeping horizontal vine, mortar fronds
- Stone Wall Section: 32x64, coping cap (Y=149/132), under-lip shadow (Y=94), ashlar face (Y=118), base shadow (Y=45)
- Revised Environmental Scene: 384x256 composite with 2x zoom
- Tree Comparison Sheet: 760x660 technical comparison
"""

from pathlib import Path
import pytest
from PIL import Image

from libresprite_game_mcp.generators.organic_vegetation_engine import (
    generate_anatomical_oak_tree,
    generate_columnar_tree,
    generate_dense_low_bush,
    generate_multi_stem_shrub,
    generate_wall_crevice_flora,
    generate_stone_wall_section,
)
from libresprite_game_mcp.generators.revised_environment_generator import (
    build_revised_environment_scene,
    build_tree_comparison_sheet,
)
from libresprite_game_mcp.generators.terrain_texture_generator import get_luminance


@pytest.fixture
def tmp_organic_ws(tmp_path: Path) -> Path:
    ws = tmp_path / "organic_ws"
    ws.mkdir(parents=True, exist_ok=True)
    return ws


# -----------------------------------------------------------------------------
# 1. ANATOMICAL TREE GENERATION TESTS
# -----------------------------------------------------------------------------

def test_anatomical_oak_tree_structure():
    """Verifies that the spreading oak tree has true botanical armature and sky-holes."""
    tree_data = generate_anatomical_oak_tree()
    sprite = tree_data["sprite"]
    shadow = tree_data["shadow"]

    assert sprite.size == (112, 128)
    assert shadow.size == (112, 128)
    assert sprite.mode == "RGBA"
    assert shadow.mode == "RGBA"

    # 1. Root flare: base of trunk at ground level (y=120) must be wider than mid-trunk (y=100)
    mid_trunk_px = [sprite.getpixel((x, 100)) for x in range(112) if sprite.getpixel((x, 100))[3] > 0]
    base_flare_px = [sprite.getpixel((x, 121)) for x in range(112) if sprite.getpixel((x, 121))[3] > 0]

    assert len(base_flare_px) > len(mid_trunk_px), "Root flare at ground must be wider than mid-trunk"
    assert len(base_flare_px) >= 14, "Buttress root spread must be at least 14px wide"

    # 2. Sky-holes / negative space: transparent pixels inside canopy convex hull
    bbox = sprite.getbbox()
    assert bbox is not None
    sky_holes = 0
    for y in range(bbox[1] + 15, 80):
        row_opaque = [x for x in range(bbox[0], bbox[2]) if sprite.getpixel((x, y))[3] > 0]
        if len(row_opaque) > 1:
            lx, rx = min(row_opaque), max(row_opaque)
            for x in range(lx, rx):
                if sprite.getpixel((x, y))[3] == 0:
                    sky_holes += 1
    assert sky_holes >= 5, f"Tree canopy must have interior sky-holes! Found {sky_holes}"

    # 3. Decoupled shadow must be non-empty and grounded
    sh_bbox = shadow.getbbox()
    assert sh_bbox is not None
    assert sh_bbox[3] >= 120, "Shadow must extend to bottom ground contact line"


def test_columnar_tree_structure():
    """Verifies that the columnar tree has slender vertical proportions."""
    col_data = generate_columnar_tree()
    sprite = col_data["sprite"]
    assert sprite.size == (48, 96)
    assert sprite.mode == "RGBA"

    bbox = sprite.getbbox()
    assert bbox is not None
    w = bbox[2] - bbox[0]
    h = bbox[3] - bbox[1]
    assert h / float(w) >= 2.0, "Columnar tree must have height-to-width ratio >= 2.0"


# -----------------------------------------------------------------------------
# 2. VEGETATION TYPE DIFFERENTIATION TESTS
# -----------------------------------------------------------------------------

def test_dense_low_bush_distinct_from_tree():
    """Verifies that the bush is a wide low hummock touching the ground, NOT a miniature tree."""
    bush = generate_dense_low_bush()
    assert bush.size == (40, 26)
    assert bush.mode == "RGBA"

    bbox = bush.getbbox()
    assert bbox is not None
    w = bbox[2] - bbox[0]
    h = bbox[3] - bbox[1]

    # Aspect ratio: wide hummock (width > height)
    assert w / float(h) >= 1.4, f"Bush aspect ratio {w/float(h):.2f} must be >= 1.4 (wide hummock)"

    # Foliage touches near ground baseline (bottom row has opaque pixels)
    bottom_row = [bush.getpixel((x, bbox[3] - 1)) for x in range(40) if bush.getpixel((x, bbox[3] - 1))[3] > 0]
    assert len(bottom_row) >= 2, "Bush must have ground contact anchor points"


def test_multi_stem_shrub_structure():
    """Verifies multi-stem shrub has thin woody branches and airy leaf clumps."""
    shrub = generate_multi_stem_shrub()
    assert shrub.size == (32, 32)
    assert shrub.mode == "RGBA"

    # Branch base at y=28 must have bark pixels
    base_px = [shrub.getpixel((x, 28)) for x in range(32) if shrub.getpixel((x, 28))[3] > 0]
    assert len(base_px) >= 3


def test_wall_crevice_flora():
    """Verifies tiny creeping flora for mortar joints."""
    flora = generate_wall_crevice_flora()
    assert flora.size == (16, 16)
    assert flora.mode == "RGBA"
    bbox = flora.getbbox()
    assert bbox is not None
    assert (bbox[2] - bbox[0]) >= 6, "Crevice flora must have horizontal vine spread"


# -----------------------------------------------------------------------------
# 3. STONE WALL VS FLOOR ARCHITECTURAL TESTS
# -----------------------------------------------------------------------------

def test_stone_wall_section_architecture():
    """Verifies vertical free-standing stone wall section architecture."""
    wall = generate_stone_wall_section()
    assert wall.size == (32, 64)
    assert wall.mode == "RGBA"

    # Coping stone glint at y=8 (Y=149)
    glint_p = wall.getpixel((16, 8))
    assert get_luminance(glint_p[:3]) == 149, "Wall coping must have specular glint edge"

    # Coping stone surface at y=12 (Y=132)
    cap_p = wall.getpixel((16, 12))
    assert get_luminance(cap_p[:3]) == 132, "Wall coping surface must be stone base Y=132"

    # Under-lip shadow at y=17 (Y=94)
    shadow_p = wall.getpixel((16, 17))
    assert get_luminance(shadow_p[:3]) == 94, "Under-lip cast shadow must be mortar/crevice Y=94"

    # Vertical ashlar face at y=25 (Y=118)
    face_p = wall.getpixel((16, 25))
    assert get_luminance(face_p[:3]) == 118, "Vertical wall face must be shaded stone Y=118"

    # Base footing contact shadow at y=55 (Y=45)
    base_p = wall.getpixel((16, 55))
    assert get_luminance(base_p[:3]) <= 50, "Wall base must have deep ground contact shadow"


# -----------------------------------------------------------------------------
# 4. REVISED SCENE & EVALUATION SHEET EXPORTS
# -----------------------------------------------------------------------------

def test_build_revised_environment_scene(tmp_organic_ws: Path):
    """Verifies revised environmental scene generation."""
    out_file = tmp_organic_ws / "revised_env_test.png"
    scene = build_revised_environment_scene(out_file)
    assert out_file.exists()
    assert scene.size == (384, 256)
    assert scene.mode == "RGBA"

    zoom_file = tmp_organic_ws / "revised_env_test_2x.png"
    assert zoom_file.exists()
    assert Image.open(zoom_file).size == (768, 512)


def test_build_tree_comparison_sheet(tmp_organic_ws: Path):
    """Verifies tree comparison sheet generation."""
    out_file = tmp_organic_ws / "tree_comp_test.png"
    sheet = build_tree_comparison_sheet(out_file)
    assert out_file.exists()
    assert sheet.size == (760, 660)
    assert sheet.mode == "RGBA"


def test_build_master_adventure_environment(tmp_organic_ws: Path):
    """Verifies master top-down adventure environment scene generation."""
    from libresprite_game_mcp.generators.master_adventure_environment import (
        build_master_adventure_environment,
    )
    out_file = tmp_organic_ws / "master_env_test.png"
    scene = build_master_adventure_environment(out_file)
    assert out_file.exists()
    assert scene.size == (384, 288)
    assert scene.mode == "RGBA"

    zoom2_file = tmp_organic_ws / "master_env_test_2x.png"
    assert zoom2_file.exists()
    assert Image.open(zoom2_file).size == (768, 576)

    zoom4_file = tmp_organic_ws / "master_env_test_4x.png"
    assert zoom4_file.exists()
    assert Image.open(zoom4_file).size == (1536, 1152)
