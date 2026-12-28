"""Regression tests for deterministic generation, exports and the local GUI relay."""
from __future__ import annotations

import json
import threading
import urllib.error
import urllib.request
import time
from pathlib import Path

import pytest
from PIL import Image

from libresprite_game_mcp.bridge.http_relay import RelayRequestHandler, RelayServer, RelayState
import libresprite_game_mcp.bridge.http_relay as relay_module
import libresprite_game_mcp.config as config_module
from libresprite_game_mcp.core.aseprite_file import AsepriteProject
from libresprite_game_mcp.core.palettes import BUILTIN_PALETTES, GamePalette
from libresprite_game_mcp.core.pixel_art_ops import PixelCanvas
from libresprite_game_mcp.exporters.game_export import export_godot_spriteframes, export_sprite_sheet_native
from libresprite_game_mcp.generators.character_generator import (
    CharacterStyle, build_animated_character_project, generate_character_frame,
)
from libresprite_game_mcp.generators.item_generator import (
    build_animated_coin_project, build_animated_torch_project, generate_sword_icon,
)
from libresprite_game_mcp.generators.tileset_generator import (
    build_autotile_3x3_sheet, build_autotile_4x3_sheet,
)
from libresprite_game_mcp.server import create_autotile_tileset, create_character_sprite, export_asset_sprite_sheet
import libresprite_game_mcp.server as server_module


def test_character_uses_requested_palette_and_keeps_animation_tags() -> None:
    style = CharacterStyle(shirt="#ff0000", skin="#00ff00", hair="#123456")
    project = build_animated_character_project(16, 16, style, "pico-8")
    palette_rgb = {
        tuple(int(color[index:index + 2], 16) for index in (1, 3, 5))
        for color in BUILTIN_PALETTES["pico-8"]
    }
    for frame in project.get_all_frame_images():
        pixel_bytes = frame.tobytes()
        for offset in range(0, len(pixel_bytes), 4):
            red, green, blue, alpha = pixel_bytes[offset:offset + 4]
            if alpha:
                assert (red, green, blue) in palette_rgb

    assert [tag.name for tag in project.sprite.tags] == ["idle", "walk", "attack", "hurt"]
    assert len(project.sprite.frames) == 11


def test_character_dimensions_are_validated() -> None:
    with pytest.raises(ValueError, match="multiples of 16"):
        build_animated_character_project(20, 16, palette_name=None)


def test_tileset_generation_is_reproducible() -> None:
    first, first_meta = build_autotile_3x3_sheet(16, "grass_dirt", seed=1234)
    second, second_meta = build_autotile_3x3_sheet(16, "grass_dirt", seed=1234)
    assert first.tobytes() == second.tobytes()
    assert first_meta == second_meta
    assert first_meta["seed"] == 1234


def test_unknown_tileset_theme_fails_loudly() -> None:
    with pytest.raises(ValueError, match="Unknown tileset theme"):
        build_autotile_3x3_sheet(16, "not-a-theme")


def test_native_sheet_and_godot_resource_have_matching_atlas_regions(tmp_path: Path) -> None:
    project = build_animated_character_project(16, 16, palette_name="db16")
    png_path = tmp_path / "hero_sheet.png"
    json_path = tmp_path / "hero_sheet.json"
    tres_path = tmp_path / "hero_spriteframes.tres"
    metadata = export_sprite_sheet_native(project, png_path, json_path, padding=1)
    export_godot_spriteframes(project, "res://hero_sheet.png", tres_path, fps=10, padding=1)

    assert metadata["frames_count"] == 11
    sheet_data = json.loads(json_path.read_text(encoding="utf-8"))
    assert sheet_data["frames"]["frame_000"]["frame"] == {"x": 1, "y": 1, "w": 16, "h": 16}
    resource = tres_path.read_text(encoding="utf-8")
    assert '[sub_resource type="AtlasTexture" id="AtlasTexture_0"]' in resource
    assert 'region = Rect2(1, 1, 16, 16)' in resource
    assert 'SubResource("AtlasTexture_10")' in resource
    assert '"duration": 3.000000' in resource  # 300 ms idle frame at 10 fps
    assert '"duration": 1.200000' in resource  # 120 ms walk frame
    assert '"duration": 1.000000' in resource  # 100 ms attack frame
    assert '"duration": 1.500000' in resource  # 150 ms hurt frame
    assert 'load_steps=13' in resource
    assert resource.count('[sub_resource type="AtlasTexture"') == 11


