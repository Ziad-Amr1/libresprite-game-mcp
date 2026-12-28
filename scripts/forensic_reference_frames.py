import os
from PIL import Image
import numpy as np

def analyze_sheet(name, path, num_frames=8, fw=48, fh=64):
    print(f"\n=======================================================")
    print(f"FORENSIC ANALYSIS: {name}")
    print(f"Path: {path}")
    print(f"=======================================================")
    
    img = Image.open(path).convert("RGBA")
    arr = np.array(img)
    
    frames = []
    bboxes = []
    pixel_counts = []
    
    for i in range(num_frames):
        f = arr[:, i*fw : (i+1)*fw, :]
        frames.append(f)
        alpha = f[:, :, 3]
        ys, xs = np.where(alpha > 0)
        if len(ys) > 0:
            bbox = (np.min(xs), np.min(ys), np.max(xs), np.max(ys))
            cnt = len(ys)
        else:
            bbox = (0, 0, 0, 0)
            cnt = 0
        bboxes.append(bbox)
        pixel_counts.append(cnt)
        print(f"Frame {i}: bbox x=[{bbox[0]:2d}..{bbox[2]:2d}] y=[{bbox[1]:2d}..{bbox[3]:2d}] (w={bbox[2]-bbox[0]+1:2d}, h={bbox[3]-bbox[1]+1:2d}), opaque_px={cnt}")

    # Compare consecutive frames and to Frame 0
    f0 = frames[0]
    print("\n--- DIFF RELATIVE TO FRAME 0 ---")
    for i in range(num_frames):
        fi = frames[i]
        diff = np.any(fi != f0, axis=-1)
        diff_ys, diff_xs = np.where(diff)
        if len(diff_ys) == 0:
            print(f"Frame {i} vs Frame 0: IDENTICAL (0 pixels different)")
        else:
            print(f"Frame {i} vs Frame 0: {len(diff_ys):3d} pixels diff | y range: [{np.min(diff_ys):2d}..{np.max(diff_ys):2d}], x range: [{np.min(diff_xs):2d}..{np.max(diff_xs):2d}]")
            # Break down by body regions:
            # y 0..25: hair top / head
            # y 26..31: face
            # y 32..37: torso / shoulders / chest
            # y 38..42: hips / belt / upper legs
            # y 43..47: boots / feet
            r_head = np.sum((diff_ys >= 16) & (diff_ys <= 31))
            r_torso = np.sum((diff_ys >= 32) & (diff_ys <= 37))
            r_legs = np.sum((diff_ys >= 38) & (diff_ys <= 47))
            print(f"         Region diffs -> Head/Face/Hair: {r_head:2d} px | Torso/Arms: {r_torso:2d} px | Legs/Boots: {r_legs:2d} px")

    print("\n--- DIFF BETWEEN CONSECUTIVE FRAMES ---")
    for i in range(num_frames):
        prev = frames[(i - 1) % num_frames]
        curr = frames[i]
        diff = np.any(curr != prev, axis=-1)
        diff_ys, diff_xs = np.where(diff)
        print(f"Frame {i} vs Frame {(i-1)%num_frames}: {len(diff_ys):3d} px diff | y: [{np.min(diff_ys) if len(diff_ys) else 0:2d}..{np.max(diff_ys) if len(diff_ys) else 0:2d}]")

analyze_sheet(
    "Female Idle Down",
    r"E:\course\03_Programming_Data\game_dev\assets\_test\The Female Adventurer - Free\Idle\Idle_Down.png"
)

analyze_sheet(
    "Male Idle Down",
    r"E:\course\03_Programming_Data\game_dev\assets\_test\The Male adventurer - Free\The Male adventurer - Free\Idle\idle_down.png"
)

analyze_sheet(
    "Female Walk Down",
    r"E:\course\03_Programming_Data\game_dev\assets\_test\The Female Adventurer - Free\Walk\walk_Down.png"
)

analyze_sheet(
    "Male Walk Down",
    r"E:\course\03_Programming_Data\game_dev\assets\_test\The Male adventurer - Free\The Male adventurer - Free\Walk\walk_down.png"
)
