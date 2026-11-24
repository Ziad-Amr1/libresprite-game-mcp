"""
Retro Pixel Art UI and HUD Generator.
Generates production-grade 16-bit / 32-bit retro RPG and Action game UI assets:
- Health & Mana Status HUD with profile gem, gradient bars, and tick markers
- Item Inventory Grid with Normal, Hover, Selected slot states and Rarity borders (Common, Rare, Epic, Legendary)
- RPG Dialogue Box with speaker nameplate and 4-frame animated blinking cursor
- Action Hotbar (numbered slots 1-5, skill icons, cooldown sweep)
- Retro Menu Buttons (Normal, Hover, Pressed states)
- Minimap Radar Compass
- Full In-Game HUD Mockup diorama (320x180 playable game screenshot)
- Multi-layer .aseprite project exports and Godot 4 9-slice PatchRect metadata
"""

from __future__ import annotations

import math
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple, Union
from PIL import Image, ImageDraw

from libresprite_game_mcp.core.aseprite_file import AsepriteProject
from libresprite_game_mcp.core.palettes import RGBA, hex_to_rgba
from libresprite_game_mcp.core.pixel_art_ops import PixelCanvas
from libresprite_game_mcp.generators.background_generator import generate_parallax_background
from libresprite_game_mcp.generators.title_generator import FONT_3X5, FONT_5X7


# ==============================================================================
# 1. RETRO BITMAP TEXT RENDERING
# ==============================================================================

def draw_bitmap_text(
    canvas_or_img: Union[PixelCanvas, Image.Image],
    text: str,
    x: int,
    y: int,
    color: RGBA,
    font_type: str = "3x5",
    scale: int = 1,
    shadow_color: Optional[RGBA] = None,
) -> int:
    """
    Renders bitmap text using pixel glyphs onto a PixelCanvas or PIL Image.
    Supports '3x5' and '5x7' pixel fonts with optional 1px drop shadow.
    Returns the total width drawn in pixels.
    """
    font = FONT_3X5 if font_type == "3x5" else FONT_5X7
    char_w = 3 if font_type == "3x5" else 5
    char_h = 5 if font_type == "3x5" else 7
    char_spacing = 1 * scale

    # Helper to set pixel on canvas or Image
    if isinstance(canvas_or_img, PixelCanvas):
        def set_px(px: int, py: int, col: RGBA) -> None:
            canvas_or_img.put_pixel(px, py, col)
    else:
        d = ImageDraw.Draw(canvas_or_img)
        def set_px(px: int, py: int, col: RGBA) -> None:
            d.point((px, py), fill=col)

    def _draw_string(ox: int, oy: int, col: RGBA) -> int:
        cur_x = ox
        for ch in text.upper():
            if ch == ' ':
                cur_x += (char_w + 1) * scale
                continue
            glyph = font.get(ch, font.get('?', []))
            for row_idx, row in enumerate(glyph):
                for col_idx, bit in enumerate(row):
                    if bit == '1':
                        for sy in range(scale):
                            for sx in range(scale):
                                set_px(cur_x + col_idx * scale + sx, oy + row_idx * scale + sy, col)
            cur_x += (char_w * scale) + char_spacing
        return cur_x - ox

    total_w = 0
    if shadow_color:
        _draw_string(x + 1, y + 1, shadow_color)
    total_w = _draw_string(x, y, color)
    return total_w


# ==============================================================================
# 2. HEALTH & MANA STATUS HUD
# ==============================================================================

