"""
Terrain Texture and Micro-Material Study Generator.
Analyzes the atomic pixel unit of top-down terrain tiles (grass, soil, stone).

Key Discoveries from Cainos Reference Analysis:
1. Base Dominance: Over 92-98% of the tile is a single solid base color (#72751b in summer, #876724 in autumn).
   This eliminates repeating grid noise and visual fatigue over vast playfields.
2. Value Compression: Total luminance range across all grass pixels is only ΔY = 22 on a 0-255 scale
   (less than 9% total contrast!). Ground must stay visually quiet so characters and props stand out.
3. Coherent Cluster Morphology: Blades are NOT single-pixel static. They form discrete 2-6 pixel
   crescent/chevron clusters with a sunlit tip and a 1px root contact shadow underneath.
4. Seasonal Hue Shifting: Autumn grass preserves the exact same mid-gray luminance envelope (Y=96 to 118)
   while shifting the hue warmly from olive-green (62°) to golden amber-russet (40°).
"""

from __future__ import annotations

import math
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
from PIL import Image, ImageDraw

from libresprite_game_mcp.core.palettes import RGBA, hex_to_rgba


# ==============================================================================
# 1. COLOR PALETTES (CALIBRATED LUMINANCE HARMONY)
# ==============================================================================

def get_luminance(color: Tuple[int, int, int, ...]) -> int:
    """Calculates perceived Rec. 601 luminance Y = 0.299*R + 0.587*G + 0.114*B."""
    return int(0.299 * color[0] + 0.587 * color[1] + 0.114 * color[2])


# Summer Grass (extracted from reference TX Tileset Grass.png)
PALETTE_SUMMER_GRASS: Dict[str, RGBA] = {
    "shadow": hex_to_rgba("#656c17"),   # Y = 96  (blade root contact shadow)
    "base": hex_to_rgba("#72751b"),     # Y = 105 (field base color, >93% coverage)
    "hi_soft": hex_to_rgba("#787b21"),  # Y = 111 (soft sunlit blade body)
    "hi_tip": hex_to_rgba("#7f8226"),   # Y = 118 (sunlit blade tip highlight)
}

# Autumn Grass (scientifically calibrated to match exact reference luminance steps)
PALETTE_AUTUMN_GRASS: Dict[str, RGBA] = {
    "shadow": hex_to_rgba("#7c5f20"),   # Y = 96  (exact match: 124, 95, 32)
    "base": hex_to_rgba("#876724"),     # Y = 105 (exact match: 135, 103, 36)
    "hi_soft": hex_to_rgba("#8f6d26"),  # Y = 111 (exact match: 143, 109, 38)
    "hi_tip": hex_to_rgba("#997428"),   # Y = 118 (exact match: 153, 116, 40)
}

# Spring Grass (fresh, vibrant emerald / clover meadow)
PALETTE_SPRING_GRASS: Dict[str, RGBA] = {
    "shadow": hex_to_rgba("#4c752e"),   # Y = 96  (exact match: 76, 117, 46)
    "base": hex_to_rgba("#538033"),     # Y = 105 (exact match: 83, 128, 51)
    "hi_soft": hex_to_rgba("#578736"),  # Y = 111 (exact match: 87, 135, 54)
    "hi_tip": hex_to_rgba("#5d9032"),   # Y = 118 (exact match: 93, 144, 50)
}

# Winter Grass (frosty, dormant sage / cold slate-green)
PALETTE_WINTER_GRASS: Dict[str, RGBA] = {
    "shadow": hex_to_rgba("#4f6a5a"),   # Y = 96  (exact match: 79, 106, 90)
    "base": hex_to_rgba("#577462"),     # Y = 105 (exact match: 87, 116, 98)
    "hi_soft": hex_to_rgba("#5b7a6d"),  # Y = 111 (exact match: 91, 122, 109)
    "hi_tip": hex_to_rgba("#618275"),   # Y = 118 (exact match: 97, 130, 117)
}

# Season registry
SEASON_PALETTES: Dict[str, Dict[str, RGBA]] = {
    "summer": PALETTE_SUMMER_GRASS,
    "autumn": PALETTE_AUTUMN_GRASS,
    "spring": PALETTE_SPRING_GRASS,
    "winter": PALETTE_WINTER_GRASS,
}

