"""
Search for color accents (flowers, berries, mushrooms, buds) in TX Plant.png.
"""
from pathlib import Path
from PIL import Image

def find_accents():
    img_path = Path("game_assets/references/test_pack/Texture/TX Plant.png")
    img = Image.open(img_path).convert("RGBA")

    accents = []
    w, h = img.size
    for y in range(h):
        for x in range(w):
            p = img.getpixel((x, y))
            if p[3] == 0:
                continue
            r, g, b = p[:3]
            # Check for non-green/non-brown/non-grey
            # Green/olive typically has g > r and g > b
            # Brown typically has r > g > b with r < 160
            # Grey has |r-g| < 15 and |g-b| < 15
            # Let's check for strong red/pink/magenta: r > 1.4 * g
            # strong blue/cyan: b > 1.2 * g
            # bright yellow: r > 180 and g > 180
            # bright white: r > 200, g > 200, b > 200
            if r > 1.4 * g and r > 100:
                accents.append(("Red/Orange", x, y, (r, g, b)))
            elif b > 1.2 * g and b > 100:
                accents.append(("Blue/Purple", x, y, (r, g, b)))
            elif r > 180 and g > 180:
                accents.append(("Bright Yellow", x, y, (r, g, b)))
            elif r > 200 and g > 200 and b > 200:
                accents.append(("White", x, y, (r, g, b)))

    print(f"Total Accent Pixels Found: {len(accents)}")
    by_type = {}
    for t, x, y, c in accents:
        by_type.setdefault(t, []).append((x, y, c))
    for t, lst in by_type.items():
        print(f"  {t}: {len(lst)} pixels. Sample locations: {[(x, y) for x, y, _ in lst[:5]]}")
        sample_hex = [f"#{c[0]:02x}{c[1]:02x}{c[2]:02x}" for _, _, c in lst[:5]]
        print(f"  Sample colors: {sample_hex}")

if __name__ == "__main__":
    find_accents()
