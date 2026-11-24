"""
Generates the Master Visual Reference Atlas:
Deconstructs TX Tileset Grass and TX Tileset Stone Ground into:
- 8x8 Functional Zone Architecture
- Cross-Tileset Palette Harmonization Table
- 8x Magnified Pixel Cluster Anatomy
- 3x3 Stone Platform Autotiling (Color & Grayscale)
- Integrated Multi-Biome Diorama (Grass + Cliff + Stone Walkway + Stairs)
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


def build_reference_atlas(output_path: Path) -> Image.Image:
    width, height = 760, 780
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
    draw_bitmap_text(atlas, "PIXEL ART TILESET REFERENCE ATLAS", 20, 10, c_text_gold, font_type="5x7", scale=2, shadow_color=hex_to_rgba("#000000"))
    draw_bitmap_text(atlas, "DECONSTRUCTING TX TILESET GRASS & TX TILESET STONE GROUND (CAINOS 32X32 PRODUCTION STANDARD)", 20, 28, c_text_sub, font_type="3x5", shadow_color=hex_to_rgba("#000000"))

    # Load source reference tilesets
    grass_ref = Image.open(WORKSPACE_ROOT / "game_assets/references/test_pack/Texture/TX Tileset Grass.png")
    stone_ref = Image.open(WORKSPACE_ROOT / "game_assets/references/test_pack/Texture/TX Tileset Stone Ground.png")

    # -------------------------------------------------------------------------
    # SECTION 1: 8X8 FUNCTIONAL ZONE ARCHITECTURE (SIDE BY SIDE)
    # -------------------------------------------------------------------------
    sec1_y = 44
    card1_w, card1_h = 720, 150
    d.rectangle([20, sec1_y, 20 + card1_w, sec1_y + card1_h], fill=c_card_bg, outline=c_border)
    draw_bitmap_text(atlas, "1. 8X8 TILESET ZONE ARCHITECTURE (FUNCTIONAL MAPPING)", 28, sec1_y + 6, c_text_gold, font_type="3x5")

    # A. Grass Tileset Overview (Scaled to 128x128)
    grass_thumb = grass_ref.resize((128, 128), resample=Image.Resampling.NEAREST)
    atlas.alpha_composite(grass_thumb, (28, sec1_y + 18))
    d.rectangle([27, sec1_y + 17, 28 + 128, sec1_y + 18 + 128], outline=c_border)

    draw_bitmap_text(atlas, "TX TILESET GRASS (8X8):", 164, sec1_y + 20, c_text_white, font_type="5x7")
    draw_bitmap_text(atlas, "- Rows 0-3: Meadow Turf & Variants (>92% #72751b, blade clusters, pebbles).", 164, sec1_y + 36, c_text_muted, font_type="3x5")
    draw_bitmap_text(atlas, "- Rows 4-6: Stone Cliff Walls & 2-4px Scalloped Grass Overhang Eaves.", 164, sec1_y + 48, c_text_muted, font_type="3x5")
    draw_bitmap_text(atlas, "- Row 7: Slope bevels & dirt road transitions.", 164, sec1_y + 60, c_text_muted, font_type="3x5")

    # B. Stone Ground Tileset Overview (Scaled to 128x128)
    stone_thumb = stone_ref.resize((128, 128), resample=Image.Resampling.NEAREST)
    atlas.alpha_composite(stone_thumb, (380, sec1_y + 18))
    d.rectangle([379, sec1_y + 17, 380 + 128, sec1_y + 18 + 128], outline=c_border)

    draw_bitmap_text(atlas, "TX STONE GROUND (8X8):", 516, sec1_y + 20, c_text_white, font_type="5x7")
    draw_bitmap_text(atlas, "- Cols 0-2 (Rows 0-2): 3x3 Stone Platform Autotiles (Center: 100% solid #878579).", 516, sec1_y + 36, c_text_muted, font_type="3x5")
    draw_bitmap_text(atlas, "- Cols 3-5: Cobblestone Walkways (1px dark mortar #645e52, Y=94).", 516, sec1_y + 48, c_text_muted, font_type="3x5")
    draw_bitmap_text(atlas, "- Rows 6-7: Stone Staircases (Tread lip highlight Y=149, riser shadow Y=118).", 516, sec1_y + 60, c_text_muted, font_type="3x5")

    # -------------------------------------------------------------------------
    # SECTION 2: CROSS-TILESET PALETTE HARMONIZATION TABLE
    # -------------------------------------------------------------------------
    sec2_y = 200
    card2_h = 100
    d.rectangle([20, sec2_y, 20 + card1_w, sec2_y + card2_h], fill=c_card_bg, outline=c_border)
    draw_bitmap_text(atlas, "2. CROSS-TILESET PALETTE HARMONIZATION & LUMINANCE STOPS", 28, sec2_y + 6, c_text_gold, font_type="3x5")

    # Columns: Material | Role | Hex | RGB | Luminance Y | Swatch
    palette_data = [
        ("Grass Base", "Summer meadow base (>92% area)", "#72751b", (114, 117, 27), 105),
        ("Grass Tip", "Sunlit blade tip highlight", "#7f8226", (127, 130, 38), 118),
        ("Grass Root", "1px blade root contact shadow", "#656c17", (101, 108, 23), 96),
        ("Stone Base", "Center platform & cliff surface", "#878579", (135, 133, 121), 132),
        ("Stone Glint", "Sunlit stone edge / lip bevel", "#98968e", (152, 150, 142), 149),
        ("Stone Mortar", "1px crevice / under-eave shadow", "#645e52", (100, 94, 82), 94),
        ("Dark Umber", "Universal ground contact shadow", "#57341f", (87, 52, 31), 60),
    ]

    for idx, (m_name, m_role, hex_str, rgb_val, y_val) in enumerate(palette_data):
        rx = 28 + (idx % 4) * 175
        ry = sec2_y + 20 + (idx // 4) * 38
        # Color chip + grayscale chip
        d.rectangle([rx, ry, rx + 16, ry + 16], fill=rgb_val + (255,), outline=hex_to_rgba("#000000"))
        d.rectangle([rx + 18, ry, rx + 30, ry + 16], fill=(y_val, y_val, y_val, 255), outline=hex_to_rgba("#000000"))
        draw_bitmap_text(atlas, f"{m_name} (Y={y_val})", rx + 34, ry + 1, c_text_white, font_type="3x5")
        draw_bitmap_text(atlas, hex_str, rx + 34, ry + 9, c_text_sub, font_type="3x5")

    # -------------------------------------------------------------------------
    # SECTION 3: MICRO-PIXEL PLACEMENT & CLUSTER ANATOMY (8X ZOOM)
    # -------------------------------------------------------------------------
    sec3_y = 306
    card3_h = 160
    d.rectangle([20, sec3_y, 20 + card1_w, sec3_y + card3_h], fill=c_card_bg, outline=c_border)
    draw_bitmap_text(atlas, "3. ATOMIC PIXEL CRAFT (8X ZOOM: CLUSTERS, OVERHANGS, MORTAR, STAIRS)", 28, sec3_y + 6, c_text_gold, font_type="3x5")

    # Four 8x zooms of authentic reference tiles:
    # A. Grass tuft (from Grass tile 1,0)
    tuft_crop = grass_ref.crop((32 + 4, 0 + 6, 32 + 16, 0 + 18)).resize((96, 96), resample=Image.Resampling.NEAREST)
    atlas.alpha_composite(tuft_crop, (28, sec3_y + 22))
    d.rectangle([27, sec3_y + 21, 28 + 96, sec3_y + 22 + 96], outline=c_border)
    draw_bitmap_text(atlas, "A. GRASS TUFT (8X)", 32, sec3_y + 122, c_text_gold, font_type="3x5")
    draw_bitmap_text(atlas, "Tip Y=118, 1px Root Y=96", 32, sec3_y + 132, c_text_muted, font_type="3x5")

    # B. Cobblestone mortar (from Stone tile 3,1)
    cobble_crop = stone_ref.crop((96 + 2, 32 + 2, 96 + 14, 32 + 14)).resize((96, 96), resample=Image.Resampling.NEAREST)
    atlas.alpha_composite(cobble_crop, (156, sec3_y + 22))
    d.rectangle([155, sec3_y + 21, 156 + 96, sec3_y + 22 + 96], outline=c_border)
    draw_bitmap_text(atlas, "B. COBBLE MORTAR (8X)", 160, sec3_y + 122, c_text_gold, font_type="3x5")
    draw_bitmap_text(atlas, "1px crevice Y=94, Glint Y=149", 160, sec3_y + 132, c_text_muted, font_type="3x5")

    # C. Grass-over-Cliff overhang (from Grass tile 2,4)
    cliff_crop = grass_ref.crop((64 + 10, 128 + 8, 64 + 22, 128 + 20)).resize((96, 96), resample=Image.Resampling.NEAREST)
    atlas.alpha_composite(cliff_crop, (284, sec3_y + 22))
    d.rectangle([283, sec3_y + 21, 284 + 96, sec3_y + 22 + 96], outline=c_border)
    draw_bitmap_text(atlas, "C. CLIFF OVERHANG (8X)", 288, sec3_y + 122, c_text_gold, font_type="3x5")
    draw_bitmap_text(atlas, "3px fringe, eave shadow Y=94", 288, sec3_y + 132, c_text_muted, font_type="3x5")

    # D. Stone stair lip (from Stone tile 5,6)
    stair_crop = stone_ref.crop((160 + 10, 192 + 0, 160 + 22, 192 + 12)).resize((96, 96), resample=Image.Resampling.NEAREST)
    atlas.alpha_composite(stair_crop, (412, sec3_y + 22))
    d.rectangle([411, sec3_y + 21, 412 + 96, sec3_y + 22 + 96], outline=c_border)
    draw_bitmap_text(atlas, "D. STAIR TREAD LIP (8X)", 416, sec3_y + 122, c_text_gold, font_type="3x5")
    draw_bitmap_text(atlas, "Lip highlight Y=149, riser Y=118", 416, sec3_y + 132, c_text_muted, font_type="3x5")

    # Architectural Laws Summary
    law_box_x = 520
    d.rectangle([law_box_x, sec3_y + 22, law_box_x + 212, sec3_y + 144], fill=hex_to_rgba("#141210"), outline=c_border)
    draw_bitmap_text(atlas, "ARCHITECTURAL LAWS:", law_box_x + 8, sec3_y + 26, c_text_gold, font_type="3x5")
    draw_bitmap_text(atlas, "1. Zero 1px isolated noise.", law_box_x + 8, sec3_y + 38, c_text_white, font_type="3x5")
    draw_bitmap_text(atlas, "2. 1px contact shadows on roots.", law_box_x + 8, sec3_y + 50, c_text_white, font_type="3x5")
    draw_bitmap_text(atlas, "3. Stone & cliff share Y=132 base.", law_box_x + 8, sec3_y + 62, c_text_white, font_type="3x5")
    draw_bitmap_text(atlas, "4. 100% solid base center tiles.", law_box_x + 8, sec3_y + 74, c_text_white, font_type="3x5")
    draw_bitmap_text(atlas, "5. Warm umber #57341f contact.", law_box_x + 8, sec3_y + 86, c_text_white, font_type="3x5")
    draw_bitmap_text(atlas, "6. Delta-Y <= 22 ground contrast.", law_box_x + 8, sec3_y + 98, c_text_white, font_type="3x5")

    # -------------------------------------------------------------------------
    # SECTION 4: INTEGRATED CROSS-BIOME DIORAMA & 3X3 STONE PLATFORM
    # -------------------------------------------------------------------------
    sec4_y = 472
    card4_h = 296
    d.rectangle([20, sec4_y, 20 + card1_w, sec4_y + card4_h], fill=c_card_bg, outline=c_border)
    draw_bitmap_text(atlas, "4. INTEGRATED SCENE & 3X3 STONE PLATFORM DEMONSTRATION", 28, sec4_y + 6, c_text_gold, font_type="3x5")

    # A. 3x3 Stone Platform Assembled (96x96) in Color & Grayscale
    stone_platform_color = Image.new("RGBA", (96, 96), (0, 0, 0, 0))
    for r in range(3):
        for c in range(3):
            t = stone_ref.crop((c * 32, r * 32, (c + 1) * 32, (r + 1) * 32))
            stone_platform_color.alpha_composite(t, (c * 32, r * 32))

    stone_platform_gray = to_grayscale_rgba(stone_platform_color)

    atlas.alpha_composite(stone_platform_color, (28, sec4_y + 24))
    d.rectangle([27, sec4_y + 23, 28 + 96, sec4_y + 24 + 96], outline=c_border)
    draw_bitmap_text(atlas, "3X3 PLATFORM (COLOR)", 30, sec4_y + 124, c_text_gold, font_type="3x5")

    atlas.alpha_composite(stone_platform_gray, (136, sec4_y + 24))
    d.rectangle([135, sec4_y + 23, 136 + 96, sec4_y + 24 + 96], outline=c_border)
    draw_bitmap_text(atlas, "3X3 PLATFORM (GRAY)", 138, sec4_y + 124, c_text_muted, font_type="3x5")

    # B. Integrated Multi-Biome Diorama (320x160)
    # Composited from Grass, Cliff, Stone Walkway, and Stair tiles!
    diorama_w, diorama_h = 460, 240
    diorama = Image.new("RGBA", (diorama_w, diorama_h), hex_to_rgba("#72751b"))

    # Lay down upper grass meadow (top 3 rows: y=0..96)
    t_grass_solid = grass_ref.crop((0, 0, 32, 32))
    t_grass_tuft1 = grass_ref.crop((32, 0, 64, 32))
    t_grass_tuft2 = grass_ref.crop((32, 32, 64, 64))

    for cy in range(0, 96, 32):
        for cx in range(0, diorama_w, 32):
            t = t_grass_solid if (cx + cy) % 64 != 0 else t_grass_tuft1
            diorama.alpha_composite(t, (cx, cy))

    # Cliff drop at y=96 across the scene
    t_cliff_left = grass_ref.crop((0, 128, 32, 160))
    t_cliff_mid = grass_ref.crop((64, 128, 96, 160))
    t_cliff_overhang = grass_ref.crop((128, 128, 160, 160))

    for cx in range(0, diorama_w, 32):
        # Leave a gap at x=192..256 for stone stairs!
        if 192 <= cx < 256:
            continue
        diorama.alpha_composite(t_cliff_mid, (cx, 80))

    # Stone Staircase cutting through the cliff at x=192..256
    t_stair_left_top = stone_ref.crop((128, 192, 160, 224))
    t_stair_mid_top = stone_ref.crop((160, 192, 192, 224))
    t_stair_right_top = stone_ref.crop((224, 192, 256, 224))

    t_stair_left_bot = stone_ref.crop((128, 224, 160, 256))
    t_stair_mid_bot = stone_ref.crop((160, 224, 192, 256))
    t_stair_right_bot = stone_ref.crop((224, 224, 256, 256))

    diorama.alpha_composite(t_stair_left_top, (192, 64))
    diorama.alpha_composite(t_stair_mid_top, (224, 64))
    diorama.alpha_composite(t_stair_left_bot, (192, 96))
    diorama.alpha_composite(t_stair_mid_bot, (224, 96))

    # Cobblestone path extending from base of stairs across lower ground
    t_stone_center = stone_ref.crop((32, 32, 64, 64))
    t_stone_top = stone_ref.crop((32, 0, 64, 32))
    t_stone_bot = stone_ref.crop((32, 64, 64, 96))

    for py in range(128, 240, 32):
        diorama.alpha_composite(t_stone_center, (192, py))
        diorama.alpha_composite(t_stone_center, (224, py))

    # Lower ground terrain (grass + stone plazas on sides)
    for py in range(128, 240, 32):
        for px in range(0, 192, 32):
            diorama.alpha_composite(t_grass_solid, (px, py))
        for px in range(256, diorama_w, 32):
            diorama.alpha_composite(t_grass_solid, (px, py))

    # Add stone plaza on left (x=32..128, y=144..208)
    diorama.alpha_composite(stone_platform_color.resize((96, 64)), (32, 144))

    atlas.alpha_composite(diorama, (270, sec4_y + 24))
    d.rectangle([269, sec4_y + 23, 270 + diorama_w, sec4_y + 24 + diorama_h], outline=c_border)
    draw_bitmap_text(atlas, "COMPOSITE MULTI-BIOME DIORAMA (GRASS + CLIFF OVERHANG + STONE STAIRS + WALKWAY)", 272, sec4_y + 270, c_text_gold, font_type="3x5")
    draw_bitmap_text(atlas, "Demonstrating 100% aesthetic and value harmony between TX Tileset Grass and TX Tileset Stone Ground.", 272, sec4_y + 280, c_text_muted, font_type="3x5")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    atlas.save(output_path)
    print(f"  [Atlas] Saved Master Visual Reference Atlas: {output_path}")
    return atlas


if __name__ == "__main__":
    out_p = WORKSPACE_ROOT / "game_assets/studies/tileset_reference_atlas.png"
    build_reference_atlas(out_p)