def generate_health_mana_hud(
    width: int = 124,
    height: int = 28,
    hp_pct: float = 0.85,
    mp_pct: float = 0.65,
    level: int = 7,
    theme: str = "royal_gold",
) -> Image.Image:
    """
    Generates a classic retro 16-bit status HUD widget:
    - Left: Ornate octagonal portrait gem frame with player silhouette & level badge
    - Right: Dual beveled bars for HP (crimson/amber) and MP (sapphire/cyan)
    - 1px top specular highlights and recessed shadow track
    """
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    # Palette
    c_gold_hi = hex_to_rgba("#fef08a")      # yellow 200
    c_gold_mid = hex_to_rgba("#eab308")     # yellow 500
    c_gold_dark = hex_to_rgba("#854d0e")    # yellow 800
    c_frame_bg = hex_to_rgba("#0f172a")     # slate 900
    c_track_bg = hex_to_rgba("#020617")     # slate 950

    # HP gradient: crimson to amber-orange
    c_hp_hi = hex_to_rgba("#fca5a5")       # red 300
    c_hp_mid = hex_to_rgba("#dc2626")      # red 600
    c_hp_dark = hex_to_rgba("#991b1b")     # red 800

    # MP gradient: cyan highlight to royal sapphire
    c_mp_hi = hex_to_rgba("#7dd3fc")       # sky 300
    c_mp_mid = hex_to_rgba("#0284c7")      # sky 600
    c_mp_dark = hex_to_rgba("#1e3a8a")     # blue 900

    c_text_shadow = hex_to_rgba("#000000")

    # 1. Left Portrait Frame (24x24 octagonal bevel)
    px0, py0, pw, ph = 2, 2, 24, 24
    # Octagonal backing
    d.polygon([
        (px0 + 3, py0), (px0 + pw - 4, py0),
        (px0 + pw - 1, py0 + 3), (px0 + pw - 1, py0 + ph - 4),
        (px0 + pw - 4, py0 + ph - 1), (px0 + 3, py0 + ph - 1),
        (px0, py0 + ph - 4), (px0, py0 + 3)
    ], fill=c_frame_bg)

    # Gold rim bevel
    d.polygon([
        (px0 + 3, py0), (px0 + pw - 4, py0),
        (px0 + pw - 1, py0 + 3), (px0 + pw - 1, py0 + ph - 4),
        (px0 + pw - 4, py0 + ph - 1), (px0 + 3, py0 + ph - 1),
        (px0, py0 + ph - 4), (px0, py0 + 3)
    ], outline=c_gold_mid)

    # Highlight top/left, shadow bottom/right
    d.line([(px0 + 3, py0), (px0 + pw - 4, py0)], fill=c_gold_hi)
    d.line([(px0, py0 + 3), (px0 + 3, py0)], fill=c_gold_hi)
    d.line([(px0, py0 + 3), (px0, py0 + ph - 4)], fill=c_gold_hi)
    d.line([(px0 + pw - 1, py0 + 3), (px0 + pw - 1, py0 + ph - 4)], fill=c_gold_dark)
    d.line([(px0 + pw - 4, py0 + ph - 1), (px0 + pw - 1, py0 + ph - 4)], fill=c_gold_dark)
    d.line([(px0 + 3, py0 + ph - 1), (px0 + pw - 4, py0 + ph - 1)], fill=c_gold_dark)

    # Inner Portrait Gem / Hero Bust Silhouette
    gem_cx, gem_cy = px0 + pw // 2, py0 + ph // 2
    # Ruby crystal gem facet inside portrait
    d.polygon([
        (gem_cx, gem_cy - 7),
        (gem_cx + 7, gem_cy - 1),
        (gem_cx + 4, gem_cy + 7),
        (gem_cx - 4, gem_cy + 7),
        (gem_cx - 7, gem_cy - 1)
    ], fill=hex_to_rgba("#7f1d1d"))
    d.polygon([
        (gem_cx, gem_cy - 7),
        (gem_cx + 5, gem_cy - 1),
        (gem_cx, gem_cy + 2),
        (gem_cx - 5, gem_cy - 1)
    ], fill=hex_to_rgba("#ef4444"))
    d.point((gem_cx, gem_cy - 4), fill=hex_to_rgba("#ffffff"))
    d.point((gem_cx - 1, gem_cy - 4), fill=hex_to_rgba("#ffffff"))

    # Level badge tag overlapping bottom of portrait
    d.rectangle([px0 + 2, py0 + ph - 6, px0 + 13, py0 + ph - 1], fill=c_gold_dark)
    d.rectangle([px0 + 3, py0 + ph - 5, px0 + 12, py0 + ph - 2], fill=c_gold_mid)
    draw_bitmap_text(img, f"{level}", px0 + 6, py0 + ph - 5, hex_to_rgba("#ffffff"), font_type="3x5")

    # 2. Right Status Bars Backing
    bx0 = px0 + pw + 3
    bw = width - bx0 - 3

    # Backing plate with faux-3D border
    d.rectangle([bx0, 3, bx0 + bw, 25], fill=c_frame_bg, outline=c_gold_dark)
    d.line([(bx0, 3), (bx0 + bw, 3)], fill=c_gold_mid)
    d.line([(bx0, 3), (bx0, 25)], fill=c_gold_mid)

    # --- Health Bar (Top) ---
    bar_x = bx0 + 16
    bar_w = bw - 19
    bar1_y = 5
    bar_h = 7

    # "HP" label
    draw_bitmap_text(img, "HP", bx0 + 3, bar1_y + 1, c_hp_hi, font_type="3x5", shadow_color=c_text_shadow)

    # HP Empty Track
    d.rectangle([bar_x, bar1_y, bar_x + bar_w, bar1_y + bar_h], fill=c_track_bg, outline=c_hp_dark)

    # HP Filled portion
    fill_w = max(0, int(bar_w * max(0.0, min(1.0, hp_pct))))
    if fill_w > 0:
        # Gradient body
        for y_off in range(1, bar_h):
            col = c_hp_mid if y_off < bar_h - 2 else c_hp_dark
            d.line([(bar_x + 1, bar1_y + y_off), (bar_x + fill_w, bar1_y + y_off)], fill=col)
        # Top specular highlight
        d.line([(bar_x + 1, bar1_y + 1), (bar_x + fill_w, bar1_y + 1)], fill=c_hp_hi)
        # Notches every 10px
        for notch_x in range(bar_x + 10, bar_x + fill_w, 10):
            d.line([(notch_x, bar1_y + 1), (notch_x, bar1_y + bar_h - 1)], fill=c_hp_dark)

    # --- Mana Bar (Bottom) ---
    bar2_y = 15
    # "MP" label
    draw_bitmap_text(img, "MP", bx0 + 3, bar2_y + 1, c_mp_hi, font_type="3x5", shadow_color=c_text_shadow)

    # MP Empty Track
    d.rectangle([bar_x, bar2_y, bar_x + bar_w, bar2_y + bar_h], fill=c_track_bg, outline=c_mp_dark)

    # MP Filled portion
    fill_w_mp = max(0, int(bar_w * max(0.0, min(1.0, mp_pct))))
    if fill_w_mp > 0:
        for y_off in range(1, bar_h):
            col = c_mp_mid if y_off < bar_h - 2 else c_mp_dark
            d.line([(bar_x + 1, bar2_y + y_off), (bar_x + fill_w_mp, bar2_y + y_off)], fill=col)
        d.line([(bar_x + 1, bar2_y + 1), (bar_x + fill_w_mp, bar2_y + 1)], fill=c_mp_hi)
        for notch_x in range(bar_x + 10, bar_x + fill_w_mp, 10):
            d.line([(notch_x, bar2_y + 1), (notch_x, bar2_y + bar_h - 1)], fill=c_mp_dark)

    return img


