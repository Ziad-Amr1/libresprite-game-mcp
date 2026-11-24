"""
Pixel-level leaf cluster and outline morphology analysis.
"""

from pathlib import Path
from PIL import Image
from collections import Counter

def get_luminance(rgb):
    return int(0.299 * rgb[0] + 0.587 * rgb[1] + 0.114 * rgb[2])

def examine_leaf_anatomy():
    img_path = Path("game_assets/references/test_pack/Texture/TX Plant.png")
    img = Image.open(img_path).convert("RGBA")

    # Let's inspect Tile (0, 12) - the first large ground fern
    tile0_12 = img.crop((0 * 32, 12 * 32, 1 * 32, 13 * 32))
    
    # Print pixel coordinates, colors, and luminance for every non-zero pixel in Tile (0, 12)
    print("Tile (0, 12) - Large Ground Fern Pixel Map:")
    for y in range(32):
        row_pixels = []
        for x in range(32):
            p = tile0_12.getpixel((x, y))
            if p[3] > 0:
                row_pixels.append((x, y, p[:3], get_luminance(p[:3])))
        if row_pixels:
            row_desc = " ".join(f"x{x}:#{p[0]:02x}{p[1]:02x}{p[2]:02x}(Y{lum})" for x, y, p, lum in row_pixels)
            print(f"y={y:2d}: {row_desc}")

    # Now let's inspect the bush foliage clusters (lobes / pillows) in bush_small_1
    bush1 = img.crop((32, 160, 64, 224))
    print("\nBush Small 1 (Row 6, Col 1) - Pillow Cluster Shading:")
    for y in range(160, 224):
        row_pixels = []
        for x in range(32, 64):
            p = img.getpixel((x, y))
            if p[3] > 0:
                row_pixels.append((x-32, y-160, p[:3], get_luminance(p[:3])))
        if row_pixels:
            row_desc = " ".join(f"x{x}:#{p[0]:02x}{p[1]:02x}{p[2]:02x}(Y{lum})" for x, y, p, lum in row_pixels)
            print(f"y={y-160:2d}: {row_desc}")

if __name__ == "__main__":
    examine_leaf_anatomy()
