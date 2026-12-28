"""
Adventurer Family Engine:
Implements the shared visual language, palette system, and anatomical architecture
extracted from the forensic analysis of both 'The Male adventurer - Free' and
'The Female Adventurer - Free'.

Key Principles:
1. Shared Anatomical Frame:
   - 48x64 canvas.
   - 12px active character width (x: 19..30, outline at 18..31).
   - Ground baseline contact line at y=42 (feet sole at y=42).
2. Shared Shading & Lighting:
   - 135-degree top-left key lighting.
   - 3-layer eye socket: dark lash brow, vivid iris (cyan-blue for male, cobalt-blue for female),
     and 1px specular white catchlight (#f2e9f2 / #ffffff).
   - Shared skin ramp: #f2e9f2, #e5959f, #c16a7d, #43153b.
   - Shared metal/steel ramp: #aeaeae, #737373, #595959, #404040.
3. Gender-Specific Design Differentiation:
   - Male: Tall spiky dark purple hair (y=17..27), blue doublet with red collar/ascot,
     grey trousers, crimson/steel boots.
   - Female: Layered flowing auburn hair (y=20..32), forest green tunic with scooped collar,
     silver shoulder pauldrons, dark leather pants, steel greaves.
"""

from typing import Dict, Tuple
from PIL import Image, ImageDraw
import numpy as np

# Shared Master Palette directly extracted from the original Male & Female references
SHARED_PALETTE: Dict[str, Tuple[int, int, int, int]] = {
    # Transparent
    "VOID": (0, 0, 0, 0),
    
    # Universal Outlines & Occlusion
    "BLACK": (0, 0, 0, 255),            # #000000 Primary outer contour
    "CREVICE": (35, 7, 38, 255),        # #230726 Deepest garment crevice
    "DARK_SHADOW": (67, 21, 59, 255),   # #43153b Deep ambient occlusion
    
    # Shared Skin Ramp (Identical across Male & Female)
    "SKIN_SPEC": (242, 233, 242, 255),  # #f2e9f2 Forehead / brow glint & eye white
    "SKIN_BASE": (229, 149, 159, 255),  # #e5959f Warm peach skin body
    "SKIN_BLUSH": (193, 106, 125, 255), # #c16a7d Cheek blush & hand shadow
    "SKIN_SHADOW": (140, 75, 99, 255),  # #8c4b63 Jawline shadow
    
    # Shared Metal & Armor Ramp
    "STEEL_HI": (174, 174, 174, 255),   # #aeaeae Polished specular metal
    "STEEL_MID": (143, 143, 143, 255),  # #8f8f8f Bright armor plate
    "STEEL_LOW": (115, 115, 115, 255),  # #737373 Burnished steel plate
    "STEEL_DARK": (89, 89, 89, 255),    # #595959 Shadowed armor bevel
    "STEEL_DEEP": (64, 64, 64, 255),    # #404040 Dark steel contour
    
    # Male-Specific: Spiky Purple Hair
    "M_HAIR_HI": (60, 41, 94, 255),     # #3c295e Spiky hair midtone
    "M_HAIR_BASE": (44, 29, 72, 255),   # #2c1d48 Hair body base
    "M_HAIR_SHADOW": (29, 17, 51, 255), # #1d1133 Hair fold / crevice
    
    # Male-Specific: Cyan Eye
    "M_EYE_IRIS": (62, 125, 141, 255),  # #3e7d8d Cyan-blue iris
    "M_EYEBROW": (102, 51, 75, 255),    # #66334b Brow ridge
    
    # Male-Specific: Blue Tunic & Red Ascot
    "M_TUNIC_HI": (60, 84, 143, 255),   # #3c548f Tunic fold highlight
    "M_TUNIC_BASE": (50, 65, 127, 255), # #32417f Tunic body cloth
    "M_ASCOT_HI": (172, 50, 50, 255),   # #ac3232 Red collar / ascot highlight
    "M_ASCOT_BASE": (119, 18, 18, 255), # #771212 Red collar cloth
    "M_BOOT_RED": (119, 19, 19, 255),   # #771313 Red boot leather
    
    # Female-Specific: Flowing Auburn Hair
    "F_HAIR_CREST": (193, 106, 125, 255), # #c16a7d Specular crest
    "F_HAIR_HI": (145, 60, 81, 255),      # #913c51 Lock highlight
    "F_HAIR_BASE": (110, 39, 73, 255),    # #6e2749 Hair midtone
    "F_HAIR_SHADOW": (87, 23, 72, 255),   # #571748 Lock crease
    "F_HAIR_DEEP": (49, 13, 53, 255),     # #310d35 Deepest crevice
    
    # Female-Specific: Cobalt Eye & Green Tunic
    "F_EYE_LASH": (28, 24, 89, 255),      # #1c1859 Deep navy top lash
    "F_EYE_IRIS": (80, 120, 161, 255),    # #5078a1 Cobalt blue iris
    "F_TUNIC_HI": (59, 128, 77, 255),     # #3b804d Forest green highlight
    "F_TUNIC_BASE": (42, 105, 87, 255),   # #2a6957 Deep teal green cloth
    
    # Female-Specific: Leather Belt & Pants
    "F_BELT_BASE": (34, 32, 40, 255),     # #222028 Dark leather belt
    "F_BELT_HI": (52, 51, 54, 255),       # #343336 Leather fold / buckle
    
    # Shared Floor Decal Shadow
    "FLOOR_SHADOW": (20, 15, 30, 90),     # Decoupled ground shadow
}


