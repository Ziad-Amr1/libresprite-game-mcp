import os
import glob
from PIL import Image

male_base = r"E:\course\03_Programming_Data\game_dev\assets\_test\The Male adventurer - Free\The Male adventurer - Free"
female_base = r"E:\course\03_Programming_Data\game_dev\assets\_test\The Female Adventurer - Free"

for title, base in [("MALE", male_base), ("FEMALE", female_base)]:
    print(f"\n=== {title} ADVENTURER ANIMATIONS & SHEETS ===")
    pngs = glob.glob(os.path.join(base, "**", "*.png"), recursive=True)
    for p in sorted(pngs):
        rel = os.path.relpath(p, base)
        if "Dust" not in rel and "frame dimensions" not in rel and "Shadow" not in rel:
            img = Image.open(p)
            print(f"  {rel:40} size={img.size}")
