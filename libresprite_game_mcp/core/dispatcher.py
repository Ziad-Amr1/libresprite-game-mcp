"""
Tool Contract Registry and Dispatcher for LibreSprite Production Art System.
Provides explicit allowlisted tool contracts, parameter/output validation,
and strict runtime separation between PRODUCTION, SANDBOX, MOCK, and LIVE_RUNTIME modes.
"""

from __future__ import annotations

import os
import json
from enum import Enum
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Set
from PIL import Image

from libresprite_game_mcp.core.aseprite_file import AsepriteProject
from libresprite_game_mcp.core.palettes import hex_to_rgba
from libresprite_game_mcp.core.pixel_art_ops import PixelCanvas
from libresprite_game_mcp.core.security import workspace_policy
from libresprite_game_mcp.exporters.game_export import (
    export_godot_spriteframes,
    export_pixilart_project,
    export_sprite_sheet_native,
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
from libresprite_game_mcp.models.schemas import CharacterBlueprint


class ExecutionMode(str, Enum):
    PRODUCTION = "PRODUCTION"
    SANDBOX = "SANDBOX"
    MOCK = "MOCK"
    LIVE_RUNTIME = "LIVE_RUNTIME"


class ToolExecutionError(RuntimeError):
    """Raised when an allowlisted tool fails execution in production."""
    pass


class ToolContract:
    """Specification of an approved tool contract."""

    def __init__(
        self,
        name: str,
        handler: Callable[[Dict[str, Any], Path], Dict[str, Any]],
        description: str = "",
        required_params: Optional[List[str]] = None,
        output_keys: Optional[List[str]] = None,
        execution_type: str = "python_service",
    ):
        self.name = name
        self.handler = handler
        self.description = description
        self.required_params = required_params or []
        self.output_keys = output_keys or []
        self.execution_type = execution_type

    def validate_inputs(self, params: Dict[str, Any]) -> None:
        missing = [req for req in self.required_params if req not in params or params[req] is None]
        if missing:
            raise ValueError(f"Tool '{self.name}' missing required parameters: {missing}")

    def validate_outputs(self, outputs: Dict[str, Any]) -> None:
        if not isinstance(outputs, dict):
            raise ToolExecutionError(f"Tool '{self.name}' returned invalid non-dict output.")
        for key in self.output_keys:
            if key not in outputs:
                raise ToolExecutionError(f"Tool '{self.name}' output missing required key: '{key}'")


# -----------------------------------------------------------------------------
# Real Production Tool Implementations
# -----------------------------------------------------------------------------

def _prod_generate_character(params: Dict[str, Any], workspace: Path) -> Dict[str, Any]:
    character_id = str(params.get("character_id", "character"))
    name = str(params.get("name", character_id))
    size_param = params.get("size", (16, 16))
    size = tuple(size_param) if isinstance(size_param, (list, tuple)) else (16, 16)
    proportion = str(params.get("proportion", "chibi_1_2"))
    palette_name = params.get("palette_name")
    archetype = params.get("archetype")
    guidance = params.get("guidance")

    # If palette_name was not specified by user, use guidance constraints if available
    if not palette_name and guidance and guidance.get("palette_constraints"):
        palette_name = guidance["palette_constraints"][0]
    elif not palette_name:
        palette_name = "db16"

    # If archetype was not specified by user, use guidance archetype if available
    if not archetype and guidance and guidance.get("character_archetype"):
        archetype = guidance["character_archetype"]

    bp = CharacterBlueprint(
        character_id=character_id,
        name=name,
        size=size,
        proportion=proportion,
        archetype=archetype,
    )

    from libresprite_game_mcp.generators.character_generator import build_animated_character_project
    project = build_animated_character_project(
        blueprint=bp,
        palette_name=palette_name,
        guidance=guidance,
    )
    target_path = workspace / f"{character_id}.aseprite"
    project.save(target_path)

    # Export a preview PNG
    preview_path = workspace / f"{character_id}_preview.png"
    frames = project.get_all_frame_images()
    if frames:
        frames[0].save(preview_path)

    applied_rules = guidance.get("applicable_rules", []) if guidance else []
    rules_consumed = getattr(project, "metadata", {}).get("guidance_rules_consumed", [])
    rules_ignored = getattr(project, "metadata", {}).get("guidance_rules_ignored", [])

    return {
        "project_path": str(target_path),
        "preview_path": str(preview_path),
        "character_id": character_id,
        "width": size[0],
        "height": size[1],
        "frames": len(project.sprite.frames),
        "archetype": bp.archetype,
        "palette_name": palette_name,
        "guidance_applied": applied_rules,
        "guidance_rules_consumed": rules_consumed,
        "guidance_rules_ignored": rules_ignored,
        "guidance_telemetry": getattr(project, "metadata", {}).get("guidance_telemetry", {}),
    }


def _prod_generate_tileset(params: Dict[str, Any], workspace: Path) -> Dict[str, Any]:
    from libresprite_game_mcp.generators.tileset_generator import generate_tileset_suite
    from libresprite_game_mcp.exporters.game_export import export_godot_tileset

    tileset_id = str(params.get("tileset_id", "tileset"))
    tile_size = int(params.get("tile_size", 16))
    theme_name = str(params.get("theme_name", "grass_dirt"))
    system = str(params.get("system", "autotile_3x3"))
    custom_theme = params.get("custom_theme")
    export_godot = bool(params.get("export_godot", False))

    img, meta = generate_tileset_suite(
        system=system,
        tile_size=tile_size,
        theme_name=theme_name,
        custom_theme=custom_theme,
    )
    target_path = workspace / f"{tileset_id}.png"
    img.save(target_path)

    # Save metadata JSON
    meta_path = workspace / f"{tileset_id}.json"
    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2)

    result = {
        "project_path": str(target_path),
        "metadata_path": str(meta_path),
        "tileset_id": tileset_id,
        "system": system,
        "width": img.width,
        "height": img.height,
        "tile_size": tile_size,
        "total_tiles": meta.get("total_tiles", len(meta.get("tiles", []))),
    }

    if export_godot:
        godot_tres = workspace / f"{tileset_id}.tres"
        export_godot_tileset(
            tileset_meta=meta,
            sheet_texture_res_path=f"res://{target_path.name}",
            output_tres_path=godot_tres,
            terrain_name=theme_name,
        )
        result["godot_tres"] = str(godot_tres)

    return result


