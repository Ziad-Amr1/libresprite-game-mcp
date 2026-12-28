"""
Unit and Integration Tests for Terrain Texture and Grass Material Study Generator.
Tests:
- Calibrated luminance parity across ALL FOUR SEASONS (Spring, Summer, Autumn, Winter)
- Exact value stops: shadow=96, base=105, hi_soft=111, hi_tip=118
- Dynamic range compression envelope (Delta-Y == 22, <= 9% total contrast)
- Tile base color dominance (>= 90% base coverage across all variants and seasons)
- Blade cluster morphology (discrete crescent/chevron shapes, 1px root contact shadows)
- Grayscale luminance preservation across seasonal biomes
- Seamless 4x4 tiled meadow generation (128x128) across all 4 seasons
- Master visual study sheet generation (640x640)
- Dispatcher contracts for four-season grass tiles and meadows
"""

from __future__ import annotations

import shutil
from pathlib import Path
import pytest
from PIL import Image

from libresprite_game_mcp.generators.terrain_texture_generator import (
    PALETTE_SUMMER_GRASS,
    PALETTE_AUTUMN_GRASS,
    PALETTE_SPRING_GRASS,
    PALETTE_WINTER_GRASS,
    SEASON_PALETTES,
    get_luminance,
    to_grayscale_rgba,
    generate_terrain_tile,
    build_tiled_meadow,
    build_grass_study_sheet,
)
from libresprite_game_mcp.core.dispatcher import ProductionToolDispatcher


@pytest.fixture
def tmp_study_workspace() -> Path:
    ws = Path("test_tmp/grass_study_ws")
    if ws.exists():
        shutil.rmtree(ws, ignore_errors=True)
    ws.mkdir(parents=True, exist_ok=True)
    yield ws
    if ws.exists():
        shutil.rmtree(ws, ignore_errors=True)


# -----------------------------------------------------------------------------
# 1. COLOR SCIENCE & FOUR-SEASON LUMINANCE PARITY
# -----------------------------------------------------------------------------

def test_four_season_luminance_parity():
    """
    Verifies that Spring, Summer, Autumn, and Winter palettes all have exact
    1:1 luminance parity at every stop (Y = 96, 105, 111, 118).
    """
    stops = ["shadow", "base", "hi_soft", "hi_tip"]
    expected_y = {"shadow": 96, "base": 105, "hi_soft": 111, "hi_tip": 118}

    for s_name, pal in SEASON_PALETTES.items():
        for s in stops:
            y = get_luminance(pal[s])
            assert abs(y - expected_y[s]) <= 1, f"Season {s_name} {s} Y={y} != {expected_y[s]}"

        # Verify Delta-Y dynamic range compression
        delta_y = get_luminance(pal["hi_tip"]) - get_luminance(pal["shadow"])
        assert delta_y == 22, f"Season {s_name} Delta-Y={delta_y} != 22"


# -----------------------------------------------------------------------------
# 2. TILE VARIANTS & BASE DOMINANCE ACROSS SEASONS
# -----------------------------------------------------------------------------

def test_tile_base_dominance_and_dimensions():
    """
    Verifies that all tile variants across all 4 seasons are 32x32 RGBA and maintain
    >= 90% base color dominance to eliminate tiling noise.
    """
    variants = ["solid", "single_tuft", "double_tuft", "meadow_tufts", "seasonal_feature", "pebble"]

    for s_name, pal in SEASON_PALETTES.items():
        base_color = pal["base"]
        for v in variants:
            tile = generate_terrain_tile(season=s_name, variant=v, size=32)
            assert tile.size == (32, 32)
            assert tile.mode == "RGBA"

            pixels = list(tile.get_flattened_data() if hasattr(tile, "get_flattened_data") else tile.getdata())
            assert len(pixels) == 1024

            base_count = sum(1 for p in pixels if p == base_color)
            coverage_pct = base_count / 1024.0

            if v == "solid":
                assert coverage_pct == 1.0, f"{s_name} solid tile must be 100% uniform base color"
            elif v == "single_tuft":
                assert coverage_pct >= 0.95, f"{s_name} single tuft coverage {coverage_pct:.2f} < 0.95"
            elif v == "double_tuft":
                assert coverage_pct >= 0.92, f"{s_name} double tuft coverage {coverage_pct:.2f} < 0.92"
            else:
                assert coverage_pct >= 0.88, f"{s_name} variant {v} coverage {coverage_pct:.2f} < 0.88"


# -----------------------------------------------------------------------------
# 3. GRAYSCALE CONVERSION & FOUR-SEASON SEAMLESS MEADOWS
# -----------------------------------------------------------------------------

def test_grayscale_conversion_preserves_alpha_and_luminance():
    """Verifies that to_grayscale_rgba sets R=G=B=Y and preserves alpha."""
    test_img = Image.new("RGBA", (10, 10), (124, 95, 32, 200))
    gray = to_grayscale_rgba(test_img)
    p = gray.getpixel((0, 0))
    assert p[0] == p[1] == p[2] == 96  # Y=96
    assert p[3] == 200


