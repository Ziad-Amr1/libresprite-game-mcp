"""
Generates the visual study and comparison sheet for Slynyrd Pixelblog 21
(Top-Down Objects & Environment Techniques).
Outputs:
- game_assets/evaluations/slynyrd_top_down_study_sheet.png (840x700 px)
- game_assets/evaluations/slynyrd_top_down_study_sheet_2x.png (1680x1400 px)
"""

from pathlib import Path
from PIL import Image, ImageDraw

WORKSPACE_ROOT = Path(__file__).resolve().parent.parent

from libresprite_game_mcp.core.palettes import hex_to_rgba
from libresprite_game_mcp.generators.ui_generator import draw_bitmap_text
from libresprite_game_mcp.generators.terrain_texture_generator import to_grayscale_rgba
from libresprite_game_mcp.generators.organic_vegetation_engine import (
    generate_anatomical_oak_tree,
)
from libresprite_game_mcp.generators.top_down_object_engine import (
    generate_modular_canopy_tree,
    generate_blocked_rock_medium,
    generate_blocked_rock_small,
    generate_blocked_rock_large,
    build_dense_forest_wall,
)

C_BG = hex_to_rgba("#131110")
C_CARD = hex_to_rgba("#1a1715")
C_BORDER = hex_to_rgba("#45382b")
C_GOLD = hex_to_rgba("#d99b26")
C_SUB = hex_to_rgba("#a88234")
C_WHITE = hex_to_rgba("#f1f5f9")
C_MUTED = hex_to_rgba("#94a3b8")
C_PASS = hex_to_rgba("#4ade80")
C_HIGHLIGHT = hex_to_rgba("#38bdf8")


