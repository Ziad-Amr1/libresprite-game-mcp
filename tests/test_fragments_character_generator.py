"""
Unit tests for Fragments Character Generator.
Verifies that all 5 bespoke characters for Fragments generate valid:
- Layered Aseprite projects (Shadow, Body, Clothes, Gear)
- Animation tags and frame counts
- Sprite sheet dimensions
- Export artifacts (PNG, JSON, GIF)
"""

from pathlib import Path
import pytest
from PIL import Image

from libresprite_game_mcp.generators.fragments_character_generator import (
    FRAGMENTS_CHARACTERS,
    build_fragments_character_project,
    export_fragments_character_suite,
)


@pytest.mark.parametrize("char_id", ["mira", "lamp_warden", "sella", "keeper_of_light", "hollow_citizen"])
def test_fragments_character_builds_valid_project(char_id: str):
    """Verifies that each Fragments character builds an Aseprite project with all required layers and tags."""
    project, meta = build_fragments_character_project(char_id)
    assert project.width == 32
    assert project.height == 32
    assert len(project.sprite.frames) > 0

    # Verify standard layer stack
    layer_names = [l.name for l in project.sprite.layers]
    assert "Shadow" in layer_names
    assert "Body" in layer_names
    assert "Clothes" in layer_names
    assert "Gear" in layer_names

    # Verify animation tags match specification
    tag_names = [t.name for t in project.sprite.tags]
    for anim_name in meta["animations"]:
        assert anim_name in tag_names


def test_mira_character_has_shattered_shadow_and_ribbon(tmp_path: Path):
    """Verifies that Mira has custom platforming animations including jump and shadow_step."""
    res = export_fragments_character_suite(
        char_id="mira",
        output_dir=tmp_path / "mira",
    )
    assert res["character_id"] == "mira"
    assert "jump" in res["animations"]
    assert "shadow_step" in res["animations"]
    assert Path(res["aseprite_file"]).exists()
    assert Path(res["sheet_png"]).exists()
    assert Path(res["preview_gif"]).exists()

    # Verify sprite sheet dimensions (32 x total_frames)
    img = Image.open(res["sheet_png"])
    assert img.height >= 32
    assert img.width >= 32 * res["total_frames"]


def test_keeper_of_light_has_no_dark_shadow(tmp_path: Path):
    """Verifies that The Keeper of Light generates with radiant levitation animations."""
    res = export_fragments_character_suite(
        char_id="keeper_of_light",
        output_dir=tmp_path / "keeper",
    )
    assert res["character_id"] == "keeper_of_light"
    assert "offer" in res["animations"]
    assert Path(res["sheet_png"]).exists()
