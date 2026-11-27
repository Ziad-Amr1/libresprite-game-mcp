"""
Task 011 Deliverables Builder:
Generates complete corrected animations, filmstrips, side-by-side animated GIFs,
and male arm anatomy comparison sheets in game_assets/evaluations/task_011_walk_and_anatomy_fix/
"""

import os
from PIL import Image, ImageDraw
import numpy as np

from libresprite_game_mcp.generators.forensic_motion_engine import (
    render_forensic_female_idle,
    render_forensic_male_idle,
    render_forensic_female_walk,
    render_forensic_male_walk,
    MALE_REST_MAP,
)

DELIV_DIR = os.path.join("game_assets", "evaluations", "task_011_walk_and_anatomy_fix")
FRAMES_DIR = os.path.join(DELIV_DIR, "frames")
os.makedirs(DELIV_DIR, exist_ok=True)
os.makedirs(FRAMES_DIR, exist_ok=True)

# References
REF_FEMALE_WALK = r"E:\course\03_Programming_Data\game_dev\assets\_test\The Female Adventurer - Free\Walk\walk_Down.png"
REF_MALE_WALK = r"E:\course\03_Programming_Data\game_dev\assets\_test\The Male adventurer - Free\The Male adventurer - Free\Walk\walk_down.png"
REF_FEMALE_IDLE = r"E:\course\03_Programming_Data\game_dev\assets\_test\The Female Adventurer - Free\Idle\Idle_Down.png"
REF_MALE_IDLE = r"E:\course\03_Programming_Data\game_dev\assets\_test\The Male adventurer - Free\The Male adventurer - Free\Idle\idle_down.png"

# Task 010 (Old Walk)
T010_FEMALE_WALK = r"game_assets\evaluations\task_010_animation_forensics\reconstructed_female_walk_sheet.png"
T010_MALE_WALK = r"game_assets\evaluations\task_010_animation_forensics\reconstructed_male_walk_sheet.png"


def load_sheet_frames(path: str, num_frames: int = 8, fw: int = 48, fh: int = 64) -> list:
    im = Image.open(path).convert("RGBA")
    return [im.crop((i * fw, 0, (i + 1) * fw, fh)) for i in range(num_frames)]


