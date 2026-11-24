"""
Fragments Character Generator.
Specialized procedural pixel art generator for 'Fragments' (2D Atmospheric Puzzle-Platformer).
Generates native 32x32 character sprites with multi-layer anatomy, authentic narrative details,
living shadow mechanics, and smooth frame animations.

Characters:
1. Mira - The Protagonist with the shattered trailing shadow and crimson ribbon.
2. Lamp Warden - Halcyon patrol enforcer with porcelain visor and light projector lantern.
3. Sella - Elderly Hollow woman with woolen shawl and charcoal-stained sketching hands.
4. Keeper of Light - Ruler of Halcyon with floating radiant halo, pristine vestments, and no shadow.
5. Hollow Citizen - Vacant ambient NPC of the Dim Quarter with thinned ghost shadow.
"""

from __future__ import annotations

import math
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Union
from PIL import Image

from libresprite_game_mcp.core.pixel_art_ops import PixelCanvas
from libresprite_game_mcp.core.aseprite_file import AsepriteProject
from libresprite_game_mcp.exporters.game_export import (
    export_sprite_sheet_native,
    export_animated_gif,
    export_tag_gifs,
)

# =============================================================================
# COLOR PALETTES FOR FRAGMENTS
# =============================================================================

PALETTE_MIRA = {
    "skin": (238, 195, 172, 255),
    "skin_shadow": (195, 148, 128, 255),
    "hair": (28, 24, 36, 255),
    "hair_highlight": (52, 45, 66, 255),
    "eyes": (45, 55, 90, 255),
    "eye_gleam": (255, 255, 255, 255),
    "ribbon": (220, 45, 65, 255),
    "ribbon_highlight": (255, 105, 125, 255),
    "ribbon_shadow": (145, 25, 42, 255),
    "tunic": (48, 58, 80, 255),
    "tunic_highlight": (72, 88, 118, 255),
    "tunic_shadow": (32, 38, 54, 255),
    "belt": (35, 30, 40, 255),
    "buckle": (180, 165, 140, 255),
    "pants": (42, 40, 48, 255),
    "pants_shadow": (26, 24, 30, 255),
    "boots": (68, 52, 42, 255),
    "wraps": (175, 168, 158, 255),
    # Living Shattered Shadow (Semi-transparent dark violet/obsidian)
    "shadow_core": (18, 10, 28, 220),
    "shadow_wisp": (45, 25, 68, 160),
    "shadow_edge": (75, 40, 105, 100),
    "black": (14, 12, 18, 255),
}

PALETTE_WARDEN = {
    "mask": (245, 248, 252, 255),
    "mask_shadow": (185, 195, 208, 255),
    "optic_glow": (255, 215, 60, 255),
    "optic_lens": (120, 230, 255, 255),
    "greatcoat": (238, 242, 248, 255),
    "greatcoat_mid": (180, 192, 206, 255),
    "greatcoat_shadow": (120, 132, 148, 255),
    "brass": (215, 165, 45, 255),
    "brass_highlight": (255, 215, 95, 255),
    "brass_shadow": (140, 100, 25, 255),
    "leather": (38, 40, 46, 255),
    "boots": (25, 26, 30, 255),
    # Projector Lantern Light
    "lantern_glass": (200, 245, 255, 240),
    "lantern_core": (255, 255, 240, 255),
    "light_beam": (255, 245, 180, 140),
    "light_fringe": (255, 235, 140, 70),
    "shadow": (20, 18, 26, 180),
}

PALETTE_SELLA = {
    "skin": (215, 178, 158, 255),
    "skin_shadow": (175, 138, 120, 255),
    "hair": (185, 182, 186, 255),
    "hair_shadow": (140, 138, 142, 255),
    "eyes": (140, 142, 148, 255),
    "shawl": (125, 112, 98, 255),
    "shawl_highlight": (155, 142, 126, 255),
    "shawl_shadow": (88, 78, 68, 255),
    "dress": (95, 88, 82, 255),
    "apron": (135, 128, 118, 255),
    "charcoal": (24, 22, 24, 255),
    "charcoal_smudge": (45, 42, 45, 180),
    "boots": (52, 46, 42, 255),
    "shadow_thin": (25, 22, 30, 100),
}

PALETTE_KEEPER = {
    "crystalline_mask": (245, 250, 255, 255),
    "crystalline_glow": (180, 245, 255, 255),
    "halo_gold": (255, 215, 65, 255),
    "halo_light": (255, 245, 180, 255),
    "halo_cyan": (120, 230, 255, 190),
    "robe_white": (252, 254, 255, 255),
    "robe_mid": (210, 222, 236, 255),
    "robe_shadow": (155, 170, 190, 255),
    "gold_trim": (230, 180, 45, 255),
    "gold_shadow": (160, 115, 25, 255),
    "cyan_prism": (85, 215, 245, 255),
    # No shadow! Emits soft ambient radiant pool
    "radiant_pool": (255, 248, 210, 110),
    "radiant_core": (255, 255, 240, 170),
}

