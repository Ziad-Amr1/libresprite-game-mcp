"""
Top-Down 3/4 Object Engine:
Implements practical techniques from Slynyrd Pixelblog 21 (Top-Down Objects),
Pixelblog 13 (Rocks), and Pixelblog 20 (Top-Down Tiles).

Core Visual Techniques Enforced:
1. Modular Tree vs Landmark Tree:
   - Symmetrical, rounded, ball-shaped canopy trees designed for clean 32x32 grid modularity
     and seamless repetition in staggered rows to create dense forest walls without noisy gaps.
   - Contrasts with unique, asymmetrical, anatomically expressive trees reserved for focal points.
2. Rock Construction via the Blocking Technique:
   - Step 1: Silhouette / Mass Block-in (solid local color establishing stable silhouette).
   - Step 2: Primary Light / Dark Split (chiseling volumetric planes with key top-left lighting).
   - Step 3: Crevice Furrows & Shading (mortar/fissure lines communicating rock structure).
   - Step 4: Specular Ridge Highlights (glint pixels along sunward facet edges).
   - Color harmony: Rock palette matches surrounding soil/stone tiles (#98968e, #8e8c81, #878579, #7b766e, #645e52, #311512).
3. Subtle, Footprint-Contained Shadow Decals:
   - Shadows are subtle, tight, and contained directly beneath the object's ground contact footprint.
   - Gentle offset toward 135° (south-east), avoiding long shadows that interfere with neighboring tiles.
   - Decoupled from sprite layer for clean composition over varied ground textures.
"""

from __future__ import annotations

import math
from pathlib import Path
from typing import Dict, List, Tuple
from PIL import Image, ImageDraw

WORKSPACE_ROOT = Path(__file__).resolve().parent.parent.parent

from libresprite_game_mcp.core.palettes import hex_to_rgba
from libresprite_game_mcp.generators.organic_vegetation_engine import (
    PALETTE_STONE,
    PALETTE_FOLIAGE,
    PALETTE_BARK,
)

# Canonical Warm Umber Shadow Decal (#311512 at 45% alpha)
SHADOW_DECAL_COLOR = (49, 21, 18, 115)
SHADOW_CORE_COLOR = (35, 15, 12, 160)


# =============================================================================
# 1. MODULAR REPEATABLE CANOPY TREE (48x64 px, 32x32 footprint)
# =============================================================================

