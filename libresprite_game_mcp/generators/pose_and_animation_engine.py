"""
Task 009 — Character Pose Exploration & Animation Development Engine

Implements:
1. Three distinct expressive static poses for Female Adventurer (Paladin/Light Wanderer):
   - 'relaxed_standing': Contrapposto weight shift, left hand on hip, flowing locks.
   - 'ready_stance': Action-ready posture, widened base, hands poised, circlet glint.
   - 'vigilant_scout': Alert posture, hand on chest strap, subtle head turn.
2. Three distinct expressive static poses for Male Adventurer (Rogue/Duelist):
   - 'rogue_idle': Casual weight shift, hand resting on dagger hilt, forward pauldron.
   - 'duelist_stance': Angular 3/4 torso tension, right hand at sword draw, balanced stance.
   - 'alert_stalking': Lowered center of gravity, agile posture, focused ruby gaze.
3. 8-Frame Idle Animation with subtle breathing, secondary hair lag, and anchored foot baseline.
4. 8-Frame Walk Cycle with full weight transfer, leg passing, arm counter-swing, and hair trail.
"""

from typing import Dict, List, Tuple
from PIL import Image, ImageDraw
import numpy as np

from libresprite_game_mcp.generators.new_original_adventurers_engine import (
    C_FEMALE_BLONDE,
    C_MALE_BLACK,
    C_UNIVERSAL,
)


FEMALE_POSES = ["relaxed_standing", "ready_stance", "vigilant_scout"]
MALE_POSES = ["rogue_idle", "duelist_stance", "alert_stalking"]


def _render_matrix(
    pixel_map: Dict[int, Dict[int, str]],
    palette: Dict[str, Tuple[int, int, int, int]],
    shadow_box: Tuple[int, int, int, int] = (18, 41, 31, 45),
    frame_w: int = 48,
    frame_h: int = 64,
) -> Tuple[Image.Image, Image.Image, Image.Image]:
    """Helper to render sprite, shadow decal, and composite from a pixel map."""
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
# 1. FEMALE ADVENTURER POSES
# ==============================================================================