def _prod_generate_item(params: Dict[str, Any], workspace: Path) -> Dict[str, Any]:
    item_id = str(params.get("item_id", "item"))
    category = str(params.get("category", "sword"))
    size = int(params.get("size", 16))
    variant = params.get("variant")
    export_gif = bool(params.get("export_gif", True))
    export_godot = bool(params.get("export_godot", False))

    project: Optional[AsepriteProject] = None
    img: Optional[Image.Image] = None

    if category in ("sword", "weapon"):
        w_type = str(variant or ("radiant_sword" if category == "weapon" else "iron_broadsword"))
        img = generate_weapon_icon(w_type, size=size)
        target_path = workspace / f"{item_id}.png"
        img.save(target_path)

    elif category in ("shield", "armor"):
        a_type = str(variant or "radiant_shield")
        img = generate_armor_icon(a_type, size=size)
        target_path = workspace / f"{item_id}.png"
        img.save(target_path)

    elif category in ("potion", "consumable"):
        p_type = str(variant or params.get("potion_type", "health"))
        if category == "potion":
            img = generate_potion_icon(size=size, potion_type=p_type)
        else:
            img = generate_consumable_icon(p_type, size=size)
        target_path = workspace / f"{item_id}.png"
        img.save(target_path)

    elif category in ("shard", "crystal"):
        elem = str(variant or "radiant")
        project = build_animated_crystal_shard(size=size, element=elem)
        target_path = workspace / f"{item_id}.aseprite"
        project.save(target_path)

    elif category == "heart":
        project = build_animated_heart_pickup(size=size)
        target_path = workspace / f"{item_id}.aseprite"
        project.save(target_path)

    elif category == "key":
        k_type = str(variant or "golden")
        project = build_animated_key_pickup(size=size, key_type=k_type)
        target_path = workspace / f"{item_id}.aseprite"
        project.save(target_path)

    elif category == "gem":
        g_type = str(variant or "ruby")
        project = build_animated_gem_drop(size=size, gem_type=g_type)
        target_path = workspace / f"{item_id}.aseprite"
        project.save(target_path)

    elif category == "coin":
        c_var = str(variant or "gold")
        project = build_animated_coin_project(size=size, variant=c_var)
        target_path = workspace / f"{item_id}.aseprite"
        project.save(target_path)

    elif category == "chest":
        ch_type = str(variant or "wood_gold")
        project = build_animated_chest_project(size=size, chest_type=ch_type)
        target_path = workspace / f"{item_id}.aseprite"
        project.save(target_path)

    elif category == "pot":
        pot_type = str(variant or "terracotta")
        project = build_animated_pot_break_project(size=size, pot_type=pot_type)
        target_path = workspace / f"{item_id}.aseprite"
        project.save(target_path)

    elif category == "lantern":
        project = build_animated_radiant_lantern(size=size)
        target_path = workspace / f"{item_id}.aseprite"
        project.save(target_path)

    elif category == "shadow_orb":
        project = build_animated_shadow_orb(size=size)
        target_path = workspace / f"{item_id}.aseprite"
        project.save(target_path)

    elif category == "torch":
        project = build_animated_torch_project(size=size)
        target_path = workspace / f"{item_id}.aseprite"
        project.save(target_path)

    else:
        img = generate_sword_icon(size=size)
        target_path = workspace / f"{item_id}.png"
        img.save(target_path)

    result = {
        "project_path": str(target_path),
        "item_id": item_id,
        "category": category,
        "width": size,
        "height": size,
    }

    if project is not None:
        sheet_path = workspace / f"{item_id}_sheet.png"
        sheet_json = workspace / f"{item_id}_sheet.json"
        sheet_res = export_sprite_sheet_native(project, sheet_path, sheet_json)
        result["sheet_path"] = str(sheet_path)
        result["sheet_json"] = str(sheet_json)

        if export_gif:
            from libresprite_game_mcp.exporters.game_export import export_animated_gif
            gif_path = workspace / f"{item_id}.gif"
            export_animated_gif(project, gif_path, scale=4)
            result["preview_gif"] = str(gif_path)

        if export_godot:
            godot_tres = workspace / f"{item_id}.tres"
            export_godot_spriteframes(
                project=project,
                sheet_texture_res_path=f"res://{sheet_path.name}",
                output_tres_path=godot_tres,
                frame_rects=sheet_res["frame_rects"],
                sheet_size=sheet_res["sheet_size"],
                fps=8.0,
            )
            result["godot_tres"] = str(godot_tres)

    return result


def _prod_generate_title(params: Dict[str, Any], workspace: Path) -> Dict[str, Any]:
    from libresprite_game_mcp.generators.title_generator import generate_title_assets

    title_id = str(params.get("title_id", "title_logo"))
    text = str(params.get("text", "TITLE"))
    subtitle = params.get("subtitle")
    theme_name = str(params.get("theme", params.get("theme_name", "fantasy_gold")))
    scale = int(params.get("scale", 2))
    extrusion_depth = int(params.get("extrusion_depth", 4))

    result = generate_title_assets(
        title_text=text,
        subtitle=subtitle,
        theme_name=theme_name,
        scale=scale,
        extrusion_depth=extrusion_depth,
        output_dir=workspace,
        file_prefix=title_id,
    )
    result["project_path"] = result["aseprite_path"]
    return result


