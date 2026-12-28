import os
from PIL import Image
import numpy as np

sample_idle = r"E:\course\03_Programming_Data\game_dev\assets\_test\sample(idle_walk)\idle\sprite sheets\idle.png"
if os.path.exists(sample_idle):
    img = Image.open(sample_idle)
    # Let's inspect the first frame (Down) of sample idle
    # Sprite 1 span was [92:134], size 42x53
    # Let's crop sprite 1
    s1 = img.crop((92, 0, 134, 55))
    s1_bbox = s1.getbbox()
    print(f"Sample Sprite 1 bbox: {s1_bbox}")
    c1 = s1.crop(s1_bbox)
    print(f"Sample Sprite 1 active size: {c1.size}")
    
    # Let's check colors in sample
    arr = np.array(c1)
    unq = np.unique(arr.reshape(-1, 4), axis=0)
    print(f"Unique colors in sample sprite 1: {len(unq)}")
    for c in unq:
        if c[3] > 0:
            print(f"  #{c[0]:02x}{c[1]:02x}{c[2]:02x} (A={c[3]})")