def test_character_tool_creates_godot_ready_outputs(tmp_path: Path) -> None:
    result = create_character_sprite(
        name="test_hero", width=32, height=32, palette_name="db16",
        export_sheet=False, export_gif=True, export_godot=True, output_dir=str(tmp_path),
    )
    for key in ("aseprite_project", "sheet_png", "sheet_json", "preview_gif", "godot_spriteframes"):
        assert Path(result[key]).is_file()
    loaded = AsepriteProject.load(result["aseprite_project"])
    assert loaded.get_info()["frame_count"] == 11


def test_sword_generation_scales_as_complete_pixels_without_gaps() -> None:
    base = generate_sword_icon(16)
    for size in (32, 48, 64):
        image = generate_sword_icon(size)
        expected = base.resize((size, size), Image.Resampling.NEAREST)
        assert image.size == (size, size)
        assert image.tobytes() == expected.tobytes()
        assert image.getbbox() is not None


def test_character_legs_keep_logical_pixel_scale_at_all_sizes() -> None:
    style = CharacterStyle(pants="#ff0000", pants_shadow="#00ff00")
    pants_colors = {(255, 0, 0), (0, 255, 0)}

    def pants_bounds(size: int, action: str, frame_step: int):
        clothes = generate_character_frame(size, size, style=style, action=action, frame_step=frame_step)["Clothes"]
        source = clothes.load()
        mask = Image.new("L", (size, size), 0)
        target = mask.load()
        for y in range(size):
            for x in range(size):
                pixel = source[x, y]
                if pixel[3] and pixel[:3] in pants_colors:
                    target[x, y] = 255
        return mask.getbbox()

    for action, frame_step in (("idle", 0), ("walk", 0), ("walk", 2), ("attack", 1), ("hurt", 0)):
        base_bounds = pants_bounds(16, action, frame_step)
        assert base_bounds is not None
        x0, y0, x1, y1 = base_bounds
        for size in (32, 48, 64):
            scale = size // 16
            assert pants_bounds(size, action, frame_step) == (
                x0 * scale, y0 * scale, x1 * scale, y1 * scale
            ), f"Leg geometry drifted at {size}px for {action}/{frame_step}"


def test_canonical_tileset_name_and_metadata_match_the_4x3_layout() -> None:
    image, metadata = build_autotile_4x3_sheet(16, "grass_dirt", seed=7)
    legacy_image, legacy_metadata = build_autotile_3x3_sheet(16, "grass_dirt", seed=7)
    assert image.size == (64, 48)
    assert metadata["layout"] == "4x3"
    assert metadata["columns"] == 4 and metadata["rows"] == 3
    assert metadata["tile_count"] == len(metadata["tiles"]) == 12
    assert image.tobytes() == legacy_image.tobytes()
    assert metadata == legacy_metadata


def test_tool_rejects_path_traversal_name(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="name must be"):
        create_autotile_tileset(name="../outside", output_dir=str(tmp_path))


def test_relay_correlates_concurrent_commands() -> None:
    relay = RelayState()
    relay.mark_connected({})
    results = {}

    def send(number: int) -> None:
        results[number] = relay.queue_command(
            {"type": "test", "params": {"number": number}}, timeout=2.0
        )

    workers = [threading.Thread(target=send, args=(1,)), threading.Thread(target=send, args=(2,))]
    for worker in workers:
        worker.start()

    commands = []
    deadline = time.monotonic() + 1.0
    while len(commands) < 2 and time.monotonic() < deadline:
        command = relay.pop_pending_command()
        if command:
            commands.append(command)
        else:
            time.sleep(0.005)

    assert len(commands) == 2
    assert commands[0]["id"] != commands[1]["id"]
    for command in reversed(commands):
        number = command["params"]["number"]
        assert relay.set_command_response({"id": command["id"], "status": "success", "echo": number})

    for worker in workers:
        worker.join(timeout=1.0)
        assert not worker.is_alive()
    assert results[1]["echo"] == 1
    assert results[2]["echo"] == 2


def test_relay_timeout_purges_unpolled_queue_entry() -> None:
    relay = RelayState()
    relay.mark_connected({})
    outcome = {}
    worker = threading.Thread(
        target=lambda: outcome.update(relay.queue_command({"type": "never_polled"}, timeout=0.05))
    )
    worker.start()
    worker.join(timeout=1.0)
    assert not worker.is_alive()
    assert outcome["status"] == "error"
    assert relay._queue.qsize() == 0
    assert relay._commands == {}