# ==============================================================================
# 3. ITEM ICONS & SLOTS ENGINE
# ==============================================================================

def draw_item_icon(canvas: Union[PixelCanvas, Image.Image], icon_name: str, x: int, y: int) -> None:
    """Renders a 12x12 or 14x14 pixel art item icon centered at (x, y)."""
    if isinstance(canvas, PixelCanvas):
        d = None
        def pt(ox: int, oy: int, col: RGBA) -> None:
            canvas.put_pixel(x + ox, y + oy, col)
        def rect(ox0: int, oy0: int, ox1: int, oy1: int, col: RGBA) -> None:
            canvas.draw_rect(x + ox0, y + oy0, ox1 - ox0 + 1, oy1 - oy0 + 1, col, filled=True)
    else:
        d = ImageDraw.Draw(canvas)
        def pt(ox: int, oy: int, col: RGBA) -> None:
            d.point((x + ox, y + oy), fill=col)
        def rect(ox0: int, oy0: int, ox1: int, oy1: int, col: RGBA) -> None:
            d.rectangle([x + ox0, y + oy0, x + ox1, y + oy1], fill=col)

    name = icon_name.lower()
    if name == "sword":
        # Blade angled diagonally
        c_blade = hex_to_rgba("#e2e8f0")
        c_blade_hi = hex_to_rgba("#ffffff")
        c_guard = hex_to_rgba("#f59e0b")
        c_hilt = hex_to_rgba("#78350f")
        for i in range(7):
            pt(4 + i, 8 - i, c_blade)
            pt(3 + i, 8 - i, c_blade_hi)
        # Tip
        pt(11, 1, c_blade_hi)
        # Crossguard
        pt(2, 8, c_guard); pt(3, 9, c_guard); pt(4, 10, c_guard)
        # Hilt & pommel
        pt(1, 10, c_hilt); pt(0, 11, c_guard)

    elif name == "potion":
        # Glass flask with red healing elixir
        c_glass = hex_to_rgba("#94a3b8")
        c_liquid = hex_to_rgba("#ef4444")
        c_liquid_hi = hex_to_rgba("#fca5a5")
        c_cork = hex_to_rgba("#b45309")
        rect(5, 1, 6, 2, c_cork)        # cork
        rect(4, 3, 7, 4, c_glass)       # neck
        rect(3, 5, 8, 10, c_liquid)     # body liquid
        rect(2, 6, 9, 9, c_liquid)
        pt(4, 6, c_liquid_hi); pt(5, 6, hex_to_rgba("#ffffff"))  # bubble glint
        rect(2, 10, 9, 10, c_glass)     # bottom rim

    elif name == "mana_potion":
        c_glass = hex_to_rgba("#94a3b8")
        c_liquid = hex_to_rgba("#0ea5e9")
        c_liquid_hi = hex_to_rgba("#7dd3fc")
        c_cork = hex_to_rgba("#b45309")
        rect(5, 1, 6, 2, c_cork)
        rect(4, 3, 7, 4, c_glass)
        rect(3, 5, 8, 10, c_liquid)
        rect(2, 6, 9, 9, c_liquid)
        pt(4, 6, c_liquid_hi); pt(5, 6, hex_to_rgba("#ffffff"))
        rect(2, 10, 9, 10, c_glass)

    elif name == "shield":
        c_metal = hex_to_rgba("#475569")
        c_rim = hex_to_rgba("#f59e0b")
        c_cross = hex_to_rgba("#ffffff")
        rect(2, 2, 9, 7, c_metal)
        rect(3, 8, 8, 9, c_metal)
        rect(4, 10, 7, 10, c_metal)
        pt(5, 11, c_metal); pt(6, 11, c_metal)
        # Gold rim
        rect(2, 2, 9, 2, c_rim)
        # Cross emblem
        rect(5, 4, 6, 8, c_cross)
        rect(3, 5, 8, 6, c_cross)

    elif name == "boots":
        c_leather = hex_to_rgba("#78350f")
        c_buckle = hex_to_rgba("#fbbf24")
        c_wing = hex_to_rgba("#e2e8f0")
        rect(4, 2, 8, 6, c_leather)
        rect(2, 7, 10, 10, c_leather)
        rect(1, 10, 10, 11, hex_to_rgba("#451a03"))  # sole
        pt(5, 4, c_buckle); pt(5, 7, c_buckle)
        # Wing feather
        pt(9, 2, c_wing); pt(10, 3, c_wing); pt(11, 4, c_wing)

    elif name == "gem":
        c_core = hex_to_rgba("#a855f7")
        c_hi = hex_to_rgba("#f0abfc")
        c_dark = hex_to_rgba("#581c87")
        rect(4, 2, 7, 3, c_hi)
        rect(2, 4, 9, 6, c_core)
        rect(3, 7, 8, 8, c_core)
        rect(4, 9, 7, 9, c_dark)
        pt(5, 10, c_dark); pt(6, 10, c_dark)
        pt(4, 3, hex_to_rgba("#ffffff"))

    elif name == "coin":
        c_coin = hex_to_rgba("#eab308")
        c_rim = hex_to_rgba("#ca8a04")
        c_hi = hex_to_rgba("#fef08a")
        rect(3, 2, 8, 9, c_coin)
        rect(2, 3, 9, 8, c_coin)
        rect(3, 2, 8, 2, c_hi)
        pt(5, 4, c_rim); pt(6, 4, c_rim)
        pt(5, 5, c_rim); pt(6, 6, c_rim); pt(5, 7, c_rim); pt(6, 7, c_rim)

    elif name == "fireball":
        c_fire = hex_to_rgba("#ef4444")
        c_mid = hex_to_rgba("#f97316")
        c_core = hex_to_rgba("#fef08a")
        rect(3, 3, 8, 8, c_mid)
        rect(4, 4, 7, 7, c_core)
        pt(5, 1, c_fire); pt(8, 2, c_fire); pt(2, 7, c_fire); pt(9, 6, c_fire)
        pt(5, 5, hex_to_rgba("#ffffff"))

    else:
        # Generic mystery scroll
        c_pap = hex_to_rgba("#fef3c7")
        c_rib = hex_to_rgba("#dc2626")
        rect(3, 3, 8, 8, c_pap)
        rect(3, 5, 8, 6, c_rib)
        pt(4, 4, hex_to_rgba("#92400e")); pt(7, 7, hex_to_rgba("#92400e"))


