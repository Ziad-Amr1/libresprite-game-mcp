"""
New Original Adventurers Engine:
Designs two completely original RPG adventurer characters following the
shared art direction and construction rules of the Male & Female Adventurer family.

Character A (Female):
- Blonde layered hair with delicate headband/circlet (amber/honey/cream ramp).
- Sky-blue eyes (#3898ec) with specular catchlights.
- White doublet/tunic with multi-tone cool fabric shading, gold trim, and leather corset belt.

Character B (Male):
- Wind-swept messy black hair with slate/charcoal specular highlights.
- Ruby red eyes (#d62828) with white catchlights.
- Asymmetrical duelist doublet (charcoal/umber leather) with bronze clasps,
  steel left pauldron, and reinforced combat boots.

Shared System Rules:
- 48x64 canvas frame.
- 12px active body width (x: 19..30, outline 18..31).
- Ground baseline at y=42 (sole contact at y=42).
- Shared skin ramp (#f2e9f2, #e5959f, #c16a7d, #43153b).
- 135-degree top-left key lighting.
- 2px negative-space leg inseam separation.
"""

from typing import Dict, Tuple
from PIL import Image, ImageDraw
import numpy as np

# Universal shared colors
C_UNIVERSAL: Dict[str, Tuple[int, int, int, int]] = {
    "VOID": (0, 0, 0, 0),
    "BLACK": (0, 0, 0, 255),            # #000000 Outer silhouette outline
    "DEEP_OCC": (20, 10, 22, 255),       # #140a16 Inner crevice occlusion
    
    # Shared Skin Ramp
    "SKIN_SPEC": (242, 233, 242, 255),  # #f2e9f2 Brow glint / eye white
    "SKIN_BASE": (229, 149, 159, 255),  # #e5959f Soft warm peach
    "SKIN_BLUSH": (193, 106, 125, 255), # #c16a7d Cheek blush & hand shadow
    "SKIN_SHADOW": (140, 75, 99, 255),  # #8c4b63 Jawline shadow
    "SKIN_DEEP": (67, 21, 59, 255),     # #43153b Deep neck hollow
    
    # Shared Steel/Metal Ramp
    "STEEL_HI": (174, 174, 174, 255),   # #aeaeae Specular metal
    "STEEL_MID": (143, 143, 143, 255),  # #8f8f8f Armor plate
    "STEEL_LOW": (115, 115, 115, 255),  # #737373 Burnished plate
    "STEEL_DARK": (89, 89, 89, 255),    # #595959 Shadowed plate
    "STEEL_DEEP": (64, 64, 64, 255),    # #404040 Dark rim
    
    # Decoupled Ground Shadow Decal
    "FLOOR_SHADOW": (20, 15, 30, 90),
}

# Character A: Blonde Female Adventurer Palette
C_FEMALE_BLONDE: Dict[str, Tuple[int, int, int, int]] = {
    **C_UNIVERSAL,
    # Blonde Hair Ramp (Cream -> Amber Gold -> Honey Shadow -> Deep Ochre)
    "H_CREST": (255, 246, 204, 255),   # #fff6cc Pale cream highlight
    "H_HI": (244, 212, 124, 255),       # #f4d47c Warm radiant gold
    "H_MID": (216, 168, 70, 255),       # #d8a846 Golden amber base
    "H_SHADOW": (164, 115, 42, 255),    # #a4732a Honey / ochre shadow
    "H_DEEP": (92, 60, 22, 255),        # #5c3c16 Deep hair crevice
    
    # Circlet / Hairband (Silver & Sapphire)
    "CIRCLET_STEEL": (210, 220, 235, 255), # #d2dceb Silver circlet
    "CIRCLET_GEM": (56, 152, 236, 255),    # #3898ec Sapphire stone
    
    # Eyes: Sky-Blue
    "EYE_LASH": (22, 31, 72, 255),      # #161f48 Deep navy lash
    "EYE_IRIS": (56, 152, 236, 255),    # #3898ec Vivid sky-blue iris
    "EYE_SPEC": (255, 255, 255, 255),   # #ffffff Crisp catchlight
    
    # White Garments (Subtle cool fabric shading)
    "W_CREST": (255, 255, 255, 255),    # #ffffff Specular fold highlight
    "W_HI": (237, 241, 245, 255),       # #edf1f5 Lit white cloth surface
    "W_MID": (205, 215, 227, 255),      # #cdd7e3 Soft cool-blue midtone
    "W_SHADOW": (156, 176, 198, 255),   # #9cb0c6 Cool shadow fold
    "W_DEEP": (103, 125, 152, 255),     # #677d98 Crease / hem occlusion
    "W_EDGE": (61, 77, 98, 255),        # #3d4d62 Tinted edge contour
    
    # Gold Embroidery & Buckles
    "GOLD_HI": (240, 192, 80, 255),     # #f0c050 Bright gilded trim
    "GOLD_MID": (175, 125, 35, 255),    # #af7d23 Rich gold thread
    
    # Leather Belt / Cincher
    "LEATHER_MID": (95, 50, 30, 255),   # #5f321e Warm leather
    "LEATHER_DARK": (55, 25, 15, 255),  # #37190f Dark leather crease
}