def test_relay_ignores_late_response_after_timeout() -> None:
    relay = RelayState()
    relay.mark_connected({})
    outcome = {}
    worker = threading.Thread(
        target=lambda: outcome.update(relay.queue_command({"type": "test"}, timeout=0.05))
    )
    worker.start()

    command = None
    deadline = time.monotonic() + 1.0
    while command is None and time.monotonic() < deadline:
        command = relay.pop_pending_command()
        if command is None:
            time.sleep(0.005)

    assert command is not None
    worker.join(timeout=1.0)
    assert outcome["status"] == "error"
    assert "timed out" in outcome["error"].lower()
    assert relay.set_command_response({"id": command["id"], "status": "success"}) is False


def test_bridge_does_not_expose_arbitrary_eval() -> None:
    bridge_path = Path(__file__).parents[1] / "libresprite_game_mcp" / "bridge" / "libresprite_mcp_bridge.js"
    bridge_source = bridge_path.read_text(encoding="utf-8")
    assert "eval(" not in bridge_source
    assert 'case "get_sprite_info"' in bridge_source
    assert 'case "create_sprite"' in bridge_source


def test_local_origin_allowlist_is_exact() -> None:
    assert RelayRequestHandler._is_allowed_origin(None)
    assert RelayRequestHandler._is_allowed_origin("null")
    assert RelayRequestHandler._is_allowed_origin("http://localhost:5173")
    assert RelayRequestHandler._is_allowed_origin("http://127.0.0.1:3000")
    assert not RelayRequestHandler._is_allowed_origin("http://localhost.attacker.example")
    assert not RelayRequestHandler._is_allowed_origin("https://localhost")


def test_palette_lookup_rejects_unknown_names() -> None:
    with pytest.raises(ValueError, match="Unknown palette"):
        GamePalette.from_name("made-up-palette")



def test_aseprite_project_rejects_negative_and_out_of_range_frame_indexes() -> None:
    project = AsepriteProject(16, 16)
    with pytest.raises(IndexError):
        project.get_frame_image(-1)
    with pytest.raises(IndexError):
        project.set_frame_image(-1, "Body", PixelCanvas(16, 16).image)
    with pytest.raises(IndexError):
        project.get_frame_image(1)


def test_loaded_aseprite_project_restores_animation_tag_index(tmp_path: Path) -> None:
    project = AsepriteProject(16, 16)
    project.add_tag("idle", 0, 0)
    path = project.save(tmp_path / "tagged.aseprite")
    loaded = AsepriteProject.load(path)
    assert loaded.tags == {"idle": (0, 0)}


def test_aseprite_project_rejects_invalid_animation_tag_ranges() -> None:
    project = AsepriteProject(16, 16)
    with pytest.raises(ValueError, match="frame range"):
        project.add_tag("invalid", -1, 0)
    with pytest.raises(ValueError, match="frame range"):
        project.add_tag("invalid", 0, 1)


def test_flood_fill_fills_connected_region_without_touching_other_colors() -> None:
    canvas = PixelCanvas(4, 3, (0, 0, 0, 255))
    canvas.put_pixel(1, 1, (255, 255, 255, 255))
    canvas.put_pixel(2, 1, (255, 255, 255, 255))
    canvas.flood_fill(0, 0, (255, 0, 0, 255))
    assert canvas.get_pixel(0, 0) == (255, 0, 0, 255)
    assert canvas.get_pixel(3, 2) == (255, 0, 0, 255)
    assert canvas.get_pixel(1, 1) == (255, 255, 255, 255)


def test_gpl_palette_rejects_empty_and_out_of_range_channels(tmp_path: Path) -> None:
    empty = tmp_path / "empty.gpl"
    empty.write_text("GIMP Palette\nName: empty\nColumns: 8\n", encoding="utf-8")
    with pytest.raises(ValueError, match="no valid colors"):
        GamePalette.from_gpl_file(empty)

    invalid = tmp_path / "invalid.gpl"
    invalid.write_text("GIMP Palette\nName: invalid\nColumns: 8\n256 0 0 Red\n", encoding="utf-8")
    with pytest.raises(ValueError, match="Invalid GPL color channel"):
        GamePalette.from_gpl_file(invalid)


def test_palette_rejects_empty_color_collection() -> None:
    with pytest.raises(ValueError, match="at least one color"):
        GamePalette("empty", [])


def test_bridge_declares_required_network_permission() -> None:
    bridge_path = Path(__file__).parents[1] / "libresprite_game_mcp" / "bridge" / "libresprite_mcp_bridge.js"
    assert bridge_path.read_text(encoding="utf-8").startswith("///permission net.fetch\n")