def _prod_generate_spell(params: Dict[str, Any], workspace: Path) -> Dict[str, Any]:
    spell_id = str(params.get("spell_id", "spell_fx"))
    category = str(params.get("category", "projectile"))
    spell_type = str(params.get("spell_type", "radiant_sunbolt"))
    size = int(params.get("size", 32))
    export_gif = bool(params.get("export_gif", True))
    export_godot = bool(params.get("export_godot", True))

    from libresprite_game_mcp.generators.vfx_generator import (
        build_animated_projectile,
        build_animated_impact,
        build_animated_aoe_rune,
        build_animated_shield_aura,
    )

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

    target_path = workspace / f"{spell_id}.aseprite"
    project.save(target_path)

    sheet_png = workspace / f"{spell_id}_sheet.png"
    sheet_json = workspace / f"{spell_id}_sheet.json"
    sheet_res = export_sprite_sheet_native(project, sheet_png, sheet_json)

    result = {
        "project_path": str(target_path),
        "spell_id": spell_id,
        "spell_type": spell_type,
        "category": category,
        "width": size,
        "height": size,
        "sheet_path": str(sheet_png),
    }

    if export_gif:
        from libresprite_game_mcp.exporters.game_export import export_animated_gif
        gif_path = workspace / f"{spell_id}.gif"
        export_animated_gif(project, gif_path, scale=4)
        result["preview_gif"] = str(gif_path)

    if export_godot:
        godot_tres = workspace / f"{spell_id}.tres"
        export_godot_spriteframes(
            project=project,
            sheet_texture_res_path=f"res://{sheet_png.name}",
            output_tres_path=godot_tres,
            frame_rects=sheet_res["frame_rects"],
            sheet_size=sheet_res["sheet_size"],
            fps=10.0,
        )
        result["godot_tres"] = str(godot_tres)

    return result


def _prod_generate_furniture(params: Dict[str, Any], workspace: Path) -> Dict[str, Any]:
    prop_id = str(params.get("prop_id", "furniture_prop"))
    category = str(params.get("category", "table"))
    variant = str(params.get("variant", "wooden_tavern"))
    width = int(params.get("width", 32 if category in ("table", "bed", "fireplace") else 16))
    height = int(params.get("height", 32 if category in ("bed", "storage", "fireplace", "clock", "tapestry") else 16))
    export_gif = bool(params.get("export_gif", True))
    export_sheet = bool(params.get("export_sheet", False))
    export_godot = bool(params.get("export_godot", False))

    from libresprite_game_mcp.generators.furniture_generator import (
        generate_table,
        generate_chair,
        generate_bed,
        generate_bookshelf,
        build_animated_fireplace,
        build_animated_clock,
        generate_tapestry,
    )

    project: Optional[AsepriteProject] = None
    img: Optional[Image.Image] = None

    if category == "table":
        img = generate_table(table_type=variant, width=width, height=height)
    elif category in ("seating", "chair"):
        img = generate_chair(chair_type=variant, width=width, height=height)
    elif category == "bed":
        img = generate_bed(bed_type=variant, width=width, height=height)
    elif category in ("storage", "bookshelf"):
        img = generate_bookshelf(shelf_type=variant, width=width, height=height)
    elif category == "fireplace":
        project = build_animated_fireplace(width=width, height=height)
    elif category in ("clock", "grandfather_clock"):
        project = build_animated_clock(width=width, height=height)
    elif category in ("tapestry", "wall_decor"):
        img = generate_tapestry(tapestry_type=variant, width=width, height=height)
    else:
        img = generate_table(table_type=variant, width=width, height=height)

    result = {
        "prop_id": prop_id,
        "category": category,
        "variant": variant,
        "dimensions": [width, height],
    }

    if project is not None:
        ase_path = workspace / f"{prop_id}.aseprite"
        project.save(ase_path)
        result["project_path"] = str(ase_path)
        result["aseprite_project"] = str(ase_path)
        result["animated"] = True
        result["frame_count"] = len(project.sprite.frames)

        sheet_res = None
        if export_sheet:
            sheet_png = workspace / f"{prop_id}_sheet.png"
            sheet_json = workspace / f"{prop_id}_sheet.json"
            sheet_res = export_sprite_sheet_native(project, sheet_png, sheet_json)
            result["sheet_png"] = str(sheet_png)
            result["sheet_json"] = str(sheet_json)

        if export_gif:
            from libresprite_game_mcp.exporters.game_export import export_animated_gif
            gif_path = workspace / f"{prop_id}.gif"
            export_animated_gif(project, gif_path, scale=4)
            result["preview_gif"] = str(gif_path)

        if export_godot and sheet_res is not None:
            godot_tres = workspace / f"{prop_id}.tres"
            export_godot_spriteframes(
                project=project,
                sheet_texture_res_path=f"res://{sheet_png.name}",
                output_tres_path=godot_tres,
                frame_rects=sheet_res["frame_rects"],
                sheet_size=sheet_res["sheet_size"],
                fps=8.0,
            )
            result["godot_tres"] = str(godot_tres)

    elif img is not None:
        png_path = workspace / f"{prop_id}.png"
        img.save(png_path)
        result["project_path"] = str(png_path)
        result["image_png"] = str(png_path)
        result["animated"] = False

    return result


def _prod_generate_obstacle(params: Dict[str, Any], workspace: Path) -> Dict[str, Any]:
    obstacle_id = str(params.get("obstacle_id", "obstacle_trap"))
    category = str(params.get("category", "spikes"))
    variant = str(params.get("variant", "floor_metal"))
    size = int(params.get("size", 16))
    width = int(params.get("width", 32 if category in ("sawblade", "toxic_pool") else size))
    height = int(params.get("height", 32 if category == "sawblade" else 16))
    export_gif = bool(params.get("export_gif", True))
    export_sheet = bool(params.get("export_sheet", True))
    export_godot = bool(params.get("export_godot", True))

    from libresprite_game_mcp.generators.obstacle_generator import (
        build_animated_spikes,
        build_animated_sawblade,
        generate_crate,
        build_animated_barrel,
        build_animated_bear_trap,
        build_animated_toxic_pool,
    )

    project: Optional[AsepriteProject] = None
    img: Optional[Image.Image] = None

    if category == "spikes":
        project = build_animated_spikes(width=width, height=height, spike_type=variant)
    elif category in ("sawblade", "buzzsaw"):
        project = build_animated_sawblade(size=max(width, height), blade_type=variant)
    elif category == "crate":
        img = generate_crate(crate_type=variant, size=max(width, height))
    elif category in ("barrel", "tnt_barrel"):
        project = build_animated_barrel(barrel_type=variant, size=max(width, height))
    elif category in ("bear_trap", "trap"):
        project = build_animated_bear_trap(size=max(width, height), trap_type=variant)
    elif category in ("toxic_pool", "hazard_pool", "acid_pool"):
        project = build_animated_toxic_pool(width=width, height=height, pool_type=variant)
    else:
        project = build_animated_spikes(width=width, height=height, spike_type=variant)

    result = {
        "obstacle_id": obstacle_id,
        "category": category,
        "variant": variant,
        "dimensions": [width, height],
    }

    if project is not None:
        ase_path = workspace / f"{obstacle_id}.aseprite"
        project.save(ase_path)
        result["project_path"] = str(ase_path)
        result["aseprite_project"] = str(ase_path)
        result["animated"] = True
        result["frame_count"] = len(project.sprite.frames)

        sheet_res = None
        if export_sheet:
            sheet_png = workspace / f"{obstacle_id}_sheet.png"
            sheet_json = workspace / f"{obstacle_id}_sheet.json"
            sheet_res = export_sprite_sheet_native(project, sheet_png, sheet_json)
            result["sheet_png"] = str(sheet_png)
            result["sheet_json"] = str(sheet_json)

        if export_gif:
            from libresprite_game_mcp.exporters.game_export import export_animated_gif
            gif_path = workspace / f"{obstacle_id}.gif"
            export_animated_gif(project, gif_path, scale=4)
            result["preview_gif"] = str(gif_path)

        if export_godot and sheet_res is not None:
            godot_tres = workspace / f"{obstacle_id}.tres"
            export_godot_spriteframes(
                project=project,
                sheet_texture_res_path=f"res://{sheet_png.name}",
                output_tres_path=godot_tres,
                frame_rects=sheet_res["frame_rects"],
                sheet_size=sheet_res["sheet_size"],
                fps=8.0,
            )
            result["godot_tres"] = str(godot_tres)

    elif img is not None:
        png_path = workspace / f"{obstacle_id}.png"
        img.save(png_path)
        result["project_path"] = str(png_path)
        result["image_png"] = str(png_path)
        result["animated"] = False

    return result