PALETTE_HOLLOW = {
    "skin": (212, 196, 186, 255),
    "skin_shadow": (172, 156, 146, 255),
    "eyes": (135, 138, 142, 255),
    "hair": (70, 68, 72, 255),
    "tunic": (102, 108, 118, 255),
    "tunic_shadow": (72, 78, 88, 255),
    "pants": (58, 60, 68, 255),
    "boots": (42, 40, 44, 255),
    "shadow_faint": (22, 22, 28, 80),
}


# =============================================================================
# 1. MIRA — THE SHATTERED SHADOW PROTAGONIST
# =============================================================================

def render_mira_layers(action: str = "idle", step: int = 0) -> Dict[str, Image.Image]:
    """
    Renders 32x32 Mira:
    - Shadow layer: Fractured living shadow fragment trailing behind feet, tendrils undulating.
    - Body layer: Agile frame, determined gaze with subtle pupil gleam.
    - Clothes layer: Dark hair with fluttering signature crimson ribbon, slate navy tunic, trousers.
    - Gear layer: Ribbon streamer tail and shadow wisps.
    """
    c_s = PixelCanvas(32, 32)
    c_b = PixelCanvas(32, 32)
    c_c = PixelCanvas(32, 32)
    c_g = PixelCanvas(32, 32)
    p = PALETTE_MIRA
    mid_x = 16

    bob_y = 0
    ribbon_flt = 0
    shadow_drift = 0
    leg_l = 0
    leg_r = 0
    arm_sway = 0

    if action == "idle":
        # 6-frame rhythmic breathing + living shadow pulsation
        bobs = [0, 1, 1, 0, 0, 0]
        r_flts = [0, 1, 1, 2, 1, 0]
        s_drifts = [0, 1, 2, 2, 1, 0]
        bob_y = bobs[step % 6]
        ribbon_flt = r_flts[step % 6]
        shadow_drift = s_drifts[step % 6]
    elif action in ("move", "run"):
        # 6-frame fluid platformer run cycle
        bobs = [1, 2, 0, 1, 2, 0]
        leg_l_offsets = [-3, 0, 4, -2, 1, 3]
        leg_r_offsets = [4, -2, 1, 3, -3, 0]
        r_flts = [2, 3, 4, 3, 2, 1]
        s_drifts = [2, 3, 4, 3, 2, 1]
        bob_y = bobs[step % 6]
        leg_l = leg_l_offsets[step % 6]
        leg_r = leg_r_offsets[step % 6]
        ribbon_flt = r_flts[step % 6]
        shadow_drift = s_drifts[step % 6]
        arm_sway = 1 if step % 2 == 0 else -1
    elif action in ("jump", "shade_jump"):
        # 6-frame jump: prep, launch, apex, tuck, descent, land
        jump_y = [2, -1, -3, -4, -2, 1]
        bob_y = jump_y[step % 6]
        ribbon_flt = step % 4
        shadow_drift = 3
        leg_l = -2 if step in (2, 3) else 1
        leg_r = -1 if step in (2, 3) else 2
    elif action in ("shadow_step", "dash"):
        # 4-frame dissolved shadow phase forward
        bob_y = 1
        shadow_drift = 5
        ribbon_flt = 4

    head_y = 7 + bob_y
    torso_y = head_y + 6
    legs_y = torso_y + 6

    # --- 1. SHADOW LAYER (The Fractured Shadow Fragment) ---
    # Normal contact shadow
    c_s.draw_rect(mid_x - 4, 28, 8, 2, fill=p["shadow_core"])
    # Trailing fractured shadow fragment stretching backward with tendrils
    fx = mid_x - 3 - shadow_drift
    c_s.draw_rect(fx - 4, 27, 5 + shadow_drift, 3, fill=p["shadow_core"])
    # Wispy tendril tips
    c_s.put_pixel(fx - 6, 28, p["shadow_wisp"])
    c_s.put_pixel(fx - 5, 27, p["shadow_wisp"])
    c_s.put_pixel(fx - 7, 29, p["shadow_edge"])
    if shadow_drift > 2:
        c_s.put_pixel(fx - 8, 28, p["shadow_edge"])
        c_s.put_pixel(mid_x + 5, 28, p["shadow_wisp"])

    # --- 2. BODY LAYER (Skin, Face, Neck, Hands) ---
    # Face & Neck
    c_b.draw_rect(mid_x - 3, head_y, 6, 5, fill=p["skin"])
    c_b.draw_rect(mid_x - 2, head_y + 4, 4, 1, fill=p["skin_shadow"])
    # Determined eyes
    c_b.put_pixel(mid_x - 2, head_y + 2, p["eyes"])
    c_b.put_pixel(mid_x + 1, head_y + 2, p["eyes"])
    # Tiny pupil gleam
    c_b.put_pixel(mid_x - 2, head_y + 1, p["eye_gleam"])
    c_b.put_pixel(mid_x + 1, head_y + 1, p["eye_gleam"])
    # Hands / Arms
    c_b.draw_rect(mid_x - 4 + arm_sway, torso_y + 2, 2, 3, fill=p["skin"])
    c_b.draw_rect(mid_x + 3 - arm_sway, torso_y + 2, 2, 3, fill=p["skin"])

    # --- 3. CLOTHES LAYER (Hair, Ribbon, Tunic, Belt, Trousers, Boots) ---
    # Dark hair silhouette with fringe
    c_c.draw_rect(mid_x - 4, head_y - 2, 8, 3, fill=p["hair"])
    c_c.draw_line(mid_x - 4, head_y, mid_x - 4, head_y + 3, p["hair"])
    c_c.draw_line(mid_x + 3, head_y, mid_x + 3, head_y + 3, p["hair"])
    c_c.put_pixel(mid_x - 2, head_y - 2, p["hair_highlight"])
    c_c.put_pixel(mid_x + 1, head_y - 2, p["hair_highlight"])

    # Tunic (Slate Navy with folded collar)
    c_c.draw_rect(mid_x - 3, torso_y, 6, 5, fill=p["tunic"])
    c_c.draw_line(mid_x - 3, torso_y, mid_x + 2, torso_y, p["tunic_highlight"])
    c_c.draw_line(mid_x - 1, torso_y + 1, mid_x - 1, torso_y + 4, p["tunic_shadow"])
    # Belt
    c_c.draw_rect(mid_x - 3, torso_y + 4, 6, 1, fill=p["belt"])
    c_c.put_pixel(mid_x - 1, torso_y + 4, p["buckle"])

    # Trousers & Boots
    c_c.draw_rect(mid_x - 3, legs_y, 2, 4 + leg_l, fill=p["pants"], outline=p["pants_shadow"])
    c_c.draw_rect(mid_x + 1, legs_y, 2, 4 + leg_r, fill=p["pants"], outline=p["pants_shadow"])
    # Boots & wraps
    c_c.draw_rect(mid_x - 4, legs_y + 4 + leg_l, 3, 2, fill=p["boots"])
    c_c.draw_rect(mid_x + 1, legs_y + 4 + leg_r, 3, 2, fill=p["boots"])
    c_c.put_pixel(mid_x - 3, legs_y + 3 + leg_l, p["wraps"])
    c_c.put_pixel(mid_x + 2, legs_y + 3 + leg_r, p["wraps"])

    # --- 4. GEAR / RIBBON LAYER (Signature Crimson Ribbon) ---
    # Ribbon Knot on back of head
    rx = mid_x - 4
    ry = head_y - 1
    c_g.draw_rect(rx, ry, 2, 2, fill=p["ribbon"])
    c_g.put_pixel(rx, ry, p["ribbon_highlight"])
    # Ribbon Streamer trailing back
    c_g.draw_line(rx - 1, ry + 1, rx - 2 - ribbon_flt, ry + 2 + ribbon_flt, p["ribbon"])
    c_g.draw_line(rx - 2 - ribbon_flt, ry + 3 + ribbon_flt, rx - 4 - ribbon_flt, ry + 3 + ribbon_flt, p["ribbon_shadow"])
    c_g.put_pixel(rx - 5 - ribbon_flt, ry + 4 + ribbon_flt, p["ribbon_highlight"])

    return {
        "Shadow": c_s.image,
        "Body": c_b.image,
        "Clothes": c_c.image,
        "Gear": c_g.image,
    }


