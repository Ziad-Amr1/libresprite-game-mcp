import os
from PIL import Image
import numpy as np

sample_idle = r"E:\course\03_Programming_Data\game_dev\assets\_test\sample(idle_walk)\idle\sprite sheets\idle.png"
if os.path.exists(sample_idle):
    img = Image.open(sample_idle)
    print(f"Sample size: {img.size}")
    # 460 x 55. What are the frames?
    # Let's find columns
    arr = np.array(img)
    alpha = arr[:, :, 3]
    # Check vertical projection of alpha to detect frame boundaries
    v_proj = np.sum(alpha > 0, axis=0)
    # Print where v_proj > 0 transitions
    gaps = np.where(v_proj == 0)[0]
    print(f"Zero-alpha vertical columns count: {len(gaps)}")
    # Let's inspect unique non-zero blocks
    in_sprite = False
    sprites = []
    start = 0
    for x in range(img.size[0]):
        has_pix = v_proj[x] > 0
        if has_pix and not in_sprite:
            in_sprite = True
            start = x
        elif not has_pix and in_sprite:
            in_sprite = False
            sprites.append((start, x))
    if in_sprite:
        sprites.append((start, img.size[0]))
    print(f"Found {len(sprites)} sprite spans across width: {sprites}")
    for i, (sx, ex) in enumerate(sprites[:6]):
        cell = img.crop((sx, 0, ex, img.size[1]))
        cb = cell.getbbox()
        print(f"Sprite {i} span [{sx}:{ex}]: bbox={cb}, size=({cb[2]-cb[0]}x{cb[3]-cb[1]})")

# Also print the exact pixel matrix of Female Adventurer Idle Down Frame 0
adv_idle_down = r"E:\course\03_Programming_Data\game_dev\assets\_test\The Female Adventurer - Free\Idle\Idle_Down.png"
if os.path.exists(adv_idle_down):
    adv_img = Image.open(adv_idle_down)
    f0 = adv_img.crop((0, 0, 48, 64))
    bbox = f0.getbbox()
    print(f"\n=== EXACT FEMALE ADVENTURER IDLE DOWN FRAME 0 MATRIX ===")
    print(f"Bbox: {bbox}")
    arr_adv = np.array(f0)
    # Collect all unique colors in Female Adventurer
    unique_adv = np.unique(arr_adv.reshape(-1, 4), axis=0)
    print(f"Unique colors in Female Adv frame 0: {len(unique_adv)}")
    for y in range(bbox[1], bbox[3]):
        hex_row = []
        for x in range(bbox[0], bbox[2]):
            a = arr_adv[y, x, 3]
            if a == 0:
                hex_row.append("  ..  ")
            else:
                r, g, b = arr_adv[y, x, :3]
                hex_row.append(f"#{r:02x}{g:02x}{b:02x}")
        print(f"y={y:2d}: {' '.join(hex_row)}")
