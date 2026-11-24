"""
Procedural Pixel Art Obstacles and Environmental Hazards Generator.
Generates responsive, game-ready obstacles and traps:
- Retractable Floor Spikes (4-frame hidden -> telegraph -> snap thrust -> retract)
- Spinning Steel Buzzsaw Blade (4-frame rotation with specular slash and friction sparks)
- Stackable Wooden/Metal Cargo Crates (volumetric X-brace with corner iron brackets)
- Explosive TNT Barrels (4-frame flickering sparked fuse and coopered staves)
- Snapping Bear Trap (4-frame armed open -> spring shut -> teeth interlock -> locked)
- Bubbling Hazard Pools (4-frame bubbling acid, lava, and void ooze)
"""

from __future__ import annotations

import math
from typing import Dict, List, Optional, Tuple, Union
from PIL import Image

from libresprite_game_mcp.core.aseprite_file import AsepriteProject
from libresprite_game_mcp.core.palettes import RGBA, hex_to_rgba
from libresprite_game_mcp.core.pixel_art_ops import PixelCanvas


# ==============================================================================
# 1. RETRACTABLE FLOOR SPIKES
# ==============================================================================

def build_animated_spikes(width: int = 16, height: int = 16, spike_type: str = "floor_metal") -> AsepriteProject:
    """
    Builds a 4-frame animated retractable floor trap:
    Frame 0: Flush in floor slot (hidden/idle)
    Frame 1: Telegraph warning (tips poke up with glint)
    Frame 2: Snapping thrust (fully extended sharp spears with blood/spark)
    Frame 3: Retracting (half descending)
    """
    proj = AsepriteProject(width, height)
    scale = max(1, width // 16)
    cx = width // 2

    c_steel_high = hex_to_rgba("#f1f5f9")
    c_steel_mid = hex_to_rgba("#94a3b8")
    c_steel_dark = hex_to_rgba("#475569")
    c_blood = hex_to_rgba("#dc2626") if "blood" in spike_type else hex_to_rgba("#38bdf8")
    c_slot = hex_to_rgba("#0f172a")
    c_plate = hex_to_rgba("#334155")
    c_outline = hex_to_rgba("#090d16")

    # Frame 0: Hidden
    c0 = PixelCanvas(width, height)
    # Ground metal plate
    c0.draw_rect(scale, (height - 4) * scale, width - 2 * scale, 3 * scale, fill=c_plate)
    c0.draw_line(scale, (height - 4) * scale, width - 2 * scale, (height - 4) * scale, hex_to_rgba("#64748b"))
    # Recessed slot slits
    for sx in [3 * scale, cx - scale, width - 5 * scale]:
        c0.draw_rect(sx, (height - 3) * scale, 2 * scale, scale, fill=c_slot)
    c0.add_outline(c_outline)
    proj.add_animation_frame(duration_ms=400, layer_images={"Spikes": c0.image})

    # Frame 1: Telegraph warning
    c1 = PixelCanvas(width, height)
    c1.draw_rect(scale, (height - 4) * scale, width - 2 * scale, 3 * scale, fill=c_plate)
    c1.draw_line(scale, (height - 4) * scale, width - 2 * scale, (height - 4) * scale, hex_to_rgba("#64748b"))
    for sx in [3 * scale, cx - scale, width - 5 * scale]:
        c1.draw_rect(sx, (height - 3) * scale, 2 * scale, scale, fill=c_slot)
        # Warning tips poking out
        c1.put_pixel(sx, (height - 5) * scale, c_steel_high)
        c1.put_pixel(sx + scale, (height - 5) * scale, c_steel_mid)
        c1.put_pixel(sx, (height - 4) * scale, c_steel_dark)
    c1.add_outline(c_outline)
    proj.add_animation_frame(duration_ms=120, layer_images={"Spikes": c1.image})

    # Frame 2: Thrust / Fully extended
    c2 = PixelCanvas(width, height)
    c2.draw_rect(scale, (height - 4) * scale, width - 2 * scale, 3 * scale, fill=c_plate)
    c2.draw_line(scale, (height - 4) * scale, width - 2 * scale, (height - 4) * scale, hex_to_rgba("#64748b"))
    for sx in [3 * scale, cx - scale, width - 5 * scale]:
        c2.draw_rect(sx, (height - 3) * scale, 2 * scale, scale, fill=c_slot)
        # Long spear blade thrusting upward
        for y in range(3 * scale, (height - 3) * scale):
            c2.put_pixel(sx, y, c_steel_high)
            c2.put_pixel(sx + scale, y, c_steel_mid)
        # Sharp tip
        c2.put_pixel(sx, 2 * scale, c_steel_high)
        # Glint / drip
        c2.put_pixel(sx, 3 * scale, c_blood)
    c2.add_outline(c_outline)
    proj.add_animation_frame(duration_ms=250, layer_images={"Spikes": c2.image})

    # Frame 3: Retracting
    c3 = PixelCanvas(width, height)
    c3.draw_rect(scale, (height - 4) * scale, width - 2 * scale, 3 * scale, fill=c_plate)
    c3.draw_line(scale, (height - 4) * scale, width - 2 * scale, (height - 4) * scale, hex_to_rgba("#64748b"))
    for sx in [3 * scale, cx - scale, width - 5 * scale]:
        c3.draw_rect(sx, (height - 3) * scale, 2 * scale, scale, fill=c_slot)
        # Halfway down
        for y in range(7 * scale, (height - 3) * scale):
            c3.put_pixel(sx, y, c_steel_high)
            c3.put_pixel(sx + scale, y, c_steel_dark)
        c3.put_pixel(sx, 6 * scale, c_steel_mid)
    c3.add_outline(c_outline)
    proj.add_animation_frame(duration_ms=150, layer_images={"Spikes": c3.image})

    proj.add_tag("idle_hidden", 0, 0)
    proj.add_tag("telegraph", 1, 1)
    proj.add_tag("thrust", 2, 2)
    proj.add_tag("retract", 3, 3)
    return proj


# ==============================================================================
# 2. SPINNING SAWBLADE HAZARD
# ==============================================================================

def build_animated_sawblade(size: int = 32, blade_type: str = "steel_circular") -> AsepriteProject:
    """
    Builds a 4-frame animated spinning buzzsaw blade with radial cutting teeth,
    axle bolt hub, and rotating specular glints.
    """
    proj = AsepriteProject(size, size)
    cx = size // 2
    cy = size // 2
    radius = size // 2 - 3

    c_steel_edge = hex_to_rgba("#f8fafc")
    c_steel_body = hex_to_rgba("#94a3b8")
    c_steel_shade = hex_to_rgba("#475569")
    c_axle = hex_to_rgba("#1e293b")
    c_bolt = hex_to_rgba("#cbd5e1")
    c_outline = hex_to_rgba("#090d16")

    angles_offsets = [0.0, math.pi / 4.0, math.pi / 2.0, 3.0 * math.pi / 4.0]
    num_teeth = 8

    for f_idx, base_angle in enumerate(angles_offsets):
        canvas = PixelCanvas(size, size)

        # 1. Main circular disc body
        canvas.draw_circle(cx, cy, radius - 1, fill=c_steel_body)

        # 2. Teeth around the rim
        for i in range(num_teeth):
            angle = base_angle + (i * 2.0 * math.pi / num_teeth)
            tip_x = int(cx + (radius + 1) * math.cos(angle))
            tip_y = int(cy + (radius + 1) * math.sin(angle))
            back_x = int(cx + (radius - 2) * math.cos(angle - 0.35))
            back_y = int(cy + (radius - 2) * math.sin(angle - 0.35))
            front_x = int(cx + (radius - 1) * math.cos(angle + 0.15))
            front_y = int(cy + (radius - 1) * math.sin(angle + 0.15))

            canvas.draw.polygon([(tip_x, tip_y), (back_x, back_y), (front_x, front_y)], fill=c_steel_edge)

        # 3. Cutout speed slots inside disc
        slot_angle = base_angle + 0.2
        for s in range(4):
            sa = slot_angle + (s * math.pi / 2.0)
            sx = int(cx + (radius // 2) * math.cos(sa))
            sy = int(cy + (radius // 2) * math.sin(sa))
            canvas.put_pixel(sx, sy, c_steel_shade)

        # 4. Specular glint swipe
        glint_angle = base_angle + math.pi / 3.0
        gx = int(cx + (radius - 3) * math.cos(glint_angle))
        gy = int(cy + (radius - 3) * math.sin(glint_angle))
        canvas.put_pixel(gx, gy, hex_to_rgba("#ffffff"))
        canvas.put_pixel(gx + 1, gy, c_steel_edge)

        # 5. Central axle hub & bolt
        canvas.draw_circle(cx, cy, 3, fill=c_axle)
        canvas.draw_circle(cx, cy, 1, fill=c_bolt)

        canvas.add_outline(c_outline)
        proj.add_animation_frame(duration_ms=80, layer_images={"Sawblade": canvas.image})

    proj.add_tag("spin", 0, 3)
    return proj


# ==============================================================================
# 3. STACKABLE CARGO CRATE
# ==============================================================================

def generate_crate(crate_type: str = "wooden_cargo", size: int = 16) -> Image.Image:
    """
    Generates a volumetric stackable cargo crate:
    - Diagonal X-cross reinforcement beams
    - Iron corner brackets with rivets
    - Wood plank cluster shading
    """
    canvas = PixelCanvas(size, size)
    scale = max(1, size // 16)

    if crate_type == "reinforced_metal":
        c_face = hex_to_rgba("#64748b")
        c_face_dark = hex_to_rgba("#475569")
        c_highlight = hex_to_rgba("#cbd5e1")
        c_trim = hex_to_rgba("#334155")
        c_rivet = hex_to_rgba("#f1f5f9")
        c_outline = hex_to_rgba("#0f172a")
    elif crate_type == "ancient_stone":
        c_face = hex_to_rgba("#78716c")
        c_face_dark = hex_to_rgba("#57534e")
        c_highlight = hex_to_rgba("#a8a29e")
        c_trim = hex_to_rgba("#44403c")
        c_rivet = hex_to_rgba("#22c55e")  # moss fleck
        c_outline = hex_to_rgba("#1c1917")
    else:  # wooden_cargo
        c_face = hex_to_rgba("#854d0e")
        c_face_dark = hex_to_rgba("#713f12")
        c_highlight = hex_to_rgba("#ca8a04")
        c_trim = hex_to_rgba("#451a03")
        c_rivet = hex_to_rgba("#94a3b8")  # iron rivet
        c_outline = hex_to_rgba("#271202")

    # 1. Base box surface
    canvas.draw_rect(scale, scale, size - 2 * scale, size - 2 * scale, fill=c_face)
    # Inner inset panel
    canvas.draw_rect(3 * scale, 3 * scale, size - 6 * scale, size - 6 * scale, fill=c_face_dark)

    # 2. Diagonal 'X' Cross Brace
    for i in range(3 * scale, size - 3 * scale):
        canvas.put_pixel(i, i, c_face)
        canvas.put_pixel(size - 1 - i, i, c_face)
        # highlight on top of diagonal
        if i < size - 4 * scale:
            canvas.put_pixel(i, i - scale, c_highlight)

    # 3. Outer Frame Border
    canvas.draw_rect(scale, scale, size - 2 * scale, 2 * scale, fill=c_trim)  # top rim
    canvas.draw_rect(scale, size - 3 * scale, size - 2 * scale, 2 * scale, fill=c_trim)  # bottom rim
    canvas.draw_rect(scale, scale, 2 * scale, size - 2 * scale, fill=c_trim)  # left rim
    canvas.draw_rect(size - 3 * scale, scale, 2 * scale, size - 2 * scale, fill=c_trim)  # right rim

    # Top highlight edge
    canvas.draw_line(scale, scale, size - 2 * scale, scale, c_highlight)

    # 4. Iron Corner Brackets & Rivets
    # Top-Left
    canvas.draw_rect(scale, scale, 3 * scale, 3 * scale, fill=hex_to_rgba("#475569"))
    canvas.put_pixel(2 * scale, 2 * scale, c_rivet)
    # Top-Right
    canvas.draw_rect(size - 4 * scale, scale, 3 * scale, 3 * scale, fill=hex_to_rgba("#475569"))
    canvas.put_pixel(size - 3 * scale, 2 * scale, c_rivet)
    # Bottom-Left
    canvas.draw_rect(scale, size - 4 * scale, 3 * scale, 3 * scale, fill=hex_to_rgba("#334155"))
    canvas.put_pixel(2 * scale, size - 3 * scale, c_rivet)
    # Bottom-Right
    canvas.draw_rect(size - 4 * scale, size - 4 * scale, 3 * scale, 3 * scale, fill=hex_to_rgba("#334155"))
    canvas.put_pixel(size - 3 * scale, size - 3 * scale, c_rivet)

    canvas.add_outline(c_outline)
    return canvas.image


# ==============================================================================
# 4. EXPLOSIVE TNT BARREL
# ==============================================================================

def build_animated_barrel(barrel_type: str = "explosive_tnt", size: int = 16) -> AsepriteProject:
    """
    Builds a 4-frame animated barrel with sparked burning fuse and coopered staves.
    """
    proj = AsepriteProject(size, size)
    scale = max(1, size // 16)
    cx = size // 2

    c_wood = hex_to_rgba("#78350f")
    c_wood_light = hex_to_rgba("#a16207")
    c_wood_dark = hex_to_rgba("#451a03")
    c_iron_hoop = hex_to_rgba("#475569")
    c_iron_light = hex_to_rgba("#94a3b8")
    c_red_band = hex_to_rgba("#dc2626")
    c_fuse = hex_to_rgba("#d97706")
    c_spark_core = hex_to_rgba("#ffffff")
    c_spark_gold = hex_to_rgba("#facc15")
    c_spark_orange = hex_to_rgba("#f97316")
    c_outline = hex_to_rgba("#1f0d02")

    spark_offsets = [
        (0, 0, c_spark_core),
        (scale, -scale, c_spark_gold),
        (0, -scale, c_spark_orange),
        (-scale, 0, c_spark_gold),
    ]

    for f_idx, (sox, soy, spark_color) in enumerate(spark_offsets):
        canvas = PixelCanvas(size, size)

        # 1. Ground contact shadow
        canvas.draw.ellipse([2 * scale, (size - 3) * scale, (size - 3) * scale, (size - 1) * scale], fill=(10, 10, 15, 80))

        # 2. Barrel Body (Bulging coopered cylinder)
        # Top lid ellipse
        canvas.draw.ellipse([3 * scale, 3 * scale, (size - 4) * scale, 6 * scale], fill=c_wood_dark)
        canvas.draw.ellipse([4 * scale, 4 * scale, (size - 5) * scale, 5 * scale], fill=c_wood)

        # Main curved barrel staves
        canvas.draw_rect(2 * scale, 5 * scale, size - 4 * scale, (size - 7) * scale, fill=c_wood)
        canvas.draw_line(2 * scale, 5 * scale, 2 * scale, (size - 3) * scale, c_wood_light)
        canvas.draw_line((size - 3) * scale, 5 * scale, (size - 3) * scale, (size - 3) * scale, c_wood_dark)

        # 3. Middle Red TNT Band or Stave shading
        if "tnt" in barrel_type:
            canvas.draw_rect(2 * scale, 7 * scale, size - 4 * scale, 4 * scale, fill=c_red_band)
            # White "TNT" marking in center
            canvas.draw_line(cx - 3 * scale, 8 * scale, cx + 3 * scale, 8 * scale, hex_to_rgba("#fef2f2"))
            canvas.put_pixel(cx - 2 * scale, 9 * scale, hex_to_rgba("#fef2f2"))
            canvas.put_pixel(cx + 2 * scale, 9 * scale, hex_to_rgba("#fef2f2"))
            canvas.put_pixel(cx, 9 * scale, hex_to_rgba("#fef2f2"))

        # 4. Iron Hoops (Top and bottom metal bands)
        # Upper hoop
        canvas.draw_line(2 * scale, 5 * scale, (size - 3) * scale, 5 * scale, c_iron_hoop)
        canvas.put_pixel(3 * scale, 5 * scale, c_iron_light)
        # Lower hoop
        canvas.draw_line(2 * scale, (size - 4) * scale, (size - 3) * scale, (size - 4) * scale, c_iron_hoop)
        canvas.put_pixel(3 * scale, (size - 4) * scale, c_iron_light)

        # 5. Protruding Burning Rope Fuse
        fuse_tip_x = cx + scale
        fuse_tip_y = 2 * scale
        canvas.draw_line(cx, 4 * scale, fuse_tip_x, fuse_tip_y, c_fuse)

        # Animated Spark Flame
        canvas.put_pixel(fuse_tip_x + sox, fuse_tip_y + soy, spark_color)
        canvas.put_pixel(fuse_tip_x + sox, fuse_tip_y + soy - scale, c_spark_gold)
        canvas.put_pixel(fuse_tip_x + sox + scale, fuse_tip_y + soy, c_spark_orange)

        canvas.add_outline(c_outline)
        proj.add_animation_frame(duration_ms=100, layer_images={"Barrel": canvas.image})

    proj.add_tag("fuse_burn", 0, 3)
    return proj


# ==============================================================================
# 5. SNAPPING BEAR TRAP
# ==============================================================================

def build_animated_bear_trap(size: int = 16, trap_type: str = "iron_jaw") -> AsepriteProject:
    """
    Builds a 4-frame animated bear trap:
    Frame 0: Armed open (circular iron jaws spread on ground with center trigger pad)
    Frame 1: Triggering (jaws spring upward at 45 degrees)
    Frame 2: Snapped shut (jaws clamped vertical, interlocking triangular teeth)
    Frame 3: Locked shut
    """
    proj = AsepriteProject(size, size)
    scale = max(1, size // 16)
    cx = size // 2
    cy = size // 2

    c_steel = hex_to_rgba("#94a3b8")
    c_steel_high = hex_to_rgba("#f1f5f9")
    c_steel_dark = hex_to_rgba("#475569")
    c_base = hex_to_rgba("#334155")
    c_pressure_plate = hex_to_rgba("#e2e8f0")
    c_spark = hex_to_rgba("#facc15")
    c_outline = hex_to_rgba("#090d16")

    # Frame 0: Armed Open
    c0 = PixelCanvas(size, size)
    # Ground shadow
    c0.draw.ellipse([scale, (size - 4) * scale, (size - 2) * scale, (size - 1) * scale], fill=(10, 10, 15, 80))
    # Base ring & cross bar
    c0.draw_rect(3 * scale, (size - 3) * scale, size - 6 * scale, scale, fill=c_base)
    # Center pressure trigger plate
    c0.draw_rect(cx - scale, (size - 4) * scale, 2 * scale, scale, fill=c_pressure_plate)
    # Jaws lying open flat left & right with serrated teeth pointing upward
    c0.draw_line(2 * scale, (size - 3) * scale, 4 * scale, (size - 3) * scale, c_steel)
    c0.draw_line((size - 5) * scale, (size - 3) * scale, (size - 3) * scale, (size - 3) * scale, c_steel)
    # Teeth sticking up
    c0.put_pixel(2 * scale, (size - 4) * scale, c_steel_high)
    c0.put_pixel(4 * scale, (size - 4) * scale, c_steel_high)
    c0.put_pixel((size - 5) * scale, (size - 4) * scale, c_steel_high)
    c0.put_pixel((size - 3) * scale, (size - 4) * scale, c_steel_high)
    c0.add_outline(c_outline)
    proj.add_animation_frame(duration_ms=400, layer_images={"BearTrap": c0.image})

    # Frame 1: Triggering (Jaws leaping up at 45 deg)
    c1 = PixelCanvas(size, size)
    c1.draw.ellipse([2 * scale, (size - 4) * scale, (size - 3) * scale, (size - 1) * scale], fill=(10, 10, 15, 80))
    c1.draw_rect(3 * scale, (size - 3) * scale, size - 6 * scale, scale, fill=c_base)
    # Depressed pressure plate
    c1.draw_rect(cx - scale, (size - 3) * scale, 2 * scale, scale, fill=c_steel_dark)
    # Jaws angled inward
    c1.draw_line(3 * scale, (size - 3) * scale, 5 * scale, (size - 6) * scale, c_steel)
    c1.draw_line((size - 4) * scale, (size - 3) * scale, (size - 6) * scale, (size - 6) * scale, c_steel)
    c1.put_pixel(5 * scale, (size - 7) * scale, c_steel_high)
    c1.put_pixel((size - 6) * scale, (size - 7) * scale, c_steel_high)
    c1.add_outline(c_outline)
    proj.add_animation_frame(duration_ms=80, layer_images={"BearTrap": c1.image})

    # Frame 2: Snapped Shut (interlocked teeth & sparks)
    c2 = PixelCanvas(size, size)
    c2.draw.ellipse([3 * scale, (size - 4) * scale, (size - 4) * scale, (size - 1) * scale], fill=(10, 10, 15, 80))
    c2.draw_rect(4 * scale, (size - 3) * scale, size - 8 * scale, scale, fill=c_base)
    # Vertical clamped jaws in center
    for y in range(4 * scale, (size - 3) * scale):
        c2.put_pixel(cx - scale, y, c_steel)
        c2.put_pixel(cx, y, c_steel_dark)
        c2.put_pixel(cx + scale, y, c_steel)
    # Interlocking sawtooth pattern
    c2.put_pixel(cx - scale, 5 * scale, c_steel_high)
    c2.put_pixel(cx + scale, 6 * scale, c_steel_high)
    c2.put_pixel(cx - scale, 7 * scale, c_steel_high)
    # Impact friction sparks
    c2.put_pixel(cx - 2 * scale, 4 * scale, c_spark)
    c2.put_pixel(cx + 2 * scale, 5 * scale, c_spark)
    c2.put_pixel(cx, 3 * scale, hex_to_rgba("#ffffff"))
    c2.add_outline(c_outline)
    proj.add_animation_frame(duration_ms=150, layer_images={"BearTrap": c2.image})

    # Frame 3: Locked Shut
    c3 = PixelCanvas(size, size)
    c3.draw.ellipse([3 * scale, (size - 4) * scale, (size - 4) * scale, (size - 1) * scale], fill=(10, 10, 15, 80))
    c3.draw_rect(4 * scale, (size - 3) * scale, size - 8 * scale, scale, fill=c_base)
    for y in range(4 * scale, (size - 3) * scale):
        c3.put_pixel(cx - scale, y, c_steel)
        c3.put_pixel(cx, y, c_steel_dark)
        c3.put_pixel(cx + scale, y, c_steel)
    c3.put_pixel(cx - scale, 5 * scale, c_steel_high)
    c3.put_pixel(cx + scale, 6 * scale, c_steel_high)
    c3.add_outline(c_outline)
    proj.add_animation_frame(duration_ms=250, layer_images={"BearTrap": c3.image})

    proj.add_tag("armed", 0, 0)
    proj.add_tag("snap", 1, 2)
    proj.add_tag("closed", 3, 3)
    return proj


# ==============================================================================
# 6. BUBBLING HAZARD POOL (ACID, LAVA, VOID OOZE)
# ==============================================================================

def build_animated_toxic_pool(width: int = 32, height: int = 16, pool_type: str = "acid") -> AsepriteProject:
    """
    Builds a 4-frame animated hazard pool with liquid motion and bubbling/popping steam.
    Types: acid, lava, void_ooze.
    """
    proj = AsepriteProject(width, height)
    scale = max(1, width // 32)
    cx = width // 2
    cy = height // 2

    if pool_type == "lava":
        c_rim = hex_to_rgba("#44403c")
        c_rim_dark = hex_to_rgba("#1c1917")
        c_liq_surface = hex_to_rgba("#f97316")
        c_liq_deep = hex_to_rgba("#b91c1c")
        c_bubble_high = hex_to_rgba("#fef08a")
        c_bubble_mid = hex_to_rgba("#eab308")
    elif pool_type == "void_ooze":
        c_rim = hex_to_rgba("#312e81")
        c_rim_dark = hex_to_rgba("#0f172a")
        c_liq_surface = hex_to_rgba("#7c3aed")
        c_liq_deep = hex_to_rgba("#4c1d95")
        c_bubble_high = hex_to_rgba("#f0abfc")
        c_bubble_mid = hex_to_rgba("#c084fc")
    else:  # acid
        c_rim = hex_to_rgba("#334155")
        c_rim_dark = hex_to_rgba("#0f172a")
        c_liq_surface = hex_to_rgba("#84cc16")
        c_liq_deep = hex_to_rgba("#3f6212")
        c_bubble_high = hex_to_rgba("#ecfccb")
        c_bubble_mid = hex_to_rgba("#bef264")

    c_outline = hex_to_rgba("#090d16")

    bubble_specs = [
        # Frame 0: small bubble on left, medium bubble on right
        [(cx - 6 * scale, cy, 1, False), (cx + 6 * scale, cy + scale, 2, False)],
        # Frame 1: medium bubble on left, popping bubble on right
        [(cx - 6 * scale, cy, 2, False), (cx + 6 * scale, cy + scale, 3, True)],
        # Frame 2: popping bubble on left, droplets on right
        [(cx - 6 * scale, cy, 3, True), (cx + 7 * scale, cy - scale, 1, False)],
        # Frame 3: calm surface / new tiny seed bubbles
        [(cx - 2 * scale, cy + scale, 1, False), (cx + 4 * scale, cy, 1, False)],
    ]

    for f_idx, bubbles in enumerate(bubble_specs):
        canvas = PixelCanvas(width, height)

        # 1. Outer Basin Crater / Stone Rim
        canvas.draw.ellipse([scale, scale, (width - 2) * scale, (height - 2) * scale], fill=c_rim)
        # Recessed dark pit edge
        canvas.draw.ellipse([2 * scale, 2 * scale, (width - 3) * scale, (height - 3) * scale], fill=c_rim_dark)

        # 2. Viscous Liquid Surface
        canvas.draw.ellipse([3 * scale, 3 * scale, (width - 4) * scale, (height - 4) * scale], fill=c_liq_deep)
        canvas.draw.ellipse([4 * scale, 4 * scale, (width - 5) * scale, (height - 6) * scale], fill=c_liq_surface)

        # 3. Wave ripples
        canvas.draw_line(cx - 8 * scale, cy, cx + 8 * scale, cy, c_bubble_mid)

        # 4. Bubbles
        for bx, by, b_rad, is_popping in bubbles:
            if is_popping:
                # Popping ring & flying vapor droplets
                canvas.draw_circle(bx, by, b_rad, fill=c_liq_surface)
                canvas.put_pixel(bx - b_rad, by, c_bubble_high)
                canvas.put_pixel(bx + b_rad, by, c_bubble_high)
                canvas.put_pixel(bx, by - b_rad - scale, c_bubble_high)  # droplet jumping up
            else:
                # Expanding sphere
                canvas.draw_circle(bx, by, b_rad, fill=c_bubble_mid)
                canvas.put_pixel(bx, by - scale, c_bubble_high)

        canvas.add_outline(c_outline)
        proj.add_animation_frame(duration_ms=130, layer_images={"ToxicPool": canvas.image})

    proj.add_tag("bubble", 0, 3)
    return proj