# =============================================================================
# 2. THE LAMP WARDEN — HALCYON PATROL ENFORCER
# =============================================================================

def render_warden_layers(action: str = "idle", step: int = 0) -> Dict[str, Image.Image]:
    """
    Renders 32x32 Lamp Warden:
    - Tall, rigid, authoritative silhouette.
    - Bone-white long greatcoat with polished brass pauldrons and gear trim.
    - Sterile porcelain visor with glowing amber/cyan optic slit.
    - Projector Staff / Heavy Lantern emitting directional erasing light.
    """
    c_s = PixelCanvas(32, 32)
    c_b = PixelCanvas(32, 32)
    c_c = PixelCanvas(32, 32)
    c_g = PixelCanvas(32, 32)
    p = PALETTE_WARDEN
    mid_x = 15

    bob_y = 0
    leg_l = 0
    leg_r = 0
    lantern_swing = 0
    beam_flare = 0

    if action == "idle":
        # Heavy deliberate mechanical idling
        bobs = [0, 0, 1, 1, 0, 0]
        bob_y = bobs[step % 6]
        beam_flare = step % 3
    elif action in ("move", "walk", "patrol"):
        # 6-frame heavy patrol march
        bobs = [1, 2, 0, 1, 2, 0]
        leg_l_offsets = [-3, 0, 3, -1, 0, 2]
        leg_r_offsets = [3, -1, 0, 2, -3, 0]
        swings = [0, 1, 2, 1, 0, -1]
        bob_y = bobs[step % 6]
        leg_l = leg_l_offsets[step % 6]
        leg_r = leg_r_offsets[step % 6]
        lantern_swing = swings[step % 6]
    elif action in ("alert", "search"):
        bob_y = 0
        lantern_swing = 3
        beam_flare = 3

    head_y = 4 + bob_y
    torso_y = head_y + 7
    legs_y = torso_y + 9

    # --- 1. SHADOW LAYER ---
    c_s.draw_rect(mid_x - 5, 28, 10, 3, fill=p["shadow"])

    # --- 2. BODY LAYER (Visor, Hands, Frame) ---
    # Porcelain Visor Faceplate
    c_b.draw_rect(mid_x - 3, head_y, 6, 6, fill=p["mask"], outline=p["mask_shadow"])
    # Glowing Optic Slit
    c_b.draw_line(mid_x - 2, head_y + 3, mid_x + 1, head_y + 3, p["optic_glow"])
    c_b.put_pixel(mid_x - 1, head_y + 3, p["optic_lens"])
    # Arm / Gauntlets
    c_b.draw_rect(mid_x - 6, torso_y + 2, 2, 4, fill=p["brass"])
    c_b.draw_rect(mid_x + 4, torso_y + 2, 2, 4, fill=p["brass"])

    # --- 3. CLOTHES LAYER (Greatcoat, Pauldrons, Trim) ---
    # High Collar
    c_c.draw_rect(mid_x - 4, head_y + 5, 8, 2, fill=p["greatcoat"], outline=p["greatcoat_shadow"])
    # Brass Pauldrons (Shoulders)
    c_c.draw_rect(mid_x - 6, torso_y - 1, 3, 3, fill=p["brass"], outline=p["brass_shadow"])
    c_c.put_pixel(mid_x - 5, torso_y - 1, p["brass_highlight"])
    c_c.draw_rect(mid_x + 3, torso_y - 1, 3, 3, fill=p["brass"], outline=p["brass_shadow"])
    c_c.put_pixel(mid_x + 4, torso_y - 1, p["brass_highlight"])

    # Bone-white Long Greatcoat
    c_c.draw_rect(mid_x - 4, torso_y, 8, 8, fill=p["greatcoat"])
    c_c.draw_line(mid_x - 1, torso_y, mid_x - 1, torso_y + 7, p["greatcoat_shadow"])
    # Coat tails extending down
    c_c.draw_rect(mid_x - 5, torso_y + 8, 10, 4, fill=p["greatcoat_mid"], outline=p["greatcoat_shadow"])
    # Sturdy Enforcer Boots
    c_c.draw_rect(mid_x - 4, legs_y + 2 + leg_l, 3, 3, fill=p["boots"])
    c_c.draw_rect(mid_x + 1, legs_y + 2 + leg_r, 3, 3, fill=p["boots"])

    # --- 4. GEAR LAYER (Light Projector Staff & Heavy Lantern) ---
    # Staff Pole held in right arm
    px = mid_x + 7
    py = torso_y - 3 + lantern_swing
    c_g.draw_line(px, py - 6, px, py + 14, p["brass_shadow"])
    # Heavy Brass Lantern Housing
    c_g.draw_rect(px - 2, py - 5, 5, 6, fill=p["brass"], outline=p["brass_shadow"])
    c_g.put_pixel(px - 1, py - 5, p["brass_highlight"])
    c_g.put_pixel(px + 1, py - 5, p["brass_highlight"])
    # Glowing Core
    c_g.draw_rect(px - 1, py - 4, 3, 4, fill=p["lantern_glass"])
    c_g.put_pixel(px, py - 2, p["lantern_core"])
    # Forward Projected Light Beam / Cone
    c_g.draw_line(px + 3, py - 3, px + 7 + beam_flare, py - 5 - beam_flare, p["light_beam"])
    c_g.draw_line(px + 3, py - 1, px + 8 + beam_flare, py - 1, p["light_core"] if "light_core" in p else p["lantern_core"])
    c_g.draw_line(px + 3, py + 1, px + 7 + beam_flare, py + 3 + beam_flare, p["light_beam"])

    return {
        "Shadow": c_s.image,
        "Body": c_b.image,
        "Clothes": c_c.image,
        "Gear": c_g.image,
    }


