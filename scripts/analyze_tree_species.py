"""
Forensic anatomical extraction of the 3 trees in TX Plant.png:
Analyze:
- Canopy silhouette contour (radii, lobes, asymmetry)
- Branch armature (where do branches enter foliage?)
- Sky-holes and negative space (internal transparent gaps)
- Root flares (width, taper, ground contact)
"""

from pathlib import Path
from PIL import Image

def analyze_tree_anatomy():
    ref_dir = Path("game_assets/references/test_pack/Texture")
    plant_img = Image.open(ref_dir / "TX Plant.png").convert("RGBA")

    trees = [
        ("tree_oak_broad", (0, 0, 160, 160)),
        ("tree_round_lush", (160, 0, 288, 160)),
        ("tree_slender_col", (288, 0, 416, 160)),
    ]

    for name, box in trees:
        crop = plant_img.crop(box)
        bbox = crop.getbbox()
        active = crop.crop(bbox)
        active.save(f"game_assets/studies/{name}_active.png")
        
        # 2x zoom for visual reference
        z2 = active.resize((active.width * 2, active.height * 2), Image.Resampling.NEAREST)
        z2.save(f"game_assets/studies/{name}_2x.png")

        print(f"\n--- {name} ---")
        print(f"Bounding Box: {bbox}, Active Size: {active.size}")

        # Check internal negative space (sky-holes) inside canopy
        sky_holes = []
        for y in range(bbox[1] + 15, bbox[3] - 40):
            row_opaque = [x for x in range(bbox[0], bbox[2]) if crop.getpixel((x, y))[3] > 0]
            if len(row_opaque) > 1:
                lx, rx = min(row_opaque), max(row_opaque)
                for x in range(lx, rx):
                    if crop.getpixel((x, y))[3] == 0:
                        sky_holes.append((x, y))
        print(f"Internal Sky-Holes (transparent pixels inside canopy): {len(sky_holes)}")

        # Check trunk and root flare
        # Bottom 30 rows of active sprite
        bottom_y = bbox[3]
        trunk_bottom = [crop.getpixel((x, bottom_y - 1)) for x in range(bbox[0], bbox[2]) if crop.getpixel((x, bottom_y - 1))[3] > 0]
        trunk_mid = [crop.getpixel((x, bottom_y - 20)) for x in range(bbox[0], bbox[2]) if crop.getpixel((x, bottom_y - 20))[3] > 0]
        print(f"Trunk width at y={bottom_y-20}: {len(trunk_mid)} px")
        print(f"Trunk flare width at y={bottom_y-1} (ground contact): {len(trunk_bottom)} px")
        print(f"Root Flare Ratio: {len(trunk_bottom) / max(1, len(trunk_mid)):.2f}x wider at base")

if __name__ == "__main__":
    analyze_tree_anatomy()
