"""
Builds the comprehensive 4-way visual comparison sheet for Task 008:
Comparing:
1. Male Adventurer Reference (Original)
2. Male Adventurer Prototype (Reconstructed)
3. Female Adventurer Reference (Original)
4. Female Adventurer Prototype (Reconstructed)

Across:
- 8x Macro Scale with Pixel Grid
- 4x Enlarged Scale
- 1x Native In-Game Scale
- Silhouette Readability Pass
- Grayscale Luminance / Value Pass
"""

import os
from PIL import Image, ImageDraw
import numpy as np

from libresprite_game_mcp.generators.adventurer_family_engine import (
    build_male_adventurer_prototype,
    build_female_adventurer_prototype,
    SHARED_PALETTE,
)

def build_comparison():
    out_dir = r"E:\course\03_Programming_Data\AI\Projects\libresprite\game_assets\evaluations\task_008_reference_reconstruction"
    os.makedirs(out_dir, exist_ok=True)

    # 1. Male Reference
    male_path = r"E:\course\03_Programming_Data\game_dev\assets\_test\The Male adventurer - Free\The Male adventurer - Free\Idle\idle_Down.png"
    im_male_ref_sheet = Image.open(male_path)
    male_ref = im_male_ref_sheet.crop((0, 0, 48, 64))

    # 2. Male Prototype
    male_proto_sprite, male_proto_shadow, male_proto_comp = build_male_adventurer_prototype()

    # 3. Female Reference
    female_path = r"E:\course\03_Programming_Data\game_dev\assets\_test\The Female Adventurer - Free\Idle\Idle_Down.png"
    im_female_ref_sheet = Image.open(female_path)
    female_ref = im_female_ref_sheet.crop((0, 0, 48, 64))

    # 4. Female Prototype
    female_proto_sprite, female_proto_shadow, female_proto_comp = build_female_adventurer_prototype()

    # Save individual standalone assets
    male_ref.save(os.path.join(out_dir, "adventurer_family_male_reference.png"))
    male_proto_comp.save(os.path.join(out_dir, "adventurer_family_male_prototype.png"))
    female_ref.save(os.path.join(out_dir, "adventurer_family_female_reference.png"))
    female_proto_comp.save(os.path.join(out_dir, "adventurer_family_female_prototype.png"))

    cell_w = 48
    cell_h = 64
    scale_8x = 6
    scale_4x = 3
    pad = 16
    header_h = 45

    # 4 columns
    total_w = 4 * (cell_w * scale_8x) + 5 * pad
    total_h = header_h + (cell_h * scale_8x) + pad + (cell_h * scale_4x) + pad + cell_h + pad + (cell_h * scale_4x) + pad + (cell_h * scale_4x) + 70

    master = Image.new("RGBA", (total_w, total_h), (22, 23, 28, 255))
    d = ImageDraw.Draw(master)

    # Helper: Pure Silhouette
    def to_silhouette(im: Image.Image) -> Image.Image:
        sil = Image.new("RGBA", im.size, (255, 255, 255, 0))
        arr = np.array(im)
        alpha = arr[:, :, 3] > 40
        sil_arr = np.array(sil)
        sil_arr[alpha] = [20, 20, 24, 255]
        return Image.fromarray(sil_arr, "RGBA")

    # Helper: Grayscale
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
    def add_pixel_grid(im_scaled: Image.Image, grid_step: int = 6) -> Image.Image:
        res = im_scaled.copy()
        d_g = ImageDraw.Draw(res)
        w, h = res.size
        for gx in range(0, w, grid_step):
            d_g.line([(gx, 0), (gx, h)], fill=(255, 255, 255, 22))
        for gy in range(0, h, grid_step):
            d_g.line([(0, gy), (w, gy)], fill=(255, 255, 255, 22))
        return res

    columns = [
        ("1. Male Reference (Original)", male_ref, male_ref),
        ("2. Male Prototype (Reconstructed)", male_proto_comp, male_proto_sprite),
        ("3. Female Reference (Original)", female_ref, female_ref),
        ("4. Female Prototype (Reconstructed)", female_proto_comp, female_proto_sprite),
    ]

    col_w = cell_w * scale_8x

    # Title
    y_off = 18
    d.text((pad, y_off), "TASK 008 — ADVENTURER ASSET FAMILY SHARED ART DIRECTION & 4-WAY EVALUATION", fill=(245, 245, 250, 255))
    y_off += 32

    # Section 1: 6x Macro Scale with Pixel Grid
    for idx, (title, comp_im, pure_im) in enumerate(columns):
        cx = pad + idx * (col_w + pad)
        d.text((cx + 6, y_off), title, fill=(210, 215, 225, 255))
        s_scaled = comp_im.resize((col_w, cell_h * scale_8x), Image.NEAREST)
        s_grid = add_pixel_grid(s_scaled, scale_8x)
        d.rectangle([cx - 2, y_off + 20 - 2, cx + col_w + 1, y_off + 20 + cell_h * scale_8x + 1], fill=(14, 15, 18, 255), outline=(45, 50, 60, 255))
        master.alpha_composite(s_grid, (cx, y_off + 20))

    y_off += 20 + cell_h * scale_8x + pad + 10

    # Section 2: 3x Scale & 1x Scale
    d.text((pad, y_off), "NEAREST NEIGHBOR SCALES: 3X ENLARGED (Left) & 1X IN-GAME NATIVE (Right)", fill=(175, 185, 205, 255))
    y_off += 24

    for idx, (title, comp_im, pure_im) in enumerate(columns):
        cx = pad + idx * (col_w + pad)
        s_3x = comp_im.resize((cell_w * scale_4x, cell_h * scale_4x), Image.NEAREST)
        d.rectangle([cx - 2, y_off - 2, cx + cell_w * scale_4x + 1, y_off + cell_h * scale_4x + 1], fill=(14, 15, 18, 255), outline=(45, 50, 60, 255))
        master.alpha_composite(s_3x, (cx, y_off))
        
        # 1x image
        d.rectangle([cx + cell_w * scale_4x + 16 - 2, y_off - 2, cx + cell_w * scale_4x + 16 + cell_w + 1, y_off + cell_h + 1], fill=(14, 15, 18, 255), outline=(45, 50, 60, 255))
        master.alpha_composite(comp_im, (cx + cell_w * scale_4x + 16, y_off))

    y_off += cell_h * scale_4x + pad + 15

    # Section 3: Silhouette Comparison (3x Scale)
    d.text((pad, y_off), "SILHOUETTE READABILITY PASS (3x Scale — Pure Anatomical Outlines & Negative Space)", fill=(175, 185, 205, 255))
    y_off += 24

    for idx, (title, comp_im, pure_im) in enumerate(columns):
        cx = pad + idx * (col_w + pad)
        sil = to_silhouette(pure_im)
        sil_3x = sil.resize((cell_w * scale_4x, cell_h * scale_4x), Image.NEAREST)
        d.rectangle([cx - 2, y_off - 2, cx + cell_w * scale_4x + 1, y_off + cell_h * scale_4x + 1], fill=(225, 225, 230, 255), outline=(45, 50, 60, 255))
        master.alpha_composite(sil_3x, (cx, y_off))

    y_off += cell_h * scale_4x + pad + 15

    # Section 4: Value / Luminance Contrast Pass (3x Scale)
    d.text((pad, y_off), "VALUE / LUMINANCE CONTRAST PASS (3x Scale — Light Hierarchy & Volume Falloff)", fill=(175, 185, 205, 255))
    y_off += 24

    for idx, (title, comp_im, pure_im) in enumerate(columns):
        cx = pad + idx * (col_w + pad)
        gray = to_grayscale(pure_im)
        gray_3x = gray.resize((cell_w * scale_4x, cell_h * scale_4x), Image.NEAREST)
        d.rectangle([cx - 2, y_off - 2, cx + cell_w * scale_4x + 1, y_off + cell_h * scale_4x + 1], fill=(14, 15, 18, 255), outline=(45, 50, 60, 255))
        master.alpha_composite(gray_3x, (cx, y_off))

    final_sheet = master.crop((0, 0, total_w, y_off + cell_h * scale_4x + 25))
    out_master_path = os.path.join(out_dir, "adventurer_family_4way_artistic_evaluation.png")
    final_sheet.save(out_master_path)
    print(f"Saved master 4-way evaluation sheet: {out_master_path} (size: {final_sheet.size})")

    # 2x enlarged version
    out_master_path_2x = os.path.join(out_dir, "adventurer_family_4way_artistic_evaluation_2x.png")
    final_2x = final_sheet.resize((final_sheet.size[0] * 2, final_sheet.size[1] * 2), Image.NEAREST)
    final_2x.save(out_master_path_2x)
    print(f"Saved 2x master 4-way evaluation sheet: {out_master_path_2x}")

if __name__ == "__main__":
    build_comparison()
