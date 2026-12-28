import numpy as np
from PIL import Image

def dissect_reference_walk_arms(path, name):
    print(f"\n=======================================================")
    print(f"DEEP REFERENCE WALK ARMS ANALYSIS: {name}")
    print(f"=======================================================")
    arr = np.array(Image.open(path).convert("RGBA"))
    
    for f_idx in range(8):
        f = arr[:, f_idx*48:(f_idx+1)*48, :]
        print(f"\n--- FRAME {f_idx} (Arm Rows y=32..38) ---")
        for y in range(32, 38):
            l_arm = ""
            for x in range(18, 22):
                p = f[y, x]
                l_arm += "  " if p[3] == 0 else ("##" if np.all(p[:3] == [0,0,0]) else "..")
            r_arm = ""
            for x in range(27, 31):
                p = f[y, x]
                r_arm += "  " if p[3] == 0 else ("##" if np.all(p[:3] == [0,0,0]) else "..")
            print(f"y={y:2d}: L_Arm=[{l_arm}] | R_Arm=[{r_arm}]")

dissect_reference_walk_arms(r"E:\course\03_Programming_Data\game_dev\assets\_test\The Female Adventurer - Free\Walk\walk_Down.png", "Female Walk Ref")
dissect_reference_walk_arms(r"E:\course\03_Programming_Data\game_dev\assets\_test\The Male adventurer - Free\The Male adventurer - Free\Walk\walk_down.png", "Male Walk Ref")