def _prod_generate_background(params: Dict[str, Any], workspace: Path) -> Dict[str, Any]:
    from libresprite_game_mcp.generators.background_generator import (
        generate_parallax_background,
        save_parallax_background_assets,
    )

    background_id = str(params.get("background_id", "parallax_bg"))
    biome = str(params.get("biome", "cozy_meadow"))
    width = int(params.get("width", 320))
    height = int(params.get("height", 180))

    bg_data = generate_parallax_background(biome=biome, width=width, height=height)
    saved_files = save_parallax_background_assets(bg_data, workspace, name_prefix=background_id)

    result = {
        "background_id": background_id,
        "biome": biome,
        "width": width,
        "height": height,
        "project_path": saved_files["aseprite_project"],
        "composite_png": saved_files["composite_png"],
        "layers": {k: saved_files[k] for k in bg_data["layers"]},
        "parallax_json": saved_files["parallax_json"],
        "parallax_config": bg_data["parallax_config"],
    }
    return result


def _prod_generate_ui(params: Dict[str, Any], workspace: Path) -> Dict[str, Any]:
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
    from libresprite_game_mcp.exporters.game_export import export_animated_gif

    element_id = str(params.get("element_id", "ui_element"))
    element_type = str(params.get("element_type", "hud_mockup")).lower()
    theme = str(params.get("theme", "royal_gold"))
    hp_pct = float(params.get("hp_pct", 0.85))
    mp_pct = float(params.get("mp_pct", 0.65))
    level = int(params.get("level", 7))
    text = params.get("text")
    speaker = params.get("speaker", "ELDER ARIN")
    state = str(params.get("state", "normal"))
    rarity = str(params.get("rarity", "common"))
    icon = params.get("icon")
    width = params.get("width")
    height = params.get("height")

    result: Dict[str, Any] = {
        "element_id": element_id,
        "element_type": element_type,
        "workspace": str(workspace),
    }

    if element_type == "hud_mockup":
        w = int(width or 320)
        h = int(height or 180)
        biome = str(params.get("biome", "deep_forest"))
        mockup_data = build_full_game_hud_mockup(bg_biome=biome, width=w, height=h)

        diag_path = workspace / f"{element_id}_mockup_dialogue.png"
        game_path = workspace / f"{element_id}_mockup_gameplay.png"
        ase_path = workspace / f"{element_id}.aseprite"

        mockup_data["composite_dialogue"].save(diag_path)
        mockup_data["composite_gameplay"].save(game_path)
        mockup_data["project"].save(ase_path)

        # Components
        hud_path = workspace / f"{element_id}_hud_bar.png"
        hotbar_path = workspace / f"{element_id}_hotbar.png"
        minimap_path = workspace / f"{element_id}_minimap.png"
        mockup_data["hud_bar"].save(hud_path)
        mockup_data["hotbar"].save(hotbar_path)
        mockup_data["minimap"].save(minimap_path)

        # Dialogue animated GIF
        gif_path = workspace / f"{element_id}_dialogue.gif"
        export_animated_gif(mockup_data["dialogue_project"], gif_path, scale=2)

        result.update({
            "project_path": str(ase_path),
            "composite_dialogue_png": str(diag_path),
            "composite_gameplay_png": str(game_path),
            "hud_bar_png": str(hud_path),
            "hotbar_png": str(hotbar_path),
            "minimap_png": str(minimap_path),
            "dialogue_gif": str(gif_path),
        })

    elif element_type == "hud_bar":
        w = int(width or 124)
        h = int(height or 28)
        img = generate_health_mana_hud(width=w, height=h, hp_pct=hp_pct, mp_pct=mp_pct, level=level, theme=theme)
        png_path = workspace / f"{element_id}.png"
        img.save(png_path)
        result.update({
            "project_path": str(png_path),
            "image_png": str(png_path),
            "width": w,
            "height": h,
        })

    elif element_type == "inventory":
        cols = int(params.get("cols", 4))
        rows = int(params.get("rows", 4))
        slot_size = int(params.get("slot_size", 20))
        title = text or "INVENTORY"
        img = generate_inventory_grid(cols=cols, rows=rows, slot_size=slot_size, title=title)
        png_path = workspace / f"{element_id}.png"
        img.save(png_path)
        result.update({
            "project_path": str(png_path),
            "image_png": str(png_path),
            "width": img.width,
            "height": img.height,
        })

    elif element_type == "dialogue_box":
        w = int(width or 280)
        h = int(height or 48)
        t1 = text or "BEWARE TRAVELER... DEEP IN THE MISTY PINES"
        t2 = params.get("text_line2", "LIES THE RUNIC SEAL OF THE ANCIENT WARDEN.")
        project, frames = build_animated_dialogue_box(width=w, height=h, speaker=speaker, text_line1=t1, text_line2=t2)
        ase_path = workspace / f"{element_id}.aseprite"
        png_path = workspace / f"{element_id}.png"
        gif_path = workspace / f"{element_id}.gif"
        project.save(ase_path)
        frames[0].save(png_path)
        export_animated_gif(project, gif_path, scale=2)
        result.update({
            "project_path": str(ase_path),
            "image_png": str(png_path),
            "animated_gif": str(gif_path),
            "frames": len(frames),
        })

    elif element_type == "hotbar":
        slots = int(params.get("slots", 5))
        slot_size = int(params.get("slot_size", 22))
        active_slot = int(params.get("active_slot", 1))
        cooldown_slot = int(params.get("cooldown_slot", 3))
        cooldown_pct = float(params.get("cooldown_pct", 0.5))
        img = generate_action_hotbar(num_slots=slots, slot_size=slot_size, active_slot=active_slot, cooldown_slot=cooldown_slot, cooldown_pct=cooldown_pct)
        png_path = workspace / f"{element_id}.png"
        img.save(png_path)
        result.update({
            "project_path": str(png_path),
            "image_png": str(png_path),
            "width": img.width,
            "height": img.height,
        })

    elif element_type == "button":
        w = int(width or 84)
        h = int(height or 22)
        btn_text = text or "START GAME"
        img = generate_ui_button(text=btn_text, width=w, height=h, state=state, theme=theme)
        png_path = workspace / f"{element_id}.png"
        img.save(png_path)

        # Also produce a 3-state spritesheet (normal, hover, pressed)
        b_norm = generate_ui_button(text=btn_text, width=w, height=h, state="normal", theme=theme)
        b_hov = generate_ui_button(text=btn_text, width=w, height=h, state="hover", theme=theme)
        b_press = generate_ui_button(text=btn_text, width=w, height=h, state="pressed", theme=theme)
        sheet = Image.new("RGBA", (w, h * 3), (0, 0, 0, 0))
        sheet.alpha_composite(b_norm, (0, 0))
        sheet.alpha_composite(b_hov, (0, h))
        sheet.alpha_composite(b_press, (0, h * 2))
        sheet_path = workspace / f"{element_id}_states.png"
        sheet.save(sheet_path)

        result.update({
            "project_path": str(png_path),
            "image_png": str(png_path),
            "states_sheet": str(sheet_path),
            "width": w,
            "height": h,
        })

    elif element_type == "slot":
        sz = int(width or 20)
        cnt = params.get("count")
        img = generate_ui_slot(size=sz, state=state, rarity=rarity, icon=icon, count=cnt)
        png_path = workspace / f"{element_id}.png"
        img.save(png_path)
        result.update({
            "project_path": str(png_path),
            "image_png": str(png_path),
            "width": sz,
            "height": sz,
        })

    elif element_type == "minimap":
        sz = int(width or 40)
        img = generate_minimap_compass(size=sz)
        png_path = workspace / f"{element_id}.png"
        img.save(png_path)
        result.update({
            "project_path": str(png_path),
            "image_png": str(png_path),
            "width": sz,
            "height": sz,
        })

    else:
        raise ValueError(f"Unsupported UI element_type: '{element_type}'.")

    return result