def generate_modular_canopy_tree() -> Dict[str, Image.Image]:
    """
    Generates a modular, symmetrical, rounded canopy tree designed for repetition
    in dense forest rows (Slynyrd Pixelblog 21 principle).
    - Dimensions: 48x64 px (canopy: 44x44 px, trunk: 8x18 px).
    - Ground footprint: 32x32 tile centered at base (x=8..40, y=48..64).
    - Top-left directional lighting (135° key light).
    - Subtle, footprint-contained shadow decal.
    Returns dict with 'sprite' and 'shadow'.
    """
    w, h = 48, 64
    sprite = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    shadow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d_sp = ImageDraw.Draw(sprite)
    d_sh = ImageDraw.Draw(shadow)

    # 1. SUBTLE FOOTPRINT-CONTAINED SHADOW DECAL
    # Contained directly beneath trunk base, gently offset south-east (no long spillover!)
    d_sh.ellipse([10, 52, 38, 62], fill=SHADOW_DECAL_COLOR)
    d_sh.ellipse([18, 55, 30, 61], fill=SHADOW_CORE_COLOR)

    # 2. STURDY TRUNK & ROOT BASE (y=44 to 58)
    # Centered at x=24, width tapers from 10px at ground to 7px under canopy
    for y in range(40, 59):
        if y < 48:
            hw = 3  # width = 7px (x=21..27)
        elif y < 54:
            hw = 4  # width = 9px (x=20..28)
        else:
            hw = 5  # root flare = 11px (x=19..29)

        for x in range(24 - hw, 24 + hw + 1):
            nx = (x - (24 - hw)) / float(max(1, 2 * hw))
            if nx < 0.30:
                col = PALETTE_BARK["hi"]
            elif nx < 0.70:
                col = PALETTE_BARK["base"]
            else:
                col = PALETTE_BARK["shadow"]

            # Ground contact anchor
            if y >= 57 and (x == 24 - hw or x == 24 + hw or y == 58):
                col = PALETTE_BARK["root_contact"]

            d_sp.point((x, y), fill=col)

    # 3. ROUNDED, MODULAR FOLIAGE CANOPY (y=4 to 46)
    # Symmetrical / semi-symmetrical nested lobes for visual stability when repeated
    cx, cy = 24, 25
    rx, ry = 20, 19

    # Main spherical mass with 3D volumetric shading
    for y in range(cy - ry - 1, cy + ry + 2):
        for x in range(cx - rx - 1, cx + rx + 2):
            dx = (x - cx) / float(rx)
            dy = (y - cy) / float(ry)
            dist = (dx * dx + dy * dy) ** 0.5

            # Modulate perimeter slightly with harmonic noise to avoid sterile math circle
            ang = math.atan2(dy, dx)
            r_mod = 1.0 + 0.06 * math.sin(ang * 6.0) + 0.04 * math.cos(ang * 4.0)

            if dist / r_mod <= 1.0:
                # Top-left key light vector (-0.707, -0.707)
                light = - (dx * 0.707 + dy * 0.707)

                # Edge perimeter rim
                if dist / r_mod >= 0.88:
                    col = PALETTE_FOLIAGE["crevice"]
                elif light > 0.40:
                    col = PALETTE_FOLIAGE["hi_sun"]
                elif light > 0.10:
                    col = PALETTE_FOLIAGE["hi_soft"]
                elif light > -0.30:
                    col = PALETTE_FOLIAGE["body"]
                elif light > -0.65:
                    col = PALETTE_FOLIAGE["shadow"]
                else:
                    col = PALETTE_FOLIAGE["crevice"]

                d_sp.point((x, y), fill=col)

    # Internal sub-pillow clusters for surface texture (Slynyrd ball-clumping)
    sub_clusters = [
        (18, 18, 7, 6, 0.20),   # Upper-left sunlit pillow
        (30, 20, 6, 5, 0.05),   # Upper-right transition pillow
        (16, 28, 6, 5, -0.10),  # Mid-left pillow
        (31, 30, 7, 6, -0.35),  # Lower-right shadow pillow
        (24, 34, 8, 6, -0.45),  # Bottom under-canopy pillow
    ]
    for scx, scy, srx, sry, light_offset in sub_clusters:
        for y in range(scy - sry, scy + sry + 1):
            for x in range(scx - srx, scx + srx + 1):
                sdx = (x - scx) / float(srx)
                sdy = (y - scy) / float(sry)
                if sdx * sdx + sdy * sdy <= 1.0:
                    slight = - (sdx * 0.707 + sdy * 0.707) + light_offset
                    if slight > 0.45:
                        col = PALETTE_FOLIAGE["hi_sun"]
                    elif slight > 0.15:
                        col = PALETTE_FOLIAGE["hi_soft"]
                    elif slight > -0.25:
                        col = PALETTE_FOLIAGE["body"]
                    elif slight > -0.55:
                        col = PALETTE_FOLIAGE["shadow"]
                    else:
                        col = PALETTE_FOLIAGE["crevice"]
                    d_sp.point((x, y), fill=col)

    return {"sprite": sprite, "shadow": shadow}


