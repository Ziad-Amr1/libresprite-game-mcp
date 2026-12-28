import numpy as np
from PIL import Image

def inspect_pixel_changes(name, path, num_frames=8, fw=48, fh=64):
    print(f"\n=======================================================")
    print(f"DETAILED PIXEL DELTAS: {name}")
    print(f"=======================================================")
    img = Image.open(path).convert("RGBA")
    arr = np.array(img)
    
    # Extract frames
    frames = [arr[:, i*fw : (i+1)*fw, :] for i in range(num_frames)]
    
    # Compare each frame to Frame 0 row by row
    f0 = frames[0]
    for i in range(1, num_frames):
        fi = frames[i]
        diff_mask = np.any(fi != f0, axis=-1)
        print(f"\n--- Frame {i} vs Frame 0 (Total changed pixels: {np.sum(diff_mask)}) ---")
        for y in range(fh):
            row_diff = diff_mask[y, :]
            if np.any(row_diff):
                cols = np.where(row_diff)[0]
                # print row summary
                print(f"  y={y:2d}: {len(cols):2d} px changed at x={list(cols)}")

inspect_pixel_changes(
    "Female Idle Down",
    r"E:\course\03_Programming_Data\game_dev\assets\_test\The Female Adventurer - Free\Idle\Idle_Down.png"
)

inspect_pixel_changes(
    "Male Idle Down",
    r"E:\course\03_Programming_Data\game_dev\assets\_test\The Male adventurer - Free\The Male adventurer - Free\Idle\idle_down.png"
)
