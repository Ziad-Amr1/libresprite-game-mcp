"""
Top-Down Tile Engine:
Implements the core tile-making principles from Slynyrd Pixelblog 20 (Top-Down Tiles).

Core Visual Techniques Enforced:
1. Seamless Torus Looping (All 4 Sides):
   - Base repeating textures loop mathematically across left/right (x=0 <-> x=W-1)
     and top/bottom (y=0 <-> y=H-1) via modulo wrap math.
   - Eliminates visible grid lines and boundary seams when tiled across expansive maps.
2. Grid Noise Suppression & Negative Space:
   - Base color dominance (>94% coverage) provides wide calm expanses.
   - Blade tufts and micro-pebbles are distributed with balanced spacing.
   - Diagonal corner-to-corner cluster touches are permitted; orthogonal clumping is prohibited.
3. Transition Tiles & The Fringe Overhang Technique:
   - Grass is treated as an elevated organic carpet resting upon underlying dirt/rock substrate.
   - Borders are carved into irregular, scalloped blade fringes (1-3px tufts) rather than straight lines.
   - Under-lip drop shadow: A 1-2px contact shadow is cast directly beneath the overhanging grass fringe
     onto the dirt substrate, giving the grass physical elevation and volumetric separation.
4. Complete 32x32 Transition Set:
   - North, South, West, East linear edge transitions.
   - Outer convex corners (NW, NE, SW, SE).
   - Inner concave corners (NW, NE, SW, SE).
"""

from __future__ import annotations

import random
from pathlib import Path
from typing import Dict, List, Tuple
from PIL import Image, ImageDraw

WORKSPACE_ROOT = Path(__file__).resolve().parent.parent.parent

from libresprite_game_mcp.core.palettes import hex_to_rgba

# Calibrated Grass Palette (harmonized with TX Tileset Grass)
PALETTE_GRASS: Dict[str, Tuple[int, int, int, int]] = {
    "shadow": hex_to_rgba("#656c17"),   # Y = 96  (blade root shadow)
    "base": hex_to_rgba("#72751b"),     # Y = 105 (field base, >94% coverage)
    "hi_soft": hex_to_rgba("#787b21"),  # Y = 111 (sunlit blade body)
    "hi_tip": hex_to_rgba("#7f8226"),   # Y = 118 (specular blade tip)
}

# Calibrated Loam Dirt Palette (harmonized with soil beds & path substrates)
PALETTE_DIRT: Dict[str, Tuple[int, int, int, int]] = {
    "shadow": hex_to_rgba("#452e11"),   # Y = 68  (under-lip drop shadow & crevice)
    "base": hex_to_rgba("#563915"),     # Y = 82  (field dirt base)
    "hi_soft": hex_to_rgba("#654b1a"),  # Y = 96  (dry packed earth grain)
    "hi_grain": hex_to_rgba("#7b5c2a"), # Y = 112 (micro-pebble highlight)
}


# =============================================================================
# 1. SEAMLESS REPEATING BASE TILES (TORUS LOOPING)
# =============================================================================

def _draw_torus_pixel(img: Image.Image, x: int, y: int, color: Tuple[int, int, int, int], size: int = 32):
    """Draws a pixel with modulo torus wrapping across tile boundaries."""
    wx = x % size
    wy = y % size
    img.putpixel((wx, wy), color)


def _draw_torus_blade_tuft(img: Image.Image, cx: int, cy: int, size: int = 32, style: int = 0):
    """
    Draws a 2-4px chevron/arc grass blade cluster with torus wrapping:
    - Sunlit tip (top)
    - Midtone blade body (center)
    - Root shadow (bottom)
    """
    if style == 0:
        # 3px vertical blade
        _draw_torus_pixel(img, cx, cy - 1, PALETTE_GRASS["hi_tip"], size)
        _draw_torus_pixel(img, cx, cy, PALETTE_GRASS["hi_soft"], size)
        _draw_torus_pixel(img, cx, cy + 1, PALETTE_GRASS["shadow"], size)
    elif style == 1:
        # 4px curved blade pair
        _draw_torus_pixel(img, cx, cy - 1, PALETTE_GRASS["hi_tip"], size)
        _draw_torus_pixel(img, cx, cy, PALETTE_GRASS["hi_soft"], size)
        _draw_torus_pixel(img, cx + 1, cy, PALETTE_GRASS["hi_tip"], size)
        _draw_torus_pixel(img, cx, cy + 1, PALETTE_GRASS["shadow"], size)
        _draw_torus_pixel(img, cx + 1, cy + 1, PALETTE_GRASS["shadow"], size)
    else:
        # Subtle 2px single tuft
        _draw_torus_pixel(img, cx, cy, PALETTE_GRASS["hi_soft"], size)
        _draw_torus_pixel(img, cx, cy + 1, PALETTE_GRASS["shadow"], size)


