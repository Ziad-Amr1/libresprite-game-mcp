"""
Task 009 Deliverable Generator:
Produces:
1. Pose Exploration Sheet (3 poses per character with 4x scale and silhouettes).
2. Complete 8-frame sprite sheets (384x64).
3. Individual frame PNGs (Idle & Walk for Female & Male).
4. Animated GIF previews (1x native & 4x enlarged).
5. Master Animation Filmstrip & Quality Evaluation Sheets.

Outputs to:
game_assets/evaluations/task_009_character_poses_and_animations/
"""

import os
from PIL import Image, ImageDraw
import numpy as np

from libresprite_game_mcp.generators.pose_and_animation_engine import (
    render_female_pose,
    render_male_pose,
    render_female_idle_frame,
    render_male_idle_frame,
    render_female_walk_frame,
    render_male_walk_frame,
)


def export_animated_gif(frames: list, out_path: str, duration_ms: int = 125, scale: int = 1):
    """Exports a looping animated GIF from PIL Image frames."""
    scaled_frames = []
    for f in frames:
        # Convert RGBA to RGB with clean alpha matting over neutral background
        bg = Image.new("RGBA", f.size, (20, 22, 26, 255))
        bg.alpha_composite(f)
        if scale > 1:
            bg = bg.resize((f.size[0] * scale, f.size[1] * scale), Image.NEAREST)
        scaled_frames.append(bg.convert("P", palette=Image.ADAPTIVE))

    scaled_frames[0].save(
        out_path,
        save_all=True,
        append_images=scaled_frames[1:],
        duration=duration_ms,
        loop=0,
        optimize=False,
    )