def render_female_pose(pose_name: str = "relaxed_standing") -> Tuple[Image.Image, Image.Image, Image.Image]:
    """
    Renders Character A in one of three expressive body language poses:
    - 'relaxed_standing': Contrapposto weight shift, natural hip curve, left hand on hip.
    - 'ready_stance': Alert wide stance, hands forward, ready for action.
    - 'vigilant_scout': Hand on chest/strap, subtle head angle, flowing locks.
    """
    if pose_name == "relaxed_standing":
        # Contrapposto: Right hip lifted slightly, left leg relaxed, left hand on hip
        MAP = {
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
            42: {19: "BLACK", 20: "STEEL_HI", 21: "STEEL_MID", 22: "BLACK", 24: "BLACK", 25: "STEEL_LOW", 26: "STEEL_HI", 27: "STEEL_HI", 28: "BLACK"},
        }
    elif pose_name == "ready_stance":
        # Widened action-ready stance, hands forward at ready
        MAP = {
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
            35: {18: "BLACK", 19: "SKIN_BASE", 20: "SKIN_BLUSH", 21: "W_SHADOW", 22: "W_HI", 23: "W_CREST", 24: "W_HI", 25: "W_MID", 26: "W_SHADOW", 27: "SKIN_BLUSH", 28: "SKIN_BASE", 29: "BLACK"},
            36: {18: "BLACK", 19: "SKIN_BLUSH", 20: "BLACK", 21: "W_MID", 22: "W_HI", 23: "W_CREST", 24: "W_HI", 25: "W_MID", 26: "W_SHADOW", 27: "BLACK", 28: "SKIN_BLUSH", 29: "BLACK"},
            37: {20: "BLACK", 21: "LEATHER_MID", 22: "LEATHER_MID", 23: "GOLD_HI", 24: "GOLD_HI", 25: "LEATHER_MID", 26: "LEATHER_DARK", 27: "BLACK"},
            38: {20: "BLACK", 21: "W_SHADOW", 22: "W_MID", 23: "BLACK", 24: "BLACK", 25: "W_MID", 26: "W_SHADOW", 27: "BLACK"},
            39: {19: "BLACK", 20: "W_MID", 21: "W_HI", 22: "BLACK", 25: "BLACK", 26: "W_HI", 27: "W_MID", 28: "BLACK"},
            40: {19: "BLACK", 20: "W_MID", 21: "W_HI", 22: "BLACK", 25: "BLACK", 26: "W_HI", 27: "W_MID", 28: "BLACK"},
            41: {18: "BLACK", 19: "W_SHADOW", 20: "STEEL_LOW", 21: "BLACK", 26: "BLACK", 27: "STEEL_LOW", 28: "W_SHADOW", 29: "BLACK"},
            42: {18: "BLACK", 19: "STEEL_HI", 20: "STEEL_MID", 21: "BLACK", 26: "BLACK", 27: "STEEL_LOW", 28: "STEEL_HI", 29: "BLACK"},
        }
    else:  # "vigilant_scout"
        # Alert posture, right hand on chest strap, head slightly tilted
        MAP = {
            19: {23: "BLACK", 24: "BLACK", 25: "BLACK"},
            20: {22: "BLACK", 23: "H_CREST", 24: "H_HI", 25: "H_MID", 26: "BLACK"},
            21: {20: "BLACK", 21: "H_MID", 22: "H_HI", 23: "H_CREST", 24: "H_HI", 25: "H_MID", 26: "H_SHADOW", 27: "BLACK"},
            22: {20: "BLACK", 21: "CIRCLET_STEEL", 22: "CIRCLET_STEEL", 23: "CIRCLET_GEM", 24: "CIRCLET_STEEL", 25: "CIRCLET_STEEL", 26: "CIRCLET_STEEL", 27: "BLACK"},
            23: {19: "BLACK", 20: "H_DEEP", 21: "H_HI", 22: "H_CREST", 23: "H_HI", 24: "H_MID", 25: "H_HI", 26: "H_DEEP", 27: "BLACK"},
            24: {19: "BLACK", 20: "H_SHADOW", 21: "H_MID", 22: "H_DEEP", 23: "H_HI", 24: "H_MID", 25: "H_SHADOW", 26: "H_HI", 27: "H_SHADOW", 28: "BLACK"},
            25: {19: "BLACK", 20: "H_MID", 21: "H_DEEP", 22: "H_SHADOW", 23: "H_MID", 24: "H_DEEP", 25: "H_SHADOW", 26: "H_MID", 27: "H_SHADOW", 28: "BLACK"},
            26: {19: "BLACK", 20: "H_SHADOW", 21: "H_MID", 22: "SKIN_SPEC", 23: "SKIN_SPEC", 24: "H_SHADOW", 25: "H_HI", 26: "H_SHADOW", 27: "H_MID", 28: "BLACK"},
            27: {19: "BLACK", 20: "H_SHADOW", 21: "SKIN_SPEC", 22: "SKIN_BASE", 23: "SKIN_BASE", 24: "SKIN_SPEC", 25: "H_SHADOW", 26: "H_MID", 27: "BLACK"},
            28: {19: "BLACK", 20: "H_MID", 21: "H_SHADOW", 22: "H_DEEP", 23: "SKIN_SHADOW", 24: "SKIN_BASE", 25: "H_DEEP", 26: "H_MID", 27: "BLACK"},
            29: {20: "BLACK", 21: "H_SHADOW", 22: "EYE_LASH", 23: "SKIN_BLUSH", 24: "SKIN_BLUSH", 25: "EYE_LASH", 26: "H_MID", 27: "BLACK"},
            30: {20: "BLACK", 21: "EYE_SPEC", 22: "EYE_IRIS", 23: "SKIN_BASE", 24: "SKIN_BASE", 25: "EYE_IRIS", 26: "EYE_SPEC", 27: "BLACK"},
            31: {20: "BLACK", 21: "SKIN_BLUSH", 22: "SKIN_BASE", 23: "SKIN_BASE", 24: "SKIN_BASE", 25: "SKIN_BASE", 26: "SKIN_BLUSH", 27: "BLACK"},
            32: {20: "BLACK", 21: "GOLD_HI", 22: "SKIN_DEEP", 23: "W_HI", 24: "W_HI", 25: "W_HI", 26: "GOLD_HI", 27: "BLACK"},
            33: {19: "BLACK", 20: "GOLD_MID", 21: "W_HI", 22: "W_MID", 23: "W_CREST", 24: "W_CREST", 25: "W_HI", 26: "W_MID", 27: "GOLD_MID", 28: "BLACK"},
            34: {19: "BLACK", 20: "W_HI", 21: "W_MID", 22: "SKIN_BLUSH", 23: "SKIN_BASE", 24: "W_CREST", 25: "W_HI", 26: "W_MID", 27: "W_HI", 28: "BLACK"},
            35: {19: "BLACK", 20: "W_SHADOW", 21: "SKIN_BASE", 22: "SKIN_BLUSH", 23: "W_HI", 24: "W_CREST", 25: "W_HI", 26: "W_MID", 27: "W_SHADOW", 28: "BLACK"},
            36: {20: "BLACK", 21: "BLACK", 22: "W_MID", 23: "W_HI", 24: "W_CREST", 25: "W_HI", 26: "W_MID", 27: "W_SHADOW", 28: "BLACK"},
            37: {21: "BLACK", 22: "LEATHER_MID", 23: "LEATHER_MID", 24: "GOLD_HI", 25: "GOLD_HI", 26: "LEATHER_MID", 27: "LEATHER_DARK", 28: "BLACK"},
            38: {21: "BLACK", 22: "W_SHADOW", 23: "W_MID", 24: "BLACK", 25: "BLACK", 26: "W_MID", 27: "W_SHADOW", 28: "BLACK"},
            39: {20: "BLACK", 21: "W_MID", 22: "W_HI", 23: "BLACK", 25: "BLACK", 26: "W_HI", 27: "W_MID", 28: "BLACK"},
            40: {20: "BLACK", 21: "W_MID", 22: "W_HI", 23: "BLACK", 24: "BLACK", 25: "W_HI", 26: "W_MID", 27: "BLACK"},
            41: {19: "BLACK", 20: "W_SHADOW", 21: "STEEL_LOW", 22: "BLACK", 25: "BLACK", 26: "STEEL_LOW", 27: "W_SHADOW", 28: "BLACK"},
            42: {19: "BLACK", 20: "STEEL_HI", 21: "STEEL_MID", 22: "BLACK", 25: "BLACK", 26: "STEEL_LOW", 27: "STEEL_HI", 28: "STEEL_HI", 29: "BLACK"},
        }
        
    return _render_matrix(MAP, C_FEMALE_BLONDE)


