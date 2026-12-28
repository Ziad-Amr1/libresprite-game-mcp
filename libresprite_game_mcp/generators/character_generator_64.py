"""
Native 64x64 procedural pixel art character generator and animation engine.
Produces high-fidelity, archetype-differentiated pixel art with multi-layer anatomy,
articulated base armature projection, secondary aerodynamic wave physics,
and mechanic-driven shadow dynamics.
100% compliant with clean 4-tier layer structure (Shadow, Body, Clothes, Gear).
"""

from __future__ import annotations

import math
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any
from PIL import Image

from libresprite_game_mcp.core.palettes import GamePalette, RGBA, hex_to_rgba
from libresprite_game_mcp.core.pixel_art_ops import PixelCanvas
from libresprite_game_mcp.core.aseprite_file import AsepriteProject
from libresprite_game_mcp.models.schemas import CharacterBlueprint, CharacterAnimationSpec, ArtProfile
from libresprite_game_mcp.generators.fragments_character_generator_64 import (
    render_mira_64_layers,
    render_warden_64_layers,
    render_sella_64_layers,
    render_keeper_64_layers,
    render_hollow_citizen_64_layers,
)


# =============================================================================
# ARCHETYPE RESOLUTION & DISPATCH (64x64)
# =============================================================================

ARCHETYPE_HEROINE_ALIASES = (
    "heroine", "mira", "adventurer", "rogue_female", "rogue", "goblin", "hero", "female_adventurer", "assassin"
)
ARCHETYPE_KNIGHT_ALIASES = (
    "knight", "warden", "lamp_warden", "paladin", "soldier", "guard", "enforcer", "warrior"
)
ARCHETYPE_MAGE_ALIASES = (
    "mage", "sella", "scholar", "elder", "wizard", "witch", "sorcerer"
)
ARCHETYPE_CLERIC_ALIASES = (
    "cleric", "radiant", "keeper_of_light", "keeper", "ruler", "priest", "sun_priest"
)
ARCHETYPE_BRUTE_ALIASES = (
    "brute", "heavy_brute", "citizen", "hollow_citizen", "worker", "golem", "giant", "dwarf", "heavy"
)


def resolve_archetype_64(raw_archetype: Optional[str]) -> str:
    """Normalizes an archetype name into one of the 5 canonical 64x64 classes."""
    if not raw_archetype:
        return "heroine"
    target = raw_archetype.lower().strip().replace("-", "_")

    if any(k in target for k in ARCHETYPE_KNIGHT_ALIASES):
        return "knight"
    if any(k in target for k in ARCHETYPE_MAGE_ALIASES):
        return "mage"
    if any(k in target for k in ARCHETYPE_CLERIC_ALIASES):
        return "cleric"
    if any(k in target for k in ARCHETYPE_BRUTE_ALIASES):
        return "brute"
    if any(k in target for k in ARCHETYPE_HEROINE_ALIASES):
        return "heroine"
    return "heroine"


def generate_character_frame_64(
    width: int = 64,
    height: int = 64,
    action: str = "idle",
    frame_step: int = 0,
    direction: str = "down",
    archetype: str = "heroine",
    palette_name: Optional[str] = None,
    colors: Optional[Dict[str, str]] = None,
    guidance: Optional[Dict[str, Any]] = None,
) -> Dict[str, Image.Image]:
    """
    Renders 64x64 native layered frame images across archetypes.
    Returns: {"Shadow": img, "Body": img, "Clothes": img, "Gear": img}
    """
    canonical_arch = resolve_archetype_64(archetype)

    if canonical_arch == "knight":
        layers = render_warden_64_layers(action=action, step=frame_step)
    elif canonical_arch == "mage":
        layers = render_sella_64_layers(action=action, step=frame_step)
    elif canonical_arch == "cleric":
        layers = render_keeper_64_layers(action=action, step=frame_step)
    elif canonical_arch == "brute":
        layers = render_hollow_citizen_64_layers(action=action, step=frame_step)
    else:  # heroine / default
        layers = render_mira_64_layers(action=action, step=frame_step)

    # Optional palette snapping (e.g. DB16 or custom retro palette)
    if palette_name and palette_name.lower() not in ("native", "native_64", "none"):
        try:
            pal = GamePalette.from_name(palette_name)
            for k, img in layers.items():
                canvas = PixelCanvas.from_image(img)
                canvas.quantize_to_palette(pal)
                layers[k] = canvas.image
        except Exception:
            pass

    return layers


