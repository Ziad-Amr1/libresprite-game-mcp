"""
Top-Down RPG Village and Adventure Asset Generator.
Learned from the 32x32 Top-Down Adventure reference standards:
- Unified warm umber inking & shadow base (#311512)
- Decoupled shadow pass architecture (separate RGBA shadow decals at ~45-50% alpha)
- Muted warm olive meadow (#72751b) and golden ochre path (#bd9842) harmony
- Slate-blue complementary roof shingles (#4a5f6e)
- Strict 32x32 integer multiple proportions (32x32 small, 32x64 / 64x64 medium/large)

Produces:
- Blacksmith Anvil on stump
- Cobblestone Water Well with winch & bucket
- Merchant Fruit Cart with striped canvas awning
- Notice Board with posted quest scrolls
- Animated Stone Firepit (4-frame flame loop)
- Timber Footbridge with stone footings
- Training Dummy with straw stuffing
- Autumn Golden Oak & Berry Bush with decoupled shadow passes
- Village Blacksmith NPC with idle hammer strike animation
- Full Village Expansion Diorama Scene
"""

from __future__ import annotations

import math
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple, Union
from PIL import Image, ImageDraw

from libresprite_game_mcp.core.aseprite_file import AsepriteProject
from libresprite_game_mcp.core.palettes import RGBA, hex_to_rgba
from libresprite_game_mcp.core.pixel_art_ops import PixelCanvas


# ==============================================================================
# 1. REFERENCE PALETTE CONSTANTS (MATCHING CAINOS TOP-DOWN ADVENTURE STANDARDS)
# ==============================================================================

# Unified dark outline / shadow tone (replaces harsh digital black)
C_DARK_UMBER = hex_to_rgba("#311512")
C_SHADOW_DECAL = (49, 21, 18, 120)  # ~47% alpha warm umber drop shadow

# Wood timber ramp (chestnut / hazelnut)
C_WOOD_DARKEST = hex_to_rgba("#3d2610")
C_WOOD_DARK = hex_to_rgba("#4f2913")
C_WOOD_MID = hex_to_rgba("#593621")
C_WOOD_LIGHT = hex_to_rgba("#7a522c")
C_WOOD_HI = hex_to_rgba("#9c6d3d")

# Stone masonry ramp (warm slate)
C_STONE_DARKEST = hex_to_rgba("#433e38")
C_STONE_DARK = hex_to_rgba("#5c5247")
C_STONE_MID = hex_to_rgba("#676159")
C_STONE_LIGHT = hex_to_rgba("#767468")
C_STONE_HI = hex_to_rgba("#868579")
C_STONE_SPEC = hex_to_rgba("#94928b")

# Metal / Iron / Steel ramp
C_IRON_DARKEST = hex_to_rgba("#1e2226")
C_IRON_DARK = hex_to_rgba("#31363c")
C_IRON_MID = hex_to_rgba("#4b5259")
C_IRON_LIGHT = hex_to_rgba("#6e7780")
C_IRON_HI = hex_to_rgba("#96a1ab")
C_IRON_SPEC = hex_to_rgba("#d2dbe3")

# Roof shingles ramp (slate-blue complement)
C_ROOF_DARK = hex_to_rgba("#29343d")
C_ROOF_MID = hex_to_rgba("#3d4d59")
C_ROOF_LIGHT = hex_to_rgba("#526675")
C_ROOF_HI = hex_to_rgba("#6c8496")

# Foliage olive greens (summer meadow)
C_LEAF_DARK = hex_to_rgba("#444b12")
C_LEAF_SHADOW = hex_to_rgba("#575d16")
C_LEAF_MID = hex_to_rgba("#72751b")
C_LEAF_LIGHT = hex_to_rgba("#8c902b")
C_LEAF_HI = hex_to_rgba("#a2a737")

# Autumn golden foliage
C_AUTUMN_DARK = hex_to_rgba("#78350f")
C_AUTUMN_MID = hex_to_rgba("#b45309")
C_AUTUMN_LIGHT = hex_to_rgba("#d97706")
C_AUTUMN_HI = hex_to_rgba("#eab308")
C_AUTUMN_SPEC = hex_to_rgba("#fef08a")

# Path ochre dirt
C_DIRT_DARK = hex_to_rgba("#6e501b")
C_DIRT_MID = hex_to_rgba("#826224")
C_DIRT_LIGHT = hex_to_rgba("#a88234")
C_DIRT_HI = hex_to_rgba("#bd9842")

# Water
C_WATER_DARK = hex_to_rgba("#1e3a5f")
C_WATER_MID = hex_to_rgba("#2b5b8c")
C_WATER_LIGHT = hex_to_rgba("#3e7bb8")
C_WATER_HI = hex_to_rgba("#6db0eb")


# ==============================================================================
# 2. PROPS GENERATION (WITH DECOUPLED SHADOW PASS)
# ==============================================================================

