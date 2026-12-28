"""
Forensic analysis of Tree Canopies in TX Plant.png:
- Pillow/lobe structure vs individual leaf pixels
- Shading gradient (light source direction, highlight vs shadow placement)
- Canopy silhouette (perimeter pixels, step patterns, transparency boundary)
- Trunk connection and branch penetration into canopy
"""

from pathlib import Path
from PIL import Image
from collections import Counter

def get_luminance(rgb):
    return int(0.299 * rgb[0] + 0.587 * rgb[1] + 0.114 * rgb[2])

def analyze_canopy():
    img_path = Path("game_assets/references/test_pack/Texture/TX Plant.png")
    img = Image.open(img_path).convert("RGBA")

    # Tree 1: (0, 0, 160, 160)
    tree1 = img.crop((0, 0, 160, 160))
    
    # Let's inspect the luminance distribution across the canopy (y from 14 to 120)
    # Average luminance by quadrant (Top-Left, Top-Right, Bottom-Left, Bottom-Right)
    canopy_pixels = [(x, y, tree1.getpixel((x, y))) for y in range(14, 120) for x in range(24, 136) if tree1.getpixel((x, y))[3] > 0]
    
    tl = [get_luminance(p[:3]) for x, y, p in canopy_pixels if x < 80 and y < 67]
    tr = [get_luminance(p[:3]) for x, y, p in canopy_pixels if x >= 80 and y < 67]
    bl = [get_luminance(p[:3]) for x, y, p in canopy_pixels if x < 80 and y >= 67]
    br = [get_luminance(p[:3]) for x, y, p in canopy_pixels if x >= 80 and y >= 67]
    
    print(f"Tree 1 Canopy Quadrant Average Luminance:")
    print(f"  Top-Left:     {sum(tl)/len(tl):.1f} (count {len(tl)})")
    print(f"  Top-Right:    {sum(tr)/len(tr):.1f} (count {len(tr)})")
    print(f"  Bottom-Left:  {sum(bl)/len(bl):.1f} (count {len(bl)})")
    print(f"  Bottom-Right: {sum(br)/len(br):.1f} (count {len(br)})")

    # Canopy edge analysis: what are the colors on the outer perimeter of the canopy?
    perimeter_pixels = []
    for y in range(14, 120):
        for x in range(24, 136):
            if tree1.getpixel((x, y))[3] > 0:
                # check 4 neighbors
                is_edge = False
                for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                    if tree1.getpixel((x + dx, y + dy))[3] == 0:
                        is_edge = True
                        break
                if is_edge:
                    perimeter_pixels.append(tree1.getpixel((x, y))[:3])
                    
    perim_c = Counter(perimeter_pixels)
    print(f"\nCanopy Perimeter Edge Colors (Total {len(perimeter_pixels)} perimeter px):")
    for rgb, count in perim_c.most_common(8):
        hex_str = f"#{rgb[0]:02x}{rgb[1]:02x}{rgb[2]:02x}"
        print(f"  {hex_str} {rgb} : count {count} ({count/len(perimeter_pixels)*100:.1f}%) | Y={get_luminance(rgb)}")

    # Let's inspect the trunk at y >= 120
    trunk_pixels = [(x, y, tree1.getpixel((x, y))) for y in range(120, 155) for x in range(60, 100) if tree1.getpixel((x, y))[3] > 0]
    trunk_c = Counter(p[:3] for _, _, p in trunk_pixels)
    print(f"\nTree 1 Trunk Colors (Total {len(trunk_pixels)} trunk px):")
    for rgb, count in trunk_c.most_common(8):
        hex_str = f"#{rgb[0]:02x}{rgb[1]:02x}{rgb[2]:02x}"
        print(f"  {hex_str} {rgb} : count {count} ({count/len(trunk_pixels)*100:.1f}%) | Y={get_luminance(rgb)}")

if __name__ == "__main__":
    analyze_canopy()