def generate_conifer_pine_tree() -> Dict[str, Image.Image]:
    """
    Generates a columnar / conifer pine tree (40x64 px):
    - Tiered triangular foliage silhouette providing vertical silhouette contrast.
    - 3 overlapping canopy tiers with under-tier cast shadows.
    - Central column trunk with flared base roots.
    - Subtle footprint shadow grounded at base.
    """
    w, h = 40, 64
    sprite = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    shadow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d_sp = ImageDraw.Draw(sprite)
    d_sh = ImageDraw.Draw(shadow)

    cx, cy = 20, 56

    # 1. Footprint Shadow
    d_sh.ellipse([cx - 8, cy - 3, cx + 10, cy + 4], fill=SHADOW_DECAL_COLOR)
    d_sh.ellipse([cx - 4, cy - 2, cx + 6, cy + 2], fill=SHADOW_CORE_COLOR)

    # 2. Trunk & Roots (y=36..58)
    # Roots flare
    d_sp.polygon([(cx - 5, cy), (cx + 5, cy), (cx + 3, cy - 6), (cx - 3, cy - 6)], fill=PALETTE_BARK["shadow"])
    # Main trunk
    d_sp.rectangle([cx - 3, 36, cx + 2, cy - 6], fill=PALETTE_BARK["base"])
    # Trunk highlight (left) and shadow (right)
    for ty in range(36, cy - 2):
        d_sp.point((cx - 3, ty), fill=PALETTE_BARK["hi"])
        d_sp.point((cx + 2, ty), fill=PALETTE_BARK["shadow"])
        d_sp.point((cx + 1, ty), fill=PALETTE_BARK["deep"])

    # 3. Foliage Tiers (3 overlapping tiers: Bottom, Middle, Top)
    tiers = [
        # (apex_y, base_y, half_width, shadow_depth)
        (32, 50, 17, 3),   # Bottom Tier (wide)
        (18, 38, 13, 3),   # Middle Tier (medium)
        (6, 24, 8, 2),     # Top Tier (pointed)
    ]

    for apex_y, base_y, hw, sh_d in tiers:
        for ty in range(apex_y, base_y + 1):
            progress = (ty - apex_y) / float(base_y - apex_y)
            cur_w = max(1, int(round(progress * hw)))
            for tx in range(cx - cur_w, cx + cur_w + 1):
                norm_x = (tx - cx) / float(cur_w) if cur_w > 0 else 0
                norm_y = (ty - apex_y) / float(base_y - apex_y)
                light = - (norm_x * 0.75 + norm_y * 0.35)

                if ty >= base_y - sh_d:
                    col = PALETTE_FOLIAGE["crevice"] if norm_x > 0 else PALETTE_FOLIAGE["shadow"]
                elif light > 0.35:
                    col = PALETTE_FOLIAGE["hi_sun"]
                elif light > 0.05:
                    col = PALETTE_FOLIAGE["hi_soft"]
                elif light > -0.30:
                    col = PALETTE_FOLIAGE["body"]
                else:
                    col = PALETTE_FOLIAGE["shadow"]

                d_sp.point((tx, ty), fill=col)

        # Scalloped bottom fringe teeth
        for i in range(-hw + 1, hw, 3):
            tooth_x = cx + i
            tooth_y = base_y + (1 if abs(i) % 2 == 1 else 2)
            if 0 <= tooth_x < w and tooth_y < h:
                d_sp.point((tooth_x, tooth_y), fill=PALETTE_FOLIAGE["shadow"])

    return {"sprite": sprite, "shadow": shadow}


# =============================================================================
# 2. CHISELED ROCKS VIA THE 4-STEP BLOCKING TECHNIQUE
# =============================================================================

