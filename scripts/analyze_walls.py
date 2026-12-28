"""
Forensic inspection of TX Tileset Wall.png:
Understand how vertical stone walls are structured:
- Top cap / coping (flat top surface facing camera)
- Front vertical wall face (ashlar masonry vs rubble)
- Left / Right wall terminations / corners
- Bottom wall footing & contact shadow
- Wall height in tiles (1 tile tall vs 2 tiles tall)
"""

from pathlib import Path
from PIL import Image

def analyze_walls():
    ref_dir = Path("game_assets/references/test_pack/Texture")
    wall_img = Image.open(ref_dir / "TX Tileset Wall.png").convert("RGBA")
    
    # Let's crop individual 32x32 tiles in cols 0-4, rows 0-4
    # and save a labeled grid image to understand the wall autotiling structure
    grid_img = wall_img.crop((0, 0, 256, 256))
    from PIL import ImageDraw
    draw = ImageDraw.Draw(grid_img)
    for x in range(0, 256, 32):
        draw.line([(x, 0), (x, 256)], fill=(255, 255, 255, 60))
    for y in range(0, 256, 32):
        draw.line([(0, y), (256, y)], fill=(255, 255, 255, 60))
        
    grid_img.save("game_assets/studies/wall_grid_annotated.png")
    print("Saved wall_grid_annotated.png")

    # Let's inspect the tiles:
    # Row 0: What is in row 0? (Cols 0-3)
    # Row 1: What is in row 1?
    # Row 2: What is in row 2?
    # Row 3: What is in row 3?
    for r in range(4):
        for c in range(4):
            tile = wall_img.crop((c * 32, r * 32, (c + 1) * 32, (r + 1) * 32))
            tile_opaque = sum(1 for p in tile.getdata() if p[3] > 0)
            print(f"Wall Tile ({c}, {r}): {tile_opaque} opaque pixels")

if __name__ == "__main__":
    analyze_walls()
