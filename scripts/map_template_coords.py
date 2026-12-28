import os
from PIL import Image
import numpy as np

# Load Eris Esra 16x32 Rotate Sheet Frame 0 (Down)
eris_sheet = Image.open(r"E:\course\03_Programming_Data\game_dev\assets\_test\Eris Esra's Character Template 4.2\16x32\16x32 Rotate-Sheet.png")
template_down = eris_sheet.crop((0, 0, 48, 48))

# Load Female Adventurer Idle Down Frame 0
adv_sheet = Image.open(r"E:\course\03_Programming_Data\game_dev\assets\_test\The Female Adventurer - Free\Idle\Idle_Down.png")
adv_down = adv_sheet.crop((0, 0, 48, 64))

# Let's inspect active regions:
t_bbox = template_down.getbbox()
a_bbox = adv_down.getbbox()
print(f"Template bbox: {t_bbox} -> size: {t_bbox[2]-t_bbox[0]}w x {t_bbox[3]-t_bbox[1]}h")
print(f"Female Adv bbox: {a_bbox} -> size: {a_bbox[2]-a_bbox[0]}w x {a_bbox[3]-a_bbox[1]}h")

# Print the template coordinate rows from y=20 to y=48
arr_t = np.array(template_down)
print("\n--- TEMPLATE DETAILED COORDINATES (x: 14 to 34) ---")
header = "    " + "".join([f"{x%10}" for x in range(14, 34)])
print(header)
for y in range(22, 48):
    row_chars = []
    for x in range(14, 34):
        a = arr_t[y, x, 3]
        if a == 0:
            row_chars.append(" ")
        else:
            r, g, b = arr_t[y, x, :3]
            if (r, g, b) == (47, 37, 34):
                row_chars.append("#") # outline
            elif (r, g, b) == (185, 179, 161):
                row_chars.append(".") # shadow
            elif (r, g, b) == (209, 157, 167):
                row_chars.append("+") # blush
            elif (r, g, b) == (231, 213, 198):
                row_chars.append("o") # skin mid
            elif (r, g, b) == (250, 243, 232):
                row_chars.append("@") # skin light
            else:
                row_chars.append("?")
    print(f"y={y:2d}: {''.join(row_chars)}")
