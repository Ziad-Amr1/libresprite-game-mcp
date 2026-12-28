import numpy as np
from PIL import Image

def inspect_walk_arm_pixels(name, path, fw=48, fh=64):
    print(f"\n=== INSPECT WALK ARMS: {name} ===")
    arr = np.array(Image.open(path).convert("RGBA"))
    frames = [arr[:, i*fw:(i+1)*fw, :] for i in range(8)]
    f0 = frames[0]
    for i in range(1, 8):
        fi = frames[i]
        # left arm: y=32..37, x=18..21
        l_diff = np.sum(np.any(fi[32:38, 18:22] != f0[32:38, 18:22], axis=-1))
        # right arm: y=32..37, x=27..31
        r_diff = np.sum(np.any(fi[32:38, 27:32] != f0[32:38, 27:32], axis=-1))
        # head: y=18..31, x=18..31
        h_diff = np.sum(np.any(fi[18:32, 18:32] != f0[18:32, 18:32], axis=-1))
        print(f"Frame {i} vs Frame 0 -> L_Arm Diff: {l_diff:2d} px, R_Arm Diff: {r_diff:2d} px, Head/Hair Diff: {h_diff:2d} px")

inspect_walk_arm_pixels("Female Walk", r"E:\course\03_Programming_Data\game_dev\assets\_test\The Female Adventurer - Free\Walk\walk_Down.png")
inspect_walk_arm_pixels("Male Walk", r"E:\course\03_Programming_Data\game_dev\assets\_test\The Male adventurer - Free\The Male adventurer - Free\Walk\walk_down.png")
