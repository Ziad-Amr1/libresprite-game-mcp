"""
Generate All Production Pixel Art UI and HUD Assets.
Produces:
- Health & Mana Status HUDs (Normal & Critical HP)
- Inventory Window (4x4 modal with item icons and gold counter)
- Action Hotbars (5-slot and 8-slot with cooldown sweeps)
- RPG Dialogue Box (.png, .aseprite, and animated .gif)
- Retro Menu Buttons (Normal, Hover, Pressed state sheets)
- Slot Rarities & States Showcase
- Minimap Radar Compass
- Full In-Game HUD Mockups (320x180 Playable Diorama)
- Master UI Showcase Image (ui_hud_showcase.png)
"""

from __future__ import annotations

import sys
from pathlib import Path
from PIL import Image, ImageDraw

# Ensure workspace root is in sys.path
WORKSPACE_ROOT = Path(__file__).resolve().parent.parent
if str(WORKSPACE_ROOT) not in sys.path:
    sys.path.insert(0, str(WORKSPACE_ROOT))

from libresprite_game_mcp.generators.ui_generator import (
    generate_health_mana_hud,
    generate_ui_slot,
    generate_inventory_grid,
    build_animated_dialogue_box,
    generate_action_hotbar,
    generate_ui_button,
    generate_minimap_compass,
    build_full_game_hud_mockup,
    draw_bitmap_text,
)
from libresprite_game_mcp.exporters.game_export import export_animated_gif
from libresprite_game_mcp.core.palettes import hex_to_rgba


