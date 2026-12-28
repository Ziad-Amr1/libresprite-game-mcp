# LibreSprite Game Asset MCP Server 🎮🎨

A Python **Model Context Protocol (MCP)** server engineered for game developers and pixel artists to generate, animate, inspect, validate, and export 2D game assets with **LibreSprite** and **Godot 4.x**. It supports both a headless batch pipeline and an optional hardened live GUI bridge.

## Features

- **Layered animated characters**: procedural characters (16x16, 32x32, 64x64) with Idle, Walk, Attack and Hurt tags; native `.aseprite` projects; palette quantization; structured blueprints and learning-layer guidance.
- **Autotile tilesets**: 47-blob, 16-wang, and 4×3 terrain sheets with coordinate metadata, Godot 4 TileSet export, and reproducible output using a configurable seed.
- **Game items, VFX, UI, backgrounds & animated props**: weapons, shields, potions, torches, coins, chests, spells, HUDs, parallax backgrounds, and retro game logos.
- **Exporters**: PNG sprite sheets and JSON metadata, Godot 4 `SpriteFrames` & `TileSet` resources, Pixilart `.pixil`, and animated GIF previews.
- **Built-in palettes**: PICO-8, Game Boy, DawnBringer 16/32, Endesga 32, Sweetie 16, Cyberpunk and Monochrome.
- **Dual execution modes**: LibreSprite CLI for headless exports, plus an opt-in authenticated loopback HTTP bridge for safe, explicit GUI commands.

## Studio Documentation

- **[Initial Audit](docs/audit/INITIAL_AUDIT.md)**: Repository code audit, architectural evaluation, security risks, visual quality findings, and testing gaps.
- **[Pixel Art Bible](docs/art-bible/PIXEL_ART_BIBLE.md)**: Technical pixel art principles (pixel clusters, line hygiene, hue shifting, outlines, dithering discipline, character proportions, animation principles, 47-blob autotiling).
- **[AI Art Team Architecture](docs/architecture/AI_ART_TEAM.md)**: Centralized orchestrator workflow, specialist role contracts, and concurrency safeguards.
- **[Asset Specification](docs/architecture/ASSET_SPECIFICATION.md)**: Structured Pydantic schemas for Project Art Profiles, Character Blueprints, Tileset Specs, and Item Specs.
- **[Production Workflow](docs/workflows/AI_ASSET_WORKFLOW.md)**: Standard 10-step asset production lifecycle from game brief to engine import and approval.
- **[Technical Roadmap](docs/roadmap/TECHNICAL_ROADMAP.md)**: Phased development plan from Phase 0 to Phase 4.

## Requirements

- Python **3.12 or later** (the supported and CI-tested interpreter floor for this release).
- LibreSprite is optional for Python-native generation and exports, but required for CLI-specific packing options and the live GUI bridge.
- The package currently uses the MCP Python SDK 1.x FastMCP API and pins the SDK below 2.0 until a dedicated migration is implemented.

The `aseprite` dependency is the `aseprite-py` file-format library (not the Aseprite CLI wrapper); this project targets its 0.1.1 API and requires Python 3.12+.

## Installation

Install from the repository root:
```bash
python -m pip install -e .
```

For development and tests:

```bash
python -m pip install -e ".[dev]"
python -m pytest -q
```

Set `LIBRESPRITE_EXE` when LibreSprite is not available on PATH or installed in a standard location. Set `LIBRESPRITE_ASSETS_DIR` to choose a stable output directory; otherwise assets are written to `./game_assets` under the server's working directory.

## MCP client configuration

Example for Windows:

```json
{
  "mcpServers": {
    "libresprite-game": {
      "command": "python",
      "args": ["-m", "libresprite_game_mcp.server"]
    }
  }
}
```

Alternatively, use the installed `libresprite-game-mcp` console command.

## Available tools