def generate_blacksmith_anvil(size: int = 32) -> Tuple[Image.Image, Image.Image]:
    """
    Generates a 32x32 Blacksmith Anvil:
    - Heavy forged steel anvil with horn, waist, and base
    - Sturdy banded oak stump block with metal ring
    - Decoupled soft elliptical shadow decal
    Returns (prop_image, shadow_image).
    """
    prop = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    shadow = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    dp = ImageDraw.Draw(prop)
    ds = ImageDraw.Draw(shadow)

    # 1. Shadow Decal (offset slightly bottom-right)
    ds.ellipse([4, 21, 27, 29], fill=C_SHADOW_DECAL)

    # 2. Oak Stump Block
    stump_x0, stump_y0 = 8, 15
    stump_w, stump_h = 16, 12
    # Stump body
    dp.rectangle([stump_x0, stump_y0, stump_x0 + stump_w - 1, stump_y0 + stump_h - 1], fill=C_WOOD_MID, outline=C_DARK_UMBER)
    dp.line([(stump_x0 + 1, stump_y0 + 1), (stump_x0 + 1, stump_y0 + stump_h - 2)], fill=C_WOOD_LIGHT)
    dp.line([(stump_x0 + stump_w - 2, stump_y0 + 1), (stump_x0 + stump_w - 2, stump_y0 + stump_h - 2)], fill=C_WOOD_DARK)
    # Iron reinforcement band around stump
    dp.rectangle([stump_x0, stump_y0 + 5, stump_x0 + stump_w - 1, stump_y0 + 7], fill=C_IRON_MID, outline=C_DARK_UMBER)
    dp.line([(stump_x0 + 1, stump_y0 + 6), (stump_x0 + stump_w - 2, stump_y0 + 6)], fill=C_IRON_HI)
    dp.point((stump_x0 + 4, stump_y0 + 6), fill=C_IRON_SPEC)

    # 3. Forged Steel Anvil
    # Anvil Base Foot
    dp.rectangle([9, 13, 22, 15], fill=C_IRON_MID, outline=C_DARK_UMBER)
    dp.line([(10, 13), (21, 13)], fill=C_IRON_LIGHT)
    # Anvil Waist Column
    dp.rectangle([13, 10, 18, 13], fill=C_IRON_DARK, outline=C_DARK_UMBER)
    # Anvil Face & Horn (Left horn, Flat center, Right step)
    dp.polygon([(6, 8), (11, 7), (25, 7), (25, 10), (13, 10), (6, 8)], fill=C_IRON_MID, outline=C_DARK_UMBER)
    # Flat top face specular highlight
    dp.line([(12, 7), (24, 7)], fill=C_IRON_HI)
    dp.line([(14, 8), (22, 8)], fill=C_IRON_SPEC)
    # Pointed horn tip
    dp.point((6, 8), fill=C_IRON_HI)

    return prop, shadow


def generate_water_well(width: int = 64, height: int = 64) -> Tuple[Image.Image, Image.Image]:
    """
    Generates a 64x64 Village Water Well:
    - Circular stone masonry basin with moss crevices and dark water interior
    - Two sturdy wooden upright posts with iron bracing
    - Gabled slate-blue shingled roof with 3D eave shadows
    - Wooden winch spindle with wound hemp rope, iron crank, and suspended wooden bucket
    - Decoupled ground shadow decal
    Returns (prop_image, shadow_image).
    """
    prop = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    shadow = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    dp = ImageDraw.Draw(prop)
    ds = ImageDraw.Draw(shadow)

    cx = width // 2

    # 1. Shadow Decal (large soft ground ellipse)
    ds.ellipse([8, 42, 55, 60], fill=C_SHADOW_DECAL)

    # 2. Circular Stone Basin (y=36 to y=56)
    basin_y = 36
    # Outer stone ring
    dp.ellipse([cx - 18, basin_y, cx + 18, basin_y + 18], fill=C_STONE_MID, outline=C_DARK_UMBER)
    # Top rim stone blocks
    dp.ellipse([cx - 16, basin_y + 1, cx + 16, basin_y + 15], fill=C_STONE_LIGHT)
    # Inner dark well hole with water reflection
    dp.ellipse([cx - 12, basin_y + 3, cx + 12, basin_y + 13], fill=C_WATER_DARK, outline=C_DARK_UMBER)
    dp.ellipse([cx - 9, basin_y + 5, cx + 9, basin_y + 11], fill=C_WATER_MID)
    dp.line([(cx - 4, basin_y + 7), (cx + 4, basin_y + 7)], fill=C_WATER_LIGHT)

    # Stone basin vertical front wall
    dp.rectangle([cx - 18, basin_y + 8, cx + 18, basin_y + 20], fill=C_STONE_MID, outline=C_DARK_UMBER)
    # Cobblestone mortar lines and individual stones
    for sy in [basin_y + 11, basin_y + 15, basin_y + 19]:
        dp.line([(cx - 17, sy), (cx + 17, sy)], fill=C_STONE_DARK)
    for sx in [cx - 12, cx - 4, cx + 4, cx + 12]:
        dp.line([(sx, basin_y + 8), (sx, basin_y + 11)], fill=C_STONE_DARK)
        dp.line([(sx + 4, basin_y + 12), (sx + 4, basin_y + 15)], fill=C_STONE_DARK)
        dp.line([(sx - 2, basin_y + 16), (sx - 2, basin_y + 19)], fill=C_STONE_DARK)

    # Moss tufts on well base
    dp.point((cx - 14, basin_y + 18), fill=C_LEAF_MID)
    dp.point((cx - 13, basin_y + 17), fill=C_LEAF_LIGHT)
    dp.point((cx + 12, basin_y + 19), fill=C_LEAF_MID)

    # 3. Wooden Upright Posts
    left_post_x = cx - 14
    right_post_x = cx + 12
    post_y0 = 12
    post_y1 = basin_y + 10
    # Left post
    dp.rectangle([left_post_x, post_y0, left_post_x + 2, post_y1], fill=C_WOOD_MID, outline=C_DARK_UMBER)
    dp.line([(left_post_x, post_y0), (left_post_x, post_y1)], fill=C_WOOD_LIGHT)
    # Right post
    dp.rectangle([right_post_x, post_y0, right_post_x + 2, post_y1], fill=C_WOOD_MID, outline=C_DARK_UMBER)
    dp.line([(right_post_x, post_y0), (right_post_x, post_y1)], fill=C_WOOD_LIGHT)

    # Crossbeam connecting posts
    dp.rectangle([left_post_x, post_y0 + 3, right_post_x + 2, post_y0 + 5], fill=C_WOOD_DARK, outline=C_DARK_UMBER)

    # 4. Winch Spindle, Rope & Bucket
    winch_y = post_y0 + 8
    # Spindle cylinder
    dp.rectangle([left_post_x + 3, winch_y, right_post_x - 1, winch_y + 3], fill=C_WOOD_MID, outline=C_DARK_UMBER)
    # Wound hemp rope coil (ochre/tan)
    dp.rectangle([cx - 4, winch_y, cx + 4, winch_y + 3], fill=C_DIRT_HI, outline=C_DIRT_DARK)
    # Hanging rope descending into well
    dp.line([(cx, winch_y + 4), (cx, basin_y + 4)], fill=C_DIRT_HI)
    # Iron crank handle on right post
    dp.line([(right_post_x + 3, winch_y + 1), (right_post_x + 6, winch_y + 1)], fill=C_IRON_HI)
    dp.line([(right_post_x + 6, winch_y + 1), (right_post_x + 6, winch_y + 5)], fill=C_IRON_HI)
    dp.point((right_post_x + 6, winch_y + 5), fill=C_IRON_SPEC)

    # Small wooden bucket hanging on well rim (at x=cx+6, y=basin_y+1)
    bk_x = cx + 5
    bk_y = basin_y + 1
    dp.rectangle([bk_x, bk_y, bk_x + 5, bk_y + 6], fill=C_WOOD_LIGHT, outline=C_DARK_UMBER)
    dp.line([(bk_x, bk_y + 3), (bk_x + 5, bk_y + 3)], fill=C_IRON_MID)
    dp.line([(bk_x, bk_y), (bk_x + 2, bk_y - 3), (bk_x + 5, bk_y)], fill=C_IRON_HI)  # metal arch handle

    # 5. Gabled Slate-Blue Shingled Roof (y=2 to y=15)
    roof_w = 42
    # Roof triangular truss eave
    dp.polygon([(cx, 2), (cx - 20, 14), (cx + 20, 14)], fill=C_ROOF_MID, outline=C_DARK_UMBER)
    # Sunlit left slope (facing top-left)
    dp.polygon([(cx, 2), (cx - 20, 14), (cx, 14)], fill=C_ROOF_LIGHT)
    dp.line([(cx, 2), (cx - 20, 14)], fill=C_ROOF_HI)
    # Shadowed right slope
    dp.polygon([(cx, 2), (cx + 20, 14), (cx, 14)], fill=C_ROOF_DARK)
    # Shingle horizontal rows
    for ry in [5, 8, 11]:
        dp.line([(cx - 18 + int((ry - 2) * 1.2), ry), (cx, ry)], fill=C_ROOF_HI)
        dp.line([(cx, ry), (cx + 18 - int((ry - 2) * 1.2), ry)], fill=C_ROOF_DARK)
    # Roof peak ridge cap
    dp.line([(cx, 1), (cx, 3)], fill=C_ROOF_HI)

    return prop, shadow


