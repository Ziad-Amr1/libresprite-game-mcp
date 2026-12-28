"""
Procedural Pixel Art Furniture and Interior Props Generator.
Generates volumetric, charming pixel art furniture:
- Tables (Tavern Table, Scholar Desk, Stone Altar)
- Seating (Wooden Chair, Cushioned Stool, Royal Throne, Crypt Throne)
- Beds (Cozy Rustic Bed, Royal Canopy Bed)
- Storage (Library Bookshelf, Alchemist Cabinet)
- Animated Interior Props (Crackling Stone Fireplace, Grandfather Clock with Pendulum)
- Wall Decor (Hanging Royal Tapestry)
"""

from __future__ import annotations

from typing import Dict, List, Optional, Tuple, Union
from PIL import Image

from libresprite_game_mcp.core.aseprite_file import AsepriteProject
from libresprite_game_mcp.core.palettes import RGBA, hex_to_rgba
from libresprite_game_mcp.core.pixel_art_ops import PixelCanvas


# ==============================================================================
# 1. TABLES & DESKS
# ==============================================================================

def generate_table(table_type: str = "wooden_tavern", width: int = 32, height: int = 16) -> Image.Image:
    """
    Generates a volumetric pixel art table with cast shadow and tabletop items.
    Types: wooden_tavern, scholar_desk, stone_altar.
    """
    canvas = PixelCanvas(width, height)
    scale = max(1, width // 32)
    cx = width // 2

    if table_type == "stone_altar":
        c_top = hex_to_rgba("#94a3b8")
        c_top_light = hex_to_rgba("#cbd5e1")
        c_top_dark = hex_to_rgba("#64748b")
        c_body = hex_to_rgba("#475569")
        c_body_dark = hex_to_rgba("#334155")
        c_outline = hex_to_rgba("#0f172a")

        # Ground shadow
        canvas.draw.ellipse([2 * scale, (height - 3) * scale, (width - 3) * scale, (height - 1) * scale], fill=(10, 10, 15, 80))
        # Stone pedestal base
        canvas.draw_rect(4 * scale, 7 * scale, width - 8 * scale, (height - 9) * scale, fill=c_body)
        canvas.draw_line(4 * scale, (height - 3) * scale, width - 5 * scale, (height - 3) * scale, c_body_dark)
        # Tabletop slab
        canvas.draw_rect(2 * scale, 3 * scale, width - 4 * scale, 4 * scale, fill=c_top)
        canvas.draw_line(2 * scale, 3 * scale, width - 3 * scale, 3 * scale, c_top_light)
        canvas.draw_line(2 * scale, 6 * scale, width - 3 * scale, 6 * scale, c_top_dark)
        # Runic glow in center
        canvas.draw_line(cx - 3 * scale, 4 * scale, cx + 3 * scale, 4 * scale, hex_to_rgba("#38bdf8"))
        canvas.put_pixel(cx, 5 * scale, hex_to_rgba("#bae6fd"))
        canvas.add_outline(c_outline)

    else:  # wooden_tavern & scholar_desk
        c_wood_light = hex_to_rgba("#a16207")
        c_wood_mid = hex_to_rgba("#854d0e")
        c_wood_dark = hex_to_rgba("#713f12")
        c_wood_deep = hex_to_rgba("#422006")
        c_outline = hex_to_rgba("#271202")

        # 1. Ground shadow under table
        canvas.draw.ellipse([3 * scale, (height - 3) * scale, (width - 4) * scale, (height - 1) * scale], fill=(10, 10, 15, 75))

        # 2. Turned wooden legs (4 legs: 2 front, 2 recessed in background)
        # Background legs (darker)
        canvas.draw_rect(6 * scale, 6 * scale, 2 * scale, (height - 8) * scale, fill=c_wood_deep)
        canvas.draw_rect((width - 8) * scale, 6 * scale, 2 * scale, (height - 8) * scale, fill=c_wood_deep)
        # Foreground legs
        canvas.draw_rect(4 * scale, 6 * scale, 2 * scale, (height - 8) * scale, fill=c_wood_dark)
        canvas.draw_line(4 * scale, 6 * scale, 4 * scale, (height - 3) * scale, c_wood_mid)
        canvas.draw_rect((width - 6) * scale, 6 * scale, 2 * scale, (height - 8) * scale, fill=c_wood_dark)
        canvas.draw_line((width - 6) * scale, 6 * scale, (width - 6) * scale, (height - 3) * scale, c_wood_mid)

        # Cross stretcher bar connecting legs
        canvas.draw_line(6 * scale, (height - 5) * scale, (width - 7) * scale, (height - 5) * scale, c_wood_dark)

        # 3. Thick wooden tabletop (beveled apron)
        canvas.draw_rect(2 * scale, 3 * scale, width - 4 * scale, 4 * scale, fill=c_wood_mid)
        # Top surface highlight edge
        canvas.draw_line(2 * scale, 3 * scale, width - 3 * scale, 3 * scale, c_wood_light)
        # Table apron shadow underneath
        canvas.draw_line(2 * scale, 6 * scale, width - 3 * scale, 6 * scale, c_wood_deep)
        # Wood plank seam lines on surface
        canvas.put_pixel(cx - 4 * scale, 4 * scale, c_wood_dark)
        canvas.put_pixel(cx + 4 * scale, 4 * scale, c_wood_dark)

        # 4. Tabletop props
        if table_type == "scholar_desk":
            # Rolled parchment scroll on left
            canvas.draw_rect(cx - 7 * scale, 2 * scale, 4 * scale, 2 * scale, fill=hex_to_rgba("#fef3c7"))
            canvas.put_pixel(cx - 5 * scale, 2 * scale, hex_to_rgba("#dc2626"))  # red wax ribbon
            # Glass inkpot with feather quill on right
            canvas.draw_rect(cx + 4 * scale, 2 * scale, 2 * scale, 2 * scale, fill=hex_to_rgba("#1e293b"))
            # White quill feather leaning back-right
            canvas.draw_line(cx + 5 * scale, 2 * scale, cx + 7 * scale, 0, hex_to_rgba("#f8fafc"))
        elif table_type == "wooden_tavern":
            # Pewter / wood beer mug on tabletop
            canvas.draw_rect(cx - 2 * scale, 1 * scale, 3 * scale, 3 * scale, fill=hex_to_rgba("#cbd5e1"))
            # Golden ale & white foam top
            canvas.put_pixel(cx - 1 * scale, 1 * scale, hex_to_rgba("#ffffff"))
            canvas.put_pixel(cx, 1 * scale, hex_to_rgba("#ffffff"))
            canvas.put_pixel(cx - 1 * scale, 2 * scale, hex_to_rgba("#facc15"))
            # Mug handle
            canvas.put_pixel(cx - 3 * scale, 2 * scale, hex_to_rgba("#94a3b8"))

        canvas.add_outline(c_outline)

    return canvas.image


# ==============================================================================
# 2. CHAIRS, STOOLS & THRONES
# ==============================================================================

def generate_chair(chair_type: str = "wooden_chair", width: int = 16, height: int = 16) -> Image.Image:
    """
    Generates pixel art seating: wooden_chair, cushioned_stool, royal_throne, crypt_throne.
    """
    # Auto-adjust height for tall thrones
    if "throne" in chair_type and height < 24:
        height = 24

    canvas = PixelCanvas(width, height)
    scale = max(1, width // 16)
    cx = width // 2

    if chair_type == "cushioned_stool":
        c_wood = hex_to_rgba("#854d0e")
        c_cushion = hex_to_rgba("#dc2626")
        c_cushion_light = hex_to_rgba("#ef4444")
        c_cushion_shadow = hex_to_rgba("#991b1b")
        c_outline = hex_to_rgba("#450a0a")

        # Ground shadow
        canvas.draw.ellipse([3 * scale, (height - 3) * scale, (width - 4) * scale, (height - 1) * scale], fill=(10, 10, 15, 70))
        # Legs
        canvas.draw_line(4 * scale, 8 * scale, 3 * scale, (height - 2) * scale, c_wood)
        canvas.draw_line((width - 5) * scale, 8 * scale, (width - 4) * scale, (height - 2) * scale, c_wood)
        canvas.draw_line(cx, 8 * scale, cx, (height - 2) * scale, hex_to_rgba("#59311e"))
        # Round cushion top
        canvas.draw.ellipse([2 * scale, 4 * scale, (width - 3) * scale, 8 * scale], fill=c_cushion)
        canvas.draw_line(3 * scale, 5 * scale, (width - 4) * scale, 5 * scale, c_cushion_light)
        canvas.draw_line(3 * scale, 7 * scale, (width - 4) * scale, 7 * scale, c_cushion_shadow)
        canvas.add_outline(c_outline)

    elif chair_type == "royal_throne":
        c_gold = hex_to_rgba("#facc15")
        c_gold_dark = hex_to_rgba("#b45309")
        c_velvet = hex_to_rgba("#b91c1c")
        c_velvet_light = hex_to_rgba("#ef4444")
        c_outline = hex_to_rgba("#451a03")

        # Ground shadow
        canvas.draw.ellipse([2 * scale, (height - 3) * scale, (width - 3) * scale, (height - 1) * scale], fill=(10, 10, 15, 80))
        # Ornate High backrest
        canvas.draw_rect(3 * scale, 2 * scale, width - 6 * scale, (height - 10) * scale, fill=c_gold)
        canvas.draw_rect(5 * scale, 4 * scale, width - 10 * scale, (height - 14) * scale, fill=c_velvet)
        # Gold crown finials
        canvas.put_pixel(3 * scale, 1 * scale, c_gold)
        canvas.put_pixel((width - 4) * scale, 1 * scale, c_gold)
        canvas.put_pixel(cx, 0, c_gold)
        # Velvet Seat cushion
        canvas.draw_rect(3 * scale, (height - 9) * scale, width - 6 * scale, 4 * scale, fill=c_velvet)
        canvas.draw_line(3 * scale, (height - 9) * scale, (width - 4) * scale, (height - 9) * scale, c_velvet_light)
        # Armrests
        canvas.draw_rect(2 * scale, (height - 11) * scale, 2 * scale, 5 * scale, fill=c_gold)
        canvas.draw_rect((width - 4) * scale, (height - 11) * scale, 2 * scale, 5 * scale, fill=c_gold_dark)
        # Legs
        canvas.draw_rect(3 * scale, (height - 5) * scale, 2 * scale, 3 * scale, fill=c_gold)
        canvas.draw_rect((width - 5) * scale, (height - 5) * scale, 2 * scale, 3 * scale, fill=c_gold_dark)
        canvas.add_outline(c_outline)

    elif chair_type == "crypt_throne":
        c_slate = hex_to_rgba("#1e1b4b")
        c_slate_dark = hex_to_rgba("#0f172a")
        c_purple = hex_to_rgba("#c084fc")
        c_outline = hex_to_rgba("#020617")

        canvas.draw.ellipse([2 * scale, (height - 3) * scale, (width - 3) * scale, (height - 1) * scale], fill=(5, 5, 10, 90))
        # Gothic pointed backrest
        canvas.draw_rect(3 * scale, 4 * scale, width - 6 * scale, (height - 11) * scale, fill=c_slate)
        # Pointed gothic spire arch top
        canvas.draw_line(3 * scale, 4 * scale, cx, 1 * scale, c_slate)
        canvas.draw_line(width - 4 * scale, 4 * scale, cx, 1 * scale, c_slate)
        # Glowing purple skull rune in back
        canvas.put_pixel(cx, 5 * scale, c_purple)
        canvas.draw_line(cx - scale, 7 * scale, cx + scale, 7 * scale, c_purple)
        # Seat
        canvas.draw_rect(3 * scale, (height - 8) * scale, width - 6 * scale, 4 * scale, fill=c_slate_dark)
        canvas.draw_rect(3 * scale, (height - 4) * scale, 2 * scale, 3 * scale, fill=c_slate)
        canvas.draw_rect((width - 5) * scale, (height - 4) * scale, 2 * scale, 3 * scale, fill=c_slate)
        canvas.add_outline(c_outline)

    else:  # wooden_chair
        c_wood_light = hex_to_rgba("#a16207")
        c_wood = hex_to_rgba("#854d0e")
        c_wood_dark = hex_to_rgba("#59311e")
        c_outline = hex_to_rgba("#271202")

        canvas.draw.ellipse([2 * scale, (height - 3) * scale, (width - 3) * scale, (height - 1) * scale], fill=(10, 10, 15, 70))
        # Backrest slats
        canvas.draw_line(3 * scale, 2 * scale, 3 * scale, 8 * scale, c_wood)
        canvas.draw_line((width - 4) * scale, 2 * scale, (width - 4) * scale, 8 * scale, c_wood_dark)
        canvas.draw_line(3 * scale, 2 * scale, (width - 4) * scale, 2 * scale, c_wood_light)
        canvas.draw_line(3 * scale, 5 * scale, (width - 4) * scale, 5 * scale, c_wood)
        # Seat
        canvas.draw_rect(2 * scale, 8 * scale, width - 4 * scale, 2 * scale, fill=c_wood)
        canvas.draw_line(2 * scale, 8 * scale, width - 3 * scale, 8 * scale, c_wood_light)
        # Legs
        canvas.draw_rect(3 * scale, 10 * scale, 2 * scale, (height - 11) * scale, fill=c_wood)
        canvas.draw_rect((width - 5) * scale, 10 * scale, 2 * scale, (height - 11) * scale, fill=c_wood_dark)
        canvas.add_outline(c_outline)

    return canvas.image


# ==============================================================================
# 3. BEDS (COZY MEADOW & ROYAL CANOPY)
# ==============================================================================

def generate_bed(bed_type: str = "cozy_bed", width: int = 32, height: int = 24) -> Image.Image:
    """
    Generates a volumetric bed with headboard, soft pillow indent, and folded blanket.
    Types: cozy_bed, royal_bed.
    """
    canvas = PixelCanvas(width, height)
    scale = max(1, width // 32)

    c_wood = hex_to_rgba("#854d0e")
    c_wood_dark = hex_to_rgba("#59311e")
    c_wood_light = hex_to_rgba("#a16207")
    c_pillow = hex_to_rgba("#f8fafc")
    c_pillow_shadow = hex_to_rgba("#cbd5e1")
    c_blanket = hex_to_rgba("#dc2626") if bed_type == "cozy_bed" else hex_to_rgba("#7e22ce")
    c_blanket_light = hex_to_rgba("#ef4444") if bed_type == "cozy_bed" else hex_to_rgba("#c084fc")
    c_blanket_dark = hex_to_rgba("#991b1b") if bed_type == "cozy_bed" else hex_to_rgba("#3b0764")
    c_outline = hex_to_rgba("#271202")

    # 1. Ground shadow
    canvas.draw.ellipse([2 * scale, (height - 3) * scale, (width - 3) * scale, (height - 1) * scale], fill=(10, 10, 15, 80))

    # 2. Wooden Headboard on Left (tall: y = 4..20, x = 2..5)
    canvas.draw_rect(2 * scale, 4 * scale, 4 * scale, (height - 6) * scale, fill=c_wood)
    canvas.draw_line(2 * scale, 4 * scale, 5 * scale, 4 * scale, c_wood_light)
    canvas.draw_line(2 * scale, 4 * scale, 2 * scale, (height - 3) * scale, c_wood_light)
    # Headboard posts finials
    canvas.put_pixel(3 * scale, 3 * scale, c_wood_light)

    # 3. Footboard on Right (lower: y = 10..20, x = width-6..width-3)
    canvas.draw_rect((width - 6) * scale, 10 * scale, 4 * scale, (height - 12) * scale, fill=c_wood_dark)
    canvas.put_pixel((width - 5) * scale, 9 * scale, c_wood)

    # 4. Mattress & Bedframe base
    canvas.draw_rect(5 * scale, 14 * scale, width - 11 * scale, (height - 16) * scale, fill=c_wood_dark)

    # 5. Fluffy Pillow on left
    canvas.draw.ellipse([5 * scale, 9 * scale, 12 * scale, 14 * scale], fill=c_pillow)
    canvas.put_pixel(8 * scale, 11 * scale, c_pillow_shadow)  # head indent

    # 6. Folded Bed Sheets (white trim folded back)
    canvas.draw_rect(11 * scale, 11 * scale, 4 * scale, 5 * scale, fill=hex_to_rgba("#f1f5f9"))

    # 7. Quilted Blanket draping towards right
    canvas.draw_rect(14 * scale, 11 * scale, width - 19 * scale, 6 * scale, fill=c_blanket)
    # Top highlight
    canvas.draw_line(14 * scale, 11 * scale, (width - 6) * scale, 11 * scale, c_blanket_light)
    # Draping folds
    canvas.draw_line(20 * scale, 12 * scale, 20 * scale, 16 * scale, c_blanket_dark)
    canvas.draw_line(25 * scale, 12 * scale, 25 * scale, 16 * scale, c_blanket_dark)

    canvas.add_outline(c_outline)
    return canvas.image


# ==============================================================================
# 4. BOOKSHELVES & CABINETS
# ==============================================================================

def generate_bookshelf(shelf_type: str = "library_bookshelf", width: int = 24, height: int = 32) -> Image.Image:
    """
    Generates a library bookshelf or alchemist cabinet with books, scrolls, and vials.
    """
    canvas = PixelCanvas(width, height)
    scale = max(1, width // 24)

    c_wood = hex_to_rgba("#854d0e")
    c_wood_light = hex_to_rgba("#a16207")
    c_wood_dark = hex_to_rgba("#59311e")
    c_interior = hex_to_rgba("#291304")
    c_outline = hex_to_rgba("#1c0a02")

    book_colors = [
        hex_to_rgba("#dc2626"), hex_to_rgba("#2563eb"), hex_to_rgba("#16a34a"),
        hex_to_rgba("#ca8a04"), hex_to_rgba("#7e22ce"), hex_to_rgba("#ea580c")
    ]

    # Ground shadow
    canvas.draw.ellipse([2 * scale, (height - 3) * scale, (width - 3) * scale, (height - 1) * scale], fill=(10, 10, 15, 80))

    # Outer cabinet frame
    canvas.draw_rect(2 * scale, 2 * scale, width - 4 * scale, height - 4 * scale, fill=c_wood)
    # Recessed dark interior
    canvas.draw_rect(4 * scale, 4 * scale, width - 8 * scale, height - 8 * scale, fill=c_interior)

    # 3 Shelves (horizontal beams)
    shelf_ys = [11 * scale, 19 * scale, 27 * scale]
    for sy in shelf_ys:
        canvas.draw_rect(3 * scale, sy, width - 6 * scale, 2 * scale, fill=c_wood)
        canvas.draw_line(3 * scale, sy, width - 4 * scale, sy, c_wood_light)

    # Populate Shelf 1 (Top: books lined up)
    bx = 5 * scale
    for i, col in enumerate(book_colors[:5]):
        book_h = (4 + (i % 2) * 2) * scale
        canvas.draw_rect(bx, 11 * scale - book_h, 2 * scale, book_h, fill=col)
        # Gold spine line
        canvas.put_pixel(bx, 11 * scale - book_h + scale, hex_to_rgba("#fef08a"))
        bx += 2 * scale

    # Populate Shelf 2 (Middle: books + scrolls + potion vial)
    bx = 5 * scale
    canvas.draw_rect(bx, 19 * scale - 5 * scale, 3 * scale, 5 * scale, fill=hex_to_rgba("#2563eb"))
    bx += 4 * scale
    # Rolled parchment scrolls
    canvas.draw_rect(bx, 19 * scale - 4 * scale, 3 * scale, 4 * scale, fill=hex_to_rgba("#fef3c7"))
    canvas.put_pixel(bx + scale, 19 * scale - 2 * scale, hex_to_rgba("#dc2626"))
    bx += 4 * scale
    # Glass potion flask
    canvas.draw_rect(bx, 19 * scale - 3 * scale, 2 * scale, 3 * scale, fill=hex_to_rgba("#38bdf8"))
    canvas.put_pixel(bx, 19 * scale - 4 * scale, hex_to_rgba("#854d0e"))  # cork

    # Populate Shelf 3 (Bottom: heavy grimoire book stack)
    canvas.draw_rect(5 * scale, 27 * scale - 2 * scale, 6 * scale, 2 * scale, fill=hex_to_rgba("#7e22ce"))
    canvas.draw_rect(6 * scale, 27 * scale - 4 * scale, 5 * scale, 2 * scale, fill=hex_to_rgba("#dc2626"))

    # Top pediment crown molding
    canvas.draw_line(2 * scale, 2 * scale, width - 3 * scale, 2 * scale, c_wood_light)
    canvas.add_outline(c_outline)
    return canvas.image


# ==============================================================================
# 5. ANIMATED INTERIOR PROPS (FIREPLACE & CLOCK)
# ==============================================================================

def build_animated_fireplace(width: int = 32, height: int = 32) -> AsepriteProject:
    """
    Builds a 4-frame animated cobblestone fireplace with dancing flame and crackling embers.
    """
    proj = AsepriteProject(width, height)
    scale = max(1, width // 32)
    cx = width // 2

    c_stone = hex_to_rgba("#64748b")
    c_stone_light = hex_to_rgba("#94a3b8")
    c_stone_dark = hex_to_rgba("#334155")
    c_hearth = hex_to_rgba("#0f172a")
    c_mantel = hex_to_rgba("#854d0e")
    c_fire_core = hex_to_rgba("#ffffff")
    c_fire_yellow = hex_to_rgba("#facc15")
    c_fire_orange = hex_to_rgba("#ea580c")
    c_fire_red = hex_to_rgba("#dc2626")
    c_outline = hex_to_rgba("#0f172a")

    flame_offsets = [
        [(0, 0), (-1, -1), (0, -2)],
        [(-1, 0), (0, -1), (1, -2)],
        [(1, 0), (0, -1), (-1, -2)],
        [(0, 0), (1, -1), (0, -2)],
    ]

    for f_idx, offs in enumerate(flame_offsets):
        canvas = PixelCanvas(width, height)

        # Ground shadow
        canvas.draw.ellipse([2 * scale, (height - 3) * scale, (width - 3) * scale, (height - 1) * scale], fill=(10, 10, 15, 80))

        # Cobblestone Fireplace Body (x = 3..width-4, y = 6..height-3)
        canvas.draw_rect(3 * scale, 6 * scale, width - 6 * scale, height - 9 * scale, fill=c_stone)
        # Stone brick seams
        canvas.draw_line(8 * scale, 8 * scale, 14 * scale, 8 * scale, c_stone_dark)
        canvas.draw_line(18 * scale, 8 * scale, 24 * scale, 8 * scale, c_stone_dark)

        # Wooden Mantelpiece at Top (y = 4..7)
        canvas.draw_rect(2 * scale, 4 * scale, width - 4 * scale, 3 * scale, fill=c_mantel)
        canvas.draw_line(2 * scale, 4 * scale, width - 3 * scale, 4 * scale, hex_to_rgba("#a16207"))

        # Recessed Arched Hearth Cavity (y = 12..28, x = 8..23)
        hearth_x0 = 8 * scale
        hearth_x1 = width - 9 * scale
        hearth_y0 = 12 * scale
        hearth_y1 = height - 4 * scale
        canvas.draw_rect(hearth_x0, hearth_y0, hearth_x1 - hearth_x0 + scale, hearth_y1 - hearth_y0, fill=c_hearth)
        # Stone arch curve at top of cavity
        canvas.draw_line(hearth_x0, hearth_y0, hearth_x1, hearth_y0, c_stone_dark)

        # Burning Logs at bottom of hearth
        canvas.draw_line(hearth_x0 + 2 * scale, hearth_y1 - scale, hearth_x1 - 2 * scale, hearth_y1 - scale, hex_to_rgba("#422006"))
        canvas.draw_line(hearth_x0 + 3 * scale, hearth_y1 - 2 * scale, hearth_x1 - 3 * scale, hearth_y1 - 2 * scale, hex_to_rgba("#78350f"))

        # 4-tier Dancing Flame (Red base -> Orange mid -> Yellow core -> White heat)
        flame_cy = hearth_y1 - 3 * scale
        canvas.draw_circle(cx, flame_cy, 4 * scale, fill=c_fire_red)
        canvas.draw_circle(cx + offs[0][0] * scale, flame_cy - scale, 3 * scale, fill=c_fire_orange)
        canvas.draw_circle(cx + offs[1][0] * scale, flame_cy - 2 * scale, 2 * scale, fill=c_fire_yellow)
        canvas.put_pixel(cx + offs[2][0] * scale, flame_cy - 3 * scale, c_fire_core)

        # Rising sparks & smoke motes
        spark_y = flame_cy - (5 + (f_idx * 2)) * scale
        canvas.put_pixel(cx + (1 if f_idx % 2 == 0 else -1) * 2 * scale, spark_y, c_fire_yellow)

        canvas.add_outline(c_outline)
        proj.add_animation_frame(duration_ms=110, layer_images={"Fireplace": canvas.image})

    proj.add_tag("burn", 0, 3)
    proj.add_tag("crackle", 0, 3)
    return proj


def build_animated_clock(width: int = 16, height: int = 32) -> AsepriteProject:
    """
    Builds a 4-frame animated grandfather clock with swinging golden pendulum.
    """
    proj = AsepriteProject(width, height)
    scale = max(1, width // 16)
    cx = width // 2

    c_wood = hex_to_rgba("#78350f")
    c_wood_dark = hex_to_rgba("#451a03")
    c_gold = hex_to_rgba("#facc15")
    c_face = hex_to_rgba("#fef3c7")
    c_outline = hex_to_rgba("#271202")

    pendulum_offsets = [-2, 0, 2, 0]

    for f_idx, pend_ox in enumerate(pendulum_offsets):
        canvas = PixelCanvas(width, height)
        canvas.draw.ellipse([2 * scale, (height - 3) * scale, (width - 3) * scale, (height - 1) * scale], fill=(10, 10, 15, 75))

        # Clock body tower
        canvas.draw_rect(3 * scale, 3 * scale, width - 6 * scale, height - 6 * scale, fill=c_wood)
        canvas.draw_rect(5 * scale, 12 * scale, width - 10 * scale, 12 * scale, fill=c_wood_dark)

        # Clock dial face at top
        canvas.draw.ellipse([4 * scale, 4 * scale, (width - 5) * scale, 10 * scale], fill=c_face)
        # Clock hands
        canvas.put_pixel(cx, 7 * scale, hex_to_rgba("#0f172a"))
        canvas.put_pixel(cx, 6 * scale, hex_to_rgba("#0f172a"))
        canvas.put_pixel(cx + scale, 7 * scale, hex_to_rgba("#0f172a"))

        # Swinging Pendulum in glass body
        canvas.draw_line(cx, 13 * scale, cx + pend_ox * scale, 21 * scale, c_gold)
        canvas.draw_circle(cx + pend_ox * scale, 21 * scale, scale, fill=c_gold)

        canvas.add_outline(c_outline)
        proj.add_animation_frame(duration_ms=130, layer_images={"Clock": canvas.image})

    proj.add_tag("tick", 0, 3)
    return proj


def generate_tapestry(tapestry_type: str = "royal_sun", width: int = 16, height: int = 32) -> Image.Image:
    """Generates a hanging woven banner/tapestry with swallowtail fringe."""
    canvas = PixelCanvas(width, height)
    scale = max(1, width // 16)
    cx = width // 2

    c_fabric = hex_to_rgba("#991b1b") if "royal" in tapestry_type else hex_to_rgba("#1e1b4b")
    c_fabric_light = hex_to_rgba("#dc2626") if "royal" in tapestry_type else hex_to_rgba("#4338ca")
    c_gold = hex_to_rgba("#facc15")
    c_rod = hex_to_rgba("#854d0e")
    c_outline = hex_to_rgba("#271202")

    # Hanging wooden rod at top
    canvas.draw_rect(scale, 2 * scale, width - 2 * scale, 2 * scale, fill=c_rod)
    canvas.put_pixel(scale, 2 * scale, c_gold)
    canvas.put_pixel(width - 2 * scale, 2 * scale, c_gold)

    # Woven banner cloth
    canvas.draw_rect(3 * scale, 4 * scale, width - 6 * scale, (height - 10) * scale, fill=c_fabric)
    canvas.draw_line(3 * scale, 4 * scale, 3 * scale, (height - 7) * scale, c_fabric_light)

    # Center Emblem (Golden Sun or Arcane Eye)
    canvas.draw_circle(cx, 12 * scale, 3 * scale, fill=c_gold)
    canvas.put_pixel(cx, 12 * scale, hex_to_rgba("#ffffff"))
    # Sun rays
    canvas.put_pixel(cx, 8 * scale, c_gold)
    canvas.put_pixel(cx, 16 * scale, c_gold)
    canvas.put_pixel(cx - 4 * scale, 12 * scale, c_gold)
    canvas.put_pixel(cx + 4 * scale, 12 * scale, c_gold)

    # Swallowtail fringe bottom
    canvas.draw.polygon(
        [(3 * scale, (height - 6) * scale), (cx, (height - 9) * scale), ((width - 4) * scale, (height - 6) * scale)],
        fill=(0, 0, 0, 0)
    )

    canvas.add_outline(c_outline)
    return canvas.image
