from PIL import Image
import numpy as np

def inspect_visual_slices(path, out_prefix):
    im = Image.open(path).convert("RGBA")
    w, h = im.size
    num_frames = w // 48
    print(f"{out_prefix}: {w}x{h}, {num_frames} frames")
    
    # Let's save a contact sheet with each frame labeled and scaled 4x
    scale = 4
    canvas = Image.new("RGBA", (num_frames * 48 * scale, 64 * scale), (40, 40, 45, 255))
    for i in range(num_frames):
        frame = im.crop((i * 48, 0, (i + 1) * 48, 64))
        frame_4x = frame.resize((48 * scale, 64 * scale), Image.Resampling.NEAREST)
        canvas.paste(frame_4x, (i * 48 * scale, 0), frame_4x)
    canvas.save(f"game_assets/evaluations/task_010_{out_prefix}_reference_frames_4x.png")
    print(f"Saved game_assets/evaluations/task_010_{out_prefix}_reference_frames_4x.png")

import os
os.makedirs("game_assets/evaluations", exist_ok=True)
inspect_visual_slices(r"E:\course\03_Programming_Data\game_dev\assets\_test\The Female Adventurer - Free\Idle\Idle_Down.png", "female_idle")
inspect_visual_slices(r"E:\course\03_Programming_Data\game_dev\assets\_test\The Male adventurer - Free\The Male adventurer - Free\Idle\idle_down.png", "male_idle")
inspect_visual_slices(r"E:\course\03_Programming_Data\game_dev\assets\_test\The Female Adventurer - Free\Walk\walk_Down.png", "female_walk")
inspect_visual_slices(r"E:\course\03_Programming_Data\game_dev\assets\_test\The Male adventurer - Free\The Male adventurer - Free\Walk\walk_down.png", "male_walk")
