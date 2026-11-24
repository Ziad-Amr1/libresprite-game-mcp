"""
Unit and integration tests for Furniture, Obstacles/Hazards, and Parallax Backgrounds.
Tests:
- Generator functions for tables, chairs, beds, storage, fireplaces, clocks, tapestries
- Generator functions for spikes, sawblades, crates, barrels, bear traps, toxic pools
- Parallax background generator (multi-layer 320x180, seamless loop, composite, Aseprite layers, config JSON)
- MCP tools: create_furniture_prop, create_obstacle_hazard, create_parallax_background
- ProductionToolDispatcher contracts for furniture, obstacles, and backgrounds
- Pydantic models: FurnitureSpec, ObstacleSpec, BackgroundSpec
"""

from pathlib import Path
import pytest
from PIL import Image

from libresprite_game_mcp.core.aseprite_file import AsepriteProject
from libresprite_game_mcp.core.dispatcher import ProductionToolDispatcher
from libresprite_game_mcp.models.schemas import FurnitureSpec, ObstacleSpec, BackgroundSpec
from libresprite_game_mcp.generators.furniture_generator import (
    generate_table,
    generate_chair,
    generate_bed,
    generate_bookshelf,
    build_animated_fireplace,
    build_animated_clock,
    generate_tapestry,
)
from libresprite_game_mcp.generators.obstacle_generator import (
    build_animated_spikes,
    build_animated_sawblade,
    generate_crate,
    build_animated_barrel,
    build_animated_bear_trap,
    build_animated_toxic_pool,
)
from libresprite_game_mcp.generators.background_generator import (
    generate_parallax_background,
    save_parallax_background_assets,
)
from libresprite_game_mcp.server import (
    create_furniture_prop,
    create_obstacle_hazard,
    create_parallax_background,
)


@pytest.fixture
def temp_workspace() -> Path:
    ws = Path("test_tmp/env_test_ws")
    ws.mkdir(parents=True, exist_ok=True)
    yield ws
    import shutil
    shutil.rmtree(ws, ignore_errors=True)


# ==============================================================================
# 1. DIRECT GENERATOR TESTS: FURNITURE
# ==============================================================================

def test_furniture_generators():
    # Tables
    for t in ["wooden_tavern", "scholar_desk", "stone_altar"]:
        img = generate_table(table_type=t, width=32, height=16)
        assert isinstance(img, Image.Image)
        assert img.size == (32, 16)
        assert img.mode == "RGBA"
        assert img.getchannel("A").getextrema()[1] > 0

    # Seating
    for c in ["wooden_chair", "cushioned_stool"]:
        img = generate_chair(chair_type=c, width=16, height=16)
        assert isinstance(img, Image.Image)
        assert img.size == (16, 16)
        assert img.getchannel("A").getextrema()[1] > 0

    for c in ["royal_throne", "crypt_throne"]:
        img = generate_chair(chair_type=c, width=16, height=24)
        assert isinstance(img, Image.Image)
        assert img.size == (16, 24)
        assert img.getchannel("A").getextrema()[1] > 0

    # Beds
    for b in ["rustic_wood", "royal_canopy"]:
        img = generate_bed(bed_type=b, width=32, height=32)
        assert isinstance(img, Image.Image)
        assert img.size == (32, 32)
        assert img.getchannel("A").getextrema()[1] > 0

    # Storage
    for s in ["library_bookshelf", "alchemist_cabinet"]:
        img = generate_bookshelf(shelf_type=s, width=16, height=32)
        assert isinstance(img, Image.Image)
        assert img.size == (16, 32)
        assert img.getchannel("A").getextrema()[1] > 0

    # Tapestry
    for tap in ["royal_sun", "arcane_eye"]:
        img = generate_tapestry(tapestry_type=tap, width=16, height=32)
        assert isinstance(img, Image.Image)
        assert img.size == (16, 32)
        assert img.getchannel("A").getextrema()[1] > 0

    # Animated Fireplace
    fire_proj = build_animated_fireplace(width=32, height=32)
    assert isinstance(fire_proj, AsepriteProject)
    assert len(fire_proj.sprite.frames) == 4
    assert "crackle" in [t.name for t in fire_proj.sprite.tags]
    for f in fire_proj.get_all_frame_images():
        assert f.size == (32, 32)
        assert f.getchannel("A").getextrema()[1] > 0

    # Animated Clock
    clock_proj = build_animated_clock(width=16, height=32)
    assert isinstance(clock_proj, AsepriteProject)
    assert len(clock_proj.sprite.frames) == 4
    assert "tick" in [t.name for t in clock_proj.sprite.tags]
    for f in clock_proj.get_all_frame_images():
        assert f.size == (16, 32)
        assert f.getchannel("A").getextrema()[1] > 0


# ==============================================================================
# 2. DIRECT GENERATOR TESTS: OBSTACLES & HAZARDS
# ==============================================================================