def build_slynyrd_study_sheet():
    w, h = 840, 720
    sheet = Image.new("RGBA", (w, h), C_BG)
    d = ImageDraw.Draw(sheet)

    # Header
    draw_bitmap_text(sheet, "TOP-DOWN 3/4 OBJECT STUDY: SLYNYRD PIXELBLOG 21 INTEGRATION", 20, 10, C_GOLD, font_type="5x7", scale=2)
    draw_bitmap_text(sheet, "PRACTICAL ANALYSIS: MODULAR VS LANDMARK TREES, ROCK BLOCKING & FOOTPRINT SHADOWS", 20, 28, C_SUB, font_type="3x5")

    eval_dir = WORKSPACE_ROOT / "game_assets/evaluations"
    eval_dir.mkdir(parents=True, exist_ok=True)

    # =========================================================================
    # SECTION 1: DUAL TREE PHILOSOPHY (MODULAR FOREST VS LANDMARK HERO)
    # =========================================================================
    d.rectangle([20, 44, 820, 248], fill=C_CARD, outline=C_BORDER)
    draw_bitmap_text(sheet, "1. DUAL TREE DESIGN APPROACH: MODULAR CANOPY VS LANDMARK HERO TREE", 30, 52, C_GOLD, font_type="5x7")

    # A. Modular Repeatable Canopy Tree (48x64)
    mod_data = generate_modular_canopy_tree()
    mod_tree = mod_data["sprite"]
    mod_sh = mod_data["shadow"]

    # Preview single modular tree + shadow
    single_prev = Image.new("RGBA", (48, 64), (0, 0, 0, 0))
    single_prev.alpha_composite(mod_sh, (0, 0))
    single_prev.alpha_composite(mod_tree, (0, 0))
    single_2x = single_prev.resize((48 * 2, 64 * 2), Image.Resampling.NEAREST)
    sheet.alpha_composite(single_2x, (35, 72))

    draw_bitmap_text(sheet, "A. MODULAR CANOPY TREE (48x64)", 145, 72, C_PASS, font_type="5x7")
    draw_bitmap_text(sheet, "- Symmetrical, rounded ball canopy for visual stability.", 145, 88, C_WHITE, font_type="3x5")
    draw_bitmap_text(sheet, "- Fits clean 32x32 footprint; tiles seamlessly in staggered rows.", 145, 100, C_WHITE, font_type="3x5")
    draw_bitmap_text(sheet, "- Purpose: Boundary walls, dense forest backgrounds, mass foliage.", 145, 112, C_MUTED, font_type="3x5")

    # Dense Forest Wall preview (repeating modular trees)
    forest_wall = build_dense_forest_wall(width=160, height=96)
    sheet.alpha_composite(forest_wall, (35, 140))
    draw_bitmap_text(sheet, "Forest Wall: Staggered repetition without gaps", 35, 234, C_MUTED, font_type="3x5")

    # B. Landmark Spreading Oak Tree (112x128)
    oak_data = generate_anatomical_oak_tree()
    oak_sp = oak_data["sprite"]
    oak_sh = oak_data["shadow"]
    oak_prev = Image.new("RGBA", (112, 128), (0, 0, 0, 0))
    oak_prev.alpha_composite(oak_sh, (0, 0))
    oak_prev.alpha_composite(oak_sp, (0, 0))
    # Display at 1x
    sheet.alpha_composite(oak_prev, (500, 72))

    draw_bitmap_text(sheet, "B. LANDMARK HERO TREE (112x128)", 625, 72, C_HIGHLIGHT, font_type="5x7")
    draw_bitmap_text(sheet, "- Unique, asymmetrical bough armature.", 625, 88, C_WHITE, font_type="3x5")
    draw_bitmap_text(sheet, "- Buttress root flare anchoring in soil.", 625, 100, C_WHITE, font_type="3x5")
    draw_bitmap_text(sheet, "- Visible branch scaffold + sky-holes.", 625, 112, C_WHITE, font_type="3x5")
    draw_bitmap_text(sheet, "- Purpose: Town landmarks, sacred groves.", 625, 124, C_MUTED, font_type="3x5")
    draw_bitmap_text(sheet, "- Use sparingly (never repeated in rows).", 625, 136, C_MUTED, font_type="3x5")

    # =========================================================================
    # SECTION 2: ROCK CONSTRUCTION VIA THE 4-STEP BLOCKING TECHNIQUE
    # =========================================================================
    d.rectangle([20, 258, 820, 460], fill=C_CARD, outline=C_BORDER)
    draw_bitmap_text(sheet, "2. ROCK CONSTRUCTION VIA SLYNYRD'S 4-STEP BLOCKING TECHNIQUE", 30, 266, C_GOLD, font_type="5x7")

    rock_data = generate_blocked_rock_medium()
    steps = rock_data["steps"]
    step_titles = [
        ("STEP 1: SILHOUETTE BLOCK-IN", "Solid local color base (#878579). Establishes readable angular mass & wide stable footprint."),
        ("STEP 2: PRIMARY LIGHT/DARK SPLIT", "Chisels volumetric planes with 135 deg light: sunlit facet (#8e8c81) vs shadow facet (#7b766e)."),
        ("STEP 3: CREVICE FURROWS & SEAMS", "Internal mortar fissure lines (#645e52) separate planes; deep contact anchor (#311512) at base."),
        ("STEP 4: SPECULAR RIDGE HIGHLIGHTS", "1-2px glint pixels (#98968e) along sunward facet ridges. Complete 3D volumetric boulder."),
    ]

    for idx, (img, (s_title, s_desc)) in enumerate(zip(steps, step_titles)):
        bx = 35 + idx * 195
        by = 286
        # Show at 2x zoom (64x64)
        scaled_step = img.resize((64, 64), Image.Resampling.NEAREST)
        sheet.alpha_composite(scaled_step, (bx, by))
        d.rectangle([bx - 1, by - 1, bx + 64, by + 64], outline=C_BORDER)

        draw_bitmap_text(sheet, f"STEP {idx+1}", bx, by + 70, C_PASS, font_type="5x7")
        draw_bitmap_text(sheet, s_title.split(": ")[1], bx, by + 82, C_WHITE, font_type="3x5")

    # Rock scale family preview at bottom of Section 2
    r_small = generate_blocked_rock_small()["sprite"].resize((32, 32), Image.Resampling.NEAREST)
    r_large = generate_blocked_rock_large()["sprite"].resize((64, 42), Image.Resampling.NEAREST)
    sheet.alpha_composite(r_small, (500, 400))
    sheet.alpha_composite(r_large, (550, 395))
    draw_bitmap_text(sheet, "Rock Scale Family: Pebble (16x16), Boulder (32x32), Outcrop (48x32) all sharing identical palette.", 35, 436, C_MUTED, font_type="3x5")

    # =========================================================================
    # SECTION 3: SHADOW TECHNIQUE (SUBTLE FOOTPRINT-CONTAINED DECALS)
    # =========================================================================
    d.rectangle([20, 470, 820, 595], fill=C_CARD, outline=C_BORDER)
    draw_bitmap_text(sheet, "3. SLYNYRD SHADOW TECHNIQUE: SUBTLE, TIGHT FOOTPRINT DECALS", 30, 478, C_GOLD, font_type="5x7")

    shadow_tenets = [
        ("A. Prevent Tile Interference:", "Shadows must be subtle and tightly contained under the object's base, avoiding long spillovers that cross into neighboring tiles or walking paths.", C_PASS),
        ("B. Decoupled Shadow Layer:", "Managing shadows on a separate layer allows underlying ground tiles (grass, cobblestones, dirt) to maintain proper texture without baked-in darkness.", C_PASS),
        ("C. Consistent Light Direction:", "Light source strictly at 135 deg (top-left key light). All shadows offset subtly south-east (+X, +Y) with a dense contact core under the base.", C_PASS),
        ("D. Zero Artificial Ground Shadows:", "Flat ground paving tiles have intrinsic surface shading and mortar crevices; they do NOT cast shadows upon themselves.", C_PASS),
    ]
    for idx, (st_title, st_desc, st_col) in enumerate(shadow_tenets):
        sy = 498 + idx * 23
        draw_bitmap_text(sheet, st_title, 35, sy, st_col, font_type="5x7")
        draw_bitmap_text(sheet, st_desc, 230, sy, C_WHITE, font_type="3x5")

    # =========================================================================
    # SECTION 4: TILEMAP INTEGRATION & GRID ADAPTATION (32x32 METRIC)
    # =========================================================================
    d.rectangle([20, 605, 820, 705], fill=C_CARD, outline=C_BORDER)
    draw_bitmap_text(sheet, "4. 32x32 GRID ADAPTATION & PRACTICAL IMPLEMENTATION PLAN", 30, 613, C_GOLD, font_type="5x7")

    grid_notes = [
        "1. Grid Footprint Alignment: While Slynyrd used 16x16 tiles, our project uses a 32x32 integer metric.",
        "   - Standard Boulder = 1x1 tile footprint (32x32 px). Large Outcrop = 1.5x1 tile (48x32 px). Modular Tree = 1x1 tile base (32x32 px).",
        "2. Ground Footprint vs Screen Extrusion: Footprint (Z=0) determines navmesh and depth sorting; vertical mass extrudes in -Y.",
        "3. Integration into Generator: Incorporate blocked rocks into meadows and cliff footings; use modular trees for forest perimeters.",
    ]
    for idx, note in enumerate(grid_notes):
        draw_bitmap_text(sheet, note, 35, 630 + idx * 16, C_WHITE, font_type="3x5")

    sheet_path = eval_dir / "slynyrd_top_down_study_sheet.png"
    sheet.save(sheet_path)
    print(f"[Study Sheet] Saved {sheet_path}")

    # 2x zoom for high-res inspection
    z2 = sheet.resize((w * 2, h * 2), Image.Resampling.NEAREST)
    z2_path = eval_dir / "slynyrd_top_down_study_sheet_2x.png"
    z2.save(z2_path)
    print(f"[Study Sheet] Saved {z2_path}")

    return sheet


if __name__ == "__main__":
    build_slynyrd_study_sheet()
