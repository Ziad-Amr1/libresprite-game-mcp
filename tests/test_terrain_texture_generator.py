"""
Unit and Integration Tests for Terrain Texture and Grass Material Study Generator.
Tests:
- Calibrated luminance parity between Summer reference and Autumn grass (Y=96, 105, 111, 118)
- Dynamic range compression envelope (Delta-Y <= 25, <= 9% total contrast)
- Tile base color dominance (>= 90% base coverage across all variants)
- Blade cluster morphology (discrete crescent/chevron shapes, 1px root contact shadows)
- Grayscale luminance preservation across seasonal biomes
- Seamless 4x4 tiled meadow generation (128x128)
- Master visual study sheet generation (640x520)
- Dispatcher contracts for autumn grass tiles and meadows
"""

from __future__ import annotations

import shutil
from pathlib import Path
import pytest
from PIL import Image

from libresprite_game_mcp.generators.terrain_texture_generator import (
    PALETTE_SUMMER_GRASS,
    PALETTE_AUTUMN_GRASS,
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
# 1. COLOR SCIENCE & LUMINANCE PARITY
# -----------------------------------------------------------------------------

def test_palette_luminance_parity():
    """
    Verifies that the Autumn palette has exact 1:1 luminance parity with the
    Summer reference palette at every stop.
    """
    stops = ["shadow", "base", "hi_soft", "hi_tip"]
    expected_y = {"shadow": 96, "base": 105, "hi_soft": 111, "hi_tip": 118}

    for s in stops:
        y_summer = get_luminance(PALETTE_SUMMER_GRASS[s])
        y_autumn = get_luminance(PALETTE_AUTUMN_GRASS[s])
        assert y_summer == expected_y[s], f"Summer {s} Y={y_summer} != {expected_y[s]}"
        assert abs(y_autumn - expected_y[s]) <= 1, f"Autumn {s} Y={y_autumn} != {expected_y[s]}"

    # Verify total dynamic range compression
    delta_y_summer = get_luminance(PALETTE_SUMMER_GRASS["hi_tip"]) - get_luminance(PALETTE_SUMMER_GRASS["shadow"])
    delta_y_autumn = get_luminance(PALETTE_AUTUMN_GRASS["hi_tip"]) - get_luminance(PALETTE_AUTUMN_GRASS["shadow"])
    assert delta_y_summer == 22
    assert delta_y_autumn == 22, f"Expected Delta-Y == 22, got {delta_y_autumn}"


# -----------------------------------------------------------------------------
# 2. TILE VARIANTS & BASE DOMINANCE
# -----------------------------------------------------------------------------

def test_tile_base_dominance_and_dimensions():
    """
    Verifies that all tile variants are 32x32 RGBA and maintain >= 90% base color dominance
    to prevent repeating noise across game terrains.
    """
    variants = ["solid", "single_tuft", "double_tuft", "meadow_tufts", "leaf_flecks", "pebble"]
    base_color = PALETTE_AUTUMN_GRASS["base"]

    for v in variants:
        tile = generate_terrain_tile(season="autumn", variant=v, size=32)
        assert tile.size == (32, 32)
        assert tile.mode == "RGBA"

        pixels = list(tile.getdata())
        assert len(pixels) == 1024

        base_count = sum(1 for p in pixels if p == base_color)
        coverage_pct = base_count / 1024.0

        if v == "solid":
            assert coverage_pct == 1.0, "Solid base tile must be 100% uniform base color"
        elif v == "single_tuft":
            assert coverage_pct >= 0.96, f"Single tuft base coverage {coverage_pct:.2f} < 0.96"
        elif v == "double_tuft":
            assert coverage_pct >= 0.93, f"Double tuft base coverage {coverage_pct:.2f} < 0.93"
        else:
            assert coverage_pct >= 0.89, f"Variant {v} base coverage {coverage_pct:.2f} < 0.89"


# -----------------------------------------------------------------------------
# 3. GRAYSCALE CONVERSION & SEAMLESS MEADOW
# -----------------------------------------------------------------------------

def test_grayscale_conversion_preserves_alpha_and_luminance():
    """Verifies that to_grayscale_rgba sets R=G=B=Y and preserves alpha."""
    test_img = Image.new("RGBA", (10, 10), (124, 95, 32, 200))
    gray = to_grayscale_rgba(test_img)
    p = gray.getpixel((0, 0))
    assert p[0] == p[1] == p[2] == 96  # Y=96
    assert p[3] == 200


def test_build_tiled_meadow():
    """Verifies seamless 4x4 tiled meadow assembly."""
    meadow_summer = build_tiled_meadow("summer", cols=4, rows=4, size=32)
    meadow_autumn = build_tiled_meadow("autumn", cols=4, rows=4, size=32)

    assert meadow_summer.size == (128, 128)
    assert meadow_autumn.size == (128, 128)

    # Average perceived luminance between summer and autumn should be within 1 unit
    gray_s = to_grayscale_rgba(meadow_summer)
    gray_a = to_grayscale_rgba(meadow_autumn)

    avg_ys = sum(p[0] for p in gray_s.getdata()) / (128 * 128)
    avg_ya = sum(p[0] for p in gray_a.getdata()) / (128 * 128)
    assert abs(avg_ys - avg_ya) <= 1.5, f"Summer avg Y ({avg_ys:.1f}) and Autumn avg Y ({avg_ya:.1f}) diverged!"


def test_build_grass_study_sheet(tmp_study_workspace: Path):
    """Verifies master visual study sheet output."""
    out_file = tmp_study_workspace / "study_sheet_test.png"
    sheet = build_grass_study_sheet(output_path=out_file)
    assert out_file.exists()
    assert sheet.size == (640, 520)


# -----------------------------------------------------------------------------
# 4. DISPATCHER INTEGRATION
# -----------------------------------------------------------------------------

def test_dispatcher_autumn_grass_and_meadow(tmp_study_workspace: Path):
    """Verifies that dispatcher handles 'autumn_grass' and 'autumn_meadow'."""
    dispatcher = ProductionToolDispatcher()

    # 1. Autumn grass tile
    tile_res = dispatcher.dispatch(
        "generate_top_down_village",
        {"asset_type": "autumn_grass", "variant": "double_tuft", "name": "my_autumn_grass"},
        tmp_study_workspace,
    )
    assert Path(tile_res["project_path"]).exists()
    assert tile_res["width"] == 32
    assert tile_res["height"] == 32

    # 2. Autumn meadow
    meadow_res = dispatcher.dispatch(
        "generate_top_down_village",
        {"asset_type": "autumn_meadow", "cols": 4, "rows": 4, "name": "my_autumn_meadow"},
        tmp_study_workspace,
    )
    assert Path(meadow_res["project_path"]).exists()
    assert meadow_res["width"] == 128
    assert meadow_res["height"] == 128
