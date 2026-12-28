"""
Production generator script for the entire 2D Spells & Visual Effects (VFX) Suite.
Generates:
- 4 Projectile Spells (.aseprite, .gif, _sheet.png, .tres Godot 4 SpriteFrames)
- 4 Impact & Hit Spark Effects (.aseprite, .gif, _sheet.png, .tres Godot 4 SpriteFrames)
- 2 Ground AoE Runes (.aseprite, .gif, _sheet.png, .tres Godot 4 SpriteFrames)
- 2 Shields & Auras (.aseprite, .gif, _sheet.png, .tres Godot 4 SpriteFrames)
- Master Spells Manifest JSON
- Showcase Presentation Montage (1x and 2x PNG)
"""

import json
from pathlib import Path
from PIL import Image, ImageDraw

from libresprite_game_mcp.core.aseprite_file import AsepriteProject
from libresprite_game_mcp.core.palettes import hex_to_rgba
from libresprite_game_mcp.exporters.game_export import (
    export_animated_gif,
    export_sprite_sheet_native,
    export_godot_spriteframes,
)
from libresprite_game_mcp.generators.vfx_generator import (
    build_animated_projectile,
    build_animated_impact,
    build_animated_aoe_rune,
    build_animated_shield_aura,
)

spells_dir = Path("game_assets/spells")
spells_dir.mkdir(parents=True, exist_ok=True)

print("Starting generation of 2D Spells & VFX Suite...")

spells_manifest = {
    "projectiles": [],
    "impacts": [],
    "aoe_runes": [],
    "auras": [],
}

all_configs = [
    # Projectiles
    ("projectiles", "spell_radiant_sunbolt", "Radiant Sunbolt", "projectile", lambda: build_animated_projectile("radiant_sunbolt", 32), 10.0),
    ("projectiles", "spell_void_orb", "Abyssal Void Orb", "projectile", lambda: build_animated_projectile("void_orb", 32), 10.0),
    ("projectiles", "spell_arcane_fireball", "Arcane Fireball", "projectile", lambda: build_animated_projectile("arcane_fireball", 32), 10.0),
    ("projectiles", "spell_frost_lance", "Glacial Frost Lance", "projectile", lambda: build_animated_projectile("frost_lance", 32), 10.0),

    # Impacts
    ("impacts", "vfx_radiant_burst", "Radiant Sunburst Impact", "impact", lambda: build_animated_impact("radiant_burst", 32), 12.0),
    ("impacts", "vfx_void_implosion", "Void Gravitational Implosion", "impact", lambda: build_animated_impact("void_implosion", 32), 12.0),
    ("impacts", "vfx_slash_hitspark", "Critical Strike Slash Spark", "impact", lambda: build_animated_impact("slash_hitspark", 32), 14.0),
    ("impacts", "vfx_fire_explosion", "Pyroclastic Detonation", "impact", lambda: build_animated_impact("fire_explosion", 32), 12.0),

    # AoE Runes
    ("aoe_runes", "rune_sanctuary_circle", "Sacred Sanctuary Glyph", "aoe_rune", lambda: build_animated_aoe_rune("sanctuary_circle", 32), 8.0),
    ("aoe_runes", "rune_abyssal_rift", "Abyssal Void Rift", "aoe_rune", lambda: build_animated_aoe_rune("abyssal_rift", 32), 8.0),

    # Auras
    ("auras", "aura_holy_barrier", "Holy Aegis Barrier", "shield_aura", lambda: build_animated_shield_aura("holy_barrier", 32), 8.0),
    ("auras", "aura_shadow_shroud", "Umbral Shadow Shroud", "shield_aura", lambda: build_animated_shield_aura("shadow_shroud", 32), 8.0),
]

for section, asset_id, display_name, category, builder_fn, fps in all_configs:
    proj = builder_fn()
    ase_path = spells_dir / f"{asset_id}.aseprite"
    gif_path = spells_dir / f"{asset_id}.gif"
    sheet_png = spells_dir / f"{asset_id}_sheet.png"
    sheet_json = spells_dir / f"{asset_id}_sheet.json"
    tres_path = spells_dir / f"{asset_id}.tres"

    proj.save(ase_path)
    export_animated_gif(proj, gif_path, scale=4)
    sheet_res = export_sprite_sheet_native(proj, sheet_png, sheet_json)
    export_godot_spriteframes(
        project=proj,
        sheet_texture_res_path=f"res://{sheet_png.name}",
        output_tres_path=tres_path,
        frame_rects=sheet_res["frame_rects"],
        sheet_size=sheet_res["sheet_size"],
        fps=fps,
    )

    spells_manifest[section].append({
        "id": asset_id,
        "name": display_name,
        "category": category,
        "frames": len(proj.sprite.frames),
        "tags": [t["name"] for t in sheet_res["tags"]],
        "aseprite": str(ase_path),
        "gif": str(gif_path),
        "sheet": str(sheet_png),
        "tres": str(tres_path),
    })
    print(f"  [OK] {display_name} -> .aseprite, .gif, _sheet.png, .tres")

# Save Manifest
manifest_file = spells_dir / "spells_manifest.json"
with open(manifest_file, "w", encoding="utf-8") as f:
    json.dump(spells_manifest, f, indent=2)
print("Saved spells manifest to:", manifest_file)

