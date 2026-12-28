import os
from PIL import Image
import numpy as np

eris_path = r"E:\course\03_Programming_Data\game_dev\assets\_test\Eris Esra's Character Template 4.2\16x32\16x32 Rotate-Sheet.png"
img = Image.open(eris_path)

# Direction 0 (Down) and Direction 1 (Right-Down)
for d_idx, d_name in [(0, "Down"), (1, "Right-Down")]:
    cell = img.crop((d_idx * 48, 0, (d_idx + 1) * 48, 48))
    bbox = cell.getbbox()
    print(f"\n=== ERIS ESRA 16x32 {d_name} (Dir {d_idx}) ===")
    print(f"Bbox: {bbox}")
    arr = np.array(cell)
    for y in range(bbox[1], bbox[3]):
        line = ""
        for x in range(bbox[0], bbox[2]):
            a = arr[y, x, 3]
            if a == 0:
                line += "  "
            else:
                r, g, b = arr[y, x, :3]
                if (r, g, b) == (47, 37, 34):
                    line += "##"
                elif (r, g, b) == (185, 179, 161):
                    line += ".."
                elif (r, g, b) == (209, 157, 167):
                    line += "++"
                elif (r, g, b) == (231, 213, 198):
                    line += "oo"
                elif (r, g, b) == (250, 243, 232):
                    line += "@@"
                else:
                    line += "??"
        print(f"y={y:2d}: {line}")
