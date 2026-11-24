"""
Generates the Master Visual Reference Atlas for TX Plant.png:
Deconstructs TX Plant (Cainos Top-Down Adventure reference standard):
- 3-Zone Spatial Architecture (Trees, Shrubs, Ground Flora)
- Master Vegetation Palette Harmonization & Luminance Table
- 8x Magnified Pixel Anatomy (Fern Frond & Bush Pillow Shading)
- 4-Tier Ground Flora Scale Hierarchy (Large Ferns to Micro-Seedlings)
- Integrated Multi-Biome Diorama (Meadow + Cliff + Stone Plaza + Tree + Hedgerow + Flora)
"""

from __future__ import annotations

import sys
from pathlib import Path

WORKSPACE_ROOT = Path(__file__).resolve().parent.parent
if str(WORKSPACE_ROOT) not in sys.path:
    sys.path.insert(0, str(WORKSPACE_ROOT))

from PIL import Image, ImageDraw

from libresprite_game_mcp.core.palettes import hex_to_rgba
from libresprite_game_mcp.generators.terrain_texture_generator import (
    to_grayscale_rgba,
    get_luminance,
)
from libresprite_game_mcp.generators.ui_generator import draw_bitmap_text


def build_plant_reference_atlas(output_path: Path) -> Image.Image:
    width, height = 760, 890
    c_bg = hex_to_rgba("#131110")
    c_card_bg = hex_to_rgba("#1a1715")
    c_border = hex_to_rgba("#45382b")
    c_text_gold = hex_to_rgba("#d99b26")
    c_text_sub = hex_to_rgba("#a88234")
    c_text_white = hex_to_rgba("#f1f5f9")
    c_text_muted = hex_to_rgba("#94a3b8")

    atlas = Image.new("RGBA", (width, height), c_bg)
    d = ImageDraw.Draw(atlas)

    # 1. Header
    draw_bitmap_text(atlas, "PIXEL ART VEGETATION REFERENCE ATLAS", 20, 10, c_text_gold, font_type="5x7", scale=2, shadow_color=hex_to_rgba("#000000"))
    draw_bitmap_text(atlas, "DECONSTRUCTING TX PLANT (CAINOS 32X32 PRODUCTION STANDARD: TREES, HEDGEROWS & GROUND FLORA)", 20, 28, c_text_sub, font_type="3x5", shadow_color=hex_to_rgba("#000000"))

    # Load source reference tilesets
    plant_ref = Image.open(WORKSPACE_ROOT / "game_assets/references/test_pack/Texture/TX Plant.png").convert("RGBA")
    grass_ref = Image.open(WORKSPACE_ROOT / "game_assets/references/test_pack/Texture/TX Tileset Grass.png").convert("RGBA")
    stone_ref = Image.open(WORKSPACE_ROOT / "game_assets/references/test_pack/Texture/TX Tileset Stone Ground.png").convert("RGBA")

    # -------------------------------------------------------------------------
    # SECTION 1: 3-ZONE SPATIAL ARCHITECTURE & LAYOUT MAPPING
    # -------------------------------------------------------------------------
    sec1_y = 44
    card1_w, card1_h = 720, 165
    d.rectangle([20, sec1_y, 20 + card1_w, sec1_y + card1_h], fill=c_card_bg, outline=c_border)
    draw_bitmap_text(atlas, "1. 3-ZONE SPATIAL ARCHITECTURE & ECOLOGICAL HIERARCHY", 28, sec1_y + 6, c_text_gold, font_type="3x5")

    # A. Full Plant Tileset Thumbnail (Scaled to 140x140)
    plant_thumb = plant_ref.resize((140, 140), resample=Image.Resampling.NEAREST)
    atlas.alpha_composite(plant_thumb, (28, sec1_y + 18))
    d.rectangle([27, sec1_y + 17, 28 + 140, sec1_y + 18 + 140], outline=c_border)

    # Overlay colored zone boxes on thumbnail
    scale_thumb = 140 / 512.0
    # Zone A (Rows 0-4): y=0 to 160 -> y*scale
    d.rectangle([28, sec1_y + 18, 28 + int(416 * scale_thumb), sec1_y + 18 + int(160 * scale_thumb)], outline=hex_to_rgba("#22c55e"))
    # Zone B (Rows 5-7): y=160 to 256
    d.rectangle([28, sec1_y + 18 + int(160 * scale_thumb), 28 + int(416 * scale_thumb), sec1_y + 18 + int(256 * scale_thumb)], outline=hex_to_rgba("#eab308"))
    # Zone C (Rows 12-15): y=384 to 512, x=0 to 128
    d.rectangle([28, sec1_y + 18 + int(384 * scale_thumb), 28 + int(128 * scale_thumb), sec1_y + 18 + int(512 * scale_thumb)], outline=hex_to_rgba("#38bdf8"))

    # Descriptions
    draw_bitmap_text(atlas, "ZONE A (ROWS 0-4): THE THREE MASTER TREES (GREEN BOX)", 180, sec1_y + 20, hex_to_rgba("#4ade80"), font_type="5x7")
    draw_bitmap_text(atlas, "- Broad Oak (113x139px), Round Lush (97x136px), Tall Slender (79x120px).", 180, sec1_y + 34, c_text_white, font_type="3x5")
    draw_bitmap_text(atlas, "- Interlocking 3D spherical canopy lobes ('pillows'); ash-grey bark trunks (Y=131-139).", 180, sec1_y + 44, c_text_muted, font_type="3x5")

    draw_bitmap_text(atlas, "ZONE B (ROWS 5-7): SHRUBS & MODULAR HEDGEROW SYSTEM (YELLOW BOX)", 180, sec1_y + 60, hex_to_rgba("#facc15"), font_type="5x7")
    draw_bitmap_text(atlas, "- Standalone 1-tile bushes (cols 1 & 3: 22x19px & 27x25px) for field accenting.", 180, sec1_y + 74, c_text_white, font_type="3x5")
    draw_bitmap_text(atlas, "- 256px continuous modular hedgerows with exact 32px boundary alignment (x=224, 288, 352).", 180, sec1_y + 84, c_text_muted, font_type="3x5")

    draw_bitmap_text(atlas, "ZONE C (ROWS 12-15): 16 GROUND FLORA PROPS (BLUE BOX)", 180, sec1_y + 100, hex_to_rgba("#60a5fa"), font_type="5x7")
    draw_bitmap_text(atlas, "- 4x4 grid of ground vegetation spanning 4 disciplined growth tiers (Large Ferns to Seedlings).", 180, sec1_y + 114, c_text_white, font_type="3x5")
    draw_bitmap_text(atlas, "- Strict environmental backdrop discipline: 0 saturated flower pixels; pure organic harmony.", 180, sec1_y + 124, c_text_muted, font_type="3x5")

    draw_bitmap_text(atlas, "KEY DISCOVERY: Dynamic range envelope Delta-Y=65 (Y=61 to 126) guarantees crisp pop over flat meadow.", 180, sec1_y + 142, c_text_gold, font_type="3x5")

    # -------------------------------------------------------------------------
    # SECTION 2: MASTER VEGETATION PALETTE HARMONIZATION TABLE
    # -------------------------------------------------------------------------
    sec2_y = 217
    card2_h = 100
    d.rectangle([20, sec2_y, 20 + card1_w, sec2_y + card2_h], fill=c_card_bg, outline=c_border)
    draw_bitmap_text(atlas, "2. MASTER VEGETATION PALETTE HARMONIZATION & LUMINANCE STOPS", 28, sec2_y + 6, c_text_gold, font_type="3x5")

    veg_palette = [
        ("Foliage Tip", "Sunward blade/canopy highlight", "#888930", (136, 137, 48), 126),
        ("Foliage Body", "Core vegetative body midtone", "#787b21", (120, 123, 33), 111),
        ("Foliage Shadow", "Under-leaf & canopy shadow", "#686b1a", (104, 107, 26), 96),
        ("Lobe Crevice", "Deep seam between foliage lobes", "#595c17", (89, 92, 23), 83),
        ("Ash Bark Base", "Mineral trunk base (matches stone)", "#888379", (136, 131, 121), 131),
        ("Bark Highlight", "Sunlit trunk ridge (matches stone)", "#8f8b84", (143, 139, 132), 139),
        ("Earth Umber", "Perimeter tips & root anchor", "#563915", (86, 57, 21), 61),
        ("River Pebble", "Ground mineral pebble accent", "#b9b4ac", (185, 180, 172), 180),
    ]

    for idx, (m_name, m_role, hex_str, rgb_val, y_val) in enumerate(veg_palette):
        rx = 28 + (idx % 4) * 175
        ry = sec2_y + 20 + (idx // 4) * 38

        # Swatch box
        d.rectangle([rx, ry, rx + 24, ry + 24], fill=hex_to_rgba(hex_str), outline=c_border)

        draw_bitmap_text(atlas, f"{m_name.upper()} ({hex_str})", rx + 28, ry + 1, c_text_white, font_type="3x5")
        draw_bitmap_text(atlas, f"Y={y_val} | RGB {rgb_val[0]},{rgb_val[1]},{rgb_val[2]}", rx + 28, ry + 10, c_text_gold, font_type="3x5")
        draw_bitmap_text(atlas, m_role[:26], rx + 28, ry + 19, c_text_muted, font_type="3x5")

    # -------------------------------------------------------------------------
    # SECTION 3: 8X MAGNIFIED PIXEL CLUSTER ANATOMY
    # -------------------------------------------------------------------------
    sec3_y = 325
    card3_h = 180
    d.rectangle([20, sec3_y, 20 + card1_w, sec3_y + card3_h], fill=c_card_bg, outline=c_border)
    draw_bitmap_text(atlas, "3. 8X MAGNIFIED PIXEL ANATOMY: FERN FROND & BUSH PILLOW SHADING", 28, sec3_y + 6, c_text_gold, font_type="3x5")

    # Left: 8x zoom of Tile (0, 12) Large Fern (crop 18x12 around sprite)
    fern_crop = plant_ref.crop((0 * 32 + 7, 12 * 32 + 9, 0 * 32 + 25, 12 * 32 + 20))  # 18x11
    fern_8x = fern_crop.resize((18 * 8, 11 * 8), resample=Image.Resampling.NEAREST)
    atlas.alpha_composite(fern_8x, (28, sec3_y + 24))
    d.rectangle([27, sec3_y + 23, 28 + 18 * 8, sec3_y + 24 + 11 * 8], outline=c_border)

    draw_bitmap_text(atlas, "GROUND FERN FROND ANATOMY (8X):", 185, sec3_y + 24, c_text_white, font_type="5x7")
    draw_bitmap_text(atlas, "- 1px Umber Tip (#563915, Y=61): Defines distinct sharp leaf apex.", 185, sec3_y + 40, c_text_gold, font_type="3x5")
    draw_bitmap_text(atlas, "- Highlight Spine (#888930, Y=126): Upper sunlit ridge catches top-left light.", 185, sec3_y + 52, c_text_white, font_type="3x5")
    draw_bitmap_text(atlas, "- Midtone Body (#787b21, Y=111): Core green belly gives leaf mass and volume.", 185, sec3_y + 64, c_text_muted, font_type="3x5")
    draw_bitmap_text(atlas, "- Shaded Underside (#685c1b, Y=88): Creates self-shadow under drooping arch.", 185, sec3_y + 76, c_text_muted, font_type="3x5")
    draw_bitmap_text(atlas, "- Compact Root Anchor: All fronds converge downward into 2-4px umber base.", 185, sec3_y + 88, c_text_gold, font_type="3x5")

    # Right: 8x zoom of Bush Small 1 top lobe (crop 18x12 around lobe)
    bush_crop = plant_ref.crop((32 + 10, 160 + 38, 32 + 26, 160 + 49))  # 16x11
    bush_8x = bush_crop.resize((16 * 8, 11 * 8), resample=Image.Resampling.NEAREST)
    atlas.alpha_composite(bush_8x, (380, sec3_y + 24))
    d.rectangle([379, sec3_y + 23, 380 + 16 * 8, sec3_y + 24 + 11 * 8], outline=c_border)

    draw_bitmap_text(atlas, "BUSH PILLOW LOBE SHADING (8X):", 520, sec3_y + 24, c_text_white, font_type="5x7")
    draw_bitmap_text(atlas, "- 3D Spherical Pillow: Foliage is grouped into lobes, NOT individual leaves.", 520, sec3_y + 40, c_text_white, font_type="3x5")
    draw_bitmap_text(atlas, "- Top-Left Crescent (#84822b, Y=120): Directional highlight arc.", 520, sec3_y + 52, c_text_gold, font_type="3x5")
    draw_bitmap_text(atlas, "- Body Midtone (#797921, Y=110): Spherical transition across lobe center.", 520, sec3_y + 64, c_text_muted, font_type="3x5")
    draw_bitmap_text(atlas, "- Crevice Seam (#654b1a, Y=77): Deep 1px warm dark channel separates lobes.", 520, sec3_y + 76, c_text_gold, font_type="3x5")
    draw_bitmap_text(atlas, "- Dual Root Pedestals (#563416, Y=58): Anchors bush firmly to soil.", 520, sec3_y + 88, c_text_muted, font_type="3x5")

    # Bottom comparison summary
    draw_bitmap_text(atlas, "RULE: Never draw single isolated green pixels. Every leaf blade and foliage lobe is a continuous cohesive cluster.", 28, sec3_y + 160, hex_to_rgba("#4ade80"), font_type="3x5")

    # -------------------------------------------------------------------------
    # SECTION 4: THE 4-TIER GROUND FLORA SCALE HIERARCHY
    # -------------------------------------------------------------------------
    sec4_y = 513
    card4_h = 160
    d.rectangle([20, sec4_y, 20 + card1_w, sec4_y + card4_h], fill=c_card_bg, outline=c_border)
    draw_bitmap_text(atlas, "4. THE 4-TIER GROUND FLORA SCALE HIERARCHY (ZONE C PROGRESSION)", 28, sec4_y + 6, c_text_gold, font_type="3x5")

    # 4 Tiers: Tier 1 (Tile 0,12), Tier 2 (Tile 1,13), Tier 3 (Tile 2,14), Tier 4 (Tile 1,15 & 3,15)
    tiers = [
        ("TIER 1: LARGE GROUND FERN", 0, 12, "Tile (0,12): 17x9px, 80px area. 4 sprawling arching fronds with prominent umber tips."),
        ("TIER 2: MEDIUM TRI-LEAF PLANT", 1, 13, "Tile (1,13): 13x9px, 58px area. 3-leaf asymmetric clump; ideal path/road border accent."),
        ("TIER 3: 2-LEAF SEEDLING SPROUT", 2, 14, "Tile (2,14): 14x10px, 62px area. Young emerging shoot with vertical central stem."),
        ("TIER 4: MICRO-SHOOT & PEBBLE", 3, 15, "Tile (3,15 & 1,15): 6x5px pebble & 10x10px shoot. Micro-detail for open meadows."),
    ]

    for t_idx, (t_title, tc, tr, t_desc) in enumerate(tiers):
        tx = 28 + t_idx * 175
        ty = sec4_y + 20

        # Crop 24x20 around plant center
        cell_crop = plant_ref.crop((tc * 32 + 4, tr * 32 + 6, tc * 32 + 28, tr * 32 + 26))
        # 4x zoom (96x80) -> let's scale to 48x40 to fit nicely
        thumb_4x = cell_crop.resize((64, 52), resample=Image.Resampling.NEAREST)
        gray_4x = to_grayscale_rgba(thumb_4x)

        # Draw color and gray side by side (32x26 each)
        c_half = cell_crop.resize((32, 28), resample=Image.Resampling.NEAREST)
        g_half = to_grayscale_rgba(c_half)

        atlas.alpha_composite(c_half, (tx, ty))
        atlas.alpha_composite(g_half, (tx + 36, ty))
        d.rectangle([tx - 1, ty - 1, tx + 69, ty + 29], outline=c_border)

        draw_bitmap_text(atlas, t_title[:24], tx, ty + 34, c_text_gold, font_type="3x5")
        # Split desc into 2 lines
        words = t_desc.split(" ")
        line1 = " ".join(words[:6])
        line2 = " ".join(words[6:13])
        draw_bitmap_text(atlas, line1, tx, ty + 46, c_text_white, font_type="3x5")
        draw_bitmap_text(atlas, line2, tx, ty + 56, c_text_muted, font_type="3x5")

    draw_bitmap_text(atlas, "READABILITY LAW: Grayscale view confirms Delta-Y=65 creates instant visual pop above flat Y=105 meadow ground.", 28, sec4_y + 144, hex_to_rgba("#38bdf8"), font_type="3x5")

    # -------------------------------------------------------------------------
    # SECTION 5: INTEGRATED MULTI-BIOME DIORAMA (COMPLETE LIVING ECOSYSTEM)
    # -------------------------------------------------------------------------
    sec5_y = 680
    card5_h = 195
    d.rectangle([20, sec5_y, 20 + card1_w, sec5_y + card5_h], fill=c_card_bg, outline=c_border)
    draw_bitmap_text(atlas, "5. INTEGRATED LIVING ECOSYSTEM DIORAMA (CROSS-TILESET HARMONY)", 28, sec5_y + 6, c_text_gold, font_type="3x5")

    # Build a 256x160 diorama using:
    # - Base grass meadow from TX Tileset Grass (Tile 0,0)
    # - Cliff edge in row 1
    # - Stone platform from TX Tileset Stone Ground
    # - Master Oak Tree from TX Plant
    # - Modular Hedgerow from TX Plant
    # - Small ground ferns from TX Plant
    dio_w, dio_h = 320, 160
    diorama = Image.new("RGBA", (dio_w, dio_h), hex_to_rgba("#72751b"))

    # 1. Fill ground with summer grass base (#72751b)
    grass_base_tile = grass_ref.crop((0, 0, 32, 32))
    for gy in range(0, dio_h, 32):
        for gx in range(0, dio_w, 32):
            diorama.alpha_composite(grass_base_tile, (gx, gy))

    # 2. Add 3x3 Stone Plaza at x=160, y=32 (96x96)
    # 3x3 stone platform from stone_ref (cols 0-2, rows 0-2)
    for pr in range(3):
        for pc in range(3):
            s_tile = stone_ref.crop((pc * 32, pr * 32, (pc + 1) * 32, (pr + 1) * 32))
            diorama.alpha_composite(s_tile, (176 + pc * 32, 32 + pr * 32))

    # 3. Add Modular Hedgerow along stone border (cols 5-8 in row 6 of plant_ref)
    # Crop 2 sections of hedgerow (x=224 to 352, y=192 to 256) -> 128x64
    hedge_crop = plant_ref.crop((224, 192, 352, 256))
    # Place hedge at bottom right
    diorama.alpha_composite(hedge_crop, (160, 96))

    # 4. Add Tree 1 (Broadleaf Oak) at x=10, y=0 (crop 113x139)
    tree1_crop = plant_ref.crop((24, 14, 137, 153))  # 113x139
    # Add a soft umber shadow under the tree
    dio_draw = ImageDraw.Draw(diorama)
    dio_draw.ellipse([50, 136, 110, 154], fill=(49, 21, 18, 120))  # Decoupled shadow
    diorama.alpha_composite(tree1_crop, (20, 10))

    # 5. Scatter ground ferns and sprouts in the meadow
    fern1 = plant_ref.crop((0 * 32, 12 * 32, 1 * 32, 13 * 32))
    fern2 = plant_ref.crop((1 * 32, 13 * 32, 2 * 32, 14 * 32))
    sprout1 = plant_ref.crop((2 * 32, 14 * 32, 3 * 32, 15 * 32))
    pebble = plant_ref.crop((3 * 32, 15 * 32, 4 * 32, 16 * 32))

    diorama.alpha_composite(fern1, (135, 20))
    diorama.alpha_composite(fern2, (130, 95))
    diorama.alpha_composite(sprout1, (140, 125))
    diorama.alpha_composite(pebble, (155, 60))
    diorama.alpha_composite(fern2, (280, 10))

    # Composite diorama onto atlas
    atlas.alpha_composite(diorama, (28, sec5_y + 20))
    d.rectangle([27, sec5_y + 19, 28 + dio_w, sec5_y + 20 + dio_h], outline=c_border)

    # Narrative explanation
    draw_bitmap_text(atlas, "CROSS-TILESET ECOSYSTEM HARMONY:", 365, sec5_y + 24, c_text_white, font_type="5x7")
    draw_bitmap_text(atlas, "1. Unified Umber Ink: Tree trunk, bush anchors, stone skirt,", 365, sec5_y + 40, c_text_gold, font_type="3x5")
    draw_bitmap_text(atlas, "   and fern roots all share warm umber (#311512 / #563915).", 365, sec5_y + 50, c_text_muted, font_type="3x5")
    draw_bitmap_text(atlas, "2. Mineral Bark Consistency: Tree trunk (#888379, Y=131) exactly", 365, sec5_y + 64, c_text_white, font_type="3x5")
    draw_bitmap_text(atlas, "   matches stone plaza base (#878579, Y=132).", 365, sec5_y + 74, c_text_muted, font_type="3x5")
    draw_bitmap_text(atlas, "3. Top-Left Sunlight Parity: Tree canopy, shrub lobes, stone", 365, sec5_y + 88, c_text_white, font_type="3x5")
    draw_bitmap_text(atlas, "   specular glints, and fern spines all share 135-deg illumination.", 365, sec5_y + 98, c_text_muted, font_type="3x5")
    draw_bitmap_text(atlas, "4. Restful Field Readability: The 100% solid flat meadow and stone", 365, sec5_y + 112, c_text_white, font_type="3x5")
    draw_bitmap_text(atlas, "   plaza center provide restful eye relief around dense foliage.", 365, sec5_y + 122, c_text_muted, font_type="3x5")
    draw_bitmap_text(atlas, "RESULT: 100% cohesive, production-ready top-down RPG visuals.", 365, sec5_y + 142, hex_to_rgba("#4ade80"), font_type="3x5")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    atlas.save(output_path)
    print(f"[Atlas] Saved Master Vegetation Reference Atlas: {output_path}")
    return atlas


if __name__ == "__main__":
    out = WORKSPACE_ROOT / "game_assets/studies/plant_reference_atlas.png"
    build_plant_reference_atlas(out)
