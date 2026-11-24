"""
Generates 3-Layer Forest Parallax Backgrounds & Exploded Layer Breakdown Showcase.
Outputs to game_assets/backgrounds/forest/:
1. Biomes:
   - Deep Forest (Ancient Sunlit Oak Forest)
   - Misty Pines (Atmospheric Foggy Evergreen Forest)
   - Enchanted Forest (Bioluminescent Twilight Spirit Forest)
2. Layer Breakdown Showcase (forest_layer_breakdown.png):
   - Shows Layer 1 (Back), Layer 2 (Mid), Layer 3 (Fore), and Complete Composite side-by-side.
3. Forest Biomes Showcase (forest_biomes_showcase.png):
   - Displays all 3 complete forest biomes at 2x native resolution.
"""

from pathlib import Path
from PIL import Image, ImageDraw

from libresprite_game_mcp.server import create_parallax_background


def generate_all_forest_backgrounds(out_dir: Path):
    out_dir.mkdir(parents=True, exist_ok=True)
    forest_biomes = [
        ("deep_forest", "parallax_deep_forest"),
        ("misty_pines", "parallax_misty_pines"),
        ("enchanted_forest", "parallax_enchanted_forest"),
    ]

    results = []
    for biome, name in forest_biomes:
        res = create_parallax_background(
            biome=biome,
            name=name,
            width=320,
            height=180,
            output_dir=str(out_dir),
        )
        results.append((biome, name, res))
        print(f"  [Forest] Generated {biome} (3-layer suite): {name}")

    return results


