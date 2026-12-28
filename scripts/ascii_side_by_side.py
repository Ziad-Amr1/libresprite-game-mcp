import os
import numpy as np
from PIL import Image

p_stage2 = r"E:\course\03_Programming_Data\AI\Projects\libresprite\game_assets\evaluations\task_008_reference_reconstruction\prototype_stage2_designed_character.png"
p_ref = r"E:\course\03_Programming_Data\AI\Projects\libresprite\game_assets\evaluations\task_008_reference_reconstruction\prototype_stage3_reference_aligned.png"

im2 = Image.open(p_stage2)
im_ref = Image.open(p_ref)

arr2 = np.array(im2)
arr_ref = np.array(im_ref)

print("=== SIDE-BY-SIDE ASCII COMPARISON (y: 20..47, x: 15..32) ===")
print("  y |       DESIGNED PROTOTYPE       |        REFERENCE ALIGNED        ")
print("----+--------------------------------+---------------------------------")

for y in range(20, 48):
    l2 = ""
    for x in range(15, 33):
        a = arr2[y, x, 3]
        if a < 40:
            l2 += " ."
        else:
            r, g, b = arr2[y, x, :3]
            # Categorize by hue/light
            if r > 180 and g > 180 and b > 180:
                l2 += " @" # Specular white
            elif r > 180 and g < 100:
                l2 += " H" # Hair highlight
            elif r > 100 and g < 70 and b < 90:
                l2 += " h" # Hair body
            elif r < 40 and g < 40 and b < 40:
                l2 += " #" # Dark outline
            elif g > r and g > b:
                l2 += " T" # Tunic green
            elif b > r and b > g:
                l2 += " B" # Blue eye / accent
            elif r > 180 and g > 130:
                l2 += " s" # Skin peach
            elif r > 120 and g > 80 and b > 70:
                l2 += " M" # Metal / armor
            else:
                l2 += " ."
                
    l_ref = ""
    for x in range(15, 33):
        a = arr_ref[y, x, 3]
        if a < 40:
            l_ref += " ."
        else:
            r, g, b = arr_ref[y, x, :3]
            if r > 180 and g > 180 and b > 180:
                l_ref += " @"
            elif r > 180 and g < 100:
                l_ref += " H"
            elif r > 90 and g < 70 and b < 90:
                l_ref += " h"
            elif r < 40 and g < 40 and b < 40:
                l_ref += " #"
            elif g > r and g > b:
                l_ref += " T"
            elif b > r and b > g:
                l_ref += " B"
            elif r > 180 and g > 120:
                l_ref += " s"
            elif r > 100 and g > 90:
                l_ref += " M"
            else:
                l_ref += " ."
                
    print(f" {y:2d} |{l2} |{l_ref}")
