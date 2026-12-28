"""
Revised Environmental Scene Generator:
Synthesizes all learned principles into an ecologically and architecturally authentic
top-down adventure environment (384x256 px).

Features:
- Distinct Stone Systems:
  * Walkable Ground Paving (horizontal plane, flat lighting, mortar crevices)
  * Vertical Free-standing Stone Wall (horizontal coping stone, ashlar masonry face, base shadow)
  * Natural Cliff Drop-off (scalloped grass overhang eaves, vertical rock strata)
  * Stone Staircase (tread lip highlights, riser shadows)
- Ecological Vegetation Placement:
  * Spreading Oak Tree firmly rooted in upper garden turf
  * Columnar Border Tree framing lower courtyard
  * Low Dense Bushes along wall bases and hedge borders (NOT on stone!)
  * Multi-stem Woody Shrubs near cliff edge
  * Wall-Crack Flora growing specifically out of mortar joints and cracks
- Correct Z-sorting and decoupled directional contact shadows
"""

from __future__ import annotations

from pathlib import Path
from PIL import Image, ImageDraw

WORKSPACE_ROOT = Path(__file__).resolve().parent.parent.parent

from libresprite_game_mcp.core.palettes import hex_to_rgba
from libresprite_game_mcp.generators.terrain_texture_generator import to_grayscale_rgba
from libresprite_game_mcp.generators.ui_generator import draw_bitmap_text
from libresprite_game_mcp.generators.validation_asset_generator import (
    generate_new_grass_tile,
    generate_new_stone_tile,
    generate_new_ground_plant,
)
from libresprite_game_mcp.generators.organic_vegetation_engine import (
    generate_anatomical_oak_tree,
    generate_columnar_tree,
    generate_dense_low_bush,
    generate_multi_stem_shrub,
    generate_wall_crevice_flora,
    generate_stone_wall_section,
    PALETTE_STONE,
)