def generate_blocked_rock_medium() -> Dict[str, Image.Image]:
    """
    Generates a medium boulder (32x32 px, 1x1 tile footprint) using the
    4-step blocking technique from Slynyrd Pixelblog 13 & 21:
    - Step 1: Silhouette Mass Blocking (stable wide base polygon)
    - Step 2: Primary Light/Dark Split (top-left vs bottom-right facets)
    - Step 3: Crevice Furrows & Internal Shading (fissure lines)
    - Step 4: Specular Ridge Highlights (glint on top-left facet edges)
    - Color harmony: Built with PALETTE_STONE matching soil & cobblestones.
    Returns dict with 'sprite', 'shadow', and 'steps' (4 intermediate preview images).
    """
    w, h = 32, 32
    sprite = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    shadow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d_sp = ImageDraw.Draw(sprite)
    d_sh = ImageDraw.Draw(shadow)

    # Step images for visual study deliverable
    step1_img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    step2_img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    step3_img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    step4_img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    # 1. SUBTLE FOOTPRINT-CONTAINED SHADOW DECAL
    # Directly beneath rock base, minimal south-east offset (y=22..28, x=4..28)
    d_sh.ellipse([4, 22, 28, 28], fill=SHADOW_DECAL_COLOR)
    d_sh.ellipse([8, 23, 24, 27], fill=SHADOW_CORE_COLOR)

    # 2. STEP 1: SILHOUETTE MASS BLOCK-IN (Base local color #878579)
    # Define an angular, readable rock silhouette polygon with a wide, stable base
    rock_poly = [
        (10, 8),   # Top-left vertex
        (18, 6),   # Peak apex vertex
        (26, 11),  # Top-right slope vertex
        (28, 18),  # Right facet vertex
        (27, 24),  # Bottom-right base vertex
        (22, 26),  # Bottom ground contact vertex
        (10, 26),  # Bottom-left ground contact vertex
        (5, 23),   # Bottom-left corner vertex
        (4, 16),   # Left vertical facet vertex
        (7, 11),   # Left shoulder vertex
    ]
    d_s1 = ImageDraw.Draw(step1_img)
    d_s1.polygon(rock_poly, fill=PALETTE_STONE["base"])

    # Copy Step 1 into main sprite
    sprite.paste(step1_img, (0, 0), step1_img)

    # 3. STEP 2: PRIMARY LIGHT / DARK SPLIT (Facets chiseled by 135° key light)
    step2_img.paste(sprite, (0, 0), sprite)
    d_s2 = ImageDraw.Draw(step2_img)

    # Top-Left Sunlit Facet (Y=139 #8e8c81)
    sunlit_facet = [(10, 8), (18, 6), (17, 14), (9, 15), (7, 11)]
    d_s2.polygon(sunlit_facet, fill=PALETTE_STONE["hi"])

    # Upper Shoulder Sunlit Facet
    shoulder_facet = [(4, 16), (7, 11), (9, 15), (8, 20), (5, 21)]
    d_s2.polygon(shoulder_facet, fill=PALETTE_STONE["hi"])

    # Bottom-Right Shadow Facet (Y=118 #7b766e)
    shadow_facet = [(18, 6), (26, 11), (28, 18), (27, 24), (20, 20), (17, 14)]
    d_s2.polygon(shadow_facet, fill=PALETTE_STONE["shadow"])

    # Deep Underside Shadow Facet
    under_facet = [(20, 20), (27, 24), (22, 26), (12, 26), (15, 22)]
    d_s2.polygon(under_facet, fill=PALETTE_STONE["shadow"])

    # Copy Step 2 into main sprite
    sprite.paste(step2_img, (0, 0), step2_img)

    # 4. STEP 3: CREVICE FURROWS & INTERNAL SHADING (Mortar / Fissures #645e52)
    step3_img.paste(sprite, (0, 0), sprite)
    d_s3 = ImageDraw.Draw(step3_img)

    # Internal fissure lines separating the rock planes
    crevice_pixels = [
        (17, 14), (18, 15), (19, 16), (20, 17), (20, 18), (20, 19),  # Center ridge seam
        (9, 15), (10, 16), (11, 17), (12, 18), (13, 19), (14, 20),    # Left plane seam
        (22, 13), (23, 14), (24, 15),                                 # Right crack
    ]
    for cx, cy in crevice_pixels:
        d_s3.point((cx, cy), fill=PALETTE_STONE["mortar"])

    # Base ground contact line (#311512 contact anchor)
    for x in range(6, 26):
        if step3_img.getpixel((x, 25))[3] > 0 or step3_img.getpixel((x, 26))[3] > 0:
            d_s3.point((x, 26), fill=PALETTE_STONE["contact"])

    # Copy Step 3 into main sprite
    sprite.paste(step3_img, (0, 0), step3_img)

    # 5. STEP 4: SPECULAR RIDGE HIGHLIGHTS (#98968e glint along sunlit edges)
    step4_img.paste(sprite, (0, 0), sprite)
    d_s4 = ImageDraw.Draw(step4_img)

    glint_pixels = [
        (10, 8), (11, 8), (12, 7), (13, 7), (14, 7), (15, 6), (16, 6), (17, 6),  # Top sunward rim
        (7, 11), (6, 12), (6, 13), (5, 14), (5, 15),                             # Left sunward shoulder
        (12, 13), (13, 13), (14, 12),                                             # Internal sunlit facet ridge
    ]
    for gx, gy in glint_pixels:
        d_s4.point((gx, gy), fill=PALETTE_STONE["glint"])

    # Copy Step 4 into final sprite
    sprite.paste(step4_img, (0, 0), step4_img)

    return {
        "sprite": sprite,
        "shadow": shadow,
        "steps": [step1_img, step2_img, step3_img, step4_img],
    }


def generate_blocked_rock_small() -> Dict[str, Image.Image]:
    """
    Generates a small ground rock / pebble (16x16 px) using the blocking technique.
    - Ground footprint: 12x8 px.
    - Subtle 1px shadow decal directly underneath.
    """
    w, h = 16, 16
    sprite = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    shadow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d_sp = ImageDraw.Draw(sprite)
    d_sh = ImageDraw.Draw(shadow)

    # Subtle contained shadow
    d_sh.ellipse([2, 10, 14, 14], fill=SHADOW_DECAL_COLOR)

    # Step 1: Base silhouette
    rock_poly = [(5, 4), (10, 3), (13, 6), (13, 10), (11, 12), (4, 12), (2, 9), (3, 6)]
    d_sp.polygon(rock_poly, fill=PALETTE_STONE["base"])

    # Step 2: Top-left light facet & bottom-right shadow facet
    d_sp.polygon([(5, 4), (10, 3), (9, 7), (4, 7), (3, 6)], fill=PALETTE_STONE["hi"])
    d_sp.polygon([(10, 3), (13, 6), (13, 10), (10, 9), (9, 7)], fill=PALETTE_STONE["shadow"])

    # Step 3: Crevice line & base contact
    d_sp.line([(4, 8), (9, 8)], fill=PALETTE_STONE["mortar"])
    d_sp.line([(4, 12), (11, 12)], fill=PALETTE_STONE["contact"])

    # Step 4: Top glint
    d_sp.point((6, 4), fill=PALETTE_STONE["glint"])
    d_sp.point((7, 3), fill=PALETTE_STONE["glint"])
    d_sp.point((8, 3), fill=PALETTE_STONE["glint"])

    return {"sprite": sprite, "shadow": shadow}