def build_suite():
    out_dir = r"E:\course\03_Programming_Data\AI\Projects\libresprite\game_assets\evaluations\task_009_character_poses_and_animations"
    frames_dir = os.path.join(out_dir, "frames")
    os.makedirs(frames_dir, exist_ok=True)

    print("=== 1. GENERATING POSE EXPLORATION SUITE ===")
    female_poses = [
        ("Relaxed Standing (Contrapposto)", "relaxed_standing"),
        ("Ready Action Stance", "ready_stance"),
        ("Vigilant Scout Stance", "vigilant_scout"),
    ]
    male_poses = [
        ("Casual Rogue Stance", "rogue_idle"),
        ("Duelist En Garde", "duelist_stance"),
        ("Alert Stalking Stance", "alert_stalking"),
    ]

    # Save individual pose images
    f_pose_imgs = []
    for title, p_name in female_poses:
        sp, sh, comp = render_female_pose(p_name)
        comp.save(os.path.join(out_dir, f"pose_female_{p_name}.png"))
        f_pose_imgs.append((title, comp, sp))

    m_pose_imgs = []
    for title, p_name in male_poses:
        sp, sh, comp = render_male_pose(p_name)
        comp.save(os.path.join(out_dir, f"pose_male_{p_name}.png"))
        m_pose_imgs.append((title, comp, sp))

    # Build Pose Exploration Sheet
    pad = 16
    cell_w, cell_h = 48, 64
    s4 = 4
    col_w = cell_w * s4

    total_w = 6 * col_w + 7 * pad
    total_h = 45 + (cell_h * s4) + pad + (cell_h * s4) + pad + 60

    pose_sheet = Image.new("RGBA", (total_w, total_h), (20, 22, 26, 255))
    d_p = ImageDraw.Draw(pose_sheet)

    d_p.text((pad, 16), "TASK 009 — CHARACTER POSE EXPLORATION & BODY LANGUAGE (FEMALE & MALE)", fill=(245, 245, 250, 255))

    all_poses = f_pose_imgs + m_pose_imgs

    # Row 1: 4x Scale Composite
    y_off = 48
    d_p.text((pad, y_off), "SECTION 1: 4X ENLARGED POSES WITH GROUND CONTACT", fill=(180, 190, 205, 255))
    y_off += 24

    for i, (title, comp, sp) in enumerate(all_poses):
        cx = pad + i * (col_w + pad)
        d_p.text((cx + 4, y_off), title[:24], fill=(210, 215, 225, 255))
        c_4x = comp.resize((col_w, cell_h * s4), Image.NEAREST)
        d_p.rectangle([cx - 2, y_off + 18 - 2, cx + col_w + 1, y_off + 18 + cell_h * s4 + 1], fill=(13, 14, 17, 255), outline=(45, 50, 60, 255))
        pose_sheet.alpha_composite(c_4x, (cx, y_off + 18))

    y_off += 18 + cell_h * s4 + pad + 15

    # Row 2: Silhouette Pass
    d_p.text((pad, y_off), "SECTION 2: SILHOUETTE READABILITY PASS (Weight Distribution & Balance)", fill=(180, 190, 205, 255))
    y_off += 24

    for i, (title, comp, sp) in enumerate(all_poses):
        cx = pad + i * (col_w + pad)
        # Silhouette from pure sprite
        sil = Image.new("RGBA", sp.size, (255, 255, 255, 0))
        arr = np.array(sp)
        sil_arr = np.array(sil)
        sil_arr[arr[:, :, 3] > 40] = [20, 20, 24, 255]
        sil_4x = Image.fromarray(sil_arr, "RGBA").resize((col_w, cell_h * s4), Image.NEAREST)
        d_p.rectangle([cx - 2, y_off - 2, cx + col_w + 1, y_off + cell_h * s4 + 1], fill=(225, 225, 230, 255), outline=(45, 50, 60, 255))
        pose_sheet.alpha_composite(sil_4x, (cx, y_off))

    pose_sheet_path = os.path.join(out_dir, "task_009_pose_exploration_sheet.png")
    pose_sheet.save(pose_sheet_path)
    print(f"Saved: {pose_sheet_path}")

    # 2x enlarged
    pose_sheet_2x = pose_sheet.resize((pose_sheet.size[0] * 2, pose_sheet.size[1] * 2), Image.NEAREST)
    pose_sheet_2x.save(os.path.join(out_dir, "task_009_pose_exploration_sheet_2x.png"))

    print("\n=== 2. GENERATING ANIMATION SEQUENCES (8 FRAMES EACH) ===")
    animations = [
        ("female_idle", render_female_idle_frame, "Character A (Blonde Female) Idle"),
        ("female_walk", render_female_walk_frame, "Character A (Blonde Female) Walk"),
        ("male_idle", render_male_idle_frame, "Character B (Black-Haired Male) Idle"),
        ("male_walk", render_male_walk_frame, "Character B (Black-Haired Male) Walk"),
    ]

    for anim_name, func, display_title in animations:
        frames_comp = []
        frames_pure = []
        sheet = Image.new("RGBA", (8 * cell_w, cell_h), (0, 0, 0, 0))

        for f_idx in range(8):
            sp, sh, comp = func(f_idx)
            frames_comp.append(comp)
            frames_pure.append(sp)
            sheet.alpha_composite(comp, (f_idx * cell_w, 0))
            # Save frame
            comp.save(os.path.join(frames_dir, f"{anim_name}_frame_{f_idx}.png"))

        # Save sprite sheet
        sheet_path = os.path.join(out_dir, f"{anim_name}_sheet.png")
        sheet.save(sheet_path)
        print(f"Saved Sheet: {sheet_path}")

        # Save GIF previews (1x native & 4x enlarged)
        # Duration: Idle @ 125ms (8 fps), Walk @ 100ms (10 fps)
        fps_ms = 100 if "walk" in anim_name else 125
        gif_1x = os.path.join(out_dir, f"{anim_name}.gif")
        gif_4x = os.path.join(out_dir, f"{anim_name}_4x.gif")
        export_animated_gif(frames_comp, gif_1x, duration_ms=fps_ms, scale=1)
        export_animated_gif(frames_comp, gif_4x, duration_ms=fps_ms, scale=4)
        print(f"Saved GIFs: {gif_1x} & {gif_4x}")

    print("\n=== 3. GENERATING MASTER ANIMATION FILMSTRIPS & COMPARISONS ===")
    # Build Master Filmstrip Sheet showing all 4 animations frame-by-frame with tracking guides
    strip_w = 8 * (cell_w * 3) + 9 * pad
    strip_h = 45 + 4 * ((cell_h * 3) + 30 + pad) + 40

    master_filmstrip = Image.new("RGBA", (strip_w, strip_h), (20, 22, 26, 255))
    d_f = ImageDraw.Draw(master_filmstrip)

    d_f.text((pad, 16), "TASK 009 — MASTER 8-FRAME ANIMATION FILMSTRIPS (IDLE & WALK CYCLES)", fill=(245, 245, 250, 255))
    curr_y = 50

    for anim_name, func, display_title in animations:
        d_f.text((pad, curr_y), f"{display_title.upper()} (8 Frames @ 3x Scale with Ground Baseline Tracking)", fill=(185, 195, 215, 255))
        curr_y += 24

        for f_idx in range(8):
            sp, sh, comp = func(f_idx)
            fx = pad + f_idx * (cell_w * 3 + pad)
            c_3x = comp.resize((cell_w * 3, cell_h * 3), Image.NEAREST)
            d_f.rectangle([fx - 2, curr_y - 2, fx + cell_w * 3 + 1, curr_y + cell_h * 3 + 1], fill=(13, 14, 17, 255), outline=(45, 50, 60, 255))
            master_filmstrip.alpha_composite(c_3x, (fx, curr_y))
            # Ground tracking line at baseline y=42 (scaled y = 42 * 3 = 126)
            d_f.line([(fx, curr_y + 42 * 3), (fx + cell_w * 3, curr_y + 42 * 3)], fill=(255, 100, 100, 60))
            # Frame number label
            d_f.text((fx + 4, curr_y + cell_h * 3 - 16), f"F{f_idx}", fill=(120, 130, 150, 255))

        curr_y += cell_h * 3 + pad + 15

    filmstrip_path = os.path.join(out_dir, "task_009_master_animation_filmstrips.png")
    master_filmstrip.save(filmstrip_path)
    print(f"Saved: {filmstrip_path}")

    filmstrip_2x = master_filmstrip.resize((master_filmstrip.size[0] * 2, master_filmstrip.size[1] * 2), Image.NEAREST)
    filmstrip_2x_path = os.path.join(out_dir, "task_009_master_animation_filmstrips_2x.png")
    filmstrip_2x.save(filmstrip_2x_path)
    print(f"Saved: {filmstrip_2x_path}")

if __name__ == "__main__":
    build_suite()
