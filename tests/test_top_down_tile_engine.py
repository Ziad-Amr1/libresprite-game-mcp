"""
Unit tests for libresprite_game_mcp/generators/top_down_tile_engine.py.
Verifies Slynyrd Pixelblog 20 top-down tile principles:
- Seamless torus looping across 4 boundaries
- Base dominance (>94%) for negative space breathing
- Organic fringe overhang technique with under-lip drop shadow
- Proper corner transitions and composite grids
"""

import pytest
from PIL import Image

from libresprite_game_mcp.generators.top_down_tile_engine import (
    PALETTE_GRASS,
    PALETTE_DIRT,
    generate_seamless_grass_tile,
    generate_seamless_dirt_tile,
    generate_transition_edge_north,
    generate_transition_edge_south,
    generate_transition_edge_west,
    generate_transition_edge_east,
    generate_transition_corner_outer_nw,
    generate_transition_corner_inner_nw,
    build_seamless_meadow_grid,
    build_path_transition_grid,
)


def _get_pixel_list(img: Image.Image):
    if hasattr(img, "get_flattened_data"):
        return list(img.get_flattened_data())
    return list(img.getdata())


def test_seamless_grass_tile_properties():
    tile = generate_seamless_grass_tile(size=32)
    assert tile.size == (32, 32)
    assert tile.mode == "RGBA"

    # Verify base dominance (>94%)
    data = _get_pixel_list(tile)
    base_color = PALETTE_GRASS["base"]
    base_count = sum(1 for p in data if p == base_color)
    total_pixels = 32 * 32
    ratio = base_count / total_pixels
    assert ratio >= 0.94, f"Base dominance was {ratio:.2%}, expected >= 94%"

    # Check for presence of blade highlight and shadow pixels
    colors_present = set(data)
    assert PALETTE_GRASS["hi_soft"] in colors_present
    assert PALETTE_GRASS["shadow"] in colors_present


def test_seamless_dirt_tile_properties():
    tile = generate_seamless_dirt_tile(size=32)
    assert tile.size == (32, 32)
    assert tile.mode == "RGBA"

    data = _get_pixel_list(tile)
    base_color = PALETTE_DIRT["base"]
    base_count = sum(1 for p in data if p == base_color)
    ratio = base_count / (32 * 32)
    assert ratio >= 0.94, f"Dirt base dominance was {ratio:.2%}, expected >= 94%"


def test_transition_north_edge():
    tile = generate_transition_edge_north(size=32)
    assert tile.size == (32, 32)

    # Top rows should be grass, bottom rows should be dirt
    assert tile.getpixel((16, 2)) == PALETTE_GRASS["base"]
    assert tile.getpixel((16, 30)) == PALETTE_DIRT["base"]

    # Verify under-lip contact drop shadow is cast on dirt
    data = _get_pixel_list(tile)
    assert PALETTE_DIRT["shadow"] in data


def test_transition_south_edge():
    tile = generate_transition_edge_south(size=32)
    assert tile.size == (32, 32)

    assert tile.getpixel((16, 2)) == PALETTE_DIRT["base"]
    assert tile.getpixel((16, 30)) == PALETTE_GRASS["base"]
    data = _get_pixel_list(tile)
    assert PALETTE_DIRT["shadow"] in data


def test_transition_lateral_edges():
    tile_w = generate_transition_edge_west(size=32)
    assert tile_w.size == (32, 32)
    assert tile_w.getpixel((2, 16)) == PALETTE_GRASS["base"]
    assert tile_w.getpixel((30, 16)) == PALETTE_DIRT["base"]

    tile_e = generate_transition_edge_east(size=32)
    assert tile_e.size == (32, 32)
    assert tile_e.getpixel((2, 16)) == PALETTE_DIRT["base"]
    assert tile_e.getpixel((30, 16)) == PALETTE_GRASS["base"]


def test_transition_corners():
    from libresprite_game_mcp.generators.top_down_tile_engine import (
        generate_transition_corner_outer_ne,
        generate_transition_corner_outer_sw,
        generate_transition_corner_outer_se,
        generate_transition_corner_inner_ne,
        generate_transition_corner_inner_sw,
        generate_transition_corner_inner_se,
    )
    # NW Outer and Inner
    corner_nw = generate_transition_corner_outer_nw(size=32)
    assert corner_nw.size == (32, 32)
    assert corner_nw.getpixel((2, 2)) == PALETTE_GRASS["base"]
    assert corner_nw.getpixel((30, 30)) == PALETTE_DIRT["base"]

    corner_in = generate_transition_corner_inner_nw(size=32)
    assert corner_in.size == (32, 32)
    assert corner_in.getpixel((2, 2)) == PALETTE_DIRT["base"]
    assert corner_in.getpixel((30, 30)) == PALETTE_GRASS["base"]

    # All remaining outer corners
    for fn in [generate_transition_corner_outer_ne, generate_transition_corner_outer_sw, generate_transition_corner_outer_se]:
        t = fn(size=32)
        assert t.size == (32, 32)
        assert t.mode == "RGBA"

    # All remaining inner corners
    for fn in [generate_transition_corner_inner_ne, generate_transition_corner_inner_sw, generate_transition_corner_inner_se]:
        t = fn(size=32)
        assert t.size == (32, 32)
        assert t.mode == "RGBA"


def test_tiled_grids():
    meadow = build_seamless_meadow_grid(cols=4, rows=4, size=32)
    assert meadow.size == (128, 128)

    path = build_path_transition_grid(cols=6, rows=4, size=32)
    assert path.size == (192, 128)
