"""
Fragments Character Generator 64x64.
Specialized procedural pixel art generator for 'Fragments' (2D Atmospheric Puzzle-Platformer).
Generates native 64x64 character sprites with multi-layer anatomy, authentic narrative details,
living shadow mechanics, volumetric light physics, and fluid frame animations.

Characters:
1. Mira - Protagonist with shattered trailing living shadow and signature crimson ribbon.
2. Lamp Warden - Halcyon patrol enforcer with porcelain visor and light projector lantern.
3. Sella - Elderly Hollow woman with woolen shawl and charcoal-stained sketching hands.
4. Keeper of Light - Ruler of Halcyon with floating radiant halo, pristine vestments, and no shadow.
5. Hollow Citizen - Vacant ambient NPC of the Dim Quarter with thinned ghost shadow.
"""

from __future__ import annotations

import math
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Union
from PIL import Image, ImageDraw

from libresprite_game_mcp.core.pixel_art_ops import PixelCanvas
from libresprite_game_mcp.core.aseprite_file import AsepriteProject
from libresprite_game_mcp.exporters.game_export import (
    export_sprite_sheet_native,
    export_animated_gif,
    export_tag_gifs,
)

# =============================================================================
# COLOR PALETTES FOR FRAGMENTS (64x64 HIGH-FIDELITY RAMPS)
# =============================================================================

PALETTE_MIRA_64 = {
    # Skin (warm peach with cool cast shadows)
    "skin_spec": (255, 230, 215, 255),
    "skin_base": (238, 185, 155, 255),
    "skin_shadow": (195, 138, 115, 255),
    "skin_crevice": (150, 95, 80, 255),
    # Hair (deep slate black with violet-tinted highlight clusters)
    "hair_highlight": (75, 68, 95, 255),
    "hair_mid": (42, 35, 54, 255),
    "hair_dark": (22, 18, 30, 255),
    "hair_crevice": (12, 10, 18, 255),
    # Eyes
    "sclera": (245, 240, 245, 255),
    "iris": (48, 62, 105, 255),
    "pupil": (20, 22, 38, 255),
    "eye_glint": (255, 255, 255, 255),
    "lash": (28, 24, 36, 255),
    # Signature Crimson Ribbon
    "ribbon_spec": (255, 130, 150, 255),
    "ribbon_base": (220, 40, 60, 255),
    "ribbon_shadow": (160, 20, 38, 255),
    "ribbon_crevice": (95, 10, 22, 255),
    # Slate Navy Tunic
    "tunic_highlight": (85, 105, 138, 255),
    "tunic_base": (52, 66, 92, 255),
    "tunic_shadow": (34, 44, 66, 255),
    "tunic_crevice": (20, 26, 42, 255),
    # Belt & Leather
    "leather_highlight": (125, 92, 68, 255),
    "leather_base": (85, 58, 40, 255),
    "leather_shadow": (50, 34, 24, 255),
    "brass_spec": (255, 235, 130, 255),
    "brass_base": (225, 180, 55, 255),
    "brass_shadow": (150, 110, 25, 255),
    # Fitted Trousers
    "pants_highlight": (62, 60, 72, 255),
    "pants_base": (42, 40, 50, 255),
    "pants_shadow": (26, 24, 32, 255),
    # Boots & Wraps
    "wraps": (185, 178, 168, 255),
    "wraps_shadow": (135, 128, 118, 255),
    "boots_base": (48, 36, 28, 255),
    "boots_sole": (24, 18, 14, 255),
    # Living Shattered Shadow (Obsidian & Violet wisps)
    "shadow_core": (18, 8, 30, 230),
    "shadow_mid": (48, 22, 75, 175),
    "shadow_wisp": (82, 42, 118, 115),
    "shadow_edge": (120, 65, 160, 55),
}

PALETTE_WARDEN_64 = {
    # Porcelain Visor Mask & Greatcoat
    "coat_spec": (255, 255, 255, 255),
    "coat_base": (236, 242, 248, 255),
    "coat_mid": (178, 192, 208, 255),
    "coat_shadow": (120, 134, 152, 255),
    "coat_crevice": (70, 80, 96, 255),
    # Polished Brass / Gold Pauldrons & Finials
    "brass_spec": (255, 240, 140, 255),
    "brass_base": (225, 175, 45, 255),
    "brass_shadow": (155, 110, 22, 255),
    "brass_crevice": (95, 65, 12, 255),
    # Visor Optic Glow
    "optic_core": (255, 255, 220, 255),
    "optic_lens": (120, 235, 255, 240),
    "optic_glow": (55, 185, 235, 125),
    # Armored Leather & Boots
    "armor_base": (36, 38, 44, 255),
    "armor_shadow": (20, 21, 26, 255),
    "iron_rim": (88, 92, 102, 255),
    # Projector Lantern Light Beam
    "lantern_core": (255, 255, 250, 255),
    "beam_core": (255, 248, 195, 175),
    "beam_mid": (255, 235, 145, 110),
    "beam_edge": (245, 215, 95, 45),
    "beam_ambient": (235, 200, 70, 20),
    "ground_shadow": (22, 20, 28, 190),
}

PALETTE_SELLA_64 = {
    # Skin (Elderly, gentle warmth)
    "skin_base": (218, 178, 155, 255),
    "skin_shadow": (175, 135, 112, 255),
    "skin_wrinkle": (140, 100, 80, 255),
    # Gray Hair
    "hair_spec": (228, 226, 230, 255),
    "hair_base": (178, 174, 180, 255),
    "hair_shadow": (128, 124, 130, 255),
    "hair_crevice": (85, 82, 88, 255),
    # Woolen Shawl
    "shawl_spec": (172, 155, 138, 255),
    "shawl_base": (132, 118, 102, 255),
    "shawl_shadow": (92, 80, 68, 255),
    "shawl_crevice": (62, 52, 44, 255),
    "fringe": (152, 136, 120, 255),
    # Apron & Faded Dress
    "apron_base": (148, 142, 130, 255),
    "apron_shadow": (108, 102, 92, 255),
    "dress_base": (88, 80, 74, 255),
    "dress_shadow": (58, 52, 48, 255),
    # Charcoal & Smudges
    "charcoal": (24, 22, 25, 255),
    "charcoal_smudge": (45, 40, 48, 160),
    "charcoal_dust": (65, 58, 70, 90),
    "boots": (48, 42, 38, 255),
    # Thinned Ghost Shadow
    "ghost_shadow": (28, 24, 36, 70),
}

PALETTE_KEEPER_64 = {
    # Crystalline Mask & Ethereal Skin
    "crystal_spec": (255, 255, 255, 255),
    "crystal_base": (244, 248, 255, 255),
    "crystal_glow": (195, 242, 255, 255),
    # Ceremonial White & Gold Vestments
    "robe_spec": (255, 255, 255, 255),
    "robe_base": (242, 244, 250, 255),
    "robe_mid": (192, 202, 220, 255),
    "robe_shadow": (145, 156, 180, 255),
    "robe_crevice": (100, 112, 138, 255),
    # Solar Gold Halo & Filigree
    "halo_core": (255, 252, 215, 255),
    "halo_gold": (245, 198, 55, 255),
    "halo_amber": (185, 138, 25, 255),
    "halo_crevice": (120, 85, 15, 255),
    # Cyan Floating Prisms
    "prism_spec": (220, 255, 255, 255),
    "prism_base": (95, 235, 255, 255),
    "prism_shadow": (35, 175, 215, 255),
    "prism_glow": (65, 210, 245, 140),
    # Ground Radiant Light Pool (Replaces shadow!)
    "pool_core": (255, 248, 190, 170),
    "pool_cyan": (170, 240, 255, 110),
    "pool_falloff": (110, 220, 255, 45),
}

PALETTE_HOLLOW_64 = {
    # Pale Drained Skin
    "skin_base": (195, 178, 170, 255),
    "skin_shadow": (152, 135, 128, 255),
    "skin_crevice": (118, 102, 95, 255),
    "vacant_iris": (160, 162, 168, 255),
    "eye_socket": (128, 120, 124, 255),
    # Worn Linen Tunic
    "tunic_spec": (145, 138, 125, 255),
    "tunic_base": (115, 108, 96, 255),
    "tunic_shadow": (82, 76, 68, 255),
    "tunic_crevice": (55, 50, 44, 255),
    "patch": (92, 85, 72, 255),
    # Worn Trousers & Clogs
    "pants_base": (68, 65, 72, 255),
    "pants_shadow": (45, 42, 48, 255),
    "clogs": (52, 44, 38, 255),
    "ghost_shadow": (25, 22, 32, 65),
}

