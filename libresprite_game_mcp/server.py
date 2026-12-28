"""
LibreSprite Game Asset MCP Server.

Provides procedural 2D game-art generation, export and a safe localhost GUI bridge.
"""
from __future__ import annotations

import base64
import logging
import re
import os
import tempfile
from pathlib import Path
from typing import Any, Dict, List, Optional

from PIL import Image
from mcp.server.fastmcp import FastMCP
from mcp.server.fastmcp.utilities.types import Image as MCPImage

from libresprite_game_mcp.config import (
    get_libresprite_scripts_dir,
    get_default_assets_dir,
    get_relay_token,
)
from libresprite_game_mcp.core.palettes import GamePalette, list_builtin_palettes
from libresprite_game_mcp.core.aseprite_file import AsepriteProject
from libresprite_game_mcp.core.cli_runner import LibreSpriteCLI
from libresprite_game_mcp.core.security import workspace_policy
from libresprite_game_mcp.generators.character_generator import (
    CharacterStyle,
    build_animated_character_project,
    legacy_args_to_blueprint,
)
from libresprite_game_mcp.generators.tileset_generator import (
    build_autotile_4x3_sheet,
    build_autotile_3x3_sheet,
    build_blob47_sheet,
    build_wang16_sheet,
    generate_tileset_suite,
)
from libresprite_game_mcp.generators.title_generator import (
    generate_title_assets,
    build_game_title_logo,
)
from libresprite_game_mcp.generators.item_generator import (
    generate_sword_icon,
    generate_weapon_icon,
    generate_armor_icon,
    generate_potion_icon,
    generate_consumable_icon,
    build_animated_torch_project,
    build_animated_coin_project,
    build_animated_radiant_lantern,
    build_animated_shadow_orb,
    build_animated_crystal_shard,
    build_animated_heart_pickup,
    build_animated_key_pickup,
    build_animated_gem_drop,
    build_animated_chest_project,
    build_animated_pot_break_project,
)
from libresprite_game_mcp.generators.vfx_generator import (
    build_animated_projectile,
    build_animated_impact,
    build_animated_aoe_rune,
    build_animated_shield_aura,
)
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
from libresprite_game_mcp.generators.ui_generator import (
    generate_health_mana_hud,
    generate_ui_slot,
    generate_inventory_grid,
    build_animated_dialogue_box,
    generate_action_hotbar,
    generate_ui_button,
    generate_minimap_compass,
    build_full_game_hud_mockup,
)
from libresprite_game_mcp.exporters.game_export import (
    export_sprite_sheet_native,
    export_godot_spriteframes,
    export_godot_tileset,
    export_animated_gif,
    export_tag_gifs,
    export_pixilart_project,
)
from libresprite_game_mcp.bridge.http_relay import state, ensure_relay_running
from libresprite_game_mcp.models.schemas import (
    ArtProfile,
    CharacterBlueprint,
)
from libresprite_game_mcp.qa.validator import AssetValidator
from libresprite_game_mcp.core.orchestrator import ProductionOrchestrator

logger = logging.getLogger(__name__)

mcp = FastMCP(
    "LibreSprite-Game-MCP",
    dependencies=["pillow", "aseprite", "mcp", "pydantic"],
)


def _validate_asset_name(name: str) -> str:
    """Prevent path traversal and accidental nested output paths."""
    if not isinstance(name, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,63}", name):
        raise ValueError("name must be 1-64 characters: letters, numbers, '_' or '-'.")
    return name


def _validate_int(value: int, label: str, minimum: int, maximum: int) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or not minimum <= value <= maximum:
        raise ValueError(f"{label} must be an integer between {minimum} and {maximum}.")
    return value


def _output_dir(output_dir: Optional[str]) -> Path:
    directory = Path(output_dir).expanduser().resolve() if output_dir else get_default_assets_dir()
    directory.mkdir(parents=True, exist_ok=True)
    return directory

orchestrator = ProductionOrchestrator()


def safe_resolve_output_dir(output_dir: Optional[str] = None) -> Path:
    """Safely resolves destination directory and strictly enforces workspace boundaries."""
    target = output_dir if output_dir else get_default_assets_dir()
    return workspace_policy.safe_resolve(target, allow_create_dir=True)


@mcp.tool()
def get_libresprite_status() -> Dict:
    """Check LibreSprite CLI installation and the Live GUI bridge state."""
    relay_error = None
    try:
        ensure_relay_running()
    except (RuntimeError, OSError) as exc:
        relay_error = str(exc)
        logger.exception("Could not start the LibreSprite HTTP relay")

    cli = LibreSpriteCLI()
    exe_found = cli.is_available()
    version = "Not detected"
    version_error = None
    if exe_found:
        try:
            version = cli.get_version()
        except Exception as exc:
            version_error = str(exc)
            version = "Detected, but version check failed"

    scripts_dir = get_libresprite_scripts_dir()
    return {
        "executable_path": cli.exe_path,
        "is_installed": exe_found,
        "version": version,
        "version_error": version_error,
        "scripts_directory": str(scripts_dir),
        "bridge_script_installed": (scripts_dir / "libresprite_mcp_bridge.js").exists(),
        "live_gui_connected": state.is_alive() if relay_error is None else False,
        "relay_error": relay_error,
        "client_info": state.snapshot()["client_info"],
    }


@mcp.tool()
def install_bridge_script() -> str:
    """Install or update the safe LibreSprite GUI bridge script."""
    ensure_relay_running()
    scripts_dir = get_libresprite_scripts_dir()
    source = Path(__file__).parent / "bridge" / "libresprite_mcp_bridge.js"
    destination = scripts_dir / "libresprite_mcp_bridge.js"
    if not source.is_file():
        raise FileNotFoundError(f"Bridge script not found: {source}")
    bridge_source = source.read_text(encoding="utf-8")
    token = get_relay_token()
    if not token:
        raise RuntimeError("Relay token is unavailable; the local relay did not initialize.")
    bridge_source = bridge_source.replace("__MCP_RELAY_TOKEN__", token)
    descriptor, temporary_name = tempfile.mkstemp(prefix=".libresprite-mcp-bridge-", suffix=".tmp", dir=str(scripts_dir))
    temporary_path = Path(temporary_name)
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8") as stream:
            stream.write(bridge_source)
        os.replace(temporary_path, destination)
        try:
            destination.chmod(0o600)
        except OSError:
            # Windows user-profile ACLs govern access when POSIX mode bits are unavailable.
            pass
    finally:
        temporary_path.unlink(missing_ok=True)
    return (
        f"Authenticated bridge installed at {destination}. Restart the bridge script in LibreSprite "
        "using File > Scripts > libresprite_mcp_bridge.js."
    )


