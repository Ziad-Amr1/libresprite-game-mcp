"""
Production generator script for the entire 2D Items, Drops, Weapons, and Containers Suite.
Generates:
- 12 Animated Pickups & World Drops (.aseprite, .gif, _sheet.png, .tres Godot 4 SpriteFrames)
- 5 Interactive Containers & Breakables (.aseprite, .gif, _sheet.png, .tres Godot 4 SpriteFrames)
- 9 Weapons & Shields (16x16 and 32x32 PNGs)
- 9 Consumables & Food (16x16 PNGs)
- Master Item Atlas Sheet (.png, .json)
- Showcase Presentation Showcase Montage (1x and 2x PNG)
"""

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

from libresprite_game_mcp.core.aseprite_file import AsepriteProject
from libresprite_game_mcp.core.palettes import hex_to_rgba
from libresprite_game_mcp.core.pixel_art_ops import PixelCanvas
from libresprite_game_mcp.exporters.game_export import (
    export_animated_gif,
    export_sprite_sheet_native,
    export_godot_spriteframes,
)
from libresprite_game_mcp.generators.item_generator import (
    build_animated_crystal_shard,
    build_animated_heart_pickup,
    build_animated_key_pickup,
    build_animated_gem_drop,
    build_animated_coin_project,
    build_animated_chest_project,
    build_animated_pot_break_project,
    generate_weapon_icon,
    generate_armor_icon,
    generate_consumable_icon,
    build_animated_radiant_lantern,
    build_animated_shadow_orb,
)

items_dir = Path("game_assets/items")
items_dir.mkdir(parents=True, exist_ok=True)

print("Starting generation of Items, Drops, and Containers Suite...")

all_assets_manifest = {
    "animated_drops": [],
    "containers": [],
    "weapons_and_shields": [],
    "consumables": [],
}

# ==============================================================================
# 1. ANIMATED WORLD DROPS (FLOAT & BOB PICKUPS)
# ==============================================================================

drops_configs = [
    ("drop_radiant_shard", "Radiant Sun Shard", lambda: build_animated_crystal_shard(16, "radiant")),
    ("drop_void_shard", "Void Essence Core", lambda: build_animated_crystal_shard(16, "void")),
    ("drop_arcane_star", "Arcane Spirit Star", lambda: build_animated_crystal_shard(16, "arcane")),
    ("drop_life_seed", "Verdant Life Seed", lambda: build_animated_crystal_shard(16, "life")),
    ("drop_vitality_heart", "Vitality Heart", lambda: build_animated_heart_pickup(16)),
    ("drop_key_golden", "Sanctuary Golden Key", lambda: build_animated_key_pickup(16, "golden")),
    ("drop_key_skeleton", "Catacomb Skeleton Key", lambda: build_animated_key_pickup(16, "skeleton")),
    ("drop_gem_ruby", "Faceted Ruby Gem", lambda: build_animated_gem_drop(16, "ruby")),
    ("drop_gem_emerald", "Faceted Emerald Gem", lambda: build_animated_gem_drop(16, "emerald")),
    ("drop_gem_sapphire", "Faceted Sapphire Gem", lambda: build_animated_gem_drop(16, "sapphire")),
    ("drop_coin_gold", "Spinning Gold Coin", lambda: build_animated_coin_project(16, "gold")),
    ("drop_coin_silver", "Spinning Silver Coin", lambda: build_animated_coin_project(16, "silver")),
]

for asset_id, display_name, builder_fn in drops_configs:
    proj = builder_fn()
    ase_path = items_dir / f"{asset_id}.aseprite"
    gif_path = items_dir / f"{asset_id}.gif"
    sheet_png = items_dir / f"{asset_id}_sheet.png"
    sheet_json = items_dir / f"{asset_id}_sheet.json"
    tres_path = items_dir / f"{asset_id}.tres"

    proj.save(ase_path)
    export_animated_gif(proj, gif_path, scale=4)
    sheet_res = export_sprite_sheet_native(proj, sheet_png, sheet_json)
    export_godot_spriteframes(
        project=proj,
        sheet_texture_res_path=f"res://{sheet_png.name}",
        output_tres_path=tres_path,
        frame_rects=sheet_res["frame_rects"],
        sheet_size=sheet_res["sheet_size"],
        fps=8.0,
    )

    all_assets_manifest["animated_drops"].append({
        "id": asset_id,
        "name": display_name,
        "frames": len(proj.sprite.frames),
        "aseprite": str(ase_path),
        "gif": str(gif_path),
        "sheet": str(sheet_png),
        "tres": str(tres_path),
    })

print(f"Generated {len(drops_configs)} animated world drops.")

# ==============================================================================
# 2. INTERACTIVE CONTAINERS & BREAKABLE PROPS
# ==============================================================================

