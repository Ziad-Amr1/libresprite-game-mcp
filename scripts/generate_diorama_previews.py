"""
Diorama scene preview generator.
Constructs playable 2D platforming scenes from 47-Blob autotiles,
atmospheric gradient backgrounds, and interactive props.
"""

from pathlib import Path
from PIL import Image, ImageDraw
import json

from libresprite_game_mcp.generators.tileset_generator import (
    build_blob47_sheet,
    get_tileset_theme,
)
from libresprite_game_mcp.core.palettes import hex_to_rgba


def render_scene(
    theme_name: str,
    tile_size: int = 16,
    cols: int = 16,
    rows: int = 10,
    sky_top: str = "#2b3a4a",
    sky_bottom: str = "#4a627a",
    output_path: str = "scene.png",
    prop_path: str = None,
):
    sheet_img, meta = build_blob47_sheet(tile_size=tile_size, theme_name=theme_name)
    theme = get_tileset_theme(theme_name)

    # 1. Build a lookup from neighbor config tuple to tile coordinates in sheet
    tile_lookup = {}
    for t in meta["tiles"]:
        n = t["neighbors"]
        key = (n["N"], n["S"], n["E"], n["W"], n["NE"], n["NW"], n["SE"], n["SW"])
        tile_lookup[key] = (t["x"], t["y"])

    # 2. Design a classic 2D platformer layout (16 cols x 10 rows)
    # 0 = Air, 1 = Solid
    layout = [
        [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
        [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
        [0,1,1,1,0,0,0,0,0,0,0,1,1,1,0,0],
        [0,0,0,0,0,0,0,1,1,0,0,0,0,0,0,0],
        [0,0,0,0,0,0,1,1,1,1,0,0,0,0,0,0],
        [0,0,0,1,1,0,0,0,0,0,0,0,0,0,0,0],
        [1,1,0,0,0,0,0,0,0,0,0,0,1,1,1,1],
        [1,1,1,1,1,1,1,0,0,1,1,1,1,1,1,1],
        [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1],
        [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1],
    ]

    scene_w = cols * tile_size
    scene_h = rows * tile_size

    # 3. Create atmospheric background gradient
    scene = Image.new("RGBA", (scene_w, scene_h), (0, 0, 0, 255))
    draw = ImageDraw.Draw(scene)
    c_top = hex_to_rgba(sky_top)
    c_bot = hex_to_rgba(sky_bottom)

    for y in range(scene_h):
        ratio = y / float(scene_h)
        r = int(c_top[0] + (c_bot[0] - c_top[0]) * ratio)
        g = int(c_top[1] + (c_bot[1] - c_top[1]) * ratio)
        b = int(c_top[2] + (c_bot[2] - c_top[2]) * ratio)
        draw.line([(0, y), (scene_w, y)], fill=(r, g, b, 255))

    # 4. Render terrain using 47-blob autotiling
    for r in range(rows):
        for c in range(cols):
            if layout[r][c] == 1:
                # Calculate 8-neighbor states
                n_up = layout[r-1][c] if r > 0 else 1
                n_down = layout[r+1][c] if r < rows-1 else 1
                n_left = layout[r][c-1] if c > 0 else 1
                n_right = layout[r][c+1] if c < cols-1 else 1

                n_ne = layout[r-1][c+1] if (r > 0 and c < cols-1) else 1
                n_nw = layout[r-1][c-1] if (r > 0 and c > 0) else 1
                n_se = layout[r+1][c+1] if (r < rows-1 and c < cols-1) else 1
                n_sw = layout[r+1][c-1] if (r < rows-1 and c > 0) else 1

                # Clean diagonals if cardinals are missing
                if not (n_up and n_right): n_ne = 0
                if not (n_up and n_left): n_nw = 0
                if not (n_down and n_right): n_se = 0
                if not (n_down and n_left): n_sw = 0

                key = (n_up, n_down, n_right, n_left, n_ne, n_nw, n_se, n_sw)
                tx, ty = tile_lookup.get(key, (0, 0))

                tile_crop = sheet_img.crop((tx, ty, tx + tile_size, ty + tile_size))
                scene.paste(tile_crop, (c * tile_size, r * tile_size), tile_crop)

    # 5. Place interactive prop if provided
    if prop_path and Path(prop_path).exists():
        prop_img = Image.open(prop_path).convert("RGBA")
        # Place prop on the mid-platform at col 8, row 3
        px = 8 * tile_size
        py = 3 * tile_size - prop_img.height + 4
        scene.paste(prop_img, (px, py), prop_img)

    out_file = Path(output_path)
    out_file.parent.mkdir(parents=True, exist_ok=True)
    scene.save(out_file)

    # Also save 2x and 3x scaled versions for high-res viewing
    scene_2x = scene.resize((scene_w * 2, scene_h * 2), Image.Resampling.NEAREST)
    scene_2x_path = out_file.parent / f"{out_file.stem}_2x.png"
    scene_2x.save(scene_2x_path)

    print(f"Rendered diorama: {out_file.name} ({scene_w}x{scene_h}) -> 2x preview: {scene_2x_path.name}")


def main():
    diorama_dir = Path("game_assets/dioramas")
    diorama_dir.mkdir(parents=True, exist_ok=True)

    print("=== Generating 2D Game Diorama Previews (Easy on the Eyes) ===")

    # 1. Cozy Meadow (Ghibli / Celeste style)
    render_scene(
        theme_name="cozy_meadow",
        sky_top="#5b8c85",
        sky_bottom="#a8d5ba",
        output_path="game_assets/dioramas/diorama_cozy_meadow.png",
        prop_path="game_assets/items/prop_radiant_lantern.png",
    )

    # 2. Velvet Cavern (Hollow Knight / Ori dark & light style)
    render_scene(
        theme_name="velvet_cavern",
        sky_top="#080912",
        sky_bottom="#161c2d",
        output_path="game_assets/dioramas/diorama_velvet_cavern.png",
        prop_path="game_assets/items/prop_shadow_orb.png",
    )

    # 3. Mossy Ruins (Studio Ghibli / Minish Cap style)
    render_scene(
        theme_name="mossy_slate",
        sky_top="#3a4f41",
        sky_bottom="#7d9d85",
        output_path="game_assets/dioramas/diorama_mossy_slate.png",
        prop_path="game_assets/items/prop_radiant_lantern.png",
    )

    # 4. Warm Sanctuary (Candlelit Temple style)
    render_scene(
        theme_name="warm_sanctuary",
        sky_top="#2a1824",
        sky_bottom="#6d3d43",
        output_path="game_assets/dioramas/diorama_warm_sanctuary.png",
        prop_path="game_assets/items/prop_radiant_lantern.png",
    )

    # 5. Twilight Dream (Lavender & Peach Dusk style)
    render_scene(
        theme_name="twilight_dream",
        sky_top="#261c3b",
        sky_bottom="#644869",
        output_path="game_assets/dioramas/diorama_twilight_dream.png",
        prop_path="game_assets/items/prop_shadow_orb.png",
    )

    print("\nAll diorama scene previews generated successfully!")


if __name__ == "__main__":
    main()
