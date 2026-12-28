import os
from PIL import Image
import numpy as np

base_dir = r"E:\course\03_Programming_Data\AI\Projects\libresprite\game_assets\evaluations\task_009_character_poses_and_animations"
frames_dir = os.path.join(base_dir, "frames")

print("=== VERIFYING TASK 009 ANIMATIONS & POSES ===")

# 1. Poses
for p in ["pose_female_relaxed_standing.png", "pose_female_ready_stance.png", "pose_female_vigilant_scout.png",
          "pose_male_rogue_idle.png", "pose_male_duelist_stance.png", "pose_male_alert_stalking.png"]:
    img = Image.open(os.path.join(base_dir, p))
    bbox = img.getbbox()
    print(f"Pose {p:32} size={img.size} bbox={bbox}")

# 2. Sheets
for s in ["female_idle_sheet.png", "female_walk_sheet.png", "male_idle_sheet.png", "male_walk_sheet.png"]:
    img = Image.open(os.path.join(base_dir, s))
    print(f"Sheet {s:25} size={img.size} mode={img.mode}")

# 3. GIFs
for g in ["female_idle.gif", "female_idle_4x.gif", "female_walk.gif", "female_walk_4x.gif",
          "male_idle.gif", "male_idle_4x.gif", "male_walk.gif", "male_walk_4x.gif"]:
    img = Image.open(os.path.join(base_dir, g))
    frames = []
    try:
        while True:
            frames.append(img.copy())
            img.seek(len(frames))
    except EOFError:
        pass
    print(f"GIF {g:22} frames={len(frames)} size={frames[0].size}")

# 4. Check frames ground contact lines
for anim in ["female_idle", "female_walk", "male_idle", "male_walk"]:
    print(f"\n--- {anim.upper()} FRAMES BOUNDS ---")
    for f in range(8):
        f_path = os.path.join(frames_dir, f"{anim}_frame_{f}.png")
        img = Image.open(f_path)
        bbox = img.getbbox()
        print(f"  Frame {f}: bbox={bbox}, top={bbox[1]}, bottom={bbox[3]}")
