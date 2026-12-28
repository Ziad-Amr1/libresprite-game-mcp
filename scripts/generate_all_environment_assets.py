"""
Production Asset Generator for Furniture, Obstacles/Hazards, and Parallax Backgrounds.
Generates:
1. Furniture in game_assets/furniture/
   - Tables: tavern_table, scholar_desk, stone_altar
   - Seating: wooden_chair, cushioned_stool, royal_throne, crypt_throne
   - Beds: rustic_wood_bed, royal_canopy_bed
   - Storage: library_bookshelf, alchemist_cabinet
   - Animated Props: animated_fireplace, animated_clock
   - Wall Decor: royal_sun_tapestry, arcane_eye_tapestry
2. Obstacles & Hazards in game_assets/obstacles/
   - Spikes: metal_floor_spikes, blood_floor_spikes
   - Sawblades: spinning_buzzsaw
   - Crates: wooden_cargo_crate, metal_cargo_crate, ancient_stone_crate
   - Barrels: explosive_tnt_barrel
   - Traps: iron_bear_trap
   - Hazard Pools: acid_pool, lava_pool, void_pool
3. Parallax Backgrounds in game_assets/backgrounds/
   - cozy_meadow (4 layers + composite + aseprite + json)
   - velvet_cavern (4 layers + composite + aseprite + json)
   - radiant_citadel (4 layers + composite + aseprite + json)
   - abyssal_void (4 layers + composite + aseprite + json)
4. Showcase montage diorama images with clean labels.
"""

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

from libresprite_game_mcp.server import (
    create_furniture_prop,
    create_obstacle_hazard,
    create_parallax_background,
)


def generate_all_furniture(out_dir: Path):
    out_dir.mkdir(parents=True, exist_ok=True)
    furniture_specs = [
        # Tables
        ("table", "wooden_tavern", "tavern_table", 32, 16),
        ("table", "scholar_desk", "scholar_desk", 32, 16),
        ("table", "stone_altar", "stone_altar", 32, 16),
        # Seating
        ("seating", "wooden_chair", "wooden_chair", 16, 16),
        ("seating", "cushioned_stool", "cushioned_stool", 16, 16),
        ("seating", "royal_throne", "royal_throne", 16, 24),
        ("seating", "crypt_throne", "crypt_throne", 16, 24),
        # Beds
        ("bed", "rustic_wood", "rustic_wood_bed", 32, 32),
        ("bed", "royal_canopy", "royal_canopy_bed", 32, 32),
        # Storage
        ("storage", "library_bookshelf", "library_bookshelf", 16, 32),
        ("storage", "alchemist_cabinet", "alchemist_cabinet", 16, 32),
        # Animated
        ("fireplace", "stone_crackling", "animated_fireplace", 32, 32),
        ("clock", "grandfather_clock", "animated_clock", 16, 32),
        # Wall Decor
        ("tapestry", "royal_sun", "royal_sun_tapestry", 16, 32),
        ("tapestry", "arcane_eye", "arcane_eye_tapestry", 16, 32),
    ]

    results = []
    for cat, var, name, w, h in furniture_specs:
        is_anim = cat in ("fireplace", "clock")
        res = create_furniture_prop(
            category=cat,
            variant=var,
            name=name,
            width=w,
            height=h,
            export_gif=is_anim,
            export_sheet=is_anim,
            export_godot=is_anim,
            output_dir=str(out_dir),
        )
        results.append((name, res, w, h, is_anim))
        print(f"  [Furniture] Generated {name} ({cat}:{var})")

    return results


