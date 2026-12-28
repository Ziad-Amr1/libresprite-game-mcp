"""
Organic Vegetation and Tree Anatomy Engine:
Implements realistic stylized pixel art vegetation based on botanical anatomy
and reference study of TX Plant, TX Tileset Wall, and Cainos production standards.

Features:
1. Anatomical Tree Generation (Root flare, trunk bark, branch scaffold, organic canopy, sky-holes)
2. Structural Distinction:
   - Trees (elevated canopies, visible trunk/branches, high clearance)
   - Bushes (low, wide dense hummocks, branches at soil level)
   - Shrubs (multi-stem woody branches, airy irregular leaf clumps)
   - Ground Flora & Wall Crevice Plants (small fronds in soil/mortar seams)
3. Free-standing Vertical Stone Walls vs Retaining Walls vs Cliff Overhangs vs Ground Paving
"""

from __future__ import annotations

import math
from pathlib import Path
from typing import Dict, Tuple, List, Optional
from PIL import Image, ImageDraw

from libresprite_game_mcp.core.palettes import hex_to_rgba
from libresprite_game_mcp.generators.terrain_texture_generator import get_luminance

WORKSPACE_ROOT = Path(__file__).resolve().parent.parent.parent


# =============================================================================
# 1. COLOR PALETTES (HARMONIZED ACROSS BIOMES)
# =============================================================================
PALETTE_FOLIAGE = {
    "hi_sun": hex_to_rgba("#888930"),     # Y=126 (Sunlit highlight arc)
    "hi_soft": hex_to_rgba("#84822b"),    # Y=120 (Upper transition)
    "body": hex_to_rgba("#787b21"),       # Y=111 (Core midtone)
    "shadow": hex_to_rgba("#686b1a"),     # Y=96  (Core shadow)
    "crevice": hex_to_rgba("#595c17"),    # Y=83  (Recessed seam between lobes)
    "deep_shadow": hex_to_rgba("#454712"),# Y=68  (Deepest under-canopy cavity)
}

PALETTE_BARK = {
    "hi": hex_to_rgba("#8f8b84"),         # Y=139 (Sunlit ridge, matches stone hi)
    "base": hex_to_rgba("#888379"),       # Y=131 (Trunk base, matches stone base Y=132)
    "shadow": hex_to_rgba("#747065"),     # Y=111 (Furrow shadow)
    "deep": hex_to_rgba("#565138"),       # Y=79  (Bark crevice)
    "root_contact": hex_to_rgba("#311512"), # Y=45 (Ground contact anchor umber)
}

PALETTE_STONE = {
    "glint": hex_to_rgba("#98968e"),      # Y=149 (Specular edge glint)
    "hi": hex_to_rgba("#8e8c81"),         # Y=139 (Sunlit surface)
    "base": hex_to_rgba("#878579"),       # Y=132 (Stone base)
    "shadow": hex_to_rgba("#7b766e"),     # Y=118 (Vertical face shadow)
    "mortar": hex_to_rgba("#645e52"),     # Y=94  (Mortar crevice)
    "contact": hex_to_rgba("#311512"),    # Y=45  (Wall base contact shadow)
}


