import os
from PIL import Image
import numpy as np

paths = {
    "Female_Idle_Down": r"E:\course\03_Programming_Data\game_dev\assets\_test\The Female Adventurer - Free\Idle\Idle_Down.png",
    "Male_Idle_Down": r"E:\course\03_Programming_Data\game_dev\assets\_test\The Male adventurer - Free\The Male adventurer - Free\Idle\idle_down.png",
    "Female_Walk_Down": r"E:\course\03_Programming_Data\game_dev\assets\_test\The Female Adventurer - Free\Walk\walk_Down.png",
    "Male_Walk_Down": r"E:\course\03_Programming_Data\game_dev\assets\_test\The Male adventurer - Free\The Male adventurer - Free\Walk\walk_down.png",
    "Sample_Idle": r"E:\course\03_Programming_Data\game_dev\assets\_test\sample(idle_walk)\idle\sprite sheets\idle.png",
    "Sample_Walk": r"E:\course\03_Programming_Data\game_dev\assets\_test\sample(idle_walk)\walk\sprite sheets\walk.png",
}

for name, p in paths.items():
    if os.path.exists(p):
        im = Image.open(p)
        print(f"{name:20}: size={im.size}, mode={im.mode}")
    else:
        print(f"{name:20}: FILE NOT FOUND: {p}")