@mcp.tool()
def list_game_palettes() -> Dict:
    """List built-in pixel-art palettes and their color counts."""
    return {
        "available_palettes": list_builtin_palettes(),
        "description": "The selected palette is applied to generated character pixels.",
    }


@mcp.tool()
def create_character_from_blueprint(
    blueprint: Dict[str, Any],
    profile: Optional[Dict[str, Any]] = None,
    export_sheet: bool = True,
    export_gif: bool = True,
    export_godot: bool = False,
    output_dir: Optional[str] = None,
) -> Dict:
    """
    Creates an animated pixel art character driven by a structured CharacterBlueprint and ArtProfile.
    Validates blueprint schema, renders custom animations/durations, and exports engine-ready assets.
    """
    # 1. Validate Blueprint with Pydantic
    import time
    start_time = time.perf_counter()

    bp_model = CharacterBlueprint.model_validate(blueprint)
    profile_model = ArtProfile.model_validate(profile) if profile else None

    out_dir = safe_resolve_output_dir(output_dir)
    palette_name = profile_model.palette_name if profile_model else "db16"
    width, height = bp_model.size

    # 2. Retrieve Learning Layer Guidance from ProductionOrchestrator
    project_id = profile_model.project_name if profile_model else "default"
    guidance = orchestrator.build_character_guidance(
        resolution=(width, height),
        art_profile_name=profile_model.project_name if profile_model else "DefaultGame",
        archetype=bp_model.archetype,
        palette_name=palette_name,
        project_id=project_id,
    )

    # 3. Build Aseprite Project with Learning Layer guidance
    project = build_animated_character_project(
        blueprint=bp_model,
        profile=profile_model,
        palette_name=palette_name,
        guidance=guidance.model_dump(),
    )
    ase_file = out_dir / f"{bp_model.character_id}.aseprite"
    project.save(ase_file)
    duration_ms = (time.perf_counter() - start_time) * 1000.0

    width, height = bp_model.size
    result = {
        "name": bp_model.name,
        "character_id": bp_model.character_id,
        "aseprite_project": str(ase_file),
        "size": f"{width}x{height}",
        "tags": [t.name for t in project.sprite.tags],
        "layers": [l.name for l in project.sprite.layers],
        "pivot": list(bp_model.pivot),
    }

    frame_rects = None
    sheet_png = out_dir / f"{bp_model.character_id}_sheet.png"
    sheet_json = out_dir / f"{bp_model.character_id}_sheet.json"

    # Export Sprite Sheet (PNG + JSON)
    if export_sheet:
        meta = export_sprite_sheet_native(project, sheet_png, sheet_json, padding=1)
        result["sheet_png"] = meta["sheet_path"]
        result["sheet_json"] = meta["json_path"]
        frame_rects = meta.get("frame_rects")

    # Export Animated GIF preview
    if export_gif:
        gif_path = out_dir / f"{bp_model.character_id}_preview.gif"
        export_animated_gif(project, gif_path, scale=4)
        result["preview_gif"] = str(gif_path)
        tag_gifs = export_tag_gifs(project, out_dir, bp_model.character_id, scale=4)
        if tag_gifs:
            result["tag_gifs"] = tag_gifs

    # Export Godot 4.x SpriteFrames with accurate AtlasTexture SubResources & frame duration factors
    if export_godot:
        godot_tres = out_dir / f"{bp_model.character_id}_spriteframes.tres"
        res_tex_path = f"res://{sheet_png.name}" if "sheet_png" in result else "res://sheet.png"
        export_godot_spriteframes(
            project,
            res_tex_path,
            godot_tres,
            frame_rects=frame_rects,
            fps=profile_model.animation.default_fps if profile_model else 10.0,
            sheet_size=meta["sheet_size"] if export_sheet else None,
        )
        result["godot_spriteframes"] = str(godot_tres)

    # 4. Record experience in Learning Layer
    exp = orchestrator.experience_collector.record_task_run(
        task_id=f"mcp_blueprint_{bp_model.character_id}_{int(time.time() * 1000)}",
        task_category="character",
        asset_category="sprite",
        resolution=(width, height),
        input_context={
            "blueprint": bp_model.model_dump(),
            "profile": profile_model.model_dump() if profile_model else None,
        },
        output_summary=result,
        tools_used=["create_character_from_blueprint"],
        execution_time_ms=duration_ms,
        execution_outcome="SUCCESS",
        art_profile={"name": profile_model.project_name if profile_model else "DefaultGame", "palette": palette_name},
        project_id=project_id,
    )
    result["experience_id"] = exp.id
    result["guidance_applied"] = guidance.applicable_rules
    result["guidance_rules_consumed"] = getattr(project, "metadata", {}).get("guidance_rules_consumed", [])
    result["guidance_rules_ignored"] = getattr(project, "metadata", {}).get("guidance_rules_ignored", [])
    result["guidance_telemetry"] = getattr(project, "metadata", {}).get("guidance_telemetry", {})

    return result


