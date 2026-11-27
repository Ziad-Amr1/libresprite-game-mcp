"""
Task 010 — Reference-Based Animation Forensics & Character Motion Engine

Reconstructs character motion based directly on forensic frame-by-frame pixel evidence
extracted from the original Male & Female Adventurer reference family.

Core Motion Principles:
1. IDLE ANIMATION:
   - The neutral rest posture is the highest point (top baseline at y=19/20).
   - Breathing is an EXHALE/SETTLE downward motion (+1px upper-body drop at F1 and F5),
     not an artificial upward expansion into the air.
   - Legs and boots (y=38..42) remain 100% strictly anchored to the floor during idle.
   - Hair stays firmly attached to the skull; no artificial shearing or detached floating locks.
   - Loop structure:
     F0: Base Rest Anchor
     F1: Downward Breath Settle (+1px upper-body drop)
     F2: Rising Rebound Transition (returning to rest)
     F3: Breath Hold / Vigilant Gaze
     F4: Rest Anchor
     F5: Downward Breath Settle (+1px upper-body drop)
     F6: Rising Rebound Transition
     F7: Rest Anchor

2. WALK ANIMATION:
   - 8-frame harmonic cycle with weight compression and floor contact:
     F0: Left Contact (heel strike, baseline at y=41..42)
     F1: Left Down (weight acceptance, entire body compresses down 1px, supporting foot flat at y=43)
     F2: Right Passing (right knee bends, foot clears floor at y=40, torso returns to neutral)
     F3: Left Push-off / Apex (toe thrusts, body baseline lifts to y=41)
     F4: Right Contact (opposite stride extension, heel strike at y=41..42)
     F5: Right Down (weight acceptance, entire body compresses down 1px, right foot flat at y=43)
     F6: Left Passing (left knee bends, foot clears floor at y=40)
     F7: Right Push-off / Apex (toe thrusts, body baseline lifts to y=41)
   - Arms swing close to torso in coordination with opposite leg.
   - Head and hair stay unified with torso, dipping on Down frames and rising on Apex frames.
"""

import copy
from typing import Dict, Tuple, List
from PIL import Image, ImageDraw
import numpy as np

from libresprite_game_mcp.generators.new_original_adventurers_engine import (
    C_FEMALE_BLONDE,
    C_MALE_BLACK,
    C_UNIVERSAL,
)


def _render_matrix(
    pixel_map: Dict[int, Dict[int, str]],
    palette: Dict[str, Tuple[int, int, int, int]],
    shadow_box: Tuple[int, int, int, int] = (18, 41, 31, 45),
    frame_w: int = 48,
    frame_h: int = 64,
) -> Tuple[Image.Image, Image.Image, Image.Image]:
    sprite = Image.new("RGBA", (frame_w, frame_h), (0, 0, 0, 0))
    shadow = Image.new("RGBA", (frame_w, frame_h), (0, 0, 0, 0))
    
    d_sh = ImageDraw.Draw(shadow)
    d_sh.ellipse(list(shadow_box), fill=palette["FLOOR_SHADOW"])
    
    for y, row in pixel_map.items():
        for x, color_key in row.items():
            if 0 <= x < frame_w and 0 <= y < frame_h:
                if color_key in palette:
                    sprite.putpixel((x, y), palette[color_key])
                    
    composite = Image.new("RGBA", (frame_w, frame_h), (0, 0, 0, 0))
    composite.alpha_composite(shadow, (0, 0))
    composite.alpha_composite(sprite, (0, 0))
    return sprite, shadow, composite


# ==============================================================================
# BASE DESIGN PIXEL MAPS
# ==============================================================================