# =============================================================================
# 3. SELLA — THE ELDERLY HOLLOW CHARCOAL ARTIST
# =============================================================================

def render_sella_layers(action: str = "idle", step: int = 0) -> Dict[str, Image.Image]:
    """
    Renders 32x32 Sella:
    - Frail, hunched, gentle elderly silhouette.
    - Layered woolen shawl in faded charcoal/sepia wrapped around shoulders.
    - Soft vacant yet warm eyes.
    - Blackened charcoal-stained fingertips holding a piece of drawing charcoal.
    - Thin faint ghost shadow reflecting memory loss.
    """
    c_s = PixelCanvas(32, 32)
    c_b = PixelCanvas(32, 32)
    c_c = PixelCanvas(32, 32)
    c_g = PixelCanvas(32, 32)
    p = PALETTE_SELLA
    mid_x = 15

    bob_y = 0
    arm_draw_x = 0
    arm_draw_y = 0
    leg_offset = 0

    if action == "idle":
        bobs = [0, 0, 1, 1, 0, 0]
        bob_y = bobs[step % 6]
    elif action in ("sketch", "draw"):
        # 6-frame rhythmic sketching against dark surface
        sketches_x = [0, 1, 2, 1, 0, -1]
        sketches_y = [0, -1, -2, -1, 0, 1]
        arm_draw_x = sketches_x[step % 6]
        arm_draw_y = sketches_y[step % 6]
        bob_y = 1 if step % 2 == 1 else 0
    elif action in ("move", "walk"):
        # Slow gentle shuffling gait
        bobs = [0, 1, 0, 1, 0, 1]
        bob_y = bobs[step % 6]
        leg_offset = 1 if step % 2 == 0 else -1

    head_y = 9 + bob_y
    torso_y = head_y + 5
    legs_y = torso_y + 7

    # --- 1. SHADOW LAYER (Thin Faint Ghost Shadow) ---
    c_s.draw_rect(mid_x - 4, 28, 8, 2, fill=p["shadow_thin"])

    # --- 2. BODY LAYER (Gentle Face, Wispy Gray Hair, Charcoal Hands) ---
    # Stooped Neck & Face
    c_b.draw_rect(mid_x - 3, head_y, 5, 4, fill=p["skin"])
    c_b.draw_rect(mid_x - 2, head_y + 3, 3, 1, fill=p["skin_shadow"])
    # Soft, distant eyes
    c_b.put_pixel(mid_x - 1, head_y + 2, p["eyes"])
    c_b.put_pixel(mid_x + 1, head_y + 2, p["eyes"])
    # Charcoal-stained drawing hand
    hx = mid_x + 4 + arm_draw_x
    hy = torso_y + 2 + arm_draw_y
    c_b.draw_rect(hx, hy, 2, 2, fill=p["skin"])
    c_b.put_pixel(hx + 1, hy + 1, p["charcoal"]) # stained fingertips

    # --- 3. CLOTHES LAYER (Wispy Hair, Woolen Shawl, Apron, Skirt) ---
    # Wispy Gray Hair Bun & Strands
    c_c.draw_rect(mid_x - 4, head_y - 2, 6, 3, fill=p["hair"])
    c_c.put_pixel(mid_x - 2, head_y - 3, p["hair_shadow"])
    c_c.draw_line(mid_x - 4, head_y, mid_x - 4, head_y + 2, p["hair_shadow"])

    # Hunched Woolen Shawl
    c_c.draw_rect(mid_x - 5, torso_y - 1, 8, 5, fill=p["shawl"], outline=p["shawl_shadow"])
    c_c.put_pixel(mid_x - 4, torso_y - 1, p["shawl_highlight"])
    c_c.put_pixel(mid_x + 1, torso_y - 1, p["shawl_highlight"])

    # Long Faded Skirt & Smudged Apron
    c_c.draw_rect(mid_x - 4, torso_y + 4, 8, 7, fill=p["dress"])
    c_c.draw_rect(mid_x - 2, torso_y + 4, 4, 6, fill=p["apron"])
    # Charcoal Smudges on Apron
    c_c.put_pixel(mid_x - 1, torso_y + 6, p["charcoal_smudge"])
    c_c.put_pixel(mid_x + 1, torso_y + 8, p["charcoal_smudge"])

    # Modest Boots
    c_c.draw_rect(mid_x - 3 + leg_offset, 27, 2, 2, fill=p["boots"])
    c_c.draw_rect(mid_x + 1 - leg_offset, 27, 2, 2, fill=p["boots"])

    # --- 4. GEAR LAYER (The Charcoal Stick) ---
    c_g.draw_line(hx + 1, hy, hx + 3, hy - 1, p["charcoal"])
    # Subtle charcoal dust fleck
    if action in ("sketch", "draw"):
        c_g.put_pixel(hx + 4, hy - 2, p["charcoal_smudge"])

    return {
        "Shadow": c_s.image,
        "Body": c_b.image,
        "Clothes": c_c.image,
        "Gear": c_g.image,
    }