| Tool | Purpose |
|---|---|
| `get_libresprite_status` | Check the CLI installation and live bridge connection. |
| `install_bridge_script` | Install/update the LibreSprite GUI bridge script. |
| `list_game_palettes` | List built-in palettes. |
| `create_character_sprite` | Generate a layered character facing down, up, left or right, with optional PNG/JSON, GIF and Godot exports. |
| `create_character_from_blueprint` | Generate a character from a structured `CharacterBlueprint` & `ArtProfile` with learning-layer guidance. |
| `create_autotile_tileset` | Generate a deterministic terrain sheet (`autotile_4x3`, `blob_47`, `wang_16`) and tile metadata. |
| `create_game_item` | Generate swords, weapons, shields, potions, consumables, animated torches, coins, gems, chests, and props. |
| `create_spell_effect` | Generate animated projectiles, impacts, AoE runes, and shield auras. |
| `create_game_title_logo` | Generate retro pixel-art game titles and banners. |
| `export_asset_sprite_sheet` | Export an existing `.ase` or `.aseprite` file to an atlas. |
| `export_pixilart_file` | Export an `.ase`/`.aseprite` file to Pixilart `.pixil` format. |
| `preview_generated_asset` | Return a PNG from the default assets folder as an inline MCP image. |
| `live_get_sprite_info` | Inspect the active GUI document. |
| `live_get_canvas_preview` | Capture the active canvas as PNG data and metadata. |
| `live_get_canvas_preview_image` | Return the active canvas as an inline MCP image. |
| `live_create_canvas` | Create a new canvas in the GUI. |
| `live_save_active_sprite` | Save the active document to its existing path. |

The deprecated `live_execute_js` tool remains visible for compatibility but is intentionally disabled. Use the explicit `live_*` tools instead. Arbitrary JavaScript execution is not supported by the bridge.

## Live GUI bridge

1. Start the MCP server.
2. Run `install_bridge_script` once.
3. Open LibreSprite.
4. Select **File → Scripts → libresprite_mcp_bridge.js**.
5. If LibreSprite asks for the script's `net.fetch` permission, approve it so the bridge can communicate with the local MCP server.
6. Click **Connect** in the bridge dialog.

The relay binds only to `127.0.0.1` and requires a random per-user token embedded into the installed bridge script. The token is stored in the LibreSprite scripts directory with owner-only permissions where supported and is sent in an `Authorization: Bearer` header rather than the request URL. If the token file is deleted, the next relay check rotates the token; reinstall the bridge script afterward. Commands and results are correlated by unique IDs, so concurrent calls and late responses cannot overwrite each other. The bridge polls again after each response using `setTimeout` when available, with an `app.yield` fallback for older LibreSprite versions; newer builds ignore the yield delay arguments. The bridge accepts an explicit command allowlist; it does not evaluate code sent by an MCP client.

## Generation notes

- Character canvas dimensions must be multiples of 16 and between 16 and 256 pixels.
- The requested character palette is applied to the generated pixels. Pass `palette_name=null` to preserve supplied custom colors.
- Tileset generation produces a 4×3 sheet (a 3×3 perimeter plus an island column) or 47-blob / 16-wang sheets, and accepts a seed from 0 to 4,294,967,295. Metadata explicitly reports `layout`, `columns`, `rows` and `tile_count`. Reusing the same seed and inputs reproduces the same tile sheet. The old `build_autotile_3x3_sheet` name remains as a compatibility alias; new code should use `build_autotile_4x3_sheet`.
- Godot export creates explicit `AtlasTexture` subresources. The generated sheet uses a horizontal layout with one-pixel padding, and the `.tres` file references it as `res://<sheet-name>`. Keep the PNG and `.tres` in the same Godot project directory (or adjust the resource path after export).

## Output structure

A typical character generation produces:

```text
game_assets/
├── hero.aseprite
├── hero_sheet.png
├── hero_sheet.json
├── hero_preview.gif
└── hero_spriteframes.tres
```

## Development quality gates

Regression tests run without a GUI or installed LibreSprite binary. They cover palette application, directional character generation, deterministic tilesets, MCP image previews, Godot atlas references, command correlation/timeouts, path validation and bridge command restrictions. GitHub Actions runs Ruff, a Node.js bridge-polling compatibility harness for LibreSprite 1.2/1.3 APIs, and Python 3.12 tests. A separate CI job downloads the official LibreSprite v1.3 AppImage, verifies its SHA-256 digest and runs a real CLI sprite-sheet export integration test.

## Version and license

This source tree reports version **1.1.1**. Python 3.12 is the minimum supported version for this release and is exercised in CI.

No license file is currently included. Choose and add an explicit license before redistributing or accepting external contributions.