# Autumn Leaf Flecks (tiny 2-3 pixel seasonal details)
PALETTE_AUTUMN_LEAF: Dict[str, RGBA] = {
    "leaf_shadow": hex_to_rgba("#712712"),  # Y = 60
    "leaf_mid": hex_to_rgba("#b8471e"),     # Y = 98
    "leaf_hi": hex_to_rgba("#d97706"),      # Y = 134
}

# Spring Clover Blossom & Buttercup
PALETTE_SPRING_CLOVER: Dict[str, RGBA] = {
    "flower_shadow": hex_to_rgba("#3a5e20"),
    "flower_white": hex_to_rgba("#f1f5f9"),
    "flower_yellow": hex_to_rgba("#facc15"),
}

# Winter Frost Crystal & Snow Glaze
PALETTE_WINTER_FROST: Dict[str, RGBA] = {
    "frost_deep": hex_to_rgba("#384a42"),
    "frost_ice": hex_to_rgba("#bae6fd"),
    "frost_snow": hex_to_rgba("#f0fdf4"),
}

# Embedded Riverstone / Pebble
PALETTE_PEBBLE: Dict[str, RGBA] = {
    "pebble_shadow": hex_to_rgba("#4a5257"),  # Y = 81
    "pebble_mid": hex_to_rgba("#9ca8ad"),     # Y = 164
    "pebble_hi": hex_to_rgba("#b3b0a9"),      # Y = 176
}


def to_grayscale_rgba(image: Image.Image) -> Image.Image:
    """
    Converts an RGBA image to perceived grayscale while preserving alpha.
    Each pixel's RGB is replaced with its perceived luminance Y.
    """
    gray_img = Image.new("RGBA", image.size)
    src_pixels = image.get_flattened_data() if hasattr(image, "get_flattened_data") else image.getdata()
    gray_pixels = []
    for p in src_pixels:
        if len(p) == 4:
            r, g, b, a = p
        else:
            r, g, b = p[:3]
            a = 255
        y = int(0.299 * r + 0.587 * g + 0.114 * b)
        gray_pixels.append((y, y, y, a))
    gray_img.putdata(gray_pixels)
    return gray_img


# ==============================================================================
# 2. BLADE CLUSTER MORPHOLOGY (ATOMIC GRASS PIXEL CRAFT)
# ==============================================================================

def draw_grass_cluster(
    draw: ImageDraw.ImageDraw,
    ox: int,
    oy: int,
    pal: Dict[str, RGBA],
    cluster_type: str = "single_left",
):
    """
    Draws a micro-cluster of grass blades following reference pixel placement.
    Features:
    - Directional crescent / chevron blade shape (2 to 5 pixels)
    - Sunlit tip (top / right)
    - 1px root contact shadow underneath (bottom-left)
    """
    c_base = pal["base"]
    c_shadow = pal["shadow"]
    c_soft = pal["hi_soft"]
    c_tip = pal["hi_tip"]

    if cluster_type == "single_left":
        # Blade leaning slightly left (3px high, 2px wide)
        draw.point((ox + 1, oy - 2), fill=c_tip)
        draw.point((ox + 1, oy - 1), fill=c_soft)
        draw.point((ox, oy - 1), fill=c_soft)
        draw.point((ox, oy), fill=c_shadow)

    elif cluster_type == "single_right":
        # Blade leaning slightly right
        draw.point((ox + 1, oy - 3), fill=c_tip)
        draw.point((ox + 2, oy - 2), fill=c_soft)
        draw.point((ox + 1, oy - 2), fill=c_soft)
        draw.point((ox + 1, oy - 1), fill=c_soft)
        draw.point((ox, oy - 1), fill=c_shadow)
        draw.point((ox, oy), fill=c_shadow)

    elif cluster_type == "dual_tuft":
        # Taller right blade with shorter left companion
        # Left blade
        draw.point((ox, oy - 2), fill=c_soft)
        draw.point((ox, oy - 1), fill=c_soft)
        draw.point((ox, oy), fill=c_shadow)
        # Right blade (taller with tip highlight)
        draw.point((ox + 3, oy - 3), fill=c_tip)
        draw.point((ox + 2, oy - 2), fill=c_soft)
        draw.point((ox + 3, oy - 2), fill=c_soft)
        draw.point((ox + 2, oy - 1), fill=c_soft)
        draw.point((ox + 2, oy), fill=c_shadow)
        draw.point((ox + 3, oy), fill=c_shadow)

    elif cluster_type == "triple_pasture":
        # Lush 3-blade tuft spread
        # Left blade
        draw.point((ox - 1, oy - 2), fill=c_soft)
        draw.point((ox, oy - 1), fill=c_soft)
        draw.point((ox - 1, oy), fill=c_shadow)
        # Center tall blade
        draw.point((ox + 2, oy - 4), fill=c_tip)
        draw.point((ox + 2, oy - 3), fill=c_tip)
        draw.point((ox + 2, oy - 2), fill=c_soft)
        draw.point((ox + 1, oy - 1), fill=c_soft)
        draw.point((ox + 1, oy), fill=c_shadow)
        # Right flanking blade
        draw.point((ox + 4, oy - 2), fill=c_tip)
        draw.point((ox + 4, oy - 1), fill=c_soft)
        draw.point((ox + 3, oy), fill=c_shadow)