# =============================================================================
# 4. THE KEEPER OF LIGHT — GUARDIAN OF HEARTLIGHT
# =============================================================================

def render_keeper_layers(action: str = "idle", step: int = 0) -> Dict[str, Image.Image]:
    """
    Renders 32x32 The Keeper of Light:
    - Regal, majestic, imposing, eerily radiant.
    - NO DARK SHADOW: Soft luminous radiant pool of light beneath floating robes.
    - Ornate golden sun-disk / geometric halo behind head.
    - Grand pristine alabaster robes with gold filigree and cyan crystal prisms.
    """
    c_s = PixelCanvas(32, 32)
    c_b = PixelCanvas(32, 32)
    c_c = PixelCanvas(32, 32)
    c_g = PixelCanvas(32, 32)
    p = PALETTE_KEEPER
    mid_x = 16

    hover_y = 0
    halo_rot = 0
    robe_billow = 0
    offer_reach = 0

    if action == "idle":
        # 6-frame serene levitation + pulsing halo
        hovers = [0, -1, -2, -2, -1, 0]
        hover_y = hovers[step % 6]
        halo_rot = step % 4
        robe_billow = 1 if step % 2 == 1 else 0
    elif action in ("offer", "command"):
        hovers = [-1, -2, -2, -1, 0, -1]
        hover_y = hovers[step % 6]
        offer_reach = 2
        halo_rot = (step + 1) % 4
        robe_billow = 1
    elif action in ("move", "glide"):
        hovers = [-2, -3, -2, -1, -2, -3]
        hover_y = hovers[step % 6]
        robe_billow = 2
        halo_rot = (step + 2) % 4

    head_y = 6 + hover_y
    torso_y = head_y + 6
    robes_y = torso_y + 7

    # --- 1. SHADOW LAYER (Radiant Pool of Light - NO DARK SHADOW) ---
    c_s.draw_rect(mid_x - 6, 28, 12, 3, fill=p["radiant_pool"])
    c_s.draw_rect(mid_x - 4, 28, 8, 2, fill=p["radiant_core"])

    # --- 2. BODY LAYER (Crystalline Visage & Radiant Hands) ---
    # Crystalline Radiant Mask
    c_b.draw_rect(mid_x - 3, head_y, 6, 6, fill=p["crystalline_mask"])
    c_b.draw_line(mid_x - 2, head_y + 2, mid_x + 1, head_y + 2, p["crystalline_glow"])
    c_b.put_pixel(mid_x - 1, head_y + 3, p["crystalline_glow"])
    c_b.put_pixel(mid_x, head_y + 3, p["crystalline_glow"])

    # Elegant Floating Hands
    c_b.draw_rect(mid_x - 6, torso_y + 3, 2, 2, fill=p["crystalline_mask"])
    c_b.draw_rect(mid_x + 4 + offer_reach, torso_y + 2, 2, 2, fill=p["crystalline_mask"])

    # --- 3. CLOTHES LAYER (Grand Pristine Robes & Golden Brocade) ---
    # High Regal Collar
    c_c.draw_rect(mid_x - 4, head_y + 5, 8, 2, fill=p["gold_trim"])
    # Grand Flowing Vestments
    c_c.draw_rect(mid_x - 5, torso_y, 10, 7, fill=p["robe_white"])
    c_c.draw_line(mid_x - 5, torso_y, mid_x + 4, torso_y, p["gold_trim"])
    c_c.draw_line(mid_x, torso_y, mid_x, torso_y + 6, p["gold_trim"])

    # Billowing Hem with Gold & Cyan Crystal Prisms
    c_c.draw_rect(mid_x - 6 - robe_billow, robes_y, 12 + robe_billow * 2, 5, fill=p["robe_mid"])
    c_c.draw_line(mid_x - 6 - robe_billow, robes_y + 4, mid_x + 5 + robe_billow, robes_y + 4, p["gold_trim"])
    # Cyan Crystal Accents
    c_c.put_pixel(mid_x - 3, robes_y + 2, p["cyan_prism"])
    c_c.put_pixel(mid_x + 2, robes_y + 2, p["cyan_prism"])

    # --- 4. GEAR / HALO LAYER (Concentric Radiant Sun-Disk Halo) ---
    # Floating Halo Ring behind head
    hx = mid_x
    hy = head_y + 2
    c_g.draw_line(hx - 5, hy - 4, hx + 4, hy - 4, p["halo_gold"])
    c_g.draw_line(hx - 5, hy + 6, hx + 4, hy + 6, p["halo_gold"])
    c_g.draw_line(hx - 6, hy - 3, hx - 6, hy + 5, p["halo_gold"])
    c_g.draw_line(hx + 5, hy - 3, hx + 5, hy + 5, p["halo_gold"])
    # Radiant Halo Core Energy
    c_g.put_pixel(hx - 4, hy - 3, p["halo_light"])
    c_g.put_pixel(hx + 3, hy - 3, p["halo_light"])
    c_g.put_pixel(hx - 4, hy + 5, p["halo_cyan"])
    c_g.put_pixel(hx + 3, hy + 5, p["halo_cyan"])
    # Ray spikes
    if halo_rot % 2 == 0:
        c_g.put_pixel(hx, hy - 6, p["halo_light"])
        c_g.put_pixel(hx, hy + 8, p["halo_light"])
        c_g.put_pixel(hx - 8, hy + 1, p["halo_light"])
        c_g.put_pixel(hx + 7, hy + 1, p["halo_light"])

    return {
        "Shadow": c_s.image,
        "Body": c_b.image,
        "Clothes": c_c.image,
        "Gear": c_g.image,
    }


