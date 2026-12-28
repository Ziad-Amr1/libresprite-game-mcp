import os
from PIL import Image
import numpy as np

# 1. Eris Esra 16x32
eris_path = r"E:\course\03_Programming_Data\game_dev\assets\_test\Eris Esra's Character Template 4.2\16x32\16x32 Rotate-Sheet.png"
# 2. Female Adventurer
adv_idle_down = r"E:\course\03_Programming_Data\game_dev\assets\_test\The Female Adventurer - Free\Idle\Idle_Down.png"
# 3. Sample Idle
sample_idle = r"E:\course\03_Programming_Data\game_dev\assets\_test\sample(idle_walk)\idle\sprite sheets\idle.png"

print("=== ERIS ESRA 16x32 ROTATE ===")
if os.path.exists(eris_path):
    img = Image.open(eris_path)
    # Frame 0 is Down
    f0 = img.crop((0, 0, 48, 48))
    bbox = f0.getbbox()
    print(f"Frame 0 (Down) bbox in 48x48: {bbox}")
    crop0 = f0.crop(bbox)
    print(f"Active dimensions: {crop0.size[0]}w x {crop0.size[1]}h")
    # Print ascii representation of the template
    arr = np.array(f0)
    for y in range(bbox[1], bbox[3]):
        line = ""
        for x in range(bbox[0], bbox[2]):
            a = arr[y, x, 3]
            if a == 0:
                line += "  "
            else:
                r, g, b = arr[y, x, :3]
                # Map colors
                if (r, g, b) == (47, 37, 34): # outline / dark
                    line += "##"
                elif (r, g, b) == (185, 179, 161): # shadow
                    line += ".."
                elif (r, g, b) == (209, 157, 167): # blush / accent
                    line += "++"
                elif (r, g, b) == (231, 213, 198): # skin mid
                    line += "oo"
                elif (r, g, b) == (250, 243, 232): # highlight
                    line += "@@"
                else:
                    line += "!!"
        print(f"y={y:2d}: {line}")

print("\n=== FEMALE ADVENTURER IDLE DOWN ===")
if os.path.exists(adv_idle_down):
    img_adv = Image.open(adv_idle_down)
    print(f"Total size: {img_adv.size}")
    # How many frames?
    # Total width / 48?
    frames = img_adv.size[0] // 48
    print(f"Frames: {frames} (frame size: 48x{img_adv.size[1]})")
    f0_adv = img_adv.crop((0, 0, 48, img_adv.size[1]))
    bbox_adv = f0_adv.getbbox()
    print(f"Frame 0 bbox: {bbox_adv}")
    if bbox_adv:
        crop_adv = f0_adv.crop(bbox_adv)
        print(f"Active dimensions: {crop_adv.size[0]}w x {crop_adv.size[1]}h")
        print(f"Baseline y: {bbox_adv[3]}")

print("\n=== SAMPLE(IDLE_WALK) IDLE ===")
if os.path.exists(sample_idle):
    img_samp = Image.open(sample_idle)
    print(f"Total size: {img_samp.size}")
    # Inspect dimensions
    # sample idle might have multiple rows or frames
    # Let's inspect
    print(f"Sample mode: {img_samp.mode}")
    bbox_samp = img_samp.getbbox()
    print(f"Sample bbox: {bbox_samp}")