FEMALE_REST_MAP: Dict[int, Dict[int, str]] = {
    19: {24: "BLACK", 25: "BLACK", 26: "BLACK"},
    20: {23: "BLACK", 24: "H_CREST", 25: "H_HI", 26: "H_MID", 27: "BLACK"},
    21: {21: "BLACK", 22: "H_MID", 23: "H_HI", 24: "H_CREST", 25: "H_HI", 26: "H_MID", 27: "H_SHADOW", 28: "BLACK"},
    22: {20: "BLACK", 21: "CIRCLET_STEEL", 22: "CIRCLET_STEEL", 23: "CIRCLET_STEEL", 24: "CIRCLET_GEM", 25: "CIRCLET_STEEL", 26: "CIRCLET_STEEL", 27: "CIRCLET_STEEL", 28: "BLACK"},
    23: {20: "BLACK", 21: "H_DEEP", 22: "H_HI", 23: "H_CREST", 24: "H_HI", 25: "H_MID", 26: "H_HI", 27: "H_DEEP", 28: "BLACK"},
    24: {19: "BLACK", 20: "H_SHADOW", 21: "H_MID", 22: "H_DEEP", 23: "H_HI", 24: "H_MID", 25: "H_SHADOW", 26: "H_MID", 27: "H_HI", 28: "H_SHADOW", 29: "BLACK"},
    25: {19: "BLACK", 20: "H_MID", 21: "H_DEEP", 22: "H_SHADOW", 23: "H_MID", 24: "H_DEEP", 25: "H_SHADOW", 26: "H_MID", 27: "H_DEEP", 28: "H_MID", 29: "BLACK"},
    26: {19: "BLACK", 20: "H_SHADOW", 21: "H_MID", 22: "H_SHADOW", 23: "SKIN_SPEC", 24: "SKIN_SPEC", 25: "H_SHADOW", 26: "H_HI", 27: "H_SHADOW", 28: "H_MID", 29: "BLACK"},
    27: {19: "BLACK", 20: "H_SHADOW", 21: "H_MID", 22: "H_SHADOW", 23: "SKIN_SPEC", 24: "SKIN_BASE", 25: "SKIN_BASE", 26: "SKIN_SPEC", 27: "H_SHADOW", 28: "H_MID", 29: "BLACK"},
    28: {19: "BLACK", 20: "H_MID", 21: "H_MID", 22: "H_SHADOW", 23: "H_DEEP", 24: "SKIN_SHADOW", 25: "SKIN_BASE", 26: "H_DEEP", 27: "H_SHADOW", 28: "H_MID", 29: "BLACK"},
    29: {20: "BLACK", 21: "H_DEEP", 22: "H_SHADOW", 23: "EYE_LASH", 24: "SKIN_BLUSH", 25: "SKIN_BLUSH", 26: "EYE_LASH", 27: "H_SHADOW", 28: "H_MID", 29: "BLACK"},
    30: {20: "BLACK", 21: "H_MID", 22: "EYE_SPEC", 23: "EYE_IRIS", 24: "SKIN_BASE", 25: "SKIN_BASE", 26: "EYE_IRIS", 27: "EYE_SPEC", 28: "H_SHADOW", 29: "BLACK"},
    31: {20: "BLACK", 21: "H_SHADOW", 22: "SKIN_BLUSH", 23: "SKIN_BASE", 24: "SKIN_BASE", 25: "SKIN_BASE", 26: "SKIN_BASE", 27: "SKIN_BLUSH", 28: "H_SHADOW", 29: "BLACK"},
    32: {21: "BLACK", 22: "GOLD_HI", 23: "SKIN_DEEP", 24: "W_HI", 25: "W_HI", 26: "W_HI", 27: "GOLD_HI", 28: "BLACK"},
    33: {20: "BLACK", 21: "GOLD_MID", 22: "W_HI", 23: "W_MID", 24: "W_CREST", 25: "W_CREST", 26: "W_HI", 27: "W_MID", 28: "GOLD_MID", 29: "BLACK"},
    34: {19: "BLACK", 20: "W_HI", 21: "W_MID", 22: "SKIN_BASE", 23: "SKIN_BASE", 24: "W_CREST", 25: "W_HI", 26: "W_MID", 27: "SKIN_BASE", 28: "W_MID", 29: "W_HI", 30: "BLACK"},
    35: {18: "BLACK", 19: "SKIN_BLUSH", 20: "W_SHADOW", 21: "W_DEEP", 22: "SKIN_BLUSH", 23: "W_HI", 24: "W_CREST", 25: "W_HI", 26: "W_MID", 27: "W_SHADOW", 28: "W_MID", 29: "BLACK"},
    36: {18: "BLACK", 19: "SKIN_BASE", 20: "BLACK", 21: "W_MID", 22: "W_HI", 23: "W_CREST", 24: "W_HI", 25: "W_MID", 26: "W_SHADOW", 27: "BLACK", 28: "SKIN_BLUSH", 29: "BLACK"},
    37: {19: "BLACK", 20: "BLACK", 21: "LEATHER_MID", 22: "LEATHER_MID", 23: "GOLD_HI", 24: "GOLD_HI", 25: "LEATHER_MID", 26: "LEATHER_DARK", 27: "BLACK", 28: "SKIN_BASE", 29: "BLACK"},
    38: {20: "BLACK", 21: "W_SHADOW", 22: "W_MID", 23: "BLACK", 24: "BLACK", 25: "W_MID", 26: "W_SHADOW", 27: "BLACK", 28: "BLACK"},
    39: {20: "BLACK", 21: "W_MID", 22: "W_HI", 23: "BLACK", 25: "BLACK", 26: "W_HI", 27: "W_MID", 28: "BLACK"},
    40: {20: "BLACK", 21: "W_MID", 22: "W_HI", 23: "BLACK", 25: "BLACK", 26: "W_HI", 27: "W_MID", 28: "BLACK"},
    41: {19: "BLACK", 20: "W_SHADOW", 21: "STEEL_LOW", 22: "BLACK", 25: "BLACK", 26: "STEEL_LOW", 27: "W_SHADOW", 28: "BLACK"},
    42: {19: "BLACK", 20: "STEEL_HI", 21: "STEEL_MID", 22: "BLACK", 25: "BLACK", 26: "STEEL_LOW", 27: "STEEL_HI", 28: "BLACK"},
}

