"""
Builds an authentic, professionally crafted RPG character prototype based on
Eris Esra's Character Template 4.2 (16x32) foundation, matching the artistic
caliber of 'The Female Adventurer - Free'.

Produces:
1. The raw Eris Esra 16x32 template frame.
2. The hand-crafted adventurer character designed on the template (pure sprite + shadow composite).
3. The reference Female Adventurer frame (aligned to exact foot baseline y=47).
4. Comprehensive multi-scale comparison sheets (1x, 4x, 8x with grid, silhouettes, values).
"""

import os
import numpy as np
from PIL import Image, ImageDraw

# Master reference-calibrated palette
C = {
    # Outlines & Crevices
    "VOID": (0, 0, 0, 0),
    "OUTLINE": (26, 18, 24, 255),       # #1a1218 Soft tinted dark outline (not pure black)
    "CREVICE": (18, 12, 16, 255),       # #120c10 Deepest crevice occlusion
    
    # Hair Ramp (Rich Auburn / Burgundy)
    "H_CREST": (212, 128, 148, 255),    # #d48094 Specular crest highlight
    "H_HI": (166, 75, 99, 255),         # #a64b63 High midtone
    "H_MID": (120, 48, 80, 255),        # #783050 Hair body base
    "H_SHADOW": (82, 28, 64, 255),      # #521c40 Shadow / fold
    "H_DEEP": (49, 13, 53, 255),        # #310d35 Inner crevice
    
    # Skin & Face Ramp (Fair Warm Peach)
    "S_LIT": (245, 235, 238, 255),      # #f5ebee Forehead / brow glint
    "S_BASE": (230, 185, 175, 255),     # #e6b9af Soft peach skin body
    "S_BLUSH": (214, 150, 158, 255),    # #d6969e Cheek blush / nose bridge
    "S_SHADOW": (179, 115, 128, 255),   # #b37380 Chin / jawline / neck shadow
    "S_CREVICE": (115, 60, 75, 255),    # #733c4b Deep neck shadow
    
    # Eyes
    "EYE_LASH": (28, 24, 89, 255),      # #1c1859 Deep navy top lash
    "EYE_IRIS": (80, 120, 180, 255),    # #5078b4 Vivid blue iris
    "EYE_SPEC": (255, 255, 255, 255),   # #ffffff Specular catchlight
    
    # Garment - Forest Green Tunic
    "T_HI": (72, 160, 95, 255),         # #48a05f Tunic fold highlight
    "T_MID": (42, 115, 75, 255),        # #2a734b Tunic cloth body
    "T_SHADOW": (26, 75, 55, 255),      # #1a4b37 Fabric fold shadow
    "T_DEEP": (16, 45, 35, 255),        # #102d23 Hem crevice
    
    # Armor - Steel Pauldrons & Boot Plates
    "M_HI": (218, 222, 230, 255),       # #dadee6 Polished metal highlight
    "M_MID": (148, 156, 168, 255),      # #949ca8 Burnished steel plate
    "M_SHADOW": (95, 102, 112, 255),    # #5f6670 Plate bevel shadow
    "M_DEEP": (45, 48, 55, 255),        # #2d3037 Armor rim crevice
    
    # Belt & Leather Accents
    "L_BUCKLE": (240, 200, 100, 255),   # #f0c864 Gilded buckle glint
    "L_MID": (55, 38, 30, 255),         # #37261e Warm leather belt
    "L_SHADOW": (35, 22, 18, 255),      # #231612 Leather fold shadow
    
    # Pants - Dark Charcoal Breeches
    "P_HI": (58, 58, 70, 255),          # #3a3a46 Pants fold highlight
    "P_MID": (38, 38, 48, 255),         # #262630 Pants cloth body
    "P_SHADOW": (24, 24, 32, 255),      # #181820 Pants inseam shadow
    
    # Boots - Steel Cuffed Boots
    "B_CUFF": (50, 42, 45, 255),        # #322a2d Leather boot cuff
    "B_MID": (130, 138, 148, 255),      # #828a94 Steel greave plate
    "B_HI": (205, 212, 222, 255),       # #cdd4de Toe cap highlight
    "B_SOLE": (22, 18, 20, 255),        # #161214 Boot sole contact
    
    # Footprint ground contact shadow
    "G_SHADOW": (20, 16, 28, 80),       # #14101c Ambient floor shadow
}

