"""
Deep forensic analysis of:
1. Tree anatomy in TX Plant.png (trunk curves, branch forks, foliage cluster shapes, gaps/negative space, root flares)
2. Decoupled tree shadows in TX Shadow Plant.png
3. Wall vs Cliff vs Floor in TX Tileset Wall.png and TX Tileset Grass.png
"""

from pathlib import Path
from PIL import Image
from collections import Counter

def get_luminance(rgb):
    return int(0.299 * rgb[0] + 0.587 * rgb[1] + 0.114 * rgb[2])

def analyze_trees():
    ref_dir = Path("game_assets/references/test_pack/Texture")
    plant_img = Image.open(ref_dir / "TX Plant.png").convert("RGBA")
    shadow_plant_img = Image.open(ref_dir / "TX Shadow Plant.png").convert("RGBA")
    wall_img = Image.open(ref_dir / "TX Tileset Wall.png").convert("RGBA")
    grass_img = Image.open(ref_dir / "TX Tileset Grass.png").convert("RGBA")
    stone_img = Image.open(ref_dir / "TX Tileset Stone Ground.png").convert("RGBA")

    print("=== 1. TREE ANATOMY ANALYSIS (TX Plant.png) ===")
    # Tree 1: cols 0-4, rows 0-4 -> (0, 0, 160, 160)
    tree1 = plant_img.crop((0, 0, 160, 160))
    # Tree 1 shadow: same crop from TX Shadow Plant.png
    shadow1 = shadow_plant_img.crop((0, 0, 160, 160))
    
    # Save combined crop with shadow under tree
    comp1 = Image.new("RGBA", (160, 160), (114, 117, 27, 255)) # grass background
    comp1.alpha_composite(shadow1)
    comp1.alpha_composite(tree1)
    comp1.save("game_assets/studies/tree1_with_shadow.png")
    print("Saved tree1_with_shadow.png")

    # Analyze Tree 1 canopy bounding box and trunk
    # Find bounding box of non-zero pixels
    t1_bbox = tree1.getbbox()
    s1_bbox = shadow1.getbbox()
    print(f"Tree 1 Sprite BBox: {t1_bbox} (size {t1_bbox[2]-t1_bbox[0]}x{t1_bbox[3]-t1_bbox[1]})")
    print(f"Tree 1 Shadow BBox: {s1_bbox} (size {s1_bbox[2]-s1_bbox[0]}x{s1_bbox[3]-s1_bbox[1]})")

    # Analyze trunk pixels: where does trunk start, where does it flare into ground?
    trunk_rows = []
    for y in range(80, 160):
        # find trunk width and x bounds in this row
        row_x = [x for x in range(160) if tree1.getpixel((x, y))[3] > 0]
        if row_x:
            min_x, max_x = min(row_x), max(row_x)
            width = max_x - min_x + 1
            # check if it's wood color (desaturated grey/brown, r ~ g ~ b) or foliage (g > r)
            wood_px = 0
            for x in row_x:
                p = tree1.getpixel((x, y))
                if abs(p[0] - p[1]) <= 15 and p[0] > 70:
                    wood_px += 1
            if wood_px > 0:
                trunk_rows.append((y, min_x, max_x, width, wood_px))

    print(f"\nTree 1 Trunk Height Profile (y={trunk_rows[0][0]} to {trunk_rows[-1][0]}):")
    for y, min_x, max_x, width, wood_px in trunk_rows[::4]:
        print(f"  y={y:3d}: x=[{min_x:3d}..{max_x:3d}], width={width:2d}px, wood_pixels={wood_px:2d}")

    # Analyze negative space / internal gaps in canopy
    # Count transparent pixels inside convex hull of canopy
    canopy_top, canopy_bottom = t1_bbox[1], 120
    internal_gaps = []
    for y in range(canopy_top + 10, canopy_bottom):
        row_opaque = [x for x in range(t1_bbox[0], t1_bbox[2]) if tree1.getpixel((x, y))[3] > 0]
        if row_opaque:
            left_edge, right_edge = min(row_opaque), max(row_opaque)
            for x in range(left_edge, right_edge):
                if tree1.getpixel((x, y))[3] == 0:
                    internal_gaps.append((x, y))
    print(f"\nTree 1 Internal Sky-Hole / Negative Space Pixels: {len(internal_gaps)}")

    # Analyze Shadow Plant opacity and colors
    shadow_pixels = [p for p in shadow1.getdata() if p[3] > 0]
    shadow_alphas = Counter(p[3] for p in shadow_pixels)
    shadow_colors = Counter((p[0], p[1], p[2]) for p in shadow_pixels)
    print(f"\nTree 1 Shadow Alphas: {shadow_alphas.most_common(5)}")
    print(f"Tree 1 Shadow RGBs: {shadow_colors.most_common(3)}")

    # =========================================================================
    # 2. WALL VS CLIFF VS FLOOR (TX Tileset Wall.png)
    # =========================================================================
    print("\n=== 2. WALL TILESET ANALYSIS (TX Tileset Wall.png) ===")
    # TX Tileset Wall is 512x512 (16x16 tiles of 32x32)
    # Let's inspect rows 0-3 (the primary vertical stone walls)
    wall_thumb = wall_img.crop((0, 0, 256, 256))
    wall_thumb.save("game_assets/studies/wall_quadrant.png")
    
    # Check vertical wall structure:
    # A stone wall in 2.5D top-down typically consists of:
    # Top Cap / Coping (1 tile, row 0 or top of wall)
    # Wall Face / Surface (1-2 tiles tall, rows 1-2) with vertical courses
    # Wall Base / Footing (bottom with contact shadow on floor)
    print("Saved wall_quadrant.png")

if __name__ == "__main__":
    analyze_trees()
