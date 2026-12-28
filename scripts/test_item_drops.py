"""
Comprehensive test script for items, drops, containers, weapons, and consumables.
"""
from pathlib import Path
from PIL import Image

from libresprite_game_mcp.core.aseprite_file import AsepriteProject
from libresprite_game_mcp.core.palettes import hex_to_rgba
from libresprite_game_mcp.core.pixel_art_ops import PixelCanvas
from libresprite_game_mcp.exporters.game_export import (
    export_animated_gif,
    export_sprite_sheet_native,
    export_godot_spriteframes,
)

out_dir = Path("test_tmp/items_test")
out_dir.mkdir(parents=True, exist_ok=True)


# 1. Shards
def build_shard(element="radiant", size=16):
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
        # Ground shadow
        shadow_alpha = 90 - abs(dy_units) * 20
        shadow_col = (10, 10, 15, shadow_alpha)
        sw = (4 - abs(dy_units)) * scale
        canvas.draw.ellipse([cx - sw, (size - 2) * scale, cx + sw, (size - 1) * scale], fill=shadow_col)

        y_top = cy - 5 * scale + dy
        y_bot = cy + 5 * scale + dy
        y_mid = cy + dy

        # Left facet
        canvas.draw.polygon(
            [(cx, y_top), (cx - 3 * scale, y_mid), (cx, y_bot)],
            fill=pal["light"]
        )
        # Right facet
        canvas.draw.polygon(
            [(cx, y_top), (cx + 3 * scale, y_mid), (cx, y_bot)],
            fill=pal["mid"]
        )
        # Spine highlight
        canvas.draw_line(cx, y_top + scale, cx, y_bot - scale, pal["high"])
        canvas.put_pixel(cx + 1 * scale, y_bot - 1 * scale, pal["dark"])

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


# 2. Vitality Heart Pickup
def build_heart_pickup(size=16):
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

        # Heart pulse expansion on frame 1
        pulse = 1 * scale if f_idx == 1 else 0

        # Heart shape: 2 circles at top + triangle tapering down
        top_y = cy - 3 * scale + dy - pulse
        bot_y = cy + 4 * scale + dy + pulse

        # Left lobe
        canvas.draw_circle(cx - 2 * scale, top_y + 2 * scale, 2 * scale + pulse, fill=c_red)
        # Right lobe
        canvas.draw_circle(cx + 2 * scale, top_y + 2 * scale, 2 * scale + pulse, fill=c_dark)
        # Bottom taper
        canvas.draw.polygon(
            [(cx - 4 * scale - pulse, top_y + 2 * scale),
             (cx + 4 * scale + pulse, top_y + 2 * scale),
             (cx, bot_y)],
            fill=c_red
        )
        # Shading on right side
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


# 3. Key Pickup
def build_key_pickup(size=16, key_type="golden"):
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

        # Ground shadow
        sw = (3 - abs(dy_units)) * scale
        canvas.draw.ellipse([cx - sw, (size - 2) * scale, cx + sw, (size - 1) * scale], fill=(10, 10, 15, 70))

        # Key bow (ring at top)
        bow_cy = cy - 3 * scale + dy
        canvas.draw_circle(cx, bow_cy, 3 * scale, fill=c_mid)
        # Inner hole
        canvas.put_pixel(cx, bow_cy, (0, 0, 0, 0))

        # Stem (shaft)
        stem_y0 = bow_cy + 3 * scale
        stem_y1 = cy + 5 * scale + dy
        canvas.draw_line(cx, stem_y0, cx, stem_y1, c_mid)
        canvas.draw_line(cx - 1 * scale, stem_y0, cx - 1 * scale, stem_y1, c_dark)

        # Bit (teeth pointing right)
        canvas.draw_line(cx, stem_y1 - 2 * scale, cx + 2 * scale, stem_y1 - 2 * scale, c_mid)
        canvas.draw_line(cx, stem_y1, cx + 3 * scale, stem_y1, c_mid)

        # Specular glint travel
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


