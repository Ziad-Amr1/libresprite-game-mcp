"""
Village Square Environment Generator
=====================================
Applies ALL learned Art Bible rules to generate a fresh top-down village square scene.

Scene layout (512 x 320 px):
  ┌─────────────────────────────────────────────────┐
  │ [Upper Grass Meadow + Ancient Oak]              │
  │                                                 │
  │ [Cliff Drop-off running left→right @ y=96]      │
  │                                                 │
  │ [Village Square: cobblestone plaza + well]      │
  │   Buildings implied by walls at east/west       │
  │   Path to south gate                            │
  │                                                 │
  │ [Lower Meadow: trees, bushes, ground flora]     │
  └─────────────────────────────────────────────────┘

Applied Learning Layer rules:
  - Rule: Warm Umber Outline & Shadow Unification (#311512)
  - Rule: Decoupled Shadow Decal Architecture (135° cast)
  - Rule: Ecological Vegetation Placement (soil/grass not stone)
  - Rule: Vegetation Structural Taxonomy (tree ≠ bush ≠ shrub)
  - Rule: Cobblestone Mortar Logic & Micro-Stippling
  - Rule: Scalloped Foliage Eaves & Cliff Overhang Shading
  - Rule: Terrain Value Compression & Base Dominance
  - Rule: Blade Cluster Morphology & Root Contact Shading
  - Rule: Integer-Multiplied 32x32 Top-Down Proportions
  - Rule: Directional Sunlight Angle & Roof Beveling
  - Art Bible Rule 1: Pixel Clusters (no orphan pixels)
  - Art Bible Rule 3: Hue Shifting in Color Ramps
  - Art Bible Rule 4: Selective Outlining (Sel-Out)
"""

from __future__ import annotations

import math
from pathlib import Path
from PIL import Image, ImageDraw

WORKSPACE_ROOT = Path(__file__).resolve().parent.parent.parent

from libresprite_game_mcp.core.palettes import hex_to_rgba
from libresprite_game_mcp.generators.organic_vegetation_engine import (
    generate_anatomical_oak_tree,
    generate_columnar_tree,
    generate_dense_low_bush,
    generate_multi_stem_shrub,
    generate_wall_crevice_flora,
    generate_stone_wall_section,
    PALETTE_BARK,
    PALETTE_FOLIAGE,
    PALETTE_STONE,
)

# ── Shared palette (harmonised with TX reference tilesets) ────────────────────
C = {
    # Grass tones (from Art Bible Muted Olive & Ochre rule)
    "grass_hi":      hex_to_rgba("#888930"),
    "grass_mid":     hex_to_rgba("#787b21"),
    "grass_shadow":  hex_to_rgba("#686b1a"),
    "grass_deep":    hex_to_rgba("#595c17"),

    # Stone paving tones (from TX Tileset Stone Ground study)
    "stone_glint":   hex_to_rgba("#98968e"),
    "stone_hi":      hex_to_rgba("#8e8c81"),
    "stone_base":    hex_to_rgba("#878579"),
    "stone_shadow":  hex_to_rgba("#7b766e"),
    "stone_mortar":  hex_to_rgba("#645e52"),
    "stone_contact": hex_to_rgba("#311512"),

    # Soil / loam (garden beds, pathway verges)
    "soil_hi":       hex_to_rgba("#7b5c2a"),
    "soil_mid":      hex_to_rgba("#654b1a"),
    "soil_dark":     hex_to_rgba("#452e11"),
    "soil_deep":     hex_to_rgba("#311512"),

    # Water (central well interior)
    "water_hi":      hex_to_rgba("#5ba3c9"),
    "water_mid":     hex_to_rgba("#3d7ea6"),
    "water_dark":    hex_to_rgba("#235f80"),

    # Roof / building tile warm sandstone
    "roof_hi":       hex_to_rgba("#c8a46a"),
    "roof_mid":      hex_to_rgba("#a8844a"),
    "roof_shadow":   hex_to_rgba("#7c5e32"),
    "roof_deep":     hex_to_rgba("#5a3f1e"),

    # Universal shadow decal (Art Bible rule: Warm Umber #311512)
    "shadow_decal":  (49, 21, 18, 110),
    "shadow_core":   (35, 15, 12, 170),

    # UI / annotation
    "white":         hex_to_rgba("#f1f5f9"),
    "black":         hex_to_rgba("#0d0d0d"),
}


