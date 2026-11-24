"""
Integration tests for native 64x64 character generator, dispatch routing,
and Learning Layer empirical guidance telemetry.
"""

import tempfile
from pathlib import Path
from PIL import Image
import pytest

from libresprite_game_mcp.models.schemas import (
    ArtProfile,
    CharacterBlueprint,
    CharacterAnimationSpec,
)
from libresprite_game_mcp.generators.character_generator import (
    generate_character_frame,
    build_animated_character_project,
    apply_character_guidance,
)
from libresprite_game_mcp.generators.character_generator_64 import (
    generate_character_frame_64,
    build_animated_character_project_64,
    resolve_archetype_64,
)
from libresprite_game_mcp.server import create_character_from_blueprint
from libresprite_game_mcp.core.aseprite_file import AsepriteProject


def test_resolve_archetype_64_normalization():
    """Verifies that archetype aliases map cleanly to canonical 64x64 classes."""
    assert resolve_archetype_64("mira") == "heroine"
    assert resolve_archetype_64("adventurer") == "heroine"
    assert resolve_archetype_64("goblin_rogue") == "heroine"
    assert resolve_archetype_64("lamp_warden") == "knight"
    assert resolve_archetype_64("paladin") == "knight"
    assert resolve_archetype_64("sella") == "mage"
    assert resolve_archetype_64("wizard") == "mage"
    assert resolve_archetype_64("keeper_of_light") == "cleric"
    assert resolve_archetype_64("sun_priest") == "cleric"
    assert resolve_archetype_64("hollow_citizen") == "brute"
    assert resolve_archetype_64("heavy_brute") == "brute"


def test_generate_character_frame_64_dimensions_and_layers():
    """Verifies that native 64x64 generation produces exact 64x64 images across all 4 layers."""
    archetypes = ["heroine", "knight", "mage", "cleric", "brute"]
    for arch in archetypes:
        layers = generate_character_frame_64(
            width=64,
            height=64,
            action="idle",
            frame_step=0,
            direction="down",
            archetype=arch,
        )
        assert set(layers.keys()) == {"Shadow", "Body", "Clothes", "Gear"}
        for lname, img in layers.items():
            assert img.size == (64, 64), f"Layer {lname} for {arch} has incorrect size {img.size}"
            assert img.mode == "RGBA"


def test_character_generator_dispatch_to_64():
    """Verifies that generate_character_frame dispatches width>=64 or height>=64 to 64x64 generator."""
    layers = generate_character_frame(
        width=64,
        height=64,
        action="idle",
        frame_step=0,
        archetype="heroine",
    )
    assert set(layers.keys()) == {"Shadow", "Body", "Clothes", "Gear"}
    for lname, img in layers.items():
        assert img.size == (64, 64)


def test_build_animated_character_project_64_structure():
    """Verifies that build_animated_character_project_64 creates full Aseprite project with layers and tags."""
    bp = CharacterBlueprint(
        character_id="mira_test_64",
        name="Mira Test",
        size=(64, 64),
        archetype="heroine",
        animations={
            "idle": CharacterAnimationSpec(frames=4, duration_ms=125, loop=True),
            "move": CharacterAnimationSpec(frames=4, duration_ms=100, loop=True),
        },
    )

    project = build_animated_character_project_64(blueprint=bp)
    assert project.width == 64
    assert project.height == 64
    assert len(project.sprite.frames) == 8
    assert "idle" in project.tags
    assert "move" in project.tags
    assert project.tags["idle"] == (0, 3)
    assert project.tags["move"] == (4, 7)

    layer_names = [l.name for l in project.sprite.layers]
    assert layer_names == ["Shadow", "Body", "Clothes", "Gear"]


def test_build_animated_character_project_dispatches_64():
    """Verifies that calling build_animated_character_project with size=(64, 64) dispatches to 64x64 engine."""
    bp = CharacterBlueprint(
        character_id="warden_test_64",
        name="Lamp Warden",
        size=(64, 64),
        archetype="lamp_warden",
        animations={
            "idle": CharacterAnimationSpec(frames=2, duration_ms=150, loop=True),
        },
    )

    project = build_animated_character_project(blueprint=bp)
    assert project.width == 64
    assert project.height == 64
    assert len(project.sprite.frames) == 2


def test_guidance_telemetry_consumes_empirical_rules():
    """Verifies that apply_character_guidance consumes the 5 empirical rules and registers proper telemetry."""
    bp = CharacterBlueprint(
        character_id="empirical_test_64",
        name="Empirical Test Character",
        size=(64, 64),
        archetype="heroine",
        animations={
            "idle": CharacterAnimationSpec(frames=2, duration_ms=125, loop=True),
            "move": CharacterAnimationSpec(frames=2, duration_ms=100, loop=True),
        },
    )

    guidance = {
        "applicable_rules": [
            "Anatomical Base Armature Projection vs Primitive Rect Stacking",
            "Aerodynamic Secondary Wave Physics for Flexible Gear",
            "Mechanic-Driven Shadow Dynamics",
            "Volumetric Directional Light Cones & Floor Splashes",
            "Five-Tone Material Ramps & Anti-Pillow Shading",
        ],
        "character_archetype": "heroine",
        "palette_constraints": ["native_64"],
    }

    project = build_animated_character_project_64(blueprint=bp, guidance=guidance)

    assert "guidance_telemetry" in project.metadata
    telemetry = project.metadata["guidance_telemetry"]
    applied_handlers = [r["handler"] for r in telemetry["rules_applied"]]

    assert "handler_base_armature_projection" in applied_handlers
    assert "handler_secondary_wave_physics" in applied_handlers
    assert "handler_mechanic_driven_shadows" in applied_handlers
    assert "handler_volumetric_directional_lighting" in applied_handlers
    assert "handler_five_tone_material_ramps" in applied_handlers

    assert len(project.metadata["guidance_rules_consumed"]) == 5
    assert len(project.metadata["guidance_rules_ignored"]) == 0


def test_server_create_character_from_blueprint_64_e2e():
    """End-to-end MCP tool test: create_character_from_blueprint with 64x64 blueprint."""
    test_dir = Path("test_output_64")
    test_dir.mkdir(parents=True, exist_ok=True)
    try:
        bp_dict = {
            "character_id": "mira_mcp_test",
            "name": "Mira",
            "size": [64, 64],
            "archetype": "heroine",
            "animations": {
                "idle": {"frames": 2, "duration_ms": 125, "loop": True},
                "move": {"frames": 2, "duration_ms": 100, "loop": True},
            },
        }

        profile_dict = {
            "project_name": "fragments",
            "palette_name": "native_64",
        }

        res = create_character_from_blueprint(
            blueprint=bp_dict,
            profile=profile_dict,
            export_sheet=True,
            export_gif=True,
            output_dir=str(test_dir),
        )

        assert res["character_id"] == "mira_mcp_test"
        assert res["size"] == "64x64"
        assert Path(res["aseprite_project"]).exists()
        assert Path(res["sheet_png"]).exists()
        assert Path(res["preview_gif"]).exists()

        with Image.open(res["sheet_png"]) as sheet_img:
            assert sheet_img.height == 66  # 64px + 2px padding
            assert sheet_img.width >= 64 * 4  # At least 4 frames (expanded by guidance locomotion rules)
    finally:
        import shutil
        if test_dir.exists():
            shutil.rmtree(test_dir, ignore_errors=True)