def generate_market_cart(width: int = 64, height: int = 64) -> Tuple[Image.Image, Image.Image]:
    """
    Generates a 64x64 Merchant Fruit & Vegetable Market Cart:
    - Wooden two-wheeled handcart with timber planks and spoked wheels
    - Red & cream striped canvas awning with scalloped valance
    - Crates of red apples and green melons on display
    - Decoupled ground shadow decal
    Returns (prop_image, shadow_image).
    """
    prop = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    shadow = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    dp = ImageDraw.Draw(prop)
    ds = ImageDraw.Draw(shadow)

    cx = width // 2

    # 1. Shadow Decal
    ds.ellipse([6, 38, 57, 56], fill=C_SHADOW_DECAL)

    # 2. Spoked Wooden Wheels (Left at x=10, Right at x=50, y=36 to 52)
    for wx in [12, 48]:
        # Wheel rim
        dp.ellipse([wx - 6, 36, wx + 6, 48], fill=C_WOOD_DARK, outline=C_DARK_UMBER)
        dp.ellipse([wx - 4, 38, wx + 4, 46], fill=(0, 0, 0, 0), outline=C_WOOD_LIGHT)
        # Axle hub
        dp.rectangle([wx - 1, 41, wx + 1, 43], fill=C_IRON_HI, outline=C_DARK_UMBER)
        # Spokes
        dp.line([(wx, 37), (wx, 47)], fill=C_WOOD_LIGHT)
        dp.line([(wx - 5, 42), (wx + 5, 42)], fill=C_WOOD_LIGHT)

    # 3. Wooden Cart Bed Box (y=24 to y=38)
    dp.rectangle([10, 24, 53, 38], fill=C_WOOD_MID, outline=C_DARK_UMBER)
    dp.line([(10, 24), (53, 24)], fill=C_WOOD_LIGHT)
    # Side plank dividers
    for px in [20, 31, 42]:
        dp.line([(px, 24), (px, 38)], fill=C_WOOD_DARK)

    # Cart pull handles extending left
    dp.line([(10, 30), (2, 34)], fill=C_WOOD_LIGHT, width=2)
    dp.line([(10, 32), (2, 36)], fill=C_WOOD_DARK, width=2)

    # 4. Displayed Goods inside Cart
    # Crate 1: Bright red apples (x=13 to 29)
    dp.rectangle([13, 21, 29, 27], fill=C_WOOD_DARK, outline=C_DARK_UMBER)
    for ax, ay in [(15, 20), (19, 19), (23, 20), (27, 21), (17, 23), (21, 23), (25, 23)]:
        dp.ellipse([ax - 1, ay - 1, ax + 2, ay + 2], fill=hex_to_rgba("#dc2626"))
        dp.point((ax, ay - 1), fill=hex_to_rgba("#fca5a5"))  # specular highlight

    # Crate 2: Green watermelons / cabbages (x=33 to 50)
    dp.rectangle([33, 21, 50, 27], fill=C_WOOD_DARK, outline=C_DARK_UMBER)
    for gx, gy in [(36, 20), (41, 19), (46, 20), (38, 23), (44, 23)]:
        dp.ellipse([gx - 2, gy - 2, gx + 2, gy + 2], fill=C_LEAF_MID)
        dp.line([(gx - 1, gy - 2), (gx + 1, gy - 2)], fill=C_LEAF_LIGHT)

    # 5. Awning Upright Corner Posts
    for px in [12, 51]:
        dp.line([(px, 8), (px, 25)], fill=C_WOOD_LIGHT, width=2)
        dp.line([(px + 1, 8), (px + 1, 25)], fill=C_WOOD_DARK)

    # 6. Red & Cream Striped Canvas Awning (y=4 to y=14)
    # Awning sloped roof
    c_red = hex_to_rgba("#b91c1c")
    c_red_hi = hex_to_rgba("#ef4444")
    c_cream = hex_to_rgba("#fef3c7")
    c_cream_shadow = hex_to_rgba("#fde68a")

    # Striped polygon roof
    stripes = [(8, 14, c_red, c_red_hi), (14, 20, c_cream, c_cream_shadow),
               (20, 26, c_red, c_red_hi), (26, 32, c_cream, c_cream_shadow),
               (32, 38, c_red, c_red_hi), (38, 44, c_cream, c_cream_shadow),
               (44, 50, c_red, c_red_hi), (50, 56, c_cream, c_cream_shadow)]

    for x0, x1, col, hi in stripes:
        dp.polygon([(x0, 8), (x1, 8), (x1 + 1, 14), (x0 + 1, 14)], fill=col)
        dp.line([(x0, 8), (x1, 8)], fill=hi)
        # Scalloped bottom fringe
        mid_scallop = (x0 + x1) // 2
        dp.point((mid_scallop, 15), fill=col)

    # Top peak ridge of canopy
    dp.line([(8, 8), (56, 8)], fill=C_DARK_UMBER)
    dp.line([(8, 14), (56, 14)], fill=C_DARK_UMBER)

    return prop, shadow