# Character B: Black-Haired Male Adventurer Palette
C_MALE_BLACK: Dict[str, Tuple[int, int, int, int]] = {
    **C_UNIVERSAL,
    # Black Hair Ramp (Slate Specular -> Charcoal -> Deep Onyx)
    "H_SPEC": (140, 156, 184, 255),    # #8c9cb8 Slate specular glint
    "H_HI": (83, 94, 117, 255),        # #535e75 Charcoal midtone
    "H_MID": (47, 53, 69, 255),        # #2f3545 Deep slate base
    "H_SHADOW": (26, 29, 38, 255),     # #1a1d26 Inner shadow
    "H_DEEP": (13, 14, 20, 255),       # #0d0e14 Deepest crevice
    
    # Eyes: Ruby Red
    "EYE_LASH": (20, 10, 12, 255),     # #140a0c Dark brow / lash
    "EYE_IRIS": (214, 40, 40, 255),    # #d62828 Vivid ruby iris
    "EYE_SHADOW": (139, 16, 16, 255),  # #8b1010 Deep garnet shadow
    "EYE_SPEC": (255, 255, 255, 255),  # #ffffff Specular catchlight
    
    # Duelist Garments (Charcoal Umber Leather & Steel)
    "D_HI": (92, 80, 72, 255),         # #5c5048 Worn leather highlight
    "D_MID": (58, 48, 42, 255),        # #3a302a Charcoal umber leather
    "D_SHADOW": (36, 28, 24, 255),     # #241c18 Leather fold shadow
    "D_DEEP": (20, 15, 13, 255),       # #140f0d Deep seam crevice
    
    # Bronze Clasps & Buckles
    "BRONZE_HI": (212, 132, 70, 255),  # #d48446 Burnished bronze
    "BRONZE_MID": (145, 80, 35, 255),  # #915023 Dark bronze body
    
    # Pants & Boots
    "P_MID": (35, 38, 45, 255),        # #23262d Dark steel breeches
    "P_SHADOW": (20, 22, 26, 255),     # #14161a Pants crevice
    "BOOT_LEATHER": (45, 35, 30, 255), # #2d231e Heavy combat leather
}