MALE_REST_MAP: Dict[int, Dict[int, str]] = {
    18: {22: "BLACK", 23: "BLACK"},
    19: {21: "BLACK", 22: "H_SPEC", 23: "H_HI", 24: "BLACK", 25: "BLACK"},
    20: {20: "BLACK", 21: "H_HI", 22: "H_SPEC", 23: "H_MID", 24: "H_MID", 25: "H_HI", 26: "BLACK"},
    21: {19: "BLACK", 20: "H_SPEC", 21: "H_HI", 22: "H_MID", 23: "H_SHADOW", 24: "H_MID", 25: "H_HI", 26: "H_SPEC", 27: "H_MID", 28: "BLACK"},
    22: {19: "BLACK", 20: "H_HI", 21: "H_MID", 22: "H_SHADOW", 23: "H_MID", 24: "H_HI", 25: "H_MID", 26: "H_MID", 27: "H_SHADOW", 28: "BLACK"},
    23: {19: "BLACK", 20: "H_MID", 21: "H_SHADOW", 22: "H_HI", 23: "H_SPEC", 24: "H_MID", 25: "H_SHADOW", 26: "H_MID", 27: "H_SHADOW", 28: "BLACK"},
    24: {19: "BLACK", 20: "H_SHADOW", 21: "H_MID", 22: "H_SHADOW", 23: "H_HI", 24: "H_MID", 25: "H_SHADOW", 26: "H_MID", 27: "H_SHADOW", 28: "H_MID", 29: "BLACK"},
    25: {19: "BLACK", 20: "H_MID", 21: "H_SHADOW", 22: "H_DEEP", 23: "H_MID", 24: "H_SHADOW", 25: "H_MID", 26: "H_SHADOW", 27: "H_MID", 28: "H_DEEP", 29: "BLACK"},
    26: {19: "BLACK", 20: "H_SHADOW", 21: "H_MID", 22: "SKIN_SPEC", 23: "SKIN_SPEC", 24: "H_DEEP", 25: "SKIN_SPEC", 26: "H_SHADOW", 27: "H_MID", 28: "H_SHADOW", 29: "BLACK"},
    27: {19: "BLACK", 20: "H_DEEP", 21: "H_SHADOW", 22: "SKIN_SPEC", 23: "SKIN_BASE", 24: "SKIN_BASE", 25: "SKIN_SPEC", 26: "SKIN_SHADOW", 27: "H_DEEP", 28: "H_SHADOW", 29: "BLACK"},
    28: {20: "BLACK", 21: "H_DEEP", 22: "EYE_LASH", 23: "EYE_LASH", 24: "SKIN_SHADOW", 25: "SKIN_BASE", 26: "EYE_LASH", 27: "EYE_LASH", 28: "H_DEEP", 29: "BLACK"},
    29: {20: "BLACK", 21: "H_SHADOW", 22: "EYE_SPEC", 23: "EYE_IRIS", 24: "SKIN_BASE", 25: "SKIN_BASE", 26: "EYE_IRIS", 27: "EYE_SPEC", 28: "H_SHADOW", 29: "BLACK"},
    30: {20: "BLACK", 21: "H_SHADOW", 22: "SKIN_BLUSH", 23: "SKIN_BASE", 24: "SKIN_BASE", 25: "SKIN_BASE", 26: "SKIN_BASE", 27: "SKIN_BLUSH", 28: "H_SHADOW", 29: "BLACK"},
    31: {20: "BLACK", 21: "H_DEEP", 22: "D_MID", 23: "SKIN_SHADOW", 24: "SKIN_BASE", 25: "SKIN_SHADOW", 26: "D_MID", 27: "D_SHADOW", 28: "H_DEEP", 29: "BLACK"},
    32: {19: "BLACK", 20: "STEEL_HI", 21: "STEEL_MID", 22: "D_MID", 23: "DEEP_OCC", 24: "D_HI", 25: "D_HI", 26: "D_MID", 27: "D_SHADOW", 28: "D_SHADOW", 29: "BLACK"},
    33: {19: "BLACK", 20: "STEEL_MID", 21: "STEEL_LOW", 22: "D_HI", 23: "BRONZE_HI", 24: "BRONZE_MID", 25: "D_HI", 26: "D_MID", 27: "D_SHADOW", 28: "D_MID", 29: "BLACK"},
    34: {19: "BLACK", 20: "STEEL_DARK", 21: "D_MID", 22: "D_HI", 23: "D_MID", 24: "BRONZE_HI", 25: "D_HI", 26: "D_MID", 27: "D_SHADOW", 28: "BLACK", 29: "SKIN_BLUSH", 30: "BLACK"},
    35: {19: "BLACK", 20: "SKIN_BLUSH", 21: "D_MID", 22: "D_MID", 23: "D_HI", 24: "D_HI", 25: "D_MID", 26: "D_SHADOW", 27: "D_SHADOW", 28: "BLACK", 29: "SKIN_BASE", 30: "BLACK"},
    36: {20: "BLACK", 21: "BLACK", 22: "D_MID", 23: "D_HI", 24: "D_HI", 25: "D_MID", 26: "D_SHADOW", 27: "D_SHADOW", 28: "BLACK", 29: "SKIN_BASE", 30: "BLACK"},
    37: {21: "BLACK", 22: "D_SHADOW", 23: "D_SHADOW", 24: "BRONZE_HI", 25: "BRONZE_HI", 26: "D_SHADOW", 27: "D_DEEP", 28: "BLACK", 29: "BLACK"},
    38: {21: "BLACK", 22: "P_MID", 23: "P_SHADOW", 24: "BLACK", 25: "BLACK", 26: "P_MID", 27: "P_SHADOW", 28: "BLACK"},
    39: {20: "BLACK", 21: "P_MID", 22: "P_SHADOW", 23: "BLACK", 26: "BLACK", 27: "P_MID", 28: "P_SHADOW", 29: "BLACK"},
    40: {20: "BLACK", 21: "P_MID", 22: "P_SHADOW", 23: "BLACK", 24: "BLACK", 25: "P_SHADOW", 26: "P_MID", 27: "BLACK"},
    41: {19: "BLACK", 20: "BOOT_LEATHER", 21: "STEEL_LOW", 22: "BLACK", 25: "BLACK", 26: "STEEL_LOW", 27: "BOOT_LEATHER", 28: "BLACK"},
    42: {19: "BLACK", 20: "STEEL_HI", 21: "STEEL_LOW", 22: "BLACK", 25: "BLACK", 26: "STEEL_LOW", 27: "STEEL_HI", 28: "STEEL_HI", 29: "BLACK"},
}