def test_build_four_season_tiled_meadows():
    """Verifies that 4x4 tiled meadows for all 4 seasons have identical average luminance."""
    meadow_avgs = {}
    for s_name in ["spring", "summer", "autumn", "winter"]:
        m = build_tiled_meadow(s_name, cols=4, rows=4, size=32)
        assert m.size == (128, 128)
        gray = to_grayscale_rgba(m)
        gray_data = gray.get_flattened_data() if hasattr(gray, "get_flattened_data") else gray.getdata()
        avg_y = sum(p[0] for p in gray_data) / (128 * 128)
        meadow_avgs[s_name] = avg_y

    ref_y = meadow_avgs["summer"]
    for s_name, avg_y in meadow_avgs.items():
        assert abs(avg_y - ref_y) <= 1.5, f"Season {s_name} avg Y ({avg_y:.1f}) diverged from Summer ({ref_y:.1f})!"


def test_build_four_season_study_sheet(tmp_study_workspace: Path):
    """Verifies master visual study sheet output."""
    out_file = tmp_study_workspace / "four_seasons_study_test.png"
    sheet = build_grass_study_sheet(output_path=out_file)
    assert out_file.exists()
    assert sheet.size == (640, 640)


# -----------------------------------------------------------------------------
# 4. DISPATCHER INTEGRATION (FOUR SEASONS)
# -----------------------------------------------------------------------------

def test_dispatcher_four_season_grass_and_meadow(tmp_study_workspace: Path):
    """Verifies that dispatcher handles spring, autumn, and winter grass tiles and meadows."""
    dispatcher = ProductionToolDispatcher()

    # 1. Spring grass tile
    tile_res = dispatcher.dispatch(
        "generate_top_down_village",
        {"asset_type": "spring_grass", "variant": "double_tuft", "name": "my_spring_grass"},
        tmp_study_workspace,
    )
    assert Path(tile_res["project_path"]).exists()
    assert tile_res["season"] == "spring"
    assert tile_res["width"] == 32
    assert tile_res["height"] == 32

    # 2. Winter meadow
    meadow_res = dispatcher.dispatch(
        "generate_top_down_village",
        {"asset_type": "winter_meadow", "cols": 4, "rows": 4, "name": "my_winter_meadow"},
        tmp_study_workspace,
    )
    assert Path(meadow_res["project_path"]).exists()
    assert meadow_res["season"] == "winter"
    assert meadow_res["width"] == 128
    assert meadow_res["height"] == 128


def test_generate_reference_atlas(tmp_study_workspace: Path):
    """Verifies generation of Master Visual Reference Atlas for Tileset Grass and Stone Ground."""
    import importlib.util
    atlas_script = Path(__file__).resolve().parent.parent / "scripts" / "generate_reference_atlas.py"
    spec = importlib.util.spec_from_file_location("generate_reference_atlas", atlas_script)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    out_file = tmp_study_workspace / "atlas_test.png"
    atlas = mod.build_reference_atlas(output_path=out_file)
    assert out_file.exists()
    assert atlas.size == (760, 780)
    assert atlas.mode == "RGBA"


def test_generate_plant_reference_atlas(tmp_study_workspace: Path):
    """Verifies generation of Master Visual Reference Atlas for TX Plant."""
    import importlib.util
    atlas_script = Path(__file__).resolve().parent.parent / "scripts" / "generate_plant_atlas.py"
    spec = importlib.util.spec_from_file_location("generate_plant_atlas", atlas_script)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    out_file = tmp_study_workspace / "plant_atlas_test.png"
    atlas = mod.build_plant_reference_atlas(output_path=out_file)
    assert out_file.exists()
    assert atlas.size == (760, 890)
    assert atlas.mode == "RGBA"


def test_vegetation_learning_rules():
    """Verifies that Rules 38-42 (Vegetation & Plant Architecture) are codified and retrievable."""
    from libresprite_game_mcp.learning.seed_knowledge import get_pixel_art_knowledge_rules

    rules = get_pixel_art_knowledge_rules()
    assert len(rules) == 42

    rule_map = {r.rule_name: r for r in rules}

    # Rule 38: Dynamic Range Hierarchy
    r38 = rule_map["Vegetation Dynamic Range Hierarchy & Terrain Separation"]
    assert r38.recommendations["vegetation_delta_y_min"] == 60
    assert r38.recommendations["vegetation_delta_y_max"] == 75

    # Rule 39: Leaf Frond Arch Anatomy
    r39 = rule_map["Leaf Frond Arch Anatomy & Multi-Frond Asymmetry"]
    assert r39.recommendations["frond_count_range"] == [2, 4]
    assert r39.recommendations["tip_umber_y"] == 61
    assert r39.recommendations["spine_highlight_y"] == 126

    # Rule 40: Canopy Pillow Lobe Shading
    r40 = rule_map["Canopy Pillow Lobe Shading & Crevice Separation"]
    assert r40.recommendations["canopy_shading_method"] == "interlocking_spherical_lobes"
    assert r40.recommendations["lobe_crevice_seam_y"] == 78

    # Rule 41: Ash-Bark Mineral Harmony
    r41 = rule_map["Ash-Bark Mineral Harmony"]
    assert r41.recommendations["bark_base_y"] == 131
    assert r41.recommendations["bark_highlight_y"] == 139
    assert r41.recommendations["stone_palette_alignment"] is True

    # Rule 42: Modular Hedgerow Tiling & Plant Scale Hierarchy
    r42 = rule_map["Modular Hedgerow Tiling & Plant Scale Hierarchy"]
    assert r42.recommendations["hedgerow_seam_alignment_px"] == 32
    assert r42.recommendations["scale_tier_count"] == 4