containers_configs = [
    ("chest_wood_gold", "Adventurer's Oak Chest", lambda: build_animated_chest_project(16, "wood_gold")),
    ("chest_sanctuary_white", "Holy Marble Reliquary", lambda: build_animated_chest_project(16, "sanctuary_white")),
    ("chest_shadow_crypt", "Eldritch Crypt Chest", lambda: build_animated_chest_project(16, "shadow_crypt")),
    ("pot_terracotta", "Clay Terracotta Pot", lambda: build_animated_pot_break_project(16, "terracotta")),
    ("pot_urn_ancient", "Ancient Lapis Urn", lambda: build_animated_pot_break_project(16, "urn_ancient")),
]

for asset_id, display_name, builder_fn in containers_configs:
    proj = builder_fn()
    ase_path = items_dir / f"{asset_id}.aseprite"
    gif_path = items_dir / f"{asset_id}.gif"
    sheet_png = items_dir / f"{asset_id}_sheet.png"
    sheet_json = items_dir / f"{asset_id}_sheet.json"
    tres_path = items_dir / f"{asset_id}.tres"

    proj.save(ase_path)
    export_animated_gif(proj, gif_path, scale=4)
    sheet_res = export_sprite_sheet_native(proj, sheet_png, sheet_json)
    export_godot_spriteframes(
        project=proj,
        sheet_texture_res_path=f"res://{sheet_png.name}",
        output_tres_path=tres_path,
        frame_rects=sheet_res["frame_rects"],
        sheet_size=sheet_res["sheet_size"],
        fps=6.0,
    )

    all_assets_manifest["containers"].append({
        "id": asset_id,
        "name": display_name,
        "tags": [t["name"] for t in sheet_res["tags"]],
        "aseprite": str(ase_path),
        "gif": str(gif_path),
        "sheet": str(sheet_png),
        "tres": str(tres_path),
    })

print(f"Generated {len(containers_configs)} interactive containers & breakables.")

# ==============================================================================
# 3. WEAPONS & SHIELDS (16x16 and 32x32)
# ==============================================================================

weapons_configs = [
    ("weapon_radiant_sword", "Radiant Sunblade", lambda sz: generate_weapon_icon("radiant_sword", sz)),
    ("weapon_void_dagger", "Voidfang Kris", lambda sz: generate_weapon_icon("void_dagger", sz)),
    ("weapon_iron_broadsword", "Knight Broadsword", lambda sz: generate_weapon_icon("iron_broadsword", sz)),
    ("weapon_shadow_scythe", "Abyssal Scythe", lambda sz: generate_weapon_icon("shadow_scythe", sz)),
    ("weapon_starlight_staff", "Starlight Staff", lambda sz: generate_weapon_icon("starlight_staff", sz)),
    ("weapon_hunter_bow", "Yew Hunter Bow", lambda sz: generate_weapon_icon("hunter_bow", sz)),
    ("shield_radiant_aegis", "Radiant Sun Aegis", lambda sz: generate_armor_icon("radiant_shield", sz)),
    ("shield_iron_buckler", "Riveted Iron Buckler", lambda sz: generate_armor_icon("iron_buckler", sz)),
    ("shield_void_barrier", "Void Runebound Barrier", lambda sz: generate_armor_icon("void_barrier", sz)),
]

for asset_id, display_name, builder_fn in weapons_configs:
    img16 = builder_fn(16)
    img32 = builder_fn(32)
    p16 = items_dir / f"{asset_id}_16.png"
    p32 = items_dir / f"{asset_id}_32.png"
    img16.save(p16)
    img32.save(p32)

    all_assets_manifest["weapons_and_shields"].append({
        "id": asset_id,
        "name": display_name,
        "png_16": str(p16),
        "png_32": str(p32),
    })

print(f"Generated {len(weapons_configs)} weapons & shields (16x16 & 32x32).")

# ==============================================================================
# 4. CONSUMABLES & FOOD
# ==============================================================================

consumables_configs = [
    ("potion_health", "Ruby Health Potion", lambda: generate_consumable_icon("health_potion", 16)),
    ("potion_mana", "Cobalt Mana Potion", lambda: generate_consumable_icon("mana_potion", 16)),
    ("potion_stamina", "Emerald Stamina Potion", lambda: generate_consumable_icon("stamina_potion", 16)),
    ("consumable_elixir_dawn", "Elixir of the Sacred Dawn", lambda: generate_consumable_icon("elixir_dawn", 16)),
    ("consumable_void_draught", "Abyssal Void Draught", lambda: generate_consumable_icon("void_draught", 16)),
    ("consumable_cozy_apple", "Cozy Meadow Apple", lambda: generate_consumable_icon("cozy_apple", 16)),
    ("consumable_golden_apple", "Gilded Mythic Apple", lambda: generate_consumable_icon("golden_apple", 16)),
    ("consumable_glow_mushroom", "Velvet Bioluminescent Shroom", lambda: generate_consumable_icon("glow_mushroom", 16)),
    ("consumable_ancient_scroll", "Ancient Sealed Scroll", lambda: generate_consumable_icon("ancient_scroll", 16)),
]

for asset_id, display_name, builder_fn in consumables_configs:
    img = builder_fn()
    png_path = items_dir / f"{asset_id}.png"
    img.save(png_path)

    all_assets_manifest["consumables"].append({
        "id": asset_id,
        "name": display_name,
        "png": str(png_path),
    })

