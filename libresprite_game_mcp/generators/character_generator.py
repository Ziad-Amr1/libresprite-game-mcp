"""
Procedural pixel-art character and animation generator.

The output is a layered Aseprite project. When a palette is requested, every
generated layer is quantized to that palette before the project is assembled.
"""
from __future__ import annotations

from typing import Dict, Optional
from PIL import Image

from libresprite_game_mcp.core.palettes import GamePalette, hex_to_rgba
from libresprite_game_mcp.core.pixel_art_ops import PixelCanvas
from libresprite_game_mcp.core.aseprite_file import AsepriteProject


class CharacterStyle:
    """Color styling for character parts."""

    def __init__(
        self,
        skin: str = "#d2aa99",
        skin_shadow: str = "#854c30",
        hair: str = "#442434",
        shirt: str = "#597dce",
        shirt_shadow: str = "#30346d",
        pants: str = "#4e4a4e",
        pants_shadow: str = "#140c1c",
        outline: str = "#140c1c",
        eyes: str = "#140c1c",
        weapon: str = "#8595a1",
        weapon_hilt: str = "#d27d2c",
    ):
        self.skin = hex_to_rgba(skin)
        self.skin_shadow = hex_to_rgba(skin_shadow)
        self.hair = hex_to_rgba(hair)
        self.shirt = hex_to_rgba(shirt)
        self.shirt_shadow = hex_to_rgba(shirt_shadow)
        self.pants = hex_to_rgba(pants)
        self.pants_shadow = hex_to_rgba(pants_shadow)
        self.outline = hex_to_rgba(outline)
        self.eyes = hex_to_rgba(eyes)
        self.weapon = hex_to_rgba(weapon)
        self.weapon_hilt = hex_to_rgba(weapon_hilt)


