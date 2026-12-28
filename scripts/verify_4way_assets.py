import os
from PIL import Image
import numpy as np

out_dir = r"E:\course\03_Programming_Data\AI\Projects\libresprite\game_assets\evaluations\task_008_reference_reconstruction"

assets = [
    ("Male Reference", "adventurer_family_male_reference.png"),
    ("Male Prototype", "adventurer_family_male_prototype.png"),
    ("Female Reference", "adventurer_family_female_reference.png"),
    ("Female Prototype", "adventurer_family_female_prototype.png"),
]

for name, fname in assets:
    p = os.path.join(out_dir, fname)
    img = Image.open(p)
    bbox = img.getbbox()
    arr = np.array(img)
    vis_count = np.sum(arr[:, :, 3] > 40)
    unq = np.unique(arr.reshape(-1, 4), axis=0)
    vis_unq = [c for c in unq if c[3] > 40]
    print(f"\n=== {name} ===")
    print(f"Bbox: {bbox} -> {bbox[2]-bbox[0]}w x {bbox[3]-bbox[1]}h")
    print(f"Total non-transparent pixels: {vis_count}")
    print(f"Unique visible colors: {len(vis_unq)}")