@mcp.tool()
def create_character_sprite(
    name: str = "hero",
    width: int = 16,
    height: int = 16,
    palette_name: Optional[str] = "db16",
    shirt_color: str = "#597dce",
    pants_color: str = "#4e4a4e",
    hair_color: str = "#442434",
    skin_color: str = "#d2aa99",
    export_sheet: bool = True,
    export_gif: bool = True,
    export_godot: bool = False,
    output_dir: Optional[str] = None,
    direction: str = "down",
) -> Dict:
    """Generate a layered character project and optional game-ready exports."""
    name = _validate_asset_name(name)
    _validate_int(width, "width", 16, 256)
    _validate_int(height, "height", 16, 256)
    if direction not in {"down", "up", "left", "right"}:
        raise ValueError("direction must be down, up, left or right.")
    if width % 16 or height % 16:
        raise ValueError("width and height must be multiples of 16.")
    for label, color in (
        ("shirt_color", shirt_color), ("pants_color", pants_color),
        ("hair_color", hair_color), ("skin_color", skin_color),
    ):
        if not isinstance(color, str) or not re.fullmatch(r"#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{6})", color):
            raise ValueError(f"{label} must be a #RGB or #RRGGBB hex color.")

    out_dir = _output_dir(output_dir)
    style = CharacterStyle(
        skin=skin_color,
        hair=hair_color,
        shirt=shirt_color,
        pants=pants_color,
    )
    project = build_animated_character_project(width, height, style, palette_name, direction=direction)
    ase_file = out_dir / f"{name}.aseprite"
    project.save(ase_file)

    result = {
        "name": name,
        "aseprite_project": str(ase_file),
        "size": f"{width}x{height}",
        "tags": ["idle", "walk", "attack", "hurt"],
        "layers": [layer.name for layer in project.sprite.layers],
        "palette": palette_name,
        "direction": direction,
    }

    # Godot needs known atlas coordinates. Generate the deterministic native
    # horizontal layout whenever a SpriteFrames resource is requested.
    if export_godot:
        sheet_png = out_dir / f"{name}_sheet.png"
        sheet_json = out_dir / f"{name}_sheet.json"
        meta = export_sprite_sheet_native(project, sheet_png, sheet_json, padding=1)
        result["sheet_png"] = meta["sheet_path"]
        result["sheet_json"] = meta["json_path"]
        godot_path = out_dir / f"{name}_spriteframes.tres"
        export_godot_spriteframes(
            project, f"res://{sheet_png.name}", godot_path, fps=10.0, padding=1
        )
        result["godot_spriteframes"] = str(godot_path)
    elif export_sheet:
        sheet_png = out_dir / f"{name}_sheet.png"
        sheet_json = out_dir / f"{name}_sheet.json"
        cli = LibreSpriteCLI()
        if cli.is_available():
            try:
                cli_result = cli.export_sprite_sheet(
                    input_file=ase_file,
                    sheet_png=sheet_png,
                    data_json=sheet_json,
                    sheet_type="horizontal",
                    border_padding=1,
                    shape_padding=1,
                )
                result["sheet_png"] = cli_result["sheet_path"]
                result["sheet_json"] = cli_result["data_path"]
            except (RuntimeError, TimeoutError, OSError) as exc:
                logger.warning("LibreSprite CLI export failed; using Python exporter: %s", exc)
                meta = export_sprite_sheet_native(project, sheet_png, sheet_json, padding=1)
                result["sheet_png"] = meta["sheet_path"]
                result["sheet_json"] = meta["json_path"]
                result["export_mode"] = "python_native_fallback"
                result["export_warning"] = str(exc)
            else:
                result["export_mode"] = "libresprite_cli"
        else:
            meta = export_sprite_sheet_native(project, sheet_png, sheet_json, padding=1)
            result["sheet_png"] = meta["sheet_path"]
            result["sheet_json"] = meta["json_path"]
            result["export_mode"] = "python_native_fallback"

    if export_gif:
        gif_path = out_dir / f"{name}_preview.gif"
        export_animated_gif(project, gif_path, scale=4)
        result["preview_gif"] = str(gif_path)

    return result


@mcp.tool()
def create_autotile_tileset(
    name: str = "world_tiles",
    tile_size: int = 16,
    theme: str = "grass_dirt",
    seed: int = 0,
    system: str = "autotile_4x3",
    export_godot: bool = False,
    output_dir: Optional[str] = None,
) -> Dict:
    """
    Generate a deterministic autotile sheet (4x3, 47-blob, or 16-wang) and coordinate metadata.
    Optionally exports a Godot 4.x TileSet (.tres) resource.
    """
    name = _validate_asset_name(name)
    _validate_int(tile_size, "tile_size", 8, 128)
    _validate_int(seed, "seed", 0, 2**32 - 1)
    out_dir = _output_dir(output_dir)

    if system in {"blob_47", "wang_16"}:
        sheet_image, metadata = generate_tileset_suite(
            system=system,
            tile_size=tile_size,
            theme_name=theme,
            seed=seed,
        )
    else:
        sheet_image, metadata = build_autotile_4x3_sheet(tile_size, theme, seed)
    png_path = out_dir / f"{name}.png"
    json_path = out_dir / f"{name}.json"
    sheet_image.save(png_path)
    import json
    json_path.write_text(json.dumps(metadata, indent=2), encoding="utf-8")

    result = {
        "tileset_name": name,
        "theme": theme,
        "system": system,
        "tile_size": tile_size,
        "seed": seed,
        "sheet_png": str(png_path),
        "metadata_json": str(json_path),
        "layout": metadata.get("layout", f"{metadata.get('columns', 4)}x{metadata.get('rows', 3)}"),
        "columns": metadata.get("columns", 4),
        "rows": metadata.get("rows", 3),
        "tile_count": metadata.get("tile_count", len(metadata["tiles"])),
        "total_tiles": metadata.get("total_tiles", len(metadata["tiles"])),
        "width": sheet_image.width,
        "height": sheet_image.height,
    }

    if export_godot:
        tres_path = out_dir / f"{name}.tres"
        export_godot_tileset(
            tileset_meta=metadata,
            sheet_texture_res_path=f"res://{png_path.name}",
            output_tres_path=tres_path,
            terrain_name=theme,
        )
        result["godot_tres"] = str(tres_path)

    return result


@mcp.tool()
def create_game_title_logo(
    title: str = "LIBRESPRITE",
    subtitle: Optional[str] = None,
    theme: str = "fantasy_gold",  # "fantasy_gold", "cyberpunk_neon", "eldritch_gothic", "arcade_fire", "steel_chrome"
    scale: int = 2,
    extrusion_depth: int = 4,
    name: str = "game_title",
    output_dir: Optional[str] = None,
) -> Dict:
    """
    Generates a retro pixel art game title and logo banner.
    Produces layered .aseprite project, high-res PNG, and animated twinkle GIF.
    """
    out_dir = safe_resolve_output_dir(output_dir)

    return generate_title_assets(
        title_text=title,
        subtitle=subtitle,
        theme_name=theme,
        scale=scale,
        extrusion_depth=extrusion_depth,
        output_dir=out_dir,
        file_prefix=name,
    )


