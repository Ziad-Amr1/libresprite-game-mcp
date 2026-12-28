import os
from PIL import Image
import numpy as np

out_dir = r"E:\course\03_Programming_Data\AI\Projects\libresprite\game_assets\evaluations\task_008_new_character_designs"

files = [
    ("1. Male Reference", "ref_original_male_adventurer.png"),
    ("2. Female Reference", "ref_original_female_adventurer.png"),
    ("3. Character A (Blonde Female Sprite)", "character_a_blonde_female_sprite.png"),
    ("3. Character A (Blonde Female Composite)", "character_a_blonde_female_composite.png"),
    ("4. Character B (Black-Haired Male Sprite)", "character_b_black_male_sprite.png"),
    ("4. Character B (Black-Haired Male Composite)", "character_b_black_male_composite.png"),
]

for title, fname in files:
    p = os.path.join(out_dir, fname)
    img = Image.open(p)
    bbox = img.getbbox()
    arr = np.array(img)
    vis_count = np.sum(arr[:, :, 3] > 40)
    unq = np.unique(arr.reshape(-1, 4), axis=0)
    vis_unq = [c for c in unq if c[3] > 40]
    print(f"\n=== {title} ===")
    print(f"Bbox: {bbox} -> {bbox[2]-bbox[0]}w x {bbox[3]-bbox[1]}h")
    print(f"Total non-transparent pixels: {vis_count}")
    print(f"Unique visible colors: {len(vis_unq)}")
