"""
Unit and integration tests for the Items, Drops, Weapons, and Containers System.
Tests:
- Generator functions for drops, containers, weapons, armor, and consumables
- Multi-frame animations and tags
- MCP create_game_item tool execution
- ProductionToolDispatcher generate_item contract
- Godot 4.x SpriteFrames (.tres) resource generation
"""

from pathlib import Path
import pytest
from PIL import Image

from libresprite_game_mcp.core.aseprite_file import AsepriteProject
from libresprite_game_mcp.core.dispatcher import ProductionToolDispatcher
from libresprite_game_mcp.generators.item_generator import (
    build_animated_crystal_shard,
    build_animated_heart_pickup,
    build_animated_key_pickup,
    build_animated_gem_drop,
    build_animated_chest_project,
    build_animated_pot_break_project,
    generate_weapon_icon,
    generate_armor_icon,
    generate_consumable_icon,
)
from libresprite_game_mcp.server import create_game_item


@pytest.fixture
def temp_workspace() -> Path:
    ws = Path("test_tmp/item_test_ws")
    ws.mkdir(parents=True, exist_ok=True)
    yield ws
    # Clean up test files
    import shutil
    shutil.rmtree(ws, ignore_errors=True)


# ==============================================================================
# 1. DIRECT GENERATOR TESTS
# ==============================================================================

def test_crystal_shard_generator():
    for elem in ["radiant", "void", "arcane", "life"]:
        proj = build_animated_crystal_shard(size=16, element=elem)
        assert isinstance(proj, AsepriteProject)
        assert len(proj.sprite.frames) == 4
        assert proj.width == 16
        assert proj.height == 16
        tags = [t.name for t in proj.sprite.tags]
        assert "float" in tags

        # Check that non-transparent pixels exist
        frames = proj.get_all_frame_images()
        assert len(frames) == 4
        for f in frames:
            assert f.size == (16, 16)
            assert f.mode == "RGBA"
            assert f.getchannel("A").getextrema()[1] > 0


def test_heart_pickup_generator():
    proj = build_animated_heart_pickup(size=16)
    assert len(proj.sprite.frames) == 4
    tags = [t.name for t in proj.sprite.tags]
    assert "pulse" in tags


def test_key_pickup_generator():
    for k_type in ["golden", "skeleton"]:
        proj = build_animated_key_pickup(size=16, key_type=k_type)
        assert len(proj.sprite.frames) == 4
        tags = [t.name for t in proj.sprite.tags]
        assert "idle" in tags


def test_gem_drop_generator():
    for gem in ["ruby", "sapphire", "emerald", "amethyst", "diamond"]:
        proj = build_animated_gem_drop(size=16, gem_type=gem)
        assert len(proj.sprite.frames) == 4
        tags = [t.name for t in proj.sprite.tags]
        assert "glimmer" in tags


def test_chest_container_generator():
    for ch_type in ["wood_gold", "sanctuary_white", "shadow_crypt"]:
        proj = build_animated_chest_project(size=16, chest_type=ch_type)
        assert len(proj.sprite.frames) == 4
        tags = {t.name: (t.from_frame, t.to_frame) for t in proj.sprite.tags}
        assert "idle" in tags
        assert "open" in tags
        assert tags["idle"] == (0, 0)
        assert tags["open"] == (0, 3)


def test_pot_breakable_generator():
    for pot_type in ["terracotta", "urn_ancient"]:
        proj = build_animated_pot_break_project(size=16, pot_type=pot_type)
        assert len(proj.sprite.frames) == 4
        tags = {t.name: (t.from_frame, t.to_frame) for t in proj.sprite.tags}
        assert "idle" in tags
        assert "shatter" in tags


def test_weapon_icons_generator():
    weapons = ["radiant_sword", "void_dagger", "iron_broadsword", "shadow_scythe", "starlight_staff", "hunter_bow"]
    for w in weapons:
        img16 = generate_weapon_icon(w, size=16)
        img32 = generate_weapon_icon(w, size=32)
        assert img16.size == (16, 16)
        assert img32.size == (32, 32)
        assert img16.getchannel("A").getextrema()[1] > 0


def test_armor_icons_generator():
    armors = ["radiant_shield", "iron_buckler", "void_barrier"]
    for a in armors:
        img = generate_armor_icon(a, size=16)
        assert img.size == (16, 16)
        assert img.getchannel("A").getextrema()[1] > 0


def test_consumable_icons_generator():
    consumables = ["health_potion", "mana_potion", "elixir_dawn", "void_draught", "cozy_apple", "golden_apple", "glow_mushroom", "ancient_scroll"]
    for c in consumables:
        img = generate_consumable_icon(c, size=16)
        assert img.size == (16, 16)
        assert img.getchannel("A").getextrema()[1] > 0


# ==============================================================================
# 2. MCP TOOL AND ENGINE EXPORT TESTS
# ==============================================================================

def test_mcp_create_game_item_animated_with_godot(temp_workspace: Path):
    result = create_game_item(
        item_type="shard",
        name="test_radiant_shard",
        size=16,
        variant="radiant",
        export_gif=True,
        export_sheet=True,
        export_godot=True,
        output_dir=str(temp_workspace),
    )
    assert result["item_type"] == "shard"
    assert result["variant"] == "radiant"
    assert Path(result["aseprite_project"]).exists()
    assert Path(result["sheet_png"]).exists()
    assert Path(result["sheet_json"]).exists()
    assert Path(result["preview_gif"]).exists()
    assert Path(result["godot_tres"]).exists()

    # Verify Godot .tres file content
    tres_text = Path(result["godot_tres"]).read_text(encoding="utf-8")
    assert '[gd_resource type="SpriteFrames"' in tres_text
    assert 'name": &"float"' in tres_text


def test_mcp_create_game_item_chest_container(temp_workspace: Path):
    result = create_game_item(
        item_type="chest",
        name="test_dungeon_chest",
        size=16,
        variant="wood_gold",
        export_gif=True,
        export_sheet=True,
        export_godot=True,
        output_dir=str(temp_workspace),
    )
    assert Path(result["aseprite_project"]).exists()
    assert Path(result["preview_gif"]).exists()
    assert Path(result["godot_tres"]).exists()


def test_mcp_create_game_item_static_weapon(temp_workspace: Path):
    result = create_game_item(
        item_type="weapon",
        name="test_void_dagger",
        size=16,
        variant="void_dagger",
        output_dir=str(temp_workspace),
    )
    assert Path(result["image_png"]).exists()
    img = Image.open(result["image_png"])
    assert img.size == (16, 16)


# ==============================================================================
# 3. DISPATCHER CONTRACT TESTS
# ==============================================================================

def test_dispatcher_generate_item_contract(temp_workspace: Path):
    dispatcher = ProductionToolDispatcher()

    # Test animated drop dispatch
    res_drop = dispatcher.dispatch(
        "generate_item",
        {
            "item_id": "drop_vitality",
            "category": "heart",
            "size": 16,
            "export_gif": True,
            "export_godot": True,
        },
        workspace=temp_workspace,
    )
    assert Path(res_drop["project_path"]).exists()
    assert Path(res_drop["sheet_path"]).exists()
    assert Path(res_drop["preview_gif"]).exists()
    assert Path(res_drop["godot_tres"]).exists()

    # Test static weapon dispatch
    res_weapon = dispatcher.dispatch(
        "generate_item",
        {
            "item_id": "weapon_broadsword",
            "category": "weapon",
            "variant": "iron_broadsword",
            "size": 16,
        },
        workspace=temp_workspace,
    )
    assert Path(res_weapon["project_path"]).exists()