def generate_seamless_grass_tile(size: int = 32, seed: int = 101) -> Image.Image:
    """
    Generates a 32x32 seamless grass base tile adhering to Slynyrd Pixelblog 20:
    - Base dominance (>94% coverage with PALETTE_GRASS['base']).
    - Balanced negative space breathing (no clumping noise).
    - Clusters cross borders and wrap cleanly via torus math.
    """
    img = Image.new("RGBA", (size, size), PALETTE_GRASS["base"])
    rng = random.Random(seed)

    # 5 discrete blade clusters placed across the 32x32 area, including border-crossers
    tuft_coords = [
        (6, 8, 0),     # Upper-left quadrant
        (22, 6, 1),    # Upper-right quadrant
        (14, 18, 2),   # Center breathing tuft
        (31, 24, 1),   # Border crosser (crosses x=31 -> x=0)
        (8, 31, 0),    # Border crosser (crosses y=31 -> y=0)
    ]
    for cx, cy, style in tuft_coords:
        _draw_torus_blade_tuft(img, cx, cy, size, style)

    return img


def generate_seamless_dirt_tile(size: int = 32, seed: int = 202) -> Image.Image:
    """
    Generates a 32x32 seamless earthy loam dirt base tile:
    - Base dominance (>95% coverage with PALETTE_DIRT['base']).
    - Subtle organic micro-pebbles and dry earth flecks.
    - Torus border wrapping ensures zero tile seams.
    """
    img = Image.new("RGBA", (size, size), PALETTE_DIRT["base"])
    rng = random.Random(seed)

    # Micro-pebbles and earth grains
    grain_coords = [
        (8, 10), (20, 4), (16, 20), (28, 14), (4, 26), (24, 28),
        (31, 16), (12, 31),  # Border crossers
    ]
    for gx, gy in grain_coords:
        _draw_torus_pixel(img, gx, gy, PALETTE_DIRT["hi_soft"], size)
        _draw_torus_pixel(img, gx, gy + 1, PALETTE_DIRT["shadow"], size)
        if rng.random() > 0.6:
            _draw_torus_pixel(img, gx - 1, gy, PALETTE_DIRT["hi_grain"], size)

    return img


# =============================================================================
# 2. TRANSITION TILES & THE FRINGE OVERHANG TECHNIQUE
# =============================================================================

def generate_transition_edge_north(size: int = 32) -> Image.Image:
    """
    Generates North transition tile:
    - Upper half (y=0..16): Grass meadow carpet.
    - Lower half (y=16..32): Underlying dirt substrate.
    - Border: Irregular scalloped blade fringe overhang (1-3px tufts).
    - Under-lip drop shadow: 1-2px shadow cast by the grass onto the dirt.
    """
    img = Image.new("RGBA", (size, size), PALETTE_DIRT["base"])
    d = ImageDraw.Draw(img)

    # 1. Fill upper grass carpet (y=0 to 16)
    d.rectangle([0, 0, size - 1, 16], fill=PALETTE_GRASS["base"])

    # 2. Grass base tufts in upper section
    _draw_torus_blade_tuft(img, 10, 6, size, 0)
    _draw_torus_blade_tuft(img, 24, 8, size, 1)

    # 3. Dirt grains in lower section
    _draw_torus_pixel(img, 8, 24, PALETTE_DIRT["hi_soft"], size)
    _draw_torus_pixel(img, 20, 26, PALETTE_DIRT["hi_soft"], size)

    # 4. Under-lip drop shadow strip cast onto dirt (y=17 to 18)
    for x in range(size):
        d.point((x, 17), fill=PALETTE_DIRT["shadow"])
        if x % 3 != 0:
            d.point((x, 18), fill=PALETTE_DIRT["shadow"])

    # 5. Scalloped grass fringe blade tufts hanging down over the shadow (y=16 to 18)
    # Staggered organic blades break the straight line!
    fringe_offsets = [
        (2, 1), (3, 2), (5, 1), (8, 2), (9, 3), (12, 1), (15, 2), (16, 2),
        (19, 1), (22, 2), (23, 3), (26, 1), (29, 2), (30, 1),
    ]
    for fx, dy in fringe_offsets:
        for py in range(16, 16 + dy + 1):
            col = PALETTE_GRASS["hi_soft"] if py == 16 + dy else PALETTE_GRASS["base"]
            img.putpixel((fx % size, py), col)
        # 1px root shadow right behind tip
        img.putpixel((fx % size, 16 + dy + 1), PALETTE_DIRT["shadow"])

    return img