def build_new_blonde_female() -> Tuple[Image.Image, Image.Image, Image.Image]:
    """
    Renders the new Blonde Female Adventurer (Paladin/Light Wanderer):
    - Golden blonde hair with silver/sapphire circlet at y=22
    - Sky-blue eyes at y=30 with white catchlight
    - White tunic with cool fabric shading, gold trim, and leather cinch
    - Ground baseline at y=42
    """
    sprite = Image.new("RGBA", (48, 64), (0, 0, 0, 0))
    shadow = Image.new("RGBA", (48, 64), (0, 0, 0, 0))
    
    # Ground shadow decal at y=42
    d_sh = ImageDraw.Draw(shadow)
    d_sh.ellipse([18, 41, 31, 45], fill=C_FEMALE_BLONDE["FLOOR_SHADOW"])
    
    # Pixel Matrix (x: 18..31, y: 19..42)
    F_MAP = {
        # y=19: Crown ponytail puff & top volume
        19: {24: "BLACK", 25: "BLACK", 26: "BLACK"},
        # y=20: Hair crown crest
        20: {23: "BLACK", 24: "H_CREST", 25: "H_HI", 26: "H_MID", 27: "BLACK"},
        # y=21: Crown volume with hair parting
        21: {21: "BLACK", 22: "H_MID", 23: "H_HI", 24: "H_CREST", 25: "H_HI", 26: "H_MID", 27: "H_SHADOW", 28: "BLACK"},
        # y=22: Silver Circlet with Sapphire Gem at center!
        22: {20: "BLACK", 21: "CIRCLET_STEEL", 22: "CIRCLET_STEEL", 23: "CIRCLET_STEEL", 24: "CIRCLET_GEM", 25: "CIRCLET_STEEL", 26: "CIRCLET_STEEL", 27: "CIRCLET_STEEL", 28: "BLACK"},
        # y=23: Sweeping blonde bangs beneath circlet
        23: {20: "BLACK", 21: "H_DEEP", 22: "H_HI", 23: "H_CREST", 24: "H_HI", 25: "H_MID", 26: "H_HI", 27: "H_DEEP", 28: "BLACK"},
        # y=24: Bangs locks feathering with forehead exposure
        24: {19: "BLACK", 20: "H_SHADOW", 21: "H_MID", 22: "H_DEEP", 23: "H_HI", 24: "H_MID", 25: "H_SHADOW", 26: "H_MID", 27: "H_HI", 28: "H_SHADOW", 29: "BLACK"},
        # y=25: Lock crease shading and temple volume
        25: {19: "BLACK", 20: "H_MID", 21: "H_DEEP", 22: "H_SHADOW", 23: "H_MID", 24: "H_DEEP", 25: "H_SHADOW", 26: "H_MID", 27: "H_DEEP", 28: "H_MID", 29: "BLACK"},
        # y=26: Forehead skin exposure beneath bangs fringe
        26: {19: "BLACK", 20: "H_SHADOW", 21: "H_MID", 22: "H_SHADOW", 23: "SKIN_SPEC", 24: "SKIN_SPEC", 25: "H_SHADOW", 26: "H_HI", 27: "H_SHADOW", 28: "H_MID", 29: "BLACK"},
        # y=27: Side locks framing face
        27: {19: "BLACK", 20: "H_SHADOW", 21: "H_MID", 22: "H_SHADOW", 23: "SKIN_SPEC", 24: "SKIN_BASE", 25: "SKIN_BASE", 26: "SKIN_SPEC", 27: "H_SHADOW", 28: "H_MID", 29: "BLACK"},
        # y=28: Brow line and cheek framing
        28: {19: "BLACK", 20: "H_MID", 21: "H_MID", 22: "H_SHADOW", 23: "H_DEEP", 24: "SKIN_SHADOW", 25: "SKIN_BASE", 26: "H_DEEP", 27: "H_SHADOW", 28: "H_MID", 29: "BLACK"},
        # y=29: Upper navy lash line
        29: {20: "BLACK", 21: "H_DEEP", 22: "H_SHADOW", 23: "EYE_LASH", 24: "SKIN_BLUSH", 25: "SKIN_BLUSH", 26: "EYE_LASH", 27: "H_SHADOW", 28: "H_MID", 29: "BLACK"},
        # y=30: Expressive Sky-Blue Eyes with Specular Catchlights!
        30: {20: "BLACK", 21: "H_MID", 22: "EYE_SPEC", 23: "EYE_IRIS", 24: "SKIN_BASE", 25: "SKIN_BASE", 26: "EYE_IRIS", 27: "EYE_SPEC", 28: "H_SHADOW", 29: "BLACK"},
        # y=31: Cheeks, soft nose bridge, lock tips
        31: {20: "BLACK", 21: "H_SHADOW", 22: "SKIN_BLUSH", 23: "SKIN_BASE", 24: "SKIN_BASE", 25: "SKIN_BASE", 26: "SKIN_BASE", 27: "SKIN_BLUSH", 28: "H_SHADOW", 29: "BLACK"},
        # y=32: Scooped neckline with Gold Trimmed Collar
        32: {21: "BLACK", 22: "GOLD_HI", 23: "SKIN_DEEP", 24: "W_HI", 25: "W_HI", 26: "W_HI", 27: "GOLD_HI", 28: "BLACK"},
        # y=33: White Doublet shoulders with gold trim
        33: {20: "BLACK", 21: "GOLD_MID", 22: "W_HI", 23: "W_MID", 24: "W_CREST", 25: "W_CREST", 26: "W_HI", 27: "W_MID", 28: "GOLD_MID", 29: "BLACK"},
        # y=34: White chest drape with fabric shading and sleeves
        34: {19: "BLACK", 20: "W_HI", 21: "W_MID", 22: "SKIN_BASE", 23: "SKIN_BASE", 24: "W_CREST", 25: "W_HI", 26: "W_MID", 27: "SKIN_BASE", 28: "W_MID", 29: "W_HI", 30: "BLACK"},
        # y=35: Upper torso folds and shadow depth
        35: {19: "BLACK", 20: "W_SHADOW", 21: "W_DEEP", 22: "SKIN_BLUSH", 23: "W_HI", 24: "W_CREST", 25: "W_HI", 26: "W_MID", 27: "W_SHADOW", 28: "SKIN_BLUSH", 29: "W_SHADOW", 30: "BLACK"},
        # y=36: Fabric fold bunching above cincher
        36: {20: "BLACK", 21: "BLACK", 22: "W_MID", 23: "W_HI", 24: "W_CREST", 25: "W_HI", 26: "W_MID", 27: "W_SHADOW", 28: "BLACK", 29: "BLACK"},
        # y=37: Cinched Warm Leather Belt / Corset
        37: {21: "BLACK", 22: "LEATHER_MID", 23: "LEATHER_MID", 24: "GOLD_HI", 25: "GOLD_HI", 26: "LEATHER_MID", 27: "LEATHER_DARK", 28: "BLACK"},
        # y=38: Pelvis and Inseam separation
        38: {21: "BLACK", 22: "W_SHADOW", 23: "W_MID", 24: "BLACK", 25: "BLACK", 26: "W_MID", 27: "W_SHADOW", 28: "BLACK"},
        # y=39: Hands resting on hips & white breeches
        39: {20: "BLACK", 21: "SKIN_BLUSH", 22: "SKIN_BASE", 23: "BLACK", 25: "BLACK", 26: "W_MID", 27: "SKIN_BASE", 28: "BLACK"},
        # y=40: Fitted white breeches with 2px negative space gap
        40: {20: "BLACK", 21: "W_MID", 22: "W_HI", 23: "BLACK", 24: "BLACK", 25: "W_HI", 26: "W_MID", 27: "BLACK"},
        # y=41: Cuffed White & Steel Boots
        41: {19: "BLACK", 20: "W_SHADOW", 21: "STEEL_LOW", 22: "BLACK", 25: "BLACK", 26: "STEEL_LOW", 27: "W_SHADOW", 28: "BLACK"},
        # y=42: Polished Steel Toe Caps at baseline y=42!
        42: {19: "BLACK", 20: "STEEL_HI", 21: "STEEL_MID", 22: "BLACK", 25: "BLACK", 26: "STEEL_LOW", 27: "STEEL_HI", 28: "STEEL_HI", 29: "BLACK"},
    }

    for y, row_pixels in F_MAP.items():
        for x, color_key in row_pixels.items():
            sprite.putpixel((x, y), C_FEMALE_BLONDE[color_key])

    composite = Image.new("RGBA", (48, 64), (0, 0, 0, 0))
    composite.alpha_composite(shadow, (0, 0))
    composite.alpha_composite(sprite, (0, 0))

    return sprite, shadow, composite


