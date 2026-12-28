import numpy as np
from PIL import Image

def inspect_idle_frame3(name, path, fw=48, fh=64):
    print(f"\n=== INSPECT IDLE FRAME 3: {name} ===")
    arr = np.array(Image.open(path).convert("RGBA"))
    f0 = arr[:, 0:fw, :]
    f3 = arr[:, 3*fw:4*fw, :]
    
    diff = np.any(f0 != f3, axis=-1)
    diff_ys, diff_xs = np.where(diff)
    print(f"Total diff pixels: {len(diff_ys)}")
    for y in sorted(set(diff_ys)):
        cols = diff_xs[diff_ys == y]
        print(f"y={y:2d}: cols={list(cols)}")
        for x in cols:
            p0 = f0[y, x]
            p3 = f3[y, x]
            print(f"   (x={x:2d}, y={y:2d}): F0={p0[:3]} -> F3={p3[:3]}")

inspect_idle_frame3("Female Idle", r"E:\course\03_Programming_Data\game_dev\assets\_test\The Female Adventurer - Free\Idle\Idle_Down.png")