# ==============================================================================
# SHOWCASE PRESENTATION MONTAGE
# ==============================================================================
# 360 x 240 presentation card displaying all 12 spells and effects in rows
montage_w = 360
montage_h = 240
montage = Image.new("RGBA", (montage_w, montage_h), hex_to_rgba("#090d16"))
draw = ImageDraw.Draw(montage)

# Header
draw.rectangle([0, 0, montage_w, 24], fill=hex_to_rgba("#131c2e"))
draw.line([0, 24, montage_w, 24], fill=hex_to_rgba("#2d3748"))
draw.text((10, 6), "LIBRESPRITE 2D SPELLS & VISUAL EFFECTS (VFX)", fill=hex_to_rgba("#f8fafc"))

# Row 1: Projectiles (4 items, 32x32)
y_sec1 = 30
draw.text((10, y_sec1), "MAGICAL PROJECTILES (STEERED VECTORS & TRAILS):", fill=hex_to_rgba("#94a3b8"))
proj_list = [c for c in all_configs if c[0] == "projectiles"]
for idx, (_, asset_id, name, _, builder_fn, _) in enumerate(proj_list):
    proj = builder_fn()
    img = proj.get_all_frame_images()[1]  # frame 1 apex
    sx = 10 + idx * 86
    sy = y_sec1 + 14
    draw.rectangle([sx - 1, sy - 1, sx + 33, sy + 33], fill=hex_to_rgba("#131c2e"), outline=hex_to_rgba("#2d3748"))
    montage.paste(img, (sx + 1, sy + 1), img)
    # Short label
    short_label = name.replace("Radiant ", "").replace("Abyssal ", "").replace("Arcane ", "").replace("Glacial ", "")
    draw.text((sx + 38, sy + 10), short_label, fill=hex_to_rgba("#e2e8f0"))

# Row 2: Impacts (4 items, 32x32)
y_sec2 = 82
draw.text((10, y_sec2), "IMPACTS & BURSTS (NON-LINEAR TIMING & SMOKE HOLES):", fill=hex_to_rgba("#94a3b8"))
impact_list = [c for c in all_configs if c[0] == "impacts"]
for idx, (_, asset_id, name, _, builder_fn, _) in enumerate(impact_list):
    proj = builder_fn()
    img = proj.get_all_frame_images()[2]  # frame 2 shockwave/bloom
    sx = 10 + idx * 86
    sy = y_sec2 + 14
    draw.rectangle([sx - 1, sy - 1, sx + 33, sy + 33], fill=hex_to_rgba("#131c2e"), outline=hex_to_rgba("#2d3748"))
    montage.paste(img, (sx + 1, sy + 1), img)
    short_label = name.replace("Radiant ", "").replace("Void Gravitational ", "").replace("Critical Strike ", "").replace("Pyroclastic ", "")
    draw.text((sx + 38, sy + 10), short_label, fill=hex_to_rgba("#e2e8f0"))

# Row 3: AoE Runes & Shields (4 items, 32x32)
y_sec3 = 134
draw.text((10, y_sec3), "GROUND AOE RUNES & PROTECTIVE AURAS:", fill=hex_to_rgba("#94a3b8"))
aoe_list = [c for c in all_configs if c[0] in ("aoe_runes", "auras")]
for idx, (_, asset_id, name, _, builder_fn, _) in enumerate(aoe_list):
    proj = builder_fn()
    img = proj.get_all_frame_images()[1]
    sx = 10 + idx * 86
    sy = y_sec3 + 14
    draw.rectangle([sx - 1, sy - 1, sx + 33, sy + 33], fill=hex_to_rgba("#131c2e"), outline=hex_to_rgba("#2d3748"))
    montage.paste(img, (sx + 1, sy + 1), img)
    short_label = name.replace("Sacred ", "").replace("Abyssal ", "").replace("Holy ", "").replace("Umbral ", "")
    draw.text((sx + 38, sy + 10), short_label, fill=hex_to_rgba("#e2e8f0"))

# Row 4: Sequence strip of a burst in action (Sunburst frames 0 through 4)
y_sec4 = 186
draw.text((10, y_sec4), "IMPACT SEQUENCE BREAKUP (IGNITE -> APEX -> SHOCKWAVE -> HOLE -> MOTE):", fill=hex_to_rgba("#94a3b8"))
burst_proj = build_animated_impact("radiant_burst", 32)
for f_idx, frame_img in enumerate(burst_proj.get_all_frame_images()):
    sx = 10 + f_idx * 68
    sy = y_sec4 + 14
    draw.rectangle([sx - 1, sy - 1, sx + 33, sy + 33], fill=hex_to_rgba("#131c2e"), outline=hex_to_rgba("#2d3748"))
    montage.paste(frame_img, (sx + 1, sy + 1), frame_img)
    draw.text((sx + 38, sy + 10), f"F{f_idx}", fill=hex_to_rgba("#ffd166"))

showcase_path = spells_dir / "spells_and_vfx_showcase.png"
showcase_2x_path = spells_dir / "spells_and_vfx_showcase_2x.png"
montage.save(showcase_path)

montage_2x = montage.resize((montage_w * 2, montage_h * 2), Image.Resampling.NEAREST)
montage_2x.save(showcase_2x_path)

print("Showcase montage saved to:", showcase_path)
print("Showcase 2x preview saved to:", showcase_2x_path)
print("All spells and effects generated successfully!")