# =============================================================================
# 5. HOLLOW CITIZEN — AMBIENT NPC OF THE DIM QUARTER
# =============================================================================

def render_hollow_citizen_layers(action: str = "idle", step: int = 0) -> Dict[str, Image.Image]:
    """
    Renders 32x32 Hollow Citizen:
    - Slumped, vacant posture.
    - Drab factory linen tunic and work trousers.
    - Blank expression reflecting memory erasure.
    - Thinned ghost shadow.
    """
    c_s = PixelCanvas(32, 32)
    c_b = PixelCanvas(32, 32)
    c_c = PixelCanvas(32, 32)
    c_g = PixelCanvas(32, 32)
    p = PALETTE_HOLLOW
    mid_x = 16

    bob_y = 0
    leg_l = 0
    leg_r = 0

    if action == "idle":
        bobs = [0, 0, 1, 1, 0, 0]
        bob_y = bobs[step % 6]
    elif action in ("move", "walk", "work"):
        # Mechanical soulless walk cycle
        bobs = [1, 2, 0, 1, 2, 0]
        leg_l_offsets = [-2, 0, 2, -1, 0, 1]
        leg_r_offsets = [2, -1, 0, 1, -2, 0]
        bob_y = bobs[step % 6]
        leg_l = leg_l_offsets[step % 6]
        leg_r = leg_r_offsets[step % 6]

    head_y = 8 + bob_y
    torso_y = head_y + 5
    legs_y = torso_y + 6

    # --- 1. SHADOW LAYER (Faint Ghost Shadow) ---
    c_s.draw_rect(mid_x - 4, 28, 8, 2, fill=p["shadow_faint"])

    # --- 2. BODY LAYER (Vacant Face, Pale Hands) ---
    c_b.draw_rect(mid_x - 3, head_y, 6, 5, fill=p["skin"])
    c_b.draw_rect(mid_x - 2, head_y + 4, 4, 1, fill=p["skin_shadow"])
    # Blank, distant gaze
    c_b.put_pixel(mid_x - 2, head_y + 2, p["eyes"])
    c_b.put_pixel(mid_x + 1, head_y + 2, p["eyes"])
    # Hands
    c_b.draw_rect(mid_x - 4, torso_y + 3, 2, 2, fill=p["skin"])
    c_b.draw_rect(mid_x + 2, torso_y + 3, 2, 2, fill=p["skin"])

    # --- 3. CLOTHES LAYER (Hair, Factory Tunic, Trousers, Boots) ---
    # Dull cropped hair
    c_c.draw_rect(mid_x - 4, head_y - 2, 8, 3, fill=p["hair"])
    # Drab Factory Linen Tunic
    c_c.draw_rect(mid_x - 3, torso_y, 6, 5, fill=p["tunic"])
    c_c.draw_line(mid_x - 3, torso_y + 4, mid_x + 2, torso_y + 4, p["tunic_shadow"])
    # Work Trousers & Boots
    c_c.draw_rect(mid_x - 3, legs_y, 2, 4 + leg_l, fill=p["pants"])
    c_c.draw_rect(mid_x + 1, legs_y, 2, 4 + leg_r, fill=p["pants"])
    c_c.draw_rect(mid_x - 4, legs_y + 4 + leg_l, 3, 2, fill=p["boots"])
    c_c.draw_rect(mid_x + 1, legs_y + 4 + leg_r, 3, 2, fill=p["boots"])

    return {
        "Shadow": c_s.image,
        "Body": c_b.image,
        "Clothes": c_c.image,
        "Gear": c_g.image,
    }