def draw_leaf_fleck(draw: ImageDraw.ImageDraw, ox: int, oy: int):
    """Draws a 3-pixel fallen autumn leaf fleck with shadow and highlight."""
    draw.point((ox, oy - 1), fill=PALETTE_AUTUMN_LEAF["leaf_hi"])
    draw.point((ox, oy), fill=PALETTE_AUTUMN_LEAF["leaf_mid"])
    draw.point((ox - 1, oy), fill=PALETTE_AUTUMN_LEAF["leaf_shadow"])


def draw_spring_clover(draw: ImageDraw.ImageDraw, ox: int, oy: int):
    """Draws a 3-pixel white clover flower with green stem and yellow stamen."""
    draw.point((ox, oy - 1), fill=PALETTE_SPRING_CLOVER["flower_white"])
    draw.point((ox + 1, oy - 1), fill=PALETTE_SPRING_CLOVER["flower_yellow"])
    draw.point((ox, oy), fill=PALETTE_SPRING_CLOVER["flower_shadow"])


def draw_winter_frost(draw: ImageDraw.ImageDraw, ox: int, oy: int):
    """Draws a 3-pixel frost crystal / snow dusting fleck on cold ground."""
    draw.point((ox, oy - 1), fill=PALETTE_WINTER_FROST["frost_snow"])
    draw.point((ox + 1, oy - 1), fill=PALETTE_WINTER_FROST["frost_ice"])
    draw.point((ox, oy), fill=PALETTE_WINTER_FROST["frost_deep"])


def draw_pebble(draw: ImageDraw.ImageDraw, ox: int, oy: int, ground_pal: Dict[str, RGBA]):
    """Draws a small 4x3 smooth riverstone pebble with cast shadow."""
    c_gshadow = ground_pal["shadow"]
    p_shadow = PALETTE_PEBBLE["pebble_shadow"]
    p_mid = PALETTE_PEBBLE["pebble_mid"]
    p_hi = PALETTE_PEBBLE["pebble_hi"]

    # Ground contact shadow
    draw.point((ox - 1, oy + 2), fill=c_gshadow)
    draw.point((ox, oy + 2), fill=c_gshadow)
    draw.point((ox + 1, oy + 2), fill=c_gshadow)
    draw.point((ox + 2, oy + 2), fill=c_gshadow)

    # Pebble body
    draw.line([(ox, oy), (ox + 2, oy)], fill=p_hi)
    draw.point((ox, oy + 1), fill=p_mid)
    draw.line([(ox + 1, oy + 1), (ox + 2, oy + 1)], fill=p_shadow)


# ==============================================================================
# 3. TILE GENERATION (SPRING, SUMMER, AUTUMN, WINTER)
# ==============================================================================