# =============================================================================
# 2. ANATOMICAL SPREADING OAK TREE (112x128)
# =============================================================================
def generate_anatomical_oak_tree() -> Dict[str, Image.Image]:
    """
    Generates a master anatomical spreading oak tree with:
    - Asymmetrical buttress root flare anchoring into soil
    - Textured ash-grey trunk with bark furrows
    - Visible primary branch armature forking into left and right boughs
    - Organic asymmetrical canopy with natural cluster variation
    - Believable structural connection: Ground -> Roots -> Trunk -> Branches -> Foliage
    - Visible negative space sky-holes where branches divide
    - Decoupled directional ground shadow decal
    Returns dict with 'sprite' and 'shadow'.
    """
    w, h = 112, 128
    sprite = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    shadow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d_sp = ImageDraw.Draw(sprite)
    d_sh = ImageDraw.Draw(shadow)

    # 1. GROUND SHADOW DECAL (Decoupled, cast to bottom-right at 135 deg)
    # Trunk base is at (x=56, y=118)
    # Shadow is an asymmetrical ellipse cast from x=45 to 95, y=108 to 125
    c_shadow_decal = (49, 21, 18, 115)
    d_sh.ellipse([42, 108, 98, 126], fill=c_shadow_decal)
    # Dense core directly beneath trunk
    d_sh.ellipse([50, 114, 76, 124], fill=(35, 15, 12, 160))

    # 2. TRUNK & ROOT SYSTEM (Ground -> Roots -> Trunk)
    # Root flare at ground level (y=112 to 122):
    # Left buttress root spreads to x=42..46, right buttress root spreads to x=66..70
    # Center trunk width is 11px (x=51..61) at y=98, 9px at y=88
    for y in range(86, 122):
        if y < 98:
            left_x = 51
            right_x = 61
        elif y < 110:
            prog = (y - 98) / 12.0
            left_x = int(51 - prog * 2)
            right_x = int(61 + prog * 2)
        else:
            prog = (y - 110) / 12.0
            left_x = int(49 - prog * 7)   # spreads out to x=42
            right_x = int(63 + prog * 6)  # spreads out to x=69

        for x in range(left_x, right_x + 1):
            nx = (x - left_x) / float(max(1, right_x - left_x))
            # Directional bark lighting: Sun on left (nx < 0.35)
            if nx < 0.25:
                col = PALETTE_BARK["hi"]
            elif nx < 0.60:
                col = PALETTE_BARK["base"]
            elif nx < 0.85:
                col = PALETTE_BARK["shadow"]
            else:
                col = PALETTE_BARK["deep"]

            # Add vertical bark furrows
            if (x == left_x + 3 or x == left_x + 7) and y % 3 != 0:
                col = PALETTE_BARK["shadow"]

            # Ground contact anchor row (y >= 120)
            if y >= 120 and (x <= left_x + 1 or x >= right_x - 1 or y == 121):
                col = PALETTE_BARK["root_contact"]

            d_sp.point((x, y), fill=col)

    # Left root spur: claws into soil at (x=41..46, y=119..122)
    for rx in range(41, 47):
        d_sp.point((rx, 121), fill=PALETTE_BARK["root_contact"])
        d_sp.point((rx, 120), fill=PALETTE_BARK["deep"])

    # Right root spur: claws into soil at (x=65..71, y=119..122)
    for rx in range(65, 71):
        d_sp.point((rx, 121), fill=PALETTE_BARK["root_contact"])
        d_sp.point((rx, 120), fill=PALETTE_BARK["deep"])

    # 3. REAR CANOPY (Layer 0) - Backdrop foliage masses behind branches
    rear_lobes = [
        (78, 44, 22, 18),
        (34, 42, 20, 16),
        (56, 26, 24, 18),
    ]
    for cx, cy, rx, ry in rear_lobes:
        for y in range(cy - ry - 2, cy + ry + 3):
            for x in range(cx - rx - 2, cx + rx + 3):
                dx = (x - cx) / float(rx)
                dy = (y - cy) / float(ry)
                ang = math.atan2(dy, dx)
                rmod = 1.0 + 0.12 * math.sin(ang * 5.0)
                if (dx * dx + dy * dy) ** 0.5 / rmod <= 1.0:
                    light = - (dx * 0.707 + dy * 0.707) - 0.20
                    if light > 0.15:
                        col = PALETTE_FOLIAGE["hi_soft"]
                    elif light > -0.25:
                        col = PALETTE_FOLIAGE["body"]
                    elif light > -0.60:
                        col = PALETTE_FOLIAGE["shadow"]
                    else:
                        col = PALETTE_FOLIAGE["crevice"]
                    d_sp.point((x, y), fill=col)

    # 4. PRIMARY & SECONDARY BRANCH ARMATURE (Trunk -> Branches)
    def draw_branch_limb(x0: int, y0: int, x1: int, y1: int, w_start: int, w_end: int):
        steps = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
        for s in range(steps):
            t = s / float(max(1, steps - 1))
            cx = int(x0 + t * (x1 - x0))
            cy = int(y0 + t * (y1 - y0))
            cw = max(1, int(w_start + t * (w_end - w_start)))
            for ow in range(-cw // 2, cw // 2 + 1):
                col = PALETTE_BARK["hi"] if ow < 0 else PALETTE_BARK["base"] if ow == 0 else PALETTE_BARK["shadow"]
                d_sp.point((cx + ow, cy), fill=col)

    # Primary boughs forking visibly from trunk
    draw_branch_limb(53, 90, 36, 64, 6, 4)   # Left main bough
    draw_branch_limb(59, 90, 76, 62, 6, 4)   # Right main bough
    draw_branch_limb(56, 88, 56, 46, 5, 3)   # Center main stem

    # Secondary branch scaffold
    draw_branch_limb(36, 64, 22, 52, 4, 2)   # Left lower branch
    draw_branch_limb(36, 64, 30, 42, 3, 2)   # Left upper branch
    draw_branch_limb(76, 62, 90, 50, 4, 2)   # Right lower branch
    draw_branch_limb(76, 62, 72, 42, 3, 2)   # Right upper branch
    draw_branch_limb(56, 46, 48, 30, 3, 2)   # Center left twig
    draw_branch_limb(56, 46, 64, 30, 3, 2)   # Center right twig

    # 5. FRONT FOLIAGE MASSES - Placed on branch terminals (Branches -> Foliage)
    front_lobes = [
        (24, 52, 17, 14),   # Left terminal mass
        (88, 52, 18, 15),   # Right terminal mass
        (56, 24, 20, 15),   # Top crown mass
        (20, 64, 14, 12),   # Lower left droop
        (92, 64, 14, 12),   # Lower right droop
        (40, 42, 15, 12),   # Mid-left cluster
        (72, 42, 15, 12),   # Mid-right cluster
    ]
    for cx, cy, rx, ry in front_lobes:
        for y in range(cy - ry - 2, cy + ry + 3):
            for x in range(cx - rx - 2, cx + rx + 3):
                # Under-canopy trunk window: keep primary boughs visible between (50..62, 68..90)
                if 50 <= x <= 62 and 68 <= y <= 90:
                    continue
                dx = (x - cx) / float(rx)
                dy = (y - cy) / float(ry)
                ang = math.atan2(dy, dx)
                rmod = 1.0 + 0.10 * math.sin(ang * 4.0) + 0.08 * math.cos(ang * 3.0)
                if (dx * dx + dy * dy) ** 0.5 / rmod <= 1.0:
                    light = - (dx * 0.707 + dy * 0.707)
                    if light > 0.40:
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

    # 6. CARVE NATURAL SKY-HOLES / NEGATIVE SPACE BREAKS
    # Real canopies have internal gaps where light filters through
    sky_breaks = [
        (48, 38, 2),  # Between top crown and left bough
        (64, 38, 2),  # Between top crown and right bough
        (36, 70, 2),  # Under lower left drooping lobe
        (76, 72, 2),  # Under lower right drooping lobe
        (56, 42, 1),  # Center crown break
    ]
    for sx, sy, sr in sky_breaks:
        for gy in range(sy - sr, sy + sr + 1):
            for gx in range(sx - sr, sx + sr + 1):
                if (gx - sx) ** 2 + (gy - sy) ** 2 <= sr ** 2:
                    d_sp.point((gx, gy), fill=(0, 0, 0, 0))

    # 7. RE-EMPHASIZE SUNLIT BOUGH RIDGES WHERE BRANCHES WEAVE BETWEEN LOBES
    visible_boughs = [
        # Left bough sunlit rim
        (51, 88, PALETTE_BARK["hi"]), (50, 86, PALETTE_BARK["hi"]),
        (48, 84, PALETTE_BARK["hi"]), (45, 80, PALETTE_BARK["hi"]),
        (42, 76, PALETTE_BARK["hi"]), (39, 72, PALETTE_BARK["hi"]),
        # Right bough sunlit rim
        (60, 88, PALETTE_BARK["hi"]), (62, 86, PALETTE_BARK["hi"]),
        (66, 82, PALETTE_BARK["hi"]), (70, 78, PALETTE_BARK["hi"]),
        (74, 74, PALETTE_BARK["hi"]),
        # Center trunk ascent
        (55, 84, PALETTE_BARK["base"]), (56, 80, PALETTE_BARK["base"]),
        (55, 76, PALETTE_BARK["base"]), (56, 72, PALETTE_BARK["hi"]),
    ]
    for bx, by, bcol in visible_boughs:
        d_sp.point((bx, by), fill=bcol)

    return {"sprite": sprite, "shadow": shadow}


# =============================================================================
# 3. SLENDER COLUMNAR BORDER TREE (48x96)
# =============================================================================
def generate_columnar_tree() -> Dict[str, Image.Image]:
    """
    Generates a tall, slender columnar tree (birch/cypress style):
    - High canopy-to-trunk clearance (trunk visible up to y=55)
    - Stepped vertical foliage shelves tapering toward a high crown
    - Slender trunk with high ground flare
    """
    w, h = 48, 96
    sprite = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    shadow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d_sp = ImageDraw.Draw(sprite)
    d_sh = ImageDraw.Draw(shadow)

    # Ground shadow (cast to bottom-right)
    d_sh.ellipse([18, 84, 42, 94], fill=(49, 21, 18, 115))

    # Slender trunk: center x=24, y from 45 to 90
    for y in range(45, 91):
        flare = 0 if y < 82 else (y - 82) // 3
        lx = 22 - flare
        rx = 26 + flare
        for x in range(lx, rx + 1):
            nx = (x - lx) / float(max(1, rx - lx))
            if nx < 0.3:
                col = PALETTE_BARK["hi"]
            elif nx < 0.7:
                col = PALETTE_BARK["base"]
            else:
                col = PALETTE_BARK["shadow"]
            if y == 90:
                col = PALETTE_BARK["root_contact"]
            d_sp.point((x, y), fill=col)

    # Columnar Canopy: 3 vertically stacked tapering shelves
    shelves = [
        (24, 18, 12, 14),  # Top pointed crown
        (24, 34, 15, 16),  # Middle tier
        (24, 48, 16, 15),  # Lower tier
    ]
    for cx, cy, rx, ry in shelves:
        for y in range(cy - ry, cy + ry + 1):
            for x in range(cx - rx, cx + rx + 1):
                dx = (x - cx) / float(rx)
                dy = (y - cy) / float(ry)
                dist = (dx * dx + dy * dy) ** 0.5
                if dist <= 1.0:
                    light = - (dx * 0.707 + dy * 0.707)
                    if light > 0.4:
                        col = PALETTE_FOLIAGE["hi_sun"]
                    elif light > 0.1:
                        col = PALETTE_FOLIAGE["hi_soft"]
                    elif light > -0.3:
                        col = PALETTE_FOLIAGE["body"]
                    elif light > -0.65:
                        col = PALETTE_FOLIAGE["shadow"]
                    else:
                        col = PALETTE_FOLIAGE["crevice"]
                    if dist >= 0.88:
                        col = PALETTE_FOLIAGE["crevice"]
                    d_sp.point((x, y), fill=col)

    return {"sprite": sprite, "shadow": shadow}


# =============================================================================
# 4. DENSE LOW BUSH (HUMMOCK PROFILE) (40x26)
# =============================================================================
def generate_dense_low_bush() -> Image.Image:
    """
    Generates a genuine low, wide dense bush (NOT a miniature tree!):
    - Aspect ratio 1.6:1 (wide hummock profile, 36x22 active pixels)
    - Zero visible trunk! Foliage touches ground except for small under-belly shadows
    - Sprawling low lobes with top-left highlight arcs
    """
    w, h = 40, 26
    bush = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(bush)

    # Three low sprawling lobes:
    # Left lobe: (14, 15), r=11, 8
    # Center crown: (20, 11), r=13, 9
    # Right lobe: (26, 16), r=12, 8
    bush_lobes = [
        (13, 15, 11, 8),
        (27, 15, 11, 8),
        (20, 11, 13, 9),  # Center top
    ]

    for cx, cy, rx, ry in bush_lobes:
        for y in range(cy - ry, cy + ry + 1):
            for x in range(cx - rx, cx + rx + 1):
                dx = (x - cx) / float(rx)
                dy = (y - cy) / float(ry)
                dist = (dx * dx + dy * dy) ** 0.5
                if dist <= 1.0:
                    light = - (dx * 0.707 + dy * 0.707)
                    if light > 0.38:
                        col = PALETTE_FOLIAGE["hi_sun"]
                    elif light > 0.10:
                        col = PALETTE_FOLIAGE["hi_soft"]
                    elif light > -0.25:
                        col = PALETTE_FOLIAGE["body"]
                    elif light > -0.60:
                        col = PALETTE_FOLIAGE["shadow"]
                    else:
                        col = PALETTE_FOLIAGE["crevice"]

                    if dist >= 0.85:
                        col = PALETTE_FOLIAGE["crevice"]

                    # Bottom ground contact row (y >= 22)
                    if y >= 23:
                        col = hex_to_rgba("#563416")  # Warm umber root contact

                    d.point((x, y), fill=col)

    # Dual 1px root anchor tufts at ground baseline
    d.point((12, 24), fill=hex_to_rgba("#311512"))
    d.point((13, 24), fill=hex_to_rgba("#311512"))
    d.point((26, 24), fill=hex_to_rgba("#311512"))
    d.point((27, 24), fill=hex_to_rgba("#311512"))

    return bush


# =============================================================================
# 5. MULTI-STEM WOODY SHRUB (32x32)
# =============================================================================
def generate_multi_stem_shrub() -> Image.Image:
    """
    Generates a multi-stem woody shrub:
    - Multiple thin woody branches emerging from soil
    - Irregular, airy leaf clumps with high negative space
    """
    w, h = 32, 32
    shrub = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(shrub)

    # 1. Thin woody stems emerging from base (x=16, y=28)
    # Stem 1: left fork to (8, 16)
    # Stem 2: center fork to (16, 12)
    # Stem 3: right fork to (24, 17)
    def draw_thin_stem(x0, y0, x1, y1):
        steps = max(abs(x1 - x0), abs(y1 - y0)) + 1
        for s in range(steps):
            t = s / float(max(1, steps - 1))
            x = int(x0 + t * (x1 - x0))
            y = int(y0 + t * (y1 - y0))
            d.point((x, y), fill=PALETTE_BARK["base"])
            d.point((x + 1, y), fill=PALETTE_BARK["shadow"])

    draw_thin_stem(15, 28, 9, 16)
    draw_thin_stem(16, 28, 16, 12)
    draw_thin_stem(17, 28, 23, 17)

    # Root base
    d.point((15, 29), fill=PALETTE_BARK["root_contact"])
    d.point((16, 29), fill=PALETTE_BARK["root_contact"])
    d.point((17, 29), fill=PALETTE_BARK["root_contact"])

    # 2. Loose irregular leaf clusters hanging from stems
    clumps = [
        (8, 14, 6, 5),   # Left cluster
        (16, 9, 7, 6),   # Center top cluster
        (24, 15, 6, 5),  # Right cluster
    ]
    for cx, cy, rx, ry in clumps:
        for y in range(cy - ry, cy + ry + 1):
            for x in range(cx - rx, cx + rx + 1):
                dx = (x - cx) / float(rx)
                dy = (y - cy) / float(ry)
                if dx * dx + dy * dy <= 1.0:
                    light = - (dx * 0.707 + dy * 0.707)
                    if light > 0.35:
                        col = PALETTE_FOLIAGE["hi_sun"]
                    elif light > 0.05:
                        col = PALETTE_FOLIAGE["hi_soft"]
                    elif light > -0.35:
                        col = PALETTE_FOLIAGE["body"]
                    else:
                        col = PALETTE_FOLIAGE["shadow"]
                    d.point((x, y), fill=col)

    return shrub


# =============================================================================
# 6. WALL-CRACK FLORA & STEP MOSS (16x16)
# =============================================================================
def generate_wall_crevice_flora() -> Image.Image:
    """
    Generates a tiny creeping plant designed specifically to grow out of
    mortar crevices and cracks between stone blocks.
    """
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    c_tip = hex_to_rgba("#563915")
    c_hi = hex_to_rgba("#888930")
    c_mid = hex_to_rgba("#787b21")
    c_sh = hex_to_rgba("#685c1b")

    # Creeping horizontal vine along mortar line (y=7..9)
    d.point((4, 7), fill=c_tip)
    d.point((5, 7), fill=c_hi)
    d.point((6, 8), fill=c_mid)
    d.point((7, 8), fill=c_hi)
    d.point((8, 8), fill=c_mid)
    d.point((9, 7), fill=c_hi)
    d.point((10, 7), fill=c_tip)

    # 2 little drooping fronds hanging down into crevice (y=9..12)
    d.point((6, 9), fill=c_hi)
    d.point((6, 10), fill=c_mid)
    d.point((6, 11), fill=c_tip)

    d.point((8, 9), fill=c_hi)
    d.point((9, 10), fill=c_mid)
    d.point((9, 11), fill=c_sh)
    d.point((9, 12), fill=c_tip)

    return img


# =============================================================================
# 7. VERTICAL FREE-STANDING STONE WALL (32x64 SECTION: TOP CAP + FACE + BASE)
# =============================================================================
def generate_stone_wall_section(style: str = "straight") -> Image.Image:
    """
    Generates an architecturally authentic 32x64 Vertical Free-standing Stone Wall:
    - Top Cap (Coping): 8px thick horizontal slab facing upward, receiving direct light (Y=149 bevel, Y=132 surface)
    - Under-lip Cast Shadow: 2px shadow line (Y=94) cast by the coping over the vertical face
    - Vertical Wall Face: Horizontal courses of ashlar masonry blocks (Y=118-124) with 1px mortar crevices
    - Wall Footing & Contact Shadow: Deep contact shadow (Y=45) where the wall meets the ground
    """
    w, h = 32, 64
    wall = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(wall)

    c_glint = PALETTE_STONE["glint"]   # Y=149
    c_hi = PALETTE_STONE["hi"]         # Y=139
    c_base = PALETTE_STONE["base"]     # Y=132
    c_face = PALETTE_STONE["shadow"]   # Y=118 (Vertical face)
    c_mortar = PALETTE_STONE["mortar"] # Y=94
    c_contact = PALETTE_STONE["contact"] # Y=45

    # 1. TOP COPING SLAB (y=8 to 18)
    # Top specular glint edge (y=8)
    for x in range(0, 32):
        d.point((x, 8), fill=c_glint)
    # Cap stone surface (y=9..15)
    for y in range(9, 16):
        for x in range(0, 32):
            d.point((x, y), fill=c_base)
    # Cap stone front edge bevel (y=16)
    for x in range(0, 32):
        d.point((x, 16), fill=c_hi)

    # 2. UNDER-LIP CAST SHADOW (y=17..18)
    # The protruding cap stone casts a crisp shadow over the vertical wall face
    for x in range(0, 32):
        d.point((x, 17), fill=c_mortar)
        d.point((x, 18), fill=c_mortar)

    # 3. VERTICAL WALL FACE (y=19 to 54)
    # Ashlar masonry courses (3 horizontal stone courses)
    # Course 1: y=19 to 30
    # Course 2: y=31 to 42
    # Course 3: y=43 to 54
    for y in range(19, 55):
        for x in range(0, 32):
            d.point((x, y), fill=c_face)

    # Horizontal mortar lines between courses
    for x in range(0, 32):
        d.point((x, 30), fill=c_mortar)
        d.point((x, 42), fill=c_mortar)
        d.point((x, 54), fill=c_mortar)

    # Vertical mortar staggered joints
    # Course 1 joint at x=14
    for y in range(19, 30):
        d.point((14, y), fill=c_mortar)
    # Course 2 joint at x=22 and x=6
    for y in range(31, 42):
        d.point((6, y), fill=c_mortar)
        d.point((22, y), fill=c_mortar)
    # Course 3 joint at x=16
    for y in range(43, 54):
        d.point((16, y), fill=c_mortar)

    # Subtle block highlights (upper-left of individual stones)
    d.point((1, 19), fill=c_base)
    d.point((15, 19), fill=c_base)
    d.point((7, 31), fill=c_base)
    d.point((23, 31), fill=c_base)
    d.point((1, 43), fill=c_base)
    d.point((17, 43), fill=c_base)

    # 4. WALL FOOTING & CONTACT SHADOW (y=55 to 60)
    # Deep umber contact shadow onto the ground
    for x in range(0, 32):
        d.point((x, 55), fill=c_contact)
    for y in range(56, 60):
        alpha_drop = int(120 * (1.0 - (y - 56) / 4.0))
        for x in range(0, 32):
            d.point((x, y), fill=(49, 21, 18, alpha_drop))

    return wall


def generate_stylized_plant_variant() -> Image.Image:
    """Generate a new plant sprite (32×64) inspired by the TX Plant reference.
    Features:
    * Thin central stem (~2 px) from ground to near‑top.
    * 3‑4 primary branches at varying angles.
    * Small leaf clusters at branch ends.
    * Internal negative‑space sky‑holes for depth.
    * Palette derived from the reference (bark brown, foliage greens, highlights).
    """
    from PIL import Image, ImageDraw
    import math, random

    width, height = 32, 64
    img = Image.new('RGBA', (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Approximate colors from TX Plant.png
    trunk_color = (92, 64, 38, 255)      # bark brown
    leaf_color = (78, 124, 60, 255)       # mid green
    highlight_color = (120, 165, 90, 255) # lighter leaf tip
    transparent = (0, 0, 0, 0)

    # Central stem
    stem_x = width // 2
    stem_bottom = height - 1
    stem_top = 8
    draw.line([(stem_x, stem_bottom), (stem_x, stem_top)], fill=trunk_color, width=2)

    # Branch definitions: (angle degrees, length pixels)
    branch_defs = [(-30, 20), (30, 22), (-15, 18), (15, 18)]
    for angle_deg, length in branch_defs:
        rad = math.radians(angle_deg)
        dx = int(math.sin(rad) * length)
        dy = -int(math.cos(rad) * length)
        end_x = stem_x + dx
        end_y = stem_top + dy
        # Branch line (1 px wide)
        draw.line([(stem_x, stem_top), (end_x, end_y)], fill=trunk_color, width=1)
        # Leaf cluster as small ellipse
        leaf_radius = 4
        bbox = [end_x - leaf_radius, end_y - leaf_radius,
                end_x + leaf_radius, end_y + leaf_radius]
        draw.ellipse(bbox, fill=leaf_color)
        # Add a few highlight pixels on leaf edge
        for _ in range(3):
            hx = random.randint(end_x - leaf_radius, end_x + leaf_radius)
            hy = random.randint(end_y - leaf_radius, end_y + leaf_radius)
            draw.point((hx, hy), fill=highlight_color)

    # Add sky‑hole (transparent) pixels inside canopy
    for _ in range(5):
        hx = random.randint(width // 2 - 6, width // 2 + 6)
        hy = random.randint(stem_top, stem_top + 20)
        draw.point((hx, hy), fill=transparent)

    return img

# Convenience helper to save the generated plant variant for inspection
def save_stylized_plant_variant(output_path: str) -> None:
    """Generate and write the plant PNG to *output_path*.
    The directory is created if it does not exist.
    """
    from pathlib import Path
    img = generate_stylized_plant_variant()
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    img.save(out)