def generate_notice_board(size: int = 32) -> Tuple[Image.Image, Image.Image]:
    """
    Generates a 32x32 Village Quest Notice Board:
    - Dual wooden posts with timber backboard
    - Shingled gabled mini-roof cap
    - 3 pinned parchment quest notices with wax seals
    - Decoupled drop shadow
    Returns (prop_image, shadow_image).
    """
    prop = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    shadow = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    dp = ImageDraw.Draw(prop)
    ds = ImageDraw.Draw(shadow)

    # 1. Shadow Decal
    ds.ellipse([4, 23, 27, 29], fill=C_SHADOW_DECAL)

    # 2. Wooden Posts (x=7 and x=23, y=10 to 26)
    dp.rectangle([7, 10, 8, 26], fill=C_WOOD_MID, outline=C_DARK_UMBER)
    dp.rectangle([23, 10, 24, 26], fill=C_WOOD_MID, outline=C_DARK_UMBER)
    dp.line([(7, 10), (7, 26)], fill=C_WOOD_LIGHT)
    dp.line([(23, 10), (23, 26)], fill=C_WOOD_LIGHT)

    # 3. Main Timber Bulletin Board (x=5 to 26, y=8 to 20)
    dp.rectangle([5, 8, 26, 20], fill=C_WOOD_MID, outline=C_DARK_UMBER)
    dp.line([(6, 12), (25, 12)], fill=C_WOOD_DARK)
    dp.line([(6, 16), (25, 16)], fill=C_WOOD_DARK)

    # 4. Pinned Parchment Quest Notes
    c_parch = hex_to_rgba("#fef3c7")
    c_parch_edge = hex_to_rgba("#d97706")
    c_seal = hex_to_rgba("#dc2626")
    c_text = hex_to_rgba("#78350f")

    # Note 1 (Left)
    dp.rectangle([7, 10, 13, 16], fill=c_parch, outline=c_parch_edge)
    dp.point((10, 10), fill=c_seal)  # red wax pin
    dp.line([(8, 12), (12, 12)], fill=c_text)
    dp.line([(8, 14), (11, 14)], fill=c_text)

    # Note 2 (Right, slightly tilted)
    dp.rectangle([16, 10, 23, 15], fill=c_parch, outline=c_parch_edge)
    dp.point((19, 10), fill=c_seal)
    dp.line([(17, 12), (22, 12)], fill=c_text)
    dp.line([(17, 14), (20, 14)], fill=c_text)

    # Note 3 (Bottom center, small reward poster)
    dp.rectangle([11, 14, 18, 19], fill=c_parch, outline=c_parch_edge)
    dp.point((14, 14), fill=c_seal)
    dp.line([(12, 16), (17, 16)], fill=c_text)

    # 5. Shingled Mini-Roof Overhang (y=4 to y=8)
    dp.polygon([(16, 4), (4, 8), (27, 8)], fill=C_ROOF_MID, outline=C_DARK_UMBER)
    dp.polygon([(16, 4), (4, 8), (16, 8)], fill=C_ROOF_LIGHT)
    dp.line([(16, 4), (4, 8)], fill=C_ROOF_HI)
    dp.line([(5, 8), (26, 8)], fill=C_ROOF_DARK)

    return prop, shadow


