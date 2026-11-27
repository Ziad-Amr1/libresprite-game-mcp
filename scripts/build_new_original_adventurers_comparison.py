"""
Builds the comprehensive visual comparison and palette breakdown for the
two new original RPG adventurer designs:
1. Original Male Adventurer Reference
2. Original Female Adventurer Reference
3. New Blonde Female Adventurer (Character A)
4. New Black-Haired Male Adventurer (Character B)

Outputs to:
game_assets/evaluations/task_008_new_character_designs/
- new_characters_4way_master_evaluation.png
- new_characters_4way_master_evaluation_2x.png
- character_a_blonde_female.png
- character_b_black_male.png
- character_a_blonde_female_composite.png
- character_b_black_male_composite.png
- palette_breakdowns.png
"""

import os
from PIL import Image, ImageDraw
import numpy as np

from libresprite_game_mcp.generators.new_original_adventurers_engine import (
    build_new_blonde_female,
    build_new_black_male,
    C_FEMALE_BLONDE,
    C_MALE_BLACK,
)

def build_suite():
    out_dir = r"E:\course\03_Programming_Data\AI\Projects\libresprite\game_assets\evaluations\task_008_new_character_designs"
    os.makedirs(out_dir, exist_ok=True)

    # 1. Original Male Reference
    male_path = r"E:\course\03_Programming_Data\game_dev\assets\_test\The Male adventurer - Free\The Male adventurer - Free\Idle\idle_Down.png"
    im_male_ref = Image.open(male_path).crop((0, 0, 48, 64))

    # 2. Original Female Reference
    female_path = r"E:\course\03_Programming_Data\game_dev\assets\_test\The Female Adventurer - Free\Idle\Idle_Down.png"
    im_female_ref = Image.open(female_path).crop((0, 0, 48, 64))

    # 3. New Blonde Female Prototype
    f_sprite, f_shadow, f_comp = build_new_blonde_female()

    # 4. New Black-Haired Male Prototype
    m_sprite, m_shadow, m_comp = build_new_black_male()

    # Save individual standalone assets
    im_male_ref.save(os.path.join(out_dir, "ref_original_male_adventurer.png"))
    im_female_ref.save(os.path.join(out_dir, "ref_original_female_adventurer.png"))
    f_sprite.save(os.path.join(out_dir, "character_a_blonde_female_sprite.png"))
    f_comp.save(os.path.join(out_dir, "character_a_blonde_female_composite.png"))
    m_sprite.save(os.path.join(out_dir, "character_b_black_male_sprite.png"))
    m_comp.save(os.path.join(out_dir, "character_b_black_male_composite.png"))

    cell_w = 48
    cell_h = 64
    scale_6x = 6
    scale_3x = 3
    pad = 16
    header_h = 45

    # 4 columns
    total_w = 4 * (cell_w * scale_6x) + 5 * pad
    # Total height accommodating:
    # Header, 6x grid, 3x scale + 1x native, silhouettes, grayscales, and palette swatch row
    total_h = header_h + (cell_h * scale_6x) + pad + (cell_h * scale_3x) + pad + (cell_h * scale_3x) + pad + (cell_h * scale_3x) + pad + 110 + 60

    master = Image.new("RGBA", (total_w, total_h), (20, 22, 26, 255))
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

    # Helper: Extract and render palette swatches
    def render_palette_swatches(im: Image.Image, max_w: int) -> Image.Image:
        arr = np.array(im)
        unq = np.unique(arr.reshape(-1, 4), axis=0)
        vis_colors = [c for c in unq if c[3] > 40]
        # Sort by luminance
        vis_colors.sort(key=lambda c: -(0.299*c[0] + 0.587*c[1] + 0.114*c[2]))
        
        swatch_size = 14
        spacing = 4
        cols = max_w // (swatch_size + spacing)
        rows = (len(vis_colors) + cols - 1) // cols
        
        sw_img = Image.new("RGBA", (max_w, max(rows * (swatch_size + spacing) + 4, 30)), (0, 0, 0, 0))
        d_s = ImageDraw.Draw(sw_img)
        
        for i, col in enumerate(vis_colors):
            r = i // cols
            c = i % cols
            sx = c * (swatch_size + spacing)
            sy = r * (swatch_size + spacing)
            d_s.rectangle([sx, sy, sx + swatch_size, sy + swatch_size], fill=tuple(col), outline=(60, 65, 75, 255))
        return sw_img

    columns = [
        ("1. Original Male Reference", im_male_ref, im_male_ref),
        ("2. Original Female Reference", im_female_ref, im_female_ref),
        ("3. NEW Blonde Female (Paladin)", f_comp, f_sprite),
        ("4. NEW Black-Haired Male (Duelist)", m_comp, m_sprite),
    ]

    col_w = cell_w * scale_6x

    # Title Header
    y_off = 18
    d.text((pad, y_off), "TASK 008 — ORIGINAL CHARACTER DESIGNS IN SHARED ADVENTURER ART DIRECTION", fill=(245, 245, 250, 255))
    y_off += 30

    # Section 1: 6x Macro Scale with Pixel Grid
    d.text((pad, y_off), "SECTION 1: 6X MACRO VIEW WITH PIXEL GRID (Cluster Organization & Facial Readability)", fill=(180, 190, 205, 255))
    y_off += 22

    for idx, (title, comp_im, pure_im) in enumerate(columns):
        cx = pad + idx * (col_w + pad)
        d.text((cx + 6, y_off), title, fill=(210, 215, 225, 255))
        s_scaled = comp_im.resize((col_w, cell_h * scale_6x), Image.NEAREST)
        s_grid = add_pixel_grid(s_scaled, scale_6x)
        d.rectangle([cx - 2, y_off + 20 - 2, cx + col_w + 1, y_off + 20 + cell_h * scale_6x + 1], fill=(13, 14, 17, 255), outline=(45, 50, 60, 255))
        master.alpha_composite(s_grid, (cx, y_off + 20))

    y_off += 20 + cell_h * scale_6x + pad + 10

    # Section 2: 3x Scale & 1x Native Scale
    d.text((pad, y_off), "SECTION 2: 3X ENLARGED (Left) & 1X IN-GAME NATIVE (Right) (Evaluating Native Readability)", fill=(180, 190, 205, 255))
    y_off += 22

    for idx, (title, comp_im, pure_im) in enumerate(columns):
        cx = pad + idx * (col_w + pad)
        s_3x = comp_im.resize((cell_w * scale_3x, cell_h * scale_3x), Image.NEAREST)
        d.rectangle([cx - 2, y_off - 2, cx + cell_w * scale_3x + 1, y_off + cell_h * scale_3x + 1], fill=(13, 14, 17, 255), outline=(45, 50, 60, 255))
        master.alpha_composite(s_3x, (cx, y_off))
        
        # 1x image
        d.rectangle([cx + cell_w * scale_3x + 16 - 2, y_off - 2, cx + cell_w * scale_3x + 16 + cell_w + 1, y_off + cell_h + 1], fill=(13, 14, 17, 255), outline=(45, 50, 60, 255))
        master.alpha_composite(comp_im, (cx + cell_w * scale_3x + 16, y_off))

    y_off += cell_h * scale_3x + pad + 15

    # Section 3: Silhouette Readability Pass (3x Scale)
    d.text((pad, y_off), "SECTION 3: SILHOUETTE READABILITY PASS (3x Scale — Pure Anatomical Outlines & Negative Space)", fill=(180, 190, 205, 255))
    y_off += 22

    for idx, (title, comp_im, pure_im) in enumerate(columns):
        cx = pad + idx * (col_w + pad)
        sil = to_silhouette(pure_im)
        sil_3x = sil.resize((cell_w * scale_3x, cell_h * scale_3x), Image.NEAREST)
        d.rectangle([cx - 2, y_off - 2, cx + cell_w * scale_3x + 1, y_off + cell_h * scale_3x + 1], fill=(225, 225, 230, 255), outline=(45, 50, 60, 255))
        master.alpha_composite(sil_3x, (cx, y_off))

    y_off += cell_h * scale_3x + pad + 15

    # Section 4: Value / Luminance Contrast Pass (3x Scale)
    d.text((pad, y_off), "SECTION 4: VALUE / LUMINANCE PASS (3x Scale — 135° Light Hierarchy & White Fabric Shading)", fill=(180, 190, 205, 255))
    y_off += 22

    for idx, (title, comp_im, pure_im) in enumerate(columns):
        cx = pad + idx * (col_w + pad)
        gray = to_grayscale(pure_im)
        gray_3x = gray.resize((cell_w * scale_3x, cell_h * scale_3x), Image.NEAREST)
        d.rectangle([cx - 2, y_off - 2, cx + cell_w * scale_3x + 1, y_off + cell_h * scale_3x + 1], fill=(13, 14, 17, 255), outline=(45, 50, 60, 255))
        master.alpha_composite(gray_3x, (cx, y_off))

    y_off += cell_h * scale_3x + pad + 15

    # Section 5: Palette Breakdown & Swatches
    d.text((pad, y_off), "SECTION 5: COLOR PALETTE BREAKDOWNS (Unique Colors per Sprite Sorted by Luminance)", fill=(180, 190, 205, 255))
    y_off += 22

    for idx, (title, comp_im, pure_im) in enumerate(columns):
        cx = pad + idx * (col_w + pad)
        sw_img = render_palette_swatches(pure_im, col_w)
        d.rectangle([cx - 2, y_off - 2, cx + col_w + 1, y_off + sw_img.size[1] + 1], fill=(13, 14, 17, 255), outline=(45, 50, 60, 255))
        master.alpha_composite(sw_img, (cx, y_off))

    final_sheet = master.crop((0, 0, total_w, y_off + 75))
    master_path = os.path.join(out_dir, "new_characters_4way_master_evaluation.png")
    final_sheet.save(master_path)
    print(f"Saved master evaluation sheet: {master_path} (size: {final_sheet.size})")

    # 2x enlarged version
    master_path_2x = os.path.join(out_dir, "new_characters_4way_master_evaluation_2x.png")
    final_2x = final_sheet.resize((final_sheet.size[0] * 2, final_sheet.size[1] * 2), Image.NEAREST)
    final_2x.save(master_path_2x)
    print(f"Saved 2x master evaluation sheet: {master_path_2x}")

if __name__ == "__main__":
    build_suite()
