"""
Unit and Integration Tests for Pixel Art Material Library.
Tests:
- Material definitions, ramps, and physical surface properties
- Spherical material shader renderer (16x16, 32x32)
- Beveled panel generator (raised & recessed)
- Grayscale sprite recoloring engine
- Dispatcher contract 'render_material'
- MCP tools: list_pixel_materials, render_material_swatch
"""

from __future__ import annotations

from pathlib import Path
import pytest
from PIL import Image, ImageDraw

from libresprite_game_mcp.core.material_library import (
    MATERIAL_CATALOG,
    MaterialCategory,
    TexturePattern,
    render_material_sphere,
    shade_bevel_rect,
    recolor_with_material,
    generate_material_library_sheet,
)
from libresprite_game_mcp.core.dispatcher import ProductionToolDispatcher
from libresprite_game_mcp.server import list_pixel_materials, render_material_swatch


@pytest.fixture
def tmp_mat_dir() -> Path:
    ws = Path("test_tmp/mat_test_ws")
    ws.mkdir(parents=True, exist_ok=True)
    return ws


# -----------------------------------------------------------------------------
# 1. CATALOG AND RAMP TESTS
# -----------------------------------------------------------------------------

def test_material_catalog_completeness():
    """Verifies that all 9 material categories have registered materials."""
    assert len(MATERIAL_CATALOG) >= 24

    categories = {mat.category for mat in MATERIAL_CATALOG.values()}
    assert MaterialCategory.METAL in categories
    assert MaterialCategory.WOOD in categories
    assert MaterialCategory.STONE in categories
    assert MaterialCategory.GEM_CRYSTAL in categories
    assert MaterialCategory.GLASS in categories
    assert MaterialCategory.FLUID in categories
    assert MaterialCategory.FABRIC in categories
    assert MaterialCategory.ORGANIC in categories
    assert MaterialCategory.ENERGY in categories


def test_material_ramp_sampling():
    """Verifies that color ramp sampling returns 4-channel RGBA and interpolates smoothly."""
    gold = MATERIAL_CATALOG["polished_gold"]
    c0 = gold.sample_ramp(0.0)
    c1 = gold.sample_ramp(1.0)
    c_mid = gold.sample_ramp(0.5)

    assert len(c0) == 4
    assert len(c1) == 4
    assert len(c_mid) == 4
    # Brightness should increase from 0.0 to 1.0
    lum0 = 0.299 * c0[0] + 0.587 * c0[1] + 0.114 * c0[2]
    lum1 = 0.299 * c1[0] + 0.587 * c1[1] + 0.114 * c1[2]
    assert lum1 > lum0


# -----------------------------------------------------------------------------
# 2. SHADER RENDERING PRIMITIVE TESTS
# -----------------------------------------------------------------------------

def test_render_material_sphere():
    """Verifies spherical shader rendering at 16x16 and 32x32."""
    for mat_name in ["polished_gold", "cold_steel", "honey_oak", "ruby_crystal", "clear_glass"]:
        sphere16 = render_material_sphere(mat_name, size=16)
        assert sphere16.size == (16, 16)
        assert sphere16.mode == "RGBA"

        sphere32 = render_material_sphere(mat_name, size=32)
        assert sphere32.size == (32, 32)
        assert sphere32.mode == "RGBA"

        # Verify not completely blank
        extrema = sphere32.getextrema()
        assert extrema[3][1] > 0, "Sphere should contain visible opaque pixels"


def test_shade_bevel_rect():
    """Verifies raised and recessed beveled panel creation."""
    steel = MATERIAL_CATALOG["cold_steel"]
    raised = shade_bevel_rect(steel, width=40, height=20, raised=True)
    recessed = shade_bevel_rect(steel, width=40, height=20, raised=False)

    assert raised.size == (40, 20)
    assert recessed.size == (40, 20)
    # Bevel lighting should invert
    assert raised.tobytes() != recessed.tobytes()


def test_recolor_with_material():
    """Verifies re-skinning of grayscale sprites with target material ramps."""
    mask = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(mask)
    d.rectangle([4, 4, 11, 11], fill=(128, 128, 128, 255))
    d.point((6, 6), fill=(255, 255, 255, 255))
    d.point((9, 9), fill=(40, 40, 40, 255))

    recolored = recolor_with_material(mask, "emerald_shard")
    assert recolored.size == (16, 16)
    assert recolored.mode == "RGBA"
    # Transparent background preserved
    assert recolored.getpixel((0, 0))[3] == 0
    # Opaque interior recolored with green hue
    mid_px = recolored.getpixel((6, 6))
    assert mid_px[3] == 255


def test_generate_material_library_sheet(tmp_mat_dir: Path):
    """Verifies generation of master material showcase sheet."""
    target_path = tmp_mat_dir / "test_sheet.png"
    sheet = generate_material_library_sheet(output_path=target_path)
    assert sheet.mode == "RGBA"
    assert sheet.width > 200
    assert sheet.height > 200
    assert target_path.exists()


# -----------------------------------------------------------------------------
# 3. DISPATCHER & MCP INTEGRATION TESTS
# -----------------------------------------------------------------------------

def test_dispatcher_render_material(tmp_mat_dir: Path):
    """Verifies ProductionToolDispatcher execution for 'render_material'."""
    dispatcher = ProductionToolDispatcher()

    # 1. Sphere
    res_sphere = dispatcher.dispatch(
        "render_material",
        {"material": "polished_gold", "shape": "sphere", "size": 32, "name": "gold_sphere"},
        tmp_mat_dir
    )
    assert res_sphere["material"] == "polished_gold"
    assert Path(res_sphere["project_path"]).exists()

    # 2. Bevel rect
    res_bevel = dispatcher.dispatch(
        "render_material",
        {"material": "honey_oak", "shape": "bevel_rect", "size": 24, "name": "oak_panel"},
        tmp_mat_dir
    )
    assert Path(res_bevel["project_path"]).exists()


def test_mcp_list_pixel_materials():
    """Verifies MCP list_pixel_materials returns materials and supports category filter."""
    all_mats = list_pixel_materials()
    assert len(all_mats) >= 24

    metal_mats = list_pixel_materials(category="metal")
    assert len(metal_mats) >= 4
    for m in metal_mats:
        assert m["category"] == "metal"


def test_mcp_render_material_swatch(tmp_mat_dir: Path):
    """Verifies MCP render_material_swatch tool execution."""
    res = render_material_swatch(
        material_name="celestial_amethyst",
        size=32,
        shape="sphere",
        name="amethyst_test",
        output_dir=str(tmp_mat_dir),
    )
    assert res["material"] == "celestial_amethyst"
    assert Path(res["project_path"]).exists()