def _prod_render_material(params: Dict[str, Any], workspace: Path) -> Dict[str, Any]:
    from libresprite_game_mcp.core.material_library import (
        MATERIAL_CATALOG,
        render_material_sphere,
        shade_bevel_rect,
        recolor_with_material,
    )

    material_name = str(params.get("material", "polished_gold"))
    shape = str(params.get("shape", "sphere")).lower()
    size = int(params.get("size", 32))
    name = str(params.get("name", f"mat_{material_name}"))

    mat = MATERIAL_CATALOG.get(material_name.lower().replace(" ", "_"))
    if not mat:
        raise ValueError(f"Material '{material_name}' not found. Available: {list(MATERIAL_CATALOG.keys())}")

    if shape == "bevel_rect":
        w = int(params.get("width", size * 2))
        h = int(params.get("height", size))
        raised = bool(params.get("raised", True))
        img = shade_bevel_rect(mat, width=w, height=h, raised=raised)
    elif shape == "recolor":
        src_path = params.get("source_image")
        if not src_path or not Path(src_path).exists():
            raise FileNotFoundError(f"Source image '{src_path}' not found for material recoloring.")
        src_img = Image.open(src_path)
        img = recolor_with_material(src_img, mat)
    else:  # sphere
        img = render_material_sphere(mat, size=size)

    png_path = workspace / f"{name}.png"
    img.save(png_path)

    return {
        "material": mat.name,
        "display_name": mat.display_name,
        "category": mat.category.value,
        "project_path": str(png_path),
        "image_png": str(png_path),
        "ramp_hex": [f"#{c[0]:02x}{c[1]:02x}{c[2]:02x}" for c in mat.ramp],
        "roughness": mat.roughness,
    }


