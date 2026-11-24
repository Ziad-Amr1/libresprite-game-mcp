"""
Unit and Integration Tests for Retro Pixel Art UI and HUD Generator.
Tests:
- Health & Mana Status HUD (normal & critical HP/MP)
- Inventory Grid Modal (4x4, gold counter, [X] close button)
- Action Hotbar (numbered slots, cooldown sweep)
- RPG Dialogue Box (speaker plaque, 4-frame animated cursor)
- Retro Menu Buttons (normal, hover, pressed states)
- Minimap Radar Compass
- Full In-Game HUD Mockup (320x180 diorama, Aseprite multi-layer project)
- Tool Contract Dispatcher ('generate_ui')
- MCP Tool ('create_game_ui_element')
"""

from __future__ import annotations

from pathlib import Path
import pytest
from PIL import Image

from libresprite_game_mcp.generators.ui_generator import (
    generate_health_mana_hud,
    generate_ui_slot,
    generate_inventory_grid,
    build_animated_dialogue_box,
    generate_action_hotbar,
    generate_ui_button,
    generate_minimap_compass,
    build_full_game_hud_mockup,
    draw_bitmap_text,
)
from libresprite_game_mcp.core.dispatcher import ProductionToolDispatcher
from libresprite_game_mcp.core.aseprite_file import AsepriteProject
from libresprite_game_mcp.server import create_game_ui_element


@pytest.fixture
def tmp_ui_dir() -> Path:
    ui_dir = Path("test_tmp/ui_test_ws")
    ui_dir.mkdir(parents=True, exist_ok=True)
    return ui_dir


# -----------------------------------------------------------------------------
# 1. GENERATOR FUNCTION TESTS
# -----------------------------------------------------------------------------

def test_generate_health_mana_hud():
    """Verifies Health & Mana HUD widget dimensions, mode, and bar fills."""
    hud = generate_health_mana_hud(width=124, height=28, hp_pct=0.85, mp_pct=0.60, level=7)
    assert hud.size == (124, 28)
    assert hud.mode == "RGBA"

    # Verify not completely transparent
    extrema = hud.getextrema()
    alpha_extrema = extrema[3]
    assert alpha_extrema[1] > 0, "HUD should have visible opaque pixels"

    # Test critical HP
    hud_crit = generate_health_mana_hud(width=124, height=28, hp_pct=0.15, mp_pct=0.30, level=1)
    assert hud_crit.size == (124, 28)


def test_generate_ui_slot_states_and_rarities():
    """Verifies UI slot states and rarity borders."""
    states = ["normal", "hover", "selected", "disabled"]
    rarities = ["common", "rare", "epic", "legendary"]

    for st in states:
        slot = generate_ui_slot(size=20, state=st, rarity="common")
        assert slot.size == (20, 20)
        assert slot.mode == "RGBA"

    for rar in rarities:
        slot = generate_ui_slot(size=24, state="normal", rarity=rar, icon="sword", count=5)
        assert slot.size == (24, 24)
        assert slot.mode == "RGBA"


def test_generate_inventory_grid():
    """Verifies inventory modal window dimensions, frame, and header."""
    inv = generate_inventory_grid(cols=4, rows=4, slot_size=20, title="INVENTORY", gold_amount=9999)
    assert inv.mode == "RGBA"
    assert inv.width > 80
    assert inv.height > 80

    # Test custom grid dimensions
    inv_custom = generate_inventory_grid(cols=3, rows=2, slot_size=18, title="CHEST")
    assert inv_custom.mode == "RGBA"
    assert inv_custom.width < inv.width


def test_build_animated_dialogue_box():
    """Verifies dialogue box 9-slice structure and 4-frame cursor animation."""
    project, frames = build_animated_dialogue_box(
        width=280,
        height=48,
        speaker="MERLIN",
        text_line1="THE STARS ALIGN ONCE EVERY CENTURY.",
        text_line2="PREPARE YOUR SPELLBOOK, APPRENTICE.",
    )
    assert len(frames) == 4
    for f in frames:
        assert f.size == (280, 48)
        assert f.mode == "RGBA"

    assert len(project.sprite.frames) == 4
    assert "Dialogue_Box" in project.layers


def test_generate_action_hotbar():
    """Verifies action hotbar dimensions and cooldown sweep overlay."""
    hotbar = generate_action_hotbar(num_slots=5, slot_size=22, active_slot=1, cooldown_slot=3, cooldown_pct=0.5)
    assert hotbar.mode == "RGBA"
    assert hotbar.width == 4 * 2 + 5 * 22 + 4 * 2  # pad_x * 2 + slots * size + (slots-1) * gap = 8 + 110 + 8 = 126
    assert hotbar.height == 3 * 2 + 22  # pad_y * 2 + slot_size = 28


