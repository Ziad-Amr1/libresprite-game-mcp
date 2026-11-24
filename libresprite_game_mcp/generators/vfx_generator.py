"""
Procedural Pixel Art Spells, Magic, and Visual Effects (VFX) Generator.

Synthesized from Saint11 (Pedro Medeiros) Art Bible principles:
1. Concentric high-luminance color ramps (core white, spectral bloom, body, sel-out).
2. Non-linear timing curves (fast attack anticipation -> apex impact -> negative-space decay).
3. Negative space volume breakup (smoke holes and cluster fragmentation).
4. Projectile aerodynamics and stepped trailing embers.
5. 2:1 flattened ground glyph perspective with vertical energy emission.
"""

from __future__ import annotations

import math
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Union
from PIL import Image

from libresprite_game_mcp.core.aseprite_file import AsepriteProject
from libresprite_game_mcp.core.palettes import RGBA, hex_to_rgba
from libresprite_game_mcp.core.pixel_art_ops import PixelCanvas


# ==============================================================================
# COLOR THEMES FOR MAGIC & SPELLS
# ==============================================================================

VFX_PALETTES = {
    "radiant": {
        "core": hex_to_rgba("#ffffff"),
        "light": hex_to_rgba("#fff8cc"),
        "bloom": hex_to_rgba("#ffd166"),
        "mid": hex_to_rgba("#f59e0b"),
        "dark": hex_to_rgba("#b45309"),
        "selout": hex_to_rgba("#451a03"),
        "spark": hex_to_rgba("#ffffff"),
    },
    "void": {
        "core": hex_to_rgba("#ffffff"),
        "light": hex_to_rgba("#f0abfc"),
        "bloom": hex_to_rgba("#c084fc"),
        "mid": hex_to_rgba("#7e22ce"),
        "dark": hex_to_rgba("#3b0764"),
        "selout": hex_to_rgba("#0f021f"),
        "spark": hex_to_rgba("#e879f9"),
    },
    "fire": {
        "core": hex_to_rgba("#ffffff"),
        "light": hex_to_rgba("#fef08a"),
        "bloom": hex_to_rgba("#facc15"),
        "mid": hex_to_rgba("#ea580c"),
        "dark": hex_to_rgba("#991b1b"),
        "selout": hex_to_rgba("#450a0a"),
        "spark": hex_to_rgba("#fef08a"),
    },
    "frost": {
        "core": hex_to_rgba("#ffffff"),
        "light": hex_to_rgba("#e0f2fe"),
        "bloom": hex_to_rgba("#7dd3fc"),
        "mid": hex_to_rgba("#0284c7"),
        "dark": hex_to_rgba("#0369a1"),
        "selout": hex_to_rgba("#082f49"),
        "spark": hex_to_rgba("#ffffff"),
    },
    "nature": {
        "core": hex_to_rgba("#ffffff"),
        "light": hex_to_rgba("#bef264"),
        "bloom": hex_to_rgba("#84cc16"),
        "mid": hex_to_rgba("#4d7c0f"),
        "dark": hex_to_rgba("#365314"),
        "selout": hex_to_rgba("#142907"),
        "spark": hex_to_rgba("#ecfccb"),
    },
}


# ==============================================================================
# 1. MAGICAL PROJECTILES (TRAVEL & FLY)
# ==============================================================================