def generate_all_obstacles(out_dir: Path):
    out_dir.mkdir(parents=True, exist_ok=True)
    obstacle_specs = [
        # Spikes
        ("spikes", "floor_metal", "metal_floor_spikes", 16, 16),
        ("spikes", "floor_blood", "blood_floor_spikes", 16, 16),
        # Sawblades
        ("sawblade", "steel_circular", "spinning_buzzsaw", 32, 32),
        # Crates
        ("crate", "wooden_cargo", "wooden_cargo_crate", 16, 16),
        ("crate", "reinforced_metal", "metal_cargo_crate", 16, 16),
        ("crate", "ancient_stone", "ancient_stone_crate", 16, 16),
        # Barrels
        ("barrel", "explosive_tnt", "explosive_tnt_barrel", 16, 16),
        # Traps
        ("bear_trap", "iron_jaw", "iron_bear_trap", 16, 16),
        # Hazard Pools
        ("toxic_pool", "acid", "acid_hazard_pool", 32, 16),
        ("toxic_pool", "lava", "lava_hazard_pool", 32, 16),
        ("toxic_pool", "void_ooze", "void_hazard_pool", 32, 16),
    ]

    results = []
    for cat, var, name, w, h in obstacle_specs:
        is_anim = cat != "crate"
        res = create_obstacle_hazard(
            category=cat,
            variant=var,
            name=name,
            size=max(w, h),
            width=w,
            height=h,
            export_gif=is_anim,
            export_sheet=is_anim,
            export_godot=is_anim,
            output_dir=str(out_dir),
        )
        results.append((name, res, w, h, is_anim))
        print(f"  [Obstacle] Generated {name} ({cat}:{var})")

    return results


def generate_all_backgrounds(out_dir: Path):
    out_dir.mkdir(parents=True, exist_ok=True)
    biomes = ["cozy_meadow", "velvet_cavern", "radiant_citadel", "abyssal_void"]

    results = []
    for biome in biomes:
        name = f"parallax_{biome}"
        res = create_parallax_background(
            biome=biome,
            name=name,
            width=320,
            height=180,
            output_dir=str(out_dir),
        )
        results.append((biome, res))
        print(f"  [Background] Generated {biome} 4-layer parallax suite")

    return results


def build_furniture_showcase(results, out_path: Path):
    # Create showcase grid image
    cell_w, cell_h = 160, 160
    cols = 5
    rows = (len(results) + cols - 1) // cols
    canvas = Image.new("RGBA", (cols * cell_w + 40, rows * cell_h + 80), (15, 23, 42, 255))
    draw = ImageDraw.Draw(canvas)

    # Title header
    draw.rectangle([0, 0, canvas.width, 50], fill=(30, 41, 59, 255))
    draw.text((20, 15), "PIXEL ART FURNITURE & INTERIOR PROPS SHOWCASE (4x SCALE)", fill=(248, 250, 252, 255))

    for idx, (name, res, w, h, is_anim) in enumerate(results):
        r = idx // cols
        c = idx % cols
        cell_x = 20 + c * cell_w
        cell_y = 65 + r * cell_h

        # Tile card background
        draw.rectangle([cell_x + 4, cell_y + 4, cell_x + cell_w - 4, cell_y + cell_h - 4], fill=(30, 41, 59, 200), outline=(51, 65, 85, 255))

        # Load image (if animated load frame 0 from aseprite or gif)
        img = None
        if "image_png" in res:
            img = Image.open(res["image_png"])
        elif "aseprite_project" in res:
            from libresprite_game_mcp.core.aseprite_file import AsepriteProject
            proj = AsepriteProject.load(Path(res["aseprite_project"]))
            img = proj.get_frame_image(0)

        if img is not None:
            # 4x Scale nearest neighbor
            scaled = img.resize((img.width * 4, img.height * 4), Image.Resampling.NEAREST)
            ox = cell_x + (cell_w - scaled.width) // 2
            oy = cell_y + 20 + (cell_h - 40 - scaled.height) // 2
            canvas.alpha_composite(scaled, (ox, oy))

        # Caption
        draw.text((cell_x + 10, cell_y + cell_h - 22), name, fill=(226, 232, 240, 255))

    canvas.save(out_path)
    print(f"Saved furniture showcase: {out_path}")