def main():
    out_dir = WORKSPACE_ROOT / "game_assets" / "ui"
    out_dir.mkdir(parents=True, exist_ok=True)
    print(f"--- Generating Game UI & HUD Assets in {out_dir} ---")

    # 1. Health & Mana Status HUD
    hud_normal = generate_health_mana_hud(width=124, height=28, hp_pct=0.88, mp_pct=0.65, level=7)
    hud_normal.save(out_dir / "status_hud_normal.png")
    print("  [UI] Generated status_hud_normal.png")

    hud_crit = generate_health_mana_hud(width=124, height=28, hp_pct=0.18, mp_pct=0.90, level=7)
    hud_crit.save(out_dir / "status_hud_critical.png")
    print("  [UI] Generated status_hud_critical.png")

    # 2. Inventory Grid Window (4x4)
    inv_window = generate_inventory_grid(cols=4, rows=4, slot_size=20, title="INVENTORY", gold_amount=4250)
    inv_window.save(out_dir / "inventory_window.png")
    print("  [UI] Generated inventory_window.png")

    # 3. Action Hotbars
    hotbar_5 = generate_action_hotbar(num_slots=5, slot_size=22, active_slot=1, cooldown_slot=3, cooldown_pct=0.45)
    hotbar_5.save(out_dir / "action_hotbar_5slots.png")
    print("  [UI] Generated action_hotbar_5slots.png")

    # 4. RPG Dialogue Box (.aseprite, .png, animated .gif)
    diag_project, diag_frames = build_animated_dialogue_box(
        width=290,
        height=48,
        speaker="ELDER ARIN",
        text_line1="BEWARE TRAVELER... DEEP IN THE MISTY PINES",
        text_line2="LIES THE RUNIC SEAL OF THE ANCIENT WARDEN.",
    )
    diag_project.save(out_dir / "dialogue_box.aseprite")
    diag_frames[0].save(out_dir / "dialogue_box.png")
    gif_path = out_dir / "dialogue_box_animated.gif"
    export_animated_gif(diag_project, gif_path, scale=2)
    print("  [UI] Generated dialogue_box (.aseprite, .png, .gif)")

    # 5. Retro Menu Buttons (Normal, Hover, Pressed sheets)
    buttons = [("START GAME", "btn_start"), ("OPTIONS", "btn_options"), ("QUIT GAME", "btn_quit")]
    for b_text, b_id in buttons:
        b_norm = generate_ui_button(text=b_text, width=88, height=22, state="normal", theme="gold")
        b_hov = generate_ui_button(text=b_text, width=88, height=22, state="hover", theme="gold")
        b_press = generate_ui_button(text=b_text, width=88, height=22, state="pressed", theme="gold")

        b_norm.save(out_dir / f"{b_id}_normal.png")
        b_hov.save(out_dir / f"{b_id}_hover.png")
        b_press.save(out_dir / f"{b_id}_pressed.png")

        # 3-state vertical strip
        strip = Image.new("RGBA", (88, 22 * 3), (0, 0, 0, 0))
        strip.alpha_composite(b_norm, (0, 0))
        strip.alpha_composite(b_hov, (0, 22))
        strip.alpha_composite(b_press, (0, 44))
        strip.save(out_dir / f"{b_id}_states_strip.png")
        print(f"  [UI] Generated {b_id} button states")

    # 6. Slot Rarities & States Showcase Sheet
    slot_showcase = Image.new("RGBA", (140, 56), hex_to_rgba("#0f172a"))
    d_ss = ImageDraw.Draw(slot_showcase)
    # Row 1: States (Normal, Hover, Selected, Empty)
    states = [("normal", "sword", "legendary"), ("hover", "shield", "rare"), ("selected", "gem", "epic"), ("normal", None, "common")]
    for i, (st, ic, rar) in enumerate(states):
        sl = generate_ui_slot(size=22, state=st, rarity=rar, icon=ic)
        slot_showcase.alpha_composite(sl, (10 + i * 28, 6))

    # Row 2: Rarity Tiers (Common, Rare, Epic, Legendary)
    rarities = [("common", "boots"), ("rare", "fireball"), ("epic", "mana_potion"), ("legendary", "sword")]
    for i, (rar, ic) in enumerate(rarities):
        sl = generate_ui_slot(size=22, state="normal", rarity=rar, icon=ic)
        slot_showcase.alpha_composite(sl, (10 + i * 28, 30))

    slot_showcase.save(out_dir / "slot_states_showcase.png")
    print("  [UI] Generated slot_states_showcase.png")

    # 7. Minimap Radar Compass
    minimap = generate_minimap_compass(size=40)
    minimap.save(out_dir / "minimap_compass.png")
    print("  [UI] Generated minimap_compass.png")

    # 8. Full In-Game HUD Mockups (320x180 Playable Diorama)
    mockup_data = build_full_game_hud_mockup(bg_biome="deep_forest", width=320, height=180)
    mockup_data["composite_gameplay"].save(out_dir / "full_gameplay_hud_mockup.png")
    mockup_data["composite_dialogue"].save(out_dir / "full_dialogue_hud_mockup.png")
    mockup_data["project"].save(out_dir / "full_hud_mockup.aseprite")
    print("  [UI] Generated full in-game HUD mockups (gameplay & dialogue)")

    # 9. Master UI Showcase diorama (640x360)
    showcase = Image.new("RGBA", (640, 360), hex_to_rgba("#020617"))
    d_sh = ImageDraw.Draw(showcase)

    # Grid / background lines
    for y in range(0, 360, 20):
        d_sh.line([(0, y), (639, y)], fill=(15, 23, 42, 100))
    for x in range(0, 640, 20):
        d_sh.line([(x, 0), (x, 359)], fill=(15, 23, 42, 100))

    # Title header banner
    draw_bitmap_text(showcase, "RETRO PIXEL ART UI & HUD SUITE", 16, 12, hex_to_rgba("#fef08a"), font_type="5x7", scale=2, shadow_color=hex_to_rgba("#000000"))
    draw_bitmap_text(showcase, "16-BIT RETRO GAME INTERFACE SYSTEM - GODOT 4 & ASEPRITE READY", 18, 32, hex_to_rgba("#94a3b8"), font_type="3x5", shadow_color=hex_to_rgba("#000000"))

    # Left Column: In-Game Playable Diorama (320x180 scaled 1x or framed)
    diorama_x, diorama_y = 16, 52
    d_sh.rectangle([diorama_x - 2, diorama_y - 2, diorama_x + 321, diorama_y + 181], outline=hex_to_rgba("#eab308"), fill=hex_to_rgba("#0f172a"))
    showcase.alpha_composite(mockup_data["composite_dialogue"], (diorama_x, diorama_y))
    draw_bitmap_text(showcase, "IN-GAME 320X180 HUD MOCKUP DIORAMA", diorama_x + 4, diorama_y + 186, hex_to_rgba("#fde047"), font_type="3x5")

    # Bottom-left: Gameplay HUD (no dialogue) preview
    gp_preview = mockup_data["composite_gameplay"].resize((156, 88), Image.Resampling.NEAREST)
    d_sh.rectangle([14, 250, 14 + 158, 250 + 90], outline=hex_to_rgba("#475569"))
    showcase.alpha_composite(gp_preview, (16, 252))
    draw_bitmap_text(showcase, "ACTIVE GAMEPLAY HUD", 18, 344, hex_to_rgba("#94a3b8"), font_type="3x5")

    # Second small preview: Inventory Window
    inv_x, inv_y = 352, 52
    d_sh.rectangle([inv_x - 2, inv_y - 2, inv_x + inv_window.width + 1, inv_y + inv_window.height + 1], outline=hex_to_rgba("#eab308"), fill=hex_to_rgba("#0f172a"))
    showcase.alpha_composite(inv_window, (inv_x, inv_y))
    draw_bitmap_text(showcase, "INVENTORY MODAL (4X4)", inv_x + 4, inv_y + inv_window.height + 4, hex_to_rgba("#fde047"), font_type="3x5")

    # Status Bars preview (Normal & Critical)
    sb_x, sb_y = 480, 52
    showcase.alpha_composite(hud_normal, (sb_x, sb_y))
    draw_bitmap_text(showcase, "STATUS HUD (NORMAL)", sb_x, sb_y + 32, hex_to_rgba("#94a3b8"), font_type="3x5")

    showcase.alpha_composite(hud_crit, (sb_x, sb_y + 46))
    draw_bitmap_text(showcase, "STATUS HUD (CRITICAL HP)", sb_x, sb_y + 78, hex_to_rgba("#ef4444"), font_type="3x5")

    # Action Hotbar
    hb_x, hb_y = 352, 185
    showcase.alpha_composite(hotbar_5, (hb_x, hb_y))
    draw_bitmap_text(showcase, "ACTION HOTBAR (COOLDOWN SWEEP)", hb_x, hb_y + 32, hex_to_rgba("#fde047"), font_type="3x5")

    # Menu Buttons
    btn_start_sheet = Image.open(out_dir / "btn_start_states_strip.png")
    btn_x, btn_y = 352, 230
    showcase.alpha_composite(btn_start_sheet, (btn_x, btn_y))
    draw_bitmap_text(showcase, "BUTTON STATES (NORMAL/HOVER/PRESSED)", btn_x, btn_y + 70, hex_to_rgba("#94a3b8"), font_type="3x5")

    # Minimap
    mm_sh_x, mm_sh_y = 480, 185
    showcase.alpha_composite(minimap, (mm_sh_x, mm_sh_y))
    draw_bitmap_text(showcase, "RADAR MINIMAP", mm_sh_x, mm_sh_y + 44, hex_to_rgba("#94a3b8"), font_type="3x5")

    # Slot States & Rarities
    sl_sh_x, sl_sh_y = 480, 246
    showcase.alpha_composite(slot_showcase, (sl_sh_x, sl_sh_y))
    draw_bitmap_text(showcase, "SLOT STATES & RARITIES", sl_sh_x, sl_sh_y + 60, hex_to_rgba("#94a3b8"), font_type="3x5")

    master_showcase_path = out_dir / "ui_hud_showcase.png"
    showcase.save(master_showcase_path)
    print(f"  [UI] Saved master UI showcase: {master_showcase_path}")

    print("=== ALL UI AND HUD ASSETS SUCCESSFULLY GENERATED ===")


if __name__ == "__main__":
    main()