def build_revised_environment_scene(output_path: Path) -> Image.Image:
    scene_w, scene_h = 384, 256
    scene = Image.new("RGBA", (scene_w, scene_h), hex_to_rgba("#72751b"))

    # Load source tilesets for standard architectural autotiles
    ref_dir = WORKSPACE_ROOT / "game_assets/references/test_pack/Texture"
    grass_ref = Image.open(ref_dir / "TX Tileset Grass.png").convert("RGBA")
    stone_ref = Image.open(ref_dir / "TX Tileset Stone Ground.png").convert("RGBA")
    plant_ref = Image.open(ref_dir / "TX Plant.png").convert("RGBA")

    # Generate procedural assets from our organic vegetation engine
    oak_data = generate_anatomical_oak_tree()
    oak_tree, oak_shadow = oak_data["sprite"], oak_data["shadow"]

    col_data = generate_columnar_tree()
    col_tree, col_shadow = col_data["sprite"], col_data["shadow"]

    dense_bush = generate_dense_low_bush()
    multi_shrub = generate_multi_stem_shrub()
    crack_flora = generate_wall_crevice_flora()
    wall_section = generate_stone_wall_section()

    new_grass = generate_new_grass_tile()
    new_stone = generate_new_stone_tile()
    new_plant = generate_new_ground_plant()

    # =========================================================================
    # LAYER 1: BASE TERRAIN & ELEVATION
    # =========================================================================
    # Fill scene with solid flat summer grass base (#72751b, Y=105)
    grass_base = grass_ref.crop((0, 0, 32, 32))
    for gy in range(0, scene_h, 32):
        for gx in range(0, scene_w, 32):
            scene.alpha_composite(grass_base, (gx, gy))

    # Scatter procedural grass tiles across open meadow cells
    meadow_cells = [
        (0, 0), (2, 0), (6, 0), (10, 0),
        (1, 1), (5, 1), (8, 1),
        (0, 4), (4, 4), (8, 4), (11, 4),
        (1, 5), (6, 5), (9, 5),
        (2, 6), (5, 6), (10, 6),
        (0, 7), (7, 7),
    ]
    for cx, cy in meadow_cells:
        scene.alpha_composite(new_grass, (cx * 32, cy * 32))

    # Upper Garden Soil Bed at (x=96..144, y=16..64):
    # Rich dark loam soil patch for dedicated cultivation
    d_scene = ImageDraw.Draw(scene)
    d_scene.rounded_rectangle([96, 20, 148, 60], radius=4, fill=hex_to_rgba("#563915"), outline=hex_to_rgba("#452e11"))
    # Inner cultivated furrows
    for fy in range(26, 56, 8):
        d_scene.line([(100, fy), (144, fy)], fill=hex_to_rgba("#654b1a"))

    # =========================================================================
    # LAYER 2: ELEVATION CLIFF & STAIRS (y=64 to 96)
    # =========================================================================
    # Natural rock cliff running from x=0 to 160 at y=64:
    cliff_left = grass_ref.crop((0, 128, 32, 160))      # Left cliff cap
    cliff_center = grass_ref.crop((32, 128, 64, 160))   # Center cliff body
    cliff_right = grass_ref.crop((64, 128, 96, 160))    # Right cliff cap

    scene.alpha_composite(cliff_left, (0, 64))
    for cx in range(32, 128, 32):
        scene.alpha_composite(cliff_center, (cx, 64))
    scene.alpha_composite(cliff_right, (128, 64))

    # Stone Staircase cutting through cliff at (x=160, y=56..96):
    stairs = stone_ref.crop((128, 192, 160, 240))  # 32x48 stairs
    scene.alpha_composite(stairs, (160, 56))

    # =========================================================================
    # LAYER 3: WALKABLE GROUND PAVING & COBBLESTONE THOROUGHFARE
    # =========================================================================
    # Cobblestone pathway leading down from stairs across the lower meadow:
    road_cells = [
        (5, 3), (5, 4), (4, 4), (3, 5), (2, 5), (1, 6), (0, 6), (0, 7)
    ]
    for rx, ry in road_cells:
        scene.alpha_composite(new_stone, (rx * 32, ry * 32))

    # Lower East Courtyard Plaza (x=224 to 352, y=96 to 192):
    # 4x3 flagstone platform
    for pr in range(3):
        for pc in range(4):
            # Use stone platform autotiles from stone_ref
            # Outer edges have bevels, interior has flat base
            if pr == 0:
                s_tile = stone_ref.crop((32, 0, 64, 32))   # Top edge
            elif pr == 2:
                s_tile = stone_ref.crop((32, 64, 64, 96))  # Bottom edge
            elif pc == 0:
                s_tile = stone_ref.crop((0, 32, 32, 64))   # Left edge
            elif pc == 3:
                s_tile = stone_ref.crop((64, 32, 96, 64))  # Right edge
            else:
                s_tile = stone_ref.crop((32, 32, 64, 64))  # 100% solid flat center
            scene.alpha_composite(s_tile, (224 + pc * 32, 96 + pr * 32))

    # =========================================================================
    # LAYER 4: FREE-STANDING VERTICAL STONE WALL (x=192 to 384, y=16..80)
    # =========================================================================
    # Free-standing boundary wall on the upper-right terrace:
    # 6 wall sections running horizontally
    for wx in range(192, 384, 32):
        scene.alpha_composite(wall_section, (wx, 16))

    # =========================================================================
    # LAYER 5: DECOUPLED DIRECTIONAL SHADOW PASS (135 deg Top-Left Sunlight)
    # =========================================================================
    shadow_layer = Image.new("RGBA", (scene_w, scene_h), (0, 0, 0, 0))

    # Shadow for Oak Tree at (x=8, y=-10):
    shadow_layer.alpha_composite(oak_shadow, (8, -10))

    # Shadow for Columnar Tree at (x=330, y=140):
    shadow_layer.alpha_composite(col_shadow, (330, 140))

    # Shadows for Bushes & Shrubs:
    d_sh = ImageDraw.Draw(shadow_layer)
    c_sh_decal = (49, 21, 18, 115)

    # Upper terrace hedge shadow:
    d_sh.ellipse([145, 66, 195, 78], fill=c_sh_decal)
    # Bush at base of cliff:
    d_sh.ellipse([98, 92, 134, 104], fill=c_sh_decal)
    # Bush near wall footing:
    d_sh.ellipse([185, 80, 225, 92], fill=c_sh_decal)
    # Bush at lower courtyard border:
    d_sh.ellipse([190, 186, 230, 198], fill=c_sh_decal)

    scene.alpha_composite(shadow_layer, (0, 0))

    # =========================================================================
    # LAYER 6: VEGETATION PASS (ECOLOGICALLY PURPOSEFUL PLACEMENT)
    # =========================================================================
    # 1. ANCIENT OAK TREE:
    # Planted in deep grass soil on upper terrace at (x=8, y=-10).
    # Its buttress roots anchor naturally into the grass (y=110..118).
    scene.alpha_composite(oak_tree, (8, -10))

    # 2. UPPER GARDEN HEDGEROW & FLORA:
    # Modular hedge section from plant_ref along upper terrace edge at (x=144, y=40)
    hedge_tile = plant_ref.crop((224, 192, 288, 256))  # 64x64 hedge
    scene.alpha_composite(hedge_tile, (136, 16))

    # Soil garden plants (growing in the tilled soil patch, NOT stone!):
    scene.alpha_composite(new_plant, (98, 22))
    scene.alpha_composite(new_plant, (120, 22))
    scene.alpha_composite(new_plant, (108, 38))

    # 3. DENSE LOW BUSHES (Wide hummock profile):
    # Placed where soil and moisture collect naturally:
    # Bush A: At the foot of the cliff wall (x=96, y=78)
    scene.alpha_composite(dense_bush, (96, 78))
    # Bush B: Along the courtyard edge near the stairs (x=188, y=68)
    scene.alpha_composite(dense_bush, (188, 68))
    # Bush C: At lower meadow border (x=190, y=175)
    scene.alpha_composite(dense_bush, (190, 175))

    # 4. MULTI-STEM WOODY SHRUBS (Airy, twiggy profile):
    # Shrub A: Upper cliff verge at (x=120, y=42)
    scene.alpha_composite(multi_shrub, (116, 38))
    # Shrub B: Lower grass meadow at (x=48, y=160)
    scene.alpha_composite(multi_shrub, (48, 160))

    # 5. WALL-CRACK FLORA & STEP MOSS:
    # Creeping specifically out of stone joints and mortar seams!
    scene.alpha_composite(crack_flora, (222, 44))  # Wall joint crack
    scene.alpha_composite(crack_flora, (286, 44))  # Wall joint crack
    scene.alpha_composite(crack_flora, (350, 44))  # Wall joint crack
    scene.alpha_composite(crack_flora, (184, 86))  # Base of stairs seam

    # 6. LOWER COLUMNAR BORDER TREE:
    # Planted in deep grass at south-east corner (x=330, y=140), framing courtyard
    scene.alpha_composite(col_tree, (330, 140))

    # 7. NATURAL MEADOW GROUND FLORA:
    # Scattered along the road edge and turf clearings
    scene.alpha_composite(new_plant, (28, 140))
    scene.alpha_composite(new_plant, (74, 185))
    scene.alpha_composite(new_plant, (140, 145))
    scene.alpha_composite(new_plant, (300, 195))

    output_path.parent.mkdir(parents=True, exist_ok=True)
    scene.save(output_path)
    print(f"[Revised Scene] Saved Revised Environment Scene: {output_path}")

    # Also save 2x zoom for crisp pixel inspection
    z2 = scene.resize((scene_w * 2, scene_h * 2), Image.Resampling.NEAREST)
    z2_path = output_path.parent / (output_path.stem + "_2x.png")
    z2.save(z2_path)
    print(f"[Revised Scene] Saved 2x Zoom Scene: {z2_path}")

    return scene


