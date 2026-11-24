"""
Examine Zone B (Rows 5-7) and the large Trees (Rows 0-4).
"""

from pathlib import Path
from PIL import Image

def analyze_shapes():
    img_path = Path("game_assets/references/test_pack/Texture/TX Plant.png")
    img = Image.open(img_path).convert("RGBA")

    # Let's crop individual bushes from Rows 5-7:
    # Bush 1: around col 1, row 6 (32, 5*32, 64, 7*32) -> (32, 160, 64, 224)
    # Bush 2: around col 3, row 6 (96, 160, 128, 224)
    # Bush 3: around col 5-6, row 5-7 (160, 160, 224, 240)
    # Bush 4: around col 7-8, row 5-7 (224, 160, 288, 256)
    # Bush 5: around col 9-10, row 5-7 (288, 160, 352, 256)
    # Bush 6: around col 11-12, row 5-7 (352, 160, 416, 256)
    
    crops = [
        ("bush_small_1", (32, 160, 64, 224)),
        ("bush_small_2", (96, 160, 128, 224)),
        ("bush_med_1", (160, 160, 224, 256)),
        ("bush_large_1", (224, 160, 288, 256)),
        ("bush_large_2", (288, 160, 352, 256)),
        ("bush_large_3", (352, 160, 416, 256)),
    ]
    
    for name, box in crops:
        cropped = img.crop(box)
        cropped.save(f"game_assets/studies/{name}.png")
        # Also 4x zoom for detailed pixel viewing
        z = cropped.resize((cropped.width * 4, cropped.height * 4), Image.Resampling.NEAREST)
        z.save(f"game_assets/studies/{name}_4x.png")
        print(f"Saved {name} (size {cropped.size})")

    # Now let's crop Zone C individual small plants (all 16 of them!)
    for r in range(12, 16):
        for c in range(4):
            c_box = (c * 32, r * 32, (c + 1) * 32, (r + 1) * 32)
            c_img = img.crop(c_box)
            c_img.save(f"game_assets/studies/small_plant_r{r}_c{c}.png")
            # 4x zoom
            z = c_img.resize((128, 128), Image.Resampling.NEAREST)
            z.save(f"game_assets/studies/small_plant_r{r}_c{c}_4x.png")

    print("Saved all 16 small plants in Zone C with 4x zooms.")

if __name__ == "__main__":
    analyze_shapes()