# ── Helpers ────────────────────────────────────────────────────────────────────

def _tile_fill(scene: Image.Image, tile: Image.Image, x0: int, y0: int, x1: int, y1: int):
    """Tile a source image across a rectangle on the scene."""
    tw, th = tile.width, tile.height
    for ty in range(y0, y1, th):
        for tx in range(x0, x1, tw):
            scene.alpha_composite(tile, (tx, ty))


def _draw_well(draw: ImageDraw.ImageDraw, cx: int, cy: int):
    """
    Draw a top-down stone well (24x24 footprint).
    - Outer ring: dark stone; inner ring: mid stone; water: blue.
    - 2-pixel rope attachment at top; bucket implied by dark shadow pixel.
    """
    r_out = 10
    r_in  = 6
    # Outer wall shadow (contact shadow to south-east)
    draw.ellipse([cx - r_out + 2, cy - r_out + 3, cx + r_out + 2, cy + r_out + 3],
                 fill=C["stone_contact"])
    # Outer stone ring
    draw.ellipse([cx - r_out, cy - r_out, cx + r_out, cy + r_out],
                 fill=C["stone_base"], outline=C["stone_mortar"])
    # Inner water surface
    draw.ellipse([cx - r_in, cy - r_in, cx + r_in, cy + r_in],
                 fill=C["water_mid"])
    # Water highlight (top-left arc)
    draw.arc([cx - r_in, cy - r_in, cx + r_in, cy + r_in],
             start=200, end=310, fill=C["water_hi"], width=2)
    # Rope attachment posts (2 px each side)
    draw.rectangle([cx - 1, cy - r_out - 5, cx + 1, cy - r_out], fill=C["stone_hi"])
    # Rope
    draw.line([(cx - 6, cy - r_out - 4), (cx + 6, cy - r_out - 4)],
              fill=C["soil_mid"], width=1)
    # Bucket (small dark square hanging below rope)
    draw.rectangle([cx - 2, cy - r_out - 9, cx + 2, cy - r_out - 5],
                   fill=C["stone_shadow"], outline=C["stone_mortar"])