# =============================================================================
# PROJECT BUILDER & ASSET PACK EXPORTER
# =============================================================================

FRAGMENTS_CHARACTERS = {
    "mira": {
        "name": "Mira",
        "description": "Protagonist with fractured living shadow and crimson ribbon",
        "render_fn": render_mira_layers,
        "animations": {
            "idle": {"frames": 6, "duration_ms": 140},
            "move": {"frames": 6, "duration_ms": 100},
            "jump": {"frames": 6, "duration_ms": 120},
            "shadow_step": {"frames": 4, "duration_ms": 90},
        },
    },
    "lamp_warden": {
        "name": "Lamp Warden",
        "description": "Halcyon patrol enforcer with porcelain visor and light projector lantern",
        "render_fn": render_warden_layers,
        "animations": {
            "idle": {"frames": 6, "duration_ms": 150},
            "move": {"frames": 6, "duration_ms": 130},
            "alert": {"frames": 4, "duration_ms": 110},
        },
    },
    "sella": {
        "name": "Sella",
        "description": "Elderly Hollow woman with woolen shawl and sketching charcoal",
        "render_fn": render_sella_layers,
        "animations": {
            "idle": {"frames": 6, "duration_ms": 160},
            "sketch": {"frames": 6, "duration_ms": 140},
            "walk": {"frames": 6, "duration_ms": 180},
        },
    },
    "keeper_of_light": {
        "name": "The Keeper of Light",
        "description": "Ruler of Halcyon with floating radiant halo, pristine vestments, and no shadow",
        "render_fn": render_keeper_layers,
        "animations": {
            "idle": {"frames": 6, "duration_ms": 150},
            "offer": {"frames": 6, "duration_ms": 140},
            "move": {"frames": 6, "duration_ms": 130},
        },
    },
    "hollow_citizen": {
        "name": "Hollow Citizen",
        "description": "Vacant ambient NPC of the Dim Quarter with thinned ghost shadow",
        "render_fn": render_hollow_citizen_layers,
        "animations": {
            "idle": {"frames": 6, "duration_ms": 170},
            "move": {"frames": 6, "duration_ms": 150},
        },
    },
}