def build_new_black_male() -> Tuple[Image.Image, Image.Image, Image.Image]:
    """
    Renders the new Black-Haired Male Adventurer (Rogue/Duelist):
    - Wind-swept messy black hair with slate specular glints at y=18..27
    - Ruby red eyes at y=29 with white catchlight
    - Charcoal umber duelist doublet with bronze clasps and steel left pauldron
    - Ground baseline at y=42
    """
    sprite = Image.new("RGBA", (48, 64), (0, 0, 0, 0))
    shadow = Image.new("RGBA", (48, 64), (0, 0, 0, 0))
    
    # Ground shadow decal at y=42
    d_sh = ImageDraw.Draw(shadow)
    d_sh.ellipse([18, 41, 31, 45], fill=C_MALE_BLACK["FLOOR_SHADOW"])
    
    # Pixel Matrix (x: 18..31, y: 18..42)
    M_MAP = {
        # y=18: Wind-swept top lock (tilted slightly left for asymmetrical sweep)
        18: {22: "BLACK", 23: "BLACK"},
        # y=19: Hair sweep volume
        19: {21: "BLACK", 22: "H_SPEC", 23: "H_HI", 24: "BLACK", 25: "BLACK"},
        # y=20: Asymmetrical messy crown
        20: {20: "BLACK", 21: "H_HI", 22: "H_SPEC", 23: "H_MID", 24: "H_MID", 25: "H_HI", 26: "BLACK"},
        # y=21: Full hair cranium width
        21: {19: "BLACK", 20: "H_SPEC", 21: "H_HI", 22: "H_MID", 23: "H_SHADOW", 24: "H_MID", 25: "H_HI", 26: "H_SPEC", 27: "H_MID", 28: "BLACK"},
        # y=22: Lock definition and side sweep
        22: {19: "BLACK", 20: "H_HI", 21: "H_MID", 22: "H_SHADOW", 23: "H_MID", 24: "H_HI", 25: "H_MID", 26: "H_MID", 27: "H_SHADOW", 28: "BLACK"},
        # y=23: Temple locks draping around head
        23: {19: "BLACK", 20: "H_MID", 21: "H_SHADOW", 22: "H_HI", 23: "H_SPEC", 24: "H_MID", 25: "H_SHADOW", 26: "H_MID", 27: "H_SHADOW", 28: "BLACK"},
        # y=24: Forehead hairline with fringe dipping across brow
        24: {19: "BLACK", 20: "H_SHADOW", 21: "H_MID", 22: "H_SHADOW", 23: "H_HI", 24: "H_MID", 25: "H_SHADOW", 26: "H_MID", 27: "H_SHADOW", 28: "H_MID", 29: "BLACK"},
        # y=25: Fringe shadow and temple definition
        25: {19: "BLACK", 20: "H_MID", 21: "H_SHADOW", 22: "H_DEEP", 23: "H_MID", 24: "H_SHADOW", 25: "H_MID", 26: "H_SHADOW", 27: "H_MID", 28: "H_DEEP", 29: "BLACK"},
        # y=26: Forehead skin exposure and sideburns
        26: {19: "BLACK", 20: "H_SHADOW", 21: "H_MID", 22: "SKIN_SPEC", 23: "SKIN_SPEC", 24: "H_DEEP", 25: "SKIN_SPEC", 26: "H_SHADOW", 27: "H_MID", 28: "H_SHADOW", 29: "BLACK"},
        # y=27: Brow arch and deep socket crease
        27: {19: "BLACK", 20: "H_DEEP", 21: "H_SHADOW", 22: "SKIN_SPEC", 23: "SKIN_BASE", 24: "SKIN_BASE", 25: "SKIN_SPEC", 26: "SKIN_SHADOW", 27: "H_DEEP", 28: "H_SHADOW", 29: "BLACK"},
        # y=28: Eye socket shadow and sharp brow
        28: {20: "BLACK", 21: "H_DEEP", 22: "EYE_LASH", 23: "EYE_LASH", 24: "SKIN_SHADOW", 25: "SKIN_BASE", 26: "EYE_LASH", 27: "EYE_LASH", 28: "H_DEEP", 29: "BLACK"},
        # y=29: Expressive Ruby Red Eyes with Specular Catchlights!
        29: {20: "BLACK", 21: "H_SHADOW", 22: "EYE_SPEC", 23: "EYE_IRIS", 24: "SKIN_BASE", 25: "SKIN_BASE", 26: "EYE_IRIS", 27: "EYE_SPEC", 28: "H_SHADOW", 29: "BLACK"},
        # y=30: Cheeks, angular jawline shadow, sideburn tips
        30: {20: "BLACK", 21: "H_SHADOW", 22: "SKIN_BLUSH", 23: "SKIN_BASE", 24: "SKIN_BASE", 25: "SKIN_BASE", 26: "SKIN_BASE", 27: "SKIN_BLUSH", 28: "H_SHADOW", 29: "BLACK"},
        # y=31: Sculpted chin and high duelist collar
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
        # y=38: Pelvis and Inseam separation
        38: {21: "BLACK", 22: "P_MID", 23: "P_SHADOW", 24: "BLACK", 25: "BLACK", 26: "P_MID", 27: "P_SHADOW", 28: "BLACK"},
        # y=39: Hands resting on hips & steel breeches
        39: {20: "BLACK", 21: "P_MID", 22: "P_SHADOW", 23: "BLACK", 26: "BLACK", 27: "P_MID", 28: "P_SHADOW", 29: "BLACK"},
        # y=40: Trousers to boot cuff transition
        40: {20: "BLACK", 21: "P_MID", 22: "P_SHADOW", 23: "BLACK", 24: "BLACK", 25: "P_SHADOW", 26: "P_MID", 27: "BLACK"},
        # y=41: Reinforced Combat Boots with Steel Shin Plate
        41: {19: "BLACK", 20: "BOOT_LEATHER", 21: "STEEL_LOW", 22: "BLACK", 25: "BLACK", 26: "STEEL_LOW", 27: "BOOT_LEATHER", 28: "BLACK"},
        # y=42: Polished Steel Toe Caps at baseline y=42!
        42: {19: "BLACK", 20: "STEEL_HI", 21: "STEEL_LOW", 22: "BLACK", 25: "BLACK", 26: "STEEL_LOW", 27: "STEEL_HI", 28: "STEEL_HI", 29: "BLACK"},
    }

    for y, row_pixels in M_MAP.items():
        for x, color_key in row_pixels.items():
            sprite.putpixel((x, y), C_MALE_BLACK[color_key])

    composite = Image.new("RGBA", (48, 64), (0, 0, 0, 0))
    composite.alpha_composite(shadow, (0, 0))
    composite.alpha_composite(sprite, (0, 0))

    return sprite, shadow, composite
