import os
from PIL import Image
import numpy as np

base_dir = r"E:\course\03_Programming_Data\game_dev\assets\_test\Eris Esra's Character Template 4.2"

for sub in ["16x16", "16x32"]:
    rot_path = os.path.join(base_dir, sub, f"{sub} Rotate-Sheet.png")
    if os.path.exists(rot_path):
        img = Image.open(rot_path)
        print(f"\n================ {sub} ROTATE-SHEET ================")
        print(f"Total size: {img.size}")
        for i in range(8):
            cell = img.crop((i * 48, 0, (i + 1) * 48, 48))
            cb = cell.getbbox()
            print(f"Direction {i}: bbox={cb}, width={cb[2]-cb[0] if cb else 0}, height={cb[3]-cb[1] if cb else 0}")
            
        # Inspect frame 0 (Down/South) pixel details
        f0 = img.crop((0, 0, 48, 48))
        f0_arr = np.array(f0)
        # Find unique colors
        unique_colors = np.unique(f0_arr.reshape(-1, 4), axis=0)
        print(f"Frame 0 unique RGBA colors ({len(unique_colors)}):")
        for c in unique_colors:
            if c[3] > 0:
                print(f"  RGBA: {tuple(c)}  Hex: #{c[0]:02x}{c[1]:02x}{c[2]:02x}")

# Let's inspect Female Adventurer frame 0 as well for direct comparison
adv_path = r"E:\course\03_Programming_Data\game_dev\assets\_test\The Female Adventurer - Free\The Female Adventurer - Free\Idle\Idle_Down.png"
if not os.path.exists(adv_path):
    adv_path = r"E:\course\03_Programming_Data\game_dev\assets\_test\The Female Adventurer - Free\The Female Adventurer - Free\Idle_Down.png"
if not os.path.exists(adv_path):
    # Search for Female Adventurer pngs
    import glob
    matches = glob.glob(r"E:\course\03_Programming_Data\game_dev\assets\_test\The Female Adventurer - Free\**\*.png", recursive=True)
    print("\nFemale Adventurer files found:", matches[:5])
    if matches:
        adv_path = matches[0]

print(f"\nFemale Adventurer sample path: {adv_path}")
if os.path.exists(adv_path):
    adv_img = Image.open(adv_path)
    print(f"Size: {adv_img.size}")
    # Let's crop frame 0
    # From previous audit, frame size is 48x64
    f0_adv = adv_img.crop((0, 0, 48, 64)) if adv_img.size[1] >= 64 else adv_img
    cb_adv = f0_adv.getbbox()
    print(f"Female Adventurer frame 0 bbox: {cb_adv}")
    if cb_adv:
        print(f"Width: {cb_adv[2]-cb_adv[0]}, Height: {cb_adv[3]-cb_adv[1]}")
