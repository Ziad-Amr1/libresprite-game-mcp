"""
Deterministic pixel art tileset generator for 2D platformers and top-down RPGs.
Generates production-grade Autotile sets:
- 47-Blob Autotile System (complete 8-neighbor bitmasking for Godot 4 Terrains & RPGs)
- 16-Wang Autotile System (4-neighbor cardinal edge/corner matching)
- 4x3 / 3x3 Autotile Set (classic 9-slice platforms + island column)
"""
from __future__ import annotations

import math
import random
import zlib
from typing import Dict, List, Optional, Tuple, Any
from PIL import Image

from libresprite_game_mcp.core.palettes import hex_to_rgba
from libresprite_game_mcp.core.pixel_art_ops import PixelCanvas


class TilesetTheme:
    """Color theme and palette ramps for tileset generation."""

    def __init__(
        self,
        name: str,
        surface_primary: str,
        surface_highlight: str,
        surface_shadow: str,
        base_primary: str,
        base_shadow: str,
        outline: str,
        accent: Optional[str] = None,
    ):
        self.name = name
        self.surface_primary = hex_to_rgba(surface_primary)
        self.surface_highlight = hex_to_rgba(surface_highlight)
        self.surface_shadow = hex_to_rgba(surface_shadow)
        self.base_primary = hex_to_rgba(base_primary)
        self.base_shadow = hex_to_rgba(base_shadow)
        self.outline = hex_to_rgba(outline)
        self.accent = hex_to_rgba(accent) if accent else hex_to_rgba(surface_highlight)