def build_obstacle_showcase(results, out_path: Path):
    cell_w, cell_h = 160, 160
    cols = 4
    rows = (len(results) + cols - 1) // cols
    canvas = Image.new("RGBA", (cols * cell_w + 40, rows * cell_h + 80), (15, 23, 42, 255))
    draw = ImageDraw.Draw(canvas)

    draw.rectangle([0, 0, canvas.width, 50], fill=(30, 41, 59, 255))
    draw.text((20, 15), "PIXEL ART TRAPS, OBSTACLES & HAZARDS SHOWCASE (4x SCALE)", fill=(248, 250, 252, 255))

    for idx, (name, res, w, h, is_anim) in enumerate(results):
        r = idx // cols
        c = idx % cols
        cell_x = 20 + c * cell_w
        cell_y = 65 + r * cell_h

        draw.rectangle([cell_x + 4, cell_y + 4, cell_x + cell_w - 4, cell_y + cell_h - 4], fill=(30, 41, 59, 200), outline=(51, 65, 85, 255))

        img = None
        if "image_png" in res:
            img = Image.open(res["image_png"])
        elif "aseprite_project" in res:
            from libresprite_game_mcp.core.aseprite_file import AsepriteProject
            proj = AsepriteProject.load(Path(res["aseprite_project"]))
            # Use active frame (e.g. frame 2 for spikes/bear trap)
            f_idx = 2 if len(proj.sprite.frames) > 2 else 0
            img = proj.get_frame_image(f_idx)

        if img is not None:
            scaled = img.resize((img.width * 4, img.height * 4), Image.Resampling.NEAREST)
            ox = cell_x + (cell_w - scaled.width) // 2
            oy = cell_y + 20 + (cell_h - 40 - scaled.height) // 2
            canvas.alpha_composite(scaled, (ox, oy))

        draw.text((cell_x + 10, cell_y + cell_h - 22), name, fill=(226, 232, 240, 255))

    canvas.save(out_path)
    print(f"Saved obstacle showcase: {out_path}")


def build_backgrounds_showcase(results, out_path: Path):
    # 2x2 grid of 320x180 composite backgrounds at 2x scale (640x360 each)
    bw, bh = 640, 360
    cols = 2
    rows = 2
    canvas = Image.new("RGBA", (cols * bw + 60, rows * bh + 100), (15, 23, 42, 255))
    draw = ImageDraw.Draw(canvas)

    draw.rectangle([0, 0, canvas.width, 50], fill=(30, 41, 59, 255))
    draw.text((20, 15), "SEAMLESS PARALLAX BACKGROUNDS SHOWCASE (2x NATIVE 320x180 VIEW)", fill=(248, 250, 252, 255))

    for idx, (biome, res) in enumerate(results):
        r = idx // cols
        c = idx % cols
        cell_x = 20 + c * (bw + 20)
        cell_y = 65 + r * (bh + 20)

        comp_path = res["composite_png"]
        img = Image.open(comp_path)
        scaled = img.resize((bw, bh), Image.Resampling.NEAREST)
        canvas.paste(scaled, (cell_x, cell_y))

        # Title bar on image
        draw.rectangle([cell_x, cell_y, cell_x + 220, cell_y + 28], fill=(15, 23, 42, 200))
        draw.text((cell_x + 10, cell_y + 6), f"Biome: {biome.upper()}", fill=(248, 250, 252, 255))

    canvas.save(out_path)
    print(f"Saved background showcase: {out_path}")


def main():
    base_dir = Path("game_assets")
    furn_dir = base_dir / "furniture"
    obs_dir = base_dir / "obstacles"
    bg_dir = base_dir / "backgrounds"

    print("--- 1. Generating Furniture & Interior Props ---")
    furn_results = generate_all_furniture(furn_dir)
    build_furniture_showcase(furn_results, furn_dir / "furniture_showcase.png")

    print("\n--- 2. Generating Obstacles, Traps & Hazards ---")
    obs_results = generate_all_obstacles(obs_dir)
    build_obstacle_showcase(obs_results, obs_dir / "obstacles_showcase.png")

    print("\n--- 3. Generating Parallax Backgrounds ---")
    bg_results = generate_all_backgrounds(bg_dir)
    build_backgrounds_showcase(bg_results, bg_dir / "backgrounds_showcase.png")

    print("\n=== ALL ENVIRONMENT ASSETS SUCCESSFULLY GENERATED ===")


if __name__ == "__main__":
    main()