# ==============================================================================
# 2. MALE ADVENTURER POSES
# ==============================================================================

def render_male_pose(pose_name: str = "rogue_idle") -> Tuple[Image.Image, Image.Image, Image.Image]:
    """
    Renders Character B in one of three expressive body language poses:
    - 'rogue_idle': Casual weight on back foot, hand near dagger sheath, pauldron forward.
    - 'duelist_stance': Angular 3/4 torso tension, hand poised near sword hilt, alert feet.
    - 'alert_stalking': Lowered center of gravity, agile posture, focused ruby gaze.
    """
    if pose_name == "rogue_idle":
        # Casual weight on right foot, right hand on hip near dagger, left pauldron forward
        MAP = {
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
    elif pose_name == "duelist_stance":
        # Tense angled duelist stance, right hand forward, left hand back
        MAP = {
            18: {23: "BLACK", 24: "BLACK"},
            19: {22: "BLACK", 23: "H_SPEC", 24: "H_HI", 25: "BLACK"},
            20: {21: "BLACK", 22: "H_HI", 23: "H_SPEC", 24: "H_MID", 25: "H_HI", 26: "BLACK"},
            21: {20: "BLACK", 21: "H_SPEC", 22: "H_HI", 23: "H_MID", 24: "H_SHADOW", 25: "H_MID", 26: "H_SPEC", 27: "BLACK"},
            22: {20: "BLACK", 21: "H_HI", 22: "H_MID", 23: "H_SHADOW", 24: "H_MID", 25: "H_HI", 26: "H_MID", 27: "BLACK"},
            23: {20: "BLACK", 21: "H_MID", 22: "H_SHADOW", 23: "H_HI", 24: "H_SPEC", 25: "H_MID", 26: "H_SHADOW", 27: "BLACK"},
            24: {20: "BLACK", 21: "H_SHADOW", 22: "H_MID", 23: "H_SHADOW", 24: "H_HI", 25: "H_MID", 26: "H_SHADOW", 27: "H_MID", 28: "BLACK"},
            25: {20: "BLACK", 21: "H_MID", 22: "H_SHADOW", 23: "H_DEEP", 24: "H_MID", 25: "H_SHADOW", 26: "H_MID", 27: "H_DEEP", 28: "BLACK"},
            26: {20: "BLACK", 21: "H_SHADOW", 22: "H_MID", 23: "SKIN_SPEC", 24: "SKIN_SPEC", 25: "H_DEEP", 26: "SKIN_SPEC", 27: "H_MID", 28: "BLACK"},
            27: {20: "BLACK", 21: "H_DEEP", 22: "SKIN_SPEC", 23: "SKIN_BASE", 24: "SKIN_BASE", 25: "SKIN_SPEC", 26: "SKIN_SHADOW", 27: "H_SHADOW", 28: "BLACK"},
            28: {21: "BLACK", 22: "H_DEEP", 23: "EYE_LASH", 24: "SKIN_SHADOW", 25: "SKIN_BASE", 26: "EYE_LASH", 27: "H_DEEP", 28: "BLACK"},
            29: {21: "BLACK", 22: "EYE_SPEC", 23: "EYE_IRIS", 24: "SKIN_BASE", 25: "SKIN_BASE", 26: "EYE_IRIS", 27: "EYE_SPEC", 28: "BLACK"},
            30: {21: "BLACK", 22: "SKIN_BLUSH", 23: "SKIN_BASE", 24: "SKIN_BASE", 25: "SKIN_BASE", 26: "SKIN_BLUSH", 27: "BLACK"},
            31: {21: "BLACK", 22: "D_MID", 23: "SKIN_SHADOW", 24: "SKIN_BASE", 25: "SKIN_SHADOW", 26: "D_MID", 27: "D_SHADOW", 28: "BLACK"},
            32: {20: "BLACK", 21: "STEEL_HI", 22: "STEEL_MID", 23: "D_MID", 24: "D_HI", 25: "D_HI", 26: "D_MID", 27: "D_SHADOW", 28: "BLACK"},
            33: {19: "BLACK", 20: "STEEL_MID", 21: "STEEL_LOW", 22: "D_HI", 23: "BRONZE_HI", 24: "BRONZE_MID", 25: "D_HI", 26: "D_MID", 27: "D_SHADOW", 28: "BLACK"},
            34: {19: "BLACK", 20: "SKIN_BLUSH", 21: "SKIN_BASE", 22: "D_HI", 23: "D_MID", 24: "BRONZE_HI", 25: "D_HI", 26: "D_MID", 27: "BLACK", 28: "BLACK"},
            35: {19: "BLACK", 20: "SKIN_BLUSH", 21: "BLACK", 22: "D_MID", 23: "D_HI", 24: "D_HI", 25: "D_MID", 26: "D_SHADOW", 27: "BLACK", 28: "SKIN_BASE", 29: "BLACK"},
            36: {21: "BLACK", 22: "D_MID", 23: "D_HI", 24: "D_HI", 25: "D_MID", 26: "D_SHADOW", 27: "BLACK", 28: "SKIN_BLUSH", 29: "BLACK"},
            37: {21: "BLACK", 22: "D_SHADOW", 23: "D_SHADOW", 24: "BRONZE_HI", 25: "BRONZE_HI", 26: "D_SHADOW", 27: "D_DEEP", 28: "BLACK"},
            38: {21: "BLACK", 22: "P_MID", 23: "P_SHADOW", 24: "BLACK", 25: "BLACK", 26: "P_MID", 27: "P_SHADOW", 28: "BLACK"},
            39: {20: "BLACK", 21: "P_MID", 22: "P_SHADOW", 23: "BLACK", 25: "BLACK", 26: "P_MID", 27: "P_SHADOW", 28: "BLACK"},
            40: {20: "BLACK", 21: "P_MID", 22: "P_SHADOW", 23: "BLACK", 25: "BLACK", 26: "P_SHADOW", 27: "P_MID", 28: "BLACK"},
            41: {19: "BLACK", 20: "BOOT_LEATHER", 21: "STEEL_LOW", 22: "BLACK", 26: "BLACK", 27: "STEEL_LOW", 28: "BOOT_LEATHER", 29: "BLACK"},
            42: {19: "BLACK", 20: "STEEL_HI", 21: "STEEL_LOW", 22: "BLACK", 26: "BLACK", 27: "STEEL_LOW", 28: "STEEL_HI", 29: "BLACK"},
        }
    else:  # "alert_stalking"
        # Lowered center of gravity, agile posture, alert gaze
        MAP = {
            19: {22: "BLACK", 23: "BLACK"},
            20: {21: "BLACK", 22: "H_SPEC", 23: "H_HI", 24: "BLACK", 25: "BLACK"},
            21: {20: "BLACK", 21: "H_HI", 22: "H_SPEC", 23: "H_MID", 24: "H_MID", 25: "H_HI", 26: "BLACK"},
            22: {19: "BLACK", 20: "H_SPEC", 21: "H_HI", 22: "H_MID", 23: "H_SHADOW", 24: "H_MID", 25: "H_HI", 26: "H_SPEC", 27: "H_MID", 28: "BLACK"},
            23: {19: "BLACK", 20: "H_HI", 21: "H_MID", 22: "H_SHADOW", 23: "H_MID", 24: "H_HI", 25: "H_MID", 26: "H_MID", 27: "H_SHADOW", 28: "BLACK"},
            24: {19: "BLACK", 20: "H_MID", 21: "H_SHADOW", 22: "H_HI", 23: "H_SPEC", 24: "H_MID", 25: "H_SHADOW", 26: "H_MID", 27: "H_SHADOW", 28: "BLACK"},
            25: {19: "BLACK", 20: "H_SHADOW", 21: "H_MID", 22: "H_SHADOW", 23: "H_HI", 24: "H_MID", 25: "H_SHADOW", 26: "H_MID", 27: "H_SHADOW", 28: "H_MID", 29: "BLACK"},
            26: {19: "BLACK", 20: "H_MID", 21: "H_SHADOW", 22: "SKIN_SPEC", 23: "SKIN_SPEC", 24: "H_DEEP", 25: "SKIN_SPEC", 26: "H_SHADOW", 27: "H_MID", 28: "BLACK"},
            27: {19: "BLACK", 20: "H_DEEP", 21: "H_SHADOW", 22: "SKIN_SPEC", 23: "SKIN_BASE", 24: "SKIN_BASE", 25: "SKIN_SPEC", 26: "SKIN_SHADOW", 27: "H_DEEP", 28: "BLACK"},
            28: {20: "BLACK", 21: "H_DEEP", 22: "EYE_LASH", 23: "EYE_LASH", 24: "SKIN_SHADOW", 25: "SKIN_BASE", 26: "EYE_LASH", 27: "EYE_LASH", 28: "BLACK"},
            29: {20: "BLACK", 21: "H_SHADOW", 22: "EYE_SPEC", 23: "EYE_IRIS", 24: "SKIN_BASE", 25: "SKIN_BASE", 26: "EYE_IRIS", 27: "EYE_SPEC", 28: "BLACK"},
            30: {20: "BLACK", 21: "H_SHADOW", 22: "SKIN_BLUSH", 23: "SKIN_BASE", 24: "SKIN_BASE", 25: "SKIN_BASE", 26: "SKIN_BASE", 27: "SKIN_BLUSH", 28: "BLACK"},
            31: {20: "BLACK", 21: "H_DEEP", 22: "D_MID", 23: "SKIN_SHADOW", 24: "SKIN_BASE", 25: "SKIN_SHADOW", 26: "D_MID", 27: "D_SHADOW", 28: "BLACK"},
            32: {19: "BLACK", 20: "STEEL_HI", 21: "STEEL_MID", 22: "D_MID", 23: "DEEP_OCC", 24: "D_HI", 25: "D_HI", 26: "D_MID", 27: "D_SHADOW", 28: "D_SHADOW", 29: "BLACK"},
            33: {19: "BLACK", 20: "STEEL_MID", 21: "STEEL_LOW", 22: "D_HI", 23: "BRONZE_HI", 24: "BRONZE_MID", 25: "D_HI", 26: "D_MID", 27: "D_SHADOW", 28: "D_MID", 29: "BLACK"},
            34: {19: "BLACK", 20: "STEEL_DARK", 21: "D_MID", 22: "D_HI", 23: "D_MID", 24: "BRONZE_HI", 25: "D_HI", 26: "D_MID", 27: "D_SHADOW", 28: "BLACK", 29: "SKIN_BLUSH", 30: "BLACK"},
            35: {19: "BLACK", 20: "SKIN_BLUSH", 21: "D_MID", 22: "D_MID", 23: "D_HI", 24: "D_HI", 25: "D_MID", 26: "D_SHADOW", 27: "D_SHADOW", 28: "BLACK", 29: "SKIN_BASE", 30: "BLACK"},
            36: {20: "BLACK", 21: "BLACK", 22: "D_MID", 23: "D_HI", 24: "D_HI", 25: "D_MID", 26: "D_SHADOW", 27: "D_SHADOW", 28: "BLACK", 29: "SKIN_BASE", 30: "BLACK"},
            37: {21: "BLACK", 22: "D_SHADOW", 23: "D_SHADOW", 24: "BRONZE_HI", 25: "BRONZE_HI", 26: "D_SHADOW", 27: "D_DEEP", 28: "BLACK"},
            38: {20: "BLACK", 21: "P_MID", 22: "P_SHADOW", 23: "BLACK", 25: "BLACK", 26: "P_MID", 27: "P_SHADOW", 28: "BLACK"},
            39: {19: "BLACK", 20: "P_MID", 21: "P_SHADOW", 22: "BLACK", 26: "BLACK", 27: "P_MID", 28: "P_SHADOW", 29: "BLACK"},
            40: {19: "BLACK", 20: "P_MID", 21: "P_SHADOW", 22: "BLACK", 26: "BLACK", 27: "P_SHADOW", 28: "P_MID", 29: "BLACK"},
            41: {18: "BLACK", 19: "BOOT_LEATHER", 20: "STEEL_LOW", 21: "BLACK", 26: "BLACK", 27: "STEEL_LOW", 28: "BOOT_LEATHER", 29: "BLACK"},
            42: {18: "BLACK", 19: "STEEL_HI", 20: "STEEL_LOW", 21: "BLACK", 26: "BLACK", 27: "STEEL_LOW", 28: "STEEL_HI", 29: "BLACK"},
        }

    return _render_matrix(MAP, C_MALE_BLACK)


# ==============================================================================
# 3. IDLE ANIMATIONS (8 FRAMES) WITH HARMONIC BREATHING & SECONDARY LAG
# ==============================================================================

def render_female_idle_frame(frame: int) -> Tuple[Image.Image, Image.Image, Image.Image]:
    """
    Renders Character A Idle Frame (8 frames):
    - 8 distinct harmonic breathing stages:
      * F0: Neutral baseline rest
      * F1: Inhale start (shoulder chest highlight expands)
      * F2: Inhale rise (+1px torso & head lift)
      * F3: Apex breath (circlet sapphire glint, hair crest at peak)
      * F4: Exhale hold (chest holds at peak, hair secondary trailing lag)
      * F5: Exhale drop (chest settles, hair continues trailing lag)
      * F6: Exhale settle (fabric fold settles, lock tips feather)
      * F7: Rebound to neutral rest
    - Solid feet anchored at baseline y=42.
    """
    f8 = frame % 8
    # Vertical lift table across 8 frames: 0, 0, 1, 1, 1, 0, 0, 0
    y_lift = 1 if f8 in (2, 3, 4) else 0
    # Secondary hair trail offset: lags lift by 1 frame (3, 4, 5)
    hair_lag = 1 if f8 in (3, 4, 5) else 0

    base_sprite, _, _ = render_female_pose("relaxed_standing")
    arr = np.array(base_sprite)
    frame_arr = np.zeros_like(arr)
    
    # Grounded legs and boots: y=38..42 stay completely grounded!
    frame_arr[38:43, :, :] = arr[38:43, :, :]
    frame_arr[37, :, :] = arr[37, :, :]
    
    # Torso, chest, collar: y=32..36 shifted by -y_lift
    for y in range(32, 37):
        target_y = y - y_lift
        frame_arr[target_y, :, :] = arr[y, :, :]
        
    # Head and face: y=26..31 shifted by -y_lift
    for y in range(26, 32):
        target_y = y - y_lift
        frame_arr[target_y, :, :] = arr[y, :, :]
        
    # Hair crown and circlet: y=19..25 shifted by -hair_lag
    for y in range(19, 26):
        target_y = y - hair_lag
        frame_arr[target_y, :, :] = arr[y, :, :]

    # Secondary Micro-Motion per stage:
    if f8 == 1:
        # F1: Inhale start - golden lock catches cream light & chest starts expansion
        frame_arr[24, 27, :3] = [255, 246, 204]
        frame_arr[35, 23, :3] = [255, 255, 255]
    elif f8 == 3:
        # F3: Apex - Sapphire gem on circlet catches specular flash!
        frame_arr[22 - hair_lag, 24, :3] = [180, 225, 255]
    elif f8 == 4:
        # F4: Eye blink / subtle glint shift
        frame_arr[30 - y_lift, 22, :3] = [242, 233, 242]
        frame_arr[30 - y_lift, 27, :3] = [242, 233, 242]
    elif f8 == 6:
        # F6: Exhale settle - blonde lock tip curves inward by 1px
        frame_arr[31, 20, :] = arr[31, 21, :]
    elif f8 == 7:
        # F7: Rebound - soft fabric fold shadow and circlet reset
        frame_arr[35, 23, :3] = [205, 215, 227]
        frame_arr[22, 24, :3] = [45, 130, 210]

    sprite = Image.fromarray(frame_arr, "RGBA")
    shadow = Image.new("RGBA", (48, 64), (0, 0, 0, 0))
    d_sh = ImageDraw.Draw(shadow)
    d_sh.ellipse([18, 41, 31, 45], fill=C_FEMALE_BLONDE["FLOOR_SHADOW"])
    
    composite = Image.new("RGBA", (48, 64), (0, 0, 0, 0))
    composite.alpha_composite(shadow, (0, 0))
    composite.alpha_composite(sprite, (0, 0))
    return sprite, shadow, composite


def render_male_idle_frame(frame: int) -> Tuple[Image.Image, Image.Image, Image.Image]:
    """
    Renders Character B Idle Frame (8 frames):
    - 8 distinct harmonic breathing stages:
      * F0: Neutral baseline rest
      * F1: Inhale start (pauldron gleam)
      * F2: Inhale rise (+1px torso & head lift)
      * F3: Apex breath (ruby eye glint, chest expansion)
      * F4: Exhale hold (messy hair fringe secondary trail)
      * F5: Exhale drop (torso settles, hair continues lag)
      * F6: Exhale settle (leather doublet fold settles)
      * F7: Rebound to neutral rest
    - Solid feet anchored at baseline y=42.
    """
    f8 = frame % 8
    y_lift = 1 if f8 in (2, 3, 4) else 0
    hair_lag = 1 if f8 in (3, 4, 5) else 0

    base_sprite, _, _ = render_male_pose("rogue_idle")
    arr = np.array(base_sprite)
    frame_arr = np.zeros_like(arr)
    
    # Grounded legs & boots: y=38..42
    frame_arr[38:43, :, :] = arr[38:43, :, :]
    frame_arr[37, :, :] = arr[37, :, :]
    
    # Torso and armor: y=31..36 shifted by -y_lift
    for y in range(31, 37):
        target_y = y - y_lift
        frame_arr[target_y, :, :] = arr[y, :, :]
        
    # Head and ruby eyes: y=26..30 shifted by -y_lift
    for y in range(26, 31):
        target_y = y - y_lift
        frame_arr[target_y, :, :] = arr[y, :, :]
        
    # Messy hair: y=18..25 shifted by -hair_lag
    for y in range(18, 26):
        target_y = y - hair_lag
        frame_arr[target_y, :, :] = arr[y, :, :]

    # Secondary Micro-Motion per stage:
    if f8 == 1:
        # F1: Steel pauldron catches light on shoulder expansion
        frame_arr[32, 20, :3] = [218, 222, 230]
    elif f8 == 3:
        # F3: Ruby eye glint peaks at breath apex
        frame_arr[29 - y_lift, 23, :3] = [255, 60, 60]
    elif f8 == 4:
        # F4: Eye blink / catchlight glint
        frame_arr[29 - y_lift, 22, :3] = [242, 233, 242]
        frame_arr[29 - y_lift, 27, :3] = [242, 233, 242]
    elif f8 == 6:
        # F6: Leather fold settles
        frame_arr[35, 23, :3] = [92, 80, 72]
    elif f8 == 7:
        # F7: Rebound to neutral
        frame_arr[34, 25, :3] = [58, 48, 42]

    sprite = Image.fromarray(frame_arr, "RGBA")
    shadow = Image.new("RGBA", (48, 64), (0, 0, 0, 0))
    d_sh = ImageDraw.Draw(shadow)
    d_sh.ellipse([18, 41, 31, 45], fill=C_MALE_BLACK["FLOOR_SHADOW"])
    
    composite = Image.new("RGBA", (48, 64), (0, 0, 0, 0))
    composite.alpha_composite(shadow, (0, 0))
    composite.alpha_composite(sprite, (0, 0))
    return sprite, shadow, composite


# ==============================================================================
# 4. WALK ANIMATIONS (8 FRAMES) WITH WEIGHT TRANSFER & HARMONIC CYCLE
# ==============================================================================

def render_female_walk_frame(frame: int) -> Tuple[Image.Image, Image.Image, Image.Image]:
    """
    Renders Character A Walk Frame (8 frames):
    Harmonic cycle:
    - Frame 0: Left Contact (stride extension, sole at y=42)
    - Frame 1: Left Down / Weight Acceptance (compression, torso drops 1px, sole at y=43)
    - Frame 2: Right Passing (right knee lifts, foot clears floor at y=41, torso rises)
    - Frame 3: Left Push-off / Apex (torso rises 1px, pushing to stride)
    - Frame 4: Right Contact (stride extension, sole at y=42)
    - Frame 5: Right Down / Weight Acceptance (compression, torso drops 1px, sole at y=43)
    - Frame 6: Left Passing (left knee lifts, foot clears floor at y=41, torso rises)
    - Frame 7: Right Push-off / Apex (torso rises 1px, pushing to stride)
    """
    f8 = frame % 8
    base_sprite, _, _ = render_female_pose("relaxed_standing")
    arr = np.array(base_sprite)
    frame_arr = np.zeros_like(arr)
    
    # Vertical torso bob:
    # Down frames (1, 5): +1px drop (compression)
    # Up frames (3, 7): -1px rise (apex push-off)
    # Contact & passing (0, 2, 4, 6): 0px normal
    bob_y = 1 if f8 in (1, 5) else (-1 if f8 in (3, 7) else 0)
    
    # Hair trailing lag behind body bob
    hair_lag = 1 if f8 in (2, 6) else (-1 if f8 in (4, 0) else 0)
    
    # Arm counter-swing:
    # Frame 0..3: Left arm back (-1px), Right arm forward (+1px)
    # Frame 4..7: Right arm back (-1px), Left arm forward (+1px)
    arm_dir = 1 if f8 < 4 else -1

    # Copy Head & Torso with vertical bob
    for y in range(19, 38):
        ty = y + bob_y
        if 0 <= ty < 64:
            frame_arr[ty, 18:31, :] = arr[y, 18:31, :]

    # Apply hair trailing lag to crown and locks
    for y in range(19, 26):
        ty = y + bob_y + hair_lag
        if 0 <= ty < 64:
            frame_arr[ty, 20:29, :] = arr[y, 20:29, :]

    # Leg & Foot dynamics per walk stage:
    # Left leg: x=20..22. Right leg: x=25..27.
    if f8 == 0:  # Left Contact
        # Left foot extended forward at y=42
        frame_arr[38:43, 20:23, :] = arr[38:43, 20:23, :]
        # Right foot trailing behind at y=41
        frame_arr[38:42, 25:28, :] = arr[38:42, 25:28, :]
    elif f8 == 1:  # Left Down (Compression)
        # Left foot flat, taking weight at y=43
        frame_arr[39:44, 20:23, :] = arr[38:43, 20:23, :]
        # Right foot beginning to lift at y=41
        frame_arr[38:42, 25:28, :] = arr[38:42, 25:28, :]
    elif f8 == 2:  # Right Passing
        # Left leg supporting at y=42
        frame_arr[38:43, 20:23, :] = arr[38:43, 20:23, :]
        # Right knee bent forward, foot lifted clearing floor at y=40
        frame_arr[37:41, 24:27, :] = arr[38:42, 25:28, :]
    elif f8 == 3:  # Left Push-off
        # Left toe pushing off at y=42
        frame_arr[37:42, 20:23, :] = arr[38:43, 20:23, :]
        # Right foot extending forward at y=41
        frame_arr[38:42, 25:28, :] = arr[38:42, 25:28, :]
    elif f8 == 4:  # Right Contact
        # Right foot extended forward at y=42
        frame_arr[38:43, 25:28, :] = arr[38:43, 25:28, :]
        # Left foot trailing behind at y=41
        frame_arr[38:42, 20:23, :] = arr[38:42, 20:23, :]
    elif f8 == 5:  # Right Down (Compression)
        # Right foot flat, taking weight at y=43
        frame_arr[39:44, 25:28, :] = arr[38:43, 25:28, :]
        # Left foot beginning to lift at y=41
        frame_arr[38:42, 20:23, :] = arr[38:42, 20:23, :]
    elif f8 == 6:  # Left Passing
        # Right leg supporting at y=42
        frame_arr[38:43, 25:28, :] = arr[38:43, 25:28, :]
        # Left knee bent forward, foot lifted clearing floor at y=40
        frame_arr[37:41, 21:24, :] = arr[38:42, 20:23, :]
    elif f8 == 7:  # Right Push-off
        # Right toe pushing off at y=42
        frame_arr[37:42, 25:28, :] = arr[38:43, 25:28, :]
        # Left foot extending forward at y=41
        frame_arr[38:42, 20:23, :] = arr[38:42, 20:23, :]

    sprite = Image.fromarray(frame_arr, "RGBA")
    shadow = Image.new("RGBA", (48, 64), (0, 0, 0, 0))
    d_sh = ImageDraw.Draw(shadow)
    d_sh.ellipse([18, 41, 31, 45], fill=C_FEMALE_BLONDE["FLOOR_SHADOW"])
    
    composite = Image.new("RGBA", (48, 64), (0, 0, 0, 0))
    composite.alpha_composite(shadow, (0, 0))
    composite.alpha_composite(sprite, (0, 0))
    return sprite, shadow, composite


def render_male_walk_frame(frame: int) -> Tuple[Image.Image, Image.Image, Image.Image]:
    """
    Renders Character B Walk Frame (8 frames):
    Harmonic cycle matching the reference rhythm with rogue swagger:
    - Left Contact -> Left Down -> Right Passing -> Left Push-off ->
      Right Contact -> Right Down -> Left Passing -> Right Push-off.
    """
    f8 = frame % 8
    base_sprite, _, _ = render_male_pose("rogue_idle")
    arr = np.array(base_sprite)
    frame_arr = np.zeros_like(arr)
    
    # Body bobbing:
    bob_y = 1 if f8 in (1, 5) else (-1 if f8 in (3, 7) else 0)
    hair_lag = 1 if f8 in (2, 6) else (-1 if f8 in (4, 0) else 0)

    # Copy Head, Torso, Pauldron with bob
    for y in range(18, 38):
        ty = y + bob_y
        if 0 <= ty < 64:
            frame_arr[ty, 18:31, :] = arr[y, 18:31, :]

    # Messy hair trailing
    for y in range(18, 25):
        ty = y + bob_y + hair_lag
        if 0 <= ty < 64:
            frame_arr[ty, 20:28, :] = arr[y, 20:28, :]

    # Legs & Feet (Left: x=20..22, Right: x=25..27)
    if f8 == 0:  # Left Contact
        frame_arr[38:43, 20:23, :] = arr[38:43, 20:23, :]
        frame_arr[38:42, 25:28, :] = arr[38:42, 25:28, :]
    elif f8 == 1:  # Left Down (Compression)
        frame_arr[39:44, 20:23, :] = arr[38:43, 20:23, :]
        frame_arr[38:42, 25:28, :] = arr[38:42, 25:28, :]
    elif f8 == 2:  # Right Passing
        frame_arr[38:43, 20:23, :] = arr[38:43, 20:23, :]
        frame_arr[37:41, 24:27, :] = arr[38:42, 25:28, :]
    elif f8 == 3:  # Left Push-off
        frame_arr[37:42, 20:23, :] = arr[38:43, 20:23, :]
        frame_arr[38:42, 25:28, :] = arr[38:42, 25:28, :]
    elif f8 == 4:  # Right Contact
        frame_arr[38:43, 25:28, :] = arr[38:43, 25:28, :]
        frame_arr[38:42, 20:23, :] = arr[38:42, 20:23, :]
    elif f8 == 5:  # Right Down (Compression)
        frame_arr[39:44, 25:28, :] = arr[38:43, 25:28, :]
        frame_arr[38:42, 20:23, :] = arr[38:42, 20:23, :]
    elif f8 == 6:  # Left Passing
        frame_arr[38:43, 25:28, :] = arr[38:43, 25:28, :]
        frame_arr[37:41, 21:24, :] = arr[38:42, 20:23, :]
    elif f8 == 7:  # Right Push-off
        frame_arr[37:42, 25:28, :] = arr[38:43, 25:28, :]
        frame_arr[38:42, 20:23, :] = arr[38:42, 20:23, :]

    sprite = Image.fromarray(frame_arr, "RGBA")
    shadow = Image.new("RGBA", (48, 64), (0, 0, 0, 0))
    d_sh = ImageDraw.Draw(shadow)
    d_sh.ellipse([18, 41, 31, 45], fill=C_MALE_BLACK["FLOOR_SHADOW"])
    
    composite = Image.new("RGBA", (48, 64), (0, 0, 0, 0))
    composite.alpha_composite(shadow, (0, 0))
    composite.alpha_composite(sprite, (0, 0))
    return sprite, shadow, composite
