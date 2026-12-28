"""
Unit and Integration Tests for Top-Down Village and Adventure Asset Suite.
Tests:
- 32x32 integer tile unit proportions
- Unified warm umber inking (#311512) and soft decoupled shadow decal passes
- Village props: blacksmith anvil, water well, market cart, notice board
- Animated entities: stone firepit (4 frames), blacksmith NPC (4 frames)
- Nature assets: autumn golden oak, berry bush
- Multi-layer village diorama and showcase sheet
- Dispatcher contracts (production & mock)
- MCP server tool integration
"""

from __future__ import annotations

import shutil
from pathlib import Path
import pytest
from PIL import Image

from libresprite_game_mcp.generators.top_down_generator import (
    C_DARK_UMBER,
    C_SHADOW_DECAL,
    generate_blacksmith_anvil,
    generate_water_well,
    generate_market_cart,
    generate_notice_board,
    build_animated_stone_firepit,
    generate_autumn_golden_oak,
    generate_berry_bush,
    build_animated_blacksmith_npc,
    build_village_expansion_diorama,
    generate_village_expansion_diorama,
    generate_village_expansion_showcase,
)


def _get_pixels(img: Image.Image):
    return img.get_flattened_data() if hasattr(img, "get_flattened_data") else img.getdata()
from libresprite_game_mcp.core.dispatcher import ProductionToolDispatcher, MockToolDispatcher
from libresprite_game_mcp.server import create_top_down_village_prop


@pytest.fixture
def test_village_workspace() -> Path:
    ws = Path("test_tmp/top_down_village_ws")
    if ws.exists():
        shutil.rmtree(ws, ignore_errors=True)
    ws.mkdir(parents=True, exist_ok=True)
    yield ws
    if ws.exists():
        shutil.rmtree(ws, ignore_errors=True)


# -----------------------------------------------------------------------------
# 1. INDIVIDUAL PROPS & DECOUPLED SHADOW TESTS
# -----------------------------------------------------------------------------

def test_blacksmith_anvil_generation():
    """Verifies that anvil generates 32x32 prop and decoupled shadow decal."""
    prop, shadow = generate_blacksmith_anvil(32)
    assert prop.size == (32, 32)
    assert shadow.size == (32, 32)
    assert prop.mode == "RGBA"
    assert shadow.mode == "RGBA"

    # Check shadow has warm umber alpha ~120
    shadow_data = list(_get_pixels(shadow))
    colored_pixels = [p for p in shadow_data if p[3] > 0]
    assert len(colored_pixels) > 0
    sample_pixel = colored_pixels[0]
    # Red should match C_SHADOW_DECAL (49, 21, 18, 120)
    assert sample_pixel[0] == C_SHADOW_DECAL[0]
    assert sample_pixel[1] == C_SHADOW_DECAL[1]
    assert sample_pixel[2] == C_SHADOW_DECAL[2]
    assert 100 <= sample_pixel[3] <= 140


def test_water_well_generation():
    """Verifies 64x64 water well with masonry basin and gabled roof."""
    prop, shadow = generate_water_well(64, 64)
    assert prop.size == (64, 64)
    assert shadow.size == (64, 64)

    # Check non-empty pixels in prop and shadow
    prop_pixels = [p for p in _get_pixels(prop) if p[3] > 0]
    shadow_pixels = [p for p in _get_pixels(shadow) if p[3] > 0]
    assert len(prop_pixels) > 200
    assert len(shadow_pixels) > 100


def test_market_cart_generation():
    """Verifies 64x64 market cart with striped awning and wood wheels."""
    prop, shadow = generate_market_cart(64, 64)
    assert prop.size == (64, 64)
    assert shadow.size == (64, 64)

    prop_pixels = [p for p in _get_pixels(prop) if p[3] > 0]
    assert len(prop_pixels) > 200


def test_notice_board_generation():
    """Verifies 32x32 notice board with wooden posts and posted parchment."""
    prop, shadow = generate_notice_board(32)
    assert prop.size == (32, 32)
    assert shadow.size == (32, 32)

    prop_pixels = [p for p in _get_pixels(prop) if p[3] > 0]
    assert len(prop_pixels) > 50


def test_autumn_golden_oak_generation():
    """Verifies 64x64 golden oak with directional sunlight highlights and shadow."""
    prop, shadow = generate_autumn_golden_oak(64, 64)
    assert prop.size == (64, 64)
    assert shadow.size == (64, 64)

    prop_pixels = [p for p in _get_pixels(prop) if p[3] > 0]
    assert len(prop_pixels) > 300