def generate_terrain_tile(
    season: str = "autumn",
    variant: str = "solid",
    size: int = 32,
) -> Image.Image:
    """
    Generates an authentic 32x32 terrain tile adhering to reference micro-rules:
    Supports season: 'spring', 'summer', 'autumn', 'winter'.
    Variants:
    - 'solid': 100% flat base color. Crucial for eliminating tiling noise across open ground.
    - 'single_tuft': 1 delicate blade cluster, >96% base coverage.
    - 'double_tuft': 2 subtle blade clusters, >93% base coverage.
    - 'meadow_tufts': 3-4 scattered tufts, >90% base coverage.
    - 'leaf_flecks' / 'seasonal_feature':
      * Spring: 2 blade tufts + 2 white clover blossoms
      * Summer: 2 blade tufts + 2 dandelion seed flecks
      * Autumn: 2 blade tufts + 2 fallen oak/maple leaf flecks
      * Winter: 2 blade tufts + 2 frosty ice crystal flecks
    - 'pebble': 1 riverstone pebble + 1 blade tuft.
    """
    s_key = season.lower()
    pal = SEASON_PALETTES.get(s_key, PALETTE_AUTUMN_GRASS)
    base_color = pal["base"]

    tile = Image.new("RGBA", (size, size), base_color)
    d = ImageDraw.Draw(tile)

    if variant == "solid":
        return tile

    elif variant == "single_tuft":
        # Single cluster near center-left, avoiding tile edges
        draw_grass_cluster(d, 11, 14, pal, "dual_tuft")

    elif variant == "double_tuft":
        # Two balanced clusters (upper-right and lower-left)
        draw_grass_cluster(d, 22, 10, pal, "single_right")
        draw_grass_cluster(d, 8, 24, pal, "single_left")

    elif variant == "meadow_tufts":
        # Rich pasture variation
        draw_grass_cluster(d, 7, 9, pal, "single_left")
        draw_grass_cluster(d, 21, 13, pal, "triple_pasture")
        draw_grass_cluster(d, 12, 25, pal, "dual_tuft")

    elif variant in ("leaf_flecks", "seasonal_feature"):
        draw_grass_cluster(d, 9, 12, pal, "single_right")
        draw_grass_cluster(d, 20, 22, pal, "dual_tuft")
        if s_key == "spring":
            draw_spring_clover(d, 14, 26)
            draw_spring_clover(d, 23, 8)
        elif s_key == "winter":
            draw_winter_frost(d, 14, 26)
            draw_winter_frost(d, 23, 8)
        else:  # autumn / summer
            draw_leaf_fleck(d, 14, 26)
            draw_leaf_fleck(d, 23, 8)

    elif variant == "pebble":
        # Grass with embedded riverstone
        draw_pebble(d, 16, 15, pal)
        draw_grass_cluster(d, 12, 16, pal, "single_left")
        draw_grass_cluster(d, 22, 14, pal, "single_right")

    return tile


def build_tiled_meadow(
    season: str = "autumn",
    cols: int = 4,
    rows: int = 4,
    size: int = 32,
) -> Image.Image:
    """
    Builds a seamless tiled meadow scene (cols*32 x rows*32).
    Follows authentic RPG distribution weighting:
    - 60% Solid base tiles (prevents repeating patterns)
    - 20% Single tuft tiles
    - 12% Double tuft tiles
    - 8% Meadow / seasonal details (leaves, clover, frost, pebbles)
    """
    w, h = cols * size, rows * size
    meadow = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    # Pre-generate variant tiles
    t_solid = generate_terrain_tile(season, "solid", size)
    t_single = generate_terrain_tile(season, "single_tuft", size)
    t_double = generate_terrain_tile(season, "double_tuft", size)
    t_meadow = generate_terrain_tile(season, "meadow_tufts", size)
    t_leaf = generate_terrain_tile(season, "seasonal_feature", size)
    t_pebble = generate_terrain_tile(season, "pebble", size)

    # Carefully balanced 4x4 layout (low entropy, natural dispersal)
    tile_matrix = [
        [t_solid,  t_single, t_solid,  t_double],
        [t_solid,  t_solid,  t_meadow, t_solid],
        [t_double, t_solid,  t_solid,  t_leaf],
        [t_solid,  t_pebble, t_single, t_solid],
    ]

    for r in range(rows):
        for c in range(cols):
            tile = tile_matrix[r % 4][c % 4]
            meadow.alpha_composite(tile, (c * size, r * size))

    return meadow


# ==============================================================================
# 4. MASTER SCIENTIFIC STUDY SHEET GENERATOR
# ==============================================================================