def build_male_adventurer_prototype() -> Tuple[Image.Image, Image.Image, Image.Image]:
    """
    Renders the reconstructed Male Adventurer prototype on 48x64 canvas,
    reproducing the authentic pixel structure of 'The Male adventurer - Free':
    - Spiky dark purple hair reaching y=17
    - Cyan eyes with white catchlight
    - Blue doublet tunic with red ascot collar
    - Steel grey trousers and crimson/steel boots
    - Ground baseline at y=42
    """
    sprite = Image.new("RGBA", (48, 64), (0, 0, 0, 0))
    shadow = Image.new("RGBA", (48, 64), (0, 0, 0, 0))
    
    # Ground shadow decal at y=42
    d_sh = ImageDraw.Draw(shadow)
    d_sh.ellipse([18, 41, 31, 45], fill=SHARED_PALETTE["FLOOR_SHADOW"])
    
    # Pixel Matrix (x: 18..31, y: 17..42)
    MALE_MAP = {
        # y=17: Top center hair spike
        17: {25: "BLACK", 26: "BLACK"},
        # y=18: Spike volume
        18: {24: "BLACK", 25: "M_HAIR_HI", 26: "BLACK"},
        # y=19: Crown spikes spreading
        19: {23: "BLACK", 24: "BLACK", 25: "M_HAIR_HI", 26: "BLACK", 27: "BLACK"},
        # y=20: Upper cranium with spiky silhouette
        20: {21: "BLACK", 22: "BLACK", 23: "M_HAIR_BASE", 24: "M_HAIR_SHADOW", 25: "M_HAIR_SHADOW", 26: "M_HAIR_BASE", 27: "M_HAIR_BASE", 28: "BLACK", 29: "BLACK", 30: "BLACK"},
        # y=21: Full hair width with lock definition
        21: {20: "BLACK", 21: "M_HAIR_BASE", 22: "M_HAIR_BASE", 23: "M_HAIR_HI", 24: "M_HAIR_BASE", 25: "M_HAIR_SHADOW", 26: "M_HAIR_HI", 27: "M_HAIR_BASE", 28: "M_HAIR_HI", 29: "M_HAIR_HI", 30: "BLACK"},
        # y=22: Hair volume & side contour
        22: {19: "BLACK", 20: "M_HAIR_BASE", 21: "M_HAIR_HI", 22: "M_HAIR_HI", 23: "M_HAIR_BASE", 24: "M_HAIR_HI", 25: "M_HAIR_HI", 26: "M_HAIR_BASE", 27: "M_HAIR_HI", 28: "M_HAIR_BASE", 29: "BLACK"},
        # y=23: Temple locks wrapping head
        23: {19: "BLACK", 20: "M_HAIR_BASE", 21: "M_HAIR_HI", 22: "M_HAIR_HI", 23: "M_HAIR_HI", 24: "M_HAIR_HI", 25: "M_HAIR_HI", 26: "M_HAIR_HI", 27: "M_HAIR_HI", 28: "M_HAIR_HI", 29: "M_HAIR_BASE", 30: "BLACK"},
        # y=24: Forehead hairline transition
        24: {19: "BLACK", 20: "M_HAIR_BASE", 21: "M_HAIR_HI", 22: "M_HAIR_HI", 23: "M_HAIR_HI", 24: "M_HAIR_HI", 25: "M_HAIR_HI", 26: "M_HAIR_HI", 27: "M_HAIR_HI", 28: "M_HAIR_HI", 29: "M_HAIR_BASE", 30: "BLACK"},
        # y=25: Lower hair and temple shadow
        25: {19: "BLACK", 20: "M_HAIR_BASE", 21: "M_HAIR_HI", 22: "M_HAIR_HI", 23: "M_HAIR_BASE", 24: "M_HAIR_HI", 25: "M_HAIR_HI", 26: "M_HAIR_HI", 27: "M_HAIR_HI", 28: "M_HAIR_HI", 29: "M_HAIR_BASE", 30: "BLACK"},
        # y=26: Sideburns and brow arch
        26: {19: "BLACK", 20: "M_HAIR_BASE", 21: "M_HAIR_BASE", 22: "M_HAIR_HI", 23: "M_HAIR_BASE", 24: "M_HAIR_HI", 25: "M_HAIR_HI", 26: "M_HAIR_BASE", 27: "M_HAIR_HI", 28: "M_HAIR_BASE", 29: "M_HAIR_BASE", 30: "BLACK"},
        # y=27: Brow ridge and forehead skin base
        27: {19: "BLACK", 20: "M_HAIR_SHADOW", 21: "M_HAIR_BASE", 22: "M_HAIR_BASE", 23: "M_HAIR_SHADOW", 24: "M_HAIR_BASE", 25: "M_HAIR_BASE", 26: "M_HAIR_SHADOW", 27: "M_HAIR_BASE", 28: "M_HAIR_BASE", 29: "M_HAIR_SHADOW", 30: "BLACK"},
        # y=28: Eye sockets, brow shadow and specular forehead
        28: {20: "BLACK", 21: "M_HAIR_SHADOW", 22: "STEEL_HI", 23: "M_EYEBROW", 24: "SKIN_BLUSH", 25: "SKIN_BLUSH", 26: "M_EYEBROW", 27: "STEEL_HI", 28: "M_HAIR_SHADOW", 29: "BLACK"},
        # y=29: Expressive Cyan Eyes with Specular Catchlights!
        29: {20: "BLACK", 21: "M_HAIR_SHADOW", 22: "SKIN_SPEC", 23: "M_EYE_IRIS", 24: "SKIN_BASE", 25: "SKIN_BASE", 26: "M_EYE_IRIS", 27: "SKIN_SPEC", 28: "M_HAIR_SHADOW", 29: "BLACK"},
        # y=30: Cheeks, soft nose bridge, sideburn tips
        30: {20: "BLACK", 21: "M_HAIR_SHADOW", 22: "SKIN_BLUSH", 23: "SKIN_BASE", 24: "SKIN_BASE", 25: "SKIN_BASE", 26: "SKIN_BASE", 27: "SKIN_BLUSH", 28: "M_HAIR_SHADOW", 29: "BLACK"},
        # y=31: Masculine Red Ascot / Neckerchief Collar
        31: {20: "BLACK", 21: "M_HAIR_SHADOW", 22: "M_ASCOT_BASE", 23: "M_ASCOT_BASE", 24: "M_ASCOT_BASE", 25: "M_ASCOT_BASE", 26: "M_ASCOT_BASE", 27: "M_ASCOT_BASE", 28: "M_HAIR_SHADOW", 29: "BLACK"},
        # y=32: Shoulders and Blue Doublet collar
        32: {19: "BLACK", 20: "M_TUNIC_BASE", 21: "M_HAIR_SHADOW", 22: "M_TUNIC_BASE", 23: "DARK_SHADOW", 24: "M_TUNIC_BASE", 25: "M_TUNIC_BASE", 26: "M_TUNIC_BASE", 27: "DARK_SHADOW", 28: "M_HAIR_SHADOW", 29: "M_TUNIC_BASE", 30: "BLACK"},
        # y=33: Upper chest & arms
        33: {19: "BLACK", 20: "M_TUNIC_BASE", 21: "M_TUNIC_BASE", 22: "SKIN_BASE", 23: "SKIN_BASE", 24: "M_TUNIC_HI", 25: "M_TUNIC_HI", 26: "M_TUNIC_HI", 27: "DARK_SHADOW", 28: "M_TUNIC_BASE", 29: "M_TUNIC_BASE", 30: "BLACK"},
        # y=34: Chest fold & hands resting on hips
        34: {19: "BLACK", 20: "SKIN_BLUSH", 21: "SKIN_BLUSH", 22: "SKIN_BASE", 23: "SKIN_BASE", 24: "M_TUNIC_HI", 25: "M_TUNIC_HI", 26: "M_TUNIC_HI", 27: "DARK_SHADOW", 28: "BLACK", 29: "SKIN_BLUSH", 30: "BLACK"},
        # y=35: Lower torso and sleeves
        35: {19: "BLACK", 20: "SKIN_BLUSH", 21: "SKIN_BLUSH", 22: "DARK_SHADOW", 23: "M_TUNIC_BASE", 24: "M_TUNIC_HI", 25: "M_TUNIC_HI", 26: "M_TUNIC_HI", 27: "M_TUNIC_BASE", 28: "BLACK", 29: "SKIN_BASE", 30: "BLACK"},
        # y=36: Tunic hem bunching
        36: {20: "BLACK", 21: "BLACK", 22: "M_TUNIC_BASE", 23: "M_TUNIC_HI", 24: "M_TUNIC_HI", 25: "M_TUNIC_HI", 26: "M_TUNIC_HI", 27: "M_TUNIC_HI", 28: "BLACK", 29: "SKIN_BASE", 30: "BLACK"},
        # y=37: Wide Steel-Grey Belt
        37: {21: "BLACK", 22: "STEEL_DARK", 23: "STEEL_LOW", 24: "STEEL_LOW", 25: "STEEL_LOW", 26: "STEEL_LOW", 27: "STEEL_DARK", 28: "BLACK", 29: "BLACK"},
        # y=38: Pelvis and Inseam separation
        38: {21: "BLACK", 22: "STEEL_LOW", 23: "STEEL_DARK", 24: "BLACK", 25: "BLACK", 26: "STEEL_DEEP", 27: "STEEL_LOW", 28: "BLACK"},
        # y=39: Distinct legs with negative space gap
        39: {20: "BLACK", 21: "STEEL_LOW", 22: "STEEL_DARK", 23: "BLACK", 26: "BLACK", 27: "STEEL_DARK", 28: "STEEL_LOW", 29: "BLACK"},
        # y=40: Trousers to boot cuff transition
        40: {20: "BLACK", 21: "STEEL_LOW", 22: "STEEL_DARK", 23: "BLACK", 24: "BLACK", 25: "STEEL_DEEP", 26: "STEEL_LOW", 27: "BLACK"},
        # y=41: Crimson Leather & Steel Boots
        41: {19: "BLACK", 20: "M_ASCOT_HI", 21: "M_BOOT_RED", 22: "BLACK", 25: "BLACK", 26: "M_BOOT_RED", 27: "M_ASCOT_HI", 28: "BLACK"},
        # y=42: Polished Steel Toe Caps at baseline y=42!
        42: {19: "BLACK", 20: "STEEL_HI", 21: "STEEL_LOW", 22: "BLACK", 25: "BLACK", 26: "M_BOOT_RED", 27: "STEEL_HI", 28: "STEEL_HI", 29: "BLACK"},
    }

    for y, row_pixels in MALE_MAP.items():
        for x, color_key in row_pixels.items():
            sprite.putpixel((x, y), SHARED_PALETTE[color_key])

    composite = Image.new("RGBA", (48, 64), (0, 0, 0, 0))
    composite.alpha_composite(shadow, (0, 0))
    composite.alpha_composite(sprite, (0, 0))

    return sprite, shadow, composite


