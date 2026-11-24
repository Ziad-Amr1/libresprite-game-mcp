"""
Script to generate the Four-Season Terrain Texture & Grass Material Study.
Produces:
- game_assets/studies/four_seasons_grass_study.png (Master 4-Season visual study sheet)
- game_assets/studies/grass_texture_study.png (synced copy)
- 4x4 Tiled Meadows (128x128) in color and grayscale for Spring, Summer, Autumn, Winter
- Complete suite of 32x32 tiles (and 2x zoom) for all 4 seasons in game_assets/studies/tiles/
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

    print(f"--- Generating Four-Season Grass Material Study in {out_dir} ---")

    # 1. Master Study Sheet (640x640)
    master_path = out_dir / "four_seasons_grass_study.png"
    build_grass_study_sheet(output_path=master_path)
    # Also save as grass_texture_study.png for backward link compatibility
    build_grass_study_sheet(output_path=out_dir / "grass_texture_study.png")
    print(f"  [Study] Generated Master Study Sheet: {master_path}")

    # 2. Four-Season 4x4 Tiled Meadows (Color & Grayscale)
    seasons = ["spring", "summer", "autumn", "winter"]
    for s in seasons:
        meadow = build_tiled_meadow(s, 4, 4)
        meadow.save(out_dir / f"{s}_grass_meadow_128.png")
        to_grayscale_rgba(meadow).save(out_dir / f"{s}_grass_meadow_gray_128.png")
        print(f"  [Meadow] Saved {s} meadow (color & grayscale 128x128)")

    # 3. Individual Tiles for All 4 Seasons (32x32 + 2x Zoom)
    variants = ["solid", "single_tuft", "double_tuft", "meadow_tufts", "seasonal_feature", "pebble"]
    for s in seasons:
        for v in variants:
            tile = generate_terrain_tile(s, v, 32)
            fname = f"tile_{s}_grass_{v}.png"
            tile.save(tiles_dir / fname)
            tile.resize((64, 64), resample=0).save(tiles_dir / f"tile_{s}_grass_{v}_2x.png")
            # For autumn backward compatibility
            if s == "autumn" and v == "seasonal_feature":
                tile.save(tiles_dir / "tile_autumn_grass_leaf_flecks.png")
                tile.resize((64, 64), resample=0).save(tiles_dir / "tile_autumn_grass_leaf_flecks_2x.png")

    print("=== FOUR-SEASON GRASS TEXTURE STUDY & ASSETS SUCCESSFULLY GENERATED ===")


if __name__ == "__main__":
    main()