def generate_character_frame(
    width: int = 16,
    height: int = 16,
    style: Optional[CharacterStyle] = None,
    action: str = "idle",
    frame_step: int = 0,
    direction: str = "down",
) -> Dict[str, Image.Image]:
    """Render one layered frame. Directions: down, up, left and right."""
    if width < 16 or height < 16:
        raise ValueError("Character canvas dimensions must both be at least 16 pixels.")
    if direction not in {"down", "up", "left", "right"}:
        raise ValueError(f"Unsupported direction: {direction}")
    if action not in {"idle", "walk", "attack", "hurt"}:
        raise ValueError(f"Unsupported action: {action}")
    style = style or CharacterStyle()

    # Draw on a 16x16 logical grid, scaled uniformly and centered on either axis.
    scale = max(1, min(width, height) // 16)
    origin_x = (width - 16 * scale) // 2
    origin_y = (height - 16 * scale) // 2
    mid_x = origin_x + 8 * scale

    canvas_shadow = PixelCanvas(width, height)
    canvas_body = PixelCanvas(width, height)
    canvas_clothes = PixelCanvas(width, height)
    canvas_gear = PixelCanvas(width, height)

    bob_y = 0
    leg_l_offset = 0
    leg_r_offset = 0
    weapon_thrust = 0

    if action == "idle":
        bob_y = 1 if frame_step % 2 else 0
    elif action == "walk":
        step = frame_step % 4
        if step == 0:
            leg_l_offset, leg_r_offset, bob_y = -1, 1, 1
        elif step == 2:
            leg_l_offset, leg_r_offset, bob_y = 1, -1, 1
    elif action == "attack":
        weapon_thrust = (-1, 3, 1)[frame_step % 3]
        bob_y = 1 if frame_step % 3 == 1 else 0
    elif action == "hurt":
        bob_y = 1
        mid_x -= scale

    shadow_y = origin_y + 14 * scale
    canvas_shadow.draw.ellipse(
        [mid_x - 4 * scale, shadow_y, mid_x + 3 * scale, shadow_y + scale],
        fill=(0, 0, 0, 110),
    )

    head_y = origin_y + (3 + bob_y) * scale
    torso_y = head_y + 4 * scale
    torso_h = 4 * scale
    legs_y = torso_y + torso_h
    legs_h = 3 * scale

    canvas_clothes.draw_rect(
        mid_x - 3 * scale, legs_y, 2 * scale, max(scale, (3 + leg_l_offset) * scale),
        fill=style.pants, outline=style.pants_shadow,
    )
    canvas_clothes.draw_rect(
        mid_x + scale, legs_y, 2 * scale, max(scale, (3 + leg_r_offset) * scale),
        fill=style.pants, outline=style.pants_shadow,
    )
    canvas_clothes.draw_rect(
        mid_x - 3 * scale, torso_y, 6 * scale, torso_h,
        fill=style.shirt, outline=style.shirt_shadow,
    )

    canvas_body.draw_rect(
        mid_x - 4 * scale, torso_y + scale, scale, 3 * scale,
        fill=style.skin, outline=style.skin_shadow,
    )
    canvas_body.draw_rect(
        mid_x + 3 * scale, torso_y + scale, scale, 3 * scale,
        fill=style.skin, outline=style.skin_shadow,
    )
    canvas_body.draw_rect(
        mid_x - 3 * scale, head_y, 6 * scale, 5 * scale,
        fill=style.skin, outline=style.outline,
    )
    canvas_clothes.draw_rect(
        mid_x - 3 * scale, head_y - scale, 6 * scale, 2 * scale,
        fill=style.hair,
    )

    if direction == "down":
        canvas_body.put_pixel(mid_x - 2 * scale, head_y + 2 * scale, style.eyes)
        canvas_body.put_pixel(mid_x + scale, head_y + 2 * scale, style.eyes)
    elif direction == "left":
        canvas_body.put_pixel(mid_x - 2 * scale, head_y + 2 * scale, style.eyes)
    elif direction == "right":
        canvas_body.put_pixel(mid_x + scale, head_y + 2 * scale, style.eyes)
    else:
        canvas_clothes.draw_rect(
            mid_x - 3 * scale, head_y, 6 * scale, 3 * scale,
            fill=style.hair,
        )

    if direction in ("down", "right"):
        wx = mid_x + (4 + weapon_thrust) * scale
        wy = torso_y + scale
        canvas_gear.draw_line(wx, wy - 3 * scale, wx, wy + 2 * scale, style.weapon)
        canvas_gear.draw_line(wx - scale, wy, wx + scale, wy, style.weapon_hilt)

    return {
        "Shadow": canvas_shadow.image,
        "Body": canvas_body.image,
        "Clothes": canvas_clothes.image,
        "Gear": canvas_gear.image,
    }


def build_animated_character_project(
    width: int = 16,
    height: int = 16,
    style: Optional[CharacterStyle] = None,
    palette_name: Optional[str] = None,
    direction: str = "down",
) -> AsepriteProject:
    """
    Build Idle, Walk, Attack and Hurt sequences with layer separation and tags.

    palette_name is applied to generated pixels (it was previously accepted but
    ignored). Pass None to preserve exact custom colors.
    """
    if width < 16 or height < 16 or width > 256 or height > 256:
        raise ValueError("Character width and height must be between 16 and 256 pixels.")
    if width % 16 != 0 or height % 16 != 0:
        raise ValueError("Character width and height must be multiples of 16.")
    if direction not in {"down", "up", "left", "right"}:
        raise ValueError("direction must be down, up, left or right.")
    palette = GamePalette.from_name(palette_name) if palette_name else None

    project = AsepriteProject(width, height)
    style = style or CharacterStyle()
    project.set_layer_name(project.sprite.layers[0].name, "Shadow")
    project.add_layer("Body")
    project.add_layer("Clothes")
    project.add_layer("Gear")

    frame_cursor = 0
    sequences = (("idle", 2, 300), ("walk", 4, 120), ("attack", 3, 100), ("hurt", 2, 150))

    for action, frame_count, duration_ms in sequences:
        tag_start = frame_cursor
        for frame_index in range(frame_count):
            layers = generate_character_frame(
                width, height, style, action, frame_index, direction=direction
            )
            if palette:
                for layer_name, image in layers.items():
                    canvas = PixelCanvas.from_image(image)
                    canvas.quantize_to_palette(palette)
                    layers[layer_name] = canvas.image
            project.add_animation_frame(duration_ms=duration_ms, layer_images=layers)
            frame_cursor += 1
        project.add_tag(action, tag_start, frame_cursor - 1)

    return project
