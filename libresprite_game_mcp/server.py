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
from typing import Dict, Optional

from mcp.server.fastmcp import FastMCP
from mcp.server.fastmcp.utilities.types import Image as MCPImage

from libresprite_game_mcp.config import (
    get_libresprite_scripts_dir,
    get_default_assets_dir,
    get_relay_token,
)
from libresprite_game_mcp.core.palettes import list_builtin_palettes
from libresprite_game_mcp.core.aseprite_file import AsepriteProject
from libresprite_game_mcp.core.cli_runner import LibreSpriteCLI
from libresprite_game_mcp.generators.character_generator import (
    CharacterStyle,
    build_animated_character_project,
)
from libresprite_game_mcp.generators.tileset_generator import build_autotile_4x3_sheet
from libresprite_game_mcp.generators.item_generator import (
    generate_sword_icon,
    generate_potion_icon,
    build_animated_torch_project,
    build_animated_coin_project,
)
from libresprite_game_mcp.exporters.game_export import (
    export_sprite_sheet_native,
    export_godot_spriteframes,
    export_animated_gif,
)
from libresprite_game_mcp.bridge.http_relay import state, ensure_relay_running

logger = logging.getLogger(__name__)

mcp = FastMCP("LibreSprite-Game-MCP", dependencies=["pillow", "aseprite", "mcp"])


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
    output_dir: Optional[str] = None,
) -> Dict:
    """Generate a deterministic 4x3 autotile sheet and coordinate metadata."""
    name = _validate_asset_name(name)
    _validate_int(tile_size, "tile_size", 8, 128)
    _validate_int(seed, "seed", 0, 2**32 - 1)
    out_dir = _output_dir(output_dir)

    sheet_image, metadata = build_autotile_4x3_sheet(tile_size, theme, seed)
    png_path = out_dir / f"{name}.png"
    json_path = out_dir / f"{name}.json"
    sheet_image.save(png_path)
    import json
    json_path.write_text(json.dumps(metadata, indent=2), encoding="utf-8")

    return {
        "tileset_name": name,
        "theme": theme,
        "tile_size": tile_size,
        "seed": seed,
        "sheet_png": str(png_path),
        "metadata_json": str(json_path),
        "layout": metadata["layout"],
        "columns": metadata["columns"],
        "rows": metadata["rows"],
        "tile_count": metadata["tile_count"],
        "total_tiles": len(metadata["tiles"]),
    }


@mcp.tool()
def create_game_item(
    item_type: str = "sword",
    name: str = "item",
    size: int = 16,
    potion_variant: str = "health",
    export_gif: bool = True,
    output_dir: Optional[str] = None,
) -> Dict:
    """Generate a supported RPG item or animated prop."""
    name = _validate_asset_name(name)
    _validate_int(size, "size", 16, 256)
    if size % 16:
        raise ValueError("size must be a multiple of 16.")
    if item_type not in {"sword", "potion", "torch", "coin"}:
        raise ValueError("item_type must be sword, potion, torch or coin.")
    if potion_variant not in {"health", "mana", "stamina", "elixir"}:
        raise ValueError("potion_variant must be health, mana, stamina or elixir.")

    out_dir = _output_dir(output_dir)
    result = {"item_type": item_type, "size": f"{size}x{size}"}

    if item_type == "sword":
        path = out_dir / f"{name}.png"
        generate_sword_icon(size).save(path)
        result["image_png"] = str(path)
    elif item_type == "potion":
        path = out_dir / f"{name}_{potion_variant}.png"
        generate_potion_icon(size, potion_variant).save(path)
        result.update({"image_png": str(path), "variant": potion_variant})
    else:
        project = (
            build_animated_torch_project(size)
            if item_type == "torch"
            else build_animated_coin_project(size)
        )
        ase_path = out_dir / f"{name}.aseprite"
        project.save(ase_path)
        result["aseprite_project"] = str(ase_path)
        if export_gif:
            gif_path = out_dir / f"{name}.gif"
            export_animated_gif(project, gif_path, scale=4)
            result["preview_gif"] = str(gif_path)

    return result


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
def live_execute_js(code: str) -> Dict:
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


def main() -> None:
    try:
        ensure_relay_running()
    except (RuntimeError, OSError) as exc:
        logger.warning("Live GUI relay unavailable; starting batch MCP tools anyway: %s", exc)
    mcp.run()


if __name__ == "__main__":
    main()