# =============================================================================
# DRAWING HELPERS FOR HIGH-FIDELITY 64x64 PIXEL ART
# =============================================================================

def draw_shaded_column(
    canvas: PixelCanvas,
    x0: int,
    x1: int,
    y0: int,
    y1: int,
    spec: Optional[Tuple[int, int, int, int]] = None,
    base: Tuple[int, int, int, int] = (200, 200, 200, 255),
    shadow: Tuple[int, int, int, int] = (140, 140, 140, 255),
    crevice: Optional[Tuple[int, int, int, int]] = None,
    key_left: bool = True,
) -> None:
    """Draws a cylinder/column with clean directional cluster shading."""
    w = x1 - x0 + 1
    if w <= 0 or y1 < y0:
        return
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            rel = (x - x0) / max(1, w - 1)
            if not key_left:
                rel = 1.0 - rel
            if rel <= 0.2 and spec:
                canvas.put_pixel(x, y, spec)
            elif rel <= 0.55:
                canvas.put_pixel(x, y, base)
            elif rel <= 0.85:
                canvas.put_pixel(x, y, shadow)
            else:
                canvas.put_pixel(x, y, crevice or shadow)

def draw_smooth_ellipse(
    canvas: PixelCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    fill: Tuple[int, int, int, int],
) -> None:
    """Draws a filled ellipse with pixel-perfect symmetric rounding."""
    if rx <= 0 or ry <= 0:
        canvas.put_pixel(cx, cy, fill)
        return
    for y in range(cy - ry, cy + ry + 1):
        for x in range(cx - rx, cx + rx + 1):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                canvas.put_pixel(x, y, fill)

def draw_tapered_tendril(
    canvas: PixelCanvas,
    points: List[Tuple[int, int]],
    widths: List[int],
    color: Tuple[int, int, int, int],
) -> None:
    """Draws an organic curving tendril through sequential points."""
    for i in range(len(points) - 1):
        p0 = points[i]
        p1 = points[i + 1]
        w = widths[min(i, len(widths) - 1)]
        dx = p1[0] - p0[0]
        dy = p1[1] - p0[1]
        dist = max(abs(dx), abs(dy), 1)
        for s in range(dist + 1):
            t = s / dist
            cx = int(round(p0[0] + dx * t))
            cy = int(round(p0[1] + dy * t))
            half = w // 2
            for ox in range(-half, half + (1 if w % 2 != 0 else 0)):
                canvas.put_pixel(cx + ox, cy, color)

def blend_pixel(canvas: PixelCanvas, x: int, y: int, color: Tuple[int, int, int, int]) -> None:
    """Alpha-blends a semi-transparent pixel onto canvas."""
    if not (0 <= x < canvas.width and 0 <= y < canvas.height):
        return
    src_a = color[3] / 255.0
    if src_a <= 0:
        return
    if src_a >= 1.0:
        canvas.put_pixel(x, y, color)
        return
    dst = canvas.get_pixel(x, y)
    dst_a = dst[3] / 255.0
    out_a = src_a + dst_a * (1.0 - src_a)
    if out_a <= 0:
        return
    out_r = int(round((color[0] * src_a + dst[0] * dst_a * (1.0 - src_a)) / out_a))
    out_g = int(round((color[1] * src_a + dst[1] * dst_a * (1.0 - src_a)) / out_a))
    out_b = int(round((color[2] * src_a + dst[2] * dst_a * (1.0 - src_a)) / out_a))
    canvas.put_pixel(x, y, (out_r, out_g, out_b, int(round(out_a * 255))))

# =============================================================================
# 1. MIRA (PROTAGONIST) - BASE-DRIVEN & PROCEDURAL FALLBACK RENDERER
# =============================================================================

ADVENTURER_BASE_DIR = Path(r"E:\course\03_Programming_Data\game_dev\projects\Fragments\Assets\Art\The Female Adventurer - Free")
_BASE_SHEETS_CACHE: Dict[str, Image.Image] = {}

ADVENTURER_TO_MIRA_MAP = {
    # Green tunic -> Canonical Slate Navy
    (59, 128, 77, 255): (82, 102, 138, 255),  # tunic highlight
    (42, 105, 87, 255): (50, 64, 90, 255),    # tunic base
    (35, 7, 38, 255):   (32, 42, 62, 255),    # tunic shadow/crease
    (59, 18, 47, 255):  (24, 30, 46, 255),    # tunic deep crevice
    
    # Magenta hair -> Sleek Jet Black / Dark Slate with violet sheen
    (145, 60, 81, 255): (68, 58, 85, 255),   # hair highlight
    (140, 75, 99, 255): (60, 50, 76, 255),
    (149, 66, 106, 255): (54, 44, 70, 255),
    (140, 60, 98, 255): (48, 40, 64, 255),
    (123, 49, 85, 255): (42, 34, 56, 255),
    (110, 39, 73, 255): (36, 28, 48, 255),   # hair base
    (102, 51, 75, 255): (30, 24, 40, 255),
    (87, 23, 72, 255):  (24, 18, 34, 255),   # hair shadow
    (81, 28, 58, 255):  (20, 15, 28, 255),
    (67, 21, 59, 255):  (18, 14, 24, 255),
    (49, 13, 53, 255):  (14, 10, 20, 255),   # hair deep
    (18, 3, 23, 255):   (10, 8, 14, 255),

    # Skin -> Warm Peach
    (242, 233, 242, 255): (255, 235, 225, 255), # specular skin
    (229, 149, 159, 255): (238, 185, 155, 255), # base skin
    (193, 106, 125, 255): (195, 138, 115, 255), # shadow skin
    (156, 140, 156, 255): (155, 105, 90, 255),  # crevice skin

    # Eyes
    (80, 120, 161, 255): (48, 64, 112, 255), # deep indigo iris
    (28, 24, 89, 255):  (20, 24, 48, 255),   # pupil

    # Belts, Boots, Wraps, Pants
    (174, 174, 174, 255): (185, 178, 168, 255), # wraps
    (149, 149, 149, 255): (155, 148, 138, 255),
    (143, 143, 143, 255): (135, 128, 118, 255),
    (115, 115, 115, 255): (95, 72, 54, 255),   # boots highlight
    (103, 103, 103, 255): (68, 50, 36, 255),   # boots base
    (89, 89, 89, 255):   (48, 34, 24, 255),   # boots shadow
    (52, 51, 54, 255):   (38, 36, 44, 255),   # pants highlight
    (34, 32, 40, 255):   (26, 24, 32, 255),   # pants base
    (18, 17, 21, 255):   (16, 14, 20, 255),   # pants shadow
    (162, 114, 66, 255): (225, 180, 55, 255), # brass buckle
}

MIRA_BODY_COLORS = {
    (255, 235, 225, 255),
    (238, 185, 155, 255),
    (195, 138, 115, 255),
    (155, 105, 90, 255),
    (48, 64, 112, 255),
    (20, 24, 48, 255),
}

TRACKED_MIRA_COORDS = {
    "idle": [
        ((16, 21), 43), ((16, 22), 43), ((16, 22), 43), ((16, 21), 43),
        ((16, 21), 43), ((16, 22), 43), ((16, 21), 43), ((16, 21), 43)
    ],
    "walk": [
        ((16, 21), 42), ((16, 22), 42), ((16, 22), 41), ((16, 21), 41),
        ((16, 21), 42), ((16, 22), 43), ((16, 22), 43), ((16, 21), 43)
    ],
    "jump": [
        ((17, 21), 43), ((18, 25), 42), ((19, 18), 37), ((18, 10), 30),
        ((18, 13), 32), ((17, 17), 38), ((17, 20), 40), ((18, 23), 43)
    ],
    "dash": [
        ((16, 21), 43), ((19, 23), 42), ((21, 24), 39), ((21, 24), 39),
        ((21, 25), 39), ((21, 25), 41), ((22, 27), 41), ((21, 24), 42)
    ],
}

