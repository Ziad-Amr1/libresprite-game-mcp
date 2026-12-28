"""
Deterministic pixel-art tileset generator for 2D platformers and top-down RPGs.
"""
from __future__ import annotations

import random
import zlib
from typing import Dict, Tuple
from PIL import Image

from libresprite_game_mcp.core.palettes import hex_to_rgba
from libresprite_game_mcp.core.pixel_art_ops import PixelCanvas


class TilesetTheme:
    """Color theme for a tileset."""

    def __init__(
        self,
        name: str,
        surface_primary: str,
        surface_highlight: str,
        surface_shadow: str,
        base_primary: str,
        base_shadow: str,
        outline: str,
    ):
        self.name = name
        self.surface_primary = hex_to_rgba(surface_primary)
        self.surface_highlight = hex_to_rgba(surface_highlight)
        self.surface_shadow = hex_to_rgba(surface_shadow)
        self.base_primary = hex_to_rgba(base_primary)
        self.base_shadow = hex_to_rgba(base_shadow)
        self.outline = hex_to_rgba(outline)


DEFAULT_THEMES = {
    "grass_dirt": TilesetTheme(
        "grass_dirt", "#6daa2c", "#dad45e", "#346524", "#854c30", "#442434", "#140c1c"
    ),
    "stone_dungeon": TilesetTheme(
        "stone_dungeon", "#8595a1", "#deeed6", "#4e4a4e", "#4e4a4e", "#30346d", "#140c1c"
    ),
    "wood_planks": TilesetTheme(
        "wood_planks", "#d27d2c", "#d2aa99", "#854c30", "#854c30", "#442434", "#140c1c"
    ),
}


def draw_autotile_cell(
    tile_size: int,
    theme: TilesetTheme,
    tile_type: str,
    seed: int = 0,
) -> Image.Image:
    """Draw one cell with deterministic per-cell texture variation."""
    cell_seed = (int(seed) ^ zlib.crc32(tile_type.encode("utf-8"))) & 0xFFFFFFFF
    rng = random.Random(cell_seed)
    canvas = PixelCanvas(tile_size, tile_size)

    is_top = "top" in tile_type or tile_type == "island"
    is_bottom = "bottom" in tile_type or tile_type == "island"
    is_left = "left" in tile_type or tile_type == "island"
    is_right = "right" in tile_type or tile_type == "island"
    is_center = tile_type == "center"

    canvas.draw_rect(0, 0, tile_size, tile_size, fill=theme.base_primary)

    for y in range(tile_size):
        for x in range(tile_size):
            if rng.random() < 0.15:
                canvas.put_pixel(x, y, theme.base_shadow)

    # Surface is present for perimeter tiles. Center remains the underlying fill.
    if is_top:
        fringe_height = max(3, tile_size // 4)
        for y in range(fringe_height):
            for x in range(tile_size):
                canvas.put_pixel(x, y, theme.surface_primary)
        for x in range(tile_size):
            canvas.put_pixel(x, 0, theme.surface_highlight)
        for x in range(tile_size):
            blade_len = rng.randint(0, 2)
            for dy in range(blade_len):
                if fringe_height + dy < tile_size:
                    canvas.put_pixel(x, fringe_height + dy, theme.surface_shadow)

    if is_top:
        canvas.draw_line(0, 0, tile_size - 1, 0, theme.outline)
    if is_bottom:
        canvas.draw_line(0, tile_size - 1, tile_size - 1, tile_size - 1, theme.outline)
    if is_left:
        canvas.draw_line(0, 0, 0, tile_size - 1, theme.outline)
    if is_right:
        canvas.draw_line(tile_size - 1, 0, tile_size - 1, tile_size - 1, theme.outline)

    if is_center:
        mid = tile_size // 2
        canvas.draw_line(2, mid, tile_size - 3, mid, theme.base_shadow)

    return canvas.image


def build_autotile_4x3_sheet(
    tile_size: int = 16,
    theme_name: str = "grass_dirt",
    seed: int = 0,
) -> Tuple[Image.Image, Dict]:
    """Construct a 4x3 sheet containing a 3x3 perimeter and island column."""
    if not isinstance(tile_size, int) or tile_size < 8 or tile_size > 128:
        raise ValueError("tile_size must be an integer between 8 and 128.")
    if theme_name not in DEFAULT_THEMES:
        raise ValueError(
            f"Unknown tileset theme '{theme_name}'. Available: {', '.join(DEFAULT_THEMES)}"
        )
    if not isinstance(seed, int) or seed < 0 or seed > 2**32 - 1:
        raise ValueError("seed must be an integer between 0 and 4294967295.")

    theme = DEFAULT_THEMES[theme_name]
    grid = [
        ["top-left", "top", "top-right", "island"],
        ["left", "center", "right", "island"],
        ["bottom-left", "bottom", "bottom-right", "island"],
    ]
    composite = Image.new("RGBA", (tile_size * 4, tile_size * 3), (0, 0, 0, 0))
    metadata = {
        "layout": "4x3",
        "tile_size": tile_size,
        "tile_count": 12,
        "columns": 4,
        "rows": 3,
        "theme": theme_name,
        "seed": seed,
        "tiles": [],
    }

    for row_index, row in enumerate(grid):
        for col_index, tile_type in enumerate(row):
            tile_image = draw_autotile_cell(tile_size, theme, tile_type, seed)
            x = col_index * tile_size
            y = row_index * tile_size
            composite.paste(tile_image, (x, y))
            metadata["tiles"].append({
                "type": tile_type,
                "x": x,
                "y": y,
                "col": col_index,
                "row": row_index,
                "solid": True,
            })

    return composite, metadata


def build_autotile_3x3_sheet(
    tile_size: int = 16,
    theme_name: str = "grass_dirt",
    seed: int = 0,
) -> Tuple[Image.Image, Dict]:
    """Backward-compatible alias for the 4x3 sheet (3x3 perimeter + island column)."""
    return build_autotile_4x3_sheet(tile_size, theme_name, seed)