def test_obstacle_generators():
    # Retractable Spikes
    for st in ["floor_metal", "floor_blood"]:
        spikes_proj = build_animated_spikes(width=16, height=16, spike_type=st)
        assert isinstance(spikes_proj, AsepriteProject)
        assert len(spikes_proj.sprite.frames) == 4
        tags = [t.name for t in spikes_proj.sprite.tags]
        assert "idle_hidden" in tags
        assert "thrust" in tags
        for f in spikes_proj.get_all_frame_images():
            assert f.size == (16, 16)
            assert f.getchannel("A").getextrema()[1] > 0

    # Spinning Sawblade
    saw_proj = build_animated_sawblade(size=32)
    assert isinstance(saw_proj, AsepriteProject)
    assert len(saw_proj.sprite.frames) == 4
    assert "spin" in [t.name for t in saw_proj.sprite.tags]
    for f in saw_proj.get_all_frame_images():
        assert f.size == (32, 32)
        assert f.getchannel("A").getextrema()[1] > 0

    # Crates
    for cr in ["wooden_cargo", "reinforced_metal", "ancient_stone"]:
        c_img = generate_crate(crate_type=cr, size=16)
        assert isinstance(c_img, Image.Image)
        assert c_img.size == (16, 16)
        assert c_img.getchannel("A").getextrema()[1] > 0

    # TNT Barrel
    barrel_proj = build_animated_barrel(barrel_type="explosive_tnt", size=16)
    assert isinstance(barrel_proj, AsepriteProject)
    assert len(barrel_proj.sprite.frames) == 4
    assert "fuse_burn" in [t.name for t in barrel_proj.sprite.tags]
    for f in barrel_proj.get_all_frame_images():
        assert f.size == (16, 16)
        assert f.getchannel("A").getextrema()[1] > 0

    # Bear Trap
    trap_proj = build_animated_bear_trap(size=16)
    assert isinstance(trap_proj, AsepriteProject)
    assert len(trap_proj.sprite.frames) == 4
    tags = [t.name for t in trap_proj.sprite.tags]
    assert "armed" in tags
    assert "snap" in tags
    for f in trap_proj.get_all_frame_images():
        assert f.size == (16, 16)
        assert f.getchannel("A").getextrema()[1] > 0

    # Bubbling Pools
    for pt in ["acid", "lava", "void_ooze"]:
        pool_proj = build_animated_toxic_pool(width=32, height=16, pool_type=pt)
        assert isinstance(pool_proj, AsepriteProject)
        assert len(pool_proj.sprite.frames) == 4
        assert "bubble" in [t.name for t in pool_proj.sprite.tags]
        for f in pool_proj.get_all_frame_images():
            assert f.size == (32, 16)
            assert f.getchannel("A").getextrema()[1] > 0


# ==============================================================================
# 3. DIRECT GENERATOR TESTS: PARALLAX BACKGROUNDS
# ==============================================================================

def test_parallax_background_generators():
    biomes = ["cozy_meadow", "velvet_cavern", "radiant_citadel", "abyssal_void"]
    for biome in biomes:
        bg_data = generate_parallax_background(biome=biome, width=320, height=180)
        assert bg_data["width"] == 320
        assert bg_data["height"] == 180

        # Verify 4 layers
        layers = bg_data["layers"]
        assert len(layers) == 4
        assert "layer_0_sky" in layers
        assert "layer_1_far" in layers
        assert "layer_2_mid" in layers
        assert "layer_3_near" in layers

        for lk, l_img in layers.items():
            assert l_img.size == (320, 180)
            assert l_img.mode == "RGBA"
            assert l_img.getchannel("A").getextrema()[1] > 0

        # Verify Composite
        comp = bg_data["composite"]
        assert isinstance(comp, Image.Image)
        assert comp.size == (320, 180)
        # Background composite must have full opacity
        assert comp.getchannel("A").getextrema()[0] == 255

        # Verify Aseprite multi-layer project
        proj = bg_data["project"]
        assert isinstance(proj, AsepriteProject)
        assert set(proj.layers.keys()) == {"Sky", "Far", "Mid", "Near"}

        # Verify Godot 4 Parallax config
        cfg = bg_data["parallax_config"]
        assert cfg["resolution"] == [320, 180]
        assert "layers" in cfg
        assert len(cfg["layers"]) == 4