def generate_transition_edge_south(size: int = 32) -> Image.Image:
    """
    Generates South transition tile:
    - Upper half: Dirt substrate.
    - Lower half: Grass carpet.
    - Border: Grass fringe blades extending upward into dirt.
    """
    img = Image.new("RGBA", (size, size), PALETTE_GRASS["base"])
    d = ImageDraw.Draw(img)

    # Upper dirt section (y=0 to 15)
    d.rectangle([0, 0, size - 1, 15], fill=PALETTE_DIRT["base"])

    # Dirt grains
    _draw_torus_pixel(img, 12, 6, PALETTE_DIRT["hi_soft"], size)
    _draw_torus_pixel(img, 24, 8, PALETTE_DIRT["hi_soft"], size)

    # Lower grass blade tufts
    _draw_torus_blade_tuft(img, 8, 24, size, 0)
    _draw_torus_blade_tuft(img, 22, 26, size, 1)

    # Under-lip dirt contact shadow row (y=15)
    for x in range(size):
        d.point((x, 15), fill=PALETTE_DIRT["shadow"])

    # Upward grass fringe blades poking into dirt (y=13 to 15)
    fringe_up = [
        (3, 2), (6, 1), (9, 2), (10, 3), (14, 1), (17, 2), (20, 1), (24, 2), (25, 3), (28, 1)
    ]
    for fx, dy in fringe_up:
        for py in range(16 - dy, 16):
            col = PALETTE_GRASS["hi_tip"] if py == 16 - dy else PALETTE_GRASS["hi_soft"]
            img.putpixel((fx % size, py), col)

    return img


def generate_transition_edge_west(size: int = 32) -> Image.Image:
    """
    Generates West transition tile:
    - Left half (x=0..16): Grass carpet.
    - Right half (x=16..32): Dirt substrate.
    - Border: Vertical grass fringe overhanging east with drop shadow.
    """
    img = Image.new("RGBA", (size, size), PALETTE_DIRT["base"])
    d = ImageDraw.Draw(img)

    # Left grass carpet
    d.rectangle([0, 0, 15, size - 1], fill=PALETTE_GRASS["base"])

    # Drop shadow column on dirt (x=16 to 17)
    for y in range(size):
        d.point((16, y), fill=PALETTE_DIRT["shadow"])
        if y % 2 == 0:
            d.point((17, y), fill=PALETTE_DIRT["shadow"])

    # Scalloped fringe teeth overhanging to the right (east)
    teeth = [(3, 2), (7, 1), (11, 2), (12, 3), (16, 1), (20, 2), (23, 1), (27, 2), (28, 3)]
    for fy, dx in teeth:
        for px in range(15, 15 + dx + 1):
            col = PALETTE_GRASS["hi_soft"] if px == 15 + dx else PALETTE_GRASS["base"]
            img.putpixel((px, fy % size), col)
        img.putpixel((15 + dx + 1, fy % size), PALETTE_DIRT["shadow"])

    return img


def generate_transition_edge_east(size: int = 32) -> Image.Image:
    """
    Generates East transition tile:
    - Left half: Dirt substrate.
    - Right half: Grass carpet.
    - Border: Vertical grass fringe facing west.
    """
    img = Image.new("RGBA", (size, size), PALETTE_GRASS["base"])
    d = ImageDraw.Draw(img)

    # Left dirt section (x=0 to 15)
    d.rectangle([0, 0, 15, size - 1], fill=PALETTE_DIRT["base"])

    # Contact shadow column (x=15)
    for y in range(size):
        d.point((15, y), fill=PALETTE_DIRT["shadow"])

    # Westward pointing fringe blades (x=13 to 15)
    teeth = [(4, 2), (8, 1), (12, 2), (13, 3), (18, 1), (22, 2), (25, 1), (29, 2)]
    for fy, dx in teeth:
        for px in range(16 - dx, 16):
            col = PALETTE_GRASS["hi_tip"] if px == 16 - dx else PALETTE_GRASS["hi_soft"]
            img.putpixel((px, fy % size), col)

    return img


