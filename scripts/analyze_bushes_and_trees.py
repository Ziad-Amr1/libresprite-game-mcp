"""
Inspect Zone B (Bushes) and Zone A (Trees) in TX Plant.png.
Analyzes:
- Multi-tile construction (how do bushes/trees span 32x32 tiles?).
- Foliage cluster "pillows" / lobes.
- Leaf stippling vs cluster shading.
- Trunk and branch anatomy: wood color ramps, bark texture, root spread.
- Cast shadows under foliage canopies.
"""

from pathlib import Path
from PIL import Image
from collections import Counter

def get_luminance(rgb):
    return int(0.299 * rgb[0] + 0.587 * rgb[1] + 0.114 * rgb[2])

def analyze_bushes_and_trees():
    img_path = Path("game_assets/references/test_pack/Texture/TX Plant.png")
    img = Image.open(img_path).convert("RGBA")

    # 1. Bushes in Zone B
    # Let's inspect bush_large_1 (cols 7-8, rows 5-7, size 64x96)
    # and bush_med_1 (cols 5-6, rows 5-7, size 64x96)
    # and bush_small_1 (col 1, row 6, size 32x64)
    print("=== ZONE B: BUSHES INSPECTION ===")
    
    bush_crops = [
        ("bush_small_1", (32, 160, 64, 224)),
        ("bush_small_2", (96, 160, 128, 224)),
        ("bush_med_1", (160, 160, 224, 256)),
        ("bush_large_1", (224, 160, 288, 256)),
        ("bush_large_2", (288, 160, 352, 256)),
        ("bush_large_3", (352, 160, 416, 256)),
    ]

    for name, box in bush_crops:
        crop = img.crop(box)
        pixels = [p[:3] for p in crop.getdata() if p[3] > 0]
        c = Counter(pixels)
        top5 = c.most_common(5)
        top5_str = ", ".join(f"#{rgb[0]:02x}{rgb[1]:02x}{rgb[2]:02x} (Y={get_luminance(rgb)}, {cnt}px)" for rgb, cnt in top5)
        
        # Bounding box of non-zero pixels
        xs = [x for y in range(crop.height) for x in range(crop.width) if crop.getpixel((x, y))[3] > 0]
        ys = [y for y in range(crop.height) for x in range(crop.width) if crop.getpixel((x, y))[3] > 0]
        min_x, max_x = min(xs), max(xs)
        min_y, max_y = min(ys), max(ys)
        
        print(f"\n{name}: Crop {box}, Active BBox: ({min_x},{min_y}) to ({max_x},{max_y}) [{max_x-min_x+1}x{max_y-min_y+1}], Opaque: {len(pixels)} px")
        print(f"  Top 5 Colors: {top5_str}")

    # 2. Zone A: Trees
    # Tree 1: cols 0-4, rows 0-4 (0, 0, 160, 160)
    # Tree 2: cols 5-8, rows 0-4 (160, 0, 288, 160)
    # Tree 3: cols 9-12, rows 0-4 (288, 0, 416, 160)
    print("\n=== ZONE A: TREES INSPECTION ===")
    tree_crops = [
        ("tree_oak_broad", (0, 0, 160, 160)),
        ("tree_round_lush", (160, 0, 288, 160)),
        ("tree_tall_slender", (288, 0, 416, 160)),
    ]
    for name, box in tree_crops:
        crop = img.crop(box)
        pixels = [p[:3] for p in crop.getdata() if p[3] > 0]
        c = Counter(pixels)
        top5 = c.most_common(5)
        top5_str = ", ".join(f"#{rgb[0]:02x}{rgb[1]:02x}{rgb[2]:02x} (Y={get_luminance(rgb)}, {cnt}px)" for rgb, cnt in top5)
        
        # Non-zero bounds
        xs = [x for y in range(crop.height) for x in range(crop.width) if crop.getpixel((x, y))[3] > 0]
        ys = [y for y in range(crop.height) for x in range(crop.width) if crop.getpixel((x, y))[3] > 0]
        min_x, max_x = min(xs), max(xs)
        min_y, max_y = min(ys), max(ys)

        # Separate trunk from canopy
        # In Row 4 (y >= 128), we have trunk pixels
        trunk_pixels = [crop.getpixel((x, y))[:3] for y in range(128, crop.height) for x in range(crop.width) if crop.getpixel((x, y))[3] > 0]
        trunk_c = Counter(trunk_pixels).most_common(5)
        trunk_str = ", ".join(f"#{rgb[0]:02x}{rgb[1]:02x}{rgb[2]:02x} (Y={get_luminance(rgb)}, {cnt}px)" for rgb, cnt in trunk_c)

        print(f"\n{name}: Crop {box}, Active BBox: ({min_x},{min_y}) to ({max_x},{max_y}) [{max_x-min_x+1}x{max_y-min_y+1}], Opaque: {len(pixels)} px")
        print(f"  Overall Top 5: {top5_str}")
        print(f"  Trunk Colors (y>=128): {trunk_str}")

if __name__ == "__main__":
    analyze_bushes_and_trees()
