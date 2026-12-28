import numpy as np
from PIL import Image

def inspect_frame_details(name, path, fw=48, fh=64):
    im = Image.open(path).convert("RGBA")
    arr = np.array(im)
    print(f"\n==================== {name} ====================")
    for i in range(8):
        f = arr[:, i*fw:(i+1)*fw, :]
        # Check center of mass of opaque pixels
        alpha = f[:, :, 3]
        ys, xs = np.where(alpha > 0)
        mean_y = np.mean(ys)
        mean_x = np.mean(xs)
        min_y, max_y = np.min(ys), np.max(ys)
        min_x, max_x = np.min(xs), np.max(xs)
        print(f"Frame {i}: center=({mean_x:.2f}, {mean_y:.2f}), x=[{min_x:2d}..{max_x:2d}], y=[{min_y:2d}..{max_y:2d}]")

inspect_frame_details("Female Idle", r"E:\course\03_Programming_Data\game_dev\assets\_test\The Female Adventurer - Free\Idle\Idle_Down.png")
inspect_frame_details("Male Idle", r"E:\course\03_Programming_Data\game_dev\assets\_test\The Male adventurer - Free\The Male adventurer - Free\Idle\idle_down.png")
inspect_frame_details("Female Walk", r"E:\course\03_Programming_Data\game_dev\assets\_test\The Female Adventurer - Free\Walk\walk_Down.png")
inspect_frame_details("Male Walk", r"E:\course\03_Programming_Data\game_dev\assets\_test\The Male adventurer - Free\The Male adventurer - Free\Walk\walk_down.png")