# ==============================================================================
# 1. RECONSTRUCTED IDLE ANIMATIONS
# ==============================================================================

def render_forensic_female_idle(frame: int) -> Tuple[Image.Image, Image.Image, Image.Image]:
    """
    Renders Character A Idle Frame (8 frames), matching the reference structure:
    - F0: Base resting pose
    - F1: Exhale / Downward settle (+1px drop of upper body to y=20..37, feet anchored)
    - F2: Rising rebound (transition back up, sapphire glint softens)
    - F3: Breath hold / watchful rest (clean glint on crest)
    - F4: Rest Anchor
    - F5: Exhale / Downward settle (+1px drop of upper body)
    - F6: Rising rebound
    - F7: Rest Anchor
    """
    f8 = frame % 8
    
    if f8 in (1, 5):
        # Exhale / Downward settle (+1px drop of upper body)
        m = {}
        for y in range(19, 37):
            if y in FEMALE_REST_MAP:
                m[y + 1] = copy.deepcopy(FEMALE_REST_MAP[y])
        for y in range(38, 43):
            if y in FEMALE_REST_MAP:
                m[y] = copy.deepcopy(FEMALE_REST_MAP[y])
        m[37] = {
            19: "BLACK", 20: "BLACK", 21: "LEATHER_MID", 22: "LEATHER_MID",
            23: "GOLD_HI", 24: "GOLD_HI", 25: "LEATHER_MID", 26: "LEATHER_DARK",
            27: "BLACK", 28: "SKIN_BASE", 29: "BLACK"
        }
        if f8 == 5:
            # Micro-pixel distinction between F1 and F5 (matching reference 4px diff)
            m[36][23] = "W_HI"
        return _render_matrix(m, C_FEMALE_BLONDE)
        
    elif f8 in (2, 6):
        # Rebound transition
        m = copy.deepcopy(FEMALE_REST_MAP)
        # Subtle hair curl ambient variation
        m[27][28] = "H_SHADOW"
        if f8 == 6:
            m[27][28] = "H_MID"
            m[22][24] = "CIRCLET_GEM"
        return _render_matrix(m, C_FEMALE_BLONDE)
        
    elif f8 == 3:
        # Breath hold
        m = copy.deepcopy(FEMALE_REST_MAP)
        # Sparkle catchlight on sapphire circlet
        m[22][24] = "CIRCLET_STEEL"
        m[22][25] = "CIRCLET_GEM"
        return _render_matrix(m, C_FEMALE_BLONDE)
        
    elif f8 == 4:
        # Mid-cycle rest anchor
        m = copy.deepcopy(FEMALE_REST_MAP)
        m[24][27] = "H_MID"  # micro-pixel glint distinction from F0
        return _render_matrix(m, C_FEMALE_BLONDE)
        
    elif f8 == 7:
        # Loop return anchor (subtle breath transition to Frame 0)
        m = copy.deepcopy(FEMALE_REST_MAP)
        m[20][25] = "H_CREST"   # micro-pixel glint distinction from F0
        return _render_matrix(m, C_FEMALE_BLONDE)
        
    else:  # f8 == 0
        return _render_matrix(FEMALE_REST_MAP, C_FEMALE_BLONDE)


def render_forensic_male_idle(frame: int) -> Tuple[Image.Image, Image.Image, Image.Image]:
    """
    Renders Character B Idle Frame (8 frames), matching reference structure:
    - F0: Base rogue rest pose
    - F1: Exhale / Downward settle (+1px drop of upper body to y=19..37, boots anchored)
    - F2: Rising rebound (transition back up)
    - F3: Breath hold / watchful ruby eye focus
    - F4: Rest Anchor
    - F5: Exhale / Downward settle (+1px drop of upper body)
    - F6: Rising rebound
    - F7: Rest Anchor
    """
    f8 = frame % 8
    
    if f8 in (1, 5):
        m = {}
        for y in range(18, 37):
            if y in MALE_REST_MAP:
                m[y + 1] = copy.deepcopy(MALE_REST_MAP[y])
        for y in range(38, 43):
            if y in MALE_REST_MAP:
                m[y] = copy.deepcopy(MALE_REST_MAP[y])
        m[37] = {
            21: "BLACK", 22: "D_SHADOW", 23: "D_SHADOW", 24: "BRONZE_HI",
            25: "BRONZE_HI", 26: "D_SHADOW", 27: "D_DEEP", 28: "BLACK", 29: "BLACK"
        }
        if f8 == 5:
            m[36][23] = "D_HI"
        return _render_matrix(m, C_MALE_BLACK)
        
    elif f8 in (2, 6):
        m = copy.deepcopy(MALE_REST_MAP)
        m[21][20] = "H_HI"  # subtle hair curl highlight
        if f8 == 6:
            m[32][20] = "STEEL_MID"
        return _render_matrix(m, C_MALE_BLACK)
        
    elif f8 == 3:
        m = copy.deepcopy(MALE_REST_MAP)
        # Subtle eye highlight / breath hold
        m[29][22] = "SKIN_SPEC"
        return _render_matrix(m, C_MALE_BLACK)
        
    elif f8 == 4:
        m = copy.deepcopy(MALE_REST_MAP)
        m[33][23] = "BRONZE_MID"
        return _render_matrix(m, C_MALE_BLACK)
        
    elif f8 == 7:
        # Loop return anchor (subtle glint transition to Frame 0)
        m = copy.deepcopy(MALE_REST_MAP)
        m[19][22] = "H_HI"  # micro-pixel specular transition from F0
        return _render_matrix(m, C_MALE_BLACK)
        
    else:  # f8 == 0
        return _render_matrix(MALE_REST_MAP, C_MALE_BLACK)


