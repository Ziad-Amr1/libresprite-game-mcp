"""
Pixel art Game Title and Logo Maker.
Generates production-grade retro game title screens, typography, logos, and banners.

Features:
- Procedural bitmap typography engine with bold scalable pixel glyphs
- Multi-tone gradient face shading with top/left chiseled bevel highlights
- Stepped 3D drop-shadow extrusion with depth lighting
- Contrast outer silhouette inking for clean legibility against any background
- Handcrafted 4-point diamond twinkle glints
- Heraldic ornamental ribbon / banner for subtitles
- Distinct visual themes: Fantasy Gold, Cyberpunk Neon, Eldritch Gothic, Arcade Fire, Steel Chrome
- Multi-layer .aseprite project export and animated shining preview GIF
"""

from __future__ import annotations

import math
import random
from typing import Dict, List, Optional, Tuple, Any, Union
from pathlib import Path
from PIL import Image

from libresprite_game_mcp.core.palettes import RGBA, hex_to_rgba
from libresprite_game_mcp.core.pixel_art_ops import PixelCanvas
from libresprite_game_mcp.core.aseprite_file import AsepriteProject
from libresprite_game_mcp.exporters.game_export import export_animated_gif


# ============================================================================
# BITMAP FONT GLYPH DEFINITIONS (5x7 Bold Uppercase & 3x5 Subtitle)
# ============================================================================