def build_animated_character_project_64(
    blueprint: CharacterBlueprint,
    profile: Optional[ArtProfile] = None,
    palette_name: Optional[str] = None,
    guidance: Optional[Dict[str, Any]] = None,
) -> AsepriteProject:
    """
    Builds a native 64x64 Aseprite project containing distinct multi-state animations.
    Incorporates typed Learning Layer guidance for base armature projection,
    secondary wave physics, mechanic-driven shadows, and palette discipline.
    """
    width, height = blueprint.size
    effective_palette = palette_name or (profile.palette_name if profile else None)
    if not effective_palette and guidance and guidance.get("palette_constraints"):
        effective_palette = guidance["palette_constraints"][0]

    raw_arch = getattr(blueprint, "archetype", None)
    if not raw_arch and guidance and guidance.get("character_archetype"):
        raw_arch = guidance["character_archetype"]
    canonical_arch = resolve_archetype_64(raw_arch)

    # Archetype-specific default animation specifications
    if blueprint.animations and ("idle" in blueprint.animations or "move" in blueprint.animations):
        anim_specs = dict(blueprint.animations)
    else:
        if canonical_arch == "heroine":
            anim_specs = {
                "idle": CharacterAnimationSpec(frames=8, duration_ms=125, loop=True),
                "move": CharacterAnimationSpec(frames=8, duration_ms=100, loop=True),
                "jump": CharacterAnimationSpec(frames=8, duration_ms=120, loop=True),
                "shadow_step": CharacterAnimationSpec(frames=8, duration_ms=80, loop=True),
            }
        elif canonical_arch == "knight":
            anim_specs = {
                "idle": CharacterAnimationSpec(frames=6, duration_ms=150, loop=True),
                "move": CharacterAnimationSpec(frames=8, duration_ms=120, loop=True),
            }
        elif canonical_arch == "mage":
            anim_specs = {
                "idle": CharacterAnimationSpec(frames=6, duration_ms=180, loop=True),
                "move": CharacterAnimationSpec(frames=6, duration_ms=140, loop=True),
            }
        elif canonical_arch == "cleric":
            anim_specs = {
                "idle": CharacterAnimationSpec(frames=6, duration_ms=160, loop=True),
                "move": CharacterAnimationSpec(frames=6, duration_ms=130, loop=True),
            }
        else:  # brute
            anim_specs = {
                "idle": CharacterAnimationSpec(frames=6, duration_ms=200, loop=True),
                "move": CharacterAnimationSpec(frames=6, duration_ms=150, loop=True),
            }

    # Guidance overrides (e.g. min_frames)
    if guidance and "animation_requirements" in guidance:
        anim_req = guidance["animation_requirements"]
        min_f = anim_req.get("min_frames", 6)
        if "move" in anim_specs and anim_specs["move"].frames < min_f:
            anim_specs["move"] = CharacterAnimationSpec(
                frames=min_f,
                duration_ms=anim_specs["move"].duration_ms,
                loop=anim_specs["move"].loop,
            )

    project = AsepriteProject(width, height)
    if hasattr(project, "metadata"):
        project.metadata["guidance_applied"] = guidance.get("applicable_rules", []) if guidance else []
    project.set_layer_name(project.sprite.layers[0].name, "Shadow")
    project.add_layer("Body")
    project.add_layer("Clothes")
    project.add_layer("Gear")

    frame_cursor = 0

    for anim_name, anim_spec in anim_specs.items():
        anim_start = frame_cursor
        duration = anim_spec.duration_ms
        frame_count = max(1, anim_spec.frames)

        for f in range(frame_count):
            layers = generate_character_frame_64(
                width=width,
                height=height,
                action=anim_name,
                frame_step=f,
                direction="down",
                archetype=canonical_arch,
                palette_name=effective_palette,
                colors=blueprint.colors,
                guidance=guidance,
            )
            project.add_animation_frame(duration_ms=duration, layer_images=layers)
            frame_cursor += 1

        project.add_tag(anim_name, anim_start, frame_cursor - 1)

    if guidance:
        from libresprite_game_mcp.generators.character_generator import apply_character_guidance
        user_outline = getattr(blueprint, "outline_mode", None) if blueprint else None
        if user_outline is None and profile and profile.outlines:
            user_outline = profile.outlines.mode
        user_params = {"outline_mode": user_outline}
        apply_character_guidance(
            project=project,
            guidance=guidance,
            resolution=(width, height),
            effective_palette=effective_palette or "native_64",
            user_parameters=user_params,
        )
    else:
        project.metadata["guidance_applied"] = []
        project.metadata["guidance_rules_consumed"] = []
        project.metadata["guidance_rules_ignored"] = []
        project.metadata["guidance_telemetry"] = {
            "rules_retrieved": [],
            "rules_applied": [],
            "rules_skipped": [],
            "rules_unsupported": [],
        }

    return project