def test_berry_bush_generation():
    """Verifies 32x32 berry bush with olive green foliage and red berry clusters."""
    prop, shadow = generate_berry_bush(32)
    assert prop.size == (32, 32)
    assert shadow.size == (32, 32)

    prop_pixels = [p for p in _get_pixels(prop) if p[3] > 0]
    assert len(prop_pixels) > 50


# -----------------------------------------------------------------------------
# 2. ANIMATED ENTITIES TESTS
# -----------------------------------------------------------------------------

def test_animated_stone_firepit():
    """Verifies animated stone firepit project and 4 animation frames."""
    project, frames, shadow = build_animated_stone_firepit(32)
    assert len(project.sprite.frames) == 4
    assert len(frames) == 4
    assert shadow.size == (32, 32)
    for f in frames:
        assert f.size == (32, 32)


def test_animated_blacksmith_npc():
    """Verifies animated blacksmith NPC project with hammer strike animation."""
    project, frames, shadow = build_animated_blacksmith_npc(32)
    assert len(project.sprite.frames) == 4
    assert len(frames) == 4
    assert shadow.size == (32, 32)
    for f in frames:
        assert f.size == (32, 32)


# -----------------------------------------------------------------------------
# 3. DIORAMA & SHOWCASE TESTS
# -----------------------------------------------------------------------------

def test_village_expansion_diorama():
    """Verifies complete multi-layer village diorama scene."""
    diorama = build_village_expansion_diorama(384, 256)
    assert diorama["composite"].size == (384, 256)
    assert diorama["layer_ground"].size == (384, 256)
    assert diorama["layer_shadows"].size == (384, 256)
    assert diorama["layer_props"].size == (384, 256)
    assert diorama["layer_entities"].size == (384, 256)

    # Check project layers
    layers = list(diorama["project"].layers.keys())
    assert "Ground" in layers
    assert "Shadows" in layers
    assert "Props_and_Plants" in layers
    assert "Entities" in layers


def test_village_expansion_showcase(test_village_workspace: Path):
    """Verifies generation of master showcase sheet."""
    showcase_file = test_village_workspace / "test_showcase.png"
    img = generate_village_expansion_showcase(output_path=showcase_file)
    assert showcase_file.exists()
    assert img.size == (420, 470)


# -----------------------------------------------------------------------------
# 4. DISPATCHER & MCP TOOL INTEGRATION TESTS
# -----------------------------------------------------------------------------

def test_dispatcher_generate_top_down_village_production(test_village_workspace: Path):
    """Verifies production dispatch for props, animated assets, and diorama."""
    dispatcher = ProductionToolDispatcher()

    # 1. Prop dispatch (water well)
    well_res = dispatcher.dispatch(
        "generate_top_down_village",
        {"asset_type": "water_well", "name": "test_well"},
        test_village_workspace,
    )
    assert Path(well_res["project_path"]).exists()
    assert Path(well_res["prop_path"]).exists()
    assert Path(well_res["shadow_path"]).exists()
    assert well_res["width"] == 64
    assert well_res["height"] == 64

    # 2. Animated dispatch (firepit)
    fp_res = dispatcher.dispatch(
        "generate_top_down_village",
        {"asset_type": "firepit", "name": "test_firepit"},
        test_village_workspace,
    )
    assert Path(fp_res["project_path"]).exists()
    assert Path(fp_res["gif_path"]).exists()
    assert fp_res["frames"] == 4

    # 3. Diorama dispatch
    dio_res = dispatcher.dispatch(
        "generate_top_down_village",
        {"asset_type": "diorama", "name": "test_village_scene"},
        test_village_workspace,
    )
    assert Path(dio_res["project_path"]).exists()
    assert Path(dio_res["composite_path"]).exists()
    assert dio_res["width"] == 384
    assert dio_res["height"] == 256


def test_dispatcher_generate_top_down_village_mock(test_village_workspace: Path):
    """Verifies mock dispatcher handling."""
    mock_dispatcher = MockToolDispatcher()
    res = mock_dispatcher.dispatch(
        "generate_top_down_village",
        {"asset_type": "anvil"},
        test_village_workspace,
    )
    assert res["asset_type"] == "anvil"
    assert res["exported"] is True


def test_server_mcp_create_top_down_village_prop(test_village_workspace: Path):
    """Verifies MCP server tool create_top_down_village_prop."""
    res = create_top_down_village_prop(
        asset_type="blacksmith_npc",
        name="test_blacksmith_npc",
        output_dir=str(test_village_workspace),
    )
    assert "project_path" in res
    assert Path(res["project_path"]).exists()
    assert res["frames"] == 4