def build_exploded_layer_breakdown(deep_forest_res, out_path: Path):
    """
    Renders an exploded 4-panel visual breakdown:
    Panel 1: Layer 1 (Backdrop, Sky & Sunbeams)
    Panel 2: Layer 2 (Mid-ground Trunks & Moss Canopy)
    Panel 3: Layer 3 (Foreground Gnarled Roots, Ivy & Fireflies)
    Panel 4: Combined Composite (All 3 Layers Blended)
    """
    scale = 2
    pw, ph = 320 * scale, 180 * scale  # 640 x 360
    cols = 2
    rows = 2
    pad = 20
    header_h = 60

    canvas_w = cols * pw + (cols + 1) * pad
    canvas_h = rows * ph + (rows + 1) * pad + header_h
    canvas = Image.new("RGBA", (canvas_w, canvas_h), (15, 23, 42, 255))
    draw = ImageDraw.Draw(canvas)

    # Title Banner
    draw.rectangle([0, 0, canvas_w, header_h], fill=(30, 41, 59, 255))
    draw.text((pad, 12), "3-LAYER FOREST PARALLAX BREAKDOWN - SEPARATE LAYERS & COMPOSITE", fill=(248, 250, 252, 255))
    draw.text((pad, 36), "Native 320x180 resolution @ 2x Scale | Each layer scrolls independently for 3D parallax depth", fill=(148, 163, 184, 255))

    layers_info = [
        ("LAYER 1: BACK (Sky Gradient, Distant Canopy & Sunbeams)", deep_forest_res["layers"]["layer_1_back"], False),
        ("LAYER 2: MID (Oak Trunks, Branch Clumps & Shadow Hill)", deep_forest_res["layers"]["layer_2_mid"], True),
        ("LAYER 3: FORE (Ancient Gnarled Roots, Hanging Ivy & Fireflies)", deep_forest_res["layers"]["layer_3_fore"], True),
        ("FINAL COMPOSITE (All 3 Layers Combined In-Game)", deep_forest_res["composite_png"], False),
    ]

    for idx, (label, img_path, has_checker) in enumerate(layers_info):
        r = idx // cols
        c = idx % cols
        x = pad + c * (pw + pad)
        y = header_h + pad + r * (ph + pad)

        # Panel container card
        draw.rectangle([x - 2, y - 2, x + pw + 2, y + ph + 2], outline=(51, 65, 85, 255), width=2)

        raw_img = Image.open(img_path)
        scaled_img = raw_img.resize((pw, ph), Image.Resampling.NEAREST)

        if has_checker:
            # Render subtle checkerboard behind transparent mid/fore layers to emphasize transparency
            checker = Image.new("RGBA", (pw, ph), (24, 32, 47, 255))
            d_chk = ImageDraw.Draw(checker)
            grid_sz = 16
            for gy in range(0, ph, grid_sz):
                for gx in range(0, pw, grid_sz):
                    if (gx // grid_sz + gy // grid_sz) % 2 == 0:
                        d_chk.rectangle([gx, gy, gx + grid_sz - 1, gy + grid_sz - 1], fill=(30, 41, 59, 255))
            checker.alpha_composite(scaled_img)
            canvas.paste(checker, (x, y))
        else:
            canvas.paste(scaled_img, (x, y))

        # Label tag banner
        draw.rectangle([x, y, x + pw, y + 26], fill=(15, 23, 42, 220))
        draw.text((x + 10, y + 6), label, fill=(248, 250, 252, 255))

    canvas.save(out_path)
    print(f"Saved layer breakdown showcase: {out_path}")


def build_forest_biomes_showcase(results, out_path: Path):
    """
    Renders all 3 complete forest biomes side-by-side:
    - Ancient Deep Forest
    - Misty Pine Forest
    - Enchanted Twilight Forest
    """
    scale = 2
    pw, ph = 320 * scale, 180 * scale  # 640 x 360
    count = len(results)
    pad = 20
    header_h = 60

    canvas_w = pw + 2 * pad
    canvas_h = count * ph + (count + 1) * pad + header_h
    canvas = Image.new("RGBA", (canvas_w, canvas_h), (15, 23, 42, 255))
    draw = ImageDraw.Draw(canvas)

    # Header
    draw.rectangle([0, 0, canvas_w, header_h], fill=(30, 41, 59, 255))
    draw.text((pad, 14), "PROCEDURAL 3-LAYER FOREST BIOMES SUITE (2x SCALE PREVIEWS)", fill=(248, 250, 252, 255))
    draw.text((pad, 36), "Seamless horizontal wrapping f(0) == f(320) | Godot 4.x Parallax2D Ready", fill=(148, 163, 184, 255))

    titles = {
        "deep_forest": "1. ANCIENT DEEP FOREST (Golden Sunbeams, Oak Trunks & Mossy Roots)",
        "misty_pines": "2. MISTY PINE FOREST (Atmospheric Fog Banks, Pine Needles & Boulders)",
        "enchanted_forest": "3. ENCHANTED TWILIGHT FOREST (Bioluminescent Fungi, Will-o'-the-Wisps & Spirit Canopy)",
    }

    for idx, (biome, name, res) in enumerate(results):
        y = header_h + pad + idx * (ph + pad)
        comp_img = Image.open(res["composite_png"])
        scaled = comp_img.resize((pw, ph), Image.Resampling.NEAREST)
        canvas.paste(scaled, (pad, y))

        draw.rectangle([pad, y, pad + pw, y + 26], fill=(15, 23, 42, 220))
        draw.text((pad + 10, y + 6), titles.get(biome, biome.upper()), fill=(248, 250, 252, 255))

    canvas.save(out_path)
    print(f"Saved forest biomes showcase: {out_path}")


def main():
    base_dir = Path("game_assets/backgrounds/forest")
    print("--- Generating 3-Layer Forest Backgrounds ---")
    results = generate_all_forest_backgrounds(base_dir)

    print("\n--- Generating Visual Showcases ---")
    deep_forest_res = next(r[2] for r in results if r[0] == "deep_forest")
    build_exploded_layer_breakdown(deep_forest_res, base_dir / "forest_layer_breakdown.png")
    build_forest_biomes_showcase(results, base_dir / "forest_biomes_showcase.png")

    print("\n=== ALL 3-LAYER FOREST ASSETS SUCCESSFULLY GENERATED ===")


if __name__ == "__main__":
    main()