print(f"Generated {len(consumables_configs)} consumables & foods.")

# Write full manifest JSON
manifest_path = items_dir / "items_manifest.json"
with open(manifest_path, "w", encoding="utf-8") as f:
    json.dump(all_assets_manifest, f, indent=2)
print("Saved items manifest to:", manifest_path)

# ==============================================================================
# 5. MASTER SHOWCASE PRESENTATION MONTAGE
# ==============================================================================
# 320 x 200 px presentation card showcasing the entire collection arranged
# in clean organized categorized rows on dark velvet slate.

montage_w = 320
montage_h = 208
montage = Image.new("RGBA", (montage_w, montage_h), hex_to_rgba("#0f172a"))
draw = ImageDraw.Draw(montage)

# Subtle background grid & header banner
draw.rectangle([0, 0, montage_w, 24], fill=hex_to_rgba("#1e293b"))
draw.line([0, 24, montage_w, 24], fill=hex_to_rgba("#334155"))
draw.text((8, 6), "LIBRESPRITE 2D GAME ITEMS & DROPS SUITE", fill=hex_to_rgba("#f8fafc"))

# Section Row 1: World Drops (Pickups)
y_sec1 = 30
draw.text((8, y_sec1), "WORLD PICKUPS & DROPS (FLOAT & BOB):", fill=hex_to_rgba("#94a3b8"))
slot_w = 22
for idx, (asset_id, _, builder_fn) in enumerate(drops_configs):
    proj = builder_fn()
    img = proj.get_all_frame_images()[0]
    sx = 8 + idx * (slot_w + 3)
    sy = y_sec1 + 14
    # Slot background box
    draw.rectangle([sx - 1, sy - 1, sx + 17, sy + 17], fill=hex_to_rgba("#1e293b"), outline=hex_to_rgba("#334155"))
    montage.paste(img, (sx + 1, sy + 1), img)

# Section Row 2: Weapons & Equipment
y_sec2 = 74
draw.text((8, y_sec2), "WEAPONS & ARMOR (RADIANT / DARK / CLASSIC):", fill=hex_to_rgba("#94a3b8"))
for idx, (asset_id, _, builder_fn) in enumerate(weapons_configs):
    img = builder_fn(16)
    sx = 8 + idx * (slot_w + 11)
    sy = y_sec2 + 14
    draw.rectangle([sx - 1, sy - 1, sx + 17, sy + 17], fill=hex_to_rgba("#1e293b"), outline=hex_to_rgba("#334155"))
    montage.paste(img, (sx + 1, sy + 1), img)

# Section Row 3: Consumables & Food
y_sec3 = 118
draw.text((8, y_sec3), "CONSUMABLES, POTIONS & RELICS:", fill=hex_to_rgba("#94a3b8"))
for idx, (asset_id, _, builder_fn) in enumerate(consumables_configs):
    img = builder_fn()
    sx = 8 + idx * (slot_w + 11)
    sy = y_sec3 + 14
    draw.rectangle([sx - 1, sy - 1, sx + 17, sy + 17], fill=hex_to_rgba("#1e293b"), outline=hex_to_rgba("#334155"))
    montage.paste(img, (sx + 1, sy + 1), img)

# Section Row 4: Interactive Containers (Closed & Open/Shatter)
y_sec4 = 162
draw.text((8, y_sec4), "INTERACTIVE CONTAINERS & BREAKABLE PROPS (IDLE & OPEN / BREAK):", fill=hex_to_rgba("#94a3b8"))
cx_offset = 8
for asset_id, _, builder_fn in containers_configs:
    proj = builder_fn()
    frames = proj.get_all_frame_images()
    f_idle = frames[0]
    f_open = frames[-1]
    # Draw idle
    draw.rectangle([cx_offset - 1, y_sec4 + 14 - 1, cx_offset + 17, y_sec4 + 14 + 17], fill=hex_to_rgba("#1e293b"), outline=hex_to_rgba("#334155"))
    montage.paste(f_idle, (cx_offset + 1, y_sec4 + 14 + 1), f_idle)
    cx_offset += 22
    # Draw open / shatter
    draw.rectangle([cx_offset - 1, y_sec4 + 14 - 1, cx_offset + 17, y_sec4 + 14 + 17], fill=hex_to_rgba("#1e293b"), outline=hex_to_rgba("#334155"))
    montage.paste(f_open, (cx_offset + 1, y_sec4 + 14 + 1), f_open)
    cx_offset += 38

showcase_path = items_dir / "items_and_drops_showcase.png"
showcase_2x_path = items_dir / "items_and_drops_showcase_2x.png"
montage.save(showcase_path)

montage_2x = montage.resize((montage_w * 2, montage_h * 2), Image.Resampling.NEAREST)
montage_2x.save(showcase_2x_path)

print("Showcase montage saved at:", showcase_path)
print("Showcase 2x preview saved at:", showcase_2x_path)
print("All items and drops successfully generated!")