def build_animated_projectile(
    spell_type: str = "radiant_sunbolt",
    size: int = 32
) -> AsepriteProject:
    """
    Builds a 4-frame looping projectile animation with aerodynamic head,
    concentric luminance core, and trailing stepped ember motes.
    Types: radiant_sunbolt, void_orb, arcane_fireball, frost_lance.
    """
    proj = AsepriteProject(size, size)
    scale = max(1, size // 32)
    cx = size // 2
    cy = size // 2

    pal_key = "radiant"
    if "void" in spell_type or "shadow" in spell_type:
        pal_key = "void"
    elif "fire" in spell_type:
        pal_key = "fire"
    elif "frost" in spell_type or "ice" in spell_type:
        pal_key = "frost"
    elif "nature" in spell_type:
        pal_key = "nature"
    pal = VFX_PALETTES[pal_key]

    durations = [90, 90, 90, 90]

    for f_idx in range(4):
        canvas = PixelCanvas(size, size)
        shift_x = (f_idx % 2) * scale

        if spell_type == "radiant_sunbolt":
            head_x = cx + 8 * scale + shift_x
            tail_x = cx - 8 * scale + shift_x

            # 1. Trailing solar motes
            mote_offsets = [
                (-10, -2), (-13, 0), (-9, 3), (-14, -1),
                (-11, 1), (-13, 3), (-10, -3), (-14, 0)
            ]
            for i in range(4):
                mx = cx + mote_offsets[(f_idx + i * 2) % 8][0] * scale
                my = cy + mote_offsets[(f_idx + i * 2) % 8][1] * scale
                canvas.put_pixel(mx, my, pal["bloom"] if i % 2 == 0 else pal["light"])

            # 2. Outer flame body (tapering spearhead)
            canvas.draw.polygon(
                [(head_x, cy), (cx + 2 * scale, cy - 4 * scale), (tail_x, cy - 1 * scale),
                 (tail_x, cy + 1 * scale), (cx + 2 * scale, cy + 4 * scale)],
                fill=pal["mid"]
            )
            # 3. Inner spectral bloom
            canvas.draw.polygon(
                [(head_x - 1 * scale, cy), (cx + 1 * scale, cy - 2 * scale),
                 (tail_x + 3 * scale, cy), (cx + 1 * scale, cy + 2 * scale)],
                fill=pal["bloom"]
            )
            # 4. White-hot core
            canvas.draw_line(cx - 3 * scale, cy, head_x - 1 * scale, cy, pal["core"])
            canvas.put_pixel(head_x, cy, pal["core"])

            # 5. Solar ray flare flutters
            flare_dy = (5 if f_idx in (1, 2) else 4) * scale
            canvas.put_pixel(cx + 2 * scale, cy - flare_dy, pal["light"])
            canvas.put_pixel(cx + 2 * scale, cy + flare_dy, pal["light"])

            canvas.add_outline(pal["dark"])

        elif spell_type == "void_orb":
            radius = 6 * scale
            pulse = (1 if f_idx in (1, 3) else 0) * scale

            # Outer void aura
            canvas.draw_circle(cx, cy, radius + 2 * scale + pulse, fill=pal["dark"])
            # Midtone purple corona
            canvas.draw_circle(cx, cy, radius + scale, fill=pal["mid"])
            # Dense black void core
            canvas.draw_circle(cx, cy, radius - scale, fill=hex_to_rgba("#090014"))
            # Inner singularity pulse
            canvas.draw_circle(cx, cy, 1 * scale, fill=pal["core"])

            # 4 swirling orbiters
            angle_base = f_idx * (math.pi / 2)
            for arm in range(4):
                ang = angle_base + arm * (math.pi / 2)
                dist = (radius + 3 * scale)
                ox = int(cx + math.cos(ang) * dist)
                oy = int(cy + math.sin(ang) * dist)
                canvas.draw_circle(ox, oy, 1 * scale, fill=pal["spark"])

            # Trailing dark miasma smoke
            for i in range(1, 4):
                sm_x = cx - (radius + i * 2 * scale)
                sm_y = cy + (1 if (f_idx + i) % 2 == 0 else -1) * scale
                canvas.draw_circle(sm_x, sm_y, scale, fill=pal["dark"])

            canvas.add_outline(pal["selout"])

        elif spell_type == "arcane_fireball":
            head_x = cx + 6 * scale
            tail_x = cx - 10 * scale

            # Round head
            canvas.draw_circle(head_x, cy, 4 * scale, fill=pal["mid"])
            # Trailing flame body
            canvas.draw.polygon(
                [(head_x, cy - 4 * scale), (head_x + 3 * scale, cy),
                 (head_x, cy + 4 * scale), (cx - 2 * scale, cy + 5 * scale),
                 (tail_x, cy + (1 if f_idx % 2 == 0 else -1) * scale),
                 (cx - 2 * scale, cy - 5 * scale)],
                fill=pal["mid"]
            )
            # Flame core (yellow/white)
            canvas.draw_circle(head_x - scale, cy, 3 * scale, fill=pal["bloom"])
            canvas.draw_circle(head_x, cy, 1 * scale, fill=pal["core"])

            # Undulating flame tongue curls
            curl_y = cy - 3 * scale if f_idx in (0, 2) else cy + 3 * scale
            canvas.draw_line(tail_x, cy, tail_x - 3 * scale, curl_y, pal["mid"])

            # Flying embers lagging behind
            canvas.put_pixel(cx - 12 * scale, cy - 3 * scale, pal["spark"])
            canvas.put_pixel(cx - 13 * scale, cy + 2 * scale, pal["spark"])

            canvas.add_outline(pal["dark"])

        else:  # frost_lance
            head_x = cx + 10 * scale
            tail_x = cx - 9 * scale

            # Faceted diamond body
            canvas.draw.polygon(
                [(head_x, cy), (cx + 1 * scale, cy - 4 * scale), (tail_x, cy),
                 (cx + 1 * scale, cy + 4 * scale)],
                fill=pal["mid"]
            )
            # Top facet reflection (bright)
            canvas.draw.polygon(
                [(head_x, cy), (cx + 1 * scale, cy - 4 * scale), (tail_x, cy),
                 (cx + 2 * scale, cy)],
                fill=pal["light"]
            )
            # Central spine
            canvas.draw_line(tail_x + 3 * scale, cy, head_x - scale, cy, pal["core"])
            # Frost crystal motes
            for i in range(3):
                fx = cx - (i * 4 * scale)
                fy = cy + ((-1)**(f_idx + i)) * 4 * scale
                canvas.put_pixel(fx, fy, pal["spark"])

            canvas.add_outline(pal["dark"])

        proj.add_animation_frame(
            duration_ms=durations[f_idx],
            layer_images={f"Spell_{spell_type}": canvas.image}
        )

    proj.add_tag("travel", 0, 3)
    return proj


# ==============================================================================
# 2. IMPACTS & HIT SPARKS (EXPLOSIONS & CRITICALS)
# ==============================================================================

def build_animated_impact(
    impact_type: str = "radiant_burst",
    size: int = 32
) -> AsepriteProject:
    """
    Builds a 5-frame one-shot explosive impact animation adhering to Saint11's
    fast-attack timing, impact frame flash, and negative-space smoke breakup.
    Types: radiant_burst, void_implosion, slash_hitspark, fire_explosion.
    """
    proj = AsepriteProject(size, size)
    scale = max(1, size // 32)
    cx = size // 2
    cy = size // 2

    pal_key = "radiant"
    if "void" in impact_type:
        pal_key = "void"
    elif "fire" in impact_type or "explosion" in impact_type:
        pal_key = "fire"
    elif "slash" in impact_type:
        pal_key = "radiant"
    pal = VFX_PALETTES[pal_key]

    durations = [60, 50, 80, 100, 120]

    for f_idx in range(5):
        canvas = PixelCanvas(size, size)

        if impact_type == "radiant_burst":
            if f_idx == 0:
                # Frame 0: Intense 4-point star ignition
                canvas.draw_circle(cx, cy, 3 * scale, fill=pal["core"])
                canvas.draw_line(cx - 6 * scale, cy, cx + 6 * scale, cy, pal["light"])
                canvas.draw_line(cx, cy - 6 * scale, cx, cy + 6 * scale, pal["light"])

            elif f_idx == 1:
                # Frame 1: Apex explosive bloom!
                canvas.draw_circle(cx, cy, 10 * scale, fill=pal["mid"])
                canvas.draw_circle(cx, cy, 7 * scale, fill=pal["bloom"])
                canvas.draw_circle(cx, cy, 4 * scale, fill=pal["core"])
                for dx, dy in [(-8, -8), (8, -8), (-8, 8), (8, 8)]:
                    canvas.put_pixel(cx + dx * scale, cy + dy * scale, pal["core"])

            elif f_idx == 2:
                # Frame 2: Shockwave expands, center hollows into negative space
                canvas.draw.ellipse([cx - 12 * scale, cy - 12 * scale, cx + 12 * scale, cy + 12 * scale], outline=pal["bloom"], width=scale)
                canvas.put_pixel(cx, cy, pal["core"])
                canvas.draw_line(cx - 13 * scale, cy, cx - 9 * scale, cy, pal["light"])
                canvas.draw_line(cx + 9 * scale, cy, cx + 13 * scale, cy, pal["light"])
                canvas.draw_line(cx, cy - 13 * scale, cx, cy - 9 * scale, pal["light"])
                canvas.draw_line(cx, cy + 9 * scale, cx, cy + 13 * scale, pal["light"])

            elif f_idx == 3:
                # Frame 3: Ring shatters into 8 diamond sparkle glints
                angles = [0, math.pi/4, math.pi/2, 3*math.pi/4, math.pi, 5*math.pi/4, 3*math.pi/2, 7*math.pi/4]
                r = 12 * scale
                for ang in angles:
                    sx = int(cx + math.cos(ang) * r)
                    sy = int(cy + math.sin(ang) * r)
                    canvas.put_pixel(sx, sy, pal["spark"])
                    canvas.put_pixel(sx, sy - scale, pal["light"])

            elif f_idx == 4:
                # Frame 4: Fading embers drift outward
                angles = [math.pi/8, 3*math.pi/8, 5*math.pi/8, 7*math.pi/8, 9*math.pi/8, 11*math.pi/8]
                r = 13 * scale
                for ang in angles:
                    sx = int(cx + math.cos(ang) * r)
                    sy = int(cy + math.sin(ang) * r)
                    canvas.put_pixel(sx, sy, pal["dark"])

            canvas.add_outline(pal["selout"])

        elif impact_type == "void_implosion":
            if f_idx == 0:
                canvas.draw_circle(cx, cy, 4 * scale, fill=pal["bloom"])
                canvas.put_pixel(cx, cy, pal["core"])

            elif f_idx == 1:
                canvas.draw_circle(cx, cy, 10 * scale, fill=pal["mid"])
                canvas.draw_circle(cx, cy, 6 * scale, fill=hex_to_rgba("#080012"))
                canvas.put_pixel(cx, cy, pal["spark"])

            elif f_idx == 2:
                canvas.draw_circle(cx, cy, 7 * scale, fill=hex_to_rgba("#000000"))
                canvas.draw.ellipse([cx - 11 * scale, cy - 11 * scale, cx + 11 * scale, cy + 11 * scale], outline=pal["light"], width=scale)

            elif f_idx == 3:
                for ox, oy in [(-10, -6), (9, -8), (-8, 9), (10, 7), (0, -11), (0, 11)]:
                    canvas.draw_line(cx, cy, cx + ox * scale, cy + oy * scale, pal["bloom"])

            elif f_idx == 4:
                for ox, oy in [(-11, -8), (11, -8), (-10, 10), (11, 10)]:
                    canvas.put_pixel(cx + ox * scale, cy + oy * scale, pal["dark"])

            canvas.add_outline(pal["selout"])

        elif impact_type == "slash_hitspark":
            if f_idx == 0:
                canvas.draw_line(cx - 10 * scale, cy + 10 * scale, cx + 10 * scale, cy - 10 * scale, pal["core"])

            elif f_idx == 1:
                canvas.draw_line(cx - 11 * scale, cy + 11 * scale, cx + 11 * scale, cy - 11 * scale, pal["light"])
                canvas.draw_line(cx - 5 * scale, cy - 7 * scale, cx + 7 * scale, cy - 5 * scale, pal["bloom"])
                canvas.draw_line(cx - 7 * scale, cy + 5 * scale, cx + 5 * scale, cy + 7 * scale, pal["bloom"])
                canvas.put_pixel(cx - 8 * scale, cy - 8 * scale, pal["core"])
                canvas.put_pixel(cx + 8 * scale, cy + 8 * scale, pal["core"])

            elif f_idx == 2:
                canvas.draw_line(cx - 7 * scale, cy - 9 * scale, cx + 9 * scale, cy - 7 * scale, pal["bloom"])
                canvas.draw_line(cx - 9 * scale, cy + 7 * scale, cx + 7 * scale, cy + 9 * scale, pal["bloom"])
                canvas.put_pixel(cx - 10 * scale, cy - 10 * scale, pal["light"])
                canvas.put_pixel(cx + 10 * scale, cy + 10 * scale, pal["light"])

            elif f_idx in (3, 4):
                canvas.put_pixel(cx - 11 * scale, cy - 11 * scale, pal["mid"])
                canvas.put_pixel(cx + 11 * scale, cy + 11 * scale, pal["mid"])
                canvas.put_pixel(cx + 11 * scale, cy - 11 * scale, pal["mid"])

            canvas.add_outline(pal["dark"])

        else:  # fire_explosion
            if f_idx == 0:
                canvas.draw_circle(cx, cy, 4 * scale, fill=pal["core"])
                canvas.draw_circle(cx, cy, 7 * scale, fill=pal["bloom"])

            elif f_idx == 1:
                canvas.draw_circle(cx, cy, 11 * scale, fill=pal["mid"])
                canvas.draw_circle(cx - 3 * scale, cy - 3 * scale, 6 * scale, fill=pal["bloom"])
                canvas.draw_circle(cx + 3 * scale, cy + 3 * scale, 5 * scale, fill=pal["bloom"])
                canvas.draw_circle(cx, cy, 4 * scale, fill=pal["core"])

            elif f_idx == 2:
                canvas.draw_circle(cx, cy, 12 * scale, fill=pal["dark"])
                canvas.draw_circle(cx, cy, 5 * scale, fill=hex_to_rgba("#290d0d"))
                canvas.put_pixel(cx, cy, pal["bloom"])
                canvas.draw_circle(cx - 8 * scale, cy - 4 * scale, 4 * scale, fill=pal["mid"])
                canvas.draw_circle(cx + 8 * scale, cy + 4 * scale, 4 * scale, fill=pal["mid"])

            elif f_idx == 3:
                canvas.draw_circle(cx - 9 * scale, cy - 6 * scale, 3 * scale, fill=pal["dark"])
                canvas.draw_circle(cx + 9 * scale, cy + 6 * scale, 3 * scale, fill=pal["dark"])
                canvas.draw_circle(cx + 6 * scale, cy - 8 * scale, 3 * scale, fill=pal["dark"])
                canvas.put_pixel(cx - 3 * scale, cy - 9 * scale, pal["spark"])
                canvas.put_pixel(cx + 3 * scale, cy + 9 * scale, pal["spark"])

            elif f_idx == 4:
                canvas.put_pixel(cx - 10 * scale, cy - 8 * scale, hex_to_rgba("#71717a"))
                canvas.put_pixel(cx + 10 * scale, cy + 8 * scale, hex_to_rgba("#71717a"))
                canvas.put_pixel(cx, cy - 11 * scale, hex_to_rgba("#52525b"))

            canvas.add_outline(pal["selout"])

        proj.add_animation_frame(
            duration_ms=durations[f_idx],
            layer_images={f"Impact_{impact_type}": canvas.image}
        )

    proj.add_tag("impact", 0, 4)
    return proj


# ==============================================================================
# 3. AREA OF EFFECT (AoE) RUNES & SUMMON CIRCLES
# ==============================================================================

def build_animated_aoe_rune(
    rune_type: str = "sanctuary_circle",
    size: int = 32
) -> AsepriteProject:
    """
    Builds a 4-frame looping ground AoE glyph adhering to the 2:1 ground oval
    perspective and vertical energy pillar emission rules.
    Types: sanctuary_circle, abyssal_rift.
    """
    proj = AsepriteProject(size, size)
    scale = max(1, size // 32)
    cx = size // 2
    ground_cy = size - 9 * scale

    pal = VFX_PALETTES["radiant" if "sanctuary" in rune_type else "void"]
    rx = 13 * scale
    ry = 6 * scale

    for f_idx in range(4):
        canvas = PixelCanvas(size, size)

        if rune_type == "sanctuary_circle":
            canvas.draw.ellipse(
                [cx - rx, ground_cy - ry, cx + rx, ground_cy + ry],
                outline=pal["bloom"], width=scale
            )
            canvas.draw.ellipse(
                [cx - (rx - 4 * scale), ground_cy - (ry - 2 * scale),
                 cx + (rx - 4 * scale), ground_cy + (ry - 2 * scale)],
                outline=pal["light"], width=scale
            )
            canvas.put_pixel(cx, ground_cy, pal["core"])

            # Vertical sacred light pillars
            beam_h = (12 + (f_idx % 3) * 3) * scale
            for bx in [cx - 6 * scale, cx, cx + 6 * scale]:
                canvas.draw_line(bx, ground_cy, bx, ground_cy - beam_h, pal["bloom"])
                canvas.draw_line(bx, ground_cy - 2 * scale, bx, ground_cy - beam_h + 2 * scale, pal["core"])

            # Ascending sparkle motes
            mote_y = (ground_cy - 5 * scale - f_idx * 4 * scale) % (size - 6 * scale)
            canvas.put_pixel(cx - 4 * scale, mote_y, pal["spark"])
            canvas.put_pixel(cx + 4 * scale, (mote_y + 8 * scale) % (size - 6 * scale), pal["spark"])

            canvas.add_outline(pal["dark"])

        else:  # abyssal_rift
            canvas.draw.ellipse(
                [cx - rx, ground_cy - ry, cx + rx, ground_cy + ry],
                fill=pal["selout"], outline=pal["dark"]
            )
            canvas.draw_line(cx - 10 * scale, ground_cy, cx + 10 * scale, ground_cy, pal["bloom"])

            tendril_heights = [10 * scale, 15 * scale, 11 * scale, 16 * scale]
            th = tendril_heights[f_idx]
            curl = (1 if f_idx % 2 == 0 else -1) * 3 * scale

            canvas.draw_line(cx - 5 * scale, ground_cy, cx - 5 * scale + curl, ground_cy - th, pal["bloom"])
            canvas.put_pixel(cx - 5 * scale + curl, ground_cy - th, pal["spark"])
            canvas.draw_line(cx + 5 * scale, ground_cy, cx + 5 * scale - curl, ground_cy - th + 2 * scale, pal["mid"])
            canvas.put_pixel(cx + 5 * scale - curl, ground_cy - th + 2 * scale, pal["spark"])

            canvas.add_outline(pal["selout"])

        proj.add_animation_frame(
            duration_ms=110,
            layer_images={f"Rune_{rune_type}": canvas.image}
        )

    proj.add_tag("pulse", 0, 3)
    return proj


# ==============================================================================
# 4. AURAS & SHIELDS (SURROUNDING BUFFS)
# ==============================================================================

def build_animated_shield_aura(
    aura_type: str = "holy_barrier",
    size: int = 32
) -> AsepriteProject:
    """
    Builds a 4-frame looping shield bubble / protective aura.
    Types: holy_barrier, shadow_shroud.
    """
    proj = AsepriteProject(size, size)
    scale = max(1, size // 32)
    cx = size // 2
    cy = size // 2

    pal = VFX_PALETTES["radiant" if "holy" in aura_type else "void"]
    r = 12 * scale

    for f_idx in range(4):
        canvas = PixelCanvas(size, size)

        if aura_type == "holy_barrier":
            canvas.draw.ellipse(
                [cx - r, cy - r, cx + r, cy + r],
                outline=pal["bloom"], width=scale
            )
            gleam_angle = f_idx * (math.pi / 2)
            gx = int(cx + math.cos(gleam_angle) * (r - scale))
            gy = int(cy + math.sin(gleam_angle) * (r - scale))
            canvas.put_pixel(gx, gy, pal["core"])
            canvas.put_pixel(gx - scale, gy, pal["light"])

            canvas.put_pixel(cx - r + 3 * scale, cy - r + 3 * scale, (255, 240, 180, 80))
            canvas.put_pixel(cx + r - 3 * scale, cy + r - 3 * scale, (255, 240, 180, 80))

            canvas.add_outline(pal["dark"])

        else:  # shadow_shroud
            canvas.draw.ellipse(
                [cx - r, cy - r, cx + r, cy + r],
                outline=pal["mid"], width=scale
            )
            for i in range(4):
                ang = f_idx * 0.4 + i * (math.pi / 2)
                wx = int(cx + math.cos(ang) * (r + scale))
                wy = int(cy + math.sin(ang) * (r + scale))
                canvas.put_pixel(wx, wy, pal["spark"])

            canvas.add_outline(pal["selout"])

        proj.add_animation_frame(
            duration_ms=100,
            layer_images={f"Aura_{aura_type}": canvas.image}
        )

    proj.add_tag("idle", 0, 3)
    return proj