def _prod_generate_top_down_village(params: Dict[str, Any], workspace: Path) -> Dict[str, Any]:
    from libresprite_game_mcp.generators.top_down_generator import (
        generate_blacksmith_anvil,
        generate_water_well,
        generate_market_cart,
        generate_notice_board,
        build_animated_stone_firepit,
        generate_autumn_golden_oak,
        generate_berry_bush,
        build_animated_blacksmith_npc,
        generate_village_expansion_diorama,
    )

    asset_type = str(params.get("asset_type", "water_well")).lower()
    name = str(params.get("name", f"village_{asset_type}"))

    if asset_type in ("anvil", "blacksmith_anvil"):
        prop, shadow = generate_blacksmith_anvil(size=32)
        prop_path = workspace / f"{name}_prop.png"
        shadow_path = workspace / f"{name}_shadow.png"
        composite_path = workspace / f"{name}.png"
        prop.save(prop_path)
        shadow.save(shadow_path)
        comp = shadow.copy()
        comp.alpha_composite(prop)
        comp.save(composite_path)
        return {
            "project_path": str(composite_path),
            "prop_path": str(prop_path),
            "shadow_path": str(shadow_path),
            "asset_type": asset_type,
            "width": 32,
            "height": 32,
        }

    elif asset_type in ("water_well", "well"):
        prop, shadow = generate_water_well(64, 64)
        prop_path = workspace / f"{name}_prop.png"
        shadow_path = workspace / f"{name}_shadow.png"
        composite_path = workspace / f"{name}.png"
        prop.save(prop_path)
        shadow.save(shadow_path)
        comp = shadow.copy()
        comp.alpha_composite(prop)
        comp.save(composite_path)
        return {
            "project_path": str(composite_path),
            "prop_path": str(prop_path),
            "shadow_path": str(shadow_path),
            "asset_type": asset_type,
            "width": 64,
            "height": 64,
        }

    elif asset_type in ("market_cart", "cart"):
        prop, shadow = generate_market_cart(64, 64)
        prop_path = workspace / f"{name}_prop.png"
        shadow_path = workspace / f"{name}_shadow.png"
        composite_path = workspace / f"{name}.png"
        prop.save(prop_path)
        shadow.save(shadow_path)
        comp = shadow.copy()
        comp.alpha_composite(prop)
        comp.save(composite_path)
        return {
            "project_path": str(composite_path),
            "prop_path": str(prop_path),
            "shadow_path": str(shadow_path),
            "asset_type": asset_type,
            "width": 64,
            "height": 64,
        }

    elif asset_type in ("notice_board", "board"):
        prop, shadow = generate_notice_board(32)
        prop_path = workspace / f"{name}_prop.png"
        shadow_path = workspace / f"{name}_shadow.png"
        composite_path = workspace / f"{name}.png"
        prop.save(prop_path)
        shadow.save(shadow_path)
        comp = shadow.copy()
        comp.alpha_composite(prop)
        comp.save(composite_path)
        return {
            "project_path": str(composite_path),
            "prop_path": str(prop_path),
            "shadow_path": str(shadow_path),
            "asset_type": asset_type,
            "width": 32,
            "height": 32,
        }

    elif asset_type in ("autumn_oak", "golden_oak", "autumn_golden_oak"):
        prop, shadow = generate_autumn_golden_oak(64, 64)
        prop_path = workspace / f"{name}_prop.png"
        shadow_path = workspace / f"{name}_shadow.png"
        composite_path = workspace / f"{name}.png"
        prop.save(prop_path)
        shadow.save(shadow_path)
        comp = shadow.copy()
        comp.alpha_composite(prop)
        comp.save(composite_path)
        return {
            "project_path": str(composite_path),
            "prop_path": str(prop_path),
            "shadow_path": str(shadow_path),
            "asset_type": asset_type,
            "width": 64,
            "height": 64,
        }

    elif asset_type in ("berry_bush", "bush"):
        prop, shadow = generate_berry_bush(32)
        prop_path = workspace / f"{name}_prop.png"
        shadow_path = workspace / f"{name}_shadow.png"
        composite_path = workspace / f"{name}.png"
        prop.save(prop_path)
        shadow.save(shadow_path)
        comp = shadow.copy()
        comp.alpha_composite(prop)
        comp.save(composite_path)
        return {
            "project_path": str(composite_path),
            "prop_path": str(prop_path),
            "shadow_path": str(shadow_path),
            "asset_type": asset_type,
            "width": 32,
            "height": 32,
        }

    elif asset_type in ("firepit", "stone_firepit"):
        project, frames, shadow = build_animated_stone_firepit(32)
        ase_path = workspace / f"{name}.aseprite"
        gif_path = workspace / f"{name}.gif"
        shadow_path = workspace / f"{name}_shadow.png"
        project.save(ase_path)
        shadow.save(shadow_path)
        frames[0].save(
            gif_path,
            save_all=True,
            append_images=frames[1:],
            duration=120,
            loop=0,
            disposal=2,
        )
        return {
            "project_path": str(ase_path),
            "gif_path": str(gif_path),
            "shadow_path": str(shadow_path),
            "asset_type": asset_type,
            "frames": len(frames),
            "width": 32,
            "height": 32,
        }

    elif asset_type in ("blacksmith_npc", "blacksmith", "npc"):
        project, frames, shadow = build_animated_blacksmith_npc(32)
        ase_path = workspace / f"{name}.aseprite"
        gif_path = workspace / f"{name}.gif"
        shadow_path = workspace / f"{name}_shadow.png"
        project.save(ase_path)
        shadow.save(shadow_path)
        frames[0].save(
            gif_path,
            save_all=True,
            append_images=frames[1:],
            duration=150,
            loop=0,
            disposal=2,
        )
        return {
            "project_path": str(ase_path),
            "gif_path": str(gif_path),
            "shadow_path": str(shadow_path),
            "asset_type": asset_type,
            "frames": len(frames),
            "width": 32,
            "height": 32,
        }

    elif asset_type in ("diorama", "village_scene", "scene"):
        diorama_data = generate_village_expansion_diorama(384, 256)
        comp_path = workspace / f"{name}_composite.png"
        ase_path = workspace / f"{name}.aseprite"
        diorama_data["composite"].save(comp_path)
        diorama_data["project"].save(ase_path)
        return {
            "project_path": str(ase_path),
            "composite_path": str(comp_path),
            "asset_type": asset_type,
            "width": 384,
            "height": 256,
        }

    elif any(s in asset_type for s in ("grass", "terrain_tile", "lawn")):
        season = str(params.get("season", "autumn")).lower()
        for s in ("spring", "summer", "autumn", "winter"):
            if s in asset_type:
                season = s
                break
        variant = str(params.get("variant", "double_tuft")).lower()
        from libresprite_game_mcp.generators.terrain_texture_generator import generate_terrain_tile
        tile = generate_terrain_tile(season=season, variant=variant, size=32)
        tile_path = workspace / f"{name}.png"
        tile.save(tile_path)
        return {
            "project_path": str(tile_path),
            "asset_type": asset_type,
            "season": season,
            "variant": variant,
            "width": 32,
            "height": 32,
        }

    elif any(s in asset_type for s in ("meadow", "grass_field")):
        season = str(params.get("season", "autumn")).lower()
        for s in ("spring", "summer", "autumn", "winter"):
            if s in asset_type:
                season = s
                break
        cols = int(params.get("cols", 4))
        rows = int(params.get("rows", 4))
        from libresprite_game_mcp.generators.terrain_texture_generator import build_tiled_meadow
        meadow = build_tiled_meadow(season=season, cols=cols, rows=rows, size=32)
        meadow_path = workspace / f"{name}.png"
        meadow.save(meadow_path)
        return {
            "project_path": str(meadow_path),
            "asset_type": asset_type,
            "season": season,
            "cols": cols,
            "rows": rows,
            "width": cols * 32,
            "height": rows * 32,
        }

    else:
        raise ValueError(
            f"Unsupported village asset_type: '{asset_type}'. "
            "Supported: 'anvil', 'water_well', 'market_cart', 'notice_board', "
            "'autumn_oak', 'berry_bush', 'firepit', 'blacksmith_npc', 'diorama', "
            "'autumn_grass', 'spring_grass', 'winter_grass', 'summer_grass', "
            "'autumn_meadow', 'spring_meadow', 'winter_meadow', 'summer_meadow'."
        )


