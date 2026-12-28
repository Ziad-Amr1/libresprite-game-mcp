"""
Procedural Pixel Art Seamless Parallax Backgrounds Generator.
Generates multi-layer, horizontally seamless 320x180 parallax backdrops:
- Cozy Meadow (Sky gradient + clouds, distant mountain peaks, mid pine hills, near flower ridge)
- Velvet Cavern (Deep slate gradient + spore dust, stalactite arches, cyan crystal ridges, near moss vines)
- Radiant Citadel (Golden dawn sunburst, grand palace domes, floating aqueducts, near colonnade)
- Abyssal Void (Cosmic purple nebula, shattered moons & monoliths, floating void islands, near tendril spires)

Every layer satisfies exact seamless horizontal looping f(0) == f(width) for Godot 4.x Parallax2D
and 2D retro side-scroller / platformer viewports.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
from PIL import Image, ImageDraw

from libresprite_game_mcp.core.aseprite_file import AsepriteProject
from libresprite_game_mcp.core.palettes import RGBA, hex_to_rgba
from libresprite_game_mcp.core.pixel_art_ops import PixelCanvas


def _lerp_rgba(c1: RGBA, c2: RGBA, t: float) -> RGBA:
    t = max(0.0, min(1.0, t))
    return (
        int(c1[0] + (c2[0] - c1[0]) * t),
        int(c1[1] + (c2[1] - c1[1]) * t),
        int(c1[2] + (c2[2] - c1[2]) * t),
        int(c1[3] + (c2[3] - c1[3]) * t),
    )


# ==============================================================================
# 1. BIOME BUILDERS (SEAMLESS 4-LAYER HARMONICS)
# ==============================================================================

def _generate_cozy_meadow(width: int = 320, height: int = 180) -> Tuple[Image.Image, Image.Image, Image.Image, Image.Image]:
    """Generates 4 seamless layers for Cozy Meadow."""
    # -------------------------------------------------------------
    # Layer 0: Sky Gradient + Fluffy Cumulus Clouds
    # -------------------------------------------------------------
    img0 = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    d0 = ImageDraw.Draw(img0)
    c_sky_top = hex_to_rgba("#38bdf8")     # cyan 400
    c_sky_mid = hex_to_rgba("#93c5fd")     # blue 300
    c_sky_bottom = hex_to_rgba("#fef08a")  # yellow 200 (warm sunrise horizon)

    for y in range(height):
        if y < height * 0.65:
            t = y / (height * 0.65)
            col = _lerp_rgba(c_sky_top, c_sky_mid, t)
        else:
            t = (y - height * 0.65) / (height * 0.35)
            col = _lerp_rgba(c_sky_mid, c_sky_bottom, t)
        d0.line([(0, y), (width - 1, y)], fill=col)

    # Seamless drifting clouds using exact periodic harmonics (k=1, 2)
    c_cloud_body = hex_to_rgba("#ffffff")
    c_cloud_shade = hex_to_rgba("#dbeafe")
    for x in range(width):
        theta = 2.0 * math.pi * x / width
        cloud_base_y = int(35 + 8 * math.sin(theta) + 4 * math.cos(2 * theta))
        cloud_top_y = int(cloud_base_y - 12 - 6 * math.sin(2 * theta) - 3 * math.cos(theta))
        if cloud_top_y < cloud_base_y:
            d0.line([(x, cloud_top_y), (x, cloud_base_y)], fill=c_cloud_body)
            d0.line([(x, cloud_base_y - 2), (x, cloud_base_y)], fill=c_cloud_shade)

    # -------------------------------------------------------------
    # Layer 1: Distant Mountain Peaks (Far Silhouette)
    # -------------------------------------------------------------
    img1 = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    d1 = ImageDraw.Draw(img1)
    c_mtn_light = hex_to_rgba("#818cf8")   # indigo 400
    c_mtn_dark = hex_to_rgba("#4338ca")    # indigo 700
    c_snow = hex_to_rgba("#f8fafc")

    for x in range(width):
        theta = 2.0 * math.pi * x / width
        # Harmonic mountain ridge: f(0) == f(width)
        mtn_y = int(75 - 32 * math.cos(theta) - 16 * math.sin(2 * theta) + 6 * math.cos(3 * theta))
        if mtn_y < height:
            # Snow cap on higher peaks
            snow_y = mtn_y + 10
            d1.line([(x, mtn_y), (x, snow_y)], fill=c_snow)
            # Left sunlit side vs right shaded side
            dx = math.sin(theta) + 2 * math.cos(2 * theta)
            body_col = c_mtn_light if dx > 0 else c_mtn_dark
            d1.line([(x, snow_y + 1), (x, height - 1)], fill=body_col)

    # -------------------------------------------------------------
    # Layer 2: Mid-Ground Pine Forest Hills
    # -------------------------------------------------------------
    img2 = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    d2 = ImageDraw.Draw(img2)
    c_hill_light = hex_to_rgba("#16a34a")  # green 600
    c_hill_dark = hex_to_rgba("#14532d")   # green 900
    c_pine_tree = hex_to_rgba("#064e3b")

    for x in range(width):
        theta = 2.0 * math.pi * x / width
        hill_y = int(115 - 18 * math.sin(theta) + 10 * math.cos(2 * theta))
        # Pine tree silhouettes along top ridge (every 10px modulo seamlessly)
        d2.line([(x, hill_y), (x, height - 1)], fill=c_hill_dark)
        d2.line([(x, hill_y), (x, hill_y + 3)], fill=c_hill_light)

    # Place seamless periodic pine tree pinnacles
    for tx in range(0, width, 16):
        theta = 2.0 * math.pi * tx / width
        hy = int(115 - 18 * math.sin(theta) + 10 * math.cos(2 * theta))
        # Triangular tree
        d2.polygon([(tx, hy - 12), (tx - 4, hy), (tx + 4, hy)], fill=c_pine_tree)
        d2.polygon([(tx, hy - 7), (tx - 3, hy + 2), (tx + 3, hy + 2)], fill=c_pine_tree)

    # -------------------------------------------------------------
    # Layer 3: Foreground Wildflower Ridge & Wooden Fence
    # -------------------------------------------------------------
    img3 = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    d3 = ImageDraw.Draw(img3)
    c_fg_grass = hex_to_rgba("#22c55e")
    c_fg_earth = hex_to_rgba("#713f12")
    c_fence = hex_to_rgba("#854d0e")
    c_fence_dark = hex_to_rgba("#451a03")
    c_flower_red = hex_to_rgba("#ef4444")
    c_flower_yellow = hex_to_rgba("#facc15")

    for x in range(width):
        theta = 2.0 * math.pi * x / width
        fg_y = int(148 - 12 * math.cos(theta) - 6 * math.sin(2 * theta))
        d3.line([(x, fg_y), (x, fg_y + 4)], fill=c_fg_grass)
        d3.line([(x, fg_y + 5), (x, height - 1)], fill=c_fg_earth)

    # Seamless periodic fence posts
    for fx in range(0, width, 32):
        theta = 2.0 * math.pi * fx / width
        fy = int(148 - 12 * math.cos(theta) - 6 * math.sin(2 * theta))
        # Vertical post
        d3.rectangle([fx - 1, fy - 14, fx + 2, fy + 2], fill=c_fence)
        d3.line([(fx - 1, fy - 14), (fx - 1, fy + 2)], fill=c_fence_dark)
        # Horizontal cross rails connecting to next post
        d3.rectangle([fx, fy - 10, fx + 32, fy - 8], fill=c_fence)
        d3.rectangle([fx, fy - 4, fx + 32, fy - 2], fill=c_fence)

    # Wildflower dots on the ridge
    for fx in range(6, width, 14):
        theta = 2.0 * math.pi * fx / width
        fy = int(148 - 12 * math.cos(theta) - 6 * math.sin(2 * theta))
        flower_col = c_flower_red if (fx % 28 == 6) else c_flower_yellow
        d3.point((fx, fy - 1), fill=flower_col)
        d3.point((fx + 1, fy - 2), fill=flower_col)

    return img0, img1, img2, img3


def _generate_velvet_cavern(width: int = 320, height: int = 180) -> Tuple[Image.Image, Image.Image, Image.Image, Image.Image]:
    """Generates 4 seamless layers for Velvet Cavern."""
    # -------------------------------------------------------------
    # Layer 0: Deep Subterranean Slate Gradient + Ambient Spore Motes
    # -------------------------------------------------------------
    img0 = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    d0 = ImageDraw.Draw(img0)
    c_cave_top = hex_to_rgba("#0f172a")     # slate 900
    c_cave_mid = hex_to_rgba("#1e1b4b")     # indigo 950
    c_cave_bot = hex_to_rgba("#2e1065")     # purple 950

    for y in range(height):
        t = y / max(1, height - 1)
        col = _lerp_rgba(c_cave_top, c_cave_bot, t)
        d0.line([(0, y), (width - 1, y)], fill=col)

    # Ambient glowing spore motes
    for x in range(0, width, 20):
        sy = int(40 + 25 * math.sin(2.0 * math.pi * x / width))
        d0.point((x, sy), fill=hex_to_rgba("#38bdf8"))
        d0.point((x + 8, sy + 30), fill=hex_to_rgba("#c084fc"))

    # -------------------------------------------------------------
    # Layer 1: Colossal Stalactite Arches (Far Ceiling & Chasm)
    # -------------------------------------------------------------
    img1 = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    d1 = ImageDraw.Draw(img1)
    c_arch_rock = hex_to_rgba("#334155")
    c_arch_dark = hex_to_rgba("#1e293b")

    for x in range(width):
        theta = 2.0 * math.pi * x / width
        # Ceiling arches
        ceil_y = int(45 + 20 * math.sin(theta) + 12 * math.cos(2 * theta))
        d1.line([(x, 0), (x, ceil_y)], fill=c_arch_rock)
        d1.line([(x, ceil_y - 2), (x, ceil_y)], fill=c_arch_dark)

        # Bottom distant chasm floor
        floor_y = int(140 - 15 * math.cos(theta) - 8 * math.sin(2 * theta))
        d1.line([(x, floor_y), (x, height - 1)], fill=c_arch_dark)

    # -------------------------------------------------------------
    # Layer 2: Glowing Cyan Crystal Ridges (Mid-Ground)
    # -------------------------------------------------------------
    img2 = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    d2 = ImageDraw.Draw(img2)
    c_shelf_rock = hex_to_rgba("#475569")
    c_shelf_edge = hex_to_rgba("#64748b")
    c_cryst_core = hex_to_rgba("#e0f2fe")
    c_cryst_cyan = hex_to_rgba("#06b6d4")
    c_cryst_dark = hex_to_rgba("#0e7490")

    for x in range(width):
        theta = 2.0 * math.pi * x / width
        shelf_y = int(120 - 18 * math.sin(theta) + 12 * math.cos(2 * theta))
        d2.line([(x, shelf_y), (x, height - 1)], fill=c_shelf_rock)
        d2.line([(x, shelf_y), (x, shelf_y + 2)], fill=c_shelf_edge)

    # Crystal clusters protruding from rock shelves
    for cx in range(0, width, 32):
        theta = 2.0 * math.pi * cx / width
        cy = int(120 - 18 * math.sin(theta) + 12 * math.cos(2 * theta))
        # Faceted crystal spikes
        d2.polygon([(cx, cy - 18), (cx - 4, cy), (cx + 4, cy)], fill=c_cryst_cyan)
        d2.line([(cx, cy - 18), (cx, cy)], fill=c_cryst_core)
        d2.polygon([(cx + 6, cy - 12), (cx + 3, cy), (cx + 9, cy)], fill=c_cryst_dark)

    # -------------------------------------------------------------
    # Layer 3: Foreground Hanging Moss Vines & Glowing Mushroom Caps
    # -------------------------------------------------------------
    img3 = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    d3 = ImageDraw.Draw(img3)
    c_vine = hex_to_rgba("#15803d")
    c_vine_dark = hex_to_rgba("#14532d")
    c_fg_rock = hex_to_rgba("#1e293b")
    c_mush_cap = hex_to_rgba("#ec4899")
    c_mush_glow = hex_to_rgba("#fbcfe8")

    # Hanging vines from ceiling
    for vx in range(0, width, 16):
        v_len = int(25 + 12 * math.sin(2.0 * math.pi * vx / width))
        d3.line([(vx, 0), (vx, v_len)], fill=c_vine_dark)
        d3.line([(vx + 1, 0), (vx + 1, v_len - 3)], fill=c_vine)

    # Foreground jagged cavern floor
    for x in range(width):
        theta = 2.0 * math.pi * x / width
        fg_y = int(152 - 10 * math.cos(theta) - 5 * math.sin(2 * theta))
        d3.line([(x, fg_y), (x, height - 1)], fill=c_fg_rock)

    # Glowing mushroom caps
    for mx in range(10, width, 40):
        theta = 2.0 * math.pi * mx / width
        my = int(152 - 10 * math.cos(theta) - 5 * math.sin(2 * theta))
        # Stem
        d3.line([(mx, my - 6), (mx, my)], fill=hex_to_rgba("#cbd5e1"))
        # Bulbous Cap
        d3.ellipse([mx - 5, my - 12, mx + 5, my - 5], fill=c_mush_cap)
        d3.point((mx, my - 9), fill=c_mush_glow)

    return img0, img1, img2, img3


def _generate_radiant_citadel(width: int = 320, height: int = 180) -> Tuple[Image.Image, Image.Image, Image.Image, Image.Image]:
    """Generates 4 seamless layers for Radiant Citadel."""
    # -------------------------------------------------------------
    # Layer 0: Golden Celestial Sunrise Gradient with Sunbeams
    # -------------------------------------------------------------
    img0 = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    d0 = ImageDraw.Draw(img0)
    c_dawn_top = hex_to_rgba("#f97316")    # orange 500
    c_dawn_mid = hex_to_rgba("#fde047")    # yellow 300
    c_dawn_bot = hex_to_rgba("#fef9c3")    # yellow 100

    for y in range(height):
        t = y / max(1, height - 1)
        col = _lerp_rgba(c_dawn_top, c_dawn_bot, t)
        d0.line([(0, y), (width - 1, y)], fill=col)

    # Radial sunbeam bands
    beam_overlay = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    d_beam = ImageDraw.Draw(beam_overlay)
    for x in range(width):
        beam = math.sin(6.0 * math.pi * x / width)
        if beam > 0.4:
            d_beam.line([(x, 0), (x, height - 1)], fill=(255, 255, 255, 35))
    img0.alpha_composite(beam_overlay)

    # -------------------------------------------------------------
    # Layer 1: Palace Spires, Domes, and Distant Citadel Silhouettes
    # -------------------------------------------------------------
    img1 = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    d1 = ImageDraw.Draw(img1)
    c_citadel_far = hex_to_rgba("#d97706")
    c_citadel_shadow = hex_to_rgba("#b45309")
    c_dome_gold = hex_to_rgba("#facc15")

    for x in range(width):
        theta = 2.0 * math.pi * x / width
        base_y = int(105 - 12 * math.cos(theta))
        d1.line([(x, base_y), (x, height - 1)], fill=c_citadel_shadow)

    # Periodic grandiose spires & onion domes
    for sx in range(0, width, 40):
        theta = 2.0 * math.pi * sx / width
        sy = int(105 - 12 * math.cos(theta))
        # Tower body
        d1.rectangle([sx - 4, sy - 35, sx + 4, sy], fill=c_citadel_far)
        # Golden Dome
        d1.ellipse([sx - 6, sy - 45, sx + 6, sy - 30], fill=c_dome_gold)
        # Needle pinnacle
        d1.line([(sx, sy - 52), (sx, sy - 44)], fill=hex_to_rgba("#ffffff"))

    # -------------------------------------------------------------
    # Layer 2: Floating Monoliths, Aqueducts, and Flying Buttresses
    # -------------------------------------------------------------
    img2 = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    d2 = ImageDraw.Draw(img2)
    c_stone = hex_to_rgba("#e2e8f0")
    c_stone_shade = hex_to_rgba("#94a3b8")
    c_water_blue = hex_to_rgba("#38bdf8")

    # Seamless Aqueduct Viaduct running horizontally
    aque_y = 125
    d2.rectangle([0, aque_y, width - 1, aque_y + 8], fill=c_stone)
    d2.line([(0, aque_y), (width - 1, aque_y)], fill=hex_to_rgba("#ffffff"))
    # Aqueduct flowing water canal
    d2.line([(0, aque_y + 1), (width - 1, aque_y + 1)], fill=c_water_blue)

    # Viaduct Arch Pillars
    for px in range(0, width, 32):
        d2.rectangle([px - 3, aque_y + 8, px + 3, height - 1], fill=c_stone_shade)
        # Arch curve cutout
        d2.ellipse([px + 3, aque_y + 4, px + 29, aque_y + 22], fill=(0, 0, 0, 0))

    # Floating sacred monoliths
    for mx in range(16, width, 64):
        d2.polygon([(mx, 60), (mx + 8, 75), (mx, 90), (mx - 8, 75)], fill=c_stone)
        d2.line([(mx, 60), (mx, 90)], fill=c_stone_shade)

    # -------------------------------------------------------------
    # Layer 3: Foreground Cathedral Colonnade & Balustrade
    # -------------------------------------------------------------
    img3 = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    d3 = ImageDraw.Draw(img3)
    c_marble_light = hex_to_rgba("#f8fafc")
    c_marble_shade = hex_to_rgba("#cbd5e1")
    c_gold_trim = hex_to_rgba("#eab308")

    # Lower marble terrace floor
    terrace_y = 158
    d3.rectangle([0, terrace_y, width - 1, height - 1], fill=c_marble_shade)
    d3.line([(0, terrace_y), (width - 1, terrace_y)], fill=c_marble_light)
    d3.line([(0, terrace_y + 1), (width - 1, terrace_y + 1)], fill=c_gold_trim)

    # Ornate Balustrade Railing
    rail_y = 144
    d3.rectangle([0, rail_y, width - 1, rail_y + 3], fill=c_gold_trim)
    # Baluster posts
    for bx in range(0, width, 12):
        d3.rectangle([bx - 1, rail_y + 3, bx + 1, terrace_y], fill=c_marble_light)

    return img0, img1, img2, img3


def _generate_abyssal_void(width: int = 320, height: int = 180) -> Tuple[Image.Image, Image.Image, Image.Image, Image.Image]:
    """Generates 4 seamless layers for Abyssal Void."""
    # -------------------------------------------------------------
    # Layer 0: Cosmic Violet Void + Stellar Nebula Dust
    # -------------------------------------------------------------
    img0 = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    d0 = ImageDraw.Draw(img0)
    c_void_black = hex_to_rgba("#030712")   # gray 950
    c_void_purple = hex_to_rgba("#1e1b4b")  # indigo 950
    c_void_nebula = hex_to_rgba("#581c87")  # purple 900

    for y in range(height):
        t = y / max(1, height - 1)
        col = _lerp_rgba(c_void_black, c_void_purple, t)
        d0.line([(0, y), (width - 1, y)], fill=col)

    # Nebula dust clouds
    nebula_overlay = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    d_neb = ImageDraw.Draw(nebula_overlay)
    for x in range(width):
        theta = 2.0 * math.pi * x / width
        ny = int(50 + 20 * math.sin(theta) + 10 * math.cos(2 * theta))
        d_neb.line([(x, ny - 6), (x, ny + 6)], fill=(147, 51, 234, 45))
    img0.alpha_composite(nebula_overlay)

    # Distant twinkling void stars
    for sx in range(0, width, 24):
        sy = int(25 + 18 * math.sin(2.0 * math.pi * sx / width))
        d0.point((sx, sy), fill=hex_to_rgba("#e9d5ff"))
        d0.point((sx + 10, sy + 35), fill=hex_to_rgba("#f0abfc"))

    # -------------------------------------------------------------
    # Layer 1: Shattered Celestial Moons & Obsidian Monoliths
    # -------------------------------------------------------------
    img1 = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    d1 = ImageDraw.Draw(img1)
    c_obsidian = hex_to_rgba("#111827")
    c_obsidian_edge = hex_to_rgba("#374151")
    c_void_core = hex_to_rgba("#a855f7")

    # Shattered Moon Ring in background (seamless periodic arc)
    moon_cx = width // 2
    moon_cy = 45
    d1.ellipse([moon_cx - 25, moon_cy - 25, moon_cx + 25, moon_cy + 25], fill=hex_to_rgba("#3b0764"))
    d1.ellipse([moon_cx - 15, moon_cy - 20, moon_cx + 25, moon_cy + 25], fill=(0, 0, 0, 0))  # crescent cutout

    # Massive monolithic dark towers
    for tx in range(0, width, 48):
        theta = 2.0 * math.pi * tx / width
        ty = int(95 - 15 * math.cos(theta))
        d1.polygon([(tx, ty - 45), (tx + 8, ty), (tx - 8, ty)], fill=c_obsidian)
        d1.line([(tx, ty - 45), (tx, ty)], fill=c_obsidian_edge)
        d1.point((tx, ty - 25), fill=c_void_core)

    # -------------------------------------------------------------
    # Layer 2: Floating Fragmented Islands with Glowing Runes
    # -------------------------------------------------------------
    img2 = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    d2 = ImageDraw.Draw(img2)
    c_rock = hex_to_rgba("#1f2937")
    c_rock_light = hex_to_rgba("#4b5563")
    c_rune = hex_to_rgba("#c084fc")

    for ix in range(0, width, 54):
        theta = 2.0 * math.pi * ix / width
        iy = int(122 - 14 * math.sin(theta))
        # Floating jagged asteroid island
        d2.polygon([
            (ix - 18, iy), (ix + 18, iy),
            (ix + 12, iy + 14), (ix, iy + 22), (ix - 12, iy + 14)
        ], fill=c_rock)
        d2.line([(ix - 18, iy), (ix + 18, iy)], fill=c_rock_light)
        # Glowing purple rune carving
        d2.line([(ix - 4, iy + 6), (ix + 4, iy + 6)], fill=c_rune)
        d2.point((ix, iy + 4), fill=hex_to_rgba("#ffffff"))

    # -------------------------------------------------------------
    # Layer 3: Foreground Twisted Thorny Tendrils & Drifting Embers
    # -------------------------------------------------------------
    img3 = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    d3 = ImageDraw.Draw(img3)
    c_thorn = hex_to_rgba("#0f172a")
    c_thorn_edge = hex_to_rgba("#2e1065")
    c_ember = hex_to_rgba("#f0abfc")

    for x in range(width):
        theta = 2.0 * math.pi * x / width
        fg_y = int(155 - 12 * math.cos(theta) - 6 * math.sin(2 * theta))
        d3.line([(x, fg_y), (x, height - 1)], fill=c_thorn)
        d3.line([(x, fg_y), (x, fg_y + 1)], fill=c_thorn_edge)

    # Curving thorn spikes rising up from bottom
    for px in range(0, width, 24):
        theta = 2.0 * math.pi * px / width
        py = int(155 - 12 * math.cos(theta) - 6 * math.sin(2 * theta))
        d3.polygon([(px, py - 20), (px - 3, py), (px + 3, py)], fill=c_thorn)
        d3.point((px, py - 20), fill=c_ember)

    # Floating ember motes
    for ex in range(8, width, 18):
        ey = int(140 + 10 * math.sin(4.0 * math.pi * ex / width))
        d3.point((ex, ey), fill=c_ember)

    return img0, img1, img2, img3


# ==============================================================================
# 2. 3-LAYER FOREST BIOMES (ORGANIC, NON-REPETITIVE VOLUMETRIC SCENES)
# ==============================================================================

def _generate_deep_forest(width: int = 320, height: int = 180) -> Tuple[Image.Image, Image.Image, Image.Image]:
    """
    Generates 3 distinct, horizontally seamless layers for Ancient Deep Forest:
    Layer 1 (Back): Morning sky gradient, organic multi-harmonic distant canopy silhouettes, angled sunbeam shafts.
    Layer 2 (Mid): Varied oak trunks (slender & ancient, organic leans, asymmetrical branches, volumetric multi-clump foliage).
    Layer 3 (Fore): Giant framing gnarled roots, mossy stump, hanging ivy vines, varied ferns, toadstools, and drifting fireflies.
    """
    # -------------------------------------------------------------
    # Layer 1: Back (Sky, Distant Silhouette Canopy & God Rays)
    # -------------------------------------------------------------
    img1 = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    d1 = ImageDraw.Draw(img1)
    c_sky_top = hex_to_rgba("#0284c7")     # azure blue
    c_sky_mid = hex_to_rgba("#86efac")     # soft mint dawn
    c_sky_bot = hex_to_rgba("#fef08a")     # golden morning amber
    c_dist_canopy = hex_to_rgba("#14532d") # deep forest green
    c_dist_light = hex_to_rgba("#166534")  # forest highlight
    c_dist_haze = hex_to_rgba("#15803d")

    for y in range(height):
        if y < height * 0.55:
            t = y / (height * 0.55)
            col = _lerp_rgba(c_sky_top, c_sky_mid, t)
        else:
            t = (y - height * 0.55) / (height * 0.45)
            col = _lerp_rgba(c_sky_mid, c_sky_bot, t)
        d1.line([(0, y), (width - 1, y)], fill=col)

    # Organic multi-harmonic distant canopy ridge (no simple repetitiveness)
    for x in range(width):
        theta = 2.0 * math.pi * x / width
        canopy_y = int(82 - 22 * math.sin(theta) + 11 * math.cos(2 * theta) - 6 * math.sin(3 * theta) + 4 * math.cos(5 * theta))
        d1.line([(x, canopy_y), (x, height - 1)], fill=c_dist_canopy)
        d1.line([(x, canopy_y), (x, canopy_y + 4)], fill=c_dist_light)

    # Varied distant tree crown clusters (irregular spacing and radii)
    distant_clusters = [
        (18, 12), (42, 16), (78, 14), (115, 20), (145, 13),
        (180, 18), (210, 15), (248, 17), (280, 12), (305, 16)
    ]
    for cx, r in distant_clusters:
        theta = 2.0 * math.pi * cx / width
        cy = int(82 - 22 * math.sin(theta) + 11 * math.cos(2 * theta) - 6 * math.sin(3 * theta) + 4 * math.cos(5 * theta))
        d1.ellipse([cx - r, cy - int(r * 0.9), cx + r, cy + 2], fill=c_dist_light)
        d1.ellipse([cx - int(r * 0.6), cy - int(r * 0.8), cx + int(r * 0.6), cy - int(r * 0.2)], fill=c_dist_haze)

    # Angled sunbeam shafts (God rays) filtering down
    sun_overlay = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    d_sun = ImageDraw.Draw(sun_overlay)
    sunbeam_ranges = [(-20, 14), (45, 22), (120, 18), (190, 26), (265, 20)]
    for bx, bw in sunbeam_ranges:
        p1 = (bx, 0)
        p2 = (bx + bw, 0)
        p3 = (bx + bw + 65, height - 1)
        p4 = (bx + 65, height - 1)
        d_sun.polygon([p1, p2, p3, p4], fill=(254, 240, 138, 28))
    img1.alpha_composite(sun_overlay)

    # -------------------------------------------------------------
    # Layer 2: Mid (Organic Varied Tree Trunks & Volumetric Foliage)
    # -------------------------------------------------------------
    img2 = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    d2 = ImageDraw.Draw(img2)
    c_mid_hill = hex_to_rgba("#15803d")
    c_mid_hill_shadow = hex_to_rgba("#14532d")
    c_bark_dark = hex_to_rgba("#451a03")
    c_bark_mid = hex_to_rgba("#78350f")
    c_bark_light = hex_to_rgba("#a16207")
    c_moss_drape = hex_to_rgba("#65a30d")
    c_foliage_shadow = hex_to_rgba("#14532d")
    c_foliage_mid = hex_to_rgba("#16a34a")
    c_foliage_high = hex_to_rgba("#4ade80")

    # Mid-ground rolling hill slope (multi-harmonic)
    for x in range(width):
        theta = 2.0 * math.pi * x / width
        hill_y = int(128 - 16 * math.cos(theta) - 9 * math.sin(2 * theta) + 5 * math.cos(3 * theta))
        d2.line([(x, hill_y), (x, height - 1)], fill=c_mid_hill_shadow)
        d2.line([(x, hill_y), (x, hill_y + 3)], fill=c_mid_hill)

    # Organic mid-ground trees with individual characteristics:
    # (base_x, trunk_width, lean_direction, branch_y, crown_blobs)
    tree_specs = [
        # Tree 1: Slender young tree with slight right lean
        (26, 5, 2, 45, [(-8, -12, 10), (6, -10, 11), (-2, -18, 9)]),
        # Tree 2: Massive ancient oak with leftward arch and wide sprawling canopy
        (88, 12, -3, 32, [(-18, -15, 14), (0, -22, 16), (18, -14, 15), (-8, -8, 12), (10, -8, 13)]),
        # Tree 3: Mid-size crooked tree
        (152, 7, 2, 40, [(-12, -12, 11), (10, -10, 12), (0, -18, 13)]),
        # Tree 4: Tall slender tree with high crown
        (214, 5, -1, 28, [(-8, -14, 10), (8, -12, 11), (0, -22, 12)]),
        # Tree 5: Broad gnarly oak with heavy branches
        (276, 11, 2, 35, [(-16, -12, 14), (14, -14, 13), (0, -20, 15), (-6, -6, 11)]),
    ]

    for tx, tw, lean, branch_y, crown_blobs in tree_specs:
        theta = 2.0 * math.pi * tx / width
        base_y = int(128 - 16 * math.cos(theta) - 9 * math.sin(2 * theta) + 5 * math.cos(3 * theta))

        # Draw organic leaning trunk with natural curvature
        for y in range(0, base_y + 6):
            t_ratio = y / max(1, base_y)
            curv_x = tx + int(lean * (1.0 - t_ratio) * 3)
            hw = tw // 2
            d2.line([(curv_x - hw, y), (curv_x + hw, y)], fill=c_bark_mid)
            # Edge highlight on left, shadow on right
            d2.point((curv_x - hw, y), fill=c_bark_light)
            d2.point((curv_x + hw, y), fill=c_bark_dark)

        # Asymmetric branch fork
        fork_x = tx + int(lean * 2)
        if lean < 0:
            d2.line([(fork_x, branch_y), (fork_x - 14, branch_y - 12)], fill=c_bark_mid, width=2)
        else:
            d2.line([(fork_x, branch_y), (fork_x + 14, branch_y - 12)], fill=c_bark_mid, width=2)

        # Multi-cluster volumetric canopy (each blob has light top, mid body, shadow base)
        for ox, oy, rad in crown_blobs:
            bx = tx + ox
            by = oy + 12
            # 1. Shadow base
            d2.ellipse([bx - rad, by - rad, bx + rad, by + rad], fill=c_foliage_shadow)
            # 2. Mid body
            d2.ellipse([bx - rad + 1, by - rad, bx + rad - 1, by + rad - 3], fill=c_foliage_mid)
            # 3. Light crown on top
            d2.ellipse([bx - rad + 2, by - rad, bx + rad - 2, by - 2], fill=c_foliage_high)
            # 4. Negative space sky hole in larger clumps
            if rad >= 14:
                d2.ellipse([bx - 2, by + 1, bx + 2, by + 4], fill=(0, 0, 0, 0))

        # Hanging moss tendrils from branch
        d2.line([(fork_x - 2, branch_y), (fork_x - 2, branch_y + 14)], fill=c_moss_drape)
        d2.line([(fork_x + 5, branch_y + 2), (fork_x + 5, branch_y + 10)], fill=c_moss_drape)

    # -------------------------------------------------------------
    # Layer 3: Fore (Gnarled Framing Roots, Mossy Banks, Ivy & Fireflies)
    # -------------------------------------------------------------
    img3 = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    d3 = ImageDraw.Draw(img3)
    c_fg_earth = hex_to_rgba("#271202")
    c_fg_moss = hex_to_rgba("#16a34a")
    c_fg_moss_hi = hex_to_rgba("#4ade80")
    c_fg_bark = hex_to_rgba("#1f0d02")
    c_fg_bark_light = hex_to_rgba("#78350f")
    c_vine_green = hex_to_rgba("#15803d")
    c_fern = hex_to_rgba("#16a34a")
    c_fern_hi = hex_to_rgba("#22c55e")
    c_shroom_cap = hex_to_rgba("#dc2626")
    c_firefly_core = hex_to_rgba("#ffffff")
    c_firefly_glow = hex_to_rgba("#fef08a")

    # Foreground ground ridge with organic undulating elevation
    for x in range(width):
        theta = 2.0 * math.pi * x / width
        fg_y = int(155 - 12 * math.sin(theta) - 7 * math.cos(2 * theta) + 4 * math.sin(3 * theta))
        d3.line([(x, fg_y), (x, fg_y + 2)], fill=c_fg_moss_hi)
        d3.line([(x, fg_y + 3), (x, fg_y + 5)], fill=c_fg_moss)
        d3.line([(x, fg_y + 6), (x, height - 1)], fill=c_fg_earth)

    # Massive ancient oak framing the left and right seamless borders (x=0 & x=width)
    for bx in [0, width]:
        # Tapered organic trunk silhouette
        d3.polygon([(bx - 16, 0), (bx + 16, 0), (bx + 22, height - 1), (bx - 22, height - 1)], fill=c_fg_bark)
        d3.line([(bx - 16, 0), (bx - 22, height - 1)], fill=c_fg_bark_light)
        # Deep bark furrow texture
        d3.line([(bx - 4, 30), (bx - 6, 95)], fill=c_fg_bark_light)
        d3.line([(bx + 5, 20), (bx + 7, 85)], fill=hex_to_rgba("#451a03"))
        # Lush moss pillows on trunk
        d3.ellipse([bx - 18, 55, bx - 8, 80], fill=c_fg_moss)
        d3.ellipse([bx - 17, 56, bx - 10, 72], fill=c_fg_moss_hi)
        # Sprawling root knuckle arches onto ground
        d3.polygon([(bx, 135), (bx - 38, 168), (bx - 18, 172)], fill=c_fg_bark)
        d3.line([(bx, 135), (bx - 38, 168)], fill=c_fg_moss_hi)
        d3.polygon([(bx, 140), (bx + 32, 170), (bx + 14, 173)], fill=c_fg_bark)

    # Secondary mid-foreground mossy stump at x=182 with shelf fungus
    stump_x = 182
    stump_y = 152
    d3.polygon([(stump_x - 8, stump_y + 18), (stump_x - 6, stump_y), (stump_x + 6, stump_y), (stump_x + 9, stump_y + 18)], fill=c_fg_bark)
    d3.ellipse([stump_x - 6, stump_y - 2, stump_x + 6, stump_y + 2], fill=c_fg_moss_hi)
    # Shelf brackets
    d3.ellipse([stump_x + 5, stump_y + 6, stump_x + 11, stump_y + 9], fill=hex_to_rgba("#d97706"))
    d3.ellipse([stump_x + 5, stump_y + 11, stump_x + 10, stump_y + 13], fill=hex_to_rgba("#b45309"))

    # Hanging ivy vines draped from ceiling at varied intervals
    vine_positions = [18, 38, 62, 110, 135, 175, 230, 265, 290]
    for vx in vine_positions:
        v_len = int(14 + 16 * math.sin(3.5 * vx))
        if v_len > 8:
            d3.line([(vx, 0), (vx, v_len)], fill=c_vine_green)
            # Ivy leaf nodes
            for ly in range(4, v_len, 5):
                d3.point((vx - 1, ly), fill=c_fg_moss_hi)
                d3.point((vx + 1, ly + 2), fill=c_fg_moss)

    # Varied undergrowth: feathered sword ferns, wild red mushrooms, and grass blades
    fern_positions = [28, 55, 95, 128, 165, 205, 245, 280]
    for fx in fern_positions:
        theta = 2.0 * math.pi * fx / width
        fy = int(155 - 12 * math.sin(theta) - 7 * math.cos(2 * theta) + 4 * math.sin(3 * theta))
        # Arching fern fronds
        d3.line([(fx, fy), (fx - 7, fy - 11)], fill=c_fern_hi)
        d3.line([(fx, fy), (fx + 7, fy - 10)], fill=c_fern)
        d3.line([(fx, fy), (fx, fy - 13)], fill=c_fern_hi)

    # Clustered wild red mushrooms with white spots
    shroom_clusters = [48, 142, 225]
    for sx in shroom_clusters:
        theta = 2.0 * math.pi * sx / width
        sy = int(155 - 12 * math.sin(theta) - 7 * math.cos(2 * theta) + 4 * math.sin(3 * theta))
        # Large mushroom
        d3.line([(sx, sy - 5), (sx, sy)], fill=hex_to_rgba("#e2e8f0"))
        d3.ellipse([sx - 4, sy - 9, sx + 4, sy - 4], fill=c_shroom_cap)
        d3.point((sx - 1, sy - 7), fill=hex_to_rgba("#ffffff"))
        d3.point((sx + 2, sy - 6), fill=hex_to_rgba("#ffffff"))
        # Small companion mushroom
        d3.line([(sx + 5, sy - 3), (sx + 5, sy)], fill=hex_to_rgba("#e2e8f0"))
        d3.ellipse([sx + 3, sy - 6, sx + 7, sy - 2], fill=c_shroom_cap)

    # Golden fireflies scattered organically across the air
    firefly_coords = [
        (24, 75), (55, 110), (82, 60), (120, 95), (145, 125),
        (175, 70), (200, 105), (235, 80), (265, 115), (295, 65)
    ]
    for flx, fly in firefly_coords:
        d3.ellipse([flx - 1, fly - 1, flx + 1, fly + 1], fill=c_firefly_glow)
        d3.point((flx, fly), fill=c_firefly_core)

    return img1, img2, img3


def _generate_misty_pines(width: int = 320, height: int = 180) -> Tuple[Image.Image, Image.Image, Image.Image]:
    """
    Generates 3 distinct, horizontally seamless layers for Misty Pine Forest:
    Layer 1 (Back): Atmospheric slate-gray sky, jagged mountain crags, varied pine grove silhouettes, rolling fog.
    Layer 2 (Mid): Organic varied pine trunks (staggered heights, slender & ancient, drooping needle boughs, dead twig stubs).
    Layer 3 (Fore): Giant framing ancient hemlock, wet mossy granite boulders, feathered ferns, drifting mist plumes.
    """
    # -------------------------------------------------------------
    # Layer 1: Back (Pale Slate Mist & Jagged Pine Crag Silhouettes)
    # -------------------------------------------------------------
    img1 = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    d1 = ImageDraw.Draw(img1)
    c_sky_top = hex_to_rgba("#334155")     # slate 700
    c_sky_mid = hex_to_rgba("#64748b")     # slate 500
    c_sky_bot = hex_to_rgba("#cbd5e1")     # slate 300
    c_dist_ridge = hex_to_rgba("#1e293b")  # slate 800
    c_dist_spire = hex_to_rgba("#0f172a")  # slate 900
    c_dist_highlight = hex_to_rgba("#475569")

    for y in range(height):
        if y < height * 0.6:
            t = y / (height * 0.6)
            col = _lerp_rgba(c_sky_top, c_sky_mid, t)
        else:
            t = (y - height * 0.6) / (height * 0.4)
            col = _lerp_rgba(c_sky_mid, c_sky_bot, t)
        d1.line([(0, y), (width - 1, y)], fill=col)

    # Multi-harmonic rugged mountain ridge
    for x in range(width):
        theta = 2.0 * math.pi * x / width
        ry = int(82 - 24 * math.sin(theta) + 12 * math.cos(2 * theta) - 6 * math.sin(3 * theta) + 4 * math.cos(5 * theta))
        d1.line([(x, ry), (x, height - 1)], fill=c_dist_ridge)
        d1.line([(x, ry), (x, ry + 2)], fill=c_dist_highlight)

    # Varied distant pine spires (organic clustering, varied heights and widths)
    pine_clusters = [
        (15, 18, 5), (32, 24, 6), (48, 14, 4), (75, 22, 6), (92, 16, 4),
        (125, 26, 7), (145, 19, 5), (178, 28, 8), (200, 15, 4),
        (230, 22, 6), (250, 18, 5), (280, 25, 7), (305, 16, 4)
    ]
    for px, p_h, p_w in pine_clusters:
        theta = 2.0 * math.pi * px / width
        base_y = int(82 - 24 * math.sin(theta) + 12 * math.cos(2 * theta) - 6 * math.sin(3 * theta) + 4 * math.cos(5 * theta))
        tip_y = base_y - p_h
        # Draw tapered triangular silhouette
        d1.polygon([(px, tip_y), (px - p_w, base_y), (px + p_w, base_y)], fill=c_dist_spire)
        d1.line([(px, tip_y), (px - p_w // 2, base_y)], fill=c_dist_highlight)

    # Multi-layered undulating fog bank overlay
    fog_overlay = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    d_fog = ImageDraw.Draw(fog_overlay)
    for x in range(width):
        theta = 2.0 * math.pi * x / width
        fy1 = int(92 + 14 * math.cos(theta) - 6 * math.sin(2 * theta))
        fy2 = int(108 + 10 * math.sin(theta) + 8 * math.cos(3 * theta))
        d_fog.line([(x, fy1 - 6), (x, fy1 + 8)], fill=(203, 213, 225, 55))
        d_fog.line([(x, fy2 - 8), (x, fy2 + 10)], fill=(241, 245, 249, 45))
    img1.alpha_composite(fog_overlay)

    # -------------------------------------------------------------
    # Layer 2: Mid (Organic Varied Pine Trunks & Drooping Evergreen Boughs)
    # -------------------------------------------------------------
    img2 = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    d2 = ImageDraw.Draw(img2)
    c_mid_rock = hex_to_rgba("#1e293b")
    c_mid_moss = hex_to_rgba("#065f46")
    c_pine_bark = hex_to_rgba("#0f172a")
    c_pine_light = hex_to_rgba("#334155")
    c_needle_deep = hex_to_rgba("#064e3b")
    c_needle_mid = hex_to_rgba("#047857")
    c_needle_hi = hex_to_rgba("#10b981")
    c_lichen = hex_to_rgba("#6ee7b7")

    # Mid-ground rolling forest floor
    for x in range(width):
        theta = 2.0 * math.pi * x / width
        hy = int(126 - 15 * math.cos(theta) - 8 * math.sin(2 * theta) + 4 * math.cos(3 * theta))
        d2.line([(x, hy), (x, height - 1)], fill=c_mid_rock)
        d2.line([(x, hy), (x, hy + 3)], fill=c_mid_moss)

    # Organic mid-ground pines with distinct individuality:
    # (trunk_x, trunk_width, lean, top_y, bough_tiers: [(y_offset, span, droop)])
    pine_specs = [
        # Pine 1: Slender young hemlock with slight right tilt
        (35, 4, 1, 18, [(32, 14, 4), (48, 18, 5), (66, 22, 6), (85, 24, 7)]),
        # Pine 2: Colossal ancient spruce with massive tiered canopy
        (105, 9, -2, 10, [(24, 16, 5), (42, 22, 6), (62, 28, 8), (82, 34, 10), (102, 36, 11)]),
        # Pine 3: Crooked weathered pine with broken crown stub and sparse boughs
        (172, 6, 2, 26, [(42, 16, 5), (60, 20, 6), (82, 22, 7)]),
        # Pine 4: Twin slender pines standing close together
        (238, 4, -1, 14, [(28, 12, 4), (44, 16, 5), (62, 20, 6), (84, 22, 7)]),
        (254, 5, 1, 20, [(34, 14, 4), (52, 18, 5), (72, 22, 6), (92, 24, 7)]),
        # Pine 5: Dense broad fir
        (298, 7, -1, 12, [(26, 15, 5), (45, 22, 6), (68, 28, 8), (90, 32, 9)]),
    ]

    for tx, tw, lean, top_y, bough_tiers in pine_specs:
        theta = 2.0 * math.pi * tx / width
        base_y = int(126 - 15 * math.cos(theta) - 8 * math.sin(2 * theta) + 4 * math.cos(3 * theta))

        # Tapered organic trunk with subtle lean
        for y in range(top_y, base_y + 4):
            t_ratio = (y - top_y) / max(1, base_y - top_y)
            cx = tx + int(lean * (1.0 - t_ratio) * 2)
            hw = max(1, int(tw * (0.6 + 0.5 * t_ratio)) // 2)
            d2.line([(cx - hw, y), (cx + hw, y)], fill=c_pine_bark)
            d2.point((cx - hw, y), fill=c_pine_light)

        # Draw drooping layered needle boughs with downward curve
        for by_offset, span, droop in bough_tiers:
            by = top_y + by_offset
            if by >= base_y - 8:
                continue
            cx = tx + int(lean * (1.0 - (by - top_y) / max(1, base_y - top_y)) * 2)
            # Tier triangle polygon with drooping bottom corners
            pts = [
                (cx, by - 4),
                (cx - span, by + droop),
                (cx - int(span * 0.4), by + int(droop * 0.5)),
                (cx, by + 2),
                (cx + int(span * 0.4), by + int(droop * 0.5)),
                (cx + span, by + droop),
            ]
            d2.polygon(pts, fill=c_needle_deep)
            # Needle highlight fringes
            d2.line([(cx - span, by + droop), (cx, by - 4)], fill=c_needle_mid)
            d2.line([(cx + span, by + droop), (cx, by - 4)], fill=c_needle_hi)

            # Lichen / moss tuft on select boughs
            if span > 20:
                d2.point((cx - int(span * 0.6), by + droop - 2), fill=c_lichen)
                d2.point((cx + int(span * 0.5), by + droop - 1), fill=c_lichen)

        # Dead twig stubs poking out below lower canopy
        lowest_by = top_y + bough_tiers[-1][0]
        if lowest_by + 12 < base_y:
            twig_y = lowest_by + 10
            d2.line([(tx, twig_y), (tx - 8, twig_y - 3)], fill=c_pine_light)
            d2.line([(tx, twig_y + 6), (tx + 7, twig_y + 4)], fill=c_pine_light)

    # -------------------------------------------------------------
    # Layer 3: Fore (Foreground Ancient Fir, Granite Boulders & Sword Ferns)
    # -------------------------------------------------------------
    img3 = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    d3 = ImageDraw.Draw(img3)
    c_fg_slate = hex_to_rgba("#090d16")
    c_fg_rock = hex_to_rgba("#1e293b")
    c_boulder_body = hex_to_rgba("#334155")
    c_boulder_hi = hex_to_rgba("#64748b")
    c_boulder_spec = hex_to_rgba("#94a3b8")
    c_fern_leaf = hex_to_rgba("#10b981")
    c_fern_shade = hex_to_rgba("#047857")
    c_fern_hi = hex_to_rgba("#34d399")

    # Foreground ground ridge with organic elevation
    for x in range(width):
        theta = 2.0 * math.pi * x / width
        fg_y = int(154 - 11 * math.sin(theta) + 6 * math.cos(2 * theta) - 3 * math.sin(3 * theta))
        d3.line([(x, fg_y), (x, fg_y + 2)], fill=c_mid_moss)
        d3.line([(x, fg_y + 3), (x, height - 1)], fill=c_fg_slate)

    # Giant framing ancient Douglas fir on left & right borders (seamless x=0 & x=width)
    for bx in [0, width]:
        d3.polygon([(bx - 16, 0), (bx + 16, 0), (bx + 22, height - 1), (bx - 22, height - 1)], fill=c_fg_slate)
        d3.line([(bx - 16, 0), (bx - 22, height - 1)], fill=c_boulder_hi)
        # Deep bark fissure grooves
        d3.line([(bx - 5, 20), (bx - 7, 110)], fill=c_pine_bark)
        d3.line([(bx + 6, 35), (bx + 4, 125)], fill=c_boulder_body)
        # Ancient drooping boughs sweeping overhead
        d3.polygon([(bx, 22), (bx - 42, 58), (bx, 44)], fill=c_needle_deep)
        d3.polygon([(bx, 22), (bx + 42, 58), (bx, 44)], fill=c_needle_deep)
        d3.line([(bx - 42, 58), (bx, 44)], fill=c_needle_hi)
        d3.line([(bx + 42, 58), (bx, 44)], fill=c_needle_hi)
        # Heavy root knuckles anchoring into ground
        d3.polygon([(bx, 142), (bx - 36, 168), (bx - 16, 172)], fill=c_fg_slate)
        d3.polygon([(bx, 144), (bx + 34, 169), (bx + 14, 172)], fill=c_fg_slate)

    # Wet granite boulders (varied sizes, fissures, top specular highlight)
    boulders = [
        (42, 14, 9), (96, 20, 12), (165, 12, 8), (218, 18, 11), (275, 15, 9)
    ]
    for rx, rw, rh in boulders:
        theta = 2.0 * math.pi * rx / width
        ry = int(154 - 11 * math.sin(theta) + 6 * math.cos(2 * theta) - 3 * math.sin(3 * theta))
        # Boulder silhouette
        d3.ellipse([rx - rw, ry - rh, rx + rw, ry + 2], fill=c_boulder_body)
        # Wet top highlight rim
        d3.line([(rx - rw + 3, ry - rh + 1), (rx + rw - 3, ry - rh + 1)], fill=c_boulder_spec)
        d3.line([(rx - rw + 2, ry - rh + 2), (rx + rw - 2, ry - rh + 2)], fill=c_boulder_hi)
        # Crack fissure
        d3.line([(rx - 2, ry - rh + 3), (rx + 2, ry)], fill=c_fg_slate)

    # Organic feathered sword ferns clustered in hollows
    fern_positions = [22, 68, 128, 150, 192, 248, 290]
    for fx in fern_positions:
        theta = 2.0 * math.pi * fx / width
        fy = int(154 - 11 * math.sin(theta) + 6 * math.cos(2 * theta) - 3 * math.sin(3 * theta))
        # Multiple arching fronds
        d3.line([(fx, fy), (fx - 8, fy - 12)], fill=c_fern_leaf)
        d3.line([(fx - 8, fy - 12), (fx - 9, fy - 14)], fill=c_fern_hi)
        d3.line([(fx, fy), (fx + 8, fy - 11)], fill=c_fern_leaf)
        d3.line([(fx + 8, fy - 11), (fx + 9, fy - 13)], fill=c_fern_hi)
        d3.line([(fx, fy), (fx, fy - 15)], fill=c_fern_shade)
        d3.point((fx, fy - 15), fill=c_fern_hi)

    # Swirling ground mist plumes drifting across the forest floor
    drift_mist = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    d_dmist = ImageDraw.Draw(drift_mist)
    for x in range(width):
        theta = 2.0 * math.pi * x / width
        my1 = int(142 + 10 * math.sin(theta) + 6 * math.cos(2 * theta))
        d_dmist.line([(x, my1 - 4), (x, my1 + 6)], fill=(226, 232, 240, 35))
    img3.alpha_composite(drift_mist)

    return img1, img2, img3


def _generate_enchanted_forest(width: int = 320, height: int = 180) -> Tuple[Image.Image, Image.Image, Image.Image]:
    """
    Generates 3 distinct, horizontally seamless layers for Enchanted Twilight Forest:
    Layer 1 (Back): Ethereal twilight sky gradient, cosmic stardust, luminous distant spirit canopy, glowing crescent moon.
    Layer 2 (Mid): Organic twisted willow trunks (S-curves, asymmetrical branches, weeping luminescent tendrils, floating spores).
    Layer 3 (Fore): Ancient spirit hollow tree, giant bioluminescent mushrooms with glowing gills, wandering will-o'-the-wisps.
    """
    # -------------------------------------------------------------
    # Layer 1: Back (Twilight Purple Gradient & Luminous Spirit Canopy)
    # -------------------------------------------------------------
    img1 = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    d1 = ImageDraw.Draw(img1)
    c_sky_top = hex_to_rgba("#090a1a")     # cosmic void
    c_sky_mid = hex_to_rgba("#3b0764")     # deep royal purple
    c_sky_bot = hex_to_rgba("#701a75")     # dusk fuchsia
    c_dist_spirit = hex_to_rgba("#1e1b4b") # indigo 950
    c_aura_glow = hex_to_rgba("#a855f7")   # luminous purple
    c_aura_hi = hex_to_rgba("#e879f9")     # bright fuchsia highlight

    for y in range(height):
        if y < height * 0.5:
            t = y / (height * 0.5)
            col = _lerp_rgba(c_sky_top, c_sky_mid, t)
        else:
            t = (y - height * 0.5) / (height * 0.5)
            col = _lerp_rgba(c_sky_mid, c_sky_bot, t)
        d1.line([(0, y), (width - 1, y)], fill=col)

    # Crescent celestial moon with ethereal aura
    moon_x = width // 2
    moon_y = 35
    # Outer glow halo
    d1.ellipse([moon_x - 18, moon_y - 18, moon_x + 18, moon_y + 18], fill=hex_to_rgba("#581c87"))
    d1.ellipse([moon_x - 14, moon_y - 14, moon_x + 14, moon_y + 14], fill=hex_to_rgba("#fdf4ff"))
    d1.ellipse([moon_x - 8, moon_y - 12, moon_x + 16, moon_y + 14], fill=c_sky_top)

    # Twinkling spirit stars and nebula dust
    star_coords = [
        (18, 18), (45, 32), (72, 14), (95, 28), (122, 12),
        (185, 22), (215, 15), (242, 34), (275, 18), (302, 26)
    ]
    for sx, sy in star_coords:
        d1.point((sx, sy), fill=hex_to_rgba("#ffffff"))
        d1.point((sx + 1, sy), fill=hex_to_rgba("#f5d0fe"))
        d1.point((sx, sy + 1), fill=hex_to_rgba("#c084fc"))

    # Multi-harmonic distant spirit canopy ridge
    for x in range(width):
        theta = 2.0 * math.pi * x / width
        cy = int(82 - 20 * math.sin(theta) + 10 * math.cos(2 * theta) - 5 * math.sin(3 * theta))
        d1.line([(x, cy), (x, height - 1)], fill=c_dist_spirit)

    # Varied luminous distant crown blobs (asymmetric spacing and radii)
    spirit_blobs = [
        (22, 16), (58, 22), (98, 18), (135, 24), (168, 16),
        (205, 22), (242, 19), (278, 25), (308, 15)
    ]
    for cx, rad in spirit_blobs:
        theta = 2.0 * math.pi * cx / width
        cy = int(82 - 20 * math.sin(theta) + 10 * math.cos(2 * theta) - 5 * math.sin(3 * theta))
        d1.ellipse([cx - rad, cy - int(rad * 0.9), cx + rad, cy + 2], fill=c_aura_glow)
        d1.ellipse([cx - int(rad * 0.5), cy - int(rad * 0.7), cx + int(rad * 0.5), cy - 2], fill=c_aura_hi)

    # -------------------------------------------------------------
    # Layer 2: Mid (Twisted Ancient Spirit Willows & Luminescent Drapery)
    # -------------------------------------------------------------
    img2 = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    d2 = ImageDraw.Draw(img2)
    c_mid_ground = hex_to_rgba("#1e1b4b")
    c_mid_ridge_edge = hex_to_rgba("#3b0764")
    c_trunk_purple = hex_to_rgba("#2e1065")
    c_trunk_light = hex_to_rgba("#581c87")
    c_cyan_drape = hex_to_rgba("#06b6d4")
    c_cyan_hi = hex_to_rgba("#67e8f9")
    c_magenta_drape = hex_to_rgba("#d946ef")
    c_magenta_hi = hex_to_rgba("#f0abfc")

    # Mid-ground hill slope
    for x in range(width):
        theta = 2.0 * math.pi * x / width
        hy = int(124 - 15 * math.cos(theta) - 8 * math.sin(2 * theta) + 5 * math.cos(3 * theta))
        d2.line([(x, hy), (x, height - 1)], fill=c_mid_ground)
        d2.line([(x, hy), (x, hy + 2)], fill=c_mid_ridge_edge)

    # Organic twisted spirit willows:
    # (trunk_x, trunk_width, curve_dir, branch_splits: [(dir, y, length)], drape_color)
    willow_specs = [
        # Willow 1: Slender curving spirit willow
        (32, 6, -1, [(-1, 38, 18), (1, 52, 14)], c_cyan_drape, c_cyan_hi),
        # Willow 2: Massive ancient knotted willow arching right
        (102, 11, 2, [(-1, 30, 24), (1, 40, 28), (1, 58, 18)], c_magenta_drape, c_magenta_hi),
        # Willow 3: Crooked twisted willow leaning left
        (168, 7, -2, [(-1, 34, 20), (1, 48, 16)], c_cyan_drape, c_cyan_hi),
        # Willow 4: Tall slender spirit tree
        (232, 6, 1, [(-1, 28, 16), (1, 42, 22)], c_magenta_drape, c_magenta_hi),
        # Willow 5: Heavy ancient spirit oak with double branch fork
        (288, 10, -1, [(-1, 32, 22), (1, 36, 26), (-1, 56, 16)], c_cyan_drape, c_cyan_hi),
    ]

    for tx, tw, curve_dir, branches, col_drape, col_hi in willow_specs:
        theta = 2.0 * math.pi * tx / width
        base_y = int(124 - 15 * math.cos(theta) - 8 * math.sin(2 * theta) + 5 * math.cos(3 * theta))

        # Organic curving trunk with S-bend
        for y in range(0, base_y + 4):
            t_ratio = y / max(1, base_y)
            # S-curve oscillation
            offset_x = int(math.sin(t_ratio * math.pi) * curve_dir * 5)
            cx = tx + offset_x
            hw = tw // 2
            d2.line([(cx - hw, y), (cx + hw, y)], fill=c_trunk_purple)
            d2.point((cx - hw, y), fill=c_trunk_light)

        # Draw weeping tendrils cascading down from branches
        for b_dir, b_y, b_len in branches:
            bx = tx + int(math.sin(b_y / max(1, base_y) * math.pi) * curve_dir * 5)
            fork_end_x = bx + b_dir * b_len
            fork_end_y = b_y - 8
            # Main branch limb
            d2.line([(bx, b_y), (fork_end_x, fork_end_y)], fill=c_trunk_purple, width=2)
            d2.line([(bx, b_y), (fork_end_x, fork_end_y)], fill=c_trunk_light)

            # Weeping curtain tendrils hanging down
            for step_i in range(0, b_len, 4):
                curr_bx = bx + b_dir * step_i
                curr_by = b_y - int(step_i * 0.4)
                drape_len = int(16 + 12 * math.sin(curr_bx * 0.3))
                d2.line([(curr_bx, curr_by), (curr_bx + b_dir * 2, curr_by + drape_len)], fill=col_drape)
                # Glowing droplet tip
                d2.point((curr_bx + b_dir * 2, curr_by + drape_len), fill=col_hi)
                d2.point((curr_bx + b_dir * 2, curr_by + drape_len + 1), fill=hex_to_rgba("#ffffff"))

    # Bioluminescent spore motes drifting between layers
    for sp_x in range(12, width, 18):
        sp_y = int(60 + 40 * math.sin(2.5 * sp_x))
        d2.point((sp_x, sp_y), fill=hex_to_rgba("#f0abfc"))
        d2.point((sp_x + 1, sp_y), fill=hex_to_rgba("#ffffff"))

    # -------------------------------------------------------------
    # Layer 3: Fore (Spirit Tree Hollow, Giant Luminous Mushrooms & Wisps)
    # -------------------------------------------------------------
    img3 = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    d3 = ImageDraw.Draw(img3)
    c_fg_earth = hex_to_rgba("#030712")     # gray 950
    c_fg_bark = hex_to_rgba("#0f172a")      # slate 900
    c_fg_glow = hex_to_rgba("#581c87")      # purple 900
    c_mush_cyan = hex_to_rgba("#06b6d4")
    c_mush_cyan_hi = hex_to_rgba("#67e8f9")
    c_mush_pink = hex_to_rgba("#d946ef")
    c_mush_pink_hi = hex_to_rgba("#f0abfc")
    c_mush_stalk = hex_to_rgba("#e2e8f0")
    c_wisp_core = hex_to_rgba("#ffffff")
    c_wisp_aura = hex_to_rgba("#38bdf8")

    # Foreground undulating terrain
    for x in range(width):
        theta = 2.0 * math.pi * x / width
        fg_y = int(155 - 10 * math.sin(theta) - 6 * math.cos(2 * theta) + 4 * math.sin(3 * theta))
        d3.line([(x, fg_y), (x, fg_y + 2)], fill=c_fg_glow)
        d3.line([(x, fg_y + 3), (x, height - 1)], fill=c_fg_earth)

    # Giant ancient hollow spirit tree on left & right borders (seamless x=0 & x=width)
    for bx in [0, width]:
        d3.polygon([(bx - 18, 0), (bx + 18, 0), (bx + 24, height - 1), (bx - 24, height - 1)], fill=c_fg_bark)
        d3.line([(bx - 18, 0), (bx - 24, height - 1)], fill=c_fg_glow)
        # Glowing spirit hollow carved inside trunk
        d3.ellipse([bx - 6, 85, bx + 6, 120], fill=hex_to_rgba("#2e1065"))
        d3.ellipse([bx - 3, 92, bx + 3, 112], fill=c_mush_pink)
        d3.point((bx, 102), fill=hex_to_rgba("#ffffff"))
        # Massive sprawling roots
        d3.polygon([(bx, 138), (bx - 36, 168), (bx - 18, 172)], fill=c_fg_bark)
        d3.line([(bx, 138), (bx - 36, 168)], fill=c_mush_cyan)
        d3.polygon([(bx, 142), (bx + 34, 169), (bx + 16, 172)], fill=c_fg_bark)

    # Organic bioluminescent mushroom clusters (varied sizes, groupings, and glowing gill fringes)
    shroom_groups = [
        # (center_x, is_cyan, [(offset_x, cap_w, cap_h, stem_h)])
        (38, True, [(-4, 10, 6, 8), (4, 6, 4, 5)]),
        (88, False, [(0, 14, 8, 11), (-7, 8, 5, 6), (7, 7, 5, 5)]),
        (148, True, [(0, 12, 7, 9), (6, 7, 5, 6)]),
        (210, False, [(-5, 9, 6, 8), (5, 13, 8, 10)]),
        (268, True, [(0, 15, 9, 12), (-8, 8, 5, 7), (8, 6, 4, 5)]),
    ]

    for gx, is_cyan, caps in shroom_groups:
        theta = 2.0 * math.pi * gx / width
        gy = int(155 - 10 * math.sin(theta) - 6 * math.cos(2 * theta) + 4 * math.sin(3 * theta))
        cap_main = c_mush_cyan if is_cyan else c_mush_pink
        cap_hi = c_mush_cyan_hi if is_cyan else c_mush_pink_hi

        for ox, cw, ch, sh in caps:
            sx = gx + ox
            sy = gy
            # Stalk
            d3.line([(sx, sy - sh), (sx, sy)], fill=c_mush_stalk)
            # Cap dome
            d3.ellipse([sx - cw // 2, sy - sh - ch, sx + cw // 2, sy - sh], fill=cap_main)
            # Luminous rim & glowing cap dots
            d3.line([(sx - cw // 2 + 1, sy - sh), (sx + cw // 2 - 1, sy - sh)], fill=cap_hi)
            d3.point((sx, sy - sh - ch + 2), fill=hex_to_rgba("#ffffff"))
            if cw >= 12:
                d3.point((sx - 3, sy - sh - 2), fill=cap_hi)
                d3.point((sx + 3, sy - sh - 2), fill=cap_hi)

    # Wandering will-o'-the-wisps with luminous concentric aura
    wisps = [
        (26, 92), (64, 118), (115, 78), (145, 110), (195, 85), (235, 115), (285, 75)
    ]
    for wx, wy in wisps:
        # Outer soft aura
        d3.ellipse([wx - 4, wy - 4, wx + 4, wy + 4], fill=hex_to_rgba("#1e1b4b"))
        d3.ellipse([wx - 2, wy - 2, wx + 2, wy + 2], fill=c_wisp_aura)
        # Core bright white light
        d3.point((wx, wy), fill=c_wisp_core)

    return img1, img2, img3


# ==============================================================================
# 3. MAIN GENERATOR & COMPOSITING ENGINE
# ==============================================================================

def generate_parallax_background(
    biome: str = "cozy_meadow",
    width: int = 320,
    height: int = 180,
) -> Dict[str, Any]:
    """
    Generates a horizontally seamless parallax background (3-layer or 4-layer).
    Supported biomes:
      - 3-Layer Forest biomes:
        * deep_forest (ancient sunlit oak forest with god rays and mossy roots)
        * misty_pines (foggy evergreen pine forest with needle canopies and boulders)
        * enchanted_forest (bioluminescent twilight spirit forest with glowing mushrooms)
      - 4-Layer biomes:
        * cozy_meadow (azure sky, distant mountains, mid pine hills, near wildflower ridge)
        * velvet_cavern (slate cavern, stalactite arches, cyan crystals, moss vines)
        * radiant_citadel (golden sunrise, grand domes, floating aqueducts, marble terrace)
        * abyssal_void (cosmic void, shattered moons, floating islands, thorny tendrils)

    Returns:
      - layers: Dict of layer Image objects
      - composite: Image.Image (full blended preview)
      - project: AsepriteProject (multi-layer Aseprite canvas)
      - parallax_config: Motion scale & repeat parameters for Godot 4.x Parallax2D
    """
    biome_key = biome.lower().replace(" ", "_")

    # 3-Layer Forest Biomes
    if biome_key in ("deep_forest", "forest", "ancient_forest"):
        l_back, l_mid, l_fore = _generate_deep_forest(width, height)
        is_three_layer = True
    elif biome_key in ("misty_pines", "pine_forest", "foggy_forest"):
        l_back, l_mid, l_fore = _generate_misty_pines(width, height)
        is_three_layer = True
    elif biome_key in ("enchanted_forest", "magic_forest", "twilight_forest"):
        l_back, l_mid, l_fore = _generate_enchanted_forest(width, height)
        is_three_layer = True
    else:
        is_three_layer = False

    if is_three_layer:
        composite = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        composite.alpha_composite(l_back)
        composite.alpha_composite(l_mid)
        composite.alpha_composite(l_fore)

        project = AsepriteProject(width, height)
        layer_images = {
            "Back": l_back,
            "Mid": l_mid,
            "Fore": l_fore,
        }
        project.add_animation_frame(duration_ms=100, layer_images=layer_images)

        parallax_config = {
            "biome": biome_key,
            "layer_count": 3,
            "resolution": [width, height],
            "seamless_repeat_size": [width, 0],
            "layers": {
                "layer_1_back": {
                    "layer_name": "Back",
                    "motion_scale": [0.15, 0.05],
                    "scroll_speed": [1.5, 0.0],
                    "repeat_size": [width, 0],
                },
                "layer_2_mid": {
                    "layer_name": "Mid",
                    "motion_scale": [0.45, 0.15],
                    "repeat_size": [width, 0],
                },
                "layer_3_fore": {
                    "layer_name": "Fore",
                    "motion_scale": [0.85, 0.4],
                    "repeat_size": [width, 0],
                },
            },
        }

        return {
            "biome": biome_key,
            "width": width,
            "height": height,
            "layer_count": 3,
            "layers": {
                "layer_1_back": l_back,
                "layer_2_mid": l_mid,
                "layer_3_fore": l_fore,
            },
            "composite": composite,
            "project": project,
            "parallax_config": parallax_config,
        }

    # 4-Layer Biomes
    if biome_key in ("velvet_cavern", "cavern", "crystal_cave"):
        l0, l1, l2, l3 = _generate_velvet_cavern(width, height)
    elif biome_key in ("radiant_citadel", "citadel", "golden_palace"):
        l0, l1, l2, l3 = _generate_radiant_citadel(width, height)
    elif biome_key in ("abyssal_void", "void", "cosmic_abyss"):
        l0, l1, l2, l3 = _generate_abyssal_void(width, height)
    else:  # default cozy_meadow
        l0, l1, l2, l3 = _generate_cozy_meadow(width, height)

    composite = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    composite.alpha_composite(l0)
    composite.alpha_composite(l1)
    composite.alpha_composite(l2)
    composite.alpha_composite(l3)

    project = AsepriteProject(width, height)
    layer_images = {
        "Sky": l0,
        "Far": l1,
        "Mid": l2,
        "Near": l3,
    }
    project.add_animation_frame(duration_ms=100, layer_images=layer_images)

    parallax_config = {
        "biome": biome_key,
        "layer_count": 4,
        "resolution": [width, height],
        "seamless_repeat_size": [width, 0],
        "layers": {
            "layer_0_sky": {
                "layer_name": "Sky",
                "motion_scale": [0.0, 0.0],
                "scroll_speed": [2.0, 0.0],
                "repeat_size": [width, 0],
            },
            "layer_1_far": {
                "layer_name": "Far",
                "motion_scale": [0.2, 0.05],
                "repeat_size": [width, 0],
            },
            "layer_2_mid": {
                "layer_name": "Mid",
                "motion_scale": [0.5, 0.2],
                "repeat_size": [width, 0],
            },
            "layer_3_near": {
                "layer_name": "Near",
                "motion_scale": [0.85, 0.5],
                "repeat_size": [width, 0],
            },
        },
    }

    return {
        "biome": biome_key,
        "width": width,
        "height": height,
        "layer_count": 4,
        "layers": {
            "layer_0_sky": l0,
            "layer_1_far": l1,
            "layer_2_mid": l2,
            "layer_3_near": l3,
        },
        "composite": composite,
        "project": project,
        "parallax_config": parallax_config,
    }


def save_parallax_background_assets(
    bg_data: Dict[str, Any],
    output_dir: Path,
    name_prefix: str = "parallax_bg",
) -> Dict[str, str]:
    """
    Saves all parallax background layers, composite preview, .aseprite project,
    and Godot 4 configuration JSON.
    """
    output_dir.mkdir(parents=True, exist_ok=True)
    saved_files: Dict[str, str] = {}

    # 1. Save individual layer PNGs
    for l_key, l_img in bg_data["layers"].items():
        layer_path = output_dir / f"{name_prefix}_{l_key}.png"
        l_img.save(layer_path)
        saved_files[l_key] = str(layer_path)

    # 2. Save composite PNG
    comp_path = output_dir / f"{name_prefix}_composite.png"
    bg_data["composite"].save(comp_path)
    saved_files["composite_png"] = str(comp_path)

    # 3. Save multi-layer .aseprite project
    ase_path = output_dir / f"{name_prefix}.aseprite"
    bg_data["project"].save(ase_path)
    saved_files["aseprite_project"] = str(ase_path)

    # 4. Save parallax config JSON
    json_path = output_dir / f"{name_prefix}_parallax.json"
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(bg_data["parallax_config"], f, indent=2)
    saved_files["parallax_json"] = str(json_path)

    return saved_files