# 4. Faceted Gem Drop
def build_gem_drop(size=16, gem_type="ruby"):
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

        # Ground shadow
        sw = (4 - abs(dy_units)) * scale
        canvas.draw.ellipse([cx - sw, (size - 2) * scale, cx + sw, (size - 1) * scale], fill=(10, 10, 15, 75))

        y_top = cy - 3 * scale + dy
        y_girdle = cy + dy
        y_point = cy + 5 * scale + dy

        # Top table facet (flat top)
        canvas.draw.polygon(
            [(cx - 2 * scale, y_top), (cx + 2 * scale, y_top),
             (cx + 4 * scale, y_girdle), (cx - 4 * scale, y_girdle)],
            fill=c_mid
        )
        # Upper left facet (brightest)
        canvas.draw.polygon(
            [(cx - 2 * scale, y_top), (cx, y_top), (cx - 1 * scale, y_girdle), (cx - 4 * scale, y_girdle)],
            fill=c_light
        )
        # Pavilion (bottom triangle)
        canvas.draw.polygon(
            [(cx - 4 * scale, y_girdle), (cx, y_girdle), (cx, y_point)],
            fill=c_mid
        )
        canvas.draw.polygon(
            [(cx, y_girdle), (cx + 4 * scale, y_girdle), (cx, y_point)],
            fill=c_dark
        )
        # Table top edge highlight
        canvas.draw_line(cx - 2 * scale, y_top, cx + 1 * scale, y_top, c_high)

        # Specular twinkle
        if f_idx == 1:
            canvas.put_pixel(cx - 3 * scale, y_top, c_high)
            canvas.put_pixel(cx - 4 * scale, y_top - 1 * scale, c_high)
        elif f_idx == 2:
            canvas.put_pixel(cx + 2 * scale, y_girdle, c_high)

        canvas.add_outline(c_outline)
        proj.add_animation_frame(duration_ms=120, layer_images={f"Gem_{gem_type}": canvas.image})

    proj.add_tag("glimmer", 0, 3)
    return proj