FONT_5X7: Dict[str, List[str]] = {
    'A': [
        " 111 ",
        "1   1",
        "1   1",
        "11111",
        "1   1",
        "1   1",
        "1   1",
    ],
    'B': [
        "1111 ",
        "1   1",
        "1   1",
        "1111 ",
        "1   1",
        "1   1",
        "1111 ",
    ],
    'C': [
        " 1111",
        "1    ",
        "1    ",
        "1    ",
        "1    ",
        "1    ",
        " 1111",
    ],
    'D': [
        "1111 ",
        "1   1",
        "1   1",
        "1   1",
        "1   1",
        "1   1",
        "1111 ",
    ],
    'E': [
        "11111",
        "1    ",
        "1    ",
        "1111 ",
        "1    ",
        "1    ",
        "11111",
    ],
    'F': [
        "11111",
        "1    ",
        "1    ",
        "1111 ",
        "1    ",
        "1    ",
        "1    ",
    ],
    'G': [
        " 1111",
        "1    ",
        "1    ",
        "1 111",
        "1   1",
        "1   1",
        " 1111",
    ],
    'H': [
        "1   1",
        "1   1",
        "1   1",
        "11111",
        "1   1",
        "1   1",
        "1   1",
    ],
    'I': [
        "11111",
        "  1  ",
        "  1  ",
        "  1  ",
        "  1  ",
        "  1  ",
        "11111",
    ],
    'J': [
        "  111",
        "    1",
        "    1",
        "    1",
        "    1",
        "1   1",
        " 111 ",
    ],
    'K': [
        "1   1",
        "1  1 ",
        "1 1  ",
        "11   ",
        "1 1  ",
        "1  1 ",
        "1   1",
    ],
    'L': [
        "1    ",
        "1    ",
        "1    ",
        "1    ",
        "1    ",
        "1    ",
        "11111",
    ],
    'M': [
        "1   1",
        "11 11",
        "1 1 1",
        "1   1",
        "1   1",
        "1   1",
        "1   1",
    ],
    'N': [
        "1   1",
        "11  1",
        "1 1 1",
        "1  11",
        "1   1",
        "1   1",
        "1   1",
    ],
    'O': [
        " 111 ",
        "1   1",
        "1   1",
        "1   1",
        "1   1",
        "1   1",
        " 111 ",
    ],
    'P': [
        "1111 ",
        "1   1",
        "1   1",
        "1111 ",
        "1    ",
        "1    ",
        "1    ",
    ],
    'Q': [
        " 111 ",
        "1   1",
        "1   1",
        "1   1",
        "1 1 1",
        "1  1 ",
        " 11 1",
    ],
    'R': [
        "1111 ",
        "1   1",
        "1   1",
        "1111 ",
        "1 1  ",
        "1  1 ",
        "1   1",
    ],
    'S': [
        " 1111",
        "1    ",
        "1    ",
        " 111 ",
        "    1",
        "    1",
        "1111 ",
    ],
    'T': [
        "11111",
        "  1  ",
        "  1  ",
        "  1  ",
        "  1  ",
        "  1  ",
        "  1  ",
    ],
    'U': [
        "1   1",
        "1   1",
        "1   1",
        "1   1",
        "1   1",
        "1   1",
        " 111 ",
    ],
    'V': [
        "1   1",
        "1   1",
        "1   1",
        "1   1",
        " 1 1 ",
        " 1 1 ",
        "  1  ",
    ],
    'W': [
        "1   1",
        "1   1",
        "1   1",
        "1 1 1",
        "1 1 1",
        "11 11",
        "1   1",
    ],
    'X': [
        "1   1",
        "1   1",
        " 1 1 ",
        "  1  ",
        " 1 1 ",
        "1   1",
        "1   1",
    ],
    'Y': [
        "1   1",
        "1   1",
        " 1 1 ",
        "  1  ",
        "  1  ",
        "  1  ",
        "  1  ",
    ],
    'Z': [
        "11111",
        "    1",
        "   1 ",
        "  1  ",
        " 1   ",
        "1    ",
        "11111",
    ],
    '0': [
        " 111 ",
        "1  11",
        "1 1 1",
        "1 1 1",
        "11  1",
        "1   1",
        " 111 ",
    ],
    '1': [
        "  11 ",
        " 1 1 ",
        "   1 ",
        "   1 ",
        "   1 ",
        "   1 ",
        " 1111",
    ],
    '2': [
        " 111 ",
        "1   1",
        "    1",
        "  11 ",
        " 1   ",
        "1    ",
        "11111",
    ],
    '3': [
        "1111 ",
        "    1",
        "    1",
        " 111 ",
        "    1",
        "    1",
        "1111 ",
    ],
    '4': [
        "1  1 ",
        "1  1 ",
        "1  1 ",
        "11111",
        "   1 ",
        "   1 ",
        "   1 ",
    ],
    '5': [
        "11111",
        "1    ",
        "1111 ",
        "    1",
        "    1",
        "1   1",
        " 111 ",
    ],
    '6': [
        " 111 ",
        "1    ",
        "1111 ",
        "1   1",
        "1   1",
        "1   1",
        " 111 ",
    ],
    '7': [
        "11111",
        "    1",
        "   1 ",
        "  1  ",
        "  1  ",
        "  1  ",
        "  1  ",
    ],
    '8': [
        " 111 ",
        "1   1",
        "1   1",
        " 111 ",
        "1   1",
        "1   1",
        " 111 ",
    ],
    '9': [
        " 111 ",
        "1   1",
        "1   1",
        " 1111",
        "    1",
        "   1 ",
        " 11  ",
    ],
    ':': [
        "     ",
        "  1  ",
        "  1  ",
        "     ",
        "  1  ",
        "  1  ",
        "     ",
    ],
    '!': [
        "  1  ",
        "  1  ",
        "  1  ",
        "  1  ",
        "  1  ",
        "     ",
        "  1  ",
    ],
    '?': [
        " 111 ",
        "1   1",
        "    1",
        "  11 ",
        "  1  ",
        "     ",
        "  1  ",
    ],
    '-': [
        "     ",
        "     ",
        "     ",
        "11111",
        "     ",
        "     ",
        "     ",
    ],
    '\'': [
        "  1  ",
        "  1  ",
        " 1   ",
        "     ",
        "     ",
        "     ",
        "     ",
    ],
    '.': [
        "     ",
        "     ",
        "     ",
        "     ",
        "     ",
        " 11  ",
        " 11  ",
    ],
    ' ': [
        "     ",
        "     ",
        "     ",
        "     ",
        "     ",
        "     ",
        "     ",
    ],
}

