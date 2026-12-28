"""
Pixel art game items, weapons, potions, icons, animated pickups, containers, and interactive drops generator.
"""
from __future__ import annotations

from typing import Optional
from PIL import Image

from libresprite_game_mcp.core.palettes import hex_to_rgba
from libresprite_game_mcp.core.pixel_art_ops import PixelCanvas
from libresprite_game_mcp.core.aseprite_file import AsepriteProject


def _validate_size(size: int) -> int:
    if isinstance(size, bool) or not isinstance(size, int) or size < 16 or size > 256 or size % 16:
        raise ValueError("size must be a multiple of 16 between 16 and 256.")
    return size


# ==============================================================================
# 1. WEAPONS & EQUIPMENT
# ==============================================================================

def generate_sword_icon(size: int = 16) -> Image.Image:
    """Generate a crisp diagonal RPG sword on a 16x16 logical grid."""
    _validate_size(size)
    # Draw on a 16x16 logical grid, then scale whole pixels with nearest-neighbour.
    canvas = PixelCanvas(16, 16)
    blade = hex_to_rgba("#8595a1")
    blade_highlight = hex_to_rgba("#deeed6")
    hilt = hex_to_rgba("#d27d2c")
    gem = hex_to_rgba("#d04648")
    outline = hex_to_rgba("#140c1c")

    for i in range(2, 6):
        canvas.put_pixel(i, 15 - i, hilt)
    gx, gy = 5, 10
    canvas.put_pixel(gx - 1, gy - 1, hilt)
    canvas.put_pixel(gx, gy, gem)
    canvas.put_pixel(gx + 1, gy + 1, hilt)
    for i in range(6, 14):
        bx, by = i, 15 - i
        canvas.put_pixel(bx, by, blade)
        canvas.put_pixel(bx, by - 1, blade_highlight)
    canvas.put_pixel(14, 1, blade_highlight)
    canvas.add_outline(outline)
    return canvas.image.resize((size, size), Image.Resampling.NEAREST) if size != 16 else canvas.image