# 5. Interactive Treasure Chest (Closed & Opening)
def build_chest_project(size=16, chest_type="wood_gold"):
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

    # 4 frames:
    # Frame 0: Closed idle
    # Frame 1: Unlock & lid raises 2px, light peeks out
    # Frame 2: Lid flings back 45 deg, light burst
    # Frame 3: Lid fully open against back, sparkling heap of gold and gems!

    for f_idx in range(4):
        canvas = PixelCanvas(size, size)
        # Ground shadow
        canvas.draw.ellipse([cx - 6 * scale, 13 * scale, cx + 6 * scale, 15 * scale], fill=(10, 10, 15, 90))

        # Chest base body (y = 8..13)
        base_x0 = cx - 6 * scale
        base_x1 = cx + 5 * scale
        base_y0 = 8 * scale
        base_y1 = 13 * scale
        canvas.draw_rect(base_x0, base_y0, 12 * scale, 6 * scale, fill=c_body)
        # Bottom shadow line
        canvas.draw_line(base_x0, base_y1, base_x1, base_y1, c_body_dark)

        # Base metal corner brackets
        canvas.draw_rect(base_x0, base_y0, 2 * scale, 6 * scale, fill=c_trim)
        canvas.draw_rect(base_x1 - 1 * scale, base_y0, 2 * scale, 6 * scale, fill=c_trim_dark)

        if f_idx == 0:
            # Frame 0: Closed lid (y = 4..8)
            lid_y0 = 4 * scale
            lid_h = 4 * scale
            canvas.draw_rect(base_x0, lid_y0, 12 * scale, lid_h, fill=c_body)
            # Lid curve top
            canvas.draw_line(base_x0 + 1 * scale, lid_y0, base_x1 - 1 * scale, lid_y0, c_body)
            # Metal bands across lid
            canvas.draw_rect(base_x0, lid_y0, 2 * scale, lid_h, fill=c_trim)
            canvas.draw_rect(base_x1 - 1 * scale, lid_y0, 2 * scale, lid_h, fill=c_trim_dark)
            # Center lock clasp
            canvas.draw_rect(cx - 1 * scale, 7 * scale, 2 * scale, 3 * scale, fill=c_trim)
            canvas.put_pixel(cx, 8 * scale, c_outline)

        elif f_idx == 1:
            # Frame 1: Unlocked, lid raised 2px
            lid_y0 = 2 * scale
            lid_h = 4 * scale
            canvas.draw_rect(base_x0, lid_y0, 12 * scale, lid_h, fill=c_body)
            canvas.draw_rect(base_x0, lid_y0, 2 * scale, lid_h, fill=c_trim)
            canvas.draw_rect(base_x1 - 1 * scale, lid_y0, 2 * scale, lid_h, fill=c_trim_dark)
            # Golden light crack
            canvas.draw_line(base_x0 + 2 * scale, 7 * scale, base_x1 - 2 * scale, 7 * scale, c_loot)
            # Clasp unlatched
            canvas.draw_rect(cx - 1 * scale, 5 * scale, 2 * scale, 2 * scale, fill=c_trim)

        elif f_idx == 2:
            # Frame 2: Lid flung open upward, light rays bursting
            # Open cavity interior
            canvas.draw_rect(base_x0 + 1 * scale, base_y0, 10 * scale, 3 * scale, fill=c_body_dark)
            # Light burst rays
            for ray_x in range(cx - 4 * scale, cx + 5 * scale, 2 * scale):
                canvas.draw_line(ray_x, base_y0, ray_x, 1 * scale, c_loot)
            # Open lid tilted up at back
            canvas.draw_rect(base_x0, 1 * scale, 12 * scale, 3 * scale, fill=c_body_dark)
            canvas.draw_rect(base_x0, 1 * scale, 2 * scale, 3 * scale, fill=c_trim)

        elif f_idx == 3:
            # Frame 3: Fully open, gold coins and gems heap!
            # Lid resting behind
            canvas.draw_rect(base_x0, 2 * scale, 12 * scale, 3 * scale, fill=c_body_dark)
            canvas.draw_rect(base_x0, 2 * scale, 2 * scale, 3 * scale, fill=c_trim)
            # Interior back wall
            canvas.draw_rect(base_x0 + 2 * scale, 5 * scale, 8 * scale, 3 * scale, fill=hex_to_rgba("#381c00"))
            # Heaped treasures
            canvas.draw_rect(base_x0 + 2 * scale, 7 * scale, 8 * scale, 3 * scale, fill=gold_coin)
            canvas.put_pixel(cx - 2 * scale, 7 * scale, ruby_gem)
            canvas.put_pixel(cx + 2 * scale, 8 * scale, hex_to_rgba("#38bdf8"))
            canvas.put_pixel(cx, 7 * scale, hex_to_rgba("#ffffff"))
            # Sparkles rising
            canvas.put_pixel(cx - 3 * scale, 3 * scale, c_loot)
            canvas.put_pixel(cx + 3 * scale, 4 * scale, c_loot)

        canvas.add_outline(c_outline)
        proj.add_animation_frame(duration_ms=140, layer_images={f"Chest_{chest_type}": canvas.image})

    proj.add_tag("idle", 0, 0)
    proj.add_tag("open", 0, 3)
    return proj