FONT_3X5: Dict[str, List[str]] = {
    'A': ["111", "1 1", "111", "1 1", "1 1"],
    'B': ["11 ", "1 1", "11 ", "1 1", "11 "],
    'C': ["111", "1  ", "1  ", "1  ", "111"],
    'D': ["11 ", "1 1", "1 1", "1 1", "11 "],
    'E': ["111", "1  ", "111", "1  ", "111"],
    'F': ["111", "1  ", "11 ", "1  ", "1  "],
    'G': ["111", "1  ", "1 1", "1 1", "111"],
    'H': ["1 1", "1 1", "111", "1 1", "1 1"],
    'I': ["111", " 1 ", " 1 ", " 1 ", "111"],
    'J': ["  1", "  1", "  1", "1 1", "11 "],
    'K': ["1 1", "11 ", "1  ", "11 ", "1 1"],
    'L': ["1  ", "1  ", "1  ", "1  ", "111"],
    'M': ["1 1", "111", "1 1", "1 1", "1 1"],
    'N': ["111", "1 1", "1 1", "1 1", "1 1"],
    'O': ["111", "1 1", "1 1", "1 1", "111"],
    'P': ["111", "1 1", "111", "1  ", "1  "],
    'Q': ["111", "1 1", "1 1", "111", "  1"],
    'R': ["111", "1 1", "11 ", "1 1", "1 1"],
    'S': ["111", "1  ", "111", "  1", "111"],
    'T': ["111", " 1 ", " 1 ", " 1 ", " 1 "],
    'U': ["1 1", "1 1", "1 1", "1 1", "111"],
    'V': ["1 1", "1 1", "1 1", "1 1", " 1 "],
    'W': ["1 1", "1 1", "1 1", "111", "1 1"],
    'X': ["1 1", "1 1", " 1 ", "1 1", "1 1"],
    'Y': ["1 1", "1 1", " 1 ", " 1 ", " 1 "],
    'Z': ["111", "  1", " 1 ", "1  ", "111"],
    '0': ["111", "1 1", "1 1", "1 1", "111"],
    '1': [" 1 ", "11 ", " 1 ", " 1 ", "111"],
    '2': ["111", "  1", "111", "1  ", "111"],
    '3': ["111", "  1", "111", "  1", "111"],
    '4': ["1 1", "1 1", "111", "  1", "  1"],
    '5': ["111", "1  ", "111", "  1", "111"],
    '6': ["111", "1  ", "111", "1 1", "111"],
    '7': ["111", "  1", "  1", "  1", "  1"],
    '8': ["111", "1 1", "111", "1 1", "111"],
    '9': ["111", "1 1", "111", "  1", "111"],
    ':': ["   ", " 1 ", "   ", " 1 ", "   "],
    '!': [" 1 ", " 1 ", " 1 ", "   ", " 1 "],
    '-': ["   ", "   ", "111", "   ", "   "],
    '.': ["   ", "   ", "   ", "   ", " 1 "],
    ' ': ["   ", "   ", "   ", "   ", "   "],
}


# ============================================================================
# TITLE LOGO THEMES (Palettes & Styles)
# ============================================================================

class TitleTheme:
    """Color palette and shading profile for game title logos."""

    def __init__(
        self,
        name: str,
        face_highlight: str,
        face_primary: str,
        face_shadow: str,
        extrusion_front: str,
        extrusion_back: str,
        outline: str,
        banner_body: str,
        banner_trim: str,
        banner_shadow: str,
        subtitle_color: str,
        glint_color: str,
    ):
        self.name = name
        self.face_highlight = hex_to_rgba(face_highlight)
        self.face_primary = hex_to_rgba(face_primary)
        self.face_shadow = hex_to_rgba(face_shadow)
        self.extrusion_front = hex_to_rgba(extrusion_front)
        self.extrusion_back = hex_to_rgba(extrusion_back)
        self.outline = hex_to_rgba(outline)
        self.banner_body = hex_to_rgba(banner_body)
        self.banner_trim = hex_to_rgba(banner_trim)
        self.banner_shadow = hex_to_rgba(banner_shadow)
        self.subtitle_color = hex_to_rgba(subtitle_color)
        self.glint_color = hex_to_rgba(glint_color)


