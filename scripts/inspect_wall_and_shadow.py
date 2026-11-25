"""
Inspect TX Tileset Wall.png and TX Shadow Plant.png to understand:
- Vertical stone wall construction vs ground paving vs cliffs
- Wall height, capping/coping stones, drop shadows, wall faces
- How tree shadows and plant shadows are decoupled in TX Shadow Plant.png
"""

from pathlib import Path
from PIL import Image

def inspect_wall_and_shadow():
    ref_dir = Path("game_assets/references/test_pack/Texture")
    
    wall_img = Image.open(ref_dir / "TX Tileset Wall.png")
    shadow_plant_img = Image.open(ref_dir / "TX Shadow Plant.png")
    shadow_img = Image.open(ref_dir / "TX Shadow.png")
    
    print(f"TX Tileset Wall.png: {wall_img.size}, mode {wall_img.mode}")
    print(f"TX Shadow Plant.png: {shadow_plant_img.size}, mode {shadow_plant_img.mode}")
    print(f"TX Shadow.png: {shadow_img.size}, mode {shadow_img.mode}")
    
    # Save preview crops for study
    wall_img.save("game_assets/studies/ref_tileset_wall.png")
    shadow_plant_img.save("game_assets/studies/ref_shadow_plant.png")
    shadow_img.save("game_assets/studies/ref_shadow.png")
    
    print("Saved previews to game_assets/studies/")

if __name__ == "__main__":
    inspect_wall_and_shadow()