def build_animated_stone_firepit(size: int = 32) -> Tuple[AsepriteProject, List[Image.Image], Image.Image]:
    """
    Generates an animated 32x32 Village Campfire / Stone Firepit:
    - Ring of textured river stones with moss
    - Glowing ember bed and crossed firewood logs
    - 4-frame animated dancing flame and smoke embers loop
    - Decoupled ground shadow decal
    Returns (AsepriteProject, List[PIL.Image], shadow_image).
    """
    shadow = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    ds = ImageDraw.Draw(shadow)
    # Circular ground shadow
    ds.ellipse([3, 14, 28, 27], fill=C_SHADOW_DECAL)

    frames: List[Image.Image] = []
    flame_heights = [12, 14, 13, 15]

    for frame_idx, fh in enumerate(flame_heights):
        img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)

        # 1. Ring of Cobblestones (y=16 to y=26)
        stone_coords = [
            (6, 19, 4, 3), (10, 22, 5, 3), (16, 23, 5, 3), (22, 21, 4, 3),
            (25, 18, 4, 3), (21, 16, 5, 3), (15, 15, 5, 3), (9, 16, 4, 3)
        ]
        for sx, sy, sw, sh in stone_coords:
            d.ellipse([sx - sw//2, sy - sh//2, sx + sw//2, sy + sh//2], fill=C_STONE_MID, outline=C_DARK_UMBER)
            d.line([(sx - sw//2 + 1, sy - sh//2 + 1), (sx + sw//2 - 1, sy - sh//2 + 1)], fill=C_STONE_HI)

        # 2. Dark Ash Bed & Burning Charcoal
        d.ellipse([10, 16, 21, 22], fill=hex_to_rgba("#1c1917"), outline=C_DARK_UMBER)
        d.point((14, 18), fill=hex_to_rgba("#ea580c"))
        d.point((17, 19), fill=hex_to_rgba("#dc2626"))
        d.point((15, 20), fill=hex_to_rgba("#f59e0b"))

        # 3. Crossed Wooden Firewood Logs
        d.line([(9, 21), (22, 17)], fill=C_WOOD_DARK, width=2)
        d.line([(9, 17), (22, 21)], fill=C_WOOD_DARK, width=2)
        d.line([(10, 21), (21, 17)], fill=C_WOOD_LIGHT)

        # 4. Animated Flame Body
        cx = size // 2
        cy = 19
        sway = int(math.sin(frame_idx * math.pi / 2.0) * 2)

        # Outer orange flame
        d.polygon([
            (cx - 5, cy), (cx - 3, cy - int(fh * 0.6)),
            (cx + sway, cy - fh),
            (cx + 3, cy - int(fh * 0.5)), (cx + 5, cy)
        ], fill=hex_to_rgba("#ea580c"))

        # Mid bright yellow flame
        d.polygon([
            (cx - 3, cy), (cx - 2, cy - int(fh * 0.4)),
            (cx + sway // 2, cy - int(fh * 0.75)),
            (cx + 2, cy - int(fh * 0.4)), (cx + 3, cy)
        ], fill=hex_to_rgba("#fde047"))

        # Inner white-hot core
        d.polygon([
            (cx - 1, cy), (cx, cy - int(fh * 0.45)), (cx + 1, cy)
        ], fill=hex_to_rgba("#ffffff"))

        # Floating spark / ember particle
        spark_y = cy - fh - 3 - (frame_idx % 3)
        spark_x = cx + sway + ((frame_idx * 2) % 5 - 2)
        d.point((spark_x, spark_y), fill=hex_to_rgba("#fef08a"))

        frames.append(img)

    project = AsepriteProject(width=size, height=size)
    project.add_layer("Campfire")
    for f in frames:
        project.add_animation_frame(duration_ms=120, layer_images={"Campfire": f})

    return project, frames, shadow


# ==============================================================================
# 3. NATURE & PLANTS (WITH DECOUPLED SHADOW PASS)
# ==============================================================================

def generate_autumn_golden_oak(width: int = 64, height: int = 64) -> Tuple[Image.Image, Image.Image]:
    """
    Generates a 64x64 Autumn Golden Oak Tree:
    - Ancient twisted gnarled trunk with mossy roots
    - Multi-clustered spherical amber/gold foliage canopy (#92400e -> #fde047)
    - Negative-space sky holes between leaf lobes
    - Decoupled circular ground shadow decal
    Returns (tree_image, shadow_image).
    """
    tree = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    shadow = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    dt = ImageDraw.Draw(tree)
    ds = ImageDraw.Draw(shadow)

    cx = width // 2

    # 1. Ground Shadow Decal
    ds.ellipse([10, 44, 53, 60], fill=C_SHADOW_DECAL)

    # 2. Gnarled Trunk & Exposed Roots
    # Roots
    dt.polygon([(cx - 8, 52), (cx - 16, 58), (cx - 4, 55)], fill=C_WOOD_DARKEST)
    dt.polygon([(cx + 8, 52), (cx + 16, 58), (cx + 4, 55)], fill=C_WOOD_DARKEST)
    # Trunk column
    dt.polygon([(cx - 6, 26), (cx + 6, 26), (cx + 9, 54), (cx - 9, 54)], fill=C_WOOD_DARK, outline=C_DARK_UMBER)
    # Bark texture & highlight on sunlit left edge
    dt.line([(cx - 7, 30), (cx - 8, 52)], fill=C_WOOD_LIGHT)
    dt.line([(cx - 2, 34), (cx - 3, 50)], fill=C_WOOD_HI)
    dt.line([(cx + 4, 32), (cx + 5, 51)], fill=C_WOOD_DARKEST)

    # Asymmetrical branch splits
    dt.line([(cx - 4, 34), (cx - 14, 26)], fill=C_WOOD_DARK, width=2)
    dt.line([(cx + 4, 32), (cx + 15, 24)], fill=C_WOOD_DARK, width=2)

    # 3. Volumetric Spherical Foliage Clusters (Autumn Amber / Gold)
    # (offset_x, offset_y, radius)
    clusters = [
        # Base canopy shadow blobs
        (0, 18, 20),
        (-14, 16, 15),
        (14, 15, 16),
        (-8, 8, 14),
        (8, 7, 15),
        (0, 4, 13),
    ]

    # Step 1: Deep shadow volume base
    for ox, oy, rad in clusters:
        dt.ellipse([cx + ox - rad, oy - rad // 2, cx + ox + rad, oy + rad], fill=C_AUTUMN_DARK)

    # Step 2: Body mid-tone
    for ox, oy, rad in clusters:
        dt.ellipse([cx + ox - rad + 1, oy - rad // 2, cx + ox + rad - 1, oy + rad - 3], fill=C_AUTUMN_MID)

    # Step 3: Top-left sunlight highlight crowns
    for ox, oy, rad in clusters:
        dt.ellipse([cx + ox - rad + 2, oy - rad // 2, cx + ox + rad - 3, oy + 2], fill=C_AUTUMN_LIGHT)
        # Specular glint rim
        dt.arc([cx + ox - rad + 3, oy - rad // 2, cx + ox + rad - 4, oy + 4], start=180, end=300, fill=C_AUTUMN_HI, width=2)

    # Step 4: Negative space sky cutouts between canopy lobes
    dt.ellipse([cx - 4, 14, cx + 1, 18], fill=(0, 0, 0, 0))
    dt.ellipse([cx + 6, 12, cx + 9, 15], fill=(0, 0, 0, 0))

    return tree, shadow


def generate_berry_bush(size: int = 32) -> Tuple[Image.Image, Image.Image]:
    """
    Generates a 32x32 Wild Berry Bush:
    - Multi-lobed olive green foliage mound
    - Ripe red berries scattered with highlights
    - Decoupled round shadow decal
    Returns (bush_image, shadow_image).
    """
    bush = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    shadow = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    db = ImageDraw.Draw(bush)
    ds = ImageDraw.Draw(shadow)

    cx = size // 2

    # 1. Shadow Decal
    ds.ellipse([3, 19, 28, 29], fill=C_SHADOW_DECAL)

    # 2. Foliage Lobes
    lobes = [
        (cx - 6, 18, 9), (cx + 6, 18, 9), (cx, 13, 10), (cx - 4, 11, 8), (cx + 4, 11, 8)
    ]
    for lx, ly, r in lobes:
        db.ellipse([lx - r, ly - r, lx + r, ly + r], fill=C_LEAF_SHADOW)
        db.ellipse([lx - r + 1, ly - r + 1, lx + r - 1, ly + r - 2], fill=C_LEAF_MID)
        db.ellipse([lx - r + 2, ly - r + 1, lx + r - 2, ly - 1], fill=C_LEAF_LIGHT)

    # 3. Bright Red Berries
    berry_coords = [(cx - 8, 17), (cx - 3, 13), (cx + 2, 11), (cx + 7, 15), (cx - 5, 21), (cx + 4, 20), (cx + 8, 19)]
    for bx, by in berry_coords:
        db.ellipse([bx - 1, by - 1, bx + 1, by + 1], fill=hex_to_rgba("#dc2626"))
        db.point((bx, by - 1), fill=hex_to_rgba("#fca5a5"))  # specular dot

    return bush, shadow


# ==============================================================================
# 4. NEW VILLAGE NPC: BLACKSMITH (WITH ANIMATION & SHADOW)
# ==============================================================================

def build_animated_blacksmith_npc(size: int = 32) -> Tuple[AsepriteProject, List[Image.Image], Image.Image]:
    """
    Generates a 32x32 Village Blacksmith NPC:
    - Sturdy top-down character matching the 32x32 reference proportions
    - Brown leather apron, rolled-up cream tunic sleeves, heavy work boots, thick beard
    - Wielding an iron forging hammer
    - 4-frame animated idle & rhythmic hammer raise/strike animation
    - Decoupled character foot shadow decal
    Returns (AsepriteProject, List[PIL.Image], shadow_image).
    """
    shadow = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    ds = ImageDraw.Draw(shadow)
    # Character foot shadow (16x8 ellipse under feet)
    ds.ellipse([8, 22, 23, 28], fill=C_SHADOW_DECAL)

    frames: List[Image.Image] = []
    # 4 animation frame states for hammer strike: [Idle Rest, Raise Hammer, Apex High, Strike Impact]
    hammer_angles = [0, -1, -3, 1]

    for frame_idx, h_off in enumerate(hammer_angles):
        img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)

        cx = size // 2
        cy = 16

        # 1. Heavy Work Boots (y=21 to 24)
        d.rectangle([cx - 5, cy + 5, cx - 2, cy + 8], fill=C_WOOD_DARK, outline=C_DARK_UMBER)
        d.rectangle([cx + 2, cy + 5, cx + 5, cy + 8], fill=C_WOOD_DARK, outline=C_DARK_UMBER)
        d.line([(cx - 5, cy + 8), (cx - 2, cy + 8)], fill=hex_to_rgba("#1c1917"))
        d.line([(cx + 2, cy + 8), (cx + 5, cy + 8)], fill=hex_to_rgba("#1c1917"))

        # 2. Body: Dark Tunic & Sturdy Leather Apron (y=10 to 20)
        d.rectangle([cx - 6, cy - 6, cx + 6, cy + 4], fill=hex_to_rgba("#475569"), outline=C_DARK_UMBER)
        # Leather Apron over chest and waist
        d.polygon([
            (cx - 4, cy - 4), (cx + 4, cy - 4),
            (cx + 5, cy + 3), (cx - 5, cy + 3)
        ], fill=C_WOOD_MID, outline=C_DARK_UMBER)
        # Apron straps & belt
        d.line([(cx - 3, cy - 5), (cx - 3, cy - 1)], fill=C_WOOD_LIGHT)
        d.line([(cx + 3, cy - 5), (cx + 3, cy - 1)], fill=C_WOOD_LIGHT)
        d.line([(cx - 5, cy), (cx + 5, cy)], fill=C_WOOD_DARKEST)
        d.point((cx, cy), fill=C_IRON_HI)  # brass buckle

        # 3. Head & Face (y=2 to 10)
        # Skin tone
        c_skin = hex_to_rgba("#e2b188")
        c_skin_shadow = hex_to_rgba("#c48a60")
        d.rectangle([cx - 4, cy - 14, cx + 4, cy - 7], fill=c_skin, outline=C_DARK_UMBER)
        # Eyes
        d.point((cx - 2, cy - 11), fill=C_DARK_UMBER)
        d.point((cx + 2, cy - 11), fill=C_DARK_UMBER)

        # Thick Auburn Beard & Mustache
        c_hair = hex_to_rgba("#78350f")
        c_hair_hi = hex_to_rgba("#b45309")
        d.rectangle([cx - 4, cy - 9, cx + 4, cy - 5], fill=c_hair, outline=C_DARK_UMBER)
        d.line([(cx - 2, cy - 9), (cx + 2, cy - 9)], fill=c_hair_hi)
        # Hair top
        d.rectangle([cx - 5, cy - 15, cx + 5, cy - 13], fill=c_hair, outline=C_DARK_UMBER)
        d.line([(cx - 3, cy - 14), (cx + 3, cy - 14)], fill=c_hair_hi)

        # 4. Arms & Forging Hammer
        # Left Arm (resting at hip)
        d.rectangle([cx - 8, cy - 5, cx - 6, cy + 1], fill=c_skin, outline=C_DARK_UMBER)
        d.rectangle([cx - 8, cy + 1, cx - 6, cy + 3], fill=C_WOOD_DARKEST)  # leather glove

        # Right Arm & Forging Hammer (animates up and down)
        arm_y = cy - 4 + h_off
        d.rectangle([cx + 6, arm_y, cx + 9, arm_y + 4], fill=c_skin, outline=C_DARK_UMBER)
        d.rectangle([cx + 7, arm_y + 4, cx + 9, arm_y + 6], fill=C_WOOD_DARKEST)  # glove

        # Hammer Wooden Handle
        d.line([(cx + 8, arm_y + 5), (cx + 8, arm_y - 4)], fill=C_WOOD_LIGHT, width=2)
        # Hammer Head (Heavy rectangular iron block)
        ham_head_y = arm_y - 6
        d.rectangle([cx + 5, ham_head_y, cx + 11, ham_head_y + 3], fill=C_IRON_MID, outline=C_DARK_UMBER)
        d.line([(cx + 5, ham_head_y), (cx + 11, ham_head_y)], fill=C_IRON_SPEC)

        frames.append(img)

    project = AsepriteProject(width=size, height=size)
    project.add_layer("Blacksmith_NPC")
    for f in frames:
        project.add_animation_frame(duration_ms=160, layer_images={"Blacksmith_NPC": f})

    return project, frames, shadow


# ==============================================================================
# 5. MASTER VILLAGE EXPANSION DIORAMA SCENE
# ==============================================================================

def build_village_expansion_diorama(width: int = 384, height: int = 256) -> Dict[str, Any]:
    """
    Composites a publication-ready Top-Down Village Diorama:
    - Layer 0: Ground autotiles (Meadow Grass & Cobblestone Path)
    - Layer 1: Decoupled shadow decals pass (TX Shadow)
    - Layer 2: Props & Structures (Water Well, Market Cart, Anvil, Notice Board, Firepit, Oak Tree, Bush)
    - Layer 3: Blacksmith NPC
    Returns dict with composite image and separated layer passes.
    """
    # Create separated layer images
    layer_ground = Image.new("RGBA", (width, height), hex_to_rgba("#72751b"))
    layer_shadows = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    layer_props = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    layer_entities = Image.new("RGBA", (width, height), (0, 0, 0, 0))

    dg = ImageDraw.Draw(layer_ground)

    # 1. Base Ground: Dirt path traversing diagonally through grass
    # Winding path (ochre) from bottom-left to top-right
    for py in range(height):
        t = py / height
        path_cx = int(80 + 180 * (1.0 - t) + 15 * math.sin(py * 0.05))
        pw = 38
        dg.rectangle([path_cx - pw, py, path_cx + pw, py], fill=C_DIRT_MID)
        # Path borders
        dg.line([(path_cx - pw, py), (path_cx - pw + 2, py)], fill=C_DIRT_DARK)
        dg.line([(path_cx + pw - 2, py), (path_cx + pw, py)], fill=C_DIRT_LIGHT)

    # Cobblestone courtyard area around well and smithy (x=160 to 320, y=80 to 200)
    for cy in range(70, 210, 16):
        for cx in range(150, 330, 16):
            dg.rectangle([cx, cy, cx + 15, cy + 15], fill=C_STONE_MID, outline=C_STONE_DARK)
            dg.line([(cx + 1, cy + 1), (cx + 14, cy + 1)], fill=C_STONE_HI)

    # 2. Generate and place New Assets
    # A. Water Well (64x64) at (210, 80)
    well_prop, well_shadow = generate_water_well(64, 64)
    layer_shadows.alpha_composite(well_shadow, (210, 80))
    layer_props.alpha_composite(well_prop, (210, 80))

    # B. Market Cart (64x64) at (40, 140)
    cart_prop, cart_shadow = generate_market_cart(64, 64)
    layer_shadows.alpha_composite(cart_shadow, (40, 140))
    layer_props.alpha_composite(cart_prop, (40, 140))

    # C. Autumn Golden Oak (64x64) at (290, 40)
    oak_prop, oak_shadow = generate_autumn_golden_oak(64, 64)
    layer_shadows.alpha_composite(oak_shadow, (290, 40))
    layer_props.alpha_composite(oak_prop, (290, 40))

    # D. Blacksmith Anvil (32x32) at (175, 145)
    anvil_prop, anvil_shadow = generate_blacksmith_anvil(32)
    layer_shadows.alpha_composite(anvil_shadow, (175, 145))
    layer_props.alpha_composite(anvil_prop, (175, 145))

    # E. Notice Board (32x32) at (120, 100)
    board_prop, board_shadow = generate_notice_board(32)
    layer_shadows.alpha_composite(board_shadow, (120, 100))
    layer_props.alpha_composite(board_prop, (120, 100))

    # F. Animated Stone Firepit (32x32) at (110, 160)
    fp_proj, fp_frames, fp_shadow = build_animated_stone_firepit(32)
    layer_shadows.alpha_composite(fp_shadow, (110, 160))
    layer_props.alpha_composite(fp_frames[0], (110, 160))

    # G. Berry Bushes (32x32) at (20, 60) and (330, 180)
    bush_prop, bush_shadow = generate_berry_bush(32)
    layer_shadows.alpha_composite(bush_shadow, (20, 60))
    layer_props.alpha_composite(bush_prop, (20, 60))
    layer_shadows.alpha_composite(bush_shadow, (330, 180))
    layer_props.alpha_composite(bush_prop, (330, 180))

    # H. Blacksmith NPC (32x32) at (195, 142)
    smith_proj, smith_frames, smith_shadow = build_animated_blacksmith_npc(32)
    layer_shadows.alpha_composite(smith_shadow, (195, 142))
    layer_entities.alpha_composite(smith_frames[0], (195, 142))

    # 3. Final Composite
    composite = layer_ground.copy()
    composite.alpha_composite(layer_shadows)
    composite.alpha_composite(layer_props)
    composite.alpha_composite(layer_entities)

    # 4. Multi-layer Aseprite Project
    project = AsepriteProject(width=width, height=height)
    project.add_layer("Ground")
    project.add_layer("Shadows")
    project.add_layer("Props_and_Plants")
    project.add_layer("Entities")

    project.add_animation_frame(
        duration_ms=100,
        layer_images={
            "Ground": layer_ground,
            "Shadows": layer_shadows,
            "Props_and_Plants": layer_props,
            "Entities": layer_entities,
        }
    )

    return {
        "composite": composite,
        "layer_ground": layer_ground,
        "layer_shadows": layer_shadows,
        "layer_props": layer_props,
        "layer_entities": layer_entities,
        "project": project,
    }


# Convenient alias for generator convention
generate_village_expansion_diorama = build_village_expansion_diorama


def generate_village_expansion_showcase(output_path: Optional[Path] = None) -> Image.Image:
    """
    Generates a master presentation sheet showcasing all top-down village expansion assets:
    - Individual props and nature elements with decoupled shadow decal architecture
    - Frame-by-frame animation strips for the animated firepit and blacksmith NPC
    - Decoupled shadow pass demonstration
    - Complete 384x256 village expansion diorama
    """
    from libresprite_game_mcp.generators.ui_generator import draw_bitmap_text

    width, height = 420, 470
    sheet = Image.new("RGBA", (width, height), hex_to_rgba("#181412"))
    d = ImageDraw.Draw(sheet)

    # 1. Subtle background grid
    for y in range(0, height, 16):
        d.line([(0, y), (width - 1, y)], fill=(49, 21, 18, 90))
    for x in range(0, width, 16):
        d.line([(x, 0), (x, height - 1)], fill=(49, 21, 18, 90))

    # 2. Header
    draw_bitmap_text(sheet, "TOP-DOWN VILLAGE EXPANSION", 18, 10, hex_to_rgba("#bd9842"), font_type="5x7", scale=2, shadow_color=C_DARK_UMBER)
    draw_bitmap_text(sheet, "CAINOS REFERENCE STANDARD: 32X32 GRID & DECOUPLED SHADOW DECALS", 18, 28, hex_to_rgba("#a88234"), font_type="3x5", shadow_color=C_DARK_UMBER)

    # 3. Top Row Props (64x64 and 32x32)
    # Oak
    oak_prop, oak_shadow = generate_autumn_golden_oak(64, 64)
    sheet.alpha_composite(oak_shadow, (16, 42))
    sheet.alpha_composite(oak_prop, (16, 42))
    draw_bitmap_text(sheet, "GOLDEN OAK", 22, 108, hex_to_rgba("#eab308"), font_type="3x5", shadow_color=C_DARK_UMBER)

    # Well
    well_prop, well_shadow = generate_water_well(64, 64)
    sheet.alpha_composite(well_shadow, (90, 42))
    sheet.alpha_composite(well_prop, (90, 42))
    draw_bitmap_text(sheet, "WATER WELL", 96, 108, hex_to_rgba("#82939e"), font_type="3x5", shadow_color=C_DARK_UMBER)

    # Cart
    cart_prop, cart_shadow = generate_market_cart(64, 64)
    sheet.alpha_composite(cart_shadow, (164, 42))
    sheet.alpha_composite(cart_prop, (164, 42))
    draw_bitmap_text(sheet, "MARKET CART", 168, 108, hex_to_rgba("#d97706"), font_type="3x5", shadow_color=C_DARK_UMBER)

    # Anvil (32x32)
    anvil_prop, anvil_shadow = generate_blacksmith_anvil(32)
    sheet.alpha_composite(anvil_shadow, (238, 44))
    sheet.alpha_composite(anvil_prop, (238, 44))
    draw_bitmap_text(sheet, "ANVIL", 244, 78, hex_to_rgba("#9c6d3d"), font_type="3x5", shadow_color=C_DARK_UMBER)

    # Board (32x32)
    board_prop, board_shadow = generate_notice_board(32)
    sheet.alpha_composite(board_shadow, (280, 44))
    sheet.alpha_composite(board_prop, (280, 44))
    draw_bitmap_text(sheet, "BOARD", 286, 78, hex_to_rgba("#9c6d3d"), font_type="3x5", shadow_color=C_DARK_UMBER)

    # Bush (32x32)
    bush_prop, bush_shadow = generate_berry_bush(32)
    sheet.alpha_composite(bush_shadow, (322, 44))
    sheet.alpha_composite(bush_prop, (322, 44))
    draw_bitmap_text(sheet, "BUSH", 330, 78, hex_to_rgba("#72751b"), font_type="3x5", shadow_color=C_DARK_UMBER)

    # Decoupled Shadow Concept card
    d.rectangle([238, 86, 404, 114], fill=(24, 20, 18, 220), outline=hex_to_rgba("#593621"))
    sheet.alpha_composite(anvil_shadow, (244, 84))
    draw_bitmap_text(sheet, "SHADOW DECAL PASS", 280, 92, hex_to_rgba("#bd9842"), font_type="3x5", shadow_color=C_DARK_UMBER)
    draw_bitmap_text(sheet, "#311512 @ 47% ALPHA", 280, 102, hex_to_rgba("#8c902b"), font_type="3x5", shadow_color=C_DARK_UMBER)

    # 4. Animated Entities Strips
    # Firepit strip (4 frames)
    _, fp_frames, fp_shadow = build_animated_stone_firepit(32)
    draw_bitmap_text(sheet, "ANIMATED FIREPIT (4 FRAMES):", 18, 120, hex_to_rgba("#eab308"), font_type="3x5", shadow_color=C_DARK_UMBER)
    for i, f in enumerate(fp_frames):
        fx = 18 + i * 34
        sheet.alpha_composite(fp_shadow, (fx, 130))
        sheet.alpha_composite(f, (fx, 130))

    # Blacksmith strip (4 frames)
    _, smith_frames, smith_shadow = build_animated_blacksmith_npc(32)
    draw_bitmap_text(sheet, "ANIMATED BLACKSMITH NPC (HAMMER STRIKE):", 170, 120, hex_to_rgba("#bd9842"), font_type="3x5", shadow_color=C_DARK_UMBER)
    for i, f in enumerate(smith_frames):
        sx = 170 + i * 34
        sheet.alpha_composite(smith_shadow, (sx, 130))
        sheet.alpha_composite(f, (sx, 130))

    # Decoupled shadow comparison
    sheet.alpha_composite(smith_shadow, (320, 130))
    sheet.alpha_composite(smith_frames[0], (356, 130))
    smith_comp = smith_shadow.copy()
    smith_comp.alpha_composite(smith_frames[0])
    sheet.alpha_composite(smith_comp, (386, 130))
    draw_bitmap_text(sheet, "SHADOW+SPRITE", 330, 164, hex_to_rgba("#a88234"), font_type="3x5", shadow_color=C_DARK_UMBER)

    # 5. Diorama Scene (384x256)
    draw_bitmap_text(sheet, "VILLAGE EXPANSION DIORAMA (MULTI-LAYER PRODUCTION SCENE):", 18, 178, hex_to_rgba("#bd9842"), font_type="3x5", shadow_color=C_DARK_UMBER)
    diorama_res = generate_village_expansion_diorama(384, 256)
    diorama_img = diorama_res["composite"]
    d.rectangle([17, 191, 18 + 384 + 1, 192 + 256 + 1], outline=hex_to_rgba("#593621"), width=2)
    sheet.alpha_composite(diorama_img, (18, 192))

    if output_path:
        out_p = Path(output_path)
        out_p.parent.mkdir(parents=True, exist_ok=True)
        sheet.save(out_p)

    return sheet