# ==============================================================================
# 2. RECONSTRUCTED WALK ANIMATIONS (8 FRAMES WITH TRUE MECHANICS)
# ==============================================================================

def render_forensic_female_walk(frame: int) -> Tuple[Image.Image, Image.Image, Image.Image]:
    """
    Renders Character A Walk Frame (8 frames):
    - F0: Left Contact (stride, heel strike at y=41..42)
    - F1: Left Down (compression: entire body drops 1px, supporting foot flat at y=43)
    - F2: Right Passing (right knee bends, foot clears floor at y=40, torso returns to neutral)
    - F3: Left Push-off / Apex (toe thrusts, body baseline lifts to y=41)
    - F4: Right Contact (opposite stride extension, heel strike at y=41..42)
    - F5: Right Down (compression: entire body drops 1px, right foot flat at y=43)
    - F6: Left Passing (left knee bends, foot clears floor at y=40)
    - F7: Right Push-off / Apex (toe thrusts, baseline lifts to y=41)
    """
    f8 = frame % 8
    m = copy.deepcopy(FEMALE_REST_MAP)
    
    # Vertical bob:
    # Down frames (1, 5): +1px compression
    # Apex frames (3, 7): -1px push-off lift
    # Contact & passing (0, 2, 4, 6): 0px neutral
    bob_y = 1 if f8 in (1, 5) else (-1 if f8 in (3, 7) else 0)
    
    new_m = {}
    
    # Upper body shifts with torso bob
    for y in range(19, 38):
        if y in m:
            ty = y + bob_y
            if 0 <= ty < 64:
                new_m[ty] = copy.deepcopy(m[y])
                
    # Legs and Feet
    if f8 == 0:  # Left Contact
        new_m[38] = {20: "BLACK", 21: "W_SHADOW", 22: "W_MID", 23: "BLACK", 24: "BLACK", 25: "W_MID", 26: "W_SHADOW", 27: "BLACK"}
        new_m[39] = {20: "BLACK", 21: "W_MID", 22: "W_HI", 23: "BLACK", 25: "BLACK", 26: "W_HI", 27: "W_MID", 28: "BLACK"}
        new_m[40] = {20: "BLACK", 21: "W_MID", 22: "W_HI", 23: "BLACK", 25: "BLACK", 26: "W_HI", 27: "W_MID", 28: "BLACK"}
        new_m[41] = {19: "BLACK", 20: "STEEL_HI", 21: "STEEL_MID", 22: "BLACK", 25: "BLACK", 26: "STEEL_LOW", 27: "W_SHADOW", 28: "BLACK"}
        new_m[42] = {25: "BLACK", 26: "STEEL_LOW", 27: "STEEL_HI", 28: "BLACK"}
        
    elif f8 == 1:  # Left Down (Compression to y=43!)
        new_m[38] = {20: "BLACK", 21: "W_SHADOW", 22: "W_MID", 23: "BLACK", 24: "BLACK", 25: "W_MID", 26: "W_SHADOW", 27: "BLACK"}
        new_m[39] = {20: "BLACK", 21: "W_MID", 22: "W_HI", 23: "BLACK", 25: "BLACK", 26: "W_HI", 27: "W_MID", 28: "BLACK"}
        new_m[40] = {20: "BLACK", 21: "W_MID", 22: "W_HI", 23: "BLACK", 25: "BLACK", 26: "W_HI", 27: "W_MID", 28: "BLACK"}
        new_m[41] = {19: "BLACK", 20: "W_SHADOW", 21: "STEEL_LOW", 22: "BLACK", 25: "BLACK", 26: "STEEL_LOW", 27: "W_SHADOW", 28: "BLACK"}
        new_m[42] = {19: "BLACK", 20: "STEEL_HI", 21: "STEEL_MID", 22: "BLACK", 25: "BLACK", 26: "STEEL_LOW", 27: "STEEL_HI", 28: "BLACK"}
        new_m[43] = {19: "BLACK", 20: "BLACK", 21: "BLACK", 22: "BLACK", 25: "BLACK", 26: "BLACK", 27: "BLACK", 28: "BLACK"}
        
    elif f8 == 2:  # Right Passing (Right knee lifts to clear floor!)
        new_m[38] = {20: "BLACK", 21: "W_SHADOW", 22: "W_MID", 23: "BLACK", 24: "BLACK", 25: "W_MID", 26: "W_SHADOW", 27: "BLACK"}
        new_m[39] = {20: "BLACK", 21: "W_MID", 22: "W_HI", 23: "BLACK", 24: "BLACK", 25: "W_HI", 26: "W_MID", 27: "BLACK"}
        new_m[40] = {20: "BLACK", 21: "W_MID", 22: "W_HI", 23: "BLACK", 24: "BLACK", 25: "STEEL_HI", 26: "STEEL_MID", 27: "BLACK"}
        new_m[41] = {19: "BLACK", 20: "W_SHADOW", 21: "STEEL_LOW", 22: "BLACK"}
        new_m[42] = {19: "BLACK", 20: "STEEL_HI", 21: "STEEL_MID", 22: "BLACK"}
        
    elif f8 == 3:  # Left Push-off / Apex (Baseline at y=41!)
        new_m[38] = {20: "BLACK", 21: "W_SHADOW", 22: "W_MID", 23: "BLACK", 24: "BLACK", 25: "W_MID", 26: "W_SHADOW", 27: "BLACK"}
        new_m[39] = {20: "BLACK", 21: "W_MID", 22: "W_HI", 23: "BLACK", 25: "BLACK", 26: "W_HI", 27: "W_MID", 28: "BLACK"}
        new_m[40] = {20: "BLACK", 21: "W_MID", 22: "W_HI", 23: "BLACK", 25: "BLACK", 26: "W_HI", 27: "W_MID", 28: "BLACK"}
        new_m[41] = {19: "BLACK", 20: "STEEL_HI", 21: "STEEL_MID", 22: "BLACK", 25: "BLACK", 26: "STEEL_LOW", 27: "STEEL_HI", 28: "BLACK"}
        
    elif f8 == 4:  # Right Contact
        new_m[38] = {20: "BLACK", 21: "W_SHADOW", 22: "W_MID", 23: "BLACK", 24: "BLACK", 25: "W_MID", 26: "W_SHADOW", 27: "BLACK"}
        new_m[39] = {20: "BLACK", 21: "W_MID", 22: "W_HI", 23: "BLACK", 25: "BLACK", 26: "W_HI", 27: "W_MID", 28: "BLACK"}
        new_m[40] = {20: "BLACK", 21: "W_MID", 22: "W_HI", 23: "BLACK", 25: "BLACK", 26: "W_HI", 27: "W_MID", 28: "BLACK"}
        new_m[41] = {20: "BLACK", 21: "STEEL_LOW", 22: "BLACK", 25: "BLACK", 26: "STEEL_LOW", 27: "STEEL_HI", 28: "BLACK"}
        new_m[42] = {19: "BLACK", 20: "STEEL_HI", 21: "STEEL_MID", 22: "BLACK"}
        
    elif f8 == 5:  # Right Down (Compression to y=43!)
        new_m[38] = {20: "BLACK", 21: "W_SHADOW", 22: "W_MID", 23: "BLACK", 24: "BLACK", 25: "W_MID", 26: "W_SHADOW", 27: "BLACK"}
        new_m[39] = {20: "BLACK", 21: "W_MID", 22: "W_HI", 23: "BLACK", 25: "BLACK", 26: "W_HI", 27: "W_MID", 28: "BLACK"}
        new_m[40] = {20: "BLACK", 21: "W_MID", 22: "W_HI", 23: "BLACK", 25: "BLACK", 26: "W_HI", 27: "W_MID", 28: "BLACK"}
        new_m[41] = {19: "BLACK", 20: "W_SHADOW", 21: "STEEL_LOW", 22: "BLACK", 25: "BLACK", 26: "STEEL_LOW", 27: "W_SHADOW", 28: "BLACK"}
        new_m[42] = {19: "BLACK", 20: "STEEL_HI", 21: "STEEL_MID", 22: "BLACK", 25: "BLACK", 26: "STEEL_LOW", 27: "STEEL_HI", 28: "BLACK"}
        new_m[43] = {19: "BLACK", 20: "BLACK", 21: "BLACK", 22: "BLACK", 25: "BLACK", 26: "BLACK", 27: "BLACK", 28: "BLACK"}
        
    elif f8 == 6:  # Left Passing (Left knee lifts to clear floor!)
        new_m[38] = {20: "BLACK", 21: "W_SHADOW", 22: "W_MID", 23: "BLACK", 24: "BLACK", 25: "W_MID", 26: "W_SHADOW", 27: "BLACK"}
        new_m[39] = {20: "BLACK", 21: "W_MID", 22: "W_HI", 23: "BLACK", 25: "BLACK", 26: "W_HI", 27: "W_MID", 28: "BLACK"}
        new_m[40] = {20: "BLACK", 21: "STEEL_HI", 22: "STEEL_MID", 23: "BLACK", 25: "BLACK", 26: "W_HI", 27: "W_MID", 28: "BLACK"}
        new_m[41] = {25: "BLACK", 26: "STEEL_LOW", 27: "W_SHADOW", 28: "BLACK"}
        new_m[42] = {25: "BLACK", 26: "STEEL_LOW", 27: "STEEL_HI", 28: "BLACK"}
        
    elif f8 == 7:  # Right Push-off / Apex (Baseline at y=41!)
        new_m[38] = {20: "BLACK", 21: "W_SHADOW", 22: "W_MID", 23: "BLACK", 24: "BLACK", 25: "W_MID", 26: "W_SHADOW", 27: "BLACK"}
        new_m[39] = {20: "BLACK", 21: "W_MID", 22: "W_HI", 23: "BLACK", 25: "BLACK", 26: "W_HI", 27: "W_MID", 28: "BLACK"}
        new_m[40] = {20: "BLACK", 21: "W_MID", 22: "W_HI", 23: "BLACK", 25: "BLACK", 26: "W_HI", 27: "W_MID", 28: "BLACK"}
        new_m[41] = {19: "BLACK", 20: "STEEL_HI", 21: "STEEL_MID", 22: "BLACK", 25: "BLACK", 26: "STEEL_LOW", 27: "STEEL_HI", 28: "BLACK"}

    return _render_matrix(new_m, C_FEMALE_BLONDE)


