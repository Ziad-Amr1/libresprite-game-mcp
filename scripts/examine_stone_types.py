"""
Forensic study of Wall vs Cliff vs Floor stone construction logic.
"""
from pathlib import Path
from PIL import Image

def examine_wall_vs_cliff_vs_floor():
    ref_dir = Path("game_assets/references/test_pack/Texture")
    wall_img = Image.open(ref_dir / "TX Tileset Wall.png").convert("RGBA")
    grass_img = Image.open(ref_dir / "TX Tileset Grass.png").convert("RGBA")
    stone_img = Image.open(ref_dir / "TX Tileset Stone Ground.png").convert("RGBA")

    # 1. Free-standing Wall: (Cols 1-3, Rows 1-4) -> (32, 32, 128, 160)
    wall_section = wall_img.crop((32, 32, 128, 160))
    wall_section.save("game_assets/studies/wall_section_sample.png")

    # 2. Cliff Face: in TX Tileset Grass (Cols 0-2, Rows 4-6) -> (0, 128, 96, 224)
    cliff_section = grass_img.crop((0, 128, 96, 224))
    cliff_section.save("game_assets/studies/cliff_section_sample.png")

    # 3. Floor Paving: in TX Tileset Stone Ground (Cols 0-2, Rows 0-2) -> (0, 0, 96, 96)
    floor_section = stone_img.crop((0, 0, 96, 96))
    floor_section.save("game_assets/studies/floor_section_sample.png")

    print("Saved wall, cliff, and floor section samples.")

if __name__ == "__main__":
    examine_wall_vs_cliff_vs_floor()