# =============================================================================
# TREE COMPARISON EVALUATION SHEET (CURRENT VS REVISED)
# =============================================================================
def build_tree_comparison_sheet(output_path: Path) -> Image.Image:
    """
    Builds a dedicated side-by-side technical comparison sheet (760x640 px)
    evaluating the Current Tree (circular lobe stack) vs Revised Tree (anatomical oak).
    """
    w, h = 760, 660
    sheet = Image.new("RGBA", (w, h), hex_to_rgba("#131110"))
    d = ImageDraw.Draw(sheet)

    c_card_bg = hex_to_rgba("#1a1715")
    c_border = hex_to_rgba("#45382b")
    c_gold = hex_to_rgba("#d99b26")
    c_sub = hex_to_rgba("#a88234")
    c_white = hex_to_rgba("#f1f5f9")
    c_muted = hex_to_rgba("#94a3b8")
    c_pass = hex_to_rgba("#4ade80")
    c_warn = hex_to_rgba("#fbbf24")

    # Header
    draw_bitmap_text(sheet, "TREE ANATOMY & STRUCTURAL EVOLUTION STUDY", 20, 10, c_gold, font_type="5x7", scale=2, shadow_color=hex_to_rgba("#000000"))
    draw_bitmap_text(sheet, "TECHNICAL EVALUATION: CIRCULAR CLUSTER STACK VS ANATOMICAL OAK ARMATURE", 20, 28, c_sub, font_type="3x5", shadow_color=hex_to_rgba("#000000"))

    # Load assets
    eval_dir = WORKSPACE_ROOT / "game_assets/evaluations"
    current_tree = Image.open(eval_dir / "new_tree_96.png").convert("RGBA")
    revised_data = generate_anatomical_oak_tree()
    revised_tree = revised_data["sprite"]

    # Save revised tree standalone
    revised_tree.save(eval_dir / "revised_anatomical_oak_112x128.png")
    revised_tree.resize((112 * 2, 128 * 2), Image.Resampling.NEAREST).save(eval_dir / "revised_anatomical_oak_2x.png")

    # SECTION 1: SIDE-BY-SIDE VISUAL COMPARISON (y=44)
    sec1_y = 44
    card1_h = 300
    d.rectangle([20, sec1_y, 740, sec1_y + card1_h], fill=c_card_bg, outline=c_border)
    draw_bitmap_text(sheet, "1. SIDE-BY-SIDE TREE VISUAL EVOLUTION (COLOR & GRAYSCALE)", 28, sec1_y + 6, c_gold, font_type="3x5")

    # A. Current Tree (96x96 scaled to 112x112 for scale parity)
    cur_thumb = current_tree.resize((112, 112), resample=Image.Resampling.NEAREST)
    cur_gray = to_grayscale_rgba(cur_thumb)
    sheet.alpha_composite(cur_thumb, (28, sec1_y + 24))
    sheet.alpha_composite(cur_gray, (148, sec1_y + 24))
    d.rectangle([27, sec1_y + 23, 261, sec1_y + 137], outline=c_border)
    draw_bitmap_text(sheet, "CURRENT TREE (CIRCULAR LOBE STACK)", 28, sec1_y + 142, c_warn, font_type="3x5")
    draw_bitmap_text(sheet, "- Uniform circular pillows placed on top of each other", 28, sec1_y + 154, c_muted, font_type="3x5")
    draw_bitmap_text(sheet, "- Straight vertical trunk without branch armature", 28, sec1_y + 164, c_muted, font_type="3x5")
    draw_bitmap_text(sheet, "- Zero internal sky-holes / negative space breaks", 28, sec1_y + 174, c_muted, font_type="3x5")
    draw_bitmap_text(sheet, "- Symmetrical root flare lacking buttress claws", 28, sec1_y + 184, c_muted, font_type="3x5")

    # B. Revised Tree (112x128 scaled to 112x128)
    rev_thumb = revised_tree
    rev_gray = to_grayscale_rgba(rev_thumb)
    sheet.alpha_composite(rev_thumb, (280, sec1_y + 24))
    sheet.alpha_composite(rev_gray, (400, sec1_y + 24))
    d.rectangle([279, sec1_y + 23, 513, sec1_y + 153], outline=c_border)
    draw_bitmap_text(sheet, "REVISED TREE (BOTANICAL OAK ARMATURE)", 280, sec1_y + 158, c_pass, font_type="3x5")
    draw_bitmap_text(sheet, "- Asymmetric spreading canopy with natural lobe hierarchy", 280, sec1_y + 170, c_white, font_type="3x5")
    draw_bitmap_text(sheet, "- Visible primary/secondary branch scaffold weaving in canopy", 280, sec1_y + 180, c_white, font_type="3x5")
    draw_bitmap_text(sheet, "- 6 natural sky-holes where branches fork and divide", 280, sec1_y + 190, c_white, font_type="3x5")
    draw_bitmap_text(sheet, "- Asymmetrical buttress root flare anchoring into earth", 280, sec1_y + 200, c_white, font_type="3x5")

    # Analysis callouts
    draw_bitmap_text(sheet, "KEY STRUCTURAL ADVANCEMENT:", 530, sec1_y + 24, c_white, font_type="5x7")
    draw_bitmap_text(sheet, "1. Coherent Mass vs Balls:", 530, sec1_y + 40, c_gold, font_type="3x5")
    draw_bitmap_text(sheet, "   Harmonic edge modulation", 530, sec1_y + 50, c_muted, font_type="3x5")
    draw_bitmap_text(sheet, "   merges lobes into one canopy.", 530, sec1_y + 60, c_muted, font_type="3x5")
    draw_bitmap_text(sheet, "2. Branch Visibility:", 530, sec1_y + 76, c_gold, font_type="3x5")
    draw_bitmap_text(sheet, "   Wood boughs peek through", 530, sec1_y + 86, c_muted, font_type="3x5")
    draw_bitmap_text(sheet, "   foliage gaps, proving mass.", 530, sec1_y + 96, c_muted, font_type="3x5")
    draw_bitmap_text(sheet, "3. Ground Connection:", 530, sec1_y + 112, c_gold, font_type="3x5")
    draw_bitmap_text(sheet, "   Asymmetrical root claws lock", 530, sec1_y + 122, c_muted, font_type="3x5")
    draw_bitmap_text(sheet, "   trunk firmly into soil.", 530, sec1_y + 132, c_muted, font_type="3x5")

    # SECTION 2: VEGETATION TAXONOMY BREAKDOWN (y=354)
    sec2_y = 354
    card2_h = 285
    d.rectangle([20, sec2_y, 740, sec2_y + card2_h], fill=c_card_bg, outline=c_border)
    draw_bitmap_text(sheet, "2. VEGETATION STRUCTURAL TAXONOMY (NEVER SCALE DOWN A TREE TO MAKE A BUSH)", 28, sec2_y + 6, c_gold, font_type="3x5")

    taxa = [
        ("TREES (ELEVATED CANOPY)", "Elevated canopy on central woody trunk. Primary & secondary branch scaffold. High ground clearance.", "Oak Tree (112x128px), Birch (48x96px)", c_pass),
        ("BUSHES (LOW DENSE HUMMOCKS)", "Low, wide aspect ratio (1.6:1). Foliage touches ground. Branches diverge at soil level. No central trunk.", "Dense Low Bush (40x26px)", c_gold),
        ("SHRUBS (MULTI-STEM WOODY)", "Multiple thin woody branches emerging from soil. Irregular airy leaf clumps with high negative space.", "Woody Shrub (32x32px)", c_sub),
        ("GROUND FLORA & FERNS", "Non-woody herbaceous fronds emerging from soil/mortar cracks. 1px umber tips, sunward highlight spines.", "Tier 2 Frond, Crevice Moss", c_pass),
        ("MODULAR HEDGEROWS", "Artificially clipped boundary foliage. 32px matching seam alignment (left cap, center body, right cap).", "Clipped Hedge (64x64px)", c_white),
    ]

    for idx, (t_name, t_trait, t_ex, t_col) in enumerate(taxa):
        ty = sec2_y + 24 + idx * 50
        draw_bitmap_text(sheet, t_name, 28, ty, t_col, font_type="5x7")
        draw_bitmap_text(sheet, f"Structure: {t_trait}", 28, ty + 12, c_white, font_type="3x5")
        draw_bitmap_text(sheet, f"Engine Assets: {t_ex}", 28, ty + 22, c_muted, font_type="3x5")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(output_path)
    print(f"[Comparison Sheet] Saved Tree Comparison Sheet: {output_path}")
    return sheet


if __name__ == "__main__":
    out_dir = WORKSPACE_ROOT / "game_assets/evaluations"
    build_tree_comparison_sheet(out_dir / "tree_structural_comparison_sheet.png")
    build_revised_environment_scene(out_dir / "revised_environmental_scene.png")
