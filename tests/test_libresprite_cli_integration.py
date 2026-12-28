"""Real LibreSprite CLI integration test; skipped in the unit-test job."""
from __future__ import annotations

import os
from pathlib import Path

import pytest
from PIL import Image

from libresprite_game_mcp.core.aseprite_file import AsepriteProject
from libresprite_game_mcp.core.cli_runner import LibreSpriteCLI

@pytest.mark.skipif(not os.environ.get("LIBRESPRITE_EXE"), reason="LIBRESPRITE_EXE is not configured")
def test_real_libresprite_cli_exports_a_sprite_sheet(tmp_path: Path) -> None:
    project = AsepriteProject(16, 16)
    project.add_animation_frame(
        layer_images={"Layer 1": Image.new("RGBA", (16, 16), (220, 80, 40, 255))}
    )
    source = project.save(tmp_path / "cli_smoke.aseprite")
    sheet = tmp_path / "cli_smoke.png"
    metadata = tmp_path / "cli_smoke.json"

    cli = LibreSpriteCLI()
    assert cli.get_version()
    result = cli.export_sprite_sheet(
        input_file=source, sheet_png=sheet, data_json=metadata,
        sheet_type="horizontal", border_padding=1, shape_padding=1,
    )
    assert result["mode"] == "libresprite_cli"
    assert sheet.is_file() and sheet.stat().st_size > 0
    assert metadata.is_file() and metadata.stat().st_size > 0
