"""
Task 011 — Corrected Forensic Motion Engine & Complete Character Anatomy

Fixes:
1. Complete Male Character Anatomy:
   - Full left arm articulation from shoulder pauldron (y=32..33) through upper doublet sleeve (y=34),
     forearm (y=35..36), and hand/knuckles (y=36..37) resting on the belt/hip.
   - Symmetrical arm volume and readable silhouette across all idle and walk frames.
2. Human Walk Cycle Correction:
   - Reconstructs true human walking mechanics extracted from reference ASCII forensics.
   - Single-supporting foot stance: on Down frames (F1 & F5), ONLY the lead supporting foot
     compresses to y=43, while the trailing leg flexes at the knee at y=40.
   - True passing poses: on F2 & F6, the passing knee lifts high and foot clears the floor (y=40).
   - Apex push-off: on F3 & F7, the trailing toe thrusts off, lifting the baseline to y=41.
   - Continuous natural loop rhythm between F7 and F0.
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

# FULLY CORRECTED MALE REST MAP (Complete Left Arm & Symmetrical Upper Body)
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
    
    # y=32: Shoulder tier — Left Pauldron (x: 19..21) & Right Shoulder (x: 28..30)
    32: {19: "BLACK", 20: "STEEL_HI", 21: "STEEL_MID", 22: "D_MID", 23: "DEEP_OCC", 24: "D_HI", 25: "D_HI", 26: "D_MID", 27: "D_SHADOW", 28: "D_SHADOW", 29: "D_MID", 30: "BLACK"},
    
    # y=33: Upper bicep sleeve beneath pauldron & Right sleeve
    33: {19: "BLACK", 20: "STEEL_MID", 21: "STEEL_LOW", 22: "D_HI", 23: "BRONZE_HI", 24: "BRONZE_MID", 25: "D_HI", 26: "D_MID", 27: "D_SHADOW", 28: "D_MID", 29: "D_MID", 30: "BLACK"},
    
    # y=34: Full upper arm connection: Left leather sleeve & Right sleeve
    34: {19: "BLACK", 20: "D_MID", 21: "D_SHADOW", 22: "D_HI", 23: "D_MID", 24: "BRONZE_HI", 25: "D_HI", 26: "D_MID", 27: "D_SHADOW", 28: "BLACK", 29: "SKIN_BLUSH", 30: "BLACK"},
    
    # y=35: Forearms & Hands: Left hand resting on belt/dagger hilt & Right hand on hip
    35: {18: "BLACK", 19: "SKIN_BLUSH", 20: "SKIN_BASE", 21: "D_SHADOW", 22: "D_MID", 23: "D_HI", 24: "D_HI", 25: "D_MID", 26: "D_SHADOW", 27: "D_SHADOW", 28: "BLACK", 29: "SKIN_BASE", 30: "BLACK"},
    
    # y=36: Hand volume & knuckles on both sides
    36: {18: "BLACK", 19: "SKIN_BLUSH", 20: "SKIN_BASE", 21: "BLACK", 22: "D_MID", 23: "D_HI", 24: "D_HI", 25: "D_MID", 26: "D_SHADOW", 27: "D_SHADOW", 28: "BLACK", 29: "SKIN_BASE", 30: "BLACK"},
    
    # y=37: Belt cinch with bottom arm contours on both sides
    37: {19: "BLACK", 20: "BLACK", 21: "BLACK", 22: "D_SHADOW", 23: "D_SHADOW", 24: "BRONZE_HI", 25: "BRONZE_HI", 26: "D_SHADOW", 27: "D_DEEP", 28: "BLACK", 29: "BLACK"},
    
    # y=38: Pelvis and inseam separation
    38: {21: "BLACK", 22: "P_MID", 23: "P_SHADOW", 24: "BLACK", 25: "BLACK", 26: "P_MID", 27: "P_SHADOW", 28: "BLACK"},
    39: {20: "BLACK", 21: "P_MID", 22: "P_SHADOW", 23: "BLACK", 26: "BLACK", 27: "P_MID", 28: "P_SHADOW", 29: "BLACK"},
    40: {20: "BLACK", 21: "P_MID", 22: "P_SHADOW", 23: "BLACK", 24: "BLACK", 25: "P_SHADOW", 26: "P_MID", 27: "BLACK"},
    41: {19: "BLACK", 20: "BOOT_LEATHER", 21: "STEEL_LOW", 22: "BLACK", 25: "BLACK", 26: "STEEL_LOW", 27: "BOOT_LEATHER", 28: "BLACK"},
    42: {19: "BLACK", 20: "STEEL_HI", 21: "STEEL_LOW", 22: "BLACK", 25: "BLACK", 26: "STEEL_LOW", 27: "STEEL_HI", 28: "STEEL_HI", 29: "BLACK"},
}


# ==============================================================================
# 1. IDLE ANIMATIONS
# ==============================================================================

def render_forensic_female_idle(frame: int) -> Tuple[Image.Image, Image.Image, Image.Image]:
    f8 = frame % 8
    
    if f8 in (1, 5):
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
            m[36][23] = "W_HI"
        return _render_matrix(m, C_FEMALE_BLONDE)
        
    elif f8 in (2, 6):
        m = copy.deepcopy(FEMALE_REST_MAP)
        m[27][28] = "H_SHADOW"
        if f8 == 6:
            m[27][28] = "H_MID"
            m[22][24] = "CIRCLET_GEM"
        return _render_matrix(m, C_FEMALE_BLONDE)
        
    elif f8 == 3:
        m = copy.deepcopy(FEMALE_REST_MAP)
        m[22][24] = "CIRCLET_STEEL"
        m[22][25] = "CIRCLET_GEM"
        return _render_matrix(m, C_FEMALE_BLONDE)
        
    elif f8 == 4:
        m = copy.deepcopy(FEMALE_REST_MAP)
        m[24][27] = "H_MID"
        return _render_matrix(m, C_FEMALE_BLONDE)
        
    elif f8 == 7:
        m = copy.deepcopy(FEMALE_REST_MAP)
        m[20][25] = "H_CREST"
        return _render_matrix(m, C_FEMALE_BLONDE)
        
    else:  # f8 == 0
        return _render_matrix(FEMALE_REST_MAP, C_FEMALE_BLONDE)


def render_forensic_male_idle(frame: int) -> Tuple[Image.Image, Image.Image, Image.Image]:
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
            19: "BLACK", 20: "BLACK", 21: "BLACK", 22: "D_SHADOW", 23: "D_SHADOW",
            24: "BRONZE_HI", 25: "BRONZE_HI", 26: "D_SHADOW", 27: "D_DEEP", 28: "BLACK", 29: "BLACK"
        }
        if f8 == 5:
            m[36][23] = "D_HI"
        return _render_matrix(m, C_MALE_BLACK)
        
    elif f8 in (2, 6):
        m = copy.deepcopy(MALE_REST_MAP)
        m[21][20] = "H_HI"
        if f8 == 6:
            m[32][20] = "STEEL_MID"
        return _render_matrix(m, C_MALE_BLACK)
        
    elif f8 == 3:
        m = copy.deepcopy(MALE_REST_MAP)
        m[29][22] = "SKIN_SPEC"
        return _render_matrix(m, C_MALE_BLACK)
        
    elif f8 == 4:
        m = copy.deepcopy(MALE_REST_MAP)
        m[33][23] = "BRONZE_MID"
        return _render_matrix(m, C_MALE_BLACK)
        
    elif f8 == 7:
        m = copy.deepcopy(MALE_REST_MAP)
        m[19][22] = "H_HI"
        return _render_matrix(m, C_MALE_BLACK)
        
    else:  # f8 == 0
        return _render_matrix(MALE_REST_MAP, C_MALE_BLACK)


# ==============================================================================
# 2. CORRECTED HUMAN WALK ANIMATIONS (SINGLE-STANCE MECHANICS)
# ==============================================================================

def render_forensic_female_walk(frame: int) -> Tuple[Image.Image, Image.Image, Image.Image]:
    """
    Renders Character A Walk Frame (8 frames) matching authentic human walk cycle:
    - F0: Right Heel Contact (Right foot touches y=42, Left foot tucked at row 40)
    - F1: Right Down / Compression (Weight accepted on Right foot at y=43, Left knee flexes)
    - F2: Left Passing (Right foot supports at y=42, Left knee bends high, foot clears floor at y=40)
    - F3: Right Push-off / Apex (Right toe thrusts, Left reaches forward, both at y=41, airborne apex)
    - F4: Left Heel Contact (Left foot touches y=42, Right foot tucked at row 40)
    - F5: Left Down / Compression (Weight accepted on Left foot at y=43, Right knee flexes)
    - F6: Right Passing (Left foot supports at y=42, Right knee bends high, foot clears floor at y=40)
    - F7: Left Push-off / Apex (Left toe thrusts, Right reaches forward, both at y=41, airborne apex)
    """
    f8 = frame % 8
    m = copy.deepcopy(FEMALE_REST_MAP)
    
    bob_y = 1 if f8 in (1, 5) else (-1 if f8 in (3, 7) else 0)
    new_m = {}
    
    # 1. Upper Body (Head, Hair, Circlet, Face, Torso, Shoulders): y=19..37
    for y in range(19, 38):
        if y in m:
            ty = y + bob_y
            if 0 <= ty < 64:
                new_m[ty] = copy.deepcopy(m[y])
                
    # 2. Arm Coordination during stride
    if f8 in (0, 1):
        if 36 + bob_y in new_m:
            new_m[36 + bob_y][19] = "SKIN_BASE"
        if 37 + bob_y in new_m:
            new_m[37 + bob_y][19] = "BLACK"
    elif f8 in (4, 5):
        if 36 + bob_y in new_m:
            new_m[36 + bob_y][29] = "SKIN_BASE"
        if 37 + bob_y in new_m:
            new_m[37 + bob_y][29] = "BLACK"

    # 3. Leg Mechanics — EXACT MATCH TO REFERENCE FORENSICS
    if f8 == 0:  # Right Contact (y=42)
        new_m[38] = {20: "BLACK", 21: "W_SHADOW", 22: "W_MID", 23: "BLACK", 24: "BLACK", 25: "W_MID", 26: "W_SHADOW", 27: "BLACK"}
        new_m[39] = {21: "BLACK", 22: "W_MID", 23: "BLACK", 25: "BLACK", 26: "W_HI", 27: "W_MID", 28: "BLACK"}
        new_m[40] = {21: "BLACK", 22: "BLACK", 25: "BLACK", 26: "W_HI", 27: "W_MID", 28: "BLACK"}
        new_m[41] = {25: "BLACK", 26: "STEEL_LOW", 27: "STEEL_HI", 28: "BLACK"}
        new_m[42] = {25: "BLACK", 26: "BLACK", 27: "BLACK", 28: "BLACK"}
        
    elif f8 == 1:  # Right Down (Compression to y=43 on RIGHT foot only!)
        new_m[38] = {21: "BLACK", 22: "W_SHADOW", 23: "W_MID", 24: "BLACK", 25: "W_MID", 26: "W_SHADOW", 27: "BLACK"}
        new_m[39] = {21: "BLACK", 22: "BLACK", 24: "BLACK", 25: "W_HI", 26: "W_MID", 27: "BLACK"}
        new_m[40] = {22: "BLACK", 23: "BLACK", 24: "BLACK", 25: "W_HI", 26: "W_MID", 27: "BLACK"}
        new_m[41] = {25: "BLACK", 26: "STEEL_LOW", 27: "STEEL_HI", 28: "BLACK"}
        new_m[42] = {25: "BLACK", 26: "STEEL_LOW", 27: "STEEL_HI", 28: "BLACK"}
        new_m[43] = {25: "BLACK", 26: "BLACK", 27: "BLACK", 28: "BLACK"}
        
    elif f8 == 2:  # Left Passing (Right supports at y=42, Left foot tucked at y=40!)
        new_m[38] = {20: "BLACK", 21: "W_SHADOW", 22: "W_MID", 23: "BLACK", 25: "W_MID", 26: "W_SHADOW", 27: "BLACK"}
        new_m[39] = {20: "BLACK", 21: "W_MID", 22: "W_HI", 23: "BLACK", 25: "BLACK", 26: "W_HI", 27: "W_MID", 28: "BLACK"}
        new_m[40] = {21: "BLACK", 22: "BLACK", 25: "BLACK", 26: "W_HI", 27: "W_MID", 28: "BLACK"}
        new_m[41] = {25: "BLACK", 26: "STEEL_LOW", 27: "STEEL_HI", 28: "BLACK"}
        new_m[42] = {25: "BLACK", 26: "BLACK", 27: "BLACK", 28: "BLACK"}
        
    elif f8 == 3:  # Right Push-off / Apex (Baseline at y=41, airborne!)
        new_m[38] = {20: "BLACK", 21: "W_SHADOW", 22: "W_MID", 23: "BLACK", 24: "BLACK", 25: "W_MID", 26: "W_SHADOW", 27: "BLACK"}
        new_m[39] = {20: "BLACK", 21: "W_MID", 22: "W_HI", 23: "BLACK", 24: "BLACK", 25: "W_HI", 26: "W_MID", 27: "BLACK"}
        new_m[40] = {20: "BLACK", 21: "W_MID", 22: "W_HI", 23: "BLACK", 25: "BLACK", 26: "W_HI", 27: "BLACK"}
        new_m[41] = {21: "BLACK", 22: "BLACK", 23: "BLACK", 25: "BLACK", 26: "BLACK", 27: "BLACK"}
        
    elif f8 == 4:  # Left Contact (y=42) — Mirror of F0
        new_m[38] = {20: "BLACK", 21: "W_SHADOW", 22: "W_MID", 23: "BLACK", 24: "BLACK", 25: "W_MID", 26: "W_SHADOW", 27: "BLACK"}
        new_m[39] = {20: "BLACK", 21: "W_MID", 22: "W_HI", 23: "BLACK", 25: "BLACK", 26: "W_MID", 27: "BLACK"}
        new_m[40] = {20: "BLACK", 21: "W_MID", 22: "W_HI", 23: "BLACK", 25: "BLACK", 26: "BLACK"}
        new_m[41] = {20: "BLACK", 21: "STEEL_HI", 22: "BLACK"}
        new_m[42] = {20: "BLACK", 21: "BLACK", 22: "BLACK"}
        
    elif f8 == 5:  # Left Down (Compression to y=43 on LEFT foot only!) — Mirror of F1
        new_m[38] = {20: "BLACK", 21: "W_SHADOW", 22: "W_MID", 23: "BLACK", 25: "W_MID", 26: "W_SHADOW", 27: "BLACK"}
        new_m[39] = {20: "BLACK", 21: "W_MID", 22: "W_HI", 23: "BLACK", 25: "BLACK", 26: "BLACK"}
        new_m[40] = {20: "BLACK", 21: "W_MID", 22: "W_HI", 23: "BLACK", 24: "BLACK", 25: "BLACK"}
        new_m[41] = {20: "BLACK", 21: "STEEL_LOW", 22: "STEEL_HI", 23: "BLACK"}
        new_m[42] = {20: "BLACK", 21: "STEEL_LOW", 22: "STEEL_HI", 23: "BLACK"}
        new_m[43] = {20: "BLACK", 21: "BLACK", 22: "BLACK", 23: "BLACK"}
        
    elif f8 == 6:  # Right Passing (Left supports at y=42, Right foot tucked at y=40!) — Mirror of F2
        new_m[38] = {20: "BLACK", 21: "W_SHADOW", 22: "W_MID", 23: "BLACK", 25: "W_MID", 26: "W_SHADOW", 27: "BLACK"}
        new_m[39] = {20: "BLACK", 21: "W_MID", 22: "W_HI", 23: "BLACK", 24: "BLACK", 25: "W_MID", 26: "BLACK"}
        new_m[40] = {20: "BLACK", 21: "W_MID", 22: "W_HI", 23: "BLACK", 25: "BLACK", 26: "BLACK"}
        new_m[41] = {20: "BLACK", 21: "STEEL_LOW", 22: "STEEL_HI", 23: "BLACK"}
        new_m[42] = {20: "BLACK", 21: "BLACK", 22: "BLACK", 23: "BLACK"}
        
    elif f8 == 7:  # Left Push-off / Apex (Baseline at y=41, airborne!) — Mirror of F3
        new_m[38] = {20: "BLACK", 21: "W_SHADOW", 22: "W_MID", 23: "BLACK", 24: "BLACK", 25: "W_MID", 26: "W_SHADOW", 27: "BLACK"}
        new_m[39] = {20: "BLACK", 21: "W_MID", 22: "W_HI", 23: "BLACK", 24: "BLACK", 25: "W_HI", 26: "W_MID", 27: "BLACK"}
        new_m[40] = {21: "BLACK", 22: "W_MID", 23: "BLACK", 24: "BLACK", 25: "W_HI", 26: "W_MID", 27: "BLACK"}
        new_m[41] = {21: "BLACK", 22: "BLACK", 25: "BLACK", 26: "BLACK", 27: "BLACK"}

    return _render_matrix(new_m, C_FEMALE_BLONDE)


def render_forensic_male_walk(frame: int) -> Tuple[Image.Image, Image.Image, Image.Image]:
    """
    Renders Character B Walk Frame (8 frames) matching authentic human walk cycle
    with COMPLETE anatomical left arm articulation on every frame.
    """
    f8 = frame % 8
    m = copy.deepcopy(MALE_REST_MAP)
    
    bob_y = 1 if f8 in (1, 5) else (-1 if f8 in (3, 7) else 0)
    new_m = {}
    
    # 1. Upper Body (Head, Hair, Pauldron, BOTH ARMS, Doublet, Belt): y=18..37
    for y in range(18, 38):
        if y in m:
            ty = y + bob_y
            if 0 <= ty < 64:
                new_m[ty] = copy.deepcopy(m[y])
                
    # 2. Arm Coordination during stride
    if f8 in (0, 1):
        if 36 + bob_y in new_m:
            new_m[36 + bob_y][19] = "SKIN_BASE"
        if 37 + bob_y in new_m:
            new_m[37 + bob_y][19] = "BLACK"
    elif f8 in (4, 5):
        if 36 + bob_y in new_m:
            new_m[36 + bob_y][29] = "SKIN_BASE"
        if 37 + bob_y in new_m:
            new_m[37 + bob_y][29] = "BLACK"

    # 3. Leg Mechanics — EXACT TO REFERENCE SILHOUETTE
    if f8 == 0:  # Right Contact (y=42)
        new_m[38] = {21: "BLACK", 22: "P_MID", 23: "P_SHADOW", 24: "BLACK", 25: "BLACK", 26: "P_MID", 27: "P_SHADOW", 28: "BLACK"}
        new_m[39] = {21: "BLACK", 22: "P_MID", 23: "BLACK", 25: "BLACK", 26: "P_MID", 27: "P_SHADOW", 28: "BLACK"}
        new_m[40] = {21: "BLACK", 22: "BLACK", 25: "BLACK", 26: "P_MID", 27: "P_SHADOW", 28: "BLACK"}
        new_m[41] = {25: "BLACK", 26: "STEEL_LOW", 27: "BOOT_LEATHER", 28: "BLACK"}
        new_m[42] = {25: "BLACK", 26: "BLACK", 27: "BLACK", 28: "BLACK"}
        
    elif f8 == 1:  # Right Down (Compression to y=43 on RIGHT foot only!)
        new_m[38] = {21: "BLACK", 22: "P_SHADOW", 23: "P_MID", 24: "BLACK", 25: "P_MID", 26: "P_SHADOW", 27: "BLACK"}
        new_m[39] = {21: "BLACK", 22: "BLACK", 24: "BLACK", 25: "P_MID", 26: "P_SHADOW", 27: "BLACK"}
        new_m[40] = {22: "BLACK", 23: "BLACK", 24: "BLACK", 25: "P_MID", 26: "P_SHADOW", 27: "BLACK"}
        new_m[41] = {25: "BLACK", 26: "STEEL_LOW", 27: "BOOT_LEATHER", 28: "BLACK"}
        new_m[42] = {25: "BLACK", 26: "STEEL_LOW", 27: "BOOT_LEATHER", 28: "BLACK"}
        new_m[43] = {25: "BLACK", 26: "BLACK", 27: "BLACK", 28: "BLACK"}
        
    elif f8 == 2:  # Left Passing (Right foot at y=42, Left foot tucked at y=40!)
        new_m[38] = {21: "BLACK", 22: "P_MID", 23: "P_SHADOW", 24: "BLACK", 25: "P_MID", 26: "P_SHADOW", 27: "BLACK"}
        new_m[39] = {20: "BLACK", 21: "P_MID", 22: "P_SHADOW", 23: "BLACK", 25: "BLACK", 26: "P_MID", 27: "P_SHADOW", 28: "BLACK"}
        new_m[40] = {21: "BLACK", 22: "BLACK", 25: "BLACK", 26: "P_MID", 27: "P_SHADOW", 28: "BLACK"}
        new_m[41] = {25: "BLACK", 26: "STEEL_LOW", 27: "BOOT_LEATHER", 28: "BLACK"}
        new_m[42] = {25: "BLACK", 26: "BLACK", 27: "BLACK", 28: "BLACK"}
        
    elif f8 == 3:  # Right Push-off / Apex (Baseline at y=41, airborne!)
        new_m[38] = {21: "BLACK", 22: "P_MID", 23: "P_SHADOW", 24: "BLACK", 25: "BLACK", 26: "P_MID", 27: "P_SHADOW", 28: "BLACK"}
        new_m[39] = {21: "BLACK", 22: "P_MID", 23: "P_SHADOW", 24: "BLACK", 25: "P_MID", 26: "P_SHADOW", 27: "BLACK"}
        new_m[40] = {20: "BLACK", 21: "P_MID", 22: "P_SHADOW", 23: "BLACK", 25: "BLACK", 26: "P_MID", 27: "BLACK"}
        new_m[41] = {21: "BLACK", 22: "BLACK", 23: "BLACK", 25: "BLACK", 26: "BLACK", 27: "BLACK"}
        
    elif f8 == 4:  # Left Contact (y=42) — Mirror of F0
        new_m[38] = {21: "BLACK", 22: "P_MID", 23: "P_SHADOW", 24: "BLACK", 25: "BLACK", 26: "P_MID", 27: "P_SHADOW", 28: "BLACK"}
        new_m[39] = {20: "BLACK", 21: "P_MID", 22: "P_SHADOW", 23: "BLACK", 25: "BLACK", 26: "P_MID", 27: "BLACK"}
        new_m[40] = {20: "BLACK", 21: "P_MID", 22: "P_SHADOW", 23: "BLACK", 25: "BLACK", 26: "BLACK"}
        new_m[41] = {20: "BLACK", 21: "STEEL_HI", 22: "BLACK"}
        new_m[42] = {20: "BLACK", 21: "BLACK", 22: "BLACK"}
        
    elif f8 == 5:  # Left Down (Compression to y=43 on LEFT foot only!) — Mirror of F1
        new_m[38] = {21: "BLACK", 22: "P_MID", 23: "P_SHADOW", 24: "BLACK", 25: "P_MID", 26: "P_SHADOW", 27: "BLACK"}
        new_m[39] = {20: "BLACK", 21: "P_MID", 22: "P_SHADOW", 23: "BLACK", 25: "BLACK", 26: "BLACK"}
        new_m[40] = {20: "BLACK", 21: "P_MID", 22: "P_SHADOW", 23: "BLACK", 24: "BLACK", 25: "BLACK"}
        new_m[41] = {20: "BLACK", 21: "STEEL_LOW", 22: "BOOT_LEATHER", 23: "BLACK"}
        new_m[42] = {20: "BLACK", 21: "STEEL_LOW", 22: "BOOT_LEATHER", 23: "BLACK"}
        new_m[43] = {20: "BLACK", 21: "BLACK", 22: "BLACK", 23: "BLACK"}
        
    elif f8 == 6:  # Right Passing (Left foot at y=42, Right foot tucked at y=40!) — Mirror of F2
        new_m[38] = {21: "BLACK", 22: "P_MID", 23: "P_SHADOW", 24: "BLACK", 25: "P_MID", 26: "P_SHADOW", 27: "BLACK"}
        new_m[39] = {20: "BLACK", 21: "P_MID", 22: "P_SHADOW", 23: "BLACK", 24: "BLACK", 25: "P_MID", 26: "BLACK"}
        new_m[40] = {20: "BLACK", 21: "P_MID", 22: "P_SHADOW", 23: "BLACK", 25: "BLACK", 26: "BLACK"}
        new_m[41] = {20: "BLACK", 21: "STEEL_LOW", 22: "BOOT_LEATHER", 23: "BLACK"}
        new_m[42] = {20: "BLACK", 21: "BLACK", 22: "BLACK", 23: "BLACK"}
        
    elif f8 == 7:  # Left Push-off / Apex (Baseline at y=41, airborne!) — Mirror of F3
        new_m[38] = {21: "BLACK", 22: "P_MID", 23: "P_SHADOW", 24: "BLACK", 25: "BLACK", 26: "P_MID", 27: "P_SHADOW", 28: "BLACK"}
        new_m[39] = {20: "BLACK", 21: "P_MID", 22: "P_SHADOW", 23: "BLACK", 24: "BLACK", 25: "P_MID", 26: "P_SHADOW", 27: "BLACK"}
        new_m[40] = {21: "BLACK", 22: "P_MID", 23: "BLACK", 24: "BLACK", 25: "P_MID", 26: "P_SHADOW", 27: "BLACK"}
        new_m[41] = {21: "BLACK", 22: "BLACK", 25: "BLACK", 26: "BLACK", 27: "BLACK"}

    return _render_matrix(new_m, C_MALE_BLACK)