def build_female_adventurer_prototype() -> Tuple[Image.Image, Image.Image, Image.Image]:
    """
    Renders the reconstructed Female Adventurer prototype on 48x64 canvas,
    reproducing the authentic pixel structure of 'The Female Adventurer - Free':
    - Layered auburn hair starting at y=20 with framing locks
    - Cobalt blue eyes with white catchlight
    - Forest green doublet tunic with scooped collar
    - Silver shoulder pauldrons
    - Dark leather pants with 2px negative space inseam
    - Steel greaves with polished toe highlights
    - Ground baseline at y=42
    """
    sprite = Image.new("RGBA", (48, 64), (0, 0, 0, 0))
    shadow = Image.new("RGBA", (48, 64), (0, 0, 0, 0))
    
    # Ground shadow decal at y=42
    d_sh = ImageDraw.Draw(shadow)
    d_sh.ellipse([18, 41, 31, 45], fill=SHARED_PALETTE["FLOOR_SHADOW"])
    
    # Pixel Matrix (x: 18..31, y: 20..42)
    FEMALE_MAP = {
        # y=20: Hair crown top
        20: {23: "BLACK", 24: "BLACK", 25: "BLACK", 26: "BLACK"},
        # y=21: Crown highlight and base
        21: {22: "BLACK", 23: "F_HAIR_BASE", 24: "F_HAIR_HI", 25: "F_HAIR_HI", 26: "F_HAIR_BASE", 27: "BLACK"},
        # y=22: Bangs parting crease
        22: {22: "BLACK", 23: "BLACK", 24: "BLACK", 25: "BLACK", 26: "BLACK", 27: "BLACK"},
        # y=23: Bangs volume and side locks starting
        23: {21: "BLACK", 22: "F_HAIR_DEEP", 23: "F_HAIR_BASE", 24: "F_HAIR_DEEP", 25: "F_HAIR_BASE", 26: "F_HAIR_DEEP", 27: "F_HAIR_BASE", 28: "BLACK"},
        # y=24: Asymmetrical bangs drape
        24: {20: "BLACK", 21: "F_HAIR_DEEP", 22: "F_HAIR_BASE", 23: "F_HAIR_SHADOW", 24: "F_HAIR_DEEP", 25: "F_HAIR_BASE", 26: "F_HAIR_SHADOW", 27: "F_HAIR_BASE", 28: "F_HAIR_HI", 29: "BLACK"},
        # y=25: Lock crease shading
        25: {20: "BLACK", 21: "F_HAIR_SHADOW", 22: "F_HAIR_DEEP", 23: "F_HAIR_SHADOW", 24: "F_HAIR_SHADOW", 25: "F_HAIR_DEEP", 26: "F_HAIR_DEEP", 27: "F_HAIR_SHADOW", 28: "F_HAIR_BASE", 29: "BLACK"},
        # y=26: Forehead exposure beneath fringe
        26: {20: "BLACK", 21: "F_HAIR_DEEP", 22: "F_HAIR_SHADOW", 23: "F_HAIR_HI", 24: "F_HAIR_HI", 25: "F_HAIR_SHADOW", 26: "F_HAIR_HI", 27: "F_HAIR_DEEP", 28: "F_HAIR_SHADOW", 29: "BLACK"},
        # y=27: Side locks framing face
        27: {19: "BLACK", 20: "BLACK", 21: "F_HAIR_SHADOW", 22: "F_HAIR_SHADOW", 23: "F_HAIR_SHADOW", 24: "F_HAIR_SHADOW", 25: "F_HAIR_SHADOW", 26: "F_HAIR_BASE", 27: "F_HAIR_SHADOW", 28: "F_HAIR_HI", 29: "BLACK"},
        # y=28: Forehead, temples, cheek framing
        28: {19: "BLACK", 20: "F_HAIR_BASE", 21: "F_HAIR_BASE", 22: "F_HAIR_SHADOW", 23: "F_HAIR_DEEP", 24: "F_HAIR_DEEP", 25: "SKIN_SHADOW", 26: "F_HAIR_BASE", 27: "F_HAIR_DEEP", 28: "F_HAIR_BASE", 29: "BLACK", 30: "BLACK"},
        # y=29: Upper lash line and brow
        29: {20: "BLACK", 21: "F_HAIR_DEEP", 22: "F_HAIR_DEEP", 23: "F_EYE_LASH", 24: "SKIN_BLUSH", 25: "SKIN_BLUSH", 26: "F_EYE_LASH", 27: "STEEL_HI", 28: "F_HAIR_SHADOW", 29: "F_HAIR_BASE", 30: "BLACK"},
        # y=30: Expressive Cobalt Eyes with Specular Catchlights!
        30: {20: "BLACK", 21: "F_HAIR_BASE", 22: "SKIN_SPEC", 23: "F_EYE_IRIS", 24: "SKIN_BASE", 25: "SKIN_BASE", 26: "F_EYE_IRIS", 27: "SKIN_SPEC", 28: "F_HAIR_DEEP", 29: "BLACK"},
        # y=31: Cheeks, soft nose bridge, chin contour
        31: {20: "BLACK", 21: "F_HAIR_BASE", 22: "SKIN_BLUSH", 23: "SKIN_BASE", 24: "SKIN_BASE", 25: "SKIN_BASE", 26: "SKIN_BASE", 27: "SKIN_BLUSH", 28: "F_HAIR_BASE", 29: "BLACK"},
        # y=32: Scooped collar and green tunic neckline
        32: {21: "BLACK", 22: "BLACK", 23: "CREVICE", 24: "F_TUNIC_BASE", 25: "F_TUNIC_BASE", 26: "F_TUNIC_BASE", 27: "BLACK", 28: "BLACK"},
        # y=33: Shoulder Pauldrons & Tunic chest
        33: {20: "BLACK", 21: "STEEL_MID", 22: "F_TUNIC_BASE", 23: "DARK_SHADOW", 24: "F_TUNIC_HI", 25: "F_TUNIC_HI", 26: "F_TUNIC_HI", 27: "DARK_SHADOW", 28: "STEEL_MID", 29: "BLACK"},
        # y=34: Pauldrons, chest curve, and sleeves
        34: {19: "BLACK", 20: "STEEL_MID", 21: "STEEL_MID", 22: "SKIN_BASE", 23: "SKIN_BASE", 24: "F_TUNIC_HI", 25: "F_TUNIC_HI", 26: "F_TUNIC_HI", 27: "SKIN_BASE", 28: "SKIN_BASE", 29: "STEEL_MID", 30: "BLACK"},
        # y=35: Armor shadow, fabric folds, and waist taper
        35: {19: "BLACK", 20: "STEEL_DARK", 21: "STEEL_DARK", 22: "SKIN_BLUSH", 23: "SKIN_BLUSH", 24: "F_TUNIC_HI", 25: "F_TUNIC_HI", 26: "F_TUNIC_HI", 27: "SKIN_BLUSH", 28: "SKIN_BLUSH", 29: "STEEL_DARK", 30: "BLACK"},
        # y=36: Tunic hem bunching over belt
        36: {20: "BLACK", 21: "BLACK", 22: "F_TUNIC_BASE", 23: "F_TUNIC_HI", 24: "F_TUNIC_HI", 25: "F_TUNIC_HI", 26: "F_TUNIC_HI", 27: "F_TUNIC_BASE", 28: "BLACK", 29: "BLACK"},
        # y=37: Dark Leather Cinched Belt
        37: {21: "BLACK", 22: "F_BELT_BASE", 23: "F_BELT_BASE", 24: "F_BELT_HI", 25: "F_BELT_HI", 26: "F_BELT_HI", 27: "F_BELT_BASE", 28: "BLACK"},
        # y=38: Pelvis and Inseam separation
        38: {21: "BLACK", 22: "F_BELT_BASE", 23: "F_BELT_HI", 24: "BLACK", 25: "BLACK", 26: "F_BELT_BASE", 27: "F_BELT_HI", 28: "BLACK"},
        # y=39: Hands resting on hips & distinct legs
        39: {20: "BLACK", 21: "SKIN_BLUSH", 22: "SKIN_BASE", 23: "BLACK", 25: "BLACK", 26: "F_BELT_BASE", 27: "SKIN_BASE", 28: "BLACK"},
        # y=40: Fitted breeches with 2px negative space gap
        40: {20: "BLACK", 21: "F_BELT_BASE", 22: "F_BELT_HI", 23: "BLACK", 24: "BLACK", 25: "F_BELT_BASE", 26: "F_BELT_HI", 27: "BLACK"},
        # y=41: Steel greaves shin plates
        41: {19: "BLACK", 20: "STEEL_LOW", 21: "STEEL_LOW", 22: "BLACK", 25: "BLACK", 26: "F_BELT_BASE", 27: "F_BELT_HI", 28: "BLACK"},
        # y=42: Polished toe caps at baseline y=42!
        42: {19: "BLACK", 20: "STEEL_HI", 21: "STEEL_HI", 22: "BLACK", 25: "BLACK", 26: "STEEL_LOW", 27: "STEEL_LOW", 28: "STEEL_HI", 29: "BLACK"},
    }

    for y, row_pixels in FEMALE_MAP.items():
        for x, color_key in row_pixels.items():
            sprite.putpixel((x, y), SHARED_PALETTE[color_key])

    composite = Image.new("RGBA", (48, 64), (0, 0, 0, 0))
    composite.alpha_composite(shadow, (0, 0))
    composite.alpha_composite(sprite, (0, 0))

    return sprite, shadow, composite