def build_fragments_character_project(char_id: str) -> Tuple[AsepriteProject, Dict]:
    """Builds a complete multi-animation AsepriteProject for a Fragments character."""
    if char_id not in FRAGMENTS_CHARACTERS:
        raise ValueError(f"Unknown Fragments character: '{char_id}'. Available: {list(FRAGMENTS_CHARACTERS.keys())}")

    meta = FRAGMENTS_CHARACTERS[char_id]
    render_fn = meta["render_fn"]
    anims = meta["animations"]

    project = AsepriteProject(32, 32)
    project.set_layer_name(project.sprite.layers[0].name, "Shadow")
    project.add_layer("Body")
    project.add_layer("Clothes")
    project.add_layer("Gear")

    frame_cursor = 0
    for anim_name, anim_cfg in anims.items():
        anim_start = frame_cursor
        duration = anim_cfg["duration_ms"]
        f_count = anim_cfg["frames"]

        for f in range(f_count):
            layers = render_fn(action=anim_name, step=f)
            project.add_animation_frame(duration_ms=duration, layer_images=layers)
            frame_cursor += 1

        project.add_tag(anim_name, anim_start, frame_cursor - 1)

    return project, meta


def export_fragments_character_suite(
    char_id: str,
    output_dir: Union[str, Path],
    export_unity_copy_dir: Optional[Union[str, Path]] = None,
) -> Dict[str, Any]:
    """
    Renders, packages, and exports a complete character suite:
    - Layered .aseprite project
    - Sprite Sheet PNG + JSON
    - Full animated preview GIF
    - Tagged per-animation GIFs
    - Optionally mirrors output directly into Unity Assets directory.
    """
    out_path = Path(output_dir)
    out_path.mkdir(parents=True, exist_ok=True)

    project, meta = build_fragments_character_project(char_id)
    name = char_id

    # 1. Save .aseprite
    ase_file = out_path / f"{name}.aseprite"
    project.save(ase_file)

    # 2. Export Sprite Sheet
    sheet_png = out_path / f"{name}_sheet.png"
    sheet_json = out_path / f"{name}_sheet.json"
    sheet_meta = export_sprite_sheet_native(project, sheet_png, sheet_json, padding=1)

    # 3. Export Preview GIF
    gif_path = out_path / f"{name}_preview.gif"
    export_animated_gif(project, gif_path, scale=4)

    # 4. Export Tagged GIFs (idle, run, etc.)
    tag_gifs = export_tag_gifs(project, out_path, name, scale=4)

    summary = {
        "character_id": char_id,
        "name": meta["name"],
        "description": meta["description"],
        "dimensions": "32x32",
        "animations": list(meta["animations"].keys()),
        "total_frames": len(project.sprite.frames),
        "aseprite_file": str(ase_file),
        "sheet_png": str(sheet_png),
        "sheet_json": str(sheet_json),
        "preview_gif": str(gif_path),
        "tag_gifs": tag_gifs,
    }

    # 5. Mirror to Unity Assets if requested
    if export_unity_copy_dir:
        unity_dir = Path(export_unity_copy_dir) / char_id
        unity_dir.mkdir(parents=True, exist_ok=True)
        import shutil
        shutil.copy2(sheet_png, unity_dir / f"{name}_sheet.png")
        shutil.copy2(sheet_json, unity_dir / f"{name}_sheet.json")
        shutil.copy2(gif_path, unity_dir / f"{name}_preview.gif")
        summary["unity_export_dir"] = str(unity_dir)

    return summary