def generate_blocked_rock_large() -> Dict[str, Image.Image]:
    """
    Generates a large rock outcrop / field boulder (48x32 px, 1.5x1 tile footprint).
    Features dual faceted peaks, deep central fissure, and contained base shadow.
    """
    w, h = 48, 32
    sprite = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    shadow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d_sp = ImageDraw.Draw(sprite)
    d_sh = ImageDraw.Draw(shadow)

    # Contained shadow decal
    d_sh.ellipse([4, 22, 44, 29], fill=SHADOW_DECAL_COLOR)
    d_sh.ellipse([12, 23, 36, 28], fill=SHADOW_CORE_COLOR)

    # Step 1: Base polygon (two peaks: left at x=14, right at x=34)
    outcrop_poly = [
        (8, 14), (14, 8), (22, 12), (28, 10), (36, 6), (42, 12),
        (44, 20), (41, 26), (32, 27), (16, 27), (6, 25), (4, 18),
    ]
    d_sp.polygon(outcrop_poly, fill=PALETTE_STONE["base"])

    # Step 2: Sunlit upper facets (left peak & right peak)
    d_sp.polygon([(8, 14), (14, 8), (20, 12), (15, 17), (7, 18)], fill=PALETTE_STONE["hi"])
    d_sp.polygon([(28, 10), (36, 6), (40, 11), (34, 16), (27, 15)], fill=PALETTE_STONE["hi"])

    # Shadow right-facing facets
    d_sp.polygon([(20, 12), (22, 12), (26, 18), (23, 24), (16, 23)], fill=PALETTE_STONE["shadow"])
    d_sp.polygon([(36, 6), (42, 12), (44, 20), (41, 26), (36, 22), (34, 16)], fill=PALETTE_STONE["shadow"])

    # Step 3: Central fissure & base contact
    d_sp.line([(22, 12), (24, 16), (25, 22), (24, 26)], fill=PALETTE_STONE["mortar"])
    d_sp.line([(6, 26), (40, 27)], fill=PALETTE_STONE["contact"])

    # Step 4: Specular ridges
    for gx, gy in [(12, 9), (13, 8), (14, 8), (15, 8), (34, 7), (35, 6), (36, 6), (37, 7)]:
        d_sp.point((gx, gy), fill=PALETTE_STONE["glint"])

    return {"sprite": sprite, "shadow": shadow}


# =============================================================================
# 3. FOREST ROW STAGGERED REPETITION TEST (DEMONSTRATING MODULAR TILING)
# =============================================================================

def build_dense_forest_wall(width: int = 192, height: int = 128) -> Image.Image:
    """
    Demonstrates Slynyrd's principle of using modular, rounded canopy trees
    in staggered overlapping rows to build a dense forest boundary without awkward gaps.
    """
    forest = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    tree_data = generate_modular_canopy_tree()
    tree_sp = tree_data["sprite"]
    tree_sh = tree_data["shadow"]

    # Row 1 (Back row, y=-8, staggered x every 32px)
    for x in range(-16, width + 16, 32):
        forest.alpha_composite(tree_sh, (x, -8))
        forest.alpha_composite(tree_sp, (x, -8))

    # Row 2 (Mid row, y=16, offset x by 16px)
    for x in range(-32, width + 16, 32):
        forest.alpha_composite(tree_sh, (x + 16, 16))
        forest.alpha_composite(tree_sp, (x + 16, 16))

    # Row 3 (Front row, y=40, aligned x)
    for x in range(-16, width + 16, 32):
        forest.alpha_composite(tree_sh, (x, 40))
        forest.alpha_composite(tree_sp, (x, 40))

    return forest