@mcp.tool()
def create_game_item(
    item_type: str = "sword",
    name: str = "item",
    size: int = 16,
    variant: Optional[str] = None,
    potion_variant: str = "health",
    export_gif: bool = True,
    export_sheet: bool = True,
    export_godot: bool = False,
    output_dir: Optional[str] = None,
) -> Dict:
    """
    Generates pixel art game items, weapons, potions, animated pickups, containers, and props.
    Optionally exports Godot 4.x SpriteFrames (.tres) and animated GIFs.
    """
    name = _validate_asset_name(name)
    _validate_int(size, "size", 16, 256)
    if size % 16:
        raise ValueError("size must be a multiple of 16.")

    out_dir = _output_dir(output_dir)
    result = {"item_type": item_type, "size": f"{size}x{size}"}

    project = None
    img = None

    if item_type == "sword":
        img = generate_sword_icon(size) if variant is None else generate_weapon_icon(variant, size=size)
        if variant is not None:
            result["variant"] = variant
    elif item_type == "weapon":
        w_type = variant or "radiant_sword"
        img = generate_weapon_icon(w_type, size=size)
        result["variant"] = w_type
    elif item_type in ("shield", "armor"):
        a_type = variant or "radiant_shield"
        img = generate_armor_icon(a_type, size=size)
        result["variant"] = a_type
    elif item_type == "potion":
        if variant is None:
            if potion_variant not in {"health", "mana", "stamina", "elixir"}:
                raise ValueError("potion_variant must be health, mana, stamina or elixir.")
            path = out_dir / f"{name}_{potion_variant}.png"
            generate_potion_icon(size, potion_variant).save(path)
            result.update({"image_png": str(path), "variant": potion_variant})
            return result
        img = generate_consumable_icon(variant, size=size)
        result["variant"] = variant
    elif item_type == "consumable":
        c_type = variant or f"{potion_variant}_potion"
        img = generate_consumable_icon(c_type, size=size)
        result["variant"] = c_type
    elif item_type in ("shard", "crystal"):
        elem = variant or "radiant"
        project = build_animated_crystal_shard(size=size, element=elem)
        result["variant"] = elem
    elif item_type == "heart":
        project = build_animated_heart_pickup(size=size)
    elif item_type == "key":
        k_type = variant or "golden"
        project = build_animated_key_pickup(size=size, key_type=k_type)
        result["variant"] = k_type
    elif item_type == "gem":
        g_type = variant or "ruby"
        project = build_animated_gem_drop(size=size, gem_type=g_type)
        result["variant"] = g_type
    elif item_type == "coin":
        c_var = variant or "gold"
        project = build_animated_coin_project(size=size, variant=c_var)
        result["variant"] = c_var
    elif item_type == "chest":
        ch_type = variant or "wood_gold"
        project = build_animated_chest_project(size=size, chest_type=ch_type)
        result["variant"] = ch_type
    elif item_type == "pot":
        p_type = variant or "terracotta"
        project = build_animated_pot_break_project(size=size, pot_type=p_type)
        result["variant"] = p_type
    elif item_type == "torch":
        project = build_animated_torch_project(size=size)
    elif item_type == "lantern":
        project = build_animated_radiant_lantern(size=size)
    elif item_type == "shadow_orb":
        project = build_animated_shadow_orb(size=size)
    else:
        raise ValueError(
            f"Unknown item_type '{item_type}'. Supported: sword, weapon, shield, armor, potion, consumable, "
            f"shard, heart, key, gem, coin, chest, pot, torch, lantern, shadow_orb"
        )

    if project is not None:
        ase_path = out_dir / f"{name}.aseprite"
        project.save(ase_path)
        result["aseprite_project"] = str(ase_path)

        sheet_res = None
        if export_sheet:
            sheet_png = out_dir / f"{name}_sheet.png"
            sheet_json = out_dir / f"{name}_sheet.json"
            sheet_res = export_sprite_sheet_native(project, sheet_png, sheet_json)
            result["sheet_png"] = str(sheet_png)
            result["sheet_json"] = str(sheet_json)

        if export_gif:
            gif_path = out_dir / f"{name}.gif"
            export_animated_gif(project, gif_path, scale=4)
            result["preview_gif"] = str(gif_path)

        if export_godot:
            godot_tres = out_dir / f"{name}.tres"
            sheet_tex = f"res://{name}_sheet.png" if export_sheet else f"res://{name}.png"
            export_godot_spriteframes(
                project=project,
                sheet_texture_res_path=sheet_tex,
                output_tres_path=godot_tres,
                frame_rects=sheet_res["frame_rects"] if sheet_res else None,
                sheet_size=sheet_res["sheet_size"] if sheet_res else None,
                fps=8.0,
            )
            result["godot_tres"] = str(godot_tres)

    elif img is not None:
        png_path = out_dir / f"{name}.png"
        img.save(png_path)
        result["image_png"] = str(png_path)

    return result


@mcp.tool()
def create_spell_effect(
    spell_type: str = "radiant_sunbolt",
    name: str = "spell_fx",
    category: str = "projectile",
    size: int = 32,
    export_gif: bool = True,
    export_sheet: bool = True,
    export_godot: bool = True,
    output_dir: Optional[str] = None,
) -> Dict:
    """
    Generates procedural pixel art magic spells, projectiles, impacts, AoE runes, and auras.
    Exports .aseprite project, animated GIF, sprite sheet texture & JSON, and Godot 4 SpriteFrames (.tres).
    """
    out_dir = safe_resolve_output_dir(output_dir)

    if category == "projectile" or spell_type in ("radiant_sunbolt", "void_orb", "arcane_fireball", "frost_lance"):
        project = build_animated_projectile(spell_type=spell_type, size=size)
    elif category == "impact" or spell_type in ("radiant_burst", "void_implosion", "slash_hitspark", "fire_explosion"):
        project = build_animated_impact(impact_type=spell_type, size=size)
    elif category == "aoe_rune" or spell_type in ("sanctuary_circle", "abyssal_rift"):
        project = build_animated_aoe_rune(rune_type=spell_type, size=size)
    elif category == "shield_aura" or spell_type in ("holy_barrier", "shadow_shroud"):
        project = build_animated_shield_aura(aura_type=spell_type, size=size)
    else:
        project = build_animated_projectile(spell_type=spell_type, size=size)

    ase_path = out_dir / f"{name}.aseprite"
    project.save(ase_path)

    result = {
        "spell_type": spell_type,
        "category": category,
        "size": f"{size}x{size}",
        "aseprite_project": str(ase_path),
        "frame_count": len(project.sprite.frames),
    }

    sheet_res = None
    if export_sheet:
        sheet_png = out_dir / f"{name}_sheet.png"
        sheet_json = out_dir / f"{name}_sheet.json"
        sheet_res = export_sprite_sheet_native(project, sheet_png, sheet_json)
        result["sheet_png"] = str(sheet_png)
        result["sheet_json"] = str(sheet_json)

    if export_gif:
        gif_path = out_dir / f"{name}.gif"
        export_animated_gif(project, gif_path, scale=4)
        result["preview_gif"] = str(gif_path)

    if export_godot:
        godot_tres = out_dir / f"{name}.tres"
        sheet_tex = f"res://{name}_sheet.png" if export_sheet else f"res://{name}.png"
        export_godot_spriteframes(
            project=project,
            sheet_texture_res_path=sheet_tex,
            output_tres_path=godot_tres,
            frame_rects=sheet_res["frame_rects"] if sheet_res else None,
            sheet_size=sheet_res["sheet_size"] if sheet_res else None,
            fps=10.0,
        )
        result["godot_tres"] = str(godot_tres)

    return result


