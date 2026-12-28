# Changelog

All notable changes to the **LibreSprite Game MCP Server** will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [1.0.1] - 2026-11-27

### Fixed
- **Pillow 12/14 Deprecations**: Migrated all calls from deprecated `Image.getdata()` to `get_flattened_data()` in `terrain_texture_generator.py` and across test suites (`test_terrain_texture_generator.py`, `test_top_down_generator.py`, `test_validation_asset_generator.py`), preventing breakage with Pillow 14+.
- **Circular Import**: Resolved circular dependency between `libresprite_game_mcp.core.dispatcher` and `libresprite_game_mcp.qa.validator` by making `AssetValidator` import localized inside the tool handler.
- **Orphan Layers**: Fixed generator loop in `scripts/generate_game_assets.py` that created an extra composite `Layer 1` on `goblin_rogue.aseprite` and `arcane_mage.aseprite`. Both character projects now maintain the standard 4-layer structure (`Shadow`, `Body`, `Clothes`, `Gear`) with zero orphan layers.
- **Alpha Hygiene on Props**: Fixed coin ground shadow in `item_generator.py` using semi-transparent alpha (`a=60`); replaced with binary alpha `#140c1c` to meet retro game engine QA compliance.
- **Asset Manifest**: Regenerated all portfolio assets in `game_assets/` and updated `MANIFEST.json` with 100% QA pass rate across all 14 portfolio items.
- **Git Ignore**: Added `test_output/` to `.gitignore`.

---

## [1.0.0] - 2026-11-25

### Added
- **Multi-Layered Animated Characters**: Procedural generation of 2D characters with standard animation tags (`idle`, `walk`, `attack`, `hurt`) and clean layer structure (`Shadow`, `Body`, `Clothes`, `Gear`).
- **Godot 4.x Native Integration**: Fully conforming Godot 4 `.tres` (`SpriteFrames`) generator with `[sub_resource type="AtlasTexture"]` declarations, exact `Rect2` regions, and dynamic frame duration calculation.
- **Automated Art QA Validation Engine**: `AssetValidator` module enforcing palette compliance, binary alpha hygiene (zero translucent pixels), canvas dimension checks, and anchor-relative foot baseline alignment.
- **Autotile 3x3 Tilesets**: Dual-pass generator for corners, edges, centers, and islands across `grass_dirt`, `stone_dungeon`, and `wood_planks`.
- **Retro Palettes**: Built-in palettes including PICO-8, Game Boy Classic/Pocket, DawnBringer 16/32, and Endesga 32.
- **DAG Workflow Execution Engine**: Deterministic `WorkflowEngine` supporting step-output binding, cycle detection, and fail-halt policies.
- **AI Learning & Experience Layer**: SQLite WAL-backed telemetry tracking task runs, feedback provenance, and idempotency controls.
- **Governance System**: Strict `DRAFT → SANDBOX → HUMAN APPROVAL` lifecycle for skills, with immutable approved skill versions.
- **Hardened HTTP Relay Bridge**: Local session authentication token (`X-MCP-Token` / JSON body), strict allowlist command dispatcher with own-property checks, and 5MB payload limit.
- **Filesystem Security**: `WorkspacePolicy` enforcing path containment and preventing path traversal escapes.