def generate_ui_slot(
    size: int = 20,
    state: str = "normal",
    rarity: str = "common",
    icon: Optional[str] = None,
    count: Optional[int] = None,
) -> Image.Image:
    """
    Generates a single retro inventory / hotbar slot:
    - Recessed 3D bevel (dark shadow top/left, light highlight bottom/right)
    - States: 'normal', 'hover', 'selected', 'disabled'
    - Rarity borders: 'common' (slate), 'rare' (azure), 'epic' (purple), 'legendary' (amber/gold)
    - Optional item icon centered
    - Optional item stack count in bottom-right corner
    """
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    # Rarity rim colors
    rarity_map = {
        "common": hex_to_rgba("#64748b"),      # slate 500
        "rare": hex_to_rgba("#0ea5e9"),        # sky 500
        "epic": hex_to_rgba("#a855f7"),        # purple 500
        "legendary": hex_to_rgba("#f59e0b"),   # amber 500
    }
    c_rim = rarity_map.get(rarity.lower(), rarity_map["common"])

    # State colors
    c_bg = hex_to_rgba("#0f172a")              # slate 900
    c_inner_shadow = hex_to_rgba("#020617")    # slate 950
    c_bevel_hi = hex_to_rgba("#334155")        # slate 700

    if state == "hover":
        c_bg = hex_to_rgba("#1e293b")
        c_rim = hex_to_rgba("#38bdf8") if rarity == "common" else c_rim
    elif state == "selected":
        c_bg = hex_to_rgba("#1e1b4b")
        c_rim = hex_to_rgba("#fbbf24")

    # Outer border / frame
    d.rectangle([0, 0, size - 1, size - 1], fill=c_bg, outline=c_rim)

    # Recessed inner bevel (dark top/left, subtle light bottom/right)
    d.line([(1, 1), (size - 2, 1)], fill=c_inner_shadow)
    d.line([(1, 1), (1, size - 2)], fill=c_inner_shadow)
    d.line([(1, size - 2), (size - 2, size - 2)], fill=c_bevel_hi)
    d.line([(size - 2, 1), (size - 2, size - 2)], fill=c_bevel_hi)

    # Selected state corner brackets
    if state == "selected":
        c_gold_glow = hex_to_rgba("#fef08a")
        # 4 corners
        d.line([(0, 0), (2, 0)], fill=c_gold_glow); d.line([(0, 0), (0, 2)], fill=c_gold_glow)
        d.line([(size - 3, 0), (size - 1, 0)], fill=c_gold_glow); d.line([(size - 1, 0), (size - 1, 2)], fill=c_gold_glow)
        d.line([(0, size - 3), (0, size - 1)], fill=c_gold_glow); d.line([(0, size - 1), (2, size - 1)], fill=c_gold_glow)
        d.line([(size - 3, size - 1), (size - 1, size - 1)], fill=c_gold_glow); d.line([(size - 1, size - 3), (size - 1, size - 1)], fill=c_gold_glow)

    # Item icon
    if icon:
        icon_ox = (size - 12) // 2
        icon_oy = (size - 12) // 2
        draw_item_icon(img, icon, icon_ox, icon_oy)

    # Stack count
    if count is not None and count > 1:
        txt = str(count)
        tw = len(txt) * 4
        tx = size - tw - 2
        ty = size - 7
        draw_bitmap_text(img, txt, tx, ty, hex_to_rgba("#ffffff"), font_type="3x5", shadow_color=hex_to_rgba("#000000"))

    return img