def create_designed_character():
    """
    Renders the designed RPG Adventurer directly onto the 48x48 canvas,
    aligned to Eris Esra 16x32 template coordinates (x: 16..31, y: 22..47).
    Returns (pure_sprite, shadow_decal, composite).
    """
    sprite = Image.new("RGBA", (48, 48), (0, 0, 0, 0))
    shadow = Image.new("RGBA", (48, 48), (0, 0, 0, 0))
    
    # Ground Contact Shadow Decal
    d = ImageDraw.Draw(shadow)
    d.ellipse([16, 45, 31, 48], fill=C["G_SHADOW"])
    
    # Semantic token map
    # Coordinates x from 14 to 33, y from 21 to 47
    PIXEL_MAP = {
        # y=21: Back hair crest & silhouette top
        21: {
            21: "OUTLINE", 22: "H_MID", 23: "H_CREST", 24: "H_CREST", 25: "H_HI", 26: "OUTLINE",
        },
        # y=22: Hair crown volume & parting
        22: {
            19: "OUTLINE", 20: "H_SHADOW", 21: "H_MID", 22: "H_HI", 23: "H_CREST", 24: "H_CREST", 25: "H_HI", 26: "H_MID", 27: "H_SHADOW", 28: "OUTLINE",
        },
        # y=23: Upper cranium with lock separation
        23: {
            18: "OUTLINE", 19: "H_MID", 20: "H_HI", 21: "H_CREST", 22: "H_HI", 23: "H_SHADOW", 24: "H_HI", 25: "H_CREST", 26: "H_HI", 27: "H_MID", 28: "H_SHADOW", 29: "OUTLINE",
        },
        # y=24: Hair bangs layer beginning, wrapping around temple
        24: {
            17: "OUTLINE", 18: "H_SHADOW", 19: "H_MID", 20: "H_HI", 21: "H_MID", 22: "H_DEEP", 23: "H_HI", 24: "H_CREST", 25: "H_HI", 26: "H_MID", 27: "H_SHADOW", 28: "H_DEEP", 29: "OUTLINE",
        },
        # y=25: Bangs crest and forehead transition
        25: {
            16: "OUTLINE", 17: "H_SHADOW", 18: "H_MID", 19: "H_DEEP", 20: "H_HI", 21: "H_MID", 22: "H_DEEP", 23: "H_MID", 24: "H_HI", 25: "H_MID", 26: "H_SHADOW", 27: "H_MID", 28: "H_DEEP", 29: "H_SHADOW", 30: "OUTLINE",
        },
        # y=26: Flowing bangs fringe with forehead exposure
        26: {
            16: "OUTLINE", 17: "H_MID", 18: "H_SHADOW", 19: "H_DEEP", 20: "S_LIT", 21: "H_MID", 22: "H_SHADOW", 23: "S_LIT", 24: "H_MID", 25: "H_SHADOW", 26: "S_LIT", 27: "H_SHADOW", 28: "H_MID", 29: "H_SHADOW", 30: "OUTLINE",
        },
        # y=27: Forehead, brow line, and side locks framing head
        27: {
            16: "OUTLINE", 17: "H_MID", 18: "H_SHADOW", 19: "S_SHADOW", 20: "S_LIT", 21: "S_LIT", 22: "S_BASE", 23: "S_BASE", 24: "S_LIT", 25: "S_LIT", 26: "S_BASE", 27: "S_SHADOW", 28: "H_SHADOW", 29: "H_MID", 30: "OUTLINE",
        },
        # y=28: Upper eye socket and eyebrow shadow
        28: {
            16: "OUTLINE", 17: "H_SHADOW", 18: "H_DEEP", 19: "S_SHADOW", 20: "EYE_LASH", 21: "EYE_LASH", 22: "S_BASE", 23: "S_BASE", 24: "S_LIT", 25: "EYE_LASH", 26: "EYE_LASH", 27: "S_SHADOW", 28: "H_DEEP", 29: "H_SHADOW", 30: "OUTLINE",
        },
        # y=29: Expressive Eyes with specular catchlights and blue irises!
        29: {
            16: "OUTLINE", 17: "H_MID", 18: "H_DEEP", 19: "S_BASE", 20: "EYE_SPEC", 21: "EYE_IRIS", 22: "S_BASE", 23: "S_BLUSH", 24: "S_BASE", 25: "EYE_SPEC", 26: "EYE_IRIS", 27: "S_BASE", 28: "H_DEEP", 29: "H_MID", 30: "OUTLINE",
        },
        # y=30: Lower eyes, nose bridge, cheek blush
        30: {
            17: "OUTLINE", 18: "H_SHADOW", 19: "H_DEEP", 20: "S_BLUSH", 21: "EYE_IRIS", 22: "S_BASE", 23: "S_BLUSH", 24: "S_BASE", 25: "S_BLUSH", 26: "EYE_IRIS", 27: "S_BLUSH", 28: "H_DEEP", 29: "H_SHADOW", 30: "OUTLINE",
        },
        # y=31: Cheeks, soft nose tip, side lock tips tapering
        31: {
            17: "OUTLINE", 18: "H_MID", 19: "H_SHADOW", 20: "S_BLUSH", 21: "S_BASE", 22: "S_BASE", 23: "S_SHADOW", 24: "S_BASE", 25: "S_BASE", 26: "S_BLUSH", 27: "S_SHADOW", 28: "H_SHADOW", 29: "H_MID", 30: "OUTLINE",
        },
        # y=32: Jawline tapering and mouth / lip shadow
        32: {
            18: "OUTLINE", 19: "H_DEEP", 20: "H_SHADOW", 21: "S_SHADOW", 22: "S_BASE", 23: "S_BLUSH", 24: "S_BASE", 25: "S_SHADOW", 26: "S_SHADOW", 27: "H_SHADOW", 28: "H_DEEP", 29: "OUTLINE",
        },
        # y=33: Sculpted Chin & neck hollow
        33: {
            19: "OUTLINE", 20: "H_DEEP", 21: "OUTLINE", 22: "S_SHADOW", 23: "S_BASE", 24: "S_BASE", 25: "S_SHADOW", 26: "OUTLINE", 27: "H_DEEP", 28: "OUTLINE",
        },
        # y=34: Neck, throat hollow, and rear hair fall
        34: {
            19: "OUTLINE", 20: "H_DEEP", 21: "OUTLINE", 22: "S_CREVICE", 23: "S_BASE", 24: "S_SHADOW", 25: "S_CREVICE", 26: "OUTLINE", 27: "H_DEEP", 28: "OUTLINE",
        },
        # y=35: Shoulders, Curved Steel Pauldrons, and Scooped Tunic Collar
        35: {
            18: "OUTLINE", 19: "M_HI", 20: "M_MID", 21: "OUTLINE", 22: "S_BASE", 23: "S_BASE", 24: "S_BASE", 25: "OUTLINE", 26: "M_MID", 27: "M_HI", 28: "OUTLINE",
        },
        # y=36: Pauldrons, chest curve, and green tunic fabric
        36: {
            17: "OUTLINE", 18: "M_HI", 19: "M_MID", 20: "M_SHADOW", 21: "T_MID", 22: "T_HI", 23: "T_MID", 24: "T_MID", 25: "T_SHADOW", 26: "M_SHADOW", 27: "M_MID", 28: "M_HI", 29: "OUTLINE",
        },
        # y=37: Pauldron lower rim, green tunic body with fabric fold
        37: {
            17: "OUTLINE", 18: "M_SHADOW", 19: "M_DEEP", 20: "OUTLINE", 21: "T_HI", 22: "T_HI", 23: "T_MID", 24: "T_MID", 25: "T_SHADOW", 26: "OUTLINE", 27: "M_DEEP", 28: "M_SHADOW", 29: "OUTLINE",
        },
        # y=38: Arms / Sleeves, Torso fabric drape, and belt cinch transition
        38: {
            17: "OUTLINE", 18: "T_MID", 19: "T_SHADOW", 20: "OUTLINE", 21: "T_MID", 22: "T_HI", 23: "T_MID", 24: "T_SHADOW", 25: "T_SHADOW", 26: "OUTLINE", 27: "T_SHADOW", 28: "T_MID", 29: "OUTLINE",
        },
        # y=39: Lower sleeves and fabric bunching over belt
        39: {
            16: "OUTLINE", 17: "T_MID", 18: "T_SHADOW", 19: "OUTLINE", 20: "T_SHADOW", 21: "T_MID", 22: "T_HI", 23: "T_MID", 24: "T_SHADOW", 25: "T_DEEP", 26: "OUTLINE", 27: "T_SHADOW", 28: "T_MID", 29: "OUTLINE",
        },
        # y=40: Wrist bracers and wide leather belt with buckle
        40: {
            16: "OUTLINE", 17: "M_MID", 18: "M_SHADOW", 19: "OUTLINE", 20: "L_MID", 21: "L_MID", 22: "L_BUCKLE", 23: "L_BUCKLE", 24: "L_MID", 25: "L_SHADOW", 26: "OUTLINE", 27: "M_SHADOW", 28: "M_MID", 29: "OUTLINE",
        },
        # y=41: Bare Hands poised on hips, belt lower hem, crotch fold
        41: {
            15: "OUTLINE", 16: "S_BASE", 17: "S_BLUSH", 18: "S_SHADOW", 19: "OUTLINE", 20: "L_SHADOW", 21: "P_MID", 22: "P_HI", 23: "P_MID", 24: "P_SHADOW", 25: "L_SHADOW", 26: "OUTLINE", 27: "S_SHADOW", 28: "S_BLUSH", 29: "S_BASE", 30: "OUTLINE",
        },
        # y=42: Hands resting against dark trousers, inseam separation begins
        42: {
            16: "OUTLINE", 17: "S_SHADOW", 18: "OUTLINE", 19: "OUTLINE", 20: "P_SHADOW", 21: "P_HI", 22: "P_MID", 23: "CREVICE", 24: "CREVICE", 25: "P_MID", 26: "P_SHADOW", 27: "OUTLINE", 28: "OUTLINE", 29: "S_SHADOW", 30: "OUTLINE",
        },
        # y=43: Distinct Two Thighs with negative space inseam gap!
        43: {
            19: "OUTLINE", 20: "P_SHADOW", 21: "P_HI", 22: "P_MID", 23: "OUTLINE", 24: "OUTLINE", 25: "P_MID", 26: "P_SHADOW", 27: "OUTLINE",
        },
        # y=44: Upper knee and leather boot cuffs
        44: {
            19: "OUTLINE", 20: "B_CUFF", 21: "B_CUFF", 22: "B_CUFF", 23: "OUTLINE", 24: "OUTLINE", 25: "B_CUFF", 26: "B_CUFF", 27: "B_CUFF", 28: "OUTLINE",
        },
        # y=45: Steel Greaves / Shin plate with specular highlight
        45: {
            19: "OUTLINE", 20: "M_HI", 21: "M_MID", 22: "M_SHADOW", 23: "OUTLINE", 24: "OUTLINE", 25: "M_MID", 26: "M_MID", 27: "M_SHADOW", 28: "OUTLINE",
        },
        # y=46: Lower Shin and Ankle notch articulation
        46: {
            19: "OUTLINE", 20: "M_MID", 21: "M_MID", 22: "M_SHADOW", 23: "OUTLINE", 24: "OUTLINE", 25: "M_MID", 26: "M_SHADOW", 27: "M_SHADOW", 28: "OUTLINE",
        },
        # y=47: Polished Steel Toe Caps and Sole Contact Baseline
        47: {
            18: "OUTLINE", 19: "B_HI", 20: "B_MID", 21: "B_SOLE", 22: "OUTLINE", 24: "OUTLINE", 25: "B_MID", 26: "B_HI", 27: "B_SOLE", 28: "OUTLINE",
        },
    }

    for y, row_pixels in PIXEL_MAP.items():
        for x, color_key in row_pixels.items():
            if color_key in C:
                sprite.putpixel((x, y), C[color_key])

    composite = Image.new("RGBA", (48, 48), (0, 0, 0, 0))
    composite.alpha_composite(shadow, (0, 0))
    composite.alpha_composite(sprite, (0, 0))

    return sprite, shadow, composite