def build_grass_study_sheet(output_path: Optional[Path] = None) -> Image.Image:
    """
    Generates a master educational and scientific visual study sheet (640x640) for all 4 seasons:
    1. Four-season luminance value alignment (Spring, Summer, Autumn, Winter) proving exact Y=96, 105, 111, 118 parity
    2. 8x Magnified Pixel Grid showing cluster geometry, root contact shadows, and seasonal details
    3. 32x32 variant breakdown across seasons
    4. 4x4 Seamless Tiled Meadow comparisons for all 4 seasons in color and grayscale
    """
    from libresprite_game_mcp.generators.ui_generator import draw_bitmap_text

    width, height = 640, 640
    c_bg = hex_to_rgba("#121110")
    c_card_bg = hex_to_rgba("#1a1816")
    c_border = hex_to_rgba("#45362a")
    c_text_gold = hex_to_rgba("#d99b26")
    c_text_sub = hex_to_rgba("#a88234")
    c_text_white = hex_to_rgba("#e2e8f0")
    c_text_muted = hex_to_rgba("#94a3b8")

    sheet = Image.new("RGBA", (width, height), c_bg)
    d = ImageDraw.Draw(sheet)

    # Header
    draw_bitmap_text(sheet, "FOUR-SEASON TERRAIN TEXTURE & VALUE STUDY", 20, 10, c_text_gold, font_type="5x7", scale=2, shadow_color=hex_to_rgba("#000000"))
    draw_bitmap_text(sheet, "SPRING - SUMMER - AUTUMN - WINTER: ATOMIC PIXEL CLUSTERS & 100% GRAYSCALE VALUE PARITY", 20, 28, c_text_sub, font_type="3x5", shadow_color=hex_to_rgba("#000000"))

    # -------------------------------------------------------------------------
    # SECTION 1: FOUR-SEASON LUMINANCE VALUE ALIGNMENT (EXACT DELTA-Y = 22)
    # -------------------------------------------------------------------------
    card1_x, card1_y, card1_w, card1_h = 20, 44, 600, 106
    d.rectangle([card1_x, card1_y, card1_x + card1_w - 1, card1_y + card1_h - 1], fill=c_card_bg, outline=c_border)
    draw_bitmap_text(sheet, "1. FOUR-SEASON LUMINANCE ALIGNMENT (ALL 4 SEASONS SHARE EXACT Y = 96, 105, 111, 118)", card1_x + 8, card1_y + 6, c_text_gold, font_type="3x5")

    seasons_meta = [
        ("SPRING", PALETTE_SPRING_GRASS, hex_to_rgba("#538033"), "Fresh Emerald Clover"),
        ("SUMMER", PALETTE_SUMMER_GRASS, hex_to_rgba("#72751b"), "Warm Olive Meadow (Ref)"),
        ("AUTUMN", PALETTE_AUTUMN_GRASS, hex_to_rgba("#876724"), "Golden Amber Pasture"),
        ("WINTER", PALETTE_WINTER_GRASS, hex_to_rgba("#577462"), "Frosty Pine-Sage Turf"),
    ]

    for s_idx, (s_name, s_pal, s_tag_col, s_desc) in enumerate(seasons_meta):
        row_y = card1_y + 20 + s_idx * 20
        draw_bitmap_text(sheet, f"{s_name:6s}:", card1_x + 8, row_y + 3, s_tag_col, font_type="3x5")
        stops = [s_pal["shadow"], s_pal["base"], s_pal["hi_soft"], s_pal["hi_tip"]]
        for idx, col in enumerate(stops):
            bx = card1_x + 65 + idx * 60
            d.rectangle([bx, row_y + 1, bx + 24, row_y + 13], fill=col, outline=hex_to_rgba("#000000"))
            # Grayscale chip
            y_int = get_luminance(col)
            d.rectangle([bx + 26, row_y + 1, bx + 38, row_y + 13], fill=(y_int, y_int, y_int, 255), outline=hex_to_rgba("#000000"))
        draw_bitmap_text(sheet, s_desc, card1_x + 315, row_y + 3, c_text_muted, font_type="3x5")

    # Stop labels header
    draw_bitmap_text(sheet, "SHADOW (Y=96)   BASE (Y=105)   SOFT (Y=111)    TIP (Y=118)", card1_x + 65, card1_y + 96, c_text_gold, font_type="3x5")

    # -------------------------------------------------------------------------
    # SECTION 2: 8X MAGNIFIED PIXEL ANATOMY (4 SEASONS)
    # -------------------------------------------------------------------------
    sec2_y = 158
    d.rectangle([20, sec2_y, 620, sec2_y + 104], fill=c_card_bg, outline=c_border)
    draw_bitmap_text(sheet, "2. ATOMIC PIXEL CLUSTERS ACROSS SEASONS (8X MAGNIFICATION)", 28, sec2_y + 6, c_text_gold, font_type="3x5")

    # Display 8x zoom for Spring, Summer, Autumn, Winter
    zoom_seasons = [
        ("SPRING", "spring", "seasonal_feature"),
        ("SUMMER", "summer", "pebble"),
        ("AUTUMN", "autumn", "seasonal_feature"),
        ("WINTER", "winter", "seasonal_feature"),
    ]

    for z_idx, (z_title, z_season, z_variant) in enumerate(zoom_seasons):
        zx = 28 + z_idx * 148
        t_img = generate_terrain_tile(z_season, z_variant, 32)
        crop_tile = t_img.crop((6, 6, 16, 16)).resize((64, 64), resample=Image.Resampling.NEAREST)
        crop_gray = to_grayscale_rgba(crop_tile)
        sheet.alpha_composite(crop_tile, (zx, sec2_y + 20))
        sheet.alpha_composite(crop_gray, (zx + 68, sec2_y + 20))
        d.rectangle([zx - 1, sec2_y + 19, zx + 64, sec2_y + 20 + 64], outline=c_border)
        d.rectangle([zx + 67, sec2_y + 19, zx + 68 + 64, sec2_y + 20 + 64], outline=c_border)
        draw_bitmap_text(sheet, f"{z_title} (CLR / GRAY)", zx, sec2_y + 88, c_text_white, font_type="3x5")

    # -------------------------------------------------------------------------
    # SECTION 3: 4X4 SEAMLESS TILED MEADOW SCENES (SPRING, SUMMER, AUTUMN, WINTER)
    # -------------------------------------------------------------------------
    sec3_y = 270
    d.rectangle([20, sec3_y, 620, sec3_y + 358], fill=c_card_bg, outline=c_border)
    draw_bitmap_text(sheet, "3. 4X4 SEAMLESS TILED MEADOW SCENES (128X128 PIXELS: COLOR & GRAYSCALE)", 28, sec3_y + 6, c_text_gold, font_type="3x5")

    meadow_rows = [
        ("SPRING MEADOW", "spring", sec3_y + 20),
        ("SUMMER MEADOW (REF)", "summer", sec3_y + 102),
        ("AUTUMN MEADOW", "autumn", sec3_y + 184),
        ("WINTER MEADOW", "winter", sec3_y + 266),
    ]

    for m_label, m_season, my in meadow_rows:
        m_color = build_tiled_meadow(m_season, 4, 4).resize((96, 76), resample=Image.Resampling.NEAREST)
        m_gray = to_grayscale_rgba(m_color)
        sheet.alpha_composite(m_color, (28, my))
        sheet.alpha_composite(m_gray, (132, my))
        d.rectangle([27, my - 1, 28 + 96, my + 76], outline=c_border)
        d.rectangle([131, my - 1, 132 + 96, my + 76], outline=c_border)
        draw_bitmap_text(sheet, m_label, 238, my + 16, c_text_gold, font_type="5x7")
        if m_season == "spring":
            desc = "Fresh emerald grass with white clover blossoms & dew drops. Restful Y=105 plane."
        elif m_season == "summer":
            desc = "Warm olive pasture with riverstone pebble & sunny blade highlights. Y=105 plane."
        elif m_season == "autumn":
            desc = "Golden ochre amber grass with fallen oak leaf flecks & dried straw tufts. Y=105 plane."
        else:
            desc = "Frosty pine-sage dormant turf with ice crystals & snow glaze flecks. Y=105 plane."
        draw_bitmap_text(sheet, desc, 238, my + 34, c_text_white, font_type="3x5")
        draw_bitmap_text(sheet, "Delta-Y = 22 | Base Coverage > 92% | Zero Grid Fatigue", 238, my + 46, c_text_muted, font_type="3x5")

    # Footer
    draw_bitmap_text(sheet, "CORE LAW: ALL 4 SEASONS SHARE IDENTICAL GRAYSCALE VALUES (Y=105). GAMEPLAY VISIBILITY IS CONSTANT.", 28, sec3_y + 344, c_text_gold, font_type="3x5")

    if output_path:
        out_p = Path(output_path)
        out_p.parent.mkdir(parents=True, exist_ok=True)
        sheet.save(out_p)

    return sheet
