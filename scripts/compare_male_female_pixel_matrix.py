import os
from PIL import Image
import numpy as np

male_idle_down = r"E:\course\03_Programming_Data\game_dev\assets\_test\The Male adventurer - Free\The Male adventurer - Free\Idle\idle_Down.png"
female_idle_down = r"E:\course\03_Programming_Data\game_dev\assets\_test\The Female Adventurer - Free\Idle\Idle_Down.png"

im_m = Image.open(male_idle_down).crop((0, 0, 48, 64))
im_f = Image.open(female_idle_down).crop((0, 0, 48, 64))

arr_m = np.array(im_m)
arr_f = np.array(im_f)

print("=== MALE VS FEMALE ADVENTURER EXACT PIXEL MATRIX ===")
print("  y |                 MALE ADVENTURER (x: 18..31)                  |                FEMALE ADVENTURER (x: 18..31)                ")
print("----+--------------------------------------------------------------+--------------------------------------------------------------")

for y in range(16, 44):
    row_m = []
    for x in range(18, 32):
        a = arr_m[y, x, 3]
        if a == 0:
            row_m.append("  ..  ")
        else:
            r, g, b = arr_m[y, x, :3]
            row_m.append(f"#{r:02x}{g:02x}{b:02x}")
            
    row_f = []
    for x in range(18, 32):
        a = arr_f[y, x, 3]
        if a == 0:
            row_f.append("  ..  ")
        else:
            r, g, b = arr_f[y, x, :3]
            row_f.append(f"#{r:02x}{g:02x}{b:02x}")
            
    print(f" {y:2d} | {' '.join(row_m)} | {' '.join(row_f)}")
