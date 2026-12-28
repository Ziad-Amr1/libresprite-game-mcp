import numpy as np
from PIL import Image

def dissect_reference_walk_cycle(path, name):
    print(f"\n=======================================================")
    print(f"DEEP REFERENCE WALK ANALYSIS: {name}")
    print(f"Path: {path}")
    print(f"=======================================================")
    im = Image.open(path).convert("RGBA")
    arr = np.array(im)
    
    # Let's inspect the legs and feet for each frame (y: 36..44, x: 18..30)
    for f_idx in range(8):
        f = arr[:, f_idx*48:(f_idx+1)*48, :]
        print(f"\n--- FRAME {f_idx} ---")
        for y in range(36, 44):
            line = ""
            for x in range(18, 31):
                p = f[y, x]
                if p[3] == 0:
                    line += "  "
                elif np.all(p[:3] == [0, 0, 0]):
                    line += "##"
                else:
                    # check if leg color or background
                    # print shorthand
                    line += ".."
            print(f"y={y:2d}: {line}")

dissect_reference_walk_cycle(r"E:\course\03_Programming_Data\game_dev\assets\_test\The Female Adventurer - Free\Walk\walk_Down.png", "Female Walk Ref")
dissect_reference_walk_cycle(r"E:\course\03_Programming_Data\game_dev\assets\_test\The Male adventurer - Free\The Male adventurer - Free\Walk\walk_down.png", "Male Walk Ref")
