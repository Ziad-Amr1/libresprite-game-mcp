"""
Master Adventure Environment Generator:
Synthesizes all learned Art Bible principles, reference tileset forensic studies,
and the organic vegetation engine into an ecologically and architecturally authentic
top-down pixel art environment (384x288 px, 12x9 tiles).

Key Architectural & Ecological Principles Enforced:
1. Ground Paving vs Free-standing Stone Walls vs Elevation Cliffs:
   - Walkable ground paving: flat horizontal plane, 3x3 autotile border bevels, flat center.
   - Free-standing stone walls: horizontal coping stone cap, under-lip shadow, vertical ashlar face.
   - Natural cliffs: scalloped grass overhang eaves, vertical stratified rock face, cast shadow below.
   - Stone stairs: 32x48 px tread lip highlights and riser shadows bridging elevation levels.
2. Ecological Vegetation Placement:
   - Trees strictly rooted in deep grass turf or garden soil beds (never on solid stone slabs!).
   - Ancient Oak Tree on upper terrace with asymmetrical buttress root flare anchoring into earth.
   - Columnar tree framing lower meadow border.
   - Low dense hummock bushes (1.6:1 aspect ratio) hugging cliff footings and courtyard borders.
   - Multi-stem woody shrubs with airy irregular clumps along terrace edges.
   - Wall-crevice flora sprouting specifically from stone joints and mortar seams.
   - Ground flora & ferns scattered in tilled loam and roadside verges.
3. Authentic Decoupled Directional Shadows:
   - Universal warm umber (#311512 at 45% alpha) cast strictly to bottom-right (135° top-left sun).
   - Independent shadow decals for trees, well, crates, bushes, and walls.
"""

from __future__ import annotations

from pathlib import Path
from PIL import Image, ImageDraw

WORKSPACE_ROOT = Path(__file__).resolve().parent.parent.parent

from libresprite_game_mcp.core.palettes import hex_to_rgba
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
)

# Canonical Art Bible Umber Shadow Color
SHADOW_DECAL_COLOR = (49, 21, 18, 115)     # #311512 at 45% alpha
SHADOW_CORE_COLOR = (35, 15, 12, 160)      # Deep contact core


