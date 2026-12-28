"""
Builds all Task 012 Deliverables:
- Corrected Female & Male Walk Sheets (384x64px)
- Native (1x) & 4x Walk & Idle GIFs
- 3-Way Animated Comparison GIFs [Reference | Task 011 | Task 012]
- Dedicated Waist & Belt Consistency Comparison Sheet (4x)
- Master Filmstrip Comparisons (Reference vs Task 011 vs Task 012)
- Individual frame PNGs
Output directory: game_assets/evaluations/task_012_upper_body_and_waist_fix/
"""

import os
import sys
from PIL import Image, ImageDraw, ImageFont
import numpy as np

sys.path.insert(0, os.path.abspath("."))

from libresprite_game_mcp.generators.task_012_motion_engine import (
    render_task_012_female_walk,
    render_task_012_male_walk,
)
from libresprite_game_mcp.generators.forensic_motion_engine import (
    render_forensic_female_idle,
    render_forensic_male_idle,
)

OUT_DIR = os.path.join("game_assets", "evaluations", "task_012_upper_body_and_waist_fix")
FRAMES_DIR = os.path.join(OUT_DIR, "frames")
os.makedirs(FRAMES_DIR, exist_ok=True)

REF_FEMALE_PATH = r"E:\course\03_Programming_Data\game_dev\assets\_test\The Female Adventurer - Free\Walk\walk_Down.png"
REF_MALE_PATH = r"E:\course\03_Programming_Data\game_dev\assets\_test\The Male adventurer - Free\The Male adventurer - Free\Walk\walk_down.png"

T011_FEMALE_PATH = os.path.join("game_assets", "evaluations", "task_011_walk_and_anatomy_fix", "corrected_female_walk_sheet.png")
T011_MALE_PATH = os.path.join("game_assets", "evaluations", "task_011_walk_and_anatomy_fix", "corrected_male_walk_sheet.png")


def save_gif(frames, path, duration=120):
    paletted = []
    for f in frames:
        p = Image.new("RGBA", f.size, (0, 0, 0, 0))
        p.paste(f, (0, 0))
        paletted.append(p.convert("P", palette=Image.ADAPTIVE))
    paletted[0].save(
        path,
        save_all=True,
        append_images=paletted[1:],
        duration=duration,
        loop=0,
        disposal=2,
        optimize=False
    )


def build_walk_deliverables():
    print("Building Task 012 Walk Deliverables...")
    
    # 1. Generate Task 012 Walk Frames & Sheets
    f_walk_frames = [render_task_012_female_walk(i)[2] for i in range(8)]
    m_walk_frames = [render_task_012_male_walk(i)[2] for i in range(8)]
    
    # Save individual frames
    for i in range(8):
        f_walk_frames[i].save(os.path.join(FRAMES_DIR, f"female_walk_f{i}.png"))
        m_walk_frames[i].save(os.path.join(FRAMES_DIR, f"male_walk_f{i}.png"))
        
    # Sprite sheets 384x64
    f_walk_sheet = Image.new("RGBA", (384, 64), (0, 0, 0, 0))
    m_walk_sheet = Image.new("RGBA", (384, 64), (0, 0, 0, 0))
    for i in range(8):
        f_walk_sheet.paste(f_walk_frames[i], (i * 48, 0))
        m_walk_sheet.paste(m_walk_frames[i], (i * 48, 0))
    f_walk_sheet.save(os.path.join(OUT_DIR, "corrected_female_walk_sheet.png"))
    m_walk_sheet.save(os.path.join(OUT_DIR, "corrected_male_walk_sheet.png"))
    
    # Walk GIFs 1x and 4x
    save_gif(f_walk_frames, os.path.join(OUT_DIR, "corrected_female_walk.gif"))
    save_gif([f.resize((192, 256), Image.NEAREST) for f in f_walk_frames], os.path.join(OUT_DIR, "corrected_female_walk_4x.gif"))
    
    save_gif(m_walk_frames, os.path.join(OUT_DIR, "corrected_male_walk.gif"))
    save_gif([f.resize((192, 256), Image.NEAREST) for f in m_walk_frames], os.path.join(OUT_DIR, "corrected_male_walk_4x.gif"))
    
    # Idle Sheets & GIFs (preserved)
    f_idle_frames = [render_forensic_female_idle(i)[2] for i in range(8)]
    m_idle_frames = [render_forensic_male_idle(i)[2] for i in range(8)]
    
    f_idle_sheet = Image.new("RGBA", (384, 64), (0, 0, 0, 0))
    m_idle_sheet = Image.new("RGBA", (384, 64), (0, 0, 0, 0))
    for i in range(8):
        f_idle_sheet.paste(f_idle_frames[i], (i * 48, 0))
        m_idle_sheet.paste(m_idle_frames[i], (i * 48, 0))
    f_idle_sheet.save(os.path.join(OUT_DIR, "corrected_female_idle_sheet.png"))
    m_idle_sheet.save(os.path.join(OUT_DIR, "corrected_male_idle_sheet.png"))
    
    save_gif(f_idle_frames, os.path.join(OUT_DIR, "corrected_female_idle.gif"))
    save_gif([f.resize((192, 256), Image.NEAREST) for f in f_idle_frames], os.path.join(OUT_DIR, "corrected_female_idle_4x.gif"))
    
    save_gif(m_idle_frames, os.path.join(OUT_DIR, "corrected_male_idle.gif"))
    save_gif([f.resize((192, 256), Image.NEAREST) for f in m_idle_frames], os.path.join(OUT_DIR, "corrected_male_idle_4x.gif"))
    
    print("Core sprite sheets and GIFs built.")