DEFAULT_THEMES: Dict[str, TilesetTheme] = {
    "grass_dirt": TilesetTheme(
        name="grass_dirt",
        surface_primary="#6daa2c",     # Lush vibrant foliage
        surface_highlight="#dad45e",   # Warm sunlit blade tops
        surface_shadow="#346524",     # Cool forest green overhang
        base_primary="#854c30",       # Warm rich loam soil
        base_shadow="#442434",        # Cool shadowed soil / deep earth
        outline="#1e2d1a",            # Soft pine ambient outline
        accent="#99e550",             # Bright grass blossom
    ),
    "stone_dungeon": TilesetTheme(
        name="stone_dungeon",
        surface_primary="#8595a1",    # Cool slate stone face
        surface_highlight="#deeed6",  # Chiseled top edge highlight
        surface_shadow="#4e4a4e",    # Shaded brick depth
        base_primary="#4e4a4e",      # Deep masonry wall
        base_shadow="#30346d",       # Dark blue-violet mortar
        outline="#23272b",           # Soft slate perimeter
        accent="#d08159",            # Torchlit warm stone reflection
    ),
    "wood_planks": TilesetTheme(
        name="wood_planks",
        surface_primary="#d27d2c",    # Polished cedar wood
        surface_highlight="#d2aa99",  # Top bevel specular reflection
        surface_shadow="#854c30",    # Plank grain shadow
        base_primary="#854c30",      # Deep timber board
        base_shadow="#442434",       # Shadowed groove between planks
        outline="#140c1c",           # Plank perimeter outline
        accent="#639bff",            # Iron nail fasteners
    ),
    "sand_desert": TilesetTheme(
        name="sand_desert",
        surface_primary="#d2a046",    # Warm golden sand dunes
        surface_highlight="#f4d27a",  # Sun-bleached dune crest
        surface_shadow="#a86e2d",    # Wind shadow ripple
        base_primary="#9b5e28",      # Compacted sedimentary rock
        base_shadow="#593418",       # Deep canyon fissure
        outline="#24140a",           # Dark desert rock outline
        accent="#df8437",            # Terracotta sandstone vein
    ),
    "snow_ice": TilesetTheme(
        name="snow_ice",
        surface_primary="#cce6ff",    # Glacial crystal ice
        surface_highlight="#ffffff",  # Pristine fresh snow cap
        surface_shadow="#8bb8e8",    # Cold blue ice shadow
        base_primary="#6289b5",      # Deep sub-surface glacial blue
        base_shadow="#374878",       # Abyssal midnight ice
        outline="#171e3d",           # Deep arctic indigo outline
        accent="#e0f8cf",            # Aurora borealis glow
    ),
    "scifi_metal": TilesetTheme(
        name="scifi_metal",
        surface_primary="#757d8a",    # Steel bulkhead armor plating
        surface_highlight="#b8c2d1",  # Polished specular plate bevel
        surface_shadow="#49505c",    # Recessed seam shadow
        base_primary="#3c434f",      # Dark inner machinery chassis
        base_shadow="#1e2229",       # Deep ventilation void
        outline="#0c0e12",           # Industrial dark border
        accent="#e5a93b",            # Hazard caution stripe
    ),
    # --- 2D Dark & Light Game Biomes ---
    "radiant_citadel": TilesetTheme(
        name="radiant_citadel",
        surface_primary="#f2eade",    # Sacred ivory temple marble
        surface_highlight="#ffffff",  # Prismatic sunlight specular gleam
        surface_shadow="#cfbfa6",     # Warm marble shadow
        base_primary="#baa788",       # Polished holy stone
        base_shadow="#6e5a3c",        # Gilded architectural depth
        outline="#281e12",            # Classical dark bronze perimeter
        accent="#ffd700",             # Sacred gold leaf inlay
    ),
    "abyssal_void": TilesetTheme(
        name="abyssal_void",
        surface_primary="#3c2f4f",    # Obsidian void rock
        surface_highlight="#aa6ee0",  # Corrupted purple void rim
        surface_shadow="#211830",     # Void crevice shadow
        base_primary="#191124",       # Midnight basalt
        base_shadow="#0a0612",        # Abyssal darkness
        outline="#040208",            # Pitch black boundary
        accent="#d24aff",             # Glowing purple energy fissure
    ),
    "bioluminescent_deep": TilesetTheme(
        name="bioluminescent_deep",
        surface_primary="#1d3b45",    # Deep subterranean stone
        surface_highlight="#3df0b8",  # Radiant glowing cyan moss
        surface_shadow="#0e2329",     # Cavern shadow
        base_primary="#14262e",       # Sub-surface bedrock
        base_shadow="#091217",        # Deep abyss
        outline="#030608",            # Dark cave boundary
        accent="#6effd7",             # Luminescent spores
    ),
    "twilight_eclipse": TilesetTheme(
        name="twilight_eclipse",
        surface_primary="#4e4376",    # Twilight amethyst stone
        surface_highlight="#fdbb2d",  # Blazing solar corona rim
        surface_shadow="#2c244f",     # Lunar shadow
        base_primary="#241d40",       # Twilight bedrock
        base_shadow="#120d24",        # Eclipse void
        outline="#0a0614",            # Deep shadow border
        accent="#ff9e00",             # Solar flare arc
    ),
    "shadow_catacomb": TilesetTheme(
        name="shadow_catacomb",
        surface_primary="#2c3038",    # Gothic crypt masonry
        surface_highlight="#4ae2ee",  # Eerie soul-fire glow
        surface_shadow="#1a1c22",     # Tomb shadow
        base_primary="#17191e",       # Black granite foundation
        base_shadow="#0a0b0e",        # Catacomb void
        outline="#040507",            # Deep crypt outline
        accent="#1ce0ed",             # Soul-fire spirit embers
    ),
    # --- Soft & Painterly "Easy on the Eyes" Styles ---
    "cozy_meadow": TilesetTheme(
        name="cozy_meadow",
        surface_primary="#76b852",     # Soft sage meadow green (Ghibli/Celeste)
        surface_highlight="#e8f5c8",   # Soft cream sunlight rim
        surface_shadow="#4a7536",     # Dusky leaf green
        base_primary="#5c3d2e",       # Warm milk chocolate loam
        base_shadow="#3b2216",        # Deep rich earth
        outline="#243319",            # Soft dark pine ambient rim
        accent="#ffd166",             # Buttercup blossom
    ),
    "velvet_cavern": TilesetTheme(
        name="velvet_cavern",
        surface_primary="#1c2438",    # Velvety dark slate (Hollow Knight/Ori)
        surface_highlight="#4deeea",  # Soft luminescent cyan mist
        surface_shadow="#101424",     # Deep cavern depth
        base_primary="#141829",       # Midnight bedrock
        base_shadow="#0a0c16",        # Abyssal silence
        outline="#0a0d17",            # Misty dark navy rim
        accent="#70e000",             # Soft glowing spore
    ),
    "mossy_slate": TilesetTheme(
        name="mossy_slate",
        surface_primary="#608066",    # Soft velvety moss
        surface_highlight="#a4c2a8",  # Pale morning dew rim
        surface_shadow="#3d5442",     # Shaded moss nook
        base_primary="#5a626a",       # Smooth rounded riverstone
        base_shadow="#383e44",        # Soft charcoal mortar
        outline="#23272b",            # Calm slate ambient outline
        accent="#80ed99",             # Clover leaf accent
    ),
    "warm_sanctuary": TilesetTheme(
        name="warm_sanctuary",
        surface_primary="#d4a373",    # Warm soft sandstone
        surface_highlight="#faedcd",  # Warm candlelit butter cream rim
        surface_shadow="#bc6c25",     # Warm terracotta
        base_primary="#8a5a36",       # Carved temple foundation
        base_shadow="#54321c",        # Deep cozy amber shadow
        outline="#2e180d",            # Soft dark bronze rim
        accent="#fefae0",             # Warm candle flame glow
    ),
    "twilight_dream": TilesetTheme(
        name="twilight_dream",
        surface_primary="#726a95",    # Soft twilight heather
        surface_highlight="#ffd6ba",  # Dusk peach sunset rim
        surface_shadow="#49416d",     # Muted purple dusk
        base_primary="#352d4e",       # Deep amethyst bedrock
        base_shadow="#201a33",        # Night shadow
        outline="#151024",            # Soft night sky perimeter
        accent="#ffb5a7",             # Peach dusk star
    ),
}


def get_tileset_theme(
    theme_name: str,
    custom_theme: Optional[Dict[str, str]] = None,
) -> TilesetTheme:
    """Retrieves a registered theme or builds one from a custom dictionary."""
    if custom_theme:
        return TilesetTheme(
            name=custom_theme.get("name", "custom"),
            surface_primary=custom_theme.get("surface_primary", "#6daa2c"),
            surface_highlight=custom_theme.get("surface_highlight", "#dad45e"),
            surface_shadow=custom_theme.get("surface_shadow", "#346524"),
            base_primary=custom_theme.get("base_primary", "#854c30"),
            base_shadow=custom_theme.get("base_shadow", "#442434"),
            outline=custom_theme.get("outline", "#140c1c"),
            accent=custom_theme.get("accent", None),
        )
    return DEFAULT_THEMES.get(theme_name, DEFAULT_THEMES["grass_dirt"])


# ============================================================================
# CLUSTER TEXTURE GENERATORS (Pixel Art Rules: No 1-px salt-and-pepper noise)
# ============================================================================

