"""
Builds all visual deliverables, filmstrips, side-by-side comparisons, and animated GIFs
for Task 010 — Reference-Based Animation Forensics & Character Motion Reconstruction.
"""

import os
from PIL import Image, ImageDraw, ImageFont
import numpy as np

from libresprite_game_mcp.generators.forensic_motion_engine import (
    render_forensic_female_idle,
    render_forensic_male_idle,
    render_forensic_female_walk,
    render_forensic_male_walk,
)

DELIV_DIR = os.path.join("game_assets", "evaluations", "task_010_animation_forensics")
FRAMES_DIR = os.path.join(DELIV_DIR, "frames")
os.makedirs(DELIV_DIR, exist_ok=True)
os.makedirs(FRAMES_DIR, exist_ok=True)

# Reference paths
REF_FEMALE_IDLE = r"E:\course\03_Programming_Data\game_dev\assets\_test\The Female Adventurer - Free\Idle\Idle_Down.png"
REF_MALE_IDLE = r"E:\course\03_Programming_Data\game_dev\assets\_test\The Male adventurer - Free\The Male adventurer - Free\Idle\idle_down.png"
REF_FEMALE_WALK = r"E:\course\03_Programming_Data\game_dev\assets\_test\The Female Adventurer - Free\Walk\walk_Down.png"
REF_MALE_WALK = r"E:\course\03_Programming_Data\game_dev\assets\_test\The Male adventurer - Free\The Male adventurer - Free\Walk\walk_down.png"

# Task 009 paths
T009_FEMALE_IDLE = r"game_assets\evaluations\task_009_character_poses_and_animations\female_idle_sheet.png"
T009_MALE_IDLE = r"game_assets\evaluations\task_009_character_poses_and_animations\male_idle_sheet.png"
T009_FEMALE_WALK = r"game_assets\evaluations\task_009_character_poses_and_animations\female_walk_sheet.png"
T009_MALE_WALK = r"game_assets\evaluations\task_009_character_poses_and_animations\male_walk_sheet.png"


def load_sheet_frames(path: str, num_frames: int = 8, fw: int = 48, fh: int = 64) -> list:
    im = Image.open(path).convert("RGBA")
    return [im.crop((i * fw, 0, (i + 1) * fw, fh)) for i in range(num_frames)]


