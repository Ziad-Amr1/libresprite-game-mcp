"""Tests for image previews, direction support and safe export defaults."""
from __future__ import annotations

import base64
from pathlib import Path

import pytest
from PIL import Image

import libresprite_game_mcp.server as server_module
from libresprite_game_mcp.generators.character_generator import (
    CharacterStyle,
    build_animated_character_project,
    generate_character_frame,
)

@pytest.mark.parametrize("direction", ["down", "up", "left", "right"])
def test_character_builder_accepts_all_directions(direction: str) -> None:
    project = build_animated_character_project(16, 16, palette_name=None, direction=direction)
    assert len(project.sprite.frames) == 11
    frame = generate_character_frame(16, 16, CharacterStyle(), direction=direction)
    assert set(frame) == {"Shadow", "Body", "Clothes", "Gear"}

def test_character_builder_rejects_unknown_direction() -> None:
    with pytest.raises(ValueError, match="direction must be"):
        build_animated_character_project(16, 16, direction="diagonal")

def test_character_tool_exposes_direction(tmp_path: Path) -> None:
    result = server_module.create_character_sprite(
        name="facing_left", palette_name=None, direction="left",
        export_sheet=False, export_gif=False, output_dir=str(tmp_path),
    )
    assert result["direction"] == "left"

def test_export_tool_defaults_to_native_fallback_compatible_layout(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    class MissingCLI:
        def is_available(self) -> bool:
            return False

    monkeypatch.setattr(server_module, "LibreSpriteCLI", MissingCLI)
    from libresprite_game_mcp.core.aseprite_file import AsepriteProject
    source = AsepriteProject(16, 16)
    input_path = source.save(tmp_path / "default.aseprite")
    result = server_module.export_asset_sprite_sheet(
        str(input_path), output_png=str(tmp_path / "default.png"),
        output_json=str(tmp_path / "default.json"),
    )
    assert result["mode"] == "python_native_fallback"
    assert Path(result["sheet_path"]).is_file()

def test_preview_generated_asset_returns_mcp_image_and_blocks_traversal(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from mcp.server.fastmcp.utilities.types import Image as MCPImage
    assets = tmp_path / "assets"
    assets.mkdir()
    Image.new("RGBA", (2, 2), (20, 30, 40, 255)).save(assets / "preview.png")
    monkeypatch.setattr(server_module, "get_default_assets_dir", lambda: assets)
    result = server_module.preview_generated_asset("preview.png")
    assert isinstance(result, MCPImage)
    image_content = result.to_image_content()
    assert image_content.mimeType == "image/png"
    assert base64.b64decode(image_content.data).startswith(bytes([137, 80, 78, 71, 13, 10, 26, 10]))
    with pytest.raises(ValueError, match="simple PNG filename"):
        server_module.preview_generated_asset("../secret.png")
    with pytest.raises(ValueError, match="Only PNG"):
        server_module.preview_generated_asset("preview.gif")

def test_live_canvas_preview_returns_actual_mcp_image(monkeypatch: pytest.MonkeyPatch) -> None:
    from mcp.server.fastmcp.utilities.types import Image as MCPImage
    raw_png = bytes([137, 80, 78, 71, 13, 10, 26, 10]) + b"test-png-payload"
    monkeypatch.setattr(
        server_module, "live_get_canvas_preview",
        lambda: {"status": "success", "png_base64": base64.b64encode(raw_png).decode("ascii")},
    )
    result = server_module.live_get_canvas_preview_image()
    assert isinstance(result, MCPImage)
    image_content = result.to_image_content()
    assert image_content.mimeType == "image/png"
    assert base64.b64decode(image_content.data) == raw_png

def test_live_canvas_preview_rejects_invalid_base64(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(
        server_module, "live_get_canvas_preview",
        lambda: {"status": "success", "png_base64": "not base64!"},
    )
    with pytest.raises(RuntimeError, match="invalid base64"):
        server_module.live_get_canvas_preview_image()

def test_main_starts_batch_tools_when_relay_token_file_cannot_be_read(monkeypatch: pytest.MonkeyPatch) -> None:
    called = []
    monkeypatch.setattr(
        server_module, "ensure_relay_running",
        lambda: (_ for _ in ()).throw(OSError("permission denied")),
    )
    monkeypatch.setattr(server_module.mcp, "run", lambda: called.append(True))
    server_module.main()
    assert called == [True]
