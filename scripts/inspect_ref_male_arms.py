import numpy as np
from PIL import Image

def inspect_ref_arms(path, name):
    print(f"\n==================== {name} ARM INSPECTION ====================")
    arr = np.array(Image.open(path).convert("RGBA"))
    f0 = arr[:, 0:48, :]
    for y in range(31, 40):
        row = f0[y, :, 3]
        xs = np.where(row > 0)[0]
        if len(xs) > 0:
            print(f"y={y:2d}: x range [{min(xs):2d}..{max(xs):2d}] (width={max(xs)-min(xs)+1:2d})")
            for x in xs:
                # check if skin color or clothing
                rgb = f0[y, x, :3]
                print(f"   (x={x:2d}, y={y:2d}): rgb={list(rgb)}")

inspect_ref_arms(r"E:\course\03_Programming_Data\game_dev\assets\_test\The Male adventurer - Free\The Male adventurer - Free\Idle\idle_down.png", "Original Male Reference")
inspect_ref_arms(r"E:\course\03_Programming_Data\game_dev\assets\_test\The Female Adventurer - Free\Idle\Idle_Down.png", "Original Female Reference")
