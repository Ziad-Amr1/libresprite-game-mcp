"""
Script to generate the Grass Material Study & Autumn Grass Suite.
Produces:
- game_assets/studies/grass_texture_study.png (Master visual study sheet)
- game_assets/studies/summer_grass_meadow_128.png
- game_assets/studies/summer_grass_meadow_gray_128.png
- game_assets/studies/autumn_grass_meadow_128.png
- game_assets/studies/autumn_grass_meadow_gray_128.png
- Individual 32x32 tiles for both summer and autumn in game_assets/studies/tiles/
"""

from __future__ import annotations

import sys
from pathlib import Path

WORKSPACE_ROOT = Path(__file__).resolve().parent.parent
if str(WORKSPACE_ROOT) not in sys.path:
    sys.path.insert(0, str(WORKSPACE_ROOT))

from libresprite_game_mcp.generators.terrain_texture_generator import (
    generate_terrain_tile,
    build_tiled_meadow,
    build_grass_study_sheet,
    to_grayscale_rgba,
)


def main():
    out_dir = WORKSPACE_ROOT / "game_assets" / "studies"
    tiles_dir = out_dir / "tiles"
    tiles_dir.mkdir(parents=True, exist_ok=True)

    print(f"--- Generating Grass Material Study in {out_dir} ---")

    # 1. Master Study Sheet
    master_path = out_dir / "grass_texture_study.png"
    build_grass_study_sheet(output_path=master_path)
    print(f"  [Study] Generated Master Study Sheet: {master_path}")

    # 2. Tiled Meadows (Color and Grayscale)
    meadow_summer = build_tiled_meadow("summer", 4, 4)
    meadow_summer.save(out_dir / "summer_grass_meadow_128.png")
    to_grayscale_rgba(meadow_summer).save(out_dir / "summer_grass_meadow_gray_128.png")

    meadow_autumn = build_tiled_meadow("autumn", 4, 4)
    meadow_autumn.save(out_dir / "autumn_grass_meadow_128.png")
    to_grayscale_rgba(meadow_autumn).save(out_dir / "autumn_grass_meadow_gray_128.png")
    print("  [Study] Generated 4x4 Tiled Meadows (Color & Grayscale)")

    # 3. Individual Autumn Tiles (32x32)
    variants = ["solid", "single_tuft", "double_tuft", "meadow_tufts", "leaf_flecks", "pebble"]
    for v in variants:
        t_autumn = generate_terrain_tile("autumn", v, 32)
        t_autumn.save(tiles_dir / f"tile_autumn_grass_{v}.png")
        # Also 2x preview for inspection
        t_autumn.resize((64, 64), resample=0).save(tiles_dir / f"tile_autumn_grass_{v}_2x.png")
        print(f"  [Tile] Saved tile_autumn_grass_{v}.png")

    # 4. Individual Summer Tiles (for direct parity)
    for v in ["solid", "single_tuft", "double_tuft", "meadow_tufts", "pebble"]:
        t_summer = generate_terrain_tile("summer", v, 32)
        t_summer.save(tiles_dir / f"tile_summer_grass_{v}.png")
        t_summer.resize((64, 64), resample=0).save(tiles_dir / f"tile_summer_grass_{v}_2x.png")

    print("=== GRASS TEXTURE STUDY & AUTUMN SUITE SUCCESSFULLY GENERATED ===")


if __name__ == "__main__":
    main()