TITLE_THEMES: Dict[str, TitleTheme] = {
    "fantasy_gold": TitleTheme(
        name="fantasy_gold",
        face_highlight="#fff4b8",   # Champagne highlight
        face_primary="#f0b541",     # Polished yellow gold
        face_shadow="#b56d13",      # Honey bronze
        extrusion_front="#703907",  # Deep bronze 3D
        extrusion_back="#3a1c04",   # Deep chocolate shadow
        outline="#180c04",          # Crisp dark rim
        banner_body="#801824",      # Crimson velvet ribbon
        banner_trim="#d4a037",      # Gilded gold ribbon border
        banner_shadow="#480911",    # Shaded ribbon fold
        subtitle_color="#fff2c2",   # Pale gold lettering
        glint_color="#ffffff",      # Diamond white sparkle
    ),
    "cyberpunk_neon": TitleTheme(
        name="cyberpunk_neon",
        face_highlight="#ffffff",
        face_primary="#00f0ff",     # Electric cyan
        face_shadow="#e8175d",      # Hot synthwave magenta
        extrusion_front="#4717f6",  # Ultraviolet shadow
        extrusion_back="#0e0b16",   # Deep void
        outline="#050014",
        banner_body="#121b28",      # Cyber chassis plaque
        banner_trim="#00f0ff",      # Glowing neon conduit
        banner_shadow="#06090e",
        subtitle_color="#00ffcc",   # Bright neon turquoise
        glint_color="#00f0ff",
    ),
    "eldritch_gothic": TitleTheme(
        name="eldritch_gothic",
        face_highlight="#e0f8cf",   # Ghostly pale green
        face_primary="#86c06c",     # Spectral jade
        face_shadow="#306850",      # Crypt moss
        extrusion_front="#3b2d54",  # Cursed purple stone
        extrusion_back="#181024",   # Shadow abyss
        outline="#08040d",
        banner_body="#2b2238",      # Weathered granite plaque
        banner_trim="#68c278",      # Eerie rune trim
        banner_shadow="#140e1c",
        subtitle_color="#d0eed0",
        glint_color="#a4f488",
    ),
    "arcade_fire": TitleTheme(
        name="arcade_fire",
        face_highlight="#ffffa0",   # Solar yellow
        face_primary="#ff7b00",     # Molten orange
        face_shadow="#d62828",      # Magma crimson
        extrusion_front="#6a040f",  # Volcanic crust
        extrusion_back="#2b0004",   # Basalt black
        outline="#120002",
        banner_body="#370617",      # Heavy iron plaque
        banner_trim="#f48c06",      # Glowing ember rim
        banner_shadow="#140105",
        subtitle_color="#ffe6a7",
        glint_color="#ffffff",
    ),
    "steel_chrome": TitleTheme(
        name="steel_chrome",
        face_highlight="#ffffff",   # Pure chrome glint
        face_primary="#b0c4de",     # Specular steel blue
        face_shadow="#4682b4",      # Cobalt steel
        extrusion_front="#223a5e",  # Naval alloy
        extrusion_back="#0f1a2a",   # Midnight chassis
        outline="#080d14",
        banner_body="#1c2b3d",      # Heavy armor plate
        banner_trim="#d4af37",      # Brass gold rivets
        banner_shadow="#0a111a",
        subtitle_color="#e6f0fa",
        glint_color="#ffffff",
    ),
    # --- 2D Dark & Light Game Title Themes ---
    "radiant_light": TitleTheme(
        name="radiant_light",
        face_highlight="#ffffff",   # Pure celestial sunbeam
        face_primary="#fff2a3",     # Holy radiant ivory-gold
        face_shadow="#e5a93b",      # Warm solar amber
        extrusion_front="#9c6615",  # Burnished bronze 3D
        extrusion_back="#4a2e05",   # Deep sun-shadow
        outline="#241402",          # Dark bronze perimeter
        banner_body="#fffaf0",      # Sacred pearl-white plaque
        banner_trim="#ffd700",      # Holy gold leaf border
        banner_shadow="#c7b697",    # Pearl silk shadow
        subtitle_color="#704c08",   # High-contrast dark amber lettering
        glint_color="#ffffff",      # Brilliant prismatic glint
    ),
    "abyssal_dark": TitleTheme(
        name="abyssal_dark",
        face_highlight="#df8aff",   # Corrupted glowing lilac
        face_primary="#7b2cbf",     # Deep abyssal void purple
        face_shadow="#240046",      # Shadow void
        extrusion_front="#10002b",  # Pitch void depth
        extrusion_back="#030008",   # Abyssal black
        outline="#000000",          # Pure pitch-black rim
        banner_body="#120024",      # Obsidian plaque
        banner_trim="#b5179e",      # Neon void conduit trim
        banner_shadow="#05000a",    # Crevice black
        subtitle_color="#e0aaff",   # Pale ethereal lilac lettering
        glint_color="#f72585",      # Neon magenta star glint
    ),
    "dual_eclipse": TitleTheme(
        name="dual_eclipse",
        face_highlight="#ffffff",   # Sunbeam white specular
        face_primary="#ffd166",     # Solar corona gold
        face_shadow="#5a189a",      # Abyssal violet shadow transition
        extrusion_front="#240046",  # Deep twilight shadow
        extrusion_back="#0b001a",   # Night void
        outline="#05000d",          # Dark rim
        banner_body="#1d1135",      # Midnight sky banner
        banner_trim="#ffd166",      # Solar gold top trim
        banner_shadow="#0a0414",    # Deep midnight fold
        subtitle_color="#ffd166",   # Solar gold lettering
        glint_color="#ffffff",      # Celestial star glint
    ),
    "lunar_twilight": TitleTheme(
        name="lunar_twilight",
        face_highlight="#ffffff",   # Pure moonlight reflection
        face_primary="#c0d6df",     # Pale silver moonstone
        face_shadow="#4f6d7a",      # Twilight slate
        extrusion_front="#1b263b",  # Deep midnight blue
        extrusion_back="#0d1b2a",   # Abyssal navy
        outline="#050a12",          # Deep midnight rim
        banner_body="#111c2e",      # Deep indigo plaque
        banner_trim="#70a9a1",      # Soft aurora green/teal trim
        banner_shadow="#080e17",    # Shadowed indigo
        subtitle_color="#e0fbfc",   # Pale icy cyan lettering
        glint_color="#d9f0ff",      # Cool silver star glint
    ),
}


