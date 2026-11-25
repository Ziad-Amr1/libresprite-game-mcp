"""
Inspect branch penetration and visible wood inside canopies.
"""
from pathlib import Path
from PIL import Image

def find_visible_branches():
    ref_dir = Path("game_assets/references/test_pack/Texture")
    plant_img = Image.open(ref_dir / "TX Plant.png").convert("RGBA")

    # Tree 1: (0, 0, 160, 160)
    tree1 = plant_img.crop((0, 0, 160, 160))
    
    # Scan from y=80 to y=130 for wood pixels (r ~ g ~ b, not green)
    wood_pixels = []
    for y in range(60, 140):
        for x in range(160):
            p = tree1.getpixel((x, y))
            if p[3] > 0:
                # check if wood/bark: r, g, b are close to each other (|r-g| <= 12 and |g-b| <= 15) and r > 80
                # whereas leaf colors have g significantly > r (e.g. g - r >= 15 or green hues)
                # Let's check exact hue
                r, g, b = p[:3]
                if abs(r - g) <= 8 and abs(g - b) <= 15 and r > 80:
                    wood_pixels.append((x, y, p[:3]))

    print(f"Tree 1 wood pixels between y=60 and y=140: {len(wood_pixels)}")
    ys = [y for x, y, _ in wood_pixels]
    xs = [x for x, y, _ in wood_pixels]
    if ys:
        print(f"  Wood Y range: {min(ys)} to {max(ys)}, X range: {min(xs)} to {max(xs)}")

if __name__ == "__main__":
    find_visible_branches()