def _draw_stone_path_cell(draw: ImageDraw.ImageDraw, x: int, y: int, w: int = 32, h: int = 32):
    """
    Draw a single cobblestone paving cell.
    - Base: stone_base
    - 4 offset cobbles with mortar crevices between them (Art Bible: Cobblestone Mortar Logic)
    - Highlight on top-left of each cobble; shadow on bottom-right
    - Micro-stippling for texture
    """
    # Base fill
    draw.rectangle([x, y, x + w - 1, y + h - 1], fill=C["stone_base"])

    # Mortar grid lines (1 px dark lines dividing into 2×2 cobbles)
    half_w = w // 2
    half_h = h // 2
    draw.line([(x + half_w, y + 1), (x + half_w, y + h - 2)], fill=C["stone_mortar"], width=1)
    draw.line([(x + 1, y + half_h), (x + w - 2, y + half_h)], fill=C["stone_mortar"], width=1)

    # Individual cobble shading
    cobbles = [
        (x + 2,         y + 2,         x + half_w - 2, y + half_h - 2),
        (x + half_w + 2, y + 2,        x + w - 2,      y + half_h - 2),
        (x + 2,         y + half_h + 2, x + half_w - 2, y + h - 2),
        (x + half_w + 2, y + half_h + 2, x + w - 2,    y + h - 2),
    ]
    for cx, cy_c, ex, ey in cobbles:
        # Top-left specular glint pixel
        draw.point((cx, cy_c), fill=C["stone_glint"])
        # Bottom-right shadow cluster (2 px)
        draw.line([(ex - 1, ey - 1), (ex, ey)], fill=C["stone_shadow"])

    # Micro-stipple: single mid-tone pixel per cobble (organic variation)
    mids = [
        (x + half_w // 2,     y + half_h // 2),
        (x + half_w + half_w // 2, y + half_h // 2),
        (x + half_w // 2,     y + half_h + half_h // 2),
        (x + half_w + half_w // 2, y + half_h + half_h // 2),
    ]
    for mx, my in mids:
        draw.point((mx, my), fill=C["stone_hi"])


def _draw_grass_cell(draw: ImageDraw.ImageDraw, x: int, y: int, w: int = 32, h: int = 32,
                     blade_density: int = 6):
    """
    Draw a grass terrain cell.
    - Base fill: grass_mid
    - Irregular blade clusters (2–3 px tall) at top (Art Bible: Blade Cluster Morphology)
    - Hue-shifted highlight on exposed blade tips
    - Root contact shadow at blade base
    """
    import random
    rng = random.Random(x * 1000 + y)
    draw.rectangle([x, y, x + w - 1, y + h - 1], fill=C["grass_mid"])

    # Scattered blade clusters
    for _ in range(blade_density):
        bx = rng.randint(x + 2, x + w - 3)
        by = rng.randint(y + 4, y + h - 6)
        height = rng.randint(2, 4)
        # Blade tip: highlight
        draw.point((bx, by - height), fill=C["grass_hi"])
        # Blade body: mid
        draw.line([(bx, by - height + 1), (bx, by)], fill=C["grass_mid"])
        # Root shadow
        draw.point((bx, by + 1), fill=C["grass_shadow"])

    # Cluster shadow fringe at bottom of cell (depth cue)
    draw.line([(x, y + h - 2), (x + w - 1, y + h - 2)], fill=C["grass_shadow"])
    draw.line([(x, y + h - 1), (x + w - 1, y + h - 1)], fill=C["grass_deep"])


def _draw_cliff_row(draw: ImageDraw.ImageDraw, x0: int, x1: int, y: int):
    """
    Draw a horizontal cliff edge row (Art Bible: Scalloped Foliage Eaves).
    - Top 2 px: grass overhang with scalloped eave droplets
    - Mid 4 px: cliff rock face with strata highlights
    - Bottom 2 px: cast shadow onto terrain below
    """
    # Grass overhang top cap
    draw.line([(x0, y), (x1, y)], fill=C["grass_mid"])
    draw.line([(x0, y + 1), (x1, y + 1)], fill=C["grass_shadow"])

    # Scalloped eave droplets every ~8 px (organic)
    for ex in range(x0 + 4, x1 - 4, 8):
        draw.point((ex, y + 2), fill=C["grass_deep"])
        draw.point((ex + 1, y + 2), fill=C["grass_deep"])

    # Rock face strata
    draw.line([(x0, y + 3), (x1, y + 3)], fill=C["stone_hi"])
    draw.line([(x0, y + 4), (x1, y + 4)], fill=C["stone_base"])
    draw.line([(x0, y + 5), (x1, y + 5)], fill=C["stone_shadow"])
    draw.line([(x0, y + 6), (x1, y + 6)], fill=C["stone_mortar"])

    # Base cast shadow onto terrain below (Warm Umber — Art Bible Rule)
    for px in range(x0, x1, 2):
        draw.point((px, y + 7), fill=(49, 21, 18, 90))


def _draw_building_wall(draw: ImageDraw.ImageDraw,
                         x: int, y: int, w: int, h: int,
                         side: str = "left"):
    """
    Draw a simple implied building wall section (top-down oblique view).
    - Warm sandstone facade with hue-shifted shadow side
    - Window openings (dark interior)
    - Coping cap at top
    """
    # Main facade
    draw.rectangle([x, y, x + w - 1, y + h - 1], fill=C["roof_mid"])

    # Directional shading: left side gets highlight, right gets shadow
    if side == "left":
        draw.line([(x, y), (x, y + h - 1)], fill=C["roof_hi"])
        draw.line([(x + w - 1, y), (x + w - 1, y + h - 1)], fill=C["roof_shadow"])
    else:
        draw.line([(x, y), (x, y + h - 1)], fill=C["roof_shadow"])
        draw.line([(x + w - 1, y), (x + w - 1, y + h - 1)], fill=C["roof_hi"])

    # Coping cap row
    draw.rectangle([x, y, x + w - 1, y + 3], fill=C["stone_hi"])
    draw.line([(x, y), (x + w - 1, y)], fill=C["stone_glint"])

    # Window openings (every 24 px horizontally)
    for wx in range(x + 8, x + w - 8, 24):
        ww, wh = 8, 10
        wy = y + h // 2 - wh // 2
        draw.rectangle([wx, wy, wx + ww, wy + wh], fill=C["water_dark"])
        draw.line([(wx, wy), (wx + ww, wy)], fill=C["stone_glint"])

    # Base contact shadow strip
    draw.line([(x, y + h), (x + w - 1, y + h)], fill=C["stone_contact"])


# ── Main Scene Builder ─────────────────────────────────────────────────────────

def build_village_square_scene(output_path: Path) -> Image.Image:
    """
    Build a 512 × 320 px top-down village square environment scene.
    Applies every stored Learning Layer rule and Art Bible principle.
    """
    SW, SH = 512, 320
    scene = Image.new("RGBA", (SW, SH), C["grass_mid"])
    draw = ImageDraw.Draw(scene)

    # ── Load reference tilesets ────────────────────────────────────────────────
    ref_dir = WORKSPACE_ROOT / "game_assets/references/test_pack/Texture"
    grass_ref  = Image.open(ref_dir / "TX Tileset Grass.png").convert("RGBA")
    stone_ref  = Image.open(ref_dir / "TX Tileset Stone Ground.png").convert("RGBA")
    plant_ref  = Image.open(ref_dir / "TX Plant.png").convert("RGBA")

    # ── Generate organic vegetation assets ────────────────────────────────────
    oak_data   = generate_anatomical_oak_tree()
    oak_tree   = oak_data["sprite"]
    oak_shadow = oak_data["shadow"]

    col_data   = generate_columnar_tree()
    col_tree   = col_data["sprite"]
    col_shadow = col_data["shadow"]

    bush_a = generate_dense_low_bush()
    bush_b = generate_dense_low_bush()
    shrub  = generate_multi_stem_shrub()
    crack  = generate_wall_crevice_flora()
    wall_s = generate_stone_wall_section()

    # ── LAYER 1: BASE GRASS TERRAIN ───────────────────────────────────────────
    # Fill the whole scene with procedural grass cells (32 × 32 grid)
    for gy in range(0, SH, 32):
        for gx in range(0, SW, 32):
            _draw_grass_cell(draw, gx, gy)

    # Overlay reference grass tile for variety on selected cells
    ref_grass_tile = grass_ref.crop((0, 0, 32, 32))
    variety_cells = [
        (0,0),(3,0),(7,0),(11,0),(14,0),
        (1,1),(5,1),(9,1),(13,1),
        (0,2),(4,2),(8,2),(12,2),
        (2,3),(6,3),(10,3),
    ]
    for cx, cy in variety_cells:
        scene.alpha_composite(ref_grass_tile, (cx * 32, cy * 32))

    # ── LAYER 2: SOIL GARDEN BEDS (upper terrace) ─────────────────────────────
    # Garden bed A — left side, for the oak's root environment
    draw.rounded_rectangle([16, 16, 100, 72], radius=6,
                            fill=C["soil_mid"], outline=C["soil_dark"], width=2)
    for fy in range(24, 68, 10):
        draw.line([(20, fy), (96, fy)], fill=C["soil_hi"])

    # Garden bed B — right side, decorative flowers
    draw.rounded_rectangle([412, 16, 496, 72], radius=6,
                            fill=C["soil_mid"], outline=C["soil_dark"], width=2)
    for fy in range(24, 68, 10):
        draw.line([(416, fy), (492, fy)], fill=C["soil_hi"])

    # ── LAYER 3: CLIFF DROP-OFF @ y=96 ───────────────────────────────────────
    # Natural cliff running full width, separating upper meadow from village square
    # Grass eave overhang at top; rock strata below; warm umber shadow at base
    _draw_cliff_row(draw, 0, SW, y=94)

    # ── LAYER 4: VILLAGE SQUARE COBBLESTONE PLAZA (y=112 to y=224) ───────────
    # 12 × 4 grid of cobblestone cells (384 × 128 px), centred horizontally
    plaza_x0, plaza_y0 = 64, 112
    plaza_x1, plaza_y1 = 448, 240
    for py in range(plaza_y0, plaza_y1, 32):
        for px in range(plaza_x0, plaza_x1, 32):
            _draw_stone_path_cell(draw, px, py)

    # Outer border highlight on plaza edge (Art Bible: Sel-Out rule)
    draw.rectangle([plaza_x0 - 1, plaza_y0 - 1, plaza_x1, plaza_y1],
                   outline=C["stone_mortar"], width=1)

    # ── LAYER 5: BUILDING WALLS at plaza edges ────────────────────────────────
    # West building facade
    _draw_building_wall(draw, 0, 112, 64, 128, side="right")
    # East building facade
    _draw_building_wall(draw, 448, 112, 64, 128, side="left")

    # ── LAYER 6: VERTICAL STONE BOUNDARY WALLS (upper terrace border) ─────────
    # Wall running across the terrace edge at y=72..112
    for wx in range(0, SW, 32):
        scene.alpha_composite(wall_s, (wx, 72))

    # Wall-crack flora in mortar joints (ecological: wall seams not bare stone)
    for wx in range(32, SW, 64):
        scene.alpha_composite(crack, (wx, 88))

    # ── LAYER 7: PATHS & STAIRS ───────────────────────────────────────────────
    # North entrance path (from cliff to plaza top)
    for py in range(96, plaza_y0, 8):
        draw.line([(240, py), (272, py)], fill=C["stone_base"])

    # South exit path (from plaza bottom through lower meadow)
    path_cells = [(7, 7), (7, 8), (8, 8), (8, 9)]
    ref_stone_tile = stone_ref.crop((32, 32, 64, 64))
    for pcx, pcy in path_cells:
        scene.alpha_composite(ref_stone_tile, (pcx * 32, pcy * 32))

    # Stair tiles (reference tileset) bridging cliff at centre
    stair = stone_ref.crop((128, 192, 160, 240))
    scene.alpha_composite(stair, (240, 90))

    # ── LAYER 8: CENTRAL WELL ─────────────────────────────────────────────────
    # Placed at centre of plaza (ecological: stone environment is correct for a well)
    well_cx, well_cy = SW // 2, (plaza_y0 + plaza_y1) // 2
    _draw_well(draw, well_cx, well_cy)

    # ── LAYER 9: DECOUPLED SHADOW PASS (135° top-left sunlight) ──────────────
    # Shadows are rendered as a separate composited layer, cast SE
    shadow_layer = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
    d_sh = ImageDraw.Draw(shadow_layer)

    # Oak tree shadow (large, bottom-right of canopy)
    shadow_layer.alpha_composite(oak_shadow, (8, 0))

    # Columnar tree shadows (SE lean)
    shadow_layer.alpha_composite(col_shadow, (430, 240))
    shadow_layer.alpha_composite(col_shadow, (22, 240))

    # Bush contact shadows
    for bx, by in [(128, 95), (370, 95), (68, 236), (440, 236), (200, 236), (300, 236)]:
        d_sh.ellipse([bx - 14, by - 4, bx + 14, by + 6], fill=C["shadow_decal"])

    # Well shadow (falls SE from well centre)
    d_sh.ellipse([well_cx + 4, well_cy + 4, well_cx + 20, well_cy + 16],
                 fill=C["shadow_core"])

    # Building wall base shadows (contact strip, Art Bible Rule)
    d_sh.rectangle([0, 238, 64, 242], fill=C["shadow_decal"])
    d_sh.rectangle([448, 238, SW, 242], fill=C["shadow_decal"])

    scene.alpha_composite(shadow_layer, (0, 0))

    # ── LAYER 10: VEGETATION PASS (ecology-first placement) ───────────────────
    # Rule: Trees ONLY in soil beds or grass — never on stone paving.
    # Rule: Bushes along wall bases, verges, and cliff edges.
    # Rule: Ground flora in tilled soil or roadside verges.

    # 1. ANCIENT OAK — rooted in left garden soil bed
    scene.alpha_composite(oak_tree, (0, -20))

    # 2. COLUMNAR BORDER TREES — framing the lower south corners (grass, not plaza)
    scene.alpha_composite(col_tree, (430, 240))
    scene.alpha_composite(col_tree, (10, 240))

    # 3. DENSE BUSHES — at the cliff face base and plaza border verges (grass, not stone)
    scene.alpha_composite(bush_a, (120, 88))   # Left of cliff centre, at verge
    scene.alpha_composite(bush_b, (350, 88))   # Right of cliff centre
    scene.alpha_composite(bush_a, (60, 230))   # Lower meadow, SW corner
    scene.alpha_composite(bush_b, (430, 230))  # Lower meadow, SE corner
    scene.alpha_composite(bush_a, (192, 230))  # South of plaza, grass verge
    scene.alpha_composite(bush_b, (290, 230))  # South of plaza, grass verge

    # 4. MULTI-STEM SHRUBS — upper terrace near right garden bed
    scene.alpha_composite(shrub, (410, 20))
    scene.alpha_composite(shrub, (460, 30))

    # 5. HEDGE from plant reference — along upper wall
    hedge = plant_ref.crop((224, 192, 288, 256))
    scene.alpha_composite(hedge, (200, 16))
    scene.alpha_composite(hedge, (264, 16))

    # 6. GROUND FLORA in garden soil beds (Art Bible: 1–2 px root anchors)
    flora_tile = plant_ref.crop((0, 160, 32, 192))
    for fx, fy in [(20, 24), (50, 36), (70, 24), (416, 24), (450, 36), (470, 24)]:
        scene.alpha_composite(flora_tile, (fx, fy))

    # 7. PLANT REFERENCE TILES — scattered natural meadow vegetation (lower meadow)
    small_plant = plant_ref.crop((0, 128, 32, 160))
    meadow_flora = [(30, 266), (90, 285), (170, 270), (380, 285), (460, 270)]
    for fx, fy in meadow_flora:
        scene.alpha_composite(small_plant, (fx, fy))

    # ── Save outputs ──────────────────────────────────────────────────────────
    output_path.parent.mkdir(parents=True, exist_ok=True)
    scene.save(output_path)
    print(f"[Village Square] Saved: {output_path}")

    # 2× zoom for pixel-level inspection (NEAREST = no blurring)
    z2 = scene.resize((SW * 2, SH * 2), Image.Resampling.NEAREST)
    z2_path = output_path.parent / (output_path.stem + "_2x.png")
    z2.save(z2_path)
    print(f"[Village Square] Saved 2x: {z2_path}")

    # 4× zoom for extreme pixel inspection
    z4 = scene.resize((SW * 4, SH * 4), Image.Resampling.NEAREST)
    z4_path = output_path.parent / (output_path.stem + "_4x.png")
    z4.save(z4_path)
    print(f"[Village Square] Saved 4x: {z4_path}")

    return scene


if __name__ == "__main__":
    out = WORKSPACE_ROOT / "game_assets/environments"
    build_village_square_scene(out / "village_square_scene.png")