def build_comparison_suite():
    # 1. Template Frame (crop 48x48)
    eris_sheet = Image.open(r"E:\course\03_Programming_Data\game_dev\assets\_test\Eris Esra's Character Template 4.2\16x32\16x32 Rotate-Sheet.png")
    template_img = eris_sheet.crop((0, 0, 48, 48))

    # 2. Designed Prototype Character
    designed_sprite, designed_shadow, designed_composite = create_designed_character()

    # 3. Female Adventurer Reference (Down)
    adv_sheet = Image.open(r"E:\course\03_Programming_Data\game_dev\assets\_test\The Female Adventurer - Free\Idle\Idle_Down.png")
    adv_crop = adv_sheet.crop((0, 0, 48, 64))
    
    # Align Female Adventurer on a 48x48 canvas matching the exact ground baseline (y=47)
    adv_bbox = adv_crop.getbbox() # (19, 20, 31, 43) -> bottom is at y=43, meaning height is 23
    adv_sprite = adv_crop.crop(adv_bbox)
    
    adv_aligned = Image.new("RGBA", (48, 48), (0, 0, 0, 0))
    target_y = 47 - adv_sprite.size[1] + 1  # 47 - 23 + 1 = 25 -> bounds y in [25, 47]!
    target_x = 24 - adv_sprite.size[0] // 2
    adv_aligned.paste(adv_sprite, (target_x, target_y), adv_sprite)

    # Reference Shadow
    ref_shadow = Image.new("RGBA", (48, 48), (0, 0, 0, 0))
    d_rs = ImageDraw.Draw(ref_shadow)
    d_rs.ellipse([18, 45, 29, 48], fill=C["G_SHADOW"])
    
    adv_composite = Image.new("RGBA", (48, 48), (0, 0, 0, 0))
    adv_composite.alpha_composite(ref_shadow, (0, 0))
    adv_composite.alpha_composite(adv_aligned, (0, 0))

    # Export standalone PNGs
    out_dir = r"E:\course\03_Programming_Data\AI\Projects\libresprite\game_assets\evaluations\task_008_reference_reconstruction"
    os.makedirs(out_dir, exist_ok=True)

    template_img.save(os.path.join(out_dir, "prototype_stage1_template_raw.png"))
    designed_sprite.save(os.path.join(out_dir, "prototype_stage2_designed_character.png"))
    designed_composite.save(os.path.join(out_dir, "prototype_stage2_designed_composite.png"))
    adv_composite.save(os.path.join(out_dir, "prototype_stage3_reference_aligned.png"))

    cell_w = 48
    cell_h = 48
    scale_8x = 8
    pad = 16
    header_h = 40

    total_w = 3 * (cell_w * scale_8x) + 4 * pad
    total_h = header_h + (cell_h * scale_8x) + pad + (cell_h * 4) + pad + cell_h + pad + (cell_h * 4) + pad + (cell_h * 4) + 60

    master = Image.new("RGBA", (total_w, total_h), (24, 25, 30, 255))
    d_m = ImageDraw.Draw(master)

    # Helper: Pure Silhouette (uses sprite without ground shadow!)
    def to_silhouette(im: Image.Image) -> Image.Image:
        sil = Image.new("RGBA", im.size, (255, 255, 255, 0))
        arr = np.array(im)
        alpha = arr[:, :, 3] > 40
        sil_arr = np.array(sil)
        sil_arr[alpha] = [20, 20, 24, 255]
        return Image.fromarray(sil_arr, "RGBA")

    # Helper: Grayscale (uses sprite without ground shadow!)
    def to_grayscale(im: Image.Image) -> Image.Image:
        gray = Image.new("RGBA", im.size, (0, 0, 0, 0))
        arr = np.array(im)
        alpha = arr[:, :, 3]
        lum = (0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2]).astype(np.uint8)
        gray_arr = np.zeros_like(arr)
        gray_arr[:, :, 0] = lum
        gray_arr[:, :, 1] = lum
        gray_arr[:, :, 2] = lum
        gray_arr[:, :, 3] = alpha
        return Image.fromarray(gray_arr, "RGBA")

    # Helper: Grid overlay
    def add_pixel_grid(im_scaled: Image.Image, grid_step: int = 8) -> Image.Image:
        res = im_scaled.copy()
        d_g = ImageDraw.Draw(res)
        w, h = res.size
        for gx in range(0, w, grid_step):
            d_g.line([(gx, 0), (gx, h)], fill=(255, 255, 255, 25))
        for gy in range(0, h, grid_step):
            d_g.line([(0, gy), (w, gy)], fill=(255, 255, 255, 25))
        return res

    sprites_composite = [
        ("1. Eris Esra 16x32 Template", template_img, template_img),
        ("2. Designed Adventurer Prototype", designed_composite, designed_sprite),
        ("3. Female Adventurer Reference", adv_composite, adv_aligned),
    ]

    # Section 1: 8x Zoom with Pixel Grid
    y_off = 20
    d_m.text((pad, y_off), "TASK 008 — THREE-WAY ARTISTIC COMPARISON & HYBRID RECONSTRUCTION", fill=(240, 240, 245, 255))
    y_off += 30

    col_w = cell_w * scale_8x

    for idx, (title, comp_im, pure_im) in enumerate(sprites_composite):
        cx = pad + idx * (col_w + pad)
        d_m.text((cx + 10, y_off), title, fill=(220, 220, 225, 255))
        s_8x = comp_im.resize((col_w, cell_h * scale_8x), Image.NEAREST)
        s_grid = add_pixel_grid(s_8x, scale_8x)
        d_m.rectangle([cx - 2, y_off + 20 - 2, cx + col_w + 1, y_off + 20 + cell_h * scale_8x + 1], fill=(15, 16, 20, 255), outline=(50, 55, 65, 255))
        master.alpha_composite(s_grid, (cx, y_off + 20))

    y_off += 20 + cell_h * scale_8x + pad + 10

    # Section 2: 4x Scale & 1x Scale
    d_m.text((pad, y_off), "NEAREST NEIGHBOR SCALES: 4X ENLARGED (Left) & 1X IN-GAME NATIVE (Right)", fill=(180, 190, 210, 255))
    y_off += 25

    for idx, (title, comp_im, pure_im) in enumerate(sprites_composite):
        cx = pad + idx * (col_w + pad)
        s_4x = comp_im.resize((cell_w * 4, cell_h * 4), Image.NEAREST)
        d_m.rectangle([cx - 2, y_off - 2, cx + cell_w * 4 + 1, y_off + cell_h * 4 + 1], fill=(15, 16, 20, 255), outline=(50, 55, 65, 255))
        master.alpha_composite(s_4x, (cx, y_off))
        
        d_m.rectangle([cx + cell_w * 4 + 16 - 2, y_off - 2, cx + cell_w * 4 + 16 + cell_w + 1, y_off + cell_h + 1], fill=(15, 16, 20, 255), outline=(50, 55, 65, 255))
        master.alpha_composite(comp_im, (cx + cell_w * 4 + 16, y_off))

    y_off += cell_h * 4 + pad + 15

    # Section 3: Silhouette Comparison (4x) — Evaluated on PURE sprite (no ground shadow decal)
    d_m.text((pad, y_off), "SILHOUETTE READABILITY PASS (4x Scale — Pure Anatomical Body Contours & Negative Space)", fill=(180, 190, 210, 255))
    y_off += 25

    for idx, (title, comp_im, pure_im) in enumerate(sprites_composite):
        cx = pad + idx * (col_w + pad)
        sil = to_silhouette(pure_im)
        sil_4x = sil.resize((cell_w * 4, cell_h * 4), Image.NEAREST)
        d_m.rectangle([cx - 2, y_off - 2, cx + cell_w * 4 + 1, y_off + cell_h * 4 + 1], fill=(230, 230, 235, 255), outline=(50, 55, 65, 255))
        master.alpha_composite(sil_4x, (cx, y_off))

    y_off += cell_h * 4 + pad + 15

    # Section 4: Value / Luminance Contrast Pass (4x) — Evaluated on pure sprite
    d_m.text((pad, y_off), "VALUE / LUMINANCE CONTRAST PASS (4x Scale — Evaluating Light Hierarchy & Volume)", fill=(180, 190, 210, 255))
    y_off += 25

    for idx, (title, comp_im, pure_im) in enumerate(sprites_composite):
        cx = pad + idx * (col_w + pad)
        gray = to_grayscale(pure_im)
        gray_4x = gray.resize((cell_w * 4, cell_h * 4), Image.NEAREST)
        d_m.rectangle([cx - 2, y_off - 2, cx + cell_w * 4 + 1, y_off + cell_h * 4 + 1], fill=(15, 16, 20, 255), outline=(50, 55, 65, 255))
        master.alpha_composite(gray_4x, (cx, y_off))

    final_sheet = master.crop((0, 0, total_w, y_off + cell_h * 4 + 25))
    comp_path = os.path.join(out_dir, "three_way_prototype_artistic_evaluation.png")
    final_sheet.save(comp_path)
    print(f"Saved master evaluation sheet: {comp_path} (size: {final_sheet.size})")

    # Also save a 2x scaled version of the entire evaluation sheet for easy previewing
    comp_path_2x = os.path.join(out_dir, "three_way_prototype_artistic_evaluation_2x.png")
    final_sheet_2x = final_sheet.resize((final_sheet.size[0] * 2, final_sheet.size[1] * 2), Image.NEAREST)
    final_sheet_2x.save(comp_path_2x)
    print(f"Saved 2x master evaluation sheet: {comp_path_2x}")

if __name__ == "__main__":
    build_comparison_suite()