def get_base_adventurer_sheet(action: str) -> Optional[Image.Image]:
    """Loads and caches base spritesheets from The Female Adventurer pack."""
    if not ADVENTURER_BASE_DIR.exists():
        return None
    key = "idle"
    if action in ("move", "run", "walk"):
        key = "walk"
    elif action in ("jump", "shade_jump", "fall", "falling"):
        key = "jump"
    elif action in ("shadow_step", "dash"):
        key = "dash"
    elif action in ("death", "die"):
        key = "death"

    if key not in _BASE_SHEETS_CACHE:
        path_map = {
            "idle": ADVENTURER_BASE_DIR / "Idle" / "Idle_Right_Down.png",
            "walk": ADVENTURER_BASE_DIR / "Walk" / "walk_Right_Down.png",
            "jump": ADVENTURER_BASE_DIR / "Jump - NEW" / "Normal" / "Jump_Right_Down.png",
            "dash": ADVENTURER_BASE_DIR / "Dash" / "Dash_Right_Down.png",
            "death": ADVENTURER_BASE_DIR / "Death" / "death_Right_Down.png",
        }
        sheet_path = path_map.get(key)
        if sheet_path and sheet_path.exists():
            _BASE_SHEETS_CACHE[key] = Image.open(sheet_path).convert("RGBA")
        else:
            return None
    return _BASE_SHEETS_CACHE.get(key)