@mcp.tool()
def create_furniture_prop(
    category: str = "table",  # "table", "seating", "bed", "storage", "fireplace", "clock", "tapestry"
    name: str = "furniture_prop",
    variant: str = "wooden_tavern",
    width: Optional[int] = None,
    height: Optional[int] = None,
    export_gif: bool = True,
    export_sheet: bool = False,
    export_godot: bool = False,
    output_dir: Optional[str] = None,
) -> Dict:
    """
    Generates volumetric pixel art furniture, decor, and interior animated props.
    Supported categories & variants:
      - table: wooden_tavern, scholar_desk, stone_altar
      - seating: wooden_chair, cushioned_stool, royal_throne, crypt_throne
      - bed: rustic_wood, royal_canopy
      - storage: library_bookshelf, alchemist_cabinet
      - fireplace: stone_crackling (animated fire)
      - clock: grandfather_clock (animated swinging pendulum)
      - tapestry: royal_sun, arcane_eye (wall hanging woven banner)
    """
    out_dir = safe_resolve_output_dir(output_dir)
    w = width or (32 if category in ("table", "bed", "fireplace") else 16)
    h = height or (32 if category in ("bed", "storage", "fireplace", "clock", "tapestry") else 16)

    project = None
    img = None

    if category == "table":
        img = generate_table(table_type=variant, width=w, height=h)
    elif category in ("seating", "chair"):
        img = generate_chair(chair_type=variant, width=w, height=h)
    elif category == "bed":
        img = generate_bed(bed_type=variant, width=w, height=h)
    elif category in ("storage", "bookshelf"):
        img = generate_bookshelf(shelf_type=variant, width=w, height=h)
    elif category == "fireplace":
        project = build_animated_fireplace(width=w, height=h)
    elif category in ("clock", "grandfather_clock"):
        project = build_animated_clock(width=w, height=h)
    elif category in ("tapestry", "wall_decor"):
        img = generate_tapestry(tapestry_type=variant, width=w, height=h)
    else:
        img = generate_table(table_type=variant, width=w, height=h)

    result = {
        "category": category,
        "variant": variant,
        "dimensions": f"{w}x{h}",
    }

    if project is not None:
        ase_path = out_dir / f"{name}.aseprite"
        project.save(ase_path)
        result["aseprite_project"] = str(ase_path)
        result["animated"] = True
        result["frame_count"] = len(project.sprite.frames)

        sheet_res = None
        if export_sheet:
            sheet_png = out_dir / f"{name}_sheet.png"
            sheet_json = out_dir / f"{name}_sheet.json"
            sheet_res = export_sprite_sheet_native(project, sheet_png, sheet_json)
            result["sheet_png"] = str(sheet_png)
            result["sheet_json"] = str(sheet_json)

        if export_gif:
            gif_path = out_dir / f"{name}.gif"
            export_animated_gif(project, gif_path, scale=4)
            result["preview_gif"] = str(gif_path)

        if export_godot and sheet_res is not None:
            godot_tres = out_dir / f"{name}.tres"
            export_godot_spriteframes(
                project=project,
                sheet_texture_res_path=f"res://{name}_sheet.png",
                output_tres_path=godot_tres,
                frame_rects=sheet_res["frame_rects"],
                sheet_size=sheet_res["sheet_size"],
                fps=8.0,
            )
            result["godot_tres"] = str(godot_tres)

    elif img is not None:
        png_path = out_dir / f"{name}.png"
        img.save(png_path)
        result["image_png"] = str(png_path)
        result["animated"] = False

    return result


@mcp.tool()
def create_obstacle_hazard(
    category: str = "spikes",  # "spikes", "sawblade", "crate", "barrel", "bear_trap", "toxic_pool"
    name: str = "obstacle_hazard",
    variant: str = "floor_metal",
    size: int = 16,
    width: Optional[int] = None,
    height: Optional[int] = None,
    export_gif: bool = True,
    export_sheet: bool = True,
    export_godot: bool = True,
    output_dir: Optional[str] = None,
) -> Dict:
    """
    Generates animated traps, obstacles, and environmental hazards.
    Supported categories & variants:
      - spikes: floor_metal, floor_blood (4-frame retractable floor trap)
      - sawblade: steel_circular (4-frame spinning buzzsaw with glint and speed blur)
      - crate: wooden_cargo, reinforced_metal, ancient_stone (stackable cargo box)
      - barrel: explosive_tnt (4-frame sparked burning fuse barrel)
      - bear_trap: iron_jaw (4-frame armed open -> snap shut -> interlocked teeth)
      - toxic_pool: acid, lava, void_ooze (4-frame bubbling chemical/lava pool)
    """
    out_dir = safe_resolve_output_dir(output_dir)
    w = width or (32 if category in ("sawblade", "toxic_pool") else size)
    h = height or (32 if category == "sawblade" else (16 if category == "toxic_pool" else size))

    project = None
    img = None

    if category == "spikes":
        project = build_animated_spikes(width=w, height=h, spike_type=variant)
    elif category in ("sawblade", "buzzsaw"):
        project = build_animated_sawblade(size=max(w, h), blade_type=variant)
    elif category == "crate":
        img = generate_crate(crate_type=variant, size=max(w, h))
    elif category in ("barrel", "tnt_barrel"):
        project = build_animated_barrel(barrel_type=variant, size=max(w, h))
    elif category in ("bear_trap", "trap"):
        project = build_animated_bear_trap(size=max(w, h), trap_type=variant)
    elif category in ("toxic_pool", "hazard_pool", "acid_pool"):
        project = build_animated_toxic_pool(width=w, height=h, pool_type=variant)
    else:
        project = build_animated_spikes(width=w, height=h, spike_type=variant)

    result = {
        "category": category,
        "variant": variant,
        "dimensions": f"{w}x{h}",
    }

    if project is not None:
        ase_path = out_dir / f"{name}.aseprite"
        project.save(ase_path)
        result["aseprite_project"] = str(ase_path)
        result["animated"] = True
        result["frame_count"] = len(project.sprite.frames)

        sheet_res = None
        if export_sheet:
            sheet_png = out_dir / f"{name}_sheet.png"
            sheet_json = out_dir / f"{name}_sheet.json"
            sheet_res = export_sprite_sheet_native(project, sheet_png, sheet_json)
            result["sheet_png"] = str(sheet_png)
            result["sheet_json"] = str(sheet_json)

        if export_gif:
            gif_path = out_dir / f"{name}.gif"
            export_animated_gif(project, gif_path, scale=4)
            result["preview_gif"] = str(gif_path)

        if export_godot and sheet_res is not None:
            godot_tres = out_dir / f"{name}.tres"
            export_godot_spriteframes(
                project=project,
                sheet_texture_res_path=f"res://{name}_sheet.png",
                output_tres_path=godot_tres,
                frame_rects=sheet_res["frame_rects"],
                sheet_size=sheet_res["sheet_size"],
                fps=8.0,
            )
            result["godot_tres"] = str(godot_tres)

    elif img is not None:
        png_path = out_dir / f"{name}.png"
        img.save(png_path)
        result["image_png"] = str(png_path)
        result["animated"] = False

    return result