def generate_transition_corner_outer_nw(size: int = 32) -> Image.Image:
    """Outer convex Top-Left corner: Grass in NW quadrant, dirt elsewhere."""
    img = Image.new("RGBA", (size, size), PALETTE_DIRT["base"])
    d = ImageDraw.Draw(img)

    # Fill NW grass block
    d.rectangle([0, 0, 16, 16], fill=PALETTE_GRASS["base"])

    # Drop shadows on south and east dirt edges
    for x in range(17):
        d.point((x, 17), fill=PALETTE_DIRT["shadow"])
    for y in range(17):
        d.point((17, y), fill=PALETTE_DIRT["shadow"])

    # Overhang fringe
    for fx in [3, 7, 11, 15]:
        img.putpixel((fx, 17), PALETTE_GRASS["hi_soft"])
        img.putpixel((fx, 18), PALETTE_DIRT["shadow"])
    for fy in [3, 7, 11, 15]:
        img.putpixel((17, fy), PALETTE_GRASS["hi_soft"])
        img.putpixel((18, fy), PALETTE_DIRT["shadow"])

    return img


def generate_transition_corner_inner_nw(size: int = 32) -> Image.Image:
    """Inner concave corner: Grass covers 3 quadrants, dirt is an interior pocket in NW."""
    img = Image.new("RGBA", (size, size), PALETTE_GRASS["base"])
    d = ImageDraw.Draw(img)

    # Dirt pocket in NW (x=0..15, y=0..15)
    d.rectangle([0, 0, 15, 15], fill=PALETTE_DIRT["base"])

    # Under-lip contact shadow along grass edges facing into the dirt pocket
    for x in range(16):
        d.point((x, 15), fill=PALETTE_DIRT["shadow"])
    for y in range(16):
        d.point((15, y), fill=PALETTE_DIRT["shadow"])

    # Grass fringe pointing into dirt pocket
    for fx in [3, 7, 11]:
        img.putpixel((fx, 14), PALETTE_GRASS["hi_soft"])
    for fy in [3, 7, 11]:
        img.putpixel((14, fy), PALETTE_GRASS["hi_soft"])

    return img


def generate_transition_corner_outer_ne(size: int = 32) -> Image.Image:
    """Outer convex Top-Right corner: Grass in NE quadrant, dirt elsewhere."""
    img = Image.new("RGBA", (size, size), PALETTE_DIRT["base"])
    d = ImageDraw.Draw(img)

    d.rectangle([16, 0, size - 1, 16], fill=PALETTE_GRASS["base"])
    for x in range(16, size):
        d.point((x, 17), fill=PALETTE_DIRT["shadow"])
    for y in range(17):
        d.point((15, y), fill=PALETTE_DIRT["shadow"])

    for fx in [17, 21, 25, 29]:
        img.putpixel((fx, 17), PALETTE_GRASS["hi_soft"])
        img.putpixel((fx, 18), PALETTE_DIRT["shadow"])
    for fy in [3, 7, 11, 15]:
        img.putpixel((15, fy), PALETTE_GRASS["hi_soft"])

    return img


def generate_transition_corner_outer_sw(size: int = 32) -> Image.Image:
    """Outer convex Bottom-Left corner: Grass in SW quadrant, dirt elsewhere."""
    img = Image.new("RGBA", (size, size), PALETTE_DIRT["base"])
    d = ImageDraw.Draw(img)

    d.rectangle([0, 16, 16, size - 1], fill=PALETTE_GRASS["base"])
    for x in range(17):
        d.point((x, 15), fill=PALETTE_DIRT["shadow"])
    for y in range(16, size):
        d.point((17, y), fill=PALETTE_DIRT["shadow"])

    for fx in [3, 7, 11, 15]:
        img.putpixel((fx, 15), PALETTE_GRASS["hi_tip"])
    for fy in [17, 21, 25, 29]:
        img.putpixel((17, fy), PALETTE_GRASS["hi_soft"])
        img.putpixel((18, fy), PALETTE_DIRT["shadow"])

    return img


def generate_transition_corner_outer_se(size: int = 32) -> Image.Image:
    """Outer convex Bottom-Right corner: Grass in SE quadrant, dirt elsewhere."""
    img = Image.new("RGBA", (size, size), PALETTE_DIRT["base"])
    d = ImageDraw.Draw(img)

    d.rectangle([16, 16, size - 1, size - 1], fill=PALETTE_GRASS["base"])
    for x in range(16, size):
        d.point((x, 15), fill=PALETTE_DIRT["shadow"])
    for y in range(16, size):
        d.point((15, y), fill=PALETTE_DIRT["shadow"])

    for fx in [17, 21, 25, 29]:
        img.putpixel((fx, 15), PALETTE_GRASS["hi_tip"])
    for fy in [17, 21, 25, 29]:
        img.putpixel((15, fy), PALETTE_GRASS["hi_soft"])

    return img


