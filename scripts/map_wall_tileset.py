"""
Comprehensive map of TX Tileset Wall.png (512x512).
Identify all 16x16 grid cells.
"""
from pathlib import Path
from PIL import Image

def map_wall_tileset():
    ref_dir = Path("game_assets/references/test_pack/Texture")
    wall_img = Image.open(ref_dir / "TX Tileset Wall.png").convert("RGBA")
    w, h = wall_img.size
    cols = w // 32
    rows = h // 32
    print(f"TX Tileset Wall grid: {cols} cols x {rows} rows")
    
    for r in range(rows):
        row_str = []
        for c in range(cols):
            tile = wall_img.crop((c * 32, r * 32, (c + 1) * 32, (r + 1) * 32))
            op = sum(1 for p in tile.getdata() if p[3] > 0)
            if op == 0:
                row_str.append("  . ")
            elif op == 1024:
                row_str.append("[FL]")
            else:
                row_str.append(f"{op:4d}")
        print(f"Row {r:2d}: " + " ".join(row_str))

if __name__ == "__main__":
    map_wall_tileset()