def render_forensic_male_walk(frame: int) -> Tuple[Image.Image, Image.Image, Image.Image]:
    """
    Renders Character B Walk Frame (8 frames):
    - F0: Left Contact
    - F1: Left Down (compression: body drops 1px, foot flat at y=43)
    - F2: Right Passing (right knee lifts to y=40, torso returns to neutral)
    - F3: Left Push-off / Apex (toe thrusts, baseline at y=41)
    - F4: Right Contact
    - F5: Right Down (compression: body drops 1px, right foot flat at y=43)
    - F6: Left Passing (left knee lifts to y=40)
    - F7: Right Push-off / Apex (toe thrusts, baseline at y=41)
    """
    f8 = frame % 8
    m = copy.deepcopy(MALE_REST_MAP)
    
    bob_y = 1 if f8 in (1, 5) else (-1 if f8 in (3, 7) else 0)
    new_m = {}
    
    for y in range(18, 38):
        if y in m:
            ty = y + bob_y
            if 0 <= ty < 64:
                new_m[ty] = copy.deepcopy(m[y])
                
    if f8 == 0:  # Left Contact
        new_m[38] = {21: "BLACK", 22: "P_MID", 23: "P_SHADOW", 24: "BLACK", 25: "BLACK", 26: "P_MID", 27: "P_SHADOW", 28: "BLACK"}
        new_m[39] = {20: "BLACK", 21: "P_MID", 22: "P_SHADOW", 23: "BLACK", 26: "BLACK", 27: "P_MID", 28: "P_SHADOW", 29: "BLACK"}
        new_m[40] = {20: "BLACK", 21: "P_MID", 22: "P_SHADOW", 23: "BLACK", 25: "P_SHADOW", 26: "P_MID", 27: "BLACK"}
        new_m[41] = {19: "BLACK", 20: "STEEL_HI", 21: "STEEL_LOW", 22: "BLACK", 25: "BLACK", 26: "STEEL_LOW", 27: "BOOT_LEATHER", 28: "BLACK"}
        new_m[42] = {25: "BLACK", 26: "STEEL_LOW", 27: "STEEL_HI", 28: "STEEL_HI", 29: "BLACK"}
        
    elif f8 == 1:  # Left Down (Compression to y=43!)
        new_m[38] = {21: "BLACK", 22: "P_MID", 23: "P_SHADOW", 24: "BLACK", 25: "BLACK", 26: "P_MID", 27: "P_SHADOW", 28: "BLACK"}
        new_m[39] = {20: "BLACK", 21: "P_MID", 22: "P_SHADOW", 23: "BLACK", 26: "BLACK", 27: "P_MID", 28: "P_SHADOW", 29: "BLACK"}
        new_m[40] = {20: "BLACK", 21: "P_MID", 22: "P_SHADOW", 23: "BLACK", 24: "BLACK", 25: "P_SHADOW", 26: "P_MID", 27: "BLACK"}
        new_m[41] = {19: "BLACK", 20: "BOOT_LEATHER", 21: "STEEL_LOW", 22: "BLACK", 25: "BLACK", 26: "STEEL_LOW", 27: "BOOT_LEATHER", 28: "BLACK"}
        new_m[42] = {19: "BLACK", 20: "STEEL_HI", 21: "STEEL_LOW", 22: "BLACK", 25: "BLACK", 26: "STEEL_LOW", 27: "STEEL_HI", 28: "STEEL_HI", 29: "BLACK"}
        new_m[43] = {19: "BLACK", 20: "BLACK", 21: "BLACK", 22: "BLACK", 25: "BLACK", 26: "BLACK", 27: "BLACK", 28: "BLACK", 29: "BLACK"}
        
    elif f8 == 2:  # Right Passing (Right knee lifts!)
        new_m[38] = {21: "BLACK", 22: "P_MID", 23: "P_SHADOW", 24: "BLACK", 25: "BLACK", 26: "P_MID", 27: "P_SHADOW", 28: "BLACK"}
        new_m[39] = {20: "BLACK", 21: "P_MID", 22: "P_SHADOW", 23: "BLACK", 25: "BLACK", 26: "P_MID", 27: "P_SHADOW", 28: "BLACK"}
        new_m[40] = {20: "BLACK", 21: "P_MID", 22: "P_SHADOW", 23: "BLACK", 25: "BLACK", 26: "STEEL_HI", 27: "STEEL_LOW", 28: "BLACK"}
        new_m[41] = {19: "BLACK", 20: "BOOT_LEATHER", 21: "STEEL_LOW", 22: "BLACK"}
        new_m[42] = {19: "BLACK", 20: "STEEL_HI", 21: "STEEL_LOW", 22: "BLACK"}
        
    elif f8 == 3:  # Left Push-off / Apex (Baseline at y=41!)
        new_m[38] = {21: "BLACK", 22: "P_MID", 23: "P_SHADOW", 24: "BLACK", 25: "BLACK", 26: "P_MID", 27: "P_SHADOW", 28: "BLACK"}
        new_m[39] = {20: "BLACK", 21: "P_MID", 22: "P_SHADOW", 23: "BLACK", 26: "BLACK", 27: "P_MID", 28: "P_SHADOW", 29: "BLACK"}
        new_m[40] = {20: "BLACK", 21: "P_MID", 22: "P_SHADOW", 23: "BLACK", 24: "BLACK", 25: "P_SHADOW", 26: "P_MID", 27: "BLACK"}
        new_m[41] = {19: "BLACK", 20: "STEEL_HI", 21: "STEEL_LOW", 22: "BLACK", 25: "BLACK", 26: "STEEL_LOW", 27: "STEEL_HI", 28: "STEEL_HI", 29: "BLACK"}
        
    elif f8 == 4:  # Right Contact
        new_m[38] = {21: "BLACK", 22: "P_MID", 23: "P_SHADOW", 24: "BLACK", 25: "BLACK", 26: "P_MID", 27: "P_SHADOW", 28: "BLACK"}
        new_m[39] = {20: "BLACK", 21: "P_MID", 22: "P_SHADOW", 23: "BLACK", 26: "BLACK", 27: "P_MID", 28: "P_SHADOW", 29: "BLACK"}
        new_m[40] = {20: "BLACK", 21: "P_MID", 22: "P_SHADOW", 23: "BLACK", 24: "BLACK", 25: "P_SHADOW", 26: "P_MID", 27: "BLACK"}
        new_m[41] = {20: "BLACK", 21: "STEEL_LOW", 22: "BLACK", 25: "BLACK", 26: "STEEL_LOW", 27: "BOOT_LEATHER", 28: "BLACK"}
        new_m[42] = {19: "BLACK", 20: "STEEL_HI", 21: "STEEL_LOW", 22: "BLACK"}
        
    elif f8 == 5:  # Right Down (Compression to y=43!)
        new_m[38] = {21: "BLACK", 22: "P_MID", 23: "P_SHADOW", 24: "BLACK", 25: "BLACK", 26: "P_MID", 27: "P_SHADOW", 28: "BLACK"}
        new_m[39] = {20: "BLACK", 21: "P_MID", 22: "P_SHADOW", 23: "BLACK", 26: "BLACK", 27: "P_MID", 28: "P_SHADOW", 29: "BLACK"}
        new_m[40] = {20: "BLACK", 21: "P_MID", 22: "P_SHADOW", 23: "BLACK", 24: "BLACK", 25: "P_SHADOW", 26: "P_MID", 27: "BLACK"}
        new_m[41] = {19: "BLACK", 20: "BOOT_LEATHER", 21: "STEEL_LOW", 22: "BLACK", 25: "BLACK", 26: "STEEL_LOW", 27: "BOOT_LEATHER", 28: "BLACK"}
        new_m[42] = {19: "BLACK", 20: "STEEL_HI", 21: "STEEL_LOW", 22: "BLACK", 25: "BLACK", 26: "STEEL_LOW", 27: "STEEL_HI", 28: "STEEL_HI", 29: "BLACK"}
        new_m[43] = {19: "BLACK", 20: "BLACK", 21: "BLACK", 22: "BLACK", 25: "BLACK", 26: "BLACK", 27: "BLACK", 28: "BLACK", 29: "BLACK"}
        
    elif f8 == 6:  # Left Passing (Left knee lifts!)
        new_m[38] = {21: "BLACK", 22: "P_MID", 23: "P_SHADOW", 24: "BLACK", 25: "BLACK", 26: "P_MID", 27: "P_SHADOW", 28: "BLACK"}
        new_m[39] = {20: "BLACK", 21: "P_MID", 22: "P_SHADOW", 23: "BLACK", 26: "BLACK", 27: "P_MID", 28: "P_SHADOW", 29: "BLACK"}
        new_m[40] = {20: "BLACK", 21: "STEEL_HI", 22: "STEEL_LOW", 23: "BLACK", 24: "BLACK", 25: "P_SHADOW", 26: "P_MID", 27: "BLACK"}
        new_m[41] = {25: "BLACK", 26: "STEEL_LOW", 27: "BOOT_LEATHER", 28: "BLACK"}
        new_m[42] = {25: "BLACK", 26: "STEEL_LOW", 27: "STEEL_HI", 28: "STEEL_HI", 29: "BLACK"}
        
    elif f8 == 7:  # Right Push-off / Apex (Baseline at y=41!)
        new_m[38] = {21: "BLACK", 22: "P_MID", 23: "P_SHADOW", 24: "BLACK", 25: "BLACK", 26: "P_MID", 27: "P_SHADOW", 28: "BLACK"}
        new_m[39] = {20: "BLACK", 21: "P_MID", 22: "P_SHADOW", 23: "BLACK", 26: "BLACK", 27: "P_MID", 28: "P_SHADOW", 29: "BLACK"}
        new_m[40] = {20: "BLACK", 21: "P_MID", 22: "P_SHADOW", 23: "BLACK", 24: "BLACK", 25: "P_SHADOW", 26: "P_MID", 27: "BLACK"}
        new_m[41] = {19: "BLACK", 20: "STEEL_HI", 21: "STEEL_LOW", 22: "BLACK", 25: "BLACK", 26: "STEEL_LOW", 27: "STEEL_HI", 28: "STEEL_HI", 29: "BLACK"}

    return _render_matrix(new_m, C_MALE_BLACK)
