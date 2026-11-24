"""
Asset generator script to produce production-grade tilesets (Blob 47, Wang 16, 32x32)
and game title logos across all themes, with full support for 2D Dark and Light games.
"""

import json
from pathlib import Path
from PIL import Image

from libresprite_game_mcp.generators.tileset_generator import (
    build_blob47_sheet,
    build_wang16_sheet,
    build_autotile_3x3_sheet,
)
from libresprite_game_mcp.generators.title_generator import (
    generate_title_assets,
)
from libresprite_game_mcp.generators.item_generator import (
    build_animated_radiant_lantern,
    build_animated_shadow_orb,
)
from libresprite_game_mcp.exporters.game_export import (
    export_godot_tileset,
    export_animated_gif,
)


def main():
    base_dir = Path("game_assets")
    tiles_dir = base_dir / "tilesets"
    titles_dir = base_dir / "titles"
    items_dir = base_dir / "items"

    tiles_dir.mkdir(parents=True, exist_ok=True)
    titles_dir.mkdir(parents=True, exist_ok=True)
    items_dir.mkdir(parents=True, exist_ok=True)

    print("=== 1. Generating Upgraded Autotile Tilesets (Blob 47 & 32x32) ===")
    tileset_configs = [
        # Standard Biomes
        ("tileset_grass_dirt_blob47_16", "grass_dirt", 16, "blob_47"),
        ("tileset_stone_dungeon_blob47_16", "stone_dungeon", 16, "blob_47"),
        ("tileset_wood_planks_blob47_16", "wood_planks", 16, "blob_47"),
        ("tileset_sand_desert_blob47_16", "sand_desert", 16, "blob_47"),
        ("tileset_snow_ice_blob47_16", "snow_ice", 16, "blob_47"),
        ("tileset_scifi_metal_blob47_16", "scifi_metal", 16, "blob_47"),
        ("tileset_grass_dirt_blob47_32", "grass_dirt", 32, "blob_47"),
        ("tileset_stone_dungeon_blob47_32", "stone_dungeon", 32, "blob_47"),

        # 2D Dark & Light Game Biomes
        ("tileset_radiant_citadel_blob47_16", "radiant_citadel", 16, "blob_47"),
        ("tileset_radiant_citadel_blob47_32", "radiant_citadel", 32, "blob_47"),
        ("tileset_abyssal_void_blob47_16", "abyssal_void", 16, "blob_47"),
        ("tileset_abyssal_void_blob47_32", "abyssal_void", 32, "blob_47"),
        ("tileset_bioluminescent_deep_blob47_16", "bioluminescent_deep", 16, "blob_47"),
        ("tileset_twilight_eclipse_blob47_16", "twilight_eclipse", 16, "blob_47"),
        ("tileset_shadow_catacomb_blob47_16", "shadow_catacomb", 16, "blob_47"),

        # Soft & Painterly "Easy on the Eyes" Styles
        ("tileset_cozy_meadow_blob47_16", "cozy_meadow", 16, "blob_47"),
        ("tileset_cozy_meadow_blob47_32", "cozy_meadow", 32, "blob_47"),
        ("tileset_velvet_cavern_blob47_16", "velvet_cavern", 16, "blob_47"),
        ("tileset_velvet_cavern_blob47_32", "velvet_cavern", 32, "blob_47"),
        ("tileset_mossy_slate_blob47_16", "mossy_slate", 16, "blob_47"),
        ("tileset_warm_sanctuary_blob47_16", "warm_sanctuary", 16, "blob_47"),
        ("tileset_twilight_dream_blob47_16", "twilight_dream", 16, "blob_47"),
    ]

    for name, theme, size, system in tileset_configs:
        img, meta = build_blob47_sheet(tile_size=size, theme_name=theme)
        png_path = tiles_dir / f"{name}.png"
        json_path = tiles_dir / f"{name}.json"
        tres_path = tiles_dir / f"{name}.tres"

        img.save(png_path)
        with open(json_path, "w", encoding="utf-8") as f:
            json.dump(meta, f, indent=2)

        export_godot_tileset(
            tileset_meta=meta,
            sheet_texture_res_path=f"res://{png_path.name}",
            output_tres_path=tres_path,
            terrain_name=theme,
        )
        print(f"  [Tileset] {name} ({theme}) -> {img.size} ({len(meta['tiles'])} tiles) -> {tres_path.name}")

    print("\n=== 2. Generating Retro Game Title Logos ===")
    title_configs = [
        # Standard Retro Titles
        ("title_fantasy_gold", "CHRONICLES", "THE ANCIENT BLADE", "fantasy_gold", 2, 4),
        ("title_cyberpunk_neon", "CYBER CITY", "NEO TOKYO 2099", "cyberpunk_neon", 2, 4),
        ("title_eldritch_gothic", "SHADOW REALM", "CURSE OF THE CRYPT", "eldritch_gothic", 2, 4),
        ("title_arcade_fire", "INFERNO QUEST", "RETRO ARCADE", "arcade_fire", 2, 4),
        ("title_steel_chrome", "IRON SIEGE", "TACTICAL DEFENSE", "steel_chrome", 2, 4),

        # 2D Dark & Light Game Titles
        ("title_radiant_light", "REALM OF LIGHT", "THE SACRED DAWN", "radiant_light", 2, 4),
        ("title_abyssal_dark", "VOID CHRONICLES", "WHISPERS OF THE ABYSS", "abyssal_dark", 2, 4),
        ("title_dual_eclipse", "LUMEN & UMBRA", "ECHOES OF THE ECLIPSE", "dual_eclipse", 2, 4),
        ("title_lunar_twilight", "MOONFALL", "TWILIGHT ODYSSEY", "lunar_twilight", 2, 4),
    ]

    for prefix, title_text, subtitle, theme, scale, depth in title_configs:
        meta = generate_title_assets(
            title_text=title_text,
            subtitle=subtitle,
            theme_name=theme,
            scale=scale,
            extrusion_depth=depth,
            output_dir=titles_dir,
            file_prefix=prefix,
        )
        print(f"  [Title] {prefix} ({theme}) -> {meta['width']}x{meta['height']} -> PNG, GIF, Aseprite")

    print("\n=== 3. Generating 2D Dark & Light Interactive Props ===")
    # Radiant Lantern
    proj_lantern = build_animated_radiant_lantern(size=16)
    lantern_ase = items_dir / "prop_radiant_lantern.aseprite"
    lantern_gif = items_dir / "prop_radiant_lantern.gif"
    lantern_png = items_dir / "prop_radiant_lantern.png"
    proj_lantern.save(lantern_ase)
    export_animated_gif(proj_lantern, lantern_gif, scale=4)
    lantern_frames = proj_lantern.get_all_frame_images()
    if lantern_frames:
        lantern_frames[0].save(lantern_png)
    print(f"  [Prop] prop_radiant_lantern -> {lantern_ase.name}, {lantern_gif.name}, {lantern_png.name}")

    # Shadow Orb
    proj_orb = build_animated_shadow_orb(size=16)
    orb_ase = items_dir / "prop_shadow_orb.aseprite"
    orb_gif = items_dir / "prop_shadow_orb.gif"
    orb_png = items_dir / "prop_shadow_orb.png"
    proj_orb.save(orb_ase)
    export_animated_gif(proj_orb, orb_gif, scale=4)
    orb_frames = proj_orb.get_all_frame_images()
    if orb_frames:
        orb_frames[0].save(orb_png)
    print(f"  [Prop] prop_shadow_orb -> {orb_ase.name}, {orb_gif.name}, {orb_png.name}")

    print("\nAll Dark & Light assets generated successfully!")


if __name__ == "__main__":
    main()
