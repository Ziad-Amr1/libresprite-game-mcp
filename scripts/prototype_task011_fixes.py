import os
import copy
from typing import Dict, Tuple
from PIL import Image, ImageDraw
import numpy as np

from libresprite_game_mcp.generators.new_original_adventurers_engine import (
    C_FEMALE_BLONDE,
    C_MALE_BLACK,
    C_UNIVERSAL,
)

EVAL_DIR = os.path.join("game_assets", "evaluations", "task_011_walk_and_anatomy_fix")
os.makedirs(EVAL_DIR, exist_ok=True)
os.makedirs(os.path.join(EVAL_DIR, "frames"), exist_ok=True)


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
# FEMALE REST MAP
# ==============================================================================
F_REST_MAP: Dict[int, Dict[int, str]] = {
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


# ==============================================================================
# MALE REST MAP (CORRECTED WITH FULL ANATOMICAL LEFT ARM!)
# Both arms are now fully articulated, attached to shoulders, with hands on hips!
# ==============================================================================
M_REST_MAP_CORRECTED: Dict[int, Dict[int, str]] = {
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
# NATURAL HUMAN WALK CYCLE BUILDER (AUTHENTIC REFERENCE RECONSTRUCTION)
# ==============================================================================

def build_corrected_female_walk(frame: int) -> Tuple[Image.Image, Image.Image, Image.Image]:
    f8 = frame % 8
    m = copy.deepcopy(F_REST_MAP)
    
    # Vertical torso bob:
    # F1, F5 (Down): +1px compression (supporting leg absorbs weight)
    # F3, F7 (Apex): -1px push-off lift
    # F0, F2, F4, F6 (Contact & Passing): 0px neutral
    bob_y = 1 if f8 in (1, 5) else (-1 if f8 in (3, 7) else 0)
    
    new_m = {}
    
    # 1. Upper Body (Head, Hair, Circlet, Face, Torso, Shoulders): y=19..37
    for y in range(19, 38):
        if y in m:
            ty = y + bob_y
            if 0 <= ty < 64:
                new_m[ty] = copy.deepcopy(m[y])
                
    # 2. Arm Coordination:
    # When Right Leg is forward (F0..F3): Left arm swings forward, Right arm swings back
    # When Left Leg is forward (F4..F7): Right arm swings forward, Left arm swings back
    # Subtle 1px forward/back elbow offset matching reference arm ASCII
    if f8 in (0, 1):
        # Left arm forward (lower), Right arm back (higher)
        if 36 + bob_y in new_m:
            new_m[36 + bob_y][19] = "SKIN_BASE"
        if 37 + bob_y in new_m:
            new_m[37 + bob_y][19] = "BLACK"
    elif f8 in (4, 5):
        # Right arm forward (lower), Left arm back (higher)
        if 36 + bob_y in new_m:
            new_m[36 + bob_y][29] = "SKIN_BASE"
        if 37 + bob_y in new_m:
            new_m[37 + bob_y][29] = "BLACK"

    # 3. Leg Mechanics — EXACT TO REFERENCE SILHOUETTE
    if f8 == 0:
        # F0 (Right Heel Contact):
        # Lead Right Leg: extended forward down to y=42 (sole at y=42)
        # Trailing Left Leg: knee bent, lifted at row 40 (clears floor!)
        new_m[38] = {20: "BLACK", 21: "W_SHADOW", 22: "W_MID", 23: "BLACK", 24: "BLACK", 25: "W_MID", 26: "W_SHADOW", 27: "BLACK"}
        new_m[39] = {21: "BLACK", 22: "W_MID", 23: "BLACK", 25: "BLACK", 26: "W_HI", 27: "W_MID", 28: "BLACK"}
        new_m[40] = {21: "BLACK", 22: "BLACK", 25: "BLACK", 26: "W_HI", 27: "W_MID", 28: "BLACK"}
        new_m[41] = {25: "BLACK", 26: "STEEL_LOW", 27: "STEEL_HI", 28: "BLACK"}
        new_m[42] = {25: "BLACK", 26: "BLACK", 27: "BLACK", 28: "BLACK"}
        
    elif f8 == 1:
        # F1 (Right Down / Weight Compression):
        # Lead Right Leg absorbs weight: foot compresses flat onto floor at y=43!
        # Trailing Left Leg: knee flexes inward at row 40
        new_m[38] = {21: "BLACK", 22: "W_SHADOW", 23: "W_MID", 24: "BLACK", 25: "W_MID", 26: "W_SHADOW", 27: "BLACK"}
        new_m[39] = {21: "BLACK", 22: "BLACK", 24: "BLACK", 25: "W_HI", 26: "W_MID", 27: "BLACK"}
        new_m[40] = {22: "BLACK", 23: "BLACK", 24: "BLACK", 25: "W_HI", 26: "W_MID", 27: "BLACK"}
        new_m[41] = {25: "BLACK", 26: "STEEL_LOW", 27: "STEEL_HI", 28: "BLACK"}
        new_m[42] = {25: "BLACK", 26: "STEEL_LOW", 27: "STEEL_HI", 28: "BLACK"}
        new_m[43] = {25: "BLACK", 26: "BLACK", 27: "BLACK", 28: "BLACK"}
        
    elif f8 == 2:
        # F2 (Left Passing):
        # Supporting Right Leg: planted firmly at y=42
        # Passing Left Leg: knee lifts and bends, foot tucked high at row 40 (clears floor!)
        new_m[38] = {20: "BLACK", 21: "W_SHADOW", 22: "W_MID", 23: "BLACK", 25: "W_MID", 26: "W_SHADOW", 27: "BLACK"}
        new_m[39] = {20: "BLACK", 21: "W_MID", 22: "W_HI", 23: "BLACK", 25: "BLACK", 26: "W_HI", 27: "W_MID", 28: "BLACK"}
        new_m[40] = {21: "BLACK", 22: "BLACK", 25: "BLACK", 26: "W_HI", 27: "W_MID", 28: "BLACK"}
        new_m[41] = {25: "BLACK", 26: "STEEL_LOW", 27: "STEEL_HI", 28: "BLACK"}
        new_m[42] = {25: "BLACK", 26: "BLACK", 27: "BLACK", 28: "BLACK"}
        
    elif f8 == 3:
        # F3 (Right Push-off / Apex):
        # Right foot thrusts off toes (lifts to y=41)
        # Left foot reaches forward (reaches y=41)
        # BOTH feet at y=41, NO foot on y=42! Airborne apex!
        new_m[38] = {20: "BLACK", 21: "W_SHADOW", 22: "W_MID", 23: "BLACK", 24: "BLACK", 25: "W_MID", 26: "W_SHADOW", 27: "BLACK"}
        new_m[39] = {20: "BLACK", 21: "W_MID", 22: "W_HI", 23: "BLACK", 24: "BLACK", 25: "W_HI", 26: "W_MID", 27: "BLACK"}
        new_m[40] = {20: "BLACK", 21: "W_MID", 22: "W_HI", 23: "BLACK", 25: "BLACK", 26: "W_HI", 27: "BLACK"}
        new_m[41] = {21: "BLACK", 22: "BLACK", 23: "BLACK", 25: "BLACK", 26: "BLACK", 27: "BLACK"}
        
    elif f8 == 4:
        # F4 (Left Heel Contact) — Mirror of F0:
        # Lead Left Leg: extended forward down to y=42 (sole at y=42)
        # Trailing Right Leg: knee bent, lifted at row 40 (clears floor!)
        new_m[38] = {20: "BLACK", 21: "W_SHADOW", 22: "W_MID", 23: "BLACK", 24: "BLACK", 25: "W_MID", 26: "W_SHADOW", 27: "BLACK"}
        new_m[39] = {20: "BLACK", 21: "W_MID", 22: "W_HI", 23: "BLACK", 25: "BLACK", 26: "W_MID", 27: "BLACK"}
        new_m[40] = {20: "BLACK", 21: "W_MID", 22: "W_HI", 23: "BLACK", 25: "BLACK", 26: "BLACK"}
        new_m[41] = {20: "BLACK", 21: "STEEL_HI", 22: "BLACK"}
        new_m[42] = {20: "BLACK", 21: "BLACK", 22: "BLACK"}
        
    elif f8 == 5:
        # F5 (Left Down / Weight Compression) — Mirror of F1:
        # Lead Left Leg absorbs weight: foot flat onto floor at y=43!
        # Trailing Right Leg: knee flexes inward at row 40
        new_m[38] = {20: "BLACK", 21: "W_SHADOW", 22: "W_MID", 23: "BLACK", 25: "W_MID", 26: "W_SHADOW", 27: "BLACK"}
        new_m[39] = {20: "BLACK", 21: "W_MID", 22: "W_HI", 23: "BLACK", 25: "BLACK", 26: "BLACK"}
        new_m[40] = {20: "BLACK", 21: "W_MID", 22: "W_HI", 23: "BLACK", 24: "BLACK", 25: "BLACK"}
        new_m[41] = {20: "BLACK", 21: "STEEL_LOW", 22: "STEEL_HI", 23: "BLACK"}
        new_m[42] = {20: "BLACK", 21: "STEEL_LOW", 22: "STEEL_HI", 23: "BLACK"}
        new_m[43] = {20: "BLACK", 21: "BLACK", 22: "BLACK", 23: "BLACK"}
        
    elif f8 == 6:
        # F6 (Right Passing) — Mirror of F2:
        # Supporting Left Leg: planted firmly at y=42
        # Passing Right Leg: knee lifts and bends, foot tucked high at row 40 (clears floor!)
        new_m[38] = {20: "BLACK", 21: "W_SHADOW", 22: "W_MID", 23: "BLACK", 25: "W_MID", 26: "W_SHADOW", 27: "BLACK"}
        new_m[39] = {20: "BLACK", 21: "W_MID", 22: "W_HI", 23: "BLACK", 24: "BLACK", 25: "W_MID", 26: "BLACK"}
        new_m[40] = {20: "BLACK", 21: "W_MID", 22: "W_HI", 23: "BLACK", 25: "BLACK", 26: "BLACK"}
        new_m[41] = {20: "BLACK", 21: "STEEL_LOW", 22: "STEEL_HI", 23: "BLACK"}
        new_m[42] = {20: "BLACK", 21: "BLACK", 22: "BLACK", 23: "BLACK"}
        
    elif f8 == 7:
        # F7 (Left Push-off / Apex) — Mirror of F3:
        # Left foot thrusts off toes (lifts to y=41)
        # Right foot reaches forward (reaches y=41)
        # BOTH feet at y=41, NO foot on y=42! Airborne apex!
        new_m[38] = {20: "BLACK", 21: "W_SHADOW", 22: "W_MID", 23: "BLACK", 24: "BLACK", 25: "W_MID", 26: "W_SHADOW", 27: "BLACK"}
        new_m[39] = {20: "BLACK", 21: "W_MID", 22: "W_HI", 23: "BLACK", 24: "BLACK", 25: "W_HI", 26: "W_MID", 27: "BLACK"}
        new_m[40] = {21: "BLACK", 22: "W_MID", 23: "BLACK", 24: "BLACK", 25: "W_HI", 26: "W_MID", 27: "BLACK"}
        new_m[41] = {21: "BLACK", 22: "BLACK", 25: "BLACK", 26: "BLACK", 27: "BLACK"}

    return _render_matrix(new_m, C_FEMALE_BLONDE)


def build_corrected_male_walk(frame: int) -> Tuple[Image.Image, Image.Image, Image.Image]:
    f8 = frame % 8
    # Use corrected male rest map (with full left arm!)
    m = copy.deepcopy(M_REST_MAP_CORRECTED)
    
    bob_y = 1 if f8 in (1, 5) else (-1 if f8 in (3, 7) else 0)
    new_m = {}
    
    # 1. Upper Body (Head, Hair, Pauldron, BOTH ARMS, Doublet, Belt): y=18..37
    for y in range(18, 38):
        if y in m:
            ty = y + bob_y
            if 0 <= ty < 64:
                new_m[ty] = copy.deepcopy(m[y])
                
    # 2. Arm Coordination during stride:
    # When Right Leg is forward (F0..F3): Left arm forward, Right arm back
    # When Left Leg is forward (F4..F7): Right arm forward, Left arm back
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

    # 3. Leg Mechanics — EXACT MATCH TO REFERENCE MALE STRIDE
    if f8 == 0:  # Right Contact (y=42)
        new_m[38] = {21: "BLACK", 22: "P_MID", 23: "P_SHADOW", 24: "BLACK", 25: "BLACK", 26: "P_MID", 27: "P_SHADOW", 28: "BLACK"}
        new_m[39] = {21: "BLACK", 22: "P_MID", 23: "BLACK", 25: "BLACK", 26: "P_MID", 27: "P_SHADOW", 28: "BLACK"}
        new_m[40] = {21: "BLACK", 22: "BLACK", 25: "BLACK", 26: "P_MID", 27: "P_SHADOW", 28: "BLACK"}
        new_m[41] = {25: "BLACK", 26: "STEEL_LOW", 27: "BOOT_LEATHER", 28: "BLACK"}
        new_m[42] = {25: "BLACK", 26: "BLACK", 27: "BLACK", 28: "BLACK"}
        
    elif f8 == 1:  # Right Down (Compression to y=43!)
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
        
    elif f8 == 3:  # Right Push-off / Apex (Baseline at y=41!)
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
        
    elif f8 == 5:  # Left Down (Compression to y=43!) — Mirror of F1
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
        
    elif f8 == 7:  # Left Push-off / Apex (Baseline at y=41!) — Mirror of F3
        new_m[38] = {21: "BLACK", 22: "P_MID", 23: "P_SHADOW", 24: "BLACK", 25: "BLACK", 26: "P_MID", 27: "P_SHADOW", 28: "BLACK"}
        new_m[39] = {20: "BLACK", 21: "P_MID", 22: "P_SHADOW", 23: "BLACK", 24: "BLACK", 25: "P_MID", 26: "P_SHADOW", 27: "BLACK"}
        new_m[40] = {21: "BLACK", 22: "P_MID", 23: "BLACK", 24: "BLACK", 25: "P_MID", 26: "P_SHADOW", 27: "BLACK"}
        new_m[41] = {21: "BLACK", 22: "BLACK", 25: "BLACK", 26: "BLACK", 27: "BLACK"}

    return _render_matrix(new_m, C_MALE_BLACK)


# ==============================================================================
# CORRECTED MALE IDLE WITH FULL ARM
# ==============================================================================

def build_corrected_male_idle(frame: int) -> Tuple[Image.Image, Image.Image, Image.Image]:
    f8 = frame % 8
    
    if f8 in (1, 5):
        m = {}
        for y in range(18, 37):
            if y in M_REST_MAP_CORRECTED:
                m[y + 1] = copy.deepcopy(M_REST_MAP_CORRECTED[y])
        for y in range(38, 43):
            if y in M_REST_MAP_CORRECTED:
                m[y] = copy.deepcopy(M_REST_MAP_CORRECTED[y])
        m[37] = {
            19: "BLACK", 20: "BLACK", 21: "BLACK", 22: "D_SHADOW", 23: "D_SHADOW",
            24: "BRONZE_HI", 25: "BRONZE_HI", 26: "D_SHADOW", 27: "D_DEEP", 28: "BLACK", 29: "BLACK"
        }
        if f8 == 5:
            m[36][23] = "D_HI"
        return _render_matrix(m, C_MALE_BLACK)
        
    elif f8 in (2, 6):
        m = copy.deepcopy(M_REST_MAP_CORRECTED)
        m[21][20] = "H_HI"
        if f8 == 6:
            m[32][20] = "STEEL_MID"
        return _render_matrix(m, C_MALE_BLACK)
        
    elif f8 == 3:
        m = copy.deepcopy(M_REST_MAP_CORRECTED)
        m[29][22] = "SKIN_SPEC"
        return _render_matrix(m, C_MALE_BLACK)
        
    elif f8 == 4:
        m = copy.deepcopy(M_REST_MAP_CORRECTED)
        m[33][23] = "BRONZE_MID"
        return _render_matrix(m, C_MALE_BLACK)
        
    elif f8 == 7:
        m = copy.deepcopy(M_REST_MAP_CORRECTED)
        m[19][22] = "H_HI"
        return _render_matrix(m, C_MALE_BLACK)
        
    else:  # f8 == 0
        return _render_matrix(M_REST_MAP_CORRECTED, C_MALE_BLACK)
