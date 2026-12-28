"""
Unit and integration tests for Spells, Magic, and Visual Effects (VFX) System.
Tests:
- Generator functions for projectiles, impacts, AoE runes, and auras
- Frame counts, tags, and non-empty pixel alpha checks
- MCP create_spell_effect tool execution
- ProductionToolDispatcher generate_spell contract
- Godot 4.x SpriteFrames (.tres) resource generation
"""

from pathlib import Path
import pytest
from PIL import Image

from libresprite_game_mcp.core.aseprite_file import AsepriteProject
from libresprite_game_mcp.core.dispatcher import ProductionToolDispatcher
from libresprite_game_mcp.generators.vfx_generator import (
    build_animated_projectile,
    build_animated_impact,
    build_animated_aoe_rune,
    build_animated_shield_aura,
)
from libresprite_game_mcp.server import create_spell_effect


@pytest.fixture
def temp_workspace() -> Path:
    ws = Path("test_tmp/spell_test_ws")
    ws.mkdir(parents=True, exist_ok=True)
    yield ws
    import shutil
    shutil.rmtree(ws, ignore_errors=True)


# ==============================================================================
# 1. DIRECT GENERATOR TESTS
# ==============================================================================

def test_projectile_generator():
    projectiles = ["radiant_sunbolt", "void_orb", "arcane_fireball", "frost_lance"]
    for spell in projectiles:
        proj = build_animated_projectile(spell_type=spell, size=32)
        assert isinstance(proj, AsepriteProject)
        assert proj.width == 32
        assert proj.height == 32
        assert len(proj.sprite.frames) == 4
        tags = [t.name for t in proj.sprite.tags]
        assert "travel" in tags

        frames = proj.get_all_frame_images()
        assert len(frames) == 4
        for f in frames:
            assert f.size == (32, 32)
            assert f.mode == "RGBA"
            assert f.getchannel("A").getextrema()[1] > 0


def test_impact_generator():
    impacts = ["radiant_burst", "void_implosion", "slash_hitspark", "fire_explosion"]
    for imp in impacts:
        proj = build_animated_impact(impact_type=imp, size=32)
        assert isinstance(proj, AsepriteProject)
        assert proj.width == 32
        assert proj.height == 32
        assert len(proj.sprite.frames) == 5
        tags = [t.name for t in proj.sprite.tags]
        assert "impact" in tags

        frames = proj.get_all_frame_images()
        assert len(frames) == 5
        for f in frames:
            assert f.size == (32, 32)
            assert f.getchannel("A").getextrema()[1] > 0


def test_aoe_rune_generator():
    runes = ["sanctuary_circle", "abyssal_rift"]
    for r in runes:
        proj = build_animated_aoe_rune(rune_type=r, size=32)
        assert isinstance(proj, AsepriteProject)
        assert len(proj.sprite.frames) == 4
        tags = [t.name for t in proj.sprite.tags]
        assert "pulse" in tags


def test_shield_aura_generator():
    auras = ["holy_barrier", "shadow_shroud"]
    for a in auras:
        proj = build_animated_shield_aura(aura_type=a, size=32)
        assert isinstance(proj, AsepriteProject)
        assert len(proj.sprite.frames) == 4
        tags = [t.name for t in proj.sprite.tags]
        assert "idle" in tags


# ==============================================================================
# 2. MCP TOOL AND ENGINE EXPORT TESTS
# ==============================================================================

def test_mcp_create_spell_effect_projectile(temp_workspace: Path):
    result = create_spell_effect(
        spell_type="radiant_sunbolt",
        name="test_sunbolt",
        category="projectile",
        size=32,
        export_gif=True,
        export_sheet=True,
        export_godot=True,
        output_dir=str(temp_workspace),
    )
    assert result["spell_type"] == "radiant_sunbolt"
    assert result["category"] == "projectile"
    assert Path(result["aseprite_project"]).exists()
    assert Path(result["sheet_png"]).exists()
    assert Path(result["sheet_json"]).exists()
    assert Path(result["preview_gif"]).exists()
    assert Path(result["godot_tres"]).exists()

    # Verify Godot SpriteFrames content
    tres_text = Path(result["godot_tres"]).read_text(encoding="utf-8")
    assert '[gd_resource type="SpriteFrames"' in tres_text
    assert 'name": &"travel"' in tres_text


def test_mcp_create_spell_effect_impact(temp_workspace: Path):
    result = create_spell_effect(
        spell_type="radiant_burst",
        name="test_sunburst",
        category="impact",
        size=32,
        export_gif=True,
        export_sheet=True,
        export_godot=True,
        output_dir=str(temp_workspace),
    )
    assert Path(result["aseprite_project"]).exists()
    assert Path(result["preview_gif"]).exists()
    assert Path(result["godot_tres"]).exists()

    tres_text = Path(result["godot_tres"]).read_text(encoding="utf-8")
    assert '[gd_resource type="SpriteFrames"' in tres_text
    assert 'name": &"impact"' in tres_text


# ==============================================================================
# 3. DISPATCHER CONTRACT TESTS
# ==============================================================================

def test_dispatcher_generate_spell_contract(temp_workspace: Path):
    dispatcher = ProductionToolDispatcher()
    res = dispatcher.dispatch(
        "generate_spell",
        {
            "spell_id": "spell_fireball",
            "category": "projectile",
            "spell_type": "arcane_fireball",
            "size": 32,
            "export_gif": True,
            "export_godot": True,
        },
        workspace=temp_workspace,
    )
    assert Path(res["project_path"]).exists()
    assert Path(res["sheet_path"]).exists()
    assert Path(res["preview_gif"]).exists()
    assert Path(res["godot_tres"]).exists()