def _fill_base_texture(
    canvas: PixelCanvas,
    x0: int,
    y0: int,
    w: int,
    h: int,
    theme: TilesetTheme,
    tile_size: int,
    rng: random.Random,
):
    """
    Fills an interior quadrant or tile with high-cohesion pixel clusters.
    Uses multi-pixel cluster stamps matching the active biome theme.
    """
    # 1. Solid base fill
    canvas.draw_rect(x0, y0, w, h, fill=theme.base_primary)

    theme_name = theme.name
    scale_factor = max(1, tile_size // 16)

    if theme_name == "grass_dirt":
        # Dirt earth clusters: 2x2 or 2x3 pebble and loam groupings
        cluster_count = max(2, (w * h) // (24 * scale_factor))
        for _ in range(cluster_count):
            cx = rng.randint(x0 + 1, max(x0 + 1, x0 + w - 3 * scale_factor))
            cy = rng.randint(y0 + 1, max(y0 + 1, y0 + h - 3 * scale_factor))
            cw = rng.randint(2, 3) * scale_factor
            ch = rng.randint(1, 2) * scale_factor
            # Shadow clump
            canvas.draw_rect(cx, cy, cw, ch, fill=theme.base_shadow)
            # Small pebble highlight dot on top-left of cluster
            if rng.random() < 0.6:
                canvas.put_pixel(cx, cy, theme.surface_shadow)

    elif theme_name == "stone_dungeon":
        # Staggered ashlar brick masonry
        brick_h = 4 * scale_factor
        brick_w = 8 * scale_factor
        for y in range(y0, y0 + h, brick_h):
            row_idx = (y - y0) // brick_h
            # Mortar line
            canvas.draw_line(x0, y + brick_h - 1, x0 + w - 1, y + brick_h - 1, theme.base_shadow)
            # Stagger vertical joints on alternate rows
            stagger = (brick_w // 2) if (row_idx % 2 == 1) else 0
            for x in range(x0 - stagger, x0 + w, brick_w):
                if x0 <= x < x0 + w:
                    canvas.draw_line(x, y, x, y + brick_h - 1, theme.base_shadow)
                # Brick top/left highlight
                hx_start = max(x0, x + 1)
                hx_end = min(x0 + w - 1, x + brick_w - 2)
                if hx_start <= hx_end and y < y0 + h - 1:
                    canvas.draw_line(hx_start, y, hx_end, y, theme.surface_primary)

    elif theme_name == "wood_planks":
        # Horizontal timber planks with grain clusters
        plank_h = 4 * scale_factor
        for y in range(y0, y0 + h, plank_h):
            # Plank seam
            canvas.draw_line(x0, y + plank_h - 1, x0 + w - 1, y + plank_h - 1, theme.base_shadow)
            # Wood grain cluster
            grain_x = rng.randint(x0, max(x0, x0 + w - 4 * scale_factor))
            grain_len = rng.randint(3, 5) * scale_factor
            canvas.draw_line(grain_x, y + 1, min(x0 + w - 1, grain_x + grain_len), y + 1, theme.surface_shadow)
            # Nail fastener
            if (x0 // (8 * scale_factor)) % 2 == 0:
                nail_x = x0 + 1 * scale_factor
                nail_y = y + 1 * scale_factor
                canvas.draw_rect(nail_x, nail_y, scale_factor, scale_factor, fill=theme.accent)

    elif theme_name == "sand_desert":
        # Wavy windblown dune ripples
        step_y = max(3, 4 * scale_factor)
        for y in range(y0, y0 + h, step_y):
            canvas.draw_line(x0, y, x0 + w - 1, y, theme.surface_primary)
            canvas.draw_line(x0, y + 1, x0 + w - 1, y + 1, theme.surface_shadow)

    elif theme_name == "snow_ice":
        # Glacial ice base with crystalline cluster glints
        canvas.draw_rect(x0, y0, w, h, fill=theme.base_primary)
        for _ in range(max(1, (w * h) // 32)):
            cx = rng.randint(x0 + 1, max(x0 + 1, x0 + w - 3 * scale_factor))
            cy = rng.randint(y0 + 1, max(y0 + 1, y0 + h - 3 * scale_factor))
            canvas.draw_rect(cx, cy, 2 * scale_factor, 1 * scale_factor, fill=theme.surface_primary)
            canvas.put_pixel(cx, cy, theme.surface_highlight)

    elif theme_name == "scifi_metal":
        # Riveted armor plate with beveled inner seam
        canvas.draw_rect(x0, y0, w, h, fill=theme.base_primary)
        # Inner plate bevel line
        if w >= 4 and h >= 4:
            canvas.draw_line(x0 + 1, y0 + 1, x0 + w - 2, y0 + 1, theme.surface_primary)
            canvas.draw_line(x0 + 1, y0 + h - 2, x0 + w - 2, y0 + h - 2, theme.surface_shadow)
            # Corner rivets (2x2 or 1x1)
            rivet_size = max(1, scale_factor)
            canvas.draw_rect(x0 + 1, y0 + 1, rivet_size, rivet_size, fill=theme.surface_highlight)
            canvas.draw_rect(x0 + w - 1 - rivet_size, y0 + 1, rivet_size, rivet_size, fill=theme.surface_highlight)
            canvas.draw_rect(x0 + 1, y0 + h - 1 - rivet_size, rivet_size, rivet_size, fill=theme.surface_highlight)
            canvas.draw_rect(x0 + w - 1 - rivet_size, y0 + h - 1 - rivet_size, rivet_size, rivet_size, fill=theme.surface_highlight)

    elif theme_name == "radiant_citadel":
        # Sacred ivory temple marble with gold leaf inlays
        canvas.draw_rect(x0, y0, w, h, fill=theme.base_primary)
        slab_h = 4 * scale_factor
        slab_w = 8 * scale_factor
        for y in range(y0, y0 + h, slab_h):
            row_idx = (y - y0) // slab_h
            canvas.draw_line(x0, y + slab_h - 1, x0 + w - 1, y + slab_h - 1, theme.base_shadow)
            stagger = (slab_w // 2) if (row_idx % 2 == 1) else 0
            for x in range(x0 - stagger, x0 + w, slab_w):
                if x0 <= x < x0 + w:
                    canvas.draw_line(x, y, x, y + slab_h - 1, theme.base_shadow)
                    # Gold leaf inlay at junction
                    canvas.draw_rect(x, y + 1, scale_factor, scale_factor, fill=theme.accent)
                # Ivory beveled top highlight
                hx_s = max(x0, x + 1)
                hx_e = min(x0 + w - 1, x + slab_w - 2)
                if hx_s <= hx_e and y < y0 + h - 1:
                    canvas.draw_line(hx_s, y, hx_e, y, theme.surface_primary)

    elif theme_name == "abyssal_void":
        # Midnight basalt with glowing purple void fissures
        canvas.draw_rect(x0, y0, w, h, fill=theme.base_primary)
        # Deep craggy fissures
        for _ in range(max(1, (w * h) // (28 * scale_factor))):
            fx = rng.randint(x0 + 1, max(x0 + 1, x0 + w - 3 * scale_factor))
            fy = rng.randint(y0 + 1, max(y0 + 1, y0 + h - 3 * scale_factor))
            flen = rng.randint(2, 4) * scale_factor
            # Dark fissure crack
            canvas.draw_line(fx, fy, min(x0 + w - 1, fx + flen), fy, theme.base_shadow)
            # Glowing void purple core
            canvas.draw_line(fx + 1, fy, min(x0 + w - 2, fx + flen - 1), fy, theme.accent)

    elif theme_name == "bioluminescent_deep":
        # Deep cavern stone with radiant glowing cyan moss pads and spores
        canvas.draw_rect(x0, y0, w, h, fill=theme.base_primary)
        for _ in range(max(1, (w * h) // (24 * scale_factor))):
            mx = rng.randint(x0 + 1, max(x0 + 1, x0 + w - 3 * scale_factor))
            my = rng.randint(y0 + 1, max(y0 + 1, y0 + h - 3 * scale_factor))
            # Glowing moss pad (2x2 or 3x2)
            canvas.draw_rect(mx, my, 2 * scale_factor, 2 * scale_factor, fill=theme.surface_highlight)
            # Luminescent spore core
            canvas.put_pixel(mx + 1, my + 1, theme.accent)

    elif theme_name == "twilight_eclipse":
        # Amethyst twilight rock with solar flare corona rim
        canvas.draw_rect(x0, y0, w, h, fill=theme.base_primary)
        for _ in range(max(1, (w * h) // (30 * scale_factor))):
            tx = rng.randint(x0 + 1, max(x0 + 1, x0 + w - 3 * scale_factor))
            ty = rng.randint(y0 + 1, max(y0 + 1, y0 + h - 3 * scale_factor))
            canvas.draw_rect(tx, ty, 2 * scale_factor, 1 * scale_factor, fill=theme.surface_primary)
            if rng.random() < 0.5:
                canvas.put_pixel(tx, ty, theme.accent)

    elif theme_name == "shadow_catacomb":
        # Gothic black masonry with soul-fire teal accents
        canvas.draw_rect(x0, y0, w, h, fill=theme.base_primary)
        brick_h = 4 * scale_factor
        for y in range(y0, y0 + h, brick_h):
            canvas.draw_line(x0, y + brick_h - 1, x0 + w - 1, y + brick_h - 1, theme.base_shadow)
            # Eerie soul-fire ember in corner
            if rng.random() < 0.4:
                ex = rng.randint(x0, x0 + w - 1)
                canvas.put_pixel(ex, y, theme.accent)

    elif theme_name in ("cozy_meadow", "twilight_dream"):
        # Soft earth with subtle vertical falloff and smooth rounded pebble masses
        for y in range(y0, y0 + h):
            ratio = (y - y0) / float(h)
            canvas.draw_line(x0, y, x0 + w - 1, y, theme.base_primary if ratio < 0.65 else theme.base_shadow)
        cx = rng.randint(x0 + 1, max(x0 + 1, x0 + w - 4 * scale_factor))
        cy = rng.randint(y0 + 1, max(y0 + 1, y0 + h - 3 * scale_factor))
        canvas.draw_rect(cx, cy, 3 * scale_factor, 2 * scale_factor, fill=theme.base_shadow)
        canvas.put_pixel(cx, cy, theme.base_primary)

    elif theme_name == "velvet_cavern":
        # Deep velvety slate with subtle mist gradient
        for y in range(y0, y0 + h):
            ratio = (y - y0) / float(h)
            canvas.draw_line(x0, y, x0 + w - 1, y, theme.base_primary if ratio < 0.6 else theme.base_shadow)
        if rng.random() < 0.4:
            sx = rng.randint(x0 + 2, max(x0 + 2, x0 + w - 3 * scale_factor))
            sy = rng.randint(y0 + 2, max(y0 + 2, y0 + h - 3 * scale_factor))
            canvas.put_pixel(sx, sy, theme.accent)

    elif theme_name == "mossy_slate":
        # Smooth rounded riverstone masonry with soft charcoal seams
        stone_h = 4 * scale_factor
        stone_w = 8 * scale_factor
        for y in range(y0, y0 + h, stone_h):
            row_idx = (y - y0) // stone_h
            canvas.draw_line(x0, y + stone_h - 1, x0 + w - 1, y + stone_h - 1, theme.base_shadow)
            stagger = (stone_w // 2) if (row_idx % 2 == 1) else 0
            for x in range(x0 - stagger, x0 + w, stone_w):
                if x0 <= x < x0 + w:
                    canvas.draw_line(x, y, x, y + stone_h - 1, theme.base_shadow)
                hx_s = max(x0, x + 1)
                hx_e = min(x0 + w - 1, x + stone_w - 2)
                if hx_s <= hx_e and y < y0 + h - 1:
                    canvas.draw_line(hx_s, y, hx_e, y, theme.surface_primary)

    elif theme_name == "warm_sanctuary":
        # Warm pillowed sandstone blocks with amber seams
        block_h = 4 * scale_factor
        for y in range(y0, y0 + h, block_h):
            canvas.draw_line(x0, y + block_h - 1, x0 + w - 1, y + block_h - 1, theme.base_shadow)
            for x in range(x0, x0 + w, 8 * scale_factor):
                if x0 <= x < x0 + w:
                    canvas.draw_line(x, y, x, y + block_h - 1, theme.base_shadow)
                if y < y0 + h - 1 and x + 1 < x0 + w:
                    canvas.draw_line(max(x0, x + 1), y, min(x0 + w - 1, x + 6 * scale_factor), y, theme.surface_primary)

    else:
        # Fallback procedural cluster
        for _ in range(max(2, (w * h) // 20)):
            cx = rng.randint(x0, max(x0, x0 + w - 2))
            cy = rng.randint(y0, max(y0, y0 + h - 2))
            canvas.draw_rect(cx, cy, 2, 2, fill=theme.base_shadow)


# ============================================================================
# SUB-TILE QUADRANT RENDERING (Mathematical Foundation of 47-Blob Autotile)
# ============================================================================

def render_quadrant(
    canvas: PixelCanvas,
    theme: TilesetTheme,
    quad_x: int,     # 0 = Left, 1 = Right
    quad_y: int,     # 0 = Top, 1 = Bottom
    quad_type: str,  # "solid", "outer_corner", "h_edge", "v_edge", "inner_corner"
    tile_size: int,
    rng: random.Random,
):
    """
    Renders one quarter (sub-tile) of a tile at (quad_x, quad_y).
    Sub-tile dimensions: (half_size x half_size).
    Guarantees seamless connectivity between quadrants and neighbor tiles.
    """
    half = tile_size // 2
    x0 = quad_x * half
    y0 = quad_y * half
    scale = max(1, tile_size // 16)

    is_top = (quad_y == 0)
    is_left = (quad_x == 0)

    # 1. Base cluster fill
    _fill_base_texture(canvas, x0, y0, half, half, theme, tile_size, rng)

    # 2. Render State Overlays
    if quad_type == "outer_corner":
        # Rounded outer corner: clip corner pixel for organic bevel
        cx_pt = x0 if is_left else x0 + half - 1
        cy_pt = y0 if is_top else y0 + half - 1
        canvas.put_pixel(cx_pt, cy_pt, (0, 0, 0, 0))

        # Soft border outlines
        if is_top:
            canvas.draw_line(x0 + (1 if is_left else 0), y0, x0 + half - 1 - (0 if is_left else 1), y0, theme.outline)
        else:
            canvas.draw_line(x0 + (1 if is_left else 0), y0 + half - 1, x0 + half - 1 - (0 if is_left else 1), y0 + half - 1, theme.outline)

        if is_left:
            canvas.draw_line(x0, y0 + (1 if is_top else 0), x0, y0 + half - 1 - (0 if is_top else 1), theme.outline)
        else:
            canvas.draw_line(x0 + half - 1, y0 + (1 if is_top else 0), x0 + half - 1, y0 + half - 1 - (0 if is_top else 1), theme.outline)

        # Canopy on top outer corner
        if is_top:
            fringe_h = max(2, half // 2)
            for fy in range(1, fringe_h):
                canvas.draw_line(x0 + (1 if is_left else 0), y0 + fy, x0 + half - 1 - (0 if is_left else 1), y0 + fy, theme.surface_primary)
            # Soft rounded crest highlight
            hl_s = x0 + (2 if is_left else 1) * scale
            hl_e = x0 + half - 1 - (1 if is_left else 2) * scale
            if hl_s <= hl_e:
                canvas.draw_line(hl_s, y0 + 1, hl_e, y0 + 1, theme.surface_highlight)
            # Soft scalloped overhang tufts
            for fx in range(x0 + 1, x0 + half - 1):
                if (fx - x0) % (3 * scale) == 1:
                    for by in range(1, 2 * scale + 1):
                        if y0 + fringe_h + by < y0 + half:
                            canvas.put_pixel(fx, y0 + fringe_h + by, theme.surface_shadow)

    elif quad_type == "h_edge":
        # Horizontal outer edge (Top or Bottom)
        if is_top:
            fringe_h = max(2, half // 2)
            # Pillowy scalloped wave across the half-tile
            for lx in range(half):
                x = x0 + lx
                is_crest = (lx >= half // 4) and (lx < 3 * half // 4)
                top_y = y0 if is_crest else y0 + 1

                # Outline following wave
                canvas.put_pixel(x, top_y, theme.outline)

                # Highlight on crests
                if is_crest:
                    canvas.put_pixel(x, top_y + 1, theme.surface_highlight)
                    canvas.draw_line(x, top_y + 2, x, y0 + fringe_h - 1, theme.surface_primary)
                else:
                    canvas.draw_line(x, top_y + 1, x, y0 + fringe_h - 1, theme.surface_primary)

                # Soft scalloped overhang tufts
                if lx in (half // 2 - 1, half // 2):
                    for by in range(2 * scale):
                        if y0 + fringe_h + by < y0 + half:
                            canvas.put_pixel(x, y0 + fringe_h + by, theme.surface_shadow)
                elif lx in (half // 4, 3 * half // 4 - 1):
                    if y0 + fringe_h < y0 + half:
                        canvas.put_pixel(x, y0 + fringe_h, theme.surface_shadow)
        else:
            # Bottom perimeter outline & subtle depth shadow
            canvas.draw_line(x0, y0 + half - 1, x0 + half - 1, y0 + half - 1, theme.outline)
            canvas.draw_line(x0, y0 + half - 2, x0 + half - 1, y0 + half - 2, theme.base_shadow)

    elif quad_type == "v_edge":
        # Vertical outer edge (Left or Right)
        if is_left:
            canvas.draw_line(x0, y0, x0, y0 + half - 1, theme.outline)
            canvas.draw_line(x0 + 1, y0, x0 + 1, y0 + half - 1, theme.surface_shadow)
        else:
            canvas.draw_line(x0 + half - 1, y0, x0 + half - 1, y0 + half - 1, theme.outline)
            canvas.draw_line(x0 + half - 2, y0, x0 + half - 2, y0 + half - 1, theme.base_shadow)

    elif quad_type == "inner_corner":
        # Concave inner corner notch
        # The vertex touches open air at the outer corner point of this quadrant
        corner_x = x0 if is_left else x0 + half - 1
        corner_y = y0 if is_top else y0 + half - 1
        notch_size = max(2, 2 * scale)

        # Clear corner notch to transparent or outline
        for ny in range(notch_size):
            for nx in range(notch_size):
                px = corner_x + nx if is_left else corner_x - nx
                py = corner_y + ny if is_top else corner_y - ny
                if (nx + ny) < notch_size:
                    canvas.put_pixel(px, py, (0, 0, 0, 0))

        # Inner corner outline border
        for step in range(notch_size + 1):
            px1 = corner_x + step if is_left else corner_x - step
            py1 = corner_y + (notch_size - step) if is_top else corner_y - (notch_size - step)
            if x0 <= px1 < x0 + half and y0 <= py1 < y0 + half:
                canvas.put_pixel(px1, py1, theme.outline)

        # If top inner corner, give subtle surface highlight around inner bend
        if is_top:
            px_h = corner_x + (notch_size if is_left else -notch_size)
            py_h = corner_y + 1
            if x0 <= px_h < x0 + half and y0 <= py_h < y0 + half:
                canvas.put_pixel(px_h, py_h, theme.surface_highlight)

    elif quad_type == "solid":
        # Full solid interior: base cluster already applied
        pass


# ============================================================================
# CANONICAL 47-BLOB TILESET GENERATOR
# ============================================================================

def draw_blob47_tile(
    tile_size: int,
    theme: TilesetTheme,
    neighbors: Dict[str, int],  # {"N": 0/1, "S": 0/1, "E": 0/1, "W": 0/1, "NE": 0/1, ...}
    rng: Optional[random.Random] = None,
) -> Image.Image:
    """
    Renders an individual tile for the 47-Blob Autotile system using
    deterministic quadrant decomposition.
    """
    if rng is None:
        seed = sum(neighbors.get(k, 0) * (2 ** idx) for idx, k in enumerate(["N", "S", "E", "W", "NE", "NW", "SE", "SW"]))
        rng = random.Random(seed)

    canvas = PixelCanvas(tile_size, tile_size)

    n = neighbors.get("N", 0)
    s = neighbors.get("S", 0)
    e = neighbors.get("E", 0)
    w = neighbors.get("W", 0)
    ne = neighbors.get("NE", 0) if (n and e) else 0
    nw = neighbors.get("NW", 0) if (n and w) else 0
    se = neighbors.get("SE", 0) if (s and e) else 0
    sw = neighbors.get("SW", 0) if (s and w) else 0

    # 1. Top-Left Quadrant
    if not n and not w:
        tl_state = "outer_corner"
    elif not n and w:
        tl_state = "h_edge"
    elif n and not w:
        tl_state = "v_edge"
    elif not nw:
        tl_state = "inner_corner"
    else:
        tl_state = "solid"

    # 2. Top-Right Quadrant
    if not n and not e:
        tr_state = "outer_corner"
    elif not n and e:
        tr_state = "h_edge"
    elif n and not e:
        tr_state = "v_edge"
    elif not ne:
        tr_state = "inner_corner"
    else:
        tr_state = "solid"

    # 3. Bottom-Left Quadrant
    if not s and not w:
        bl_state = "outer_corner"
    elif not s and w:
        bl_state = "h_edge"
    elif s and not w:
        bl_state = "v_edge"
    elif not sw:
        bl_state = "inner_corner"
    else:
        bl_state = "solid"

    # 4. Bottom-Right Quadrant
    if not s and not e:
        br_state = "outer_corner"
    elif not s and e:
        br_state = "h_edge"
    elif s and not e:
        br_state = "v_edge"
    elif not se:
        br_state = "inner_corner"
    else:
        br_state = "solid"

    render_quadrant(canvas, theme, 0, 0, tl_state, tile_size, rng)
    render_quadrant(canvas, theme, 1, 0, tr_state, tile_size, rng)
    render_quadrant(canvas, theme, 0, 1, bl_state, tile_size, rng)
    render_quadrant(canvas, theme, 1, 1, br_state, tile_size, rng)

    return canvas.image


def get_all_47_blob_neighbors() -> List[Dict[str, int]]:
    """
    Returns the mathematically canonical list of all 47 unique 8-neighbor
    configurations for standard autotiling engines, sorted deterministically.
    """
    configs = []
    # Enumerate all valid neighbor combinations
    for n in [0, 1]:
        for s in [0, 1]:
            for e in [0, 1]:
                for w in [0, 1]:
                    ne_opts = [0, 1] if (n and e) else [0]
                    nw_opts = [0, 1] if (n and w) else [0]
                    se_opts = [0, 1] if (s and e) else [0]
                    sw_opts = [0, 1] if (s and w) else [0]
                    for ne in ne_opts:
                        for nw in nw_opts:
                            for se in se_opts:
                                for sw in sw_opts:
                                    configs.append({
                                        "N": n, "S": s, "E": e, "W": w,
                                        "NE": ne, "NW": nw, "SE": se, "SW": sw
                                    })

    # Sort order: group by connectivity degree (solid center down to island)
    def sort_key(cfg: Dict[str, int]) -> Tuple:
        cardinals = cfg["N"] + cfg["S"] + cfg["E"] + cfg["W"]
        diagonals = cfg["NE"] + cfg["NW"] + cfg["SE"] + cfg["SW"]
        return (-cardinals, -diagonals, cfg["N"], cfg["S"], cfg["E"], cfg["W"])

    configs.sort(key=sort_key)
    return configs


def build_blob47_sheet(
    tile_size: int = 16,
    theme_name: str = "grass_dirt",
    custom_theme: Optional[Dict[str, str]] = None,
) -> Tuple[Image.Image, Dict[str, Any]]:
    """
    Constructs a complete 47-Blob Autotile Sheet (8 columns x 6 rows = 48 tiles).
    Includes Godot 4.x peering bits metadata and collision polygons.
    """
    theme = get_tileset_theme(theme_name, custom_theme)
    configs = get_all_47_blob_neighbors()

    columns = 8
    rows = 6
    sheet_w = tile_size * columns
    sheet_h = tile_size * rows
    composite = Image.new("RGBA", (sheet_w, sheet_h), (0, 0, 0, 0))

    metadata: Dict[str, Any] = {
        "system": "blob_47",
        "theme": theme.name,
        "tile_size": tile_size,
        "columns": columns,
        "rows": rows,
        "sheet_width": sheet_w,
        "sheet_height": sheet_h,
        "total_tiles": 48,
        "tiles": [],
    }

    half = tile_size / 2

    for idx in range(48):
        col = idx % columns
        row = idx // columns
        x_pos = col * tile_size
        y_pos = row * tile_size

        if idx < len(configs):
            cfg = configs[idx]
            tile_img = draw_blob47_tile(tile_size, theme, cfg)
        else:
            # 48th tile: decorative alternate / empty
            cfg = {"N": 0, "S": 0, "E": 0, "W": 0, "NE": 0, "NW": 0, "SE": 0, "SW": 0}
            tile_img = draw_blob47_tile(tile_size, theme, cfg)

        composite.paste(tile_img, (x_pos, y_pos))

        # Godot 4 Terrains peering bits
        godot_bits = {}
        if cfg.get("E"):
            godot_bits["right_side"] = 0
        if cfg.get("SE"):
            godot_bits["bottom_right_corner"] = 0
        if cfg.get("S"):
            godot_bits["bottom_side"] = 0
        if cfg.get("SW"):
            godot_bits["bottom_left_corner"] = 0
        if cfg.get("W"):
            godot_bits["left_side"] = 0
        if cfg.get("NW"):
            godot_bits["top_left_corner"] = 0
        if cfg.get("N"):
            godot_bits["top_side"] = 0
        if cfg.get("NE"):
            godot_bits["top_right_corner"] = 0

        # Collision polygon: centered relative to tile center
        collision_polygon = [
            [-half, -half],
            [half, -half],
            [half, half],
            [-half, half]
        ]

        metadata["tiles"].append({
            "index": idx,
            "col": col,
            "row": row,
            "x": x_pos,
            "y": y_pos,
            "neighbors": cfg,
            "godot_peering_bits": godot_bits,
            "collision_polygon": collision_polygon,
            "solid": True,
        })

    return composite, metadata


# ============================================================================
# 16-WANG AUTOTILE SYSTEM (4-Neighbor Cardinal Grid: 4x4 = 16 Tiles)
# ============================================================================

def build_wang16_sheet(
    tile_size: int = 16,
    theme_name: str = "grass_dirt",
    custom_theme: Optional[Dict[str, str]] = None,
) -> Tuple[Image.Image, Dict[str, Any]]:
    """
    Constructs a 16-tile Wang Autotile Sheet (4 columns x 4 rows).
    Covers all 2^4 = 16 cardinal combinations (North, South, East, West).
    """
    theme = get_tileset_theme(theme_name, custom_theme)
    columns = 4
    rows = 4
    sheet_w = tile_size * columns
    sheet_h = tile_size * rows
    composite = Image.new("RGBA", (sheet_w, sheet_h), (0, 0, 0, 0))

    metadata: Dict[str, Any] = {
        "system": "wang_16",
        "theme": theme.name,
        "tile_size": tile_size,
        "columns": columns,
        "rows": rows,
        "sheet_width": sheet_w,
        "sheet_height": sheet_h,
        "total_tiles": 16,
        "tiles": [],
    }

    half = tile_size / 2

    # Enumerate all 16 cardinal bitmasks (bit 0=N, 1=S, 2=E, 3=W)
    for idx in range(16):
        n = (idx >> 0) & 1
        s = (idx >> 1) & 1
        e = (idx >> 2) & 1
        w = (idx >> 3) & 1
        cfg = {"N": n, "S": s, "E": e, "W": w, "NE": n and e, "NW": n and w, "SE": s and e, "SW": s and w}

        col = idx % columns
        row = idx // columns
        x_pos = col * tile_size
        y_pos = row * tile_size

        tile_img = draw_blob47_tile(tile_size, theme, cfg)
        composite.paste(tile_img, (x_pos, y_pos))

        godot_bits = {}
        if e: godot_bits["right_side"] = 0
        if s: godot_bits["bottom_side"] = 0
        if w: godot_bits["left_side"] = 0
        if n: godot_bits["top_side"] = 0

        metadata["tiles"].append({
            "index": idx,
            "col": col,
            "row": row,
            "x": x_pos,
            "y": y_pos,
            "neighbors": cfg,
            "godot_peering_bits": godot_bits,
            "collision_polygon": [[-half, -half], [half, -half], [half, half], [-half, half]],
            "solid": True,
        })

    return composite, metadata


# ============================================================================
# 3x3 (+ ISLAND) PLATFORM AUTOTILE SHEET (Classic 4x3 = 12 Tiles)
# ============================================================================

def draw_autotile_cell(
    tile_size: int,
    theme: TilesetTheme,
    tile_type: str,
    seed: int = 0,
) -> Image.Image:
    """Draws an individual tile for a 3x3 autotile grid using deterministic cluster rendering."""
    cell_seed = (int(seed) ^ zlib.crc32(tile_type.encode("utf-8"))) & 0xFFFFFFFF
    rng = random.Random(cell_seed)
    mapping = {
        "top-left":     {"N": 0, "S": 1, "E": 1, "W": 0, "SE": 1},
        "top":          {"N": 0, "S": 1, "E": 1, "W": 1, "SE": 1, "SW": 1},
        "top-right":    {"N": 0, "S": 1, "E": 0, "W": 1, "SW": 1},
        "left":         {"N": 1, "S": 1, "E": 1, "W": 0, "NE": 1, "SE": 1},
        "center":       {"N": 1, "S": 1, "E": 1, "W": 1, "NE": 1, "NW": 1, "SE": 1, "SW": 1},
        "right":        {"N": 1, "S": 1, "E": 0, "W": 1, "NW": 1, "SW": 1},
        "bottom-left":  {"N": 1, "S": 0, "E": 1, "W": 0, "NE": 1},
        "bottom":       {"N": 1, "S": 0, "E": 1, "W": 1, "NE": 1, "NW": 1},
        "bottom-right": {"N": 1, "S": 0, "E": 0, "W": 1, "NW": 1},
        "island":       {"N": 0, "S": 0, "E": 0, "W": 0},
    }
    cfg = mapping.get(tile_type, mapping["center"])
    return draw_blob47_tile(tile_size, theme, cfg, rng=rng)


def build_autotile_4x3_sheet(
    tile_size: int = 16,
    theme_name: str = "grass_dirt",
    seed: int = 0,
    custom_theme: Optional[Dict[str, str]] = None,
) -> Tuple[Image.Image, Dict[str, Any]]:
    """Construct a 4x3 sheet containing a 3x3 perimeter and island column."""
    if isinstance(tile_size, bool) or not isinstance(tile_size, int) or tile_size < 8 or tile_size > 128:
        raise ValueError("tile_size must be an integer between 8 and 128.")
    if custom_theme is None and theme_name not in DEFAULT_THEMES:
        raise ValueError(
            f"Unknown tileset theme '{theme_name}'. Available: {', '.join(DEFAULT_THEMES)}"
        )
    if isinstance(seed, bool) or not isinstance(seed, int) or seed < 0 or seed > 2**32 - 1:
        raise ValueError("seed must be an integer between 0 and 4294967295.")

    theme = get_tileset_theme(theme_name, custom_theme)
    sheet_w = tile_size * 4
    sheet_h = tile_size * 3
    grid = [
        ["top-left", "top", "top-right", "island"],
        ["left", "center", "right", "island"],
        ["bottom-left", "bottom", "bottom-right", "island"],
    ]
    composite = Image.new("RGBA", (sheet_w, sheet_h), (0, 0, 0, 0))
    metadata: Dict[str, Any] = {
        "layout": "4x3",
        "system": "autotile_3x3",
        "tile_size": tile_size,
        "tile_count": 12,
        "columns": 4,
        "rows": 3,
        "sheet_width": sheet_w,
        "sheet_height": sheet_h,
        "theme": theme.name,
        "seed": seed,
        "total_tiles": 12,
        "tiles": [],
    }

    half = tile_size / 2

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
                "collision_polygon": [[-half, -half], [half, -half], [half, half], [-half, half]],
            })

    return composite, metadata


def build_autotile_3x3_sheet(
    tile_size: int = 16,
    theme_name: str = "grass_dirt",
    seed: int = 0,
    custom_theme: Optional[Dict[str, str]] = None,
) -> Tuple[Image.Image, Dict[str, Any]]:
    """Backward-compatible alias for the 4x3 sheet (3x3 perimeter + island column)."""
    return build_autotile_4x3_sheet(tile_size, theme_name, seed=seed, custom_theme=custom_theme)


# ============================================================================
# UNIFIED TILESET GENERATION SUITE
# ============================================================================

def generate_tileset_suite(
    system: str = "blob_47",  # "blob_47", "wang_16", "autotile_3x3", "autotile_4x3"
    tile_size: int = 16,
    theme_name: str = "grass_dirt",
    seed: int = 0,
    custom_theme: Optional[Dict[str, str]] = None,
) -> Tuple[Image.Image, Dict[str, Any]]:
    """
    Unified entry point for generating game-ready tilesets.
    Supports 47-blob (8x6), 16-wang (4x4), and 4x3/3x3 platform (4x3).
    """
    if system == "blob_47":
        return build_blob47_sheet(tile_size=tile_size, theme_name=theme_name, custom_theme=custom_theme)
    elif system == "wang_16":
        return build_wang16_sheet(tile_size=tile_size, theme_name=theme_name, custom_theme=custom_theme)
    else:
        return build_autotile_4x3_sheet(tile_size=tile_size, theme_name=theme_name, seed=seed, custom_theme=custom_theme)
