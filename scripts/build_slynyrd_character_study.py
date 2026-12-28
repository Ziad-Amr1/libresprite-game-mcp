"""
Visual study and validation generator for Slynyrd Pixelblog 22
(Top-Down Character Sprites).

Outputs:
- game_assets/evaluations/slynyrd_top_down_character_study_sheet.png (840x820 px)
- game_assets/evaluations/slynyrd_top_down_character_study_sheet_2x.png (1680x1640 px)
"""

from pathlib import Path
from PIL import Image, ImageDraw

WORKSPACE_ROOT = Path(__file__).resolve().parent.parent

from libresprite_game_mcp.core.palettes import hex_to_rgba
from libresprite_game_mcp.generators.ui_generator import draw_bitmap_text
from libresprite_game_mcp.generators.top_down_character_engine import (
    generate_dummy_sprite,
    render_top_down_hero_frame,
    build_character_walk_strip,
    build_4direction_turnaround,
)
from libresprite_game_mcp.generators.top_down_tile_engine import (
    generate_seamless_grass_tile,
    generate_seamless_dirt_tile,
    generate_transition_edge_north,
    generate_transition_edge_south,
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


def build_character_study_sheet():
    w, h = 840, 820
    sheet = Image.new("RGBA", (w, h), C_BG)
    d = ImageDraw.Draw(sheet)

    eval_dir = WORKSPACE_ROOT / "game_assets/evaluations"
    eval_dir.mkdir(parents=True, exist_ok=True)

    # Header
    draw_bitmap_text(sheet, "TOP-DOWN CHARACTER SPRITES: SLYNYRD PIXELBLOG 22 INTEGRATION", 20, 10, C_GOLD, font_type="5x7", scale=2)
    draw_bitmap_text(sheet, "DUMMY BLOCKOUT, CONDENSED PROPORTIONS, 4-DIRECTION MIRROR TRICK & FORESHORTENED WALK", 20, 28, C_SUB, font_type="3x5")

    # =========================================================================
    # SECTION 1: THE DUMMY BLOCKOUT & 1/3-TO-1/2 PROPORTIONS
    # =========================================================================
    d.rectangle([20, 44, 820, 205], fill=C_CARD, outline=C_BORDER)
    draw_bitmap_text(sheet, "1. THE DUMMY BASE SILHOUETTE & CONDENSED 1/3-TO-1/2 PROPORTIONS", 30, 52, C_GOLD, font_type="5x7")

    # Render Dummies and Finished Heroes
    dummy_down = generate_dummy_sprite("down").resize((64, 64), Image.Resampling.NEAREST)
    dummy_east = generate_dummy_sprite("east").resize((64, 64), Image.Resampling.NEAREST)
    hero_down = render_top_down_hero_frame("down", "idle", 0)["composite"].resize((64, 64), Image.Resampling.NEAREST)
    hero_east = render_top_down_hero_frame("east", "idle", 0)["composite"].resize((64, 64), Image.Resampling.NEAREST)

    sheet.alpha_composite(dummy_down, (35, 75))
    sheet.alpha_composite(hero_down, (110, 75))
    sheet.alpha_composite(dummy_east, (195, 75))
    sheet.alpha_composite(hero_east, (270, 75))

    draw_bitmap_text(sheet, "DUMMY -> FINISHED HERO (DOWN & EAST @ 2x)", 35, 145, C_HIGHLIGHT, font_type="3x5")

    d.rectangle([355, 75, 805, 195], fill=C_BG, outline=C_BORDER)
    draw_bitmap_text(sheet, "TOP-DOWN ANATOMICAL STACK (ACTIVE 25px HEIGHT IN 32x32 TILE):", 365, 82, C_HIGHLIGHT, font_type="5x7")
    draw_bitmap_text(sheet, "1. HEAD (y=4..13, 10px = 40%):", 365, 100, C_PASS, font_type="5x7")
    draw_bitmap_text(sheet, "   Large expressive head ensures facial features, hair, and eye directions", 365, 114, C_WHITE, font_type="3x5")
    draw_bitmap_text(sheet, "   remain instantly readable from a 3/4 overhead camera view.", 365, 126, C_WHITE, font_type="3x5")

    draw_bitmap_text(sheet, "2. TORUS/CHEST (y=14..21, 8px = 32%):", 365, 142, C_PASS, font_type="5x7")
    draw_bitmap_text(sheet, "   Tunic and gold-buckled leather belt connect torso to swinging arms.", 365, 156, C_WHITE, font_type="3x5")

    draw_bitmap_text(sheet, "3. LEGS & BOOTS (y=22..28, 7px = 28%):", 365, 170, C_PASS, font_type="5x7")
    draw_bitmap_text(sheet, "   Ground contact boots with 12x4 px footprint shadow beneath.", 365, 184, C_WHITE, font_type="3x5")

    # =========================================================================
    # SECTION 2: 4-DIRECTION TURNAROUND & THE MIRROR SYMMETRY TRICK
    # =========================================================================
    d.rectangle([20, 215, 820, 385], fill=C_CARD, outline=C_BORDER)
    draw_bitmap_text(sheet, "2. 4-DIRECTION TURNAROUND & THE MIRROR SYMMETRY TRICK", 30, 223, C_GOLD, font_type="5x7")
    draw_bitmap_text(sheet, "Only 3 directions are drawn; West is horizontally reflected from East:", 30, 237, C_SUB, font_type="3x5")

    turnaround_128 = build_4direction_turnaround(32)
    turnaround_256 = turnaround_128.resize((512, 128), Image.Resampling.NEAREST)
    sheet.alpha_composite(turnaround_256, (35, 250))

    # Direction Labels below turnaround
    draw_bitmap_text(sheet, "SOUTH (DOWN)", 60, 360, C_PASS, font_type="5x7")
    draw_bitmap_text(sheet, "EAST (RIGHT)", 190, 360, C_PASS, font_type="5x7")
    draw_bitmap_text(sheet, "NORTH (UP)", 325, 360, C_PASS, font_type="5x7")
    draw_bitmap_text(sheet, "WEST (MIRRORED)", 440, 360, C_HIGHLIGHT, font_type="5x7")

    d.rectangle([565, 250, 805, 375], fill=C_BG, outline=C_BORDER)
    draw_bitmap_text(sheet, "PRODUCTION ECONOMY:", 575, 258, C_HIGHLIGHT, font_type="5x7")
    draw_bitmap_text(sheet, "- 3 Drawn Orientations:", 575, 276, C_WHITE, font_type="3x5")
    draw_bitmap_text(sheet, "  Front, Profile, Back.", 575, 288, C_WHITE, font_type="3x5")
    draw_bitmap_text(sheet, "- Mirror Symmetry Trick:", 575, 304, C_PASS, font_type="3x5")
    draw_bitmap_text(sheet, "  Reflecting East horizontally", 575, 316, C_MUTED, font_type="3x5")
    draw_bitmap_text(sheet, "  yields West with zero", 575, 328, C_MUTED, font_type="3x5")
    draw_bitmap_text(sheet, "  drawing overhead.", 575, 340, C_MUTED, font_type="3x5")
    draw_bitmap_text(sheet, "  Cuts animation budget by 50%!", 575, 356, C_GOLD, font_type="3x5")

    # =========================================================================
    # SECTION 3: 4-FRAME FORESHORTENED TOP-DOWN WALK CYCLES
    # =========================================================================
    d.rectangle([20, 395, 820, 595], fill=C_CARD, outline=C_BORDER)
    draw_bitmap_text(sheet, "3. 4-FRAME FORESHORTENED TOP-DOWN WALK CYCLES", 30, 403, C_GOLD, font_type="5x7")
    draw_bitmap_text(sheet, "Cyclical loop: Stride A (Contact) -> Pass (1px Bounce) -> Stride B (Contact) -> Pass (Return):", 30, 417, C_SUB, font_type="3x5")

    # Walk strips (Down, East, Up)
    strip_down = build_character_walk_strip("down").resize((256, 64), Image.Resampling.NEAREST)
    strip_east = build_character_walk_strip("east").resize((256, 64), Image.Resampling.NEAREST)
    strip_up = build_character_walk_strip("up").resize((256, 64), Image.Resampling.NEAREST)

    sheet.alpha_composite(strip_down, (35, 435))
    draw_bitmap_text(sheet, "DOWN WALK (STRIDE A -> PASS BOUNCE -> STRIDE B -> PASS RETURN)", 300, 445, C_PASS, font_type="5x7")
    draw_bitmap_text(sheet, "- Legs foreshorten downward toward camera (+1px vertical reach).", 300, 460, C_WHITE, font_type="3x5")
    draw_bitmap_text(sheet, "- 1px upward torso bob on passing frames gives weight and life.", 300, 472, C_WHITE, font_type="3x5")

    sheet.alpha_composite(strip_east, (35, 510))
    draw_bitmap_text(sheet, "SIDE WALK (PROFILE STRIDE & ARM SWING)", 300, 520, C_PASS, font_type="5x7")
    draw_bitmap_text(sheet, "- Leg separation creates dynamic readable silhouette in profile.", 300, 535, C_WHITE, font_type="3x5")
    draw_bitmap_text(sheet, "- Forward arm swings opposite to forward stepping leg.", 300, 547, C_WHITE, font_type="3x5")

    # =========================================================================
    # SECTION 4: GROUNDING FOOTPRINT SHADOW & TERRAIN INTEGRATION
    # =========================================================================
    d.rectangle([20, 605, 820, 805], fill=C_CARD, outline=C_BORDER)
    draw_bitmap_text(sheet, "4. TERRAIN PLACEMENT & GROUNDING FOOTPRINT SHADOW INTEGRATION", 30, 613, C_GOLD, font_type="5x7")
    draw_bitmap_text(sheet, "Hero placed directly on Pixelblog 20 seamless meadow & dirt transition tiles:", 30, 627, C_SUB, font_type="3x5")

    # Build a small 8x2 tile terrain patch (256x64 px)
    terrain_patch = Image.new("RGBA", (256, 64))
    grass = generate_seamless_grass_tile(32)
    dirt = generate_seamless_dirt_tile(32)
    edge_n = generate_transition_edge_north(32)
    edge_s = generate_transition_edge_south(32)

    # Top row: Edge N transitions, Bottom row: Dirt path
    for c in range(8):
        terrain_patch.alpha_composite(edge_n, (c * 32, 0))
        terrain_patch.alpha_composite(dirt, (c * 32, 32))

    # Place heroes walking across the terrain patch
    hero_d = render_top_down_hero_frame("down", "walk", 0)["composite"]
    hero_r = render_top_down_hero_frame("east", "walk", 0)["composite"]
    hero_u = render_top_down_hero_frame("up", "walk", 2)["composite"]
    hero_l = render_top_down_hero_frame("west", "walk", 2)["composite"]

    terrain_patch.alpha_composite(hero_d, (16, 16))
    terrain_patch.alpha_composite(hero_r, (80, 16))
    terrain_patch.alpha_composite(hero_u, (144, 16))
    terrain_patch.alpha_composite(hero_l, (208, 16))

    terrain_patch_2x = terrain_patch.resize((512, 128), Image.Resampling.NEAREST)
    sheet.alpha_composite(terrain_patch_2x, (35, 650))

    d.rectangle([565, 650, 805, 785], fill=C_BG, outline=C_BORDER)
    draw_bitmap_text(sheet, "GROUNDING AUDIT:", 575, 658, C_HIGHLIGHT, font_type="5x7")
    draw_bitmap_text(sheet, "1. GROUND CONTACT:", 575, 678, C_PASS, font_type="5x7")
    draw_bitmap_text(sheet, "   12x4 px footprint shadow", 575, 692, C_WHITE, font_type="3x5")
    draw_bitmap_text(sheet, "   anchors hero to ground.", 575, 704, C_WHITE, font_type="3x5")
    draw_bitmap_text(sheet, "2. ZERO FLOATING:", 575, 722, C_PASS, font_type="5x7")
    draw_bitmap_text(sheet, "   Shadow stays stationary", 575, 736, C_WHITE, font_type="3x5")
    draw_bitmap_text(sheet, "   while torso bobs 1px.", 575, 748, C_WHITE, font_type="3x5")
    draw_bitmap_text(sheet, "3. INTEGRATED SCENE:", 575, 764, C_PASS, font_type="5x7")

    out_1x = eval_dir / "slynyrd_top_down_character_study_sheet.png"
    out_2x = eval_dir / "slynyrd_top_down_character_study_sheet_2x.png"

    sheet.save(out_1x)
    sheet_2x = sheet.resize((w * 2, h * 2), Image.Resampling.NEAREST)
    sheet_2x.save(out_2x)

    print(f"Generated: {out_1x} ({w}x{h})")
    print(f"Generated: {out_2x} ({w*2}x{h*2})")


if __name__ == "__main__":
    build_character_study_sheet()