def build_master_adventure_environment(output_path: Path) -> Image.Image:
    """
    Builds the master top-down adventure environment scene (384x288 px).
    Returns the composite RGBA Image.
    """
    scene_w, scene_h = 384, 288
    scene = Image.new("RGBA", (scene_w, scene_h), hex_to_rgba("#72751b"))

    # 1. LOAD REFERENCE ASSETS
    ref_dir = WORKSPACE_ROOT / "game_assets/references/test_pack/Texture"
    grass_ref = Image.open(ref_dir / "TX Tileset Grass.png").convert("RGBA")
    stone_ref = Image.open(ref_dir / "TX Tileset Stone Ground.png").convert("RGBA")
    plant_ref = Image.open(ref_dir / "TX Plant.png").convert("RGBA")
    props_ref = Image.open(ref_dir / "TX Props.png").convert("RGBA")
    shadow_ref = Image.open(ref_dir / "TX Shadow.png").convert("RGBA")

    # 2. GENERATE PROCEDURAL ART-BIBLE ASSETS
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
    # LAYER 1: BASE TERRAIN (UPPER & LOWER MEADOWS)
    # =========================================================================
    # Fill scene with solid flat summer grass base (Y=105)
    grass_base = grass_ref.crop((0, 0, 32, 32))
    for gy in range(0, scene_h, 32):
        for gx in range(0, scene_w, 32):
            scene.alpha_composite(grass_base, (gx, gy))

    # Scatter procedural grass tiles across meadow cells for natural texture variation
    meadow_cells = [
        (0, 0), (2, 0), (5, 0), (10, 0),
        (1, 1), (4, 1), (7, 1), (11, 1),
        (0, 2), (3, 2), (6, 2), (9, 2),
        (0, 4), (4, 4), (8, 4), (11, 4),
        (1, 5), (6, 5), (9, 5),
        (2, 6), (5, 6), (10, 6),
        (0, 7), (7, 7), (11, 7),
        (1, 8), (4, 8), (8, 8),
    ]
    for cx, cy in meadow_cells:
        scene.alpha_composite(new_grass, (cx * 32, cy * 32))

    # Upper Garden Soil Bed at (x=136..216, y=20..64)
    # Rich dark loam soil patch for dedicated botanical cultivation
    d_scene = ImageDraw.Draw(scene)
    d_scene.rounded_rectangle(
        [136, 20, 216, 64],
        radius=4,
        fill=hex_to_rgba("#563915"),
        outline=hex_to_rgba("#452e11"),
        width=1,
    )
    # Inner cultivated furrows
    for fy in range(28, 60, 8):
        d_scene.line([(140, fy), (212, fy)], fill=hex_to_rgba("#654b1a"))

    # =========================================================================
    # LAYER 2: ELEVATION CLIFF & STAIRWAY (y=96 to 128)
    # =========================================================================
    # Cliff drop-off separating Elevation 1 (upper meadow) from Elevation 0 (lower meadow)
    cliff_left = grass_ref.crop((0, 128, 32, 160))      # Left cliff cap
    cliff_center = grass_ref.crop((32, 128, 64, 160))   # Center cliff body
    cliff_right = grass_ref.crop((64, 128, 96, 160))    # Right cliff cap

    # Left cliff segment: x=0 to 160
    cliff_y = 96
    scene.alpha_composite(cliff_left, (0, cliff_y))
    for cx in range(32, 128, 32):
        scene.alpha_composite(cliff_center, (cx, cliff_y))
    scene.alpha_composite(cliff_right, (128, cliff_y))

    # Right cliff segment: x=208 to 384
    scene.alpha_composite(cliff_left, (208, cliff_y))
    for cx in range(240, 352, 32):
        scene.alpha_composite(cliff_center, (cx, cliff_y))
    scene.alpha_composite(cliff_right, (352, cliff_y))

    # Grand Stone Staircase cutting through the cliff at (x=168, y=88..136):
    stairs = stone_ref.crop((128, 192, 160, 240))  # 32x48 stairs
    scene.alpha_composite(stairs, (168, 88))

    # =========================================================================
    # LAYER 3: COBBLESTONE THOROUGHFARE & COURTYARD PLAZA
    # =========================================================================
    # Cobblestone pathway leading down from stairs into the courtyard:
    path_cells = [
        (5, 4), (4, 4), (3, 5), (2, 5), (1, 6), (1, 7), (2, 8)
    ]
    for rx, ry in path_cells:
        scene.alpha_composite(new_stone, (rx * 32, ry * 32))

    # Lower West Courtyard Plaza (x=32 to 160, y=160 to 256): 4x3 flagstone platform
    # Built with authentic stone autotiles (outer beveled edges, flat interior cobbles)
    for pr in range(3):
        for pc in range(4):
            tx = 32 + pc * 32
            ty = 160 + pr * 32
            if pr == 0 and pc == 0:
                s_tile = stone_ref.crop((0, 0, 32, 32))     # Top-Left corner
            elif pr == 0 and pc == 3:
                s_tile = stone_ref.crop((64, 0, 96, 32))    # Top-Right corner
            elif pr == 2 and pc == 0:
                s_tile = stone_ref.crop((0, 64, 32, 96))    # Bottom-Left corner
            elif pr == 2 and pc == 3:
                s_tile = stone_ref.crop((64, 64, 96, 96))   # Bottom-Right corner
            elif pr == 0:
                s_tile = stone_ref.crop((32, 0, 64, 32))    # Top edge
            elif pr == 2:
                s_tile = stone_ref.crop((32, 64, 64, 96))   # Bottom edge
            elif pc == 0:
                s_tile = stone_ref.crop((0, 32, 32, 64))    # Left edge
            elif pc == 3:
                s_tile = stone_ref.crop((64, 32, 96, 64))   # Right edge
            else:
                s_tile = stone_ref.crop((32, 32, 64, 64))   # Solid flat center
            scene.alpha_composite(s_tile, (tx, ty))

    # Stepping stones path exiting east (x=240..336, y=208..240)
    for px, py in [(240, 208), (272, 224), (304, 216), (336, 232)]:
        scene.alpha_composite(new_stone, (px, py))

    # =========================================================================
    # LAYER 4: FREE-STANDING VERTICAL STONE WALL (UPPER-RIGHT TERRACE)
    # =========================================================================
    # Ancient stone boundary wall on the upper-right terrace (x=240 to 368, y=20)
    # 4 distinct 32x64 vertical wall sections with top coping cap and horizontal ashlar courses
    for wx in range(240, 368, 32):
        scene.alpha_composite(wall_section, (wx, 20))

    # =========================================================================
    # LAYER 5: PROPS (VILLAGE WELL & WOODEN CRATES)
    # =========================================================================
    # Village Well from TX Props (32x64) placed inside courtyard plaza at (x=64, y=176)
    well_prop = props_ref.crop((160, 0, 192, 64))
    well_shadow = shadow_ref.crop((160, 0, 192, 64))

    # Supply Crates from TX Props (32x32) placed near courtyard wall at (x=112, y=168)
    crate_prop = props_ref.crop((32, 32, 64, 64))
    crate_shadow = shadow_ref.crop((32, 32, 64, 64))

    # =========================================================================
    # LAYER 6: DECOUPLED DIRECTIONAL SHADOW PASS (135° SUNLIGHT)
    # =========================================================================
    # Strict decoupled shadow decal pass using canonical warm umber #311512
    shadow_layer = Image.new("RGBA", (scene_w, scene_h), (0, 0, 0, 0))
    d_sh = ImageDraw.Draw(shadow_layer)

    # 1. Ancient Oak Tree Shadow Decal at (x=8, y=-8)
    shadow_layer.alpha_composite(oak_shadow, (8, -8))

    # 2. Lower Columnar Tree Shadow Decal at (x=12, y=168)
    shadow_layer.alpha_composite(col_shadow, (12, 168))

    # 3. Well Shadow Decal at (x=64, y=176)
    shadow_layer.alpha_composite(well_shadow, (64, 176))

    # 4. Supply Crate Shadow Decal at (x=112, y=168)
    shadow_layer.alpha_composite(crate_shadow, (112, 168))

    # 5. Wall Base Contact Shadow along wall footings (y=80 to 86)
    d_sh.rectangle([240, 82, 368, 86], fill=SHADOW_DECAL_COLOR)

    # 6. Cliff Base Ground Drop Shadow (y=126 to 132)
    d_sh.rectangle([0, 126, 160, 131], fill=SHADOW_DECAL_COLOR)
    d_sh.rectangle([208, 126, 384, 131], fill=SHADOW_DECAL_COLOR)

    # 7. Bush & Shrub Contact Shadows
    bush_shadow_coords = [
        (98, 126, 138, 138),    # Cliff footing left
        (238, 126, 278, 138),   # Cliff footing right
        (158, 220, 198, 232),   # Courtyard east border
        (130, 252, 170, 264),   # Courtyard south border
        (26, 240, 66, 252),     # Lower left meadow
        (330, 248, 370, 260),   # Lower right meadow
        (120, 78, 160, 90),     # Terrace verge shrub
        (216, 78, 256, 90),     # Terrace verge shrub
    ]
    for x0, y0, x1, y1 in bush_shadow_coords:
        d_sh.ellipse([x0, y0, x1, y1], fill=SHADOW_DECAL_COLOR)

    # Composite complete shadow layer
    scene.alpha_composite(shadow_layer, (0, 0))

    # =========================================================================
    # LAYER 7: VEGETATION PASS (STRICT ECOLOGICAL LOGIC)
    # =========================================================================
    # 1. ANCIENT OAK TREE:
    # Firmly planted in deep soil on upper terrace at (x=8, y=-8).
    # Its buttress roots spread across y=106..114 anchoring naturally into earth.
    scene.alpha_composite(oak_tree, (8, -8))

    # 2. CULTIVATED GARDEN BED HERBS & FLORA:
    # Soil garden plants growing in the tilled loam patch, NOT stone!
    scene.alpha_composite(new_plant, (142, 24))
    scene.alpha_composite(new_plant, (168, 24))
    scene.alpha_composite(new_plant, (194, 24))
    scene.alpha_composite(new_plant, (154, 40))
    scene.alpha_composite(new_plant, (180, 40))

    # 3. MODULAR HEDGEROW:
    # Clipped boundary hedge along terrace edge at (x=136, y=62)
    hedge_tile = plant_ref.crop((224, 192, 288, 256))
    scene.alpha_composite(hedge_tile, (128, 48))

    # 4. DENSE LOW BUSHES (Wide hummock profile, aspect ratio 1.6:1):
    # Positioned where soil and moisture accumulate naturally:
    # Bush A: At the foot of the west cliff wall (x=96, y=110)
    scene.alpha_composite(dense_bush, (96, 110))
    # Bush B: At the foot of the east cliff wall (x=236, y=110)
    scene.alpha_composite(dense_bush, (236, 110))
    # Bush C: Courtyard east border verge (x=156, y=204)
    scene.alpha_composite(dense_bush, (156, 204))
    # Bush D: Courtyard south border verge (x=128, y=236)
    scene.alpha_composite(dense_bush, (128, 236))
    # Bush E: Lower west meadow (x=24, y=224)
    scene.alpha_composite(dense_bush, (24, 224))
    # Bush F: Lower east meadow (x=328, y=232)
    scene.alpha_composite(dense_bush, (328, 232))

    # 5. MULTI-STEM WOODY SHRUBS (Airy, twiggy profile):
    # Shrub A: Upper terrace cliff verge (x=116, y=66)
    scene.alpha_composite(multi_shrub, (116, 66))
    # Shrub B: Upper terrace wall verge (x=214, y=66)
    scene.alpha_composite(multi_shrub, (214, 66))
    # Shrub C: Lower meadow path edge (x=204, y=148)
    scene.alpha_composite(multi_shrub, (204, 148))
    # Shrub D: Lower meadow clearing (x=280, y=244)
    scene.alpha_composite(multi_shrub, (280, 244))

    # 6. WALL-CRACK FLORA & SEAM MOSS:
    # Creeping specifically out of stone joints and mortar seams in the ancient wall!
    scene.alpha_composite(crack_flora, (268, 50))  # Wall joint seam
    scene.alpha_composite(crack_flora, (332, 50))  # Wall joint seam
    scene.alpha_composite(crack_flora, (196, 118)) # Stairway footing seam

    # 7. PROPS FOREGROUND PASS:
    # Village well placed on courtyard cobblestones (x=64, y=176)
    scene.alpha_composite(well_prop, (64, 176))
    # Supply crate placed beside well (x=112, y=168)
    scene.alpha_composite(crate_prop, (112, 168))

    # 8. LOWER COLUMNAR TREE:
    # Planted in deep grass at south-west corner (x=12, y=168), framing the courtyard
    scene.alpha_composite(col_tree, (12, 168))

    # 9. MEADOW GROUND FLORA & FERNS:
    # Small fronds scattered naturally in turf clearings and along paths
    flora_a = plant_ref.crop((0, 384, 32, 416))
    flora_b = plant_ref.crop((32, 384, 64, 416))
    flora_c = plant_ref.crop((64, 384, 96, 416))

    scene.alpha_composite(flora_a, (48, 136))
    scene.alpha_composite(flora_b, (224, 150))
    scene.alpha_composite(flora_c, (312, 140))
    scene.alpha_composite(flora_a, (188, 252))
    scene.alpha_composite(flora_b, (252, 216))
    scene.alpha_composite(flora_c, (348, 196))
    scene.alpha_composite(new_plant, (80, 260))
    scene.alpha_composite(new_plant, (320, 264))

    # =========================================================================
    # EXPORT RESOLUTIONS (1x, 2x, 4x)
    # =========================================================================
    output_path.parent.mkdir(parents=True, exist_ok=True)
    scene.save(output_path)
    print(f"[Master Scene] Saved 1x: {output_path}")

    # 2x nearest-neighbor zoom (768x576)
    z2 = scene.resize((scene_w * 2, scene_h * 2), Image.Resampling.NEAREST)
    z2_path = output_path.parent / (output_path.stem + "_2x.png")
    z2.save(z2_path)
    print(f"[Master Scene] Saved 2x: {z2_path}")

    # 4x nearest-neighbor zoom (1536x1152)
    z4 = scene.resize((scene_w * 4, scene_h * 4), Image.Resampling.NEAREST)
    z4_path = output_path.parent / (output_path.stem + "_4x.png")
    z4.save(z4_path)
    print(f"[Master Scene] Saved 4x: {z4_path}")

    return scene


if __name__ == "__main__":
    out_dir = WORKSPACE_ROOT / "game_assets/environments"
    build_master_adventure_environment(out_dir / "master_adventure_environment.png")