# 6. Breakable Pot (Idle & Shatter)
def build_pot_break_project(size=16, pot_type="terracotta"):
    proj = AsepriteProject(size, size)
    scale = max(1, size // 16)
    cx = size // 2
    cy = (size // 2)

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

    # 4 frames:
    # 0: Idle intact pot
    # 1: Impact crack
    # 2: Exploding shards flying outward
    # 3: Grounded shards & dissipating smoke

    for f_idx in range(4):
        canvas = PixelCanvas(size, size)

        if f_idx == 0:
            # Ground shadow
            canvas.draw.ellipse([cx - 4 * scale, 14 * scale, cx + 4 * scale, 15 * scale], fill=(15, 5, 5, 80))
            # Round belly (cx, 10)
            canvas.draw_circle(cx, 10 * scale, 4 * scale, fill=c_body)
            # Neck & flared rim
            canvas.draw_rect(cx - 2 * scale, 5 * scale, 4 * scale, 2 * scale, fill=c_body)
            canvas.draw_line(cx - 3 * scale, 5 * scale, cx + 3 * scale, 5 * scale, c_band)
            # Decorative belly band
            canvas.draw_line(cx - 3 * scale, 10 * scale, cx + 3 * scale, 10 * scale, c_band)
            # Shading on right
            canvas.draw_line(cx + 2 * scale, 8 * scale, cx + 2 * scale, 12 * scale, c_body_dark)

        elif f_idx == 1:
            # Impact crack
            canvas.draw.ellipse([cx - 4 * scale, 14 * scale, cx + 4 * scale, 15 * scale], fill=(15, 5, 5, 80))
            canvas.draw_circle(cx, 10 * scale, 4 * scale, fill=c_body)
            canvas.draw_rect(cx - 2 * scale, 5 * scale, 4 * scale, 2 * scale, fill=c_body)
            canvas.draw_line(cx - 3 * scale, 5 * scale, cx + 3 * scale, 5 * scale, c_band)
            # White impact flash & crack
            canvas.draw_line(cx, 6 * scale, cx - 1 * scale, 9 * scale, (255, 255, 255, 255))
            canvas.draw_line(cx - 1 * scale, 9 * scale, cx + 2 * scale, 12 * scale, (255, 255, 255, 255))

        elif f_idx == 2:
            # 4 Flying shards
            # Shard 1 (neck/rim top-left): (-3, -3)
            canvas.draw_rect(cx - 5 * scale, 3 * scale, 3 * scale, 2 * scale, fill=c_body)
            canvas.put_pixel(cx - 4 * scale, 3 * scale, c_band)
            # Shard 2 (top-right): (+4, -2)
            canvas.draw_rect(cx + 3 * scale, 4 * scale, 3 * scale, 2 * scale, fill=c_body)
            # Shard 3 (belly left): (-4, +1)
            canvas.draw_rect(cx - 6 * scale, 10 * scale, 3 * scale, 3 * scale, fill=c_body)
            # Shard 4 (belly right): (+4, +2)
            canvas.draw_rect(cx + 3 * scale, 11 * scale, 3 * scale, 2 * scale, fill=c_body_dark)
            # Center dust puff
            canvas.draw_circle(cx, 9 * scale, 2 * scale, fill=c_dust)
            canvas.put_pixel(cx - 2 * scale, 8 * scale, c_dust)
            canvas.put_pixel(cx + 2 * scale, 9 * scale, c_dust)

        elif f_idx == 3:
            # Shards on ground
            canvas.draw_rect(cx - 6 * scale, 13 * scale, 3 * scale, 2 * scale, fill=c_body)
            canvas.draw_rect(cx - 1 * scale, 14 * scale, 2 * scale, 1 * scale, fill=c_body)
            canvas.draw_rect(cx + 4 * scale, 13 * scale, 3 * scale, 2 * scale, fill=c_body_dark)
            # Smoke clouds drifting up
            canvas.draw_circle(cx, 6 * scale, 2 * scale, fill=(240, 245, 250, 160))
            canvas.put_pixel(cx + 2 * scale, 4 * scale, (240, 245, 250, 120))

        canvas.add_outline(c_outline)
        proj.add_animation_frame(duration_ms=100, layer_images={f"Pot_{pot_type}": canvas.image})

    proj.add_tag("idle", 0, 0)
    proj.add_tag("shatter", 0, 3)
    return proj


# Execute tests
p_heart = build_heart_pickup()
export_animated_gif(p_heart, out_dir / "heart_pickup.gif", scale=4)

p_key = build_key_pickup(key_type="golden")
export_animated_gif(p_key, out_dir / "key_golden.gif", scale=4)
p_skey = build_key_pickup(key_type="skeleton")
export_animated_gif(p_skey, out_dir / "key_skeleton.gif", scale=4)

p_ruby = build_gem_drop(gem_type="ruby")
export_animated_gif(p_ruby, out_dir / "gem_ruby.gif", scale=4)

p_chest = build_chest_project(chest_type="wood_gold")
export_animated_gif(p_chest, out_dir / "chest_wood_gold.gif", scale=4)

p_pot = build_pot_break_project(pot_type="terracotta")
export_animated_gif(p_pot, out_dir / "pot_terracotta.gif", scale=4)

print("All animated pickups and containers built successfully!")


# 7. Weapons
def generate_weapon_icon(weapon_type="radiant_sword", size=16) -> Image.Image:
    canvas = PixelCanvas(size, size)
    scale = max(1, size // 16)
    cx = size // 2
    cy = size // 2

    if weapon_type == "radiant_sword":
        c_gold = hex_to_rgba("#facc15")
        c_gold_dark = hex_to_rgba("#b45309")
        c_blade_high = hex_to_rgba("#ffffff")
        c_blade_edge = hex_to_rgba("#fef08a")
        c_gem = hex_to_rgba("#ef4444")
        c_outline = hex_to_rgba("#451a03")

        # Pommel (2, 13)
        canvas.draw_circle(2 * scale, (size - 3) * scale, 1 * scale, fill=c_gold)
        # Grip (3, 12) to (5, 10)
        for i in range(3, 6):
            canvas.put_pixel(i * scale, (size - 1 - i) * scale, c_gold_dark)
        # Crossguard wings (perpendicular at 5, 10)
        canvas.put_pixel(4 * scale, (size - 1 - 6) * scale, c_gold)
        canvas.put_pixel(6 * scale, (size - 1 - 4) * scale, c_gold)
        canvas.put_pixel(5 * scale, (size - 1 - 5) * scale, c_gem)
        # Blade (6, 9) to (size-2, 1)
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
        # Serration tips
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
        # Tip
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
        # Gold prongs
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
        # Arrow
        canvas.draw_line(5 * scale, 11 * scale, 11 * scale, 5 * scale, c_wood)
        canvas.put_pixel(12 * scale, 4 * scale, c_iron)
        canvas.put_pixel(4 * scale, 12 * scale, c_feather)
        canvas.add_outline(c_outline)

    else:  # iron_broadsword
        c_steel = hex_to_rgba("#94a3b8")
        c_steel_high = hex_to_rgba("#f1f5f9")
        c_brass = hex_to_rgba("#ca8a04")
        c_grip = hex_to_rgba("#7f1d1d")
        c_outline = hex_to_rgba("#0f172a")

        canvas.draw_circle(2 * scale, 13 * scale, 1 * scale, fill=c_brass)
        canvas.draw_line(3 * scale, 12 * scale, 5 * scale, 10 * scale, c_grip)
        # Guard
        canvas.draw_line(4 * scale, 8 * scale, 7 * scale, 11 * scale, c_brass)
        # Double edge blade
        for i in range(6, size - 2):
            bx = i * scale
            by = (size - 1 - i) * scale
            canvas.put_pixel(bx, by, c_steel)
            canvas.put_pixel(bx, by - 1 * scale, c_steel_high)
        canvas.put_pixel((size - 2) * scale, 1 * scale, c_steel_high)
        canvas.add_outline(c_outline)

    return canvas.image


# 8. Armor & Shields
def generate_armor_icon(armor_type="radiant_shield", size=16) -> Image.Image:
    canvas = PixelCanvas(size, size)
    scale = max(1, size // 16)
    cx = size // 2
    cy = size // 2

    if armor_type == "radiant_shield":
        c_white = hex_to_rgba("#f8fafc")
        c_gold = hex_to_rgba("#facc15")
        c_gold_dark = hex_to_rgba("#b45309")
        c_outline = hex_to_rgba("#1e293b")

        # Heater shield body
        canvas.draw.polygon(
            [(cx - 5 * scale, 3 * scale), (cx + 5 * scale, 3 * scale),
             (cx + 5 * scale, 9 * scale), (cx, 13 * scale), (cx - 5 * scale, 9 * scale)],
            fill=c_white
        )
        # Gold rim
        canvas.draw.polygon(
            [(cx - 5 * scale, 3 * scale), (cx + 5 * scale, 3 * scale),
             (cx + 5 * scale, 9 * scale), (cx, 13 * scale), (cx - 5 * scale, 9 * scale)],
            outline=c_gold
        )
        # Embossed Solar Cross in center
        canvas.draw_line(cx, 5 * scale, cx, 11 * scale, c_gold)
        canvas.draw_line(cx - 3 * scale, 7 * scale, cx + 3 * scale, 7 * scale, c_gold)
        canvas.put_pixel(cx, 7 * scale, hex_to_rgba("#ffffff"))
        canvas.add_outline(c_outline)

    elif armor_type == "void_barrier":
        c_dark = hex_to_rgba("#1e1b4b")
        c_mid = hex_to_rgba("#3b0764")
        c_purple = hex_to_rgba("#c084fc")
        c_outline = hex_to_rgba("#020617")

        canvas.draw.polygon(
            [(cx - 5 * scale, 3 * scale), (cx + 5 * scale, 3 * scale),
             (cx + 4 * scale, 10 * scale), (cx, 14 * scale), (cx - 4 * scale, 10 * scale)],
            fill=c_dark
        )
        # Runes
        canvas.draw_line(cx, 5 * scale, cx, 11 * scale, c_purple)
        canvas.draw_line(cx - 2 * scale, 6 * scale, cx + 2 * scale, 10 * scale, c_purple)
        canvas.add_outline(c_outline)

    else:  # iron_buckler
        c_steel = hex_to_rgba("#64748b")
        c_steel_high = hex_to_rgba("#cbd5e1")
        c_boss = hex_to_rgba("#94a3b8")
        c_outline = hex_to_rgba("#0f172a")

        canvas.draw_circle(cx, cy, 6 * scale, fill=c_steel)
        # Rivet ring
        canvas.draw_circle(cx, cy, 5 * scale, outline=c_steel_high)
        # Central boss
        canvas.draw_circle(cx, cy, 2 * scale, fill=c_boss)
        canvas.put_pixel(cx - 1 * scale, cy - 1 * scale, hex_to_rgba("#ffffff"))
        canvas.add_outline(c_outline)

    return canvas.image


# 9. Consumables
def generate_consumable_icon(consumable_type="health_potion", size=16) -> Image.Image:
    canvas = PixelCanvas(size, size)
    scale = max(1, size // 16)
    cx = size // 2
    cy = size // 2

    if "potion" in consumable_type:
        from libresprite_game_mcp.generators.item_generator import generate_potion_icon
        p_type = consumable_type.replace("_potion", "")
        return generate_potion_icon(size=size, potion_type=p_type)

    elif consumable_type == "elixir_dawn":
        c_gold = hex_to_rgba("#facc15")
        c_liquid = hex_to_rgba("#fef08a")
        c_glass = hex_to_rgba("#ffffff")
        c_cork = hex_to_rgba("#b45309")
        c_outline = hex_to_rgba("#451a03")

        # Cork
        canvas.draw_rect(cx - 1 * scale, 2 * scale, 2 * scale, 2 * scale, fill=c_cork)
        # Golden Amphora neck
        canvas.draw_rect(cx - 1 * scale, 4 * scale, 2 * scale, 3 * scale, fill=c_gold)
        # Amphora body
        canvas.draw_circle(cx, 10 * scale, 4 * scale, fill=c_liquid)
        # Wing handles
        canvas.put_pixel(cx - 4 * scale, 8 * scale, c_gold)
        canvas.put_pixel(cx - 4 * scale, 9 * scale, c_gold)
        canvas.put_pixel(cx + 4 * scale, 8 * scale, c_gold)
        canvas.put_pixel(cx + 4 * scale, 9 * scale, c_gold)
        # Holy radiance shine
        canvas.put_pixel(cx - 2 * scale, 8 * scale, c_glass)
        canvas.add_outline(c_outline)

    elif consumable_type == "void_draught":
        c_bottle = hex_to_rgba("#1e1b4b")
        c_liquid = hex_to_rgba("#7e22ce")
        c_smoke = hex_to_rgba("#c084fc")
        c_cork = hex_to_rgba("#4c0519")
        c_outline = hex_to_rgba("#020617")

        # Wisps of smoke curling out
        canvas.put_pixel(cx - 1 * scale, 1 * scale, c_smoke)
        canvas.put_pixel(cx + 1 * scale, 2 * scale, c_smoke)
        # Cork
        canvas.draw_rect(cx - 1 * scale, 3 * scale, 2 * scale, 2 * scale, fill=c_cork)
        # Square vial body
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

        # Stem & Leaf
        canvas.draw_line(cx, 3 * scale, cx, 5 * scale, c_stem)
        canvas.put_pixel(cx + 1 * scale, 3 * scale, c_leaf)
        canvas.put_pixel(cx + 2 * scale, 2 * scale, c_leaf)
        # Apple round body
        canvas.draw_circle(cx - 1 * scale, 9 * scale, 4 * scale, fill=c_main)
        canvas.draw_circle(cx + 1 * scale, 9 * scale, 4 * scale, fill=c_dark)
        canvas.put_pixel(cx - 2 * scale, 7 * scale, hex_to_rgba("#ffffff"))
        canvas.add_outline(c_outline)

    elif consumable_type == "glow_mushroom":
        c_cap = hex_to_rgba("#0284c7")
        c_glow = hex_to_rgba("#a5f3fc")
        c_stem = hex_to_rgba("#e2e8f0")
        c_outline = hex_to_rgba("#082f49")

        # Stem
        canvas.draw_rect(cx - 1 * scale, 9 * scale, 2 * scale, 5 * scale, fill=c_stem)
        # Cap
        canvas.draw.ellipse([cx - 5 * scale, 4 * scale, cx + 5 * scale, 10 * scale], fill=c_cap)
        # Glowing spots
        canvas.put_pixel(cx - 2 * scale, 6 * scale, c_glow)
        canvas.put_pixel(cx + 2 * scale, 6 * scale, c_glow)
        canvas.put_pixel(cx, 8 * scale, c_glow)
        canvas.add_outline(c_outline)

    else:  # ancient_scroll
        c_paper = hex_to_rgba("#fef3c7")
        c_paper_dark = hex_to_rgba("#d97706")
        c_ribbon = hex_to_rgba("#dc2626")
        c_outline = hex_to_rgba("#451a03")

        # Rolled parchment cylinders
        canvas.draw_rect(cx - 4 * scale, 4 * scale, 8 * scale, 8 * scale, fill=c_paper)
        canvas.draw_line(cx - 5 * scale, 4 * scale, cx - 5 * scale, 12 * scale, c_paper_dark)
        canvas.draw_line(cx + 4 * scale, 4 * scale, cx + 4 * scale, 12 * scale, c_paper_dark)
        # Red Ribbon & wax seal
        canvas.draw_line(cx, 4 * scale, cx, 12 * scale, c_ribbon)
        canvas.draw_circle(cx, 8 * scale, 1 * scale, fill=c_ribbon)
        canvas.put_pixel(cx, 8 * scale, hex_to_rgba("#ffd166"))
        canvas.add_outline(c_outline)

    return canvas.image

# Test weapons & gear
for w in ["radiant_sword", "void_dagger", "shadow_scythe", "starlight_staff", "hunter_bow", "iron_broadsword"]:
    img = generate_weapon_icon(w)
    img.save(out_dir / f"{w}.png")

for a in ["radiant_shield", "iron_buckler", "void_barrier"]:
    img = generate_armor_icon(a)
    img.save(out_dir / f"{a}.png")

for c in ["elixir_dawn", "void_draught", "cozy_apple", "golden_apple", "glow_mushroom", "ancient_scroll"]:
    img = generate_consumable_icon(c)
    img.save(out_dir / f"{c}.png")

print("All weapons, armor, and consumables generated successfully!")

# Test Godot 4 SpriteFrames export
p_test = build_shard("radiant")
sheet_res = export_sprite_sheet_native(p_test, out_dir / "shard_radiant_sheet.png", out_dir / "shard_radiant_sheet.json")
tres_path = export_godot_spriteframes(
    project=p_test,
    sheet_texture_res_path="res://shard_radiant_sheet.png",
    output_tres_path=out_dir / "shard_radiant.tres",
    frame_rects=sheet_res["frame_rects"],
    sheet_size=sheet_res["sheet_size"],
    fps=8.0,
)
print("Godot 4 export verified at:", tres_path)