def render_mira_64_layers(action: str, step: int) -> Dict[str, Image.Image]:
    """
    Renders Mira at 64x64 native resolution:
    - Base: Handcrafted feminine adventurer anatomy from The Female Adventurer pack.
    - Shadow: Living fractured shadow with pulsing, undulating smoke tendrils.
    - Body: Warm peach skin, deep indigo iris with white catchlight.
    - Clothes: Sleek dark hair, canonical slate navy tunic, dark trousers, boots.
    - Gear: Signature long crimson ribbon with physics wave dynamics.
    """
    c_s = PixelCanvas(64, 64)
    c_b = PixelCanvas(64, 64)
    c_c = PixelCanvas(64, 64)
    c_g = PixelCanvas(64, 64)
    p = PALETTE_MIRA_64

    sheet = get_base_adventurer_sheet(action)
    if sheet is not None:
        if action in ("fall", "falling"):
            fall_frame_map = [4, 5, 5, 5, 6, 5]
            fall_idx = step % 6
            src_frame_idx = fall_frame_map[fall_idx]
            src_frame = sheet.crop((src_frame_idx * 48, 0, (src_frame_idx + 1) * 48, 64))
            frame_idx = src_frame_idx
        else:
            frame_idx = step % 8
            src_frame = sheet.crop((frame_idx * 48, 0, (frame_idx + 1) * 48, 64))

        # Look up tracked knot and feet coordinates
        tracked_key = "idle"
        if action in ("move", "run", "walk"):
            tracked_key = "walk"
        elif action in ("jump", "shade_jump", "fall", "falling"):
            tracked_key = "jump"
        elif action in ("shadow_step", "dash"):
            tracked_key = "dash"

        coords = TRACKED_MIRA_COORDS.get(tracked_key, TRACKED_MIRA_COORDS["idle"])
        (knot_x, knot_y), feet_y = coords[frame_idx if frame_idx < 8 else 0]

        ox = 12
        oy = 14

        # 1. BODY & CLOTHES LAYERS (from recolored base)
        bobs = [0, 1, 1, 0, 0, 1, 0, 0]
        bob = bobs[frame_idx if frame_idx < 8 else 0]

        # Find top_y of character in src_frame
        top_y = min((y for y in range(64) if any(src_frame.getpixel((x, y))[3] > 0 for x in range(48))), default=18)

        # Dynamic anatomical torso bounds based on vertical translation
        if action in ("shadow_step", "dash"):
            torso_y_min = 28
            torso_y_max = 35
        else:
            torso_y_min = top_y + 11
            torso_y_max = top_y + 17

        bag_grays = {
            (143, 143, 143, 255),
            (103, 103, 103, 255),
            (89, 89, 89, 255),
            (115, 115, 115, 255),
            (174, 174, 174, 255),
            (149, 149, 149, 255),
            (162, 114, 66, 255),
        }

        for y in range(64):
            for x in range(48):
                c = src_frame.getpixel((x, y))
                if c[3] == 0:
                    continue

                # CRANIUM & HEAD HAIR (y < torso_y_min): 100% PRESERVED
                # Hair, cranium curvature, bangs, face, and eyes must never be cropped
                if y < torso_y_min:
                    new_c = ADVENTURER_TO_MIRA_MAP.get(c, c)
                    dx = x + ox
                    dy = y + oy
                    if 0 <= dx < 64 and 0 <= dy < 64:
                        if new_c in MIRA_BODY_COLORS:
                            c_b.put_pixel(dx, dy, new_c)
                        else:
                            c_c.put_pixel(dx, dy, new_c)
                    continue

                # TORSO (torso_y_min <= y <= torso_y_max):
                if torso_y_min <= y <= torso_y_max:
                    # A. Remove rear pack sticking out behind back at x <= 20
                    if x <= 20:
                        continue
                    if x == 21 and c == (0, 0, 0, 255) and action not in ("shadow_step", "dash"):
                        continue

                    # B. Remove stray pouch / strap on far hip sticking out at x >= 28
                    if x >= 28 and c in bag_grays:
                        continue

                    # C. Remove hip satchel/bag across ALL frames & both hips:
                    # Remap all bag and buckle colors on torso into clean tunic cloth
                    if c in bag_grays:
                        if x <= 23:
                            new_c = p["tunic_shadow"]
                        else:
                            new_c = p["tunic_base"]
                    else:
                        new_c = ADVENTURER_TO_MIRA_MAP.get(c, c)
                else:
                    # BELOW TORSO (y > torso_y_max):
                    # Legitimate pants, boots, and leg wraps are preserved via palette map
                    new_c = ADVENTURER_TO_MIRA_MAP.get(c, c)

                dx = x + ox
                dy = y + oy
                if 0 <= dx < 64 and 0 <= dy < 64:
                    if new_c in MIRA_BODY_COLORS:
                        c_b.put_pixel(dx, dy, new_c)
                    else:
                        c_c.put_pixel(dx, dy, new_c)

        # 2. HAND ANIMATION IN IDLE:
        # In idle, Mira's left arm hangs naturally down along her side in a relaxed
        # standing posture. Her hand rests calmly at hip/upper thigh level
        # (rows 36..37 + bob, cols 23..24; in 64x64: Y=50..51+bob, X=35..36),
        # unbent and relaxed, completely eliminating any appearance of holding
        # or reaching for the removed hip bag.
        if action == "idle":
            # Clear old raised hand / bent elbow pixels in rows 32..37, x in 22..25
            for clear_y in range(32, 38):
                for clear_x in (22, 23, 24, 25):
                    dx = clear_x + ox
                    dy = clear_y + oy
                    c_b.put_pixel(dx, dy, (0, 0, 0, 0))
                    if clear_x <= 23:
                        c_c.put_pixel(dx, dy, p["tunic_shadow"])
                    elif clear_x == 24:
                        c_c.put_pixel(dx, dy, p["tunic_base"])
                    else:
                        c_c.put_pixel(dx, dy, p["tunic_highlight"])

            # Arm sleeve hanging straight down along lateral contour (rows 32..35 + bob)
            sleeve_start_y = 32 + bob
            for sy in range(sleeve_start_y, sleeve_start_y + 3):
                c_c.put_pixel(23 + ox, sy + oy, p["tunic_shadow"])
                c_c.put_pixel(24 + ox, sy + oy, p["tunic_base"])

            # Sleeve cuff directly above lowered hand (row 35 + bob)
            cuff_y = 35 + bob
            c_c.put_pixel(23 + ox, cuff_y + oy, p["tunic_crevice"])
            c_c.put_pixel(24 + ox, cuff_y + oy, p["tunic_shadow"])

            # Lowered resting hand at hip/thigh level (rows 36..37 + bob, cols 23..24)
            hand_y = 36 + bob
            # Knuckles / palm
            c_b.put_pixel(23 + ox, hand_y + oy, p["skin_shadow"])
            c_b.put_pixel(24 + ox, hand_y + oy, p["skin_base"])
            # Fingers
            c_b.put_pixel(23 + ox, hand_y + 1 + oy, p["skin_shadow"])
            c_b.put_pixel(24 + ox, hand_y + 1 + oy, p["skin_shadow"])

            # Clear clothes layer where lowered hand sits
            c_c.put_pixel(23 + ox, hand_y + oy, (0, 0, 0, 0))
            c_c.put_pixel(24 + ox, hand_y + oy, (0, 0, 0, 0))
            c_c.put_pixel(23 + ox, hand_y + 1 + oy, (0, 0, 0, 0))
            c_c.put_pixel(24 + ox, hand_y + 1 + oy, (0, 0, 0, 0))

            # Smooth draped tunic across front/abdomen at x in (25, 26)
            c_c.put_pixel(25 + ox, 35 + bob + oy, p["tunic_base"])
            c_c.put_pixel(26 + ox, 35 + bob + oy, p["tunic_highlight"])
            c_c.put_pixel(25 + ox, 36 + bob + oy, p["tunic_shadow"])
            c_c.put_pixel(26 + ox, 36 + bob + oy, p["tunic_base"])

        # 3. Clean spine contour along the torso where the rear pack was removed
        dark_outline = (24, 20, 35, 255)
        for y in range(torso_y_min + oy, torso_y_max + 1 + oy):
            if 0 <= y < 64:
                for x in range(18 + ox, 23 + ox):
                    if 0 <= x < 64:
                        if c_b.get_pixel(x, y)[3] > 0 or c_c.get_pixel(x, y)[3] > 0:
                            if x > 0 and c_b.get_pixel(x - 1, y)[3] == 0 and c_c.get_pixel(x - 1, y)[3] == 0:
                                c_c.put_pixel(x - 1, y, dark_outline)
                            break

        # 4. GEAR LAYER: Clean unencumbered (no hair ribbon, no gold pixels)
        # c_g is kept clean and empty for unencumbered prisoner/escapee status

        # 5. SHADOW LAYER: Ground contact shadow (Clean, crisp, no purple tendrils or smoke)
        foot_x = 24 + ox
        ground_y = 57
        current_feet_y = feet_y + oy

        if action in ("fall", "falling"):
            # Small, faint airborne ground contact indicator
            draw_smooth_ellipse(c_s, foot_x, ground_y, 4, 2, (18, 12, 24, 65))
        elif current_feet_y >= ground_y - 1:
            draw_smooth_ellipse(c_s, foot_x, ground_y, 8, 2, (18, 12, 24, 220))
        else:
            air_dist = ground_y - current_feet_y
            shadow_radius = max(3, 8 - air_dist // 3)
            shadow_alpha = max(70, 220 - air_dist * 12)
            draw_smooth_ellipse(c_s, foot_x, ground_y, shadow_radius, 2, (18, 12, 24, shadow_alpha))

        # During shadow_step dash, add subtle grounded velocity streak
        if action in ("shadow_step", "dash"):
            for dx in range(1, 4):
                draw_smooth_ellipse(c_s, foot_x - dx * 3, ground_y, max(2, 6 - dx), 1, (18, 12, 24, 140 - dx * 35))

        return {
            "Shadow": c_s.image,
            "Body": c_b.image,
            "Clothes": c_c.image,
            "Gear": c_g.image,
        }

    # PROCEDURAL FALLBACK
    mid_x = 32
    bobs = [0, 1, 1, 0, 0, 0]
    bob_y = bobs[step % 6]
    draw_smooth_ellipse(c_s, mid_x, 57, 8, 2, p["shadow_core"])
    c_b.draw_rect(mid_x - 3, 20 + bob_y, 6, 8, fill=p["skin_base"])
    c_c.draw_rect(mid_x - 4, 16 + bob_y, 8, 5, fill=p["hair_dark"])
    c_c.draw_rect(mid_x - 5, 28 + bob_y, 10, 12, fill=p["tunic_base"])

    return {
        "Shadow": c_s.image,
        "Body": c_b.image,
        "Clothes": c_c.image,
        "Gear": c_g.image,
    }

# =============================================================================
# 2. THE LAMP WARDEN - 64x64 RENDERER
# =============================================================================

def render_warden_64_layers(action: str, step: int) -> Dict[str, Image.Image]:
    """
    Renders The Lamp Warden at 64x64 native resolution:
    - Shadow: Heavy contact shadow + volumetric 45-degree erasing light beam across floor.
    - Body: Imposing authoritarian frame, porcelain visor mask with glowing cyan-gold optic bloom.
    - Clothes: Heavy bone-white greatcoat, brass pauldrons, buttons, lapels, swaying coat tails.
    - Gear: Heavy projector staff and ornate brass lantern housing radiant core.
    """
    c_s = PixelCanvas(64, 64)
    c_b = PixelCanvas(64, 64)
    c_c = PixelCanvas(64, 64)
    c_g = PixelCanvas(64, 64)
    p = PALETTE_WARDEN_64
    mid_x = 26  # Placed left to frame lantern staff and beam across foreground

    # Locomotion & Beam dynamics
    bob_y = 0
    leg_l = 0
    leg_r = 0
    staff_tilt = 0
    beam_intense = 1.0

    if action == "idle":
        # 6-frame slow authoritative breathing + lantern shimmer
        bobs = [0, 1, 1, 0, 0, 0]
        bob_y = bobs[step % 6]
        beam_intense = [1.0, 1.1, 1.15, 1.05, 0.95, 1.0][step % 6]
    elif action in ("patrol", "move"):
        # 6-frame heavy, deliberate march
        bobs = [1, 2, 0, 1, 2, 0]
        leg_l_offsets = [-4, -1, 4, -2, 1, 3]
        leg_r_offsets = [4, -2, 1, 3, -4, -1]
        bob_y = bobs[step % 6]
        leg_l = leg_l_offsets[step % 6]
        leg_r = leg_r_offsets[step % 6]
        staff_tilt = 1 if step % 2 == 0 else -1
        beam_intense = 1.1
    elif action in ("alert", "search"):
        # 4-frame intense scanning sweep
        bob_y = 1
        staff_tilt = 2
        beam_intense = 1.35

    head_y = 6 + bob_y
    torso_y = head_y + 14
    belt_y = torso_y + 14
    legs_y = belt_y + 3

    # Lantern position
    lantern_x = mid_x + 15 + staff_tilt
    lantern_y = torso_y + 2 + bob_y

    # --- 1. SHADOW LAYER: Contact Shadow + Volumetric Light Beam ---
    # Heavy boot contact shadow
    draw_smooth_ellipse(c_s, mid_x, 57, 10, 3, p["ground_shadow"])

    # Volumetric Projected Light Beam extending from lantern down-right across floor
    bx0, by0 = lantern_x, lantern_y + 4
    for dist in range(1, 36):
        cy = by0 + dist
        if cy > 63:
            break
        # Beam expands conical shape
        spread = int(dist * 0.38 * beam_intense)
        cx = bx0 + int(dist * 0.32)
        for x in range(cx - spread, cx + spread + 1):
            if not (0 <= x < 64 and 0 <= cy < 64):
                continue
            rel_edge = abs(x - cx) / max(1, spread)
            if rel_edge <= 0.3:
                blend_pixel(c_s, x, cy, p["beam_core"])
            elif rel_edge <= 0.65:
                blend_pixel(c_s, x, cy, p["beam_mid"])
            elif rel_edge <= 0.9:
                blend_pixel(c_s, x, cy, p["beam_edge"])
            else:
                blend_pixel(c_s, x, cy, p["beam_ambient"])

    # Bright beam ground pool where it hits the floor
    pool_cx = bx0 + int(28 * 0.32)
    draw_smooth_ellipse(c_s, pool_cx, 58, int(8 * beam_intense), 3, p["beam_mid"])
    draw_smooth_ellipse(c_s, pool_cx, 58, int(5 * beam_intense), 2, p["beam_core"])

    # --- 2. BODY LAYER: Porcelain Visor Mask & Armored Frame ---
    # Porcelain Face Mask
    for y in range(head_y + 2, head_y + 13):
        w = [8, 10, 11, 12, 12, 12, 11, 10, 8, 6, 4][y - (head_y + 2)]
        x0 = mid_x - w // 2
        x1 = mid_x + w // 2
        for x in range(x0, x1 + 1):
            rel = (x - x0) / max(1, x1 - x0)
            if rel <= 0.2:
                c_b.put_pixel(x, y, p["coat_spec"])
            elif rel <= 0.6:
                c_b.put_pixel(x, y, p["coat_base"])
            elif rel <= 0.85:
                c_b.put_pixel(x, y, p["coat_mid"])
            else:
                c_b.put_pixel(x, y, p["coat_shadow"])

    # Brass filigree mask trim
    c_b.draw_line(mid_x - 5, head_y + 3, mid_x + 5, head_y + 3, p["brass_base"])
    c_b.put_pixel(mid_x - 5, head_y + 4, p["brass_spec"])
    c_b.put_pixel(mid_x + 5, head_y + 4, p["brass_shadow"])

    # Horizontal glowing visor slit
    vy = head_y + 7
    c_b.draw_line(mid_x - 4, vy - 1, mid_x + 4, vy - 1, p["coat_crevice"])
    c_b.draw_line(mid_x - 4, vy + 1, mid_x + 4, vy + 1, p["coat_crevice"])
    c_b.draw_line(mid_x - 3, vy, mid_x + 3, vy, p["optic_lens"])
    c_b.draw_line(mid_x - 1, vy, mid_x + 1, vy, p["optic_core"])
    # Visor optic bloom
    blend_pixel(c_b, mid_x - 2, vy, p["optic_glow"])
    blend_pixel(c_b, mid_x + 2, vy, p["optic_glow"])

    # Heavy Gorget (Neck guard)
    c_b.draw_rect(mid_x - 4, head_y + 13, 9, 2, fill=p["brass_base"], outline=p["brass_shadow"])

    # Left & Right Armored Gauntlets
    # Left hand resting on belt
    c_b.draw_rect(mid_x - 10, torso_y + 8, 4, 4, fill=p["armor_base"], outline=p["iron_rim"])
    # Right hand gripping staff
    c_b.draw_rect(lantern_x - 2, torso_y + 10, 4, 4, fill=p["armor_base"], outline=p["iron_rim"])

    # --- 3. CLOTHES LAYER: Heavy Greatcoat, Pauldrons, Buttons ---
    # Broad Brass Pauldrons (Shoulders)
    # Left Pauldron
    c_c.draw_rect(mid_x - 12, torso_y - 2, 7, 5, fill=p["brass_base"], outline=p["brass_shadow"])
    c_c.draw_line(mid_x - 12, torso_y - 2, mid_x - 6, torso_y - 2, p["brass_spec"])
    # Right Pauldron
    c_c.draw_rect(mid_x + 6, torso_y - 2, 7, 5, fill=p["brass_base"], outline=p["brass_shadow"])
    c_c.draw_line(mid_x + 6, torso_y - 2, mid_x + 12, torso_y - 2, p["brass_spec"])

    # Heavy Greatcoat Torso
    for y in range(torso_y, belt_y):
        prog = (y - torso_y) / max(1, belt_y - torso_y)
        w = int(round(18 - prog * 2))
        x0 = mid_x - w // 2
        x1 = mid_x + w // 2
        for x in range(x0, x1 + 1):
            rel = (x - x0) / max(1, x1 - x0)
            if rel <= 0.2:
                c_c.put_pixel(x, y, p["coat_spec"])
            elif rel <= 0.55:
                c_c.put_pixel(x, y, p["coat_base"])
            elif rel <= 0.8:
                c_c.put_pixel(x, y, p["coat_mid"])
            else:
                c_c.put_pixel(x, y, p["coat_shadow"])

    # Angular Greatcoat Lapels
    c_c.draw_line(mid_x - 5, torso_y, mid_x - 1, torso_y + 6, p["coat_crevice"])
    c_c.draw_line(mid_x + 5, torso_y, mid_x + 1, torso_y + 6, p["coat_crevice"])

    # Double-breasted Brass Buttons (4 rows)
    for row in range(4):
        by = torso_y + 2 + row * 3
        # Left button
        c_c.put_pixel(mid_x - 3, by, p["brass_spec"])
        c_c.put_pixel(mid_x - 3, by + 1, p["brass_shadow"])
        # Right button
        c_c.put_pixel(mid_x + 2, by, p["brass_spec"])
        c_c.put_pixel(mid_x + 2, by + 1, p["brass_shadow"])

    # Broad Leather Belt with Brass Buckle
    c_c.draw_rect(mid_x - 8, belt_y, 17, 3, fill=p["armor_base"], outline=p["armor_shadow"])
    c_c.draw_rect(mid_x - 2, belt_y, 4, 3, fill=p["brass_base"], outline=p["brass_shadow"])
    c_c.put_pixel(mid_x - 2, belt_y, p["brass_spec"])

    # Greatcoat Long Tails (reaching to calves y=52)
    coat_swing = staff_tilt * 2
    for y in range(belt_y + 3, 53):
        prog = (y - (belt_y + 3)) / max(1, 52 - (belt_y + 3))
        w = int(round(16 + prog * 4))
        x0 = mid_x - w // 2 - coat_swing
        x1 = mid_x + w // 2 - coat_swing
        for x in range(x0, x1 + 1):
            if x == mid_x - coat_swing:
                # Center coat vent / split
                c_c.put_pixel(x, y, p["coat_crevice"])
            else:
                rel = (x - x0) / max(1, x1 - x0)
                if rel <= 0.2:
                    c_c.put_pixel(x, y, p["coat_spec"])
                elif rel <= 0.6:
                    c_c.put_pixel(x, y, p["coat_base"])
                else:
                    c_c.put_pixel(x, y, p["coat_shadow"])

    # Armored Trousers & Heavy Boots
    # Left Boot
    b_lx = mid_x - 6
    b_ly = legs_y + 6 + leg_l
    draw_shaded_column(c_c, b_lx, b_lx + 4, b_ly, b_ly + 6,
                       spec=p["iron_rim"], base=p["armor_base"], shadow=p["armor_shadow"])
    # Right Boot
    b_rx = mid_x + 2
    b_ry = legs_y + 6 + leg_r
    draw_shaded_column(c_c, b_rx, b_rx + 4, b_ry, b_ry + 6,
                       spec=p["iron_rim"], base=p["armor_base"], shadow=p["armor_shadow"])

    # --- 4. GEAR LAYER: Projector Staff & Lantern Cage ---
    # Vertical Staff Shaft (Brass and iron)
    staff_x = lantern_x
    c_g.draw_line(staff_x, 8, staff_x, 56, p["brass_shadow"])
    c_g.draw_line(staff_x - 1, 8, staff_x - 1, 56, p["brass_base"])

    # Lantern Brass Cage & Radiant Core
    lx0 = lantern_x - 5
    ly0 = lantern_y - 6
    # Ornate roof arch
    c_g.draw_line(lx0 + 2, ly0, lx0 + 8, ly0, p["brass_spec"])
    c_g.draw_line(lx0, ly0 + 2, lx0 + 10, ly0 + 2, p["brass_base"])
    # Glass and crystal core
    c_g.draw_rect(lx0 + 1, ly0 + 3, 9, 8, fill=p["optic_glow"], outline=p["brass_shadow"])
    c_g.draw_rect(lx0 + 3, ly0 + 4, 5, 6, fill=p["lantern_core"])
    # Brass cage bars
    c_g.draw_line(lx0 + 3, ly0 + 3, lx0 + 3, ly0 + 10, p["brass_base"])
    c_g.draw_line(lx0 + 7, ly0 + 3, lx0 + 7, ly0 + 10, p["brass_base"])
    # Bottom cone aperture
    c_g.draw_line(lx0 + 1, ly0 + 11, lx0 + 9, ly0 + 11, p["brass_spec"])

    return {
        "Shadow": c_s.image,
        "Body": c_b.image,
        "Clothes": c_c.image,
        "Gear": c_g.image,
    }

# =============================================================================
# 3. SELLA (ELDERLY CHARCOAL ARTIST) - 64x64 RENDERER
# =============================================================================

def render_sella_64_layers(action: str, step: int) -> Dict[str, Image.Image]:
    """
    Renders Sella at 64x64 native resolution:
    - Shadow: Thinned, low-opacity ghost shadow (showing harvested memory state).
    - Body: Stooped posture, delicate aged face, kind eyes, fine wrinkles, poised sketching hand.
    - Clothes: Gray hair bun, textured draped woolen shawl with fringed edge, apron with charcoal smudges.
    - Gear: Charcoal drawing stick + airborne charcoal dust particles and sketch marks.
    """
    c_s = PixelCanvas(64, 64)
    c_b = PixelCanvas(64, 64)
    c_c = PixelCanvas(64, 64)
    c_g = PixelCanvas(64, 64)
    p = PALETTE_SELLA_64
    mid_x = 30

    # Stooped posture & sketching animation dynamics
    bob_y = 0
    hand_ox = 0
    hand_oy = 0
    walk_swing = 0

    if action == "idle":
        bobs = [0, 1, 1, 0, 0, 0]
        bob_y = bobs[step % 6]
    elif action in ("sketch", "draw"):
        # 6-frame sketching stroke motions
        bob_y = 1
        stroke_x = [0, 2, 4, 3, 1, -1]
        stroke_y = [0, -2, -1, 2, 3, 1]
        hand_ox = stroke_x[step % 6]
        hand_oy = stroke_y[step % 6]
    elif action in ("walk", "move"):
        # 6-frame gentle grandmotherly shuffle
        bobs = [0, 1, 0, 1, 0, 1]
        bob_y = bobs[step % 6]
        walk_swing = [-2, 0, 2, -1, 1, 0][step % 6]

    head_y = 14 + bob_y
    torso_y = head_y + 12
    skirt_y = torso_y + 12

    # --- 1. SHADOW LAYER: Thinned Ghost Shadow ---
    # Very thin, faint shadow showing her hollowed, partially-extracted status
    draw_smooth_ellipse(c_s, mid_x, 57, 7, 2, p["ghost_shadow"])

    # --- 2. BODY LAYER: Aged Face & Sketching Hand ---
    # Head & Neck (Thrust forward in a gentle hunch)
    hx = mid_x + 3
    for y in range(head_y + 2, head_y + 11):
        w = [6, 8, 9, 9, 8, 7, 6, 5, 4][y - (head_y + 2)]
        x0 = hx - w // 2
        x1 = hx + w // 2
        for x in range(x0, x1 + 1):
            if x <= hx - 1:
                c_b.put_pixel(x, y, p["skin_base"])
            else:
                c_b.put_pixel(x, y, p["skin_shadow"])

    # Delicate aged facial features
    eye_y = head_y + 5
    # Gentle hooded eye
    c_b.draw_line(hx + 1, eye_y - 1, hx + 3, eye_y - 1, p["skin_wrinkle"])
    c_b.put_pixel(hx + 2, eye_y, (90, 85, 95, 255))
    # Brow wrinkle
    c_b.draw_line(hx, eye_y - 3, hx + 2, eye_y - 3, p["skin_wrinkle"])
    # Nose & gentle mouth
    c_b.put_pixel(hx + 4, eye_y + 2, p["skin_shadow"])
    c_b.draw_line(hx + 1, eye_y + 4, hx + 3, eye_y + 4, p["skin_wrinkle"])

    # Sketching Hand (Right arm reaching forward)
    arm_x = mid_x + 8 + hand_ox
    arm_y = torso_y + 4 + hand_oy
    # Forearm
    draw_shaded_column(c_b, arm_x - 4, arm_x, arm_y, arm_y + 2,
                       base=p["skin_base"], shadow=p["skin_shadow"])
    # Aged Hand
    c_b.draw_rect(arm_x, arm_y - 1, 3, 3, fill=p["skin_base"], outline=p["skin_shadow"])
    # Charcoal smudges on fingertips
    c_b.put_pixel(arm_x + 2, arm_y, p["charcoal_smudge"])

    # --- 3. CLOTHES LAYER: Gray Hair, Woolen Shawl, Apron, Skirt ---
    # Gray Hair Bun & Stray Strands
    # Bun at back of head
    draw_smooth_ellipse(c_c, hx - 4, head_y + 3, 3, 3, p["hair_base"])
    c_c.put_pixel(hx - 5, head_y + 2, p["hair_spec"])
    c_c.put_pixel(hx - 3, head_y + 4, p["hair_shadow"])
    # Stray wisps
    c_c.draw_line(hx - 2, head_y + 7, hx - 4, head_y + 9, p["hair_spec"])

    # Thick Draped Woolen Shawl (Over hunched shoulders)
    for y in range(torso_y - 2, skirt_y):
        prog = (y - (torso_y - 2)) / max(1, skirt_y - (torso_y - 2))
        w = int(round(15 + prog * 5))
        x0 = mid_x - w // 2 - 2
        x1 = mid_x + w // 2 + 1
        for x in range(x0, x1 + 1):
            rel = (x - x0) / max(1, x1 - x0)
            if rel <= 0.25:
                c_c.put_pixel(x, y, p["shawl_spec"])
            elif rel <= 0.65:
                c_c.put_pixel(x, y, p["shawl_base"])
            else:
                c_c.put_pixel(x, y, p["shawl_shadow"])

    # Shawl Fringed Edge (Hanging fringe tassels)
    for fx in range(mid_x - 9, mid_x + 10, 2):
        c_c.put_pixel(fx, skirt_y, p["fringe"])
        c_c.put_pixel(fx, skirt_y + 1, p["fringe"])

    # Long Faded Dress & Apron
    for y in range(skirt_y + 2, 55):
        prog = (y - (skirt_y + 2)) / max(1, 54 - (skirt_y + 2))
        w = int(round(14 + prog * 6))
        x0 = mid_x - w // 2 + walk_swing
        x1 = mid_x + w // 2 + walk_swing
        for x in range(x0, x1 + 1):
            # Apron in center
            if abs(x - (mid_x + walk_swing)) <= 4:
                c_c.put_pixel(x, y, p["apron_base"] if x <= mid_x + walk_swing else p["apron_shadow"])
            else:
                c_c.put_pixel(x, y, p["dress_base"] if x < mid_x + walk_swing else p["dress_shadow"])

    # Soft charcoal dust smudges on the apron
    blend_pixel(c_c, mid_x - 1 + walk_swing, skirt_y + 5, p["charcoal_smudge"])
    blend_pixel(c_c, mid_x + walk_swing, skirt_y + 6, p["charcoal_smudge"])
    blend_pixel(c_c, mid_x + 1 + walk_swing, skirt_y + 9, p["charcoal_dust"])
    blend_pixel(c_c, mid_x - 2 + walk_swing, skirt_y + 11, p["charcoal_dust"])

    # Worn shoes peeking out
    c_c.draw_rect(mid_x - 3 + walk_swing, 54, 3, 3, fill=p["boots"])
    c_c.draw_rect(mid_x + 2 + walk_swing, 54, 3, 3, fill=p["boots"])

    # --- 4. GEAR / FX LAYER: Charcoal Stick & Sketching Dust ---
    # Charcoal drawing stick held in right hand
    cx = arm_x + 2
    cy = arm_y
    c_g.draw_line(cx, cy - 1, cx + 3, cy - 3, p["charcoal"])

    if action in ("sketch", "draw"):
        # Delicate airborne charcoal marks and falling dust flecks
        c_g.draw_line(cx + 4, cy - 4, cx + 7, cy - 6, p["charcoal"])
        c_g.put_pixel(cx + 8, cy - 5, p["charcoal_smudge"])
        blend_pixel(c_g, cx + 3, cy + 2, p["charcoal_dust"])
        blend_pixel(c_g, cx + 5, cy + 4, p["charcoal_dust"])

    return {
        "Shadow": c_s.image,
        "Body": c_b.image,
        "Clothes": c_c.image,
        "Gear": c_g.image,
    }

# =============================================================================
# 4. THE KEEPER OF LIGHT - 64x64 RENDERER
# =============================================================================

def render_keeper_64_layers(action: str, step: int) -> Dict[str, Image.Image]:
    """
    Renders The Keeper of Light at 64x64 native resolution:
    - Shadow: NO DARK SHADOW! Radiant golden-cyan ambient light pool on the floor.
    - Body: Ethereal crystalline white mask reflecting divine warmth.
    - Clothes: Flowing pure white & gold ceremonial vestments with floating triangular stole.
    - Gear: Grand concentric solar halo with 8 ray spikes and floating cyan crystal prisms.
    """
    c_s = PixelCanvas(64, 64)
    c_b = PixelCanvas(64, 64)
    c_c = PixelCanvas(64, 64)
    c_g = PixelCanvas(64, 64)
    p = PALETTE_KEEPER_64
    mid_x = 32

    # Ethereal levitation sine wave
    float_y = int(math.sin((step % 6) * 1.047) * 2)
    offer_reach = 0
    halo_pulse = 0

    if action == "idle":
        halo_pulse = [0, 1, 1, 0, 0, 0][step % 6]
    elif action == "offer":
        # 6-frame ceremonial offer gesture
        reach_offsets = [0, 2, 4, 5, 4, 2]
        offer_reach = reach_offsets[step % 6]
        halo_pulse = 2
    elif action in ("glide", "move"):
        # 6-frame smooth flight
        halo_pulse = 1

    head_y = 9 + float_y
    torso_y = head_y + 13
    vest_y = torso_y + 12

    # --- 1. SHADOW LAYER: Ambient Radiant Floor Pool (NO DARK SHADOW) ---
    pool_w = 16 + halo_pulse * 2
    draw_smooth_ellipse(c_s, mid_x, 57, pool_w, 4, p["pool_falloff"])
    draw_smooth_ellipse(c_s, mid_x, 57, pool_w - 5, 3, p["pool_cyan"])
    draw_smooth_ellipse(c_s, mid_x, 57, pool_w - 9, 2, p["pool_core"])

    # --- 2. BODY LAYER: Ethereal Crystalline Mask ---
    # Immaculate Crystalline Mask (Featureless divine radiance)
    for y in range(head_y + 1, head_y + 12):
        w = [6, 8, 10, 11, 11, 10, 10, 9, 8, 6, 4][y - (head_y + 1)]
        x0 = mid_x - w // 2
        x1 = mid_x + w // 2
        for x in range(x0, x1 + 1):
            rel = (x - x0) / max(1, x1 - x0)
            if rel <= 0.3:
                c_b.put_pixel(x, y, p["crystal_spec"])
            elif rel <= 0.7:
                c_b.put_pixel(x, y, p["crystal_base"])
            else:
                c_b.put_pixel(x, y, p["crystal_glow"])

    # Radiant golden collar / neck band
    c_b.draw_line(mid_x - 3, head_y + 12, mid_x + 3, head_y + 12, p["halo_gold"])

    # Ethereal floating hands
    # Left hand
    c_b.draw_rect(mid_x - 9, torso_y + 6, 3, 4, fill=p["crystal_spec"], outline=p["crystal_glow"])
    # Right hand (offers light forward)
    rx = mid_x + 7 + offer_reach
    ry = torso_y + 5 - offer_reach // 2
    c_b.draw_rect(rx, ry, 4, 3, fill=p["crystal_spec"], outline=p["crystal_glow"])
    if action == "offer":
        # Radiant mote in open palm
        c_b.put_pixel(rx + 1, ry - 2, p["halo_core"])
        blend_pixel(c_b, rx + 1, ry - 2, p["prism_glow"])

    # --- 3. CLOTHES LAYER: Pristine White & Gold Ceremonial Vestments ---
    # Cascading layered robes
    for y in range(torso_y, 53 + float_y):
        prog = (y - torso_y) / max(1, (53 + float_y) - torso_y)
        w = int(round(14 + prog * 10))
        x0 = mid_x - w // 2
        x1 = mid_x + w // 2
        for x in range(x0, x1 + 1):
            rel = (x - x0) / max(1, x1 - x0)
            if rel <= 0.2:
                c_c.put_pixel(x, y, p["robe_spec"])
            elif rel <= 0.55:
                c_c.put_pixel(x, y, p["robe_base"])
            elif rel <= 0.8:
                c_c.put_pixel(x, y, p["robe_mid"])
            else:
                c_c.put_pixel(x, y, p["robe_shadow"])

    # Golden Filigree Triangular Stole hanging down center
    for y in range(torso_y + 1, vest_y + 4):
        sw = max(1, 4 - (y - (torso_y + 1)) // 3)
        c_c.draw_line(mid_x - sw, y, mid_x + sw, y, p["halo_gold"])
        c_c.put_pixel(mid_x, y, p["halo_core"])

    # Floating golden hem border with cyan prism accents
    hem_y = 52 + float_y
    for x in range(mid_x - 11, mid_x + 12):
        c_c.put_pixel(x, hem_y, p["halo_gold"])
        if x % 4 == 0:
            c_c.put_pixel(x, hem_y + 1, p["prism_base"])

    # --- 4. GEAR / HALO LAYER: Concentric Solar Halo & Floating Prisms ---
    # Halo center behind head
    hcx = mid_x
    hcy = head_y + 5
    hr = 15 + halo_pulse

    # 1. Outer Golden Ring with 8 Solar Spikes
    for angle_deg in range(0, 360, 45):
        rad = math.radians(angle_deg)
        # Spike base on ring
        sx0 = int(round(hcx + math.cos(rad) * hr))
        sy0 = int(round(hcy + math.sin(rad) * hr))
        # Spike tip
        sx1 = int(round(hcx + math.cos(rad) * (hr + 4)))
        sy1 = int(round(hcy + math.sin(rad) * (hr + 4)))
        c_g.draw_line(sx0, sy0, sx1, sy1, p["halo_gold"])
        c_g.put_pixel(sx1, sy1, p["halo_core"])

    # Circular golden halo rim
    for deg in range(0, 360, 15):
        rad = math.radians(deg)
        hx = int(round(hcx + math.cos(rad) * hr))
        hy = int(round(hcy + math.sin(rad) * hr))
        c_g.put_pixel(hx, hy, p["halo_gold"])

    # 2. Inner Cyan Crystal Ring
    for deg in range(0, 360, 20):
        rad = math.radians(deg)
        hx = int(round(hcx + math.cos(rad) * (hr - 5)))
        hy = int(round(hcy + math.sin(rad) * (hr - 5)))
        c_g.put_pixel(hx, hy, p["prism_base"])

    # 3. Four Floating Cyan Crystal Prism Shards (Orbiting halo)
    prism_orbit = [(hr + 2, -45), (hr + 3, 45), (hr + 2, 135), (hr + 3, 225)]
    for r_dist, base_deg in prism_orbit:
        rad = math.radians(base_deg + (step % 6) * 10)
        px = int(round(hcx + math.cos(rad) * r_dist))
        py = int(round(hcy + math.sin(rad) * r_dist))
        c_g.draw_rect(px - 1, py - 1, 3, 3, fill=p["prism_base"])
        c_g.put_pixel(px, py, p["prism_spec"])
        blend_pixel(c_g, px, py, p["prism_glow"])

    return {
        "Shadow": c_s.image,
        "Body": c_b.image,
        "Clothes": c_c.image,
        "Gear": c_g.image,
    }

# =============================================================================
# 5. THE HOLLOW CITIZEN - 64x64 RENDERER
# =============================================================================

def render_hollow_citizen_64_layers(action: str, step: int) -> Dict[str, Image.Image]:
    """
    Renders The Hollow Citizen at 64x64 native resolution:
    - Shadow: Extremely thinned ghost shadow (25% opacity).
    - Body: Slumped posture, vacant eyes without gleam, pale drained skin.
    - Clothes: Coarse patched linen tunic, rolled-up sleeves, worn trousers, clogs.
    - Gear: Simple tied cord rope belt.
    """
    c_s = PixelCanvas(64, 64)
    c_b = PixelCanvas(64, 64)
    c_c = PixelCanvas(64, 64)
    c_g = PixelCanvas(64, 64)
    p = PALETTE_HOLLOW_64
    mid_x = 32

    bob_y = 0
    leg_l = 0
    leg_r = 0

    if action == "idle":
        bobs = [0, 1, 1, 0, 0, 0]
        bob_y = bobs[step % 6]
    elif action in ("move", "work"):
        # 6-frame weary shuffle
        bobs = [1, 2, 0, 1, 2, 0]
        leg_l_offsets = [-3, 0, 3, -1, 1, 2]
        leg_r_offsets = [3, -1, 1, 2, -3, 0]
        bob_y = bobs[step % 6]
        leg_l = leg_l_offsets[step % 6]
        leg_r = leg_r_offsets[step % 6]

    head_y = 13 + bob_y
    torso_y = head_y + 12
    belt_y = torso_y + 11
    legs_y = belt_y + 2

    # --- 1. SHADOW LAYER: Faint Ghost Shadow ---
    draw_smooth_ellipse(c_s, mid_x, 57, 7, 2, p["ghost_shadow"])

    # --- 2. BODY LAYER: Pale Face & Vacant Gaze ---
    for y in range(head_y + 3, head_y + 11):
        w = [6, 8, 9, 9, 8, 7, 5, 4][y - (head_y + 3)]
        x0 = mid_x - w // 2
        x1 = mid_x + w // 2
        for x in range(x0, x1 + 1):
            if x <= mid_x:
                c_b.put_pixel(x, y, p["skin_base"])
            else:
                c_b.put_pixel(x, y, p["skin_shadow"])

    # Vacant hollow eyes (no gleam / no soul)
    eye_y = head_y + 6
    c_b.draw_line(mid_x - 3, eye_y - 1, mid_x - 1, eye_y - 1, p["eye_socket"])
    c_b.put_pixel(mid_x - 2, eye_y, p["vacant_iris"])
    c_b.draw_line(mid_x + 1, eye_y - 1, mid_x + 3, eye_y - 1, p["eye_socket"])
    c_b.put_pixel(mid_x + 2, eye_y, p["vacant_iris"])

    # Weary arms hanging limp
    c_b.draw_rect(mid_x - 7, torso_y + 4, 2, 7, fill=p["skin_base"])
    c_b.draw_rect(mid_x + 6, torso_y + 4, 2, 7, fill=p["skin_shadow"])

    # --- 3. CLOTHES LAYER: Patched Linen Tunic, Trousers, Clogs ---
    # Slumped shoulders & coarse linen tunic
    for y in range(torso_y, belt_y):
        prog = (y - torso_y) / max(1, belt_y - torso_y)
        w = int(round(14 - prog * 2))
        x0 = mid_x - w // 2
        x1 = mid_x + w // 2
        for x in range(x0, x1 + 1):
            rel = (x - x0) / max(1, x1 - x0)
            if rel <= 0.2:
                c_c.put_pixel(x, y, p["tunic_spec"])
            elif rel <= 0.6:
                c_c.put_pixel(x, y, p["tunic_base"])
            else:
                c_c.put_pixel(x, y, p["tunic_shadow"])

    # Patched cloth square on chest
    c_c.draw_rect(mid_x - 4, torso_y + 3, 3, 3, fill=p["patch"], outline=p["tunic_crevice"])

    # Rolled-up sleeve cuffs
    c_c.draw_rect(mid_x - 7, torso_y + 2, 3, 2, fill=p["tunic_spec"])
    c_c.draw_rect(mid_x + 5, torso_y + 2, 3, 2, fill=p["tunic_shadow"])

    # Trousers
    # Left leg
    draw_shaded_column(c_c, mid_x - 5, mid_x - 2, legs_y, legs_y + 8 + leg_l,
                       base=p["pants_base"], shadow=p["pants_shadow"])
    # Right leg
    draw_shaded_column(c_c, mid_x + 2, mid_x + 5, legs_y, legs_y + 8 + leg_r,
                       base=p["pants_base"], shadow=p["pants_shadow"])

    # Worn work clogs
    c_c.draw_rect(mid_x - 6, legs_y + 8 + leg_l, 4, 3, fill=p["clogs"])
    c_c.draw_rect(mid_x + 2, legs_y + 8 + leg_r, 4, 3, fill=p["clogs"])

    # --- 4. GEAR LAYER: Simple Tied Cord Belt ---
    c_g.draw_line(mid_x - 5, belt_y, mid_x + 5, belt_y, p["tunic_spec"])
    # Hanging cord end
    c_g.draw_line(mid_x - 2, belt_y + 1, mid_x - 2, belt_y + 4, p["tunic_spec"])

    return {
        "Shadow": c_s.image,
        "Body": c_b.image,
        "Clothes": c_c.image,
        "Gear": c_g.image,
    }

# =============================================================================
# PROJECT BUILDER & EXPORTER FOR 64x64
# =============================================================================

FRAGMENTS_CHARACTERS_64 = {
    "mira": {
        "name": "Mira",
        "description": "Protagonist: unencumbered rogue escapee in canonical slate-navy tunic, sleek dark hair, relaxed standing idle posture, 5-state animation set (idle, move, jump, shadow_step, falling) (crafted from The Female Adventurer).",
        "renderer": render_mira_64_layers,
        "animations": {
            "idle": 8,
            "move": 8,
            "jump": 8,
            "shadow_step": 8,
            "falling": 6,
        },
    },
    "lamp_warden": {
        "name": "The Lamp Warden",
        "description": "Halcyon patrol enforcer with porcelain visor and light projector lantern.",
        "renderer": render_warden_64_layers,
        "animations": {
            "idle": 6,
            "patrol": 6,
            "alert": 4,
        },
    },
    "sella": {
        "name": "Sella",
        "description": "Elderly Hollow charcoal artist with woolen shawl and faint ghost shadow.",
        "renderer": render_sella_64_layers,
        "animations": {
            "idle": 6,
            "sketch": 6,
            "walk": 6,
        },
    },
    "keeper_of_light": {
        "name": "The Keeper of Light",
        "description": "Ruler of Halcyon with solar halo, pristine vestments, and ambient light pool.",
        "renderer": render_keeper_64_layers,
        "animations": {
            "idle": 6,
            "offer": 6,
            "glide": 6,
        },
    },
    "hollow_citizen": {
        "name": "The Hollow Citizen",
        "description": "Ambient NPC of the Dim Quarter with blank gaze and thinned shadow.",
        "renderer": render_hollow_citizen_64_layers,
        "animations": {
            "idle": 6,
            "work": 6,
        },
    },
}

def build_fragments_character_project_64(char_id: str) -> AsepriteProject:
    """Builds a complete, 4-layer AsepriteProject at native 64x64 for a Fragments character."""
    if char_id not in FRAGMENTS_CHARACTERS_64:
        raise ValueError(f"Unknown Fragments character '{char_id}'. Available: {list(FRAGMENTS_CHARACTERS_64.keys())}")

    info = FRAGMENTS_CHARACTERS_64[char_id]
    renderer = info["renderer"]
    animations = info["animations"]

    proj = AsepriteProject(64, 64)
    # 4 distinct production layers
    proj.add_layer("Shadow")
    proj.add_layer("Body")
    proj.add_layer("Clothes")
    proj.add_layer("Gear")

    current_frame = 0
    for anim_name, frame_count in animations.items():
        start_frame = current_frame
        for step in range(frame_count):
            layer_images = renderer(anim_name, step)
            proj.add_animation_frame(duration_ms=100, layer_images=layer_images)
            current_frame += 1
        end_frame = current_frame - 1
        proj.add_tag(anim_name, start_frame, end_frame)

    return proj

def export_fragments_character_suite_64(
    char_id: str,
    output_dir: Union[str, Path],
    scale: int = 4,
) -> Dict[str, str]:
    """
    Exports full 64x64 game assets suite for a character:
    - Layered .aseprite project
    - Horizontal sprite sheet (PNG with padding=0 for direct Unity engine slicing)
    - TexturePacker JSON sheet metadata
    - High-visibility 400% preview GIF
    - Individual tag GIFs for each animation state
    """
    out_dir = Path(output_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    proj = build_fragments_character_project_64(char_id)

    # 1. Aseprite Project file
    ase_path = out_dir / f"{char_id}.aseprite"
    proj.save(ase_path)

    # 2. Horizontal Sprite Sheet & JSON (padding=0 for seamless 64x64 grid slicing)
    sheet_png = out_dir / f"{char_id}_sheet.png"
    sheet_json = out_dir / f"{char_id}_sheet.json"
    export_sprite_sheet_native(
        proj,
        output_png=sheet_png,
        output_json=sheet_json,
        padding=0,
        layout="horizontal",
    )

    # 3. Scaled Looping Preview GIF (400%)
    preview_gif = out_dir / f"{char_id}_preview.gif"
    export_animated_gif(proj, preview_gif, scale=scale, loop=0)

    # 4. Individual Tag GIFs (idle.gif, move.gif, etc.)
    tag_gifs = export_tag_gifs(proj, out_dir, character_id=char_id, scale=scale, loop=0)

    return {
        "aseprite": str(ase_path),
        "sheet_png": str(sheet_png),
        "sheet_json": str(sheet_json),
        "preview_gif": str(preview_gif),
        **tag_gifs,
    }