def build_and_export_task011():
    print("=== TASK 011: BUILDING DELIVERABLES ===")
    
    # 1. Load Reference Frames
    ref_f_walk = load_sheet_frames(REF_FEMALE_WALK)
    ref_m_walk = load_sheet_frames(REF_MALE_WALK)
    ref_f_idle = load_sheet_frames(REF_FEMALE_IDLE)
    ref_m_idle = load_sheet_frames(REF_MALE_IDLE)
    
    # 2. Load Task 010 Frames
    t10_f_walk = load_sheet_frames(T010_FEMALE_WALK)
    t10_m_walk = load_sheet_frames(T010_MALE_WALK)
    
    # 3. Generate Corrected Frames (Task 011)
    cor_f_walk = [render_forensic_female_walk(i)[2] for i in range(8)]
    cor_m_walk = [render_forensic_male_walk(i)[2] for i in range(8)]
    cor_f_idle = [render_forensic_female_idle(i)[2] for i in range(8)]
    cor_m_idle = [render_forensic_male_idle(i)[2] for i in range(8)]
    
    # Save individual frame PNGs
    for i in range(8):
        cor_f_walk[i].save(os.path.join(FRAMES_DIR, f"corrected_female_walk_{i}.png"))
        cor_m_walk[i].save(os.path.join(FRAMES_DIR, f"corrected_male_walk_{i}.png"))
        cor_f_idle[i].save(os.path.join(FRAMES_DIR, f"corrected_female_idle_{i}.png"))
        cor_m_idle[i].save(os.path.join(FRAMES_DIR, f"corrected_male_idle_{i}.png"))
        
    # Save Sprite Sheets (384x64)
    sheets = [
        ("corrected_female_walk_sheet.png", cor_f_walk),
        ("corrected_male_walk_sheet.png", cor_m_walk),
        ("corrected_female_idle_sheet.png", cor_f_idle),
        ("corrected_male_idle_sheet.png", cor_m_idle),
    ]
    for name, frames in sheets:
        sheet = Image.new("RGBA", (384, 64), (0, 0, 0, 0))
        for i, fr in enumerate(frames):
            sheet.paste(fr, (i * 48, 0))
        sheet.save(os.path.join(DELIV_DIR, name))
        print(f"Saved Sprite Sheet: {name}")

    # Save Native & 4x GIFs
    animations = [
        ("corrected_female_walk", cor_f_walk, 100),
        ("corrected_male_walk", cor_m_walk, 100),
        ("corrected_female_idle", cor_f_idle, 125),
        ("corrected_male_idle", cor_m_idle, 125),
    ]
    for base_name, frames, dur in animations:
        frames[0].save(
            os.path.join(DELIV_DIR, f"{base_name}.gif"),
            save_all=True,
            append_images=frames[1:],
            duration=dur,
            loop=0,
            disposal=2
        )
        frames_4x = [fr.resize((192, 256), Image.Resampling.NEAREST) for fr in frames]
        frames_4x[0].save(
            os.path.join(DELIV_DIR, f"{base_name}_4x.gif"),
            save_all=True,
            append_images=frames_4x[1:],
            duration=dur,
            loop=0,
            disposal=2
        )
        print(f"Saved GIF: {base_name}.gif & _4x.gif")

    # 4. 3-Way Animated Comparison GIFs: [Reference | Task 010 (Flawed) | Task 011 (Corrected)]
    comparisons = [
        ("compare_female_walk_3way_4x", ref_f_walk, t10_f_walk, cor_f_walk, 100, "Female Walk"),
        ("compare_male_walk_3way_4x", ref_m_walk, t10_m_walk, cor_m_walk, 100, "Male Walk"),
    ]
    for cname, c_ref, c_t10, c_cor, dur, label in comparisons:
        comp_frames = []
        for i in range(8):
            pane = Image.new("RGBA", (144 * 4, 80 * 4), (28, 30, 36, 255))
            d = ImageDraw.Draw(pane)
            
            r4 = c_ref[i].resize((192, 256), Image.Resampling.NEAREST)
            t104 = c_t10[i].resize((192, 256), Image.Resampling.NEAREST)
            cor4 = c_cor[i].resize((192, 256), Image.Resampling.NEAREST)
            
            pane.paste(r4, (0, 16 * 4), r4)
            pane.paste(t104, (192, 16 * 4), t104)
            pane.paste(cor4, (384, 16 * 4), cor4)
            
            # Ground baseline guide line at y=42
            d.line([(0, 232), (576, 232)], fill=(70, 70, 80, 180), width=2)
            # Column dividers
            d.line([(192, 0), (192, 320)], fill=(50, 55, 65, 255), width=2)
            d.line([(384, 0), (384, 320)], fill=(50, 55, 65, 255), width=2)
            
            d.text((20, 16), f"REF (Frame {i})", fill=(180, 180, 200, 255))
            d.text((212, 16), "TASK 010 (Duck-Squat)", fill=(220, 120, 120, 255))
            d.text((404, 16), "TASK 011 (Human Walk)", fill=(120, 220, 140, 255))
            
            comp_frames.append(pane)
            
        comp_frames[0].save(
            os.path.join(DELIV_DIR, f"{cname}.gif"),
            save_all=True,
            append_images=comp_frames[1:],
            duration=dur,
            loop=0,
            disposal=2
        )
        print(f"Saved 3-Way Walk Comparison GIF: {cname}.gif")

    # 5. Master Filmstrip Comparison Sheets (PNG)
    for sname, s_ref, s_t10, s_cor, title in [
        ("task_011_master_female_walk_comparison.png", ref_f_walk, t10_f_walk, cor_f_walk, "FEMALE WALK CYCLE RECONSTRUCTION"),
        ("task_011_master_male_walk_comparison.png", ref_m_walk, t10_m_walk, cor_m_walk, "MALE WALK CYCLE & ANATOMY RECONSTRUCTION"),
    ]:
        scale = 2
        col_w = 48 * scale
        row_h = 64 * scale
        pad_top = 40
        row_label_w = 140
        total_w = row_label_w + col_w * 8
        total_h = pad_top + row_h * 3
        
        c_img = Image.new("RGBA", (total_w, total_h), (25, 27, 32, 255))
        d = ImageDraw.Draw(c_img)
        d.text((20, 12), title, fill=(240, 240, 245, 255))
        
        rows = [
            ("Original Reference", s_ref, (180, 180, 200, 255)),
            ("Task 010 (Flawed)", s_t10, (220, 120, 120, 255)),
            ("Task 011 (Corrected)", s_cor, (120, 220, 140, 255)),
        ]
        
        for r_idx, (r_name, r_frames, r_color) in enumerate(rows):
            ry = pad_top + r_idx * row_h
            d.text((15, ry + row_h // 2 - 8), r_name, fill=r_color)
            gy = ry + 42 * scale
            d.line([(row_label_w, gy), (total_w, gy)], fill=(60, 65, 75, 180), width=1)
            
            for c_idx in range(8):
                cx = row_label_w + c_idx * col_w
                fr_scaled = r_frames[c_idx].resize((col_w, row_h), Image.Resampling.NEAREST)
                c_img.paste(fr_scaled, (cx, ry), fr_scaled)
                d.line([(cx, pad_top), (cx, total_h)], fill=(40, 44, 52, 255), width=1)
                if r_idx == 0:
                    d.text((cx + col_w // 2 - 12, 24), f"F{c_idx}", fill=(160, 160, 175, 255))

        c_img.save(os.path.join(DELIV_DIR, sname))
        print(f"Saved Master Filmstrip: {sname}")

    print("=== ALL TASK 011 DELIVERABLES BUILT SUCCESSFULLY ===")


if __name__ == "__main__":
    build_and_export_task011()
