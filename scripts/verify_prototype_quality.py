import os
import numpy as np
from PIL import Image

p_stage2 = r"E:\course\03_Programming_Data\AI\Projects\libresprite\game_assets\evaluations\task_008_reference_reconstruction\prototype_stage2_designed_character.png"
p_ref = r"E:\course\03_Programming_Data\AI\Projects\libresprite\game_assets\evaluations\task_008_reference_reconstruction\prototype_stage3_reference_aligned.png"
p_template = r"E:\course\03_Programming_Data\AI\Projects\libresprite\game_assets\evaluations\task_008_reference_reconstruction\prototype_stage1_template_raw.png"

for name, path in [("Template Raw", p_template), ("Designed Prototype", p_stage2), ("Reference Aligned", p_ref)]:
    img = Image.open(path)
    bbox = img.getbbox()
    arr = np.array(img)
    # Count visible pixels
    vis_count = np.sum(arr[:, :, 3] > 40)
    # Unique colors
    unq = np.unique(arr.reshape(-1, 4), axis=0)
    vis_unq = [c for c in unq if c[3] > 40]
    print(f"\n=== {name} ===")
    print(f"Bbox: {bbox}")
    print(f"Active dimensions: {bbox[2]-bbox[0]}w x {bbox[3]-bbox[1]}h")
    print(f"Total non-transparent pixels: {vis_count}")
    print(f"Unique visible colors: {len(vis_unq)}")
