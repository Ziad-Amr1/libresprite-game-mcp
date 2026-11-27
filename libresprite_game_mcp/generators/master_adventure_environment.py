"""
Master Adventure Environment Generator (Revised):
Synthesizes all learned Art Bible principles, reference tileset forensic studies,
and the organic vegetation engine into an ecologically and architecturally authentic
top-down 3/4 oblique adventure environment (384x288 px, 12x9 tiles).

Key Environmental & Architectural Improvements:
1. Perspective & Camera-Aware Design:
   - Target Projection: Top-Down 3/4 Oblique View (~60° downward pitch).
   - Ground plane is horizontal (Z=0). Vertical elements (cliffs, walls, trunks) project in -Y.
   - Objects have a ground footprint baseline (Y) determining circulation and depth sorting.
   - Consistent lighting angle: Azimuth 135° (top-left key light), Altitude ~45°.
2. Strict Functional Zoning & Circulation:
   - Upper Plateau (Elevation 1, y=0..96): Deep meadow grove, cultivated garden bed, ruined wall.
   - Elevation Cliff & Stairs (Transition, y=96..128): Scalloped rock drop-off, grand stone stairs.
   - Lower Valley (Elevation 0, y=128..288): Walkable circulation thoroughfare, paved stone plaza, wildflower meadow.
   - Zero Obstruction: Walking paths and paved plazas remain 100% accessible; trees and bushes are never planted on paths.
3. Studied Assets Only:
   - Exclusively uses studied terrain tiles (TX Tileset Grass), stone tiles (TX Tileset Stone Ground),
     vegetation (TX Plant & organic vegetation engine), and approved architectural walls (TX Tileset Wall).
   - Zero unstudied props, crates, barrels, or furniture.
4. Biological Tree Anatomy:
   - Ground -> Buttress Roots -> Trunk -> Primary Boughs -> Secondary Branches -> Foliage Masses & Sky-holes.
   - Branches provide a visible structural armature supporting the canopy.
   - Structural distinction between trees, low hummock bushes (1.6:1 ratio), and multi-stem shrubs.
5. Ecological Placement:
   - Vegetation grows only in appropriate mediums: soil beds, turf clearings, cliff footings, or stone mortar joints.
   - No floating vegetation on solid stone slabs.
6. Dynamic Y-Sorted Depth Ordering:
   - All elevated objects (walls, trees, bushes, shrubs, flora) are sorted strictly by their ground baseline Y,
     ensuring physically correct occlusion and overlapping silhouettes.
7. Physically Explained Shadow System:
   - Surface shading and mortar crevices on ground tiles without artificial cast shadows.
   - Cliff cast shadow only on the ground row below the drop-off.
   - Decoupled directional shadows for trees, walls, and bushes cast to south-east (135°).
"""

from __future__ import annotations

from pathlib import Path
from typing import List, Tuple, Dict, Any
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
from libresprite_game_mcp.generators.top_down_object_engine import (
    generate_modular_canopy_tree,
    generate_blocked_rock_medium,
    generate_blocked_rock_small,
)

# Canonical Art Bible Umber Shadow Color
SHADOW_DECAL_COLOR = (49, 21, 18, 115)     # #311512 at 45% alpha