# ============================================================================
# RENDERING ENGINE
# ============================================================================

def _render_text_mask(
    text: str,
    font: Dict[str, List[str]],
    scale: int = 1,
    char_spacing: int = 1,
) -> Tuple[List[Tuple[int, int]], int, int]:
    """
    Renders text to a binary mask of active pixels.
    Returns: (list_of_pixel_coords, total_width, total_height)
    """
    clean_text = text.upper()
    total_w = 0
    glyph_h = 7 if font == FONT_5X7 else 5
    scaled_h = glyph_h * scale

    coords: List[Tuple[int, int]] = []
    cursor_x = 0

    for char in clean_text:
        glyph = font.get(char, font.get(' ', ["     "] * 7))
        gw = len(glyph[0]) * scale

        for gy, row in enumerate(glyph):
            for gx, cell in enumerate(row):
                if cell == '1':
                    for sy in range(scale):
                        for sx in range(scale):
                            coords.append((cursor_x + gx * scale + sx, gy * scale + sy))

        cursor_x += gw + char_spacing * scale

    total_w = max(0, cursor_x - (char_spacing * scale))
    return coords, total_w, scaled_h


def _draw_diamond_glint(
    canvas: PixelCanvas,
    cx: int,
    cy: int,
    theme: TitleTheme,
    scale: int = 2,
    intensity: float = 1.0,
):
    """Draws a handcrafted 4-point diamond sparkle glint."""
    if intensity <= 0.0:
        return

    # Center glint
    canvas.put_pixel(cx, cy, theme.glint_color)

    arm_len = max(1, int(round(2 * scale * intensity)))
    for step in range(1, arm_len + 1):
        color = theme.face_highlight if step == 1 else theme.face_primary
        canvas.put_pixel(cx + step, cy, color)
        canvas.put_pixel(cx - step, cy, color)
        canvas.put_pixel(cx, cy + step, color)
        canvas.put_pixel(cx, cy - step, color)