def generate_weapon_icon(weapon_type: str = "radiant_sword", size: int = 16) -> Image.Image:
    """
    Generates high-quality pixel art weapon icons.
    Types:
      - radiant_sword: Luminous celestial sun blade with winged gold crossguard.
      - void_dagger: Curved obsidian kris with wicked violet edge and venom mist.
      - iron_broadsword: Double-edged steel knight sword with brass fuller and leather wrap.
      - shadow_scythe: Grim reaper scythe with dark ash stave and purple curved blade.
      - starlight_staff: Carved staff crowned with a glowing mana crystal sphere.
      - hunter_bow: Recurve wooden bow with sinew string and iron-tipped arrow.
    """
    _validate_size(size)
    canvas = PixelCanvas(size, size)
    scale = max(1, size // 16)

    if weapon_type == "radiant_sword":
        c_gold = hex_to_rgba("#facc15")
        c_gold_dark = hex_to_rgba("#b45309")
        c_blade_high = hex_to_rgba("#ffffff")
        c_blade_edge = hex_to_rgba("#fef08a")
        c_gem = hex_to_rgba("#ef4444")
        c_outline = hex_to_rgba("#451a03")

        # Pommel (2, 13)
        canvas.draw_circle(2 * scale, (size - 3) * scale, 1 * scale, fill=c_gold)
        # Grip
        for i in range(3, 6):
            canvas.put_pixel(i * scale, (size - 1 - i) * scale, c_gold_dark)
        # Crossguard wings (perpendicular at 5, 10)
        canvas.put_pixel(4 * scale, (size - 1 - 6) * scale, c_gold)
        canvas.put_pixel(6 * scale, (size - 1 - 4) * scale, c_gold)
        canvas.put_pixel(5 * scale, (size - 1 - 5) * scale, c_gem)
        # Double-edge glowing blade
        for i in range(6, size - 2):
            bx = i * scale
            by = (size - 1 - i) * scale
            canvas.put_pixel(bx, by, c_blade_edge)
            canvas.put_pixel(bx, by - 1 * scale, c_blade_high)
            canvas.put_pixel(bx + 1 * scale, by, c_blade_high)
        # Tip
        canvas.put_pixel((size - 2) * scale, 1 * scale, c_blade_high)
        canvas.add_outline(c_outline)

    elif weapon_type == "void_dagger":
        c_obsidian = hex_to_rgba("#1e1b4b")
        c_purple = hex_to_rgba("#7e22ce")
        c_violet = hex_to_rgba("#c084fc")
        c_glow = hex_to_rgba("#e879f9")
        c_outline = hex_to_rgba("#0f021f")

        # Grip & pommel
        canvas.draw_line(2 * scale, 13 * scale, 4 * scale, 11 * scale, c_obsidian)
        # Curved guard
        canvas.put_pixel(3 * scale, 10 * scale, c_purple)
        canvas.put_pixel(5 * scale, 12 * scale, c_purple)
        # Curved blade with wavy void edge
        canvas.draw_line(5 * scale, 10 * scale, 8 * scale, 7 * scale, c_obsidian)
        canvas.draw_line(8 * scale, 7 * scale, 12 * scale, 4 * scale, c_purple)
        canvas.draw_line(9 * scale, 6 * scale, 13 * scale, 3 * scale, c_violet)
        # Serration tips & toxic drip
        canvas.put_pixel(10 * scale, 8 * scale, c_glow)
        canvas.put_pixel(13 * scale, 2 * scale, c_glow)
        canvas.add_outline(c_outline)

    elif weapon_type == "shadow_scythe":
        c_shaft = hex_to_rgba("#422006")
        c_blade = hex_to_rgba("#cbd5e1")
        c_glow = hex_to_rgba("#c084fc")
        c_outline = hex_to_rgba("#0f172a")

        # Diagonal shaft
        canvas.draw_line(2 * scale, 14 * scale, 11 * scale, 4 * scale, c_shaft)
        # Scythe socket
        canvas.draw_rect(10 * scale, 3 * scale, 2 * scale, 2 * scale, fill=hex_to_rgba("#64748b"))
        # Curved crescent blade sweeping left
        canvas.draw_line(10 * scale, 3 * scale, 3 * scale, 3 * scale, c_blade)
        canvas.draw_line(3 * scale, 3 * scale, 2 * scale, 6 * scale, c_blade)
        canvas.draw_line(10 * scale, 4 * scale, 5 * scale, 4 * scale, c_glow)
        canvas.put_pixel(2 * scale, 7 * scale, c_glow)
        canvas.add_outline(c_outline)

    elif weapon_type == "starlight_staff":
        c_wood = hex_to_rgba("#854c30")
        c_gold = hex_to_rgba("#facc15")
        c_orb = hex_to_rgba("#38bdf8")
        c_orb_high = hex_to_rgba("#ffffff")
        c_outline = hex_to_rgba("#271202")

        # Staff shaft
        canvas.draw_line(3 * scale, 14 * scale, 10 * scale, 6 * scale, c_wood)
        # Gold prongs mount
        canvas.draw_circle(11 * scale, 4 * scale, 3 * scale, fill=c_gold)
        # Glowing Mana Orb in center
        canvas.draw_circle(11 * scale, 4 * scale, 2 * scale, fill=c_orb)
        canvas.put_pixel(11 * scale, 3 * scale, c_orb_high)
        canvas.add_outline(c_outline)

    elif weapon_type == "hunter_bow":
        c_wood = hex_to_rgba("#9a3412")
        c_string = hex_to_rgba("#f1f5f9")
        c_feather = hex_to_rgba("#38bdf8")
        c_iron = hex_to_rgba("#cbd5e1")
        c_outline = hex_to_rgba("#431407")

        # Bow curve
        canvas.draw_line(3 * scale, 3 * scale, 6 * scale, 2 * scale, c_wood)
        canvas.draw_line(6 * scale, 2 * scale, 10 * scale, 3 * scale, c_wood)
        canvas.draw_line(10 * scale, 3 * scale, 13 * scale, 6 * scale, c_wood)
        canvas.draw_line(13 * scale, 6 * scale, 14 * scale, 10 * scale, c_wood)
        # Bowstring
        canvas.draw_line(3 * scale, 3 * scale, 8 * scale, 8 * scale, c_string)
        canvas.draw_line(8 * scale, 8 * scale, 14 * scale, 10 * scale, c_string)
        # Knocked Arrow
        canvas.draw_line(5 * scale, 11 * scale, 11 * scale, 5 * scale, c_wood)
        canvas.put_pixel(12 * scale, 4 * scale, c_iron)
        canvas.put_pixel(4 * scale, 12 * scale, c_feather)
        canvas.add_outline(c_outline)

    else:  # iron_broadsword (default)
        return generate_sword_icon(size=size)

    return canvas.image


def generate_armor_icon(armor_type: str = "radiant_shield", size: int = 16) -> Image.Image:
    """
    Generates shield and defense gear icons.
    Types: radiant_shield, iron_buckler, void_barrier.
    """
    _validate_size(size)
    canvas = PixelCanvas(size, size)
    scale = max(1, size // 16)
    cx = size // 2
    cy = size // 2

    if armor_type == "radiant_shield":
        c_white = hex_to_rgba("#f8fafc")
        c_gold = hex_to_rgba("#facc15")
        c_outline = hex_to_rgba("#1e293b")

        # Heater shield body
        canvas.draw.polygon(
            [(cx - 5 * scale, 3 * scale), (cx + 5 * scale, 3 * scale),
             (cx + 5 * scale, 9 * scale), (cx, 13 * scale), (cx - 5 * scale, 9 * scale)],
            fill=c_white
        )
        canvas.draw.polygon(
            [(cx - 5 * scale, 3 * scale), (cx + 5 * scale, 3 * scale),
             (cx + 5 * scale, 9 * scale), (cx, 13 * scale), (cx - 5 * scale, 9 * scale)],
            outline=c_gold
        )
        # Solar cross in center
        canvas.draw_line(cx, 5 * scale, cx, 11 * scale, c_gold)
        canvas.draw_line(cx - 3 * scale, 7 * scale, cx + 3 * scale, 7 * scale, c_gold)
        canvas.put_pixel(cx, 7 * scale, hex_to_rgba("#ffffff"))
        canvas.add_outline(c_outline)

    elif armor_type == "void_barrier":
        c_dark = hex_to_rgba("#1e1b4b")
        c_purple = hex_to_rgba("#c084fc")
        c_outline = hex_to_rgba("#020617")

        canvas.draw.polygon(
            [(cx - 5 * scale, 3 * scale), (cx + 5 * scale, 3 * scale),
             (cx + 4 * scale, 10 * scale), (cx, 14 * scale), (cx - 4 * scale, 10 * scale)],
            fill=c_dark
        )
        canvas.draw_line(cx, 5 * scale, cx, 11 * scale, c_purple)
        canvas.draw_line(cx - 2 * scale, 6 * scale, cx + 2 * scale, 10 * scale, c_purple)
        canvas.add_outline(c_outline)

    else:  # iron_buckler
        c_steel = hex_to_rgba("#64748b")
        c_steel_high = hex_to_rgba("#cbd5e1")
        c_boss = hex_to_rgba("#94a3b8")
        c_outline = hex_to_rgba("#0f172a")

        canvas.draw_circle(cx, cy, 6 * scale, fill=c_steel)
        canvas.draw_circle(cx, cy, 5 * scale, outline=c_steel_high)
        canvas.draw_circle(cx, cy, 2 * scale, fill=c_boss)
        canvas.put_pixel(cx - 1 * scale, cy - 1 * scale, hex_to_rgba("#ffffff"))
        canvas.add_outline(c_outline)

    return canvas.image


# ==============================================================================
# 2. CONSUMABLES, FOOD, AND POTIONS
# ==============================================================================

def generate_potion_icon(
    size: int = 16,
    potion_type: str = "health"
) -> Image.Image:
    """Generates a rounded glass potion flask with liquid and glass highlight."""
    _validate_size(size)
    canvas = PixelCanvas(size, size)
    scale = size // 16
    mid_x = size // 2
    colors = {
        "health": (hex_to_rgba("#d04648"), hex_to_rgba("#f6757a")),
        "mana": (hex_to_rgba("#597dce"), hex_to_rgba("#6dc2ca")),
        "stamina": (hex_to_rgba("#6daa2c"), hex_to_rgba("#dad45e")),
        "elixir": (hex_to_rgba("#d27d2c"), hex_to_rgba("#fee761")),
    }
    if potion_type not in colors:
        raise ValueError(f"Unknown potion type '{potion_type}'. Available: {', '.join(colors)}.")
    liquid_main, liquid_light = colors[potion_type]
    glass_rim = hex_to_rgba("#deeed6")
    cork = hex_to_rgba("#854c30")
    outline = hex_to_rgba("#140c1c")
    # 1. Cork stopper
    canvas.draw_rect(mid_x - 1 * scale, 2 * scale, 2 * scale, 2 * scale, fill=cork)
    # 2. Flask Neck
    canvas.draw_rect(mid_x - 1 * scale, 4 * scale, 2 * scale, 3 * scale, fill=glass_rim)
    # 3. Round Flask Body
    flask_r = 4 * scale
    flask_cy = 10 * scale
    canvas.draw_circle(mid_x, flask_cy, flask_r, fill=liquid_main)
    # 4. Liquid surface & bubbles
    canvas.draw_line(mid_x - 3 * scale, flask_cy - 1 * scale, mid_x + 3 * scale, flask_cy - 1 * scale, liquid_light)
    canvas.put_pixel(mid_x - 1 * scale, flask_cy + 1 * scale, liquid_light)
    canvas.put_pixel(mid_x + 1 * scale, flask_cy + 2 * scale, liquid_light)
    # 5. Glass highlight
    canvas.put_pixel(mid_x - 2 * scale, flask_cy - 2 * scale, (255, 255, 255, 255))
    canvas.put_pixel(mid_x - 3 * scale, flask_cy - 1 * scale, (255, 255, 255, 255))
    canvas.add_outline(outline)
    return canvas.image


def generate_consumable_icon(consumable_type: str = "health_potion", size: int = 16) -> Image.Image:
    """
    Generates consumable items, potions, and food.
    Types:
      - health_potion, mana_potion, stamina_potion
      - elixir_dawn: Holy golden amphora flask with solar glow.
      - void_draught: Dark square vial with violet miasma fumes.
      - cozy_apple: Fresh crisp red apple with green leaf.
      - golden_apple: Gleaming solid gold apple with specular glint.
      - glow_mushroom: Velvet cavern bioluminescent mushroom with glowing spots.
      - ancient_scroll: Rolled parchment tied with red wax seal.
    """
    if "potion" in consumable_type:
        p_type = consumable_type.replace("_potion", "")
        return generate_potion_icon(size=size, potion_type=p_type)

    canvas = PixelCanvas(size, size)
    scale = max(1, size // 16)
    cx = size // 2
    cy = size // 2

    if consumable_type == "elixir_dawn":
        c_gold = hex_to_rgba("#facc15")
        c_liquid = hex_to_rgba("#fef08a")
        c_glass = hex_to_rgba("#ffffff")
        c_cork = hex_to_rgba("#b45309")
        c_outline = hex_to_rgba("#451a03")

        canvas.draw_rect(cx - 1 * scale, 2 * scale, 2 * scale, 2 * scale, fill=c_cork)
        canvas.draw_rect(cx - 1 * scale, 4 * scale, 2 * scale, 3 * scale, fill=c_gold)
        canvas.draw_circle(cx, 10 * scale, 4 * scale, fill=c_liquid)
        canvas.put_pixel(cx - 4 * scale, 8 * scale, c_gold)
        canvas.put_pixel(cx - 4 * scale, 9 * scale, c_gold)
        canvas.put_pixel(cx + 4 * scale, 8 * scale, c_gold)
        canvas.put_pixel(cx + 4 * scale, 9 * scale, c_gold)
        canvas.put_pixel(cx - 2 * scale, 8 * scale, c_glass)
        canvas.add_outline(c_outline)

    elif consumable_type == "void_draught":
        c_bottle = hex_to_rgba("#1e1b4b")
        c_liquid = hex_to_rgba("#7e22ce")
        c_smoke = hex_to_rgba("#c084fc")
        c_cork = hex_to_rgba("#4c0519")
        c_outline = hex_to_rgba("#020617")

        canvas.put_pixel(cx - 1 * scale, 1 * scale, c_smoke)
        canvas.put_pixel(cx + 1 * scale, 2 * scale, c_smoke)
        canvas.draw_rect(cx - 1 * scale, 3 * scale, 2 * scale, 2 * scale, fill=c_cork)
        canvas.draw_rect(cx - 4 * scale, 6 * scale, 8 * scale, 7 * scale, fill=c_liquid)
        canvas.draw_line(cx - 3 * scale, 7 * scale, cx + 3 * scale, 7 * scale, c_smoke)
        canvas.add_outline(c_outline)

    elif consumable_type in ("cozy_apple", "golden_apple"):
        is_gold = consumable_type == "golden_apple"
        c_main = hex_to_rgba("#facc15") if is_gold else hex_to_rgba("#ef4444")
        c_dark = hex_to_rgba("#ca8a04") if is_gold else hex_to_rgba("#991b1b")
        c_leaf = hex_to_rgba("#bef264") if is_gold else hex_to_rgba("#4ade80")
        c_stem = hex_to_rgba("#854d0e") if is_gold else hex_to_rgba("#78350f")
        c_outline = hex_to_rgba("#422006") if is_gold else hex_to_rgba("#450a0a")

        canvas.draw_line(cx, 3 * scale, cx, 5 * scale, c_stem)
        canvas.put_pixel(cx + 1 * scale, 3 * scale, c_leaf)
        canvas.put_pixel(cx + 2 * scale, 2 * scale, c_leaf)
        canvas.draw_circle(cx - 1 * scale, 9 * scale, 4 * scale, fill=c_main)
        canvas.draw_circle(cx + 1 * scale, 9 * scale, 4 * scale, fill=c_dark)
        canvas.put_pixel(cx - 2 * scale, 7 * scale, hex_to_rgba("#ffffff"))
        canvas.add_outline(c_outline)

    elif consumable_type == "glow_mushroom":
        c_cap = hex_to_rgba("#0284c7")
        c_glow = hex_to_rgba("#a5f3fc")
        c_stem = hex_to_rgba("#e2e8f0")
        c_outline = hex_to_rgba("#082f49")

        canvas.draw_rect(cx - 1 * scale, 9 * scale, 2 * scale, 5 * scale, fill=c_stem)
        canvas.draw.ellipse([cx - 5 * scale, 4 * scale, cx + 5 * scale, 10 * scale], fill=c_cap)
        canvas.put_pixel(cx - 2 * scale, 6 * scale, c_glow)
        canvas.put_pixel(cx + 2 * scale, 6 * scale, c_glow)
        canvas.put_pixel(cx, 8 * scale, c_glow)
        canvas.add_outline(c_outline)

    else:  # ancient_scroll
        c_paper = hex_to_rgba("#fef3c7")
        c_paper_dark = hex_to_rgba("#d97706")
        c_ribbon = hex_to_rgba("#dc2626")
        c_outline = hex_to_rgba("#451a03")

        canvas.draw_rect(cx - 4 * scale, 4 * scale, 8 * scale, 8 * scale, fill=c_paper)
        canvas.draw_line(cx - 5 * scale, 4 * scale, cx - 5 * scale, 12 * scale, c_paper_dark)
        canvas.draw_line(cx + 4 * scale, 4 * scale, cx + 4 * scale, 12 * scale, c_paper_dark)
        canvas.draw_line(cx, 4 * scale, cx, 12 * scale, c_ribbon)
        canvas.draw_circle(cx, 8 * scale, 1 * scale, fill=c_ribbon)
        canvas.put_pixel(cx, 8 * scale, hex_to_rgba("#ffd166"))
        canvas.add_outline(c_outline)

    return canvas.image


# ==============================================================================
# 3. ANIMATED WORLD DROPS & COLLECTIBLES (FLOAT & BOB)
# ==============================================================================

def build_animated_crystal_shard(size: int = 16, element: str = "radiant") -> AsepriteProject:
    """
    Builds a 4-frame animated floating elemental shard with vertical bob, ground shadow, and sparkles.
    Elements: radiant (solar gold), void (abyssal purple), arcane (celestial cyan), life (verdant green).
    """
    proj = AsepriteProject(size, size)
    scale = max(1, size // 16)
    palettes = {
        "radiant": {
            "high": hex_to_rgba("#ffffff"),
            "light": hex_to_rgba("#fff3b0"),
            "mid": hex_to_rgba("#ffd166"),
            "dark": hex_to_rgba("#e38b00"),
            "shadow": hex_to_rgba("#7a4605"),
            "outline": hex_to_rgba("#381c00"),
            "sparkle": hex_to_rgba("#ffffff"),
        },
        "void": {
            "high": hex_to_rgba("#ffffff"),
            "light": hex_to_rgba("#e0aaff"),
            "mid": hex_to_rgba("#9d4edd"),
            "dark": hex_to_rgba("#5a189a"),
            "shadow": hex_to_rgba("#240046"),
            "outline": hex_to_rgba("#10002b"),
            "sparkle": hex_to_rgba("#df8aff"),
        },
        "arcane": {
            "high": hex_to_rgba("#ffffff"),
            "light": hex_to_rgba("#bae6fd"),
            "mid": hex_to_rgba("#38bdf8"),
            "dark": hex_to_rgba("#0284c7"),
            "shadow": hex_to_rgba("#0369a1"),
            "outline": hex_to_rgba("#082f49"),
            "sparkle": hex_to_rgba("#ffffff"),
        },
        "life": {
            "high": hex_to_rgba("#ffffff"),
            "light": hex_to_rgba("#bef264"),
            "mid": hex_to_rgba("#65a30d"),
            "dark": hex_to_rgba("#3f6212"),
            "shadow": hex_to_rgba("#1a2e05"),
            "outline": hex_to_rgba("#0d1702"),
            "sparkle": hex_to_rgba("#ffffff"),
        },
    }
    pal = palettes.get(element, palettes["radiant"])
    hover_y = [0, -1, -2, -1]
    cx = size // 2
    cy = (size // 2) - 1

    for f_idx, dy_units in enumerate(hover_y):
        canvas = PixelCanvas(size, size)
        dy = dy_units * scale

        # Ground shadow oval (fades as item hovers higher)
        shadow_alpha = 90 - abs(dy_units) * 20
        shadow_col = (10, 10, 15, shadow_alpha)
        sw = (4 - abs(dy_units)) * scale
        canvas.draw.ellipse([cx - sw, (size - 2) * scale, cx + sw, (size - 1) * scale], fill=shadow_col)

        y_top = cy - 5 * scale + dy
        y_bot = cy + 5 * scale + dy
        y_mid = cy + dy

        # Left facet (light)
        canvas.draw.polygon(
            [(cx, y_top), (cx - 3 * scale, y_mid), (cx, y_bot)],
            fill=pal["light"]
        )
        # Right facet (shadowed)
        canvas.draw.polygon(
            [(cx, y_top), (cx + 3 * scale, y_mid), (cx, y_bot)],
            fill=pal["mid"]
        )
        # Spine highlight
        canvas.draw_line(cx, y_top + scale, cx, y_bot - scale, pal["high"])
        canvas.put_pixel(cx + 1 * scale, y_bot - 1 * scale, pal["dark"])

        # Diamond sparkle cross
        if f_idx == 1:
            canvas.put_pixel(cx + 4 * scale, y_top + 1 * scale, pal["sparkle"])
            canvas.put_pixel(cx + 5 * scale, y_top + 1 * scale, (255, 255, 255, 180))
            canvas.put_pixel(cx + 4 * scale, y_top, (255, 255, 255, 180))
            canvas.put_pixel(cx + 4 * scale, y_top + 2 * scale, (255, 255, 255, 180))
        elif f_idx == 2:
            canvas.put_pixel(cx - 4 * scale, y_mid - 2 * scale, pal["sparkle"])

        canvas.add_outline(pal["outline"])
        proj.add_animation_frame(duration_ms=120, layer_images={f"Shard_{element}": canvas.image})

    proj.add_tag("float", 0, 3)
    return proj


def build_animated_heart_pickup(size: int = 16) -> AsepriteProject:
    """Builds a 4-frame vital health pickup with rhythmic heartbeat pulse, glint, and ground shadow."""
    proj = AsepriteProject(size, size)
    scale = max(1, size // 16)
    cx = size // 2
    cy = (size // 2) - 1

    c_high = hex_to_rgba("#ffffff")
    c_pink = hex_to_rgba("#fca5a5")
    c_red = hex_to_rgba("#ef4444")
    c_dark = hex_to_rgba("#b91c1c")
    c_shadow = hex_to_rgba("#7f1d1d")
    c_outline = hex_to_rgba("#450a0a")

    hover_y = [0, -1, -2, -1]

    for f_idx, dy_units in enumerate(hover_y):
        canvas = PixelCanvas(size, size)
        dy = dy_units * scale

        # Ground shadow
        sw = (4 - abs(dy_units)) * scale
        canvas.draw.ellipse([cx - sw, (size - 2) * scale, cx + sw, (size - 1) * scale], fill=(15, 5, 5, 80 - abs(dy_units) * 20))

        # Pulse expansion on frame 1
        pulse = 1 * scale if f_idx == 1 else 0

        top_y = cy - 3 * scale + dy - pulse
        bot_y = cy + 4 * scale + dy + pulse

        # Left & right lobes
        canvas.draw_circle(cx - 2 * scale, top_y + 2 * scale, 2 * scale + pulse, fill=c_red)
        canvas.draw_circle(cx + 2 * scale, top_y + 2 * scale, 2 * scale + pulse, fill=c_dark)
        # Bottom taper
        canvas.draw.polygon(
            [(cx - 4 * scale - pulse, top_y + 2 * scale),
             (cx + 4 * scale + pulse, top_y + 2 * scale),
             (cx, bot_y)],
            fill=c_red
        )
        canvas.draw.polygon(
            [(cx, top_y + 2 * scale), (cx + 4 * scale + pulse, top_y + 2 * scale), (cx, bot_y)],
            fill=c_dark
        )
        canvas.draw_line(cx + 1 * scale, top_y + 3 * scale, cx, bot_y - 1 * scale, c_shadow)

        # Specular glint
        canvas.put_pixel(cx - 2 * scale, top_y + 1 * scale, c_high)
        canvas.put_pixel(cx - 3 * scale, top_y + 2 * scale, c_pink)
        if f_idx in (1, 2):
            canvas.put_pixel(cx - 1 * scale, top_y + 1 * scale, c_high)

        canvas.add_outline(c_outline)
        proj.add_animation_frame(duration_ms=130, layer_images={"Heart": canvas.image})

    proj.add_tag("pulse", 0, 3)
    return proj


def build_animated_key_pickup(size: int = 16, key_type: str = "golden") -> AsepriteProject:
    """Builds a 4-frame animated key with traveling luster gleam and ground shadow."""
    proj = AsepriteProject(size, size)
    scale = max(1, size // 16)
    cx = size // 2
    cy = (size // 2) - 1

    if key_type == "skeleton":
        c_high = hex_to_rgba("#ffffff")
        c_mid = hex_to_rgba("#94a3b8")
        c_dark = hex_to_rgba("#475569")
        c_outline = hex_to_rgba("#0f172a")
        c_eye = hex_to_rgba("#38bdf8")
    else:  # golden
        c_high = hex_to_rgba("#ffffff")
        c_mid = hex_to_rgba("#facc15")
        c_dark = hex_to_rgba("#b45309")
        c_outline = hex_to_rgba("#451a03")
        c_eye = hex_to_rgba("#fef08a")

    hover_y = [0, -1, -2, -1]

    for f_idx, dy_units in enumerate(hover_y):
        canvas = PixelCanvas(size, size)
        dy = dy_units * scale

        sw = (3 - abs(dy_units)) * scale
        canvas.draw.ellipse([cx - sw, (size - 2) * scale, cx + sw, (size - 1) * scale], fill=(10, 10, 15, 70))

        # Bow ring
        bow_cy = cy - 3 * scale + dy
        canvas.draw_circle(cx, bow_cy, 3 * scale, fill=c_mid)
        canvas.put_pixel(cx, bow_cy, (0, 0, 0, 0))

        # Stem
        stem_y0 = bow_cy + 3 * scale
        stem_y1 = cy + 5 * scale + dy
        canvas.draw_line(cx, stem_y0, cx, stem_y1, c_mid)
        canvas.draw_line(cx - 1 * scale, stem_y0, cx - 1 * scale, stem_y1, c_dark)

        # Bit teeth
        canvas.draw_line(cx, stem_y1 - 2 * scale, cx + 2 * scale, stem_y1 - 2 * scale, c_mid)
        canvas.draw_line(cx, stem_y1, cx + 3 * scale, stem_y1, c_mid)

        # Traveling shine
        if f_idx == 0:
            canvas.put_pixel(cx - 2 * scale, bow_cy - 1 * scale, c_high)
        elif f_idx == 1:
            canvas.put_pixel(cx, stem_y0 + 1 * scale, c_high)
        elif f_idx == 2:
            canvas.put_pixel(cx + 2 * scale, stem_y1, c_high)
        elif f_idx == 3:
            canvas.put_pixel(cx + 4 * scale, stem_y1, c_eye)

        canvas.add_outline(c_outline)
        proj.add_animation_frame(duration_ms=120, layer_images={f"Key_{key_type}": canvas.image})

    proj.add_tag("idle", 0, 3)
    return proj


def build_animated_gem_drop(size: int = 16, gem_type: str = "ruby") -> AsepriteProject:
    """Builds a 4-frame faceted gemstone with diagonal glint sweep."""
    proj = AsepriteProject(size, size)
    scale = max(1, size // 16)
    cx = size // 2
    cy = (size // 2) - 1

    gem_colors = {
        "ruby": (hex_to_rgba("#ffffff"), hex_to_rgba("#f87171"), hex_to_rgba("#dc2626"), hex_to_rgba("#991b1b"), hex_to_rgba("#450a0a")),
        "sapphire": (hex_to_rgba("#ffffff"), hex_to_rgba("#60a5fa"), hex_to_rgba("#2563eb"), hex_to_rgba("#1e3a8a"), hex_to_rgba("#0f172a")),
        "emerald": (hex_to_rgba("#ffffff"), hex_to_rgba("#4ade80"), hex_to_rgba("#16a34a"), hex_to_rgba("#14532d"), hex_to_rgba("#052e16")),
        "amethyst": (hex_to_rgba("#ffffff"), hex_to_rgba("#c084fc"), hex_to_rgba("#7e22ce"), hex_to_rgba("#3b0764"), hex_to_rgba("#1e0038")),
        "diamond": (hex_to_rgba("#ffffff"), hex_to_rgba("#e0f2fe"), hex_to_rgba("#7dd3fc"), hex_to_rgba("#0284c7"), hex_to_rgba("#082f49")),
    }
    c_high, c_light, c_mid, c_dark, c_outline = gem_colors.get(gem_type, gem_colors["ruby"])
    hover_y = [0, -1, -2, -1]

    for f_idx, dy_units in enumerate(hover_y):
        canvas = PixelCanvas(size, size)
        dy = dy_units * scale

        sw = (4 - abs(dy_units)) * scale
        canvas.draw.ellipse([cx - sw, (size - 2) * scale, cx + sw, (size - 1) * scale], fill=(10, 10, 15, 75))

        y_top = cy - 3 * scale + dy
        y_girdle = cy + dy
        y_point = cy + 5 * scale + dy

        # Top table facet
        canvas.draw.polygon(
            [(cx - 2 * scale, y_top), (cx + 2 * scale, y_top),
             (cx + 4 * scale, y_girdle), (cx - 4 * scale, y_girdle)],
            fill=c_mid
        )
        canvas.draw.polygon(
            [(cx - 2 * scale, y_top), (cx, y_top), (cx - 1 * scale, y_girdle), (cx - 4 * scale, y_girdle)],
            fill=c_light
        )
        # Pavilion (bottom)
        canvas.draw.polygon(
            [(cx - 4 * scale, y_girdle), (cx, y_girdle), (cx, y_point)],
            fill=c_mid
        )
        canvas.draw.polygon(
            [(cx, y_girdle), (cx + 4 * scale, y_girdle), (cx, y_point)],
            fill=c_dark
        )
        canvas.draw_line(cx - 2 * scale, y_top, cx + 1 * scale, y_top, c_high)

        if f_idx == 1:
            canvas.put_pixel(cx - 3 * scale, y_top, c_high)
            canvas.put_pixel(cx - 4 * scale, y_top - 1 * scale, c_high)
        elif f_idx == 2:
            canvas.put_pixel(cx + 2 * scale, y_girdle, c_high)

        canvas.add_outline(c_outline)
        proj.add_animation_frame(duration_ms=120, layer_images={f"Gem_{gem_type}": canvas.image})

    proj.add_tag("glimmer", 0, 3)
    return proj


def build_animated_coin_project(size: int = 16, variant: str = "gold") -> AsepriteProject:
    """Builds a 4-frame spinning coin with 3D perspective thickness and ground shadow."""
    _validate_size(size)
    project = AsepriteProject(size, size)
    scale = max(1, size // 16)
    mid_x = size // 2
    cy = size // 2

    if variant == "silver":
        coin_base = hex_to_rgba("#64748b")
        coin_mid = hex_to_rgba("#cbd5e1")
        coin_high = hex_to_rgba("#ffffff")
        outline = hex_to_rgba("#1e293b")
    elif variant == "copper":
        coin_base = hex_to_rgba("#c2410c")
        coin_mid = hex_to_rgba("#fdba74")
        coin_high = hex_to_rgba("#fff7ed")
        outline = hex_to_rgba("#431407")
    else:  # gold
        coin_base = hex_to_rgba("#df7126")
        coin_mid = hex_to_rgba("#fbf236")
        coin_high = hex_to_rgba("#ffffff")
        outline = hex_to_rgba("#524b24")

    widths = [4, 3, 1, 3]

    for f_idx, rx in enumerate(widths):
        canvas = PixelCanvas(size, size)
        rx_scaled = rx * scale
        ry_scaled = 4 * scale

        # Ground shadow (binary alpha hygiene)
        canvas.draw.ellipse([mid_x - 3 * scale, 14 * scale, mid_x + 3 * scale, 15 * scale], fill=(20, 12, 28, 255))

        # Coin rim
        canvas.draw.ellipse(
            [mid_x - rx_scaled, cy - ry_scaled, mid_x + rx_scaled, cy + ry_scaled],
            fill=coin_base, outline=outline
        )
        if rx_scaled > 1:
            canvas.draw.ellipse(
                [mid_x - rx_scaled + 1, cy - ry_scaled + 1, mid_x + rx_scaled - 1, cy + ry_scaled - 1],
                fill=coin_mid
            )
            canvas.put_pixel(mid_x - rx_scaled + 1, cy - 1, coin_high)

        project.add_animation_frame(duration_ms=100, layer_images={"Coin": canvas.image})

    project.add_tag("spin", 0, 3)
    return project


# ==============================================================================
# 4. CONTAINERS & BREAKABLE PROPS (CHESTS & POTS)
# ==============================================================================

def build_animated_chest_project(size: int = 16, chest_type: str = "wood_gold") -> AsepriteProject:
    """
    Builds an interactive chest project with idle (closed) and open (burst of light & loot) animations.
    Types: wood_gold, sanctuary_white, shadow_crypt.
    """
    proj = AsepriteProject(size, size)
    scale = max(1, size // 16)
    cx = size // 2

    if chest_type == "sanctuary_white":
        c_body = hex_to_rgba("#e2e8f0")
        c_body_dark = hex_to_rgba("#94a3b8")
        c_trim = hex_to_rgba("#ffd166")
        c_trim_dark = hex_to_rgba("#b45309")
        c_outline = hex_to_rgba("#1e293b")
        c_loot = hex_to_rgba("#ffffff")
    elif chest_type == "shadow_crypt":
        c_body = hex_to_rgba("#1e1b4b")
        c_body_dark = hex_to_rgba("#0f172a")
        c_trim = hex_to_rgba("#c084fc")
        c_trim_dark = hex_to_rgba("#7e22ce")
        c_outline = hex_to_rgba("#020617")
        c_loot = hex_to_rgba("#e879f9")
    else:  # wood_gold
        c_body = hex_to_rgba("#854c30")
        c_body_dark = hex_to_rgba("#59311e")
        c_trim = hex_to_rgba("#facc15")
        c_trim_dark = hex_to_rgba("#854d0e")
        c_outline = hex_to_rgba("#271202")
        c_loot = hex_to_rgba("#fef08a")

    gold_coin = hex_to_rgba("#fde047")
    ruby_gem = hex_to_rgba("#ef4444")

    for f_idx in range(4):
        canvas = PixelCanvas(size, size)
        # Ground shadow
        canvas.draw.ellipse([cx - 6 * scale, 13 * scale, cx + 6 * scale, 15 * scale], fill=(10, 10, 15, 90))

        # Base body
        base_x0 = cx - 6 * scale
        base_x1 = cx + 5 * scale
        base_y0 = 8 * scale
        base_y1 = 13 * scale
        canvas.draw_rect(base_x0, base_y0, 12 * scale, 6 * scale, fill=c_body)
        canvas.draw_line(base_x0, base_y1, base_x1, base_y1, c_body_dark)
        canvas.draw_rect(base_x0, base_y0, 2 * scale, 6 * scale, fill=c_trim)
        canvas.draw_rect(base_x1 - 1 * scale, base_y0, 2 * scale, 6 * scale, fill=c_trim_dark)

        if f_idx == 0:
            # Closed lid
            lid_y0 = 4 * scale
            lid_h = 4 * scale
            canvas.draw_rect(base_x0, lid_y0, 12 * scale, lid_h, fill=c_body)
            canvas.draw_line(base_x0 + 1 * scale, lid_y0, base_x1 - 1 * scale, lid_y0, c_body)
            canvas.draw_rect(base_x0, lid_y0, 2 * scale, lid_h, fill=c_trim)
            canvas.draw_rect(base_x1 - 1 * scale, lid_y0, 2 * scale, lid_h, fill=c_trim_dark)
            canvas.draw_rect(cx - 1 * scale, 7 * scale, 2 * scale, 3 * scale, fill=c_trim)
            canvas.put_pixel(cx, 8 * scale, c_outline)

        elif f_idx == 1:
            # Unlocked & raised 2px, light crack
            lid_y0 = 2 * scale
            lid_h = 4 * scale
            canvas.draw_rect(base_x0, lid_y0, 12 * scale, lid_h, fill=c_body)
            canvas.draw_rect(base_x0, lid_y0, 2 * scale, lid_h, fill=c_trim)
            canvas.draw_rect(base_x1 - 1 * scale, lid_y0, 2 * scale, lid_h, fill=c_trim_dark)
            canvas.draw_line(base_x0 + 2 * scale, 7 * scale, base_x1 - 2 * scale, 7 * scale, c_loot)
            canvas.draw_rect(cx - 1 * scale, 5 * scale, 2 * scale, 2 * scale, fill=c_trim)

        elif f_idx == 2:
            # Flung open, light rays beam up
            canvas.draw_rect(base_x0 + 1 * scale, base_y0, 10 * scale, 3 * scale, fill=c_body_dark)
            for ray_x in range(cx - 4 * scale, cx + 5 * scale, 2 * scale):
                canvas.draw_line(ray_x, base_y0, ray_x, 1 * scale, c_loot)
            canvas.draw_rect(base_x0, 1 * scale, 12 * scale, 3 * scale, fill=c_body_dark)
            canvas.draw_rect(base_x0, 1 * scale, 2 * scale, 3 * scale, fill=c_trim)

        elif f_idx == 3:
            # Fully open with heap of gold & gems
            canvas.draw_rect(base_x0, 2 * scale, 12 * scale, 3 * scale, fill=c_body_dark)
            canvas.draw_rect(base_x0, 2 * scale, 2 * scale, 3 * scale, fill=c_trim)
            canvas.draw_rect(base_x0 + 2 * scale, 5 * scale, 8 * scale, 3 * scale, fill=hex_to_rgba("#381c00"))
            canvas.draw_rect(base_x0 + 2 * scale, 7 * scale, 8 * scale, 3 * scale, fill=gold_coin)
            canvas.put_pixel(cx - 2 * scale, 7 * scale, ruby_gem)
            canvas.put_pixel(cx + 2 * scale, 8 * scale, hex_to_rgba("#38bdf8"))
            canvas.put_pixel(cx, 7 * scale, hex_to_rgba("#ffffff"))
            canvas.put_pixel(cx - 3 * scale, 3 * scale, c_loot)
            canvas.put_pixel(cx + 3 * scale, 4 * scale, c_loot)

        canvas.add_outline(c_outline)
        proj.add_animation_frame(duration_ms=140, layer_images={f"Chest_{chest_type}": canvas.image})

    proj.add_tag("idle", 0, 0)
    proj.add_tag("open", 0, 3)
    return proj


def build_animated_pot_break_project(size: int = 16, pot_type: str = "terracotta") -> AsepriteProject:
    """
    Builds a breakable pot project with idle and shatter (exploding shards) animations.
    Types: terracotta, urn_ancient.
    """
    proj = AsepriteProject(size, size)
    scale = max(1, size // 16)
    cx = size // 2

    if pot_type == "urn_ancient":
        c_body = hex_to_rgba("#0284c7")
        c_body_dark = hex_to_rgba("#0369a1")
        c_band = hex_to_rgba("#fde047")
        c_outline = hex_to_rgba("#082f49")
        c_dust = hex_to_rgba("#e0f2fe")
    else:  # terracotta
        c_body = hex_to_rgba("#ea580c")
        c_body_dark = hex_to_rgba("#9a3412")
        c_band = hex_to_rgba("#fed7aa")
        c_outline = hex_to_rgba("#431407")
        c_dust = hex_to_rgba("#f1f5f9")

    for f_idx in range(4):
        canvas = PixelCanvas(size, size)

        if f_idx == 0:
            # Idle intact
            canvas.draw.ellipse([cx - 4 * scale, 14 * scale, cx + 4 * scale, 15 * scale], fill=(15, 5, 5, 80))
            canvas.draw_circle(cx, 10 * scale, 4 * scale, fill=c_body)
            canvas.draw_rect(cx - 2 * scale, 5 * scale, 4 * scale, 2 * scale, fill=c_body)
            canvas.draw_line(cx - 3 * scale, 5 * scale, cx + 3 * scale, 5 * scale, c_band)
            canvas.draw_line(cx - 3 * scale, 10 * scale, cx + 3 * scale, 10 * scale, c_band)
            canvas.draw_line(cx + 2 * scale, 8 * scale, cx + 2 * scale, 12 * scale, c_body_dark)

        elif f_idx == 1:
            # Impact flash & crack fracture
            canvas.draw.ellipse([cx - 4 * scale, 14 * scale, cx + 4 * scale, 15 * scale], fill=(15, 5, 5, 80))
            canvas.draw_circle(cx, 10 * scale, 4 * scale, fill=c_body)
            canvas.draw_rect(cx - 2 * scale, 5 * scale, 4 * scale, 2 * scale, fill=c_body)
            canvas.draw_line(cx - 3 * scale, 5 * scale, cx + 3 * scale, 5 * scale, c_band)
            canvas.draw_line(cx, 6 * scale, cx - 1 * scale, 9 * scale, (255, 255, 255, 255))
            canvas.draw_line(cx - 1 * scale, 9 * scale, cx + 2 * scale, 12 * scale, (255, 255, 255, 255))

        elif f_idx == 2:
            # Exploding ceramic shards
            canvas.draw_rect(cx - 5 * scale, 3 * scale, 3 * scale, 2 * scale, fill=c_body)
            canvas.put_pixel(cx - 4 * scale, 3 * scale, c_band)
            canvas.draw_rect(cx + 3 * scale, 4 * scale, 3 * scale, 2 * scale, fill=c_body)
            canvas.draw_rect(cx - 6 * scale, 10 * scale, 3 * scale, 3 * scale, fill=c_body)
            canvas.draw_rect(cx + 3 * scale, 11 * scale, 3 * scale, 2 * scale, fill=c_body_dark)
            canvas.draw_circle(cx, 9 * scale, 2 * scale, fill=c_dust)
            canvas.put_pixel(cx - 2 * scale, 8 * scale, c_dust)
            canvas.put_pixel(cx + 2 * scale, 9 * scale, c_dust)

        elif f_idx == 3:
            # Shards on ground & smoke puff
            canvas.draw_rect(cx - 6 * scale, 13 * scale, 3 * scale, 2 * scale, fill=c_body)
            canvas.draw_rect(cx - 1 * scale, 14 * scale, 2 * scale, 1 * scale, fill=c_body)
            canvas.draw_rect(cx + 4 * scale, 13 * scale, 3 * scale, 2 * scale, fill=c_body_dark)
            canvas.draw_circle(cx, 6 * scale, 2 * scale, fill=(240, 245, 250, 160))
            canvas.put_pixel(cx + 2 * scale, 4 * scale, (240, 245, 250, 120))

        canvas.add_outline(c_outline)
        proj.add_animation_frame(duration_ms=100, layer_images={f"Pot_{pot_type}": canvas.image})

    proj.add_tag("idle", 0, 0)
    proj.add_tag("shatter", 0, 3)
    return proj


# ==============================================================================
# 5. ENVIRONMENT PROPS (TORCH, LANTERN, SHADOW ORB)
# ==============================================================================

def build_animated_torch_project(size: int = 16) -> AsepriteProject:
    """Build a four-frame dungeon torch with a looping flame."""
    _validate_size(size)
    project = AsepriteProject(size, size)
    scale = size // 16
    mid_x = size // 2
    wood = hex_to_rgba("#854c30")
    metal = hex_to_rgba("#4e4a4e")
    outline = hex_to_rgba("#140c1c")
    fire_core = hex_to_rgba("#fff1e8")
    fire_yellow = hex_to_rgba("#fee761")
    fire_orange = hex_to_rgba("#f77622")
    fire_red = hex_to_rgba("#e43b44")
    flame_offsets = [
        [(0, 0), (-1, -1), (0, -2), (1, -1)],
        [(-1, 0), (0, -1), (1, -2), (0, -3)],
        [(1, 0), (0, -1), (-1, -2), (0, -3)],
        [(0, 0), (1, -1), (0, -2), (-1, -1)],
    ]
    for offsets in flame_offsets:
        canvas = PixelCanvas(size, size)
        canvas.draw_rect(mid_x - scale, 9 * scale, 2 * scale, 6 * scale, fill=wood)
        canvas.draw_rect(mid_x - 2 * scale, 8 * scale, 4 * scale, 2 * scale, fill=metal)
        flame_base_y = 7 * scale
        canvas.draw_circle(mid_x, flame_base_y - scale, 3 * scale, fill=fire_red)
        canvas.draw_circle(mid_x + offsets[0][0] * scale, flame_base_y - 2 * scale, 2 * scale, fill=fire_orange)
        canvas.draw_circle(mid_x + offsets[1][0] * scale, flame_base_y - 3 * scale, scale, fill=fire_yellow)
        canvas.put_pixel(mid_x + offsets[2][0] * scale, flame_base_y - 4 * scale, fire_core)
        canvas.add_outline(outline)
        project.add_animation_frame(duration_ms=100, layer_images={"Torch": canvas.image})
    project.add_tag("burn", 0, 3)
    return project


def build_animated_radiant_lantern(size: int = 16) -> AsepriteProject:
    """
    Builds a 4-frame animated sacred radiant lantern.
    Produces a glowing holy flame with pulsating light rays.
    """
    _validate_size(size)
    project = AsepriteProject(size, size)
    scale = size // 16
    mid_x = size // 2

    brass = hex_to_rgba("#d4a037")
    brass_dark = hex_to_rgba("#7a5214")
    glass_rim = hex_to_rgba("#ffffff")
    outline = hex_to_rgba("#241402")

    glow_colors = [
        (hex_to_rgba("#ffffff"), hex_to_rgba("#fff2a3"), hex_to_rgba("#ffd166")),
        (hex_to_rgba("#ffffff"), hex_to_rgba("#fff8cc"), hex_to_rgba("#ffe599")),
        (hex_to_rgba("#ffffff"), hex_to_rgba("#ffee88"), hex_to_rgba("#f1b04c")),
        (hex_to_rgba("#ffffff"), hex_to_rgba("#fff5b8"), hex_to_rgba("#ffd166")),
    ]

    for f_idx in range(4):
        canvas = PixelCanvas(size, size)
        c_core, c_mid, c_outer = glow_colors[f_idx]

        canvas.draw_rect(mid_x - 1 * scale, 1 * scale, 2 * scale, 2 * scale, fill=brass)
        canvas.draw_rect(mid_x - 3 * scale, 3 * scale, 6 * scale, 2 * scale, fill=brass)
        canvas.draw_rect(mid_x - 3 * scale, 5 * scale, 6 * scale, 6 * scale, fill=brass_dark)

        pulse_r = (2 if f_idx in (1, 2) else 1) * scale
        canvas.draw_circle(mid_x, 8 * scale, pulse_r + scale, fill=c_outer)
        canvas.draw_circle(mid_x, 8 * scale, pulse_r, fill=c_mid)
        canvas.put_pixel(mid_x, 8 * scale, c_core)
        canvas.put_pixel(mid_x - 2 * scale, 5 * scale, glass_rim)
        canvas.draw_rect(mid_x - 3 * scale, 11 * scale, 6 * scale, 2 * scale, fill=brass)

        if f_idx in (1, 2):
            canvas.put_pixel(mid_x - 5 * scale, 8 * scale, c_mid)
            canvas.put_pixel(mid_x + 4 * scale, 8 * scale, c_mid)
            canvas.put_pixel(mid_x, 3 * scale, c_mid)
            canvas.put_pixel(mid_x, 13 * scale, c_mid)

        canvas.add_outline(outline)
        project.add_animation_frame(duration_ms=120, layer_images={"Radiant_Lantern": canvas.image})

    project.add_tag("glow", 0, 3)
    return project


def build_animated_shadow_orb(size: int = 16) -> AsepriteProject:
    """
    Builds a 4-frame animated floating eldritch shadow orb.
    Produces orbiting void smoke tendrils and a pulsing dark core.
    """
    _validate_size(size)
    project = AsepriteProject(size, size)
    scale = max(1, size // 16)
    mid_x = size // 2
    mid_y = size // 2

    void_black = hex_to_rgba("#080012")
    void_dark = hex_to_rgba("#1c0336")
    void_violet = hex_to_rgba("#7b2cbf")
    void_pink = hex_to_rgba("#df8aff")
    outline = hex_to_rgba("#000000")

    tendril_offsets = [
        [(-3, -2), (3, 2), (-2, 3), (2, -3)],
        [(-2, -3), (2, 3), (-3, 2), (3, -2)],
        [(2, -3), (-2, 3), (3, 2), (-3, -2)],
        [(3, -2), (-3, 2), (2, 3), (-2, -3)],
    ]

    for f_idx in range(4):
        canvas = PixelCanvas(size, size)
        offs = tendril_offsets[f_idx]

        aura_r = (4 if f_idx % 2 == 1 else 3) * scale
        canvas.draw_circle(mid_x, mid_y, aura_r + scale, fill=void_dark)
        canvas.draw_circle(mid_x, mid_y, 3 * scale, fill=void_black)

        for ox, oy in offs:
            tx = mid_x + ox * scale
            ty = mid_y + oy * scale
            canvas.draw_rect(tx, ty, scale, scale, fill=void_violet)

        canvas.put_pixel(mid_x, mid_y, void_pink if f_idx == 1 else void_violet)

        canvas.add_outline(outline)
        project.add_animation_frame(duration_ms=120, layer_images={"Shadow_Orb": canvas.image})

    project.add_tag("pulse", 0, 3)
    return project