def generate_inventory_grid(
    cols: int = 4,
    rows: int = 4,
    slot_size: int = 20,
    title: str = "INVENTORY",
    gold_amount: int = 4250,
) -> Image.Image:
    """
    Generates a full retro RPG inventory window modal dialog:
    - 9-slice styled metallic wood frame with rivets
    - Header bar with title and [X] close button
    - 4x4 or custom grid of slots populated with sample equipment and rarities
    - Footer bar with gold counter and coin icon
    """
    margin_x = 8
    margin_y = 18
    grid_gap = 2
    footer_h = 14

    win_w = margin_x * 2 + cols * slot_size + (cols - 1) * grid_gap
    win_h = margin_y + rows * slot_size + (rows - 1) * grid_gap + footer_h + 8

    img = Image.new("RGBA", (win_w, win_h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    # Colors
    c_frame_bg = hex_to_rgba("#0f172a")     # slate 900
    c_frame_rim = hex_to_rgba("#475569")    # slate 600
    c_frame_hi = hex_to_rgba("#94a3b8")     # slate 400
    c_gold_rim = hex_to_rgba("#d97706")     # amber 600
    c_header_bg = hex_to_rgba("#1e293b")    # slate 800

    # Window body with double border
    d.rectangle([0, 0, win_w - 1, win_h - 1], fill=c_frame_bg, outline=c_frame_rim)
    d.rectangle([1, 1, win_w - 2, win_h - 2], outline=c_gold_rim)
    # Corner rivets
    for cx in [2, win_w - 4]:
        for cy in [2, win_h - 4]:
            d.rectangle([cx, cy, cx + 1, cy + 1], fill=c_frame_hi)

    # Header Bar
    d.rectangle([2, 2, win_w - 3, 14], fill=c_header_bg)
    d.line([(2, 14), (win_w - 3, 14)], fill=c_gold_rim)
    draw_bitmap_text(img, title, 6, 5, hex_to_rgba("#fef08a"), font_type="3x5", shadow_color=hex_to_rgba("#000000"))

    # [X] Close button on top-right
    close_x = win_w - 11
    close_y = 4
    d.rectangle([close_x, close_y, close_x + 7, close_y + 7], fill=hex_to_rgba("#dc2626"), outline=hex_to_rgba("#f87171"))
    d.point((close_x + 2, close_y + 2), fill=hex_to_rgba("#ffffff"))
    d.point((close_x + 5, close_y + 2), fill=hex_to_rgba("#ffffff"))
    d.point((close_x + 3, close_y + 3), fill=hex_to_rgba("#ffffff"))
    d.point((close_x + 4, close_y + 3), fill=hex_to_rgba("#ffffff"))
    d.point((close_x + 2, close_y + 5), fill=hex_to_rgba("#ffffff"))
    d.point((close_x + 5, close_y + 5), fill=hex_to_rgba("#ffffff"))

    # Sample inventory contents: (icon, rarity, count, state)
    sample_items = [
        ("sword", "legendary", 1, "hover"),
        ("shield", "rare", 1, "normal"),
        ("potion", "common", 12, "normal"),
        ("mana_potion", "rare", 8, "normal"),
        ("boots", "epic", 1, "normal"),
        ("gem", "epic", 3, "selected"),
        ("fireball", "rare", 1, "normal"),
        (None, "common", None, "normal"),
        (None, "common", None, "normal"),
        (None, "common", None, "normal"),
        (None, "common", None, "normal"),
        (None, "common", None, "normal"),
        (None, "common", None, "normal"),
        (None, "common", None, "normal"),
        (None, "common", None, "normal"),
        (None, "common", None, "normal"),
    ]

    # Render Grid
    item_idx = 0
    for r in range(rows):
        for c in range(cols):
            sx = margin_x + c * (slot_size + grid_gap)
            sy = margin_y + r * (slot_size + grid_gap)
            if item_idx < len(sample_items):
                icon_name, rar, cnt, st = sample_items[item_idx]
            else:
                icon_name, rar, cnt, st = None, "common", None, "normal"
            slot_img = generate_ui_slot(size=slot_size, state=st, rarity=rar, icon=icon_name, count=cnt)
            img.alpha_composite(slot_img, (sx, sy))
            item_idx += 1

    # Footer: Gold Counter
    fy = win_h - footer_h - 2
    d.line([(2, fy), (win_w - 3, fy)], fill=c_frame_rim)
    # Coin icon
    draw_item_icon(img, "coin", 6, fy + 2)
    # Amount text
    draw_bitmap_text(img, f"{gold_amount:,} G", 20, fy + 5, hex_to_rgba("#fbbf24"), font_type="3x5", shadow_color=hex_to_rgba("#000000"))

    return img


# ==============================================================================
# 4. RPG DIALOGUE BOX WITH ANIMATED CURSOR
# ==============================================================================

def build_animated_dialogue_box(
    width: int = 280,
    height: int = 48,
    speaker: str = "ELDER ARIN",
    text_line1: str = "BEWARE TRAVELER... DEEP IN THE MISTY PINES",
    text_line2: str = "LIES THE RUNIC SEAL OF THE ANCIENT WARDEN.",
) -> Tuple[AsepriteProject, List[Image.Image]]:
    """
    Builds a 9-slice compatible RPG dialogue box with:
    - Speaker plaque nameplate attached to top-left
    - Semi-transparent dark slate backdrop
    - 4-frame animated blinking / bouncing prompt arrow (v) indicating "press to continue"
    Returns (AsepriteProject, List[PIL.Image]) for easy GIF export or static display.
    """
    frames: List[Image.Image] = []
    c_box_bg = (15, 23, 42, 235)           # slate 900 semi-opaque
    c_box_rim = hex_to_rgba("#d97706")      # amber 600
    c_box_hi = hex_to_rgba("#fde047")       # yellow 300
    c_box_shadow = hex_to_rgba("#451a03")   # amber 950
    c_text_col = hex_to_rgba("#f8fafc")     # slate 50
    c_speaker_bg = hex_to_rgba("#78350f")   # amber 900
    c_arrow_col = hex_to_rgba("#fbbf24")

    # 4 animation frames for blinking/bouncing arrow
    arrow_offsets = [0, 1, 2, 1]

    for frame_idx, arrow_y_off in enumerate(arrow_offsets):
        frame = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        d = ImageDraw.Draw(frame)

        # Main Box Body
        d.rectangle([2, 8, width - 3, height - 3], fill=c_box_bg, outline=c_box_rim)
        # 1px top highlight and bottom shadow
        d.line([(3, 9), (width - 4, 9)], fill=c_box_hi)
        d.line([(3, height - 4), (width - 4, height - 4)], fill=c_box_shadow)

        # Ornate corner brackets
        corner_coords = [
            (2, 8), (width - 6, 8),
            (2, height - 7), (width - 6, height - 7)
        ]
        for cx, cy in corner_coords:
            d.rectangle([cx, cy, cx + 3, cy + 3], fill=c_box_hi)

        # Speaker Nameplate plaque (top-left)
        pw = len(speaker) * 4 + 12
        d.rectangle([6, 2, 6 + pw, 11], fill=c_speaker_bg, outline=c_box_rim)
        d.line([(7, 3), (5 + pw, 3)], fill=c_box_hi)
        draw_bitmap_text(frame, speaker, 10, 5, hex_to_rgba("#fef08a"), font_type="3x5", shadow_color=hex_to_rgba("#000000"))

        # Dialogue Text lines (5x7 retro text)
        draw_bitmap_text(frame, text_line1, 10, 17, c_text_col, font_type="3x5", shadow_color=hex_to_rgba("#000000"))
        draw_bitmap_text(frame, text_line2, 10, 27, c_text_col, font_type="3x5", shadow_color=hex_to_rgba("#000000"))

        # Prompt arrow: downward triangle v at bottom-right
        ax = width - 16
        ay = height - 12 + arrow_y_off
        # Arrow triangle
        d.polygon([(ax, ay), (ax + 6, ay), (ax + 3, ay + 4)], fill=c_arrow_col)
        d.line([(ax + 1, ay), (ax + 5, ay)], fill=hex_to_rgba("#ffffff"))

        frames.append(frame)

    # Multi-frame Aseprite Project
    project = AsepriteProject(width=width, height=height)
    project.add_layer("Dialogue_Box")
    for f in frames:
        project.add_animation_frame(duration_ms=160, layer_images={"Dialogue_Box": f})

    return project, frames


# ==============================================================================
# 5. ACTION HOTBAR ENGINE
# ==============================================================================

def generate_action_hotbar(
    num_slots: int = 5,
    slot_size: int = 22,
    active_slot: int = 1,
    cooldown_slot: int = 3,
    cooldown_pct: float = 0.5,
) -> Image.Image:
    """
    Generates a retro action / skill hotbar:
    - Numbered slots '1' through '5'
    - Active / selected slot highlighted with gold brackets
    - Skill icons (Sword, Shield, Fireball, Boots, Potion)
    - Cooldown radial/vertical sweep overlay with countdown number
    """
    gap = 2
    pad_x = 4
    pad_y = 3
    total_w = pad_x * 2 + num_slots * slot_size + (num_slots - 1) * gap
    total_h = pad_y * 2 + slot_size

    img = Image.new("RGBA", (total_w, total_h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    # Backing bracket plate
    c_bar_bg = hex_to_rgba("#020617")
    c_bar_rim = hex_to_rgba("#334155")
    d.rectangle([0, 0, total_w - 1, total_h - 1], fill=c_bar_bg, outline=c_bar_rim)

    icons = ["sword", "shield", "fireball", "boots", "potion"]
    rarities = ["legendary", "rare", "epic", "rare", "common"]

    for i in range(num_slots):
        sx = pad_x + i * (slot_size + gap)
        sy = pad_y
        slot_num = i + 1
        st = "selected" if slot_num == active_slot else "normal"
        icon_name = icons[i] if i < len(icons) else None
        rar = rarities[i] if i < len(rarities) else "common"

        slot_img = generate_ui_slot(size=slot_size, state=st, rarity=rar, icon=icon_name)

        # Cooldown sweep overlay on designated cooldown slot
        if slot_num == cooldown_slot and cooldown_pct > 0.0:
            cd_h = int((slot_size - 2) * max(0.0, min(1.0, cooldown_pct)))
            cd_overlay = Image.new("RGBA", (slot_size, slot_size), (0, 0, 0, 0))
            d_cd = ImageDraw.Draw(cd_overlay)
            d_cd.rectangle([1, slot_size - 1 - cd_h, slot_size - 2, slot_size - 2], fill=(0, 0, 0, 160))
            # Cooldown seconds text
            cd_sec = f"{cooldown_pct * 5.0:.1f}s"
            draw_bitmap_text(cd_overlay, cd_sec, 3, (slot_size - 6) // 2, hex_to_rgba("#fef08a"), font_type="3x5", shadow_color=hex_to_rgba("#000000"))
            slot_img.alpha_composite(cd_overlay)

        # Slot Keybind Number (1, 2, 3, 4, 5) in top-left
        draw_bitmap_text(slot_img, str(slot_num), 2, 2, hex_to_rgba("#94a3b8"), font_type="3x5", shadow_color=hex_to_rgba("#000000"))

        img.alpha_composite(slot_img, (sx, sy))

    return img


# ==============================================================================
# 6. RETRO MENU BUTTONS
# ==============================================================================

def generate_ui_button(
    text: str = "START GAME",
    width: int = 84,
    height: int = 22,
    state: str = "normal",
    theme: str = "gold",
) -> Image.Image:
    """
    Generates a pixel art UI button:
    - Normal: Raised 3D bevel (bright top/left, dark bottom/right)
    - Hover: Luminous glowing border, brighter fill
    - Pressed: Inset bevel (dark top/left, bright bottom/right), text shifted (+1, +1)
    """
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    if theme == "gold":
        c_bg = hex_to_rgba("#78350f")          # amber 900
        c_bevel_hi = hex_to_rgba("#fde047")    # yellow 300
        c_bevel_mid = hex_to_rgba("#d97706")   # amber 600
        c_bevel_dark = hex_to_rgba("#451a03")  # amber 950
        c_txt = hex_to_rgba("#fef08a")
    else:  # dark steel
        c_bg = hex_to_rgba("#1e293b")
        c_bevel_hi = hex_to_rgba("#94a3b8")
        c_bevel_mid = hex_to_rgba("#475569")
        c_bevel_dark = hex_to_rgba("#0f172a")
        c_txt = hex_to_rgba("#ffffff")

    if state == "hover":
        c_bg = hex_to_rgba("#92400e") if theme == "gold" else hex_to_rgba("#334155")
        c_bevel_hi = hex_to_rgba("#ffffff")
    elif state == "pressed":
        c_bg = hex_to_rgba("#451a03") if theme == "gold" else hex_to_rgba("#0f172a")

    # Body
    d.rectangle([0, 0, width - 1, height - 1], fill=c_bg, outline=c_bevel_mid)

    # 3D Bevel
    if state == "pressed":
        # Inverted bevel
        d.line([(1, 1), (width - 2, 1)], fill=c_bevel_dark)
        d.line([(1, 1), (1, height - 2)], fill=c_bevel_dark)
        d.line([(1, height - 2), (width - 2, height - 2)], fill=c_bevel_hi)
        d.line([(width - 2, 1), (width - 2, height - 2)], fill=c_bevel_hi)
        text_shift_x = 1
        text_shift_y = 1
    else:
        # Raised bevel
        d.line([(1, 1), (width - 2, 1)], fill=c_bevel_hi)
        d.line([(1, 1), (1, height - 2)], fill=c_bevel_hi)
        d.line([(1, height - 2), (width - 2, height - 2)], fill=c_bevel_dark)
        d.line([(width - 2, 1), (width - 2, height - 2)], fill=c_bevel_dark)
        text_shift_x = 0
        text_shift_y = 0

    # Centered Text
    font_type = "5x7" if width >= 60 and len(text) <= 10 else "3x5"
    char_w = 5 if font_type == "5x7" else 3
    char_h = 7 if font_type == "5x7" else 5
    tw = len(text) * (char_w + 1)
    tx = (width - tw) // 2 + text_shift_x
    ty = (height - char_h) // 2 + text_shift_y
    draw_bitmap_text(img, text, tx, ty, c_txt, font_type=font_type, shadow_color=hex_to_rgba("#000000"))

    return img


# ==============================================================================
# 7. MINIMAP COMPASS RADAR
# ==============================================================================

def generate_minimap_compass(size: int = 40) -> Image.Image:
    """
    Generates a circular retro minimap radar:
    - Gold/brass ring rim
    - Semi-transparent dark green/slate radar scope
    - Cardinal indicator 'N' at top
    - Green player blip, gold objective marker, red enemy blip
    """
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    r = size // 2
    cx, cy = r, r

    # Scope backdrop
    d.ellipse([2, 2, size - 3, size - 3], fill=(15, 23, 42, 220), outline=hex_to_rgba("#d97706"))
    d.ellipse([3, 3, size - 4, size - 4], outline=hex_to_rgba("#b45309"))

    # Concentric distance rings
    d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], outline=hex_to_rgba("#334155"))

    # Crosshairs
    d.line([(cx, 4), (cx, size - 5)], fill=hex_to_rgba("#1e293b"))
    d.line([(4, cy), (size - 5, cy)], fill=hex_to_rgba("#1e293b"))

    # Cardinal 'N'
    draw_bitmap_text(img, "N", cx - 1, 4, hex_to_rgba("#fef08a"), font_type="3x5")

    # Blips
    # 1. Player (Center, Green)
    d.point((cx, cy), fill=hex_to_rgba("#22c55e"))
    d.point((cx - 1, cy), fill=hex_to_rgba("#86efac"))
    d.point((cx + 1, cy), fill=hex_to_rgba("#16a34a"))

    # 2. Gold Objective Quest Marker (Top-Right)
    d.polygon([(cx + 8, cy - 7), (cx + 11, cy - 7), (cx + 9, cy - 4)], fill=hex_to_rgba("#eab308"))

    # 3. Red Enemy Blips
    d.point((cx - 9, cy + 5), fill=hex_to_rgba("#ef4444"))
    d.point((cx - 6, cy + 7), fill=hex_to_rgba("#dc2626"))

    return img


# ==============================================================================
# 8. FULL IN-GAME HUD MOCKUP DIORAMA (320x180)
# ==============================================================================

def build_full_game_hud_mockup(
    bg_biome: str = "deep_forest",
    width: int = 320,
    height: int = 180,
) -> Dict[str, Any]:
    """
    Composites a publication-ready 320x180 in-game HUD diorama:
    - Layer 1: Seamless organic forest background composite
    - Layer 2: Player Health & Mana HUD (top-left)
    - Layer 3: Minimap radar compass + Gold counter (top-right)
    - Layer 4: Action hotbar with 5 slots & cooldown sweep (bottom-center)
    - Layer 5: RPG Dialogue box popup (bottom overlay)
    Returns:
    - 'composite': Full 320x180 screenshot
    - 'hud_bar': Status HUD component
    - 'hotbar': Hotbar component
    - 'minimap': Minimap component
    - 'dialogue': Dialogue box component
    - 'project': Multi-layer AsepriteProject
    """
    # 1. Background
    bg_data = generate_parallax_background(biome=bg_biome, width=width, height=height)
    bg_composite = bg_data["composite"].copy()

    # 2. Components
    hud_bar = generate_health_mana_hud(width=124, height=28, hp_pct=0.82, mp_pct=0.60, level=7)
    hotbar = generate_action_hotbar(num_slots=5, slot_size=20, active_slot=1, cooldown_slot=3, cooldown_pct=0.45)
    minimap = generate_minimap_compass(size=36)

    # Gold pill widget under minimap
    gold_pill = Image.new("RGBA", (48, 11), (0, 0, 0, 0))
    d_gp = ImageDraw.Draw(gold_pill)
    d_gp.rectangle([0, 0, 47, 10], fill=hex_to_rgba("#0f172a"), outline=hex_to_rgba("#d97706"))
    draw_item_icon(gold_pill, "coin", 2, 0)
    draw_bitmap_text(gold_pill, "9,420", 14, 3, hex_to_rgba("#fef08a"), font_type="3x5")

    # Dialogue box
    diag_proj, diag_frames = build_animated_dialogue_box(
        width=290,
        height=44,
        speaker="ELDER ARIN",
        text_line1="BEWARE TRAVELER... DEEP IN THE MISTY PINES",
        text_line2="LIES THE RUNIC SEAL OF THE ANCIENT WARDEN.",
    )
    diag_box = diag_frames[0]

    # Composite canvas
    composite = bg_composite.copy()

    # Place HUD at (6, 6)
    composite.alpha_composite(hud_bar, (6, 6))

    # Place Minimap at (width - 42, 6)
    mm_x = width - 42
    composite.alpha_composite(minimap, (mm_x, 6))
    composite.alpha_composite(gold_pill, (mm_x - 12, 44))

    # Place Dialogue box at (15, height - 48)
    composite.alpha_composite(diag_box, (15, height - 48))

    # Place Hotbar at center bottom right above dialogue box or when dialogue closed
    # In full mockup, let's also produce a "gameplay HUD without dialogue"
    gameplay_hud = bg_composite.copy()
    gameplay_hud.alpha_composite(hud_bar, (6, 6))
    gameplay_hud.alpha_composite(minimap, (mm_x, 6))
    gameplay_hud.alpha_composite(gold_pill, (mm_x - 12, 44))
    hotbar_x = (width - hotbar.width) // 2
    gameplay_hud.alpha_composite(hotbar, (hotbar_x, height - hotbar.height - 6))

    # Multi-layer Aseprite Project
    project = AsepriteProject(width=width, height=height)
    project.add_layer("Background")
    project.add_layer("Player_HUD")
    project.add_layer("Minimap")
    project.add_layer("Hotbar")
    project.add_layer("Dialogue_Box")

    # Place layers at their canvas positions
    hud_canvas = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    hud_canvas.alpha_composite(hud_bar, (6, 6))

    mm_canvas = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    mm_canvas.alpha_composite(minimap, (mm_x, 6))
    mm_canvas.alpha_composite(gold_pill, (mm_x - 12, 44))

    hb_canvas = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    hb_canvas.alpha_composite(hotbar, (hotbar_x, height - hotbar.height - 6))

    diag_canvas = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    diag_canvas.alpha_composite(diag_box, (15, height - 48))

    project.add_animation_frame(
        duration_ms=100,
        layer_images={
            "Background": bg_composite,
            "Player_HUD": hud_canvas,
            "Minimap": mm_canvas,
            "Hotbar": hb_canvas,
            "Dialogue_Box": diag_canvas,
        }
    )

    return {
        "composite_dialogue": composite,
        "composite_gameplay": gameplay_hud,
        "hud_bar": hud_bar,
        "hotbar": hotbar,
        "minimap": minimap,
        "dialogue_box": diag_box,
        "dialogue_project": diag_proj,
        "dialogue_frames": diag_frames,
        "project": project,
    }