@mcp.tool()
def create_parallax_background(
    biome: str = "deep_forest",  # "deep_forest", "misty_pines", "enchanted_forest", "cozy_meadow", "velvet_cavern", "radiant_citadel", "abyssal_void"
    name: str = "parallax_bg",
    width: int = 320,
    height: int = 180,
    output_dir: Optional[str] = None,
) -> Dict:
    """
    Generates a horizontally seamless retro 16:9 parallax background (3-layer or 4-layer).
    Produces:
      - Individual separated layer PNG textures (Back, Mid, Fore or Sky, Far, Mid, Near)
      - Layered .aseprite project
      - Full alpha-blended composite preview PNG
      - Godot 4.x Parallax2D configuration JSON (motion scale, scroll speed, repeat size)
    Supported biomes:
      - 3-Layer Forest Biomes:
        * deep_forest: Sunlit ancient oak forest, god rays, mid oak trunks, foreground gnarled roots & fireflies
        * misty_pines: Dense foggy evergreen forest, needle boughs, wet slate boulders, sword ferns
        * enchanted_forest: Bioluminescent twilight spirit woods, glowing mushrooms, willow tendrils, will-o'-the-wisps
      - 4-Layer Biomes:
        * cozy_meadow: Sky gradient + cumulus clouds, distant mountain peaks, pine forest hills, near wildflower ridge
        * velvet_cavern: Deep slate gradient + spore dust, stalactite arches, cyan crystal ridges, near moss vines
        * radiant_citadel: Golden sunrise + sunbeams, palace spires & domes, floating aqueducts, near colonnade
        * abyssal_void: Cosmic purple void + nebula dust, shattered moons & monoliths, floating void islands, near tendril spires
    """
    out_dir = safe_resolve_output_dir(output_dir)
    bg_data = generate_parallax_background(biome=biome, width=width, height=height)
    saved_files = save_parallax_background_assets(bg_data, out_dir, name_prefix=name)

    return {
        "biome": biome,
        "width": width,
        "height": height,
        "aseprite_project": saved_files["aseprite_project"],
        "composite_png": saved_files["composite_png"],
        "layers": {k: saved_files[k] for k in bg_data["layers"]},
        "parallax_json": saved_files["parallax_json"],
        "parallax_config": bg_data["parallax_config"],
    }


@mcp.tool()
def create_game_ui_element(
    element_type: str = "hud_mockup",  # "hud_mockup", "hud_bar", "inventory", "dialogue_box", "hotbar", "button", "slot", "minimap"
    name: str = "game_ui",
    theme: str = "royal_gold",
    hp_pct: float = 0.85,
    mp_pct: float = 0.65,
    level: int = 7,
    text: Optional[str] = None,
    speaker: Optional[str] = "ELDER ARIN",
    state: str = "normal",  # "normal", "hover", "pressed", "selected"
    rarity: str = "common",  # "common", "rare", "epic", "legendary"
    icon: Optional[str] = None,
    width: Optional[int] = None,
    height: Optional[int] = None,
    output_dir: Optional[str] = None,
) -> Dict:
    """
    Generates retro pixel art UI and HUD components:
      - hud_mockup: Full 320x180 playable in-game HUD screenshot with health bar, minimap, hotbar, and dialogue popup
      - hud_bar: Dual HP/MP status bar with portrait gem and level badge
      - inventory: 4x4 modal inventory window with rarity slots, gold counter, and close button
      - dialogue_box: 9-slice RPG dialogue frame with speaker nameplate and 4-frame blinking prompt arrow
      - hotbar: 5-slot numbered skill action hotbar with cooldown sweep
      - button: Menu button in normal, hover, and pressed states (plus 3-state sheet)
      - slot: Individual inventory slot with rarity border and icon
      - minimap: Circular radar compass with cardinal markers and blips
    """
    out_dir = safe_resolve_output_dir(output_dir)

    params = {
        "element_id": name,
        "element_type": element_type,
        "theme": theme,
        "hp_pct": hp_pct,
        "mp_pct": mp_pct,
        "level": level,
        "text": text,
        "speaker": speaker,
        "state": state,
        "rarity": rarity,
        "icon": icon,
        "width": width,
        "height": height,
    }

    from libresprite_game_mcp.core.dispatcher import ProductionToolDispatcher
    dispatcher = ProductionToolDispatcher()
    res = dispatcher.dispatch("generate_ui", params, out_dir)
    return res


@mcp.tool()
def list_pixel_materials(category: Optional[str] = None) -> List[Dict]:
    """
    Returns available procedural materials from the Material Library.
    Optionally filter by category: 'metal', 'wood', 'stone', 'gem_crystal', 'glass', 'fluid', 'fabric', 'organic', 'energy'.
    """
    from libresprite_game_mcp.core.material_library import MATERIAL_CATALOG
    results = []
    cat_filter = category.lower() if category else None
    for mat in MATERIAL_CATALOG.values():
        if cat_filter and mat.category.value != cat_filter:
            continue
        results.append(mat.to_dict())
    return results


@mcp.tool()
def render_material_swatch(
    material_name: str = "polished_gold",
    size: int = 32,
    shape: str = "sphere",  # "sphere" or "bevel_rect"
    name: Optional[str] = None,
    output_dir: Optional[str] = None,
) -> Dict:
    """
    Renders a pixel art material sample (3D shader sphere or beveled panel) using the Material Library.
    Features diffuse shading, specular highlight glints, directional wood grains, stone fissures, or crystal facets.
    """
    out_dir = safe_resolve_output_dir(output_dir)
    params = {
        "material": material_name,
        "size": size,
        "shape": shape,
        "name": name or f"swatch_{material_name}_{size}",
    }
    from libresprite_game_mcp.core.dispatcher import ProductionToolDispatcher
    dispatcher = ProductionToolDispatcher()
    return dispatcher.dispatch("render_material", params, out_dir)


