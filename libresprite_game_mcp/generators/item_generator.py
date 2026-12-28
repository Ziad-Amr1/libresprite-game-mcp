"""
Pixel-art game items, weapons, potions, icons and animated props.
"""
from __future__ import annotations

from PIL import Image

from libresprite_game_mcp.core.palettes import hex_to_rgba
from libresprite_game_mcp.core.pixel_art_ops import PixelCanvas
from libresprite_game_mcp.core.aseprite_file import AsepriteProject


def _validate_size(size: int) -> int:
    if isinstance(size, bool) or not isinstance(size, int) or size < 16 or size > 256 or size % 16:
        raise ValueError("size must be a multiple of 16 between 16 and 256.")
    return size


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


def generate_potion_icon(size: int = 16, potion_type: str = "health") -> Image.Image:
    """Generate a potion flask with a liquid variant."""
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
    canvas.draw_rect(mid_x - scale, 2 * scale, 2 * scale, 2 * scale, fill=cork)
    canvas.draw_rect(mid_x - scale, 4 * scale, 2 * scale, 3 * scale, fill=glass_rim)
    flask_r, flask_cy = 4 * scale, 10 * scale
    canvas.draw_circle(mid_x, flask_cy, flask_r, fill=liquid_main)
    canvas.draw_line(mid_x - 3 * scale, flask_cy - scale, mid_x + 3 * scale, flask_cy - scale, liquid_light)
    canvas.put_pixel(mid_x - scale, flask_cy + scale, liquid_light)
    canvas.put_pixel(mid_x + scale, flask_cy + 2 * scale, liquid_light)
    canvas.put_pixel(mid_x - 2 * scale, flask_cy - 2 * scale, (255, 255, 255, 220))
    canvas.put_pixel(mid_x - 3 * scale, flask_cy - scale, (255, 255, 255, 220))
    canvas.add_outline(outline)
    return canvas.image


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


def build_animated_coin_project(size: int = 16) -> AsepriteProject:
    """Build a four-frame coin spin animation."""
    _validate_size(size)
    project = AsepriteProject(size, size)
    scale = size // 16
    mid_x = size // 2
    cy = size // 2
    gold_base = hex_to_rgba("#df7126")
    gold_mid = hex_to_rgba("#fbf236")
    gold_high = hex_to_rgba("#ffffff")
    outline = hex_to_rgba("#524b24")
    for radius_x in [4, 3, 1, 3]:
        canvas = PixelCanvas(size, size)
        rx, ry = radius_x * scale, 4 * scale
        canvas.draw.ellipse([mid_x - rx, cy - ry, mid_x + rx, cy + ry], fill=gold_base, outline=outline)
        if rx > scale:
            canvas.draw.ellipse(
                [mid_x - rx + scale, cy - ry + scale, mid_x + rx - scale, cy + ry - scale],
                fill=gold_mid,
            )
            canvas.put_pixel(mid_x - rx + scale, cy - scale, gold_high)
        project.add_animation_frame(duration_ms=100, layer_images={"Coin": canvas.image})
    project.add_tag("spin", 0, 3)
    return project