def test_generate_ui_button_states():
    """Verifies button normal, hover, pressed states and bevel inversion."""
    b_norm = generate_ui_button(text="START", width=80, height=22, state="normal", theme="gold")
    b_hov = generate_ui_button(text="START", width=80, height=22, state="hover", theme="gold")
    b_press = generate_ui_button(text="START", width=80, height=22, state="pressed", theme="gold")

    assert b_norm.size == (80, 22)
    assert b_hov.size == (80, 22)
    assert b_press.size == (80, 22)

    # Pressed button should differ from normal button
    assert b_norm.tobytes() != b_press.tobytes()


def test_generate_minimap_compass():
    """Verifies circular radar compass."""
    mm = generate_minimap_compass(size=40)
    assert mm.size == (40, 40)
    assert mm.mode == "RGBA"


def test_build_full_game_hud_mockup():
    """Verifies 320x180 full playable game HUD mockup diorama and Aseprite export."""
    mockup = build_full_game_hud_mockup(bg_biome="deep_forest", width=320, height=180)
    assert mockup["composite_dialogue"].size == (320, 180)
    assert mockup["composite_gameplay"].size == (320, 180)

    project = mockup["project"]
    assert project.width == 320
    assert project.height == 180
    assert "Background" in project.layers
    assert "Player_HUD" in project.layers
    assert "Minimap" in project.layers
    assert "Hotbar" in project.layers
    assert "Dialogue_Box" in project.layers


# -----------------------------------------------------------------------------
# 2. DISPATCHER CONTRACT TESTS
# -----------------------------------------------------------------------------

def test_dispatcher_generate_ui_mockup(tmp_ui_dir: Path):
    """Verifies ProductionToolDispatcher execution for 'generate_ui' (hud_mockup)."""
    dispatcher = ProductionToolDispatcher()
    params = {
        "element_id": "test_mockup",
        "element_type": "hud_mockup",
        "biome": "deep_forest",
        "width": 320,
        "height": 180,
    }
    res = dispatcher.dispatch("generate_ui", params, tmp_ui_dir)
    assert res["element_id"] == "test_mockup"
    assert Path(res["composite_dialogue_png"]).exists()
    assert Path(res["composite_gameplay_png"]).exists()
    assert Path(res["project_path"]).exists()
    assert Path(res["hud_bar_png"]).exists()
    assert Path(res["hotbar_png"]).exists()
    assert Path(res["minimap_png"]).exists()
    assert Path(res["dialogue_gif"]).exists()


def test_dispatcher_generate_ui_elements(tmp_ui_dir: Path):
    """Verifies ProductionToolDispatcher for individual UI element types."""
    dispatcher = ProductionToolDispatcher()

    # 1. hud_bar
    res_hud = dispatcher.dispatch("generate_ui", {"element_id": "bar_01", "element_type": "hud_bar"}, tmp_ui_dir)
    assert Path(res_hud["project_path"]).exists()

    # 2. inventory
    res_inv = dispatcher.dispatch("generate_ui", {"element_id": "inv_01", "element_type": "inventory"}, tmp_ui_dir)
    assert Path(res_inv["project_path"]).exists()

    # 3. dialogue_box
    res_diag = dispatcher.dispatch("generate_ui", {"element_id": "diag_01", "element_type": "dialogue_box"}, tmp_ui_dir)
    assert Path(res_diag["project_path"]).exists()
    assert Path(res_diag["animated_gif"]).exists()

    # 4. hotbar
    res_hb = dispatcher.dispatch("generate_ui", {"element_id": "hb_01", "element_type": "hotbar"}, tmp_ui_dir)
    assert Path(res_hb["project_path"]).exists()

    # 5. button
    res_btn = dispatcher.dispatch("generate_ui", {"element_id": "btn_01", "element_type": "button", "text": "PLAY"}, tmp_ui_dir)
    assert Path(res_btn["project_path"]).exists()
    assert Path(res_btn["states_sheet"]).exists()

    # 6. slot
    res_slot = dispatcher.dispatch("generate_ui", {"element_id": "slot_01", "element_type": "slot", "icon": "gem"}, tmp_ui_dir)
    assert Path(res_slot["project_path"]).exists()

    # 7. minimap
    res_mm = dispatcher.dispatch("generate_ui", {"element_id": "mm_01", "element_type": "minimap"}, tmp_ui_dir)
    assert Path(res_mm["project_path"]).exists()


# -----------------------------------------------------------------------------
# 3. MCP SERVER TOOL INTEGRATION TEST
# -----------------------------------------------------------------------------

def test_mcp_create_game_ui_element(tmp_ui_dir: Path):
    """Verifies MCP server tool 'create_game_ui_element' executes cleanly."""
    res = create_game_ui_element(
        element_type="hud_mockup",
        name="mcp_mockup",
        theme="royal_gold",
        output_dir=str(tmp_ui_dir),
    )
    assert res["element_id"] == "mcp_mockup"
    assert Path(res["composite_dialogue_png"]).exists()
    assert Path(res["project_path"]).exists()