def test_relay_rejects_requests_without_session_token_and_protects_opaque_origin(monkeypatch: pytest.MonkeyPatch) -> None:
    relay = RelayServer(port=0, token="t" * 48)
    monkeypatch.setattr(relay_module, "global_relay", relay)
    relay.start()
    address = f"http://127.0.0.1:{relay.server.server_address[1]}"
    try:
        unauthenticated = urllib.request.Request(
            address + "/status",
            headers={"Origin": "null"},
        )
        with pytest.raises(urllib.error.HTTPError) as denied:
            urllib.request.urlopen(unauthenticated, timeout=2)
        assert denied.value.code == 401
        assert denied.value.headers.get("Access-Control-Allow-Origin") is None

        authenticated = urllib.request.Request(
            address + "/status?token=" + ("t" * 48),
            headers={"Origin": "null"},
        )
        with urllib.request.urlopen(authenticated, timeout=2) as response:
            assert response.status == 200
            assert response.headers.get("Access-Control-Allow-Origin") == "null"
            assert json.loads(response.read())["connected"] is False

        post_without_token = urllib.request.Request(
            address + "/poll",
            data=b'{"client_info":{}}',
            headers={"Content-Type": "application/json", "Origin": "null"},
            method="POST",
        )
        with pytest.raises(urllib.error.HTTPError) as denied_post:
            urllib.request.urlopen(post_without_token, timeout=2)
        assert denied_post.value.code == 401
    finally:
        relay.stop()