def _prod_apply_outline(params: Dict[str, Any], workspace: Path) -> Dict[str, Any]:
    project_path_str = params.get("project_path") or params.get("input_file")
    if not project_path_str:
        raise ValueError("Tool 'apply_outline' requires 'project_path' or 'input_file'.")

    p = Path(project_path_str).resolve()
    if not p.exists():
        raise FileNotFoundError(f"Asset file not found for outline application: '{p}'")

    mode = str(params.get("mode", "colored"))
    outline_color = hex_to_rgba(params.get("outline_color", "#140c1c"))
    diagonal = bool(params.get("diagonal", False))

    if p.suffix.lower() in (".ase", ".aseprite"):
        project = AsepriteProject.load(p)
        layer_name = list(project.layers.keys())[0] if project.layers else "Layer 1"
        for i in range(len(project.sprite.frames)):
            img = project.get_frame_image(i)
            canvas = PixelCanvas.from_image(img)
            canvas.add_outline(outline_color=outline_color, diagonal=diagonal)
            project.set_frame_image(i, layer_name, canvas.image)
        project.save(p)
    else:
        img = Image.open(p).convert("RGBA")
        canvas = PixelCanvas.from_image(img)
        canvas.add_outline(outline_color=outline_color, diagonal=diagonal)
        canvas.image.save(p)

    return {
        "project_path": str(p),
        "outline_applied": True,
        "mode": mode,
    }


def _prod_validate_asset(params: Dict[str, Any], workspace: Path) -> Dict[str, Any]:
    project_path_str = params.get("project_path") or params.get("input_file")
    if not project_path_str:
        raise ValueError("Tool 'validate_asset' requires 'project_path' or 'input_file'.")

    p = Path(project_path_str).resolve()
    if not p.exists():
        return {
            "passed": False,
            "critical_errors": [f"Target artifact does not exist: '{p}'"],
            "warnings": [],
            "ready_for_export": False,
        }

    expected_size = params.get("expected_size") or params.get("size")
    if expected_size and isinstance(expected_size, (list, tuple)) and len(expected_size) >= 2:
        exp_tuple = (int(expected_size[0]), int(expected_size[1]))
    else:
        exp_tuple = None

    palette = params.get("palette_name")
    from libresprite_game_mcp.qa.validator import AssetValidator
    validator = AssetValidator(
        palette=palette,
        expected_size=exp_tuple,
    )

    if p.suffix.lower() in (".ase", ".aseprite"):
        project = AsepriteProject.load(p)
        report = validator.validate_project(project, asset_name=p.stem)
    else:
        img = Image.open(p)
        report = validator.validate_image(img, asset_name=p.stem)

    res = report.model_dump()
    res["project_path"] = str(p)
    res["input_file"] = str(p)
    return res


def _prod_export_godot_spritesheet(params: Dict[str, Any], workspace: Path) -> Dict[str, Any]:
    project_path_str = params.get("project_path") or params.get("input_file")
    if not project_path_str:
        raise ValueError("Tool 'export_godot_spritesheet' requires 'project_path'.")

    p = Path(project_path_str).resolve()
    if not p.exists():
        raise FileNotFoundError(f"Project file not found for Godot export: '{p}'")

    if p.suffix.lower() == ".pixil":
        candidate_ase = p.with_suffix(".aseprite")
        if not candidate_ase.exists():
            candidate_ase = p.with_suffix(".ase")
        if candidate_ase.exists():
            project = AsepriteProject.load(candidate_ase)
        else:
            import json
            with open(p, "r", encoding="utf-8") as f:
                pixil_data = json.load(f)
            w = pixil_data.get("width", 16)
            h = pixil_data.get("height", 16)
            project = AsepriteProject(w, h)
            for fr in pixil_data.get("frames", []):
                frame_img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
                for layer in fr.get("layers", []):
                    for px in layer.get("pixels", []):
                        frame_img.putpixel((px["x"], px["y"]), hex_to_rgba(px["color"]))
                project.add_animation_frame(duration_ms=fr.get("duration_ms", 100), layer_images={"Layer 1": frame_img})
    else:
        project = AsepriteProject.load(p)

    target_tres = workspace / f"{p.stem}_spriteframes.tres"
    target_png = workspace / f"{p.stem}_sheet.png"

    # Export spritesheet
    export_sprite_sheet_native(project, target_png)
    res_tex_path = f"res://{target_png.name}"
    export_godot_spriteframes(
        project=project,
        sheet_texture_res_path=res_tex_path,
        output_tres_path=target_tres,
    )

    return {
        "sheet_png": str(target_png),
        "tres_file": str(target_tres),
        "exported": True,
        "target_engine": "godot_4",
    }


def _prod_export_pixilart_project(params: Dict[str, Any], workspace: Path) -> Dict[str, Any]:
    project_path_str = params.get("project_path") or params.get("input_file")
    if not project_path_str:
        raise ValueError("Tool 'export_pixilart_project' requires 'project_path'.")

    p = Path(project_path_str).resolve()
    if not p.exists():
        raise FileNotFoundError(f"Project file not found for Pixilart export: '{p}'")

    project = AsepriteProject.load(p)
    target_pixil = workspace / f"{p.stem}.pixil"
    title = str(params.get("title", p.stem))

    saved_path = export_pixilart_project(project, target_pixil, title=title)

    return {
        "saved_path": str(saved_path),
        "project_path": str(p),
        "format": "pixil",
        "exported": True,
    }