def build_master_adventure_environment(output_path: Path) -> Image.Image:
    """
    Builds the master top-down adventure environment scene (384x288 px).
    Returns the composite RGBA Image.
    """
    scene_w, scene_h = 384, 288
    scene = Image.new("RGBA", (scene_w, scene_h), hex_to_rgba("#72751b"))

    # 1. LOAD STUDIED REFERENCE ASSETS
    ref_dir = WORKSPACE_ROOT / "game_assets/references/test_pack/Texture"
    grass_ref = Image.open(ref_dir / "TX Tileset Grass.png").convert("RGBA")
    stone_ref = Image.open(ref_dir / "TX Tileset Stone Ground.png").convert("RGBA")
    plant_ref = Image.open(ref_dir / "TX Plant.png").convert("RGBA")

    # 2. GENERATE PROCEDURAL ART-BIBLE ASSETS
    oak_data = generate_anatomical_oak_tree()
    oak_tree, oak_shadow = oak_data["sprite"], oak_data["shadow"]

    col_data = generate_columnar_tree()
    col_tree, col_shadow = col_data["sprite"], col_data["shadow"]

    mod_tree_data = generate_modular_canopy_tree()
    mod_tree_sp, mod_tree_sh = mod_tree_data["sprite"], mod_tree_data["shadow"]

    rock_m_data = generate_blocked_rock_medium()
    rock_m_sp, rock_m_sh = rock_m_data["sprite"], rock_m_data["shadow"]

    rock_s_data = generate_blocked_rock_small()
    rock_s_sp, rock_s_sh = rock_s_data["sprite"], rock_s_data["shadow"]

    dense_bush = generate_dense_low_bush()
    multi_shrub = generate_multi_stem_shrub()
    crack_flora = generate_wall_crevice_flora()
    wall_section = generate_stone_wall_section()

    new_grass = generate_new_grass_tile()
    new_stone = generate_new_stone_tile()
    new_plant = generate_new_ground_plant()

    # =========================================================================
    # LAYER 1: BASE TERRAIN & GROUND SURFACES (HORIZONTAL PLANE Z=0)
    # =========================================================================
    # Fill scene with solid flat summer grass base (Y=105)
    grass_base = grass_ref.crop((0, 0, 32, 32))
    for gy in range(0, scene_h, 32):
        for gx in range(0, scene_w, 32):
            scene.alpha_composite(grass_base, (gx, gy))

    # Scatter procedural grass tiles across open meadow cells for organic blade texture
    meadow_cells = [
        (0, 0), (2, 0), (5, 0), (10, 0),
        (1, 1), (4, 1), (7, 1), (11, 1),
        (0, 2), (3, 2), (6, 2), (9, 2),
        (0, 4), (3, 4), (8, 4), (11, 4),
        (0, 5), (6, 5), (9, 5),
        (0, 6), (5, 6), (10, 6),
        (0, 7), (7, 7), (11, 7),
        (1, 8), (6, 8), (9, 8),
    ]
    for cx, cy in meadow_cells:
        scene.alpha_composite(new_grass, (cx * 32, cy * 32))

    # Upper Garden Soil Bed at (x=136..216, y=16..64):
    # Rich dark loam soil patch for dedicated botanical cultivation
    d_scene = ImageDraw.Draw(scene)
    d_scene.rounded_rectangle(
        [136, 16, 216, 64],
        radius=4,
        fill=hex_to_rgba("#563915"),
        outline=hex_to_rgba("#452e11"),
        width=1,
    )
    # Inner cultivated furrows (surface shading)
    for fy in range(24, 60, 8):
        d_scene.line([(140, fy), (212, fy)], fill=hex_to_rgba("#654b1a"))

    # =========================================================================
    # LAYER 2: ELEVATION CLIFF & STAIRWAY (TRANSITION LEVEL 1 -> LEVEL 0)
    # =========================================================================
    # Cliff drop-off running across row 3 (y=96..128)
    cliff_left = grass_ref.crop((0, 128, 32, 160))      # Left cliff cap
    cliff_center = grass_ref.crop((32, 128, 64, 160))   # Center cliff body
    cliff_right = grass_ref.crop((64, 128, 96, 160))    # Right cliff cap

    cliff_y = 96
    # West cliff section: x=0 to 160
    scene.alpha_composite(cliff_left, (0, cliff_y))
    for cx in range(32, 128, 32):
        scene.alpha_composite(cliff_center, (cx, cliff_y))
    scene.alpha_composite(cliff_right, (128, cliff_y))

    # East cliff section: x=192 to 384
    scene.alpha_composite(cliff_left, (192, cliff_y))
    for cx in range(224, 352, 32):
        scene.alpha_composite(cliff_center, (cx, cliff_y))
    scene.alpha_composite(cliff_right, (352, cliff_y))

    # Grand Stone Stairs (32x48) connecting Upper Plateau to Lower Valley:
    # Placed at (x=160, y=88..136), cleanly bridging the elevation drop-off
    stairs = stone_ref.crop((128, 192, 160, 240))
    scene.alpha_composite(stairs, (160, 88))

    # =========================================================================
    # LAYER 3: WALKABLE THOROUGHFARE & PAVED STONE PLAZA (100% UNOBSTRUCTED)
    # =========================================================================
    # Circulation Path leading down from stairs into the valley:
    # Connects (5,4) -> (5,5) -> (4,6) -> (4,7) -> (4,8)
    path_cells = [
        (5, 4),  # x=160, y=128
        (5, 5),  # x=160, y=160
        (4, 6),  # x=128, y=192
        (4, 7),  # x=128, y=224
        (4, 8),  # x=128, y=256
    ]
    for rx, ry in path_cells:
        scene.alpha_composite(new_stone, (rx * 32, ry * 32))

    # Lower West Paved Stone Plaza (x=32 to 128, y=160 to 256): 3x3 flagstone platform
    # Formed with authentic stone autotiles (outer beveled edges, flat interior cobbles)
    # Surface shading and bevels are part of the tile textures; no fake cast shadows on pavement!
    for pr in range(3):
        for pc in range(3):
            tx = 32 + pc * 32
            ty = 160 + pr * 32
            if pr == 0 and pc == 0:
                s_tile = stone_ref.crop((0, 0, 32, 32))     # Top-Left corner
            elif pr == 0 and pc == 2:
                s_tile = stone_ref.crop((64, 0, 96, 32))    # Top-Right corner
            elif pr == 2 and pc == 0:
                s_tile = stone_ref.crop((0, 64, 32, 96))    # Bottom-Left corner
            elif pr == 2 and pc == 2:
                s_tile = stone_ref.crop((64, 64, 96, 96))   # Bottom-Right corner
            elif pr == 0:
                s_tile = stone_ref.crop((32, 0, 64, 32))    # Top edge
            elif pr == 2:
                s_tile = stone_ref.crop((32, 64, 64, 96))   # Bottom edge
            elif pc == 0:
                s_tile = stone_ref.crop((0, 32, 32, 64))    # Left edge
            elif pc == 2:
                s_tile = stone_ref.crop((64, 32, 96, 64))   # Right edge
            else:
                s_tile = stone_ref.crop((32, 32, 64, 64))   # Flat interior cobbles
            scene.alpha_composite(s_tile, (tx, ty))

    # Secondary stepping stone path leading east toward the meadow:
    for px, py in [(200, 200), (236, 212), (272, 220)]:
        scene.alpha_composite(new_stone, (px, py))

    # =========================================================================
    # LAYER 4: PHYSICALLY EXPLAINED DIRECTIONAL SHADOW LAYER (135° SUNLIGHT)
    # =========================================================================
    # Shadow layer is composited onto ground surfaces before elevated objects
    shadow_layer = Image.new("RGBA", (scene_w, scene_h), (0, 0, 0, 0))
    d_sh = ImageDraw.Draw(shadow_layer)

    # 1. Cliff Drop Shadow: 3px cast shadow onto terrain directly below cliff face
    d_sh.rectangle([0, 126, 160, 129], fill=SHADOW_DECAL_COLOR)
    d_sh.rectangle([192, 126, 384, 129], fill=SHADOW_DECAL_COLOR)

    # 2. Wall Section Contact & Cast Shadows (Upper-right terrace, y=82 to 86)
    d_sh.rectangle([240, 82, 368, 86], fill=SHADOW_DECAL_COLOR)

    # 3. Ancient Oak Tree Decoupled Directional Shadow:
    # Tree planted at (x=16, y=-26); trunk base is at (x=72, y=94).
    # Shadow decal cast to south-east (135°) under canopy:
    shadow_layer.alpha_composite(oak_shadow, (16, -26))

    # 4. Columnar Tree Decoupled Shadow:
    # Planted in lower meadow at (x=290, y=148); trunk base at (x=314, y=240).
    shadow_layer.alpha_composite(col_shadow, (290, 148))

    # 5. Modular Canopy Trees Background Forest Shadows (Upper-right perimeter behind wall):
    shadow_layer.alpha_composite(mod_tree_sh, (248, -16))
    shadow_layer.alpha_composite(mod_tree_sh, (296, -16))
    shadow_layer.alpha_composite(mod_tree_sh, (344, -16))

    # 6. Blocked Rock Shadow Decals (Footprint-contained):
    shadow_layer.alpha_composite(rock_m_sh, (272, 120))  # Lower cliff footing boulder
    shadow_layer.alpha_composite(rock_s_sh, (120, 74))   # Upper terrace verge pebble
    shadow_layer.alpha_composite(rock_s_sh, (114, 214))  # Lower roadside pebble

    # 7. Bush Contact Shadows: Subtle elliptical decals under bush footprints (in grass only!)
    bush_shadows = [
        (66, 134, 106, 144),    # Cliff base west
        (236, 134, 276, 144),   # Cliff base east
        (16, 206, 56, 216),     # Platform west grass verge
        (306, 246, 346, 256),   # Lower meadow clearing
        (120, 80, 160, 90),     # Upper cliff verge shrub
        (326, 168, 366, 178),   # Lower meadow shrub
    ]
    for x0, y0, x1, y1 in bush_shadows:
        d_sh.ellipse([x0, y0, x1, y1], fill=SHADOW_DECAL_COLOR)

    # Composite shadows onto terrain
    scene.alpha_composite(shadow_layer, (0, 0))

    # =========================================================================
    # LAYER 5: DYNAMIC Y-SORTED ELEVATED OBJECTS (TOP-DOWN 3/4 PROJECTION)
    # =========================================================================
    # Every elevated object has: (sprite, (x, y), ground_baseline_y)
    # In Top-Down 3/4 view, objects are sorted strictly by ground_baseline_y ascending.
    # Objects with smaller Y (further north) are rendered first;
    # Objects with larger Y (closer to camera) naturally occlude objects behind them!
    elevated_objects: List[Tuple[Image.Image, Tuple[int, int], int]] = []

    # 0. MODULAR CANOPY FOREST TREES (Upper-right perimeter, y=-16, height=64, base_y=42)
    # Sits behind the stone wall (wall base_y=84), establishing a dense background forest!
    elevated_objects.append((mod_tree_sp, (248, -16), 42))
    elevated_objects.append((mod_tree_sp, (296, -16), 42))
    elevated_objects.append((mod_tree_sp, (344, -16), 42))

    # 1. UPPER TERRACE WALL SECTIONS (y=20, height=64, base_y=84)
    # 4 free-standing vertical wall sections along north-east border
    for wx in range(240, 368, 32):
        elevated_objects.append((wall_section, (wx, 20), 84))

    # 2. WALL-CREVICE FLORA (growing in mortar seams at y=52, base_y=68)
    elevated_objects.append((crack_flora, (268, 52), 68))
    elevated_objects.append((crack_flora, (332, 52), 68))
    elevated_objects.append((crack_flora, (196, 118), 126))  # Stairway footing seam

    # 3. ANCIENT SACRED OAK TREE (LANDMARK HERO TREE):
    # Planted in deep grass soil on Upper Terrace at (x=16, y=-26).
    # Height = 128px; trunk base is at y = -26 + 120 = 94.
    elevated_objects.append((oak_tree, (16, -26), 94))

    # 4. UPPER TERRACE GARDEN HERBS & GROUND FLORA (in tilled soil, y=24..48, base_y=36..60)
    elevated_objects.append((new_plant, (144, 24), 36))
    elevated_objects.append((new_plant, (172, 24), 36))
    elevated_objects.append((new_plant, (200, 24), 36))
    elevated_objects.append((new_plant, (156, 40), 52))
    elevated_objects.append((new_plant, (186, 40), 52))

    # 5. BLOCKED ROCKS & PEBBLES (Slynyrd Blocking Technique):
    elevated_objects.append((rock_s_sp, (120, 74), 86))    # Upper terrace verge pebble
    elevated_objects.append((rock_m_sp, (272, 120), 146))  # Lower cliff footing boulder (32x32)
    elevated_objects.append((rock_s_sp, (114, 214), 226))  # Lower roadside pebble (16x16)

    # 6. UPPER TERRACE CLIFF VERGE SHRUB (x=120, y=60, base_y=90)
    elevated_objects.append((multi_shrub, (120, 60), 90))

    # 6. MODULAR HEDGEROW BORDER on upper terrace (x=136, y=52, base_y=92)
    hedge_tile = plant_ref.crop((224, 192, 288, 256))
    elevated_objects.append((hedge_tile, (136, 42), 92))

    # 7. DENSE LOW BUSHES AT CLIFF FOOTINGS (Lower level, y=116, base_y=140)
    # Hugging the rock base where moisture and soil collect naturally:
    elevated_objects.append((dense_bush, (66, 116), 140))    # West cliff base
    elevated_objects.append((dense_bush, (236, 116), 140))   # East cliff base

    # 8. DENSE LOW BUSH AT STONE PLATFORM VERGE (x=16, y=188, base_y=212)
    # In the grass verge west of the paved platform (NOT on stone!):
    elevated_objects.append((dense_bush, (16, 188), 212))

    # 9. MULTI-STEM WOODY SHRUBS ON LOWER MEADOW (y=146 & 232, base_y=176 & 262)
    elevated_objects.append((multi_shrub, (326, 146), 176))  # Meadow east border
    elevated_objects.append((multi_shrub, (244, 232), 262))  # Valley clearing

    # 10. LOWER COLUMNAR TREE:
    # Planted in open turf on east side at (x=290, y=148).
    # Height = 96px; base_y = 148 + 92 = 240.
    # Framed in deep meadow grass, well away from path and plaza!
    elevated_objects.append((col_tree, (290, 148), 240))

    # 11. DENSE LOW BUSH IN LOWER SOUTHEAST MEADOW (x=306, y=228, base_y=252)
    elevated_objects.append((dense_bush, (306, 228), 252))

    # 12. NATURAL GROUND FLORA & FERNS (Studied TX Plant rows 12..14)
    # Scattered naturally in turf clearings and roadside margins:
    flora_a = plant_ref.crop((0, 384, 32, 416))
    flora_b = plant_ref.crop((32, 384, 64, 416))
    flora_c = plant_ref.crop((64, 384, 96, 416))

    elevated_objects.append((flora_a, (48, 134), 144))
    elevated_objects.append((flora_b, (216, 146), 156))
    elevated_objects.append((flora_c, (308, 138), 148))
    elevated_objects.append((flora_a, (184, 248), 258))
    elevated_objects.append((flora_b, (264, 208), 218))
    elevated_objects.append((flora_c, (344, 192), 202))
    elevated_objects.append((new_plant, (76, 260), 270))
    elevated_objects.append((new_plant, (324, 264), 274))

    # RENDER ELEVATED OBJECTS IN STRICT Y-SORTED ORDER
    # Guarantees that objects closer to camera (higher base_y) naturally overlap
    # objects further away (smaller base_y) without hardcoded layer conflicts!
    elevated_objects.sort(key=lambda obj: obj[2])

    for sprite, (pos_x, pos_y), base_y in elevated_objects:
        scene.alpha_composite(sprite, (pos_x, pos_y))

    # =========================================================================
    # EXPORT OUTPUTS (1x, 2x, 4x NEAREST-NEIGHBOR RESOLUTIONS)
    # =========================================================================
    output_path.parent.mkdir(parents=True, exist_ok=True)
    scene.save(output_path)
    print(f"[Master Scene Revised] Saved 1x: {output_path}")

    # 2x nearest-neighbor zoom (768x576)
    z2 = scene.resize((scene_w * 2, scene_h * 2), Image.Resampling.NEAREST)
    z2_path = output_path.parent / (output_path.stem + "_2x.png")
    z2.save(z2_path)
    print(f"[Master Scene Revised] Saved 2x: {z2_path}")

    # 4x nearest-neighbor zoom (1536x1152)
    z4 = scene.resize((scene_w * 4, scene_h * 4), Image.Resampling.NEAREST)
    z4_path = output_path.parent / (output_path.stem + "_4x.png")
    z4.save(z4_path)
    print(f"[Master Scene Revised] Saved 4x: {z4_path}")

    return scene


if __name__ == "__main__":
    out_dir = WORKSPACE_ROOT / "game_assets/environments"
    build_master_adventure_environment(out_dir / "master_adventure_environment.png")
