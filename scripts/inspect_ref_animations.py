import os
from PIL import Image
import numpy as np

male_idle = r"E:\course\03_Programming_Data\game_dev\assets\_test\The Male adventurer - Free\The Male adventurer - Free\Idle\idle_Down.png"
male_walk = r"E:\course\03_Programming_Data\game_dev\assets\_test\The Male adventurer - Free\The Male adventurer - Free\Walk\walk_down.png"

female_idle = r"E:\course\03_Programming_Data\game_dev\assets\_test\The Female Adventurer - Free\Idle\Idle_Down.png"
female_walk = r"E:\course\03_Programming_Data\game_dev\assets\_test\The Female Adventurer - Free\Walk\walk_Down.png"

for title, path in [("MALE IDLE", male_idle), ("MALE WALK", male_walk), ("FEMALE IDLE", female_idle), ("FEMALE WALK", female_walk)]:
    img = Image.open(path)
    fw = 48
    fh = 64
    n_frames = img.size[0] // fw
    print(f"\n=== {title} (Size: {img.size}, Frames: {n_frames}) ===")
    for f in range(n_frames):
        frame = img.crop((f * fw, 0, (f + 1) * fw, fh))
        bbox = frame.getbbox()
        arr = np.array(frame)
        vis = np.sum(arr[:, :, 3] > 40)
        # Find lowest foot pixels (baseline)
        if bbox:
            print(f"  Frame {f}: bbox={bbox}, w={bbox[2]-bbox[0]}, h={bbox[3]-bbox[1]}, top_y={bbox[1]}, bottom_y={bbox[3]}, pixels={vis}")
