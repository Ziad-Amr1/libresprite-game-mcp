"""
Unit and integration tests for:
1. Upgraded Tile Maker (47-Blob Autotile, 16-Wang, 3x3, 16x16 & 32x32, Cluster Shading, Godot 4 TileSet export)
2. Game Title & Logo Maker (Pixel typography, 3D drop-shadow extrusion, bevels, banners, multi-layer .aseprite, animated twinkle GIF)
"""

from __future__ import annotations

import json
import tempfile
from pathlib import Path
from PIL import Image
import pytest

from libresprite_game_mcp.generators.tileset_generator import (
    DEFAULT_THEMES,
    TilesetTheme,
    build_autotile_3x3_sheet,
    build_blob47_sheet,
    build_wang16_sheet,
    generate_tileset_suite,
    get_tileset_theme,
)
from libresprite_game_mcp.generators.title_generator import (
    TITLE_THEMES,
    build_game_title_logo,
    generate_title_assets,
    _render_text_mask,
    FONT_5X7,
    FONT_3X5,
)
from libresprite_game_mcp.exporters.game_export import export_godot_tileset
from libresprite_game_mcp.core.dispatcher import ProductionToolDispatcher
from libresprite_game_mcp.models.schemas import TilesetSpec, TitleSpec


class TestTileMaker:
    """Tests for the upgraded environment tileset and autotile generator."""

    def test_blob47_sheet_16x16(self):
        img, meta = build_blob47_sheet(tile_size=16, theme_name="grass_dirt")
        assert img.size == (128, 96)  # 8 cols x 16, 6 rows x 16
        assert meta["system"] == "blob_47"
        assert meta["tile_size"] == 16
        assert meta["columns"] == 8
        assert meta["rows"] == 6
        assert len(meta["tiles"]) == 48

        # First tile (solid center) must have all 8 neighbors active
        tile_0 = meta["tiles"][0]
        assert tile_0["col"] == 0
        assert tile_0["row"] == 0
        assert tile_0["neighbors"]["N"] == 1
        assert tile_0["neighbors"]["S"] == 1
        assert tile_0["neighbors"]["E"] == 1
        assert tile_0["neighbors"]["W"] == 1
        assert "right_side" in tile_0["godot_peering_bits"]
        assert len(tile_0["collision_polygon"]) == 4

    def test_blob47_sheet_32x32(self):
        img, meta = build_blob47_sheet(tile_size=32, theme_name="stone_dungeon")
        assert img.size == (256, 192)  # 8 cols x 32, 6 rows x 32
        assert meta["tile_size"] == 32
        assert len(meta["tiles"]) == 48

    def test_wang16_sheet(self):
        img, meta = build_wang16_sheet(tile_size=16, theme_name="wood_planks")
        assert img.size == (64, 64)  # 4 cols x 16, 4 rows x 16
        assert meta["system"] == "wang_16"
        assert meta["columns"] == 4
        assert meta["rows"] == 4
        assert len(meta["tiles"]) == 16

    def test_autotile_3x3_backward_compatibility(self):
        img, meta = build_autotile_3x3_sheet(tile_size=16, theme_name="sand_desert")
        assert img.size == (64, 48)  # 4 cols x 16, 3 rows x 16
        assert meta["system"] == "autotile_3x3"
        assert meta["columns"] == 4
        assert meta["rows"] == 3
        assert len(meta["tiles"]) == 12

    def test_all_themes_render_without_error(self):
        themes = [
            "grass_dirt", "stone_dungeon", "wood_planks", "sand_desert", "snow_ice", "scifi_metal",
            "radiant_citadel", "abyssal_void", "bioluminescent_deep", "twilight_eclipse", "shadow_catacomb",
            "cozy_meadow", "velvet_cavern", "mossy_slate", "warm_sanctuary", "twilight_dream"
        ]
        for t in themes:
            img, meta = generate_tileset_suite(system="blob_47", tile_size=16, theme_name=t)
            assert img.size == (128, 96)
            assert meta["theme"] == t

    def test_custom_theme_override(self):
        custom = {
            "name": "volcanic",
            "surface_primary": "#ff4500",
            "surface_highlight": "#ffa500",
            "surface_shadow": "#8b0000",
            "base_primary": "#2f2f2f",
            "base_shadow": "#1a1a1a",
            "outline": "#000000",
        }
        img, meta = generate_tileset_suite(
            system="wang_16",
            tile_size=16,
            theme_name="volcanic",
            custom_theme=custom,
        )
        assert meta["theme"] == "volcanic"
        assert img.size == (64, 64)

    def test_godot_tileset_export(self):
        img, meta = build_blob47_sheet(tile_size=16, theme_name="grass_dirt")
        with tempfile.TemporaryDirectory() as tmpdir:
            tres_file = Path(tmpdir) / "test_tileset.tres"
            result_path = export_godot_tileset(
                tileset_meta=meta,
                sheet_texture_res_path="res://test_tileset.png",
                output_tres_path=tres_file,
                terrain_name="grass_dirt",
            )
            assert result_path.exists()
            content = result_path.read_text(encoding="utf-8")
            assert '[gd_resource type="TileSet"' in content
            assert 'TileSetAtlasSource' in content
            assert 'texture_region_size = Vector2i(16, 16)' in content
            assert 'terrain_set_0/terrain_0/name = "grass_dirt"' in content
            assert 'physics_layer_0/polygon_0/points = PackedVector2Array(' in content
            assert 'terrains_peering_bit/right_side = 0' in content

    def test_dispatcher_generate_tileset(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            dispatcher = ProductionToolDispatcher()
            res = dispatcher.dispatch(
                "generate_tileset",
                {
                    "tileset_id": "dungeon_blob",
                    "system": "blob_47",
                    "tile_size": 16,
                    "theme_name": "stone_dungeon",
                    "export_godot": True,
                },
                workspace=Path(tmpdir),
            )
            assert Path(res["project_path"]).exists()
            assert Path(res["metadata_path"]).exists()
            assert "godot_tres" in res
            assert Path(res["godot_tres"]).exists()
            assert res["total_tiles"] == 48


class TestTitleMaker:
    """Tests for the Game Title and Logo Maker."""

    def test_font_mask_rendering(self):
        coords, w, h = _render_text_mask("TEST", FONT_5X7, scale=1, char_spacing=1)
        assert w > 0
        assert h == 7
        assert len(coords) > 0

        # Subtitle font
        sub_coords, sw, sh = _render_text_mask("SUB", FONT_3X5, scale=1, char_spacing=1)
        assert sw > 0
        assert sh == 5

    def test_title_themes_rendering(self):
        themes = [
            "fantasy_gold", "cyberpunk_neon", "eldritch_gothic", "arcade_fire", "steel_chrome",
            "radiant_light", "abyssal_dark", "dual_eclipse", "lunar_twilight"
        ]
        for theme in themes:
            proj, meta = build_game_title_logo(
                title_text="HERO",
                subtitle="LEGEND",
                theme_name=theme,
                scale=2,
            )
            assert proj.width > 0
            assert proj.height > 0
            assert meta["frames"] == 3
            assert "Title_Face" in meta["layers"]
            assert "Ribbon_Banner" in meta["layers"]
            assert "Title_3D_Shadow" in meta["layers"]
            assert "Highlights_Glints" in meta["layers"]

    def test_dark_and_light_props(self):
        from libresprite_game_mcp.generators.item_generator import (
            build_animated_radiant_lantern,
            build_animated_shadow_orb,
        )
        lantern = build_animated_radiant_lantern(size=16)
        assert len(lantern.sprite.frames) == 4
        assert "Radiant_Lantern" in lantern.layers

        orb = build_animated_shadow_orb(size=16)
        assert len(orb.sprite.frames) == 4
        assert "Shadow_Orb" in orb.layers

    def test_generate_title_assets(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            res = generate_title_assets(
                title_text="VALKYRIE",
                subtitle="CHRONICLES",
                theme_name="fantasy_gold",
                scale=2,
                extrusion_depth=4,
                output_dir=tmpdir,
                file_prefix="valkyrie_logo",
            )
            assert Path(res["aseprite_path"]).exists()
            assert Path(res["png_path"]).exists()
            assert Path(res["gif_path"]).exists()
            assert Path(res["aseprite_path"]).stat().st_size > 0
            assert Path(res["png_path"]).stat().st_size > 0
            assert Path(res["gif_path"]).stat().st_size > 0

    def test_dispatcher_generate_title(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            dispatcher = ProductionToolDispatcher()
            res = dispatcher.dispatch(
                "generate_title",
                {
                    "title_id": "cyber_title",
                    "text": "NEO CITY",
                    "subtitle": "2088",
                    "theme": "cyberpunk_neon",
                    "scale": 2,
                },
                workspace=Path(tmpdir),
            )
            assert Path(res["project_path"]).exists()
            assert Path(res["png_path"]).exists()
            assert Path(res["gif_path"]).exists()

    def test_schemas_validation(self):
        t_spec = TilesetSpec(
            tileset_id="grass_set",
            name="Grass Set",
            tile_size=16,
            system="blob_47",
            theme_name="grass_dirt",
            export_godot=True,
        )
        assert t_spec.system == "blob_47"
        assert t_spec.export_godot is True

        title_spec = TitleSpec(
            title_id="main_title",
            text="CHRONICLES",
            subtitle="OF ARCADIA",
            theme="fantasy_gold",
            scale=3,
        )
        assert title_spec.title_id == "main_title"
        assert title_spec.scale == 3
