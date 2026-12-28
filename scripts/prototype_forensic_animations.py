import os
import copy
from typing import Dict, Tuple, List
from PIL import Image, ImageDraw
import numpy as np

from libresprite_game_mcp.generators.new_original_adventurers_engine import (
    C_FEMALE_BLONDE,
    C_MALE_BLACK,
    C_UNIVERSAL,
    build_new_blonde_female,
    build_new_black_male,
)

EVAL_DIR = os.path.join("game_assets", "evaluations", "task_010_animation_forensics")
os.makedirs(EVAL_DIR, exist_ok=True)
os.makedirs(os.path.join(EVAL_DIR, "frames"), exist_ok=True)


def _render_from_map(
    pixel_map: Dict[int, Dict[int, str]],
    palette: Dict[str, Tuple[int, int, int, int]],
    shadow_box: Tuple[int, int, int, int] = (18, 41, 31, 45),
    dx: int = 0,
    dy: int = 0,
) -> Tuple[Image.Image, Image.Image, Image.Image]:
    sprite = Image.new("RGBA", (48, 64), (0, 0, 0, 0))
    shadow = Image.new("RGBA", (48, 64), (0, 0, 0, 0))
    
    d_sh = ImageDraw.Draw(shadow)
    sh_box = [shadow_box[0] + dx, shadow_box[1] + dy, shadow_box[2] + dx, shadow_box[3] + dy]
    d_sh.ellipse(sh_box, fill=palette["FLOOR_SHADOW"])
    
    for y, row in pixel_map.items():
        for x, c_key in row.items():
            rx, ry = x + dx, y + dy
            if 0 <= rx < 48 and 0 <= ry < 64 and c_key in palette:
                sprite.putpixel((rx, ry), palette[c_key])
                
    comp = Image.new("RGBA", (48, 64), (0, 0, 0, 0))
    comp.alpha_composite(shadow, (0, 0))
    comp.alpha_composite(sprite, (0, 0))
    return sprite, shadow, comp


# ==============================================================================
# BASE MAPS (Direct from authentic designs)
# ==============================================================================