def generate_transition_corner_inner_ne(size: int = 32) -> Image.Image:
    """Inner concave corner: Dirt pocket in NE quadrant (x=16..31, y=0..15)."""
    img = Image.new("RGBA", (size, size), PALETTE_GRASS["base"])
    d = ImageDraw.Draw(img)

    d.rectangle([16, 0, size - 1, 15], fill=PALETTE_DIRT["base"])
    for x in range(16, size):
        d.point((x, 15), fill=PALETTE_DIRT["shadow"])
    for y in range(16):
        d.point((16, y), fill=PALETTE_DIRT["shadow"])

    for fx in [19, 23, 27]:
        img.putpixel((fx, 14), PALETTE_GRASS["hi_soft"])
    for fy in [3, 7, 11]:
        img.putpixel((17, fy), PALETTE_GRASS["hi_soft"])

    return img


def generate_transition_corner_inner_sw(size: int = 32) -> Image.Image:
    """Inner concave corner: Dirt pocket in SW quadrant (x=0..15, y=16..31)."""
    img = Image.new("RGBA", (size, size), PALETTE_GRASS["base"])
    d = ImageDraw.Draw(img)

    d.rectangle([0, 16, 15, size - 1], fill=PALETTE_DIRT["base"])
    for x in range(16):
        d.point((x, 16), fill=PALETTE_DIRT["shadow"])
    for y in range(16, size):
        d.point((15, y), fill=PALETTE_DIRT["shadow"])

    for fx in [3, 7, 11]:
        img.putpixel((fx, 17), PALETTE_GRASS["hi_soft"])
        img.putpixel((fx, 18), PALETTE_DIRT["shadow"])
    for fy in [19, 23, 27]:
        img.putpixel((14, fy), PALETTE_GRASS["hi_soft"])

    return img


def generate_transition_corner_inner_se(size: int = 32) -> Image.Image:
    """Inner concave corner: Dirt pocket in SE quadrant (x=16..31, y=16..31)."""
    img = Image.new("RGBA", (size, size), PALETTE_GRASS["base"])
    d = ImageDraw.Draw(img)

    d.rectangle([16, 16, size - 1, size - 1], fill=PALETTE_DIRT["base"])
    for x in range(16, size):
        d.point((x, 16), fill=PALETTE_DIRT["shadow"])
    for y in range(16, size):
        d.point((16, y), fill=PALETTE_DIRT["shadow"])

    for fx in [19, 23, 27]:
        img.putpixel((fx, 17), PALETTE_GRASS["hi_soft"])
        img.putpixel((fx, 18), PALETTE_DIRT["shadow"])
    for fy in [19, 23, 27]:
        img.putpixel((17, fy), PALETTE_GRASS["hi_soft"])

    return img


# =============================================================================
# 3. COMPLETE TILED DEMONSTRATION WORKFLOWS
# =============================================================================

def build_seamless_meadow_grid(cols: int = 4, rows: int = 4, size: int = 32) -> Image.Image:
    """
    Constructs a 4x4 tiled meadow (128x128 px) from a single seamless grass tile.
    Demonstrates that torus border wrapping completely eliminates visible grid lines.
    """
    tile = generate_seamless_grass_tile(size)
    meadow = Image.new("RGBA", (cols * size, rows * size))
    for r in range(rows):
        for c in range(cols):
            meadow.alpha_composite(tile, (c * size, r * size))
    return meadow


def build_path_transition_grid(cols: int = 6, rows: int = 4, size: int = 32) -> Image.Image:
    """
    Constructs a complete top-down path demonstration (192x128 px)
    showing a dirt pathway winding through grass using the transition tiles.
    """
    w, h = cols * size, rows * size
    canvas = Image.new("RGBA", (w, h))

    grass = generate_seamless_grass_tile(size)
    dirt = generate_seamless_dirt_tile(size)
    edge_n = generate_transition_edge_north(size)
    edge_s = generate_transition_edge_south(size)
    edge_w = generate_transition_edge_west(size)
    edge_e = generate_transition_edge_east(size)
    corner_nw = generate_transition_corner_outer_nw(size)

    # Default fill with grass
    for r in range(rows):
        for c in range(cols):
            canvas.alpha_composite(grass, (c * size, r * size))

    # Path layout: Horizontal road through rows 1 and 2
    # Row 0: Grass with edge_n transitions into path
    # Row 1: Full dirt path
    # Row 2: Full dirt path
    # Row 3: Grass with edge_s transitions into path
    for c in range(cols):
        canvas.alpha_composite(edge_n, (c * size, 0 * size))
        canvas.alpha_composite(dirt, (c * size, 1 * size))
        canvas.alpha_composite(dirt, (c * size, 2 * size))
        canvas.alpha_composite(edge_s, (c * size, 3 * size))

    return canvas