def build_and_export_all():
    print("=== TASK 010: BUILDING DELIVERABLES ===")
    
    # 1. Load References
    ref_f_idle = load_sheet_frames(REF_FEMALE_IDLE)
    ref_m_idle = load_sheet_frames(REF_MALE_IDLE)
    ref_f_walk = load_sheet_frames(REF_FEMALE_WALK)
    ref_m_walk = load_sheet_frames(REF_MALE_WALK)
    
    # 2. Load Task 009
    t9_f_idle = load_sheet_frames(T009_FEMALE_IDLE)
    t9_m_idle = load_sheet_frames(T009_MALE_IDLE)
    t9_f_walk = load_sheet_frames(T009_FEMALE_WALK)
    t9_m_walk = load_sheet_frames(T009_MALE_WALK)
    
    # 3. Generate Reconstructed Frames
    rec_f_idle = [render_forensic_female_idle(i)[2] for i in range(8)]
    rec_m_idle = [render_forensic_male_idle(i)[2] for i in range(8)]
    rec_f_walk = [render_forensic_female_walk(i)[2] for i in range(8)]
    rec_m_walk = [render_forensic_male_walk(i)[2] for i in range(8)]
    
    # Save individual frame PNGs
    for i in range(8):
        rec_f_idle[i].save(os.path.join(FRAMES_DIR, f"reconstructed_female_idle_{i}.png"))
        rec_m_idle[i].save(os.path.join(FRAMES_DIR, f"reconstructed_male_idle_{i}.png"))
        rec_f_walk[i].save(os.path.join(FRAMES_DIR, f"reconstructed_female_walk_{i}.png"))
        rec_m_walk[i].save(os.path.join(FRAMES_DIR, f"reconstructed_male_walk_{i}.png"))
        
    # Save Sprite Sheets (384x64)
    for name, frames in [
        ("reconstructed_female_idle_sheet.png", rec_f_idle),
        ("reconstructed_male_idle_sheet.png", rec_m_idle),
        ("reconstructed_female_walk_sheet.png", rec_f_walk),
        ("reconstructed_male_walk_sheet.png", rec_m_walk),
    ]:
        sheet = Image.new("RGBA", (384, 64), (0, 0, 0, 0))
        for i, fr in enumerate(frames):
            sheet.paste(fr, (i * 48, 0))
        sheet.save(os.path.join(DELIV_DIR, name))
        print(f"Saved Sprite Sheet: {name}")

    # Save Native & 4x GIFs
    animations = [
        ("reconstructed_female_idle", rec_f_idle, 125),
        ("reconstructed_male_idle", rec_m_idle, 125),
        ("reconstructed_female_walk", rec_f_walk, 100),
        ("reconstructed_male_walk", rec_m_walk, 100),
    ]
    for base_name, frames, dur in animations:
        # Native 1x
        frames[0].save(
            os.path.join(DELIV_DIR, f"{base_name}.gif"),
            save_all=True,
            append_images=frames[1:],
            duration=dur,
            loop=0,
            disposal=2
        )
        # 4x Nearest-neighbor
        frames_4x = [fr.resize((192, 256), Image.Resampling.NEAREST) for fr in frames]
        frames_4x[0].save(
            os.path.join(DELIV_DIR, f"{base_name}_4x.gif"),
            save_all=True,
            append_images=frames_4x[1:],
            duration=dur,
            loop=0,
            disposal=2
        )
        print(f"Saved GIFs: {base_name}.gif & _4x.gif (duration={dur}ms)")

    # 4. Reference Filmstrips (1x and 4x)
    ref_anim_list = [
        ("reference_female_idle", ref_f_idle),
        ("reference_male_idle", ref_m_idle),
        ("reference_female_walk", ref_f_walk),
        ("reference_male_walk", ref_m_walk),
    ]
    for rname, rframes in ref_anim_list:
        rsheet = Image.new("RGBA", (384, 64), (0, 0, 0, 0))
        for i, fr in enumerate(rframes):
            rsheet.paste(fr, (i * 48, 0))
        rsheet.save(os.path.join(DELIV_DIR, f"{rname}_sheet.png"))
        rsheet_4x = rsheet.resize((384 * 4, 64 * 4), Image.Resampling.NEAREST)
        rsheet_4x.save(os.path.join(DELIV_DIR, f"{rname}_filmstrip_4x.png"))

    # 5. Side-by-Side 3-Way Animated GIFs: [Reference | Task 009 (Old) | Task 010 (Corrected)]
    comparisons = [
        ("compare_female_idle_3way", ref_f_idle, t9_f_idle, rec_f_idle, 125, "Female Idle: Ref vs T009 vs T010"),
        ("compare_male_idle_3way", ref_m_idle, t9_m_idle, rec_m_idle, 125, "Male Idle: Ref vs T009 vs T010"),
        ("compare_female_walk_3way", ref_f_walk, t9_f_walk, rec_f_walk, 100, "Female Walk: Ref vs T009 vs T010"),
        ("compare_male_walk_3way", ref_m_walk, t9_m_walk, rec_m_walk, 100, "Male Walk: Ref vs T009 vs T010"),
    ]
    
    for cname, c_ref, c_t9, c_rec, dur, label in comparisons:
        comp_frames_4x = []
        for i in range(8):
            # 3 frames side by side: 48*3 = 144px width, 64px height + 16px header
            pane = Image.new("RGBA", (144 * 4, 80 * 4), (28, 30, 36, 255))
            d = ImageDraw.Draw(pane)
            
            # Paste 4x scaled sprites
            r4 = c_ref[i].resize((192, 256), Image.Resampling.NEAREST)
            t94 = c_t9[i].resize((192, 256), Image.Resampling.NEAREST)
            rec4 = c_rec[i].resize((192, 256), Image.Resampling.NEAREST)
            
            pane.paste(r4, (0, 16 * 4), r4)
            pane.paste(t94, (192, 16 * 4), t94)
            pane.paste(rec4, (384, 16 * 4), rec4)
            
            # Ground baseline guide lines across all 3
            # y=42 baseline: 16*4 + 42*4 = 64 + 168 = 232
            d.line([(0, 232), (576, 232)], fill=(70, 70, 80, 180), width=2)
            
            # Column separator lines
            d.line([(192, 0), (192, 320)], fill=(50, 55, 65, 255), width=2)
            d.line([(384, 0), (384, 320)], fill=(50, 55, 65, 255), width=2)
            
            # Column header text
            d.text((20, 16), f"REF (Frame {i})", fill=(180, 180, 200, 255))
            d.text((212, 16), "TASK 009 (Old)", fill=(220, 120, 120, 255))
            d.text((404, 16), "TASK 010 (Corrected)", fill=(120, 220, 140, 255))
            
            comp_frames_4x.append(pane)
            
        comp_frames_4x[0].save(
            os.path.join(DELIV_DIR, f"{cname}_4x.gif"),
            save_all=True,
            append_images=comp_frames_4x[1:],
            duration=dur,
            loop=0,
            disposal=2
        )
        print(f"Saved 3-Way Animated Comparison GIF: {cname}_4x.gif")

    # 6. Master Side-by-Side Filmstrip Sheets (PNG)
    # Contact sheets comparing all 8 frames across Reference, Task 009, and Task 010
    for sname, s_ref, s_t9, s_rec, title in [
        ("task_010_master_idle_comparison.png", ref_f_idle, t9_f_idle, rec_f_idle, "FEMALE ADVENTURER IDLE FORENSICS"),
        ("task_010_master_male_idle_comparison.png", ref_m_idle, t9_m_idle, rec_m_idle, "MALE ADVENTURER IDLE FORENSICS"),
        ("task_010_master_walk_comparison.png", ref_f_walk, t9_f_walk, rec_f_walk, "FEMALE ADVENTURER WALK FORENSICS"),
        ("task_010_master_male_walk_comparison.png", ref_m_walk, t9_m_walk, rec_m_walk, "MALE ADVENTURER WALK FORENSICS"),
    ]:
        # 8 columns of 48px = 384px. 3 rows of 64px = 192px + padding
        scale = 2
        col_w = 48 * scale
        row_h = 64 * scale
        pad_top = 40
        row_label_w = 120
        total_w = row_label_w + col_w * 8
        total_h = pad_top + row_h * 3
        
        c_img = Image.new("RGBA", (total_w, total_h), (25, 27, 32, 255))
        d = ImageDraw.Draw(c_img)
        
        # Header title
        d.text((20, 12), title, fill=(240, 240, 245, 255))
        
        rows = [
            ("Original Reference", s_ref, (180, 180, 200, 255)),
            ("Task 009 (Old Flawed)", s_t9, (220, 120, 120, 255)),
            ("Task 010 (Reconstructed)", s_rec, (120, 220, 140, 255)),
        ]
        
        for r_idx, (r_name, r_frames, r_color) in enumerate(rows):
            ry = pad_top + r_idx * row_h
            # Draw row label
            d.text((15, ry + row_h // 2 - 8), r_name, fill=r_color)
            
            # Ground guide line at y=42: ry + 42*scale
            gy = ry + 42 * scale
            d.line([(row_label_w, gy), (total_w, gy)], fill=(60, 65, 75, 180), width=1)
            
            for c_idx in range(8):
                cx = row_label_w + c_idx * col_w
                fr_scaled = r_frames[c_idx].resize((col_w, row_h), Image.Resampling.NEAREST)
                c_img.paste(fr_scaled, (cx, ry), fr_scaled)
                # Frame column divider
                d.line([(cx, pad_top), (cx, total_h)], fill=(40, 44, 52, 255), width=1)
                if r_idx == 0:
                    d.text((cx + col_w // 2 - 12, 24), f"F{c_idx}", fill=(160, 160, 175, 255))

        c_img.save(os.path.join(DELIV_DIR, sname))
        print(f"Saved Master Filmstrip Sheet: {sname}")

    print("=== ALL TASK 010 DELIVERABLES BUILT SUCCESSFULLY ===")


if __name__ == "__main__":
    build_and_export_all()