@mcp.tool()
def create_top_down_village_prop(
    asset_type: str = "water_well",
    name: Optional[str] = None,
    output_dir: Optional[str] = None,
) -> Dict:
    """
    Generates authentic 32x32 top-down village props, animated entities, or scenery matching reference art standards.
    Supported types: 'anvil', 'water_well', 'market_cart', 'notice_board', 'autumn_oak', 'berry_bush', 'firepit', 'blacksmith_npc', 'diorama'.
    Includes decoupled RGBA shadow decal passes (#311512 at ~47% alpha) and integer-grid aligned 32x32 proportions.
    """
    out_dir = safe_resolve_output_dir(output_dir)
    params = {
        "asset_type": asset_type,
        "name": name or f"village_{asset_type}",
    }
    from libresprite_game_mcp.core.dispatcher import ProductionToolDispatcher
    dispatcher = ProductionToolDispatcher()
    return dispatcher.dispatch("generate_top_down_village", params, out_dir)


@mcp.tool()
def validate_game_asset(
    asset_path: str,
    palette_name: str = "db16",
    expected_width: Optional[int] = None,
    expected_height: Optional[int] = None,
    anchor_pivot_x: float = 0.5,
    anchor_pivot_y: float = 0.9,
    allow_translucent: bool = False,
    strict_alignment: bool = False,
) -> Dict:
    """
    Runs automated Art QA on a generated pixel art asset (PNG or .aseprite).
    Verifies palette adherence, alpha hygiene, dimensions, cluster noise, and anchor-relative animation alignment.
    """
    p = workspace_policy.safe_resolve(asset_path, must_exist=True)

    palette = GamePalette.from_name(palette_name)
    expected_size = (expected_width, expected_height) if (expected_width and expected_height) else None
    validator = AssetValidator(
        palette=palette,
        expected_size=expected_size,
        anchor_pivot=(anchor_pivot_x, anchor_pivot_y),
        allow_translucent=allow_translucent,
        strict_alignment=strict_alignment,
    )

    if p.suffix.lower() in (".ase", ".aseprite"):
        project = AsepriteProject.load(p)
        report = validator.validate_project(project, asset_name=p.stem)
    else:
        img = Image.open(p)
        report = validator.validate_image(img, asset_name=p.stem)

    return report.model_dump()


@mcp.tool()
def export_asset_sprite_sheet(
    input_aseprite_file: str,
    output_png: Optional[str] = None,
    output_json: Optional[str] = None,
    sheet_type: str = "horizontal",
    border_padding: int = 1,
    shape_padding: int = 1,
    scale: int = 1,
    trim: bool = False,
) -> Dict:
    """Export an Aseprite project as a texture atlas with metadata."""
    inp = Path(input_aseprite_file).expanduser().resolve()
    if not inp.is_file():
        raise FileNotFoundError(f"Input Aseprite file not found: {inp}")
    if inp.suffix.lower() not in {".ase", ".aseprite"}:
        raise ValueError("input_aseprite_file must end in .ase or .aseprite.")
    if sheet_type not in {"packed", "horizontal", "vertical", "rows"}:
        raise ValueError("sheet_type must be packed, horizontal, vertical or rows.")
    _validate_int(border_padding, "border_padding", 0, 128)
    _validate_int(shape_padding, "shape_padding", 0, 128)
    _validate_int(scale, "scale", 1, 16)

    out_png = Path(output_png).expanduser().resolve() if output_png else inp.with_name(f"{inp.stem}_sheet.png")
    out_json = Path(output_json).expanduser().resolve() if output_json else inp.with_name(f"{inp.stem}_sheet.json")

    cli = LibreSpriteCLI()
    if cli.is_available():
        return cli.export_sprite_sheet(
            input_file=inp,
            sheet_png=out_png,
            data_json=out_json,
            sheet_type=sheet_type,
            border_padding=border_padding,
            shape_padding=shape_padding,
            scale=scale,
            trim=trim,
        )

    project = AsepriteProject.load(inp)
    if (
        trim
        or scale != 1
        or sheet_type != "horizontal"
        or border_padding != shape_padding
    ):
        raise RuntimeError(
            "The Python fallback supports only untrimmed horizontal 1x exports "
            "with equal border and shape padding. Install LibreSprite CLI for "
            "packed/vertical/rows layouts, scaling, trimming or separate padding."
        )
    result = export_sprite_sheet_native(
        project, out_png, out_json, padding=border_padding,
        layout="horizontal",
    )
    result["mode"] = "python_native_fallback"
    return result


@mcp.tool()
def export_pixilart_file(
    input_aseprite_file: str,
    output_pixil: Optional[str] = None,
    title: str = "Pixilart Asset",
) -> Dict:
    """
    Exports an Aseprite/LibreSprite file to Pixilart .pixil JSON format.
    Enforces safe workspace boundary resolution so all outputs save cleanly.
    """
    inp = workspace_policy.safe_resolve(input_aseprite_file, must_exist=True)
    out_pix = workspace_policy.safe_resolve(output_pixil) if output_pixil else inp.with_suffix(".pixil")
    project = AsepriteProject.load(inp)
    saved_path = export_pixilart_project(project, out_pix, title=title)
    return {
        "status": "success",
        "saved_path": str(saved_path),
        "format": "pixil",
        "frames": len(project.sprite.frames),
    }


@mcp.tool()
def live_get_canvas_preview() -> Dict:
    """Capture a PNG preview of the active LibreSprite canvas."""
    ensure_relay_running()
    return state.queue_command({"type": "get_preview"}, timeout=8.0)


@mcp.tool()
def preview_generated_asset(asset_name: str) -> MCPImage:
    """Return a generated PNG from the default assets folder as an MCP image."""
    if not isinstance(asset_name, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,127}", asset_name):
        raise ValueError("asset_name must be a simple PNG filename.")
    if Path(asset_name).suffix.lower() != ".png":
        raise ValueError("Only PNG assets can be previewed.")
    assets_root = get_default_assets_dir().resolve()
    asset_path = (assets_root / asset_name).resolve()
    if not asset_path.is_relative_to(assets_root):
        raise ValueError("Asset path must stay inside the default assets directory.")
    if not asset_path.is_file():
        raise FileNotFoundError(f"Generated PNG not found: {asset_path}")
    return MCPImage(path=asset_path)