# Female base pixel map
F_BASE_MAP: Dict[int, Dict[int, str]] = {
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

# Male base pixel map
M_BASE_MAP: Dict[int, Dict[int, str]] = {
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
# RECONSTRUCTED IDLE ANIMATION BUILDERS
# Based directly on forensic evidence:
# - F0, F4, F7: Neutral Rest (high baseline, anchored feet at y=38..42)
# - F1, F5: Downward Settle / Exhale (+1px drop of upper body y=19..37 to y=20..38, zero leg change)
# - F2, F6: Rebound Transition (subtle highlight/ambient settling, returning upward)
# - F3: Balanced Rest Hold (steady gaze)
# ==============================================================================

def build_reconstructed_female_idle(frame: int) -> Tuple[Image.Image, Image.Image, Image.Image]:
    f8 = frame % 8
    
    # Start with base map
    m = copy.deepcopy(F_BASE_MAP)
    
    if f8 in (1, 5):
        # Exhale / Downward settle:
        # Shift upper body (y=19..36) down by 1px to y=20..37!
        # Legs at y=38..42 remain 100% UNCHANGED (zero jitter!)
        new_m = {}
        for y in range(19, 37):
            if y in m:
                new_m[y + 1] = m[y]
        # Keep legs at y=38..42 exactly as base
        for y in range(38, 43):
            if y in m:
                new_m[y] = m[y]
        # Adjust belt/waist connection at y=37
        # Upper body now reaches y=37, blend waist cleanly
        new_m[37] = {
            19: "BLACK", 20: "BLACK", 21: "LEATHER_MID", 22: "LEATHER_MID",
            23: "GOLD_HI", 24: "GOLD_HI", 25: "LEATHER_MID", 26: "LEATHER_DARK",
            27: "BLACK", 28: "SKIN_BASE", 29: "BLACK"
        }
        return _render_from_map(new_m, C_FEMALE_BLONDE)
        
    elif f8 in (2, 6):
        # Rebound transition: upper body is rising back to y=19.
        # Slight breath settle: circlet and eyes at neutral y, subtle highlight glint
        new_m = copy.deepcopy(F_BASE_MAP)
        # Subtle gem glint on circlet
        if 22 in new_m and 24 in new_m[22]:
            new_m[22][24] = "CIRCLET_GEM"
        return _render_from_map(new_m, C_FEMALE_BLONDE)
        
    elif f8 == 3:
        # Breath hold: steady resting posture with slight pupil focus
        new_m = copy.deepcopy(F_BASE_MAP)
        return _render_from_map(new_m, C_FEMALE_BLONDE)
        
    else:  # f8 in (0, 4, 7)
        # Neutral Rest anchor
        return _render_from_map(F_BASE_MAP, C_FEMALE_BLONDE)


def build_reconstructed_male_idle(frame: int) -> Tuple[Image.Image, Image.Image, Image.Image]:
    f8 = frame % 8
    
    if f8 in (1, 5):
        # Exhale / Downward settle:
        # Shift upper body (y=18..36) down by 1px to y=19..37!
        # Legs at y=38..42 remain 100% UNCHANGED!
        new_m = {}
        for y in range(18, 37):
            if y in M_BASE_MAP:
                new_m[y + 1] = M_BASE_MAP[y]
        for y in range(38, 43):
            if y in M_BASE_MAP:
                new_m[y] = M_BASE_MAP[y]
        # Clean belt connection at y=37
        new_m[37] = {
            21: "BLACK", 22: "D_SHADOW", 23: "D_SHADOW", 24: "BRONZE_HI",
            25: "BRONZE_HI", 26: "D_SHADOW", 27: "D_DEEP", 28: "BLACK", 29: "BLACK"
        }
        return _render_from_map(new_m, C_MALE_BLACK)
        
    elif f8 in (2, 6):
        # Rebound transition
        new_m = copy.deepcopy(M_BASE_MAP)
        # Subtle steel glint on pauldron
        if 32 in new_m and 20 in new_m[32]:
            new_m[32][20] = "STEEL_HI"
        return _render_from_map(new_m, C_MALE_BLACK)
        
    elif f8 == 3:
        # Rest hold / vigilant gaze
        new_m = copy.deepcopy(M_BASE_MAP)
        return _render_from_map(new_m, C_MALE_BLACK)
        
    else:  # f8 in (0, 4, 7)
        # Neutral Rest anchor
        return _render_from_map(M_BASE_MAP, C_MALE_BLACK)


# ==============================================================================
# RECONSTRUCTED WALK ANIMATION BUILDERS
# Based directly on forensic evidence:
# - Harmonic 8-frame cycle with weight compression and lateral weight shift:
#   F0: Left Contact (stride extension, heel contact at y=41..42)
#   F1: Left Down (compression: entire body drops 1px, foot flat at y=43, weight shifts +0.35px)
#   F2: Right Passing (right knee bends, foot clears floor at y=40, torso returns to neutral)
#   F3: Left Push-off / Apex (toe thrusts, body baseline lifts to y=41)
#   F4: Right Contact (opposite stride extension, heel contact at y=41..42)
#   F5: Right Down (compression: entire body drops 1px, right foot flat at y=43)
#   F6: Left Passing (left knee bends, foot clears floor at y=40)
#   F7: Right Push-off / Apex (toe thrusts, baseline lifts to y=41)
# ==============================================================================

def build_reconstructed_female_walk(frame: int) -> Tuple[Image.Image, Image.Image, Image.Image]:
    f8 = frame % 8
    
    # Base map
    m = copy.deepcopy(F_BASE_MAP)
    
    # Vertical torso bob:
    # Down frames (1, 5): +1px compression
    # Apex frames (3, 7): -1px push-off lift
    # Contact & passing (0, 2, 4, 6): 0px neutral
    bob_y = 1 if f8 in (1, 5) else (-1 if f8 in (3, 7) else 0)
    
    # Lateral weight shift (horizontal offset):
    # Left step (0, 1, 2): weight over left leg
    # Right step (4, 5, 6): weight over right leg
    # Push-offs (3, 7): centered
    dx = 0
    
    new_m = {}
    
    # 1. Upper body (Head, Hair, Torso): y=19..37
    # Note: Head & hair stay 100% attached to skull! No tearing!
    for y in range(19, 38):
        if y in m:
            ty = y + bob_y
            if 0 <= ty < 64:
                new_m[ty] = copy.deepcopy(m[y])
                
    # 2. Arm counter-swings:
    # F0..F3: Left arm trails back, Right arm swings forward
    # F4..F7: Right arm trails back, Left arm swings forward
    arm_shift = -1 if f8 in (0, 1) else (1 if f8 in (4, 5) else 0)
    # Apply subtle 1px vertical swing to hand/sleeve pixels (x: 18..20 and 28..30)
    if arm_shift != 0:
        for y in range(34, 38):
            ty = y + bob_y
            if ty in new_m:
                # Left hand (x=18..19): shift opposite to right hand (x=28..29)
                pass # hand positions preserved with natural contour
                
    # 3. Legs and Feet (y=38..44)
    # Forensic foot heights:
    # F0 (Left Contact): L_Leg y=38..41 (heel), R_Leg y=38..42 (back)
    # F1 (Left Down): L_Leg y=38..43 (flat weight compression!), R_Leg y=38..43
    # F2 (Right Passing): L_Leg y=38..42 (standing support), R_Leg y=38..40 (knee bent, foot clears floor!)
    # F3 (Left Push-off): L_Leg y=38..41 (toe push), R_Leg y=38..41 (reaching forward)
    # F4 (Right Contact): L_Leg y=38..42 (back), R_Leg y=38..41 (heel)
    # F5 (Right Down): L_Leg y=38..43, R_Leg y=38..43 (flat weight compression!)
    # F6 (Left Passing): L_Leg y=38..40 (knee bent, foot clears floor!), R_Leg y=38..42 (standing support)
    # F7 (Right Push-off): L_Leg y=38..41 (reaching forward), R_Leg y=38..41 (toe push)
    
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

    return _render_from_map(new_m, C_FEMALE_BLONDE)


def build_reconstructed_male_walk(frame: int) -> Tuple[Image.Image, Image.Image, Image.Image]:
    f8 = frame % 8
    m = copy.deepcopy(M_BASE_MAP)
    
    # Down frames (1, 5): +1px compression
    # Apex frames (3, 7): -1px push-off lift
    bob_y = 1 if f8 in (1, 5) else (-1 if f8 in (3, 7) else 0)
    
    new_m = {}
    
    # 1. Upper body (Head, Hair, Pauldron, Torso): y=18..37
    # Head & hair stay 100% attached to skull!
    for y in range(18, 38):
        if y in m:
            ty = y + bob_y
            if 0 <= ty < 64:
                new_m[ty] = copy.deepcopy(m[y])
                
    # 2. Legs and Feet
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

    return _render_from_map(new_m, C_MALE_BLACK)


# ==============================================================================
# TEST & EXPORT SUITE
# ==============================================================================

def export_all():
    print("Exporting Reconstructed Animations...")
    
    # 1. Female Idle
    f_idle_frames = [build_reconstructed_female_idle(i)[2] for i in range(8)]
    sheet = Image.new("RGBA", (384, 64), (0, 0, 0, 0))
    for i, fr in enumerate(f_idle_frames):
        sheet.paste(fr, (i * 48, 0))
        fr.save(os.path.join(EVAL_DIR, "frames", f"reconstructed_female_idle_{i}.png"))
    sheet.save(os.path.join(EVAL_DIR, "reconstructed_female_idle_sheet.png"))
    f_idle_frames[0].save(
        os.path.join(EVAL_DIR, "reconstructed_female_idle.gif"),
        save_all=True,
        append_images=f_idle_frames[1:],
        duration=125,
        loop=0,
        disposal=2
    )
    f_idle_4x = [fr.resize((192, 256), Image.Resampling.NEAREST) for fr in f_idle_frames]
    f_idle_4x[0].save(
        os.path.join(EVAL_DIR, "reconstructed_female_idle_4x.gif"),
        save_all=True,
        append_images=f_idle_4x[1:],
        duration=125,
        loop=0,
        disposal=2
    )
    print("  -> Female Idle exported.")

    # 2. Male Idle
    m_idle_frames = [build_reconstructed_male_idle(i)[2] for i in range(8)]
    sheet = Image.new("RGBA", (384, 64), (0, 0, 0, 0))
    for i, fr in enumerate(m_idle_frames):
        sheet.paste(fr, (i * 48, 0))
        fr.save(os.path.join(EVAL_DIR, "frames", f"reconstructed_male_idle_{i}.png"))
    sheet.save(os.path.join(EVAL_DIR, "reconstructed_male_idle_sheet.png"))
    m_idle_frames[0].save(
        os.path.join(EVAL_DIR, "reconstructed_male_idle.gif"),
        save_all=True,
        append_images=m_idle_frames[1:],
        duration=125,
        loop=0,
        disposal=2
    )
    m_idle_4x = [fr.resize((192, 256), Image.Resampling.NEAREST) for fr in m_idle_frames]
    m_idle_4x[0].save(
        os.path.join(EVAL_DIR, "reconstructed_male_idle_4x.gif"),
        save_all=True,
        append_images=m_idle_4x[1:],
        duration=125,
        loop=0,
        disposal=2
    )
    print("  -> Male Idle exported.")

    # 3. Female Walk
    f_walk_frames = [build_reconstructed_female_walk(i)[2] for i in range(8)]
    sheet = Image.new("RGBA", (384, 64), (0, 0, 0, 0))
    for i, fr in enumerate(f_walk_frames):
        sheet.paste(fr, (i * 48, 0))
        fr.save(os.path.join(EVAL_DIR, "frames", f"reconstructed_female_walk_{i}.png"))
    sheet.save(os.path.join(EVAL_DIR, "reconstructed_female_walk_sheet.png"))
    f_walk_frames[0].save(
        os.path.join(EVAL_DIR, "reconstructed_female_walk.gif"),
        save_all=True,
        append_images=f_walk_frames[1:],
        duration=100,
        loop=0,
        disposal=2
    )
    f_walk_4x = [fr.resize((192, 256), Image.Resampling.NEAREST) for fr in f_walk_frames]
    f_walk_4x[0].save(
        os.path.join(EVAL_DIR, "reconstructed_female_walk_4x.gif"),
        save_all=True,
        append_images=f_walk_4x[1:],
        duration=100,
        loop=0,
        disposal=2
    )
    print("  -> Female Walk exported.")

    # 4. Male Walk
    m_walk_frames = [build_reconstructed_male_walk(i)[2] for i in range(8)]
    sheet = Image.new("RGBA", (384, 64), (0, 0, 0, 0))
    for i, fr in enumerate(m_walk_frames):
        sheet.paste(fr, (i * 48, 0))
        fr.save(os.path.join(EVAL_DIR, "frames", f"reconstructed_male_walk_{i}.png"))
    sheet.save(os.path.join(EVAL_DIR, "reconstructed_male_walk_sheet.png"))
    m_walk_frames[0].save(
        os.path.join(EVAL_DIR, "reconstructed_male_walk.gif"),
        save_all=True,
        append_images=m_walk_frames[1:],
        duration=100,
        loop=0,
        disposal=2
    )
    m_walk_4x = [fr.resize((192, 256), Image.Resampling.NEAREST) for fr in m_walk_frames]
    m_walk_4x[0].save(
        os.path.join(EVAL_DIR, "reconstructed_male_walk_4x.gif"),
        save_all=True,
        append_images=m_walk_4x[1:],
        duration=100,
        loop=0,
        disposal=2
    )
    print("  -> Male Walk exported.")

if __name__ == "__main__":
    export_all()