def _draw_ornamental_banner(
    canvas: PixelCanvas,
    x: int,
    y: int,
    width: int,
    height: int,
    theme: TitleTheme,
    subtitle: Optional[str] = None,
):
    """
    Renders a heraldic pixel ribbon banner with swallowtail notches and subtitle.
    """
    tail_w = max(6, height)

    # 1. Ribbon tails (folded behind main plaque)
    # Left tail
    left_x = x - tail_w + 3
    tail_y = y + 3
    canvas.draw_rect(left_x, tail_y, tail_w, height - 2, fill=theme.banner_shadow)
    canvas.draw_rect(left_x, tail_y, tail_w, 1, fill=theme.banner_trim)
    canvas.draw_rect(left_x, tail_y + height - 3, tail_w, 1, fill=theme.banner_trim)
    # Swallowtail triangle notch
    for ny in range(height - 2):
        notch_depth = abs(ny - (height - 2) // 2)
        for nx in range(notch_depth + 1):
            canvas.put_pixel(left_x + nx, tail_y + ny, (0, 0, 0, 0))
    canvas.draw_line(left_x, tail_y, left_x + (height // 2), tail_y + (height // 2), theme.outline)
    canvas.draw_line(left_x, tail_y + height - 3, left_x + (height // 2), tail_y + (height // 2), theme.outline)

    # Right tail
    right_x = x + width - 3
    canvas.draw_rect(right_x, tail_y, tail_w, height - 2, fill=theme.banner_shadow)
    canvas.draw_rect(right_x, tail_y, tail_w, 1, fill=theme.banner_trim)
    canvas.draw_rect(right_x, tail_y + height - 3, tail_w, 1, fill=theme.banner_trim)
    for ny in range(height - 2):
        notch_depth = abs(ny - (height - 2) // 2)
        for nx in range(notch_depth + 1):
            canvas.put_pixel(right_x + tail_w - 1 - nx, tail_y + ny, (0, 0, 0, 0))
    canvas.draw_line(right_x + tail_w - 1, tail_y, right_x + tail_w - 1 - (height // 2), tail_y + (height // 2), theme.outline)
    canvas.draw_line(right_x + tail_w - 1, tail_y + height - 3, right_x + tail_w - 1 - (height // 2), tail_y + (height // 2), theme.outline)

    # 2. Main banner plaque body
    canvas.draw_rect(x, y, width, height, fill=theme.banner_body)
    # Golden top/bottom trim
    canvas.draw_line(x, y, x + width - 1, y, theme.banner_trim)
    canvas.draw_line(x, y + 1, x + width - 1, y + 1, theme.face_highlight)
    canvas.draw_line(x, y + height - 1, x + width - 1, y + height - 1, theme.banner_trim)
    canvas.draw_line(x, y + height - 2, x + width - 1, y + height - 2, theme.banner_shadow)

    # Dark perimeter outline
    canvas.draw_line(x, y, x, y + height - 1, theme.outline)
    canvas.draw_line(x + width - 1, y, x + width - 1, y + height - 1, theme.outline)

    # 3. Subtitle Text
    if subtitle:
        sub_coords, sub_w, sub_h = _render_text_mask(subtitle, FONT_3X5, scale=1, char_spacing=1)
        sub_x = x + (width - sub_w) // 2
        sub_y = y + (height - sub_h) // 2

        # Subtitle shadow + face
        for px, py in sub_coords:
            canvas.put_pixel(sub_x + px, sub_y + py + 1, theme.outline)
            canvas.put_pixel(sub_x + px, sub_y + py, theme.subtitle_color)


# ============================================================================
# COMPOSITE TITLE MAKER PIPELINE
# ============================================================================

def build_game_title_logo(
    title_text: str,
    subtitle: Optional[str] = None,
    theme_name: str = "fantasy_gold",
    scale: int = 2,
    extrusion_depth: int = 4,
    has_banner: bool = True,
    has_glints: bool = True,
    padding: int = 16,
) -> Tuple[AsepriteProject, Dict[str, Any]]:
    """
    Constructs a multi-layer pixel art game title logo project.
    Returns: (AsepriteProject with distinct layers, metadata)
    """
    theme = TITLE_THEMES.get(theme_name, TITLE_THEMES["fantasy_gold"])

    # 1. Render Main Title Text Mask
    face_coords, title_w, title_h = _render_text_mask(
        title_text, FONT_5X7, scale=scale, char_spacing=1
    )
    face_pixel_set = set(face_coords)

    # Subtitle dimensions
    sub_w, sub_h = 0, 0
    if subtitle and has_banner:
        _, sub_w, sub_h = _render_text_mask(subtitle, FONT_3X5, scale=1, char_spacing=1)

    banner_w = max(title_w + 16, sub_w + 32)
    banner_h = max(11, sub_h + 6) if subtitle else 0

    # Canvas dimensions
    canvas_w = max(title_w + extrusion_depth + (padding * 2), banner_w + (padding * 2) + 20)
    canvas_h = title_h + extrusion_depth + (padding * 2) + (banner_h + 6 if has_banner else 0)

    # Center alignments
    title_x0 = (canvas_w - (title_w + extrusion_depth)) // 2
    title_y0 = padding

    banner_x0 = (canvas_w - banner_w) // 2
    banner_y0 = title_y0 + title_h + extrusion_depth + 2

    # 2. Build Layers on PixelCanvas
    c_banner = PixelCanvas(canvas_w, canvas_h)
    c_shadow = PixelCanvas(canvas_w, canvas_h)
    c_face = PixelCanvas(canvas_w, canvas_h)
    c_glints = PixelCanvas(canvas_w, canvas_h)

    # --- A. 3D Drop-Shadow Extrusion ---
    extrusion_pixel_set = set()
    for d in range(1, extrusion_depth + 1):
        ratio = d / float(extrusion_depth)
        color = theme.extrusion_front if ratio < 0.6 else theme.extrusion_back
        for fx, fy in face_coords:
            tx = title_x0 + fx + d
            ty = title_y0 + fy + d
            if (fx, fy) not in face_pixel_set or d >= 2:
                extrusion_pixel_set.add((tx, ty))
                c_shadow.put_pixel(tx, ty, color)

    # --- B. Outer Inking Outline ---
    all_solid = set((title_x0 + fx, title_y0 + fy) for fx, fy in face_coords) | extrusion_pixel_set
    outline_set = set()
    for sx, sy in all_solid:
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                nx, ny = sx + dx, sy + dy
                if (nx, ny) not in all_solid and 0 <= nx < canvas_w and 0 <= ny < canvas_h:
                    outline_set.add((nx, ny))

    for ox, oy in outline_set:
        c_shadow.put_pixel(ox, oy, theme.outline)

    # --- C. Main Title Face & Bevel Shading ---
    for fx, fy in face_coords:
        tx = title_x0 + fx
        ty = title_y0 + fy

        # Vertical gradient ratio within character height
        rel_y = (fy % title_h) / float(title_h)

        # Check for top or left edge of stroke (chiseled bevel)
        is_top_edge = (fx, fy - 1) not in face_pixel_set
        is_left_edge = (fx - 1, fy) not in face_pixel_set

        if is_top_edge or (is_left_edge and rel_y < 0.5):
            pixel_color = theme.face_highlight
        elif rel_y < 0.45:
            pixel_color = theme.face_primary
        else:
            pixel_color = theme.face_shadow

        c_face.put_pixel(tx, ty, pixel_color)

    # --- D. Ornamental Banner ---
    if has_banner:
        _draw_ornamental_banner(
            canvas=c_banner,
            x=banner_x0,
            y=banner_y0,
            width=banner_w,
            height=banner_h,
            theme=theme,
            subtitle=subtitle,
        )

    # --- E. Diamond Glints / Sparkles ---
    glint_positions = []
    if has_glints:
        # Determine 2 to 4 aesthetic glint points across top of letters
        if face_coords:
            # First letter top-left
            p1 = min(face_coords, key=lambda p: (p[0], p[1]))
            glint_positions.append((title_x0 + p1[0] + 1, title_y0 + p1[1]))

            # Last letter top-right
            p2 = max(face_coords, key=lambda p: (p[0], -p[1]))
            glint_positions.append((title_x0 + p2[0], title_y0 + p2[1]))

            # Mid letter
            mid_x = title_w // 2
            mid_pts = [p for p in face_coords if abs(p[0] - mid_x) < 6 * scale]
            if mid_pts:
                p3 = min(mid_pts, key=lambda p: p[1])
                glint_positions.append((title_x0 + p3[0], title_y0 + p3[1]))

        for gx, gy in glint_positions:
            _draw_diamond_glint(c_glints, gx, gy, theme, scale=scale, intensity=1.0)

    # 3. Create Multi-Layer Aseprite Project
    project = AsepriteProject(canvas_w, canvas_h)
    project.palette = [
        theme.face_highlight, theme.face_primary, theme.face_shadow,
        theme.extrusion_front, theme.extrusion_back, theme.outline,
        theme.banner_body, theme.banner_trim, theme.banner_shadow,
        theme.subtitle_color, theme.glint_color,
    ]

    # Generate 3 frames for sparkle twinkle animation
    glint_intensities = [1.0, 0.4, 0.8]
    durations = [250, 150, 200]

    for f_idx in range(3):
        # Glints variation per frame
        c_glint_f = PixelCanvas(canvas_w, canvas_h)
        intensity = glint_intensities[f_idx]
        for gx, gy in glint_positions:
            _draw_diamond_glint(c_glint_f, gx, gy, theme, scale=scale, intensity=intensity)

        project.add_animation_frame(
            duration_ms=durations[f_idx],
            layer_images={
                "Ribbon_Banner": c_banner.image,
                "Title_3D_Shadow": c_shadow.image,
                "Title_Face": c_face.image,
                "Highlights_Glints": c_glint_f.image,
            },
        )

    metadata = {
        "title_text": title_text,
        "subtitle": subtitle,
        "theme": theme_name,
        "scale": scale,
        "extrusion_depth": extrusion_depth,
        "width": canvas_w,
        "height": canvas_h,
        "has_banner": has_banner,
        "has_glints": has_glints,
        "frames": 3,
        "layers": ["Ribbon_Banner", "Title_3D_Shadow", "Title_Face", "Highlights_Glints"],
    }

    return project, metadata


def generate_title_assets(
    title_text: str,
    subtitle: Optional[str] = None,
    theme_name: str = "fantasy_gold",
    scale: int = 2,
    extrusion_depth: int = 4,
    output_dir: Optional[Union[str, Path]] = None,
    file_prefix: str = "title_logo",
) -> Dict[str, Any]:
    """
    High-level generator that produces:
    - Layered .aseprite project
    - High-res preview PNG
    - Animated shining GIF
    - Metadata JSON
    """
    out_dir = Path(output_dir) if output_dir else Path(".")
    out_dir.mkdir(parents=True, exist_ok=True)

    project, meta = build_game_title_logo(
        title_text=title_text,
        subtitle=subtitle,
        theme_name=theme_name,
        scale=scale,
        extrusion_depth=extrusion_depth,
    )

    ase_path = out_dir / f"{file_prefix}.aseprite"
    png_path = out_dir / f"{file_prefix}.png"
    gif_path = out_dir / f"{file_prefix}.gif"
    json_path = out_dir / f"{file_prefix}.json"

    # Save Aseprite project
    project.save(ase_path)

    # Flattened PNG preview
    frames = project.get_all_frame_images()
    if frames:
        frames[0].save(png_path)

    # Animated GIF
    export_animated_gif(project, gif_path, scale=2, loop=0)

    # Metadata JSON
    meta_output = dict(meta)
    meta_output.update({
        "aseprite_path": str(ase_path),
        "png_path": str(png_path),
        "gif_path": str(gif_path),
    })
    import json
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(meta_output, f, indent=2)

    return meta_output