def test_relay_token_is_persistent_and_created_outside_repository(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    token_dir = tmp_path / "scripts"
    token_dir.mkdir()
    monkeypatch.setattr(config_module, "get_libresprite_scripts_dir", lambda: token_dir)
    first = config_module.get_relay_token()
    second = config_module.get_relay_token()
    assert len(first) >= 40
    assert first == second
    assert (token_dir / ".libresprite-game-mcp-token").is_file()


def test_asset_output_directory_honors_environment_override(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    target = tmp_path / "stable-assets"
    monkeypatch.setenv("LIBRESPRITE_ASSETS_DIR", str(target))
    assert config_module.get_default_assets_dir() == target.resolve()
    assert target.is_dir()


def test_bridge_sends_relay_token_in_authorization_header_and_keeps_polling() -> None:
    bridge_path = Path(__file__).parents[1] / "libresprite_game_mcp" / "bridge" / "libresprite_mcp_bridge.js"
    bridge_source = bridge_path.read_text(encoding="utf-8")
    assert "__MCP_RELAY_TOKEN__" in bridge_source
    assert '"/poll?token="' not in bridge_source
    assert '"/result?token="' not in bridge_source
    assert '"Authorization"' in bridge_source
    assert '"Bearer " + MCP_RELAY_TOKEN' in bridge_source
    assert 'typeof setTimeout === "function"' in bridge_source
    assert 'app.yield("mcp_next_tick", 6)' in bridge_source



def test_python_export_fallback_reports_mode_and_rejects_unsupported_options(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    class MissingCLI:
        def is_available(self) -> bool:
            return False

    monkeypatch.setattr(server_module, "LibreSpriteCLI", MissingCLI)
    source = AsepriteProject(16, 16)
    input_path = source.save(tmp_path / "source.aseprite")

    result = export_asset_sprite_sheet(
        str(input_path),
        sheet_type="horizontal",
        border_padding=2,
        shape_padding=2,
        output_png=str(tmp_path / "sheet.png"),
        output_json=str(tmp_path / "sheet.json"),
    )
    assert result["mode"] == "python_native_fallback"
    assert Path(result["sheet_path"]).is_file()

    with pytest.raises(RuntimeError, match="horizontal 1x"):
        export_asset_sprite_sheet(str(input_path), sheet_type="packed")
    with pytest.raises(RuntimeError, match="separate padding"):
        export_asset_sprite_sheet(str(input_path), sheet_type="horizontal", border_padding=1, shape_padding=2)


def test_status_reports_relay_startup_failure(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(server_module, "ensure_relay_running", lambda: (_ for _ in ()).throw(RuntimeError("port already in use")))
    status = server_module.get_libresprite_status()
    assert status["live_gui_connected"] is False
    assert "port already in use" in status["relay_error"]



def test_set_frame_image_bulk_copy_preserves_visible_alpha_and_clears_transparent_rgb() -> None:
    project = AsepriteProject(2, 1)
    image = Image.new("RGBA", (2, 1))
    image.putpixel((0, 0), (240, 10, 20, 0))
    image.putpixel((1, 0), (20, 40, 60, 128))
    layer = project.sprite.layers[0]
    project.set_frame_image(0, layer.name, image)

    cel = project.sprite.frames[0].cel(layer)
    assert cel is not None and cel.pixels is not None
    assert bytes(cel.pixels.data[:4]) == b"\x00\x00\x00\x00"
    assert tuple(cel.pixels[1, 0]) == (20, 40, 60, 128)



def test_relay_restarts_when_persisted_token_is_rotated(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    token_dir = tmp_path / "scripts"
    token_dir.mkdir()
    monkeypatch.setattr(config_module, "get_libresprite_scripts_dir", lambda: token_dir)
    monkeypatch.setattr(relay_module, "global_relay", RelayServer(port=0))
    relay_module.ensure_relay_running(port=0)
    first_relay = relay_module.global_relay
    first_token = first_relay.token
    try:
        (token_dir / ".libresprite-game-mcp-token").unlink()
        relay_module.ensure_relay_running(port=0)
        assert relay_module.global_relay is not first_relay
        assert relay_module.global_relay.token != first_token
    finally:
        relay_module.global_relay.stop()


def test_relay_accepts_bearer_header_without_query_token(monkeypatch: pytest.MonkeyPatch) -> None:
    relay = RelayServer(port=0, token="h" * 48)
    monkeypatch.setattr(relay_module, "global_relay", relay)
    relay.start()
    address = f"http://127.0.0.1:{relay.server.server_address[1]}/status"
    try:
        request = urllib.request.Request(
            address,
            headers={"Origin": "null", "Authorization": "Bearer " + ("h" * 48)},
        )
        with urllib.request.urlopen(request, timeout=2) as response:
            assert response.status == 200
            assert response.headers.get("Access-Control-Allow-Origin") == "null"
            assert json.loads(response.read())["connected"] is False
    finally:
        relay.stop()


def test_relay_body_limit_allows_large_canvas_previews() -> None:
    assert relay_module.MAX_REQUEST_BYTES >= 32 * 1024 * 1024


def test_main_starts_batch_tools_when_relay_port_is_unavailable(monkeypatch: pytest.MonkeyPatch) -> None:
    called = []
    monkeypatch.setattr(
        server_module, "ensure_relay_running",
        lambda: (_ for _ in ()).throw(RuntimeError("port already in use")),
    )
    monkeypatch.setattr(server_module.mcp, "run", lambda: called.append(True))
    server_module.main()
    assert called == [True]


def test_non_ascii_relay_token_fails_with_actionable_error(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    token_dir = tmp_path / "scripts"
    token_dir.mkdir()
    (token_dir / ".libresprite-game-mcp-token").write_bytes(bytes([255, 254]))
    monkeypatch.setattr(config_module, "get_libresprite_scripts_dir", lambda: token_dir)
    with pytest.raises(RuntimeError, match="not valid ASCII"):
        config_module.get_relay_token()


@pytest.mark.parametrize(
    ("builder", "expected_layer"),
    ((build_animated_torch_project, "Torch"), (build_animated_coin_project, "Coin")),
)
def test_animated_props_do_not_keep_an_empty_default_layer(builder, expected_layer: str) -> None:
    project = builder(32)
    assert [layer.name for layer in project.sprite.layers] == [expected_layer]
    assert project.sprite.frames[0].cel(project.sprite.layers[0]) is not None


def test_loaded_project_appends_instead_of_reusing_frame_zero(tmp_path: Path) -> None:
    project = AsepriteProject(16, 16)
    image = Image.new("RGBA", (16, 16), (255, 0, 0, 255))
    project.add_animation_frame(layer_images={"Body": image})
    loaded = AsepriteProject.load(project.save(tmp_path / "loaded.aseprite"))
    loaded.add_animation_frame(layer_images={"Body": image})
    assert len(loaded.sprite.frames) == 2


def test_godot_exporter_uses_typed_default_tag_when_project_has_no_tags(tmp_path: Path) -> None:
    project = AsepriteProject(16, 16)
    project.add_animation_frame(layer_images={"Body": Image.new("RGBA", (16, 16), (10, 20, 30, 255))})
    resource_path = tmp_path / "untagged_spriteframes.tres"
    export_godot_spriteframes(project, "res://untagged_sheet.png", resource_path, fps=10, padding=1)
    resource = resource_path.read_text(encoding="utf-8")
    assert '"name": &"default"' in resource
    assert 'SubResource("AtlasTexture_0")' in resource