# -----------------------------------------------------------------------------
# Dispatcher Implementations
# -----------------------------------------------------------------------------

class BaseToolDispatcher:
    """Base interface for tool execution dispatchers."""

    def dispatch(self, tool_name: str, params: Dict[str, Any], workspace: Path) -> Dict[str, Any]:
        raise NotImplementedError


class ProductionToolDispatcher(BaseToolDispatcher):
    """Executes real production tool implementations against actual filesystem artifacts."""

    def __init__(self):
        self.contracts: Dict[str, ToolContract] = {
            "generate_character": ToolContract(
                name="generate_character",
                handler=_prod_generate_character,
                description="Generates base character anatomy project file",
                output_keys=["project_path", "character_id"],
            ),
            "generate_tileset": ToolContract(
                name="generate_tileset",
                handler=_prod_generate_tileset,
                description="Generates 3x3 autotile sheet",
                output_keys=["project_path"],
            ),
            "generate_item": ToolContract(
                name="generate_item",
                handler=_prod_generate_item,
                description="Generates pixel art weapon or item icon",
                output_keys=["project_path"],
            ),
            "generate_title": ToolContract(
                name="generate_title",
                handler=_prod_generate_title,
                description="Generates retro pixel art game title and logo banner",
                output_keys=["project_path", "png_path"],
            ),
            "generate_spell": ToolContract(
                name="generate_spell",
                handler=_prod_generate_spell,
                description="Generates procedural pixel art magic spells, projectiles, impacts, and auras",
                output_keys=["project_path", "spell_id"],
            ),
            "generate_furniture": ToolContract(
                name="generate_furniture",
                handler=_prod_generate_furniture,
                description="Generates pixel art furniture and interior props",
                output_keys=["project_path", "prop_id"],
            ),
            "generate_obstacle": ToolContract(
                name="generate_obstacle",
                handler=_prod_generate_obstacle,
                description="Generates animated traps, obstacles, and environmental hazards",
                output_keys=["project_path", "obstacle_id"],
            ),
            "generate_background": ToolContract(
                name="generate_background",
                handler=_prod_generate_background,
                description="Generates multi-layer seamless parallax backgrounds",
                output_keys=["project_path", "composite_png"],
            ),
            "generate_ui": ToolContract(
                name="generate_ui",
                handler=_prod_generate_ui,
                description="Generates pixel art UI and HUD components, inventory grids, dialogue boxes, and mockups",
                output_keys=["project_path", "element_id"],
            ),
            "render_material": ToolContract(
                name="render_material",
                handler=_prod_render_material,
                description="Renders procedural pixel art materials (spheres, bevels, or recolored sprites)",
                output_keys=["project_path", "material"],
            ),
            "generate_top_down_village": ToolContract(
                name="generate_top_down_village",
                handler=_prod_generate_top_down_village,
                description="Generates 32x32 top-down village props, trees, and NPCs with decoupled shadow decals",
                output_keys=["project_path", "asset_type"],
            ),
            "apply_outline": ToolContract(
                name="apply_outline",
                handler=_prod_apply_outline,
                description="Applies outline and cleans stray pixels",
                output_keys=["project_path", "outline_applied"],
            ),
            "validate_asset": ToolContract(
                name="validate_asset",
                handler=_prod_validate_asset,
                description="Runs automated Art QA validation on artifact",
                output_keys=["passed", "critical_errors"],
            ),
            "export_godot_spritesheet": ToolContract(
                name="export_godot_spritesheet",
                handler=_prod_export_godot_spritesheet,
                description="Exports packed spritesheet and Godot 4 SpriteFrames",
                output_keys=["sheet_png", "tres_file", "exported"],
            ),
            "export_pixilart_project": ToolContract(
                name="export_pixilart_project",
                handler=_prod_export_pixilart_project,
                description="Exports native Pixilart .pixil JSON project",
                output_keys=["saved_path", "exported"],
            ),
        }

    def dispatch(self, tool_name: str, params: Dict[str, Any], workspace: Path) -> Dict[str, Any]:
        contract = self.contracts.get(tool_name)
        if not contract:
            raise ToolExecutionError(
                f"Production tool '{tool_name}' is not registered. Registered tools: {list(self.contracts.keys())}"
            )

        contract.validate_inputs(params)
        try:
            result = contract.handler(params, workspace)
            contract.validate_outputs(result)
            return result
        except Exception as ex:
            raise ToolExecutionError(f"Error executing production tool '{tool_name}': {ex}") from ex


class MockToolDispatcher(BaseToolDispatcher):
    """Simulated mock dispatcher strictly for unit testing without filesystem side effects."""

    def dispatch(self, tool_name: str, params: Dict[str, Any], workspace: Path) -> Dict[str, Any]:
        if tool_name == "generate_character":
            return {"project_path": "mock_char.aseprite", "character_id": params.get("character_id", "hero"), "frames": 2, "qa_passed": True}
        elif tool_name == "apply_outline":
            return {"project_path": "mock_char.aseprite", "outline_applied": True, "mode": params.get("mode", "colored"), "qa_passed": True}
        elif tool_name == "validate_asset":
            return {"passed": True, "critical_errors": [], "warnings": [], "ready_for_export": True}
        elif tool_name == "export_godot_spritesheet":
            return {"sheet_png": "mock_sheet.png", "tres_file": "mock.tres", "exported": True}
        elif tool_name == "export_pixilart_project":
            return {"saved_path": "mock.pixil", "format": "pixil", "exported": True}
        elif tool_name == "generate_spell":
            return {"project_path": "mock_spell.aseprite", "spell_id": params.get("spell_id", "spell_fx"), "exported": True}
        elif tool_name == "generate_ui":
            return {"project_path": "mock_ui.aseprite", "element_id": params.get("element_id", "ui_element"), "exported": True}
        elif tool_name == "render_material":
            return {"project_path": "mock_mat.png", "material": params.get("material", "gold"), "exported": True}
        elif tool_name == "generate_top_down_village":
            return {"project_path": "mock_prop.png", "asset_type": params.get("asset_type", "water_well"), "exported": True}
        return {"status": "ok", "qa_passed": True}
