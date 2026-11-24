"""
Forensic anatomical analysis of Zone C (16 small ground plants)
and Zone B (bushes) and Zone A (trees).
Analyzes:
- What each small plant depicts (stems, leaves, flowers, colors).
- Leaf geometry, blade/petal clusters, pixel count.
- Outline style (is there an outline? What color is it?).
- Lighting direction and highlight placements.
- Contact shading at root base.
"""

from pathlib import Path
from PIL import Image
from collections import Counter

def get_luminance(rgb):
    return int(0.299 * rgb[0] + 0.587 * rgb[1] + 0.114 * rgb[2])

def analyze_plant_details():
    img_path = Path("game_assets/references/test_pack/Texture/TX Plant.png")
    img = Image.open(img_path).convert("RGBA")

    print("=== ANATOMICAL BREAKDOWN OF ZONE C (SMALL PLANTS) ===")
    
    for r in range(12, 16):
        for c in range(4):
            c_box = (c * 32, r * 32, (c + 1) * 32, (r + 1) * 32)
            tile = img.crop(c_box)
            pixels = [tile.getpixel((x, y)) for y in range(32) for x in range(32) if tile.getpixel((x, y))[3] > 0]
            if not pixels:
                continue
                
            color_freq = Counter((p[0], p[1], p[2]) for p in pixels)
            
            # Find bounds
            xs = [x for y in range(32) for x in range(32) if tile.getpixel((x, y))[3] > 0]
            ys = [y for y in range(32) for x in range(32) if tile.getpixel((x, y))[3] > 0]
            min_x, max_x = min(xs), max(xs)
            min_y, max_y = min(ys), max(ys)
            
            # Check bottom contact row
            bottom_row_y = max_y
            bottom_colors = [tile.getpixel((x, bottom_row_y))[:3] for x in range(min_x, max_x + 1) if tile.getpixel((x, bottom_row_y))[3] > 0]
            bottom_hex = [f"#{rgb[0]:02x}{rgb[1]:02x}{rgb[2]:02x}" for rgb in bottom_colors]
            
            # Check top highlight row
            top_row_y = min_y
            top_colors = [tile.getpixel((x, top_row_y))[:3] for x in range(min_x, max_x + 1) if tile.getpixel((x, top_row_y))[3] > 0]
            top_hex = [f"#{rgb[0]:02x}{rgb[1]:02x}{rgb[2]:02x}" for rgb in top_colors]
            
            # Print summary for this tile
            top3 = color_freq.most_common(3)
            top3_str = ", ".join(f"#{rgb[0]:02x}{rgb[1]:02x}{rgb[2]:02x} (Y={get_luminance(rgb)}, {cnt}px)" for rgb, cnt in top3)
            print(f"\nTile ({c}, {r}): Size {max_x-min_x+1}w x {max_y-min_y+1}h, Total Opaque: {len(pixels)} px")
            print(f"  Dominant Colors: {top3_str}")
            print(f"  Top Tip Colors: {set(top_hex)}")
            print(f"  Root/Base Colors: {set(bottom_hex)}")

            # ASCII footprint representation
            print("  Pixel Matrix:")
            for y in range(min_y, max_y + 1):
                row_str = "    "
                for x in range(min_x, max_x + 1):
                    p = tile.getpixel((x, y))
                    if p[3] == 0:
                        row_str += " "
                    else:
                        lum = get_luminance(p[:3])
                        # Shading character based on luminance
                        if lum < 70:
                            row_str += "#" # dark root/soil
                        elif lum < 100:
                            row_str += "=" # shadow green
                        elif lum < 118:
                            row_str += "*" # mid green
                        elif lum < 135:
                            row_str += "+" # highlight green
                        else:
                            row_str += "!" # bright glint/accent
                print(row_str)

if __name__ == "__main__":
    analyze_plant_details()