def test_three_layer_forest_background_generators():
    forest_biomes = ["deep_forest", "misty_pines", "enchanted_forest"]
    for biome in forest_biomes:
        bg_data = generate_parallax_background(biome=biome, width=320, height=180)
        assert bg_data["width"] == 320
        assert bg_data["height"] == 180
        assert bg_data["layer_count"] == 3

        # Verify exactly 3 distinct layers
        layers = bg_data["layers"]
        assert len(layers) == 3
        assert "layer_1_back" in layers
        assert "layer_2_mid" in layers
        assert "layer_3_fore" in layers

        # Verify each layer's dimensions and mode
        for lk, l_img in layers.items():
            assert l_img.size == (320, 180)
            assert l_img.mode == "RGBA"
            assert l_img.getchannel("A").getextrema()[1] > 0

        # Layer 1 is a solid background (alpha=255 everywhere)
        assert layers["layer_1_back"].getchannel("A").getextrema()[0] == 255
        # Layer 2 & 3 have transparency for proper overlaying
        assert layers["layer_2_mid"].getchannel("A").getextrema()[0] == 0
        assert layers["layer_3_fore"].getchannel("A").getextrema()[0] == 0

        # Verify Composite
        comp = bg_data["composite"]
        assert isinstance(comp, Image.Image)
        assert comp.size == (320, 180)
        assert comp.getchannel("A").getextrema()[0] == 255

        # Verify Aseprite multi-layer project with 3 named layers
        proj = bg_data["project"]
        assert isinstance(proj, AsepriteProject)
        assert set(proj.layers.keys()) == {"Back", "Mid", "Fore"}

        # Verify Godot 4 Parallax config
        cfg = bg_data["parallax_config"]
        assert cfg["layer_count"] == 3
        assert cfg["resolution"] == [320, 180]
        assert len(cfg["layers"]) == 3
        assert "layer_1_back" in cfg["layers"]
        assert "layer_2_mid" in cfg["layers"]
        assert "layer_3_fore" in cfg["layers"]


# ==============================================================================
# 4. MCP TOOL TESTS
# ==============================================================================

def test_mcp_furniture_prop_tool(temp_workspace: Path):
    res_static = create_furniture_prop(
        category="table",
        name="test_table",
        variant="stone_altar",
        output_dir=str(temp_workspace),
    )
    assert Path(res_static["image_png"]).exists()

    res_anim = create_furniture_prop(
        category="fireplace",
        name="test_fireplace",
        export_gif=True,
        export_sheet=True,
        export_godot=True,
        output_dir=str(temp_workspace),
    )
    assert Path(res_anim["aseprite_project"]).exists()
    assert Path(res_anim["preview_gif"]).exists()
    assert Path(res_anim["sheet_png"]).exists()
    assert Path(res_anim["godot_tres"]).exists()


def test_mcp_obstacle_hazard_tool(temp_workspace: Path):
    res = create_obstacle_hazard(
        category="spikes",
        name="test_spikes",
        variant="floor_metal",
        export_gif=True,
        export_sheet=True,
        export_godot=True,
        output_dir=str(temp_workspace),
    )
    assert Path(res["aseprite_project"]).exists()
    assert Path(res["preview_gif"]).exists()
    assert Path(res["sheet_png"]).exists()
    assert Path(res["godot_tres"]).exists()


def test_mcp_parallax_background_tool(temp_workspace: Path):
    res = create_parallax_background(
        biome="cozy_meadow",
        name="test_bg_meadow",
        width=320,
        height=180,
        output_dir=str(temp_workspace),
    )
    assert Path(res["aseprite_project"]).exists()
    assert Path(res["composite_png"]).exists()
    assert Path(res["parallax_json"]).exists()
    for lk, lpath in res["layers"].items():
        assert Path(lpath).exists()


# ==============================================================================
# 5. DISPATCHER CONTRACT TESTS
# ==============================================================================

def test_dispatcher_environment_tools(temp_workspace: Path):
    dispatcher = ProductionToolDispatcher()

    # Furniture contract
    f_res = dispatcher.dispatch(
        "generate_furniture",
        {"prop_id": "disp_chair", "category": "seating", "variant": "wooden_chair"},
        temp_workspace,
    )
    assert Path(f_res["project_path"]).exists()

    # Obstacle contract
    o_res = dispatcher.dispatch(
        "generate_obstacle",
        {"obstacle_id": "disp_saw", "category": "sawblade", "variant": "steel_circular"},
        temp_workspace,
    )
    assert Path(o_res["project_path"]).exists()

    # Background contract
    b_res = dispatcher.dispatch(
        "generate_background",
        {"background_id": "disp_cavern", "biome": "velvet_cavern"},
        temp_workspace,
    )
    assert Path(b_res["project_path"]).exists()
    assert Path(b_res["composite_png"]).exists()


# ==============================================================================
# 6. SCHEMAS VALIDATION TESTS
# ==============================================================================

def test_environment_schemas():
    furn = FurnitureSpec(prop_id="f1", name="Table", category="table", variant="wooden_tavern")
    assert furn.prop_id == "f1"
    assert furn.dimensions == (32, 16)

    obs = ObstacleSpec(obstacle_id="o1", name="Spikes", category="spikes", variant="floor_metal")
    assert obs.obstacle_id == "o1"
    assert obs.animated is True

    bg = BackgroundSpec(background_id="b1", biome="abyssal_void")
    assert bg.dimensions == (320, 180)
    assert bg.export_aseprite is True
