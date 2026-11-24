"""
Generates the Top-Down Village Expansion Asset Suite.
Learned from the Cainos Top-Down Adventure reference standards:
- 32x32 integer tile unit proportions
- Unified warm umber inking (#311512)
- Decoupled soft shadow decal passes (#311512 at ~47% alpha)
- Olive meadow, ochre paths, and slate-blue roof palettes

Outputs to game_assets/village_expansion/:
- Props & Plants (.png with decoupled shadow decals)
- Animated Firepit & Blacksmith NPC (.aseprite, .gif, sprite sheet .png)
- Master Village Diorama (.png composite and multi-layer .aseprite)
- Master Village Showcase Sheet (.png)
"""

from __future__ import annotations

import sys
from pathlib import Path

WORKSPACE_ROOT = Path(__file__).resolve().parent.parent
if str(WORKSPACE_ROOT) not in sys.path:
    sys.path.insert(0, str(WORKSPACE_ROOT))

from PIL import Image

from libresprite_game_mcp.generators.top_down_generator import (
    generate_blacksmith_anvil,
    generate_water_well,
    generate_market_cart,
    generate_notice_board,
    build_animated_stone_firepit,
    generate_autumn_golden_oak,
    generate_berry_bush,
    build_animated_blacksmith_npc,
    generate_village_expansion_diorama,
    generate_village_expansion_showcase,
)


def save_decoupled_asset(prop_img: Image.Image, shadow_img: Image.Image, out_dir: Path, base_name: str):
    """Saves prop image, separate shadow decal, and combined composite."""
    prop_img.save(out_dir / f"prop_{base_name}.png")
    shadow_img.save(out_dir / f"shadow_{base_name}.png")
    comp = shadow_img.copy()
    comp.alpha_composite(prop_img)
    comp.save(out_dir / f"composite_{base_name}.png")
    print(f"  [TopDown] Saved {base_name} (prop, shadow, and composite)")


def save_animated_asset(project, frames: list[Image.Image], shadow_img: Image.Image, out_dir: Path, base_name: str, duration: int = 140):
    """Saves .aseprite project, .gif preview, separate shadow, and horizontal sprite sheet."""
    project.save(out_dir / f"{base_name}.aseprite")
    shadow_img.save(out_dir / f"shadow_{base_name}.png")

    # Animated GIF with shadows underneath
    comp_frames = []
    for f in frames:
        c = shadow_img.copy()
        c.alpha_composite(f)
        comp_frames.append(c)

    comp_frames[0].save(
        out_dir / f"{base_name}.gif",
        save_all=True,
        append_images=comp_frames[1:],
        duration=duration,
        loop=0,
        disposal=2,
    )

    # Horizontal sprite sheet of frames
    fw, fh = frames[0].size
    sheet = Image.new("RGBA", (fw * len(frames), fh), (0, 0, 0, 0))
    for i, f in enumerate(comp_frames):
        sheet.alpha_composite(f, (i * fw, 0))
    sheet.save(out_dir / f"sheet_{base_name}.png")

    print(f"  [TopDown] Saved animated {base_name} (.aseprite, .gif, sheet, and shadow)")


def main():
    out_dir = WORKSPACE_ROOT / "game_assets" / "village_expansion"
    out_dir.mkdir(parents=True, exist_ok=True)
    print(f"--- Generating Top-Down Village Expansion in {out_dir} ---")

    # 1. Blacksmith Anvil (32x32)
    anvil_prop, anvil_shadow = generate_blacksmith_anvil(32)
    save_decoupled_asset(anvil_prop, anvil_shadow, out_dir, "blacksmith_anvil")

    # 2. Water Well (64x64)
    well_prop, well_shadow = generate_water_well(64, 64)
    save_decoupled_asset(well_prop, well_shadow, out_dir, "water_well")

    # 3. Market Cart (64x64)
    cart_prop, cart_shadow = generate_market_cart(64, 64)
    save_decoupled_asset(cart_prop, cart_shadow, out_dir, "market_cart")

    # 4. Notice Board (32x32)
    board_prop, board_shadow = generate_notice_board(32)
    save_decoupled_asset(board_prop, board_shadow, out_dir, "notice_board")

    # 5. Autumn Golden Oak (64x64)
    oak_prop, oak_shadow = generate_autumn_golden_oak(64, 64)
    save_decoupled_asset(oak_prop, oak_shadow, out_dir, "autumn_golden_oak")

    # 6. Berry Bush (32x32)
    bush_prop, bush_shadow = generate_berry_bush(32)
    save_decoupled_asset(bush_prop, bush_shadow, out_dir, "berry_bush")

    # 7. Animated Stone Firepit (32x32, 4 frames)
    fp_proj, fp_frames, fp_shadow = build_animated_stone_firepit(32)
    save_animated_asset(fp_proj, fp_frames, fp_shadow, out_dir, "prop_stone_firepit", duration=120)

    # 8. Animated Village Blacksmith NPC (32x32, 4 frames)
    smith_proj, smith_frames, smith_shadow = build_animated_blacksmith_npc(32)
    save_animated_asset(smith_proj, smith_frames, smith_shadow, out_dir, "npc_blacksmith", duration=150)

    # 9. Master Village Expansion Diorama (384x256)
    diorama_res = generate_village_expansion_diorama(384, 256)
    diorama_res["composite"].save(out_dir / "village_expansion_diorama.png")
    diorama_res["project"].save(out_dir / "village_expansion_diorama.aseprite")
    print("  [TopDown] Saved village_expansion_diorama.png & .aseprite")

    # 10. Master Village Expansion Showcase Sheet
    showcase_path = out_dir / "village_expansion_showcase.png"
    generate_village_expansion_showcase(output_path=showcase_path)
    print(f"  [TopDown] Saved Master Village Showcase: {showcase_path}")

    print("=== TOP-DOWN VILLAGE EXPANSION ASSET SUITE SUCCESSFULLY GENERATED ===")


if __name__ == "__main__":
    main()
