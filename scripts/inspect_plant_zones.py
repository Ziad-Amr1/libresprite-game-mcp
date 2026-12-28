"""
Detailed visual deconstruction of TX Plant.png by zone.
Zone A: Rows 0-4 (Big trees / large foliage canopies and trunks)
Zone B: Rows 5-7 (Medium bushes / shrubs / hanging plants / hedgerows)
Zone C: Rows 12-15, Cols 0-3 (Small plants, ground vegetation, flowers, mushrooms, sprouts)
"""

from pathlib import Path
from PIL import Image
from collections import Counter

def get_luminance(rgb):
    return int(0.299 * rgb[0] + 0.587 * rgb[1] + 0.114 * rgb[2])

def examine_zones():
    img_path = Path("game_assets/references/test_pack/Texture/TX Plant.png")
    img = Image.open(img_path).convert("RGBA")
    
    # Save a zone preview image with grid lines and labels for visual inspection
    preview = img.copy()
    from PIL import ImageDraw
    draw = ImageDraw.Draw(preview)
    
    # Draw 32x32 grid
    for x in range(0, 512, 32):
        draw.line([(x, 0), (x, 512)], fill=(255, 255, 255, 40))
    for y in range(0, 512, 32):
        draw.line([(0, y), (512, y)], fill=(255, 255, 255, 40))
        
    preview.save("game_assets/studies/tx_plant_grid_preview.png")
    print("Saved grid preview to game_assets/studies/tx_plant_grid_preview.png")

    # Examine Zone A (Trees)
    # Tree 1: roughly cols 0-4, rows 0-4 (0, 0, 160, 160)
    tree1 = img.crop((0, 0, 160, 160))
    # Tree 2: roughly cols 5-8, rows 0-4 (160, 0, 288, 160)
    tree2 = img.crop((160, 0, 288, 160))
    # Tree 3: roughly cols 9-12, rows 0-4 (288, 0, 416, 160)
    tree3 = img.crop((288, 0, 416, 160))
    
    tree1.save("game_assets/studies/plant_tree1.png")
    tree2.save("game_assets/studies/plant_tree2.png")
    tree3.save("game_assets/studies/plant_tree3.png")
    print("Saved Tree 1, 2, 3 crops.")

    # Examine Zone B (Bushes in rows 5-7)
    zone_b = img.crop((0, 5 * 32, 512, 8 * 32))
    zone_b.save("game_assets/studies/plant_zone_b_bushes.png")
    print("Saved Zone B (bushes/shrubs).")

    # Examine Zone C (Small plants in rows 12-15, cols 0-4)
    zone_c = img.crop((0, 12 * 32, 4 * 32, 16 * 32))
    zone_c.save("game_assets/studies/plant_zone_c_small_plants.png")
    print("Saved Zone C (small plants).")

    # Inspect the exact palette of Zone C (small plants) and Zone B (bushes)
    def inspect_crop_colors(crop_img, name):
        pixels = [p[:3] for p in crop_img.getdata() if p[3] > 0]
        c = Counter(pixels)
        print(f"\n--- {name} Palette (Total Opaque Pixels: {len(pixels)}, Unique Colors: {len(c)}) ---")
        for rgb, cnt in c.most_common(12):
            hex_str = f"#{rgb[0]:02x}{rgb[1]:02x}{rgb[2]:02x}"
            print(f"  {hex_str} {rgb} : count {cnt:4d} ({cnt/len(pixels)*100:4.1f}%) | Y={get_luminance(rgb)}")

    inspect_crop_colors(tree1, "Tree 1 (Large Green Canopy)")
    inspect_crop_colors(zone_b, "Zone B (Bushes / Shrubs)")
    inspect_crop_colors(zone_c, "Zone C (Small Plants / Flowers)")

    # Analyze Zone C cell-by-cell (each 32x32 cell in rows 12-15, cols 0-3)
    print("\n--- Zone C Cell by Cell Breakdown ---")
    for r in range(12, 16):
        for col in range(4):
            c_box = (col * 32, r * 32, (col + 1) * 32, (r + 1) * 32)
            cell = img.crop(c_box)
            c_pixels = [p for p in cell.getdata() if p[3] > 0]
            if c_pixels:
                # Find bounding box inside cell
                min_x, max_x = 32, 0
                min_y, max_y = 32, 0
                for py in range(32):
                    for px in range(32):
                        if cell.getpixel((px, py))[3] > 0:
                            min_x = min(min_x, px)
                            max_x = max(max_x, px)
                            min_y = min(min_y, py)
                            max_y = max(max_y, py)
                bw = max_x - min_x + 1
                bh = max_y - min_y + 1
                # Find dominant hues
                hues = Counter((p[0], p[1], p[2]) for p in c_pixels).most_common(3)
                hue_str = ", ".join(f"#{rgb[0]:02x}{rgb[1]:02x}{rgb[2]:02x}" for rgb, _ in hues)
                print(f"Cell ({col}, {r}): {len(c_pixels):3d} px, BBox ({min_x},{min_y})-({max_x},{max_y}) [{bw}x{bh}], Top colors: {hue_str}")

if __name__ == "__main__":
    examine_zones()