def build_comparison_deliverables():
    print("Building 3-Way Comparisons & Master Filmstrips...")
    
    ref_f_sheet = Image.open(REF_FEMALE_PATH).convert("RGBA")
    ref_m_sheet = Image.open(REF_MALE_PATH).convert("RGBA")
    
    t011_f_sheet = Image.open(T011_FEMALE_PATH).convert("RGBA")
    t011_m_sheet = Image.open(T011_MALE_PATH).convert("RGBA")
    
    t012_f_sheet = Image.open(os.path.join(OUT_DIR, "corrected_female_walk_sheet.png")).convert("RGBA")
    t012_m_sheet = Image.open(os.path.join(OUT_DIR, "corrected_male_walk_sheet.png")).convert("RGBA")
    
    ref_f_frames = [ref_f_sheet.crop((i*48, 0, (i+1)*48, 64)) for i in range(8)]
    ref_m_frames = [ref_m_sheet.crop((i*48, 0, (i+1)*48, 64)) for i in range(8)]
    
    t011_f_frames = [t011_f_sheet.crop((i*48, 0, (i+1)*48, 64)) for i in range(8)]
    t011_m_frames = [t011_m_sheet.crop((i*48, 0, (i+1)*48, 64)) for i in range(8)]
    
    t012_f_frames = [t012_f_sheet.crop((i*48, 0, (i+1)*48, 64)) for i in range(8)]
    t012_m_frames = [t012_m_sheet.crop((i*48, 0, (i+1)*48, 64)) for i in range(8)]
    
    # 1. 3-Way Animated Comparison GIFs (4x)
    # Canvas width: 3 columns * 48px * 4 = 576px + padding = 620px, height: 64px * 4 + 40 = 296px
    for char_name, ref_fs, t011_fs, t012_fs, out_name in [
        ("Female", ref_f_frames, t011_f_frames, t012_f_frames, "compare_female_walk_3way_4x.gif"),
        ("Male", ref_m_frames, t011_m_frames, t012_m_frames, "compare_male_walk_3way_4x.gif"),
    ]:
        comp_frames = []
        for i in range(8):
            canvas = Image.new("RGBA", (620, 300), (20, 24, 30, 255))
            d = ImageDraw.Draw(canvas)
            d.text((20, 10), f"{char_name} Reference Walk (Original)", fill=(180, 200, 220, 255))
            d.text((230, 10), f"Task 011 (Flicker/Gap)", fill=(230, 120, 120, 255))
            d.text((430, 10), f"Task 012 (Articulated/Fixed)", fill=(120, 230, 140, 255))
            d.text((20, 280), f"Frame {i}/7 — Reference-accurate waist, intact belt, shoulder counter-rotation", fill=(160, 170, 180, 255))
            
            # Paste 4x sprites
            rf_4x = ref_fs[i].resize((192, 256), Image.NEAREST)
            t11_4x = t011_fs[i].resize((192, 256), Image.NEAREST)
            t12_4x = t012_fs[i].resize((192, 256), Image.NEAREST)
            
            canvas.paste(rf_4x, (10, 30), rf_4x)
            canvas.paste(t11_4x, (215, 30), t11_4x)
            canvas.paste(t12_4x, (420, 30), t12_4x)
            
            # Subtle gridlines
            d.line([(210, 25), (210, 280)], fill=(45, 50, 60, 255), width=1)
            d.line([(415, 25), (415, 280)], fill=(45, 50, 60, 255), width=1)
            
            comp_frames.append(canvas)
            
        save_gif(comp_frames, os.path.join(OUT_DIR, out_name), duration=120)
        
    print("3-Way animated GIFs saved.")

    # 2. Master Filmstrip Comparison Sheets (Reference vs Task 011 vs Task 012)
    # 8 columns of 48px * 2 = 96px, 3 rows of 64px * 2 = 128px
    # Total width: 8 * 96 = 768px + left label column 140px = 908px. Height: 3 * 135 + 40 = 445px.
    for char_name, ref_sheet, t011_sheet, t012_sheet, out_png in [
        ("Female", ref_f_sheet, t011_f_sheet, t012_f_sheet, "task_012_master_female_walk_comparison.png"),
        ("Male", ref_m_sheet, t011_m_sheet, t012_m_sheet, "task_012_master_male_walk_comparison.png"),
    ]:
        sheet_w = 140 + 8 * 96
        sheet_h = 450
        canvas = Image.new("RGBA", (sheet_w, sheet_h), (18, 20, 26, 255))
        d = ImageDraw.Draw(canvas)
        d.text((10, 10), f"Task 012 — {char_name} Walk Master Filmstrip Comparison (2x Scale)", fill=(240, 240, 250, 255))
        
        # Column headers F0..F7
        for c in range(8):
            label = f"F{c}"
            if c in (0, 4): label += " (Contact)"
            elif c in (1, 5): label += " (Down)"
            elif c in (2, 6): label += " (Pass)"
            elif c in (3, 7): label += " (Apex)"
            d.text((140 + c * 96 + 10, 30), label, fill=(170, 180, 195, 255))
            
        rows_data = [
            ("Original Reference", ref_sheet, 55, (160, 190, 220, 255)),
            ("Task 011 (Flicker/Gap)", t011_sheet, 185, (230, 130, 130, 255)),
            ("Task 012 (Articulated)", t012_sheet, 315, (130, 230, 150, 255)),
        ]
        
        for row_label, src_sheet, y_pos, color in rows_data:
            d.text((10, y_pos + 50), row_label, fill=color)
            for c in range(8):
                cell = src_sheet.crop((c * 48, 0, (c + 1) * 48, 64))
                cell_2x = cell.resize((96, 128), Image.NEAREST)
                canvas.paste(cell_2x, (140 + c * 96, y_pos), cell_2x)
                # Cell outline
                d.rectangle([140 + c * 96, y_pos, 140 + (c + 1) * 96, y_pos + 128], outline=(40, 45, 55, 255))
                
        canvas.save(os.path.join(OUT_DIR, out_png))
        
    print("Master filmstrip comparison sheets saved.")

    # 3. Dedicated Waist & Belt Consistency Comparison (4x Zoom on Rows 34..40)
    # Focuses specifically on waist rows across frames to prove 0 gaps and buckle tracking
    belt_w = 8 * 96 + 180
    belt_h = 520
    b_canvas = Image.new("RGBA", (belt_w, belt_h), (16, 18, 22, 255))
    bd = ImageDraw.Draw(b_canvas)
    
    bd.text((10, 10), "Task 012 — Dedicated Waist & Belt Pixel Forensic Comparison (4x Zoom, Rows 34..40)", fill=(245, 245, 255, 255))
    bd.text((10, 28), "Examines waist connection, leather buckle continuity, and eliminates transparent row gaps", fill=(160, 170, 185, 255))
    
    for c in range(8):
        bd.text((180 + c * 96 + 25, 50), f"Frame {c}", fill=(200, 210, 225, 255))
        
    # Zoom section for Female & Male: crop rows 34..40 (height 7px, width 14px centered at x=17..31)
    # 14px * 4 = 56px, 7px * 4 = 28px
    sections = [
        ("Female Ref", ref_f_sheet, 75, (160, 190, 220, 255)),
        ("Female Task 011 (Gap at F3/F7)", t011_f_sheet, 140, (230, 130, 130, 255)),
        ("Female Task 012 (Fixed & Solid)", t012_f_sheet, 205, (130, 230, 150, 255)),
        ("Male Ref", ref_m_sheet, 285, (160, 190, 220, 255)),
        ("Male Task 011 (Gap at F3/F7)", t011_m_sheet, 350, (230, 130, 130, 255)),
        ("Male Task 012 (Fixed & Solid)", t012_m_sheet, 415, (130, 230, 150, 255)),
    ]
    
    for sec_label, sheet, y_pos, color in sections:
        bd.text((10, y_pos + 15), sec_label, fill=color)
        for c in range(8):
            # Crop x: 17..31 (14px), y: 34..41 (7px)
            waist_crop = sheet.crop((c * 48 + 17, 34, c * 48 + 31, 41))
            waist_4x = waist_crop.resize((56, 28), Image.NEAREST)
            x_pos = 180 + c * 96 + 20
            # Background box
            bd.rectangle([x_pos - 2, y_pos - 2, x_pos + 58, y_pos + 30], fill=(28, 32, 40, 255), outline=(50, 55, 70, 255))
            b_canvas.paste(waist_4x, (x_pos, y_pos), waist_4x)
            
    b_canvas.save(os.path.join(OUT_DIR, "waist_belt_consistency_comparison_4x.png"))
    print("Dedicated waist & belt comparison sheet saved.")


if __name__ == "__main__":
    build_walk_deliverables()
    build_comparison_deliverables()
    print("All Task 012 Deliverables Built Successfully!")