@mcp.tool()
def live_get_canvas_preview_image() -> MCPImage:
    """Return the active LibreSprite canvas preview as an MCP image block."""
    result = live_get_canvas_preview()
    encoded = result.get("png_base64") if isinstance(result, dict) else None
    if not isinstance(result, dict) or result.get("status") != "success" or not isinstance(encoded, str) or not encoded:
        detail = result.get("error", "LibreSprite returned no PNG preview.") if isinstance(result, dict) else "Invalid relay response."
        raise RuntimeError(detail)
    try:
        image_bytes = base64.b64decode(encoded, validate=True)
    except (ValueError, TypeError) as exc:
        raise RuntimeError("LibreSprite returned invalid base64 PNG data.") from exc
    if not image_bytes or len(image_bytes) > 32 * 1024 * 1024:
        raise RuntimeError("LibreSprite PNG preview is empty or exceeds the 32 MiB limit.")
    return MCPImage(data=image_bytes, format="png")


@mcp.tool()
def live_get_sprite_info() -> Dict:
    """Inspect dimensions, color mode, layer count and filename of the active sprite."""
    ensure_relay_running()
    return state.queue_command({"type": "get_sprite_info"}, timeout=8.0)


@mcp.tool()
def live_create_canvas(width: int = 16, height: int = 16, color_mode: str = "rgba") -> Dict:
    """Create a new blank canvas in the open LibreSprite GUI."""
    _validate_int(width, "width", 1, 2048)
    _validate_int(height, "height", 1, 2048)
    if color_mode not in {"rgba", "grayscale", "indexed"}:
        raise ValueError("color_mode must be rgba, grayscale or indexed.")
    ensure_relay_running()
    return state.queue_command(
        {"type": "create_sprite", "params": {"width": width, "height": height, "colorMode": color_mode}},
        timeout=10.0,
    )


@mcp.tool()
def live_save_active_sprite() -> Dict:
    """Save the currently active LibreSprite document to its existing path."""
    ensure_relay_running()
    return state.queue_command({"type": "save"}, timeout=10.0)


@mcp.tool()
def live_execute_js(js_code: str = "") -> Dict:
    """
    Deprecated and intentionally disabled.

    Arbitrary JavaScript execution in the GUI is unsafe. Use the explicit
    live_* tools instead; new bridge commands are added through an allowlist.
    """
    return {
        "status": "error",
        "error": (
            "live_execute_js is disabled for security. Use live_get_sprite_info, "
            "live_get_canvas_preview, live_create_canvas or live_save_active_sprite."
        ),
    }


@mcp.tool()
def live_execute_safe_command(
    command_name: str,
    params: Optional[Dict[str, Any]] = None,
) -> Dict:
    """
    Executes an allowlisted command securely inside the active LibreSprite instance.
    Permitted commands: get_sprite_info, get_preview, create_sprite, save.
    """
    ensure_relay_running()
    safe_commands = {"get_sprite_info", "get_preview", "create_sprite", "save"}
    if command_name not in safe_commands:
        return {
            "status": "error",
            "error": f"Command '{command_name}' is not in the safe allowlist: {sorted(safe_commands)}",
        }

    return state.queue_command({"type": command_name, "params": params or {}}, timeout=10.0)


# -----------------------------------------------------------------------------
# Learning Layer & Skill Builder Production Tools
# -----------------------------------------------------------------------------

@mcp.tool()
def generate_character(
    character_id: str = "hero",
    name: Optional[str] = None,
    width: int = 16,
    height: int = 16,
    archetype: Optional[str] = None,
    palette_name: str = "db16",
    art_profile: str = "DefaultGame",
    project_id: str = "default",
    output_dir: Optional[str] = None,
) -> Dict:
    """
    Generates an animated character directly through the ProductionOrchestrator and Learning Layer,
    binding Art Bible guidance, dispatching to native 16x16 or 32x32 generators, and logging experience telemetry.
    """
    out_dir = safe_resolve_output_dir(output_dir)
    return orchestrator.generate_character(
        character_id=character_id,
        name=name,
        size=(width, height),
        archetype=archetype,
        palette_name=palette_name,
        art_profile=art_profile,
        workspace=out_dir,
        project_id=project_id,
    )


@mcp.tool()
def list_applicable_skills(
    task_category: str = "character",
    perspective: str = "top_down",
    art_profile_name: Optional[str] = None,
) -> List[Dict]:
    """
    Discovers approved production Skills matching the current task category and art profile.
    """
    context = {"task_category": task_category, "perspective": perspective}
    skills = orchestrator.find_applicable_skills(context, art_profile_name=art_profile_name)
    return [s.model_dump() for s in skills]


@mcp.tool()
def execute_production_skill(
    skill_id: str,
    version: Optional[str] = None,
    parameters: Optional[Dict[str, Any]] = None,
    project_id: str = "default",
) -> Dict:
    """
    Executes an approved deterministic production Skill, enforces QA checks,
    and logs experience telemetry into the Learning Layer.
    """
    return orchestrator.execute_skill(
        skill_id=skill_id,
        version=version,
        parameters=parameters,
        project_id=project_id,
    )


@mcp.tool()
def get_learning_guidance(
    project_id: Optional[str] = None,
    task_category: str = "character",
    width: int = 16,
    height: int = 16,
) -> Dict:
    """
    Retrieves learned Art Bible constraints, recommended palettes, and outline modes
    for the specified task category and resolution, respecting project isolation.
    """
    return orchestrator.get_knowledge_guidance(
        project_id=project_id,
        task_category=task_category,
        resolution=(width, height),
    )


@mcp.tool()
def record_user_feedback(
    experience_id: str,
    feedback_type: str = "approval",
    rating: Optional[float] = None,
    notes: Optional[str] = None,
) -> Dict:
    """
    Records human approval, rejection, or feedback for a completed asset generation,
    updating empirical confidence scores across related knowledge rules.
    """
    fb = orchestrator.record_feedback(
        experience_id=experience_id,
        feedback_type=feedback_type,
        user_rating=rating,
        notes=notes,
    )
    return fb.model_dump()


def main() -> None:
    try:
        ensure_relay_running()
    except (RuntimeError, OSError) as exc:
        logger.warning("Live GUI relay unavailable; starting batch MCP tools anyway: %s", exc)
    mcp.run()


if __name__ == "__main__":
    main()
