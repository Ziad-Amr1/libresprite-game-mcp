"""
Generates the Pixel Art Material Library Assets & Showcase.
Produces:
- 24 individual material sample spheres (32x32)
- Sample beveled panels (gold, steel, obsidian, wood)
- Master Material Library Showcase sheet (material_library_showcase.png)
"""

from __future__ import annotations

import sys
from pathlib import Path

WORKSPACE_ROOT = Path(__file__).resolve().parent.parent
if str(WORKSPACE_ROOT) not in sys.path:
    sys.path.insert(0, str(WORKSPACE_ROOT))

from libresprite_game_mcp.core.material_library import (
    MATERIAL_CATALOG,
    render_material_sphere,
    shade_bevel_rect,
    generate_material_library_sheet,
)


def main():
    out_dir = WORKSPACE_ROOT / "game_assets" / "materials"
    out_dir.mkdir(parents=True, exist_ok=True)
    print(f"--- Generating Pixel Art Material Library in {out_dir} ---")

    # 1. Render all 24 individual material spheres (32x32)
    for name, mat in MATERIAL_CATALOG.items():
        sphere_img = render_material_sphere(mat, size=32)
        sphere_path = out_dir / f"sphere_{name}.png"
        sphere_img.save(sphere_path)
        print(f"  [Mat] Rendered sphere_{name}.png ({mat.category.value})")

    # 2. Render sample beveled panels
    panels = [
        ("polished_gold", 48, 24, True, "bevel_gold_raised.png"),
        ("cold_steel", 48, 24, True, "bevel_steel_raised.png"),
        ("honey_oak", 48, 24, True, "bevel_oak_raised.png"),
        ("obsidian_void", 48, 24, False, "bevel_obsidian_recessed.png"),
    ]
    for mat_name, w, h, raised, fname in panels:
        p_img = shade_bevel_rect(mat_name, width=w, height=h, raised=raised)
        p_img.save(out_dir / fname)
        print(f"  [Mat] Rendered {fname}")

    # 3. Render Master Material Library Showcase sheet
    master_sheet_path = out_dir / "material_library_showcase.png"
    generate_material_library_sheet(output_path=master_sheet_path)
    print(f"  [Mat] Saved Master Material Showcase: {master_sheet_path}")

    print("=== PIXEL ART MATERIAL LIBRARY SUCCESSFULLY GENERATED ===")


if __name__ == "__main__":
    main()
